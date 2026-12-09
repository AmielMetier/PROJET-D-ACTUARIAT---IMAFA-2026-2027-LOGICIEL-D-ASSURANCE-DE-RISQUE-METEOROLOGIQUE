# Manuel d'Utilisation (User Guide)
## Logiciel d'Assurance de Risque Météorologique
**Polytech Nice Sophia (MAM, parcours IMAFA 2026-2027)**  
Équipe : Amiel Metier, Tahitoa Senis, Nicolas Muratore, Lucas Diguet, Gabriel Ferré  
Enseignant : Marius AKRE

---

### 1. Présentation du Logiciel

Le logiciel permet à une compagnie ou un courtier d'assurance de tarifer et de simuler des contrats d'assurance indicielle (paramétrique) contre les aléas pluviométriques pour des commerçants dont l'activité dépend de la météo.

Il intègre 3 volets fondamentaux :
1. **Département Tarification (Pricing)** : Tarification prospective de la prime pure et commerciale grâce aux données météorologiques réelles interrogées en temps réel.
2. **Département Commercial (Devis)** : Génération automatisée et impression d'un devis contractuel au format PDF.
3. **Département R&D (Analyse Rétrospective / Backtesting)** : Évaluation a posteriori sur n'importe quelle année passée $a$ pour vérifier la rentabilité de l'assurance pour le client et visualiser les trajectoires de résultats.

---

### 2. Accès à l'application

#### En ligne (recommandé)
L'application est accessible sans installation, sur ordinateur comme sur smartphone ou tablette :

**[https://ggg-imafa-logiciel-d-assurance-de-risque-meteorologique.streamlit.app/](https://ggg-imafa-logiciel-d-assurance-de-risque-meteorologique.streamlit.app/)**

<img src="../report/figures/qr_application.png" alt="QR code vers l'application en ligne" width="160">

Scannez le QR code avec l'appareil photo d'un smartphone pour ouvrir l'application. Elle est hébergée gratuitement sur Streamlit Community Cloud : après quelques jours sans visite, elle se met en veille ; cliquez alors sur « Yes, get this app back up! » et patientez environ une minute.

#### En local (installation)

##### Prérequis
- Python 3.11 (versions des bibliothèques figées dans `requirements.txt`)
- Connexion Internet (pour la récupération temps réel des séries météo)

##### Installation des dépendances
Dans un terminal à la racine du projet :
```bash
pip install -r requirements.txt
```

##### Lancement de l'Application Web
```bash
streamlit run app.py
```
L'interface s'ouvre automatiquement dans votre navigateur par défaut à l'adresse `http://localhost:8501`. L'interface est conçue pour être "responsive" et utilisable sur ordinateur comme sur smartphone/tablette.

---

### 3. Guide Pas à Pas

#### Étape 1 : Profil client et paramètres (barre latérale)
<img src="../report/figures/capture_mobile.png" alt="Figure 1 — L'application sur téléphone, barre latérale repliée" width="26%" align="right">

> Sur téléphone (figure 1, à droite), la barre latérale est repliée au démarrage : touchez le symbole » en haut à gauche pour l'ouvrir, puis touchez à côté pour la refermer.

Dans la barre latérale gauche, renseignez les paramètres du commerçant :
- **Ville du commerce** : choisissez-la dans le menu déroulant (44 grandes villes françaises, triées par ordre alphabétique ; tapez les premières lettres pour filtrer la liste). Si la ville n'y figure pas, tapez son nom en entier puis validez avec Entrée : n'importe quelle ville reconnue par le service météo est acceptée (ex. *Lorient*).
  - La recherche se fait d'abord **en France**, puis dans le monde entier si rien n'est trouvé ; en cas d'homonymes, la commune la plus peuplée est retenue.
  - La localité retenue et ses coordonnées s'affichent sous le champ (« Point de grille météo ») : vérifiez-la avant de tarifer.
- **Chiffre d'affaires journalier maximal ($CA$)** : réalisé par temps sec.
- **Coûts fixes journaliers ($Cf$)** : frais incompressibles quotidiens. Le champ est automatiquement limité à $CA - 1$ € ($CA > Cf$).
- **Niveau de pluie pivot ($\bar{pl}$)** : seuil journalier en millimètres au-delà duquel l'activité s'arrête ($CA = 0$).
- **Date de souscription** (aujourd'hui ou plus tard).
- **Jours de fermeture hebdomadaire** (facultatif, ouvert 7 jours sur 7 par défaut) : un jour de fermeture ne fait ni chiffre d'affaires ni coûts fixes et n'est **pas indemnisé**, même s'il pleut. Les coûts fixes $Cf$ s'entendent alors **par jour d'ouverture** (coûts fixes annuels divisés par le nombre de jours ouverts). Le nombre de jours d'ouverture couverts s'affiche sous le profil et figure sur le devis. Exemple : à Nice, fermer le dimanche (313 jours ouverts sur 365) fait passer la prime commerciale de 14 184 € à 11 655 € (souscription au 17/11/2026, profil par défaut).

> Le logiciel calcule immédiatement le **seuil critique de perte journalière** :
> $$pl_{\text{seuil}} = \bar{pl} \times \left(1 - \frac{Cf}{CA}\right)$$

Plus bas, la rubrique **Paramètres actuariels** sert aux deux onglets de calcul :
- **Années d'historique** (5 à 30) utilisées pour estimer la prime ;
- **Chargement de sécurité β** : multiplicateur de l'écart-type des indemnités annuelles (0,30 par défaut) ;
- **Frais de gestion et marge** (en % de la prime commerciale) ;
- **Corriger la pluie sur une station au sol** : la pluie de réanalyse est recalée sur les relevés de la station météo la plus proche (section 5). L'interrupteur est **activé par défaut dans les 14 villes où la correction a amélioré le tarif** lors du test sur 2014-2025, et désactivé dans les 11 autres (Brest, Lille, Nantes…), où elle l'éloignait de la station ; l'application indique la station utilisée et la raison du réglage. Pour les villes sans station de référence, la pluie n'est pas corrigée et l'application le signale.

#### Étape 2 : Tarification prospective et devis (onglet 1)
1. Cliquez sur **« Récupérer les données météo temps réel & Calculer la prime »**.
   - Le contrat couvre les **365 jours à partir de la date de souscription**.
   - La prime est estimée sur les périodes équivalentes des années passées : pour une souscription au 13/11, chaque année d'historique va du 13/11 au 12/11 suivant. Chaque période compte **365 jours**, comme le contrat, même si elle contient un 29 février. Seules les périodes complètes sont retenues.
   - Les jours sans donnée météo sont comptés comme secs et signalés par un avertissement ; une période où plus de 5 % des jours manquent est écartée.
2. Les indicateurs actuariels s'affichent :
   - prime pure $E[I]$ (moyenne des indemnités annuelles) et écart-type $\sigma(I)$ ;
   - **VaR 95 %** (indemnités annuelles dépassées une année sur vingt en moyenne) et pire année historique ;
   - chargement de sécurité $\beta \cdot \sigma(I)$ et prime commerciale :
   $$P = \frac{E[I] + \beta\,\sigma(I)}{1 - \text{frais}}$$
   Ce **principe de l'écart-type** fait payer davantage un risque irrégulier qu'un risque stable de même moyenne.

<p align="center"><img src="../report/figures/capture_tarification.png" alt="Onglet Tarification" width="85%"></p>
<p align="center"><em>Figure 2 — Onglet Tarification : profil et paramètres dans la barre latérale, indicateurs actuariels et champs du devis (client fictif).</em></p>
3. Saisissez le **nom du client** et la **raison sociale** du commerce, puis cliquez sur **« Télécharger le Devis »**. Le PDF contient : le bloc assureur, la référence unique (`DEV-AAAAMMJJ-XXXXXX`) et la date de validité, les données du souscripteur, la garantie, le détail de la prime et une **zone de signature** pour chaque partie.

<p align="center"><img src="../report/figures/capture_devis.png" alt="Devis PDF" width="62%"></p>
<p align="center"><em>Figure 3 — Première page du devis PDF généré par l'application (client fictif).</em></p>

> Si vous modifiez un paramètre (profil client ou paramètres actuariels) après le calcul, le devis est masqué jusqu'à ce que vous recalculiez la prime : un devis ne peut donc jamais associer un profil à la prime d'un autre. Le nom et la raison sociale, eux, peuvent être changés sans recalcul.
>
> Si le service météo est injoignable, le logiciel réessaie 3 fois puis affiche un message d'erreur au lieu de planter.

#### Étape 3 : Analyse rétrospective (onglet 2)
**A. Une année passée $a$**
1. Choisissez une année (ex. 1998 ; les archives commencent en 1940).
2. Cliquez sur **« Lancer l'analyse rétrospective »**. La prime $P_a$ n'est pas à saisir : le logiciel la calcule **a priori**, comme au 1er janvier de $a$, avec les seules années antérieures (et les paramètres actuariels de la barre latérale).
3. Le logiciel affiche $R_{nass}$, $R_{ass}$, $P_a$, $R_{ass} - P_a$, la conclusion (assurance favorable ou non) et deux graphiques : le bilan annuel en barres et la trajectoire cumulée jour par jour.

<p align="center"><img src="../report/figures/capture_retrospective_annee.png" alt="Analyse rétrospective sur une année" width="68%"></p>
<p align="center"><em>Figure 4 — Analyse rétrospective de 1998 à Nice : prime calculée a priori, résultats réels et conclusion.</em></p>

**B. Sur plusieurs années**
1. Choisissez une plage d'années (25 dernières années par défaut) et lancez l'analyse.
2. Chaque année est tarifée a priori puis comparée aux indemnités réellement versées. Le logiciel affiche :
   - le **ratio sinistres / primes (S/P)** : indemnités versées divisées par primes encaissées. Sous 100 %, le produit est rentable pour l'assureur ;
   - la **part des années favorables** au client (indemnités supérieures à la prime) ;
   - le gain cumulé du client, les totaux de primes et d'indemnités ;
   - un graphique prime contre indemnités année par année, et le tableau détaillé ;
   - un graphique de **vue d'ensemble** avec deux courbes : le résultat annuel **sans assurance** ($R_{nass}$) et **avec assurance, net de la prime** ($R_{ass} - P_a$). La zone entre les courbes est verte les années où l'assurance a amélioré le résultat. Sous le graphique, le logiciel compare la moyenne, la pire année et l'écart-type des deux résultats. À Nice sur 2001-2025, l'assurance coûte en moyenne 2 802 € par an (180 875 € contre 178 073 €), mais relève la pire année de 161 738 € à 164 037 € et réduit l'écart-type du résultat d'un tiers (10 542 € contre 7 052 €) : **le client paie pour un résultat plus stable**. Pour une vue sur 15 à 20 ans, réduisez la plage d'années.

<p align="center"><img src="../report/figures/capture_retrospective_plusieurs_annees.png" alt="Analyse rétrospective sur plusieurs années" width="88%"></p>
<p align="center"><em>Figure 5 — Analyse sur 2001-2025 : ratio sinistres / primes, années favorables au client (en vert).</em></p>

> Les résultats restent affichés tant que les paramètres qui les influencent ne changent pas (vous pouvez passer d'un onglet à l'autre ou remplir le devis sans les perdre). Si un paramètre change, un message invite à relancer l'analyse.

---

### 4. Choix du chargement de sécurité et fiabilité des indicateurs

#### Pourquoi un chargement de sécurité $\beta$ ?
La prime pure $E[I]$ est le **coût moyen** des indemnités. Un assureur qui ne ferait payer que cette moyenne serait à l'équilibre *en moyenne seulement* : il perdrait de l'argent chaque année où les indemnités dépassent la moyenne, sans rien pour absorber ces pertes. Le chargement de sécurité $\beta\,\sigma(I)$ sert à constituer cette marge. Quatre raisons le rendent indispensable ici :

1. **Le risque est très variable d'une année sur l'autre.** À Nice, l'écart-type des indemnités annuelles vaut environ 27 % de leur moyenne ($\sigma \approx 3\,031$ € pour $E[I] \approx 11\,146$ €), et la pire année historique atteint près de 16 000 €. Rejoué sur 2001-2025 avec la seule prime pure, le contrat aurait coûté plus qu'il ne rapporte **11 années sur 25**, jusqu'à 65 % de plus qu'encaissé, et l'assureur aurait fini en perte.
2. **La prime pure n'est qu'une estimation.** Elle est calculée sur 15 années seulement : son incertitude vaut $\sigma/\sqrt{15} \approx 0{,}26\,\sigma$. Sans chargement, une erreur d'estimation vers le bas se traduit directement en pertes.
3. **Le risque ne se mutualise pas comme en assurance classique.** En assurance automobile, les accidents des clients sont indépendants : avec beaucoup de clients, la loi des grands nombres rend le total prévisible. Ici, tous les commerçants d'une même ville subissent **la même pluie le même jour** : une année pluvieuse coûte cher sur tous les contrats à la fois. Avoir plus de clients ne réduit pas ce risque ; il faut donc le faire payer.
4. **Le climat évolue.** Une estimation sur le passé est en retard sur un risque qui augmente (à Brest, les indemnités moyennes ont augmenté de 22 % entre 1971-1995 et 2001-2025).

**Pourquoi la forme $\beta\,\sigma(I)$ ?** C'est le *principe de l'écart-type*, l'un des principes de calcul de prime classiques en actuariat :
- avec un chargement proportionnel à la prime pure (*principe de l'espérance*, par exemple $+10$ % de $E[I]$, la première version du logiciel), deux clients de même prime pure paieraient la même prime, même si l'un a un risque beaucoup plus irrégulier ;
- avec $\beta\,\sigma(I)$, **le client au risque irrégulier paie davantage**, ce qui reflète le capital que l'assureur doit immobiliser pour lui (un test automatique le vérifie) ;
- l'écart-type s'exprime en euros, comme la prime, ce qui rend $\beta$ facile à interpréter (« 0,30 écart-type »), contrairement au *principe de la variance* dont le coefficient aurait une unité en €$^{-1}$.

**Ce que vaut $\beta$** : avec $\beta = 0{,}30$, la prime chargée $E[I] + 0{,}30\,\sigma(I)$ correspondrait, pour des indemnités de loi normale, à leur 62e centile. Elle couvre aussi environ une erreur type d'estimation de la prime pure ($0{,}26\,\sigma$). Le choix précis de la valeur 0,30 est justifié par le backtest ci-dessous.

**Sources.** Le principe de l'écart-type $H = E[S] + \rho\,\sigma(S)$ est présenté dans la littérature actuarielle, avec la lettre $\rho$, $\alpha$ ou $\theta$ à la place de $\beta$ :
- cours ACT2060, *Calcul de la prime*, section 2.1.3 « Chargement de sécurité » : le chargement sert à « minimiser [le] risque d'insolvabilité » de l'assureur, et le principe de l'écart-type y figure parmi six principes classiques (<https://bookdown.org/boucherjphilippe/ACT2060/calcul-de-la-prime.html>) ;
- D. Denneberg, « Premium Calculation: Why Standard Deviation Should Be Replaced by Absolute Deviation », *ASTIN Bulletin* 20(2), 1990, p. 181-190 (<https://www.casact.org/abstract/premium-calculation-why-standard-deviation-should-be-replaced-absolute-deviation>) ;
- R. Kaas, M. Goovaerts, J. Dhaene, M. Denuit, *Modern Actuarial Risk Theory*, Springer, chapitre « Premium principles and Risk measures » (<https://link.springer.com/10.1007/978-3-540-70998-5>).

**Limite connue.** Le principe de l'écart-type n'est pas additif : la prime de deux risques regroupés n'est pas la somme de leurs primes (c'est la critique de Denneberg). Ce n'est pas gênant pour tarifer un contrat seul, comme ici ; pour répartir la prime d'un portefeuille entier, on préférerait le principe de la variance, qui est additif pour des risques indépendants.

#### Pourquoi $\beta = 0{,}30$ ?
La prime commerciale vaut $P = \dfrac{E[I] + \beta\,\sigma(I)}{1 - \alpha}$, avec des frais $\alpha = 15\,\%$. Les frais étant prélevés sur la prime, l'assureur gagne de l'argent si les indemnités versées restent inférieures à la **prime nette de frais** $P(1 - \alpha)$. L'indicateur à suivre est donc le rapport **sinistres / prime nette de frais** : au-dessus de 100 %, le produit perd de l'argent.

Pour choisir $\beta$, le contrat a été rejoué sur **2001-2025** (chaque année tarifée a priori avec les 15 années précédentes, profil par défaut : CA 1 000 €, Cf 400 €, pivot 10 mm, réglages par défaut de l'application : pluie corrigée à Nice et Strasbourg, brute à Brest) dans trois climats différents :

| $\beta$ | Nice : sinistres / prime nette | Nice : années favorables au client | Brest | Strasbourg | Chargement en % de la prime pure |
|---|---|---|---|---|---|
| 0 | 101 % | 44 % | 114 % | 101 % | 0 % |
| 0,30 | **93 %** | **36 %** | 107 % | **94 %** | 6 à 9 % |
| 0,50 | 88 % | 24 % | 103 % | 90 % | 10 à 16 % |
| 1 | 77 % | 8 % | 94 % | 82 % | 21 à 31 % |

Ce qu'on en retient :
- **Sans chargement ($\beta = 0$), le produit perd de l'argent** dans les trois villes. La prime pure est estimée sur les 15 années passées et les années récentes ont souvent été plus pluvieuses : l'estimation a priori est en retard sur le risque réel. Un chargement de sécurité est donc indispensable.
- **$\beta = 0{,}30$ est la valeur la plus basse testée qui rend le produit rentable à Nice et à Strasbourg** (93 % et 94 %), pour un supplément modéré de 6 à 9 % de la prime pure. Le client garde un intérêt réel : à Nice, l'assurance lui a été favorable plus d'une année sur trois.
- Au-delà, la prime devient chère pour le client : avec $\beta = 1$, l'assurance n'est presque plus jamais favorable à Nice (8 % des années).
- **Limite** : à Brest, climat plus pluvieux et plus irrégulier, $\beta = 0{,}30$ ne suffit pas (107 %) ; il faudrait $\beta \approx 1$. En pratique, $\beta$ devrait être ajusté par région, ce que permet le curseur de la barre latérale.

Ces conclusions ne dépendent pas de la correction de la pluie : sans elle, Nice donne 101 / 93 / 88 / 78 %.

Interprétation : si les indemnités annuelles suivaient une loi normale, $E[I] + 0{,}30\,\sigma(I)$ correspondrait à leur 62e centile, soit une prime chargée dépassée environ quatre années sur dix.

#### Pourquoi 15 années d'historique ?
La prime est estimée sur les $N$ dernières années ($N = 15$ par défaut, réglable de 5 à 30). Le choix de $N$ est un compromis entre deux défauts opposés :
- **trop peu d'années, trop de hasard** : l'incertitude sur la prime pure vaut $\sigma(I)/\sqrt{N}$, et une seule année exceptionnelle fait varier la prime ;
- **trop d'années, un retard sur le climat** : un long historique mélange des années anciennes qui ne représentent plus le risque actuel (à Brest, les indemnités moyennes ont augmenté de 22 % entre 1971-1995 et 2001-2025).

Pour trancher, le contrat a été rejoué sur 2001-2025 avec $N$ = 5 à 30 ans, dans les trois mêmes villes et avec les réglages par défaut. La **précision** est l'écart entre la prime pure calculée une année et les indemnités réellement versées en moyenne sur les 5 années suivantes :

| $N$ (années) | Erreur de prédiction (moyenne Nice, Brest, Strasbourg) | Variation de la prime d'une année sur l'autre | Sous-estimation de la prime à Brest |
|---|---|---|---|
| 5 | 17,5 % | 4,5 à 7,7 % | 5 % |
| 10 | 15,5 % | 2,9 à 3,4 % | 10 % |
| **15** | **12,6 %** | **1,6 à 2,3 %** | 12 % |
| 20 | 13,0 % | 1,2 à 2,0 % | 14 % |
| 25 | 13,3 % | 1,0 à 1,4 % | 14 % |
| 30 | 13,6 % | 1,0 à 1,3 % | 15 % |

Ce qu'on en retient :
- **15 ans donne la plus faible erreur de prédiction** des longueurs testées, avec une prime déjà stable (environ 2 % de variation par an).
- Au-delà, la prime ne gagne presque plus en stabilité, mais suit moins bien l'évolution du climat : à Brest, la sous-estimation passe de 12 % (15 ans) à 15 % (30 ans).
- L'écart entre 15 et 20 ans est faible (12,6 contre 13,0 %) : les deux se valent, 15 ans est retenu pour mieux suivre l'évolution du climat. Ce test porte sur trois villes et 25 années : c'est une justification empirique, pas une preuve générale.

#### Fragilité de la VaR 95 %
La **VaR 95 %** (montant d'indemnités dépassé une année sur vingt) est affichée, mais elle est **peu fiable** avec 15 années d'historique :
- avec 15 valeurs, le 95e centile se calcule par interpolation entre la 14e et la 15e valeur classées, c'est-à-dire entre **les deux plus fortes années** de l'échantillon : il dépend presque entièrement de deux observations ;
- il varie beaucoup selon la période retenue : selon la fenêtre de 15 ans choisie entre 1986 et 2025, il va de 13 172 € à 15 727 € à Nice (+19 %), et de **16 590 € à 24 239 €** à Brest (+46 %) ;
- un rééchantillonnage (bootstrap) de la période 2011-2025 donne un intervalle de confiance à 90 % de 21 840 € à 26 570 € à Brest.

C'est pourquoi la VaR n'entre pas dans le calcul de la prime : elle sert seulement à illustrer l'ordre de grandeur d'une mauvaise année. La prime repose sur la moyenne et l'écart-type, bien plus stables sur 15 années. Une estimation fiable de la VaR demanderait un historique plus long (le curseur va jusqu'à 30 ans) ou l'ajustement d'une loi sur les indemnités annuelles.

---

### 5. Source des données météo et limites

Les précipitations sont téléchargées au moment du calcul depuis **Open-Meteo** (API gratuite, sans clé), qui s'appuie sur les **réanalyses ERA5 et ERA5-Land** du centre européen ECMWF.

Chaque série téléchargée est ensuite **gardée 12 heures en mémoire** (cache partagé par tous les utilisateurs de l'application en ligne). L'archive n'étant mise à jour qu'une fois par jour et les années passées ne changeant plus, les données restent à jour ; le cache évite seulement de retélécharger 15 à 40 ans de pluie à chaque clic et protège l'application de la limite de requêtes du service gratuit. Rien n'est écrit sur le disque, une erreur réseau n'est jamais mise en cache, et l'heure de récupération des données est affichée sous chaque résultat.

- Ce ne sont **pas les relevés d'une station au sol** : ce sont des valeurs calculées sur un **point de grille** d'environ 10 à 25 km de côté, le plus proche de la ville choisie. Le logiciel parle donc de « point de grille », pas de station.
- Les réanalyses ont tendance à **lisser les fortes pluies** (les orages locaux sont sous-estimés) et à compter **trop de jours de pluie faible** (bruine répartie sur toute la maille).
- Dans ce modèle, **toute pluie réduit le chiffre d'affaires** et seuls les jours au-delà du seuil critique déclenchent une indemnité : le nombre de jours pluvieux et l'intensité des épisodes pèsent donc directement sur la prime. Selon la ville, le premier biais tend à sous-estimer la prime, le second peut la surestimer.

#### Comparaison avec une station au sol (Nice, 2001-2025)
Pour mesurer ces biais, les données utilisées par le logiciel ont été comparées aux relevés de la station **Nice-aéroport** (identifiant GHCN-Daily `FRE00104120`, relevés Météo-France diffusés par le [NCEI](https://www.ncei.noaa.gov), source citée par le sujet), sur 25 années complètes, sans aucun jour manquant. C'est aussi la station qui sert au calage de la correction pour Nice : le script de comparaison la lit dans le fichier de calage, pour que les deux portent toujours sur les mêmes relevés. Le calcul se refait avec `python scripts/comparaison_station.py`.

| Moyenne annuelle (profil par défaut) | Open-Meteo brut | Open-Meteo corrigé | Station Nice-aéroport | Écart brut | Écart corrigé |
|---|---|---|---|---|---|
| Cumul de pluie | 821 mm | 716 mm | 714 mm | +15 % | 0 % |
| Jours avec pluie (> 0 mm) | 157 | 86 | 86 | **+83 %** | 0 % |
| Jours ≥ 1 mm | 93 | 60 | 61 | +54 % | −2 % |
| Jours ≥ 6 mm (seuil de perte) | 36,3 | 31,4 | 31,2 | +16 % | +1 % |
| Jours ≥ 10 mm (activité arrêtée) | 24,2 | 22,4 | 22,3 | +9 % | +1 % |
| Pluie journalière maximale | 61,7 mm | 68,7 mm | 69,3 mm | −11 % | −1 % |
| Prime pure $E[I]$ | 11 782 € | 10 420 € | 10 415 € | +13 % | 0 % |
| Prime commerciale | 15 196 € | 13 494 € | 13 463 € | **+13 %** | **0 %** |
| Résultat annuel non assuré | 168 071 € | 180 875 € | 180 972 € | −7 % | 0 % |

<p align="center"><img src="../report/figures/comparaison_station_nice.png" alt="Indemnités annuelles et nombre de jours de pluie selon la source" width="100%"></p>
<p align="center"><em>Figure 6 — Nice, 2001-2025 : indemnités annuelles et jours de pluie selon la source (réanalyse ou station).</em></p>

Ce qu'on en retient :
- **Les deux biais attendus sont bien présents.** La réanalyse compte presque deux fois plus de jours de pluie que la station (157 contre 86 par an), surtout des jours de bruine sous 1 mm, et sous-estime les épisodes extrêmes (maximum de 62 mm contre 69 mm).
- **Pour ce modèle, c'est l'excès de jours pluvieux qui l'emporte** : il y a aussi plus de jours au-delà du seuil de perte de 6 mm (+16 %). La prime calculée sur Open-Meteo est donc **environ 13 % plus élevée** qu'avec la station, et le résultat non assuré est sous-estimé de 7 %. Le logiciel est prudent pour l'assureur, un peu cher pour le client.
- **L'ordre des années est bien respecté** : la corrélation des indemnités annuelles entre les deux sources est de 0,87. Les bonnes et les mauvaises années sont les mêmes, et l'analyse rétrospective reste pertinente.
- Ce surcoût est désormais **corrigé dans le tarif** : voir ci-dessous. La colonne « corrigé » du tableau est calculée sur la même période que le calage ; la validation honnête, sur une période non utilisée, suit.

#### Correction du biais dans le tarif
Le logiciel corrige la pluie de réanalyse **avant** de calculer la prime et l'analyse rétrospective, par la méthode des quantiles (*quantile mapping*), classique pour corriger les sorties de modèles climatiques :

$$pl_t^{\text{corrigée}} = F_{\text{station}}^{-1}\big(F_{\text{réanalyse}}(pl_t)\big)$$

Chaque pluie journalière de la réanalyse est remplacée par la pluie de la station de même rang dans la distribution. Les bruines que la station ne voit pas deviennent des jours secs, et les intensités autour du seuil de perte sont recalées sur la station. L'ordre des journées est conservé.

- **Choix des stations** : pour chacune des 44 villes du menu, le script `scripts/calibrer_correction.py` retient une station **française** du réseau GHCN-Daily (NCEI) **à moins de 25 km**, avec des relevés de pluie complets à au moins 85 % ; parmi les stations valides situées à moins de 3 km de plus que la plus proche, la plus complète l'emporte (à Nice, la station `FRE00104120`, complète à 100 %, plutôt que `FRM00007690`, du même aéroport mais complète à 95 %). Les tables de quantiles sont stockées dans `data/calibration_stations.json`. **25 villes** ont une station de référence ; pour les 19 autres (Bordeaux, Grenoble, Pau, Bayonne, Biarritz…), la pluie n'est pas corrigée et l'application l'indique.
- **Validation hors échantillon** : la correction a été calée sur 2001-2013 seulement, puis les indemnités annuelles moyennes de 2014-2025 ont été comparées à celles calculées sur la station :

| 25 villes, période de test 2014-2025 | Réanalyse brute | Réanalyse corrigée |
|---|---|---|
| Écart moyen des indemnités à la station | +22,9 % | **+11,5 %** |
| Écart absolu moyen | 24,1 % | **13,3 %** |
| Villes où l'estimation se rapproche de la station | — | 14 sur 25 |

La correction **divise presque par deux l'erreur moyenne** sur des années qu'elle n'a pas vues. Elle a été comparée à une méthode plus simple (multiplier les indemnités par le rapport station / réanalyse observé sur 2001-2013), équivalente en moyenne (13,4 % d'écart absolu moyen) mais moins cohérente, car elle ne corrige pas la pluie elle-même.

- **Activation ville par ville** : dans 11 villes sur 25 (Brest, Caen, Cannes, Lille, Limoges, Lyon, Nantes, Poitiers, Rennes, Rouen, Tours), la correction a **éloigné** l'estimation de la station sur 2014-2025 (par exemple Brest, de −13 % à +27 %, ou Lille, de −3 % à +12 %), car l'écart entre les deux sources a changé d'une période à l'autre. Dans ces villes, l'interrupteur est donc **désactivé par défaut** ; il reste activé dans les 14 villes où elle a amélioré le tarif. Ce réglage s'appuie sur la période de test elle-même : c'est une règle de prudence, pas une nouvelle validation.
- **Effet sur le tarif à Nice** (souscription au 14/11/2026) : la prime commerciale passe de **15 875 € à 14 183 €** (−10,7 %), ce qui compense l'essentiel du surcoût de 13 % mesuré face à la station.
- **Information future dans l'analyse rétrospective** : la table de correction est calée une fois pour toutes sur 2001-2025, puis appliquée à toutes les années, y compris pour tarifer « a priori » une année passée comme 1998. La prime rétrospective utilise donc indirectement des relevés postérieurs à l'année étudiée. Ce choix est assumé : la correction ne porte que sur la forme de la distribution des pluies (combien de jours de bruine, quelle intensité), pas sur la pluie réellement tombée l'année étudiée. Pour une rétrospective strictement a priori, il suffit de désactiver la correction.
- **Limites** : même dans les villes où elle est activée, un léger surcoût subsiste en moyenne, et certaines stations sont à 15-25 km de la ville (Paris-Orly, Marseille-Marignane, Bâle-Mulhouse, la Pointe de Chassiron pour La Rochelle). L'interrupteur de la barre latérale permet toujours de comparer les deux tarifs.

---

### 6. Tests Unitaires & Validation

Pour lancer la suite de tests automatisés (ils fonctionnent sans connexion Internet) :
```bash
python -m pytest tests/ -v
```
