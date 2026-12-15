"""Static checks for the Phase 05B dashboard and Citizen App prototypes.

Checks that every screen in the catalog exists, that source labels come from the
approved set, that assets stay local (offline handoff) and that referenced icons exist.
"""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APPS = ROOT / "apps"
ICONS = APPS / "design-system/icons/outline"
LABELS = {"DEMO", "LIVE SIMULATION", "RECORDED REPLAY", "UNAVAILABLE", "BLOCKED", "DEFERRED"}
FILES = {
    "dashboard": [
        "index.html",
        "dashboard.css",
        "dashboard.js",
        "dashboard-data.js",
        "dashboard-live.js",
    ],
    "citizen-app": ["index.html", "citizen.css", "citizen.js", "citizen-live.js"],
    "shared": ["hcmc-live.js"],
}


def main():
    texts = {}
    for app, names in FILES.items():
        for name in names:
            path = APPS / app / name
            assert path.is_file(), path
            texts[f"{app}/{name}"] = path.read_text(encoding="utf8")
    for name, text in texts.items():
        assert not re.search(r"(?:src|href)=\"https?://|url\(\s*['\"]?https?://", text), name
    dash = texts["dashboard/dashboard.js"]
    citizen = texts["citizen-app/citizen.js"]
    dashboards = re.findall(r'\{id:"(d\d)"', dash)
    screens = re.findall(r'\{id:"(c\d+)"', citizen)
    assert dashboards == [f"d{i}" for i in range(1, 6)], dashboards
    assert screens == [f"c{i}" for i in range(1, 11)], screens
    used = set(re.findall(r'srcTag\("([A-Z ]+)"', dash))
    used |= set(re.findall(r'src\("([A-Z ]+)"', citizen))
    assert used and used <= LABELS, used - LABELS
    icons = set(re.findall(r'icon\("([a-z0-9-]+)"', dash + citizen))
    data = texts["dashboard/dashboard-data.js"]
    icons |= set(re.findall(r'icon:"([a-z0-9-]+)"', dash + data))
    missing = sorted(i for i in icons if not (ICONS / f"{i}.svg").is_file())
    assert not missing, missing
    for app in ("dashboard", "citizen-app"):
        html = texts[f"{app}/index.html"]
        assert 'lang="vi"' in html and 'class="skip"' in html, app
        assert "../design-system/tokens.css" in html and "../design-system/soft-ui.css" in html, app
        assert "../shared/hcmc-live.js" in html, app
    result = {
        "dashboards": dashboards,
        "citizen_screens": screens,
        "labels": sorted(used),
        "icons": len(icons),
    }
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
