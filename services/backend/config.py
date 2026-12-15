"""Operator-controlled paths and bounded local defaults."""

import os
import re
from dataclasses import dataclass, field
from pathlib import Path

from services.unified.common import FORECAST_MODELS, ROOT, V2_NETWORK

# Historical Phase 03 artifacts (fixture network, departure reference, evidence archive).
# Resolution order: HCMC_HISTORICAL_OUTPUTS, then the in-repo location, then the legacy
# sibling folder used before the paths became configurable.
IN_REPO_HISTORICAL = ROOT / "outputs/historical"
LEGACY_HISTORICAL = ROOT.parent / "2026-12-13/phase-00-audit-m-i-tr/outputs"
FIXTURE_SUBPATH = "PHASE_03F2/work/network"
REFERENCE_SUBPATH = "PHASE_03E2/work/reference/van-thanh-v2/reference.json"


def historical_root():
    value = os.environ.get("HCMC_HISTORICAL_OUTPUTS")
    if value:
        return Path(value).expanduser().resolve()
    for candidate in (IN_REPO_HISTORICAL, LEGACY_HISTORICAL):
        if candidate.is_dir():
            return candidate.resolve()
    return IN_REPO_HISTORICAL.resolve()


HISTORICAL = historical_root()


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
    fixture: Path = HISTORICAL / FIXTURE_SUBPATH
    reference: Path = HISTORICAL / REFERENCE_SUBPATH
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

    @classmethod
    def load(cls):
        data = env_path("DATA", ROOT / "outputs/phase04-backend")
        research = os.environ.get("HCMC_RESEARCH_MODE", "1")
        if research not in ("0", "1"):
            raise ValueError("INVALID_SETTING:RESEARCH_MODE")
        historical = historical_root()
        return cls(
            data=data,
            fixture=env_path("FIXTURE_NETWORK", historical / FIXTURE_SUBPATH),
            reference=env_path("DEPARTURE_REFERENCE", historical / REFERENCE_SUBPATH),
            archive=historical,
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
