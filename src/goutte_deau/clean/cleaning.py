"""Nettoyage et préparation des observations quotidiennes."""

from __future__ import annotations

import numpy as np
import pandas as pd

REQUIRED_COLUMNS = (
    "obs_date",
    "temp_mean_c",
    "humidity_mean_pct",
    "pressure_mean_hpa",
    "wind_max_kmh",
    "cloud_cover_pct",
    "precip_mm",
)


def clean_observations(raw: pd.DataFrame, rain_threshold_mm: float = 1.0) -> pd.DataFrame:
    """
    Nettoie un DataFrame brut et produit le schéma cible SQLite.

    Étapes :
    - sélection des colonnes utiles uniquement (éco-responsabilité) ;
    - conversion de types et dates ;
    - suppression des doublons et lignes sans précipitation ;
    - imputation médiane des rares manquants sur les prédicteurs ;
    - bornage physique raisonnable ;
    - création de la cible binaire ``rainy``.
    """
    if raw.empty:
        return pd.DataFrame(columns=[*REQUIRED_COLUMNS, "rainy"])

    missing = [c for c in REQUIRED_COLUMNS if c not in raw.columns]
    if missing:
        raise ValueError(f"Colonnes manquantes dans le jeu brut : {missing}")

    df = raw.loc[:, list(REQUIRED_COLUMNS)].copy()
    df["obs_date"] = pd.to_datetime(df["obs_date"], errors="coerce").dt.date
    df = df.dropna(subset=["obs_date", "precip_mm"])
    df = df.drop_duplicates(subset=["obs_date"], keep="last")
    df = df.sort_values("obs_date").reset_index(drop=True)

    numeric_cols = [c for c in REQUIRED_COLUMNS if c != "obs_date"]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Bornes physiques simples
    df["humidity_mean_pct"] = df["humidity_mean_pct"].clip(0, 100)
    df["cloud_cover_pct"] = df["cloud_cover_pct"].clip(0, 100)
    df["wind_max_kmh"] = df["wind_max_kmh"].clip(lower=0)
    df["precip_mm"] = df["precip_mm"].clip(lower=0)
    df["pressure_mean_hpa"] = df["pressure_mean_hpa"].clip(950, 1050)
    df["temp_mean_c"] = df["temp_mean_c"].clip(-30, 50)

    for col in numeric_cols:
        if col == "precip_mm":
            continue
        if df[col].isna().any():
            df[col] = df[col].fillna(df[col].median())

    df["rainy"] = (df["precip_mm"] >= rain_threshold_mm).astype(int)
    df["obs_date"] = df["obs_date"].astype(str)
    return df.reset_index(drop=True)


def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Ajoute des features légères dérivées (lags, saisonnalité).

    Ne conserve aucune information superflue : uniquement ce qui sert au modèle.
    """
    if df.empty:
        return df.copy()

    out = df.copy()
    out["obs_date"] = pd.to_datetime(out["obs_date"])
    out = out.sort_values("obs_date").reset_index(drop=True)

    out["precip_lag1_mm"] = out["precip_mm"].shift(1)
    out["precip_lag3_mm"] = out["precip_mm"].rolling(3, min_periods=1).mean().shift(1)
    out["temp_lag1_c"] = out["temp_mean_c"].shift(1)
    out["humidity_lag1_pct"] = out["humidity_mean_pct"].shift(1)

    doy = out["obs_date"].dt.day_of_year
    out["doy_sin"] = np.sin(2 * np.pi * doy / 365.25)
    out["doy_cos"] = np.cos(2 * np.pi * doy / 365.25)
    out["month"] = out["obs_date"].dt.month.astype(float)

    # Première ligne : lags manquants -> médiane
    for col in ("precip_lag1_mm", "precip_lag3_mm", "temp_lag1_c", "humidity_lag1_pct"):
        out[col] = out[col].fillna(out[col].median())

    out["obs_date"] = out["obs_date"].dt.strftime("%Y-%m-%d")
    return out
