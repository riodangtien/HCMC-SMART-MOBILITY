"""Windows must reclaim owned subprocesses after their worker exits abruptly."""

import os
import subprocess
import sys
import time

import psutil
import pytest


@pytest.mark.skipif(os.name != "nt", reason="Windows Job Object invariant")
def test_worker_exit_reaps_its_child(tmp_path):
    pid_file = tmp_path / "child.pid"
    code = (
        "import subprocess, sys, time\n"
        "from pathlib import Path\n"
        "from services.backend.windows_job import attach_current_worker\n"
        "attach_current_worker()\n"
        "child = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(30)'])\n"
        "Path(sys.argv[1]).write_text(str(child.pid))\n"
        "time.sleep(30)\n"
    )
    worker = subprocess.Popen(
        [sys.executable, "-c", code, str(pid_file)],
        creationflags=subprocess.CREATE_NO_WINDOW,
    )
    child = None
    try:
        deadline = time.monotonic() + 8
        while time.monotonic() < deadline and not pid_file.is_file():
            assert worker.poll() is None
            time.sleep(0.03)
        child = psutil.Process(int(pid_file.read_text()))
        worker.terminate()
        worker.wait(timeout=5)
        child.wait(timeout=5)
        assert not child.is_running()
    finally:
        if worker.poll() is None:
            worker.terminate()
            worker.wait(timeout=5)
        if child is not None and child.is_running():
            child.terminate()
            child.wait(timeout=5)
