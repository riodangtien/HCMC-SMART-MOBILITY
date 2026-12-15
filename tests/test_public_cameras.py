import json

import pytest

from services.backend.cameras import PublicCameras, lat_lng, parse_ajaxpro, records
from services.backend.store import ServiceError


def camera(cam_id, location, name="Cam", district=None):
    props = {"CamId": cam_id, "DisplayName": name, "Location": location, "CamStatus": "UP"}
    props["Disctrict"] = district
    return {"Properties": [{"Name": k, "Value": v} for k, v in props.items()]}


class FakePortal:
    def __init__(self, cams, image=b"\xff\xd8jpeg"):
        self.cams, self.image, self.calls = cams, image, []

    def request(self, method, url, body=None, headers=None):
        self.calls.append((method, url))
        if "ajaxpro" in url:
            payload = {"value": [True, [self.cams]]}
            return 200, "text/plain", (json.dumps(payload) + ";/*").encode()
        if "CameraHandler" in url:
            return 200, "image/jpeg", self.image
        return 200, "text/html", b"<html></html>"


def test_lat_lng_accepts_common_formats():
    assert lat_lng("POINT (106.7165 10.8008)") == (10.8008, 106.7165)
    assert lat_lng({"type": "Point", "coordinates": [106.71, 10.80]}) == (10.80, 106.71)
    assert lat_lng("10.80, 106.71") == (10.80, 106.71)
    assert lat_lng("nowhere") is None


def test_parse_ajaxpro_reads_datatables_and_constructors():
    text = (
        '{"value":[{"Name":"x ( new Foo("},[[{"Properties":[{"Name":"CamId","Value":"1"}]}],'
        'new Ajax.Web.DataTable([["CamId","System.String"],["Location","System.String"]],'
        '[["1","POINT (106.7 10.8)"],["2",null]])],680,new Date(Date.UTC(2026,0,1))]};/*'
    )
    data = parse_ajaxpro(text)
    assert data["value"][0]["Name"] == "x ( new Foo("
    assert data["value"][2] == 680
    rows = list(records(data))
    assert rows[1] == {"CamId": "1", "Location": "POINT (106.7 10.8)"}
    with pytest.raises(ValueError):
        parse_ajaxpro('{"a":new X(1}')


def test_cameras_without_coordinates_match_by_street_name():
    portal = FakePortal(
        [
            camera("dbp", None, "Điện Biên Phủ - Nguyễn Văn Thương 2", "Quận Bình Thạnh"),
            camera("q3", None, "Nam Kỳ Khởi Nghĩa - Điện Biên Phủ 1", "Quận 3"),
            camera("bd", None, "Mỹ Phước Tân Vạn - Điện Biên Phủ"),
            camera("q1", None, "Cầu vượt An Sương 3"),
        ]
    )
    out = PublicCameras(allow={}, http=portal).listing()
    assert [(c["camera_id"], c["match"]) for c in out["cameras"]] == [("dbp", "STREET_NAME")]
    assert out["cameras"][0]["distance_m"] is None


def test_unparseable_list_has_its_own_reason():
    class Broken(FakePortal):
        def request(self, method, url, body=None, headers=None):
            if "ajaxpro" in url:
                return 200, "text/plain", b'{"value":new X(}'
            return super().request(method, url, body, headers)

    assert PublicCameras(allow={}, http=Broken([])).listing()["reason"] == "CAMERA_LIST_UNPARSEABLE"


def test_only_nearby_cameras_are_listed_and_snapshots_are_throttled():
    portal = FakePortal(
        [
            camera("near", "POINT (106.7170 10.8010)", "Điện Biên Phủ"),
            camera("far", "POINT (106.6600 10.7600)", "Quận 1"),
        ]
    )
    cams = PublicCameras(allow={}, http=portal, interval_s=15)
    out = cams.listing()
    assert out["status"] == "AVAILABLE" and out["data_class"] == "OBSERVED"
    assert [c["camera_id"] for c in out["cameras"]] == ["near"]
    assert "snapshot_url" not in out["cameras"][0]
    first = cams.snapshot("near")
    assert cams.snapshot("near") is first  # within the interval: no second upstream fetch
    assert sum("CameraHandler" in u for _, u in portal.calls) == 1
    with pytest.raises(ServiceError) as err:
        cams.snapshot("far")
    assert err.value.code == "CAMERA_NOT_IN_STUDY_AREA"


def test_refused_list_and_disabled_source_are_unavailable():
    class Refusing(FakePortal):
        def request(self, method, url, body=None, headers=None):
            if "ajaxpro" in url:
                return 200, "text/plain", b'{"error":{"Message":"User is not authenticated."}}'
            return super().request(method, url, body, headers)

    out = PublicCameras(allow={}, http=Refusing([])).listing()
    assert out["status"] == "UNAVAILABLE" and out["reason"] == "CAMERA_LIST_REFUSED"
    off = PublicCameras(enabled=False, http=FakePortal([])).listing()
    assert off["reason"] == "PUBLIC_CAMERAS_DISABLED"


def test_snapshot_rejects_non_image():
    portal = FakePortal([camera("near", "POINT (106.7170 10.8010)")], image=b"x")
    portal.request_orig = portal.request

    def html(method, url, body=None, headers=None):
        if "CameraHandler" in url:
            return 200, "text/html", b"<html>"
        return portal.request_orig(method, url, body, headers)

    portal.request = html
    cams = PublicCameras(allow={}, http=portal)
    cams.listing()
    with pytest.raises(ServiceError) as err:
        cams.snapshot("near")
    assert err.value.code == "CAMERA_SNAPSHOT_INVALID"


def test_camera_endpoint_is_off_in_default_settings(tmp_path):
    from fastapi.testclient import TestClient

    from services.backend.app import create_app
    from services.backend.config import Settings

    app = create_app(Settings(data=tmp_path))
    with TestClient(app, base_url="http://localhost:8000") as client:
        body = client.get("/v1/cameras").json()
        assert body["status"] == "UNAVAILABLE" and body["reason"] == "PUBLIC_CAMERAS_DISABLED"
        assert client.get("/v1/cameras/x/snapshot").status_code == 404


def test_reviewed_list_wins_and_failing_snapshots_back_off():
    class Down(FakePortal):
        def request(self, method, url, body=None, headers=None):
            if "CameraHandler" in url:
                self.calls.append((method, url))
                raise ConnectionResetError("closed")
            return super().request(method, url, body, headers)

    portal = Down([camera("keep", None, "Somewhere"), camera("drop", None, "Điện Biên Phủ")])
    cams = PublicCameras(http=portal, allow={"keep": {}})
    out = cams.listing()
    assert [(c["camera_id"], c["match"]) for c in out["cameras"]] == [("keep", "REVIEWED_LIST")]
    for _ in range(3):
        with pytest.raises(ServiceError) as err:
            cams.snapshot("keep")
        assert err.value.code == "CAMERA_SNAPSHOT_UNREACHABLE:ConnectionResetError"
    assert sum("CameraHandler" in u for _, u in portal.calls) == 1  # later calls hit the backoff


def test_repository_allow_list_is_valid():
    from services.backend.cameras import allow_list

    assert len(allow_list()) == 3
