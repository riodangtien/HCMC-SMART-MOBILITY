"""Force a crash of an isolated test backend, then verify restart and artifact retention."""

import argparse
import os
import subprocess
import sys
import time
from pathlib import Path

import httpx

from services.unified.common import read, write


def wait_for(probe, seconds=35):
    stop = time.monotonic() + seconds
    while time.monotonic() < stop:
        try:
            value = probe()
            if value:
                return value
        except (httpx.HTTPError, OSError):
            pass
        time.sleep(0.10)
    raise RuntimeError("PILOT_TIMEOUT")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("work", type=Path)
    p.add_argument("--port", type=int, default=8123)
    args = p.parse_args()
    args.work.mkdir(parents=True, exist_ok=False)
    env = os.environ | {
        "HCMC_DATA": str(args.work.resolve()),
        "HCMC_PORT": str(args.port),
        "HCMC_REQUESTS_PER_MINUTE": "2000",
    }
    client = httpx.Client(base_url=f"http://127.0.0.1:{args.port}", timeout=5, trust_env=False)
    processes = []
    cmd = [sys.executable, "-m", "scripts.backend_server"]

    def spawn(label):
        with (args.work / f"{label}.log").open("wb") as log:
            proc = subprocess.Popen(
                [*cmd, "serve"],
                env=env,
                stdout=log,
                stderr=log,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
        processes.append(proc)
        return proc

    def ready():
        r = client.get("/health/ready")
        return r.json() if r.status_code == 200 else None

    def run(q, key):
        r = client.post("/v1/runs", json=q, headers={"Idempotency-Key": key})
        assert r.status_code == 202, r.text
        return r.json()["run_id"]

    try:
        start = time.perf_counter()
        first = spawn("first")
        wait_for(ready)
        startup = time.perf_counter() - start
        request = {
            "scenario_id": "S3-FIXTURE",
            "network_id": "dpla-lab-v1",
            "seed": 95322,
            "load": "surge",
            "streaming": True,
        }
        original_id = run(request, "restart-original")

        def running():
            row = client.get("/v1/runs/" + original_id).json()
            return (
                row if row.get("state") == "RUNNING" and (row.get("sim_time_s") or 0) > 0 else None
            )

        before = wait_for(running)
        partial = args.work / "runs" / original_id / "raw"
        assert (partial / "lane-timeline.jsonl").is_file()
        first.terminate()
        first.wait(timeout=10)
        second = spawn("second")
        wait_for(ready)
        recovered = client.get("/v1/runs/" + original_id).json()
        assert (
            recovered["state"] == "FAILED" and recovered["reason"] == "BACKEND_RESTART_INTERRUPTED"
        )
        assert (partial / "lane-timeline.jsonl").is_file()
        assert run(request, "restart-original") == original_id
        replacement = run(request | {"load": "low"}, "restart-replacement")
        final = wait_for(
            lambda: (
                row
                if (row := client.get("/v1/runs/" + replacement).json()).get("state")
                in ("COMPLETED", "FAILED", "CANCELLED", "BLOCKED")
                else None
            )
        )
        assert final["state"] == "COMPLETED", final
        assert client.get(f"/v1/runs/{replacement}/replay?limit=2").status_code == 200
        manifest_path = args.work / "runs" / original_id / "unified-manifest.json"
        native_manifest = read(manifest_path) if manifest_path.is_file() else None
        write(
            args.work / "recovery-results.json",
            {
                "status": "PASS",
                "startup_s": startup,
                "crashed_owned_pid": first.pid,
                "recovered_backend_pid": second.pid,
                "original_before": before,
                "original_after": recovered,
                "original_native_state": native_manifest["status"] if native_manifest else None,
                "partial_retained": True,
                "idempotent_replay_original": True,
                "replacement": final,
            },
        )
    finally:
        subprocess.run([*cmd, "stop"], env=env, check=False, capture_output=True, timeout=30)
        for proc in processes:
            if proc.poll() is None:
                proc.terminate()
                proc.wait(timeout=5)
        client.close()


if __name__ == "__main__":
    main()
