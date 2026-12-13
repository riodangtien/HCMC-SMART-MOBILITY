"""Build, run and verify the registered Phase 03E.0 SUMO fixture."""

import argparse
import json
import random
import subprocess
import time
from pathlib import Path
from xml.etree import ElementTree as ET

import psutil
import sumolib

from scripts.prepare_network import sha256
from scripts.run_smoke import ROOT, sumo_binary, write_json
from services.signal_control.multi import JunctionController, SignalNetwork
from services.signal_control.network import read_network
from services.signal_control.research_metrics import capacity_vc, delay_summary
from services.simulation import engine
from services.simulation.kpi import edge_table, trip_table

PLAN = ROOT / "simulation/configs/phase03e0-preregister.json"
SITES = ("C0", "C1", "C2")
ARTERY = ("a0", "a1", "a2", "a3")


def xml(path, root):
    ET.indent(root)
    ET.ElementTree(root).write(path, encoding="utf-8", xml_declaration=True)


def build(destination):
    destination.mkdir(parents=True)
    nodes = ET.Element("nodes")
    edges = ET.Element("edges")
    joins = ET.Element("connections")
    for name, x in zip(("west", *SITES, "east"), range(-250, 751, 250), strict=True):
        ET.SubElement(
            nodes,
            "node",
            id=name,
            x=str(x),
            y="0",
            type="traffic_light" if name in SITES else "priority",
        )
    main_nodes = ("west", *SITES, "east")
    for i, (start, end) in enumerate(zip(main_nodes, main_nodes[1:], strict=False)):
        ET.SubElement(edges, "edge", {"id": ARTERY[i], "from": start, "to": end, "speed": "13.89"})
    for i, center in enumerate(SITES):
        for node, y in ((f"s{i}", -220), (f"n{i}", 220)):
            ET.SubElement(nodes, "node", id=node, x=str(i * 250), y=str(y))
        for edge, start, end in ((f"in{i}", f"s{i}", center), (f"out{i}", center, f"n{i}")):
            ET.SubElement(edges, "edge", {"id": edge, "from": start, "to": end, "speed": "11.11"})
        for start, end in ((ARTERY[i], ARTERY[i + 1]), (f"in{i}", f"out{i}")):
            ET.SubElement(
                joins, "connection", {"from": start, "to": end, "fromLane": "0", "toLane": "0"}
            )
    for name, root in (("nodes", nodes), ("edges", edges), ("connections", joins)):
        xml(destination / f"{name}.xml", root)
    run = subprocess.run(
        [
            sumo_binary("netconvert"),
            "-n",
            "nodes.xml",
            "-e",
            "edges.xml",
            "-x",
            "connections.xml",
            "--no-turnarounds",
            "true",
            "-o",
            "network.generated.net.xml",
        ],
        cwd=destination,
        capture_output=True,
        text=True,
        timeout=30,
    )
    (destination / "netconvert.log").write_text(run.stdout + run.stderr, encoding="utf-8")
    run.check_returncode()
    original = destination / "network.generated.net.xml"
    graph = ET.parse(original).getroot()
    detector = ET.Element("additional")
    changes = []
    for logic in graph.findall("tlLogic"):
        name = logic.attrib["id"]
        index = SITES.index(name)
        movements = sorted(
            (dict(c.attrib) for c in graph.findall("connection") if c.get("tl") == name),
            key=lambda row: int(row["linkIndex"]),
        )
        if len(movements) != 2:
            raise ValueError(f"Expected two explicit straight controlled movements at {name}.")
        previous = [dict(row.attrib) for row in logic.findall("phase")]
        logic[:] = []
        for m in movements:
            main = m["from"] == ARTERY[index]
            state = "".join("G" if r == m else "r" for r in movements)
            green = (22 + index) if main else (20 - index)
            ET.SubElement(logic, "phase", duration=str(green), state=state)
            ET.SubElement(logic, "phase", duration="3", state=state.replace("G", "y"))
            ET.SubElement(logic, "phase", duration="2", state="rr")
            lane = m["from"] + "_" + m["fromLane"]
            ET.SubElement(
                detector,
                "laneAreaDetector",
                id=f"e2-{lane}",
                lane=lane,
                pos="-91",
                length="90",
                file="detector-aggregates.xml",
                period="15",
            )
        changes.append(
            {
                "id": name,
                "before": previous,
                "after": [dict(row.attrib) for row in logic],
                "controlled_movements": movements,
            }
        )
    network = destination / "network.net.xml"
    xml(network, graph)
    xml(destination / "detectors.add.xml", detector)
    audit = read_network(network, destination / "detectors.add.xml")
    if set(audit["eligible"]) != set(SITES):
        raise ValueError([(site["id"], site["excluded_reasons"]) for site in audit["sites"]])
    write_json(destination / "audit.json", audit)
    write_json(
        destination / "network-diff.json",
        {
            "source": "synthetic geometry, explicit straight movements; netconvert base",
            "ancestor_sha256": sha256(original),
            "final_sha256": sha256(network),
            "phase_program_changes": changes,
            "connections_changed": False,
            "v2_modified": False,
        },
    )


def generate(output, plan, profile, load, seed):
    rng = random.Random(seed)
    root = ET.Element("routes")
    routes = {"main": ARTERY, **{f"cross{i}": (f"in{i}", f"out{i}") for i in range(3)}}
    params = {
        "car": ("passenger", "4.5"),
        "motorcycle": ("motorcycle", "2"),
        "bus": ("bus", "11"),
        "ambulance": ("emergency", "5.5"),
    }
    for kind, (vclass, length) in params.items():
        ET.SubElement(
            root,
            "vType",
            id=kind,
            vClass=vclass,
            length=length,
            speedFactor="1",
            speedDev="0",
            sigma="0.25",
        )
    for route, edges in routes.items():
        ET.SubElement(root, "route", id=route, edges=" ".join(edges))
    rows = []
    for i in range(load):
        t = rng.uniform(0, plan["demand_horizon_s"])
        early, late = plan["profiles"][profile]
        main = rng.random() < (early if t < plan["demand_horizon_s"] / 2 else late)
        direction = "main" if main else f"cross{rng.randrange(3)}"
        kind = rng.choices(tuple(params), weights=(30, 64, 5, 1))[0]
        rows.append((round(t, 2), i, direction, kind))
    for t, i, direction, kind in sorted(rows):
        ET.SubElement(
            root,
            "vehicle",
            id=f"v{i:05}",
            type=kind,
            route=direction,
            depart=f"{t:.2f}",
            departSpeed="max",
        )
    xml(output / "demand.rou.xml", root)
    return routes


def metrics(bundle, output, cutoff, routes, plan, signals, events):
    network = sumolib.net.readNet(str(bundle / "network.net.xml"))
    freeflow = {
        key: sum(
            network.getEdge(edge).getLength() / network.getEdge(edge).getSpeed() for edge in edges
        )
        for key, edges in routes.items()
    }
    paths = {
        v.attrib["id"]: v.attrib["route"]
        for v in ET.parse(output / "demand.rou.xml").getroot().findall("vehicle")
    }
    trips = trip_table(output / "demand.rou.xml", output / "tripinfo.xml", cutoff)
    data = [
        {
            "type": tr.vehicle_type,
            "arrival_s": float(tr.arrival_s) if tr.completed else None,
            "departed": tr.departure_s == tr.departure_s and tr.departure_s is not None,
            "scheduled_s": tr.schedule_s,
            "free_flow_s": freeflow[paths[tr.vehicle_id]],
        }
        for tr in trips.itertuples(index=False)
    ]
    trips.assign(route=trips["vehicle_id"].map(paths)).to_csv(output / "trips.csv", index=False)
    result = delay_summary(data, cutoff, plan["occupancy"], plan["sensitivity_weights"])
    result.update(events)
    result["synthetic_capacity"] = []
    counts = edge_table(output / "edge-metrics.xml")
    audit = json.loads((bundle / "audit.json").read_text(encoding="utf-8"))
    for site in audit["sites"]:
        path = output / "junctions" / site["id"] / "signal-timeline.jsonl"
        lamps = [json.loads(row)["lamps"] for row in path.read_text(encoding="utf-8").splitlines()][
            1:
        ]
        for idx, movements in site["links"].items():
            for movement in movements:
                edge = movement["from_edge"]
                count = counts.loc[counts["edge_id"] == edge, "entered_veh"].sum()
                values = capacity_vc(
                    float(count),
                    cutoff,
                    3600 / plan["capacity"]["headway_s"],
                    sum(row[int(idx)] == "G" for row in lamps),
                    len(lamps),
                )
                result["synthetic_capacity"].append(
                    {"junction_id": site["id"], "link": int(idx), "edge": edge, **values}
                )
    result["actual_safety_violations"] = sum(s["safety_violations"] for s in signals.values())
    return result


def one(bundle, output, plan, stage, case, policy, fault=None):
    output.mkdir(parents=True)
    audit = read_network(bundle / "network.net.xml", bundle / "detectors.add.xml")
    graph_sha = audit["network_sha256"]
    compiled = {
        "network_sha256": graph_sha,
        "file_sha256": sha256(PLAN),
        "registry_id": "synthetic-no-histgb",
        "settings": {
            **plan["timings"],
            "forecast_ttl_s": plan["forecast"]["ttl_s"],
            "forecast_period_s": plan["forecast"]["period_s"],
            "forecast_weight": plan["forecast"]["weight"],
        },
    }
    net = sumolib.net.readNet(str(bundle / "network.net.xml"))
    speeds = {e.getID(): e.getSpeed() for e in net.getEdges()}
    controllers = (
        JunctionController(
            site,
            compiled,
            policy,
            {"a1": "C1", "a2": "C2"},
            speeds,
            plan,
            fault if site["id"] == "C1" else None,
        )
        for site in audit["sites"]
    )
    controllers = SignalNetwork(controllers, disconnect_s=60 if fault == "disconnect" else None)
    wall = time.perf_counter()
    manifest = {
        "schema_version": 2,
        "run_id": output.name,
        "stage": stage,
        **case,
        "policy": policy,
        "fault": fault,
        "scenario_id": "S0-FIXTURE" if policy == "fixed" else "S1-FIXTURE",
        "network_sha256": graph_sha,
        "plan_sha256": sha256(PLAN),
        "model": compiled["registry_id"],
        "forecast_identity": plan["forecast"]["identity"] if policy == "forecast-on" else None,
        "demand": {"profile": case["profile"]},
        "max_steps": plan["max_steps"],
        "steps": 0,
        "signal_bundle": str(bundle.resolve()),
        "config": plan,
        "resources": {
            "host_available_min_bytes": psutil.virtual_memory().available,
            "sumo_sampled_rss_max_bytes": 0,
        },
        "code": engine.git_state(),
        "status": "failed",
    }
    try:
        routes = generate(output, plan, **case)
        engine.instrument(bundle, output)
        manifest["input_sha256"] = {
            filename: sha256(output / filename)
            for filename in ("demand.rou.xml", "instrumentation.add.xml")
        }
        _, events = engine.simulate(
            output,
            bundle,
            manifest,
            plan["max_steps"],
            plan["wall_limit_s"],
            plan["snapshot_limit"],
            controllers,
        )
        manifest["signals"] = controllers.close()
        result = metrics(
            bundle, output, manifest["steps"], routes, plan, manifest["signals"], events
        )
        write_json(output / "kpi.json", result)
        manifest["status"] = "completed"
    except Exception as exc:
        manifest["error"] = f"{type(exc).__name__}: {exc}"
        manifest["signals"] = controllers.close()
    finally:
        manifest["wall_s"] = time.perf_counter() - wall
        manifest["streams"] = {
            p.relative_to(output).as_posix(): sha256(p)
            for p in sorted(output.rglob("*"))
            if p.is_file()
        }
        manifest["bytes"] = sum(p.stat().st_size for p in output.rglob("*") if p.is_file())
        write_json(output / "manifest.json", manifest)
    return manifest


def verify(run):
    data = json.loads((run / "manifest.json").read_text(encoding="utf-8-sig"))
    if data.get("schema_version", 1) == 1:
        return {
            "status": "LEGACY_READ_ONLY",
            "run_id": data["run_id"],
            "schema_version": 1,
            "integrity": "apply the original run verifier",
        }
    if data["schema_version"] != 2:
        raise ValueError("Unknown replay version.")
    fixture = run.resolve().parent.parent / "fixture" / "network.net.xml"
    if fixture.is_file() and sha256(fixture) != data["network_sha256"]:
        raise ValueError("Replay fixture network hash mismatch.")
    for relative, expected in data["streams"].items():
        candidate = (run / relative).resolve()
        if (
            not candidate.is_relative_to(run.resolve())
            or not candidate.is_file()
            or sha256(candidate) != expected
        ):
            raise ValueError(f"Unverified replay stream: {relative}")
    expected_streams = {"kpi.json", "snapshots.jsonl", "events.jsonl", "demand.rou.xml"}
    for site in SITES:
        expected_streams.update(
            f"junctions/{site}/{name}.jsonl"
            for name in ("signal-timeline", "closed-minutes", "decisions")
        )
    if data["status"] == "completed" and not expected_streams <= data["streams"].keys():
        raise ValueError("Completed replay is missing mandatory streams.")
    return {
        "status": "PASS",
        "run_id": data["run_id"],
        "schema_version": 2,
        "run_status": data["status"],
        "files": len(data["streams"]),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "command",
        choices=("fixture", "development", "validation", "independent", "faults", "replay"),
    )
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    root = args.directory.resolve()
    if args.command == "replay":
        print(json.dumps(verify(root)))
        return
    bundle = root / "fixture"
    if args.command == "fixture":
        build(bundle)
        return
    plan = json.loads(PLAN.read_text(encoding="utf-8"))
    command = args.command
    if command == "validation":
        stages = ("development",)
    elif command == "independent":
        stages = ("development", "validation")
    else:
        stages = ()
    for stage in stages:
        gate_file = root / stage / "stage.json"
        if (
            not gate_file.is_file()
            or json.loads(gate_file.read_text(encoding="utf-8"))["status"] != "PASS"
        ):
            raise RuntimeError(f"Missing PASS gate from {stage}.")
    stage_dir = root / command
    stage_dir.mkdir()
    if command == "independent":
        cases = [
            {"profile": p, "load": n, "seed": s}
            for p in plan["profiles"]
            for n in plan["loads"]
            for s in plan["independent_seeds"]
        ]
    else:
        cases = plan.get(command, plan["development"])
    treatments = (
        [(p, None) for p in plan["policies"]]
        if command != "faults"
        else [
            ("forecast-on", x)
            for x in ("stale", "missing-detector", "policy-exception", "forecast-unavailable")
        ]
    )
    status = "PASS"
    recorded = []
    for case in cases:
        demand = set()
        for policy, fault in treatments:
            label = f"{case['profile']}-{case['load']}-{case['seed']}-{fault or policy}"
            output = stage_dir / label
            result = one(bundle, output, plan, command, case, policy, fault)
            actual = sum(s["safety_violations"] for s in result["signals"].values())
            summary = {
                "id": label,
                "status": result["status"],
                "safety_violations": actual,
                "wall_s": result["wall_s"],
                "error": result.get("error"),
            }
            recorded.append(summary)
            if result["status"] == "completed":
                verify(output)
                kpi = json.loads((output / "kpi.json").read_text(encoding="utf-8"))
                demand.add(result["input_sha256"]["demand.rou.xml"])
                if kpi["collision_vehicle_involvements"] or kpi["scheduled"] != case["load"]:
                    status = "FAIL"
            else:
                status = "FAIL"
            print(json.dumps(summary), flush=True)
            if actual or (status != "PASS" and command != "independent"):
                break
        if len(demand) != 1:
            status = "FAIL"
        if actual or (status != "PASS" and command != "independent"):
            break
    write_json(
        stage_dir / "stage.json",
        {"status": status, "runs": recorded, "registered_runs": len(cases) * len(treatments)},
    )
    if status != "PASS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
