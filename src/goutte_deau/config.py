"""Configuration centralisée du MVP (variables d'environnement)."""

from __future__ import annotations

from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    """Paramètres runtime du projet Goutte d'Eau."""

    model_config = SettingsConfigDict(
        env_file=str(ROOT_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    data_source: str = Field(default="open_meteo", alias="DATA_SOURCE")
    region_name: str = Field(default="Occitanie", alias="REGION_NAME")
    region_lat: float = Field(default=43.6045, alias="REGION_LAT")
    region_lon: float = Field(default=1.4440, alias="REGION_LON")
    region_tz: str = Field(default="Europe/Paris", alias="REGION_TZ")
    history_years: int = Field(default=5, alias="HISTORY_YEARS")

    infoclimat_api_base: str = Field(
        default="https://www.infoclimat.fr/opendata",
        alias="INFOCLIMAT_API_BASE",
    )
    infoclimat_token: str = Field(default="", alias="INFOCLIMAT_TOKEN")
    infoclimat_station_id: str = Field(default="07630", alias="INFOCLIMAT_STATION_ID")

    database_path: Path = Field(default=ROOT_DIR / "data" / "goutte_deau.db", alias="DATABASE_PATH")
    model_path: Path = Field(
        default=ROOT_DIR / "models" / "rain_risk_model.joblib",
        alias="MODEL_PATH",
    )
    metrics_path: Path = Field(
        default=ROOT_DIR / "artifacts" / "metrics.json",
        alias="METRICS_PATH",
    )

    api_host: str = Field(default="127.0.0.1", alias="API_HOST")
    api_port: int = Field(default=8000, alias="API_PORT")
    api_base_url: str = Field(default="http://127.0.0.1:8000", alias="API_BASE_URL")

    rain_threshold_mm: float = Field(default=1.0, alias="RAIN_THRESHOLD_MM")

    # Variables retenues pour l'entraînement (éco-responsabilité : jeu minimal)
    feature_columns: tuple[str, ...] = (
        "temp_mean_c",
        "humidity_mean_pct",
        "pressure_mean_hpa",
        "wind_max_kmh",
        "cloud_cover_pct",
        "precip_lag1_mm",
        "precip_lag3_mm",
        "temp_lag1_c",
        "humidity_lag1_pct",
        "doy_sin",
        "doy_cos",
        "month",
    )


def get_settings() -> Settings:
    """Retourne une instance de Settings (rechargée à chaque appel)."""
    return Settings()
