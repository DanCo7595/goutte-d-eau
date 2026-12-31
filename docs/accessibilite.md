# Accessibilité – règles pour l'interface (C15)

Le MVP Streamlit prouve le modèle. Une interface plus complète (P3) devra respecter **RGAA 4.1** et **WCAG 2.1 niveau AA**.

## 1. Ce que le MVP Streamlit met déjà en place

- Titres hiérarchisés (`header` / `subheader`)
- Labels explicites sur le champ date et le bouton d'action
- Contrastes élevés (texte sombre sur fond clair)
- Annonces de résultat via `aria-live` / `role="status"`
- Pas d'information portée par la couleur seule (texte du niveau de risque + pourcentage)
- Layout centré lisible sur mobile et desktop (Streamlit responsive de base)
- Messages d'erreur compréhensibles si l'API est indisponible

## 2. Règles cibles (phase interface complète)

### Perceptible
- Alternates textuelles pour toute image / icône informative
- Contraste texte ≥ 4,5:1 (3:1 grands textes)
- Pas d'information uniquement par la couleur (pictogrammes + texte)
- Sous-titres / transcriptions si contenus multimédia

### Utilisable
- Navigation clavier complète (tab order logique, focus visible)
- Pas de piège au clavier
- Zones tactiles ≥ 44×44 px
- Contrôle des animations (prefers-reduced-motion)

### Compréhensible
- Langue de page `lang="fr"`
- Libellés et instructions claires (agriculteurs non experts data)
- Messages d'erreur liés aux champs
- Cohérence de navigation

### Robuste
- HTML sémantique valide
- Compatibilité lecteurs d'écran (NVDA, VoiceOver, JAWS)
- Tests multi-navigateurs : Chrome, Firefox, Safari, Edge (dernières versions stables)

## 3. Sécurité & ergonomie associées

- HTTPS obligatoire en production
- Pas de données personnelles dans l'URL
- Timeouts et messages si service dégradé
- Formulaires courts (une intention : choisir une date)
- Densité visuelle faible (une action principale par écran)

## 4. Navigabilité & multi-écrans

- Breakpoints : mobile (<640px), tablette, desktop
- Éviter le scroll horizontal
- Sticky skip-link « Aller au contenu »
- Fil d'Ariane dès que l'IA métier dépasse une page

## 5. Plan de conformité

| Étape | Livrable |
|---|---|
| Audit éclair MVP | Checklist manuelle + axe DevTools |
| Design system P3 | Composants annotés RGAA |
| Audit externe | Rapport WCAG 2.1 AA |
| Remédiation | Backlog priorisé A / AA |

Références : [RGAA](https://accessibilite.numerique.gouv.fr/), [WCAG 2.1](https://www.w3.org/TR/WCAG21/).
