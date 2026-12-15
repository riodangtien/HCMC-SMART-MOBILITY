"""Owned local server with graceful subprocess cleanup."""

import argparse
import json
import socket
import subprocess
import sys
import threading
import time
from datetime import datetime

import psutil
import uvicorn

from services.backend.app import create_app
from services.backend.config import Settings
from services.backend.domain import Domain
from services.backend.fs import Lease, child
from services.backend.store import Store
from services.unified.common import ROOT, read, write


def owner(s):
    try:
        value = read(s.data / "launcher.json")
        proc = psutil.Process(value["pid"])
        if abs(proc.create_time() - value["created"]) < 0.01 and proc.cmdline()[-3:] == [
            "-m",
            "scripts.backend_server",
            "serve",
        ]:
            return proc
    except (OSError, ValueError, KeyError, psutil.Error):
        pass
    return None


def check(s):
    s.prepare()
    dependencies = Domain(s).readiness()
    instance = owner(s)
    bound_port = None
    if instance:
        record = read(s.data / "launcher.json")
        bound_port = record.get("port")
        if bound_port is None:
            bound_port = next(
                (
                    c.laddr.port
                    for c in instance.net_connections(kind="tcp")
                    if c.status == psutil.CONN_LISTEN and c.laddr.ip == "127.0.0.1"
                ),
                None,
            )
    db = Store(s.db)
    if instance is None:
        db.migrate()
    else:
        db.check()
    with socket.socket() as sock:
        try:
            if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
                sock.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
            sock.bind((s.bind_host, s.port))
            available = True
        except OSError:
            available = False
    print(
        json.dumps(
            {
                "checks": dependencies,
                "port_available": available,
                "owned_backend_running": instance is not None,
                "owned_port": bound_port,
                "data_path": str(s.data),
                "bind": f"127.0.0.1:{s.port}",
                "lan": s.lan,
                "lan_urls": s.lan_urls(),
                "database": "READY",
            }
        )
    )
    required = ("v2_network", "forecast_registry", "sumo")
    return (
        0
        if all(dependencies[n] for n in required)
        and (bound_port == s.port if instance else available)
        else 3
    )


def serve(s):
    s.prepare()
    lease = Lease(s.data / "launcher.lock")
    if not lease.acquire():
        return 4
    proc = psutil.Process()
    marker = child(s.data / "control", f"launcher-{proc.pid}.stop")
    marker.unlink(missing_ok=True)
    write(
        s.data / "launcher.json", {"pid": proc.pid, "created": proc.create_time(), "port": s.port}
    )
    server = uvicorn.Server(
        uvicorn.Config(
            create_app(s),
            host=s.bind_host,
            port=s.port,
            proxy_headers=False,
            workers=1,
            access_log=False,
            ws_max_size=4096,
            ws_max_queue=4,
            timeout_graceful_shutdown=10,
        )
    )

    def watch():
        while not server.should_exit:
            if marker.exists():
                server.should_exit = True
                return
            time.sleep(0.15)

    threading.Thread(target=watch, daemon=True).start()
    try:
        server.run()
        return 0 if server.started else 4
    finally:
        server.should_exit = True
        marker.unlink(missing_ok=True)
        (s.data / "launcher.json").unlink(missing_ok=True)
        lease.close()


def launch(s):
    s.prepare()
    suffix = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    error_log = s.data / f"server-{suffix}.err.log"
    output_log = s.data / f"server-{suffix}.out.log"
    flags = getattr(subprocess, "DETACHED_PROCESS", 0) | getattr(
        subprocess, "CREATE_NEW_PROCESS_GROUP", 0
    )
    with error_log.open("xb") as errors, output_log.open("xb") as output:
        proc = subprocess.Popen(
            [sys.executable, "-m", "scripts.backend_server", "serve"],
            cwd=ROOT,
            stdin=subprocess.DEVNULL,
            stdout=output,
            stderr=errors,
            close_fds=True,
            creationflags=flags,
        )
    print(json.dumps({"pid": proc.pid}))
    return 0


def stop(s):
    proc = owner(s)
    if proc is None:
        print("No owned HCMC backend is running.")
        return 0
    child(s.data / "control", f"launcher-{proc.pid}.stop").touch()
    try:
        proc.wait(timeout=25)
    except psutil.TimeoutExpired:
        print("Shutdown requested. The owned backend is still closing.")
        return 5
    print("Backend stopped.")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("serve", "check", "stop", "launch"))
    args = parser.parse_args()
    return {"serve": serve, "check": check, "stop": stop, "launch": launch}[args.command](
        Settings.load()
    )


if __name__ == "__main__":
    raise SystemExit(main())
