"""Run a bounded, registered synthetic batch; retain rejected runs in a separate ledger."""

import argparse
import json
import re
import shutil
from pathlib import Path

import psutil

from scripts.prepare_network import sha256
from scripts.run_smoke import ROOT, write_json
from services.simulation.engine import run

PLAN = ROOT / "simulation/configs/phase03ab-pilot.json"
LEVELS = {500, 1000, 2500, 5000}


def validate_plan(plan: dict) -> None:
    cases = plan["cases"]
    seeds = [r[key] for r in cases for key in ("seed", "fallback_seed")]
    if (
        len(seeds) != len(set(seeds))
        or any(not isinstance(seed, int) or not 0 <= seed <= 2_147_483_647 for seed in seeds)
        or any(row["trips"] not in LEVELS for row in cases)
        or {row["split"] for row in cases} != {"train", "validation", "test"}
        or any(row["stage"] == "pilot" and row["split"] != "train" for row in cases)
        or {row["stage"] for row in cases} != {"pilot", "extension"}
    ):
        raise ValueError(
            "Invalid batch plan: unique seeds, assigned splits and bounded loads needed."
        )


def quality(manifest: dict, limits: dict) -> list[str]:
    if manifest["status"] != "completed":
        return manifest.get("errors") or ["failed run"]
    kpi = manifest["kpi"]
    reasons = []
    if kpi["completion_rate"] < limits["completion_min"]:
        reasons.append("completion below data qualification gate")
    if kpi["teleport_starts"] / kpi["scheduled_vehicles"] > limits["teleports_per_trip_max"]:
        reasons.append("teleports above data qualification gate")
    if kpi["collision_vehicle_involvements"] > limits["collision_vehicle_involvements_max"]:
        reasons.append("collisions detected")
    return reasons


def resources(output: Path, limits: dict) -> dict:
    ram = psutil.virtual_memory().available
    disk = shutil.disk_usage(output).free
    if ram < limits["min_host_ram_gib"] * 2**30 or disk < limits["min_disk_gib"] * 2**30:
        raise RuntimeError("Insufficient RAM or disk for next batch run.")
    return {"ram_available_bytes": ram, "disk_free_bytes": disk}


def log_line(path: Path, row: dict) -> None:
    with path.open("a", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps(row, sort_keys=True) + "\n")


def generate(
    bundle: Path,
    output: Path,
    plan_path: Path,
    stage: str,
    prefix: str,
    pilot_ledger: Path | None = None,
) -> dict:
    if not re.fullmatch(r"[a-z][a-z0-9-]{0,30}", prefix):
        raise ValueError("Invalid batch prefix.")
    plan = json.loads(plan_path.read_text(encoding="utf-8-sig"))
    validate_plan(plan)
    plan_digest = sha256(plan_path)
    if stage == "extension":
        if pilot_ledger is None:
            raise ValueError("Extension requires a completed pilot ledger.")
        previous = json.loads(pilot_ledger.read_text(encoding="utf-8"))
        if (
            previous["stage"] != "pilot"
            or previous["plan_sha256"] != plan_digest
            or previous["accepted"] < plan["phases"]["pilot_min_accepted"]
        ):
            raise ValueError("Pilot did not meet the declared expansion gate.")
    selected = [item for item in plan["cases"] if item["stage"] == stage]
    if not selected:
        raise ValueError(f"Unknown or empty stage: {stage}")
    event_path = output / f"{prefix}-{stage}.jsonl"
    with event_path.open("x", encoding="utf-8"):
        pass
    result_path = output / f"{prefix}-{stage}.json"
    report = {
        "stage": stage,
        "plan_sha256": plan_digest,
        "version": plan["version"],
        "network_sha256": sha256(bundle / "network.net.xml"),
        "requirements": plan["quality"],
        "attempts": [],
        "accepted": 0,
    }
    for item in selected:
        for attempt, seed in enumerate((item["seed"], item["fallback_seed"])):
            checkpoint = resources(output, plan["resource_limits"])
            run_id = f"{prefix}-{seed}"
            if (output / run_id).exists():
                raise FileExistsError(output / run_id)
            try:
                manifest = run(
                    bundle,
                    output,
                    run_id,
                    item["profile"],
                    item["trips"],
                    seed,
                    wall_limit=plan["resource_limits"]["wall_s_per_run"],
                    snapshot_limit=24,
                )
            except Exception:
                failed = output / run_id / "manifest.json"
                if not failed.is_file():
                    raise
                manifest = json.loads(failed.read_text(encoding="utf-8"))
                if manifest["status"] != "failed":
                    raise
            reasons = quality(manifest, plan["quality"])
            if manifest["status"] == "failed" and any(
                "safety limit" in reason for reason in reasons
            ):
                # Keep the rejected run, then stop sequential expansion.
                fatal_resource_limit = True
            else:
                fatal_resource_limit = False
            row = {
                **item,
                "run_id": run_id,
                "attempt": attempt + 1,
                "actual_seed": seed,
                "accepted": not reasons,
                "reasons": reasons,
                "resources_before": checkpoint,
                "kpi": manifest["kpi"],
                "steps": manifest["steps"],
                "runtime_s": manifest["runtime_seconds"],
                "bytes": manifest["output_bytes_without_manifest"],
                "manifest_sha256": sha256(output / run_id / "manifest.json"),
            }
            log_line(event_path, row)
            report["attempts"].append(row)
            report["accepted"] += int(row["accepted"])
            write_json(result_path, report)
            print(
                f"{run_id}  {stage}  {item['split']}  {item['profile']} x {item['trips']}: "
                f"{'ACCEPT' if row['accepted'] else 'REJECT'}",
                flush=True,
            )
            if fatal_resource_limit:
                raise RuntimeError("Stopped batch after simulation resource limit.")
            if row["accepted"]:
                break
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bundle", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=ROOT / "outputs")
    parser.add_argument("--prefix", default="phase03ab")
    parser.add_argument("--plan", type=Path, default=PLAN)
    parser.add_argument("--stage", choices=("pilot", "extension"), required=True)
    parser.add_argument("--pilot-ledger", type=Path)
    args = parser.parse_args()
    generate(args.bundle, args.output, args.plan, args.stage, args.prefix, args.pilot_ledger)


if __name__ == "__main__":
    main()
