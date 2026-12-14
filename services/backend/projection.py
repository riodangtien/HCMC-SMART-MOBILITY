"""Read-only confirmed TraCI observer. The controller and physics remain authoritative."""

import json
import logging
from collections import Counter
from types import SimpleNamespace

import sumolib

from services.backend.quality import quality_eta
from services.unified.classification import current_state
from services.unified.common import read
from services.unified.contracts import EventStore, forecast_error
from services.unified.publish import first

LOG = logging.getLogger(__name__)


class Projection:
    def __init__(self, period, enabled):
        self.period = period
        self.enabled = enabled
        self.store = None
        self.offsets = {}
        self.last = 0
        self.failed = False
        self.pretrip = False
        self.sampled_frames = 0
        self.signals = {}

    def prepare(self, target, req, network_hash, quality, policy, bundle, plan):
        self.raw = target / "raw"
        self.store = EventStore(
            target / "live-events.jsonl", req.run_id, req.scenario, network_hash, quality, policy
        )
        self.net = sumolib.net.readNet(str(bundle / "network.net.xml"))
        self.graph = SimpleNamespace(
            length={edge.getID(): edge.getLength() for edge in self.net.getEdges()}
        )
        self.plan = plan
        self.req = req
        self.model = plan["pinned_forecast_registry"] if req.forecast != "off" else None
        self.store.emit("simulation_status", {"status": "RUNNING", "mode": "LIVE SIMULATION"}, 0)

    def tail(self, filename):
        p = self.raw / filename
        if not p.is_file():
            return
        with p.open("rb") as f:
            f.seek(self.offsets.get(filename, 0))
            for _ in range(512):
                row = f.readline(262_145)
                if not row or not row.endswith(b"\n"):
                    break
                self.offsets[filename] = f.tell()
                yield json.loads(row)

    def observe(self, tick, link, extras):
        self.last = tick
        sampled = tick == 1 or tick % self.period == 0
        if sampled:
            self.store.emit(
                "simulation_status", {"status": "RUNNING", "mode": "LIVE SIMULATION"}, tick
            )
        if not self.enabled or self.failed:
            return
        try:
            if not self.pretrip:
                self.publish_pretrip()
                self.pretrip = True
            if sampled:
                self.frame(tick, link, extras)
                self.sampled_frames += 1
            if self.req.scenario == "S2-ROUTING-PILOT" and (
                tick % 15 == 0 or tick % self.period == 0
            ):
                self.routing(tick)
            row = extras.get("lane")
            if row and (sampled or row["actual_state"] != row["previous_state"]):
                self.lane(tick, row)
        except Exception:
            # Projection loss is observable and never changes control or simulated outcomes.
            self.failed = True
            LOG.warning("domain_projection_unavailable run=%s", self.req.run_id)
            self.store.emit(
                "simulation_status",
                {"status": "RUNNING", "mode": "UNAVAILABLE"},
                tick,
                quality="UNAVAILABLE",
                error="DOMAIN_PROJECTION_FAILED",
            )

    def frame(self, t, link, extras):
        vehicles = sorted(link.vehicle.getIDList())
        step = max(1, (len(vehicles) + 23) // 24)
        for vehicle in vehicles[::step][:24]:
            if not vehicle.startswith(("veh-", "syn-trip-")):
                continue
            x, y = link.vehicle.getPosition(vehicle)
            self.store.emit(
                "vehicle_snapshot",
                {
                    "entity_id": vehicle,
                    "vehicle_class": link.vehicle.getVehicleClass(vehicle),
                    "x_m": x,
                    "y_m": y,
                    "heading_deg": link.vehicle.getAngle(vehicle),
                    "speed_mps": link.vehicle.getSpeed(vehicle),
                    "edge_id": link.vehicle.getRoadID(vehicle),
                    "lane_id": link.vehicle.getLaneID(vehicle),
                },
                t,
                "SUMO",
            )
        keyframe = self.sampled_frames % 10 == 0
        for site in sorted(link.trafficlight.getIDList()):
            actual = link.trafficlight.getRedYellowGreenState(site)
            if not keyframe and self.signals.get(site) == actual:
                continue
            self.signals[site] = actual
            self.store.emit(
                "signal_state",
                {"signal_id": site, "actual_state": actual},
                t,
                "SUMO",
            )
        self.store.emit(
            "kpi_summary",
            {"steps": t, "completed": extras["completed"], "scheduled": extras.get("scheduled")},
            t,
            "SUMO",
        )

    def publish_pretrip(self):
        decisions = list(self.tail("schedule-decisions.jsonl"))
        if decisions:
            changes = sum(r["applied_departure_s"] != r["original_s"] for r in decisions)
            self.store.emit(
                "departure_recommendation", {"planned_changes": changes}, None, "RESEARCH_RULE"
            )
        p = self.raw / "routing-and-departure.json"
        if p.is_file():
            records = read(p)
            if "status" not in records:
                changes = sum(
                    r["recommended_departure_s"] != r["departure_s"] for r in records.values()
                )
                self.store.emit(
                    "departure_recommendation", {"planned_changes": changes}, None, "RESEARCH_RULE"
                )
        p = self.raw / "cms-trace.json"
        if p.is_file():
            data = read(p)
            if "status" not in data:
                for tier, n in Counter(r.get("tier") for r in data.values()).items():
                    self.store.emit(
                        "cms_research_result",
                        {
                            "level": None if tier is None else str(tier),
                            "count": n,
                            "research_only": True,
                        },
                        None,
                        "RESEARCH_RULE",
                    )

    def lane(self, t, row):
        observed = bool(row.get("actual")) and row.get("current_permissions_verified", True)
        self.store.emit(
            "lane_snapshot",
            {
                "lane_id": row["lane_id"],
                "state": row["actual_state"],
                "observed": observed,
                "occupants": len(row["actual"]["occupants"]) if observed else None,
                "warning_remaining_s": row.get("warning_remaining_s"),
            },
            t,
            "SUMO",
        )
        self.store.emit(
            "dpla_state",
            {
                "lane_id": row["lane_id"],
                "state": row["actual_state"],
                "verified": observed,
                "estimator_source": row.get("forecast_source"),
            },
            t,
            "RESEARCH_RULE",
        )
        if row["actual_state"] != row["previous_state"]:
            self.store.emit(
                "controller_decision",
                {
                    "controller": "DPLA",
                    "action": row["proposed_state"],
                    "reason": row.get("reason"),
                },
                t,
                "RESEARCH_RULE",
            )

    def routing(self, tick):
        for minute in self.tail("observation-minutes.jsonl"):
            origin = minute["time_s"]
            if origin > tick or origin % 60:
                continue
            for edge, speed in minute["speeds"].items():
                limit = self.net.getEdge(edge).getSpeed()
                state = current_state(speed, limit, self.plan["classification"])
                self.store.emit(
                    "traffic_classification",
                    {
                        "edge_id": edge,
                        "label": state.traffic_state_label,
                        "speed_ratio": speed / limit if speed is not None and limit > 0 else None,
                        "visual_severity": state.visual_severity_token,
                    },
                    origin,
                    "RESEARCH_RULE",
                )
        for frame in self.tail("routing-forecasts.jsonl"):
            t, h = frame["time_s"], frame["horizon_s"]
            if self.model is None or forecast_error(
                self.store.network_sha256, self.store.network_sha256, h, t, t, tick, t + h
            ):
                continue
            for edge, item in frame["edges"].items():
                self.store.emit(
                    "forecast_prediction",
                    {
                        "edge_id": edge,
                        "speed_mps": item["speed_mps"] if item["supported"] else None,
                        "feature_end_s": t,
                        "issued_at_s": t,
                        "target_s": t + h,
                        "horizon_s": h,
                        "supported": item["supported"],
                    },
                    t,
                    "RESEARCH_MODEL",
                    model=self.model,
                    quality=None if item["supported"] else "UNAVAILABLE",
                    error=item.get("reason"),
                )
        for row in self.tail("route-events.jsonl"):
            if row.get("kind") != "update_eta" or row["time_s"] > tick:
                continue
            t = row["time_s"]
            arrival = row.get("arrival_estimate_s")
            estimate, error = quality_eta(
                {
                    "eta_s": arrival - t if arrival is not None else None,
                    "edge_costs": row["cost_items"],
                },
                self.graph,
                departure_s=t,
                cutoff_s=self.plan["h15_routing"]["cutoff_s"],
            )
            self.store.emit(
                "routing_recommendation",
                {
                    "recommendation": row["reason"],
                    "current_edge": row["current_edge"],
                    "destination_edge": row["destination"],
                    "eta_s": estimate if row["applied"] else None,
                },
                t,
                "RESEARCH_RULE",
                error=error or (None if row["applied"] else "ETA_UNVERIFIED_CHOSEN_COST"),
            )

    def finish(self, status):
        if self.store is None:
            return
        if status["status"] == "COMPLETED":
            kpi = status["kpi"]
            self.store.emit(
                "kpi_summary",
                {
                    "steps": status["sim_time_s"],
                    "scheduled": first(kpi, "scheduled", "scheduled_vehicles", "trips"),
                    "completed": first(kpi, "completed", "completed_vehicles"),
                    "person_delay_person_s": first(
                        kpi,
                        "person_delay_all_lower_bound_person_s",
                        "person_delay_s",
                        "person_delay_lower_bound_s",
                    ),
                    "vehicle_delay_s": first(
                        kpi, "vehicle_delay_all_lower_bound_s", "vehicle_delay_s"
                    ),
                },
                status["sim_time_s"],
                "SUMO",
            )
        if status["status"] == "FAILED":
            self.store.emit(
                "safety_event",
                {
                    "code": status["error_code"],
                    "failed_closed": True,
                    "verified_s": status["sim_time_s"],
                },
                status["sim_time_s"],
                quality="UNAVAILABLE",
            )
        self.store.emit(
            "simulation_status",
            {"status": status["status"], "mode": "LIVE SIMULATION"},
            status["sim_time_s"],
            error=status["error_code"],
        )
        status["domain_stream"] = {
            "schema_version": 1,
            "enabled": self.enabled,
            "sampling_s": self.period,
            "max_vehicles_per_frame": 24,
            "sampled_frames": self.sampled_frames,
            "signal_keyframe_interval_samples": 10,
            "sequence": self.store.sequence,
            "failed": self.failed,
        }
