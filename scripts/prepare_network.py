"""Build an immutable SUMO and GIS bundle from a local OpenStreetMap XML snapshot."""

import argparse
import hashlib
import json
import re
import subprocess
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET

import geopandas as gpd
import sumolib
from shapely.geometry import LineString, Point, box

from scripts.run_smoke import ROOT, sumo_binary, write_json

BBOX = (106.7080, 10.7885, 106.7250, 10.8033)
ATTRIBUTION = "© OpenStreetMap contributors"
CLASSES = ("motorcycle", "passenger", "bus", "emergency")


def sha256(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def tags(element: ET.Element) -> dict[str, str]:
    return {row.attrib["k"]: row.attrib["v"] for row in element.findall("tag")}


def load_osm(path: Path) -> tuple[ET.Element, dict, dict]:
    root = ET.parse(path).getroot()
    if root.tag != "osm" or root.find("remark") is not None:
        raise ValueError("Expected a complete OSM XML extract.")
    points = {
        node.attrib["id"]: (float(node.attrib["lon"]), float(node.attrib["lat"]))
        for node in root.findall("node")
    }
    roads = {
        way.attrib["id"]: (tags(way), [ref.attrib["ref"] for ref in way.findall("nd")])
        for way in root.findall("way")
        if "highway" in tags(way)
    }
    if not points or not roads:
        raise ValueError("Source must contain road ways and their nodes.")
    for way_id, (_, refs) in roads.items():
        if len(refs) < 2 or not all(ref in points for ref in refs):
            raise ValueError(f"OSM way {way_id} has incomplete geometry.")
    return root, points, roads


def export_gis(net: sumolib.net.Net, root: ET.Element, roads: dict, points: dict, target: Path):
    edge_rows = []
    for edge in sorted(net.getEdges(), key=lambda item: item.getID()):
        edge_id = edge.getID()
        osm_id = re.match(r"^-?(\d+)(?:$|[#.])", edge_id)
        original = osm_id.group(1) if osm_id else None
        source = roads.get(original, ({}, []))[0]
        geometry = LineString([net.convertXY2LonLat(x, y) for x, y in edge.getShape()])
        edge_rows.append(
            {
                "edge_id": edge_id,
                "from_node": edge.getFromNode().getID(),
                "to_node": edge.getToNode().getID(),
                "name": source.get("name") or edge.getName() or None,
                "osm_way_id": original,
                "highway_osm": source.get("highway"),
                "oneway_osm": source.get("oneway"),
                "lanes_osm": source.get("lanes"),
                "lanes_forward_osm": source.get("lanes:forward"),
                "lanes_backward_osm": source.get("lanes:backward"),
                "maxspeed_osm": source.get("maxspeed"),
                "maxspeed_forward_osm": source.get("maxspeed:forward"),
                "maxspeed_backward_osm": source.get("maxspeed:backward"),
                "bridge_osm": source.get("bridge"),
                "tunnel_osm": source.get("tunnel"),
                "layer_osm": source.get("layer"),
                "length_m": edge.getLength(),
                "lanes_sumo": edge.getLaneNumber(),
                "speed_sumo_mps": edge.getSpeed(),
                "geometry": geometry,
            }
        )
    edges = gpd.GeoDataFrame(edge_rows, crs="EPSG:4326")
    if edges.empty or edges.geometry.is_empty.any() or not edges.is_valid.all():
        raise ValueError("Network export has missing or invalid geometries.")
    if not edges.estimate_utm_crs().to_epsg() == 32648:
        raise ValueError("Unexpected UTM zone for the Văn Thánh extract.")
    edges.to_file(target / "edges.geojson", driver="GeoJSON")
    write_json(
        target / "boundary.geojson",
        {
            "type": "FeatureCollection",
            "features": [
                {
                    "type": "Feature",
                    "properties": {"status": "PROVISIONAL", "crs": "EPSG:4326"},
                    "geometry": box(*BBOX).__geo_interface__,
                }
            ],
        },
    )
    transit = []
    for item in list(root.findall("node")) + list(root.findall("way")):
        data = tags(item)
        kind = data.get("railway") or ("bus_stop" if data.get("highway") == "bus_stop" else None)
        if kind not in {"station", "halt", "subway_entrance", "bus_stop"}:
            continue
        if item.tag == "node":
            coordinates = points[item.attrib["id"]]
        else:
            coords = [points[ref.attrib["ref"]] for ref in item.findall("nd")]
            center = LineString(coords).centroid
            coordinates = (center.x, center.y)
        if box(*BBOX).covers(Point(coordinates)):
            transit.append(
                {
                    "type": "Feature",
                    "properties": {
                        "osm_id": f"{item.tag}/{item.attrib['id']}",
                        "kind": kind,
                        "name": data.get("name"),
                    },
                    "geometry": {"type": "Point", "coordinates": coordinates},
                }
            )
    write_json(target / "transit.geojson", {"type": "FeatureCollection", "features": transit})
    return edges


def build_detectors(net: sumolib.net.Net, output: Path) -> int:
    detectors = ET.Element("additional")
    incoming = {
        connection[0].getID(): connection[0]
        for signal in net.getTrafficLights()
        for connection in signal.getConnections()
    }
    for lane_id, lane in sorted(incoming.items()):
        if lane.getLength() < 8 or not any(lane.allows(v) for v in CLASSES):
            continue
        ET.SubElement(
            detectors,
            "laneAreaDetector",
            {
                "id": f"q:{lane_id}",
                "lane": lane_id,
                "pos": f"{max(0.1, lane.getLength() - 61):.3f}",
                "endPos": f"{lane.getLength() - 1:.3f}",
                "period": "60",
                "file": "detector-aggregates.xml",
                "timeThreshold": "1",
                "speedThreshold": "1.39",
                "jamThreshold": "10",
            },
        )
    ET.indent(detectors)
    ET.ElementTree(detectors).write(output, encoding="utf-8", xml_declaration=True)
    return len(detectors)


def prepare(raw: Path, target: Path) -> dict:
    raw_xml, points, roads = load_osm(raw)
    target.mkdir(parents=True, exist_ok=False)
    net_path = target / "network.net.xml"
    command = [
        sumo_binary("netconvert"),
        "--osm-files",
        str(raw.resolve()),
        "--keep-edges.in-geo-boundary",
        ",".join(map(str, BBOX)),
        "--keep-edges.by-vclass",
        ",".join(CLASSES),
        "--keep-edges.components",
        "1",
        "--osm.lane-access",
        "true",
        "--proj.utm",
        "true",
        "--output.original-names",
        "true",
        "--tls.default-type",
        "static",
        "--no-turnarounds",
        "true",
        "--output-file",
        str(net_path.resolve()),
    ]
    conversion = subprocess.run(
        command,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
        timeout=120,
    )
    (target / "netconvert.log").write_text(
        conversion.stdout + conversion.stderr,
        encoding="utf-8",
    )
    conversion.check_returncode()
    # Netconvert's generated comment contains a wall timestamp and absolute host paths.
    # Removing only this comment keeps the XML model identical across output directories.
    native = net_path.read_bytes()
    canonical = re.sub(rb"(?s)<!-- generated on .*?-->\s*", b"", native, count=1)
    net_path.write_bytes(canonical.replace(b"\r\n", b"\n"))
    net = sumolib.net.readNet(str(net_path))
    edges = export_gis(net, raw_xml, roads, points, target)
    detectors = build_detectors(net, target / "detectors.add.xml")
    meta = raw_xml.find("meta")
    summary = {
        "scope": "PROVISIONAL",
        "network_version": target.name,
        "output_data_class": "mapped_geography",
        "source_attribution": ATTRIBUTION,
        "source_license": "ODbL 1.0",
        "source_url": "https://www.openstreetmap.org/copyright",
        "source_osm_sha256": sha256(raw),
        "source_extract_timestamp": None if meta is None else meta.get("osm_base"),
        "network_sha256": sha256(net_path),
        "files_sha256": {
            path.name: sha256(path)
            for path in target.iterdir()
            if path.is_file() and path.suffix != ".log"
        },
        "bbox_wgs84": list(BBOX),
        "geojson_crs": "EPSG:4326",
        "analysis_crs": "EPSG:32648",
        "junctions": len(net.getNodes()),
        "edges": len(edges),
        "tls": len(net.getTrafficLights()),
        "queue_detectors": detectors,
        "osm_nodes": len(points),
        "osm_road_ways": len(roads),
        "osm_restriction_relations": sum(
            tags(row).get("type") == "restriction" for row in raw_xml.findall("relation")
        ),
        "edge_metadata_from_osm": {
            field: int(edges[field].notna().sum())
            for field in (
                "osm_way_id",
                "oneway_osm",
                "lanes_osm",
                "maxspeed_osm",
                "bridge_osm",
                "tunnel_osm",
                "layer_osm",
            )
        },
        "linked_names": dict(Counter(edges["name"].dropna())),
        "netconvert_options": [
            value
            for value in command[1:]
            if value
            not in (
                str(raw.resolve()),
                str(net_path.resolve()),
            )
        ],
    }
    write_json(target / "network-metadata.json", summary)
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw", type=Path, default=ROOT / "datasets/raw/van-thanh.osm.xml")
    parser.add_argument("--target", type=Path, required=True)
    options = parser.parse_args()
    print(json.dumps(prepare(options.raw, options.target), ensure_ascii=True))


if __name__ == "__main__":
    main()
