# BRIEF — Lot 9 : nourrir les transits avec les livres peu utilisés (suite)

*2026-12-08 · Pour OpenChamber, après le Lot 8. Circuit habituel : OpenChamber rédige → Claude Code
vérifie et corrige → ChatGPT (touche finale) → Claude Code intègre, avec les sources,
le cliquet et les tests.*

## Où on en est

Les Lots 6, 7 et 8 sont intégrés : dans les transits, 222 pas sur 256 ont une source,
tirés de 27 livres. **Ce lot termine la table** avec les 34 pas restants. §28 et §29
restent exclus.

## Ce lot : 34 pas

**Les 34 pas de Mars** dans `transits_precis` (les clés qui commencent par `mars_`), dans
l'ordre du fichier.

Attention aux phases : quand une entrée a `approche`, `coeur` et `retrait`, chaque phase
a son propre pas et reçoit sa propre source.

Pour lister ce qui n'a pas de source :

```bash
python3 - <<'PY'
import json
t = json.load(open("data/corpus/transits.json"))["transits_precis"]
for k, v in t.items():
    if not isinstance(v, dict) or not k.startswith("mars_"):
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

Ce sont les 12 livres les moins utilisés. `python3 outils/sources.py --idees` liste les idées
jamais utilisées.

| § | Livre | Idées utilisées |
|---|---|---|
| §20 | The Gifts of Imperfection | 10 sur 40 |
| §5 | Man's Search for Meaning | 9 sur 35 |
| §3 | Le pouvoir du moment présent | 11 sur 40 |
| §16 | Hope and Help for Your Nerves | 13 sur 47 |
| §1 | Atomic Habits | 14 sur 50 |
| §10 | Les fabuleux pouvoirs des accords toltèques | 10 sur 35 |
| §11 | Attached | 12 sur 40 |
| §23 | Why We Sleep | 12 sur 40 |
| §24 | Why Zebras Don't Get Ulcers | 12 sur 40 |
| §2 | Big Magic | 13 sur 40 |
| §12 | Daring Greatly | 13 sur 40 |
| §13 | Deep Work | 13 sur 40 |

Répartis les idées : **pas plus de 4 idées d'un même livre** dans ce lot, chaque idée une
seule fois, et aucune idée déjà utilisée trois fois ailleurs.

**Leçons des Lots 6 à 8** (ce que la révision a dû corriger) :
- **Pas de phrase abstraite ou de maxime.** Des phrases comme « la saison des portes
  ouvertes se traverse » ou « ce qu'on délaisse se décale » ont été réécrites. La phrase du
  « pourquoi » doit se comprendre seule, sans relire le miroir.
- **Pas d'accord caché** dans les participes ou les pronoms : « qui t'a irrité »,
  « calmé », « chez lui », « bien traité », « un cerveau fatigué ».
- **Le pas ne recopie pas 8 mots de l'amorce**, ni à l'aller ni au retour.
- **Pas de mot répété trois fois dans un même pas.**
- **Pas d'accord caché non plus dans « ouvert », « rassuré », « entendu » appliqués à la personne.**
- **Pas de futur qui annonce un résultat** (« ça va clarifier », « tu verras ») : un test le refuse.
- **Mars pousse à l'action, mais le pas reste doux** : on canalise l'énergie, sans appel au combat.
- **Une retouche d'accord dans un pas « inchangé » compte comme une réécriture** : signale-la.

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

Un fichier `reformulation/livres-lot9.md`, **sans toucher au JSON**. Pour chaque pas :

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
