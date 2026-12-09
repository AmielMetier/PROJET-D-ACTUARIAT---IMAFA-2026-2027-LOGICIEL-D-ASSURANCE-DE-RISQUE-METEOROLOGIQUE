"""
Charte graphique de l'application (« bulletin météo ») : en-tête, indicateurs, onglets, boutons.
Les couleurs de base et les polices sont définies dans .streamlit/config.toml ; ce module ajoute
ce que le thème Streamlit ne sait pas régler seul.
"""

import streamlit as st

INK = "#14213D"        # encre bleu nuit : texte, boutons
RAIN = "#2F6690"       # bleu pluie : accent, courbes
PAPER = "#F6F3EC"      # fond papier
PAPER_DARK = "#ECE6D8"  # barre latérale, encadrés
RULE = "#D9D1BF"       # filets
MUTED = "#6B6457"      # texte secondaire
BRICK = "#A63A2B"      # pertes, résultat sans assurance
SAGE = "#4F772D"       # années favorables
SAND = "#B8B2A7"       # années défavorables

_CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&display=swap');

/* En-tête façon bulletin */
.masthead {{ border-bottom: 3px double {INK}; padding-bottom: .9rem; margin-bottom: 1.2rem; }}
.masthead .kicker {{
    font-size: .72rem; letter-spacing: .18em; text-transform: uppercase; color: {MUTED};
    display: flex; justify-content: space-between; flex-wrap: wrap; gap: .4rem;
    border-bottom: 1px solid {RULE}; padding-bottom: .45rem; margin-bottom: .7rem;
}}
.masthead h1 {{
    font-family: 'Fraunces', serif; font-weight: 600; font-size: clamp(2rem, 1.3rem + 2.6vw, 3.2rem);
    line-height: 1.05; letter-spacing: -.02em; margin: 0; padding: 0; color: {INK};
}}
.masthead .lede {{ color: {MUTED}; margin: .55rem 0 0; font-size: .98rem; max-width: 46rem; }}

/* Titres de section : serif et filet fin */
h2, h3 {{ letter-spacing: -.01em; }}
[data-testid="stMarkdownContainer"] h3, [data-testid="stHeading"] h3 {{
    border-bottom: 1px solid {RULE}; padding-bottom: .35rem;
}}

/* Onglets : petites capitales, soulignement encre */
[data-baseweb="tab-list"] button p {{
    font-size: .78rem; letter-spacing: .12em; text-transform: uppercase; font-weight: 500;
}}

/* Indicateurs : filet supérieur, libellé en petites capitales, montant à chasse fixe */
[data-testid="stMetric"] {{
    border-top: 2px solid {INK}; padding-top: .55rem; background: transparent;
}}
[data-testid="stMetricLabel"] p {{
    /* pas de majuscules forcées : σ deviendrait Σ */
    font-size: .8rem !important; letter-spacing: .02em; color: {MUTED};
}}
[data-testid="stMetricValue"] {{
    font-family: 'IBM Plex Mono', monospace; font-size: clamp(1.2rem, .85rem + 1.2vw, 2rem);
    font-variant-numeric: tabular-nums;
}}
/* Montants lisibles à toutes les largeurs (sinon Streamlit tronque « 12 478,… ») */
[data-testid="stMetricValue"] div, [data-testid="stMetricLabel"] div, [data-testid="stMetricLabel"] p {{
    white-space: normal !important; overflow: visible !important; text-overflow: clip !important;
}}

/* Boutons : rectangles nets, texte en petites capitales */
.stButton button, .stDownloadButton button {{
    letter-spacing: .06em; font-weight: 500; padding: .55rem 1.1rem;
}}

/* Barre latérale : titres en petites capitales */
[data-testid="stSidebar"] h2 {{
    font-family: 'IBM Plex Sans', sans-serif; font-size: .78rem; letter-spacing: .16em;
    text-transform: uppercase; color: {MUTED}; border-bottom: 1px solid {RULE}; padding-bottom: .3rem;
}}

/* Encadrés d'information plus discrets */
[data-testid="stAlert"] {{ border-left: 3px solid currentColor; }}

/* Légendes et notes : texte secondaire */
[data-testid="stCaptionContainer"] {{ color: {MUTED}; }}
</style>
"""


def apply_style() -> None:
    """Injecte la feuille de style de l'application (à appeler une fois, en haut de app.py)."""
    st.markdown(_CSS, unsafe_allow_html=True)


def masthead(title: str, kicker_left: str, kicker_right: str, lede: str) -> None:
    """En-tête de la page, façon bulletin : surtitre, titre serif, chapô, double filet."""
    st.markdown(
        f"""<div class="masthead">
<div class="kicker"><span>{kicker_left}</span><span>{kicker_right}</span></div>
<h1>{title}</h1>
<p class="lede">{lede}</p>
</div>""",
        unsafe_allow_html=True,
    )
