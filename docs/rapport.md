# Rapport explicatif – Projet Goutte d'Eau (MVP)

**Étude de cas** – Data Scientist / Chef de projet transformation digitale  
**Organisation fictive** : France Météo  
**Région MVP** : Occitanie (Toulouse)  
**Version** : 0.1.0

---

## 1. Démarche

Le projet vise à refondre la prévision des pluies pour les agriculteurs en combinant données ouvertes et IA légère. La méthode retenue est un **Agile hybride** (Scrum + jalons direction) : voir [`planification.md`](planification.md) et [`schema-directeur.md`](schema-directeur.md).

Le MVP livré couvre de bout en bout :

1. Collecte d'observations quotidiennes réelles
2. Nettoyage et stockage SQLite
3. Entraînement d'un modèle **sans deep learning**
4. API FastAPI (`/predict`, `/health`)
5. Interface Streamlit de démonstration
6. Documentation, CI, tests

## 2. Choix des données

### Référence imposée

[API Infoclimat / SYNOP (réutilisation data.gouv.fr)](https://www.data.gouv.fr/fr/reuses/api-de-recuperation-de-donnees-meteorologiques-du-reseau-infoclimat-static-et-de-meteo-france-synop/)

### Choix opérationnel du MVP

L'API Infoclimat exige un token et renvoie fréquemment **HTTP 403** depuis l'environnement d'exécution. Le collecteur **reste paramétrable** (`DATA_SOURCE=infoclimat`, `INFOCLIMAT_TOKEN`, `INFOCLIMAT_STATION_ID`).

**Source effective** : [Open-Meteo Archive API](https://open-meteo.com/en/docs/historical-weather-api) — données quotidiennes réelles (réanalyses / observations), sans token, pour le point Toulouse (43.6045, 1.4440), fuseau `Europe/Paris`, historique glissant de 5 ans.

### Variables conservées (sobriété)

| Variable | Rôle |
|---|---|
| temp_mean_c | État thermique |
| humidity_mean_pct | Précurseur d'humidité |
| pressure_mean_hpa | Contexte synoptique |
| wind_max_kmh | Dynamique |
| cloud_cover_pct | Nébulosité |
| precip_mm / rainy | Cible (seuil 1 mm) |
| lags + saisonnalité | Mémoire courte + cycle annuel |

Aucune variable inutile n'est stockée ni présentée au modèle.

## 3. Architecture

Voir [`architecture.md`](architecture.md) : diagrammes d'architecture et de composants (Mermaid), schéma SQLite, trajectoire sécurité / scalabilité / IoT.

## 4. Modèle et résultats

- **Algorithme** : `GradientBoostingClassifier` (scikit-learn), pipeline avec `StandardScaler`
- **Split** : temporel 80 / 20 (pas de mélange aléatoire)
- **Baseline** : climatologie (taux moyen de jours pluvieux sur le train)

### Métriques obtenues (jeu de test temporel)

> Les valeurs ci-dessous sont renseignées automatiquement après `make train` dans `artifacts/metrics.json`. Relancer l'entraînement met à jour ce fichier ; recopier ici pour le dossier de certification.

<!-- METRICS_START -->
Résultats obtenus le 2026-12-31 sur **1 827** jours (Occitanie / Open-Meteo), split temporel 80/20  
(train 2021-12-30 → 2025-12-29, test 2025-12-30 → 2026-12-30), seuil pluie = 1 mm.

| Métrique | Train | Test | Baseline climatologique (test) |
|---|---:|---:|---:|
| Accuracy | 0,893 | **0,863** | 0,697 |
| Précision | 0,879 | **0,843** | 0,000 |
| Rappel | 0,794 | **0,676** | 0,000 |
| F1 | 0,834 | **0,750** | 0,000 |
| ROC-AUC | 0,961 | **0,920** | 0,500 |
| Brier | 0,081 | **0,103** | 0,213 |

Matrice de confusion (test, lignes = réel, colonnes = prédit) :

|  | Prédit 0 | Prédit 1 |
|---|---:|---:|
| Réel 0 | 241 | 14 |
| Réel 1 | 36 | 75 |

Taux de jours pluvieux : 33,8 % (train) / 30,3 % (test). La baseline climatologique (p ≈ 0,34) prédit toujours « pas de pluie » au seuil 0,5, d'où F1 = 0 ; le modèle améliore nettement accuracy, F1, ROC-AUC et Brier.
<!-- METRICS_END -->

Le modèle **bat clairement la baseline climatologique** sur l'ensemble des métriques utiles au MVP.

## 5. Indicateurs qualité

Voir [`indicateurs-qualite.md`](indicateurs-qualite.md) (modèle, données, API, UI).

## 6. Planning et budget

- Planning détaillé + Gantt : [`planification.md`](planification.md)
- Budget prévisionnel (TJM × jours + infra + risque) : [`budget.md`](budget.md)
- Cohérence schéma directeur : [`schema-directeur.md`](schema-directeur.md)

## 7. Éco-responsabilité

Bonnes pratiques, mesure d'impact d'ordre de grandeur, comparaison d'hébergeurs FR/EU (PUE, ENR, certifications) : [`eco-responsabilite.md`](eco-responsabilite.md).

## 8. Accessibilité (C15)

Règles RGAA / WCAG 2.1 AA, sécurité, ergonomie, navigabilité, multi-écrans : [`accessibilite.md`](accessibilite.md). L'UI Streamlit actuelle en applique un sous-ensemble ; la conformité complète est planifiée en phase produit.

## 9. Table de correspondance des compétences C7–C15

| Compétence | Critères | Couverture dans ce dépôt |
|---|---|---|
| **C7** Organiser le travail équipe-projet | Planning détaillé, durées réalistes, étapes cohérentes | `docs/planification.md` (méthode Agile hybride, sprints, Gantt, rôles) |
| **C8** Outils collaboratifs | MVP sur GitHub + documentation | Repo GitHub, Issues templates, Actions CI, README, docs/ |
| **C9** Budget prévisionnel | Budget dérivable du planning | `docs/budget.md` (TJM × j/h, infra, marge 15 %) |
| **C10** Schéma directeur | Étapes + calendrier dev / MES | `docs/schema-directeur.md` + planification |
| **C11** Architecture fonctionnelle | Diagrammes + API simple | `docs/architecture.md`, `docs/diagrams/*.mmd`, FastAPI |
| **C12** Architecture éco-responsable | Dataset sobre, pas de DL | Features minimales, Gradient Boosting, `docs/eco-responsabilite.md` |
| **C13** Outils / frameworks / IA | Modèle fonctionnel + FastAPI | `src/goutte_deau/`, scikit-learn, FastAPI |
| **C14** Bases de données | SQLite données nettoyées | `goutte_deau/db/`, schéma documenté, index |
| **C15** Interfaces accessibles | Streamlit claire | `ui/streamlit_app.py`, `docs/accessibilite.md` |

## 10. Limites et points de vigilance

- Horizon de **projection** limité à +30 jours ; pas un modèle NWP physique.
- Une seule région / un point géographique.
- Infoclimat non exercé en live sans token (collecteur prêt).
- Streamlit ≠ conformité RGAA complète.
- SQLite non adapté à une charge nationale (prévu P5).

## 11. Preuves de fonctionnement

Captures d'écran (également dans `/opt/cursor/artifacts` côté agent) :

- API OpenAPI `/docs` : `docs/exports/screenshots/api-docs.png`
- UI Streamlit (prédiction) : `docs/exports/screenshots/streamlit-prediction.png`

Diagrammes exportés : `docs/diagrams/architecture.png`, `docs/diagrams/composants.png`.  
Export PDF du présent rapport : `docs/exports/rapport.pdf`.

## 12. Reproductibilité

```bash
python -m pip install -e ".[dev]"
cp .env.example .env
make collect
make train
make api    # terminal 1
make ui     # terminal 2
make test
```
