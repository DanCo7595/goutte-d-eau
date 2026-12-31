"""Construction de la matrice de features pour l'entraînement et l'inférence."""

from __future__ import annotations

import pandas as pd

from goutte_deau.clean.cleaning import engineer_features
from goutte_deau.config import Settings, get_settings


def build_feature_matrix(
    observations: pd.DataFrame,
    settings: Settings | None = None,
) -> tuple[pd.DataFrame, pd.Series | None]:
    """
    À partir des observations nettoyées, produit X et y.

    y est None si la colonne rainy est absente (inférence pure).
    """
    settings = settings or get_settings()
    featured = engineer_features(observations)
    feature_cols = list(settings.feature_columns)
    missing = [c for c in feature_cols if c not in featured.columns]
    if missing:
        raise ValueError(f"Features manquantes : {missing}")

    X = featured[feature_cols].copy()
    y = featured["rainy"].astype(int) if "rainy" in featured.columns else None
    meta = featured[["obs_date"]].copy() if "obs_date" in featured.columns else None
    if meta is not None:
        X = X.set_index(meta["obs_date"])
        if y is not None:
            y.index = meta["obs_date"]
    return X, y
