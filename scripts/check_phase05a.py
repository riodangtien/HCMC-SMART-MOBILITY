"""Verify generated Phase 05A vectors, Vietnamese fonts and semantic contrast."""

import csv
import json
from collections import Counter
from xml.etree import ElementTree

from fontTools.pens.boundsPen import BoundsPen
from fontTools.svgLib.path import parse_path
from fontTools.ttLib import TTFont

from scripts.build_phase05a_preview import APP, DOCS, TOKENS, contrast, json_file

TEXT = "Đường Nguyễn Hữu Cảnh, ngã tư, xe buýt, ùn tắc, ẩẫậ ăắằẳẵặ ơớờởỡợ ưứừửữự, 123,45"
SVG = "{http://www.w3.org/2000/svg}"


def main():
    with (DOCS / "PHASE_05A_ICON_INVENTORY.csv").open(encoding="utf-8-sig", newline="") as src:
        inventory = list(csv.DictReader(src))
    assert len(inventory) == len({item["id"] for item in inventory}) == 48
    assert set(Counter(item["category"] for item in inventory).values()) == {8}
    assert Counter(item["status"] for item in inventory) == {
        "SOURCE_REQUIRED": 33,
        "PROPOSED_EXTENSION": 15,
    }
    errors = []
    for variant in ("outline", "filled"):
        paths = sorted((APP / "icons" / variant).glob("*.svg"))
        assert len(paths) == 48
        for path in paths:
            svg = ElementTree.fromstring(path.read_text(encoding="utf8"))
            assert svg.attrib["viewBox"] == "0 0 24 24"
            assert svg.attrib["stroke-width"] == "2"
            assert svg.attrib["fill"] == "none"
            assert svg.attrib["stroke-linecap"] == svg.attrib["stroke-linejoin"] == "round"
            assert svg.findtext(SVG + "title")
            for shape in svg.findall(SVG + "path"):
                pen = BoundsPen(None)
                parse_path(shape.attrib["d"], pen)
                if pen.bounds is not None:
                    x0, y0, x1, y1 = pen.bounds
                    if min(x0, y0) < 2.999 or max(x1, y1) > 21.001:
                        errors.append((path.stem, pen.bounds))
            assert any("fill" in child.attrib for child in svg) == (variant == "filled")
    assert not errors, sorted(set(errors))
    fonts = {}
    for path in sorted((APP / "fonts").glob("*.ttf")):
        with TTFont(path) as font:
            cmap = font.getBestCmap()
            missing = sorted(set(TEXT) - {chr(k) for k in cmap})
            assert not missing, (path.name, missing)
            weights = (
                [a for a in font["fvar"].axes if a.axisTag == "wght"] if "fvar" in font else []
            )
            if weights:
                assert weights[0].minValue <= 500 <= weights[0].maxValue
                assert len({font["hmtx"][cmap[ord(d)]][0] for d in "0123456789"}) == 1
            fonts[path.name] = font["OS/2"].usWeightClass if not weights else 500
    assert sorted(fonts.values()) == [400, 500, 600, 700]
    data = json.loads(
        (APP / "preview-data.js").read_text(encoding="utf8").split("=", 1)[1].strip()[:-1]
    )
    assert len(data["contrast"]) == 24 and len(data["cvd"]) == 16
    assert all(entry["ratio"] >= entry["minimum"] for entry in data["contrast"])
    tokens = json_file(TOKENS)
    assert list(tokens["priority"]) == ["p0", "p1", "p2", "p3", "p4"]
    assert [role["hex"] for role in tokens["priority"].values()] == [
        "#E5383B",
        "#7B3FF2",
        "#0A6CFF",
        "#6B8AB8",
        "#9AA5B8",
    ]
    assert [role["hex"] for role in tokens["color"]["traffic"].values()] == [
        "#1FC7A6",
        "#FFC83D",
        "#FF7A1A",
        "#E5383B",
    ]
    assert round(contrast("#0A6CFF", "#FFFFFF"), 2) == 4.56
    components = [row for group in data["components"].values() for row in group]
    assert len(components) == len({row[0] for row in components}) == 46
    result = {
        "vectors": 96,
        "source_icons": 33,
        "proposed_icons": 15,
        "safe_area_px": 2,
        "components": 46,
        "contrast": data["contrast"],
        "cvd": data["cvd"],
        "tested_fonts": fonts,
        "tested_vietnamese_chars": TEXT,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
