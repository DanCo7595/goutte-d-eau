# Budget prévisionnel – Projet Goutte d'Eau

Budget dérivé du planning ([`planification.md`](planification.md)), destiné à validation direction financière (compétence **C9**).

## 1. Hypothèses

| Poste | Hypothèse |
|---|---|
| Devise | EUR HT |
| TJM Chef de projet | 750 € |
| TJM Data Scientist | 650 € |
| TJM Développeur backend | 550 € |
| TJM Développeur frontend | 520 € |
| TJM DevOps | 600 € |
| TJM Expert métier | 700 € |
| TJM RSSI (jours ponctuels) | 800 € |
| Marge de risque | 15 % sur la masse salariale projet |
| Horizon budgété | P0 → mise en service nationale (P5), soit ~36 semaines |

## 2. Charges par phase (j/h)

| Phase | CdP | DS | Backend | Frontend | DevOps | Métier | RSSI | Total j |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| P0 Cadrage | 5 | 3 | 2 | 1 | 1 | 2 | 0 | 14 |
| P1 MVP | 8 | 12 | 12 | 5 | 2 | 2 | 1 | 42 |
| P2 Données | 4 | 10 | 8 | 1 | 4 | 2 | 0 | 29 |
| P3 Produit | 8 | 6 | 15 | 18 | 6 | 4 | 2 | 59 |
| P4 IoT | 6 | 12 | 16 | 6 | 10 | 6 | 2 | 58 |
| P5 National | 10 | 10 | 20 | 10 | 15 | 4 | 3 | 72 |
| **Total** | **41** | **53** | **73** | **41** | **38** | **20** | **8** | **274** |

> Le MVP (P1) représente **42 j/h** équipe élargie (management inclus), cohérent avec les ~26 j/h de backlog technique + coordination.

## 3. Coût humain

| Profil | Jours | TJM (€) | Montant (€) |
|---|---:|---:|---:|
| Chef de projet | 41 | 750 | 30 750 |
| Data Scientist | 53 | 650 | 34 450 |
| Backend | 73 | 550 | 40 150 |
| Frontend | 41 | 520 | 21 320 |
| DevOps | 38 | 600 | 22 800 |
| Expert métier | 20 | 700 | 14 000 |
| RSSI | 8 | 800 | 6 400 |
| **Sous-total RH** | **274** |  | **169 870** |
| Marge risque 15 % |  |  | **25 481** |
| **Total RH** |  |  | **195 351** |

## 4. Infrastructure, licences et services

| Poste | MVP (P1) | Projet complet (36 sem.) | Commentaire |
|---|---:|---:|---|
| Hébergement éco (VM / PaaS FR/EU) | 120 | 3 600 | ~100–150 €/mois selon charge |
| Stockage / sauvegardes | 20 | 600 | Object storage chiffré |
| CI GitHub Actions | 0 | 0–300 | Gratuit au volume MVP |
| Domaine + TLS | 15 | 80 | |
| Monitoring (logs/metrics) | 0 | 900 | Activé en P3 |
| Licences (IDE, design) | 0 | 600 | Outils open source privilégiés |
| Capteurs IoT pilote (P4) | 0 | 8 000 | 20 capteurs + gateway |
| Connectivity IoT | 0 | 1 200 | SIM / LoRaWAN |
| Formation / ateliers utilisateurs | 0 | 2 500 | |
| **Sous-total infra** | **155** | **17 780** | |

## 5. Synthèse budgétaire

| Périmètre | RH (€) | Infra (€) | Total (€ HT) |
|---|---:|---:|---:|
| MVP seul (P0+P1, prorata RH ≈ 56 j) | ~40 000 | 155 | **≈ 40 200** |
| Projet jusqu'à mise en service (P0–P5) | 195 351 | 17 780 | **≈ 213 100** |
| Première année de run (P6, hors RH projet) | — | ~6 000 | à budgéter séparément (TMA) |

## 6. Maîtrise des coûts (lien éco-responsabilité)

- Modèle **sans deep learning** → pas de GPU coûteux.
- Dataset **minimal** → stockage et compute réduits.
- SQLite au MVP → pas de cluster BDD avant le besoin réel.
- Hébergeur européen à énergie renouvelable (voir [`eco-responsabilite.md`](eco-responsabilite.md)).

## 7. Suivi

Le budget est recalculé à chaque jalon (burn-up j/h × TJM + infra réelle). Un dépassement > 10 % déclenche une revue direction.
