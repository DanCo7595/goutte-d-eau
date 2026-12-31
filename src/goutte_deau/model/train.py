"""Entraînement d'un modèle léger (pas de deep learning)."""

from __future__ import annotations

import json
import logging
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from goutte_deau.config import Settings, get_settings
from goutte_deau.db.repository import load_observations
from goutte_deau.model.evaluate import evaluate_model, temporal_split
from goutte_deau.model.features import build_feature_matrix

logger = logging.getLogger(__name__)


def build_pipeline(random_state: int = 42) -> Pipeline:
    """Pipeline sobre : standardisation + gradient boosting léger."""
    return Pipeline(
        steps=[
            ("scaler", StandardScaler()),
            (
                "clf",
                GradientBoostingClassifier(
                    n_estimators=80,
                    max_depth=3,
                    learning_rate=0.08,
                    subsample=0.9,
                    random_state=random_state,
                ),
            ),
        ]
    )


def train_model(settings: Settings | None = None) -> dict:
    """Charge SQLite, entraîne, évalue (split temporel), sauvegarde le modèle."""
    settings = settings or get_settings()
    df = load_observations(settings.database_path, region=settings.region_name)
    if len(df) < 120:
        raise RuntimeError(
            f"Trop peu d'observations ({len(df)}) pour entraîner. Lancez d'abord la collecte."
        )

    X, y = build_feature_matrix(df, settings)
    assert y is not None

    X_train, X_test, y_train, y_test = temporal_split(X, y, test_ratio=0.2)
    pipeline = build_pipeline()
    pipeline.fit(X_train, y_train)

    metrics = evaluate_model(pipeline, X_train, y_train, X_test, y_test)
    metrics["n_train"] = int(len(X_train))
    metrics["n_test"] = int(len(X_test))
    metrics["n_total"] = int(len(X))
    metrics["region"] = settings.region_name
    metrics["features"] = list(settings.feature_columns)
    metrics["rain_threshold_mm"] = settings.rain_threshold_mm
    metrics["model_type"] = "GradientBoostingClassifier"
    metrics["train_start"] = str(X_train.index.min())
    metrics["train_end"] = str(X_train.index.max())
    metrics["test_start"] = str(X_test.index.min())
    metrics["test_end"] = str(X_test.index.max())
    metrics["positive_rate_train"] = float(np.mean(y_train))
    metrics["positive_rate_test"] = float(np.mean(y_test))

    settings.model_path.parent.mkdir(parents=True, exist_ok=True)
    artifact = {
        "pipeline": pipeline,
        "feature_columns": list(settings.feature_columns),
        "region": settings.region_name,
        "rain_threshold_mm": settings.rain_threshold_mm,
        "metrics": metrics,
    }
    joblib.dump(artifact, settings.model_path)

    settings.metrics_path.parent.mkdir(parents=True, exist_ok=True)
    settings.metrics_path.write_text(
        json.dumps(metrics, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    logger.info(
        "Modèle sauvegardé → %s | F1=%.3f ROC-AUC=%.3f",
        settings.model_path,
        metrics["test"]["f1"],
        metrics["test"]["roc_auc"],
    )
    return metrics


def load_artifact(model_path: Path | None = None) -> dict:
    """Charge l'artefact modèle (pipeline + métadonnées)."""
    path = model_path or get_settings().model_path
    if not Path(path).exists():
        raise FileNotFoundError(f"Modèle introuvable : {path}. Lancez l'entraînement.")
    return joblib.load(path)


def climatology_baseline_proba(y_train: pd.Series) -> float:
    """Probabilité climatologique = moyenne empirique des jours pluvieux."""
    return float(y_train.mean())
