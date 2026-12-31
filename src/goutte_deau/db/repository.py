"""Accès aux données nettoyées stockées en SQLite."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

import pandas as pd

from goutte_deau.db.schema import connect, init_db


def upsert_observations(db_path: Path, df: pd.DataFrame, region: str, source: str) -> int:
    """Insère ou met à jour les observations nettoyées. Retourne le nombre de lignes."""
    if df.empty:
        return 0
    init_db(db_path)
    now = datetime.now(UTC).isoformat()
    rows = []
    for _, row in df.iterrows():
        rows.append(
            (
                str(row["obs_date"]),
                region,
                source,
                _nullable(row.get("temp_mean_c")),
                _nullable(row.get("humidity_mean_pct")),
                _nullable(row.get("pressure_mean_hpa")),
                _nullable(row.get("wind_max_kmh")),
                _nullable(row.get("cloud_cover_pct")),
                float(row["precip_mm"]),
                int(row["rainy"]),
                now,
            )
        )
    sql = """
    INSERT INTO observations (
        obs_date, region, source, temp_mean_c, humidity_mean_pct,
        pressure_mean_hpa, wind_max_kmh, cloud_cover_pct, precip_mm, rainy, collected_at
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ON CONFLICT(obs_date, region, source) DO UPDATE SET
        temp_mean_c = excluded.temp_mean_c,
        humidity_mean_pct = excluded.humidity_mean_pct,
        pressure_mean_hpa = excluded.pressure_mean_hpa,
        wind_max_kmh = excluded.wind_max_kmh,
        cloud_cover_pct = excluded.cloud_cover_pct,
        precip_mm = excluded.precip_mm,
        rainy = excluded.rainy,
        collected_at = excluded.collected_at
    """
    with connect(db_path) as conn:
        conn.executemany(sql, rows)
        conn.execute(
            "INSERT INTO meta(key, value) VALUES(?, ?) "
            "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
            ("last_collect_at", now),
        )
        conn.commit()
    return len(rows)


def load_observations(db_path: Path, region: str | None = None) -> pd.DataFrame:
    """Charge les observations nettoyées, éventuellement filtrées par région."""
    init_db(db_path)
    query = "SELECT * FROM observations"
    params: tuple = ()
    if region:
        query += " WHERE region = ?"
        params = (region,)
    query += " ORDER BY obs_date ASC"
    with connect(db_path) as conn:
        df = pd.read_sql_query(query, conn, params=params)
    if not df.empty:
        df["obs_date"] = pd.to_datetime(df["obs_date"]).dt.date.astype(str)
    return df


def count_observations(db_path: Path) -> int:
    """Nombre total d'observations en base."""
    init_db(db_path)
    with connect(db_path) as conn:
        row = conn.execute("SELECT COUNT(*) AS n FROM observations").fetchone()
    return int(row["n"]) if row else 0


def set_meta(db_path: Path, key: str, value: str) -> None:
    """Enregistre une métadonnée clé/valeur."""
    init_db(db_path)
    with connect(db_path) as conn:
        conn.execute(
            "INSERT INTO meta(key, value) VALUES(?, ?) "
            "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
            (key, value),
        )
        conn.commit()


def _nullable(value: object) -> float | None:
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None
