"""Induce an actual socket closure in a separate synthetic fault trial."""

import argparse
import json
from pathlib import Path

from scripts.run_phase03e0 import PLAN, one, verify
from scripts.run_smoke import write_json


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    args = parser.parse_args()
    root = args.work.resolve()
    plan = json.loads(PLAN.read_text(encoding="utf-8"))
    destination = root / "disconnect" / "socket-close-60"
    result = one(
        root / "fixture",
        destination,
        plan,
        "disconnect",
        plan["development"][0],
        "forecast-on",
        "disconnect",
    )
    integrity = verify(destination)
    passed = (
        result["status"] == "failed"
        and result["steps"] == 60
        and result["signal_stop_reason"].startswith("connection_failure:")
        and all(x.get("connection_failure") == 1 for x in result["signals"].values())
    )
    write_json(
        destination.parent / "stage.json",
        {
            "status": "PASS" if passed else "FAIL",
            "manifest": integrity,
            "reason": result.get("signal_stop_reason"),
        },
    )
    if not passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
