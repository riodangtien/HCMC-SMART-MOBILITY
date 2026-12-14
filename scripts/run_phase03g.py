"""Research Defense Mode for offline Phase 03G live, replay and evidence."""

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

from scripts import run_phase03e1 as routing
from scripts import run_phase03e2 as departure
from scripts import run_phase03f2 as fixture
from services.unified.catalog import BLOCKED, CATALOG
from services.unified.common import V2_NETWORK, lines, read, safe_id
from services.unified.contracts import KINDS, schema
from services.unified.orchestrator import Request, cancel, export, live, snapshot, verify


def replay(path, kind=None, limit=50):
    path = path.resolve()
    if (path / "unified-manifest.json").exists():
        m = verify(path)
        events = []
        if limit:
            for row in lines(path / "events.jsonl"):
                if kind is None or row["kind"] == kind:
                    events.append(dict(row, data_source="RECORDED"))
                    if len(events) == limit:
                        break
        return {
            "mode": "RECORDED REPLAY",
            "schema_version": 1,
            "status": m["status"],
            "run_id": m["run_id"],
            "events": events,
        }
    m = read(path / "manifest.json")
    version = m.get("schema_version")
    net = m.get("network_sha256")
    if m.get("network_version") == "van-thanh-v2" and net != routing.sha256(
        V2_NETWORK / "network.net.xml"
    ):
        raise ValueError("RECORDED_NETWORK_MISMATCH")
    if version == 1 and m.get("purpose") == "SYNTHETIC_RESEARCH_SIMULATION":
        fixture.verify(path)
        streams = {"dpla_state": "lane-timeline.jsonl", "cms_research_result": "cms-trace.json"}
    elif version == 3:
        routing.verify(path)
        streams = {
            "routing_recommendation": "route-events.jsonl",
            "forecast_prediction": "routing-forecasts.jsonl",
        }
    elif version == 4:
        departure.verify(path)
        streams = {"departure_recommendation": "schedule-decisions.jsonl"}
    else:
        raise ValueError("UNSUPPORTED_RECOVERABLE_REPLAY_SCHEMA")
    selected = streams.get(kind) if kind else next(iter(streams.values()))
    count = 0
    rows = []
    if selected and (path / selected).exists():
        target = path / selected
        if target.suffix == ".json" and limit:
            from collections import Counter

            rows = [
                {"tier": tier, "count": n}
                for tier, n in Counter(
                    str(row.get("tier")) for row in read(target).values() if isinstance(row, dict)
                ).items()
            ][:limit]
        elif limit:
            for row in lines(target):
                # Historical streams remain native. Expose counts and keys; use private
                # local artifacts for evidence rather than echoing trip traces to clients.
                t = row.get("time_s")
                rows.append({"sim_time_s": t if isinstance(t, int) else None, "stream": selected})
                count += 1
                if count == limit:
                    break
    return {
        "mode": "RECORDED REPLAY",
        "archived_schema_version": version,
        "status": m["status"],
        "run_id": m["run_id"],
        "network_sha256": net,
        "verified": True,
        "native_streams": streams,
        "rows": rows,
    }


def compare(paths):
    manifests = [verify(p) for p in paths]
    if len({(m["network_sha256"], m["seed"], m["load"]) for m in manifests}) != 1 or any(
        m["status"] != "COMPLETED" for m in manifests
    ):
        raise ValueError("INCOMPARABLE_RUN_SCOPE_OR_STATUS")
    rows = []
    for path, m in zip(paths, manifests, strict=True):
        k = next(
            row["payload"] for row in lines(path / "events.jsonl") if row["kind"] == "kpi_summary"
        )
        rows.append(
            {
                "run_id": m["run_id"],
                "scenario_id": m["scenario_id"],
                "kpi": k,
                "applied_demand_sha256": m["demand_sha256"],
            }
        )
    return {
        "scope": "same network/seed/load; demand transforms and endpoints may differ",
        "network_sha256": manifests[0]["network_sha256"],
        "runs": rows,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("outputs/phase03g-live"))
    commands = parser.add_subparsers(dest="command", required=True)
    run = commands.add_parser("live")
    run.add_argument("id")
    run.add_argument("--scenario", required=True, choices=(*CATALOG, *BLOCKED))
    run.add_argument("--network", required=True, choices=("van-thanh-v2", "dpla-lab-v1"))
    run.add_argument("--seed", type=int, required=True)
    run.add_argument("--load", required=True)
    run.add_argument("--forecast", choices=("off", "h5", "h15"), default="off")
    run.add_argument("--model-id")
    run.add_argument("--fixture-network", type=Path)
    run.add_argument("--departure-reference", type=Path)
    run.add_argument("--registered-fault", choices=("controller_exception",))
    for name in ("status", "cancel", "verify"):
        commands.add_parser(name).add_argument("id")
    playback = commands.add_parser("replay")
    playback.add_argument("directory", type=Path)
    playback.add_argument("--kind", choices=KINDS)
    playback.add_argument(
        "--limit", type=int, choices=range(0, 1001), metavar="0..1000", default=25
    )
    archive = commands.add_parser("export")
    archive.add_argument("id")
    archive.add_argument("destination", type=Path)
    commands.add_parser("compare").add_argument("ids", nargs="+")
    commands.add_parser("catalog")
    commands.add_parser("schema")
    args = parser.parse_args()
    code = 0
    try:
        cmd = args.command
        if cmd == "live":
            req = Request(
                args.id,
                args.scenario,
                args.network,
                args.seed,
                args.load,
                args.forecast,
                args.model_id,
                args.registered_fault,
            )
            result = live(req, args.root.resolve(), args.fixture_network, args.departure_reference)
            code = {"COMPLETED": 0, "CANCELLED": 4, "FAILED": 2, "BLOCKED": 3}[result["status"]]
        elif cmd == "catalog":
            result = {"scenarios": {k: asdict(v) for k, v in CATALOG.items()}, "blocked": BLOCKED}
        elif cmd == "schema":
            result = schema()
        elif cmd == "replay":
            result = replay(args.directory, args.kind, args.limit)
        elif cmd == "compare":
            result = compare([args.root / safe_id(name) for name in args.ids])
        else:
            path = args.root / safe_id(args.id)
            result = (
                {"status": snapshot, "cancel": cancel, "verify": verify}[cmd](path)
                if cmd != "export"
                else export(path, args.destination)
            )
    except (OSError, KeyError, ValueError) as exc:
        result, code = {"status": "FAILED", "error_code": str(exc)}, 2
    print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))
    return code


if __name__ == "__main__":
    sys.exit(main())
