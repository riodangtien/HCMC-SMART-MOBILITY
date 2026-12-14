"""Scenario combinations admitted for simulation only."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Scenario:
    network: str
    signal: str
    routing: str = "DISABLED"
    departure: str = "DISABLED"
    cms: str = "DISABLED"
    dpla: str = "DISABLED"


V2 = "van-thanh-v2"
FIXTURE = "dpla-lab-v1"
CATALOG = {
    "S0": Scenario(V2, "native-fixed"),
    "S1-SINGLE": Scenario(V2, "single-site-pressure"),
    "S2-ROUTING-PILOT": Scenario(V2, "native-fixed", "closed-minute-router"),
    "S2-DEPARTURE-PILOT": Scenario(V2, "native-fixed", "frozen-reference", "D3"),
    "S0-FIXTURE": Scenario(FIXTURE, "fixture-fixed"),
    "S1-FIXTURE": Scenario(FIXTURE, "fixture-pressure"),
    "S2-FIXTURE": Scenario(FIXTURE, "fixture-pressure", "fixture-optimizer", "fixture-optimizer"),
    "S3-DPLA-OFF": Scenario(
        FIXTURE, "fixture-pressure", "fixture-optimizer", "fixture-optimizer", "research-cms"
    ),
    "S3-FIXTURE": Scenario(
        FIXTURE,
        "fixture-pressure",
        "fixture-optimizer",
        "fixture-optimizer",
        "research-cms",
        "reference-dpla",
    ),
}
BLOCKED = ("V2-S2-CORRIDOR", "V2-S3", "V2-DPLA", "D4", "LIVE_IDENTITY")
MODULES = (
    "signal",
    "forecast",
    "classification",
    "clustering",
    "routing",
    "departure",
    "cms",
    "dpla",
    "safety",
    "fairness",
)


def states(spec, forecast):
    descriptions = {
        "signal": spec.signal,
        "forecast": forecast,
        "classification": "causal-speed-rule"
        if spec.routing == "closed-minute-router"
        else "DISABLED",
        "clustering": "offline model inventory only",
        "routing": spec.routing,
        "departure": spec.departure,
        "cms": spec.cms,
        "dpla": spec.dpla,
        "safety": "existing simulator safety gate",
        "fairness": "offline descriptive analysis",
    }
    result = {}
    for key, implementation in descriptions.items():
        status = "DISABLED" if implementation in ("DISABLED", "off") else "ENABLED"
        if key in ("clustering", "fairness"):
            status = "AVAILABLE"
        if spec.network == V2 and key in ("cms", "dpla"):
            status = "BLOCKED"
        if spec.routing == "closed-minute-router" and key == "forecast" and forecast == "off":
            status = "FALLBACK"
            implementation = "causal-current-cost; no forecast"
        result[key] = {"status": status, "implementation": implementation}
    return result
