# BRIEF — Lot 7 : nourrir les transits avec les livres peu utilisés (suite)

*2026-12-07 · Pour OpenChamber, après le Lot 6. Circuit habituel : OpenChamber rédige → Claude Code
vérifie et corrige → ChatGPT (touche finale) → Claude Code intègre, avec les sources,
le cliquet et les tests.*

## Où on en est

Le Lot 6 a sourcé 60 pas, et *Attached* ainsi que *Les accords toltèques* sont entrés dans
le corpus. Dans les transits, 82 pas sur 256 ont maintenant une source, tirés de 25 livres.
**Il reste 174 pas sans source.** §28 et §29 sont désormais exclus du comptage, car ce
sont des traductions de livres déjà distillés : n'y puise pas.

## Ce lot : 62 pas

1. **Les 22 pas restants de la Lune** dans `transits_precis`, c'est-à-dire ceux qui n'ont
   encore aucune source, phases comprises.
2. **Les 40 pas du Soleil** dans `transits_precis`, toujours dans l'ordre du fichier.

Attention aux phases : quand une entrée a `approche`, `coeur` et `retrait`, chaque phase
a son propre pas et reçoit sa propre source.

Pour lister ce qui n'a pas de source :

```bash
python3 - <<'PY'
import json
t = json.load(open("data/corpus/transits.json"))["transits_precis"]
for k, v in t.items():
    if not isinstance(v, dict) or not k.startswith(("lune_", "soleil_")):
        continue
    if v.get("source_livre"):
        continue
    phases = [p for p in ("approche", "coeur", "retrait") if p in v]
    for p in phases or [None]:
        bloc = v[p] if p else v
        if "geste" in bloc and not bloc.get("source_livre"):
            print(k, p or "")
PY
```

## Les livres à privilégier

Ils servent encore à moins de 20 %. `python3 outils/sources.py --idees` liste les idées
jamais utilisées.

| § | Livre | Idées utilisées |
|---|---|---|
| §15 | Hold Me Tight | 4 sur 40 |
| §17 | How to Talk So Kids Will Listen | 5 sur 43 |
| §11 | Attached | 5 sur 40 |
| §10 | Les accords toltèques | 5 sur 35 |
| §21 | The Psychology of Money | 6 sur 40 |
| §23 | Why We Sleep | 6 sur 40 |
| §8 | The War of Art | 6 sur 35 |
| §2 | Big Magic | 7 sur 40 |
| §3 | Le pouvoir du moment présent | 7 sur 40 |
| §13 | Deep Work | 7 sur 40 |
| §14 | Essentialism | 7 sur 40 |
| §20 | The Gifts of Imperfection | 7 sur 40 |
| §24 | Why Zebras Don't Get Ulcers | 7 sur 40 |
| §4 | Les 7 Habitudes | 8 sur 43 |
| §1 | Atomic Habits | 9 sur 50 |

Répartis les idées : **pas plus de 5 idées d'un même livre** dans ce lot, chaque idée une
seule fois, et aucune idée déjà utilisée trois fois ailleurs.

**Leçons du Lot 6** (ce que la révision a dû corriger) :
- **Pas de phrase abstraite ou de maxime.** Des phrases comme « la saison des portes
  ouvertes se traverse » ou « ce qu'on délaisse se décale » ont été réécrites. La phrase du
  « pourquoi » doit se comprendre seule, sans relire le miroir.
- **Pas d'accord caché** dans les participes ou les pronoms : « qui t'a irrité »,
  « calmé », « chez lui », « bien traité », « un cerveau fatigué ».
- **Le pas ne recopie pas 8 mots de l'amorce**, ni à l'aller ni au retour.
- **Pas de mot répété trois fois dans un même pas.**

## Comment travailler chaque pas

1. **Lis le transit en entier** (amorce, miroir, pas). Le pas doit répondre à ce que le
   miroir décrit : un Saturne carré ne reçoit pas le même conseil qu'une Vénus trigone.
2. **Cherche l'idée qui colle vraiment** parmi les livres ci-dessus. Si aucune ne colle,
   prends une idée jamais utilisée d'un autre livre et signale-le. Ne force jamais une
   idée.
3. **Deux cas :**
   - si le pas actuel dit déjà l'idée trouvée, garde-le tel quel et ajoute seulement la
     source ;
   - sinon, réécris le pas autour de l'idée.
4. **Ajoute `"source_livre"`** au format habituel (titre — auteur §livre.idée), comme
   dans `fil.json`.

## Les règles d'écriture

- **Le sens avant la longueur.** Chaque pas dit en clair quoi faire, puis pourquoi ça
  aide. Une lectrice ordinaire comprend dès la première lecture. Garde à peu près la
  longueur actuelle, à ±30 %.
- **Un geste concret et faisable aujourd'hui**, ancré dans une scène de la vie ordinaire.
- **Reprends l'idée du livre, jamais sa phrase.** Pas de nom d'auteur ni de titre dans
  le texte : la source reste interne.
- **Formule en positif.** Reste neutre en genre : contourne les adjectifs accordés,
  comme « seul », « prêt » ou « attentif ».
- **Des mots courants au Québec comme en France** : pas de « créneau », de « souper » ni
  de « poser un geste ».
- **Évite la recette « choisis une seule chose »** : « une seule », « à la fois »,
  « suffit », « le reste peut attendre ». N'ouvre aucun pas par « Choisis ».
- **Ne répète pas l'amorce** : pas plus de 7 mots de suite en commun avec elle.
- **Évite les deux-points** dans les pas, et varie les débuts de phrase. N'ouvre pas tous
  les pas par « Aujourd'hui, ».

## Ce que tu livres

Un fichier `reformulation/livres-lot7.md`, **sans toucher au JSON**. Pour chaque pas :

```
### transits_precis.lune_carre-opposition_saturne  (coeur)
Miroir (rappel) : …
Ancien pas : …
Nouveau pas : …        (ou « inchangé » si seule la source s'ajoute)
Source : Titre — Auteur §NN.n
Pourquoi cette idée : une phrase
```

À la fin, ajoute :
- un tableau du nombre d'idées par livre ;
- les idées qui collaient mal, et ce que tu as fait à la place ;

## Fichiers à ne pas toucher

- les fichiers de Relations : `GRAMMAIRE_RELATIONS.md`, `data/corpus/rel_*.json`,
  `moteur/lecture_relations.py`, `tests/test_lecture_relations.py`,
  `maquettes/relations_pilote.html` ;
- `data/corpus/nombres_detail.json` ;
- `data/corpus/ciel_signe_*.json`.
