"""
Interface Streamlit – Projet Goutte d'Eau
Preuve de fonctionnement du modèle via l'API FastAPI.
Conçue pour être claire, légère et accessible (contrastes, labels, clavier).
"""

from __future__ import annotations

import os
from datetime import date, timedelta

import requests
import streamlit as st

API_BASE = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")

st.set_page_config(
    page_title="Goutte d'Eau – Risque de pluie",
    page_icon="💧",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# Styles sobres, contrastés (lisibilité / accessibilité)
st.markdown(
    """
    <style>
      :root {
        --gde-fg: #102a43;
        --gde-bg: #f5f7fa;
        --gde-accent: #0b6e4f;
        --gde-warn: #9a3412;
      }
      .stApp {
        background: linear-gradient(180deg, #e8f1f8 0%, #f7f3ea 55%, #f5f7fa 100%);
        color: var(--gde-fg);
      }
      h1, h2, h3 { color: var(--gde-fg) !important; font-family: "Source Serif 4", Georgia, serif; }
      .gde-brand {
        font-size: 2.4rem; font-weight: 700; letter-spacing: -0.02em;
        color: var(--gde-accent); margin-bottom: 0.25rem;
      }
      .gde-result {
        border-left: 4px solid var(--gde-accent);
        padding: 1rem 1.25rem;
        background: rgba(255,255,255,0.85);
        margin-top: 1rem;
      }
      .gde-meta { font-size: 0.95rem; color: #334e68; }
      a:focus, button:focus, input:focus {
        outline: 3px solid #2463eb !important;
        outline-offset: 2px;
      }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown('<p class="gde-brand" role="banner">Goutte d\'Eau</p>', unsafe_allow_html=True)
st.header("Risque de pluie – Occitanie")
st.write(
    "Estimez le risque de précipitations pour une date, à partir du modèle MVP "
    "entraîné sur des observations quotidiennes (région Toulouse / Occitanie)."
)


@st.cache_data(ttl=30)
def fetch_health(base: str) -> dict | None:
    try:
        r = requests.get(f"{base}/health", timeout=5)
        r.raise_for_status()
        return r.json()
    except requests.RequestException:
        return None


health = fetch_health(API_BASE)
if health is None:
    st.error(
        "L'API n'est pas joignable. Démarrez-la avec : "
        "`make api` ou `uvicorn goutte_deau.api.main:app --reload`."
    )
    st.stop()

st.markdown(
    f'<p class="gde-meta" aria-live="polite">'
    f"Statut API : <strong>{health.get('status')}</strong> · "
    f"Observations : {health.get('observations')} · "
    f"Modèle chargé : {'oui' if health.get('model_loaded') else 'non'}"
    f"</p>",
    unsafe_allow_html=True,
)

col1, col2 = st.columns([2, 1])
with col1:
    selected = st.date_input(
        "Date à évaluer",
        value=date.today(),
        min_value=date(2018, 1, 1),
        max_value=date.today() + timedelta(days=30),
        help="Choisissez une date historique ou jusqu'à 30 jours dans le futur.",
        format="YYYY-MM-DD",
    )
with col2:
    st.write("")
    st.write("")
    submit = st.button("Estimer le risque", type="primary", use_container_width=True)

if submit:
    with st.spinner("Interrogation du modèle…"):
        try:
            resp = requests.get(
                f"{API_BASE}/predict",
                params={"date": selected.isoformat()},
                timeout=15,
            )
            if resp.status_code >= 400:
                detail = resp.json().get("detail", resp.text)
                st.error(f"Erreur API ({resp.status_code}) : {detail}")
            else:
                data = resp.json()
                proba = data["rain_probability"]
                level = data["risk_level"]
                st.markdown(
                    '<div class="gde-result" role="status" aria-live="polite">',
                    unsafe_allow_html=True,
                )
                st.subheader(f"Risque : {level}")
                st.metric("Probabilité de pluie", f"{proba * 100:.1f} %")
                st.write(
                    f"Date : **{data['date']}** · Région : **{data['region']}** · "
                    f"Mode : **{data['mode']}** · Seuil pluie : {data['threshold_mm']} mm"
                )
                st.progress(min(max(proba, 0.0), 1.0))
                st.caption(
                    "Interprétation : faible (<25 %), modéré (25–50 %), "
                    "élevé (50–75 %), très élevé (≥75 %)."
                )
                st.markdown("</div>", unsafe_allow_html=True)
        except requests.RequestException as exc:
            st.error(f"Échec de l'appel API : {exc}")

st.divider()
st.markdown(
    "### Accessibilité (MVP)\n"
    "- Labels explicites sur les champs\n"
    "- Contrastes élevés texte / fond\n"
    "- Annonces `aria-live` pour le résultat\n"
    "- Navigation clavier native Streamlit\n\n"
    "Voir `docs/accessibilite.md` pour les règles RGAA / WCAG prévues en phase ultérieure."
)
