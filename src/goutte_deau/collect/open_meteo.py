"""Collecteur Open-Meteo Archive (source publique équivalente SYNOP)."""

from __future__ import annotations

from datetime import date, timedelta

import httpx
import pandas as pd

OPEN_METEO_ARCHIVE_URL = "https://archive-api.open-meteo.com/v1/archive"

DAILY_VARS = (
    "precipitation_sum",
    "temperature_2m_mean",
    "relative_humidity_2m_mean",
    "pressure_msl_mean",
    "windspeed_10m_max",
    "cloudcover_mean",
)


def fetch_open_meteo(
    latitude: float,
    longitude: float,
    start: date,
    end: date,
    timezone: str = "Europe/Paris",
    client: httpx.Client | None = None,
) -> pd.DataFrame:
    """
    Récupère les observations quotidiennes Open-Meteo pour un point géographique.

    Open-Meteo agrège des réanalyses / observations (dont données Météo-France
    via le réseau européen) — source ouverte sans token, adaptée au MVP.
    """
    if end < start:
        raise ValueError("La date de fin doit être postérieure à la date de début.")

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "start_date": start.isoformat(),
        "end_date": end.isoformat(),
        "daily": ",".join(DAILY_VARS),
        "timezone": timezone,
    }

    owns_client = client is None
    client = client or httpx.Client(timeout=60.0)
    try:
        # Open-Meteo limite parfois les plages très longues : découpage annuel
        frames: list[pd.DataFrame] = []
        cursor = start
        while cursor <= end:
            chunk_end = min(date(cursor.year, 12, 31), end)
            chunk_params = {
                **params,
                "start_date": cursor.isoformat(),
                "end_date": chunk_end.isoformat(),
            }
            response = client.get(OPEN_METEO_ARCHIVE_URL, params=chunk_params)
            response.raise_for_status()
            payload = response.json()
            frames.append(_payload_to_frame(payload))
            cursor = chunk_end + timedelta(days=1)
        if not frames:
            return pd.DataFrame()
        return pd.concat(frames, ignore_index=True).drop_duplicates(subset=["obs_date"])
    finally:
        if owns_client:
            client.close()


def default_history_window(years: int = 5) -> tuple[date, date]:
    """Fenêtre glissante : aujourd'hui - years → hier (archive complète)."""
    end = date.today() - timedelta(days=1)
    start = date(end.year - years, end.month, end.day)
    return start, end


def _payload_to_frame(payload: dict) -> pd.DataFrame:
    daily = payload.get("daily") or {}
    times = daily.get("time") or []
    if not times:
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
    return pd.DataFrame(
        {
            "obs_date": times,
            "temp_mean_c": daily.get("temperature_2m_mean"),
            "humidity_mean_pct": daily.get("relative_humidity_2m_mean"),
            "pressure_mean_hpa": daily.get("pressure_msl_mean"),
            "wind_max_kmh": daily.get("windspeed_10m_max"),
            "cloud_cover_pct": daily.get("cloudcover_mean"),
            "precip_mm": daily.get("precipitation_sum"),
        }
    )
