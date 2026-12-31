# Architecture de l'API – MVP Goutte d'Eau

Compétences **C11** (architecture fonctionnelle) et **C13** (outils / FastAPI / ML).

## 1. Périmètre MVP

- **Région** : Occitanie (point Toulouse, lat 43.6045 / lon 1.4440)
- **Flux** : collecte API météo → nettoyage → SQLite → entraînement modèle léger → API FastAPI `/predict` → UI Streamlit
- **Hors MVP** : auth OAuth, multi-régions, capteurs IoT temps réel, GPU

## 2. Choix de source de données

| Source | Statut | Usage |
|---|---|---|
| Infoclimat (réf. data.gouv) | Paramétrable via `DATA_SOURCE=infoclimat` + `INFOCLIMAT_TOKEN` | Cible institutionnelle ; souvent 403/token |
| **Open-Meteo Archive** | **Défaut MVP** | API ouverte, données quotidiennes réelles (réanalyses / observations), sans token |

Le collecteur reste **unique et paramétrable** : même schéma nettoyé, même base.

Variables retenues (éco-responsabilité **C12**) :

- température moyenne, humidité, pression, vent max, nébulosité, précipitations
- lags précipitations / température / humidité + saisonnalité (sin/cos du jour de l'année)

Exclues volontairement : variables radar haute résolution, images satellitaires, séries horaires brutes (trop lourdes pour le MVP et peu utiles au modèle journalier).

## 3. Diagramme d'architecture (vue système)

```mermaid
flowchart LR
  subgraph Sources
    OM[Open-Meteo Archive]
    IC[Infoclimat / SYNOP]
    IoT[[Capteurs IoT – phase ultérieure]]
  end

  subgraph MVP["MVP Goutte d'Eau"]
    COL[Collecteur Python]
    CLN[Nettoyage]
    DB[(SQLite observations nettoyées)]
    TR[Entraînement GB léger]
    MD[(Modèle .joblib)]
    API[FastAPI /predict /health]
    UI[Streamlit]
  end

  subgraph Clients
    AGR[Agriculteurs]
    OPS[France Météo ops]
  end

  OM --> COL
  IC -.-> COL
  IoT -.-> COL
  COL --> CLN --> DB
  DB --> TR --> MD
  MD --> API
  DB --> API
  API --> UI
  UI --> AGR
  API --> OPS
```

## 4. Diagramme de composants

```mermaid
flowchart TB
  subgraph Presentation
    ST[ui/streamlit_app.py]
    SW[OpenAPI /docs]
  end

  subgraph Application
    APImain[goutte_deau.api.main]
    PRED[goutte_deau.model.predict]
    TRAIN[goutte_deau.model.train]
    EVAL[goutte_deau.model.evaluate]
  end

  subgraph Domaine
    FEAT[features + cleaning]
    COLL[collect.open_meteo / infoclimat]
  end

  subgraph Infrastructure
    CFG[config Settings / .env]
    SQLITE[(data/goutte_deau.db)]
    ART[models/*.joblib]
    MET[artifacts/metrics.json]
  end

  ST -->|HTTP GET| APImain
  SW --- APImain
  APImain --> PRED
  PRED --> ART
  PRED --> SQLITE
  TRAIN --> FEAT --> SQLITE
  TRAIN --> ART
  TRAIN --> EVAL --> MET
  COLL --> FEAT
  COLL --> SQLITE
  CFG --- APImain
  CFG --- COLL
  CFG --- TRAIN
```

## 5. Schéma de la base SQLite (C14)

Table `observations` (données **déjà nettoyées**) :

| Colonne | Type | Description |
|---|---|---|
| id | INTEGER PK | Identifiant |
| obs_date | TEXT | Date ISO YYYY-MM-DD |
| region | TEXT | Ex. Occitanie |
| source | TEXT | open_meteo / infoclimat |
| temp_mean_c | REAL | Température moyenne (°C) |
| humidity_mean_pct | REAL | Humidité moyenne (%) |
| pressure_mean_hpa | REAL | Pression (hPa) |
| wind_max_kmh | REAL | Vent max (km/h) |
| cloud_cover_pct | REAL | Nébulosité (%) |
| precip_mm | REAL | Précipitations (mm) |
| rainy | INTEGER | Cible : 1 si precip ≥ seuil |
| collected_at | TEXT | Horodatage UTC collecte |

Index : `obs_date`, `region`, `rainy`. Contrainte d'unicité `(obs_date, region, source)`.

## 6. API FastAPI

| Méthode | Chemin | Description |
|---|---|---|
| GET | `/` | Métadonnées |
| GET | `/health` | Santé, nb observations, modèle chargé |
| GET | `/predict?date=YYYY-MM-DD` | Probabilité et niveau de risque de pluie |

Validation : motif date, contrôle calendaire, horizon projection ≤ 30 jours. Documentation interactive : `/docs` (OpenAPI).

## 7. Sécurité (MVP + trajectoire)

| Contrôle | MVP | Phase ultérieure |
|---|---|---|
| Validation des entrées | Oui (Pydantic / Query) | Oui |
| CORS | Ouvert (démo locale) | Origines restreintes |
| AuthN/AuthZ | Non | OAuth2 / API keys métier |
| Secrets | `.env` / variables d'env | Vault / secret manager |
| HTTPS | Local HTTP | TLS obligatoire |
| Rate limiting | Non | Oui (edge / API GW) |
| Données personnelles | Aucune (météo agrégée) | Revue RGPD si comptes users |

## 8. Scalabilité et intégration IoT

- **MVP** : process unique (uvicorn) + SQLite fichier — suffisant pour une région et une charge démo.
- **P3** : reverse-proxy, workers uvicorn, PostgreSQL si concurrence, cache prédictions journalières.
- **P4 IoT** : file d'ingestion (MQTT/LoRa → queue) → même schéma d'observations enrichi (`source=iot`), sans changer le contrat `/predict`.
- **P5** : déploiement multi-régions (sharding par `region`), autoscaling horizontal de l'API, modèle par région ou multi-têtes.

## 9. Exports diagrammes

Les sources Mermaid ci-dessus peuvent être exportées en PNG/SVG via [Mermaid Live](https://mermaid.live) ou `mmdc`. Des copies texte sont versionnées dans `docs/diagrams/`.
