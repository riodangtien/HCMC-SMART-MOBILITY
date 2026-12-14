"""One subprocess lane. The API manages job metadata and never steps SUMO."""

import json
import logging
import os
import subprocess
import sys
import threading
import time

import psutil

from services.backend.fs import Lease, child
from services.backend.store import TERMINAL
from services.unified.common import read, sha256
from services.unified.orchestrator import verify

LOG = logging.getLogger(__name__)
MANIFEST_NAME = "unified-manifest.json"
RUN_ARTIFACTS = {
    "manifest": MANIFEST_NAME,
    "events": "events.jsonl",
    "live-events": "live-events.jsonl",
    "kpi-routing": "raw/routing-kpi.json",
    "kpi": "raw/kpi.json",
    "kpi-fixture": "raw/scientific-summary.json",
    "group-kpis": "raw/group-kpis.json",
    "delay-trips": "raw/trips.csv",
    "kpi-parquet": "raw/kpi.parquet",
    "network-series": "raw/network-series.csv",
}


def last_event(path):
    if not path.is_file():
        return {}
    with path.open("rb") as f:
        f.seek(0, 2)
        end = f.tell()
        f.seek(max(0, end - 16_384))
        content = f.read()
    rows = content.split(b"\n")
    try:
        return json.loads(rows[-2]) if len(rows) >= 2 else {}
    except (json.JSONDecodeError, UnicodeDecodeError):
        return {}


def summaries(run):
    m = verify(run)
    artifacts = []
    for name, relative in RUN_ARTIFACTS.items():
        if relative != MANIFEST_NAME and relative not in m["artifacts"]:
            continue
        p = child(run, relative)
        artifacts.append((name, relative, sha256(p), p.stat().st_size))
    return m, artifacts


class Jobs:
    def __init__(self, settings, store):
        self.s = settings
        self.store = store
        self.token = Lease(settings.data / "backend.lock")
        self.stop_event = threading.Event()
        self.thread = None
        self.proc = None
        self.healthy = True

    def marker(self, run_id):
        return child(self.s.data / "control", run_id + ".cancel")

    def start(self):
        if not self.token.acquire():
            raise RuntimeError("BACKEND_ALREADY_ACTIVE")
        # A prior worker holds a separate OS lease. It can finish closing SUMO
        # while the new backend preserves its directory and marks it interrupted.
        try:
            for row in self.store.in_flight():
                self.marker(row["run_id"]).touch()
                self.store.update(row["run_id"], "FAILED", "BACKEND_RESTART_INTERRUPTED")
            self.thread = threading.Thread(
                target=self.dispatch, name="simulation-supervisor", daemon=True
            )
            self.thread.start()
        except BaseException:
            self.token.close()
            raise

    def stop(self):
        self.stop_event.set()
        if self.thread is not None:
            self.thread.join(timeout=13)
        if self.proc is not None and self.proc.poll() is None:
            self.kill_tree(self.proc)
            if self.thread is not None:
                self.thread.join(timeout=3)
        self.token.close()

    @staticmethod
    def kill_tree(proc):
        if proc.poll() is not None:
            return
        try:
            parent = psutil.Process(proc.pid)
            children = parent.children(recursive=True)
            for process in [*reversed(children), parent]:
                try:
                    process.terminate()
                except psutil.NoSuchProcess:
                    pass
            _, alive = psutil.wait_procs([*children, parent], timeout=2)
            for process in alive:
                process.kill()
        except psutil.NoSuchProcess:
            return

    def dispatch(self):
        worker_lease = Lease(self.s.data / "worker.lock")
        while not self.stop_event.wait(0.10):
            try:
                if not worker_lease.acquire():
                    continue
                worker_lease.close()
                row = self.store.claim()
                if row:
                    self.execute(row)
                self.healthy = True
            except Exception:
                self.healthy = False
                LOG.exception("simulation_supervisor_failure")
                self.stop_event.wait(0.5)

    def env(self):
        return os.environ | {
            "HCMC_DATA": str(self.s.data),
            "HCMC_DATABASE": str(self.s.db),
            "HCMC_RUN_OUTPUT": str(self.s.runs),
            "HCMC_ARTIFACT_OUTPUT": str(self.s.exports),
            "HCMC_FIXTURE_NETWORK": str(self.s.fixture),
            "HCMC_DEPARTURE_REFERENCE": str(self.s.reference),
            "HCMC_SAMPLING_S": str(self.s.sampling_s),
            "OPENBLAS_NUM_THREADS": "2",
            "OMP_NUM_THREADS": "2",
        }

    def execute(self, row):
        run_id = row["run_id"]
        target = child(self.s.runs, run_id)
        log = child(self.s.data / "control", run_id + ".log")
        start = time.monotonic()
        deadline_code = None
        requested = None
        try:
            with log.open("xb") as stderr:
                self.proc = subprocess.Popen(
                    [sys.executable, "-m", "services.backend.worker", run_id],
                    env=self.env(),
                    stdout=stderr,
                    stderr=subprocess.STDOUT,
                    creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                )
                try:
                    stamp = psutil.Process(self.proc.pid).create_time()
                except psutil.NoSuchProcess:
                    stamp = None
                self.store.owner(run_id, self.proc.pid, stamp)
                while self.proc.poll() is None:
                    latest = self.store.run(run_id)
                    elapsed = time.monotonic() - start
                    if elapsed > self.s.worker_timeout_s:
                        deadline_code = "WORKER_TIMEOUT"
                    if latest["cancel_requested"] or self.stop_event.is_set() or deadline_code:
                        if requested is None:
                            self.marker(run_id).touch()
                            requested = time.monotonic()
                        elif time.monotonic() - requested > 8:
                            self.kill_tree(self.proc)
                            break
                    self.progress(run_id, target)
                    time.sleep(0.10)
                self.proc.wait(timeout=4)
            if deadline_code:
                self.store.update(run_id, "FAILED", deadline_code)
            elif (target / MANIFEST_NAME).is_file():
                m, artifacts = summaries(target)
                state = m["status"]
                if state not in TERMINAL:
                    raise ValueError("WORKER_RESULT_NONTERMINAL")
                self.store.update(
                    run_id,
                    state,
                    m.get("error_code"),
                    last_event(target / "live-events.jsonl").get("sequence", 0),
                    m.get("sim_time_s"),
                    artifacts,
                )
            else:
                self.store.update(run_id, "FAILED", "WORKER_EXIT_WITHOUT_MANIFEST")
        except Exception:
            if self.proc is not None:
                self.kill_tree(self.proc)
            self.store.update(run_id, "FAILED", "WORKER_OR_ARTIFACT_FAILURE")
            LOG.exception("worker_pipeline_failure run=%s", run_id)
        finally:
            self.proc = None

    def progress(self, run_id, target):
        status_path = target / "status.json"
        if not status_path.exists():
            return
        try:
            status = read(status_path)
        except (OSError, ValueError):
            return
        if status["status"] != "RUNNING":
            return
        journal = last_event(target / "live-events.jsonl")
        self.store.update(
            run_id,
            "RUNNING",
            sequence=journal.get("sequence", 0),
            sim_time=status.get("sim_time_s"),
        )
