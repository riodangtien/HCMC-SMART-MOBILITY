"""Build a metadata-only catalog from checksummed, local research artifacts."""

import csv
import hashlib
import json

from services.ai_engine.advanced_inference import verify_registry
from services.unified.common import (
    FORECAST_DATA,
    FORECAST_MODELS,
    PLAN,
    REPORT_METRICS,
    read,
    sha256,
    verify_files,
)


def fingerprint(value):
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def registry(prior, classifier):
    protocol = read(PLAN)
    old = verify_registry(FORECAST_MODELS, protocol["pinned_forecast_registry"])
    verify_files(FORECAST_MODELS, old["artifact_manifest"])
    metadata = FORECAST_DATA / "dataset.json"
    if sha256(metadata) != old["dataset_metadata_sha256"]:
        raise ValueError("FORECAST_DATASET_METADATA_HASH_MISMATCH")
    dataset = read(metadata)
    verify_files(FORECAST_DATA, dataset["file_sha256"])
    if (
        dataset["dataset_version"] != old["data_version"]
        or dataset["network_sha256"] != old["graph_sha256"]
    ):
        raise ValueError("FORECAST_DATA_INCOMPATIBLE")
    sets = read(FORECAST_DATA / "split.json")["run_sets"]
    split = {
        name: {"runs": len(items), "lineage_sha256": fingerprint(items)}
        for name, items in sets.items()
    }
    scores = []
    score_hashes = {}
    for filename in (
        "full-network-metrics.csv",
        "common-eight-metrics.csv",
        "ablation-metrics.csv",
    ):
        path = REPORT_METRICS / filename
        score_hashes[filename] = sha256(path)
        with path.open(encoding="utf-8", newline="") as f:
            scores.extend(
                row | {"evaluation_scope": filename}
                for row in csv.DictReader(f)
                if row["slice"] == "aggregate"
            )
    entries = []
    model_ids = (
        "persistence",
        "historical-median",
        "ridge",
        "random-forest",
        "hist-gradient-boosting",
        "histgb-no-neighbors",
    )
    for name in (*model_ids, "arima", "lstm", "stgcn"):
        prefix = "artifacts/" + name + "/"
        if name in model_ids:
            artifacts = {k: v for k, v in old["artifact_manifest"].items() if k.startswith(prefix)}
            model_meta = read(FORECAST_MODELS / prefix / "300/metadata.json")
        else:
            variants = (f"artifacts/{name}.", f"artifacts/{name}-")
            artifacts = {
                k: v for k, v in old["artifact_manifest"].items() if k.startswith(variants)
            }
            model_meta = read(FORECAST_MODELS / f"artifacts/{name}.json")
        label = [row for row in scores if row["model_id"] == name]
        split_metrics = {
            s: [row for row in label if row["split"] == s] for s in ("test", "validation", "train")
        }
        entries.append(
            {
                "model_id": name,
                "version": model_meta.get("model_version") or old["model_version"],
                "task_type": "EDGE_SPEED_FORECAST",
                "output_unit": "m/s",
                "horizons_s": [300, 900],
                "network_sha256": old["graph_sha256"],
                "scope": "Văn Thánh V2 provisional simulation"
                if name != "arima"
                else "Văn Thánh V2 selected eight edges only",
                "dataset_version": old["data_version"],
                "dataset_sha256": dataset["file_sha256"]["features.parquet"],
                "split_lineage": split,
                "feature_spec": model_meta.get("feature_columns") or model_meta.get("config"),
                "metrics": split_metrics,
                "metric_files_sha256": {
                    row["evaluation_scope"]: score_hashes[row["evaluation_scope"]] for row in label
                },
                "validation_selection_scores": old["validation_scores"].get(name)
                if isinstance(old["validation_scores"], dict)
                else None,
                "hyperparameters": model_meta.get("hyperparameters") or model_meta.get("config"),
                "artifact_sha256": artifacts,
                "source": "03C frozen selection",
                "status": "PINNED_SIMULATION_INFERENCE"
                if name == old["model_id"]
                else "ARCHIVED_COMPARATOR",
                "runtime": {k: v for k, v in model_meta.items() if k.endswith("_version")},
                "limits": [
                    "Only original graph and supported simulated feature windows",
                    "No field or safety certification",
                ],
            }
        )
    e3 = prior / "PHASE_03E3/work"
    for key in ("A-shape", "B-shape", "C-shape", "C-magnitude"):
        path = e3 / "models" / key
        item = read(path / "registry.json")
        verify_files(path, item["file_sha256"])
        data = read(e3 / "datasets" / f"{item['family']}-dataset.json")
        verify_files(e3 / "datasets", {data["features_file"]: item["dataset_sha256"]})
        geo = data.get("geo_sources_sha256", {})
        with (e3 / "datasets" / data["features_file"]).open(encoding="utf-8", newline="") as f:
            partitions = {name: set() for name in ("train", "validation", "evaluation")}
            for row in csv.DictReader(f):
                partitions[row["split"]].add(row["run_id"])
        lineage = {
            name: {"runs": len(runs), "lineage_sha256": fingerprint(sorted(runs))}
            for name, runs in partitions.items()
        }
        entries.append(
            {
                "model_id": item["model_id"],
                "version": sha256(path / "registry.json"),
                "task_type": "DESCRIPTIVE_CLUSTERING",
                "output_unit": "categorical",
                "horizons_s": [],
                "network_sha256": geo.get("network.net.xml"),
                "scope": item["network_version"],
                "dataset_version": item["dataset_id"],
                "dataset_sha256": item["dataset_sha256"],
                "split_lineage": lineage,
                "feature_spec": item["feature_schema"],
                "hyperparameters": item["hyperparameters"],
                "metrics": read(path / "metrics.json"),
                "artifact_sha256": item["file_sha256"],
                "runtime": item["software"],
                "source": "03E.3",
                "status": "DESCRIPTIVE_ONLY",
                "limits": ["No classification label, access decision or individual score"],
            }
        )
    item = read(classifier / "candidate-metadata.json")
    verify_files(classifier, {"candidate.joblib": item["artifact_sha256"]})
    entries.append(
        {
            "model_id": item["model_id"],
            "version": sha256(classifier / "candidate-metadata.json"),
            "task_type": item["task_type"],
            "output_unit": "categorical",
            "horizons_s": [item["horizon_s"]],
            "network_sha256": item["network_sha256"],
            "scope": "simulated three-speed-state target",
            "dataset_version": item["dataset_version"],
            "dataset_sha256": dataset["file_sha256"]["features.parquet"],
            "split_lineage": split,
            "feature_spec": item["feature_columns"],
            "runtime": item["runtime"],
            "source": "03G",
            "status": "CANDIDATE_ONLY",
            "limits": item["limits"],
            "hyperparameters": item["hyperparameters"],
            "metrics": {
                "file_sha256": sha256(classifier / "classification-metrics.json"),
                "test": read(classifier / "classification-metrics.json")["metrics"][
                    item["algorithm"]
                ],
                "validation": read(classifier / "validation-lock.json")["selection_metrics"][
                    item["algorithm"]
                ],
            },
            "artifact_sha256": {"candidate.joblib": item["artifact_sha256"]},
        }
    )
    result = {"schema_version": 1, "pinned_registry_id": old["registry_id"], "entries": entries}
    return result | {"index_sha256": fingerprint(result)}
