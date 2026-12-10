# Logiciel d'assurance de risque météorologique

Projet d'actuariat, Polytech Nice Sophia (MAM, parcours IMAFA 2026-2027).  
Enseignant : Marius AKRE

## Application en ligne

[https://ggg-imafa-logiciel-d-assurance-de-risque-meteorologique.streamlit.app/](https://ggg-imafa-logiciel-d-assurance-de-risque-meteorologique.streamlit.app/)

L'application s'ouvre dans un navigateur, sur ordinateur ou sur téléphone, sans rien installer. Le QR code ci-dessous mène à la même adresse :

<img src="docs/figures/qr_application.png" alt="QR code vers l'application en ligne" width="180">

> L'hébergement gratuit (Streamlit Community Cloud) met l'application en veille après quelques jours sans visite. Il faut alors cliquer sur « Yes, get this app back up! » et attendre environ une minute.

## Aperçu

Les captures ont été faites avec un client fictif (Camille Exemple, SARL Glacier Exemple), à Nice, avec les paramètres par défaut.

Tarification et devis : le profil du commerce et les paramètres actuariels se règlent dans la barre latérale, et la prime est calculée sur la météo réelle.

<img src="docs/figures/capture_tarification.png" alt="Onglet Tarification : prime pure, écart-type, VaR 95 %, prime commerciale et champs du devis" width="100%">

<table>
<tr>
<td width="62%">Devis PDF téléchargé depuis l'application<br><img src="docs/figures/capture_devis.png" alt="Devis PDF : souscripteur, garantie, détail de la prime et zone de signature" width="100%"></td>
<td width="38%">Sur téléphone (barre latérale repliée)<br><img src="docs/figures/capture_mobile.png" alt="Application affichée sur un écran de téléphone" width="100%"></td>
</tr>
</table>

Analyse rétrospective sur une année : prime calculée a priori au 1er janvier 1998, puis résultats réels de l'année.

<img src="docs/figures/capture_retrospective_annee.png" alt="Analyse rétrospective de 1998 : prime a priori, résultats assuré et non assuré, graphiques" width="100%">

Analyse rétrospective sur plusieurs années : ratio sinistres / primes, et années favorables au client en vert.

<img src="docs/figures/capture_retrospective_plusieurs_annees.png" alt="Analyse sur 2001-2025 : ratio sinistres / primes, part des années favorables, graphique prime contre indemnités" width="100%">

## Équipe
- Amiel Metier
- Tahitoa Senis
- Nicolas Muratore
- Lucas Diguet
- Gabriel Ferré

### Répartition du travail
- Amiel Metier et Tahitoa Senis : base du projet (modèle du commerçant, calcul des indemnités, tarification et analyse rétrospective). Amiel s'est ensuite occupé des finitions : relecture, cohérence entre le code, le README et le guide, corrections avant le rendu.
- Tahitoa Senis : toute l'application Streamlit et sa mise en ligne.
- Nicolas Muratore : backtests sur 2001-2025, choix de β et de la longueur d'historique, étude de la VaR 95 % et de ses limites.
- Lucas Diguet : données météo et correction de la pluie par les stations au sol (calibration, comparaison avec les relevés).
- Gabriel Ferré : notebook, tests, exemple de Nice en 1998 et rédaction du guide utilisateur.

On s'est aidés d'une IA pour la partie graphique (mise en forme de l'application, graphiques) et pour la génération du devis en PDF. Ce n'était pas le cœur du sujet ; le modèle, la tarification et l'analyse ont été faits par l'équipe.

---

## Présentation du projet

Le sujet part d'un besoin de commerçants : protéger leur résultat contre la pluie. On a donc écrit un logiciel qui tarife cette assurance paramétrique, édite le devis et regarde après coup si le contrat aurait été intéressant.

Il suit les trois parties du sujet :
1. Tarification : calcul de la prime annuelle qui garantit un résultat d'exploitation positif ou nul ($R \ge 0$) chacun des 365 jours qui suivent la souscription.
2. Devis : un PDF à imprimer avec l'assureur, le client, la garantie, le détail de la prime et une zone de signature.
3. Analyse rétrospective : pour une année passée $a$, comparaison du résultat non assuré ($R_{nass}$), du résultat garanti ($R_{ass}$) et de la prime calculée a priori ($P_a$). On peut aussi rejouer le contrat sur une plage d'années pour obtenir le ratio sinistres / primes et la part des années favorables au client.

Pour les deux critères valorisés par le sujet :
- Digitalisation : l'interface est faite avec Streamlit et les graphiques avec Plotly. Elle marche sur ordinateur et sur téléphone.
- Temps réel : la pluie journalière est téléchargée au moment du calcul depuis l'API Open-Meteo (réanalyses ERA5, point de grille le plus proche de la ville, pas de clé d'API). Elle est ensuite corrigée sur la station au sol la plus proche par la méthode des quantiles. 25 villes sont calées sur les relevés NCEI, et la correction est activée par défaut dans les 14 où elle améliore le tarif. Elle enlève l'essentiel du surcoût d'environ 13 % dû à la réanalyse. Chaque téléchargement reste 12 heures en mémoire, car l'archive n'est mise à jour qu'une fois par jour. Ce cache rend les calculs plus rapides et évite de dépasser la limite de requêtes d'Open-Meteo.

---

## Modèle

### 1. Activité du commerçant
Pour un jour $t$ avec une pluie $pl_t$ (en mm) et un niveau pivot $\overline{pl}$ choisi par le commerçant, le chiffre d'affaires vaut :
  $$CA_t^{pl} = \begin{cases} 0 & \text{si } pl_t \ge \overline{pl} \\ f_t^{pl} \times CA & \text{si } 0 < pl_t < \overline{pl} \\ CA & \text{si } pl_t = 0 \end{cases} \quad \text{avec } f_t^{pl} = \frac{\overline{pl} - pl_t}{\overline{pl}}$$

Avec des coûts fixes journaliers $Cf$ (et $CA > Cf$), le résultat du jour est :
  $$R_t^{pl} = CA_t^{pl} - Cf$$

### 2. Seuil de perte
Le résultat devient négatif dès que la pluie dépasse :
$$pl^* = \overline{pl} \left(1 - \frac{Cf}{CA}\right)$$

### 3. Indemnité
Le contrat garantit un résultat journalier positif ou nul, donc l'assureur verse chaque jour :
$$I_t = \max(0, -R_t^{pl})$$

Le commerçant peut indiquer ses jours de fermeture hebdomadaire. Ces jours-là, il n'y a ni chiffre d'affaires, ni coûts fixes, ni indemnité ($Cf$ est alors le coût fixe par jour d'ouverture).

Sur les 365 jours, le résultat non assuré et le résultat garanti brut sont :
$$R_{nass} = \sum_{t=1}^{365} R_t^{pl}, \qquad R_{ass} = \sum_{t=1}^{365} (R_t^{pl} + I_t) = R_{nass} + \sum_{t=1}^{365} I_t$$

### 4. Tarification
On rejoue l'indemnité annuelle $I = \sum_{t=1}^{365} I_t$ sur les $N$ années d'historique, découpées en périodes de 365 jours qui commencent au jour de la souscription. La prime pure est la moyenne historique :
$$P_{pure} = \mathbb{E}[I]$$
La prime commerciale suit le principe de l'écart-type (plus les indemnités varient d'une année à l'autre, plus le chargement est élevé), puis ajoute les frais et la marge :
$$P = \frac{\mathbb{E}[I] + \beta \cdot \sigma(I)}{1 - \alpha}$$
avec $\beta$ le coefficient de chargement de sécurité (0,30 par défaut) et $\alpha$ le taux de frais.

On a choisi $\beta = 0{,}30$ après un backtest sur 2001-2025. Sans chargement, le produit aurait perdu de l'argent à Nice, Brest et Strasbourg. Avec 0,30, il est rentable à Nice et Strasbourg, pour un chargement de 6 à 10 % de la prime pure. La VaR 95 % des indemnités est seulement indicative : estimée sur 15 années, elle est peu fiable et n'entre pas dans la prime.

Les 15 ans d'historique viennent du même test. C'est la longueur qui prédit le mieux les indemnités des années suivantes (erreur moyenne de 12,6 %, contre 17,5 % avec 5 ans et 13,6 % avec 30 ans), et la prime reste stable. Limite : $\beta$ et les 15 ans ont été choisis sur 2001-2025, les mêmes années qui servent à les juger, donc ces résultats sont probablement un peu optimistes. Pour une validation propre, il faudrait choisir $\beta$ et $N$ sur une période plus ancienne (par exemple 1971-2000), puis les tester sur 2001-2025. Le détail est dans la section 4 du [guide](docs/USER_GUIDE.md).

### 5. Analyse rétrospective
Pour une année passée $a$, la prime $P_a$ est calculée a priori, comme si on était le 1er janvier de $a$, avec uniquement les années précédentes. On la compare ensuite à ce qui s'est réellement passé pendant $a$ : s'assurer a été favorable si les indemnités reçues dépassent $P_a$.

---

## Organisation du code

```
.
├── src/
│   ├── __init__.py
│   ├── simulation.py      # Profil client, CA journalier, résultat et indemnités
│   ├── pricing.py         # Périodes de 365 jours et tarification (E[I], σ, VaR, chargements)
│   ├── weather_api.py     # Géocodage et pluie Open-Meteo (nouvelles tentatives, messages d'erreur)
│   ├── weather_cache.py   # Cache des téléchargements météo (12 h, en mémoire)
│   ├── bias_correction.py # Correction de la pluie par quantiles sur les stations au sol
│   ├── cities.py          # Villes du menu déroulant
│   ├── pdf_generator.py   # Devis PDF (ReportLab)
│   ├── backtesting.py     # Analyse rétrospective sur une ou plusieurs années
│   ├── visualisations.py  # Graphiques Plotly
│   ├── style.py           # Polices, couleurs et en-tête de l'interface
│   └── formatting.py      # Montants au format français
├── app.py                 # Application Streamlit
├── notebooks/
│   └── 01_tarification_et_analyse_retrospective.ipynb  # Démonstration pas à pas
├── tests/                 # Tests Pytest (sans connexion Internet)
├── data/
│   ├── nice_1998_rain.csv # Pluie réelle de Nice en 1998 (test de non-régression)
│   └── calibration_stations.json # Tables de correction des 25 villes calées
├── docs/
│   ├── USER_GUIDE.md      # Manuel d'utilisation
│   ├── USER_GUIDE.pdf     # Version PDF du manuel
│   └── figures/           # Captures d'écran, QR code et figures
├── scripts/
│   ├── generer_guide_pdf.py     # Génère docs/USER_GUIDE.pdf
│   ├── comparaison_station.py   # Compare Open-Meteo à la station Nice-aéroport (NCEI)
│   └── calibrer_correction.py   # Calcule les tables de correction des villes du menu
├── PROJET-ACTUARIAT- LOGICIEL D ASSURANCE DE RISQUE METEOROLOGIQUE.pdf # Sujet
├── requirements.txt       # Dépendances de l'application, des tests et du notebook
├── requirements-dev.txt   # Outils pour régénérer le guide PDF
└── README.md
```

---

## Installation

Il faut Python 3.11 et une connexion Internet (la météo est récupérée au moment du calcul).

```bash
# 1. Cloner le dépôt
git clone https://github.com/AmielMetier/PROJET-D-ACTUARIAT---IMAFA-2026-2027-LOGICIEL-D-ASSURANCE-DE-RISQUE-METEOROLOGIQUE.git
cd PROJET-D-ACTUARIAT---IMAFA-2026-2027-LOGICIEL-D-ASSURANCE-DE-RISQUE-METEOROLOGIQUE

# 2. Créer et activer un environnement virtuel
python -m venv .venv
source .venv/bin/activate       # Sous Windows : .venv\Scripts\activate

# 3. Installer les dépendances
pip install -r requirements.txt
```

### Lancer l'application
```bash
streamlit run app.py
```
Elle s'ouvre sur `http://localhost:8501`. La version en ligne est la même. On y trouve :
- dans la barre latérale, le profil du commerçant (ville, CA, coûts fixes, pluie pivot, date de souscription) et les paramètres actuariels (historique, β, frais) ;
- la tarification, avec le devis PDF à télécharger ;
- l'analyse rétrospective sur une année ou sur une plage d'années ;
- un onglet guide.

### Ouvrir le notebook
JupyterLab est installé avec `requirements.txt` :
```bash
jupyter lab notebooks/01_tarification_et_analyse_retrospective.ipynb
```

### Lancer les tests
```bash
python -m pytest tests/
```

---

## Exemple : Nice en 1998

Les montants de l'exemple du sujet (résultat non assuré de 90 000 €, prime de 3 000 €, pertes évitées de 5 000 €) sont illustratifs. Avec la vraie météo de Nice, on obtient autre chose.

Paramètres : Nice, $\overline{pl} = 10\text{ mm}$, $CA = 1\,000\text{ €/j}$, $Cf = 400\text{ €/j}$ (seuil de perte $pl^* = 6\text{ mm/j}$). La prime est calculée sur 1983-1997 avec $\beta = 0{,}30$, 15 % de frais et la pluie corrigée sur la station de Nice-aéroport.

| | Montant |
|---|---|
| Prime calculée a priori ($P_{1998}$) | 12 746 € |
| Résultat non assuré ($R_{nass}$) | 188 902 € |
| Résultat garanti brut ($R_{ass}$) | 196 610 € |
| Pertes évitées | 7 708 € |
| Résultat net assuré ($R_{ass} - P_{1998}$) | 183 864 € |

1998 a été moins pluvieuse que la moyenne des quinze années précédentes, donc s'assurer n'aurait pas été favorable au commerçant (−5 038 €). Sur 2001-2025, le ratio sinistres / primes est de 79 % et l'assurance a été favorable au client un peu plus d'une année sur trois. C'est logique : la prime est une moyenne, elle coûte trop cher les années sèches et rapporte les années pluvieuses.

---

## Calendrier

- 6 novembre 2026 : envoi de la composition des groupes.
- 17 novembre 2026 : présentation de la version draft (10 min).
- 15 décembre 2026 : présentation finale (10 min) et envoi du logiciel et du user guide.

---

## Sources
- Données météo : [Open-Meteo API](https://open-meteo.com) (réanalyses ERA5 / ERA5-Land)
- Climatologie France : [Infoclimat](https://www.infoclimat.fr)
- Relevés des stations au sol : [NOAA / NCEI](https://www.ncei.noaa.gov)

Les formules détaillées et les limites de la source météo sont dans le [manuel d'utilisation](docs/USER_GUIDE.md).
