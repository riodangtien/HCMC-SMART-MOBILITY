"""Headless S0 runner. SUMO owns all movement, signals, detectors and vehicle state."""

import argparse
import hashlib
import json
import math
import platform
import re
import shutil
import subprocess
import time
from datetime import UTC, datetime
from pathlib import Path
from xml.etree import ElementTree as ET

import psutil
import sumolib
import traci
from sumolib.miscutils import getFreeSocketPort

from scripts.prepare_network import sha256
from scripts.run_smoke import ROOT, fingerprint, git_state, sample_sumo_rss, sumo_binary, write_json
from services.simulation.demand import STEP_S, write_demand
from services.simulation.kpi import export_results

SNAPSHOT_VERSION = 1
PERIOD = 60
MEMORY_LIMIT = 2 * 2**30
MIN_HOST_MEMORY = int(1.5 * 2**30)
MIN_DISK = 10 * 2**30


def instrument(bundle: Path, output: Path) -> None:
    root = ET.parse(bundle / "detectors.add.xml").getroot()
    ET.SubElement(
        root,
        "edgeData",
        {
            "id": "baseline-edge-intervals",
            "period": str(PERIOD),
            "file": "edge-metrics.xml",
            "excludeEmpty": "true",
            "withInternal": "false",
            "writeAttributes": "sampledSeconds speed density waitingTime entered left arrived",
        },
    )
    ET.indent(root)
    ET.ElementTree(root).write(
        output / "instrumentation.add.xml", encoding="utf-8", xml_declaration=True
    )


def connection_to_sumo(port: int, process: subprocess.Popen):
    link = traci.connect(
        port=port, host="127.0.0.1", proc=process, numRetries=25, waitBetweenRetries=0.20
    )
    link._socket.settimeout(15)  # TraCI 1.29.0 has no public per-connection timeout setter.
    return link


class Snapshots:
    def __init__(self, link, net, stream, run_id: str, limit: int):
        self.link = link
        self.net = net
        self.stream = stream
        self.run_id = run_id
        self.limit = limit
        self.signals = sorted(link.trafficlight.getIDList())
        self.sequence = 0

    def emit(self, sim_s: int) -> None:
        ids = sorted(self.link.vehicle.getIDList())
        selected = ids
        if self.limit and len(ids) > self.limit:
            selected = [ids[(index * len(ids)) // self.limit] for index in range(self.limit)]
        rows = []
        for entity_id in selected:
            x_m, y_m = self.link.vehicle.getPosition(entity_id)
            rows.append(
                {
                    "entity_type": "vehicle",
                    "entity_id": entity_id,
                    "x_m": x_m,
                    "y_m": y_m,
                    "heading_deg": self.link.vehicle.getAngle(entity_id),
                    "speed_mps": self.link.vehicle.getSpeed(entity_id),
                    "waiting_s": self.link.vehicle.getWaitingTime(entity_id),
                    "edge_id": self.link.vehicle.getRoadID(entity_id),
                    "traffic_light_state": None,
                }
            )
        for entity_id in self.signals:
            try:
                position = self.net.getNode(entity_id).getCoord()
            except KeyError:
                position = (None, None)
            rows.append(
                {
                    "entity_type": "traffic_light",
                    "entity_id": entity_id,
                    "x_m": position[0],
                    "y_m": position[1],
                    "heading_deg": None,
                    "speed_mps": None,
                    "waiting_s": None,
                    "edge_id": None,
                    "traffic_light_state": self.link.trafficlight.getRedYellowGreenState(entity_id),
                }
            )
        self.sequence += 1
        self.stream.write(
            json.dumps(
                {
                    "schema_version": SNAPSHOT_VERSION,
                    "run_id": self.run_id,
                    "data_class": "simulated",
                    "sequence": self.sequence,
                    "sim_time_s": sim_s,
                    "vehicles_active": len(ids),
                    "vehicles_included": len(selected),
                    "entities": rows,
                },
                allow_nan=False,
                separators=(",", ":"),
            )
            + "\n"
        )


def sample_resources(process: psutil.Process, output: Path, manifest: dict) -> None:
    current = psutil.virtual_memory().available
    resources = manifest["resources"]
    rss = sample_sumo_rss(process)
    resources["sumo_sampled_rss_max_bytes"] = max(resources["sumo_sampled_rss_max_bytes"], rss)
    resources["host_available_min_bytes"] = min(resources["host_available_min_bytes"], current)
    if current < MIN_HOST_MEMORY or rss > MEMORY_LIMIT or shutil.disk_usage(output).free < MIN_DISK:
        raise RuntimeError("Benchmark safety limit for host RAM, SUMO RSS or disk reached.")


def drive(
    link,
    process: psutil.Process,
    output: Path,
    bundle: Path,
    manifest: dict,
    limit_s: int,
    wall_deadline: float,
    snapshot_limit: int,
    control=None,
    checkpoint=None,
) -> tuple[list, dict]:
    events = {"teleport_starts": 0, "collision_vehicle_involvements": 0}
    series = []
    active = 0
    departures, arrivals = 0, 0
    observer = getattr(checkpoint, "observe", None)
    net = sumolib.net.readNet(str(bundle / "network.net.xml"))
    with (
        (output / "snapshots.jsonl").open("w", encoding="utf-8", newline="\n") as snap,
        (output / "events.jsonl").open("w", encoding="utf-8", newline="\n") as timeline,
    ):
        snapshots = Snapshots(link, net, snap, manifest["run_id"], snapshot_limit)
        snapshots.emit(0)
        series.append({"sim_time_s": 0, "active_vehicles": 0, "departures": 0, "arrivals": 0})
        for second in range(1, limit_s + 1):
            if time.perf_counter() >= wall_deadline:
                raise TimeoutError("Wall-clock simulation budget exceeded.")
            link.simulationStep()
            manifest["steps"] = second
            if checkpoint is None and control is not None:
                control.step(second)
            started = len(link.simulation.getDepartedIDList())
            finished = len(link.simulation.getArrivedIDList())
            teleports = link.simulation.getStartingTeleportIDList()
            collisions = link.simulation.getCollidingVehiclesIDList()
            departures += started
            arrivals += finished
            events["teleport_starts"] += len(teleports)
            events["collision_vehicle_involvements"] += len(collisions)
            if started or finished or teleports or collisions:
                timeline.write(
                    json.dumps(
                        {
                            "sim_time_s": second,
                            "departures": started,
                            "arrivals": finished,
                            "teleport_vehicle_ids": teleports,
                            "collision_vehicle_ids": collisions,
                        },
                        separators=(",", ":"),
                    )
                    + "\n"
                )
            if checkpoint is not None:
                if teleports or collisions:
                    raise RuntimeError("SUMO_ADVERSE_SAFETY_EVENT")
                if link.simulation.getTime() != second:
                    raise RuntimeError("SIMULATION_CLOCK_MISMATCH")
                if control is not None:
                    control.step(second)
            if second % 10 == 0:
                sample_resources(process, output, manifest)
            active = link.vehicle.getIDCount()
            finished_run = link.simulation.getMinExpectedNumber() == 0
            if second % PERIOD == 0 or finished_run or second == limit_s:
                series.append(
                    {
                        "sim_time_s": second,
                        "active_vehicles": active,
                        "departures": departures,
                        "arrivals": arrivals,
                    }
                )
                snapshots.emit(second)
            if checkpoint is not None:
                checkpoint(second)
            if observer is not None:
                for stream in getattr(control, "streams", {}).values():
                    stream.flush()
                observer(second, link, {"completed": arrivals, "departed": departures})
            if finished_run:
                manifest["end_reason"] = "no_pending_vehicles"
                break
        else:
            manifest["end_reason"] = "simulation_horizon_reached"
    manifest["observed_departures"] = departures
    manifest["reported_arrivals"] = arrivals
    manifest["vehicles_active_at_stop"] = active
    return series, events


def simulate(
    output: Path,
    bundle: Path,
    manifest: dict,
    limit_s: int,
    wall_limit: float,
    snapshot_limit: int,
    control=None,
    *,
    checkpoint=None,
) -> tuple[list, dict]:
    port = getFreeSocketPort()
    if port is None:
        raise RuntimeError("Could not reserve a local TraCI port.")
    binary = sumo_binary("sumo")
    version = subprocess.run(
        [binary, "--version"], check=True, capture_output=True, text=True, timeout=15
    )
    manifest["sumo_version"] = version.stdout.splitlines()[0].strip()
    command = [
        binary,
        "--net-file",
        str((bundle / "network.net.xml").resolve()),
        "--route-files",
        "demand.rou.xml",
        "--additional-files",
        "instrumentation.add.xml",
        "--remote-port",
        str(port),
        "--seed",
        str(manifest["seed"]),
        "--step-length",
        str(STEP_S),
        "--time-to-teleport",
        "300",
        "--tripinfo-output",
        "tripinfo.xml",
        "--tripinfo-output.write-unfinished",
        "true",
        "--tripinfo-output.write-undeparted",
        "true",
        "--error-log",
        "sumo-errors.log",
        "--no-step-log",
        "true",
        "--duration-log.disable",
        "true",
    ]
    deadline = time.perf_counter() + wall_limit
    with (
        (output / "sumo.log").open("w", encoding="utf-8", newline="\n") as log,
        subprocess.Popen(command, cwd=output, stdout=log, stderr=subprocess.STDOUT) as process,
    ):
        try:
            resource_proc = psutil.Process(process.pid)
            link = connection_to_sumo(port, process)
            try:
                manifest["traci_version"] = list(link.getVersion())
                if control is not None:
                    control.start(link, output, manifest)
                result = drive(
                    link,
                    resource_proc,
                    output,
                    bundle,
                    manifest,
                    limit_s,
                    deadline,
                    snapshot_limit,
                    control,
                    checkpoint,
                )
            except (OSError, traci.exceptions.FatalTraCIError) as exc:
                if control is not None:
                    control.connection_lost(exc)
                raise
            finally:
                try:
                    link.close(wait=False)
                except (OSError, traci.exceptions.FatalTraCIError):
                    if not manifest.get("signal_stop_reason"):
                        raise
            if process.wait(timeout=15) != 0:
                raise RuntimeError(f"SUMO exited {process.returncode}. See sumo.log.")
        finally:
            if process.poll() is None:
                process.kill()
                process.wait(timeout=10)
    return result


def run(
    bundle: Path,
    output_root: Path,
    run_id: str,
    profile: str,
    trips: int,
    seed: int,
    max_sim_s: int | None = None,
    wall_limit: float = 240,
    snapshot_limit: int = 120,
    *,
    control=None,
    checkpoint=None,
) -> dict:
    if not re.fullmatch(r"[a-z][a-z0-9-]{0,63}", run_id):
        raise ValueError("Invalid run ID.")
    if (
        (max_sim_s is not None and max_sim_s < 1)
        or not math.isfinite(wall_limit)
        or wall_limit <= 0
        or snapshot_limit < 0
    ):
        raise ValueError("Invalid runtime limits.")
    output = output_root / run_id
    output.mkdir(parents=True, exist_ok=False)
    resources = psutil.virtual_memory().available
    manifest = {
        "manifest_schema_version": 2,
        "run_id": run_id,
        "scenario_id": "S0",
        "baseline_kind": "synthetic",
        "scope": "PROVISIONAL",
        "seed": seed,
        "data_source": {"data_class": "synthetic", "geography": "OpenStreetMap"},
        "output_data_class": "simulated",
        "started_utc": datetime.now(UTC).isoformat(),
        "python_version": platform.python_version(),
        "sumo_version": None,
        "network_sha256": None,
        "config_sha256": None,
        "demand": None,
        "steps": 0,
        "status": "failed",
        "errors": [],
        "kpi": None,
        "resources": {"host_available_min_bytes": resources, "sumo_sampled_rss_max_bytes": 0},
        "source_code_sha256": {
            path.relative_to(ROOT).as_posix(): sha256(path)
            for path in sorted((ROOT / "services/simulation").glob("*.py"))
        },
        **git_state(),
    }
    manifest["runner_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    start = time.perf_counter()
    try:
        network = bundle / "network.net.xml"
        manifest["network_sha256"] = sha256(network)
        metadata = json.loads((bundle / "network-metadata.json").read_text(encoding="utf-8"))
        validation = json.loads((bundle / "validation.json").read_text(encoding="utf-8"))
        if (
            manifest["network_sha256"] != metadata["network_sha256"]
            or manifest["network_sha256"] != validation["network_sha256"]
            or validation["status"] != "PASS"
        ):
            raise ValueError("Bundle network must match a passing validation report.")
        if validation["route_guards_sha256"] != sha256(bundle / "route-guards.json"):
            raise ValueError("Restriction guard data hash differs from validated version.")
        for filename in ("edges.geojson", "detectors.add.xml"):
            if metadata["files_sha256"][filename] != sha256(bundle / filename):
                raise ValueError(f"Unexpected input bytes: {filename}.")
        manifest["data_source"].update(
            {
                "osm_sha256": metadata["source_osm_sha256"],
                "network_version": metadata["network_version"],
            }
        )
        manifest["demand"] = write_demand(network, output, profile, trips, seed)
        instrument(bundle, output)
        limit = max_sim_s or manifest["demand"]["settings"]["horizon_s"] + 900
        manifest["max_steps"] = limit
        manifest["input_sha256"] = {
            "network.net.xml": manifest["network_sha256"],
            "instrumentation.add.xml": sha256(output / "instrumentation.add.xml"),
            "demand.rou.xml": manifest["demand"]["demand_sha256"],
            "route-guards.json": validation["route_guards_sha256"],
            **manifest["demand"]["source_config_sha256"],
        }
        manifest["config_sha256"] = fingerprint(
            {
                **manifest["input_sha256"],
                "max_steps": str(limit),
                "snapshot_limit": str(snapshot_limit),
            }
        )
        if control is not None:
            manifest["signal_bundle"] = str(bundle.resolve())
            manifest["signal_output"] = str(output.resolve())
        series, events = simulate(
            output,
            bundle,
            manifest,
            limit,
            wall_limit,
            snapshot_limit,
            control,
            checkpoint=checkpoint,
        )
        manifest["kpi"] = export_results(bundle, output, manifest["steps"], events, series)
        if manifest["kpi"]["scheduled_vehicles"] != trips:
            raise RuntimeError("Exported cohort differs from requested demand count.")
        manifest["status"] = "completed"
    except Exception as error:
        manifest["errors"].append(f"{type(error).__name__}: {error}")
        raise
    finally:
        if control is not None and "signal_output" in manifest:
            control.close(manifest)
            manifest.pop("signal_bundle", None)
            manifest.pop("signal_output", None)
        manifest["ended_utc"] = datetime.now(UTC).isoformat()
        manifest["runtime_seconds"] = round(time.perf_counter() - start, 6)
        manifest["output_bytes_without_manifest"] = sum(
            file.stat().st_size for file in output.iterdir() if file.is_file()
        )
        manifest["steps_per_wall_s"] = (
            manifest["steps"] / manifest["runtime_seconds"] if manifest["runtime_seconds"] else None
        )
        write_json(output / "manifest.json", manifest)
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bundle", type=Path, required=True)
    parser.add_argument("--output-root", type=Path, default=ROOT / "outputs")
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--profile", default="morning")
    parser.add_argument("--trips", type=int, required=True)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--max-sim-s", type=int)
    parser.add_argument("--wall-limit", type=float, default=240)
    parser.add_argument("--snapshot-limit", type=int, default=120)
    args = parser.parse_args()
    manifest = run(
        args.bundle,
        args.output_root,
        args.run_id,
        args.profile,
        args.trips,
        args.seed,
        args.max_sim_s,
        args.wall_limit,
        args.snapshot_limit,
    )
    keys = ("run_id", "status", "steps", "runtime_seconds", "kpi")
    print(json.dumps({key: manifest[key] for key in keys}))


if __name__ == "__main__":
    main()
