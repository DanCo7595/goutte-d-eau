"""Collecteur Infoclimat (paramétrable ; token requis)."""

from __future__ import annotations

from datetime import date

import httpx
import pandas as pd


class InfoclimatConfigError(RuntimeError):
    """Configuration Infoclimat incomplète."""


class InfoclimatAPIError(RuntimeError):
    """Erreur d'appel à l'API Infoclimat."""


def fetch_infoclimat(
    api_base: str,
    token: str,
    station_id: str,
    start: date,
    end: date,
    client: httpx.Client | None = None,
) -> pd.DataFrame:
    """
    Tente de récupérer des données station Infoclimat / SYNOP.

    L'API publique Infoclimat exige souvent un token et peut être inaccessible
    (403) depuis certains environnements. Ce collecteur reste branchable via
    ``DATA_SOURCE=infoclimat`` et ``INFOCLIMAT_TOKEN``.
    """
    if not token:
        raise InfoclimatConfigError(
            "INFOCLIMAT_TOKEN est requis lorsque DATA_SOURCE=infoclimat. "
            "Utilisez DATA_SOURCE=open_meteo (défaut) sans token."
        )

    # Endpoint documenté côté réutilisation data.gouv / Infoclimat open data.
    # Format attendu : séries journalières pour une station.
    url = f"{api_base.rstrip('/')}/stations/{station_id}/quotidiennes.json"
    params = {
        "start": start.isoformat(),
        "end": end.isoformat(),
        "_token": token,
    }

    owns_client = client is None
    client = client or httpx.Client(timeout=60.0)
    try:
        response = client.get(url, params=params)
        if response.status_code in {401, 403}:
            raise InfoclimatAPIError(
                f"Accès Infoclimat refusé (HTTP {response.status_code}). "
                "Vérifiez le token ou basculez sur DATA_SOURCE=open_meteo."
            )
        response.raise_for_status()
        payload = response.json()
        return _normalize_infoclimat(payload)
    except httpx.HTTPError as exc:
        raise InfoclimatAPIError(f"Échec Infoclimat : {exc}") from exc
    finally:
        if owns_client:
            client.close()


def _normalize_infoclimat(payload: object) -> pd.DataFrame:
    """Normalise une réponse Infoclimat vers le schéma brut commun."""
    records: list[dict] = []
    if isinstance(payload, dict):
        # Formats possibles : {"data": [...]} ou dict indexé par date
        if "data" in payload and isinstance(payload["data"], list):
            records = list(payload["data"])
        else:
            for key, value in payload.items():
                if isinstance(value, dict) and key[:1].isdigit():
                    records.append({"date": key, **value})
    elif isinstance(payload, list):
        records = payload

    if not records:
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

    rows = []
    for item in records:
        rows.append(
            {
                "obs_date": item.get("date") or item.get("obs_date") or item.get("jour"),
                "temp_mean_c": item.get("temperature") or item.get("t") or item.get("temp_mean_c"),
                "humidity_mean_pct": item.get("humidite")
                or item.get("humidity")
                or item.get("humidity_mean_pct"),
                "pressure_mean_hpa": item.get("pression")
                or item.get("pressure")
                or item.get("pressure_mean_hpa"),
                "wind_max_kmh": item.get("vent") or item.get("wind") or item.get("wind_max_kmh"),
                "cloud_cover_pct": item.get("nebulosite")
                or item.get("cloud")
                or item.get("cloud_cover_pct"),
                "precip_mm": item.get("rr") or item.get("precipitation") or item.get("precip_mm"),
            }
        )
    return pd.DataFrame(rows)
