# Éco-responsabilité – Projet Goutte d'Eau

Compétence **C12** : architectures numériques sobres, réduction de la consommation d'énergie.

## 1. Principes appliqués dès le MVP

1. **Données utiles uniquement** : 6 variables quotidiennes + lags / saisonnalité ; pas de grilles radar, pas d'images, pas d'horaires bruts.
2. **Pas de deep learning** : `GradientBoostingClassifier` (≈ 80 arbres, profondeur 3) — entraînement CPU en secondes, pas de GPU.
3. **Stockage local SQLite** : un fichier, pas de cluster.
4. **Réentraînement rare** : batch manuel / planifié, pas de boucle continue.
5. **API légère** FastAPI + inférence milliseconde.
6. **UI Streamlit minimaliste** : une page, pas de frameworks lourds.

## 2. Mesure d'impact (ordre de grandeur MVP)

| Activité | Estimation | Commentaire |
|---|---|---|
| Collecte 5 ans Open-Meteo | Quelques Mo transférés | 1 requête / année |
| Base SQLite | < 5 Mo | ~1 800 lignes / 5 ans |
| Entraînement modèle | < 30 s CPU | Laptop / CI |
| Inférence | < 20 ms | Pas de batch GPU |
| Empreinte carbone relative | Très faible vs CNN météo | Critère C12 respecté |

Une mesure plus fine (CodeCarbon / eco2AI) pourra être branchée en P2 ; le MVP privilégie la **sobriété by design**.

## 3. Bonnes pratiques à respecter (projet complet)

- Mesurer avant d'optimiser (énergie, transfert réseau, stockage).
- Préférer le CPU et les modèles interprétables tant que la métrique métier le permet.
- Mettre en cache les prédictions journalières (une prédiction / jour / région).
- Éteindre / scaler à zéro les environnements hors prod (nuits, week-ends).
- Choisir des images Docker distroless / slim.
- Compresser les artefacts, éviter de versionner les binaires lourds.
- Sensibiliser l'équipe (charte green IT France Météo).

## 4. Étude comparative d'hébergements responsables

| Critère | Scaleway (FR) | OVHcloud (FR/EU) | Infomaniak (CH/EU) | Hyperscaler US classique |
|---|---|---|---|---|
| Localisation | France / EU | France / EU | Suisse / EU | Souvent hors EU |
| Énergie | Objectifs bas carbone, reporting | Engagements ENR variables selon DC | 100 % renouvelable annoncé | Mix variable |
| PUE annoncé | ~1,15–1,3 (selon DC) | ~1,2–1,3 | ~1,1–1,2 | 1,1–1,5 |
| Certifications | ISO 14001 / 50001 (selon offres) | ISO 14001 | ISO 14001, transparence | Variables |
| Souveraineté données | Forte (FR) | Forte (FR) | Forte (CH/EU) | Transferts US / Cloud Act |
| Adapté MVP | Oui (Instances DEV1) | Oui | Oui | Surdimensionné |

**Recommandation** : hébergeur **français ou européen** à énergie renouvelable (Scaleway, OVHcloud, Infomaniak) pour l'API et l'UI en P3, avec région EU, snapshots chiffrés, et suivi PUE / kWh dans le tableau de bord FinOps.

## 5. Lien budget

La sobriété technique réduit les postes GPU, stockage et egress — voir [`budget.md`](budget.md).
