"""Paired multi-seed analysis for a Phase 06 batch ledger.

Reads ledger.jsonl and the saved KPI artifacts, resolves each plan metric per run,
then reports every plan contrast with bootstrap CI, Wilcoxon, paired t and Holm.
Numbers are SIMULATED on SYNTHETIC/PROVISIONAL inputs and say nothing outside SUMO.
"""

import argparse
import csv
import json
import math
import sys
from pathlib import Path

import numpy as np

from scripts.run_phase06_batch import PLAN, load_plan, missing_decisions, plan_hash, read_ledger

try:
    from scipy import stats
except ImportError:  # pragma: no cover - scipy is in the project dependencies
    stats = None


def flatten(value, prefix=""):
    out = {}
    if isinstance(value, dict):
        for k, v in value.items():
            out.update(flatten(v, f"{prefix}.{k}" if prefix else str(k)))
    elif isinstance(value, list) and len(value) == 1:
        out.update(flatten(value[0], prefix))
    elif isinstance(value, list):
        for i, item in enumerate(value):
            name = item.get("group") or item.get("name") if isinstance(item, dict) else None
            out.update(flatten(item, f"{prefix}.{name if isinstance(name, str) else i}"))
    elif isinstance(value, bool):
        pass
    elif isinstance(value, int | float) and math.isfinite(value):
        out[prefix] = float(value)
    return out


def run_values(batch, row):
    values = flatten(row.get("summary") or {}, "summary")
    folder = batch / row["artifact_dir"] if row.get("artifact_dir") else None
    if folder and folder.is_dir():
        for path in sorted(folder.glob("*.json")):
            if path.stem == "manifest":
                continue
            try:
                values.update(flatten(json.loads(path.read_text(encoding="utf-8")), path.stem))
            except json.JSONDecodeError:
                continue
    return values


def metric(values, spec):
    if "ratio" in spec:
        num, den = (values.get(k) for k in spec["ratio"])
        return (num / den, "/".join(spec["ratio"])) if num is not None and den else (None, None)
    for key in spec["keys"]:
        if key in values:
            return values[key] * spec.get("scale", 1.0), key
    return None, None


def holm(pvalues):
    order = sorted(range(len(pvalues)), key=lambda i: pvalues[i])
    adjusted = [None] * len(pvalues)
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (len(pvalues) - rank) * pvalues[i]))
        adjusted[i] = running
    return adjusted


def bootstrap(treat, ctrl, resamples, seed, confidence):
    rng = np.random.default_rng(seed)
    n = len(treat)
    idx = rng.integers(0, n, size=(resamples, n))
    t, c = treat[idx], ctrl[idx]
    diff = (t - c).mean(axis=1)
    with np.errstate(divide="ignore", invalid="ignore"):
        rel = t.mean(axis=1) / c.mean(axis=1) - 1.0
    lo, hi = (1 - confidence) / 2 * 100, (1 + confidence) / 2 * 100
    rel = rel[np.isfinite(rel)]
    return (
        [float(np.percentile(diff, lo)), float(np.percentile(diff, hi))],
        [float(np.percentile(rel, lo)), float(np.percentile(rel, hi))] if rel.size else None,
    )


def compare(contrast, table, plan, keys=None):
    exp = contrast["experiment"]
    t_rows = table.get((exp, contrast["treatment"]), {})
    c_rows = table.get((exp, contrast["control"]), {})
    keys = keys or {}
    t_keys = sorted(keys.get((exp, contrast["treatment"]), ()))
    c_keys = sorted(keys.get((exp, contrast["control"]), ()))
    seeds = sorted(s for s in t_rows if s in c_rows and None not in (t_rows[s], c_rows[s]))
    out = {k: contrast[k] for k in contrast}
    out["n_pairs"] = len(seeds)
    out["keys"] = {"treatment": t_keys, "control": c_keys}
    if t_keys and c_keys and t_keys != c_keys:
        out["definition_check"] = "DEFINITION_CHECK_REQUIRED"
    if len(seeds) < 3:
        out["verdict"] = "INSUFFICIENT_DATA"
        return out
    treat = np.array([t_rows[s] for s in seeds])
    ctrl = np.array([c_rows[s] for s in seeds])
    diff = treat - ctrl
    boot = plan["bootstrap"]
    diff_ci, rel_ci = bootstrap(treat, ctrl, boot["resamples"], boot["seed"], boot["confidence"])
    out.update(
        control_mean=float(ctrl.mean()),
        treatment_mean=float(treat.mean()),
        mean_diff=float(diff.mean()),
        sd_diff=float(diff.std(ddof=1)),
        relative_change=float(treat.mean() / ctrl.mean() - 1) if ctrl.mean() else None,
        diff_ci=diff_ci,
        relative_ci=rel_ci,
        cohens_dz=float(diff.mean() / diff.std(ddof=1)) if diff.std(ddof=1) else None,
    )
    if stats is not None and np.any(diff != 0):
        out["wilcoxon_p"] = float(stats.wilcoxon(treat, ctrl).pvalue)
        out["paired_t_p"] = float(stats.ttest_rel(treat, ctrl).pvalue)
        out["shapiro_p"] = float(stats.shapiro(diff).pvalue) if len(diff) >= 3 else None
    else:
        out["wilcoxon_p"] = 1.0
        out["paired_t_p"] = 1.0
    return out


def verdict(row, plan, direction):
    if row.get("verdict"):
        return row["verdict"]
    alpha = plan["advisor_decisions"].get("alpha") or 0.05
    lower = direction == "lower"
    if row["test"] == "noninferiority":
        margin = plan["advisor_decisions"].get(row["margin"])
        if margin is None:
            return "BLOCKED_MARGIN_NOT_APPROVED"
        bound = row["diff_ci"][1] if lower else -row["diff_ci"][0]
        return "SUPPORTED" if bound < margin else "NOT_SUPPORTED"
    p = row.get("holm_p", row["wilcoxon_p"])
    rel, ci = row.get("relative_change"), row.get("relative_ci")
    if rel is None or ci is None:
        return "INSUFFICIENT_DATA"
    gain = -rel if lower else rel
    excludes = ci[1] < 0 if lower else ci[0] > 0
    ok = p < alpha and excludes and gain >= row.get("min_relative_effect", 0.0)
    return "SUPPORTED" if ok else "NOT_SUPPORTED"


def analyze(batch, plan, digest):
    rows = read_ledger(batch / "ledger.jsonl")
    header = next((r for r in rows if r.get("type") == "header"), {})
    runs = [r for r in rows if r.get("type") == "run"]
    latest = {}
    for r in runs:
        latest[(r["experiment"], r["arm"], r["seed"])] = r
    table, used_keys, per_run, arm_keys = {}, {}, [], {}
    for (exp, arm, seed), r in sorted(latest.items(), key=lambda x: str(x[0])):
        values = run_values(batch, r) if r["state"] == "COMPLETED" else {}
        rec = {
            "experiment": exp,
            "arm": arm,
            "seed": seed,
            "state": r["state"],
            "run_id": r.get("run_id"),
            "wall_s": r.get("wall_s"),
        }
        for name, spec in plan["metrics"].items():
            value, key = metric(values, spec)
            rec[name] = value
            table.setdefault((exp, arm), {}).setdefault(name, {})[seed] = value
            if key:
                used_keys.setdefault(name, set()).add(key)
                arm_keys.setdefault(name, {}).setdefault((exp, arm), set()).add(key)
        per_run.append(rec)
    by_metric = {}
    for (exp, arm), metrics in table.items():
        for name, seeds in metrics.items():
            by_metric.setdefault(name, {})[(exp, arm)] = seeds
    contrasts = [
        compare(c, by_metric.get(c["metric"], {}), plan, arm_keys.get(c["metric"]))
        for c in plan["contrasts"]
    ]
    confirm = [
        c
        for c in contrasts
        if c.get("confirmatory") and "wilcoxon_p" in c and c["test"] == "superiority"
    ]
    for c, p in zip(confirm, holm([c["wilcoxon_p"] for c in confirm]), strict=True):
        c["holm_p"] = p
    for c in contrasts:
        c["verdict"] = verdict(c, plan, plan["metrics"][c["metric"]]["direction"])
    failures = [r for r in runs if r["state"] != "COMPLETED"]
    frozen = plan.get("status") == "FROZEN" and not missing_decisions(plan)
    return {
        "plan_id": plan["plan_id"],
        "plan_sha256": digest,
        "ledger_plan_sha256": header.get("plan_sha256"),
        "plan_matches_ledger": header.get("plan_sha256") == digest,
        "mode": header.get("mode"),
        "evidence_label": "CONFIRMATORY"
        if frozen and header.get("mode") == "confirmatory"
        else "EXPLORATORY",
        "data_label": "SIMULATED on SYNTHETIC/PROVISIONAL inputs; no inference outside SUMO",
        "runs_completed": sum(r["state"] == "COMPLETED" for r in latest.values()),
        "runs_failed_or_retried": len(failures),
        "metric_keys_used": {k: sorted(v) for k, v in used_keys.items()},
        "contrasts": contrasts,
        "per_run": per_run,
    }


def fmt(x, digits=3):
    if x is None:
        return "—"
    if isinstance(x, list):
        return "[" + ", ".join(fmt(v, digits) for v in x) + "]"
    return f"{x:.{digits}g}" if abs(x) < 1e-3 or abs(x) >= 1e5 else f"{x:.{digits}f}"


def report(result):
    lines = [
        f"# Phase 06 batch analysis · {result['evidence_label']}",
        "",
        f"Plan `{result['plan_id']}` sha256 `{result['plan_sha256'][:16]}`, ledger match: "
        f"{result['plan_matches_ledger']}. {result['data_label']}.",
        f"Completed runs {result['runs_completed']}, failed or retried rows "
        f"{result['runs_failed_or_retried']}.",
        "",
        "| Contrast | Metric | n | Control | Treatment | Δ (CI) | Relative (CI) | "
        "Wilcoxon p | Holm p | Verdict |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for c in result["contrasts"]:
        rel = c.get("relative_change")
        rel_ci = c.get("relative_ci")
        lines.append(
            f"| {c['id']} | {c['metric']} | {c['n_pairs']} | {fmt(c.get('control_mean'))} | "
            f"{fmt(c.get('treatment_mean'))} | {fmt(c.get('mean_diff'))} {fmt(c.get('diff_ci'))} | "
            f"{fmt(rel * 100 if rel is not None else None)}% "
            f"{fmt([v * 100 for v in rel_ci] if rel_ci else None)} | "
            f"{fmt(c.get('wilcoxon_p'))} | {fmt(c.get('holm_p'))} | {c['verdict']}"
            f"{' · ' + c['definition_check'] if c.get('definition_check') else ''} |"
        )
    lines += [
        "",
        "Unit of analysis is the paired seed. CI are percentile bootstrap over seeds. "
        "Holm applies to confirmatory superiority contrasts. Unfavourable results are kept.",
        "",
        "Metric keys used: " + json.dumps(result["metric_keys_used"], ensure_ascii=False),
    ]
    return "\n".join(lines) + "\n"


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("batch", type=Path)
    p.add_argument("--plan", type=Path, default=PLAN)
    p.add_argument("--list-keys", action="store_true", help="print numeric keys of one run")
    a = p.parse_args(argv)
    plan = load_plan(a.plan)
    if a.list_keys:
        rows = [r for r in read_ledger(a.batch / "ledger.jsonl") if r.get("state") == "COMPLETED"]
        seen = {}
        for r in rows:
            seen.setdefault((r["experiment"], r["arm"]), run_values(a.batch, r))
        for (exp, arm), values in seen.items():
            print(f"## {exp} {arm}")
            for k, v in sorted(values.items()):
                print(f"  {k} = {v}")
        return 0
    result = analyze(a.batch, plan, plan_hash(a.plan))
    (a.batch / "analysis.json").write_text(
        json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    with (a.batch / "per_run.csv").open("w", newline="", encoding="utf-8") as f:
        if result["per_run"]:
            w = csv.DictWriter(f, fieldnames=list(result["per_run"][0]))
            w.writeheader()
            w.writerows(result["per_run"])
    (a.batch / "REPORT.md").write_text(report(result), encoding="utf-8")
    print(report(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
