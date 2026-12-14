"""Read verified 03E.2 manifests and evaluate matched delay without rerunning SUMO."""

import csv
from pathlib import Path

from scripts.run_phase03e2 import lines, load, verify
from services.cms.person_delay import Delay, paired_outcomes, summarize


def location(source, network, seed, setting):
    if setting == "S0":
        return source / "independent" / network / f"{network}-independent-{seed}-D0"
    arm = "D0" if setting == "S1" else "D3"
    if network == "van-thanh-v2":
        return source / "s1-single" / network / f"{network}-s1-single-{seed}-{arm}"
    return source / "s1-fixture" / f"{network}-s1-fixture-{seed}-{arm}"


def load_setting(folder):
    checked = verify(folder)
    manifest = load(folder / "manifest.json")
    if checked["status"] != "PASS" or manifest["status"] != "completed":
        raise ValueError("historical_replay_not_verified")
    with (folder / "trips.csv").open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    rows_by_id = {row["trip_id"]: row for row in rows}
    if len(rows_by_id) != len(rows) or not rows:
        raise ValueError("invalid_historical_cohort")
    return manifest, rows_by_id


def num(value):
    return float(value) if value else None


def cohort_groups(rows, s2_rows):
    groups = {"all": list(rows)}
    for group, getter in (
        ("vehicle", lambda row: row["kind"]),
        ("schedule", lambda row: row["day_group"]),
        ("participation_s2", lambda row: s2_rows[row["trip_id"]]["participant"]),
    ):
        for key, row in rows.items():
            groups.setdefault(f"{group}/{getter(row)}", []).append(key)
    return groups


def delays(rows, reference, cutoff, occupancy, capacities, weights=None):
    result = {}
    for key, row in rows.items():
        kind = row["kind"]
        people = occupancy.get(kind)
        if people is not None and not 0 <= people <= capacities[kind]:
            raise ValueError("occupancy_assumption_outside_fixture")
        departed, arrival = num(row["departed_s"]), num(row["arrival_s"])
        if departed is not None and departed > cutoff:
            departed = None
        if departed is None or (arrival is not None and arrival > cutoff):
            arrival = None
        result[key] = Delay(
            kind,
            float(row["applied_departure_s"]),
            departed,
            arrival,
            cutoff,
            reference[key],
            people,
            "MISSING" if people is None else "SYNTHETIC_ASSUMPTION",
            weights.get(kind) if weights else None,
        )
    return result


def historic(source: Path, plan, capacity):
    entries, pairs, evidence = [], [], []
    settings = ("S0", "S1", "S2")
    spec = plan["historical"]
    for network in spec["networks"]:
        seed = spec["seed"]
        folders = {s: location(source, network, seed, s) for s in settings}
        loaded = {s: load_setting(folder) for s, folder in folders.items()}
        baseline_manifest, original = loaded["S0"]
        reference = {
            row["trip_id"]: row["freeflow_original_s"]
            for row in lines(folders["S0"] / "schedule-decisions.jsonl")
        }
        cutoff = min(m["cutoff_s"] for m, _ in loaded.values())
        cohort_hash = baseline_manifest["input_sha256"]["original.rou.xml"]
        for setting, (manifest, rows) in loaded.items():
            if (
                set(rows) != set(original)
                or set(rows) != set(reference)
                or manifest["input_sha256"]["original.rou.xml"] != cohort_hash
                or manifest["network_sha256"] != baseline_manifest["network_sha256"]
                or manifest["seed"] != seed
            ):
                raise ValueError("historical_cohort_or_network_mismatch")
            for trip_id, row in rows.items():
                if any(
                    row[field] != original[trip_id][field]
                    for field in ("kind", "origin", "destination", "original_s", "day_group")
                ):
                    raise ValueError("historical_cohort_attributes_mismatch")
                if (row["completed"] == "True") != (num(row["arrival_s"]) is not None):
                    raise ValueError("historical_completion_mismatch")
            evidence.append(
                {
                    "network": network,
                    "seed": seed,
                    "setting": setting,
                    "run_id": manifest["run_id"],
                    "source": folders[setting].relative_to(source).as_posix(),
                    "cutoff_s": cutoff,
                    "original_sha256": cohort_hash,
                    "network_sha256": manifest["network_sha256"],
                    "trips_sha256": manifest["streams"]["trips.csv"],
                    "schedule_decisions_sha256": manifest["streams"]["schedule-decisions.jsonl"],
                    "replay_status": "PASS",
                }
            )
        groups = cohort_groups(original, loaded["S2"][1])
        costs = {
            s: {i: num(row["generalized_lower_bound_s"]) for i, row in rows.items()}
            for s, (_, rows) in loaded.items()
        }
        for assumption, occupancy in spec["occupancy_assumptions"].items():
            weights = spec["experimental_person_weights"] if assumption == "base" else None
            prepared = {
                s: delays(rows, reference, cutoff, occupancy, capacity, weights)
                for s, (_, rows) in loaded.items()
            }
            for group, members in sorted(groups.items()):
                selected = {s: {i: prepared[s][i] for i in members} for s in settings}
                base = {
                    "network": network,
                    "seed": seed,
                    "group": group,
                    "occupancy_assumption": assumption,
                    "cutoff_s": cutoff,
                }
                for setting in settings:
                    entries.append(
                        {**base, "setting": setting, **summarize(list(selected[setting].values()))}
                    )
                if assumption == "base":
                    for setting, anchor in (("S2", "S1"), ("S2", "S0"), ("S1", "S0")):
                        pairs.append(
                            {
                                **base,
                                "contrast": f"{setting}-{anchor}",
                                **paired_outcomes(
                                    selected[anchor],
                                    selected[setting],
                                    {i: costs[anchor][i] for i in members},
                                    {i: costs[setting][i] for i in members},
                                ),
                            }
                        )
    return entries, pairs, evidence
