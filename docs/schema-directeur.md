# Schéma directeur – Projet Goutte d'Eau (C10)

Document de synthèse : étapes, calendrier de développement et de mise en service. Détails dans [`planification.md`](planification.md) et [`budget.md`](budget.md).

## Vision

Fournir aux agriculteurs une estimation fiable et sobre du **risque de pluie** à la journée, d'abord sur une région pilote (Occitanie), puis à l'échelle nationale avec enrichissement IoT.

## Étapes

1. **Cadrage** – besoins métier, région, seuils, gouvernance données
2. **MVP** – chaîne data → ML → API → UI (présent dépôt)
3. **Industrialisation données** – automatisation, qualité, multi-stations
4. **Produit** – authentification, UX métier, conformité accessibilité
5. **IoT** – capteurs parcellaires, calibration
6. **National** – multi-régions, haute disponibilité
7. **Run** – MLOps, support, amélioration continue

## Calendrier (développement → mise en service)

```mermaid
timeline
    title Calendrier directeur Goutte d'Eau
    section Cadrage
        T0 – T0+2 sem. : Go cadrage
    section MVP
        T0+2 – T0+8 sem. : Livraison MVP
    section Montée en charge
        T0+8 – T0+18 sem. : Données + Beta produit
        T0+18 – T0+26 sem. : Pilote IoT
    section Mise en service
        T0+26 – T0+36 sem. : Extension nationale
        T0+36 sem. : Mise en service nationale
```

## Cohérence avec l'analyse

- Le cahier des charges exige un MVP fonctionnel **avant** toute industrialisation : le schéma place clairement P1 avant P2–P5.
- L'IoT et le national sont **planifiés** mais hors périmètre code du MVP, sans contradiction.
- Le budget et les charges RH sont dérivés de ces mêmes phases.
