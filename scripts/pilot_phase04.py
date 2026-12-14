"""Probe a running Phase 04 backend over real HTTP and WebSocket."""

import argparse
import hashlib
import io
import json
import statistics
import threading
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
from zipfile import ZipFile

import httpx
import psutil
from websockets.sync.client import connect

from services.unified.common import lines, read, write


def measure(base, work, prior, data):
    client = httpx.Client(base_url=base, timeout=15, trust_env=False)
    origin = base.rstrip("/")
    ws_base = origin.replace("http://", "ws://", 1)
    sizes = []
    timings = []
    high_memory = [0]
    stop = threading.Event()
    server = psutil.Process(read(data / "launcher.json")["pid"])
    initial_cpu = sum(server.cpu_times()[:2])

    def sampling():
        while not stop.wait(0.04):
            try:
                members = [server, *server.children(recursive=True)]
                combined = sum(p.memory_info().rss for p in members if p.is_running())
                high_memory[0] = max(high_memory[0], combined)
            except psutil.Error:
                continue

    watch = threading.Thread(target=sampling, daemon=True)
    watch.start()

    def http(verb, path, expected=200, record=True, **kwargs):
        begin = time.perf_counter()
        response = client.request(verb, path, **kwargs)
        elapsed = time.perf_counter() - begin
        assert response.status_code == expected, (
            verb,
            path,
            response.status_code,
            response.text[:300],
        )
        timings.append({"method": verb, "path": path, "status": expected, "wall_s": elapsed})
        if record and response.headers.get("content-type", "").startswith("application/json"):
            value = response.json()
            with (work / "http.jsonl").open("a", encoding="utf-8") as f:
                f.write(
                    json.dumps(
                        {"method": verb, "path": path, "status": expected, "body": value},
                        ensure_ascii=False,
                        allow_nan=False,
                    )
                    + "\n"
                )
        return response

    def finish_run(run, case, ws_log, *, cancel=False):
        last = 0
        count = Counter()
        delays = []
        active_domains = 0
        reconnected = False
        cancel_started = None
        span = time.perf_counter()
        while True:
            with connect(
                f"{ws_base}/v1/runs/{run}/events?after={last}",
                origin=origin,
                open_timeout=4,
                close_timeout=0.5,
            ) as ws:
                while True:
                    payload = json.loads(ws.recv(timeout=50))
                    if payload["type"] == "event":
                        item = payload["event"]
                        assert item["sequence"] == last + 1, (last, item["sequence"])
                        last = item["sequence"]
                        kind = item["kind"]
                        count[kind] += 1
                        delays.append(
                            max(
                                0,
                                time.time()
                                - datetime.fromisoformat(item["wall_time_utc"]).timestamp(),
                            )
                        )
                        if kind == "vehicle_snapshot" and count["simulation_status"] >= 1:
                            active_domains += 1
                        with ws_log.open("a", encoding="utf-8") as f:
                            f.write(json.dumps(payload, ensure_ascii=False, allow_nan=False) + "\n")
                        if cancel and cancel_started is None and (item.get("sim_time_s") or 0) >= 1:
                            cancel_started = time.perf_counter()
                            http("POST", f"/v1/runs/{run}/cancel", 202)
                        if not reconnected and case == "s0-v2" and last >= 40:
                            reconnected = True
                            break
                    elif payload["type"] == "terminal":
                        wall = time.perf_counter() - span
                        state = "CANCELLED" if cancel else "COMPLETED"
                        assert payload["state"] == state, (case, payload)
                        if not cancel and case != "s3-stream-off":
                            assert active_domains > 0, case
                        if case == "s3-stream-off":
                            assert active_domains == 0
                        with ws_log.open("a", encoding="utf-8") as f:
                            f.write(json.dumps(payload) + "\n")
                        return {
                            "case": case,
                            "run_id": run,
                            "state": state,
                            "events": dict(count),
                            "active_vehicle_events": active_domains,
                            "reconnected": reconnected,
                            "wall_s": wall,
                            "ws_p95_age_s": sorted(delays)[int((len(delays) - 1) * 0.95)]
                            if delays
                            else None,
                            "event_throughput_s": last / wall,
                            "cancel_wall_s": time.perf_counter() - cancel_started
                            if cancel_started
                            else None,
                        }
                    elif payload["type"] != "heartbeat":
                        raise RuntimeError(payload)

    try:
        http("GET", "/health/live")
        assert http("GET", "/health/ready").json()["status"] == "READY"
        assert http("GET", "/docs", record=False).text.find("swagger-ui-bundle.js") >= 0
        http("GET", "/swagger-assets/swagger-ui-bundle.js", record=False)
        http("GET", "/", record=False)
        spec = http("GET", "/openapi.json", record=False).json()
        write(work / "openapi.json", spec)
        catalog = http("GET", "/v1/catalog")
        assert len(catalog.json()["scenarios"]) == 9
        networks = http("GET", "/v1/networks").json()
        sha = next(n["sha256"] for n in networks if n["network_id"] == "van-thanh-v2")
        geo = http(
            "GET", "/v1/networks/van-thanh-v2/map?layer=junctions&crs=wgs84", record=False
        ).json()
        assert abs(geo["bbox"][0] - 106.7) < 0.02 and abs(geo["bbox"][1] - 10.78) < 0.02
        http("GET", "/v1/networks/dpla-lab-v1/map?crs=wgs84", 422)
        models = http("GET", "/v1/models").json()
        seed_info = next(
            row
            for row in lines(prior / "PHASE_03G/work/h15/seed-95311/histgb-h15/route-events.jsonl")
            if row["kind"] == "initial_eta"
        )
        edges = seed_info["actual_edges"]
        registry = models[0]
        forecast = {
            "network_id": "van-thanh-v2",
            "network_sha256": sha,
            "registry_id": registry["registry_id"],
            "edge_id": registry.get("edge_id", "1030367238#2"),
            "feature_end_s": 60,
            "target_s": 360,
            "issued_at_s": 60,
            "as_of_s": 61,
            "horizon_s": 300,
            "features": {
                "speed_mps": 11.0,
                "length_m": 80.0,
                "speed_limit_mps": 13.9,
                "lane_count": 2.0,
                "in_degree": 1.0,
                "out_degree": 1.0,
                "direction_sin": 0.0,
                "direction_cos": 1.0,
            },
        }
        assert http("POST", "/v1/forecast", json=forecast).json()["quality_status"] == "AVAILABLE"
        assert (
            http("POST", "/v1/forecast", json=forecast | {"as_of_s": 200}).json()["reason"]
            == "STALE_FORECAST"
        )
        route = {
            "network_id": "van-thanh-v2",
            "network_sha256": sha,
            "origin_edge": edges[0],
            "destination_edge": edges[-1],
            "vehicle_type": "car",
            "departure_s": 900,
        }
        assert http("POST", "/v1/routing", json=route).json()["routes"]
        trip = {
            "network_id": "van-thanh-v2",
            "network_sha256": sha,
            "original_route": edges,
            "vehicle_type": "car",
            "original_departure_s": 2000,
            "earliest_s": 1700,
            "latest_s": 2300,
            "as_of_s": 1700,
            "preferred_arrival_s": 2400,
        }
        assert http("POST", "/v1/departures", json=trip).json()["status"] == "KEEP_ORIGINAL"
        assert (
            http("POST", "/v1/departures", json=trip | {"mode": "D4"}).json()["status"] == "BLOCKED"
        )
        http("POST", "/v1/mock/sessions", 201, record=False, json={"ttl_s": 20})
        http("POST", "/v1/mock/consents", record=False, json={"scopes": ["schedule"], "ttl_s": 10})
        http("POST", "/v1/departures", json=trip | {"opted_in": True})
        http("POST", "/v1/mock/consents/revoke", record=False)
        http("POST", "/v1/mock/session/logout", record=False)
        assert http("GET", "/v1/mock/session", record=False).json()["mode"] == "GUEST"
        http("GET", "/v1/catalog", 403, record=False, headers={"Origin": "http://example.test"})
        http("POST", "/v1/runs", 413, record=False, content=b"x" * 40000)
        invalid = {
            "scenario_id": "V2-S3",
            "network_id": "van-thanh-v2",
            "load": "low",
            "seed": 95321,
        }
        http("POST", "/v1/runs", 422, json=invalid)
        http(
            "POST",
            "/v1/runs",
            422,
            json=invalid
            | {"scenario_id": "S2-ROUTING-PILOT", "forecast": "h15", "model_version": "0" * 64},
        )

        results = []
        scenarios = [
            ("s0-v2", "S0", "van-thanh-v2", "off", False),
            ("s1-v2", "S1-SINGLE", "van-thanh-v2", "off", False),
            ("s2-routing", "S2-ROUTING-PILOT", "van-thanh-v2", "h15", False),
            ("s2-departure", "S2-DEPARTURE-PILOT", "van-thanh-v2", "off", False),
            ("s3", "S3-FIXTURE", "dpla-lab-v1", "off", False),
            ("s3-stream-off", "S3-FIXTURE", "dpla-lab-v1", "off", False),
            ("s3-off", "S3-DPLA-OFF", "dpla-lab-v1", "off", False),
            ("cancel", "S3-FIXTURE", "dpla-lab-v1", "off", True),
        ]
        for case, scenario, network, h, do_cancel in scenarios:
            payload = {
                "scenario_id": scenario,
                "network_id": network,
                "seed": 95321,
                "load": "low" if network == "van-thanh-v2" else "peak",
                "forecast": h,
                "streaming": case != "s3-stream-off",
            }
            headers = {"Idempotency-Key": "phase04-" + case}
            run = http("POST", "/v1/runs", 202, json=payload, headers=headers).json()["run_id"]
            if case == "s0-v2":
                duplicate = http("POST", "/v1/runs", 202, json=payload, headers=headers)
                assert duplicate.json()["run_id"] == run
                http("POST", "/v1/runs", 409, json=payload | {"seed": 95322}, headers=headers)
            outcome = finish_run(run, case, work / (case + "-ws.jsonl"), cancel=do_cancel)
            print(json.dumps(outcome), flush=True)
            results.append(outcome)
            write(work / "runs-progress.json", results)
            http("GET", "/v1/runs/" + run)
            http("GET", f"/v1/runs/{run}/events?after=0&limit=2")
            if not do_cancel:
                http("GET", f"/v1/runs/{run}/replay?limit=2")
            if case == "s3":
                http("GET", f"/v1/research/dpla?run_id={run}")
                assert (
                    http("GET", f"/v1/research/cms?run_id={run}").json()["status"]
                    == "REFERENCE_ONLY"
                )
                http("GET", f"/v1/runs/{run}/artifacts")
                exported = http("GET", f"/v1/runs/{run}/export", record=False)
                raw = exported.content
                assert hashlib.sha256(raw).hexdigest() == exported.headers["X-Artifact-SHA256"]
                with ZipFile(io.BytesIO(raw)) as archive:
                    assert archive.testzip() is None and "kpi.parquet" in archive.namelist()
                (work / "sample-export.zip").write_bytes(raw)

        pair = [
            next(row["run_id"] for row in results if row["case"] == case)
            for case in ("s3", "s3-stream-off")
        ]
        a, b = [read(data / "runs" / run / "unified-manifest.json")["artifacts"] for run in pair]
        parity = {
            key: a[key] == b[key]
            for key in (
                "raw/scientific-summary.json",
                "raw/trips.csv",
                "raw/network-series.csv",
                "raw/group-kpis.json",
            )
        }
        assert all(parity.values()), parity
        for alias in ("archive-fixture", "archive-routing", "archive-departure", "archive-unified"):
            assert http("GET", f"/v1/runs/{alias}/replay?limit=2").json()["integrity"] == "VERIFIED"
        for view in range(1, 6):
            http("GET", f"/v1/dashboard/{view}?run_id={pair[0]}", record=False)
        for view in range(1, 11):
            http("GET", f"/v1/citizen/{view}", record=False)
        http("GET", f"/v1/twin/what-if?run_id={pair[0]}&other_run_id={pair[1]}", record=False)
        http("GET", f"/v1/twin/mirror?run_id={pair[0]}&limit=1", record=False)

        # Corrupt only the pilot's own sample artifact, restore it after the negative case.
        target = data / "runs" / pair[0] / "raw/trips.csv"
        original = target.read_bytes()
        try:
            target.write_bytes(original + b"\n")
            assert (
                http("GET", f"/v1/runs/{pair[0]}/replay", 409).json()["error"]["code"]
                == "REPLAY_INTEGRITY_FAILED"
            )
        finally:
            target.write_bytes(original)
        assert http("GET", f"/v1/runs/{pair[0]}/artifacts").json()["status"] == "VERIFIED"

        def concurrent(_):
            t = time.perf_counter()
            res = client.get("/v1/catalog")
            assert res.status_code == 200
            return time.perf_counter() - t

        with ThreadPoolExecutor(max_workers=4) as ex:
            concurrency = list(ex.map(concurrent, range(20)))
        for row in results:
            sizes.append(
                sum(
                    p.stat().st_size
                    for p in (data / "runs" / row["run_id"]).rglob("*")
                    if p.is_file()
                )
            )
        write(
            work / "results.json",
            {
                "runs": results,
                "parity": parity,
                "http_timings": timings,
                "concurrent_20_4_p50_s": statistics.median(concurrency),
                "concurrent_20_4_max_s": max(concurrency),
                "sampled_peak_process_tree_rss_bytes": high_memory[0],
                "backend_parent_cpu_s": sum(server.cpu_times()[:2]) - initial_cpu,
                "database_bytes": (data / "metadata.sqlite3").stat().st_size,
                "run_artifact_sizes_bytes": sizes,
                "status": "PASS",
            },
        )
    finally:
        stop.set()
        watch.join(timeout=2)
        client.close()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("base")
    p.add_argument("work", type=Path)
    p.add_argument("prior", type=Path)
    p.add_argument("data", type=Path)
    args = p.parse_args()
    args.work.mkdir(parents=True)
    measure(args.base, args.work, args.prior, args.data)


if __name__ == "__main__":
    main()
