"""Small registered acceptance pilot, including cancel, recover and recorded replay."""

import argparse
import threading
import time
from pathlib import Path

from scripts.run_phase03g import compare, replay
from services.unified.common import write
from services.unified.orchestrator import Request, cancel, export, live, snapshot, verify


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("prior_outputs", type=Path)
    args = parser.parse_args()
    target = args.output.resolve()
    target.mkdir(parents=True)
    old = args.prior_outputs.resolve()
    fixture = old / "PHASE_03F2/work/network"
    reference = old / "PHASE_03E2/work/reference/van-thanh-v2/reference.json"
    v2, lab = "van-thanh-v2", "dpla-lab-v1"
    jobs = [
        (Request("s0-v2", "S0", v2, 95321, "low"), "COMPLETED"),
        (Request("s1-v2", "S1-SINGLE", v2, 95321, "low"), "COMPLETED"),
        (Request("s2-h15-v2", "S2-ROUTING-PILOT", v2, 95321, "low", "h15"), "COMPLETED"),
        (Request("s2-no-forecast", "S2-ROUTING-PILOT", v2, 95321, "low"), "COMPLETED"),
        (Request("s2-departure", "S2-DEPARTURE-PILOT", v2, 95321, "low"), "COMPLETED"),
        (Request("bad-model", "S2-ROUTING-PILOT", v2, 95321, "low", "h15", "wrong"), "BLOCKED"),
        (Request("wrong-graph", "S3-FIXTURE", v2, 95321, "low"), "BLOCKED"),
        (Request("not-a-corridor", "V2-S3", v2, 95321, "low"), "BLOCKED"),
    ]
    for scenario in ("S0-FIXTURE", "S1-FIXTURE", "S2-FIXTURE", "S3-DPLA-OFF", "S3-FIXTURE"):
        jobs.append((Request(scenario.lower(), scenario, lab, 95321, "peak"), "COMPLETED"))
    jobs.extend(
        [
            (
                Request("fault", "S3-FIXTURE", lab, 95321, "peak", fault="controller_exception"),
                "FAILED",
            ),
            (Request("cancelled", "S3-FIXTURE", lab, 95322, "peak"), "CANCELLED"),
            (Request("recovered", "S3-FIXTURE", lab, 95322, "peak"), "COMPLETED"),
            (Request("repeat-s3", "S3-FIXTURE", lab, 95321, "peak"), "COMPLETED"),
        ]
    )
    verdicts = []

    def send_cancel():
        for _ in range(1000):
            try:
                if (snapshot(target / "cancelled").get("sim_time_s") or 0) >= 1:
                    write(target / "accepted-cancellation.json", cancel(target / "cancelled"))
                    return
            except OSError:
                pass
            time.sleep(0.03)

    for request, expectation in jobs:
        thread = None
        if expectation == "CANCELLED":
            thread = threading.Thread(target=send_cancel, daemon=True)
            thread.start()
        try:
            m = live(request, target, fixture, reference)
            verify(target / m["run_id"])
            verdicts.append(
                {
                    "run": m["run_id"],
                    "expected": expectation,
                    "actual": m["status"],
                    "error_code": m["error_code"],
                    "diagnostic": m.get("diagnostic"),
                    "last_s": m["sim_time_s"],
                    **m["benchmarks"],
                    "artifact_bytes": sum(
                        p.stat().st_size for p in (target / m["run_id"]).rglob("*") if p.is_file()
                    ),
                }
            )
        finally:
            if thread:
                thread.join(timeout=2)
        print(verdicts[-1], flush=True)
    record = {"checks": verdicts}
    for doc, path, kind in (
        ("fixture", old / "PHASE_03F2/work/independent/94202-s3-fixture", "dpla_state"),
        (
            "departure",
            old / "PHASE_03E2/work/independent/van-thanh-v2/van-thanh-v2-independent-86121-D3",
            "departure_recommendation",
        ),
        ("routing", target.parent / "h15/seed-95311/histgb-h15", "forecast_prediction"),
        ("unified", target / "s3-fixture", "dpla_state"),
    ):
        begin = time.perf_counter()
        record[doc] = replay(path, kind, 5) | {"wall_s": time.perf_counter() - begin}
    if all(row["expected"] == row["actual"] for row in verdicts):
        record["comparison"] = compare(
            [target / k for k in ("s0-fixture", "s2-fixture", "s3-fixture")]
        )
        record["export"] = export(target / "s3-fixture", target / "s3-evidence.zip")
        selected = ("trips.csv", "network-series.csv", "scientific-kpi.json")
        a, b = (verify(target / key)["artifacts"] for key in ("s3-fixture", "repeat-s3"))
        record["deterministic"] = {
            key: a.get("raw/" + key) == b.get("raw/" + key) for key in selected if "raw/" + key in a
        }
    write(target / "results.json", record)
    return int(any(row["expected"] != row["actual"] for row in verdicts))


if __name__ == "__main__":
    raise SystemExit(main())
