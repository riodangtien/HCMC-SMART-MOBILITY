"""Register the supplemental run only after it passes the original data gate."""

import argparse
import json
from pathlib import Path

from scripts.generate_traffic_batch import PLAN, quality
from scripts.prepare_network import sha256
from scripts.run_smoke import ROOT, write_json

CONFIG = ROOT / "simulation/configs/phase03ab-supplement.json"


def register(root: Path, run_id: str, output: Path) -> dict:
    if output.exists():
        raise FileExistsError(output)
    config = json.loads(CONFIG.read_text(encoding="utf-8-sig"))
    case = config["case"]
    manifest_path = root / run_id / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("run_id") != run_id or manifest["seed"] != case["seed"]:
        raise ValueError("Supplement does not match the sealed run ID and seed.")
    demand = manifest["demand"]
    if demand["profile"] != case["profile"] or demand["trips"] != case["trips"]:
        raise ValueError("Supplement has an unregistered workload.")
    original = json.loads(PLAN.read_text(encoding="utf-8-sig"))
    if manifest["seed"] in {r[k] for r in original["cases"] for k in ("seed", "fallback_seed")}:
        raise ValueError("Supplement seed overlaps the original registered plan.")
    reason = quality(manifest, original["quality"])
    data = {
        "stage": "supplement",
        "plan_sha256": sha256(PLAN),
        "supplement_sha256": sha256(CONFIG),
        "network_sha256": manifest["network_sha256"],
        "accepted": int(not reason),
        "attempts": [
            {
                **case,
                "run_id": run_id,
                "actual_seed": manifest["seed"],
                "accepted": not reason,
                "reasons": reason,
                "manifest_sha256": sha256(manifest_path),
            }
        ],
    }
    write_json(output, data)
    return data


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", type=Path, default=ROOT / "outputs")
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--target", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(register(args.runs, args.run_id, args.target), sort_keys=True))


if __name__ == "__main__":
    main()
