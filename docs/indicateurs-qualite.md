# Indicateurs qualité – MVP Goutte d'Eau

## 1. Qualité du modèle

| Indicateur | Cible MVP | Mesure |
|---|---|---|
| Accuracy (test temporel) | ≥ baseline climatologique | `artifacts/metrics.json` |
| F1 (classe pluie) | Suivi + amélioration vs baseline | idem |
| ROC-AUC | ≥ 0,65 souhaité | idem |
| Brier score | < score climatologique | idem |
| Matrice de confusion | Suivi FP/FN | idem |

## 2. Qualité des données

| Indicateur | Cible |
|---|---|
| Complétude précipitations | 100 % des jours stockés |
| Taux de valeurs imputées (prédicteurs) | < 5 % |
| Doublons (date, région, source) | 0 (contrainte SQL) |
| Fraîcheur | Dernière obs ≤ J-2 après collecte |

## 3. Qualité de l'API

| Indicateur | Cible |
|---|---|
| Disponibilité `/health` | 100 % en démo locale |
| Latence `/predict` p95 | < 200 ms local |
| Validation entrée invalide | HTTP 422 |
| OpenAPI à jour | `/docs` généré |

## 4. Qualité de l'UI

| Indicateur | Cible |
|---|---|
| Parcours « date → résultat » | ≤ 2 actions |
| Contraste texte | Élevé (fond clair) |
| Message si API down | Affiché clairement |
| Responsive | Lisible mobile / desktop |
