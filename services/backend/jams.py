"""Live jam areas from the public traffic portal, matched to Van Thanh network edges.

Source: Sở Xây dựng TP.HCM, giaothong.hochiminhcity.gov.vn, the jam layer of its home map
(AjaxPro ``HTDPAjax.GetLocationAlert``). Its ``value`` is a list of JSON strings, one per
area: ID, AreaDesc, Speed, Shape (GeoJSON polygon under Shape.Shape), Radius, Time.

Use, as for the cameras (decision P07-D02, P07-D04): read at most once per ``ttl_s``, held
in memory only, never written to disk, never used for KPI or training. An edge whose
midpoint lies in a jam area gets the area's speed for routing advice, labelled OBSERVED.
The speed unit is taken as km/h (the portal shows it beside "km/h"); a speed missing or
out of 0-120 leaves the edge without an observed speed.
"""

import json
import math
import threading
import time

from services.backend.cameras import PORTAL, Http, parse_ajaxpro
from services.backend.store import ServiceError

ALERT_URL = PORTAL + "ajaxpro/HTDP.Library.AJAX.HTDPAjax,HTDP.Library.ashx"
FIELDS = ["ID", "AreaDesc", "Speed", "Shape", "Radius", "Time"]
SOURCE = "Sở Xây dựng TP.HCM · giaothong.hochiminhcity.gov.vn (bản đồ kẹt xe)"


def lng_lat(pair):
    """HCMC: lat ~10-11, lng ~106-107; accept either order."""
    try:
        a, b = float(pair[0]), float(pair[1])
    except (TypeError, ValueError, IndexError):
        return None
    if 100 < a < 110 and 5 < b < 15:
        return a, b
    if 100 < b < 110 and 5 < a < 15:
        return b, a
    return None


def rings(shape):
    """Outer rings of a GeoJSON Polygon/MultiPolygon, possibly nested or as a string."""
    for _ in range(3):
        if isinstance(shape, str):
            try:
                shape = json.loads(shape)
            except ValueError:
                return []
        if isinstance(shape, dict) and "coordinates" not in shape and "Shape" in shape:
            shape = shape["Shape"]
    if not isinstance(shape, dict):
        return []
    coords, kind = shape.get("coordinates"), str(shape.get("type", "Polygon"))
    polygons = coords if kind == "MultiPolygon" else [coords]
    out = []
    for poly in polygons or []:
        if isinstance(poly, list) and poly and isinstance(poly[0], list):
            ring = [p for p in map(lng_lat, poly[0]) if p]
            if len(ring) >= 3:
                out.append(ring)
    return out


def inside(point, ring):
    x, y = point
    hit = False
    for (x1, y1), (x2, y2) in zip(ring, ring[1:] + ring[:1], strict=True):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            hit = not hit
    return hit


def areas(raw):
    """Parse a GetLocationAlert answer into areas with rings and a speed in m/s."""
    data = parse_ajaxpro(raw) if isinstance(raw, str) else raw
    if isinstance(data, dict) and data.get("error"):
        raise ServiceError("JAM_FEED_REFUSED", 502)
    value = data.get("value") if isinstance(data, dict) else None
    out = []
    for item in value if isinstance(value, list) else []:
        if isinstance(item, str):
            try:
                item = json.loads(item)
            except ValueError:
                continue
        if not isinstance(item, dict):
            continue
        try:
            kmh = float(item.get("Speed"))
        except (TypeError, ValueError):
            kmh = math.nan
        found = rings(item.get("Shape"))
        if not found:
            continue
        out.append(
            {
                "area_id": str(item.get("ID", "")),
                "description": str(item.get("AreaDesc") or "")[:200],
                "speed_mps": kmh / 3.6 if math.isfinite(kmh) and 0 <= kmh <= 120 else None,
                "time": str(item.get("Time") or "")[:40],
                "rings": found,
            }
        )
    return out


def match(found, midpoints):
    """{edge: speed_mps} for edges whose WGS84 midpoint lies in a jam area (slowest wins),
    and the areas that touch the network."""
    speeds, touching = {}, []
    for area in found:
        hit = [e for e, p in midpoints.items() if any(inside(p, r) for r in area["rings"])]
        if not hit:
            continue
        touching.append(
            {k: area[k] for k in ("area_id", "description", "time")} | {"edges": len(hit)}
        )
        if area["speed_mps"] is None:
            continue
        for e in hit:
            speeds[e] = min(speeds.get(e, math.inf), area["speed_mps"])
    return speeds, touching


class JamFeed:
    def __init__(self, enabled=True, ttl_s=120, http=None):
        self.enabled, self.ttl_s = enabled, ttl_s
        self.http = http or Http()
        self.lock = threading.Lock()
        self.cached = None  # (fetched_utc_s, areas)
        self.failed_until = 0.0

    def fetch(self):
        self.http.request("GET", PORTAL)  # the visitor session cookie
        _, _, raw = self.http.request(
            "POST",
            ALERT_URL,
            json.dumps({"fields": FIELDS}).encode(),
            {
                "X-AjaxPro-Method": "GetLocationAlert",
                "Content-Type": "text/plain; charset=utf-8",
                "Referer": PORTAL,
            },
        )
        try:
            return areas(raw.decode("utf-8", "replace"))
        except ValueError:
            raise ServiceError("JAM_FEED_UNPARSEABLE", 502) from None

    def current(self):
        """(fetched_utc_s, areas); raises ServiceError when off or unreachable."""
        if not self.enabled:
            raise ServiceError("JAM_FEED_DISABLED", 503)
        with self.lock:
            now = time.time()
            if self.cached and now - self.cached[0] < self.ttl_s:
                return self.cached
            if now < self.failed_until:
                raise ServiceError("JAM_FEED_BACKOFF", 503)
            try:
                found = self.fetch()
            except ServiceError:
                self.failed_until = now + 60
                raise
            except Exception as exc:  # network errors of any kind: back off, say which
                self.failed_until = now + 60
                raise ServiceError("JAM_FEED_UNREACHABLE:" + type(exc).__name__, 503) from None
            self.cached = now, found
            return self.cached
