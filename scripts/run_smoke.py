"""Run a fictional S0 fixture and retain comparable smoke-test evidence."""

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import time
from datetime import UTC, datetime
from pathlib import Path
from xml.etree import ElementTree

import pandas as pd
import psutil
import sumo
import sumolib
import traci
from sumolib.miscutils import getFreeSocketPort

ROOT = Path(__file__).resolve().parents[1]
INPUTS = (
    "simulation/networks/smoke.nod.xml",
    "simulation/networks/smoke.edg.xml",
    "simulation/routes/smoke.rou.xml",
    "simulation/configs/smoke.sumocfg",
    "simulation/scenarios/scenarios.json",
    "datasets/metadata/smoke.json",
)


def write_json(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def fingerprint(inputs: dict[str, str]) -> str:
    content = json.dumps(inputs, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(content).hexdigest()


def git_state() -> dict:
    commit = subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=False
    )
    status = subprocess.run(
        ["git", "status", "--porcelain"], cwd=ROOT, capture_output=True, text=True, check=True
    )
    return {
        "source_revision": commit.stdout.strip() if commit.returncode == 0 else None,
        "source_dirty": bool(status.stdout.strip()),
        "runner_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    }


def metrics_from_tripinfo(path: Path, manifest: dict) -> dict:
    trips = ElementTree.parse(path).findall("tripinfo")
    if not trips:
        raise ValueError("SUMO did not emit tripinfo for the fixture.")
    completed = [trip for trip in trips if float(trip.attrib["arrival"]) >= 0]
    return {
        "scenario_id": manifest["scenario_id"],
        "seed": manifest["seed"],
        "scheduled_vehicles": manifest["scheduled_vehicles"],
        "completed_vehicles": len(completed),
        "unfinished_vehicles": len(trips) - len(completed),
        "mean_duration_s": (
            sum(float(trip.attrib["duration"]) for trip in completed) / len(completed)
            if completed
            else None
        ),
        "total_time_loss_s": sum(float(trip.attrib["timeLoss"]) for trip in completed),
        "total_waiting_s": sum(float(trip.attrib["waitingTime"]) for trip in completed),
    }


def sumo_binary(name: str) -> str:
    return sumolib.checkBinary(name, str(Path(sumo.__file__).parent / "bin"))


def build_network(output: Path) -> None:
    command = [
        sumo_binary("netconvert"),
        "--node-files",
        str(ROOT / INPUTS[0]),
        "--edge-files",
        str(ROOT / INPUTS[1]),
        "--output-file",
        str(output / "smoke.net.xml"),
    ]
    process = subprocess.run(command, capture_output=True, text=True, check=False, timeout=30)
    (output / "netconvert.log").write_text(process.stdout + process.stderr, encoding="utf-8")
    process.check_returncode()


def sample_sumo_rss(parent: psutil.Process) -> int:
    total = 0
    for process in [parent, *parent.children(recursive=True)]:
        try:
            total += process.memory_info().rss
        except psutil.NoSuchProcess:
            continue
    return total


def simulate(output: Path, seed: int, max_steps: int, manifest: dict) -> dict:
    binary = sumo_binary("sumo")
    if not shutil.which(binary):
        raise FileNotFoundError(f"SUMO executable cannot be resolved: {binary}")
    version = subprocess.run(
        [binary, "--version"], capture_output=True, text=True, check=True, timeout=15
    )
    manifest["sumo_version"] = version.stdout.splitlines()[0].strip()
    build_network(output)
    for source in INPUTS[2:4]:
        shutil.copy2(ROOT / source, output / Path(source).name)
    port = getFreeSocketPort()
    command = [
        binary,
        "-c",
        "smoke.sumocfg",
        "--remote-port",
        str(port),
        "--seed",
        str(seed),
        "--tripinfo-output",
        "tripinfo.xml",
        "--tripinfo-output.write-unfinished",
        "true",
        "--error-log",
        "sumo-errors.log",
        "--no-step-log",
        "true",
    ]
    seen = set()
    with (
        (output / "sumo.log").open("w", encoding="utf-8") as log,
        subprocess.Popen(command, cwd=output, stdout=log, stderr=subprocess.STDOUT) as proc,
    ):
        try:
            usage = psutil.Process(proc.pid)
            connection = traci.connect(
                port=port, numRetries=20, host="127.0.0.1", proc=proc, waitBetweenRetries=0.15
            )
            try:
                manifest["traci_version"] = list(connection.getVersion())
                manifest["traffic_lights"] = list(connection.trafficlight.getIDList())
                for _ in range(max_steps):
                    connection.simulationStep()
                    manifest["steps"] += 1
                    seen.update(connection.vehicle.getIDList())
                    manifest["observed_vehicles"] = len(seen)
                    resources = manifest["resources"]
                    key = "sumo_process_tree_sampled_rss_max_bytes"
                    resources[key] = max(resources.get(key, 0), sample_sumo_rss(usage))
                    if connection.simulation.getMinExpectedNumber() == 0:
                        break
                else:
                    raise RuntimeError(f"Simulation did not finish in {max_steps} steps.")
            finally:
                connection.close(wait=False)
            if proc.wait(timeout=10) != 0:
                raise RuntimeError(f"SUMO exited with code {proc.returncode}.")
        finally:
            if proc.poll() is None:
                for child in psutil.Process(proc.pid).children(recursive=True):
                    try:
                        child.kill()
                    except psutil.NoSuchProcess:
                        continue
                proc.kill()
                proc.wait(timeout=10)
    return metrics_from_tripinfo(output / "tripinfo.xml", manifest)


def run(output_root: Path, run_id: str, seed: int, max_steps: int = 240) -> dict:
    if not re.fullmatch(r"[a-z][a-z0-9-]{0,63}", run_id):
        raise ValueError("Run ID must use lowercase ASCII letters, digits and hyphens.")
    if not 0 <= seed <= 2_147_483_647 or max_steps < 2:
        raise ValueError("Use a nonnegative signed 32-bit seed and at least two steps.")
    input_hashes = {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest() for name in INPUTS}
    source_path = ROOT / INPUTS[-1]
    source = json.loads(source_path.read_text(encoding="utf-8-sig"))
    revision = git_state()
    output = output_root / run_id
    output.mkdir(parents=True, exist_ok=False)
    manifest = {
        "run_id": run_id,
        "scenario_id": "S0",
        "seed": seed,
        "status": "failed",
        "input_sha256": input_hashes,
        "config_sha256": fingerprint(input_hashes),
        "started_utc": datetime.now(UTC).isoformat(),
        "data_source": source,
        "output_data_class": "simulated",
        "sumo_version": None,
        "max_steps": max_steps,
        "scheduled_vehicles": len(ElementTree.parse(ROOT / INPUTS[2]).findall("vehicle")),
        "observed_vehicles": 0,
        "steps": 0,
        "resources": {"host_available_bytes_start": psutil.virtual_memory().available},
        "errors": [],
        "kpi": None,
        **revision,
    }
    start = time.perf_counter()
    try:
        metrics = simulate(output, seed, max_steps, manifest)
        if (
            manifest["steps"] < 2
            or not manifest["observed_vehicles"]
            or not manifest["traffic_lights"]
            or metrics["completed_vehicles"] != manifest["scheduled_vehicles"]
        ):
            raise RuntimeError("Missing signal, vehicle observations or full arrivals.")
        table = pd.DataFrame([metrics])
        table.to_csv(output / "kpi.csv", index=False)
        table.to_parquet(output / "kpi.parquet", index=False)
        write_json(output / "kpi.json", metrics)
        manifest.update(kpi=metrics, status="completed")
    except Exception as error:
        manifest["errors"].append(f"{type(error).__name__}: {error}")
        raise
    finally:
        manifest["runtime_seconds"] = round(time.perf_counter() - start, 6)
        manifest["resources"]["host_available_bytes_end"] = psutil.virtual_memory().available
        write_json(output / "manifest.json", manifest)
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output-root", type=Path, default=ROOT / "outputs")
    options = parser.parse_args()
    manifest = run(options.output_root.resolve(), options.run_id, options.seed)
    keys = ("run_id", "config_sha256", "steps", "sumo_version", "runtime_seconds", "kpi")
    print(json.dumps({key: manifest[key] for key in keys}))


if __name__ == "__main__":
    main()
