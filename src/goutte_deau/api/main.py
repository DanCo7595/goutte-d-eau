"""API FastAPI – estimation du risque de pluie pour une date."""

from __future__ import annotations

from datetime import date
from typing import Any

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from goutte_deau import __version__
from goutte_deau.config import get_settings
from goutte_deau.db.repository import count_observations
from goutte_deau.model.predict import predict_rain_risk

app = FastAPI(
    title="API Goutte d'Eau",
    description=(
        "MVP France Météo – estimation du risque de pluie pour une date, "
        "région Occitanie (Toulouse). Destiné aux agriculteurs."
    ),
    version=__version__,
    contact={"name": "Projet Goutte d'Eau"},
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET"],
    allow_headers=["*"],
)


class HealthResponse(BaseModel):
    status: str
    version: str
    region: str
    observations: int
    model_loaded: bool


class PredictResponse(BaseModel):
    date: str = Field(..., description="Date demandée (YYYY-MM-DD)")
    region: str
    rain_probability: float = Field(..., ge=0.0, le=1.0, description="Probabilité de pluie")
    rain_risk_label: int = Field(..., description="1 si risque ≥ 50 %, sinon 0")
    risk_level: str = Field(..., description="faible | modéré | élevé | très élevé")
    mode: str = Field(..., description="historique ou projection")
    model_type: str
    threshold_mm: float


@app.get("/", tags=["meta"])
def root() -> dict[str, Any]:
    """Point d'entrée descriptif."""
    return {
        "service": "Goutte d'Eau",
        "docs": "/docs",
        "health": "/health",
        "predict": "/predict?date=YYYY-MM-DD",
    }


@app.get("/health", response_model=HealthResponse, tags=["ops"])
def health() -> HealthResponse:
    """Santé du service et disponibilité du modèle / de la base."""
    settings = get_settings()
    model_ok = settings.model_path.exists()
    try:
        n = count_observations(settings.database_path)
    except Exception:
        n = 0
    status = "ok" if model_ok and n > 0 else "degraded"
    return HealthResponse(
        status=status,
        version=__version__,
        region=settings.region_name,
        observations=n,
        model_loaded=model_ok,
    )


@app.get("/predict", response_model=PredictResponse, tags=["prévision"])
def predict(
    date_str: str = Query(
        ...,
        alias="date",
        description="Date au format YYYY-MM-DD",
        examples=["2024-06-15"],
        pattern=r"^\d{4}-\d{2}-\d{2}$",
    ),
) -> PredictResponse:
    """Retourne une estimation du risque de pluie pour la date fournie."""
    try:
        # Validation calendaire stricte
        date.fromisoformat(date_str)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail="Date invalide (attendu YYYY-MM-DD).") from exc

    try:
        result = predict_rain_risk(date_str)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=f"Erreur de prédiction : {exc}") from exc

    return PredictResponse(**result)
