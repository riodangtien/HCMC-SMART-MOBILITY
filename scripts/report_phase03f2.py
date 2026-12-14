"""Generate recorded-only plots, contract examples and safety/reproducibility receipts."""

import argparse
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
from matplotlib import pyplot as plt  # noqa: E402

from scripts.run_phase03f2 import jsonlines, verify
from scripts.run_smoke import write_json
from services.dpla.contracts import egress, flow
from services.dpla.fsm import ABORT, ACTIVE, CLEAR, DEACT, FALLBACK, NORMAL, PRE, RETURN
from services.dpla.network import NODES, load_json

STATE = (NORMAL, PRE, CLEAR, ACTIVE, DEACT, RETURN, FALLBACK, ABORT)
PALETTE = ("#63788b", "#e6a523", "#ad7206", "#7241d8", "#dd9c36", "#b55f06", "#b62f44", "#902838")


def rows_of(run):
    return [row for row in jsonlines(run / "lane-timeline.jsonl") if "actual" in row]


def assert_run_safety(run):
    manifest = verify(run)
    rows = rows_of(run)
    expected_permissions = None
    last = None
    writes = []
    seconds = []
    previous = NORMAL
    warn = None
    restricted_users = set()
    observed_harms = 0
    for row in rows:
        t = row["time_s"]
        seconds.append(t)
        actual, state = row["actual"], row["actual_state"]
        if expected_permissions is None:
            expected_permissions = actual["permissions"]
        if actual["permissions"] != expected_permissions:
            observed_harms += 1
        observed_harms += int(bool(actual["incompatible"]))
        if (state in (PRE, DEACT)) and state != previous:
            warn = t
        verdict = row["safety_gate"]
        if verdict and verdict["accepted"] and verdict["expected_permissions"]:
            assert warn is not None and t - warn >= 180
            assert (
                not actual["occupants"]
                and not actual["connector_occupants"]
                and actual["entry_red"]
            )
            assert row["actual_permissions_after"] == verdict["expected_permissions"]
            expected_permissions = row["actual_permissions_after"]
            writes.append(
                {
                    "time_s": t,
                    "state": state,
                    "warning_to_write_s": t - warn,
                    "permissions": expected_permissions,
                }
            )
        if set(actual["permissions"]) == {"bus", "emergency", "hov"}:
            restricted_users.update(actual["occupants"])
        previous, last = state, row
    assert seconds == list(range(1, 1 + len(seconds)))
    terminal = list(jsonlines(run / "lane-timeline.jsonl"))[-1]
    if manifest["status"] == "COMPLETED":
        assert observed_harms == 0
        assert manifest["kpi"]["signal_safety_violations"] == 0
        assert manifest["kpi"]["events"].get("teleports", 0) == 0
        assert manifest["kpi"]["events"].get("collision_involvements", 0) == 0
        assert last["actual_permissions_after"] == rows[0]["actual"]["permissions"]
        assert manifest["demand_reconciliation"]["arrived"] <= manifest["scheduled"]
    else:
        assert terminal["actual_state"] == ABORT and terminal["abort_reason"]
    return {
        "run": manifest["run_id"],
        "status": manifest["status"],
        "steps": len(seconds),
        "writes": writes,
        "observed_safety_issues": observed_harms,
        "unique_restricted_lane_users": len(restricted_users),
        "terminal": previous,
        "abort_reason": terminal.get("abort_reason"),
    }


def fingerprint(run, repeat):
    a, b = verify(run), verify(repeat)
    assert a["seed"] == b["seed"] and a["plan_sha256"] == b["plan_sha256"]
    expected = (
        "original.rou.xml",
        "demand.rou.xml",
        "trips.csv",
        "scientific-summary.json",
        "group-kpis.json",
        "network-series.csv",
        "transport-events.jsonl",
        "cms-trace.json",
    )
    checks = {name: a["streams"][name] == b["streams"][name] for name in expected}

    def normalized(source):
        return [
            dict((k, v) for k, v in row.items() if k not in ("run_id", "decision_id"))
            for row in rows_of(source)
        ]

    checks["lane_timeline_normalized"] = normalized(run) == normalized(repeat)
    if not all(checks.values()):
        raise ValueError(f"recorded_replay_drift:{checks}")
    return checks


def figure_registry(dest):
    registry = {}

    def export(name, fig, folders, streams):
        observed = [verify(folder) for folder in folders]
        manifest = [
            {
                "run_id": row["run_id"],
                "seed": row["seed"],
                "scenario": row["scenario"],
                "policy": row["policy"]["id"],
                "network_sha256": row["network_sha256"],
                "stream_sha256": {
                    name: row["streams"][name] for name in streams if name in row["streams"]
                },
            }
            for row in observed
        ]
        registry[name] = {"mode": "RECORDED_SIMULATED", "sources": manifest}
        middle = manifest[0]
        detail = f"{middle['run_id']} · seed {middle['seed']} · {middle['scenario']}"
        if len(manifest) > 1:
            detail += f" · {len(manifest)} runs (see provenance)"
        fig.get_layout_engine().set(rect=(0, 0.035, 1, 0.965))
        fig.text(
            0.01,
            0.005,
            detail + f" · {middle['policy']} · net {middle['network_sha256'][:12]}",
            fontsize=8,
            color="#536474",
        )
        fig.savefig(dest / name, dpi=145, bbox_inches="tight")
        plt.close(fig)

    return registry, export


def geometry_plot(run, save):
    g = load_json(run / "geometry.json")
    # netconvert shifted the synthetic y origin by 190 m.
    fig, ax = plt.subplots(figsize=(10, 4.6), layout="constrained")
    for a, b in (
        ("west", "split_w"),
        ("split_w", "j1"),
        ("j1", "j2"),
        ("j2", "split_e"),
        ("split_e", "east"),
        ("split_w", "bn1"),
        ("bn1", "bn2"),
        ("bn2", "split_e"),
        ("n1", "s1"),
        ("n2", "s2"),
    ):
        x, y = zip(NODES[a], NODES[b], strict=True)
        ax.plot(x, np.array(y) + 190, color="#8294a4", lw=2)
    x, y = zip(*g["shape_xy"], strict=True)
    ax.plot(x, y, color=PALETTE[3], lw=5, label="Managed lane eastbound")
    for label in ("j1", "j2"):
        a, b = NODES[label]
        ax.scatter(a, b + 190, marker="s", color="#101a27")
        ax.text(a + 12, b + 204, label)
    ax.legend(loc="upper right")
    ax.set(
        title="Isolated dual-direction synthetic SUMO corridor",
        xlabel="Local x (m)",
        ylabel="Local y (m)",
        aspect="equal",
    )
    save("network-geometry.png", fig, [run], ("geometry.json",))


def timelines(run, save):
    trace = rows_of(run)
    sec = [r["time_s"] for r in trace]
    stage = [STATE.index(r["actual_state"]) for r in trace]
    fig, axes = plt.subplots(4, 1, figsize=(12, 9), sharex=True, layout="constrained")
    axes[0].step(sec, stage, where="post", color="#7545c7")
    axes[0].set_yticks(range(len(STATE)), STATE, fontsize=8)
    axes[0].set_title("Observed FSM and traffic, synthetic fixture")
    axes[1].plot(sec, [flow(r).current_vc for r in trace], label="Actual V/C")
    axes[1].step(sec, [r["predicted_v_c"] for r in trace], label="Synthetic planned H15 V/C")
    axes[1].axhline(0.85, ls=":", color="grey")
    axes[1].set_ylabel("V/C")
    axes[1].legend()
    axes[2].plot(sec, [flow(r).people for r in trace], label="People, rolling")
    axes[2].plot(sec, [flow(r).priority_people for r in trace], label="Eligible people")
    axes[2].legend()
    axes[2].set_ylabel("Persons")
    ts = pd.read_csv(run / "network-series.csv")
    for field in ("queue_main_e", "queue_approach_e", "queue_cross1_n"):
        axes[3].plot(ts["time_s"], ts[field], label=field.removeprefix("queue_"))
    axes[3].legend()
    axes[3].set(ylabel="Halted vehicles", xlabel="SUMO second")
    save(
        "lane-vc-personflow-queue-timeline.png",
        fig,
        [run],
        ("lane-timeline.jsonl", "network-series.csv"),
    )


def plots(root, dest, sample):
    provenance, save = figure_registry(dest)
    geometry_plot(sample, save)
    timelines(sample, save)
    independent = root / "independent"
    runs = pd.read_csv(independent / "runs.csv")
    paired = pd.read_csv(independent / "paired.csv")
    folders = [independent / folder for folder in runs["run_id"]]
    fig, axes = plt.subplots(2, 2, figsize=(11, 7), layout="constrained")
    for ax, (key, title) in zip(
        axes.flat,
        (
            ("person_delay_person_s", "Person-delay (person-s)"),
            ("vehicle_delay_s", "Vehicle-delay (s)"),
            ("p95_delay_s", "Completed travel delay P95 (s)"),
            ("completed", "Trips finished (% scheduled)"),
        ),
        strict=True,
    ):
        data = runs.assign(completed=100 * runs["completed"] / runs["scheduled"])
        labels, values = [], []
        for arm, block in data.groupby("arm", sort=False):
            labels.append(arm.replace("-FIXTURE", ""))
            values.append(block[key].to_numpy())
        ax.bar(labels, [np.mean(x) for x in values], color="#839fbd")
        for i, points in enumerate(values):
            ax.scatter([i] * len(points), points, color="#253a52", zorder=3)
        ax.set_title(title)
    fig.suptitle("Paired S0–S3 · dots are independent seeds")
    save("arms-person-vehicle-delay-completion.png", fig, folders, ("scientific-summary.json",))
    derived = paired.loc[paired["group"].eq("all")]
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5), layout="constrained")
    for i, (key, sub) in enumerate(derived.groupby("contrast", sort=False)):
        tag = key.replace("-FIXTURE", "")
        axes[0].scatter(sub["delta_person_delay_lower_bound_person_s"], [i] * len(sub), label=tag)
        axes[1].scatter(sub["worst_observed_harm_s"], [i] * len(sub), label=tag)
    for a, title in zip(
        axes, ("Person-delay delta (person-s)", "Worst observed paired harm (s)"), strict=True
    ):
        a.axvline(0, color="#596875", lw=1)
        a.set(title=title, yticks=[])
        a.legend(fontsize=8)
    save("paired-s3-s2-s0-and-ablation.png", fig, folders, ("trips.csv", "scientific-summary.json"))
    p = paired[paired["baseline"].eq("S2-FIXTURE") & paired["arm"].eq("S3-FIXTURE")]
    p = p[
        p["group"].isin(
            (
                "priority/yes",
                "priority/no_or_unresolved",
                "schedule/fixed",
                "app/False",
                "response/declined",
                "vehicle/motorcycle",
                "vehicle/car",
                "vehicle/bus",
                "direction/cross_west",
                "direction/cross_east",
            )
        )
    ]
    fig, axes = plt.subplots(1, 2, figsize=(13, 5.5), layout="constrained")
    labels = []
    for i, (label, sub) in enumerate(p.groupby("group")):
        labels.append(label)
        for ax, column in zip(axes, ("delta_mean_s", "cost_increase_rate"), strict=True):
            ax.scatter(sub[column], [i] * len(sub))
    for ax, title in zip(
        axes, ("Paired mean delay delta (s)", "Share whose generalized cost rose"), strict=True
    ):
        ax.set(title=title, yticks=[])
    axes[0].set_yticks(range(len(labels)), labels, fontsize=9)
    axes[0].axvline(0, color="#596875", lw=1)
    save(
        "paired-fairness-and-adverse-outcomes.png",
        fig,
        folders,
        ("trips.csv", "scientific-summary.json"),
    )
    sensitivity = pd.read_csv(root / "sensitivity/runs.csv")
    faults = pd.read_csv(root / "faults/runs.csv")
    relevant = [root / "sensitivity" / name for name in sensitivity["run_id"]]
    relevant += [root / "faults" / name for name in faults["run_id"]]
    fig, axes = plt.subplots(1, 2, figsize=(13, 6.8), layout="constrained")
    axes[0].barh(
        sensitivity["case"], sensitivity["activation_duration_s"].fillna(0), color="#815bc9"
    )
    axes[0].set_title("Sensitivity · restricted lane duration (s)")
    axes[1].barh(faults["case"], faults["fallback_count"].fillna(0), label="Fallbacks")
    axes[1].scatter(
        [1.2 if status == "FAILED" else 0 for status in faults["status"]],
        faults["case"],
        color="#b62f44",
        s=28,
        label="Failed scope",
    )
    axes[1].set_title("Fault injection · fallback and fail-stop")
    axes[1].legend()
    save(
        "activation-sensitivity-and-faults.png",
        fig,
        relevant,
        ("scientific-summary.json", "lane-timeline.jsonl"),
    )
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.8), layout="constrained")
    s3 = runs[runs["arm"].eq("S3-FIXTURE")]
    labels = s3["seed"].astype(str)
    axes[0].bar(labels, s3["activation_count"], color=PALETTE[3])
    axes[0].set_title("Confirmed activation frequency")
    for label in labels:
        name = f"{label}-s3-fixture"
        metric = load_json(independent / name / "scientific-summary.json")["kpi"]
        axes[1].scatter(label, metric["warning_duration_s"], color=PALETTE[1])
        axes[1].scatter(label, metric["clearing_duration_s"], color=PALETTE[2])
    axes[1].set_title("Warning (amber) and clearing (brown), seconds")
    save(
        "activation-warning-clearing-by-seed.png",
        fig,
        [independent / n for n in s3["run_id"]],
        ("scientific-summary.json", "lane-timeline.jsonl"),
    )
    write_json(dest / "figure-provenance.json", provenance)

    comparisons = paired[
        paired["seed"].eq(int(verify(sample)["seed"])) & paired["group"].eq("all")
    ][["contrast", "group", "delta_person_delay_lower_bound_person_s", "worst_observed_harm_s"]]
    comparisons = comparisons.to_dict("records")
    trace = rows_of(sample)
    geometry = load_json(sample / "geometry.json")
    changes = [row for row in trace if row["actual_state"] != row["previous_state"]]
    selected = [("warning", PRE), ("active", ACTIVE), ("unavailable", NORMAL)]
    for label, stage in selected:
        matching = [x for x in trace if x["actual_state"] == stage]
        if matching:
            rec = matching[0]
            dashboard, citizen = egress(rec, geometry, changes, comparisons)
            write_json(dest / f"dashboard-{label}.json", dashboard)
            write_json(dest / f"citizen-{label}.json", citizen)
    write_json(dest / "unity-example.json", load_json(sample / "unity-replay.json"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    parser.add_argument("sample_repeat", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--additional-repeat", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True)
    root = args.work
    primary = root / "independent"
    repeat = verify(args.sample_repeat)
    sample = primary / f"{repeat['seed']}-s3-fixture"
    chosen = [
        path.parent
        for stage in ("independent", "sensitivity", "faults")
        for path in sorted((root / stage).glob("*/manifest.json"))
    ]
    checks = [assert_run_safety(path) for path in chosen]
    expected_failures = {
        "disconnect": "CONNECTION_LOST",
        "controller-exception": "CONTROLLER_EXCEPTION",
        "unexpected-vehicle": "INCOMPATIBLE_VEHICLE",
        "recovery-failure": "RECOVERY_TIMEOUT",
    }
    actual_failures = {
        item["run"]: item["abort_reason"].split(":")[-1]
        for item in checks
        if item["status"] == "FAILED"
    }
    if actual_failures != expected_failures:
        raise ValueError(f"fault_matrix_outcome_mismatch:{actual_failures}")
    integrity = {repeat["seed"]: fingerprint(sample, args.sample_repeat)}
    if args.additional_repeat:
        other = verify(args.additional_repeat)["seed"]
        integrity[other] = fingerprint(primary / f"{other}-s3-fixture", args.additional_repeat)
    write_json(
        args.output / "verification.json",
        {
            "status": "PASS",
            "checks": checks,
            "reproduced_streams": integrity,
            "expected_fault_fail_stops": actual_failures,
        },
    )
    plots(root, args.output, sample)


if __name__ == "__main__":
    main()
