# BRIEF — Moins de conseils de la même famille sur l'écran du jour

*2026-12-06 · Pour OpenChamber. Chantier d'affichage, pas de corpus : on ne réécrit
aucun texte. Fait suite au chantier « variété des conseils » (voir
`SIMULATION_CONSEILS.md`, section « Fin du chantier »).*

## Le problème

L'écran du jour montre 8 à 9 conseils :
- les pas des couches (`textes[genre]["geste"]` : fil, transit, phase, Lune en maison,
  mois, année, chinois…) ;
- les invitations des cartes (`carte_jour`, `carte_min`, `carte_perso`).

La simulation (`python3 outils/simulation_conseils.py --jours 60`) montre que deux de
ces conseils appartiennent à la même famille (deux gestes d'écriture, deux gestes de
corps…) **48 à 55 jours sur 60**. Les familles sont définies dans `moteur/familles.py`
(`famille(texte)`).

Attention au calcul : avec 8 conseils et environ 13 familles, un doublon arrive presque
chaque jour par simple hasard. L'objectif n'est donc pas zéro. Il s'agit d'éviter les
doublons quand une autre option existe.

## Le levier : les variantes

Plusieurs couches ont déjà plusieurs pas possibles : `geste` plus `gestes_variantes`.
Aujourd'hui, `_choisir_geste(entree, date, rythme)` (`app.py`, vers la ligne 2453) prend
la variante selon la date seule, sans regarder le reste de l'écran.

**Proposition** : choisir la variante en tenant compte des familles déjà présentes à
l'écran.
1. Dans la fonction qui monte le jour (`app.py`, vers la ligne 2687, là où
   `_choisir_geste` est appelée pour chaque genre), traiter les genres par ordre de
   priorité. Les invitations des cartes et le fil sont fixes : ils fixent les premières
   familles.
2. Pour chaque couche à variantes, partir de la variante que donne la date, comme
   aujourd'hui. Si sa famille est déjà à l'écran, essayer les variantes suivantes dans
   l'ordre et prendre la première dont la famille est neuve. Si aucune n'est neuve,
   garder celle de la date.
3. La famille « autre » ne compte jamais comme doublon.

## Contraintes à respecter

- **Tout reste déterministe**, sans hasard ni LLM : le même profil et la même date
  donnent toujours le même écran. C'est vital, parce qu'une note du journal retrouve son
  miroir en recalculant le jour. Teste-le : deux calculs du même jour doivent donner les
  mêmes textes.
- **Le rythme ne change pas.** Le pas de l'année et du mois tourne tous les 7 jours, la
  phase et la Lune en maison tous les jours. Un pas d'année choisi pour éviter un doublon
  peut donc changer en cours de semaine. Si c'est le cas, garde la règle actuelle pour
  ces deux couches, à moins de trouver une solution qui tienne la semaine.
- **La carte du matin** (`moteur/familles.py`, `conseil_du_matin`, et
  `_conseil_matin` dans `app.py`) fait déjà une rotation de familles. Ne la casse pas :
  `tests/test_conseil_matin.py` doit passer.
- **Les gestes redondants** : `J.gestes_redondants(textes)`, juste après, retire déjà un
  geste quand deux s'ouvrent pareil. Garde ce filet, et place ta logique avant lui.
- **Ne touche pas** aux fichiers du chantier Relations (`GRAMMAIRE_RELATIONS.md`,
  `data/corpus/rel_*.json`, `moteur/lecture_relations.py`,
  `tests/test_lecture_relations.py`) ni aux fichiers `data/corpus/ciel_signe_*.json`.
  D'autres sessions y travaillent.
- **Pas de commit** : Claude Code relira avant.

## Ce qui est attendu

1. Le code, avec un test qui prouve que, sur un jour où un doublon est évitable, la
   variante choisie a une famille neuve.
2. La suite complète au vert : `venv/bin/python -m pytest -q`.
3. Une mesure avant/après :
   - lance `python3 outils/simulation_conseils.py --jours 60` ;
   - compare la colonne « j. doublon » et la répartition des familles ;
   - consigne le résultat dans `SIMULATION_CONSEILS.md`, dans une nouvelle section
     « Doublons d'écran ».
4. Si le gain reste faible parce que trop peu de couches ont des variantes, dis-le. Liste
   les couches qui en manquent : ce sera le prochain lot de rédaction.
