"""Pure CMS decisions with machine-readable reasons and ordinary-travel fallback."""

from decimal import Decimal

from services.cms.domain import CLAIM_KINDS, resolve, seconds, verify_scope
from services.cms.policy import (
    COMPONENTS,
    ONE,
    VARIANTS,
    ZERO,
    check_occupancy,
    comparison,
    contextual,
    display,
    normalized_mode,
    threshold,
)

URGENCY = {"routine": ZERO, "scheduled_care": Decimal("0.5"), "emergency_transport": ONE}
LABELS = {
    "U": "Tính khẩn thiết",
    "O": "Số người trên phương tiện",
    "M": "Phương thức",
    "A": "Nhu cầu tiếp cận",
    "F": "Phản hồi gợi ý",
}
REASONS = {
    "CONSENT_REQUIRED": "Có thể tiếp tục hành trình thông thường khi chưa đồng ý.",
    "REVOKED": "Đã thu hồi đồng thuận. Dữ liệu tính điểm không còn được dùng.",
    "EXPIRED": "Hành trình hoặc phiên tính điểm đã hết hạn.",
    "TRIP_INACTIVE": "Điểm chỉ khả dụng khi hành trình đang hoạt động.",
    "POLICY_MISMATCH": "Phiên bản chính sách nghiên cứu không khớp.",
    "CLAIM_CONFLICT": "Các thuộc tính tổng hợp đang mâu thuẫn.",
    "INVALID_OCCUPANCY": "Số người nằm ngoài giới hạn của phương tiện mô phỏng.",
    "MODE_UNRESOLVED": "Bảng tham chiếu chưa quy định trường hợp phương thức này.",
    "UNKNOWN_MODE": "Chưa xác định phương thức.",
    "NO_OFFER": "Hành trình chưa nhận được gợi ý đổi giờ hoặc tuyến.",
    "FIXED_SCHEDULE": "Hành trình không thể đổi giờ. Thành phần phản hồi chưa xác định.",
    "THRESHOLD_CONTEXT_DIFFER": "Cấp theo điểm và cấp theo ma trận ngữ cảnh khác nhau.",
    "UNKNOWN_CONTEXT": "Chưa xác định được bối cảnh giao thông.",
    "CONTEXT_UNRESOLVED": "Ma trận có ô chưa rõ hoặc nhiều hàng áp dụng với mức khác nhau.",
    "CONTEXT_UNMAPPED": "Ma trận chưa có hàng áp dụng cho hành trình này.",
    "P0_SYNTHETIC_DUTY": "Xe khẩn cấp đang làm nhiệm vụ theo claim mô phỏng.",
    "GUEST_TRANSIT_REFERENCE": "Vai trò vận tải công cộng từ nguồn vận hành mô phỏng.",
}
CLAIM_REASONS = {
    "MISSING": "thiếu thuộc tính",
    "UNVERIFIED": "thuộc tính chưa xác minh",
    "EXPIRED": "thuộc tính đã hết hạn",
    "REVOKED": "thuộc tính đã thu hồi",
    "CONFLICTING": "thuộc tính mâu thuẫn",
}
MODE_LABELS = {
    "bus": "xe buýt",
    "brt": "BRT",
    "school_bus": "xe đưa đón học sinh",
    "metro": "metro",
    "bicycle": "xe đạp",
}


def blank(trip, status, reason):
    return {
        "schema_version": 1,
        "purpose": "RESEARCH_SIMULATION",
        "data_class": "SYNTHETIC",
        "trip_scope": trip.trip_id,
        "scenario_id": trip.scenario_id,
        "status": status,
        "policy_version": trip.policy_version,
        "policy_status": "UNRESOLVED",
        "components": {},
        "raw_score": None,
        "display_score": None,
        "score_interval": None,
        "reference_threshold": None,
        "context_level": None,
        "context_rows": {},
        "variant_levels": dict.fromkeys(VARIANTS),
        "emergency_reference": False,
        "missing_components": [],
        "claim_states": {},
        "conflicts": [],
        "explanation_codes": [reason],
        "explanations_vi": [REASONS[reason]],
        "normal_travel_available": True,
        "consent_state": trip.consent,
        "expires_s": trip.expires_s,
        "review_required": True,
    }


def evaluate(trip, claims, registry, at_s, policy_version=None):
    seconds(at_s)
    policy = registry.policies.get(trip.policy_version)
    if policy is None or (policy_version is not None and policy_version != trip.policy_version):
        return blank(trip, "POLICY_UNRESOLVED", "POLICY_MISMATCH")
    if trip.consent == "REVOKED" or trip.status == "REVOKED":
        return blank(trip, "REVOKED", "REVOKED")
    if at_s >= trip.expires_s or trip.status == "EXPIRED":
        return blank(trip, "EXPIRED", "EXPIRED")
    if trip.status != "ACTIVE" or at_s < trip.created_s:
        return blank(trip, "SCORE_UNAVAILABLE", "TRIP_INACTIVE")
    claims = tuple(claims)
    verify_scope(trip, claims)
    if trip.consent != "OPTED_IN":
        return guest_decision(trip, claims, registry, at_s, policy.status)

    answers = {kind: resolve(claims, kind, at_s) for kind in CLAIM_KINDS}
    values = {k: value for k, (value, _) in answers.items()}
    states = {k: state for k, (_, state) in answers.items()}
    if values["mode"] is not None and trip.travel_mode not in ("unknown", values["mode"]):
        values["mode"], states["mode"] = None, "CONFLICTING"
    if trip.vehicle_class != "unknown" and trip.travel_mode not in (trip.vehicle_class, "unknown"):
        values["mode"], states["mode"] = None, "CONFLICTING"
    occupants, occ_error = check_occupancy(
        trip,
        values["occupancy"],
        registry.capacity.get(trip.vehicle_class),
    )
    if occ_error:
        states["occupancy"] = occ_error
    if values["response"] is not None and values["response"] != trip.response:
        values["response"], states["response"] = None, "CONFLICTING"
    mode, mode_reason = normalized_mode(values["mode"], occupants)
    eligibility = trip.vehicle_class in ("ambulance", "fire_truck")
    duty = values["emergency_duty"] is True and eligibility
    if values["emergency_duty"] is True and not eligibility:
        states["emergency_duty"] = "CONFLICTING"
    context, rows, context_code = contextual(
        trip, registry, values["mode"], occupants, values["accessibility"], values["urgency"], duty
    )
    component_values = {
        "U": URGENCY.get(values["urgency"]),
        "O": min(Decimal(occupants) / 4, ONE) if occupants is not None else None,
        "M": mode,
        "A": Decimal(int(values["accessibility"])) if values["accessibility"] is not None else None,
        "F": {"accepted": ONE, "declined": ZERO}.get(values["response"]),
    }
    component_states = {
        "U": states["urgency"],
        "O": states["occupancy"],
        "M": mode_reason if states["mode"] == "VERIFIED_SYNTHETIC" else states["mode"],
        "A": states["accessibility"],
        "F": (values["response"].upper() if values["response"] is not None else states["response"]),
    }
    missing = [key for key, val in component_values.items() if val is None and policy.weights[key]]
    conflicts = [key for key, status in states.items() if status == "CONFLICTING"]
    codes = [context_code]
    if conflicts:
        codes.append("CLAIM_CONFLICT")
    if occ_error == "INVALID_OCCUPANCY":
        codes.append(occ_error)
    codes.extend(component_states[key] for key in missing)
    contributions = {
        key: val * policy.weights[key] * 100 if val is not None else None
        for key, val in component_values.items()
    }
    known = sum((value for value in contributions.values() if value is not None), ZERO)
    active_missing_weight = sum((policy.weights[key] for key in missing), ZERO)
    raw = min(Decimal(100), known) if not missing and not conflicts else None
    level = threshold(raw, registry.thresholds) if raw is not None else None
    if level and context and level != context and not duty:
        codes.append("THRESHOLD_CONTEXT_DIFFER")
    variants = comparison(level, context, context_code, duty)
    if conflicts or occ_error:
        variants = dict.fromkeys(VARIANTS, "P0" if duty else None)
    known_active = any(component_values[k] is not None and policy.weights[k] for k in COMPONENTS)
    status = (
        "CLAIM_CONFLICT"
        if conflicts
        else "SCORE_AVAILABLE"
        if raw is not None
        else "SCORE_PARTIAL"
        if known_active
        else "SCORE_UNAVAILABLE"
    )
    codes = list(dict.fromkeys(codes))
    return {
        "schema_version": 1,
        "purpose": "RESEARCH_SIMULATION",
        "data_class": "SYNTHETIC",
        "trip_scope": trip.trip_id,
        "scenario_id": trip.scenario_id,
        "status": status,
        "policy_version": policy.version,
        "policy_status": policy.status,
        "components": {
            k: {
                "value": numeric_text(component_values[k]),
                "weight": str(policy.weights[k]),
                "contribution": numeric_text(contributions[k]),
                "reason": component_states[k],
            }
            for k in COMPONENTS
        },
        "raw_score": numeric_text(raw),
        "display_score": display(raw) if raw is not None else None,
        "score_interval": (
            [
                numeric_text(known),
                numeric_text(min(Decimal(100), known + active_missing_weight * 100)),
            ]
            if status == "SCORE_PARTIAL"
            else None
        ),
        "reference_threshold": level,
        "context_level": context,
        "context_rows": rows,
        "variant_levels": variants,
        "emergency_reference": duty,
        "missing_components": missing,
        "claim_states": states,
        "conflicts": conflicts,
        "explanation_codes": codes,
        "explanations_vi": explain(codes, contributions, component_states, values["mode"]),
        "normal_travel_available": True,
        "consent_state": trip.consent,
        "review_required": True,
        "expires_s": decision_expiry(trip, claims, at_s),
    }


def numeric_text(value):
    return format(value, "f") if value is not None else None


def decision_expiry(trip, claims, at_s):
    active = (
        c.expires_s
        for c in claims
        if c.issued_s <= at_s < c.expires_s
        and not c.revoked
        and c.verification == "VERIFIED_SYNTHETIC"
    )
    return min(trip.expires_s, min(active, default=trip.expires_s))


def explain(codes, contributions, states, mode):
    lines = []
    for key in COMPONENTS:
        points = contributions[key]
        if points is not None:
            title = LABELS[key]
            mode_detail = (
                f" do phương tiện tổng hợp thuộc nhóm {MODE_LABELS[mode]}"
                if (key == "M" and mode in MODE_LABELS)
                else ""
            )
            lines.append(f"{title} đóng góp {display(points)} điểm{mode_detail}.")
        elif states[key] in CLAIM_REASONS:
            lines.append(f"{LABELS[key]} chưa tính được vì {CLAIM_REASONS[states[key]]}.")
    lines.extend(REASONS[code] for code in codes if code in REASONS)
    return lines


def guest_decision(trip, claims, registry, at_s, policy_status):
    result = blank(trip, "SCORE_UNAVAILABLE", "CONSENT_REQUIRED")
    result["policy_status"] = policy_status
    operator = tuple(c for c in claims if c.issuer == "mock-operator" and c.kind == "mode")
    mode, state = resolve(operator, "mode", at_s)
    if (
        mode in ("bus", "brt", "school_bus")
        and mode == trip.travel_mode == trip.vehicle_class
        and state == "VERIFIED_SYNTHETIC"
    ):
        level, rows, code = contextual(trip, registry, mode, None, None, None, False)
        result["context_level"] = level
        result["context_rows"] = rows
        result["variant_levels"] = comparison(None, level, code, False)
        result["expires_s"] = decision_expiry(trip, operator, at_s)
        result["explanation_codes"].append("GUEST_TRANSIT_REFERENCE")
        result["explanations_vi"].append(REASONS["GUEST_TRANSIT_REFERENCE"])
    return result
