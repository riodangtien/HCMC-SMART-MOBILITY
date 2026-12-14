"""Independent-run residual checks for pre-trip ETA interval feasibility."""

from math import ceil
from statistics import median


def calibrate(run_residuals, target=0.9):
    """Use maximum absolute error per run; trip-level draws do not become independent."""
    if not 0 < target < 1:
        raise ValueError("invalid_calibration_target")
    scores = {k: max(map(abs, v)) for k, v in run_residuals.items() if v}
    n = len(scores)
    rank = ceil((n + 1) * target)
    radius = sorted(scores.values())[rank - 1] if rank <= n else None
    return {
        "status": "AVAILABLE_IF_EXCHANGEABLE"
        if radius is not None
        else "BLOCKED_INSUFFICIENT_VALIDATION_RUNS",
        "method": "split conformal on one maximum absolute residual per independent run",
        "target": target,
        "n_independent_runs": n,
        "rank": rank,
        "radius_s": radius,
        "width_s": 2 * radius if radius is not None else None,
        "run_max_abs_error_s": scores,
        "median_run_max_s": median(scores.values()) if scores else None,
    }


def check_heldout(interval, run_residuals):
    radius = interval["radius_s"]
    valid = [errors for errors in run_residuals.values() if errors]
    enough = radius is not None and valid
    return {
        "runs": len(valid),
        "trip_labels": sum(map(len, valid)),
        "simultaneous_observed_run_coverage": sum(max(map(abs, x)) <= radius for x in valid)
        / len(valid)
        if enough
        else None,
        "label_conditional_trip_coverage": sum(abs(e) <= radius for x in valid for e in x)
        / sum(map(len, valid))
        if enough
        else None,
    }
