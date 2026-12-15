from services.backend import config
from services.backend.config import Settings


def test_historical_env_overrides_all_historical_paths(monkeypatch, tmp_path):
    monkeypatch.setenv("HCMC_HISTORICAL_OUTPUTS", str(tmp_path))
    monkeypatch.delenv("HCMC_FIXTURE_NETWORK", raising=False)
    monkeypatch.delenv("HCMC_DEPARTURE_REFERENCE", raising=False)
    settings = Settings.load()
    assert settings.archive == tmp_path.resolve()
    assert settings.fixture == tmp_path.resolve() / config.FIXTURE_SUBPATH
    assert settings.reference == tmp_path.resolve() / config.REFERENCE_SUBPATH


def test_specific_path_env_wins_over_historical(monkeypatch, tmp_path):
    monkeypatch.setenv("HCMC_HISTORICAL_OUTPUTS", str(tmp_path / "hist"))
    monkeypatch.setenv("HCMC_FIXTURE_NETWORK", str(tmp_path / "net"))
    assert Settings.load().fixture == (tmp_path / "net").resolve()


def test_historical_root_prefers_in_repo_then_legacy(monkeypatch, tmp_path):
    monkeypatch.delenv("HCMC_HISTORICAL_OUTPUTS", raising=False)
    in_repo, legacy = tmp_path / "in-repo", tmp_path / "legacy"
    monkeypatch.setattr(config, "IN_REPO_HISTORICAL", in_repo)
    monkeypatch.setattr(config, "LEGACY_HISTORICAL", legacy)
    assert config.historical_root() == in_repo.resolve()
    legacy.mkdir()
    assert config.historical_root() == legacy.resolve()
    in_repo.mkdir()
    assert config.historical_root() == in_repo.resolve()
