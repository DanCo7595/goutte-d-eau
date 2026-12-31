"""Schéma SQLite : observations météo nettoyées (région unique)."""

from __future__ import annotations

import sqlite3
from pathlib import Path

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS observations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    obs_date TEXT NOT NULL,
    region TEXT NOT NULL,
    source TEXT NOT NULL,
    temp_mean_c REAL,
    humidity_mean_pct REAL,
    pressure_mean_hpa REAL,
    wind_max_kmh REAL,
    cloud_cover_pct REAL,
    precip_mm REAL NOT NULL,
    rainy INTEGER NOT NULL CHECK (rainy IN (0, 1)),
    collected_at TEXT NOT NULL,
    UNIQUE (obs_date, region, source)
);

CREATE INDEX IF NOT EXISTS idx_observations_date ON observations (obs_date);
CREATE INDEX IF NOT EXISTS idx_observations_region ON observations (region);
CREATE INDEX IF NOT EXISTS idx_observations_rainy ON observations (rainy);

CREATE TABLE IF NOT EXISTS meta (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);
"""


def connect(db_path: Path) -> sqlite3.Connection:
    """Ouvre une connexion SQLite et active les clés étrangères."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(db_path: Path) -> None:
    """Crée les tables et index s'ils n'existent pas."""
    with connect(db_path) as conn:
        conn.executescript(SCHEMA_SQL)
        conn.commit()
