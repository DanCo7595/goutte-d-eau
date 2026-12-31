"""Inférence du risque de pluie pour une date donnée."""

from __future__ import annotations

from datetime import date, datetime, timedelta
from pathlib import Path

from goutte_deau.config import Settings, get_settings
from goutte_deau.db.repository import load_observations
from goutte_deau.model.features import build_feature_matrix
from goutte_deau.model.train import load_artifact


def parse_date(value: str | date) -> date:
    """Parse une date YYYY-MM-DD."""
    if isinstance(value, date) and not isinstance(value, datetime):
        return value
    return datetime.strptime(str(value), "%Y-%m-%d").date()


def predict_rain_risk(
    target: str | date,
    settings: Settings | None = None,
    model_path: Path | None = None,
) -> dict:
    """
    Estime le risque de pluie pour ``target``.

    Stratégie MVP :
    - si la date est dans l'historique stocké, on utilise les features de ce jour
      (lags inclus) pour produire une probabilité « a posteriori / diagnostic » ;
    - si la date est future (ou absente), on prend le dernier jour connu et on
      projette avec les features les plus récentes + saisonnalité de la date cible
      (prévision courte portée / climatologie enrichie).
    """
    settings = settings or get_settings()
    target_date = parse_date(target)
    artifact = load_artifact(model_path or settings.model_path)
    pipeline = artifact["pipeline"]

    obs = load_observations(settings.database_path, region=settings.region_name)
    if obs.empty:
        raise RuntimeError("Base vide : lancez la collecte avant de prédire.")

    obs_dates = set(obs["obs_date"].astype(str))
    target_str = target_date.isoformat()

    if target_str in obs_dates:
        X, _ = build_feature_matrix(obs, settings)
        if target_str not in X.index:
            raise RuntimeError(f"Impossible de construire les features pour {target_str}.")
        row = X.loc[[target_str]]
        mode = "historique"
    else:
        # Projection : dernier contexte + calendrier de la date demandée
        X, _ = build_feature_matrix(obs, settings)
        last_idx = X.index[-1]
        row = X.loc[[last_idx]].copy()
        doy = target_date.timetuple().tm_yday
        import math

        row.iloc[0, row.columns.get_loc("doy_sin")] = math.sin(2 * math.pi * doy / 365.25)
        row.iloc[0, row.columns.get_loc("doy_cos")] = math.cos(2 * math.pi * doy / 365.25)
        row.iloc[0, row.columns.get_loc("month")] = float(target_date.month)
        row.index = [target_str]
        mode = "projection"

        # Garde-fou : horizon limité (30 jours)
        last_known = datetime.strptime(str(last_idx), "%Y-%m-%d").date()
        if target_date > last_known + timedelta(days=30):
            raise ValueError(
                f"Horizon trop lointain ({target_str}). "
                f"Dernière observation : {last_known.isoformat()} (max +30 jours)."
            )
        if target_date < datetime.strptime(str(X.index.min()), "%Y-%m-%d").date():
            raise ValueError(f"Date antérieure à l'historique disponible ({X.index.min()}).")

    proba = float(pipeline.predict_proba(row)[0, 1])
    label = int(proba >= 0.5)
    level = _risk_level(proba)

    return {
        "date": target_str,
        "region": settings.region_name,
        "rain_probability": round(proba, 4),
        "rain_risk_label": label,
        "risk_level": level,
        "mode": mode,
        "model_type": artifact.get("metrics", {}).get("model_type", "GradientBoostingClassifier"),
        "threshold_mm": settings.rain_threshold_mm,
    }


def _risk_level(proba: float) -> str:
    if proba < 0.25:
        return "faible"
    if proba < 0.5:
        return "modéré"
    if proba < 0.75:
        return "élevé"
    return "très élevé"
