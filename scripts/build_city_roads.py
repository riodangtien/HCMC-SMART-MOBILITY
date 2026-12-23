"""Fetch the main roads of Ho Chi Minh City from OpenStreetMap and build the city graph.

    python -m scripts.build_city_roads --fetch     # Overpass -> datasets/raw, then build
    python -m scripts.build_city_roads             # rebuild from the raw file already there

Writes datasets/raw/hcmc-city-roads.json (Overpass answer, gitignored),
datasets/processed/hcmc-city-v1/graph.json.gz (gitignored) and the provenance record
datasets/metadata/hcmc-city-roads.json (kept in git). See services/city/roads.py.
"""

import argparse
import hashlib
import json
import sys
import time
import urllib.parse
import urllib.request
from datetime import UTC, datetime

from scripts.run_smoke import ROOT
from services.city.roads import OVERPASS_QUERY, build, save

RAW = ROOT / "datasets/raw/hcmc-city-roads.json"
GRAPH = ROOT / "datasets/processed/hcmc-city-v1/graph.json.gz"
META = ROOT / "datasets/metadata/hcmc-city-roads.json"
ENDPOINT = "https://overpass-api.de/api/interpreter"
UA = "HCMC-Smart-Mobility-research-prototype (city main roads, once)"


def fetch():
    body = urllib.parse.urlencode({"data": OVERPASS_QUERY}).encode()
    req = urllib.request.Request(ENDPOINT, data=body, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=900) as res:
        data = res.read()
    raw = json.loads(data)
    if not any(e.get("type") == "way" for e in raw.get("elements", ())):
        sys.exit("Overpass returned no ways: check the boundary name in OVERPASS_QUERY")
    RAW.parent.mkdir(parents=True, exist_ok=True)
    RAW.write_bytes(data)
    return raw


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fetch", action="store_true", help="download from Overpass first")
    args = ap.parse_args()
    started = time.time()
    retrieved = None
    if args.fetch:
        raw = fetch()
        retrieved = datetime.now(UTC).isoformat()
    else:
        raw = json.loads(RAW.read_text(encoding="utf-8"))
    graph = build(raw)
    sha = save(graph, GRAPH)
    old = json.loads(META.read_text(encoding="utf-8")) if META.is_file() else {}
    meta = {
        "status": "PROVISIONAL",
        "source": "OpenStreetMap Overpass",
        "endpoint": ENDPOINT,
        "query": OVERPASS_QUERY,
        "retrieved_utc": retrieved or old.get("retrieved_utc"),
        "osm_base": raw.get("osm3s", {}).get("timestamp_osm_base"),
        "raw_sha256": hashlib.sha256(RAW.read_bytes()).hexdigest(),
        "graph": str(GRAPH.relative_to(ROOT)).replace("\\", "/"),
        "graph_sha256": sha,
        "ways": sum(e.get("type") == "way" for e in raw.get("elements", ())),
        "nodes": len(graph["nodes"]),
        "edges": len(graph["edges"]),
        "license": "ODbL 1.0",
        "attribution": "© OpenStreetMap contributors",
        "data_class": "OBSERVED road geometry; free-flow speeds are assumptions",
    }
    META.write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {k: meta[k] for k in ("ways", "nodes", "edges", "graph_sha256")}
            | {"seconds": round(time.time() - started, 1)}
        )
    )


if __name__ == "__main__":
    main()
