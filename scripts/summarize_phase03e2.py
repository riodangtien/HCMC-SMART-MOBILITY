"""Paired departure effects, ETA, peak displacement, fairness and report figures."""

import argparse
from pathlib import Path

import matplotlib
import pandas as pd

matplotlib.use("Agg")
from matplotlib import pyplot as plt  # noqa: E402

from scripts.run_phase03e2 import FIXTURE, V2, lines, load, verify
from scripts.run_smoke import write_json
from services.departure.validation import calibrate, check_heldout
from services.routing.eta import evaluate

METRICS = (
    "completion_rate",
    "system_time_lower_bound_s",
    "original_clock_arrival_lower_bound_s",
    "generalized_lower_bound_s",
    "mean_schedule_penalty_lower_bound_s",
    "person_delay_lower_bound_s",
    "peak_queue_sampled_veh",
    "throughput_veh_h",
)


def stat_frame(frame):
    cohort = frame[["eta_error_s", "eta_issued", "completed"]].astype(object)
    return evaluate(cohort.where(pd.notna(cohort), None).to_dict("records"))


def cohort_stats(frame):
    return {
        "trips": len(frame),
        "completed": int(frame["completed"].sum()),
        "mean_time_s": frame["adjusted_system_time_lower_bound_s"].mean(),
        "generalized_s": frame["generalized_lower_bound_s"].mean(),
        "schedule_penalty_s": frame["schedule_penalty_lower_bound_s"].mean(),
        "person_delay_s": frame["person_delay_lower_bound_s"].sum(),
        "mean_shift_s": frame["schedule_shift_s"].mean(),
    }


def process(root, out):
    out.mkdir(parents=True, exist_ok=True)
    kpis, peaks, fairness, accuracy, trips, queues, flows, manifests, replays = (
        [],
        [],
        [],
        [],
        [],
        [],
        [],
        [],
        [],
    )
    validation = {FIXTURE: {}, V2: {}}
    final = {FIXTURE: {}, V2: {}}
    groups = {}
    for stage in (
        "development",
        "reference",
        "validation",
        "independent",
        "sensitivity",
        "s1-single",
        "s1-fixture",
    ):
        pattern = "*/manifest.json" if stage == "s1-fixture" else "*/*/manifest.json"
        for path in sorted((root / stage).glob(pattern)):
            run = path.parent
            m = load(path)
            replays.append(verify(run))
            if m["status"] != "completed":
                continue
            n = m["network_version"]
            k = load(run / "kpi.json")
            fields = {
                key: m[key]
                for key in (
                    "run_id",
                    "scenario_id",
                    "stage",
                    "seed",
                    "arm",
                    "load",
                    "network_version",
                    "signal_policy",
                    "participation",
                    "compliance",
                )
            }
            fields["demand_sha256"] = m["input_sha256"]["original.rou.xml"]
            manifests.append({**fields, "manifest": path.relative_to(root).as_posix()})
            frame = pd.read_csv(run / "trips.csv")
            trips.append(frame.assign(**fields))
            if stage == "validation":
                validation[n][m["run_id"]] = frame["eta_error_s"].dropna().tolist()
            if stage == "independent":
                final[n][m["run_id"]] = frame["eta_error_s"].dropna().tolist()
            groups[(stage, n, m["seed"], m["arm"])] = frame
            kpis.append(
                {
                    **fields,
                    **{key: value for key, value in k.items() if not isinstance(value, dict)},
                    **{f"eta_{key}": value for key, value in k["eta"].items()},
                    **{f"group_{key}": value for key, value in k["choice_counts"].items()},
                    "peak_demand_before": k["before"]["peak"],
                    "peak_demand_after": k["after"]["peak"],
                    "secondary_peak_before": (k["before"]["secondary_peak"] or {}).get("count"),
                    "secondary_peak_after": (k["after"]["secondary_peak"] or {}).get("count"),
                    "secondary_bin_before": (k["before"]["secondary_peak"] or {}).get("bin_s"),
                    "secondary_bin_after": (k["after"]["secondary_peak"] or {}).get("bin_s"),
                    "wall_s": m["wall_s"],
                    "simulation_wall_s": m["simulation_wall_s"],
                    "payload_bytes": m["payload_bytes"],
                    **m["resources"],
                }
            )
            for phase in ("before", "after"):
                for second, value in k[phase]["bins"].items():
                    peaks.append(
                        {**fields, "schedule": phase, "bin_s": int(second), "count": value}
                    )
            for keys in (["day_group", "kind"], ["status", "kind"], ["flex_minutes", "kind"]):
                for name, g in frame.groupby(keys):
                    fairness.append(
                        {
                            **fields,
                            "slice": "+".join(keys),
                            **dict(zip(keys, name, strict=True)),
                            **cohort_stats(g),
                        }
                    )
            for keys in (["kind", "query_horizon_bucket_s"], ["route_key", "kind"]):
                for name, g in frame.groupby(keys):
                    accuracy.append(
                        {
                            **fields,
                            "slice": "+".join(keys),
                            **dict(zip(keys, name, strict=True)),
                            **stat_frame(g),
                        }
                    )
            for row in lines(run / "queues.jsonl"):
                for eid, count in row["halts"].items():
                    queues.append({**fields, "time_s": row["time_s"], "edge": eid, "halted": count})
            flow = {}
            for event in lines(run / "events.jsonl"):
                now = event["sim_time_s"] // 300 * 300
                cell = flow.setdefault(now, [0, 0])
                cell[0] += event["departures"]
                cell[1] += event["arrivals"]
            for now, (inserted, arrived) in sorted(flow.items()):
                flows.append(
                    {
                        **fields,
                        "bin_s": now,
                        "actual_departures": inserted,
                        "actual_arrivals": arrived,
                    }
                )
    run_table = pd.DataFrame(kpis)
    paired = []
    paired_trips = []
    for stage, comparisons in (
        ("independent", (("D1", "D0"), ("D2", "D0"), ("D3", "D0"), ("D3", "D1"), ("D3", "D2"))),
        ("s1-single", (("D3", "D0"),)),
        ("s1-fixture", (("D3", "D0"),)),
    ):
        source = run_table.loc[run_table["stage"].eq(stage)]
        for left, right in comparisons:
            keys = ["network_version", "seed", "load", "signal_policy"]
            matched = source.loc[source["arm"].eq(left)].merge(
                source.loc[source["arm"].eq(right)],
                on=keys,
                suffixes=("_new", "_ref"),
                validate="one_to_one",
            )
            for row in matched.to_dict("records"):
                if row["demand_sha256_new"] != row["demand_sha256_ref"]:
                    raise ValueError("original_demand_pair_mismatch")
                fields = {
                    **{k: row[k] for k in keys},
                    "stage": stage,
                    "candidate": left,
                    "reference": right,
                    "run_new": row["run_id_new"],
                    "run_ref": row["run_id_ref"],
                }
                paired.append(
                    {**fields, **{k + "_delta": row[k + "_new"] - row[k + "_ref"] for k in METRICS}}
                )
                before = groups[stage, row["network_version"], row["seed"], right]
                after = groups[stage, row["network_version"], row["seed"], left]
                shared = after.merge(
                    before,
                    on=[
                        "trip_id",
                        "origin",
                        "destination",
                        "kind",
                        "original_s",
                        "flex_minutes",
                        "day_group",
                    ],
                    suffixes=("_new", "_ref"),
                    validate="one_to_one",
                )
                if len(shared) != len(before) or len(before) != len(after):
                    raise ValueError("trip_pair_mismatch")
                shared["delta"] = (
                    shared["generalized_lower_bound_s_new"]
                    - shared["generalized_lower_bound_s_ref"]
                )
                shared["time_delta"] = (
                    shared["adjusted_system_time_lower_bound_s_new"]
                    - shared["adjusted_system_time_lower_bound_s_ref"]
                )
                for slice_name, keys2 in (
                    ("fixedness", ["day_group", "kind"]),
                    ("postoffer", ["status_new", "kind"]),
                ):
                    for labels, g in shared.groupby(keys2):
                        paired_trips.append(
                            {
                                **fields,
                                "slice": slice_name,
                                **dict(zip(keys2, labels, strict=True)),
                                "matched": len(g),
                                "mean_generalized_delta_s": g["delta"].mean(),
                                "mean_time_delta_s": g["time_delta"].mean(),
                                "worse_count": int(g["delta"].gt(0).sum()),
                                "better_count": int(g["delta"].lt(0).sum()),
                            }
                        )
    for network in (FIXTURE, V2):
        cal = calibrate(validation[network], 0.90)
        write_json(
            out / f"calibration-{network}.json",
            {
                "validation": cal,
                "heldout": check_heldout(cal, final[network]),
                "evaluation_runs": list(final[network]),
                "design": "dependent labels within seed; no confidence coverage claim when blocked",
            },
        )
    tables = {
        "run-kpis": run_table,
        "peaks": pd.DataFrame(peaks),
        "fairness": pd.DataFrame(fairness),
        "eta-by-group": pd.DataFrame(accuracy),
        "trip-metrics": pd.concat(trips, ignore_index=True),
        "sampled-queues": pd.DataFrame(queues),
        "flow": pd.DataFrame(flows),
        "paired": pd.DataFrame(paired),
        "paired-fairness": pd.DataFrame(paired_trips),
        "figure-provenance": pd.DataFrame(manifests),
    }
    for name, frame in tables.items():
        frame.to_csv(out / (name + ".csv"), index=False)
    write_json(out / "replay-integrity.json", replays)
    figures(tables, out)


def figures(t, out):
    chosen = t["figure-provenance"].loc[
        (t["figure-provenance"]["network_version"].eq(FIXTURE))
        & (t["figure-provenance"]["stage"].isin(["independent", "sensitivity"]))
        & (t["figure-provenance"]["seed"].eq(86121))
    ]
    run_ids = set(chosen["run_id"])
    fig, ax = plt.subplots(2, 2, figsize=(11, 7), layout="constrained")
    for _, row in chosen.iterrows():
        run = row["run_id"]
        label = row["arm"] if row["stage"] == "independent" else "D3 100%/100%"
        peaks = t["peaks"].loc[t["peaks"]["run_id"].eq(run) & t["peaks"]["schedule"].eq("after")]
        ax[0, 0].step(peaks["bin_s"] / 60, peaks["count"], where="post", label=label)
        queue = (
            t["sampled-queues"]
            .loc[t["sampled-queues"]["run_id"].eq(run)]
            .groupby("time_s")["halted"]
            .sum()
        )
        ax[0, 1].plot(queue.index / 60, queue, label=label)
        flow = t["flow"].loc[t["flow"]["run_id"].eq(run)]
        ax[1, 0].step(flow["bin_s"] / 60, flow["actual_departures"], where="post", label=label)
    data = t["trip-metrics"]
    case = data.loc[
        data["run_id"].isin(run_ids) & data["arm"].eq("D3") & data["stage"].eq("independent")
    ]
    summary = case.groupby("schedule_shift_s").size()
    ax[1, 1].bar(summary.index / 60, summary, width=1.5, color="#4a6c87")
    labels = (
        ("Scheduled starts", "Simulation time (min)", "Trips per 5 min"),
        ("Sampled halted vehicles", "Simulation time (min)", "Vehicles"),
        ("Actual SUMO insertion", "Simulation time (min)", "Vehicles per 5 min"),
        ("Shift on fixture D3", "Change (min)", "Trips"),
    )
    for a, (title, xlabel, ylabel) in zip(ax.flat, labels, strict=True):
        a.set(title=title, xlabel=xlabel, ylabel=ylabel)
        a.grid(alpha=0.16)
    ax[0, 0].legend(fontsize=8, ncol=2)
    fig.suptitle("Synthetic peak fixture · seed 86121 · D0 original and paired plans")
    fig.savefig(out / "departure-peaks-and-queues.png", dpi=155)
    plt.close(fig)
    fig, ax = plt.subplots(2, 2, figsize=(11, 7), layout="constrained")
    primary = t["paired"].loc[
        t["paired"]["stage"].eq("independent") & t["paired"]["reference"].eq("D0")
    ]
    for network, marker in ((FIXTURE, "o"), (V2, "^")):
        tab = primary.loc[primary["network_version"].eq(network)]
        ax[0, 0].scatter(
            tab["candidate"],
            tab["generalized_lower_bound_s_delta"],
            marker=marker,
            label=network,
            alpha=0.75,
        )
    ax[0, 0].axhline(0, color="#576779", linewidth=1)
    ax[0, 0].set(title="Paired generalized cost", ylabel="Delta seconds per scheduled trip")
    ax[0, 0].legend(fontsize=7)
    for network in (FIXTURE, V2):
        stream = data.loc[
            data["network_version"].eq(network)
            & data["stage"].eq("independent")
            & data["seed"].eq(86121)
            & data["arm"].eq("D3")
            & data["completed"]
        ]
        ax[0, 1].scatter(
            stream["arrival_s"] / 60, stream["pretrip_eta_s"] / 60, s=9, alpha=0.35, label=network
        )
    lim = ax[0, 1].get_xlim()
    ax[0, 1].plot(lim, lim, color="#576779", linewidth=1)
    ax[0, 1].set(
        title="Pre-trip ETA and observed arrival",
        xlabel="Observed arrival (min)",
        ylabel="Predicted arrival (min)",
    )
    ax[0, 1].legend(fontsize=7)
    for i, (k, g) in enumerate(case.groupby("day_group")):
        ax[1, 0].scatter([i] * len(g), g["generalized_lower_bound_s"], s=6, alpha=0.25, label=k)
    ax[1, 0].set(
        title="Synthetic fairness groups · fixture D3", ylabel="Generalized cost lower bound (s)"
    )
    ax[1, 0].set_xticks([])
    ax[1, 0].legend(fontsize=7)
    main = t["run-kpis"].loc[t["run-kpis"]["run_id"].isin(run_ids)]
    names = main["arm"].where(main["stage"].eq("independent"), "D3 high")
    ax[1, 1].plot(names, main["participating_trips"] / main["trips"], "o-", label="Participation")
    ax[1, 1].plot(names, main["offered_trips"] / main["trips"], "o-", label="Offered")
    ax[1, 1].plot(
        names, main.get("group_accepted", 0).fillna(0) / main["trips"], "o-", label="Accepted"
    )
    ax[1, 1].plot(
        names,
        main["fallback_edges"] / main["evaluated_route_edges"],
        "o-",
        label="Free-flow fallback",
    )
    ax[1, 1].set(title="Choice exposure and fallback · seed 86121", ylabel="Fraction")
    ax[1, 1].legend(fontsize=7, ncol=2)
    for a in ax.flat:
        a.grid(alpha=0.15)
    fig.savefig(out / "departure-effects-and-eta.png", dpi=155)
    plt.close(fig)
    fig, axes = plt.subplots(2, 2, figsize=(10, 6), layout="constrained")
    outcome = t["run-kpis"].loc[t["run-kpis"]["stage"].eq("independent")]
    for index, network in enumerate((FIXTURE, V2)):
        subset = outcome.loc[outcome["network_version"].eq(network)]
        avg = subset.groupby("arm").mean(numeric_only=True)
        arms = avg.index.tolist()
        positions = range(len(arms))
        a = axes[0, index]
        a.bar(
            [x - 0.16 for x in positions],
            avg["mean_actual_travel_s"],
            width=0.3,
            label="Actual travel",
        )
        a.bar(
            [x + 0.16 for x in positions],
            avg["mean_schedule_penalty_lower_bound_s"],
            width=0.3,
            label="Schedule penalty",
        )
        a.set(title=network, ylabel="Seconds per trip")
        a.set_xticks(positions, arms)
        a.legend(fontsize=8)
        a = axes[1, index]
        fallback = avg["fallback_edges"] / avg["evaluated_route_edges"]
        forecast = avg["forecast_edges"] / avg["evaluated_route_edges"]
        a.bar(arms, fallback, label="Free-flow fallback", color="#bf6d3b")
        a.bar(arms, forecast, bottom=fallback, label="HistGB H5", color="#3f786e")
        a.set(ylim=(0, 1), ylabel="Fraction of applied route edges")
        a.legend(fontsize=8)
    fig.suptitle("Primary paired seeds · D4 blocked before simulation")
    fig.savefig(out / "travel-schedule-forecast-coverage.png", dpi=155)
    plt.close(fig)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("work", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    process(a.work, a.output)


if __name__ == "__main__":
    main()
