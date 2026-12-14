"""Qualify a separate synthetic site's two movements and run D0/D3 under S1."""

import argparse
import shutil
from pathlib import Path
from xml.etree import ElementTree as ET

from scripts.prepare_network import sha256
from scripts.run_phase03e0 import xml
from scripts.run_phase03e2 import (
    FIXTURE,
    PLAN,
    ROOT,
    gate,
    load,
    load_graph,
    one,
    reference,
    verify,
)
from scripts.run_smoke import write_json
from services.signal_control.network import read_network

SPEC = ROOT / "simulation/configs/phase03e2-fixture-s1-pair.json"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    args = parser.parse_args()
    work = args.work.resolve()
    out = work / "s1-fixture"
    bundle = out / "fixture"
    bundle.mkdir(parents=True)
    source = work / "fixture"
    for name in ("network.net.xml", "route-guards.json", "provenance.json"):
        shutil.copy2(source / name, bundle / name)
    root = ET.Element("additional")
    for edge in ("short-in", "cross-in"):
        ET.SubElement(
            root,
            "laneAreaDetector",
            id=f"e2-{edge}",
            lane=f"{edge}_0",
            pos="-81",
            length="80",
            file="detector-aggregates.xml",
            period="60",
        )
    xml(bundle / "detectors.add.xml", root)
    spec = load(SPEC)
    audit = read_network(bundle / "network.net.xml", bundle / "detectors.add.xml")
    eligible = [s["id"] for s in audit["sites"] if not s["excluded_reasons"]]
    write_json(
        out / "qualification.json",
        {"eligible": eligible, "expected": spec["site"], "network_sha256": audit["network_sha256"]},
    )
    if eligible != [spec["site"]]:
        raise ValueError("fixture_site_qualification_failed")
    plan = load(PLAN)
    graph = load_graph(bundle, FIXTURE, plan)
    ref = reference(work / "reference" / FIXTURE / "reference.json", graph, plan)
    pinned = {
        "network_sha256": graph.sha,
        "file_sha256": sha256(SPEC),
        "settings": spec["timings"],
        "registry_id": "no-model",
    }
    signal = (audit["sites"][0], pinned, spec["policy"])
    seed = spec["seed"]
    base = work / "independent" / FIXTURE / f"cohort-{seed}" / "original.rou.xml"
    checks = []
    for arm in spec["arms"]:
        run = out / f"{FIXTURE}-s1-fixture-{seed}-{arm}"
        m = one(
            run,
            bundle,
            graph,
            plan,
            base,
            "s1-fixture",
            seed,
            plan["cases"][FIXTURE]["load"],
            arm,
            *plan["arms"][arm],
            ref,
            fixture_signal=signal,
        )
        checks.append(verify(run))
        if not gate(run, m):
            write_json(out / "stage.json", {"status": "FAIL", "runs": checks})
            raise SystemExit(1)
    write_json(
        out / "stage.json",
        {"status": "PASS", "runs": checks, "scope": "single eligible synthetic site"},
    )


if __name__ == "__main__":
    main()
