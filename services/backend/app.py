"""FastAPI routes and lifecycle for the Windows research backend."""

import asyncio
import contextlib
import json
import logging
import mimetypes
import os
import re
import sqlite3
import time
from contextlib import asynccontextmanager
from importlib.resources import files
from typing import Annotated

from fastapi import FastAPI, Header, Query, Request, Response, WebSocket, WebSocketDisconnect
from fastapi.concurrency import run_in_threadpool
from fastapi.exceptions import RequestValidationError
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.responses import HTMLResponse, JSONResponse
from starlette.middleware.trustedhost import TrustedHostMiddleware
from starlette.staticfiles import StaticFiles

from services.backend import __version__
from services.backend.accounts import Accounts
from services.backend.cameras import PublicCameras
from services.backend.compare import comparable, flat
from services.backend.config import ARCHIVE_IDS, Settings
from services.backend.domain import Domain
from services.backend.dto import (
    AccountInput,
    CityTripInput,
    ConsentInput,
    DepartureInput,
    ForecastInput,
    IncidentInput,
    IncidentStatusInput,
    RouteInput,
    RunInput,
    RunStatus,
    SessionInput,
    TripInput,
    TripSimInput,
)
from services.backend.evidence import Evidence, public_manifest
from services.backend.fs import child
from services.backend.identity import SESSION_COOKIE, Identity
from services.backend.incidents import Incidents
from services.backend.jams import JamFeed
from services.backend.jobs import Jobs, last_event
from services.backend.security import LocalGuard
from services.backend.store import TERMINAL, ServiceError, Store
from services.backend.tripsim import TripService
from services.city.trips import CityTrips
from services.cms.policy import Registry
from services.unified.common import ROOT, read
from services.unified.contracts import KINDS, schema
from services.unified.publish import kpi_summary_payload

# Windows registries can map .js to text/plain; module scripts need a JavaScript type.
mimetypes.add_type("text/javascript", ".js")
mimetypes.add_type("text/css", ".css")

LOG = logging.getLogger(__name__)
Limit = Annotated[int, Query(ge=1, le=100)]
Cursor = Annotated[int, Query(ge=0, le=20_000_000)]
PageTime = Annotated[int | None, Query(ge=0, le=86400)]
Group = Annotated[str | None, Query(max_length=40)]


def run_status(row):
    return RunStatus(
        run_id=row["run_id"],
        scenario_id=row["scenario_id"],
        network_id=row["network_id"],
        state=row["state"],
        reason=row["reason"],
        created_utc_s=row["created"],
        updated_utc_s=row["updated"],
        data_age_s=max(0, time.time() - row["updated"]),
        cancel_requested=bool(row["cancel_requested"]),
        last_sequence=row["last_sequence"],
        sim_time_s=row["last_sim_time_s"],
    )


def create_app(settings=None):
    s = settings or Settings.load()
    store, domain = Store(s.db), Domain(s)
    jobs, identity = Jobs(s, store), Identity(store)
    incidents = Incidents(store)
    accounts = Accounts(store)
    ACCOUNT_TTL = 8 * 3600

    def session_of(request):
        return identity.access(request.cookies.get(SESSION_COOKIE))

    def require_operator(request):
        """Local-only mode trusts the machine owner. On the campus network, actions that
        start simulations or decide on reports need an operator account (or this machine)."""
        if not s.lan or (request.client and request.client.host in ("127.0.0.1", "::1")):
            return
        if session_of(request).get("role") != "operator":
            raise ServiceError("OPERATOR_ACCOUNT_REQUIRED", 403)

    def login_response(response, user):
        token, data = identity.create(ACCOUNT_TTL, user["username"], user["role"])
        response.set_cookie(
            SESSION_COOKIE, token, httponly=True, samesite="strict", max_age=ACCOUNT_TTL, path="/v1"
        )
        return data

    cameras = PublicCameras(s.public_cameras, s.camera_interval_s)
    evidence = Evidence(s, store, domain)
    feed = JamFeed(s.jam_feed)
    trips = TripService(domain, store, evidence, feed)
    city = CityTrips(s.city_graph, feed, domain.plan["classification"])
    ws_slots = asyncio.Semaphore(s.max_subscribers)

    @asynccontextmanager
    async def lifespan(_: FastAPI):
        s.prepare()
        store.migrate()
        jobs.start()
        try:
            yield
        finally:
            await run_in_threadpool(jobs.stop)

    api = FastAPI(
        title="HCMC Smart Mobility Research Backend",
        version=__version__,
        docs_url=None,
        redoc_url=None,
        lifespan=lifespan,
    )
    api.add_middleware(LocalGuard, settings=s)
    if not s.lan:  # on the campus network LocalGuard checks hosts against private ranges
        api.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost", "[::1]"])
    api.state.store, api.state.settings, api.state.jobs = store, s, jobs

    @api.exception_handler(ServiceError)
    async def service_error(_, exc):
        return JSONResponse({"error": {"code": exc.code}}, status_code=exc.status)

    @api.exception_handler(RequestValidationError)
    async def validation_error(_, exc):
        return JSONResponse(
            {
                "error": {
                    "code": "REQUEST_VALIDATION_FAILED",
                    "fields": [{"loc": e["loc"], "type": e["type"]} for e in exc.errors()],
                }
            },
            status_code=422,
        )

    @api.exception_handler(sqlite3.Error)
    async def storage_error(_, exc):
        LOG.warning("metadata_error kind=%s", type(exc).__name__)
        return JSONResponse({"error": {"code": "METADATA_UNAVAILABLE"}}, status_code=503)

    @api.exception_handler(Exception)
    async def generic_error(_, exc):
        LOG.error("backend_request_failed kind=%s", type(exc).__name__)
        return JSONResponse({"error": {"code": "INTERNAL_ERROR"}}, status_code=500)

    @api.get("/health/live")
    def live() -> dict:
        return {"status": "LIVE", "version": __version__}

    @api.get("/health/ready")
    def ready(response: Response) -> dict:
        checks = domain.readiness()
        try:
            store.check()
            checks["database"] = True
        except (sqlite3.Error, ServiceError):
            checks["database"] = False
        checks["worker_supervisor"] = jobs.healthy and bool(jobs.thread and jobs.thread.is_alive())
        mandatory = ("database", "worker_supervisor", "v2_network", "sumo", "forecast_registry")
        ok = all(checks[x] for x in mandatory)
        response.status_code = 200 if ok else 503
        return {
            "status": "READY" if ok else "NOT_READY",
            "checks": checks,
            "required": list(mandatory),
            "pid": os.getpid(),
        }

    @api.get("/v1/version")
    def version() -> dict:
        return {
            "backend": __version__,
            "event_schema_version": 1,
            "database_schema_version": 1,
            "deployment": "LOOPBACK_RESEARCH",
            "identity": "MOCK_ONLY",
        }

    @api.get("/v1/catalog")
    def catalog() -> dict:
        return domain.catalog()

    @api.get("/v1/capabilities")
    def capabilities() -> dict:
        return {
            "checks": domain.readiness(),
            "research_mode": s.research_mode,
            "streaming": {
                "sampling_s": s.sampling_s,
                "max_vehicles_per_frame": 24,
                "live_status": True,
                "event_cursor": True,
            },
            "historical_replay_ids": sorted(ARCHIVE_IDS),
            "mock_identity": True,
            "blocked": [
                "H30",
                "H60",
                "D4",
                "ETA_INTERVAL_90",
                "DPLA_VAN_THANH",
                "VNEID_REAL",
                "MULTIMODAL_ROUTING",
                "FAIRNESS_NON_INFERIORITY",
            ],
        }

    @api.get("/v1/networks")
    def networks() -> list[dict]:
        out = []
        for n in ("van-thanh-v2", "dpla-lab-v1"):
            try:
                _, sha = domain.bundle(n)
                out.append(
                    {
                        "network_id": n,
                        "sha256": sha,
                        "status": "AVAILABLE",
                        "coordinate_systems": ["local-m", "wgs84"]
                        if n == "van-thanh-v2"
                        else ["local-m"],
                    }
                )
            except ServiceError as exc:
                out.append({"network_id": n, "status": "UNAVAILABLE", "reason": exc.code})
        return out

    @api.get("/v1/networks/{network_id}/map")
    def geometry(
        network_id: str,
        layer: Annotated[str, Query(pattern=r"^(edges|junctions|lanes)$")] = "edges",
        crs: Annotated[str, Query(pattern=r"^(local-m|wgs84)$")] = "local-m",
    ) -> dict:
        _, sha = domain.bundle(network_id)
        return domain.geometry(network_id, sha, layer, crs)

    @api.get("/v1/models")
    def models() -> list[dict]:
        return domain.models()

    @api.get("/v1/models/{model_id}")
    def model(model_id: str) -> dict:
        result = next(
            (
                m
                for m in domain.models()
                if m["model_id"] == model_id or m.get("registry_id") == model_id
            ),
            None,
        )
        if result is None:
            raise ServiceError("MODEL_NOT_FOUND", 404)
        return result

    @api.post("/v1/runs", status_code=202)
    def create_run(
        q: RunInput,
        response: Response,
        request: Request,
        idempotency_key: Annotated[str | None, Header(max_length=96)] = None,
    ) -> RunStatus:
        if idempotency_key is not None and not re.fullmatch(
            r"[A-Za-z0-9_.:-]{8,96}", idempotency_key
        ):
            raise ServiceError("INVALID_IDEMPOTENCY_KEY", 422)
        require_operator(request)
        body = q.model_dump()
        row = store.previous(idempotency_key, body)
        created = False
        if row is None:
            domain.admit(q)
            row, created = store.create(body, idempotency_key, s.queue_limit)
        response.headers["Location"] = "/v1/runs/" + row["run_id"]
        response.headers["Idempotency-Replayed"] = "false" if created else "true"
        return run_status(row)

    @api.get("/v1/runs")
    def run_list(limit: Limit = 30) -> list[RunStatus]:
        return [run_status(row) for row in store.list(limit)]

    @api.get("/v1/runs/{run_id}")
    def run_get(run_id: str) -> RunStatus:
        return run_status(store.run(run_id))

    @api.post("/v1/runs/{run_id}/cancel", status_code=202)
    def run_cancel(run_id: str, request: Request) -> RunStatus:
        require_operator(request)
        return run_status(store.cancel(run_id))

    @api.get("/v1/runs/{run_id}/events")
    def events(run_id: str, after: Cursor = 0, limit: Limit = 50) -> dict:
        row = store.run(run_id)
        path, _, _ = evidence.location(run_id)
        head = last_event(child(path, "live-events.jsonl")).get("sequence", 0)
        if after > head:
            raise ServiceError("CURSOR_AHEAD", 409)
        items, cursor, _, gap = evidence.live_page(run_id, after, limit)
        if gap:
            return {
                "mode": "LIVE SIMULATION",
                "events": items,
                "next_after": cursor,
                "gap": gap,
                "state": row["state"],
                "quality": "UNAVAILABLE",
            }
        return {
            "mode": "LIVE SIMULATION",
            "events": items,
            "next_after": cursor,
            "gap": None,
            "state": row["state"],
            "data_age_s": max(0, time.time() - row["updated"]),
            "terminal": row["state"] in TERMINAL,
        }

    async def send(ws, value):
        async with asyncio.timeout(2):
            await ws.send_json(value)

    async def wait_disconnect(ws):
        while (await ws.receive())["type"] != "websocket.disconnect":
            pass

    @api.websocket("/v1/runs/{run_id}/events")
    async def event_socket(ws: WebSocket, run_id: str, after: Cursor = 0):
        if ws_slots.locked():
            await ws.close(code=1013)
            return
        async with ws_slots:
            try:
                await run_in_threadpool(store.run, run_id)
                path, _, _ = await run_in_threadpool(evidence.location, run_id)
            except ServiceError:
                await ws.close(code=1008)
                return
            await ws.accept()
            disconnected = asyncio.create_task(wait_disconnect(ws))
            heartbeat = 0.0
            offset = 0
            try:
                head = await run_in_threadpool(last_event, child(path, "live-events.jsonl"))
                if after > head.get("sequence", 0):
                    await send(
                        ws,
                        {"type": "gap", "reason": "CURSOR_AHEAD", "head": head.get("sequence", 0)},
                    )
                    await ws.close(code=1008)
                    return
                while not disconnected.done():
                    records, cursor, offset, gap = await run_in_threadpool(
                        evidence.live_page, run_id, after, 32, offset
                    )
                    for row in records:
                        if disconnected.done():
                            return
                        await send(ws, {"type": "event", "mode": "LIVE SIMULATION", "event": row})
                    after = cursor
                    if gap:
                        await send(ws, {"type": "gap", **gap})
                        await ws.close(code=1011)
                        return
                    state = await run_in_threadpool(store.run, run_id)
                    if not records:
                        if state["state"] in TERMINAL:
                            await send(
                                ws,
                                {
                                    "type": "terminal",
                                    "state": state["state"],
                                    "reason": state["reason"],
                                    "after": after,
                                },
                            )
                            await ws.close()
                            return
                        if time.monotonic() >= heartbeat:
                            await send(
                                ws, {"type": "heartbeat", "after": after, "state": state["state"]}
                            )
                            heartbeat = time.monotonic() + 3
                        await asyncio.wait((disconnected,), timeout=0.15)
            except (WebSocketDisconnect, RuntimeError, sqlite3.Error):
                return
            except (TimeoutError, ServiceError):
                with contextlib.suppress(RuntimeError, WebSocketDisconnect, TimeoutError):
                    await asyncio.wait_for(ws.close(code=1013), timeout=0.25)
            finally:
                disconnected.cancel()
                with contextlib.suppress(asyncio.CancelledError, RuntimeError, WebSocketDisconnect):
                    await disconnected

    @api.get("/v1/runs/{run_id}/replay")
    def replay(
        run_id: str,
        after: Cursor = 0,
        limit: Limit = 50,
        start_s: PageTime = None,
        end_s: PageTime = None,
        kind: Group = None,
    ) -> dict:
        if (kind and kind not in KINDS) or (
            start_s is not None and end_s is not None and end_s < start_s
        ):
            raise ServiceError("INVALID_REPLAY_FILTER", 422)
        return evidence.replay(run_id, after, limit, start_s, end_s, kind)

    @api.get("/v1/runs/{run_id}/artifacts")
    def artifacts(run_id: str) -> dict:
        return evidence.artifacts(run_id)

    @api.get("/v1/runs/{run_id}/artifacts/{artifact_id}")
    def artifact(run_id: str, artifact_id: str) -> Response:
        if artifact_id == "manifest":
            _, manifest, _, _ = evidence.checked(run_id)
            return JSONResponse(public_manifest(manifest))
        return evidence.download(run_id, artifact_id)

    @api.get("/v1/runs/{run_id}/export")
    def export(run_id: str) -> Response:
        data, sha = evidence.export(run_id)
        return Response(
            data,
            media_type="application/zip",
            headers={
                "Content-Disposition": f'attachment; filename="{run_id}-evidence.zip"',
                "X-Artifact-SHA256": sha,
            },
        )

    @api.post("/v1/forecast")
    def forecast(q: ForecastInput) -> dict:
        return domain.forecast(q)

    @api.post("/v1/routing")
    def routing(q: RouteInput) -> dict:
        context = evidence.checked(q.context_run_id)[:2] if q.context_run_id else None
        return domain.routing(q, context)

    @api.post("/v1/departures")
    def departures(q: DepartureInput, request: Request) -> dict:
        consent = (
            identity.has(request.cookies.get(SESSION_COOKIE), "schedule") if q.opted_in else False
        )
        return domain.departure(q, consent)

    @api.post("/v1/mock/sessions", status_code=201)
    def mock_create(q: SessionInput, response: Response) -> dict:
        if s.lan:  # on the campus network people use real accounts
            raise ServiceError("MOCK_SESSIONS_LOCAL_ONLY", 403)
        token, data = identity.create(q.ttl_s)
        response.set_cookie(
            SESSION_COOKIE, token, httponly=True, samesite="strict", max_age=q.ttl_s, path="/v1"
        )
        return data

    @api.get("/v1/mock/session")
    def mock_read(request: Request) -> dict:
        return identity.access(request.cookies.get(SESSION_COOKIE))

    @api.post("/v1/mock/consents")
    def mock_consent(q: ConsentInput, request: Request) -> dict:
        return identity.access(request.cookies.get(SESSION_COOKIE), scopes=q.scopes, ttl=q.ttl_s)

    @api.post("/v1/mock/consents/revoke")
    def mock_revoke(request: Request) -> dict:
        return identity.access(request.cookies.get(SESSION_COOKIE), revoke=True)

    @api.post("/v1/mock/session/logout")
    def mock_logout(request: Request, response: Response) -> dict:
        result = identity.access(request.cookies.get(SESSION_COOKIE), logout=True)
        response.delete_cookie(SESSION_COOKIE, path="/v1")
        return result

    @api.post("/v1/mock/incidents", status_code=201)
    def incident_create(q: IncidentInput, request: Request) -> dict:
        session = identity.access(request.cookies.get(SESSION_COOKIE))
        if session["mode"] not in ("MOCK", "ACCOUNT"):
            raise ServiceError("MOCK_SESSION_REQUIRED", 401)
        if q.edge_id is not None:
            if q.network_id is None:
                raise ServiceError("EDGE_REQUIRES_NETWORK", 422)
            if not domain.has_edge(q.network_id, q.edge_id):
                raise ServiceError("EDGE_NOT_IN_NETWORK", 422)
        return incidents.create(session["alias"], q)

    @api.get("/v1/mock/incidents")
    def incident_list(
        limit: Limit = 50,
        status: Annotated[str | None, Query(pattern="^(RECEIVED|ACKNOWLEDGED|DISMISSED)$")] = None,
    ) -> dict:
        return {
            "data_class": "MOCK",
            "dispatch": "NONE: reports stay inside the local prototype",
            "incidents": incidents.list(limit, status),
        }

    @api.post("/v1/mock/incidents/{incident_id}/status")
    def incident_status(incident_id: str, q: IncidentStatusInput, request: Request) -> dict:
        require_operator(request)
        return incidents.set_status(incident_id, q.status)

    @api.post("/v1/accounts", status_code=201)
    def account_register(q: AccountInput, response: Response) -> dict:
        if not s.registration:
            raise ServiceError("REGISTRATION_CLOSED", 403)
        return login_response(response, accounts.create(q.username, q.password, "citizen"))

    @api.post("/v1/accounts/login")
    def account_login(q: AccountInput, response: Response) -> dict:
        return login_response(response, accounts.verify(q.username, q.password))

    @api.get("/v1/accounts/me")
    def account_me(request: Request) -> dict:
        return session_of(request) | {"registration_open": s.registration, "lan": s.lan}

    @api.get("/v1/accounts/me/trip")
    def account_trip(request: Request) -> dict:
        me = session_of(request)
        if me["mode"] != "ACCOUNT":
            raise ServiceError("ACCOUNT_REQUIRED", 401)
        return {"trip": accounts.trip(me["username"])}

    @api.put("/v1/accounts/me/trip")
    def account_trip_save(q: TripInput, request: Request) -> dict:
        me = session_of(request)
        if me["mode"] != "ACCOUNT":
            raise ServiceError("ACCOUNT_REQUIRED", 401)
        return {"trip": accounts.trip(me["username"], q.model_dump())}

    @api.get("/v1/research/cms/policies")
    def cms_policies() -> dict:
        return {
            "status": "REFERENCE_ONLY",
            "operational_priority": "BLOCKED",
            "policies": [
                {"version": p.version, "status": p.status}
                for p in Registry.load().policies.values()
            ],
        }

    @api.get("/v1/research/cms")
    @api.get("/v1/research/cms/explanations")
    def cms(run_id: str) -> dict:
        run, m, _, stream = evidence.checked(run_id)
        if m.get("network_version") != "dpla-lab-v1":
            return {"status": "UNAVAILABLE", "reason": "CMS_SYNTHETIC_FIXTURE_ONLY"}
        path = child(run, "raw/cms-trace.json" if stream == "events.jsonl" else "cms-trace.json")
        if not path.is_file():
            return {"status": "UNAVAILABLE", "reason": "CMS_STREAM_ABSENT"}
        from collections import Counter

        records = read(path)
        if "status" in records:
            return {"status": "UNAVAILABLE", "reason": "CMS_DISABLED_FOR_RUN"}
        tiers = Counter(str(x.get("tier")) for x in records.values())
        reasons = Counter(reason for x in records.values() for reason in x.get("reasons", []))
        conflicts = sum(
            any("CONFLICT" in str(v) for v in x.get("claim_states", {}).values())
            for x in records.values()
        )
        return {
            "status": "REFERENCE_ONLY",
            "data_class": "SYNTHETIC",
            "trip_count": len(records),
            "coverage": (len(records) - tiers.get("None", 0)) / len(records) if records else None,
            "conflict_rate": conflicts / len(records) if records else None,
            "tier_counts": tiers,
            "reason_counts": reasons,
            "policy_version": "CMS_RESEARCH_REFERENCE_V1",
            "latest_sim_expiry_s": max(
                (x.get("expires_s", 0) or 0 for x in records.values()), default=None
            ),
        }

    history_cache = {}

    @api.get("/v1/cameras")
    async def camera_list() -> dict:
        """Public cameras near Van Thanh, display only (see services/backend/cameras.py)."""
        return await run_in_threadpool(cameras.listing)

    @api.get("/v1/cameras/{camera_id}/snapshot")
    async def camera_snapshot(camera_id: str) -> Response:
        fetched, ctype, data = await run_in_threadpool(cameras.snapshot, camera_id)
        return Response(
            data,
            media_type=ctype,
            headers={
                "Cache-Control": "no-store",
                "X-Data-Class": "OBSERVED",
                "X-Fetched-Utc-S": str(int(fetched)),
            },
        )

    @api.get("/v1/trip-sim/snapshot")
    async def trip_snapshot(source: str = "auto") -> dict:
        """Congestion now on Van Thanh: portal jams if any, else a recorded SUMO minute,
        plus a trip whose usual route crosses the worst jam (see services/backend/tripsim.py)."""
        if source not in ("auto", "portal", "sumo"):
            raise ServiceError("INVALID_TRIP_SOURCE", 422)

        def work():
            trip = trips.snapshot(source)
            return TripService.public(trip) | {"suggested_trip": trip.suggestion()}

        return await run_in_threadpool(work)

    @api.post("/v1/trip-sim")
    async def trip_sim(q: TripSimInput) -> dict:
        def work():
            trip = trips.snapshot(q.source)
            try:
                plan = trip.plan(q.o, q.d, q.v)
            except ValueError as exc:
                raise ServiceError("INVALID_ROUTE_QUERY", 422) from exc
            return plan | {"snapshot": TripService.public(trip)}

        return await run_in_threadpool(work)

    @api.get("/v1/city/snapshot")
    async def city_snapshot() -> dict:
        """Live jam areas on the city main-road graph and a trip through the worst one."""
        return await run_in_threadpool(city.snapshot)

    @api.post("/v1/city/trip")
    async def city_trip(q: CityTripInput) -> dict:
        return await run_in_threadpool(city.plan, q.o, q.d, q.v)

    @api.get("/v1/city/map")
    async def city_map(west: float, south: float, east: float, north: float) -> dict:
        return await run_in_threadpool(city.map, west, south, east, north)

    @api.get("/v1/city/places")
    async def city_places(
        q: Annotated[str | None, Query(max_length=60)] = None,
        lng: float | None = None,
        lat: float | None = None,
    ) -> dict:
        return await run_in_threadpool(city.places, q, lng, lat)

    @api.get("/v1/research/run-history")
    def run_history(limit: Limit = 50) -> dict:
        """KPI of completed runs, newest first, each read from its verified recording."""
        out = []
        for row in store.list(limit):
            if row["state"] != "COMPLETED":
                continue
            rid = row["run_id"]
            if rid not in history_cache:
                try:
                    kpi, after = None, 0
                    for _ in range(500):  # kind filters scan a bounded window per page
                        page = evidence.replay(rid, after, 100, None, None, "kpi_summary")
                        if page["events"]:
                            kpi = page["events"][-1]["payload"]
                        if page["next_after"] is None or page["next_after"] <= after:
                            break
                        after = page["next_after"]
                    source = "KPI_SUMMARY_EVENT" if kpi else None
                    if kpi is None:
                        # some families (departure, routing pilots) record KPI only in the manifest
                        _, manifest, _, _ = evidence.checked(rid)
                        raw = flat(manifest.get("kpi"))
                        if raw:
                            kpi = kpi_summary_payload(raw, manifest.get("steps"))
                            source = "RUN_MANIFEST_KPI"
                    history_cache[rid] = {
                        "kpi": kpi,
                        "kpi_source": source,
                        "integrity": "VERIFIED",
                    }
                except ServiceError as exc:
                    history_cache[rid] = {"kpi": None, "kpi_source": None, "integrity": exc.code}
            request = json.loads(row["request_json"])
            out.append(
                {
                    "run_id": rid,
                    "scenario_id": row["scenario_id"],
                    "network_id": row["network_id"],
                    "created_utc_s": row["created"],
                    "seed": request.get("seed"),
                    "load": request.get("load"),
                    "forecast": request.get("forecast"),
                    **history_cache[rid],
                }
            )
        return {"mode": "RECORDED REPLAY", "data_class": "SIMULATED", "runs": out}

    @api.get("/v1/research/dpla")
    @api.get("/v1/research/dpla/states")
    def dpla(run_id: str) -> dict:
        state = evidence.latest_lane(run_id)
        return {
            "status": "AVAILABLE" if state else "UNAVAILABLE",
            "scope": "SYNTHETIC_FIXTURE_ONLY",
            "reason": None if state else "DPLA_FIXTURE_STATE_UNAVAILABLE",
            "state": state,
        }

    @api.get("/v1/research/dpla/events")
    def dpla_events(run_id: str, after: Cursor = 0, limit: Limit = 50) -> dict:
        if not evidence.latest_lane(run_id):
            return {
                "status": "UNAVAILABLE",
                "reason": "DPLA_FIXTURE_STATE_UNAVAILABLE",
                "events": [],
            }
        return evidence.replay(run_id, after, limit, None, None, "dpla_state")

    @api.get("/v1/dashboard/{screen}")
    def dashboard(screen: int, run_id: str, after: Cursor = 0) -> dict:
        if not 1 <= screen <= 5:
            raise ServiceError("SCREEN_NOT_FOUND", 404)
        kinds = (
            "traffic_classification",
            "signal_state",
            "dpla_state",
            "vehicle_snapshot",
            "kpi_summary",
        )
        if run_id not in ARCHIVE_IDS:
            row = store.run(run_id)
            if row["state"] not in TERMINAL:
                return {
                    "screen": screen,
                    "run_id": run_id,
                    "state": row["state"],
                    "mode": "LIVE SIMULATION",
                    "sim_time_s": row["last_sim_time_s"],
                    "stream": f"/v1/runs/{run_id}/events",
                    "kind": kinds[screen - 1],
                    "map": f"/v1/networks/{row['network_id']}/map",
                }
        _, m, _, _ = evidence.checked(run_id)
        projection = evidence.replay(run_id, after, 20, None, None, kinds[screen - 1])
        geo = f"/v1/networks/{m['network_version']}/map"
        details = {
            1: {"kpi": m.get("kpi"), "alerts": f"/v1/runs/{run_id}/replay?kind=safety_event"},
            2: {
                "junctions": geo + "?layer=junctions",
                "queues": None,
                "decisions": f"/v1/runs/{run_id}/replay?kind=controller_decision",
            },
            3: {
                "lane_map": geo + "?layer=lanes",
                "lane_state": f"/v1/research/dpla/states?run_id={run_id}",
            },
            4: {
                "scenario_id": m.get("scenario_id", m.get("scenario")),
                "seed": m.get("seed"),
                "replay": f"/v1/runs/{run_id}/replay",
                "comparison": "/v1/twin/what-if",
            },
            5: {
                "kpi": m.get("kpi"),
                "export": f"/v1/runs/{run_id}/export",
                "model_metadata": "/v1/models",
                "fairness": "DESCRIPTIVE_RESEARCH_ONLY",
            },
        }
        return {
            "screen": screen,
            "run_id": run_id,
            "map": geo,
            "scope": m.get("network_version"),
            "projection": projection,
            "details": details[screen],
            "state": "AVAILABLE"
            if projection["events"] or (screen in (1, 5) and m.get("kpi"))
            else "EMPTY",
            "provenance": {"run_id": m["run_id"], "network_sha256": m.get("network_sha256")},
            "units": {"sim_time_s": "seconds"},
            "null_semantics": "missing or unavailable",
        }

    @api.get("/v1/citizen/{screen}")
    def citizen(screen: int, request: Request) -> dict:
        descriptions = {
            1: ("AVAILABLE", "/v1/mock/session", None),
            2: ("AVAILABLE", "/v1/catalog", None),
            3: ("AVAILABLE", "/v1/routing", "ETA_INTERVAL_BLOCKED"),
            4: ("DEGRADED", "/v1/runs/{run_id}/events", "SIMULATION_ONLY"),
            5: ("UNAVAILABLE", None, "MULTIMODAL_GRAPH_UNAVAILABLE"),
            6: ("DEGRADED", "/v1/runs/{run_id}/events", "SIMULATED_SAFETY_EVENTS_ONLY"),
            7: ("DEGRADED", "/v1/research/cms", "RESEARCH_AGGREGATE_ONLY"),
            8: ("AVAILABLE", "/v1/mock/consents/revoke", None),
            9: ("AVAILABLE", None, "UI_CLIENT_DESIGN_PENDING"),
            10: ("DEGRADED", "/v1/mock/incidents", "MOCK_ONLY_NOT_DISPATCHED"),
        }
        if screen not in descriptions:
            raise ServiceError("SCREEN_NOT_FOUND", 404)
        state, path, reason = descriptions[screen]
        return {
            "screen": screen,
            "state": state,
            "endpoint": path,
            "reason": reason,
            "data_class": "SYNTHETIC",
            "session": identity.access(request.cookies.get(SESSION_COOKIE))
            if screen in (1, 8)
            else None,
            "presentation_states": ["loading", "empty", "error", "offline", "unavailable"],
            "accessible_labels": True,
            "reduced_motion_supported_by_contract": True,
        }

    @api.get("/v1/twin/{mode}")
    def twin(mode: str, run_id: str, after: Cursor = 0, other_run_id: str | None = None) -> dict:
        if mode not in ("mirror", "forecast", "what-if"):
            raise ServiceError("TWIN_MODE_NOT_FOUND", 404)
        if mode == "what-if":
            if other_run_id is None:
                return {"status": "UNAVAILABLE", "reason": "NEED_COMPARABLE_RECORDED_RUN"}
            _, a, _, _ = evidence.checked(run_id)
            _, b, _, _ = evidence.checked(other_run_id)
            if any(a.get(x) != b.get(x) for x in ("network_sha256", "seed", "load")):
                raise ServiceError("WHATIF_SCOPE_MISMATCH", 422)
            return {
                "status": "AVAILABLE",
                "mode": "RECORDED REPLAY",
                "network_sha256": a["network_sha256"],
                "base": {"run_id": run_id, "kpi": a.get("kpi")},
                "variant": {"run_id": other_run_id, "kpi": b.get("kpi")},
                "comparable": comparable(a.get("kpi"), b.get("kpi")),
            }
        if run_id not in ARCHIVE_IDS and store.run(run_id)["state"] not in TERMINAL:
            return {
                "status": "AVAILABLE",
                "mode": "LIVE SIMULATION",
                "stream": f"/v1/runs/{run_id}/events",
                "run_id": run_id,
                "kind": "forecast_prediction" if mode == "forecast" else "vehicle_snapshot",
                "coordinate_system": "SUMO local metres",
                "orientation": "clockwise from north",
            }
        payload = evidence.replay(
            run_id,
            after,
            50,
            None,
            None,
            "forecast_prediction" if mode == "forecast" else "vehicle_snapshot",
        )
        return payload | {
            "status": "AVAILABLE" if payload["events"] else "UNAVAILABLE",
            "coordinate_system": "SUMO local metres",
            "orientation": "clockwise from north",
            "interpolation": "position only between confirmed frames with matching stable ID",
        }

    @api.get("/v1/event-schema")
    def event_schema() -> dict:
        return schema()

    static = ROOT / "services/backend/static"
    api.mount("/console-assets", StaticFiles(directory=static), name="console-assets")
    swagger_assets = str(files("fastapi_swagger").joinpath("resources"))
    api.mount("/swagger-assets", StaticFiles(directory=swagger_assets), name="swagger-assets")
    # Phase 05B product UI (dashboard, citizen app, design system), same-origin with /v1.
    api.mount("/ui", StaticFiles(directory=ROOT / "apps", html=True), name="product-ui")

    @api.get("/docs", include_in_schema=False)
    def swagger():
        return get_swagger_ui_html(
            openapi_url="/openapi.json",
            title="HCMC Mobility API",
            swagger_js_url="/swagger-assets/swagger-ui-bundle.js",
            swagger_css_url="/swagger-assets/swagger-ui.css",
            swagger_favicon_url="/console-assets/icon.svg",
            swagger_ui_parameters={"validatorUrl": None, "persistAuthorization": False},
        )

    @api.get("/", response_class=HTMLResponse, include_in_schema=False)
    def console():
        return (static / "index.html").read_text(encoding="utf-8")

    return api
