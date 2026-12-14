"""Build, run and replay the isolated SUMO DPLA research fixture."""

import argparse
import csv
import json
import sys
from collections import Counter
from pathlib import Path

from scripts.prepare_network import sha256
from scripts.run_smoke import write_json
from services.cms.person_delay import summarize
from services.dpla.adapter import simulate
from services.dpla.demand import prepare
from services.dpla.metrics import compare, encode_delays, groups, kpis, trip_metrics
from services.dpla.network import MANIFEST, NETWORK, PLAN, audit, build, geometry_record, load_json
from services.dpla.policy import Policy

ARMS = ("S0-FIXTURE", "S1-FIXTURE", "S2-FIXTURE", "S3-DPLA-OFF", "S3-FIXTURE")
CONTRASTS = (
    ("S3-FIXTURE", "S2-FIXTURE"),
    ("S3-FIXTURE", "S0-FIXTURE"),
    ("S3-FIXTURE", "S3-DPLA-OFF"),
    ("S3-DPLA-OFF", "S2-FIXTURE"),
)


def csv_write(path, rows):
    if not rows:
        return
    columns = list(dict.fromkeys(k for row in rows for k in row))
    with path.open("x", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


def selected_options(plan, case="primary", **overrides):
    return plan["primary"] | plan["sensitivity"].get(case, {}) | overrides


def run_one(network, out, plan, arm, seed, options, *, checkpoint=None):
    out.mkdir(parents=True)
    options = options.copy()
    overrides = {
        k: options[k] for k in ("activation_vc_gt", "activation_person_ratio_gte") if k in options
    }
    policy = Policy.from_plan(plan, options["dpla_policy"], overrides)
    manifest = {
        "schema_version": 1,
        "purpose": plan["scope"],
        "run_id": out.name,
        "network_version": NETWORK,
        "network_sha256": None,
        "scenario": arm,
        "seed": seed,
        "cutoff_s": plan["cutoff_s"],
        "plan_sha256": sha256(PLAN),
        "options": options,
        "policy": {
            "id": policy.policy_id,
            "off_mode": policy.off_mode,
            "settings": policy.settings,
        },
        "modules": plan["arms"][arm],
        "status": "FAILED",
    }
    try:
        geometry, topo = audit(network, policy.settings)
        manifest["network_sha256"] = geometry.network_hash
        manifest["network_manifest_sha256"] = sha256(network / MANIFEST)
        manifest["runtime_source_sha256"] = {
            file.name: sha256(file)
            for file in sorted((PLAN.parents[2] / "services/dpla").glob("*.py"))
        }
        trips, planned, cms, composition, switches = prepare(
            out,
            network,
            plan,
            options,
            seed,
            manifest["modules"],
        )
        manifest.update(
            {
                "original_demand_sha256": sha256(out / "original.rou.xml"),
                "applied_demand_sha256": sha256(out / "demand.rou.xml"),
                "composition": composition,
                "groups": groups(trips),
                "scheduled": len(trips),
                **switches,
            }
        )
        write_json(
            out / "routing-and-departure.json",
            planned
            if "routing" in manifest["modules"]
            else {
                "status": "OFF",
                "same_original_demand": True,
            },
        )
        write_json(
            out / "cms-trace.json",
            cms
            if "cms" in manifest["modules"]
            else {
                "status": "OFF",
                "scope": "fixture classes held fixed across arms for pairing",
            },
        )
        result = simulate(
            out,
            network.resolve(),
            geometry,
            topo,
            plan,
            policy,
            options,
            manifest["modules"],
            trips,
            cms,
            manifest,
            checkpoint=checkpoint,
        )
        results, delay, cost = trip_metrics(
            result, trips, planned, plan["cutoff_s"], plan, "routing" in manifest["modules"]
        )
        csv_write(out / "trips.csv", results)
        scientific_kpi = kpis(result, results, delay, result["metrics"], plan)
        scientific_kpi.pop("step_latency_p95_ms", None)
        summary = {
            "schema_version": 1,
            "scope": plan["scope"],
            "network_sha256": geometry.network_hash,
            "scenario": arm,
            "status": result["status"],
            "seed": seed,
            "cutoff_s": plan["cutoff_s"],
            "original_demand_sha256": manifest["original_demand_sha256"],
            "groups": manifest["groups"],
            "scientific_delays": encode_delays(delay, cost),
            "kpi": scientific_kpi,
        }
        write_json(out / "scientific-summary.json", summary)
        group_rows = [
            {"group": label, **summarize([delay[k] for k in ids])}
            for label, ids in sorted(manifest["groups"].items())
        ]
        write_json(out / "group-kpis.json", {"groups": group_rows, "data_class": "SIMULATED"})
        csv_write(
            out / "network-series.csv",
            [
                {
                    "time_s": t,
                    "vehicle_seconds": rec["vehicle_seconds"],
                    "vehicle_metres_proxy": rec["vehicle_metres_proxy"],
                    **{f"queue_{key}": count for key, count in rec["queue"].items()},
                    **{
                        f"occupancy_{key}": count for key, count in rec["occupancy_percent"].items()
                    },
                }
                for t, rec in result["metrics"].items()
            ],
        )
        write_json(out / "geometry.json", geometry_record(geometry))
        write_json(
            out / "unity-replay.json",
            {
                "schema_version": 1,
                "data_class": "SIMULATED",
                "run_id": out.name,
                "network_version": NETWORK,
                "network_sha256": geometry.network_hash,
                "lane_geometry_xy_m": geometry.shape_xy,
                "replay_source": "TraCI recorded snapshots",
                "frames": result["frames"],
            },
        )
        manifest.update(
            {
                "status": result["status"],
                "error": result["error"],
                "steps": result["steps"],
                "last_attempt_s": result["last_attempt_s"],
                "wall_s": result["wall_s"],
                "peak_sampled_combined_rss_bytes": result["peak_sampled_combined_rss_bytes"],
                "signals": result["controller"],
                "kpi": kpis(result, results, delay, result["metrics"], plan),
                "demand_reconciliation": {
                    "scheduled": len(trips),
                    "departed": len(result["departures"]),
                    "arrived": len(result["arrivals"]),
                    "censored": len(trips) - len(result["arrivals"]),
                    "undeparted": len(trips) - len(result["departures"]),
                    "no_vehicle_deletion_api": True,
                },
            }
        )
    except Exception as exc:
        manifest["error"] = f"{type(exc).__name__}:{exc}"
    manifest["streams"] = {
        file.relative_to(out).as_posix(): sha256(file)
        for file in sorted(out.rglob("*"))
        if file.is_file()
    }
    manifest["artifact_bytes"] = sum(p.stat().st_size for p in out.rglob("*") if p.is_file())
    write_json(out / "manifest.json", manifest)
    return manifest


def verify(run):
    manifest = load_json(run / "manifest.json")
    if manifest.get("purpose") != "SYNTHETIC_RESEARCH_SIMULATION" or (
        manifest.get("schema_version") != 1 or manifest.get("network_version") != NETWORK
    ):
        raise ValueError("run_schema_or_scope_mismatch")
    actual = {p.relative_to(run).as_posix() for p in run.rglob("*") if p.is_file()}
    if actual != {"manifest.json", *manifest["streams"]}:
        raise ValueError("unexpected_replay_file_set")
    for path, expected in manifest["streams"].items():
        resolved = (run / path).resolve()
        if not resolved.is_relative_to(run.resolve()) or sha256(resolved) != expected:
            raise ValueError(f"replay_checksum_mismatch:{path}")
    return manifest


def jsonlines(path):
    with path.open(encoding="utf-8") as file:
        yield from (json.loads(line) for line in file)


def compact(manifest):
    k = manifest.get("kpi", {})
    return {
        "run_id": manifest["run_id"],
        "status": manifest["status"],
        "error": manifest.get("error"),
        "arm": manifest["scenario"],
        "seed": manifest["seed"],
        "case": manifest["options"].get("case"),
        "scheduled": manifest.get("scheduled"),
        "completed": k.get("completed"),
        "activation_count": k.get("activation_count"),
        "activation_duration_s": k.get("activation_duration_s"),
        "return_count": k.get("return_count"),
        "fallback_count": k.get("fallback_count"),
        "activation_cancelled": k.get("activation_cancelled"),
        "vehicle_delay_s": k.get("vehicle_delay_all_lower_bound_s"),
        "person_delay_person_s": k.get("person_delay_all_lower_bound_person_s"),
        "p95_delay_s": k.get("p95_delay_completed_s"),
        "route_changes": manifest.get("route_changes"),
        "departure_changes": manifest.get("departure_changes"),
        "network_sha256": manifest["network_sha256"],
        "policy": manifest["policy"]["id"],
        "wall_s": manifest.get("wall_s"),
        "rss_bytes": manifest.get("peak_sampled_combined_rss_bytes"),
        "artifact_bytes": manifest.get("artifact_bytes"),
        "step_latency_p95_ms": k.get("step_latency_p95_ms"),
    }


def primary(network, root, plan):
    root.mkdir(parents=True)
    all_manifests, paired = [], []
    for seed in plan["evaluation_seeds"]:
        records = {}
        for arm in ARMS:
            folder = root / f"{seed}-{arm.lower()}"
            m = run_one(
                network, folder, plan, arm, seed, selected_options(plan) | {"case": "primary"}
            )
            records[arm] = folder
            all_manifests.append(compact(m))
            print(json.dumps(all_manifests[-1]), flush=True)
            write_json(root / "primary-progress.json", {"runs": all_manifests, "pairs": paired})
            if m["status"] != "COMPLETED":
                raise RuntimeError("independent_pair_stopped_after_failed_run")
        for a, b in CONTRASTS:
            left = load_json(records[b] / "scientific-summary.json")
            right = load_json(records[a] / "scientific-summary.json")
            for result in compare(left, right):
                paired.append(
                    {"seed": seed, "baseline": b, "arm": a, "contrast": f"{a} minus {b}", **result}
                )
    csv_write(root / "runs.csv", all_manifests)
    csv_write(root / "paired.csv", paired)
    return {"runs": len(all_manifests), "group_contrasts": len(paired), "status": "COMPLETED"}


def matrix(network, root, plan, mode):
    root.mkdir(parents=True)
    seed = plan["development_seeds"][0]
    runs = []
    cases = plan["sensitivity"] if mode == "sensitivity" else plan["faults"]
    for case in cases:
        options = (
            selected_options(plan, case)
            if mode == "sensitivity"
            else selected_options(plan, fault=case)
        )
        m = run_one(
            network,
            root / case.replace("_", "-"),
            plan,
            "S3-FIXTURE",
            seed,
            options | {"case": case},
        )
        k = compact(m)
        runs.append(k)
        print(json.dumps(k), flush=True)
        write_json(root / "matrix-progress.json", {"runs": runs, "mode": mode})
        if mode == "sensitivity" and m["status"] != "COMPLETED":
            break
    csv_write(root / "runs.csv", runs)
    return {"runs": len(runs), "status_counts": dict(Counter(m["status"] for m in runs))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    build_cmd = sub.add_parser("build")
    build_cmd.add_argument("network", type=Path)
    for name in ("primary", "sensitivity", "faults", "live"):
        cmd = sub.add_parser(name)
        cmd.add_argument("network", type=Path)
        cmd.add_argument("output", type=Path)
        if name == "live":
            cmd.add_argument("--arm", choices=ARMS, default="S3-FIXTURE")
            cmd.add_argument("--seed", type=int, default=94101)
            cmd.add_argument("--load", choices=("low", "peak", "surge"), default="peak")
            cmd.add_argument("--policy", choices=tuple(load_json(PLAN)["reference_options"]))
            cmd.add_argument("--fault", choices=tuple(load_json(PLAN)["faults"]))
    replay = sub.add_parser("replay")
    replay.add_argument("run", type=Path)
    replay.add_argument("--events-only", action="store_true")
    pair = sub.add_parser("compare")
    pair.add_argument("baseline", type=Path)
    pair.add_argument("arm", type=Path)
    args = parser.parse_args()
    plan = load_json(PLAN)
    if args.command == "build":
        g, audit_rows = build(args.network.resolve())
        response = {"geometry": geometry_record(g), "audited_tls": audit_rows["eligible"]}
    elif args.command == "live":
        opts = selected_options(plan, load=args.load, fault=args.fault)
        if args.policy:
            opts["dpla_policy"] = args.policy
        m = run_one(args.network.resolve(), args.output.resolve(), plan, args.arm, args.seed, opts)
        response = {"mode": "LIVE SIMULATION", **compact(m)}
    elif args.command == "primary":
        response = primary(args.network.resolve(), args.output.resolve(), plan)
    elif args.command in ("sensitivity", "faults"):
        response = matrix(args.network.resolve(), args.output.resolve(), plan, args.command)
    elif args.command == "replay":
        m = verify(args.run)
        response = {"mode": "RECORDED REPLAY", "checksum": "PASS", **compact(m)}
        if args.events_only:
            response["events"] = [
                row
                for row in jsonlines(args.run / "lane-timeline.jsonl")
                if row.get("actual_state") != row.get("previous_state") or row.get("abort_reason")
            ]
    else:
        for folder in (args.baseline, args.arm):
            verify(folder)
        response = {
            "mode": "RECORDED REPLAY",
            "groups": compare(
                load_json(args.baseline / "scientific-summary.json"),
                load_json(args.arm / "scientific-summary.json"),
            ),
        }
    print(
        json.dumps(
            response | {"scope": "SYNTHETIC RESEARCH SIMULATION"}, indent=2, ensure_ascii=False
        ),
        flush=True,
    )
    if args.command == "live" and m["status"] != "COMPLETED":
        raise SystemExit(2)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
