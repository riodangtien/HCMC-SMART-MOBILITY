"""Record real Chromium renders of the loopback console and Swagger via CDP."""

import argparse
import base64
import json
import socket
import subprocess
import time
from pathlib import Path
from urllib.parse import urlsplit

import httpx
from websockets.sync.client import connect


def wait_for(f, timeout=20):
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        try:
            result = f()
            if result:
                return result
        except (OSError, httpx.HTTPError):
            pass
        time.sleep(0.15)
    raise RuntimeError("BROWSER_PROBE_TIMEOUT")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("base")
    p.add_argument("browser", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("profile", type=Path)
    args = p.parse_args()
    scope = urlsplit(args.base)
    assert scope.scheme == "http" and scope.hostname == "127.0.0.1"
    args.output.mkdir(parents=True)
    args.profile.mkdir(parents=True)
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]
    cmd = [
        str(args.browser),
        "--headless=new",
        "--disable-gpu",
        "--no-first-run",
        "--disable-background-networking",
        f"--user-data-dir={args.profile.resolve()}",
        f"--remote-debugging-port={port}",
        "about:blank",
    ]
    with (
        (args.output / "browser.log").open("wb") as log,
        httpx.Client(trust_env=False, timeout=2) as http,
    ):
        browser = subprocess.Popen(
            cmd, stdout=log, stderr=log, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)
        )
        try:
            target = wait_for(
                lambda: next(
                    (
                        x
                        for x in http.get(f"http://127.0.0.1:{port}/json/list").json()
                        if x["type"] == "page"
                    ),
                    None,
                )
            )
            with connect(target["webSocketDebuggerUrl"], max_size=16_000_000) as cdp:
                seq = 0

                def call(method, params):
                    nonlocal seq
                    seq += 1
                    cdp.send(json.dumps({"id": seq, "method": method, "params": params}))
                    while True:
                        msg = json.loads(cdp.recv(timeout=12))
                        if msg.get("id") == seq:
                            assert "error" not in msg, msg
                            return msg["result"]

                def js(expr):
                    r = call("Runtime.evaluate", {"expression": expr, "returnByValue": True})
                    return r["result"].get("value")

                def shot(name):
                    raw = call(
                        "Page.captureScreenshot", {"format": "png", "captureBeyondViewport": False}
                    )
                    (args.output / name).write_bytes(base64.b64decode(raw["data"]))

                call(
                    "Emulation.setDeviceMetricsOverride",
                    {
                        "width": 1440,
                        "height": 940,
                        "deviceScaleFactor": 1,
                        "mobile": False,
                    },
                )
                call("Page.navigate", {"url": args.base.rstrip("/") + "/"})
                wait_for(
                    lambda: js(
                        "document.querySelector('#health')?.textContent.startsWith('Sẵn sàng')"
                    )
                )
                wait_for(lambda: js("document.querySelector('#start')?.disabled === false"))
                js("document.querySelector('#start').click()")
                wait_for(
                    lambda: js("document.querySelector('#run-id')?.textContent.includes('r-')")
                )
                wait_for(
                    lambda: js("document.querySelector('#state')?.textContent.includes('RUNNING')")
                )
                shot("test-console-running.png")
                wait_for(
                    lambda: js(
                        "document.querySelector('#state')?.textContent.includes('COMPLETED')"
                    ),
                    50,
                )
                wait_for(
                    lambda: js("document.querySelector('#kpis')?.textContent.includes('Hoàn tất')")
                )
                console_state = js("document.querySelector('#state').textContent")
                kpis = js("document.querySelector('#kpis').textContent")
                shot("test-console.png")
                js("document.querySelector('#replay').click()")
                wait_for(
                    lambda: js(
                        "document.querySelector('#channel')?.textContent.includes('RECORDED')"
                    )
                )
                shot("test-console-replay.png")
                download = args.output.resolve()
                call(
                    "Browser.setDownloadBehavior",
                    {"behavior": "allow", "downloadPath": str(download)},
                )
                js("document.querySelector('#export').click()")
                archived = wait_for(lambda: next(download.glob("*-evidence.zip"), None))
                from zipfile import ZipFile

                with ZipFile(archived) as archive:
                    assert archive.testzip() is None and "SHA256SUMS.json" in archive.namelist()
                call("Page.navigate", {"url": args.base.rstrip("/") + "/docs"})
                wait_for(lambda: js("Boolean(document.querySelector('.opblock'))"))
                shot("swagger.png")
                (args.output / "browser-verification.json").write_text(
                    json.dumps(
                        {
                            "origin": args.base,
                            "console_final_state": console_state,
                            "kpi_text": kpis,
                            "download": archived.name,
                            "live_progress_observed": True,
                            "swagger_operations_rendered": js(
                                "document.querySelectorAll('.opblock').length"
                            ),
                            "screenshots": [
                                "test-console.png",
                                "test-console-running.png",
                                "test-console-replay.png",
                                "swagger.png",
                            ],
                        },
                        ensure_ascii=False,
                        indent=2,
                    )
                    + "\n",
                    encoding="utf-8",
                )
        finally:
            if browser.poll() is None:
                browser.terminate()
                browser.wait(timeout=8)


if __name__ == "__main__":
    main()
