"""Phase 03F.1 research simulation and verifiable evidence CLI."""

import argparse
import csv
import hashlib
import json
import sys
import tempfile
import time
from collections import Counter
from dataclasses import asdict, replace
from decimal import Decimal
from pathlib import Path
from statistics import median

import psutil

from scripts.phase03f1_fixtures import alter, cases, make_claim
from scripts.phase03f1_history import historic
from services.cms.contracts import citizen_contract, dashboard_contract
from services.cms.domain import CAPACITY_MODES, CONTEXTS, RESPONSES
from services.cms.engine import evaluate
from services.cms.lifecycle import TripSession
from services.cms.person_delay import quantile
from services.cms.policy import PLAN_PATH, REFERENCE, VARIANTS, Registry, display, threshold


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def json_text(value):
    return json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False) + "\n"


def output_json(path, value):
    path.write_text(json_text(value), encoding="utf-8", newline="\n")


def output_csv(path, records):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)


def fmt_rate(count, denom):
    return count / denom if denom else None


def fixture_results(samples, registry, clock):
    results, decisions, audits, sensitivity = [], [], [], []
    for trip, claims, condition, p0_truth in samples:
        baseline = evaluate(trip, claims, registry, clock)
        decisions.append(baseline)
        level = "P0" if baseline["emergency_reference"] else baseline["reference_threshold"]
        band = {"P0": "P0-P2", "P1": "P0-P2", "P2": "P0-P2", "P3": "P3-P4", "P4": "P3-P4"}
        record = {
            "trip_id": trip.trip_id,
            "scenario": trip.scenario_id,
            "data_class": "SYNTHETIC",
            "mode": trip.travel_mode,
            "context": trip.context,
            "response": trip.response,
            "schedule": "fixed" if trip.response == "fixed_schedule" else "flexible",
            "consent": trip.consent,
            "fixture_condition": condition,
            "p0_truth": p0_truth,
            "p0_expected_visible": p0_truth and trip.consent == "OPTED_IN",
            "p0_observed": baseline["emergency_reference"],
            "status": baseline["status"],
            "raw_score": baseline["raw_score"],
            "threshold": baseline["reference_threshold"],
            "context_level": baseline["context_level"],
            "research_priority_band": band.get(level, "unclassified"),
            "threshold_context_difference": "THRESHOLD_CONTEXT_DIFFER"
            in baseline["explanation_codes"],
            "context_unresolved": "CONTEXT_UNRESOLVED" in baseline["explanation_codes"],
            "missing_count": len(baseline["missing_components"]),
            "conflicts_count": len(baseline["conflicts"]),
            **baseline["variant_levels"],
        }
        results.append(record)
        for variant in VARIANTS:
            audits.append(
                {
                    "trip_id": trip.trip_id,
                    "variant": variant,
                    "context": trip.context,
                    "result": baseline["variant_levels"][variant],
                    "status": baseline["status"],
                    "data_class": "SYNTHETIC",
                }
            )
        for version in registry.policies:
            value = evaluate(replace(trip, policy_version=version), claims, registry, clock)
            current, original = value["raw_score"], baseline["raw_score"]
            sensitivity.append(
                {
                    "trip_id": trip.trip_id,
                    "policy": version,
                    "schedule": record["schedule"],
                    "response": trip.response,
                    "status": value["status"],
                    "threshold": value["reference_threshold"],
                    "score_delta_vs_reference": float(Decimal(current) - Decimal(original))
                    if current is not None and original is not None
                    else None,
                    "reference_threshold": original and baseline["reference_threshold"],
                }
            )
    return results, decisions, audits, sensitivity


def fairness(rows):
    groups = {"all/all": rows}
    for key in (
        "mode",
        "schedule",
        "consent",
        "fixture_condition",
        "p0_truth",
        "research_priority_band",
    ):
        for row in rows:
            groups.setdefault(f"{key}/{row[key]}", []).append(row)
    output = []
    for group, members in sorted(groups.items()):
        n = len(members)
        exact = sum(x["raw_score"] is not None for x in members)
        eligible = sum(x["p0_expected_visible"] for x in members)
        false = sum(x["p0_observed"] and not x["p0_expected_visible"] for x in members)
        missed = sum(not x["p0_observed"] and x["p0_expected_visible"] for x in members)
        overlap = [
            x for x in members if x["threshold"] and x["context_level"] and not x["p0_observed"]
        ]
        conflicts = sum(x["threshold_context_difference"] for x in overlap)
        output.append(
            {
                "group": group,
                "n": n,
                "score_available": exact,
                "score_abstention_rate": 1 - exact / n,
                "threshold_context_comparable": len(overlap),
                "threshold_context_conflicts": conflicts,
                "threshold_context_conflict_rate": fmt_rate(conflicts, len(overlap)),
                "context_unresolved": sum(x["context_unresolved"] for x in members),
                "claim_conflict_rows": sum(x["conflicts_count"] > 0 for x in members),
                "p0_truth_visible_candidates": eligible,
                "p0_false_eligible": false,
                "p0_missed_or_abstained": missed,
                **{
                    f"{v}_abstention_rate": sum(x[v] is None for x in members) / n for v in VARIANTS
                },
                "status": "DESCRIPTIVE_ONLY",
            }
        )
    return output


def sensitivity_summary(rows):
    grouped = {}
    for row in rows:
        for label in ("all", row["response"]):
            grouped.setdefault((row["policy"], label), []).append(row)
    out = []
    for (policy, label), members in sorted(grouped.items()):
        paired = [x for x in members if x["score_delta_vs_reference"] is not None]
        gained = sum(
            x["threshold"] is not None and x["reference_threshold"] is None for x in members
        )
        out.append(
            {
                "policy": policy,
                "response": label,
                "n": len(members),
                "score_available": sum(x["threshold"] is not None for x in members),
                "new_score_available": gained,
                "exact_paired": len(paired),
                "changed_threshold": sum(
                    x["threshold"] != x["reference_threshold"] for x in paired
                ),
                "median_delta": median([x["score_delta_vs_reference"] for x in paired])
                if paired
                else None,
            }
        )
    return out


def experiment_a(registry):
    scores = ("0", "29.99", "29.999", "30", "49.99", "50", "69.99", "69.999", "70", "100")
    expected = ("P4", "P4", "P4", "P3", "P3", "P2", "P2", "P2", "P1", "P1")
    records = [
        {
            "raw_score": score,
            "display_score": display(Decimal(score)),
            "expected": ground_truth,
            "actual": threshold(score, registry.thresholds),
        }
        for score, ground_truth in zip(scores, expected, strict=True)
    ]
    if any(x["actual"] != x["expected"] for x in records):
        raise ValueError("threshold_reference_check_failed")
    return records


def run(out, source, plan_path):
    registry = Registry.load(plan_path)
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    samples = cases(plan, registry.capacity)
    clock = plan["fixture"]["clock_s"]
    history, pairs, provenance = historic(source, plan, registry.capacity)
    results, decisions, audit, weights = fixture_results(samples, registry, clock)
    fairness_rows = fairness(results)
    out.mkdir(parents=True)
    for name, records in (
        ("A-threshold", experiment_a(registry)),
        ("B-cases", results),
        ("B-policy-variants", audit),
        ("C-weight-sensitivity", weights),
        ("C-weight-summary", sensitivity_summary(weights)),
        ("D-fairness", fairness_rows),
        ("E-historical-kpis", history),
        ("E-paired-harms", pairs),
    ):
        output_csv(out / f"{name}.csv", records)
    output_json(
        out / "fixture-inputs.json",
        {
            "schema_version": 1,
            "data_class": "SYNTHETIC",
            "seed": plan["fixture"]["seed"],
            "evaluation_s": clock,
            "cases": [
                {
                    "trip": asdict(trip),
                    "claims": [asdict(c) for c in claims],
                    "condition": condition,
                    "p0_truth": truth,
                }
                for trip, claims, condition, truth in samples
            ],
        },
    )
    output_json(out / "fixture-traces.json", {"data_class": "SYNTHETIC", "decisions": decisions})
    output_json(out / "historical-provenance.json", provenance)
    visible = next(d for d in decisions if d["status"] == "SCORE_AVAILABLE")
    example = citizen_contract(visible)
    output_json(out / "citizen-contract-example.json", example)
    output_json(out / "citizen-guest-example.json", citizen_contract())
    output_json(
        out / "dashboard-contract-example.json",
        dashboard_contract(
            "syn-scenario-cms-fixture",
            REFERENCE,
            decisions,
            next(
                row
                for row in history
                if row["group"] == "all"
                and row["setting"] == "S0"
                and row["occupancy_assumption"] == "base"
            ),
            fairness_rows,
        ),
    )
    summary = {
        "schema_version": 1,
        "purpose": "RESEARCH_SIMULATION",
        "plan_sha256": digest(plan_path),
        "fixture_cases": len(samples),
        "history_sources": len(provenance),
        "historical_kpi_rows": len(history),
        "paired_rows": len(pairs),
        "fixture_status_counts": dict(Counter(r["status"] for r in results)),
        "files": {file.name: digest(file) for file in sorted(out.iterdir())},
    }
    output_json(out / "manifest.json", summary)
    return summary


def verify_evidence(folder):
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    if manifest.get("purpose") != "RESEARCH_SIMULATION" or manifest.get("schema_version") != 1:
        raise ValueError("unsupported_scientific_manifest")
    if {p.name for p in folder.iterdir() if p.is_file()} != {"manifest.json", *manifest["files"]}:
        raise ValueError("unexpected_evidence_files")
    for relative, expected in manifest["files"].items():
        file = (folder / relative).resolve()
        if file.parent != folder.resolve() or digest(file) != expected:
            raise ValueError(f"scientific_evidence_checksum_mismatch:{relative}")
    return manifest


def demo(args, registry, plan):
    samples = cases(plan, registry.capacity)
    at_s = plan["fixture"]["clock_s"]
    if not 0 <= args.case < len(samples):
        raise ValueError("unknown_synthetic_case")
    trip, claims, _, _ = samples[args.case]
    trip = replace(trip, policy_version=args.policy, status="CREATED")
    if args.context:
        trip = replace(trip, context=args.context)
    if args.mode:
        trip = replace(trip, travel_mode=args.mode, vehicle_class=args.mode)
        claims = [c for c in claims if c.kind != "emergency_duty"]
    if args.response:
        trip = replace(trip, response=args.response)
    if args.occupancy is not None:
        cap = registry.capacity.get(trip.vehicle_class)
        if cap is None or not 0 <= args.occupancy <= cap:
            raise ValueError("occupancy_outside_fixture_vehicle")
        trip = replace(trip, occupancy=args.occupancy)
        claims = [c for c in claims if c.kind != "occupancy"] + [
            make_claim(trip, "occupancy", args.occupancy, at_s, suffix="demo")
        ]
    overrides = {
        "mode": args.mode,
        "response": args.response,
        "urgency": args.urgency,
        "accessibility": {"yes": True, "no": False}.get(args.accessibility),
    }
    for kind, value in overrides.items():
        if value is not None:
            claims = [c for c in claims if c.kind != kind] + [
                make_claim(trip, kind, value, at_s, suffix="demo")
            ]
    if args.claim_state:
        claims = alter(claims, args.claim_kind, args.claim_state, at_s)
    session = TripSession(trip, claims, registry)
    session.activate(at_s)
    result = {
        "purpose": "RESEARCH_SIMULATION",
        "mode": "FRESH_EVALUATION",
        "initial": session.read(at_s),
    }
    if args.appeal_occupancy is not None:
        result["appeal"] = session.correct(
            make_claim(
                trip,
                "occupancy",
                args.appeal_occupancy,
                at_s + 1,
                issuer="mock-review",
                suffix="appeal",
            ),
            at_s + 1,
        )
    if args.revoke:
        result["after_withdrawal"] = session.close("REVOKED", at_s + 2)
    if args.expire:
        result["after_expiration"] = session.read(trip.expires_s)
    if args.export:
        with args.export.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(json_text(result))
    return result


def benchmark(registry, plan, evidence):
    samples = cases(plan, registry.capacity)
    clock = plan["fixture"]["clock_s"]
    process = psutil.Process()
    start_rss = process.memory_info().rss
    peak = start_rss
    samples_ms = []
    started = time.perf_counter()
    decisions = []
    for trip, claims, _, _ in samples:
        tick = time.perf_counter_ns()
        decisions.append(evaluate(trip, claims, registry, clock))
        samples_ms.append((time.perf_counter_ns() - tick) / 1e6)
        if len(decisions) % 30 == 0:
            peak = max(peak, process.memory_info().rss)
    seconds = time.perf_counter() - started
    started = time.perf_counter()
    artifact_size = len(json_text(decisions).encode("utf-8"))
    serialization_s = time.perf_counter() - started
    started = time.perf_counter()
    verify_evidence(evidence)
    replay_s = time.perf_counter() - started
    return {
        "n": len(samples),
        "evaluation_p50_ms": median(samples_ms),
        "evaluation_p95_ms": quantile(samples_ms, 0.95),
        "batch_wall_s": seconds,
        "batch_throughput_per_s": len(samples) / seconds,
        "start_rss_bytes": start_rss,
        "sampled_peak_rss_bytes": peak,
        "serialization_s": serialization_s,
        "decision_artifact_bytes": artifact_size,
        "recorded_checksum_replay_s": replay_s,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", type=Path, default=PLAN_PATH)
    sub = parser.add_subparsers(dest="command", required=True)
    for action in ("run", "rebuild"):
        command = sub.add_parser(action)
        command.add_argument("historical_source", type=Path)
        command.add_argument("evidence", type=Path)
    for action in ("verify", "benchmark"):
        command = sub.add_parser(action)
        command.add_argument("evidence", type=Path)
        if action == "benchmark":
            command.add_argument("output", type=Path)
    compare = sub.add_parser("delay")
    compare.add_argument("evidence", type=Path)
    show = sub.add_parser("demo")
    show.add_argument("--case", type=int, default=1)
    show.add_argument("--policy", default=REFERENCE)
    show.add_argument("--occupancy", type=int)
    show.add_argument("--mode", choices=CAPACITY_MODES)
    show.add_argument("--context", choices=CONTEXTS)
    show.add_argument("--response", choices=RESPONSES)
    show.add_argument("--urgency", choices=("routine", "scheduled_care", "emergency_transport"))
    show.add_argument("--accessibility", choices=("yes", "no"))
    show.add_argument(
        "--claim-kind",
        default="occupancy",
        choices=("occupancy", "urgency", "mode", "accessibility", "response", "emergency_duty"),
    )
    show.add_argument(
        "--claim-state", choices=("missing", "expired", "unverified", "revoked", "conflicting")
    )
    show.add_argument("--appeal-occupancy", type=int)
    show.add_argument("--revoke", action="store_true")
    show.add_argument("--expire", action="store_true")
    show.add_argument("--export", type=Path)
    args = parser.parse_args()
    if args.command == "run":
        result = run(args.evidence, args.historical_source, args.plan)
    elif args.command == "rebuild":
        recorded = verify_evidence(args.evidence)
        with tempfile.TemporaryDirectory(dir=args.evidence.parent) as temporary:
            result = run(Path(temporary) / "rebuild", args.historical_source, args.plan)
        if recorded != result:
            raise ValueError("scientific_rebuild_mismatch")
        result = {"status": "PASS", "mode": "FRESH_REBUILD", "files_matched": len(result["files"])}
    elif args.command == "verify":
        result = {
            "status": "PASS",
            "mode": "RECORDED_CHECKSUM_REPLAY",
            **verify_evidence(args.evidence),
        }
    elif args.command == "delay":
        verify_evidence(args.evidence)
        with (args.evidence / "E-paired-harms.csv").open(encoding="utf-8", newline="") as stream:
            result = {
                "mode": "RECORDED_COMPARISON",
                "pairs": [r for r in csv.DictReader(stream) if r["group"] == "all"],
            }
    else:
        registry = Registry.load(args.plan)
        plan = json.loads(args.plan.read_text(encoding="utf-8"))
        if args.command == "demo":
            result = demo(args, registry, plan)
        else:
            result = benchmark(registry, plan, args.evidence)
            output_json(args.output, result)
    print(json_text(result))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
