"""Verify and capture the Phase 05A offline preview in an isolated Chromium window."""

import argparse
import base64
import json
import socket
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

import httpx
from websockets.sync.client import connect

from scripts.build_phase05a_preview import APP
from scripts.capture_phase04_console import wait_for


def verify(target, output):
    errors, remote, screenshots, checks = [], [], [], []
    with connect(target["webSocketDebuggerUrl"], max_size=16_000_000) as cdp:
        sequence = 0

        def call(method, **params):
            nonlocal sequence
            sequence += 1
            cdp.send(json.dumps({"id": sequence, "method": method, "params": params}))
            while True:
                event = json.loads(cdp.recv(timeout=20))
                if event.get("id") == sequence:
                    assert "error" not in event, event
                    return event["result"]
                name = event.get("method")
                if name == "Runtime.exceptionThrown":
                    errors.append(event["params"]["exceptionDetails"]["text"])
                if name == "Network.requestWillBeSent":
                    url = event["params"]["request"]["url"]
                    if url.startswith(("https:", "http:", "ws:", "wss:")):
                        remote.append(url)

        def js(expression):
            response = call(
                "Runtime.evaluate", expression=expression, returnByValue=True, awaitPromise=True
            )
            assert "exceptionDetails" not in response, response
            return response["result"].get("value")

        def check(name, expression):
            assert js(expression), name
            checks.append(name)

        def shot(name, anchor=None):
            if anchor:
                js(f'document.getElementById("{anchor}").scrollIntoView()')
            png = call("Page.captureScreenshot", format="png", captureBeyondViewport=False)
            (output / f"{name}.png").write_bytes(base64.b64decode(png["data"]))
            screenshots.append(f"{name}.png")

        def viewport(width, height):
            call(
                "Emulation.setDeviceMetricsOverride",
                width=width,
                height=height,
                deviceScaleFactor=1,
                mobile=False,
            )

        for domain in ("Page", "Runtime", "Network"):
            call(domain + ".enable")
        browser_version = js("navigator.userAgent")
        viewport(1440, 1080)
        call("Page.navigate", url=(APP / "index.html").as_uri())
        wait_for(lambda: js("document.querySelectorAll('.icon-cell').length === 48"))
        check(
            "local fonts ready and used",
            """Promise.all([
          ...[400, 600, 700].map(w => document.fonts.load(w+' 22px "Be Vietnam Pro"', 'Đường')),
          document.fonts.load('500 22px "Roboto Mono"', '123,45')
        ]).then(xs => xs.every(x=>x.length === 1 && x[0].status === 'loaded'))""",
        )
        check(
            "all icons decoded",
            """Promise.all(
          [...document.querySelectorAll('.icon-cell img')].map(img=>img.decode())
        ).then(()=>true)""",
        )
        check(
            "48 icons and 15 proposal labels",
            "document.querySelectorAll('.icon-cell[data-kind=PROPOSED_EXTENSION]').length===15",
        )
        check("46 samples", "document.querySelectorAll('.sample-panel').length===46")
        check("offline file references", "location.protocol === 'file:'")
        call(
            "Input.dispatchKeyEvent", type="keyDown", key="Tab", code="Tab", windowsVirtualKeyCode=9
        )
        call("Input.dispatchKeyEvent", type="keyUp", key="Tab", code="Tab", windowsVirtualKeyCode=9)
        check(
            "keyboard skip link receives focus", "document.activeElement.classList.contains('skip')"
        )
        call(
            "Input.dispatchKeyEvent",
            type="keyDown",
            key="Enter",
            code="Enter",
            windowsVirtualKeyCode=13,
        )
        call(
            "Input.dispatchKeyEvent",
            type="keyUp",
            key="Enter",
            code="Enter",
            windowsVirtualKeyCode=13,
        )
        wait_for(lambda: js("document.activeElement.id === 'main'"))
        checks.append("keyboard skip target receives focus")
        js("document.activeElement.blur();window.scrollTo(0,0)")
        shot("preview-light")
        js("document.getElementById('theme').click()")
        check("dark theme", "document.documentElement.dataset.theme === 'dark'")
        shot("preview-dark")
        shot("color-board-dark", "colors")
        js("document.getElementById('theme').click()")
        shot("color-board", "colors")
        js("""const vision = document.getElementById('vision');
           vision.value='deutan';vision.dispatchEvent(new Event('change'));""")
        check(
            "CVD transforms color and retains text/pattern",
            """document.querySelector('.traffic-row path').getAttribute('stroke') !==
              window.designData.tokens.color.traffic.free.hex &&
              document.querySelector('#traffic').innerText.includes('Thông thoáng') &&
              document.querySelectorAll('#priority svg').length === 4""",
        )
        shot("color-blindness")
        for mode in ("protan", "tritan", "normal"):
            js(f"vision.value='{mode}';vision.dispatchEvent(new Event('change'))")
            check(f"CVD selector {mode}", "document.querySelectorAll('.traffic-row').length === 5")
        shot("typography-board", "type")
        shot("icon-preview", "icons")
        js("""const variant=document.getElementById('variant');variant.value='filled';
           variant.dispatchEvent(new Event('change'));""")
        check(
            "filled variants decoded",
            """Promise.all(
            [...document.querySelectorAll('.icon-cell img')].map(img=>img.decode())
        ).then(()=>document.querySelector('.icon-cell img').src.includes('/filled/'))""",
        )
        shot("icon-preview-filled", "icons")
        shot("motorbike-grid", "construction")
        js("document.querySelector('#library details').open=true")
        shot("component-preview", "components")
        for state in ("hover", "focus", "active", "disabled", "loading", "error", "default"):
            js(f"""document.getElementById('state').value='{state}';
                document.getElementById('state').dispatchEvent(new Event('change'));""")
            check(
                f"46 component specimens in state {state}",
                f"document.querySelectorAll('[data-variant={state}]').length === 46",
            )
            if state in ("loading", "disabled"):
                check(
                    f"{state} button genuinely disabled",
                    "document.querySelector('#library button.primary').disabled",
                )
        check("unverified rider locked", "document.getElementById('mobile-action').disabled")
        js("document.getElementById('parked').click()")
        check(
            "stopped rider details unlocked", "!document.getElementById('mobile-action').disabled"
        )
        js("document.getElementById('moving').click()")
        check("moving rider locked", "document.getElementById('mobile-action').disabled")
        motion_duration = (
            "parseFloat(getComputedStyle(document.getElementById('motion-demo'))"
            ".transitionDuration) <= .001"
        )
        js("document.getElementById('reduce').click()")
        check(
            "reduced motion control",
            motion_duration,
        )
        js("document.getElementById('reduce').click()")
        call(
            "Emulation.setEmulatedMedia",
            features=[{"name": "prefers-reduced-motion", "value": "reduce"}],
        )
        check(
            "operating system reduced motion",
            motion_duration,
        )
        js("document.getElementById('speak').click()")
        speech = js("document.getElementById('speech-status').textContent")
        viewport(390, 844)
        js("document.getElementById('scale').click();document.fonts.ready.then(()=>true)")
        check(
            "390px viewport at 150% without page overflow",
            "getComputedStyle(document.documentElement).fontSize === '24px' && "
            "document.documentElement.scrollWidth <= innerWidth",
        )
        shot("accessibility-mobile", "rider-demo")
        js("document.documentElement.style.fontSize='200%';document.fonts.ready.then(()=>true)")
        check(
            "390px viewport at 200% without page overflow",
            "document.documentElement.scrollWidth <= innerWidth",
        )
        shot("accessibility-200", "access")
        viewport(1440, 1080)
        call("Page.navigate", url=(APP / "guide.html").as_uri())
        wait_for(
            lambda: js("location.href.endsWith('guide.html') && !!document.querySelector('h1')")
        )
        js("document.fonts.ready.then(()=>true)")
        shot("guide")
        assert not remote and not errors, (remote, errors)
        return {
            "browser": browser_version,
            "origin": "file://",
            "checks": checks,
            "speech_status": speech,
            "remote_requests": remote,
            "errors": errors,
            "screenshots": screenshots,
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("browser", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]
    with TemporaryDirectory(ignore_cleanup_errors=True) as profile:
        command = [
            str(args.browser),
            "--headless=new",
            "--disable-gpu",
            "--no-first-run",
            "--disable-background-networking",
            "--disable-component-update",
            f"--user-data-dir={profile}",
            f"--remote-debugging-port={port}",
            "about:blank",
        ]
        with httpx.Client(trust_env=False, timeout=2) as client:
            browser = subprocess.Popen(
                command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
            )
            try:
                url = f"http://127.0.0.1:{port}/json/list"
                target = wait_for(
                    lambda: next((x for x in client.get(url).json() if x["type"] == "page"), None)
                )
                result = verify(target, args.output)
            finally:
                browser.terminate()
                browser.wait(timeout=10)
    (args.output / "browser-verification.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
    )
    print(f"{len(result['checks'])} browser checks and {len(result['screenshots'])} captures")


if __name__ == "__main__":
    main()
