# BRIEF — Couches lentes : des pas qui tournent (année, mois, phase, Lune en maison)

*2026-12-06 · Pour OpenChamber. **Priorité n° 1** du chantier variété (voir
`SIMULATION_CONSEILS.md`). Circuit : OpenChamber rédige → Claude Code révise →
**reformulation** (`outils/reformulation.py`, ChatGPT) → Claude Code intègre.*

## Pourquoi

Ces 38 entrées restent à l'écran des jours, parfois des semaines : le pas de l'année reste
affiché ~29 jours de suite, le pas du mois ~30. Un seul pas par entrée devient un refrain.
À elles seules, elles produisent près de la moitié des « une seule chose » que la lectrice
croise.

**Le moteur est prêt** : une entrée peut porter `gestes_variantes` (une liste). Le pas
affiché tourne **chaque semaine** pour l'année et le mois, **chaque jour** pour la phase et
la Lune en maison. On écrit donc **des pas en plus**, sans toucher aux miroirs.

## Combien

| Couche | Fichier | Entrées | Pas à écrire par entrée | Total |
|---|---|---:|---:|---:|
| Année personnelle | `nombres.json` → `annee_perso` | 9 | 5 | 45 |
| Mois personnel | `mois_detail.json` → `mois_perso` | 9 | 4 | 36 |
| Phase lunaire | `ciel.json` → `phases` | 8 | 3 | 24 |
| Lune en maison | `ciel.json` → `lune_maison` | 12 | 2 | 24 |
| **Total** | | **38** | | **129** |

**De plus, 8 pas actuels portent la recette « une seule chose » : ils sont réécrits.** Ce
sont l'année 4 et 5, le mois 2 et 5, les phases gibbeuse et balsamique, les maisons 4 et 6.

## Les règles

1. **Le miroir de l'entrée reste la boussole** : chaque pas répond à ce qu'il dit. Relis le
   miroir, le `de_quoi_il_s_agit` du mois, et le sens du nombre ou de la phase.
2. **Les pas d'une même entrée couvrent des familles différentes** : jamais deux de la même
   famille. Chaque entrée compte au moins un pas parmi **savourer, gratitude, douceur envers
   soi, corps ou dehors** : ce sont les familles presque absentes aujourd'hui (2 % de ce qui
   est lu).
3. **Chaque pas naît d'une idée précise** de `../_distillation/cartes_de_concepts.md`
   (§livre.idée), prise dans la palette ci-dessous. On reprend l'idée, jamais la phrase.
   Une idée sert au plus 3 fois dans toute l'app.
4. **Le rythme de la couche** : les pas de l'année et du mois se vivent « cette semaine » ;
   ceux de la phase et de la Lune, « aujourd'hui ».
5. **Ce qui fait le tic** : pas de « une seule / un seul », pas de « une phrase, pas une
   liste », pas de « dix minutes suffisent », pas de « Choisis » en ouverture. Varie aussi
   les chiffres et les durées : les pas actuels en abusent (« dix minutes », « une heure »,
   « deux heures »).
6. **Le reste de la charte** : tutoiement, langage clair, formulation positive, un pas de
   25 à 50 mots, faisable par n'importe qui (sans budget, sans jardin, sans enfants).

## Les palettes de livres

**Année et mois (par nombre)**

| Nombre | Sens | Livres |
|---|---|---|
| 1 | départ | Clear, Gilbert, Pressfield, Cameron |
| 2 | lien, attente | Johnson, Chapman, Weekes, Lyubomirsky (lien) |
| 3 | expression | Cameron, Brown (*Gifts*), Faber & Mazlish, Rubin |
| 4 | construire | Tharp, Newport, Clear, Walker |
| 5 | changement | Rubin, Lyubomirsky (nouveauté), Dweck, Sapolsky |
| 6 | soin, foyer | Neff, Siegel & Bryson, Chapman, Emmons |
| 7 | retrait, sens | André, Tolle, Frankl, Weekes |
| 8 | ressources, pouvoir | Housel, Emmons, Covey, Brown (*Daring*) |
| 9 | fin, transmission | Chödrön, Emmons, Frankl, Lyubomirsky (bonté) |

**Phases lunaires**

| Phase | Livres |
|---|---|
| nouvelle | Cameron, Gilbert, André (l'intention) |
| croissante | Clear, Tharp |
| premier quartier | Dweck, Pressfield, Neff |
| gibbeuse | Tharp, Rubin (l'essentiel d'une œuvre) |
| pleine | Lyubomirsky (savourer), André, Emmons |
| diffusante | Lyubomirsky (lien, bonté), Emmons, Faber |
| dernier quartier | Chödrön, Neff, Housel |
| balsamique | Walker, André, Weekes |

**Lune en maison**

| Maison | Livres |
|---|---|
| 1 | Neff, Brown |
| 2 | Housel, Emmons |
| 3 | Faber & Mazlish, Ras |
| 4 | Siegel & Bryson, André |
| 5 | Brown (*Gifts*, le jeu), Gilbert |
| 6 | Walker, Sapolsky |
| 7 | Johnson, Chapman |
| 8 | Brown (*Daring*), Chödrön |
| 9 | Gilbert, Dweck |
| 10 | Pressfield, Newport |
| 11 | Lyubomirsky, Covey |
| 12 | André, Weekes |

## Livrable attendu

Un fichier par couche dans `reformulation/` : `couches-annee.md`, `couches-mois.md`,
`couches-phases.md`, `couches-maisons.md`. Pour chaque entrée :
- la clé et le miroir actuel, pour rappel ;
- le pas actuel, gardé ou réécrit (s'il est réécrit, donner l'ancien et le nouveau) ;
- les nouveaux pas, chacun avec sa **famille** et sa **source** (§livre.idée).

Ne modifie pas les JSON. À l'intégration, Claude Code range les pas dans
`gestes_variantes` et leurs sources dans un champ interne parallèle, `sources_variantes`.
Ensuite, il relance `outils/simulation_conseils.py` : la colonne « j. focal » doit chuter,
et savourer, douceur et gratitude doivent monter.

## Ordre conseillé

L'année d'abord : c'est elle qui dure le plus longtemps et pèse le plus. Puis le mois, la
phase et les maisons. On peut livrer couche par couche.
