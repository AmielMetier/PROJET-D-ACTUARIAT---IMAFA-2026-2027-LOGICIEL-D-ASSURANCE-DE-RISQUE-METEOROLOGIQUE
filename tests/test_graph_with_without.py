"""Graphique pluriannuel : résultat sans assurance et avec assurance (net de prime)."""
import pandas as pd

from src.visualisations import plot_results_with_without_insurance


def test_two_curves_with_annual_results():
    table = pd.DataFrame({
        "annee": [2020, 2021, 2022],
        "r_nass": [150000.0, 120000.0, 160000.0],
        "r_net": [148000.0, 130000.0, 155000.0],
    })
    fig = plot_results_with_without_insurance(table)
    curves = [t for t in fig.data if t.mode == "lines+markers"]
    assert [c.name.split(" (")[0] for c in curves] == ["Sans assurance", "Avec assurance, net de la prime"]
    assert list(curves[0].y) == table["r_nass"].tolist()
    assert list(curves[1].y) == table["r_net"].tolist()
    zones = [t for t in fig.data if t.fill == "toself"]
    assert len(zones) == 2  # une zone entre chaque paire d'années
