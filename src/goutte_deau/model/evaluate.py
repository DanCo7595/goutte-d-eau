"""Évaluation du modèle et comparaison à une baseline climatologique."""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    brier_score_loss,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)


def temporal_split(
    X: pd.DataFrame,
    y: pd.Series,
    test_ratio: float = 0.2,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.Series, pd.Series]:
    """Split chronologique (pas de fuite temporelle)."""
    if not 0.05 <= test_ratio <= 0.5:
        raise ValueError("test_ratio doit être entre 0.05 et 0.5")
    n = len(X)
    cut = int(n * (1 - test_ratio))
    if cut < 50 or n - cut < 20:
        raise ValueError(f"Jeu trop petit pour un split temporel fiable (n={n}).")
    return X.iloc[:cut], X.iloc[cut:], y.iloc[:cut], y.iloc[cut:]


def _safe_roc_auc(y_true: np.ndarray, y_proba: np.ndarray) -> float:
    if len(np.unique(y_true)) < 2:
        return float("nan")
    return float(roc_auc_score(y_true, y_proba))


def classification_metrics(y_true, y_pred, y_proba) -> dict:
    """Calcule le jeu de métriques demandé pour le MVP."""
    y_true = np.asarray(y_true)
    y_pred = np.asarray(y_pred)
    y_proba = np.asarray(y_proba)
    cm = confusion_matrix(y_true, y_pred, labels=[0, 1]).tolist()
    return {
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "precision": float(precision_score(y_true, y_pred, zero_division=0)),
        "recall": float(recall_score(y_true, y_pred, zero_division=0)),
        "f1": float(f1_score(y_true, y_pred, zero_division=0)),
        "roc_auc": _safe_roc_auc(y_true, y_proba),
        "brier": float(brier_score_loss(y_true, y_proba)),
        "confusion_matrix": cm,
    }


def evaluate_model(pipeline, X_train, y_train, X_test, y_test) -> dict:
    """Évalue le modèle + baseline climatologique sur le jeu de test."""
    train_proba = pipeline.predict_proba(X_train)[:, 1]
    train_pred = (train_proba >= 0.5).astype(int)
    test_proba = pipeline.predict_proba(X_test)[:, 1]
    test_pred = (test_proba >= 0.5).astype(int)

    clim_p = float(np.mean(y_train))
    clim_proba = np.full(len(y_test), clim_p)
    clim_pred = (clim_proba >= 0.5).astype(int)

    return {
        "train": classification_metrics(y_train, train_pred, train_proba),
        "test": classification_metrics(y_test, test_pred, test_proba),
        "baseline_climatology": {
            **classification_metrics(y_test, clim_pred, clim_proba),
            "climatology_rate": clim_p,
        },
    }
