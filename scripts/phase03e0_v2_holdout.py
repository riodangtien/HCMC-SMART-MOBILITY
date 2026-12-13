"""Single-site supplemental S1 accuracy check against the unchanged Phase 03D registry."""

import argparse
import json
from pathlib import Path

import pandas as pd

from scripts.evaluate_signal_experiment import forecast_quality
from scripts.prepare_network import sha256
from scripts.run_signal_experiment import BUNDLE, ROOT, one, plan_load
from scripts.run_smoke import write_json

REGISTRATION = ROOT / "simulation/configs/phase03e0-v2-holdout.json"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    out = parser.parse_args().output.resolve()
    out.mkdir(parents=True)
    reg = json.loads(REGISTRATION.read_text(encoding="utf-8"))
    plan, site, _ = plan_load()
    if reg["registry_id"] != plan["registry_id"]:
        raise ValueError("HistGB pin changed.")
    completed = []
    all_runs = []
    for case in reg["cases"]:
        pair = []
        for policy in reg["policies"]:
            run = one(BUNDLE, out, plan, site, case, policy, "phase03e0-v2")
            summary = {
                "id": run["run_id"],
                "status": run["status"],
                "policy": policy,
                "seed": case["seed"],
                "trips": case["trips"],
                "kpi": run["kpi"],
                "safety_violations": run.get("signal", {}).get("safety_violations"),
                "demand_sha256": run.get("input_sha256", {}).get("demand.rou.xml"),
                "errors": run.get("errors"),
            }
            all_runs.append(summary)
            print(
                json.dumps({k: summary[k] for k in ("id", "status", "safety_violations")}),
                flush=True,
            )
            if run["status"] != "completed" or summary["safety_violations"]:
                write_json(out / "holdout.json", {"status": "FAIL", "runs": all_runs})
                raise SystemExit(1)
            pair.append(summary["demand_sha256"])
            if policy == "forecast-on":
                completed.append({**run, "case": case["id"]})
        if len(set(pair)) != 1:
            raise ValueError("Unpaired V2 demand.")
    dataset, _, scores = forecast_quality(out, completed)
    dataset.to_csv(out / "predictions.csv", index=False)
    movement_rows = [
        {
            "edge_id": movement["to_edge"],
            "link": i,
            "from_lane": movement["from_lane"],
            "to_lane": movement["to_lane"],
        }
        for i, movements in site["links"].items()
        for movement in movements
    ]
    resolved = dataset.merge(pd.DataFrame(movement_rows), on="edge_id")
    valid = resolved["status"].eq("AVAILABLE") & resolved[
        ["prediction_speed_mps", "origin_speed_mps", "target_speed_mps"]
    ].notna().all(axis=1)
    resolved["forecast_error_mps"] = (
        (resolved["prediction_speed_mps"] - resolved["target_speed_mps"]).abs().where(valid)
    )
    resolved["persistence_error_mps"] = (
        (resolved["origin_speed_mps"] - resolved["target_speed_mps"]).abs().where(valid)
    )
    resolved.groupby(["case", "seed", "link", "from_lane", "to_lane", "horizon_s"]).agg(
        opportunities=("time_s", "size"),
        evaluated=("forecast_error_mps", "count"),
        histgb_mae_mps=("forecast_error_mps", "mean"),
        persistence_mae_mps=("persistence_error_mps", "mean"),
    ).to_csv(out / "s1-movement-accuracy.csv")
    write_json(
        out / "holdout.json",
        {
            "status": "PASS",
            "runs": all_runs,
            "scores": scores,
            "registration_sha256": sha256(REGISTRATION),
            "registry_id": reg["registry_id"],
        },
    )


if __name__ == "__main__":
    main()
