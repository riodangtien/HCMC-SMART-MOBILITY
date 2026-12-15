"""Build CSS, font-independent assets and browser data from Phase 05A sources."""

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs/phase05a"
APP = ROOT / "apps/design-system"
TOKENS = DOCS / "PHASE_05A_DESIGN_TOKENS.json"

MATRICES = {
    "protan": (
        (0.152286, 1.052583, -0.204868),
        (0.114503, 0.786281, 0.099216),
        (-0.003882, -0.048116, 1.051998),
    ),
    "deutan": (
        (0.367322, 0.860646, -0.227968),
        (0.280085, 0.672501, 0.047413),
        (-0.01182, 0.042940, 0.968881),
    ),
    "tritan": (
        (1.255528, -0.076749, -0.178779),
        (-0.078411, 0.930809, 0.147602),
        (0.004733, 0.691367, 0.303900),
    ),
}


def json_file(path):
    return json.loads(path.read_text(encoding="utf8"))


def linear(hex_color):
    values = [int(hex_color[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in values]


def contrast(a, b):
    def luminance(color):
        return sum(a * b for a, b in zip(linear(color), (0.2126, 0.7152, 0.0722), strict=True))

    low, high = sorted((luminance(a), luminance(b)))
    return (high + 0.05) / (low + 0.05)


def simulate(hex_color, matrix):
    values = [
        max(0, min(1, sum(a * b for a, b in zip(row, linear(hex_color), strict=True))))
        for row in matrix
    ]
    srgb = [12.92 * x if x <= 0.0031308 else 1.055 * x ** (1 / 2.4) - 0.055 for x in values]
    return "#" + "".join(f"{round(x * 255):02X}" for x in srgb)


def flatten(value, name=""):
    if isinstance(value, dict):
        for key, child in value.items():
            if not key.startswith("$") and key != "theme":
                yield from flatten(child, f"{name}-{key}" if name else key)
    elif (
        isinstance(value, (int, float))
        or isinstance(value, str)
        and (value.startswith("#") or name.startswith(("typography-family-", "shadow-", "layout-")))
    ):
        if name.startswith("typography-family-"):
            value = json.dumps(value)
        elif name.endswith("Pt"):
            value = f"{value * 4 / 3 / 16:.6g}rem"
        elif isinstance(value, int) and name.startswith(("spacing-", "border-", "radius-")):
            value = f"{value}px"
        elif name.startswith("motion-") and name not in ("motion-forecastOpacity", "motion-p0Hz"):
            value = f"{value}ms"
        yield f"  --{name}: {value};"


def build_icons():
    indexes = []
    for row in (APP / "icon-source.txt").read_text(encoding="utf8").splitlines():
        if not row or row.startswith("#"):
            continue
        group, name, label, reason, geometry = row.split("|", 4)
        status = "SOURCE_REQUIRED" if reason == "SOURCE_REQUIRED" else "PROPOSED_EXTENSION"
        indexes.append(
            {
                "category": group,
                "id": name,
                "label": label,
                "status": status,
                "rationale": "BC 5.3, Hình 5.16" if status == "SOURCE_REQUIRED" else reason,
            }
        )
        for variant in ("outline", "filled"):
            directory = APP / "icons" / variant
            directory.mkdir(parents=True, exist_ok=True)
            paths = []
            for path in geometry.split("~"):
                solid = variant == "filled" and "Z" in path
                fill = ' fill="currentColor" fill-opacity=".55"' if solid else ""
                paths.append(f'<path d="{path}"{fill}/>')
            if variant == "filled" and not any("Z" in p for p in geometry.split("~")):
                paths.insert(
                    0,
                    '<rect x="2" y="2" width="20" height="20" rx="2" stroke="none" '
                    'fill="currentColor" fill-opacity=".19"/>',
                )
            svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24"
 viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"
 stroke-linecap="round" stroke-linejoin="round">
<title>{label}</title>
{"".join(paths)}
</svg>
"""
            (directory / f"{name}.svg").write_text(svg, encoding="utf8", newline="\n")
    assert len(indexes) == 48 and len({r["id"] for r in indexes}) == 48
    assert sum(x["status"] == "SOURCE_REQUIRED" for x in indexes) == 33
    with (DOCS / "PHASE_05A_ICON_INVENTORY.csv").open("w", encoding="utf-8-sig", newline="") as f:
        cols = [*indexes[0], "outline", "filled"]
        writer = csv.DictWriter(f, cols, lineterminator="\n")
        writer.writeheader()
        for row in indexes:
            writer.writerow(
                row
                | {
                    v: f"apps/design-system/icons/{v}/{row['id']}.svg"
                    for v in ("outline", "filled")
                }
            )
    return indexes


def main():
    tokens = json_file(TOKENS)
    css = [":root {", *flatten(tokens), "}"]
    for theme, roles in tokens["color"]["theme"].items():
        selector = ':root, [data-theme="light"]' if theme == "light" else '[data-theme="dark"]'
        # Shadows that read theme roles are repeated per theme so a nested
        # [data-theme] (e.g. a dark phone frame on a light page) resolves its own.
        themed = [f"  --shadow-{k}: {v};" for k, v in tokens["shadow"].items() if "var(" in v]
        roles_css = [f"  --{k}: {v};" for k, v in roles.items()]
        css.extend([selector + " {", *roles_css, *themed, "}"])
    (APP / "tokens.css").write_text("\n".join(css) + "\n", encoding="utf8", newline="\n")
    roles_pairs = [
        ("ink", "canvas"),
        ("ink", "surface"),
        ("muted", "surface"),
        ("muted", "canvas"),
        ("muted", "mutedSurface"),
        ("onPrimary", "primaryBg"),
        ("aiInk", "aiSurface"),
        ("warningInk", "warningSurface"),
        ("errorInk", "errorSurface"),
        ("focus", "surface"),
        ("focus", "canvas"),
        ("controlBorder", "surface"),
        ("ink", "well"),
        ("muted", "well"),
        ("controlBorder", "canvas"),
    ]
    ratios = []
    for theme, roles in tokens["color"]["theme"].items():
        for fg, bg in roles_pairs:
            minimum = 3 if fg in ("focus", "controlBorder") else 4.5
            value = contrast(roles[fg], roles[bg])
            assert value >= minimum, (theme, fg, bg, value)
            ratios.append(
                {"theme": theme, "fg": fg, "bg": bg, "ratio": round(value, 2), "minimum": minimum}
            )
    colors = (
        tokens["color"]["brand"]
        | tokens["color"]["secondary"]
        | {k: v["hex"] for k, v in tokens["color"]["traffic"].items()}
        | {k: v["hex"] for k, v in tokens["priority"].items()}
    )
    cvd = {
        key: {mode: simulate(v, matrix) for mode, matrix in MATRICES.items()}
        for key, v in colors.items()
    }
    figma_colors = {}
    for name, mapping in (
        ("brand", tokens["color"]["brand"]),
        ("secondary", tokens["color"]["secondary"]),
        ("traffic", tokens["color"]["traffic"]),
        ("priority", tokens["priority"]),
    ):
        for key, value in mapping.items():
            figma_colors[f"{name}/{key}"] = {
                "$type": "color",
                "$value": value if isinstance(value, str) else value["hex"],
            }
    (APP / "figma-color-import.json").write_text(
        json.dumps(figma_colors, indent=2) + "\n", encoding="utf8", newline="\n"
    )
    payload = {
        "tokens": tokens,
        "icons": build_icons(),
        "contrast": ratios,
        "cvd": cvd,
        "components": json_file(APP / "components.json"),
    }
    (APP / "preview-data.js").write_text(
        "window.designData = " + json.dumps(payload, ensure_ascii=False, indent=2) + ";\n",
        encoding="utf8",
        newline="\n",
    )
    print(f"{len(payload['icons'])} icons, {len(ratios)} passing contrast pairs.")


if __name__ == "__main__":
    main()
