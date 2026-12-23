"""Operator-controlled paths and bounded local defaults."""

import ipaddress
import os
import re
import socket
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlsplit

from services.unified.common import FORECAST_MODELS, ROOT, V2_NETWORK

# private ranges a campus network uses (RFC 1918, IPv6 unique-local and link-local)
CAMPUS_NETWORKS = tuple(
    ipaddress.ip_network(n)
    for n in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16", "fc00::/7", "fe80::/10")
)
HISTORICAL = ROOT.parent / "2026-12-13/phase-00-audit-m-i-tr/outputs"


def env_path(key, default):
    value = os.environ.get("HCMC_" + key)
    return Path(value).expanduser().resolve() if value else default.resolve()


def env_int(key, default, low, high):
    value = int(os.environ.get("HCMC_" + key, default))
    if not low <= value <= high:
        raise ValueError("INVALID_SETTING:" + key)
    return value


@dataclass(frozen=True)
class Settings:
    data: Path = field(default_factory=lambda: ROOT / "outputs/phase04-backend")
    fixture: Path = HISTORICAL / "PHASE_03F2/work/network"
    reference: Path = HISTORICAL / "PHASE_03E2/work/reference/van-thanh-v2/reference.json"
    archive: Path = HISTORICAL
    db_path: Path | None = None
    output_path: Path | None = None
    export_path: Path | None = None
    port: int = 8000
    queue_limit: int = 8
    worker_timeout_s: int = 240
    sampling_s: int = 30
    max_body: int = 32_768
    max_subscribers: int = 8
    max_export_bytes: int = 64 * 1024 * 1024
    max_events: int = 100
    request_limit: int = 240
    research_mode: bool = True
    lan: bool = False  # bind to the campus network instead of 127.0.0.1 only
    registration: bool = True  # residents may create their own citizen accounts
    public_cameras: bool = False  # off unless loaded from the environment (tests never call out)
    camera_interval_s: int = 15
    jam_feed: bool = False  # live jam areas of the same portal, off in tests
    city_graph: Path = field(
        default_factory=lambda: ROOT / "datasets/processed/hcmc-city-v1/graph.json.gz"
    )

    @classmethod
    def load(cls):
        data = env_path("DATA", ROOT / "outputs/phase04-backend")
        research = os.environ.get("HCMC_RESEARCH_MODE", "1")
        if research not in ("0", "1"):
            raise ValueError("INVALID_SETTING:RESEARCH_MODE")
        return cls(
            data=data,
            fixture=env_path("FIXTURE_NETWORK", cls.fixture),
            reference=env_path("DEPARTURE_REFERENCE", cls.reference),
            archive=env_path("HISTORICAL_OUTPUTS", cls.archive),
            db_path=env_path("DATABASE", data / "metadata.sqlite3"),
            output_path=env_path("RUN_OUTPUT", data / "runs"),
            export_path=env_path("ARTIFACT_OUTPUT", data / "exports"),
            port=env_int("PORT", 8000, 1024, 65535),
            queue_limit=env_int("QUEUE_LIMIT", 8, 1, 32),
            worker_timeout_s=env_int("WORKER_TIMEOUT_S", 240, 20, 600),
            sampling_s=env_int("SAMPLING_S", 30, 5, 120),
            max_body=env_int("REQUEST_BYTES", 32_768, 1024, 131072),
            max_subscribers=env_int("WS_LIMIT", 8, 1, 24),
            max_export_bytes=env_int("EXPORT_BYTES", 64 * 1024**2, 1024**2, 256 * 1024**2),
            request_limit=env_int("REQUESTS_PER_MINUTE", 240, 20, 3000),
            research_mode=research == "1",
            lan=os.environ.get("HCMC_LAN", "0") == "1",
            registration=os.environ.get("HCMC_REGISTRATION", "1") == "1",
            public_cameras=os.environ.get("HCMC_PUBLIC_CAMERAS", "1") == "1",
            camera_interval_s=env_int("CAMERA_INTERVAL_S", 15, 10, 300),
            jam_feed=os.environ.get("HCMC_JAM_FEED", "1") == "1",
        )

    @property
    def db(self):
        return self.db_path or self.data / "metadata.sqlite3"

    @property
    def runs(self):
        return self.output_path or self.data / "runs"

    @property
    def exports(self):
        return self.export_path or self.data / "exports"

    @property
    def origins(self):
        return {f"http://{host}:{self.port}" for host in ("127.0.0.1", "localhost", "[::1]")}

    @property
    def bind_host(self):
        return "0.0.0.0" if self.lan else "127.0.0.1"

    def host_allowed(self, host):
        """Loopback always; on the campus network also private addresses and this
        machine's own name. Public names are refused (DNS rebinding)."""
        host = (host or "").strip("[]").lower()
        if host in ("127.0.0.1", "localhost", "::1"):
            return True
        if not self.lan:
            return False
        name = socket.gethostname().lower()
        if host in (name, name + ".local"):
            return True
        try:
            ip = ipaddress.ip_address(host)
        except ValueError:
            return False
        return any(ip in net for net in CAMPUS_NETWORKS)

    def origin_allowed(self, origin):
        if origin in self.origins:
            return True
        try:
            parts = urlsplit(origin)
            return (
                self.lan
                and parts.scheme == "http"
                and parts.port == self.port
                and self.host_allowed(parts.hostname)
            )
        except ValueError:
            return False

    def lan_urls(self):
        """The address other computers use: the interface of the default route first
        (virtual adapters such as VMware or VirtualBox are left out when it is known)."""
        if not self.lan:
            return []
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
                probe.connect(("10.255.255.255", 1))  # no packet is sent for UDP connect
                primary = probe.getsockname()[0]
            if any(ipaddress.ip_address(primary) in net for net in CAMPUS_NETWORKS[:3]):
                return [f"http://{primary}:{self.port}/ui/"]
        except OSError:
            pass
        found = set()
        try:
            for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
                ip = info[4][0]
                if any(ipaddress.ip_address(ip) in net for net in CAMPUS_NETWORKS[:3]):
                    found.add(f"http://{ip}:{self.port}/ui/")
        except OSError:
            pass
        return sorted(found)

    def prepare(self):
        if any(name in os.environ for name in ("HCMC_MODEL_OVERRIDE", "HCMC_NETWORK_OVERRIDE")):
            raise ValueError("MODEL_AND_NETWORK_PATHS_ARE_REGISTERED")
        for path in (self.data, self.db.parent, self.runs, self.exports, self.data / "control"):
            path.mkdir(parents=True, exist_ok=True)
        if self.runs.resolve() == self.exports.resolve():
            raise ValueError("RUNS_AND_EXPORTS_MUST_BE_DISTINCT")

    def paths(self):
        return {
            "v2_network": V2_NETWORK,
            "fixture_network": self.fixture,
            "model_registry": FORECAST_MODELS,
        }


ID_RE = re.compile(r"^r-[0-9a-f]{32}$")
ARCHIVE_IDS = {"archive-fixture", "archive-routing", "archive-departure", "archive-unified"}
