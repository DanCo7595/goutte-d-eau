"""Tests de nettoyage et d'ingénierie de features."""

from __future__ import annotations

import pandas as pd
import pytest

from goutte_deau.clean.cleaning import clean_observations, engineer_features


def _raw_frame() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "obs_date": ["2024-01-01", "2024-01-02", "2024-01-02", "2024-01-03"],
            "temp_mean_c": [10.0, 12.0, 12.5, None],
            "humidity_mean_pct": [80, 120, 70, 65],  # 120 -> clip 100
            "pressure_mean_hpa": [1012, 1010, 1011, 1013],
            "wind_max_kmh": [15, 20, 18, 10],
            "cloud_cover_pct": [50, 90, 80, 40],
            "precip_mm": [0.0, 2.5, 2.5, 0.2],
        }
    )


def test_clean_dedup_and_rainy_flag():
    cleaned = clean_observations(_raw_frame(), rain_threshold_mm=1.0)
    assert len(cleaned) == 3
    assert cleaned.loc[cleaned["obs_date"] == "2024-01-02", "rainy"].iloc[0] == 1
    assert cleaned.loc[cleaned["obs_date"] == "2024-01-01", "rainy"].iloc[0] == 0
    # humidité bornée
    assert cleaned["humidity_mean_pct"].max() <= 100
    # imputation du manquant température
    assert cleaned["temp_mean_c"].isna().sum() == 0


def test_engineer_features_adds_lags_and_seasonality():
    cleaned = clean_observations(_raw_frame())
    featured = engineer_features(cleaned)
    for col in (
        "precip_lag1_mm",
        "precip_lag3_mm",
        "temp_lag1_c",
        "humidity_lag1_pct",
        "doy_sin",
        "doy_cos",
        "month",
    ):
        assert col in featured.columns
        assert featured[col].isna().sum() == 0


def test_clean_requires_columns():
    with pytest.raises(ValueError, match="Colonnes manquantes"):
        clean_observations(pd.DataFrame({"obs_date": ["2024-01-01"]}))
