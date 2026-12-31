# Goutte d'Eau

MVP de **prévision du risque de pluie** pour les agriculteurs — étude de cas France Météo.

- **Région** : Occitanie (Toulouse, 43.6045 / 1.4440)
- **Source données (défaut)** : [Open-Meteo Archive](https://open-meteo.com/en/docs/historical-weather-api) (données réelles)
- **Infoclimat** : collecteur paramétrable via variables d'environnement (token requis)
- **Stack** : Python 3.11+, SQLite, scikit-learn (Gradient Boosting), FastAPI, Streamlit

## Démarrage rapide

```bash
python -m pip install -e ".[dev]"
cp .env.example .env

make collect    # API → nettoyage → SQLite
make train      # entraînement + métriques (artifacts/metrics.json)
make api        # http://127.0.0.1:8000/docs
make ui         # interface Streamlit
make test       # pytest + couverture
```

### Exemples d'appels API

```bash
curl -s http://127.0.0.1:8000/health | jq
curl -s "http://127.0.0.1:8000/predict?date=2024-06-15" | jq
```

## Structure

```
src/goutte_deau/     # package Python (collecte, clean, db, model, api)
ui/                  # Streamlit
tests/               # pytest
docs/                # planification, architecture, budget, rapport…
data/                # SQLite (généré)
models/              # modèle .joblib (généré)
artifacts/           # metrics.json (généré)
.github/workflows/   # CI lint + tests
```

## Configuration

Voir `.env.example`. Principales variables :

| Variable | Description | Défaut |
|---|---|---|
| `DATA_SOURCE` | `open_meteo` ou `infoclimat` | `open_meteo` |
| `REGION_NAME` | Nom de la région | `Occitanie` |
| `REGION_LAT` / `REGION_LON` | Coordonnées | Toulouse |
| `HISTORY_YEARS` | Profondeur historique | `5` |
| `INFOCLIMAT_TOKEN` | Token si source Infoclimat | vide |
| `RAIN_THRESHOLD_MM` | Seuil jour pluvieux | `1.0` |

## Documentation

| Document | Contenu |
|---|---|
| [docs/rapport.md](docs/rapport.md) | Rapport explicatif complet (compétences C7–C15) |
| [docs/planification.md](docs/planification.md) | Méthode, sprints, Gantt, rôles |
| [docs/schema-directeur.md](docs/schema-directeur.md) | Étapes et calendrier MES |
| [docs/budget.md](docs/budget.md) | Budget prévisionnel |
| [docs/architecture.md](docs/architecture.md) | Architecture & composants |
| [docs/eco-responsabilite.md](docs/eco-responsabilite.md) | Sobriété & hébergements |
| [docs/accessibilite.md](docs/accessibilite.md) | RGAA / WCAG |
| [docs/indicateurs-qualite.md](docs/indicateurs-qualite.md) | KPI modèle / data / API / UI |

## CI

GitHub Actions (`.github/workflows/ci.yml`) : **ruff** + **pytest** à chaque push / PR vers `main`.

## Licence

MIT — livrable pédagogique.
