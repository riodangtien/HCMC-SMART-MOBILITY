"""ETA metrics conditional on matched arrivals, with explicit cohort coverage."""

import math
from statistics import mean, median


def percent(values, fraction):
    if not values:
        return None
    ordered = sorted(values)
    location = (len(ordered) - 1) * fraction
    low = int(location)
    remainder = location - low
    return ordered[low] + remainder * (ordered[min(low + 1, len(ordered) - 1)] - ordered[low])


def evaluate(rows):
    errors = [r["eta_error_s"] for r in rows if r["eta_error_s"] is not None]
    absolute = [abs(x) for x in errors]
    n = len(rows)
    return {
        "scheduled": n,
        "completed": sum(r["completed"] for r in rows),
        "issued": sum(r["eta_issued"] for r in rows),
        "matched": len(errors),
        "coverage": len(errors) / n if n else None,
        "completion_rate": sum(r["completed"] for r in rows) / n if n else None,
        "mae_s": mean(absolute) if errors else None,
        "rmse_s": math.sqrt(mean(x * x for x in errors)) if errors else None,
        "median_ae_s": median(absolute) if errors else None,
        "p95_ae_s": percent(absolute, 0.95),
        "bias_s": mean(errors) if errors else None,
        "calibration": None,
    }
