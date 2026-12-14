"""Offline run lifecycle. The existing simulation engine owns the single SUMO clock."""

import os
import time
from dataclasses import dataclass

import psutil

from scripts import run_phase03e1 as routing
from scripts import run_phase03e2 as departure
from scripts import run_phase03f2 as fixture
from scripts.run_signal_experiment import plan_load
from services.ai_engine.advanced_inference import verify_registry
from services.dpla.network import PLAN as FIXTURE_PLAN
from services.signal_control.controller import SignalController
from services.simulation import engine
from services.simulation.demand import write_demand
from services.unified.catalog import BLOCKED, CATALOG, FIXTURE, V2, states
from services.unified.common import (
    FORECAST_DATA,
    FORECAST_MODELS,
    PLAN,
    V2_NETWORK,
    read,
    safe_id,
    sha256,
    verify_files,
    write,
)
from services.unified.contracts import EventStore
from services.unified.publish import kpi_data, publish

REFERENCE_SHA256 = "cdc0a384a6f2788121a09384cedac62c6ed038518491e5472466611bdc0448ac"
TERMINAL = {"COMPLETED", "CANCELLED", "FAILED", "BLOCKED"}


class RunCancelled(Exception):
    pass


class Blocked(Exception):
    pass


@dataclass(frozen=True)
class Request:
    run_id: str
    scenario: str
    network: str
    seed: int
    load: str
    forecast: str = "off"
    model_id: str | None = None
    fault: str | None = None


def replace_json(path, value):
    tmp = path.with_suffix(".tmp")
    write(tmp, value)
    for attempt in range(8):
        try:
            os.replace(tmp, path)
            return
        except PermissionError:
            if attempt == 7:
                raise
            time.sleep(0.02)


def snapshot(path):
    if (path / "unified-manifest.json").is_file():
        return read(path / "unified-manifest.json")
    return read(path / "status.json")


def cancel(path):
    current = snapshot(path)
    if current["status"] in TERMINAL:
        return {"run_id": current["run_id"], "accepted": False, "status": current["status"]}
    (path / "cancel.request").touch(exist_ok=True)
    return {"run_id": current["run_id"], "accepted": True, "status": "CANCEL_REQUESTED"}


def validate(req, plan, bundle, reference):
    if req.scenario in BLOCKED:
        raise Blocked("SCENARIO_BLOCKED")
    spec = CATALOG.get(req.scenario)
    if spec is None or spec.network != req.network:
        raise Blocked("NETWORK_SCENARIO_MISMATCH")
    if req.forecast not in ("off", "h5", "h15") or (
        req.forecast != "off" and spec.routing != "closed-minute-router"
    ):
        raise Blocked("FORECAST_SCENARIO_MISMATCH")
    if type(req.seed) is not int or not 0 <= req.seed < 2**31:
        raise Blocked("INVALID_SEED")
    if req.load not in (("low", "peak", "surge") if req.network == FIXTURE else ("low", "pilot")):
        raise Blocked("UNREGISTERED_LOAD")
    expected = plan["dpla_lab_sha256" if req.network == FIXTURE else "van_thanh_sha256"]
    if not (bundle / "network.net.xml").is_file():
        raise Blocked("NETWORK_ARTIFACT_MISSING")
    if sha256(bundle / "network.net.xml") != expected:
        raise Blocked("NETWORK_HASH_MISMATCH")
    if req.model_id is not None and (
        req.forecast == "off" or req.model_id != plan["pinned_forecast_registry"]
    ):
        raise Blocked("INVALID_MODEL_VERSION")
    if req.forecast != "off":
        try:
            model = verify_registry(FORECAST_MODELS, plan["pinned_forecast_registry"])
            verify_files(FORECAST_MODELS, model["artifact_manifest"])
            metadata_path = FORECAST_DATA / "dataset.json"
            dataset = read(metadata_path)
            if (
                model["data_version"] != dataset["dataset_version"]
                or model["graph_sha256"] != expected
                or model["dataset_metadata_sha256"] != sha256(metadata_path)
            ):
                raise ValueError("DATASET_VERSION_MISMATCH")
        except (KeyError, ValueError, OSError) as exc:
            raise Blocked("FORECAST_REGISTRY_UNAVAILABLE") from exc
    if spec.departure == "D3" and (
        reference is None or not reference.is_file() or sha256(reference) != REFERENCE_SHA256
    ):
        raise Blocked("DEPARTURE_REFERENCE_UNAVAILABLE")
    if req.fault and (req.scenario != "S3-FIXTURE" or req.fault != "controller_exception"):
        raise Blocked("FAULT_NOT_ADMITTED")
    return spec, expected


def execute(req, target, bundle, reference, plan, checkpoint):
    if req.network == FIXTURE:
        old = read(FIXTURE_PLAN)
        options = fixture.selected_options(old, load=req.load)
        if req.fault:
            options["fault"] = req.fault
        return fixture.run_one(
            bundle, target / "raw", old, req.scenario, req.seed, options, checkpoint=checkpoint
        )
    load = 48 if req.load == "low" else 120
    if req.scenario in ("S0", "S1-SINGLE"):
        controller = None
        if req.scenario == "S1-SINGLE":
            signal_plan, site, _ = plan_load(bundle)
            controller = SignalController(site, signal_plan, "pressure")
        try:
            return engine.run(
                bundle,
                target,
                "raw",
                "afternoon",
                load,
                req.seed,
                4500,
                120,
                30,
                control=controller,
                checkpoint=checkpoint,
            )
        except Exception:
            if (target / "raw/manifest.json").is_file():
                return read(target / "raw/manifest.json")
            raise
    if req.scenario == "S2-DEPARTURE-PILOT":
        old = read(departure.PLAN)
        graph = routing.load_graph(bundle, V2, old)
        frozen = departure.reference(reference, graph, old)
        departure.original(target / "cohort", bundle, V2, old, load, req.seed)
        p, c = old["arms"]["D3"]
        return departure.one(
            target / "raw",
            bundle,
            graph,
            old,
            target / "cohort/original.rou.xml",
            "03g-integration",
            req.seed,
            load,
            "D3",
            p,
            c,
            frozen,
            checkpoint=checkpoint,
        )
    old = read(routing.PLAN)
    graph = routing.load_graph(bundle, V2, old)
    (target / "cohort").mkdir()
    write_demand(bundle / "network.net.xml", target / "cohort", "afternoon", load, req.seed)
    h = 900 if req.forecast == "h15" else 300
    old = old | {"policy": old["policy"] | {"horizon_s": h}}
    case = {
        "seed": req.seed,
        "profile": "afternoon",
        "load": load,
        "cutoff": 4500,
        "phase03g_protocol_sha256": sha256(PLAN),
    }
    arm = ("R2" if req.forecast == "off" else "R3", 0.75, 0.5)
    return routing.one(
        bundle, target / "cohort", target / "raw", graph, old, case, arm, checkpoint=checkpoint
    )


def index(path):
    return {
        p.relative_to(path).as_posix(): sha256(p)
        for p in sorted(path.rglob("*"))
        if p.is_file()
        and p.relative_to(path).as_posix() not in {"unified-manifest.json", "cancel.request"}
    }


def verify(path):
    m = read(path / "unified-manifest.json")
    if m["schema_version"] != 1 or m["status"] not in TERMINAL or m["run_id"] != path.name:
        raise ValueError("UNIFIED_MANIFEST_IDENTITY_MISMATCH")
    if m["artifacts"] != index(path):
        raise ValueError("UNIFIED_ARTIFACT_CHECKSUM_OR_FILESET_MISMATCH")
    return m


def live(req, root, fixture_network=None, reference=None, *, observer=None, cancel_path=None):
    target = root / safe_id(req.run_id)
    target.mkdir(parents=True, exist_ok=False)
    plan = read(PLAN)
    status = {
        "schema_version": 1,
        "run_id": req.run_id,
        "scenario_id": req.scenario,
        "mode": "LIVE SIMULATION",
        "network_version": req.network,
        "network_sha256": None,
        "status": "VALIDATING",
        "sim_time_s": None,
        "error_code": None,
        "seed": req.seed,
        "load": req.load,
        "scenario_config_sha256": sha256(PLAN),
        "modules": {},
    }
    replace_json(target / "status.json", status)
    bundle = V2_NETWORK if req.network == V2 else fixture_network
    quality = "PROVISIONAL" if req.network == V2 else "SYNTHETIC"
    store = EventStore(target / "events.jsonl", req.run_id, req.scenario, None, quality)
    start = time.perf_counter()
    process = psutil.Process()
    before_cpu = sum(process.cpu_times()[:2])
    peak_python = process.memory_info().rss
    first_checkpoint = None
    last = 0
    cancelled = False

    def checkpoint(second):
        nonlocal last, cancelled, peak_python, first_checkpoint
        if second != last + 1:
            raise RuntimeError("NON_MONOTONIC_SIMULATION_CLOCK")
        last = second
        if first_checkpoint is None:
            first_checkpoint = time.perf_counter() - start
        if second % 30 == 0 or second == 1:
            peak_python = max(peak_python, process.memory_info().rss)
            status["sim_time_s"] = second
            replace_json(target / "status.json", status)
            store.emit("simulation_status", {"status": "RUNNING", "mode": status["mode"]}, second)
        if (cancel_path or target / "cancel.request").exists():
            cancelled = True
            raise RunCancelled("OPERATOR_CANCELLED_AT_CONFIRMED_STEP")

    raw = {}
    try:
        if bundle is None and req.scenario not in BLOCKED:
            raise Blocked("FIXTURE_BUNDLE_REQUIRED")
        spec, network_hash = validate(req, plan, bundle, reference)
        store.network_sha256 = status["network_sha256"] = network_hash
        store.policy = (
            read(FIXTURE_PLAN)["primary"]["dpla_policy"] if spec.dpla != "DISABLED" else spec.signal
        )
        status["modules"] = states(spec, req.forecast)
        crs = "synthetic local metres" if req.network == FIXTURE else "SUMO projected local metres"
        store.emit("network_metadata", {"network_version": req.network, "coordinate_system": crs})
        store.emit("run_manifest", {"seed": req.seed, "scenario_config_sha256": sha256(PLAN)})
        if observer is not None:
            observer.prepare(target, req, network_hash, quality, store.policy, bundle, plan)
            checkpoint.observe = observer.observe
        status["status"] = "RUNNING"
        replace_json(target / "status.json", status)
        if (cancel_path or target / "cancel.request").exists():
            cancelled = True
            raise RunCancelled("OPERATOR_CANCELLED_BEFORE_START")
        raw = execute(req, target, bundle, reference, plan, checkpoint)
        if str(raw.get("status")).upper() != "COMPLETED":
            code = raw.get("error") or next(iter(raw.get("errors", [])), "ADAPTER_FAILED")
            raise RuntimeError(str(code))
        publish(target / "raw", store, raw, bundle, plan)
        status["status"] = "COMPLETED"
    except Blocked as exc:
        status.update(status="BLOCKED", error_code=str(exc))
    except Exception as exc:
        honored = cancelled and "OPERATOR_CANCELLED" in str(exc)
        status.update(
            status="CANCELLED" if honored else "FAILED",
            error_code="OPERATOR_CANCELLED" if honored else "SIMULATION_OR_ADAPTER_FAILURE",
            diagnostic=str(exc).splitlines()[0][:240],
        )
        store.emit(
            "safety_event",
            {"code": status["error_code"], "failed_closed": True, "verified_s": last or None},
            last or None,
            quality="UNAVAILABLE",
            error=status["error_code"],
        )
    status["sim_time_s"] = last or None
    store.emit(
        "simulation_status",
        {"status": status["status"], "mode": status["mode"]},
        last or None,
        error=status["error_code"],
    )
    status.update(
        {
            "raw_manifest": "raw/manifest.json"
            if (target / "raw/manifest.json").is_file()
            else None,
            "model_version": raw.get("model_version"),
            "policy_version": store.policy,
            "demand_sha256": raw.get("applied_demand_sha256")
            or raw.get("demand_sha256")
            or (raw.get("input_sha256") or {}).get("demand.rou.xml"),
            "clock_owner": "phase03f2 SUMO adapter"
            if req.network == FIXTURE
            else "simulation.engine.drive",
            "kpi": raw.get("kpi") if status["status"] == "COMPLETED" else None,
            "benchmarks": {
                "wall_s": time.perf_counter() - start,
                "first_confirmed_step_wall_s": first_checkpoint,
                "python_sampled_peak_rss_bytes": peak_python,
                "python_cpu_s": sum(process.cpu_times()[:2]) - before_cpu,
            },
            "code": engine.git_state(),
        }
    )
    if status["status"] == "COMPLETED":
        status["kpi"] = kpi_data(target / "raw", raw)
    if observer is not None:
        try:
            observer.finish(status)
        except (OSError, ValueError, TypeError):
            status["domain_stream"] = {"enabled": True, "failed": True}
    replace_json(target / "status.json", status)
    manifest = status | {"artifacts": index(target)}
    write(target / "unified-manifest.json", manifest)
    return manifest


def export(path, destination):
    import zipfile

    m = verify(path)
    with zipfile.ZipFile(destination, "x", zipfile.ZIP_DEFLATED) as archive:
        for name in ["unified-manifest.json", *m["artifacts"]]:
            archive.write(path / name, name)
    with zipfile.ZipFile(destination) as archive:
        if archive.testzip() is not None:
            raise ValueError("EXPORT_CRC_MISMATCH")
    return {"archive": str(destination), "sha256": sha256(destination)}
