"""
Module de Visualisations Interactives (Plotly).
Fournit des graphiques pour l'analyse rétrospective et l'analyse de risque.
"""

from typing import Dict, Any
import plotly.graph_objects as go
import pandas as pd

from .formatting import fmt_eur
from .style import INK, RAIN, RULE, MUTED, BRICK, SAGE, SAND

OCHRE = "#B87333"


def _bulletin(fig: go.Figure, **layout) -> go.Figure:
    """Mise en page commune « bulletin météo » : fond papier transparent, encre, filets fins."""
    axis = dict(gridcolor=RULE, linecolor=INK, zeroline=False, ticks="outside", tickcolor=RULE,
                title_font=dict(size=12, color=MUTED))
    fig.update_layout(
        template="plotly_white",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="IBM Plex Sans, sans-serif", color=INK, size=13),
        title_font=dict(family="Fraunces, serif", size=19, color=INK),
        hoverlabel=dict(bgcolor="#FFFDF8", bordercolor=RULE, font=dict(family="IBM Plex Sans, sans-serif", color=INK)),
        margin=dict(t=105, l=10, r=10, b=10),
        title_x=0, title_xanchor="left", title_y=.97, title_yanchor="top",
        **layout,
    )
    fig.update_xaxes(**axis)
    fig.update_yaxes(**axis)
    return fig


def plot_retrospective_comparison(analysis: Dict[str, Any], year: int) -> go.Figure:
    """
    Graphique en barres comparant R_nass, R_ass, Prime P et R_net.
    """
    categories = [
        "Sans assurance (R_nass)",
        "Garanti, avant prime (R_ass)",
        "Prime payée (P)",
        "Avec assurance, net de prime (R_net)"
    ]
    values = [
        analysis["r_nass"],
        analysis["r_ass"],
        analysis["premium"],
        analysis["r_net"]
    ]
    colors = [BRICK, SAGE, OCHRE, RAIN]

    fig = go.Figure(data=[
        go.Bar(
            x=categories,
            y=values,
            marker_color=colors,
            text=[fmt_eur(v, 0) for v in values],
            textposition="auto",
            textfont=dict(family="IBM Plex Mono, monospace")
        )
    ])
    _bulletin(fig,
        title=f"Bilan de l'année {year}",
        yaxis_title="Montant (€)",
        height=450
    )
    return fig


def plot_cumulative_results(df_details: pd.DataFrame, year: int) -> go.Figure:
    """
    Courbes d'évolution cumulée jour par jour sur l'année choisie.
    """
    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=df_details["date"] if "date" in df_details.columns else df_details.index,
        y=df_details["cum_r_nass"],
        mode="lines",
        name="Sans assurance",
        line=dict(color=BRICK, width=2, dash="dash")
    ))

    fig.add_trace(go.Scatter(
        x=df_details["date"] if "date" in df_details.columns else df_details.index,
        y=df_details["cum_r_net"],
        mode="lines",
        name="Avec assurance, net de la prime",
        line=dict(color=RAIN, width=2.5)
    ))

    _bulletin(fig,
        title=f"Résultat cumulé jour après jour ({year})",
        xaxis_title="Date",
        yaxis_title="Résultat cumulé (€)",
        hovermode="x unified",
        height=450
    )
    return fig


def plot_multi_year_backtest(table: pd.DataFrame) -> go.Figure:
    """
    Primes calculées a priori contre indemnités réellement versées, année par année.
    Les barres vertes marquent les années où s'assurer aurait été favorable au client.
    """
    colors = [SAGE if fav else SAND for fav in table["favorable"]]
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=table["annee"],
        y=table["indemnites"],
        name="Indemnités versées (a posteriori)",
        marker_color=colors,
        customdata=[fmt_eur(v, 0) for v in table["indemnites"]],
        hovertemplate="%{customdata}<extra>Indemnités</extra>",
    ))
    fig.add_trace(go.Scatter(
        x=table["annee"],
        y=table["prime"],
        name="Prime calculée a priori",
        mode="lines+markers",
        line=dict(color=INK, width=2.5),
        customdata=[fmt_eur(v, 0) for v in table["prime"]],
        hovertemplate="%{customdata}<extra>Prime</extra>",
    ))
    _bulletin(fig,
        title="Prime a priori et indemnités par année",
        xaxis_title="Année",
        yaxis_title="Montant (€)",
        hovermode="x unified",
        height=450,
        legend=dict(orientation="h", yanchor="bottom", y=1.01, xanchor="left", x=0, bgcolor="rgba(0,0,0,0)"),
    )
    return fig


def plot_results_with_without_insurance(table: pd.DataFrame) -> go.Figure:
    """
    Vue d'ensemble sur plusieurs années : résultat annuel sans assurance (R_nass) et avec assurance,
    net de la prime payée (R_ass − P_a). La zone entre les courbes est verte les années où
    l'assurance a amélioré le résultat, grise sinon.
    """
    years = table["annee"].tolist()
    r_nass = table["r_nass"].tolist()
    r_net = table["r_net"].tolist()
    fig = go.Figure()

    # Zone entre les deux courbes, année par année (verte si l'assurance a été favorable)
    for i in range(len(years) - 1):
        favorable = (r_net[i] + r_net[i + 1]) > (r_nass[i] + r_nass[i + 1])
        fig.add_trace(go.Scatter(
            x=[years[i], years[i + 1], years[i + 1], years[i]],
            y=[r_nass[i], r_nass[i + 1], r_net[i + 1], r_net[i]],
            fill="toself", mode="none", hoverinfo="skip", showlegend=False,
            fillcolor="rgba(79, 119, 45, 0.20)" if favorable else "rgba(184, 178, 167, 0.28)",
        ))

    diff = [fmt_eur(n - s, 0) for n, s in zip(r_net, r_nass)]
    fig.add_trace(go.Scatter(
        x=years, y=r_nass, name="Sans assurance (R_nass)", mode="lines+markers",
        line=dict(color=BRICK, width=2.5, dash="dash"),
        customdata=[fmt_eur(v, 0) for v in r_nass],
        hovertemplate="%{customdata}<extra>Sans assurance</extra>",
    ))
    fig.add_trace(go.Scatter(
        x=years, y=r_net, name="Avec assurance, net de la prime (R_ass − P)", mode="lines+markers",
        line=dict(color=RAIN, width=2.5),
        customdata=list(zip([fmt_eur(v, 0) for v in r_net], diff)),
        hovertemplate="%{customdata[0]} (écart : %{customdata[1]})<extra>Avec assurance</extra>",
    ))
    _bulletin(fig,
        title="Résultat annuel du commerce : sans assurance et avec assurance",
        xaxis_title="Année",
        yaxis_title="Résultat annuel (€)",
        hovermode="x unified",
        height=450,
        legend=dict(orientation="h", yanchor="bottom", y=1.01, xanchor="left", x=0, bgcolor="rgba(0,0,0,0)"),
    )
    return fig
