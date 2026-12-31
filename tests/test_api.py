"""Tests de l'API FastAPI."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient

from goutte_deau.api.main import app
from goutte_deau.clean.cleaning import clean_observations
from goutte_deau.config import Settings
from goutte_deau.db.repository import upsert_observations
from goutte_deau.model.train import train_model


def _seed(tmp_path: Path) -> Settings:
    rng = np.random.default_rng(0)
    n = 365
    dates = pd.date_range("2021-01-01", periods=n, freq="D")
    humidity = rng.uniform(40, 95, n)
    cloud = rng.uniform(10, 100, n)
    precip = np.where(
        (humidity > 70) & (cloud > 55), rng.uniform(1.2, 10, n), rng.uniform(0, 0.6, n)
    )
    raw = pd.DataFrame(
        {
            "obs_date": dates.strftime("%Y-%m-%d"),
            "temp_mean_c": rng.normal(13, 5, n),
            "humidity_mean_pct": humidity,
            "pressure_mean_hpa": rng.normal(1014, 7, n),
            "wind_max_kmh": rng.uniform(5, 35, n),
            "cloud_cover_pct": cloud,
            "precip_mm": precip,
        }
    )
    db = tmp_path / "api.db"
    model = tmp_path / "api_model.joblib"
    metrics = tmp_path / "api_metrics.json"
    upsert_observations(db, clean_observations(raw), region="Occitanie", source="test")
    settings = Settings(
        _env_file=None,
        REGION_NAME="Occitanie",
        DATABASE_PATH=db,
        MODEL_PATH=model,
        METRICS_PATH=metrics,
    )
    train_model(settings)
    return settings


@pytest.fixture()
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    settings = _seed(tmp_path)

    def _settings() -> Settings:
        return settings

    monkeypatch.setattr("goutte_deau.api.main.get_settings", _settings)
    monkeypatch.setattr("goutte_deau.model.predict.get_settings", _settings)
    monkeypatch.setattr("goutte_deau.config.get_settings", _settings)
    return TestClient(app)


def test_health(client: TestClient):
    r = client.get("/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] in {"ok", "degraded"}
    assert body["model_loaded"] is True
    assert body["observations"] > 0


def test_predict_ok(client: TestClient):
    r = client.get("/predict", params={"date": "2021-06-01"})
    assert r.status_code == 200
    body = r.json()
    assert body["date"] == "2021-06-01"
    assert 0.0 <= body["rain_probability"] <= 1.0
    assert body["risk_level"] in {"faible", "modéré", "élevé", "très élevé"}


def test_predict_invalid_date(client: TestClient):
    r = client.get("/predict", params={"date": "2021-13-40"})
    assert r.status_code == 422


def test_root(client: TestClient):
    r = client.get("/")
    assert r.status_code == 200
    assert "predict" in r.json()
