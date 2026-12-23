import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import numpy as np
import pytest

from scripts import analyze_phase06_batch as analysis
from scripts import run_phase06_batch as batch


def small_plan(tmp_path, **decisions):
    plan = batch.load_plan(batch.PLAN)
    plan["seeds"] = list(range(1, 13))
    plan["pilot_seeds"] = [1, 2]
    plan["bootstrap"]["resamples"] = 2000
    plan["advisor_decisions"].update(decisions)
    path = tmp_path / "plan.json"
    path.write_text(json.dumps(plan), encoding="utf-8")
    return path, plan


def test_plan_is_paired_and_seed_major():
    plan = batch.load_plan(batch.PLAN)
    jobs = batch.schedule(plan, plan["seeds"])
    arms = sum(len(e["arms"]) for e in plan["experiments"].values())
    assert len(jobs) == arms * len(plan["seeds"]) == 270
    assert [j["seed"] for j in jobs[:arms]] == [plan["seeds"][0]] * arms
    assert jobs == batch.schedule(plan, plan["seeds"])
    assert not set(plan["seeds"]) & set(plan["pilot_seeds"])
    contrast_arms = {
        (c["experiment"], c[k]) for c in plan["contrasts"] for k in ("treatment", "control")
    }
    assert contrast_arms <= {(e, a) for e, x in plan["experiments"].items() for a in x["arms"]}
    assert set(c["metric"] for c in plan["contrasts"]) <= set(plan["metrics"])


def test_confirmatory_refuses_unfrozen_plan(tmp_path):
    path, _ = small_plan(tmp_path)
    code = batch.main(["confirmatory", str(tmp_path / "out"), "--plan", str(path)])
    assert code == 2
    assert not (tmp_path / "out").exists()


def test_holm_is_monotone():
    assert analysis.holm([0.01, 0.04, 0.03]) == pytest.approx([0.03, 0.06, 0.06])


def write_ledger(folder, plan, digest, effect):
    rng = np.random.default_rng(7)
    rows = [{"type": "header", "mode": "confirmatory", "plan_sha256": digest}]
    for seed in plan["seeds"]:
        base = 1000 + rng.normal(0, 30)
        for exp, spec in plan["experiments"].items():
            for arm in spec["arms"]:
                factor = 1 - effect if arm in ("S3-FIXTURE", "S2-ROUTING-PILOT") else 1
                tt = base * factor + rng.normal(0, 5)
                d = folder / "runs" / exp / arm / str(seed)
                d.mkdir(parents=True)
                kpi = {
                    "mean_completed_travel_s": tt,
                    "person_delay_all_lower_bound_person_s": tt * 2,
                    "vehicle_delay_all_lower_bound_s": tt * 1.5,
                    "network_speed_proxy_mps": 10.0,
                }
                name = "kpi-fixture" if exp == "fixture" else "kpi"
                if exp == "v2":
                    kpi = {"duration_mean_s": tt, "network_speed_mps": 10.0}
                    if arm == "S2-ROUTING-PILOT":
                        name, kpi = "kpi-routing", {"mean_completed_s": tt}
                (d / f"{name}.json").write_text(
                    json.dumps({"kpi": kpi} if exp == "fixture" else kpi)
                )
                p95 = 300 + rng.normal(0, 3)
                groups = [
                    {"group": "non_priority", "person_delay_p95_s": p95},
                    {"group": "priority"},
                ]
                (d / "group-kpis.json").write_text(json.dumps({"groups": groups}))
                rows.append(
                    {
                        "type": "run",
                        "experiment": exp,
                        "arm": arm,
                        "seed": seed,
                        "state": "COMPLETED",
                        "run_id": f"r-{exp}-{arm}-{seed}",
                        "artifact_dir": d.relative_to(folder).as_posix(),
                        "summary": {"scheduled": 100, "completed": 100},
                    }
                )
    (folder / "ledger.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\n")


def by_id(result):
    return {c["id"]: c for c in result["contrasts"]}


def test_analysis_detects_planted_effect(tmp_path):
    path, plan = small_plan(tmp_path, fairness_margin_person_s=10.0)
    out = tmp_path / "b"
    write_ledger(out, plan, batch.plan_hash(path), effect=0.2)
    result = analysis.analyze(out, plan, batch.plan_hash(path))
    c = by_id(result)
    assert result["plan_matches_ledger"] and result["runs_completed"] == 108
    assert c["H1-FIXTURE-S3"]["verdict"] == "SUPPORTED"
    assert c["H1-FIXTURE-S3"]["relative_change"] == pytest.approx(-0.2, abs=0.02)
    assert c["H1-FIXTURE-S3"]["holm_p"] >= c["H1-FIXTURE-S3"]["wilcoxon_p"]
    assert c["H5-FIXTURE-S3-S2"]["verdict"] == "SUPPORTED"
    assert c["H2-FIXTURE-S3"]["control_mean"] == pytest.approx(36.0)  # 10 m/s x 3.6
    assert c["H1-V2-S2R"]["definition_check"] == "DEFINITION_CHECK_REQUIRED"
    assert "definition_check" not in c["H1-FIXTURE-S3"]
    assert result["evidence_label"] == "EXPLORATORY"  # plan not FROZEN
    assert "SIMULATED" in analysis.report(result)


def test_analysis_rejects_small_effect_and_blocks_missing_margin(tmp_path):
    path, plan = small_plan(tmp_path)
    out = tmp_path / "b"
    write_ledger(out, plan, batch.plan_hash(path), effect=0.05)
    c = by_id(analysis.analyze(out, plan, batch.plan_hash(path)))
    assert c["H1-FIXTURE-S3"]["verdict"] == "NOT_SUPPORTED"  # below the 15 % threshold
    assert c["H5-FIXTURE-S3-S2"]["verdict"] == "BLOCKED_MARGIN_NOT_APPROVED"


class FakeBackend(BaseHTTPRequestHandler):
    runs = {}
    keys = {}

    def log_message(self, *args):
        pass

    def send(self, payload, raw=False):
        body = payload if raw else json.dumps(payload).encode()
        self.send_response(200 if self.command == "GET" else 202)
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        assert self.headers["Origin"].startswith("http://127.0.0.1:")
        key = self.headers["Idempotency-Key"]
        rid = self.keys.setdefault(key, f"run-{len(self.keys)}")
        self.runs[rid] = dict(body, run_id=rid, state="COMPLETED", reason=None)
        self.send({"run_id": rid, "state": "QUEUED"})

    def do_GET(self):
        parts = self.path.split("?")[0].strip("/").split("/")
        if self.path == "/health/ready":
            return self.send({"status": "READY"})
        rid = parts[2]
        if len(parts) == 3:
            return self.send(self.runs[rid])
        if parts[3] == "replay":
            return self.send({"events": [{"payload": {"scheduled": 10, "completed": 9}}]})
        if parts[3] == "artifacts" and len(parts) == 4:
            return self.send(
                {
                    "status": "VERIFIED",
                    "artifacts": [
                        {"artifact_id": "kpi", "sha256": None, "size": 1},
                        {"artifact_id": "events", "sha256": None, "size": 1},
                    ],
                }
            )
        seed = self.runs[rid]["seed"]
        return self.send(json.dumps({"mean_travel_time_s": 100.0 + seed}).encode(), raw=True)


def test_runner_resumes_through_idempotency(tmp_path):
    server = ThreadingHTTPServer(("127.0.0.1", 0), FakeBackend)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_address[1]}"
    try:
        path, _ = small_plan(tmp_path)
        out = tmp_path / "pilot"
        args = ["pilot", str(out), "--plan", str(path), "--base", base, "--poll-s", "0"]
        assert batch.main(args + ["--max-runs", "3"]) == 0
        assert batch.main(args) == 0
        rows = batch.read_ledger(out / "ledger.jsonl")
        runs = [r for r in rows if r["type"] == "run"]
        assert len(runs) == 18 and len({r["idempotency_key"] for r in runs}) == 18
        assert all(r["summary"] == {"scheduled": 10, "completed": 9} for r in runs)
        first = out / runs[0]["artifact_dir"]
        assert (first / "kpi.json").exists() and not (first / "events.json").exists()
        path.write_text(path.read_text().replace('"order_seed": 96000', '"order_seed": 1'))
        assert batch.main(args) == 3  # plan changed mid-batch
    finally:
        server.shutdown()
