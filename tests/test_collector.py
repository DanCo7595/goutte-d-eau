"""Tests du collecteur (Open-Meteo mocké)."""

from __future__ import annotations

from datetime import date
from pathlib import Path

import httpx
import pandas as pd

from goutte_deau.clean.cleaning import clean_observations
from goutte_deau.collect.open_meteo import fetch_open_meteo
from goutte_deau.config import Settings
from goutte_deau.db.repository import count_observations, load_observations, upsert_observations
from goutte_deau.db.schema import init_db


def test_fetch_open_meteo_parses_payload(monkeypatch):
    payload = {
        "daily": {
            "time": ["2024-03-01", "2024-03-02"],
            "temperature_2m_mean": [12.0, 13.0],
            "relative_humidity_2m_mean": [70, 75],
            "pressure_msl_mean": [1015.0, 1014.0],
            "windspeed_10m_max": [20.0, 18.0],
            "cloudcover_mean": [40, 60],
            "precipitation_sum": [0.0, 3.2],
        }
    }

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json=payload)

    transport = httpx.MockTransport(handler)
    with httpx.Client(transport=transport) as client:
        df = fetch_open_meteo(
            43.6,
            1.44,
            date(2024, 3, 1),
            date(2024, 3, 2),
            client=client,
        )
    assert len(df) == 2
    assert list(df.columns) == [
        "obs_date",
        "temp_mean_c",
        "humidity_mean_pct",
        "pressure_mean_hpa",
        "wind_max_kmh",
        "cloud_cover_pct",
        "precip_mm",
    ]


def test_sqlite_upsert_and_load(tmp_path: Path):
    db = tmp_path / "test.db"
    init_db(db)
    raw = pd.DataFrame(
        {
            "obs_date": ["2024-01-01", "2024-01-02"],
            "temp_mean_c": [10.0, 11.0],
            "humidity_mean_pct": [70, 80],
            "pressure_mean_hpa": [1012, 1010],
            "wind_max_kmh": [12, 15],
            "cloud_cover_pct": [50, 90],
            "precip_mm": [0.0, 4.0],
        }
    )
    cleaned = clean_observations(raw)
    n = upsert_observations(db, cleaned, region="Occitanie", source="open_meteo")
    assert n == 2
    assert count_observations(db) == 2
    loaded = load_observations(db, region="Occitanie")
    assert len(loaded) == 2
    assert set(loaded["rainy"]) == {0, 1}

    # upsert idempotent
    upsert_observations(db, cleaned, region="Occitanie", source="open_meteo")
    assert count_observations(db) == 2


def test_settings_defaults():
    s = Settings(
        _env_file=None,
        DATA_SOURCE="open_meteo",
        REGION_NAME="Occitanie",
    )
    assert s.data_source == "open_meteo"
    assert "temp_mean_c" in s.feature_columns
