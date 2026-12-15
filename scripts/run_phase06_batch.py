"""Run the Phase 06 paired multi-seed batch through the local Phase 04 backend.

Every run goes through POST /v1/runs, so the batch uses the same worker, safety gate
and evidence manifest as the product. The ledger is append-only JSONL; a rerun of the
same plan resumes and reuses finished runs through the Idempotency-Key.
"""

import argparse
import hashlib
import json
import random
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / "simulation/configs/phase06-confirmatory.json"
KPI_ARTIFACTS = ("kpi", "kpi-routing", "kpi-fixture", "group-kpis")
TERMINAL = {"COMPLETED", "FAILED", "CANCELLED", "BLOCKED"}


def plan_hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load_plan(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def missing_decisions(plan):
    return sorted(k for k, v in plan["advisor_decisions"].items() if v in (None, ""))


def schedule(plan, seeds, experiments=None):
    """Seed-major order with arms shuffled per seed, so drift does not align with an arm."""
    rng = random.Random(plan["order_seed"])
    jobs = []
    for seed in seeds:
        block = []
        for exp_id, exp in plan["experiments"].items():
            if experiments and exp_id not in experiments:
                continue
            for arm, spec in exp["arms"].items():
                block.append(
                    {
                        "experiment": exp_id,
                        "arm": arm,
                        "seed": seed,
                        "network_id": exp["network_id"],
                        "load": spec.get("load", exp["load"]),
                        "forecast": spec.get("forecast", "off"),
                    }
                )
        rng.shuffle(block)
        jobs.extend(block)
    return jobs


def job_key(digest, job, mode):
    return f"p06-{mode}-{digest[:12]}-{job['experiment']}-{job['arm']}-{job['seed']}"


class Client:
    def __init__(self, base, timeout=30):
        self.base = base.rstrip("/")
        self.timeout = timeout
        self.origin = self.base

    def call(self, method, path, body=None, headers=None, raw=False):
        data = None if body is None else json.dumps(body).encode()
        req = urllib.request.Request(self.base + path, data=data, method=method)
        req.add_header("Origin", self.origin)
        req.add_header("Accept", "application/json")
        if data is not None:
            req.add_header("Content-Type", "application/json")
        for k, v in (headers or {}).items():
            req.add_header(k, v)
        for attempt in range(5):
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as r:
                    payload = r.read()
                    return payload if raw else json.loads(payload or b"null")
            except urllib.error.HTTPError as err:
                if err.code == 429 and attempt < 4:
                    time.sleep(15)
                    continue
                detail = err.read().decode(errors="replace")[:300]
                raise RuntimeError(f"HTTP {err.code} {method} {path}: {detail}") from err
        raise RuntimeError(f"HTTP 429 {method} {path}")


def read_ledger(path):
    if not path.exists():
        return []
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]


def append(path, row):
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")


def summary_kpi(client, run_id, max_pages=200):
    """Page the kind-filtered replay until the cursor stops: each call scans a bounded window."""
    after, last = 0, None
    for _ in range(max_pages):
        path = f"/v1/runs/{run_id}/replay?kind=kpi_summary&limit=100&after={after}"
        page = client.call("GET", path)
        rows = page.get("events", []) if isinstance(page, dict) else []
        if rows:
            last = rows[-1]["payload"]
        cursor = page.get("next_after") if isinstance(page, dict) else None
        if cursor is None or cursor <= after:
            break
        after = cursor
    return last


def fetch_artifacts(client, run_id, folder):
    folder.mkdir(parents=True, exist_ok=True)
    listing = client.call("GET", f"/v1/runs/{run_id}/artifacts")
    saved = {}
    for item in listing.get("artifacts", []):
        aid = item["artifact_id"]
        if aid not in KPI_ARTIFACTS:
            continue
        data = client.call("GET", f"/v1/runs/{run_id}/artifacts/{aid}", raw=True)
        digest = hashlib.sha256(data).hexdigest()
        if item.get("sha256") and item["sha256"] != digest:
            raise RuntimeError(f"ARTIFACT_SHA_MISMATCH {run_id} {aid}")
        (folder / f"{aid}.json").write_bytes(data)
        saved[aid] = digest
    manifest = client.call("GET", f"/v1/runs/{run_id}/artifacts/manifest", raw=True)
    (folder / "manifest.json").write_bytes(manifest)
    saved["manifest"] = hashlib.sha256(manifest).hexdigest()
    return listing.get("status"), saved


def run_job(client, job, key, out, poll_s, max_wait_s):
    body = {
        "scenario_id": job["arm"],
        "network_id": job["network_id"],
        "seed": job["seed"],
        "load": job["load"],
        "forecast": job["forecast"],
        "streaming": False,
    }
    started = time.time()
    status = client.call("POST", "/v1/runs", body, {"Idempotency-Key": key})
    run_id = status["run_id"]
    while status["state"] not in TERMINAL:
        if time.time() - started > max_wait_s:
            client.call("POST", f"/v1/runs/{run_id}/cancel", {})
            raise RuntimeError(f"RUN_TIMEOUT {run_id}")
        time.sleep(poll_s)
        status = client.call("GET", f"/v1/runs/{run_id}")
    row = dict(
        job,
        run_id=run_id,
        state=status["state"],
        reason=status.get("reason"),
        idempotency_key=key,
        wall_s=round(time.time() - started, 2),
        finished_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    )
    if status["state"] == "COMPLETED":
        folder = out / "runs" / job["experiment"] / job["arm"] / str(job["seed"])
        row["evidence_status"], row["artifacts_sha256"] = fetch_artifacts(client, run_id, folder)
        row["artifact_dir"] = folder.relative_to(out).as_posix()
        row["summary"] = summary_kpi(client, run_id)
    return row


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=["pilot", "confirmatory", "plan"])
    p.add_argument("out", type=Path, help="batch folder, e.g. outputs/phase06/confirmatory")
    p.add_argument("--base", default="http://127.0.0.1:8000")
    p.add_argument("--plan", type=Path, default=PLAN)
    p.add_argument("--experiment", action="append", help="limit to an experiment id")
    p.add_argument("--max-runs", type=int, default=None)
    p.add_argument("--poll-s", type=float, default=2.0)
    p.add_argument("--max-wait-s", type=float, default=900.0)
    p.add_argument("--continue-on-failure", action="store_true")
    a = p.parse_args(argv)

    plan = load_plan(a.plan)
    digest = plan_hash(a.plan)
    seeds = plan["pilot_seeds"] if a.mode == "pilot" else plan["seeds"]
    jobs = schedule(plan, seeds, a.experiment)
    if a.mode == "plan":
        print(json.dumps({"plan_sha256": digest, "runs": len(jobs), "jobs": jobs[:12]}, indent=2))
        return 0
    if a.mode == "confirmatory":
        missing = missing_decisions(plan)
        if plan.get("status") != "FROZEN" or missing:
            print(
                json.dumps(
                    {
                        "error": "PLAN_NOT_FROZEN",
                        "status": plan.get("status"),
                        "missing_advisor_decisions": missing,
                    }
                ),
                file=sys.stderr,
            )
            return 2

    a.out.mkdir(parents=True, exist_ok=True)
    ledger = a.out / "ledger.jsonl"
    rows = read_ledger(ledger)
    header = next((r for r in rows if r.get("type") == "header"), None)
    if header and header["plan_sha256"] != digest:
        print(
            json.dumps(
                {
                    "error": "PLAN_CHANGED_DURING_BATCH",
                    "ledger_plan": header["plan_sha256"],
                    "current": digest,
                }
            ),
            file=sys.stderr,
        )
        return 3
    client = Client(a.base)
    ready = client.call("GET", "/health/ready")
    if not header:
        append(
            ledger,
            {
                "type": "header",
                "mode": a.mode,
                "plan_id": plan["plan_id"],
                "plan_sha256": digest,
                "base": a.base,
                "ready": ready,
                "planned_runs": len(jobs),
                "started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            },
        )
    done = {r["idempotency_key"] for r in rows if r.get("state") == "COMPLETED"}
    count = 0
    for i, job in enumerate(jobs):
        key = job_key(digest, job, a.mode)
        if key in done:
            continue
        if a.max_runs is not None and count >= a.max_runs:
            break
        count += 1
        try:
            row = run_job(client, job, key, a.out, a.poll_s, a.max_wait_s)
        except Exception as err:  # keep the failure in the ledger, then stop
            row = dict(job, type="run", idempotency_key=key, state="ERROR", reason=str(err))
        row["type"] = "run"
        row["order"] = i
        append(ledger, row)
        print(
            f"[{i + 1}/{len(jobs)}] {job['experiment']} {job['arm']} seed={job['seed']} "
            f"-> {row['state']} {row.get('wall_s', '')}s",
            flush=True,
        )
        if row["state"] != "COMPLETED" and not a.continue_on_failure:
            print("Stop rule: batch halted, partial results kept.", file=sys.stderr)
            return 4
    return 0


if __name__ == "__main__":
    sys.exit(main())
