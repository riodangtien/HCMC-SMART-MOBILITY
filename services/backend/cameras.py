"""Display-only view of public HCMC traffic cameras near Van Thanh.

Source: the public traffic portal of Sở Xây dựng TP.HCM (giaothong.hochiminhcity.gov.vn).
The portal has no public API or terms, so this adapter only does what a viewer's
browser does, for a few cameras, more slowly than the portal itself (5 s):

- the camera list is read at most once per day, with the session cookie the home page
  gives every visitor; only id, name, district, status and position are kept;
- a snapshot is fetched at most once per camera per ``interval_s``, held in memory for
  display, never written to disk, never used for KPI or training;
- only cameras inside ``radius_m`` of Van Thanh (at most ``max_cameras``) are served,
  and only the portal's own hosts are contacted.

Images can show people and number plates: the UI labels them OBSERVED, public camera.
"""

import http.cookiejar
import json
import math
import re
import threading
import time
import urllib.parse
import urllib.request

from services.backend.store import ServiceError
from services.unified.common import ROOT

PORTAL = "https://giaothong.hochiminhcity.gov.vn/"
LIST_URL = PORTAL + "ajaxpro/VDMS.Web.Library.AJAX.FolderAjax,VDMS.Web.Library.ashx"
SNAPSHOT = "http://giaothong.hochiminhcity.gov.vn:8007/Render/CameraHandler.ashx"
# the portal itself, and the snapshot host its own list points to (SnapshotUrl)
HOSTS = {"giaothong.hochiminhcity.gov.vn", "camera.thongtingiaothong.vn"}
SOURCE = "Sở Xây dựng TP.HCM · giaothong.hochiminhcity.gov.vn"
# Van Thanh study area (Điện Biên Phủ, Xô Viết Nghệ Tĩnh, Nguyễn Hữu Cảnh), WGS84
CENTER = (10.8008, 106.7165)
FIELDS = ["DisplayName", "CamId", "Code", "Location", "SnapshotUrl", "Disctrict", "CamStatus"]
MAX_IMAGE = 512 * 1024
LIST_TTL_S = 24 * 3600
UA = "HCMC-Smart-Mobility-research-prototype (display only)"
ALLOW_LIST = ROOT / "simulation/configs/public-cameras.json"
SNAPSHOT_HEADERS = {
    "Accept": "image/avif,image/webp,image/apng,image/*,*/*;q=0.8",
    "Accept-Language": "vi-VN,vi;q=0.9,en;q=0.8",
    "Referer": PORTAL,
}


def allow_list(path=ALLOW_LIST):
    try:
        return {str(c["camera_id"]): c for c in json.loads(path.read_text("utf-8"))["cameras"]}
    except (OSError, ValueError, KeyError, TypeError):
        return {}


class Http:
    """Stdlib client with one cookie jar, like a single browser tab."""

    def __init__(self, timeout=10):
        self.timeout = timeout
        self.opener = urllib.request.build_opener(
            urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar())
        )

    def request(self, method, url, body=None, headers=None):
        if urllib.parse.urlsplit(url).hostname not in HOSTS:
            raise ServiceError("CAMERA_HOST_NOT_ALLOWED", 502)
        req = urllib.request.Request(url, data=body, method=method)
        for key, value in {"User-Agent": UA, **(headers or {})}.items():
            req.add_header(key, value)
        with self.opener.open(req, timeout=self.timeout) as res:
            return res.status, res.headers.get("Content-Type", ""), res.read(MAX_IMAGE + 1)


CALL = re.compile(r"(?:new\s+)?([A-Za-z_$][\w.$]*)\(")


def parse_ajaxpro(text):
    """AjaxPro answers are JSON plus JavaScript constructors and calls such as
    ``new Ajax.Web.DataTable(cols, rows)`` and a trailing ``;/*``. One pass outside
    string literals turns each constructor into {"__new": name, "args": [...]}."""
    text = re.sub(r";/\*.*$", "", text.strip(), flags=re.S)
    out, i, start, in_str, depth = [], 0, 0, False, 0
    while i < len(text):
        c = text[i]
        if in_str:
            if c == "\\":
                i += 1
            elif c == '"':
                in_str = False
        elif c == '"':
            in_str = True
        elif (c.isalpha() or c in "_$") and (m := CALL.match(text, i)):
            out.append(text[start:i] + '{"__new":' + json.dumps(m.group(1)) + ',"args":[')
            depth += 1
            i = start = m.end()
            continue
        elif c == ")":
            if not depth:
                raise ValueError("UNBALANCED_CONSTRUCTOR")
            out.append(text[start:i] + "]}")
            depth -= 1
            start = i + 1
        i += 1
    if depth or in_str:
        raise ValueError("UNBALANCED_CONSTRUCTOR")
    out.append(text[start:])
    return json.loads("".join(out))


def column(col):
    if isinstance(col, list) and col:
        return col[0]
    if isinstance(col, dict):
        return col.get("Name") or col.get("name")
    return col


def records(node):
    """Every object carrying a Properties [{Name, Value}] list, and every DataTable row."""
    if isinstance(node, dict) and node.get("__new", "").endswith("DataTable"):
        args = node.get("args") or [[], []]
        cols = [column(c) for c in args[0]] if args and isinstance(args[0], list) else []
        rows = args[1] if len(args) > 1 and isinstance(args[1], list) else []
        for row in rows:
            if isinstance(row, list):
                yield dict(zip(cols, row, strict=False))
            elif isinstance(row, dict):
                yield row
        return
    if isinstance(node, dict):
        props = node.get("Properties")
        if isinstance(props, list):
            yield {p.get("Name"): p.get("Value") for p in props if isinstance(p, dict)}
            return
        for value in node.values():
            yield from records(value)
    elif isinstance(node, list):
        for value in node:
            yield from records(value)


def lat_lng(location):
    """Accept GeoJSON, WKT or any pair of numbers; HCMC lat is ~10-11, lng ~106-107."""
    if isinstance(location, str):
        try:
            location = json.loads(location)
        except ValueError:
            pass
    if isinstance(location, dict):
        location = location.get("coordinates") or [location.get("lng"), location.get("lat")]
    numbers = (
        location if isinstance(location, list) else re.findall(r"-?\d+(?:\.\d+)?", str(location))
    )
    try:
        values = [float(x) for x in numbers][:2]
    except (TypeError, ValueError):
        return None
    if len(values) != 2:
        return None
    lat = next((v for v in values if 8 <= v <= 12), None)
    lng = next((v for v in values if 104 <= v <= 108), None)
    return (lat, lng) if lat is not None and lng is not None else None


# The portal list carries no coordinates for most cameras; then a camera counts as near
# Van Thanh when its name names a street of the study area, outside Bình Dương/Đồng Nai.
STREETS = (
    "điện biên phủ",
    "xô viết nghệ tĩnh",
    "nguyễn hữu cảnh",
    "ngô tất tố",
    "đinh bộ lĩnh",
    "ung văn khiêm",
    "nguyễn văn thương",
    "hàng xanh",
    "văn thánh",
    "phan văn hân",
    "bạch đằng",
    "nguyễn gia trí",
)
ELSEWHERE = ("bình dương", "mỹ phước", "tân vạn", "đồng nai", "dĩ an", "thủ dầu một")


def street_match(r):
    text = " ".join(str(r.get(k) or "") for k in ("DisplayName", "Code", "Disctrict")).lower()
    return any(s in text for s in STREETS) and not any(s in text for s in ELSEWHERE)


def distance_m(a, b):
    k = math.pi / 180
    dlat, dlng = (b[0] - a[0]) * k, (b[1] - a[1]) * k
    h = math.sin(dlat / 2) ** 2 + math.cos(a[0] * k) * math.cos(b[0] * k) * math.sin(dlng / 2) ** 2
    return 2 * 6371000 * math.asin(math.sqrt(h))


class PublicCameras:
    def __init__(
        self, enabled=True, interval_s=15, radius_m=1800, max_cameras=8, http=None, allow=None
    ):
        self.enabled, self.interval_s = enabled, interval_s
        self.radius_m, self.max_cameras = radius_m, max_cameras
        self.http = http or Http()
        self.lock = threading.Lock()
        self.cameras, self.listed_at, self.list_error, self.total = [], 0.0, None, 0
        self.images = {}  # cam id -> (fetched_at, content_type, bytes), memory only
        self.failures = {}  # cam id -> (retry_after, code, count): never hammer a failing camera
        self.allow = allow_list() if allow is None else allow

    def _page(self, page):
        body = {
            "path": "/root/vdms/tangthu/data/layerdata/camera",
            "isInTree": False,
            "searchKey": "",
            "layer": ["CAMERA"],
            "detail": False,
            "page": page,
            "limit": 100,
            "filterQuery": ["Publish:true AND CamStatus:UP"],
            "sortby": {"SortInfo": [{"Field": "ModifiedDate", "Direction": 1}]},
            "returnFields": FIELDS,
        }
        _, _, raw = self.http.request(
            "POST",
            LIST_URL,
            json.dumps(body).encode(),
            {
                "X-AjaxPro-Method": "SearchQuery",
                "Content-Type": "text/plain; charset=utf-8",
                "Referer": PORTAL,
            },
        )
        try:
            data = parse_ajaxpro(raw.decode("utf-8", "replace"))
        except ValueError:
            raise ServiceError("CAMERA_LIST_UNPARSEABLE", 502) from None
        if isinstance(data, dict) and data.get("error"):
            raise ServiceError("CAMERA_LIST_REFUSED", 502)
        value = data.get("value") if isinstance(data, dict) else None
        total = value[2] if isinstance(value, list) and len(value) > 2 else None
        return list(records(data)), total if isinstance(total, int) else None

    def _list(self):
        self.http.request("GET", PORTAL)  # the visitor session cookie
        found, page, total = {}, 1, None
        while page <= 10:
            rows, total = self._page(page)
            before = len(found)
            for r in rows:
                if r.get("CamId"):  # NodeInfo and DataTable rows describe the same camera
                    merged = found.setdefault(str(r["CamId"]), {})
                    merged.update({k: v for k, v in r.items() if v not in (None, "")})
            done = len(found) == before or (total is not None and page * 100 >= total)
            if done or total is None and len(rows) < 100:
                break
            page += 1
            time.sleep(1)
        near = []
        for r in found.values():
            pos = lat_lng(r.get("Location") or r.get("Latlng") or r.get("LatLng"))
            if pos is not None:
                d = distance_m(CENTER, pos)
                if d > self.radius_m:
                    continue
                match = "DISTANCE"
            elif self.allow:
                if str(r["CamId"]) not in self.allow:
                    continue
                d, match = None, "REVIEWED_LIST"
            elif street_match(r) and "bình thạnh" in str(r.get("Disctrict") or "").lower():
                d, match = None, "STREET_NAME"
            else:
                continue
            near.append(
                {
                    "camera_id": str(r["CamId"]),
                    "name": r.get("DisplayName") or r.get("Code") or str(r["CamId"]),
                    "district": r.get("Disctrict"),
                    "status": r.get("CamStatus"),
                    "lat": pos[0] if pos else None,
                    "lng": pos[1] if pos else None,
                    "distance_m": None if d is None else round(d),
                    "match": match,
                    "snapshot_url": r.get("SnapshotUrl"),
                }
            )
        near.sort(
            key=lambda c: (
                c["distance_m"] is None,
                c["distance_m"] or 0,
                "bình thạnh" not in str(c["district"] or "").lower(),  # Van Thanh's district first
                c["name"],
            )
        )
        return near[: self.max_cameras], len(found)

    def listing(self):
        if not self.enabled:
            return {"status": "UNAVAILABLE", "reason": "PUBLIC_CAMERAS_DISABLED", "cameras": []}
        with self.lock:
            if time.time() - self.listed_at > LIST_TTL_S or (
                self.list_error and time.time() - self.listed_at > 300
            ):
                self.listed_at = time.time()
                try:
                    self.cameras, self.total = self._list()
                    self.list_error = None
                except ServiceError as exc:
                    self.list_error = exc.code
                except OSError:
                    self.list_error = "CAMERA_PORTAL_UNREACHABLE"
        # portal_image_url lets the viewer's browser load the image itself, as the portal page
        # does, when the backend proxy is refused
        public = [
            {k: v for k, v in c.items() if k != "snapshot_url"}
            | {"portal_image_url": self.image_url(c)}
            for c in self.cameras
        ]
        return {
            "status": "AVAILABLE" if public else "UNAVAILABLE",
            "reason": self.list_error or (None if public else "NO_PUBLIC_CAMERA_NEAR_VAN_THANH"),
            "data_class": "OBSERVED",
            "source": SOURCE,
            "use": "DISPLAY_ONLY_NOT_STORED_NOT_USED_FOR_KPI",
            "refresh_s": self.interval_s,
            "center": {"lat": CENTER[0], "lng": CENTER[1]},
            "radius_m": self.radius_m,
            "listed_at_utc_s": int(self.listed_at) or None,
            "cameras": public,
        }

    @staticmethod
    def image_url(cam):
        url = cam.get("snapshot_url") or ""
        if urllib.parse.urlsplit(url).hostname in HOSTS:
            return url
        query = urllib.parse.urlencode({"id": cam["camera_id"], "bg": "black", "w": 300, "h": 200})
        return SNAPSHOT + "?" + query

    def snapshot(self, camera_id):
        if not self.enabled:
            raise ServiceError("PUBLIC_CAMERAS_DISABLED", 404)
        cam = next((c for c in self.cameras if c["camera_id"] == camera_id), None)
        if cam is None:
            raise ServiceError("CAMERA_NOT_IN_STUDY_AREA", 404)
        with self.lock:
            cached = self.images.get(camera_id)
            if cached and time.time() - cached[0] < self.interval_s:
                return cached
            failed = self.failures.get(camera_id)
            if failed and time.time() < failed[0]:
                raise ServiceError(failed[1], 502)
            url = self.image_url(cam)
            sep = "&" if "?" in url else "?"
            try:
                status, ctype, data = self.http.request(
                    "GET",
                    url + sep + "t=" + str(int(time.time() * 1000)),
                    headers=SNAPSHOT_HEADERS,
                )
                if status == 204 or (status == 200 and not data):
                    raise ServiceError("CAMERA_OFFLINE_AT_SOURCE", 502)
                if status != 200 or not ctype.startswith("image/") or len(data) > MAX_IMAGE:
                    raise ServiceError("CAMERA_SNAPSHOT_INVALID", 502)
            except (OSError, ValueError, ServiceError) as exc:
                code = exc.code if isinstance(exc, ServiceError) else None
                code = code or "CAMERA_SNAPSHOT_UNREACHABLE:" + type(exc).__name__
                count = (failed[2] if failed else 0) + 1
                # back off 60 s, 120 s, ... up to 15 min
                self.failures[camera_id] = (
                    time.time() + min(900, 60 * 2 ** (count - 1)),
                    code,
                    count,
                )
                raise ServiceError(code, 502) from None
            self.failures.pop(camera_id, None)
            self.images[camera_id] = (time.time(), ctype, data)
            return self.images[camera_id]
