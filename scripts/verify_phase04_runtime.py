"""Measure reconnect independently from a synchronous client's close handshake."""

import argparse
import json
import socket
import time
from collections import Counter
from datetime import datetime
from pathlib import Path
from uuid import uuid4

import httpx
from websockets.sync.client import connect


def wait_for(probe, limit=35):
    deadline = time.monotonic() + limit
    while time.monotonic() < deadline:
        result = probe()
        if result:
            return result
        time.sleep(0.15)
    raise TimeoutError("runtime probe timed out")


def run(client, scenario="S0", network="van-thanh-v2", load="low"):
    response = client.post(
        "/v1/runs",
        headers={"Idempotency-Key": str(uuid4())},
        json={
            "scenario_id": scenario,
            "network_id": network,
            "load": load,
            "seed": 95321,
        },
    )
    response.raise_for_status()
    return response.json()["run_id"]


def reconnect(client, origin, folder, abrupt, close_timeout=10):
    run_id = run(client)
    http = f"/v1/runs/{run_id}"
    addr = origin.replace("http://", "ws://", 1) + http + "/events"
    counts = Counter()
    cursor = 0
    ages = []
    started = time.perf_counter()
    with (folder / f"reconnect-{abrupt}-{close_timeout}.jsonl").open(
        "x", encoding="utf-8"
    ) as transcript:

        def inspect(ws):
            nonlocal cursor
            message = json.loads(ws.recv(timeout=30))
            if message["type"] == "event":
                event = message["event"]
                assert event["sequence"] == cursor + 1, (cursor, event["sequence"])
                cursor += 1
                ages.append(
                    time.time() - datetime.fromisoformat(event["wall_time_utc"]).timestamp()
                )
                counts[event["kind"]] += 1
            else:
                counts[message["type"]] += 1
            transcript.write(json.dumps(message, ensure_ascii=False) + "\n")
            return message

        with connect(addr, origin=origin, max_queue=16, close_timeout=close_timeout) as first:
            while cursor < 40:
                inspect(first)
            state = client.get(http).json()
            assert state["state"] == "RUNNING", state
            time.sleep(0.15)  # Let the deliberately slow reader fill its receive buffer.
            receive_frames = first.recv_messages.frames.qsize()
            cut = time.perf_counter()
            if abrupt:
                first.socket.shutdown(socket.SHUT_RDWR)
        close_s = time.perf_counter() - cut
        opening = time.perf_counter()
        with connect(f"{addr}?after={cursor}", origin=origin, max_queue=16) as resumed:
            handshake_s = time.perf_counter() - opening
            while True:
                message = inspect(resumed)
                if message["type"] == "event":
                    resume_s = time.perf_counter() - cut
                    break
                assert message["type"] != "gap", message
            while message["type"] != "terminal":
                assert message["type"] != "gap", message
                message = inspect(resumed)
            assert message["state"] == "COMPLETED", message
        journal = client.get(http).json()
        assert journal["last_sequence"] == cursor == message["after"]
        invalid = client.post(http + "/cancel")
        assert invalid.status_code == 409
    return {
        "run_id": run_id,
        "abrupt": abrupt,
        "client_close_timeout_s": close_timeout,
        "close_s": close_s,
        "client_receive_frames_at_cut": receive_frames,
        "handshake_s": handshake_s,
        "resume_s": resume_s,
        "age_p95_s": sorted(ages)[int((len(ages) - 1) * 0.95)],
        "events": cursor,
        "throughput_per_s": cursor / (time.perf_counter() - started),
        "counts": counts,
        "duplicates": 0,
        "gaps": 0,
        "cancel_terminal_status": 409,
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("origin", choices=("http://127.0.0.1:8000",))
    p.add_argument("output", type=Path)
    p.add_argument("--bounded", action="store_true")
    p.add_argument("--bounded-only", action="store_true")
    args = p.parse_args()
    args.output.mkdir(parents=True)
    with httpx.Client(base_url=args.origin, trust_env=False, timeout=10) as client:
        results = []
        if not args.bounded_only:
            results.extend(
                reconnect(client, args.origin, args.output, abrupt) for abrupt in (False, True)
            )
        if args.bounded or args.bounded_only:
            results.append(reconnect(client, args.origin, args.output, False, 0.5))
    (args.output / "reconnect-metrics.json").write_text(
        json.dumps(results, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(results))


if __name__ == "__main__":
    main()
