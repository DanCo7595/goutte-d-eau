"""Tests modèle : entraînement, split temporel, prédiction."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from goutte_deau.clean.cleaning import clean_observations
from goutte_deau.config import Settings
from goutte_deau.db.repository import upsert_observations
from goutte_deau.model.evaluate import temporal_split
from goutte_deau.model.features import build_feature_matrix
from goutte_deau.model.predict import predict_rain_risk
from goutte_deau.model.train import build_pipeline, train_model


def _synthetic_obs(n: int = 400) -> pd.DataFrame:
    rng = np.random.default_rng(42)
    dates = pd.date_range("2020-01-01", periods=n, freq="D")
    humidity = rng.uniform(40, 95, size=n)
    cloud = rng.uniform(10, 100, size=n)
    # Corrélation artificielle humidité/nuages -> pluie
    precip = np.where(
        (humidity > 75) & (cloud > 60), rng.uniform(1.5, 12, n), rng.uniform(0, 0.8, n)
    )
    return pd.DataFrame(
        {
            "obs_date": dates.strftime("%Y-%m-%d"),
            "temp_mean_c": rng.normal(14, 6, n),
            "humidity_mean_pct": humidity,
            "pressure_mean_hpa": rng.normal(1015, 8, n),
            "wind_max_kmh": rng.uniform(5, 40, n),
            "cloud_cover_pct": cloud,
            "precip_mm": precip,
        }
    )


@pytest.fixture()
def trained_env(tmp_path: Path) -> Settings:
    db = tmp_path / "goutte.db"
    model = tmp_path / "model.joblib"
    metrics = tmp_path / "metrics.json"
    cleaned = clean_observations(_synthetic_obs())
    upsert_observations(db, cleaned, region="Occitanie", source="test")
    settings = Settings(
        _env_file=None,
        DATA_SOURCE="open_meteo",
        REGION_NAME="Occitanie",
        DATABASE_PATH=db,
        MODEL_PATH=model,
        METRICS_PATH=metrics,
        RAIN_THRESHOLD_MM=1.0,
    )
    train_model(settings)
    return settings


def test_temporal_split_order():
    X = pd.DataFrame({"a": range(100)}, index=[f"2020-01-{i:02d}" for i in range(1, 101)])
    # indices fake ok for ordering test – use RangeIndex via reindex
    X.index = pd.RangeIndex(100)
    y = pd.Series([i % 2 for i in range(100)])
    X_train, X_test, y_train, y_test = temporal_split(X, y, test_ratio=0.2)
    assert len(X_train) == 80
    assert len(X_test) == 20
    assert X_train.index.max() < X_test.index.min()


def test_train_and_predict(trained_env: Settings):
    assert trained_env.model_path.exists()
    metrics = __import__("json").loads(trained_env.metrics_path.read_text(encoding="utf-8"))
    assert "test" in metrics
    assert "f1" in metrics["test"]
    assert "baseline_climatology" in metrics

    result = predict_rain_risk("2020-06-15", settings=trained_env)
    assert 0.0 <= result["rain_probability"] <= 1.0
    assert result["risk_level"] in {"faible", "modéré", "élevé", "très élevé"}
    assert result["region"] == "Occitanie"


def test_build_pipeline_is_lightweight():
    pipe = build_pipeline()
    assert pipe.named_steps["clf"].__class__.__name__ == "GradientBoostingClassifier"
    assert pipe.named_steps["clf"].n_estimators <= 100


def test_feature_matrix_columns(trained_env: Settings):
    from goutte_deau.db.repository import load_observations

    df = load_observations(trained_env.database_path, region="Occitanie")
    X, y = build_feature_matrix(df, trained_env)
    assert list(X.columns) == list(trained_env.feature_columns)
    assert y is not None
    assert len(X) == len(y)
