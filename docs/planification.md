# Planification du Projet Goutte d'Eau

## 1. Contexte et objectif

France Météo, établissement public national, lance le **Projet Goutte d'Eau** pour refondre la prévision des pluies à destination des agriculteurs, en tirant parti de l'IA et, à terme, des flux IoT. Le MVP livre une chaîne complète (collecte → SQLite → modèle léger → API FastAPI → UI Streamlit) limitée à **une région : Occitanie (Toulouse)**.

## 2. Méthode de gestion retenue : Agile hybride (Scrum + jalons direction)

### Justification (compétence C7)

| Critère | Choix | Motif |
|---|---|---|
| Incertitude produit | Sprints Scrum de 2 semaines | Besoin d'itérer sur les données, le modèle et l'UX agriculteurs |
| Contraintes institutionnelles | Jalons direction (gates) | Budget, conformité, mise en service à valider |
| Équipe réduite MVP | Kanban léger intra-sprint | Fluidifier collecte / ML / API sans cérémonies lourdes |
| Phase IoT ultérieure | Roadmap épique | Capteurs et scalabilité hors MVP mais planifiés |

**Cadence** : 2 semaines / sprint, revue + rétro, démonstration aux métiers agricoles et à la direction Météo.

**Outils collaboratifs (C8)** : GitHub (code, PR, Actions CI, Issues), documentation Markdown versionnée, OpenAPI généré par FastAPI.

## 3. Équipe et rôles

| Rôle | ETP | Responsabilités |
|---|---|---|
| Chef de projet transformation digitale | 0,5 | Planning, budget, jalons, risques, parties prenantes |
| Data Scientist | 1,0 | Données, modèle, évaluation, indicateurs qualité |
| Développeur backend / API | 0,8 | Collecte, SQLite, FastAPI, tests, CI |
| Développeur frontend / UX | 0,5 | Streamlit MVP, accessibilité, maquettes phase 2 |
| DevOps / cloud | 0,3 | Hébergement, monitoring, éco-hébergement |
| Expert métier météo / agriculture | 0,2 | Validation seuils, interprétation risque |
| RSSI (ponctuel) | 0,1 | Revue sécurité API et données |

## 4. Schéma directeur – phases du projet complet

| Phase | Contenu | Durée | Jalon |
|---|---|---|---|
| P0 – Cadrage | Cahier des charges, région pilote, critères succès | 2 sem. | Go cadrage |
| P1 – MVP (présent livrable) | Collecte, SQLite, ML léger, API, Streamlit, docs | 6 sem. | MVP démontrable |
| P2 – Industrialisation données | Pipeline planifié, qualité données, multi-stations région | 4 sem. | Données prod |
| P3 – API & UI métier | Auth, quotas, dashboard agriculteurs, RGAA | 6 sem. | Beta utilisateurs |
| P4 – IoT | Intégration capteurs parcellaires, calibration locale | 8 sem. | Pilote IoT |
| P5 – Extension nationale | Multi-régions, scalabilité, haute dispo | 10 sem. | Mise en service nationale |
| P6 – Run & amélioration | MLOps, monitoring drift, support | Continu | Run stabilisé |

**Calendrier indicatif (démarrage T0)** :

- T0 → T0+2 sem. : P0
- T0+2 → T0+8 sem. : P1 MVP
- T0+8 → T0+12 sem. : P2
- T0+12 → T0+18 sem. : P3
- T0+18 → T0+26 sem. : P4
- T0+26 → T0+36 sem. : P5
- T0+36 sem. → : P6

## 5. Détail des sprints MVP (P1)

### Sprint 1 – Fondations (2 sem.)
- Repo GitHub, CI, conventions
- Choix source données (Infoclimat / Open-Meteo)
- Schéma SQLite, collecteur paramétrable
- Architecture API (diagrammes)

### Sprint 2 – Modèle & API (2 sem.)
- Features sobres, entraînement Gradient Boosting
- Évaluation (split temporel, baseline climatologique)
- Endpoints `/health` et `/predict`
- Tests pytest

### Sprint 3 – UI, qualité, documentation (2 sem.)
- Interface Streamlit accessible
- Indicateurs qualité
- Rapport (éco-responsabilité, accessibilité, budget)
- Démo direction / agriculteurs pilotes

## 6. Backlog détaillé (extrait)

| ID | Tâche | Charge (j/h) | Profil |
|---|---|---|---|
| T01 | Initialiser repo, CI, lint | 1 | Backend |
| T02 | Spécifier schéma données nettoyées | 1 | Data Scientist |
| T03 | Implémenter collecteur Open-Meteo | 2 | Backend |
| T04 | Adapter collecteur Infoclimat (token) | 1 | Backend |
| T05 | Nettoyage + upsert SQLite | 2 | Backend / DS |
| T06 | Features + modèle léger | 3 | Data Scientist |
| T07 | Évaluation + métriques + baseline | 2 | Data Scientist |
| T08 | API FastAPI + validation | 3 | Backend |
| T09 | Tests unitaires / API | 2 | Backend |
| T10 | UI Streamlit | 2 | Frontend |
| T11 | Docs architecture + planning + budget | 3 | CdP |
| T12 | Rapport éco / accessibilité | 2 | CdP / Frontend |
| T13 | Recette bout-en-bout + démo | 2 | Équipe |

**Total MVP ≈ 26 j/h** (hors management transverse).

## 7. Diagramme de Gantt (Mermaid)

```mermaid
gantt
    title Projet Goutte d'Eau – schéma directeur
    dateFormat  YYYY-MM-DD
    axisFormat  %d/%m

    section P0 Cadrage
    Cahier des charges           :a1, 2026-01-06, 14d

    section P1 MVP
    Sprint 1 Fondations          :b1, after a1, 14d
    Sprint 2 Modèle & API        :b2, after b1, 14d
    Sprint 3 UI & docs           :b3, after b2, 14d
    Jalon MVP                    :milestone, m1, after b3, 0d

    section P2 Données
    Industrialisation pipeline   :c1, after b3, 28d

    section P3 Produit
    API auth & UI métier         :d1, after c1, 42d
    Beta agriculteurs            :milestone, m2, after d1, 0d

    section P4 IoT
    Capteurs & calibration       :e1, after d1, 56d

    section P5 National
    Multi-régions & HA           :f1, after e1, 70d
    Mise en service              :milestone, m3, after f1, 0d

    section P6 Run
    Run & MLOps                  :g1, after f1, 90d
```

## 8. Risques et contingences

| Risque | Impact | Mitigation |
|---|---|---|
| API Infoclimat inaccessible / token | Élevé | Source Open-Meteo + collecteur Infoclimat paramétrable |
| Qualité modèle insuffisante | Moyen | Baseline climatologique, features sobres, pas de DL |
| Dérive saisonnière | Moyen | Split temporel, monitoring drift en P2 |
| Charge infra | Faible | SQLite + modèle léger au MVP ; cloud éco en P3 |
| Accessibilité UI | Moyen | Streamlit sobre + backlog RGAA phase 2 |

## 9. Cohérence avec le cahier des charges

- Une seule région (Occitanie) ✓
- Collecte API → base → modèle → API prévision ✓
- Pas de deep learning ✓
- Documentation, GitHub, UI de preuve ✓
- Planification du **projet complet**, pas seulement le MVP ✓

Le budget prévisionnel dérivé de ce planning est dans [`budget.md`](budget.md).
