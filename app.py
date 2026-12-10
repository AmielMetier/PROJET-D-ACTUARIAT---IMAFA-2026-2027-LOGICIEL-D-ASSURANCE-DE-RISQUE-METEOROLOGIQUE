"""
Application Web de Tarification & d'Analyse d'Assurance Météorologique.
Projet d'Actuariat - IMAFA 2026-2027.
"""

from datetime import date, timedelta
import streamlit as st
import pandas as pd

from src.simulation import ClientProfile, WEEKDAYS_FR, open_days_count
from src.pricing import price_contract_historical, split_into_coverage_periods, coverage_end
from src.backtesting import run_retrospective_analysis, run_multi_year_backtest
from src.visualisations import (
    plot_retrospective_comparison, plot_cumulative_results, plot_multi_year_backtest,
    plot_results_with_without_insurance,
)
from src.pdf_generator import generate_devis_pdf, make_quote_ref
from src.weather_api import get_coordinates, WeatherAPIError
from src.weather_cache import fetch_precipitation_cached, fetched_label, last_data_label
from src.formatting import fmt_eur, fmt_num, fmt_pct
from src.cities import CITY_CHOICES
from src.bias_correction import find_calibration, correct_dataframe
from src.style import apply_style, masthead

st.set_page_config(
    page_title="Assurance Risque Météorologique | IMAFA",
    layout="wide",
    initial_sidebar_state="auto",  # ouverte sur ordinateur, repliée sur téléphone
)

# Première année disponible dans les archives Open-Meteo
FIRST_ARCHIVE_YEAR = 1940
# Les archives Open-Meteo sont publiées avec quelques jours de retard
ARCHIVE_DELAY_DAYS = 7
LAST_FULL_YEAR = date.today().year - 1



@st.cache_data(ttl=24 * 3600, show_spinner=False)
def locate(city_name: str):
    """Géocodage mis en cache : la localité ne change pas d'un calcul à l'autre."""
    return get_coordinates(city_name)


def missing_days_warning(n_missing: int) -> None:
    """Avertit l'utilisateur quand des jours sans donnée ont été comptés comme secs."""
    if n_missing > 0:
        st.warning(
            f"{n_missing} jour(s) sans donnée météo dans l'historique utilisé : ils sont comptés comme "
            f"des jours sans pluie, ce qui peut sous-estimer légèrement la prime."
        )


def source_note(calibration) -> str:
    """Phrase décrivant la source de pluie utilisée (corrigée ou brute)."""
    if calibration:
        return f"Pluie corrigée par quantiles sur la station {calibration['station_name']}."
    return "Pluie de réanalyse brute (non corrigée)."


def require_location(coords, city_name: str):
    """Renvoie les coordonnées ou lève une erreur lisible si la ville est introuvable."""
    if not coords:
        raise ValueError(f"Impossible de localiser la ville « {city_name} ». Veuillez vérifier l'orthographe.")
    return coords


# En-tête principal (charte graphique : src/style.py et .streamlit/config.toml)
apply_style()
masthead(
    "Assurance pluie pour commerçants",
    "Logiciel d'assurance de risque météorologique · IMAFA 2026-2027",
    "Enseignant : Marius AKRE",
    "Une prime calculée sur la pluie réellement tombée ces dernières années, un devis prêt à signer, "
    "et le rejeu du contrat sur les années passées pour voir s'il aurait valu la peine.",
)

# ---------------------------------------------------------------------------
# Barre latérale : profil du client et paramètres actuariels (communs aux deux onglets)
# ---------------------------------------------------------------------------
st.sidebar.header("Profil & souscription")
city = st.sidebar.selectbox(
    "Ville du commerce",
    options=CITY_CHOICES,
    index=CITY_CHOICES.index("Nice"),
    accept_new_options=True,
    placeholder="Choisir ou taper une ville",
    help="Choisissez une ville dans la liste, ou tapez le nom de n'importe quelle autre ville puis validez avec Entrée.",
) or "Nice"

# Localité réellement retenue pour la météo : affichée pour lever toute ambiguïté (villes homonymes)
location, location_error = None, None
try:
    location = locate(city)
except WeatherAPIError as e:
    location_error = str(e)
if location:
    st.sidebar.caption(
        f"Point de grille météo : **{location[2]}** ({fmt_num(location[0], 3)}° ; {fmt_num(location[1], 3)}°)"
    )
elif location_error:
    st.sidebar.caption("Localité non vérifiée : service météo injoignable pour le moment.")
else:
    st.sidebar.error(f"Ville « {city} » introuvable.")

ca_max = st.sidebar.number_input("Chiffre d'affaires max. journalier (€)", min_value=100.0, value=1000.0, step=50.0)
cf = st.sidebar.number_input(
    "Coûts fixes journaliers (€)",
    min_value=10.0,
    max_value=ca_max - 1.0,
    value=min(400.0, ca_max - 1.0),
    step=20.0,
    help="Doivent rester inférieurs au chiffre d'affaires maximum (CA > Cf).",
)
pl_pivot = st.sidebar.number_input("Niveau de pluie pivot (mm)", min_value=1.0, value=10.0, step=0.5)
sub_date = st.sidebar.date_input("Date de souscription", value=date.today(), min_value=date.today())
closed_days = st.sidebar.multiselect(
    "Jours de fermeture hebdomadaire",
    options=list(range(7)),
    format_func=lambda d: WEEKDAYS_FR[d],
    placeholder="Ouvert 7 jours sur 7",
    help=("Un jour de fermeture ne fait ni chiffre d'affaires ni coûts fixes et n'est pas indemnisé, même s'il pleut. "
          "Les coûts fixes s'entendent alors par jour d'ouverture (coûts fixes annuels ÷ nombre de jours ouverts) : "
          "par exemple 400 € × 365 ÷ 313 ≈ 466 € pour un commerce fermé le dimanche."),
)

profile = ClientProfile(
    ca_max=float(ca_max),
    cf=float(cf),
    pl_pivot=float(pl_pivot),
    city=city,
    subscription_date=str(sub_date),
    closed_weekdays=tuple(closed_days),
)
open_days = open_days_count(sub_date, 365, profile)

seuil_critique = profile.pl_pivot * (1 - profile.cf / profile.ca_max)
st.sidebar.info(
    f"**Seuil de perte journalière** : à partir de **{fmt_num(seuil_critique)} mm** de pluie, "
    f"le résultat d'exploitation devient négatif et l'assurance s'active."
    + (f" Jours d'ouverture couverts sur l'année : **{open_days}** sur 365." if profile.closed_weekdays else "")
)

st.sidebar.header("Paramètres actuariels")
hist_years = st.sidebar.slider(
    "Années d'historique météo utilisées pour tarifer", min_value=5, max_value=30, value=15,
    help=("15 ans par défaut : testé sur 2001-2025 à Nice, Brest et Strasbourg, c'est la longueur qui prédit le mieux "
          "les indemnités suivantes. Moins d'années rend la prime instable ; plus d'années la met en retard sur "
          "l'évolution du climat (détails dans le guide, section 4)."),
)
safety_beta = st.sidebar.slider(
    "Chargement de sécurité β (× écart-type)",
    min_value=0.0, max_value=1.0, value=0.30, step=0.05,
    help=("Prime chargée = E[I] + β × σ(I) : plus les indemnités annuelles sont irrégulières, plus le chargement est élevé. "
          "0,30 par défaut : sans chargement (β = 0), le produit aurait perdu de l'argent sur 2001-2025 à Nice, Brest et "
          "Strasbourg ; avec 0,30 il est rentable à Nice et Strasbourg (justification détaillée dans le guide)."),
)
expense_rate = st.sidebar.slider("Frais de gestion & marge commerciale (%)", min_value=5, max_value=30, value=15) / 100.0

# Correction du biais de la réanalyse, calée sur la station au sol la plus proche (guide, section 5)
calibration = find_calibration(city, *(location[:2] if location else (None, None)))
if calibration:
    # Activée par défaut seulement là où elle a rapproché le tarif de la station sur 2014-2025 (guide, section 5)
    recommended = calibration.get("recommended", True)
    use_correction = st.sidebar.toggle(
        "Corriger la pluie sur une station au sol", value=recommended,
        key=f"correction_{calibration['station_id']}_{calibration['city']}",
        help=("La réanalyse Open-Meteo compte trop de jours de bruine et lisse les fortes pluies. La correction "
              "par quantiles recale sa distribution sur les relevés de la station la plus proche (2001-2025)."),
    )
    note = "" if use_correction else " Correction désactivée : pluie brute."
    if not recommended:
        note += (" Désactivée par défaut pour cette ville : testée sur 2014-2025, elle n'y a pas rapproché "
                 "le tarif de la station.")
    st.sidebar.caption(
        f"Station de référence : **{calibration['station_name']}** ({fmt_num(calibration['distance_km'], 0)} km, "
        f"GHCN {calibration['station_id']})." + note
    )
else:
    use_correction = False
    st.sidebar.caption("Aucune station de référence pour cette localité : pluie de réanalyse non corrigée.")
active_calibration = calibration if use_correction else None

# Empreinte des paramètres qui influencent les calculs : sert à détecter des résultats périmés
params_key = (
    profile.city.strip().lower(), profile.ca_max, profile.cf, profile.pl_pivot, profile.closed_weekdays,
    hist_years, safety_beta, expense_rate, use_correction
)

tab_pricing, tab_retro, tab_guide = st.tabs([
    "Tarification & devis",
    "Analyse rétrospective",
    "Guide"
])

# ---------------------------------------------------------------------------
# ONGLET 1 : PRICING & DEVIS
# ---------------------------------------------------------------------------
with tab_pricing:
    st.subheader("Tarification du contrat")
    st.write(
        "Calcul de la prime annuelle pure et commerciale à partir de l'historique météorologique réel, "
        "récupéré au moment du calcul. Les paramètres se règlent dans la barre latérale."
    )
    pricing_key = params_key + (profile.subscription_date,)

    if st.button("Récupérer les données météo temps réel & Calculer la prime", type="primary"):
        with st.spinner("Interrogation de l'API Météo et calcul actuariel en cours..."):
            try:
                lat, lon, official_name = require_location(locate(profile.city), profile.city)

                # Historique : périodes de 365 jours commençant au jour/mois de la souscription
                latest_available = date.today() - timedelta(days=ARCHIVE_DELAY_DAYS)
                first_year = latest_available.year - hist_years - 1
                raw, fetched_at = fetch_precipitation_cached(
                    lat, lon, f"{first_year}-01-01", latest_available.isoformat()
                )
                df_precip = correct_dataframe(raw, active_calibration)
                periods = split_into_coverage_periods(
                    df_precip, sub_date.month, sub_date.day, first_year, latest_available.year
                )
                kept_years = sorted(periods)[-hist_years:]
                periods = {yr: periods[yr] for yr in kept_years}
                if not periods:
                    raise ValueError("Aucune période historique complète disponible pour cette localisation.")

                pricing_res = price_contract_historical(
                    {yr: p["precipitation"] for yr, p in periods.items()},
                    profile,
                    safety_beta=safety_beta,
                    expense_rate=expense_rate
                )
                first_p, last_p = periods[kept_years[0]], periods[kept_years[-1]]
                st.session_state["pricing"] = {
                    "key": pricing_key,
                    "profile": profile,
                    "res": pricing_res,
                    "station": official_name,
                    "coords": (lat, lon),
                    "history_label": f"{first_p['start']:%d/%m/%Y} au {last_p['end']:%d/%m/%Y} ({len(periods)} années)",
                    "correction": source_note(active_calibration),
                    "fetched": f"{fetched_label(fetched_at)} {last_data_label(raw)}",
                    "missing_days": sum(p["missing_days"] for p in periods.values()),
                }
            except (WeatherAPIError, ValueError) as e:
                st.error(str(e))

    pricing = st.session_state.get("pricing")
    if pricing and pricing["key"] != pricing_key:
        st.warning(
            "Les paramètres ont changé depuis le dernier calcul : cliquez à nouveau sur le bouton "
            "pour recalculer la prime avant d'éditer le devis."
        )
    elif pricing:
        res = pricing["res"]
        st.divider()
        st.caption(
            f"Couverture du **{sub_date:%d/%m/%Y}** au **{coverage_end(sub_date):%d/%m/%Y}**. Le "
            f"tarif est établi sur les périodes équivalentes du {pricing['history_label']}, "
            f"au point de grille de {pricing['station']}. {pricing['correction']} {pricing['fetched']}"
        )
        if res["n_years"] < hist_years:
            st.info(f"Seules {res['n_years']} années complètes étaient disponibles (sur {hist_years} demandées).")
        missing_days_warning(pricing["missing_days"])

        m1, m2, m3 = st.columns(3)
        m1.metric("Prime pure E[I]", fmt_eur(res["pure_premium"]))
        m2.metric("Écart-type des indemnités σ", fmt_eur(res["std_indemnity"]))
        m3.metric("Prime commerciale annuelle", fmt_eur(res["commercial_premium"]))
        m4, m5, m6 = st.columns(3)
        m4.metric("VaR 95 % des indemnités", fmt_eur(res["var_95"]),
                  help=("Montant d'indemnités annuelles dépassé en moyenne une année sur vingt (95e centile historique). "
                       "Indicatif seulement : estimé sur 15 années environ, ce centile repose presque entièrement sur les "
                       "deux plus fortes années et varie fortement d'une période à l'autre. Il n'entre pas dans le calcul de la prime."))
        m5.metric("Pire année historique", fmt_eur(res["max_historical_claim"]))
        m6.metric("Chargement de sécurité β·σ", fmt_eur(res["safety_loading"]))
        st.caption(
            f"Prime commerciale = (E[I] + β·σ) / (1 − frais) = ({fmt_eur(res['pure_premium'])} + "
            f"{fmt_num(safety_beta)} × {fmt_eur(res['std_indemnity'])}) / (1 − {fmt_pct(expense_rate)})."
        )

        st.subheader("Devis")
        c1, c2 = st.columns(2)
        client_name = c1.text_input("Nom et prénom du client", placeholder="ex. Marie Dupont")
        company_name = c2.text_input("Raison sociale du commerce", placeholder="ex. SARL Les Glaces du Port")
        quote_ref = make_quote_ref(pricing["profile"])
        pdf_bytes = generate_devis_pdf(
            pricing["profile"], res,
            quote_ref=quote_ref,
            station_label=pricing["station"],
            correction_label=pricing["correction"],
            history_label=pricing["history_label"],
            client_name=client_name.strip(),
            company_name=company_name.strip(),
        )
        st.download_button(
            label=f"Télécharger le Devis {quote_ref} (PDF)",
            data=pdf_bytes,
            file_name=f"Devis_Assurance_Meteo_{quote_ref}.pdf",
            mime="application/pdf"
        )

# ---------------------------------------------------------------------------
# ONGLET 2 : ANALYSE RÉTROSPECTIVE
# ---------------------------------------------------------------------------
with tab_retro:
    st.subheader("Analyse rétrospective")
    st.write(
        "Pour une année passée *a*, le logiciel calcule la prime qu'il aurait proposée au 1er janvier de *a* "
        f"(avec les {hist_years} années précédentes uniquement, β = {fmt_num(safety_beta)}, frais {fmt_pct(expense_rate)}), "
        "puis la compare à ce qui s'est réellement passé pendant l'année."
    )
    if active_calibration:
        st.caption(
            "La correction de la pluie est calée sur les relevés de 2001 à 2025 : pour une année passée, elle utilise donc "
            "un peu d'information postérieure : la forme de la distribution des pluies. La pluie de l'année étudiée reste celle de la réanalyse. "
            "Pour une rétrospective strictement a priori, désactivez la correction dans la barre latérale."
        )

    # --- A. Une année ---
    st.markdown("#### A. Une année passée")
    test_year = int(st.number_input(
        "Sélectionner une année passée (a)",
        min_value=FIRST_ARCHIVE_YEAR + 2,
        max_value=LAST_FULL_YEAR,
        value=1998
    ))
    prior_start_year = max(FIRST_ARCHIVE_YEAR, test_year - hist_years)
    single_key = params_key + (test_year,)

    if st.button(f"Lancer l'analyse rétrospective sur l'année {test_year}"):
        with st.spinner(f"Récupération de la météo de {prior_start_year} à {test_year} pour {profile.city}..."):
            try:
                lat, lon, official_name = require_location(locate(profile.city), profile.city)
                raw, fetched_at = fetch_precipitation_cached(lat, lon, f"{prior_start_year}-01-01", f"{test_year}-12-31")
                df_all = correct_dataframe(raw, active_calibration)
                # Années civiles : le contrat rétrospectif est souscrit au 1er janvier de l'année a
                periods = split_into_coverage_periods(df_all, 1, 1, prior_start_year, test_year)
                if test_year not in periods:
                    raise ValueError(f"Données météo incomplètes pour l'année {test_year} : analyse impossible.")

                # Tarification a priori sur les années strictement antérieures à a
                prior = {yr: p for yr, p in periods.items() if yr < test_year}
                retro_pricing = price_contract_historical(
                    {yr: p["precipitation"] for yr, p in prior.items()},
                    profile,
                    safety_beta=safety_beta,
                    expense_rate=expense_rate
                )
                premium = retro_pricing["commercial_premium"]

                # Résultats a posteriori sur l'année a
                year_period = periods[test_year]
                analysis = run_retrospective_analysis(year_period["precipitation"], profile, premium)
                analysis["details_journaliers"]["date"] = pd.date_range(
                    year_period["start"], year_period["end"], freq="D"
                )
                st.session_state["retro_single"] = {
                    "key": single_key,
                    "year": test_year,
                    "station": official_name,
                    "pricing": retro_pricing,
                    "n_prior": len(prior),
                    "correction": source_note(active_calibration),
                    "fetched": fetched_label(fetched_at),
                    "analysis": analysis,
                    "missing_days": sum(p["missing_days"] for p in periods.values()),
                }
            except (WeatherAPIError, ValueError) as e:
                st.error(str(e))

    retro = st.session_state.get("retro_single")
    if retro and retro["key"] != single_key:
        st.info("Les paramètres ont changé depuis la dernière analyse : relancez-la pour mettre à jour les résultats.")
    elif retro:
        a = retro["year"]
        analysis = retro["analysis"]
        premium = analysis["premium"]
        st.caption(f"Point de grille météo : {retro['station']}. {retro['correction']} {retro['fetched']}")
        missing_days_warning(retro["missing_days"])
        st.metric(f"Prime calculée a priori début {a} (P_a)", fmt_eur(premium))
        st.caption(
            f"Prime pure {fmt_eur(retro['pricing']['pure_premium'])} sur {retro['n_prior']} années d'historique."
        )
        if retro["n_prior"] < hist_years:
            st.warning(
                f"Prime estimée sur {retro['n_prior']} années d'historique seulement (sur {hist_years} demandées) : "
                f"les archives météo commencent en {FIRST_ARCHIVE_YEAR}. Ce tarif est peu fiable, "
                f"choisissez de préférence une année à partir de {FIRST_ARCHIVE_YEAR + hist_years}."
            )

        r1, r2 = st.columns(2)
        r1.metric("Résultat non assuré (R_nass)", fmt_eur(analysis["r_nass"]))
        r2.metric("Résultat garanti brut (R_ass)", fmt_eur(analysis["r_ass"]))
        r3, r4 = st.columns(2)
        r3.metric("Indemnités reçues (pertes évitées)", fmt_eur(analysis["pertes_evitees"]))
        r4.metric("Résultat net assuré (R_ass − P_a)", fmt_eur(analysis["r_net"]),
                  delta=f"{fmt_eur(analysis['gain_net_client'], signed=True)} vs non assuré")

        if analysis["est_favorable"]:
            st.success(
                f"**Conclusion : s'assurer aurait été favorable au client en {a}.** "
                f"La prime payée a priori ({fmt_eur(premium, 0)}) a été inférieure aux pertes évitées "
                f"({fmt_eur(analysis['pertes_evitees'], 0)}), soit un gain net de **{fmt_eur(analysis['gain_net_client'], 0, signed=True)}**."
            )
        else:
            st.warning(
                f"**Conclusion : s'assurer n'aurait pas été favorable au client en {a}.** "
                f"La prime payée a priori ({fmt_eur(premium, 0)}) a dépassé les pertes évitées "
                f"({fmt_eur(analysis['pertes_evitees'], 0)}) : écart de **{fmt_eur(analysis['gain_net_client'], 0)}** pour le client."
            )

        st.plotly_chart(plot_retrospective_comparison(analysis, a), width="stretch", theme=None)
        st.plotly_chart(plot_cumulative_results(analysis["details_journaliers"], a), width="stretch", theme=None)

    # --- B. Plusieurs années ---
    st.divider()
    st.markdown("#### B. Sur plusieurs années")
    st.write(
        "Chaque année de la plage est tarifée a priori, puis comparée aux indemnités réellement versées. "
        "On obtient ainsi le ratio sinistres / primes du produit et la part des années où s'assurer aurait été favorable."
    )
    min_multi = FIRST_ARCHIVE_YEAR + 2
    year_range = st.slider(
        "Plage d'années à rejouer",
        min_value=min_multi, max_value=LAST_FULL_YEAR,
        value=(max(min_multi, LAST_FULL_YEAR - 24), LAST_FULL_YEAR),
    )
    multi_key = params_key + (year_range,)

    if st.button(f"Lancer l'analyse sur {year_range[0]}–{year_range[1]}"):
        first_needed = max(FIRST_ARCHIVE_YEAR, year_range[0] - hist_years)
        with st.spinner(f"Récupération de la météo de {first_needed} à {year_range[1]} pour {profile.city}..."):
            try:
                lat, lon, official_name = require_location(locate(profile.city), profile.city)
                raw, fetched_at = fetch_precipitation_cached(lat, lon, f"{first_needed}-01-01", f"{year_range[1]}-12-31")
                df_all = correct_dataframe(raw, active_calibration)
                periods = split_into_coverage_periods(df_all, 1, 1, first_needed, year_range[1])
                backtest = run_multi_year_backtest(
                    periods, profile, list(range(year_range[0], year_range[1] + 1)),
                    hist_years=hist_years, safety_beta=safety_beta, expense_rate=expense_rate,
                )
                if backtest["summary"] is None:
                    raise ValueError("Pas assez de données météo complètes sur cette plage d'années.")
                st.session_state["retro_multi"] = {
                    "key": multi_key,
                    "station": official_name,
                    "range": year_range,
                    "correction": source_note(active_calibration),
                    "fetched": fetched_label(fetched_at),
                    "backtest": backtest,
                }
            except (WeatherAPIError, ValueError) as e:
                st.error(str(e))

    multi = st.session_state.get("retro_multi")
    if multi and multi["key"] != multi_key:
        st.info("Les paramètres ont changé depuis la dernière analyse : relancez-la pour mettre à jour les résultats.")
    elif multi:
        summary, table = multi["backtest"]["summary"], multi["backtest"]["table"]
        st.caption(f"Point de grille météo : {multi['station']}, {summary['n_years']} années rejouées. "
                   f"{multi['correction']} {multi['fetched']}")
        short_history = table[table["annees_historique"] < hist_years]
        if not short_history.empty:
            st.warning(
                f"{len(short_history)} année(s) tarifée(s) avec moins de {hist_years} années d'historique "
                f"(jusqu'à {int(short_history['annee'].max())}) : les archives météo commencent en {FIRST_ARCHIVE_YEAR}. "
                f"Leurs primes sont peu fiables."
            )
        k1, k2, k3 = st.columns(3)
        k1.metric("Ratio sinistres / primes (S/P)", fmt_pct(summary["loss_ratio"]),
                  help="Indemnités versées / primes encaissées sur la période. Sous 100 %, le produit est rentable pour l'assureur.")
        k2.metric("Années favorables au client", fmt_pct(summary["share_favorable"]),
                  help="Part des années où les indemnités ont dépassé la prime payée.")
        k3.metric("Gain cumulé du client", fmt_eur(summary["cumulative_client_gain"], 0),
                  help="Somme des (indemnités − prime) : négatif si, au total, l'assurance a coûté plus qu'elle n'a rapporté.")
        k4, k5 = st.columns(2)
        k4.metric("Total des primes", fmt_eur(summary["total_premiums"], 0))
        k5.metric("Total des indemnités", fmt_eur(summary["total_indemnities"], 0))

        st.plotly_chart(plot_multi_year_backtest(table), width="stretch", theme=None)
        st.caption("Barres vertes : années où les indemnités ont dépassé la prime (assurance favorable au client).")

        st.plotly_chart(plot_results_with_without_insurance(table), width="stretch", theme=None)
        st.caption(
            "Zone verte : années où le résultat assuré, net de la prime, dépasse le résultat sans assurance. "
            f"En moyenne : {fmt_eur(table['r_nass'].mean(), 0)} sans assurance, {fmt_eur(table['r_net'].mean(), 0)} avec. "
            f"Pire année : {fmt_eur(table['r_nass'].min(), 0)} sans assurance, {fmt_eur(table['r_net'].min(), 0)} avec. "
            f"Écart-type du résultat : {fmt_eur(table['r_nass'].std(), 0)} sans assurance, "
            f"{fmt_eur(table['r_net'].std(), 0)} avec."
        )
        with st.expander("Détail année par année"):
            shown = pd.DataFrame({
                "Année": table["annee"].astype(str),
                "Prime a priori": table["prime"].map(lambda v: fmt_eur(v, 0)),
                "Indemnités": table["indemnites"].map(lambda v: fmt_eur(v, 0)),
                "R non assuré": table["r_nass"].map(lambda v: fmt_eur(v, 0)),
                "R net assuré": table["r_net"].map(lambda v: fmt_eur(v, 0)),
                "Favorable": table["favorable"].map({True: "oui", False: "non"}),
            })
            st.dataframe(shown, hide_index=True, width="stretch")

# ---------------------------------------------------------------------------
# ONGLET 3 : GUIDE
# ---------------------------------------------------------------------------
with tab_guide:
    st.subheader("Guide et modèle")
    st.markdown("""
    ### Modèle
    Pour chaque jour $t$ :
    - $CA_t^{pl} = f_t^{pl} \\times CA$, avec $f_t^{pl} = \\frac{\\overline{pl} - pl_t}{\\overline{pl}}$ (0 au-delà du pivot, 1 sans pluie)
    - $R_t^{pl} = CA_t^{pl} - Cf$
    - indemnité : $I_t = \\max(0, -R_t^{pl})$, ce qui garantit un résultat journalier $\\geq 0$
    - jours de fermeture (facultatifs) : ni chiffre d'affaires, ni coûts fixes, ni indemnité, et $Cf$ est alors le
      coût fixe par jour d'ouverture
    - seuil de perte : $pl_{seuil} = \\overline{pl} \\left(1 - \\frac{Cf}{CA}\\right)$

    ### Tarification
    - On rejoue l'indemnité annuelle $I = \\sum_t I_t$ sur les N années d'historique.
    - Prime commerciale $= \\dfrac{E[I] + \\beta \\, \\sigma(I)}{1 - \\text{frais}}$ (principe de l'écart-type).

    ### Utilisation
    1. Barre latérale : le profil du commerce (ville, CA max, coûts fixes, pluie pivot, date de souscription,
       jours de fermeture) et les paramètres actuariels (historique, β, frais). La localité météo retenue
       s'affiche sous la ville.
    2. Tarification : la prime couvre les 365 jours qui suivent la souscription, et elle est estimée sur les
       mêmes périodes des années passées. Il suffit ensuite de saisir le nom et la raison sociale pour
       télécharger le devis PDF.
    3. Analyse rétrospective : une année passée *a* (prime calculée au 1er janvier de *a* avec uniquement les
       années précédentes), ou une plage d'années (ratio sinistres / primes, part des années favorables).

    ### Source météo et limites
    La pluie est téléchargée au moment du calcul, puis gardée 12 heures en mémoire, car l'archive n'est mise à
    jour qu'une fois par jour. L'heure du téléchargement s'affiche sous chaque résultat, et l'onglet Tarification
    indique aussi le dernier jour de pluie disponible.

    Elle vient d'Open-Meteo, qui utilise les réanalyses ERA5 / ERA5-Land. Ce sont des valeurs calculées sur un
    point de grille d'environ 10 à 25 km, et non des relevés de station au sol. Les réanalyses lissent les fortes
    pluies et comptent trop de jours de pluie faible. Or, dans ce modèle, toute pluie réduit le chiffre
    d'affaires, donc le nombre de jours pluvieux et l'intensité des épisodes comptent directement dans la prime.
    Face à la station de Nice-aéroport sur 2001-2025, cette source compte presque deux fois plus de jours de pluie
    et donne une prime environ 13 % plus élevée. Les bonnes et les mauvaises années restent les mêmes
    (corrélation de 0,87).

    Correction : la pluie peut être recalée sur la station au sol la plus proche par la méthode des quantiles
    (25 villes du menu). Calée sur 2001-2013 et testée sur 2014-2025, elle divise presque par deux l'écart moyen
    des indemnités avec les stations (de 24 % à 13 %). Elle est activée par défaut dans les 14 villes où elle a
    amélioré le tarif, et désactivée dans les 11 autres. Le détail est dans la section 5 du guide.
    """)
