"""Bounded public DTOs. Requests carry simulation references, never real identity."""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

Edge = Annotated[str, Field(min_length=1, max_length=96, pattern=r"^[A-Za-z0-9_#:.+-]+$")]
Clock = Annotated[int, Field(ge=0, le=86400)]
Network = Literal["van-thanh-v2", "dpla-lab-v1"]
Mode = Literal["car", "motorcycle", "bus", "ambulance"]
Scope = Literal["schedule", "priority", "accessibility"]
Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, allow_inf_nan=False)


class RunInput(Input):
    scenario_id: Annotated[str, Field(max_length=34, pattern=r"^[A-Z0-9-]+$")]
    network_id: Network
    seed: Annotated[int, Field(ge=0, lt=2**31)]
    load: Literal["low", "pilot", "peak", "surge"]
    forecast: Literal["off", "h5", "h15"] = "off"
    streaming: bool = True
    model_version: Digest | None = None
    policy_version: Annotated[str, Field(max_length=48, pattern=r"^[A-Za-z0-9_-]+$")] | None = None


class RunStatus(BaseModel):
    run_id: str
    scenario_id: str
    network_id: Network
    state: Literal["QUEUED", "VALIDATING", "RUNNING", "COMPLETED", "CANCELLED", "FAILED", "BLOCKED"]
    reason: str | None
    updated_utc_s: float
    data_age_s: float
    created_utc_s: float
    cancel_requested: bool
    last_sequence: int
    sim_time_s: int | None
    mode: str = "LIVE SIMULATION"


class ForecastInput(Input):
    network_id: Network
    network_sha256: Digest
    registry_id: Digest
    edge_id: Edge
    feature_end_s: Clock
    issued_at_s: Clock
    as_of_s: Clock
    target_s: Clock
    horizon_s: Annotated[int, Field(ge=300, le=3600)]
    features: Annotated[dict[str, float | None], Field(max_length=80)]
    data_source: Literal["SYNTHETIC_RESEARCH_REQUEST"] = "SYNTHETIC_RESEARCH_REQUEST"


class RouteInput(Input):
    network_id: Network
    network_sha256: Digest
    origin_edge: Edge
    destination_edge: Edge
    vehicle_type: Mode
    departure_s: Clock
    preference: Literal["fastest", "greenest", "reliable"] = "fastest"
    policy: Literal["R1", "R2", "R3"] = "R1"
    context_run_id: Annotated[str, Field(max_length=48, pattern=r"^[a-z0-9-]+$")] | None = None


class DepartureInput(Input):
    network_id: Network
    network_sha256: Digest
    original_route: Annotated[list[Edge], Field(min_length=1, max_length=200)]
    vehicle_type: Mode
    original_departure_s: Clock
    earliest_s: Clock
    latest_s: Clock
    as_of_s: Clock
    preferred_arrival_s: Clock | None = None
    mode: Literal["D0", "D1", "D2", "D3", "D4"] = "D3"
    opted_in: bool = False


class SessionInput(Input):
    ttl_s: Annotated[int, Field(ge=1, le=3600)] = 900


class ConsentInput(Input):
    scopes: Annotated[list[Scope], Field(min_length=1, max_length=3)]
    ttl_s: Annotated[int, Field(ge=1, le=3600)] = 300


class IncidentInput(Input):
    category: Literal[
        "congestion", "minor_crash", "flooding", "signal_fault", "obstruction", "other"
    ]
    network_id: Network | None = None
    edge_id: Edge | None = None
    note: Annotated[str, Field(max_length=280)] = ""


class IncidentStatusInput(Input):
    status: Literal["ACKNOWLEDGED", "DISMISSED"]


class AccountInput(Input):
    username: Annotated[str, Field(min_length=3, max_length=32)]
    password: Annotated[str, Field(min_length=8, max_length=128)]


class TripInput(Input):
    o: Edge
    d: Edge
    v: Literal["motorcycle", "car", "bus"]
    depart: Clock


class TripSimInput(Input):
    o: Edge
    d: Edge
    v: Literal["motorcycle", "car", "bus"] = "motorcycle"
    # auto: the portal's live jams when they touch the network, else a recorded SUMO minute
    source: Literal["auto", "portal", "sumo"] = "auto"


class CityTripInput(Input):
    o: Annotated[str, Field(min_length=3, max_length=40, pattern=r"^-?\d+:\d+$")]
    d: Annotated[str, Field(min_length=3, max_length=40, pattern=r"^-?\d+:\d+$")]
    v: Literal["motorcycle", "car", "bus"] = "motorcycle"
