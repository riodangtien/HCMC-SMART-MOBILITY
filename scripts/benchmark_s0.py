"""Step up one S0 workload at a time and stop when a documented gate fails."""

import argparse
import json
import re
from pathlib import Path

from scripts.run_smoke import ROOT, write_json
from services.simulation.demand import load_inputs
from services.simulation.engine import run

GATES = {
    "minimum_completion": 0.95,
    "max_teleports_per_trip": 0.02,
    "max_runtime_s": 200,
    "max_output_mib": 200,
}


def evaluate(manifest: dict) -> list[str]:
    if manifest["status"] != "completed":
        return manifest["errors"] or ["Run failed."]
    kpi = manifest["kpi"]
    reasons = []
    if kpi["completion_rate"] < GATES["minimum_completion"]:
        reasons.append("Completion below 95%.")
    if kpi["teleport_starts"] / kpi["scheduled_vehicles"] > GATES["max_teleports_per_trip"]:
        reasons.append("Teleport starts exceed 2% of scheduled trips.")
    if kpi["collision_vehicle_involvements"]:
        reasons.append("SUMO reported collision vehicle involvements.")
    if manifest["runtime_seconds"] > GATES["max_runtime_s"]:
        reasons.append("Wall time exceeds the benchmark budget.")
    if manifest["output_bytes_without_manifest"] > GATES["max_output_mib"] * 2**20:
        reasons.append("Output exceeds the benchmark storage budget.")
    return reasons


def benchmark(bundle: Path, output_root: Path, prefix: str, profile: str, seed: int) -> dict:
    if not re.fullmatch(r"[a-z][a-z0-9-]{0,56}", prefix):
        raise ValueError("Invalid benchmark prefix.")
    loads = load_inputs()[1]["load_steps"]
    result_path = output_root / f"{prefix}-benchmark.json"
    with result_path.open("x", encoding="utf-8") as output:
        output.write("{}\n")
    report = {"profile": profile, "seed": seed, "gates": GATES, "runs": []}
    for size in loads:
        run_id = f"{prefix}-{size}"
        try:
            record = run(bundle, output_root, run_id, profile, size, seed, wall_limit=210)
        except Exception as error:
            failure_path = output_root / run_id / "manifest.json"
            if not failure_path.is_file():
                raise
            record = json.loads(failure_path.read_text(encoding="utf-8"))
            if record["status"] != "failed":
                raise
            print(f"{run_id}: {type(error).__name__}", flush=True)
        reasons = evaluate(record)
        report["runs"].append(
            {
                "run_id": run_id,
                "trips": size,
                "run_status": record["status"],
                "benchmark_status": "FAIL" if reasons else "PASS",
                "reasons": reasons,
                "steps": record["steps"],
                "runtime_seconds": record["runtime_seconds"],
                "steps_per_wall_s": record["steps_per_wall_s"],
                "output_bytes": record["output_bytes_without_manifest"],
                "resources": record["resources"],
                "kpi": record["kpi"],
            }
        )
        write_json(result_path, report)
        print(f"{run_id}: {'FAIL' if reasons else 'PASS'}", flush=True)
        if reasons:
            break
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bundle", type=Path, required=True)
    parser.add_argument("--output-root", type=Path, default=ROOT / "outputs")
    parser.add_argument("--prefix", required=True)
    parser.add_argument("--profile", default="morning")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    benchmark(args.bundle, args.output_root, args.prefix, args.profile, args.seed)


if __name__ == "__main__":
    main()
