"""Fixed subprocess command for a single API-owned SUMO job."""

import json
import sys

from services.backend.config import ID_RE, Settings
from services.backend.fs import Lease, child
from services.backend.projection import Projection
from services.backend.store import Store
from services.backend.windows_job import attach_current_worker
from services.unified.orchestrator import Request, live


def main():
    if len(sys.argv) != 2 or not ID_RE.fullmatch(sys.argv[1]):
        return 2
    run_id = sys.argv[1]
    settings = Settings.load()
    lease = Lease(settings.data / "worker.lock")
    if not lease.acquire():
        return 3
    try:
        row = Store(settings.db).run(run_id)
        if row["state"] != "VALIDATING":
            return 4
        attach_current_worker()
        data = json.loads(row["request_json"])
        req = Request(
            run_id,
            row["scenario_id"],
            row["network_id"],
            data["seed"],
            data["load"],
            data["forecast"],
            data.get("model_version"),
        )
        observer = Projection(settings.sampling_s, data["streaming"])
        result = live(
            req,
            settings.runs,
            settings.fixture,
            settings.reference,
            observer=observer,
            cancel_path=child(settings.data / "control", run_id + ".cancel"),
        )
        print(json.dumps({k: result[k] for k in ("run_id", "status", "error_code")}))
        return 0 if result["status"] in ("COMPLETED", "CANCELLED") else 5
    finally:
        lease.close()


if __name__ == "__main__":
    raise SystemExit(main())
