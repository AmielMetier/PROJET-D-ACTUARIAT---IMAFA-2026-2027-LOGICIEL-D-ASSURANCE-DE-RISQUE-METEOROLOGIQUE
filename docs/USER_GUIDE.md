# Manuel d'utilisation (user guide)
## Logiciel d'assurance de risque météorologique
Polytech Nice Sophia (MAM, parcours IMAFA 2026-2027)  
Équipe : Amiel Metier, Tahitoa Senis, Nicolas Muratore, Lucas Diguet, Gabriel Ferré  
Enseignant : Marius AKRE

---

### 1. Présentation

Le logiciel sert à tarifer une assurance paramétrique contre la pluie pour des commerçants dont l'activité dépend de la météo. Il est pensé pour un assureur ou un courtier.

Il reprend les trois parties du sujet :
1. Tarification : calcul de la prime pure et de la prime commerciale à partir de la météo réelle, téléchargée au moment du calcul.
2. Devis : un devis PDF à imprimer.
3. Analyse rétrospective : pour n'importe quelle année passée $a$, on regarde si l'assurance aurait été intéressante pour le client, avec l'évolution de ses résultats sur l'année.

---

### 2. Accès à l'application

#### En ligne (recommandé)
L'application s'ouvre sans installation, sur ordinateur, téléphone ou tablette :

[https://ggg-imafa-logiciel-d-assurance-de-risque-meteorologique.streamlit.app/](https://ggg-imafa-logiciel-d-assurance-de-risque-meteorologique.streamlit.app/)

<img src="figures/qr_application.png" alt="QR code vers l'application en ligne" width="160">

Le QR code s'ouvre avec l'appareil photo d'un téléphone. L'hébergement gratuit (Streamlit Community Cloud) met l'application en veille après quelques jours sans visite : il faut alors cliquer sur « Yes, get this app back up! » et attendre environ une minute.

#### En local

##### Prérequis
- Python 3.11 (les versions des bibliothèques sont figées dans `requirements.txt`)
- Une connexion Internet, pour télécharger la météo

##### Installation
Dans un terminal, à la racine du projet :
```bash
pip install -r requirements.txt
```

##### Lancement
```bash
streamlit run app.py
```
L'application s'ouvre dans le navigateur à l'adresse `http://localhost:8501`. Elle s'adapte à la taille de l'écran, donc elle reste utilisable sur téléphone.

---

### 3. Utilisation pas à pas

#### Étape 1 : profil du client et paramètres (barre latérale)
<img src="figures/capture_mobile.png" alt="Figure 1 : l'application sur téléphone, barre latérale repliée" width="26%" align="right">

> Sur téléphone (figure 1, à droite), la barre latérale est repliée au démarrage. On l'ouvre en touchant le symbole » en haut à gauche, et on la referme en touchant à côté.

La barre latérale contient le profil du commerçant :
- Ville du commerce : à choisir dans le menu (44 grandes villes françaises par ordre alphabétique ; taper les premières lettres filtre la liste). Pour une autre ville, il suffit de taper son nom en entier et de valider avec Entrée. Toute ville reconnue par le service météo est acceptée (par exemple Lorient).
  - La recherche se fait d'abord en France, puis dans le monde entier si rien n'est trouvé. S'il y a des homonymes, la commune la plus peuplée est retenue.
  - La localité retenue et ses coordonnées s'affichent sous le champ (« Point de grille météo »). Mieux vaut la vérifier avant de tarifer.
- Chiffre d'affaires journalier maximal ($CA$) : celui d'une journée sèche.
- Coûts fixes journaliers ($Cf$) : les frais qu'on paie tous les jours quoi qu'il arrive. Le champ est limité à $CA - 1$ € pour respecter $CA > Cf$.
- Niveau de pluie pivot ($\bar{pl}$) : la pluie journalière, en millimètres, à partir de laquelle l'activité s'arrête ($CA = 0$).
- Date de souscription : aujourd'hui ou plus tard.
- Jours de fermeture hebdomadaire (facultatif, ouvert 7 jours sur 7 par défaut) : un jour de fermeture ne fait ni chiffre d'affaires ni coûts fixes, et il n'est pas indemnisé même s'il pleut. $Cf$ est alors le coût fixe par jour d'ouverture (coûts fixes annuels divisés par le nombre de jours ouverts). Le nombre de jours d'ouverture couverts s'affiche sous le profil et figure sur le devis.
  - Pour garder les mêmes coûts fixes sur l'année, il faut donc augmenter $Cf$ quand on ferme des jours. Avec 400 € par jour sur 365 jours (146 000 € par an), un commerce fermé le dimanche (313 jours ouverts) doit saisir 146 000 / 313 ≈ 466 €.
  - Si on garde 400 €, on suppose en plus que les coûts fixes annuels baissent, et la prime baisse trop. À Nice, fermer le dimanche en gardant 400 € fait passer la prime commerciale de 14 184 € à 11 655 € (souscription au 17/11/2026). Une partie de cette baisse vient de ces coûts annuels plus faibles, et le reste des dimanches non couverts.

> Le seuil de perte journalière s'affiche tout de suite :
> $$pl_{\text{seuil}} = \bar{pl} \times \left(1 - \frac{Cf}{CA}\right)$$

Plus bas, les paramètres actuariels servent aux deux onglets de calcul :
- Années d'historique (de 5 à 30) utilisées pour estimer la prime.
- Chargement de sécurité β : multiplicateur de l'écart-type des indemnités annuelles (0,30 par défaut).
- Frais de gestion et marge, en % de la prime commerciale.
- Corriger la pluie sur une station au sol : la pluie de réanalyse est recalée sur les relevés de la station météo la plus proche (section 5). L'interrupteur est activé par défaut dans les 14 villes où la correction a amélioré le tarif lors du test sur 2014-2025. Il est désactivé dans les 11 autres (Brest, Lille, Nantes…), où elle éloignait le tarif de celui de la station. L'application indique la station utilisée et la raison du réglage. Quand une ville n'a pas de station de référence, la pluie n'est pas corrigée et l'application le signale.

#### Étape 2 : tarification et devis (onglet 1)
1. Cliquer sur « Récupérer les données météo temps réel & Calculer la prime ».
   - Le contrat couvre les 365 jours qui suivent la date de souscription.
   - La prime est estimée sur les mêmes périodes des années passées. Pour une souscription au 13/11, chaque année d'historique va du 13/11 au 12/11 suivant. Chaque période compte 365 jours, comme le contrat, même si elle contient un 29 février. On ne garde que les périodes complètes.
   - Les jours sans donnée météo sont comptés comme secs, et un avertissement le signale. Une période où il manque plus de 5 % des jours est écartée.
2. Les indicateurs s'affichent :
   - la prime pure $E[I]$ (moyenne des indemnités annuelles) et l'écart-type $\sigma(I)$ ;
   - la VaR 95 % (montant d'indemnités dépassé en moyenne une année sur vingt) et la pire année de l'historique ;
   - le chargement de sécurité $\beta \cdot \sigma(I)$ et la prime commerciale :
   $$P = \frac{E[I] + \beta\,\sigma(I)}{1 - \text{frais}}$$
   Avec ce principe de l'écart-type, un risque irrégulier paie plus cher qu'un risque stable de même moyenne.

<p align="center"><img src="figures/capture_tarification.png" alt="Onglet Tarification" width="85%"></p>
<p align="center"><em>Figure 2 : onglet Tarification, avec le profil et les paramètres dans la barre latérale, les indicateurs et les champs du devis (client fictif).</em></p>
3. Saisir le nom du client et la raison sociale du commerce, puis cliquer sur « Télécharger le Devis ». Le PDF contient le bloc assureur, une référence unique (`DEV-AAAAMMJJ-XXXXXX`) et la date de validité, les données du souscripteur, la garantie, le détail de la prime et une zone de signature pour chaque partie.

<p align="center"><img src="figures/capture_devis.png" alt="Devis PDF" width="62%"></p>
<p align="center"><em>Figure 3 : première page du devis PDF (client fictif).</em></p>

> Si on modifie un paramètre du profil ou un paramètre actuariel après le calcul, le devis est masqué jusqu'au prochain calcul. Un devis ne peut donc pas mélanger un profil et la prime d'un autre. Le nom et la raison sociale, eux, se changent sans recalcul.
>
> Si le service météo ne répond pas, le logiciel réessaie 3 fois puis affiche un message d'erreur.

#### Étape 3 : analyse rétrospective (onglet 2)
A. Une année passée $a$
1. Choisir une année, par exemple 1998 (les archives commencent en 1940).
2. Cliquer sur « Lancer l'analyse rétrospective ». La prime $P_a$ n'est pas à saisir : le logiciel la calcule a priori, comme au 1er janvier de $a$, avec seulement les années précédentes et les paramètres actuariels de la barre latérale. Si l'historique disponible est plus court que celui demandé (années proches de 1940), un avertissement l'indique.
3. Le logiciel affiche $R_{nass}$, $R_{ass}$, $P_a$, $R_{ass} - P_a$ et la conclusion (assurance favorable ou non), avec deux graphiques : le bilan de l'année en barres et l'évolution du résultat cumulé jour par jour.

<p align="center"><img src="figures/capture_retrospective_annee.png" alt="Analyse rétrospective sur une année" width="68%"></p>
<p align="center"><em>Figure 4 : analyse rétrospective de 1998 à Nice, avec la prime calculée a priori, les résultats réels et la conclusion.</em></p>

B. Sur plusieurs années
1. Choisir une plage d'années (les 25 dernières par défaut) et lancer l'analyse.
2. Chaque année est tarifée a priori, puis comparée aux indemnités réellement versées. Le logiciel affiche :
   - le ratio sinistres / primes (S/P), c'est-à-dire les indemnités versées divisées par les primes encaissées. En dessous de 100 %, le produit est rentable pour l'assureur ;
   - la part des années favorables au client (indemnités supérieures à la prime) ;
   - le gain cumulé du client et les totaux de primes et d'indemnités ;
   - un graphique prime contre indemnités année par année, et le tableau détaillé ;
   - un graphique avec deux courbes : le résultat annuel sans assurance ($R_{nass}$) et avec assurance, net de la prime ($R_{ass} - P_a$). La zone entre les courbes est verte les années où l'assurance a amélioré le résultat. En dessous, le logiciel compare la moyenne, la pire année et l'écart-type des deux résultats. À Nice sur 2001-2025, l'assurance coûte en moyenne 2 802 € par an (180 875 € contre 178 073 €). En échange, la pire année passe de 161 738 € à 164 037 € et l'écart-type du résultat baisse d'un tiers (10 542 € contre 7 052 €) : le client paie pour avoir un résultat plus stable. Pour regarder 15 à 20 ans seulement, il suffit de réduire la plage.

<p align="center"><img src="figures/capture_retrospective_plusieurs_annees.png" alt="Analyse rétrospective sur plusieurs années" width="88%"></p>
<p align="center"><em>Figure 5 : analyse sur 2001-2025, avec le ratio sinistres / primes et les années favorables au client en vert.</em></p>

> Les résultats restent affichés tant que les paramètres qui les influencent ne changent pas : on peut changer d'onglet ou remplir le devis sans les perdre. Si un paramètre change, un message demande de relancer l'analyse.

---

### 4. Choix du chargement de sécurité et fiabilité des indicateurs

#### À quoi sert le chargement de sécurité $\beta$
La prime pure $E[I]$ est le coût moyen des indemnités. Un assureur qui ne ferait payer que cette moyenne serait à l'équilibre en moyenne seulement. Il perdrait de l'argent chaque année où les indemnités dépassent la moyenne, sans réserve pour absorber ces pertes. Le chargement $\beta\,\sigma(I)$ sert à constituer cette réserve. On en a besoin ici pour quatre raisons.

1. Le risque varie beaucoup d'une année à l'autre. À Nice, l'écart-type des indemnités annuelles vaut environ 27 % de leur moyenne ($\sigma \approx 3\,031$ € pour $E[I] \approx 11\,146$ €), et la pire année atteint près de 16 000 €. Rejoué sur 2001-2025 avec la prime pure seule, le contrat aurait coûté plus qu'il ne rapporte 11 années sur 25, jusqu'à 65 % de plus que la prime encaissée, et l'assureur aurait fini en perte.
2. La prime pure n'est qu'une estimation. Elle repose sur 15 années seulement, donc son incertitude vaut $\sigma/\sqrt{15} \approx 0{,}26\,\sigma$. Sans chargement, une estimation trop basse se traduit directement en pertes.
3. Le risque ne se mutualise pas comme en assurance classique. En assurance auto, les accidents des clients sont indépendants : avec beaucoup de clients, la loi des grands nombres rend le total prévisible. Ici, tous les commerçants d'une même ville ont la même pluie le même jour, et une année pluvieuse coûte cher sur tous les contrats à la fois. Avoir plus de clients ne réduit pas ce risque, il faut donc le faire payer.
4. Le climat change. Une estimation faite sur le passé est en retard sur un risque qui augmente (à Brest, les indemnités moyennes ont augmenté de 22 % entre 1971-1995 et 2001-2025).

Pourquoi la forme $\beta\,\sigma(I)$ ? C'est le principe de l'écart-type, un des principes de calcul de prime classiques en actuariat :
- avec un chargement proportionnel à la prime pure (principe de l'espérance, par exemple +10 % de $E[I]$, ce qu'on faisait dans la première version du logiciel), deux clients de même prime pure paieraient la même prime, même si l'un a un risque beaucoup plus irrégulier ;
- avec $\beta\,\sigma(I)$, le client au risque irrégulier paie plus, ce qui correspond au capital que l'assureur doit immobiliser pour lui (un test automatique le vérifie) ;
- l'écart-type est en euros, comme la prime, donc $\beta$ se lit facilement (« 0,30 écart-type »). Avec le principe de la variance, le coefficient serait en €$^{-1}$.

Ce que représente $\beta = 0{,}30$ : si les indemnités suivaient une loi normale, la prime chargée $E[I] + 0{,}30\,\sigma(I)$ serait leur 62e centile : elle serait dépassée environ quatre années sur dix. Elle couvre aussi à peu près une erreur type d'estimation de la prime pure ($0{,}26\,\sigma$). Le choix de la valeur 0,30 vient du backtest ci-dessous.

Sources. Le principe de l'écart-type $H = E[S] + \rho\,\sigma(S)$ se trouve dans la littérature actuarielle, avec $\rho$, $\alpha$ ou $\theta$ à la place de $\beta$ :
- cours ACT2060, *Calcul de la prime*, section 2.1.3 « Chargement de sécurité ». Le chargement y sert à « minimiser [le] risque d'insolvabilité » de l'assureur, et le principe de l'écart-type fait partie des six principes présentés (<https://bookdown.org/boucherjphilippe/ACT2060/calcul-de-la-prime.html>) ;
- D. Denneberg, « Premium Calculation: Why Standard Deviation Should Be Replaced by Absolute Deviation », *ASTIN Bulletin* 20(2), 1990, p. 181-190 (<https://www.casact.org/abstract/premium-calculation-why-standard-deviation-should-be-replaced-absolute-deviation>) ;
- R. Kaas, M. Goovaerts, J. Dhaene, M. Denuit, *Modern Actuarial Risk Theory*, Springer, chapitre « Premium principles and Risk measures » (<https://link.springer.com/10.1007/978-3-540-70998-5>).

Limite connue : le principe de l'écart-type n'est pas additif. La prime de deux risques regroupés n'est pas la somme de leurs primes (c'est la critique de Denneberg). Pour tarifer un contrat seul, comme ici, ça ne pose pas de problème. Pour répartir la prime d'un portefeuille entier, on prendrait plutôt le principe de la variance, additif pour des risques indépendants.

#### Pourquoi $\beta = 0{,}30$
La prime commerciale vaut $P = \dfrac{E[I] + \beta\,\sigma(I)}{1 - \alpha}$, avec des frais $\alpha = 15\,\%$. Comme les frais sont prélevés sur la prime, l'assureur gagne de l'argent si les indemnités restent sous la prime nette de frais $P(1 - \alpha)$. On suit donc le rapport sinistres / prime nette de frais : au-dessus de 100 %, le produit perd de l'argent.

Pour choisir $\beta$, on a rejoué le contrat sur 2001-2025 dans trois climats différents. Chaque année est tarifée a priori avec les 15 années précédentes, avec le profil par défaut (CA 1 000 €, Cf 400 €, pivot 10 mm) et les réglages par défaut de l'application (pluie corrigée à Nice et Strasbourg, brute à Brest).

| $\beta$ | Nice : sinistres / prime nette | Nice : années favorables au client | Brest | Strasbourg | Chargement en % de la prime pure |
|---|---|---|---|---|---|
| 0 | 101 % | 44 % | 114 % | 101 % | 0 % |
| 0,30 | 93 % | 36 % | 107 % | 94 % | 6 à 9 % |
| 0,50 | 88 % | 24 % | 103 % | 90 % | 10 à 16 % |
| 1 | 77 % | 8 % | 94 % | 82 % | 21 à 31 % |

Ce qu'on en tire :
- Sans chargement ($\beta = 0$), le produit perd de l'argent dans les trois villes. La prime pure est estimée sur les 15 années passées, et les années récentes ont souvent été plus pluvieuses : l'estimation a priori est en retard sur le risque réel.
- $\beta = 0{,}30$ est la plus petite valeur testée qui rend le produit rentable à Nice et à Strasbourg (93 % et 94 %), pour un supplément de 6 à 9 % de la prime pure. Le client y trouve encore son compte : à Nice, l'assurance lui a été favorable plus d'une année sur trois.
- Au-delà, la prime devient chère pour le client. Avec $\beta = 1$, l'assurance n'est presque plus jamais favorable à Nice (8 % des années).
- Limite : à Brest, où le climat est plus pluvieux et plus irrégulier, $\beta = 0{,}30$ ne suffit pas (107 %). Il faudrait $\beta \approx 1$. En pratique, $\beta$ devrait dépendre de la région, et le curseur de la barre latérale permet de l'ajuster.

Ces conclusions ne dépendent pas de la correction de la pluie : sans elle, Nice donne 101 / 93 / 88 / 78 %.

#### Pourquoi 15 années d'historique
La prime est estimée sur les $N$ dernières années ($N = 15$ par défaut, réglable de 5 à 30). Il faut trouver un compromis :
- avec trop peu d'années, le hasard pèse trop. L'incertitude sur la prime pure vaut $\sigma(I)/\sqrt{N}$, et une seule année exceptionnelle fait bouger la prime ;
- avec trop d'années, la prime est en retard sur le climat. Un long historique mélange des années anciennes qui ne représentent plus le risque actuel (à Brest, +22 % d'indemnités moyennes entre 1971-1995 et 2001-2025).

Pour trancher, on a rejoué le contrat sur 2001-2025 avec $N$ de 5 à 30 ans, dans les trois mêmes villes et avec les réglages par défaut. L'erreur de prédiction est l'écart entre la prime pure calculée une année et les indemnités réellement versées en moyenne sur les 5 années suivantes.

| $N$ (années) | Erreur de prédiction (moyenne Nice, Brest, Strasbourg) | Variation de la prime d'une année sur l'autre | Sous-estimation de la prime à Brest |
|---|---|---|---|
| 5 | 17,5 % | 4,5 à 7,7 % | 5 % |
| 10 | 15,5 % | 2,9 à 3,4 % | 10 % |
| 15 | 12,6 % | 1,6 à 2,3 % | 12 % |
| 20 | 13,0 % | 1,2 à 2,0 % | 14 % |
| 25 | 13,3 % | 1,0 à 1,4 % | 14 % |
| 30 | 13,6 % | 1,0 à 1,3 % | 15 % |

Ce qu'on en tire :
- 15 ans donne la plus petite erreur de prédiction parmi les longueurs testées, avec une prime déjà stable (environ 2 % de variation par an).
- Au-delà, la prime ne gagne presque plus en stabilité mais suit moins bien le climat : à Brest, la sous-estimation passe de 12 % (15 ans) à 15 % (30 ans).
- 15 et 20 ans sont proches (12,6 contre 13,0 %). On a gardé 15 ans pour mieux suivre l'évolution du climat. Le test porte sur trois villes et 25 années : il justifie le choix, sans le prouver en général.

Limite commune aux deux tests : $\beta$ et $N$ ont été choisis sur 2001-2025, c'est-à-dire sur les années qui servent aussi à les juger, donc les résultats sont probablement un peu optimistes. Pour une validation propre, il faudrait choisir $\beta$ et $N$ sur une période plus ancienne (par exemple 1971-2000), puis les tester sur 2001-2025.

#### Fragilité de la VaR 95 %
La VaR 95 % (montant d'indemnités dépassé une année sur vingt) est affichée, mais on ne peut pas trop s'y fier avec 15 années d'historique :
- avec 15 valeurs, le 95e centile s'obtient par interpolation entre la 14e et la 15e valeur classées, donc entre les deux plus fortes années de l'échantillon. Il dépend presque entièrement de deux observations ;
- il change beaucoup selon la période. Selon la fenêtre de 15 ans choisie entre 1986 et 2025, il va de 13 172 € à 15 727 € à Nice (+19 %), et de 16 590 € à 24 239 € à Brest (+46 %) ;
- un bootstrap sur 2011-2025 donne à Brest un intervalle de confiance à 90 % de 21 840 € à 26 570 €.

C'est pour ça que la VaR n'entre pas dans la prime. Elle donne seulement un ordre de grandeur d'une mauvaise année. La prime repose sur la moyenne et l'écart-type, beaucoup plus stables sur 15 années. Pour une VaR fiable, il faudrait un historique plus long (le curseur va jusqu'à 30 ans) ou ajuster une loi sur les indemnités annuelles.

---

### 5. Source des données météo et limites

La pluie est téléchargée au moment du calcul depuis Open-Meteo (API gratuite, sans clé), qui utilise les réanalyses ERA5 et ERA5-Land du centre européen ECMWF.

Chaque série téléchargée est gardée 12 heures en mémoire, et ce cache est partagé par tous les utilisateurs de l'application en ligne. L'archive n'est mise à jour qu'une fois par jour et les années passées ne changent plus, donc les données restent à jour. Le cache évite juste de retélécharger 15 à 40 ans de pluie à chaque clic, et de dépasser la limite de requêtes du service gratuit. Rien n'est écrit sur le disque, une erreur réseau n'est jamais gardée en cache, et l'heure de récupération des données s'affiche sous chaque résultat. Dans l'onglet Tarification, on voit aussi le dernier jour de pluie disponible dans l'archive, en général une semaine avant la date du jour.

- Ce sont des valeurs calculées sur un point de grille d'environ 10 à 25 km de côté, le plus proche de la ville choisie, et non des relevés de station au sol. C'est pour ça que le logiciel parle de « point de grille ».
- Les réanalyses ont tendance à lisser les fortes pluies (les orages locaux sont sous-estimés) et à compter trop de jours de pluie faible (une bruine étalée sur toute la maille).
- Dans le modèle, toute pluie réduit le chiffre d'affaires, et seuls les jours au-delà du seuil de perte déclenchent une indemnité. Le nombre de jours pluvieux et l'intensité des épisodes comptent donc directement dans la prime. Selon la ville, le premier biais tend à sous-estimer la prime et le second peut la surestimer.

#### Comparaison avec une station au sol (Nice, 2001-2025)
Pour mesurer ces biais, on a comparé les données du logiciel aux relevés de la station Nice-aéroport (identifiant GHCN-Daily `FRE00104120`, relevés Météo-France diffusés par le [NCEI](https://www.ncei.noaa.gov), source citée dans le sujet), sur 25 années complètes sans aucun jour manquant. C'est aussi la station qui sert à caler la correction pour Nice : le script de comparaison la lit dans le fichier de calage, pour que les deux utilisent les mêmes relevés. Le calcul se refait avec `python scripts/comparaison_station.py`.

| Moyenne annuelle (profil par défaut) | Open-Meteo brut | Open-Meteo corrigé | Station Nice-aéroport | Écart brut | Écart corrigé |
|---|---|---|---|---|---|
| Cumul de pluie | 821 mm | 716 mm | 714 mm | +15 % | 0 % |
| Jours avec pluie (> 0 mm) | 157 | 86 | 86 | +83 % | 0 % |
| Jours ≥ 1 mm | 93 | 60 | 61 | +54 % | −2 % |
| Jours ≥ 6 mm (seuil de perte) | 36,3 | 31,4 | 31,2 | +16 % | +1 % |
| Jours ≥ 10 mm (activité arrêtée) | 24,2 | 22,4 | 22,3 | +9 % | +1 % |
| Pluie journalière maximale | 61,7 mm | 68,7 mm | 69,3 mm | −11 % | −1 % |
| Prime pure $E[I]$ | 11 782 € | 10 420 € | 10 415 € | +13 % | 0 % |
| Prime commerciale | 15 196 € | 13 494 € | 13 463 € | +13 % | 0 % |
| Résultat annuel non assuré | 168 071 € | 180 875 € | 180 972 € | −7 % | 0 % |

<p align="center"><img src="figures/comparaison_station_nice.png" alt="Indemnités annuelles et nombre de jours de pluie selon la source" width="100%"></p>
<p align="center"><em>Figure 6 : Nice, 2001-2025, indemnités annuelles et jours de pluie selon la source (réanalyse ou station).</em></p>

Ce qu'on en tire :
- On retrouve les deux biais attendus. La réanalyse compte presque deux fois plus de jours de pluie que la station (157 contre 86 par an), surtout des jours de bruine sous 1 mm, et sous-estime les épisodes extrêmes (maximum de 62 mm contre 69 mm).
- Pour ce modèle, c'est l'excès de jours pluvieux qui pèse le plus. Il y a aussi plus de jours au-delà du seuil de perte de 6 mm (+16 %). La prime calculée sur Open-Meteo est donc environ 13 % plus élevée qu'avec la station, et le résultat non assuré est sous-estimé de 7 %. Sans correction, le logiciel est prudent pour l'assureur et un peu cher pour le client.
- L'ordre des années est bien respecté : la corrélation des indemnités annuelles entre les deux sources est de 0,87. Les bonnes et les mauvaises années sont les mêmes, donc l'analyse rétrospective garde son sens.
- Ce surcoût est maintenant corrigé dans le tarif (voir ci-dessous). La colonne « corrigé » du tableau est calculée sur la période même du calage ; la validation sur une période non utilisée vient juste après.

#### Correction du biais dans le tarif
Le logiciel corrige la pluie de réanalyse avant de calculer la prime et l'analyse rétrospective, par la méthode des quantiles (quantile mapping), courante pour corriger les sorties de modèles climatiques :

$$pl_t^{\text{corrigée}} = F_{\text{station}}^{-1}\big(F_{\text{réanalyse}}(pl_t)\big)$$

Chaque pluie journalière de la réanalyse est remplacée par la pluie de la station qui a le même rang dans la distribution. Les bruines que la station ne voit pas deviennent des jours secs, et les intensités autour du seuil de perte sont recalées sur la station. L'ordre des journées ne change pas.

- Choix des stations : pour chacune des 44 villes du menu, le script `scripts/calibrer_correction.py` cherche une station française du réseau GHCN-Daily (NCEI) à moins de 25 km, avec des relevés de pluie complets à au moins 85 %. Parmi les stations valides à moins de 3 km de plus que la plus proche, on prend la plus complète (à Nice, `FRE00104120`, complète à 100 %, plutôt que `FRM00007690`, du même aéroport mais complète à 95 %). Les tables de quantiles sont dans `data/calibration_stations.json`. 25 villes ont une station de référence. Pour les 19 autres (Bordeaux, Grenoble, Pau, Bayonne, Biarritz…), la pluie n'est pas corrigée et l'application l'indique.
- Validation hors échantillon : la correction a été calée sur 2001-2013 seulement, puis on a comparé les indemnités annuelles moyennes de 2014-2025 à celles calculées sur la station.

| 25 villes, période de test 2014-2025 | Réanalyse brute | Réanalyse corrigée |
|---|---|---|
| Écart moyen des indemnités à la station | +22,9 % | +11,5 % |
| Écart absolu moyen | 24,1 % | 13,3 % |
| Villes où l'estimation se rapproche de la station | | 14 sur 25 |

Sur des années qu'elle n'a pas vues, la correction divise presque par deux l'erreur moyenne. On l'a comparée à une méthode plus simple, qui multiplie les indemnités par le rapport station / réanalyse observé sur 2001-2013. Les deux se valent en moyenne (13,4 % d'écart absolu moyen pour la méthode simple), mais la méthode simple ne corrige pas la pluie elle-même, ce qui est moins cohérent.

- Activation ville par ville : dans 11 villes sur 25 (Brest, Caen, Cannes, Lille, Limoges, Lyon, Nantes, Poitiers, Rennes, Rouen, Tours), la correction a éloigné l'estimation de la station sur 2014-2025 (Brest passe de −13 % à +27 %, Lille de −3 % à +12 %), parce que l'écart entre les deux sources a changé d'une période à l'autre. Dans ces villes, l'interrupteur est désactivé par défaut. Il reste activé dans les 14 villes où la correction a amélioré le tarif. Ce réglage utilise la période de test elle-même. C'est une règle de prudence, qui ne vaut pas validation.
- Effet sur le tarif à Nice (souscription au 14/11/2026) : la prime commerciale passe de 15 875 € à 14 183 € (−10,7 %), ce qui compense l'essentiel du surcoût de 13 % mesuré face à la station.
- Information future dans l'analyse rétrospective : la table de correction est calée une fois pour toutes sur 2001-2025, puis appliquée à toutes les années, y compris pour tarifer « a priori » une année comme 1998. La prime rétrospective utilise donc indirectement des relevés postérieurs à l'année étudiée. On l'assume : la correction ne touche que la forme de la distribution des pluies (combien de jours de bruine, quelle intensité). La pluie tombée l'année étudiée reste celle de la réanalyse. Pour une rétrospective strictement a priori, il suffit de désactiver la correction.
- Limites : même là où elle est activée, il reste en moyenne un léger surcoût, et certaines stations sont à 15-25 km de la ville (Paris-Orly, Marseille-Marignane, Bâle-Mulhouse, la Pointe de Chassiron pour La Rochelle). L'interrupteur de la barre latérale permet toujours de comparer les deux tarifs.

---

### 6. Tests

Les tests automatisés se lancent sans connexion Internet :
```bash
python -m pytest tests/ -v
```
