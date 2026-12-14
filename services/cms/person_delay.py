"""Separate vehicle-seconds, person-seconds, and censored lower bounds."""

import math
from dataclasses import dataclass
from statistics import mean


def is_number(value):
    return type(value) in (int, float) and math.isfinite(value) and value >= 0


@dataclass(frozen=True, slots=True)
class Delay:
    vehicle_class: str
    scheduled_s: float
    departed_s: float | None
    arrival_s: float | None
    cutoff_s: float
    freeflow_s: float
    occupancy: int | None
    occupancy_source: str
    experimental_weight: float | None = None

    def __post_init__(self):
        if not all(
            is_number(value) for value in (self.scheduled_s, self.cutoff_s, self.freeflow_s)
        ):
            raise ValueError("invalid_delay_clock")
        if self.freeflow_s == 0 or self.cutoff_s < self.scheduled_s:
            raise ValueError("invalid_delay_window")
        if self.departed_s is not None and (
            not is_number(self.departed_s)
            or not self.scheduled_s <= self.departed_s <= self.cutoff_s
        ):
            raise ValueError("invalid_departure")
        if self.arrival_s is not None and (
            self.departed_s is None
            or not is_number(self.arrival_s)
            or not self.departed_s <= self.arrival_s <= self.cutoff_s
        ):
            raise ValueError("invalid_arrival")
        if self.occupancy is not None and (type(self.occupancy) is not int or self.occupancy < 0):
            raise ValueError("invalid_occupancy")
        if self.occupancy_source not in ("SYNTHETIC_ASSUMPTION", "MISSING"):
            raise ValueError("unsupported_occupancy_source")
        if (self.occupancy is None) != (self.occupancy_source == "MISSING"):
            raise ValueError("occupancy_lineage_mismatch")
        if self.experimental_weight is not None and not is_number(self.experimental_weight):
            raise ValueError("invalid_weight")

    @property
    def completed(self):
        return self.arrival_s is not None

    @property
    def lower_bound_s(self):
        end = self.arrival_s if self.completed else self.cutoff_s
        return max(0.0, end - self.scheduled_s - self.freeflow_s)


def quantile(values, probability):
    if not values:
        return None
    ordered = sorted(values)
    position = (len(ordered) - 1) * probability
    low = math.floor(position)
    return ordered[low] + (ordered[math.ceil(position)] - ordered[low]) * (position - low)


def summarize(rows):
    complete = [r for r in rows if r.completed]
    durations = [r.lower_bound_s for r in complete]
    covered = [r for r in rows if r.occupancy is not None]
    covered_complete = [r for r in covered if r.completed]
    complete_people = sum(r.occupancy for r in covered_complete)
    people_delay = sum(r.lower_bound_s * r.occupancy for r in covered_complete)
    complete_occupancy = len(complete) == len(covered_complete)
    all_occupancy = len(rows) == len(covered)
    weights_known = all(r.experimental_weight is not None for r in rows)
    return {
        "scheduled": len(rows),
        "completed": len(complete),
        "censored": len(rows) - len(complete),
        "censored_departed": sum(r.departed_s is not None and not r.completed for r in rows),
        "undeparted": sum(r.departed_s is None for r in rows),
        "completion_rate": len(complete) / len(rows) if rows else None,
        "occupancy_covered": len(covered),
        "observed_complete_person_count": complete_people,
        "vehicle_delay_completed_s": sum(durations),
        "mean_delay_completed_s": mean(durations) if durations else None,
        "p95_delay_completed_s": quantile(durations, 0.95),
        "vehicle_delay_all_lower_bound_s": sum(r.lower_bound_s for r in rows),
        "person_delay_completed_person_s": people_delay if complete_occupancy else None,
        "person_delay_covered_completed_person_s": people_delay,
        "mean_delay_per_covered_person_completed_s": (
            people_delay / complete_people if complete_people else None
        ),
        "person_delay_all_lower_bound_person_s": (
            sum(r.lower_bound_s * r.occupancy for r in covered) if all_occupancy else None
        ),
        "weighted_person_delay_sensitivity_all_lower_bound_person_s": (
            sum(r.lower_bound_s * r.occupancy * r.experimental_weight for r in covered)
            if all_occupancy and weights_known and rows
            else None
        ),
    }


def paired_outcomes(baseline, comparison, cost_baseline, cost_comparison):
    if (
        set(baseline) != set(comparison)
        or set(baseline) != set(cost_baseline)
        or set(comparison) != set(cost_comparison)
    ):
        raise ValueError("paired_cohort_mismatch")
    completed = [i for i in baseline if baseline[i].completed and comparison[i].completed]
    differences = [comparison[i].lower_bound_s - baseline[i].lower_bound_s for i in completed]
    cost_differences = [
        cost_comparison[i] - cost_baseline[i]
        for i in completed
        if cost_comparison[i] is not None and cost_baseline[i] is not None
    ]
    return {
        "n_scheduled": len(baseline),
        "paired_completed": len(completed),
        "excluded_from_exact_delta": len(baseline) - len(completed),
        "delta_mean_s": mean(differences) if differences else None,
        "delta_p05_s": quantile(differences, 0.05),
        "delta_p50_s": quantile(differences, 0.5),
        "delta_p95_s": quantile(differences, 0.95),
        "worst_observed_harm_s": max(0, max(differences)) if differences else None,
        "improved": sum(x < -1e-6 for x in differences),
        "worsened": sum(x > 1e-6 for x in differences),
        "cost_pairs": len(cost_differences),
        "cost_increase_rate": (
            sum(x > 1e-6 for x in cost_differences) / len(cost_differences)
            if cost_differences
            else None
        ),
        "non_inferiority": "BLOCKED_PENDING_ACADEMIC_APPROVAL",
    }
