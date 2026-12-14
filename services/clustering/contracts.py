"""Small fail-closed contract checks for public-safe research views."""

CITIZEN_KEYS = frozenset(
    {
        "schema_version",
        "scope",
        "recommendation_mode",
        "status",
        "departure_can_be_kept",
        "reason_codes",
        "contains_person_labels",
    }
)
INFRA_KEYS = frozenset(
    {
        "scope",
        "entity_id",
        "tls_id",
        "road_name",
        "layer",
        "reverse_entity_id",
        "capacity_veh_h",
        "cluster_id",
        "covered_bins_mean",
        "model_id",
        "model_status",
        "dataset_id",
        "network_version",
        "data_quality",
        "purpose",
    }
)


def validate_citizen(item):
    if (
        set(item) != CITIZEN_KEYS
        or item["schema_version"] != 1
        or item["contains_person_labels"] is not False
        or item["departure_can_be_kept"] is not True
        or item["recommendation_mode"] != "planner_preferences_only"
        or item["status"] != "INSUFFICIENT_INFORMATION"
        or item["reason_codes"] != ["EVALUATION_ONLY"]
    ):
        raise ValueError("citizen_contract_disallows_cluster_or_person_data")


def validate_infrastructure(item):
    if (
        item.get("schema_version") != 1
        or item.get("type") != "FeatureCollection"
        or item.get("purpose") != "descriptive_research_only"
    ):
        raise ValueError("invalid_dashboard_contract")
    for feature in item.get("features", ()):
        properties = feature["properties"]
        if (
            set(properties) - INFRA_KEYS
            or properties["scope"] not in ("junction", "corridor_direction")
            or properties["purpose"] != "research_only"
            or properties["data_quality"] != "SIMULATED_PROVISIONAL"
        ):
            raise ValueError("dashboard_contract_disallows_noninfra_data")
        label = properties["cluster_id"]
        state = properties["model_status"]
        if (state == "EXPLORATORY") != (type(label) is int):
            raise ValueError("inconsistent_dashboard_coverage")
