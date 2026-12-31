"""Orchestration de la collecte selon la source configurée."""

from __future__ import annotations

import logging

import pandas as pd

from goutte_deau.clean.cleaning import clean_observations
from goutte_deau.collect.infoclimat import fetch_infoclimat
from goutte_deau.collect.open_meteo import default_history_window, fetch_open_meteo
from goutte_deau.config import Settings, get_settings
from goutte_deau.db.repository import upsert_observations
from goutte_deau.db.schema import init_db

logger = logging.getLogger(__name__)


def collect_and_store(settings: Settings | None = None) -> dict:
    """
    Collecte les données brutes, nettoie, et persiste dans SQLite.

    Retourne un résumé (source, région, lignes, fenêtre).
    """
    settings = settings or get_settings()
    start, end = default_history_window(settings.history_years)
    init_db(settings.database_path)

    source = settings.data_source.strip().lower()
    logger.info(
        "Collecte %s pour %s (%s, %s) du %s au %s",
        source,
        settings.region_name,
        settings.region_lat,
        settings.region_lon,
        start,
        end,
    )

    if source == "infoclimat":
        raw = fetch_infoclimat(
            api_base=settings.infoclimat_api_base,
            token=settings.infoclimat_token,
            station_id=settings.infoclimat_station_id,
            start=start,
            end=end,
        )
        source_label = "infoclimat"
    elif source == "open_meteo":
        raw = fetch_open_meteo(
            latitude=settings.region_lat,
            longitude=settings.region_lon,
            start=start,
            end=end,
            timezone=settings.region_tz,
        )
        source_label = "open_meteo"
    else:
        raise ValueError(
            f"DATA_SOURCE inconnu : {settings.data_source!r}. "
            "Valeurs acceptées : open_meteo, infoclimat."
        )

    cleaned = clean_observations(raw, rain_threshold_mm=settings.rain_threshold_mm)
    n = upsert_observations(
        settings.database_path,
        cleaned,
        region=settings.region_name,
        source=source_label,
    )

    return {
        "source": source_label,
        "region": settings.region_name,
        "latitude": settings.region_lat,
        "longitude": settings.region_lon,
        "start": start.isoformat(),
        "end": end.isoformat(),
        "rows_raw": int(len(raw)),
        "rows_stored": int(n),
        "rainy_days": int(cleaned["rainy"].sum()) if not cleaned.empty else 0,
        "database": str(settings.database_path),
    }


def preview_raw_schema() -> pd.DataFrame:
    """Schéma attendu du DataFrame brut (utile pour la documentation / tests)."""
    return pd.DataFrame(
        columns=[
            "obs_date",
            "temp_mean_c",
            "humidity_mean_pct",
            "pressure_mean_hpa",
            "wind_max_kmh",
            "cloud_cover_pct",
            "precip_mm",
        ]
    )
