import json
import shutil
import subprocess
from importlib.metadata import version

import geopandas as gpd
import pandas as pd
import pytest

from scripts.compare_runs import compare
from scripts.run_smoke import ROOT, run, sumo_binary

pytestmark = pytest.mark.simulation


def test_sumo_binaries():
    # Resolve like the simulation code does (eclipse-sumo package bin, *_BINARY, SUMO_HOME,
    # then PATH) so the test does not depend on an activated environment.
    for name in ("sumo", "sumo-gui", "netconvert"):
        executable = shutil.which(sumo_binary(name))
        assert executable, f"{name} not found in the eclipse-sumo package, SUMO_HOME or PATH"
        report = subprocess.run(
            [executable, "--version"], capture_output=True, text=True, check=True, timeout=15
        )
        if name == "sumo-gui":
            assert version("eclipse-sumo") == "1.29.0"
        else:
            assert "1.29.0" in report.stdout


def test_geojson_and_crs():
    source = ROOT / "datasets/synthetic/smoke.geojson"
    data = gpd.read_file(source)
    assert data.crs.to_epsg() == 4326
    assert data.geometry.is_valid.all()
    assert data.to_crs(32631).length.iloc[0] > 0
    assert data.at[0, "data_class"] == "synthetic"


def test_repeatability_and_export(tmp_path):
    first, second = results = [run(tmp_path, f"repeat-{index}", seed=42) for index in (1, 2)]
    assert first["config_sha256"] == second["config_sha256"]
    assert first["kpi"] == second["kpi"]
    assert set(compare(first, second)["delta_candidate_minus_reference"].values()) == {0}
    with pytest.raises(ValueError, match="seed differs"):
        compare(first, {**second, "seed": 43})
    assert first["observed_vehicles"] == first["kpi"]["completed_vehicles"] == 8
    assert first["traffic_lights"] == ["center"]
    assert first["steps"] > 1
    for entry in results:
        directory = tmp_path / entry["run_id"]
        expected = pd.DataFrame([entry["kpi"]])
        pd.testing.assert_frame_equal(pd.read_csv(directory / "kpi.csv"), expected)
        pd.testing.assert_frame_equal(pd.read_parquet(directory / "kpi.parquet"), expected)
        assert json.loads((directory / "kpi.json").read_text()) == entry["kpi"]
        assert json.loads((directory / "manifest.json").read_text()) == entry
    with pytest.raises(FileExistsError):
        run(tmp_path, first["run_id"], seed=42)


def test_failed_run_writes_evidence(tmp_path):
    with pytest.raises(RuntimeError, match="did not finish"):
        run(tmp_path, "step-budget", seed=42, max_steps=2)
    manifest = json.loads((tmp_path / "step-budget/manifest.json").read_text())
    assert manifest["status"] == "failed"
    assert manifest["errors"] and manifest["steps"] == 2 and manifest["kpi"] is None
