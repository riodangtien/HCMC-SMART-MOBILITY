"""Run or replay registered, offline SUMO signal-control experiments."""

import argparse
import json
import subprocess
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET

from sumolib.miscutils import getFreeSocketPort

from scripts.prepare_network import sha256
from scripts.run_smoke import ROOT, build_network, sumo_binary, write_json
from services.signal_control.controller import SignalController
from services.signal_control.network import read_network
from services.signal_control.policies import POLICIES
from services.simulation.engine import connection_to_sumo, run

BUNDLE = ROOT / "datasets/processed/van-thanh-v2"
FOCUS = ROOT / "datasets/metadata/van-thanh-study.json"
PLAN = ROOT / "simulation/configs/phase03d-pilot.json"
DATA = ROOT / "outputs/phase03c-dataset-v2"
MODELS = ROOT / "outputs/phase03c-models-v2-ready"


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def recorded(path):
    with path.open(encoding="utf-8") as source:
        return [json.loads(row) for row in source]


def plan_load(bundle=BUNDLE):
    plan = read_json(PLAN)
    plan["file_sha256"] = sha256(PLAN)
    audit = read_network(bundle / "network.net.xml", bundle / "detectors.add.xml", FOCUS)
    if (
        audit["network_sha256"] != plan["network_sha256"]
        or plan["junction"] not in audit["eligible"]
        or plan["policies"] != list(POLICIES)
    ):
        raise ValueError("Audited pilot graph or controller registration changed.")
    site = next(site for site in audit["sites"] if site["id"] == plan["junction"])
    return plan, site, audit


def fixture(directory):
    directory.mkdir(parents=True, exist_ok=False)
    build_network(directory)
    network = directory / "network.net.xml"
    graph = ET.parse(directory / "smoke.net.xml")
    logic = graph.getroot().find("tlLogic")
    incoming = {
        str(c.get("from")) + "_" + str(c.get("fromLane"))
        for c in graph.getroot().findall("connection")
        if c.get("tl") == "center"
    }
    phase_states = [p.get("state") for p in logic.findall("phase") if "G" in p.get("state")]
    assert len(phase_states) == 2
    for phase in list(logic):
        logic.remove(phase)
    for state in phase_states:
        ET.SubElement(logic, "phase", duration="20", state=state)
        ET.SubElement(
            logic, "phase", duration="3", state="".join("y" if c == "G" else "r" for c in state)
        )
        ET.SubElement(logic, "phase", duration="2", state="r" * len(state))
    graph.write(network, encoding="utf-8", xml_declaration=True)
    detector = directory / "detectors.add.xml"
    detectors = ET.Element("additional")
    for idx, lane in enumerate(sorted(incoming)):
        ET.SubElement(
            detectors,
            "laneAreaDetector",
            id=f"q{idx}",
            lane=lane,
            pos="-80",
            length="75",
            file="fixture-e2.xml",
            period="60",
        )
    ET.ElementTree(detectors).write(detector, encoding="utf-8", xml_declaration=True)
    audit = read_network(network, detector)
    write_json(directory / "audit.json", audit)
    if audit["eligible"] != ["center"]:
        raise ValueError(audit["sites"][0]["excluded_reasons"])
    plan = {
        "network_sha256": audit["network_sha256"],
        "registry_id": "fixture-no-forecast",
        "file_sha256": sha256(network),
        "settings": {
            "green_min_s": 10,
            "green_max_s": 26,
            "yellow_s": 3,
            "all_red_s": 2,
            "waiting_limit_s": 36,
            "spillback_occupancy_pct": 70,
            "period_s": 5,
            "forecast_weight": 2.5,
            "forecast_period_s": 60,
            "forecast_ttl_s": 60,
        },
    }
    results = []
    for policy in ("fixed", "actuated", "pressure"):
        output = directory / policy
        output.mkdir()
        port = getFreeSocketPort()
        command = [
            sumo_binary("sumo"),
            "--net-file",
            str(network.resolve()),
            "--route-files",
            str(ROOT / "simulation/routes/smoke.rou.xml"),
            "--additional-files",
            str(detector.resolve()),
            "--remote-port",
            str(port),
            "--no-step-log",
            "true",
            "--seed",
            "7100",
            "--tripinfo-output",
            "tripinfo.xml",
        ]
        controller = SignalController(audit["sites"][0], plan, policy)
        manifest = {
            "run_id": f"fixture-{policy}",
            "seed": 7100,
            "network_sha256": sha256(network),
            "signal_bundle": str(directory),
            "signal_output": str(output),
            "demand": {"profile": "morning"},
            "status": "failed",
            "steps": 0,
        }
        with (output / "sumo.log").open("w", encoding="utf-8") as log:
            with subprocess.Popen(
                command, cwd=output, stdout=log, stderr=subprocess.STDOUT
            ) as proc:
                link = None
                try:
                    link = connection_to_sumo(port, proc)
                    controller.start(link, output, manifest)
                    for second in range(1, 151):
                        manifest["steps"] = second
                        link.simulationStep()
                        controller.step(second)
                    manifest["status"] = "completed"
                finally:
                    try:
                        if link:
                            link.close(wait=False)
                        proc.wait(timeout=10)
                    finally:
                        if proc.poll() is None:
                            proc.kill()
                            proc.wait(timeout=5)
                        controller.close(manifest)
                        write_json(output / "manifest.json", manifest)
        results.append(manifest)
    write_json(directory / "fixture-result.json", results)
    return results


def one(bundle, directory, plan, site, case, policy, prefix, suffix="", show_progress=False):
    run_id = f"{prefix}-{case['id']}-{policy}{suffix}"
    controller = SignalController(site, plan, policy, DATA, MODELS)
    if show_progress:

        def progress_step(second):
            if second % 600 == 0:
                print(
                    json.dumps(
                        {
                            "mode": "LIVE SIMULATION",
                            "run_id": run_id,
                            "policy": policy,
                            "sim_time_s": second,
                            "max_sim_s": plan["limits"]["max_sim_s"],
                        }
                    ),
                    flush=True,
                )

        controller.on_progress = progress_step
    try:
        return run(
            bundle,
            directory,
            run_id,
            case["profile"],
            case["trips"],
            case["seed"],
            plan["limits"]["max_sim_s"],
            plan["limits"]["wall_s"],
            25,
            control=controller,
        )
    except Exception:
        evidence = directory / run_id / "manifest.json"
        if not evidence.is_file():
            raise
        failure = read_json(evidence)
        if failure["status"] != "failed":
            raise
        return failure


def clear_gate(run_record, plan, smoke):
    signals = run_record.get("signal", {})
    return (
        run_record["status"] == "completed"
        and signals["safety_violations"] == 0
        and (
            not smoke
            or (
                run_record["kpi"]["completion_rate"] >= plan["limits"]["min_completion_smoke"]
                and run_record["kpi"]["collision_vehicle_involvements"] == 0
                and signals["decision_latency_p95_ms"] <= plan["limits"]["controller_p95_ms"]
            )
        )
    )


def progress(row):
    print(
        json.dumps(
            {
                "run": row["run_id"],
                "status": row["status"],
                "completion": (row["kpi"] or {}).get("completion_rate"),
                "signal": row.get("signal", {}),
                "errors": row["errors"],
            },
            ensure_ascii=False,
        ),
        flush=True,
    )


def fixture_gate(evidence):
    rows = read_json(evidence)
    return (
        len(rows) == 3
        and {r["control_policy"] for r in rows} == {"fixed", "actuated", "pressure"}
        and all(
            r["status"] == "completed"
            and r["signal"]["phase_transitions"] > 4
            and r["signal"]["safety_violations"] == 0
            for r in rows
        )
    )


def batch(bundle, directory, fixture_evidence, prefix):
    plan, site, audit = plan_load(bundle)
    if not fixture_gate(fixture_evidence):
        raise ValueError("Fixture gate failed before pilot.")
    directory.mkdir(parents=True, exist_ok=False)
    ledger = {
        "plan_sha256": plan["file_sha256"],
        "network_sha256": plan["network_sha256"],
        "fixture_evidence_sha256": sha256(fixture_evidence),
        "runs": [],
        "status": "in_progress",
    }
    write_json(directory / "signal-network-audit.json", audit)
    try:
        for case in plan["cases"]:
            case_rows = []
            for policy in plan["policies"]:
                row = one(bundle, directory, plan, site, case, policy, prefix)
                progress(row)
                case_rows.append(row)
                ledger["runs"].append(row)
                write_json(directory / "experiment.json", ledger)
            if case["id"] == "smoke" and not all(clear_gate(row, plan, True) for row in case_rows):
                ledger["status"] = "blocked_smoke"
                raise RuntimeError("Smoke gate failed; later cases were not started.")
            if any(row.get("signal", {}).get("safety_violations") for row in case_rows):
                ledger["status"] = "blocked_safety"
                raise RuntimeError("Observed safety violation; later cases were not started.")
        pair = plan["additional_replay"]
        case = next(c for c in plan["cases"] if c["id"] == pair["case"])
        replay = one(bundle, directory, plan, site, case, pair["policy"], prefix, "-repeat")
        progress(replay)
        ledger["replay_run"] = replay
        ledger["status"] = "executed" if clear_gate(replay, plan, False) else "replay_failed"
    finally:
        write_json(directory / "experiment.json", ledger)
    return ledger


def playback(directory, start=0, end=None):
    manifest = read_json(directory / "manifest.json")
    trace = [
        row
        for row in recorded(directory / "signal-timeline.jsonl")
        if row["time_s"] >= start and (end is None or row["time_s"] <= end)
    ]
    decisions = [
        row
        for row in recorded(directory / "decisions.jsonl")
        if row["time_s"] >= start and (end is None or row["time_s"] <= end)
    ]
    path = directory / "snapshots.jsonl"
    snapshots = (
        [
            row
            for row in recorded(path)
            if row["sim_time_s"] >= start and (end is None or row["sim_time_s"] <= end)
        ]
        if path.is_file()
        else []
    )
    return {
        "mode": "RECORDED REPLAY",
        "manifest": manifest,
        "timeline": trace,
        "decisions": decisions,
        "snapshots": snapshots,
        "counts_by_reason": dict(Counter(row["approval"]["reason"] for row in decisions)),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    f = commands.add_parser("fixture")
    f.add_argument("output", type=Path)
    pilot = commands.add_parser("pilot")
    pilot.add_argument("output", type=Path)
    pilot.add_argument("--prefix", default="phase03d")
    pilot.add_argument("--fixture-report", required=True, type=Path)
    pilot.add_argument("--bundle", type=Path, default=BUNDLE)
    live = commands.add_parser("run")
    live.add_argument("output", type=Path)
    live.add_argument("--policy", choices=POLICIES, nargs="+", required=True)
    live.add_argument(
        "--profile", choices=("offpeak", "morning", "afternoon", "dense"), required=True
    )
    live.add_argument("--trips", type=int, choices=(100, 500, 1000, 2500), required=True)
    live.add_argument("--seed", type=int, required=True)
    live.add_argument("--run-prefix", default="demo")
    rec = commands.add_parser("replay")
    rec.add_argument("run", type=Path)
    rec.add_argument("--start", type=int, default=0)
    rec.add_argument("--end", type=int)
    rec.add_argument("--export", type=Path)
    options = parser.parse_args()
    if options.command == "fixture":
        print(json.dumps([r["signal"] for r in fixture(options.output)]))
    elif options.command == "pilot":
        batch(options.bundle, options.output, options.fixture_report, options.prefix)
    elif options.command == "run":
        plan, site, _ = plan_load()
        case = {
            "id": "live",
            "profile": options.profile,
            "trips": options.trips,
            "seed": options.seed,
        }
        options.output.mkdir(parents=True, exist_ok=True)
        print("LIVE SIMULATION")
        for policy in dict.fromkeys(options.policy):
            progress(
                one(
                    BUNDLE,
                    options.output,
                    plan,
                    site,
                    case,
                    policy,
                    options.run_prefix,
                    show_progress=True,
                )
            )
    else:
        result = playback(options.run, options.start, options.end)
        if options.export:
            write_json(options.export, result)
        else:
            print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
