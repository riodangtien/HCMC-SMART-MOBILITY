"""Compare completed fixture runs that share the same input bundle and seed."""

import argparse
import json
from pathlib import Path

METRICS = ("completed_vehicles", "mean_duration_s", "total_time_loss_s", "total_waiting_s")


def compare(reference: dict, candidate: dict) -> dict:
    if reference["run_id"] == candidate["run_id"]:
        raise ValueError("Select two distinct run IDs.")
    if any(row["status"] != "completed" for row in (reference, candidate)):
        raise ValueError("Only completed runs can be compared.")
    compatible = ("seed", "config_sha256", "sumo_version", "max_steps", "runner_sha256")
    for field in compatible:
        if reference[field] != candidate[field]:
            raise ValueError(f"{field} differs. A matched comparison requires the same {field}.")
    return {
        "reference_run_id": reference["run_id"],
        "candidate_run_id": candidate["run_id"],
        "scenarios": [reference["scenario_id"], candidate["scenario_id"]],
        "seed": reference["seed"],
        "delta_candidate_minus_reference": {
            field: candidate["kpi"][field] - reference["kpi"][field] for field in METRICS
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path)
    parser.add_argument("candidate", type=Path)
    options = parser.parse_args()
    print(
        json.dumps(
            compare(
                json.loads(options.reference.read_text(encoding="utf-8")),
                json.loads(options.candidate.read_text(encoding="utf-8")),
            ),
            indent=2,
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
