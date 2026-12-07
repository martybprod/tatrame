# Simulation — ce que la lectrice vit sur 60 jours

*2026-12-06 · `python outils/simulation_conseils.py --jours 60` · 7 thèmes distincts (profils
anonymisés P1-P7), 60 jours à partir d'aujourd'hui, vrai calcul du Jour (`_jour_pour_calcule`).
Lecture seule.*

## En bref

- **L'écran du Jour affiche environ 9 conseils par jour** : le pas du fil, du transit, de la
  phase lunaire, de la Lune en maison, de l'année et du mois personnels, plus les invitations
  des trois cartes.
- **La recette « une seule chose » est vue presque chaque jour** : de 22 à 59 jours sur 60
  selon le profil, et plus de 38 jours pour 5 profils sur 7. Ta sensation est confirmée.
- **Elle ne vient pas surtout du fil ni du Tarot, mais des couches LENTES**, celles qui
  reviennent tous les jours pendant des semaines ou des mois.
- **Le fil et les transits sont déjà riches** : un même pas revient en moyenne 1,1 à 1,2 fois.
  Le travail fait sur ces deux tables a donc porté ses fruits.

## D'où vient la répétition — par case de l'écran

| Case | Textes dans le corpus | Un même texte revient en moyenne | Au pire | Jours « une seule chose » (7 profils × 60 j.) |
|---|---|---|---|---|
| Pas de l'**année** personnelle | 9 | **29 jours** | 34 j. | **200** |
| Pas du **mois** personnel | 9 | **30 jours** | 31 j. | 31 |
| Pas de la **phase** lunaire | 8 | 7,5 jours | 9 j. | 48 |
| Pas de la **Lune en maison** | 12 | 5 jours | 9 j. | 57 |
| Invitation de la **carte du jour** | 22 | 4,6 jours | 7 j. | — |
| Invitation de la **carte perso** | 22 | 3 jours | 10 j. | 27 |
| Invitation de la **mineure** | 112 | 1,6 jour | 3 j. | 29 |
| Pas du **fil** | 420 | 1,2 jour | 4 j. | 22 |
| Pas du **transit** | 256 | 1,1 jour | 3 j. | 37 |

**La découverte principale** : le pas de l'année reste affiché tous les jours pendant toute
l'année. Plusieurs des 9 textes contiennent « une phrase, pas une liste » ou « un seul ». Ces
quelques textes produisent à eux seuls **près de la moitié** des rencontres avec la recette
(200 sur 451). Le pas du mois fait de même pendant 30 jours.

**Autrement dit** : 9 conseils sont affichés chaque jour, mais 4 d'entre eux (année, mois,
phase, Lune en maison) ne changent presque pas. Ce sont eux qui donnent l'impression de
relire la même chose, et ils viennent de 38 textes seulement.

## Les familles croisées (7 profils × 60 jours)

| Famille | Part |
|---|---:|
| Lien | 16,6 % |
| Observation | 12,1 % |
| **Focalisation** | **12,0 %** |
| Écriture | 9,9 % |
| Parole | 7,6 % |
| Corps | 5,1 % |
| Concret | 4,1 % |
| Acceptation | 3,8 % |
| Dehors | 1,3 % |
| Pause | 1,1 % |
| **Savourer** | **0,9 %** |
| **Douceur envers soi** | **0,6 %** |
| **Gratitude** | **0,5 %** |
| Non classé | 24,3 % |

Les familles les plus nourrissantes selon la recherche (savourer, douceur, gratitude) pèsent
ensemble **2 %** de ce que la lectrice lit. Sur un même écran, deux conseils de la même
famille apparaissent **50 à 59 jours sur 60**.

## Ce que ça change au plan

**Priorité nouvelle : les couches lentes (38 textes).** C'est là que l'effort rapporte le
plus, bien avant les lots du Tarot et du fil :

1. **Année (`nombres.json`, 9 pas) et mois (`mois_detail.json`, 9 pas)** : chaque nombre
   reçoit **un petit jeu de pas** (4 à 6), de familles et de livres différents, que le moteur
   fait tourner semaine après semaine. Le message de fond de l'année reste le même ; c'est la
   façon de le vivre qui change. *(Petite modification du moteur : `geste` peut être une liste,
   et le choix se fait selon la date, de façon déterministe.)*
2. **Phase lunaire (8) et Lune en maison (12)** dans `ciel.json` : 3 variantes chacune, sur le
   même principe.
3. **Carte du jour (22 arcanes)** : la même pour tout le monde le même jour. Lui donner 2 ou 3
   invitations, qui tournent selon le profil.
4. **Ensuite seulement**, les Lots 1-3 (Tarot, fil), qui restent utiles mais pèsent moins
   dans le vécu.

**Question de fond, pour toi** : 9 conseils par jour, est-ce le bon nombre ? La richesse
vient aussi de la retenue. Une piste serait **un seul « pas du jour » mis en avant**, choisi
parmi les candidats pour sa famille (la moins vue récemment). Les autres resteraient des
miroirs ou des lectures. Ce serait plus clair pour la lectrice, et chaque conseil compterait
davantage.

## Après les couches lentes (2026-12-06, même mesure)

142 pas intégrés : année, mois, phases et Lune en maison. Ils ont été rédigés par
OpenChamber, révisés par Claude Code, puis retouchés par ChatGPT.

| Mesure (7 profils × 60 j.) | Avant | Après |
|---|---:|---:|
| Un même conseil revu, au pire | 34 jours | **8 à 10 jours** |
| Jours avec « une seule chose » | 22 à 59 | **14 à 17** |
| Part de la focalisation | 12,0 % | **3,2 %** |
| Savourer | 0,9 % | **5,4 %** |
| Gratitude | 0,5 % | **2,6 %** |
| Douceur envers soi | 0,6 % | **2,0 %** |
| Corps | 5,1 % | **10,2 %** |
| Livres croisés par profil | — | 18 à 22 |

Les jours avec « une seule chose » qui restent viennent du fil, des transits et du Tarot
(Lots 2 et 3). Il reste aussi un point : deux conseils de la même famille apparaissent
encore sur le même écran 46 à 53 jours sur 60.

## Fin du chantier (2026-12-06, Lots 1 à 5 intégrés)

La recette « une seule chose » a disparu de toutes les tables : `outils/sources.py`
compte 0 texte, et les plafonds sont à 0.

| Mesure (7 profils, 60 jours) | Avant le chantier | Après les couches lentes | **Fin du chantier** |
|---|---|---|---|
| Jours avec « une seule chose » | 22 à 59 | 14 à 17 | **0** |
| Conseil le plus revu | 34 jours | 8 à 10 | **8 à 10** |
| Conseils distincts par profil | — | — | **236 à 253** |
| Livres croisés par profil | — | 18 à 22 | **22 à 26** |
| Savourer | 0,9 % | 5,4 % | **5,8 %** |
| Gratitude | 0,5 % | 2,6 % | **2,6 %** |
| Douceur | 0,6 % | 2,0 % | **2,0 %** |
| Corps | 5,1 % | 10,2 % | **10,5 %** |
| Jours avec deux conseils de la même famille sur un écran | 46 à 53 | 46 à 53 | **48 à 55** |

**Ce qui reste à faire.** Les doublons de famille sur un même écran n'ont pas bougé.
Supprimer la recette ne les règle pas : il faut que l'écran du jour évite de montrer deux
conseils de la même famille. On peut le faire comme pour la carte du matin
(`moteur/familles.py`), mais pour toutes les cases. C'est un chantier d'affichage, pas de
corpus. Note aussi que le classement en familles est approximatif : 29 % des conseils
tombent dans « autre ».

## Doublons d'écran (2026-12-06, chantier d'affichage)

*BRIEF_doublons_famille_ecran.md. Aucun texte du corpus n'a été réécrit : le pas
existant tourne en évitant, quand c'est possible, une famille déjà présente à
l'écran.*

La règle vit dans `app.py` (`_jour_pour_calcule`, voir `_choisir_geste` et
`_debut_periode` ; tests : `tests/test_doublons_ecran.py`) :

1. Le décor est posé d'office : les familles des conseils SANS variantes — le
   pas du fil, celui du transit, les invitations des trois cartes.
2. Puis les couches à variantes prennent leur pas l'une après l'autre (l'année
   et le mois d'abord, la phase et la Lune en maison ensuite : les lentes
   restent à l'écran, les rapides s'ajustent autour). Le pas de la date reste
   par défaut ; s'il tombe dans une famille déjà prise, on prend un pas de
   famille neuve. La famille « autre » ne compte jamais : elle ne bloque pas,
   et on ne fuit pas vers elle.
3. Le pas de l'année et du mois, qui parle « cette semaine », est choisi au
   PREMIER jour de la période (semaine × entrée), puis figé : il ne change
   jamais en cours de semaine. Les jours suivants relisent le pas du jour
   d'ancrage, recalculé de la même façon (mémoïsé) — le calcul reste une
   fonction pure de (naissance, date), la thèse déterministe tient.
4. Deux garde-fous empêchent l'esquive de recréer du refrain : les pas des
   tours VOISINS de la rotation (hier et demain, ou la semaine dernière et la
   semaine prochaine) sont écartés — l'un vient d'être servi, l'autre le sera
   de toute façon. Une couche quotidienne garde le tour suivant en dernier
   recours ; l'année et le mois n'ont aucun repli de ce genre (deux semaines
   de suite, c'est le refrain qu'on vient d'éteindre) : s'il ne reste rien, le
   pas de la date est gardé, doublon compris. Et quand plusieurs pas de
   familles neuves restent, celui qui est pris tourne avec la date.

| Mesure (7 profils × 60 j.) | Avant | Après |
|---|---:|---:|
| Jours avec deux conseils de la même famille (par profil) | 48 à 55 | **36 à 44** |
| Total sur 420 jours | 357 | **284 (−20 %)** |
| Part de « lien » (la famille la plus chargée) | 14,1 % | **11,1 %** |
| Savourer | 5,8 % | **6,7 %** |
| Gratitude | 2,6 % | **4,0 %** |
| Douceur | 2,0 % | **2,4 %** |
| Jours « une seule chose » | 0 | **0** |
| Conseil le plus revu | 8 à 10 j. | **8 à 16 j.** |

**Ce qui reste, et pourquoi.** Près de la moitié des paires en collision
(174 sur 408) n'implique AUCUNE couche à variantes : fil × transit (45 paires)
en tête, puis les cartes entre elles — il n'y a rien à actionner, la parade
serait des variantes sur les couches fixes elles-mêmes. Le reste se heurte aux
entrées dont les pas couvrent trop peu de familles : quand deux familles sur
trois sont déjà à l'écran, la troisième est la seule issue et elle revient une
autre semaine. Le transit, sans variantes, participe encore à 157 paires sur
408.

Les « plus revus » à 14-16 jours (contre 8-10 avant) restent étalés : le même
pas ne tient jamais plus d'une semaine d'affilée — sauf un chevauchement de
9 jours sur un profil, deux esquives voisines qui convergent. C'est le prix de
l'évitement ; le lot de rédaction ci-dessous le fait reculer.

**Le prochain lot de rédaction** (par ordre de rendement — écrire des pas dans
des familles rares : gratitude, douceur, savourer, pause, limite) :

- **la Lune en maison** (`ciel.json`) : 9 entrées sur 12 n'ont que deux
  familles réelles parmi leurs pas ; la maison 9 n'en a qu'une (écriture) ;
- **le mois personnel 7 et 9** (`mois_detail.json`) : deux familles
  (corps/douceur ; concret/lien) ;
- **l'année 2** (`nombres.json`) : six pas pour trois familles, dont cinq en
  corps ou lien — les familles les plus souvent déjà prises à l'écran ;
- à terme, des variantes sur les couches fixes (fil, transit, invitations des
  cartes) : elles portent l'autre moitié des doublons.

## Refaire la mesure

```bash
python outils/simulation_conseils.py --jours 60
```

À relancer après chaque lot : la colonne « j. focal » doit tomber, et les familles savourer,
douceur et gratitude doivent monter.
