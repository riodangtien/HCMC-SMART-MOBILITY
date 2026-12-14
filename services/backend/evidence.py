"""Bounded event paging, historical compatibility and verified research export."""

import csv
import hashlib
import io
import json
import os
import re
import time
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

import pyarrow as pa
import pyarrow.parquet as pq
from starlette.responses import Response

from scripts import run_phase03e1 as route_runner
from scripts import run_phase03e2 as departure_runner
from scripts import run_phase03f2 as fixture_runner
from services.backend.config import ARCHIVE_IDS, ID_RE
from services.backend.fs import child
from services.backend.jobs import MANIFEST_NAME, last_event
from services.backend.store import ServiceError
from services.unified.common import lines, read
from services.unified.orchestrator import verify

ARCHIVES = {
    "archive-fixture": ("PHASE_03F2/work/independent/94202-s3-fixture", 1, "lane-timeline.jsonl"),
    "archive-routing": ("PHASE_03G/work/h15/seed-95311/histgb-h15", 3, "route-events.jsonl"),
    "archive-departure": (
        "PHASE_03E2/work/independent/van-thanh-v2/van-thanh-v2-independent-86121-D3",
        4,
        "schedule-decisions.jsonl",
    ),
    "archive-unified": ("PHASE_03G/work/integration/s3-fixture", 1, "events.jsonl"),
}
VISIBLE_FILES = {
    "events",
    "live-events",
    "kpi-routing",
    "kpi",
    "kpi-fixture",
    "group-kpis",
    "kpi-parquet",
    "network-series",
}
RUN_LIMIT = 32 * 1024 * 1024


def public_manifest(m):
    fields = (
        "run_id",
        "scenario_id",
        "scenario",
        "network_version",
        "network_sha256",
        "seed",
        "load",
        "status",
        "error_code",
        "sim_time_s",
        "steps",
        "model_version",
        "policy_version",
        "demand_sha256",
        "scope",
        "modules",
        "benchmarks",
        "domain_stream",
        "kpi",
    )
    return {k: m[k] for k in fields if k in m}


def clean_event(event):
    item = dict(event)
    if item.get("kind") == "routing_recommendation" and item["payload"].get("eta_s") is not None:
        # Previous research journals have no cost-quality attestations.
        item["payload"] = item["payload"] | {"eta_s": None}
        item["error_code"] = item.get("error_code") or "ETA_HISTORICAL_UNVERIFIED"
    return item


def page_events(path, after, limit, *, offset=0, kind=None, start=None, until=None, recorded=False):
    if not path.is_file():
        return [], after, offset, None
    found = []
    last, count, payload_bytes = after, 0, 0
    with path.open("rb") as f:
        f.seek(offset)
        while count < 4096 and len(found) < limit:
            line = f.readline(262_145)
            if not line:
                break
            if len(line) > 262_144:
                raise ServiceError("EVENT_RECORD_TOO_LARGE", 409)
            if not line.endswith(b"\n"):
                f.seek(f.tell() - len(line))
                break
            try:
                row = json.loads(line)
                seq = row["sequence"]
            except (ValueError, KeyError, UnicodeError) as exc:
                raise ServiceError("EVENT_JOURNAL_CORRUPTED", 409) from exc
            if seq <= after and offset == 0:
                continue
            if seq != last + 1:
                return found, last, f.tell() - len(line), {"expected": last + 1, "actual": seq}
            t = row.get("sim_time_s")
            in_range = (
                t is not None and (start is None or t >= start) and (until is None or t <= until)
            )
            matches = (kind is None or row["kind"] == kind) and (
                (start is None and until is None) or in_range
            )
            if matches and payload_bytes + len(line) > 512_000:
                f.seek(f.tell() - len(line))
                break
            last, count = seq, count + 1
            if matches:
                found.append(clean_event(row) if recorded else row)
                payload_bytes += len(line)
        return found, last, f.tell(), None


class Evidence:
    def __init__(self, settings, store, domain):
        self.s, self.store, self.domain = settings, store, domain

    def location(self, run_id):
        if run_id in ARCHIVE_IDS:
            sub, version, stream = ARCHIVES[run_id]
            return child(self.s.archive, sub), version, stream
        if not ID_RE.fullmatch(run_id):
            raise ServiceError("RUN_NOT_FOUND", 404)
        self.store.run(run_id)
        return child(self.s.runs, run_id), 1, "events.jsonl"

    def checked(self, run_id):
        run, version, stream = self.location(run_id)
        name = MANIFEST_NAME if version == 1 and stream == "events.jsonl" else "manifest.json"
        try:
            m = read(child(run, name))
            members = m.get("artifacts", m.get("streams", {}))
            if not isinstance(members, dict) or len(members) > 1000:
                raise ValueError("INVALID_FILE_SET")
            total = 0
            for folder, dirs, files in os.walk(run, followlinks=False):
                for filename in (*dirs, *files):
                    child(run, (Path(folder) / filename).relative_to(run).as_posix())
            for member in members:
                total += child(run, member).stat().st_size
                if total > self.s.max_export_bytes * 8:
                    raise ValueError("ARTIFACT_VALIDATION_TOO_LARGE")
            network = m.get("network_version")
            if network in ("van-thanh-v2", "dpla-lab-v1") and m.get("network_sha256") is not None:
                _, expected = self.domain.bundle(network)
                if m["network_sha256"] != expected:
                    raise ValueError("NETWORK_HASH_MISMATCH")
            if name == MANIFEST_NAME:
                verify(run)
            elif version == 1:
                fixture_runner.verify(run)
            elif version == 3:
                route_runner.verify(run)
            elif version == 4:
                departure_runner.verify(run)
            else:
                raise ValueError("UNSUPPORTED_ARCHIVE")
            return run, m, version, stream
        except FileNotFoundError as exc:
            code = (
                "REPLAY_ARTIFACT_UNAVAILABLE"
                if run_id in ARCHIVE_IDS or not run.exists()
                else "REPLAY_NOT_SEALED_OR_MISSING"
            )
            raise ServiceError(code, 409) from exc
        except (OSError, ValueError, KeyError) as exc:
            raise ServiceError("REPLAY_INTEGRITY_FAILED", 409) from exc

    def live_page(self, run_id, after, limit, offset=0):
        run, _, _ = self.location(run_id)
        if run_id in ARCHIVE_IDS:
            raise ServiceError("USE_RECORDED_REPLAY_ENDPOINT", 409)
        return page_events(child(run, "live-events.jsonl"), after, limit, offset=offset)

    def replay(self, run_id, after, limit, start, until, kind):
        run, m, version, stream = self.checked(run_id)
        p = child(run, stream)
        if stream == "events.jsonl":
            events, cursor, _, gap = page_events(
                p, after, limit, kind=kind, start=start, until=until, recorded=True
            )
        else:
            events, cursor, gap = self.legacy(run_id, m, p, after, limit, start, until, kind)
        return {
            "schema_version": 1,
            "recorded_schema_version": version,
            "mode": "RECORDED REPLAY",
            "source_run_id": m["run_id"],
            "state": m["status"],
            "network_sha256": m.get("network_sha256"),
            "events": events,
            "next_after": cursor,
            "gap": gap,
            "integrity": "VERIFIED",
        }

    @staticmethod
    def legacy(run_id, m, path, after, limit, start, until, kind):
        rows = []
        cursor = after
        for seq, row in enumerate(lines(path), start=1):
            if seq <= after:
                continue
            cursor = seq
            t = row.get("time_s")
            if run_id == "archive-routing":
                event_kind = "routing_recommendation"
                payload = {
                    "current_edge": row.get("current_edge"),
                    "destination_edge": row.get("destination"),
                    "reason": row.get("reason"),
                    "eta_s": None,
                }
            elif run_id == "archive-departure":
                event_kind = "departure_recommendation"
                payload = {
                    "original_departure_s": row.get("original_s"),
                    "applied_departure_s": row.get("applied_departure_s"),
                    "reason": row.get("reason"),
                }
            else:
                event_kind = "dpla_state"
                payload = dpla_record(row)
            if (
                (kind is None or kind == event_kind)
                and (start is None or t is not None and t >= start)
                and (until is None or t is not None and t <= until)
            ):
                rows.append(
                    {
                        "schema_version": 1,
                        "run_id": run_id,
                        "sequence": seq,
                        "kind": event_kind,
                        "sim_time_s": t,
                        "network_sha256": m.get("network_sha256"),
                        "data_source": "RECORDED",
                        "data_quality": m.get("data_quality", "SYNTHETIC"),
                        "payload": payload,
                        "null_semantics": "unknown or unsupported",
                    }
                )
                if len(rows) >= limit:
                    break
            if seq - after >= 4096:
                break
        return rows, cursor, None

    def artifacts(self, run_id):
        _, m, version, _ = self.checked(run_id)
        name = MANIFEST_NAME if "artifacts" in m else "manifest.json"
        if run_id in ARCHIVE_IDS:
            return {
                "run_id": run_id,
                "schema": version,
                "manifest": name,
                "status": "VERIFIED",
                "files_verified": len(m.get("artifacts", m.get("streams", {}))),
                "export_available": True,
            }
        return {
            "run_id": run_id,
            "schema": version,
            "status": "VERIFIED",
            "artifacts": [
                {k: r[k] for k in ("artifact_id", "sha256", "size")}
                for r in self.store.artifact_rows(run_id)
                if r["artifact_id"] in VISIBLE_FILES
            ],
        }

    def export(self, run_id):
        run, m, _, stream = self.checked(run_id)
        started = time.monotonic()
        kpis = m.get("kpi") or {}
        if not kpis:
            for filename in (
                "raw/routing-kpi.json",
                "raw/kpi.json",
                "routing-kpi.json",
                "kpi.json",
            ):
                p = child(run, filename)
                if p.is_file():
                    kpis = read(p)
                    if isinstance(kpis, list):
                        kpis = kpis[0] if kpis else {}
                    break
        report = {
            k: v for k, v in kpis.items() if isinstance(v, (int, float)) and not isinstance(v, bool)
        }

        def encoded(value):
            return (
                json.dumps(value, ensure_ascii=False, allow_nan=False, indent=2) + "\n"
            ).encode()

        data = {
            "manifest.json": encoded(public_manifest(m)),
            "kpi.json": encoded(report),
            "provenance.json": encoded(
                {
                    "mode": "RECORDED REPLAY",
                    "network_sha256": m.get("network_sha256"),
                    "seed": m.get("seed"),
                    "source_run": m["run_id"],
                    "units": {
                        "_s": "seconds",
                        "_person_s": "person-seconds",
                        "_mps": "metres/second",
                        "_m": "metres",
                    },
                }
            ),
        }
        csv_buffer = io.StringIO()
        cw = csv.writer(csv_buffer)
        cw.writerow(["metric", "value"])
        cw.writerows(sorted(report.items()))
        data["kpi.csv"] = csv_buffer.getvalue().encode()
        parquet = io.BytesIO()
        pq.write_table(
            pa.table({"metric": list(report), "value": [float(v) for v in report.values()]}),
            parquet,
        )
        data["kpi.parquet"] = parquet.getvalue()
        for rel in ("raw/group-kpis.json", "group-kpis.json"):
            p = child(run, rel)
            if p.is_file():
                filtered = read(p)["groups"]
                filtered = [
                    {
                        key: value
                        for key, value in row.items()
                        if key == "group" or isinstance(value, (int, float))
                    }
                    for row in filtered
                ]
                data["group-fairness.json"] = encoded(filtered)
                break
        if stream == "events.jsonl":
            p = child(run, stream)
            if p.stat().st_size > RUN_LIMIT:
                raise ServiceError("EXPORT_STREAM_LIMIT", 409)
            decisions = [
                clean_event(row)
                for row in lines(p)
                if row["kind"]
                in (
                    "dpla_state",
                    "controller_decision",
                    "safety_event",
                    "routing_recommendation",
                    "kpi_summary",
                )
            ]
        else:
            decisions, _, _ = self.legacy(run_id, m, child(run, stream), 0, 1000, None, None, None)
        data["decisions.jsonl"] = b"".join(
            encoded(row).replace(b"\n", b"") + b"\n" for row in decisions
        )
        if (
            sum(map(len, data.values())) > self.s.max_export_bytes
            or time.monotonic() - started > 15
        ):
            raise ServiceError("EXPORT_BUDGET_EXCEEDED", 409)
        data["SHA256SUMS.json"] = encoded(
            {k: hashlib.sha256(v).hexdigest() for k, v in data.items()}
        )
        buffer = io.BytesIO()
        with ZipFile(buffer, "w", ZIP_DEFLATED) as z:
            for name, body in data.items():
                z.writestr(name, body)
        archive = buffer.getvalue()
        return archive, hashlib.sha256(archive).hexdigest()

    def download(self, run_id, artifact_id):
        safe_types = {
            "kpi": "application/json",
            "kpi-routing": "application/json",
            "kpi-fixture": "application/json",
            "group-kpis": "application/json",
            "kpi-parquet": "application/vnd.apache.parquet",
            "network-series": "text/csv",
        }
        if artifact_id not in safe_types or run_id in ARCHIVE_IDS:
            raise ServiceError("ARTIFACT_NOT_FOUND", 404)
        run, _, _, _ = self.checked(run_id)
        rows = self.store.artifact_rows(run_id)
        registered = next((row for row in rows if row["artifact_id"] == artifact_id), None)
        if registered is None:
            raise ServiceError("ARTIFACT_NOT_FOUND", 404)
        path = child(run, registered["relative_path"])
        if registered["size"] > self.s.max_export_bytes:
            raise ServiceError("ARTIFACT_TOO_LARGE", 409)
        body = path.read_bytes()
        actual = hashlib.sha256(body).hexdigest()
        if actual != registered["sha256"]:
            raise ServiceError("ARTIFACT_CHECKSUM_MISMATCH", 409)
        return Response(
            body, media_type=safe_types[artifact_id], headers={"X-Artifact-SHA256": actual}
        )

    def latest_lane(self, run_id):
        run, m, _, _ = self.checked(run_id)
        if m.get("network_version") != "dpla-lab-v1":
            return None
        for rel in ("raw/lane-timeline.jsonl", "lane-timeline.jsonl"):
            path = child(run, rel)
            if path.is_file():
                return dpla_record(last_event(path))
        return None


def dpla_record(row):
    actual = row.get("actual") or {}
    flows = actual.get("flows") or [None] * 7
    abort = row.get("abort_reason")
    reason = row.get("reason") or abort
    if reason and not re.fullmatch(r"[A-Z0-9_]{1,100}", reason):
        reason = "SIMULATION_OR_ADAPTER_FAILURE" if abort else "RESEARCH_TRACE"
    return {
        "lane_id": row.get("lane_id"),
        "observed": bool(actual),
        "sim_time_s": row.get("time_s"),
        "state": row.get("actual_state"),
        "actual_permissions": row.get("actual_permissions_after") if actual else None,
        "proposed_state": row.get("proposed_state"),
        "trigger_met": row.get("trigger_met"),
        "warning_remaining_s": row.get("warning_remaining_s"),
        "vc_source": row.get("forecast_source"),
        "predicted_v_c": row.get("predicted_v_c"),
        "person_flow_ratio": flows[6],
        "policy_version": row.get("policy_version"),
        "reason": reason,
        "safety_status": "FAIL_STOP"
        if row.get("abort_reason")
        else "OBSERVED"
        if actual
        else "UNKNOWN",
    }
