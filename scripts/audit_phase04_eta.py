"""Reconcile a sealed Phase 03G routing ETA anomaly without editing history."""

import argparse
import json
from pathlib import Path

import sumolib

from services.unified.common import V2_NETWORK, lines, sha256, write


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("phase03g", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    network = V2_NETWORK / "network.net.xml"
    net = sumolib.net.readNet(str(network))
    route_data = args.phase03g / "work/h15/seed-95312"
    rows = []
    for arm in ("histgb-h5", "histgb-h15"):
        path = route_data / arm / "route-events.jsonl"
        event = next(
            row
            for row in lines(path)
            if row.get("time_s") == 2940
            and row.get("vehicle") == "veh-00093"
            and row["kind"] == "update_eta"
        )
        minute_path = path.with_name("observation-minutes.jsonl")
        minute = next(row for row in lines(minute_path) if row["time_s"] == 2940)
        cost = max(event["cost_items"], key=lambda r: r["seconds"])
        edge = net.getEdge(cost["edge_id"])
        speed = minute["speeds"][edge.getID()]
        duration = edge.getLength() / speed
        assert speed > 0 and speed < 0.1 and abs(cost["seconds"] - duration) < 0.01
        from csv import DictReader

        with path.with_name("routing-trips.csv").open(newline="", encoding="utf-8") as f:
            trip = next(r for r in DictReader(f) if r["vehicle_id"] == event["vehicle"])
        tail = sum(r["seconds"] for r in event["cost_items"] if r is not cost)
        rows.append(
            {
                "seed": 95312,
                "arm": arm,
                "sim_time_s": event["time_s"],
                "edge_id": edge.getID(),
                "edge_length_m": edge.getLength(),
                "observed_mps": speed,
                "source": cost["source"],
                "fallback_reason": cost["reason"],
                "reproduced_edge_s": duration,
                "recorded_edge_s": cost["seconds"],
                "other_cost_s": tail,
                "forecast_or_signal_delay_double_counting_required": False,
                "estimated_arrival_s": event["arrival_estimate_s"],
                "actual_arrival_s": float(trip["actual_arrival_s"]),
                "signed_error_s": event["arrival_estimate_s"] - float(trip["actual_arrival_s"]),
                "edge_trace_sha256": sha256(path),
                "observation_sha256": sha256(minute_path),
            }
        )
    result = {
        "network_sha256": sha256(network),
        "rows": rows,
        "historical_data_unchanged": True,
        "guard": "ETA_EDGE_HALTING_CENSORED",
        "eta_interval_90": None,
    }
    write(args.output, result)
    print(json.dumps(result))


if __name__ == "__main__":
    main()
