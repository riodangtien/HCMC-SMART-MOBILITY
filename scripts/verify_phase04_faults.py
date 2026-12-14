"""Exercise crash and storage cases against a dedicated acceptance instance only."""

import argparse
import hashlib
import os
import sqlite3
from contextlib import closing
from pathlib import Path
from uuid import uuid4

import httpx
import psutil

from scripts.verify_phase04_runtime import run, wait_for
from services.unified.common import read, write


def verify(origin, data, output):
    tests = {}
    with httpx.Client(base_url=origin, timeout=12, trust_env=False) as http:
        owner = read(data / "launcher.json")
        assert http.get("/health/ready").json()["pid"] == owner["pid"]
        assert Path(data).name.startswith("phase04-runtime-"), "dedicated test instance required"
        server = psutil.Process(owner["pid"])

        def status(run_id):
            return http.get(f"/v1/runs/{run_id}").json()

        def terminal(run_id):
            return wait_for(
                lambda: (
                    row
                    if (row := status(run_id))["state"]
                    in ("COMPLETED", "FAILED", "CANCELLED", "BLOCKED")
                    else None
                )
            )

        def active_worker(run_id):
            row = status(run_id)
            if row["state"] != "RUNNING":
                return None
            with closing(sqlite3.connect(data / "metadata.sqlite3")) as db:
                pid = db.execute(
                    "SELECT worker_pid FROM runs WHERE run_id=?", (run_id,)
                ).fetchone()[0]
            proc = psutil.Process(pid)
            if "services.backend.worker" not in proc.cmdline() or proc.cmdline()[-1] != run_id:
                return None
            family = {p.pid for p in server.children(recursive=True)}
            if proc.pid not in family:
                return None
            sumo = next(
                (p for p in proc.children(recursive=True) if p.name().lower() == "sumo.exe"), None
            )
            return (proc, sumo) if sumo else None

        for case in ("worker_crash", "sumo_disconnect"):
            run_id = run(http, "S3-FIXTURE", "dpla-lab-v1", "surge")
            worker, sumo = wait_for(lambda run_id=run_id: active_worker(run_id))
            selected = worker if case == "worker_crash" else sumo
            selected.terminate()
            selected.wait(timeout=5)
            result = terminal(run_id)
            assert result["state"] == "FAILED", result
            assert (data / "runs" / run_id / "raw").exists()
            gone = wait_for(lambda sumo=sumo: not sumo.is_running(), limit=10)
            tests[case] = {
                "result": result,
                "owned_worker_pid": worker.pid,
                "owned_sumo_pid": sumo.pid,
                "sumo_exited": gone,
            }

        payload = {"scenario_id": "S0", "network_id": "van-thanh-v2", "seed": 95321, "load": "low"}
        before = [row["run_id"] for row in http.get("/v1/runs").json()]
        with closing(sqlite3.connect(data / "metadata.sqlite3")) as db:
            db.execute("BEGIN IMMEDIATE")
            locked = http.post("/v1/runs", json=payload)
            assert locked.status_code == 503, locked.text
            db.rollback()
        assert before == [row["run_id"] for row in http.get("/v1/runs").json()]
        tests["db_lock"] = {
            "status": locked.status_code,
            "response": locked.json(),
            "no_new_job": True,
        }

        bad = http.post("/v1/runs", json=payload | {"network_id": "missing"})
        assert bad.status_code == 422
        tests["missing_network"] = {"status": bad.status_code, "response": bad.json()}

        with httpx.Client(base_url=origin, timeout=10, trust_env=False) as guest:
            created = guest.post("/v1/mock/sessions", json={"ttl_s": 1})
            assert created.status_code == 201
            token = created.cookies["hcmc_mock"]
            wait_for(
                lambda: (
                    guest.get(
                        "/v1/mock/session", headers={"Cookie": f"hcmc_mock={token}"}
                    ).status_code
                    == 401
                )
            )
            tests["session_expiry"] = {"expired_token_status": 401, "raw_token_recorded": False}

        run_id = run(http)
        assert terminal(run_id)["state"] == "COMPLETED"
        path = data / "runs" / run_id / "raw/trips.csv"
        displaced = data / (run_id + "." + uuid4().hex + ".test-copy")
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        os.replace(path, displaced)
        try:
            response = http.get(f"/v1/runs/{run_id}/replay")
            assert response.status_code == 409
        finally:
            os.replace(displaced, path)
        assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
        assert http.get(f"/v1/runs/{run_id}/replay").status_code == 200
        tests["missing_artifact"] = {
            "status": response.status_code,
            "body": response.json(),
            "restored_sha256": digest,
            "run_id": run_id,
        }
    write(output, tests)


if __name__ == "__main__":
    import argparse

    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("origin", choices=("http://127.0.0.1:8000",))
    p.add_argument("data", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    verify(args.origin, args.data, args.output)
