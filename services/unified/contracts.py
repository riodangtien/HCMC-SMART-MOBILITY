"""Versioned transport contracts for simulated evidence and explicit unavailable data."""

import json
import math
import re
from datetime import UTC, datetime

KINDS = {
    "run_manifest": {"seed": "integer", "scenario_config_sha256": "string"},
    "network_metadata": {"network_version": "string", "coordinate_system": "string"},
    "simulation_status": {"status": "string", "detail": "string", "mode": "string"},
    "vehicle_snapshot": {
        "entity_id": "string",
        "x_m": "number",
        "y_m": "number",
        "heading_deg": "number",
        "speed_mps": "number",
        "edge_id": "string",
        "lane_id": "string",
        "vehicle_class": "string",
    },
    "lane_snapshot": {
        "lane_id": "string",
        "state": "string",
        "observed": "boolean",
        "occupants": "integer",
        "warning_remaining_s": "integer",
    },
    "signal_state": {"signal_id": "string", "actual_state": "string"},
    "forecast_prediction": {
        "edge_id": "string",
        "speed_mps": "number",
        "horizon_s": "integer",
        "feature_end_s": "integer",
        "issued_at_s": "integer",
        "target_s": "integer",
        "supported": "boolean",
    },
    "traffic_classification": {
        "edge_id": "string",
        "label": "string",
        "speed_ratio": "number",
        "visual_severity": "string",
    },
    "cluster_summary": {
        "model_id": "string",
        "cluster_id": "string",
        "support": "integer",
        "scope": "string",
    },
    "routing_recommendation": {
        "recommendation": "string",
        "current_edge": "string",
        "destination_edge": "string",
        "eta_s": "number",
        "candidate_count": "integer",
    },
    "departure_recommendation": {
        "original_depart_s": "number",
        "recommended_depart_s": "number",
        "recommended_offset_s": "number",
        "planned_changes": "integer",
    },
    "cms_research_result": {"level": "string", "research_only": "boolean", "count": "integer"},
    "dpla_state": {
        "lane_id": "string",
        "state": "string",
        "verified": "boolean",
        "estimator_source": "string",
    },
    "controller_decision": {"controller": "string", "action": "string", "reason": "string"},
    "safety_event": {"code": "string", "failed_closed": "boolean", "verified_s": "integer"},
    "fairness_metric": {
        "group": "string",
        "contrast": "string",
        "value_person_s": "number",
        "paired_seed": "integer",
        "estimand": "string",
    },
    "kpi_summary": {
        "scheduled": "integer",
        "completed": "integer",
        "steps": "integer",
        "person_delay_person_s": "number",
        "vehicle_delay_s": "number",
        "vehicle_delay_basis": "string",
    },
    "replay_event": {"parent_run_id": "string", "recorded_schema": "integer", "mode": "string"},
}

MODULE_STATUS = (
    "ENABLED",
    "DISABLED",
    "AVAILABLE",
    "DEGRADED",
    "FALLBACK",
    "BLOCKED",
    "NOT APPLICABLE",
)
QUALITY = ("SIMULATED", "PROVISIONAL", "SYNTHETIC", "DEGRADED", "UNAVAILABLE")
NULL_SEMANTICS = "null means missing, unsupported, suppressed or not applicable; see error_code"
TYPE = {"number": (int, float), "integer": (int,), "string": (str,), "boolean": (bool,)}
UNITS = {
    "_person_s": "person-second",
    "_mps": "metre/second",
    "_deg": "degree",
    "_s": "second",
    "_m": "metre",
    "_ratio": "dimensionless",
}


def forecast_error(network, request_network, horizon, feature_end, issued, as_of, target, ttl=120):
    if network != request_network:
        return "INCOMPATIBLE_NETWORK"
    if any(type(x) is not int or x < 0 for x in (feature_end, issued, as_of, target)):
        return "INVALID_SIMULATION_TIME"
    if horizon not in (300, 900):
        return "UNSUPPORTED_HORIZON"
    if feature_end % 60 or not feature_end <= issued <= as_of or target != feature_end + horizon:
        return "NON_CAUSAL_OR_WRONG_TARGET"
    if as_of - feature_end > ttl or as_of >= target:
        return "STALE_FORECAST"
    return None


def payload_ok(kind, payload):
    if kind not in KINDS or not isinstance(payload, dict) or payload.keys() - KINDS[kind].keys():
        raise ValueError("UNKNOWN_OR_PRIVATE_PAYLOAD_FIELD")
    for name, value in payload.items():
        if value is None:
            continue
        if type(value) not in TYPE[KINDS[kind][name]]:
            raise ValueError(f"INVALID_PAYLOAD_TYPE:{name}")
        if type(value) is float and not math.isfinite(value):
            raise ValueError(f"NONFINITE_PAYLOAD_VALUE:{name}")
        if isinstance(value, str) and (len(value) > 240 or re.search(r"[\r\n]", value)):
            raise ValueError(f"INVALID_PAYLOAD_TEXT:{name}")


def schema():
    nullable_string = {"type": ["string", "null"]}
    nullable_second = {"type": ["integer", "null"], "minimum": 0}
    base = {
        "schema_version": {"const": 1},
        "sequence": {"type": "integer", "minimum": 1},
        "kind": {"enum": list(KINDS)},
        "run_id": {"type": "string", "pattern": "^[a-z][a-z0-9-]{0,63}$"},
        "scenario_id": {"type": "string"},
        "sim_time_s": nullable_second,
        "wall_time_utc": {"type": "string", "format": "date-time"},
        "network_sha256": {"type": ["string", "null"], "pattern": "^[0-9a-f]{64}$"},
        "data_source": {
            "enum": ["SUMO", "RESEARCH_RULE", "RESEARCH_MODEL", "CONTROL_PLANE", "RECORDED"]
        },
        "data_quality": {"enum": list(QUALITY)},
        "model_version": nullable_string,
        "policy_version": nullable_string,
        "error_code": nullable_string,
        "null_semantics": {"const": NULL_SEMANTICS},
        "units": {"type": "object", "additionalProperties": {"enum": list(UNITS.values())}},
        "payload": {"type": "object"},
    }
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "title": "Phase 03G event v1",
        "type": "object",
        "properties": base,
        "required": list(base),
        "additionalProperties": False,
        "allOf": [
            {
                "if": {"properties": {"kind": {"const": kind}}},
                "then": {
                    "properties": {
                        "payload": {
                            "type": "object",
                            "additionalProperties": False,
                            "properties": {k: {"type": [v, "null"]} for k, v in fields.items()},
                        }
                    }
                },
            }
            for kind, fields in KINDS.items()
        ],
    }


class EventStore:
    def __init__(self, path, run_id, scenario_id, network_sha256, quality, policy=None):
        self.path = path
        self.run_id = run_id
        self.scenario_id = scenario_id
        self.network_sha256 = network_sha256
        self.quality = quality
        self.policy = policy
        self.sequence = 0

    def emit(
        self, kind, payload, t=None, source="CONTROL_PLANE", quality=None, model=None, error=None
    ):
        payload_ok(kind, payload)
        if t is not None and (type(t) is not int or t < 0):
            raise ValueError("INVALID_SIMULATION_TIME")
        self.sequence += 1
        event = {
            "schema_version": 1,
            "sequence": self.sequence,
            "kind": kind,
            "run_id": self.run_id,
            "scenario_id": self.scenario_id,
            "sim_time_s": t,
            "network_sha256": self.network_sha256,
            "wall_time_utc": datetime.now(UTC).isoformat(),
            "data_source": source,
            "data_quality": quality or self.quality,
            "model_version": model,
            "policy_version": self.policy,
            "null_semantics": NULL_SEMANTICS,
            "error_code": error,
            "units": {
                name: unit
                for name in ("sim_time_s", *payload)
                for suffix, unit in UNITS.items()
                if name.endswith(suffix) and not (suffix == "_s" and name.endswith("_person_s"))
            },
            "payload": payload,
        }
        with self.path.open("a", encoding="utf-8", newline="\n") as f:
            f.write(
                json.dumps(event, ensure_ascii=False, allow_nan=False, separators=(",", ":")) + "\n"
            )
        return event
