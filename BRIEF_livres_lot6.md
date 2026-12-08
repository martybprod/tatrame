# BRIEF — Lot 6 : nourrir les transits avec les livres peu utilisés

*2026-12-07 · Pour OpenChamber. Circuit habituel : OpenChamber rédige → Claude Code
vérifie et corrige → ChatGPT (touche finale) → Claude Code intègre, avec les sources,
le cliquet et les tests.*

## Ce qu'on a mesuré

- **Les livres** : les cartes de concepts (`../_distillation/cartes_de_concepts.md`)
  contiennent 1 343 idées. Seules 271 servent dans l'app, soit 20 %. La moitié des livres
  servent à moins de 15 %.
- **Les transits** : `transits.json` est la table la plus vue de l'app (le conseil
  « Aujourd'hui » vient surtout d'elle). Pourtant, 234 de ses 256 pas n'ont aucune
  source, et les 22 autres viennent de 7 livres seulement.

Le Lot 6 relie les deux : on donne aux pas des transits une idée tirée d'un livre peu
utilisé.

## Ce lot : 60 pas au maximum

1. **Les 28 pas de `transits_generiques`** qui n'ont pas de `source_livre`.
2. **Les pas de `transits_precis` dont la planète en transit est la Lune.** Ce sont ceux
   qui reviennent le plus souvent à l'écran. Prends-les dans l'ordre du fichier jusqu'à
   atteindre 60 pas au total.

Pour lister ce qui n'a pas de source :

```bash
python3 - <<'EOF'
import json
t = json.load(open("data/corpus/transits.json"))
for s in ("transits_generiques", "transits_precis"):
    for k, v in t[s].items():
        if isinstance(v, dict) and not v.get("source_livre"):
            print(s, k)
EOF
```

## Les livres à privilégier

Prends tes idées **d'abord** dans ces livres. Ils servent à moins de 20 %.
`python3 outils/sources.py --idees` liste toutes les idées jamais utilisées.

| § | Livre | Idées utilisées |
|---|---|---|
| §11 | Attached | 0 sur 40 |
| §10 | Les accords toltèques | 0 sur 35 |
| §3 | Le pouvoir du moment présent | 2 sur 40 |
| §14 | Essentialism | 2 sur 40 |
| §15 | Hold Me Tight | 2 sur 40 |
| §4 | Les 7 Habitudes | 3 sur 43 |
| §13 | Deep Work | 3 sur 40 |
| §21 | The Psychology of Money | 3 sur 40 |
| §17 | How to Talk So Kids Will Listen | 4 sur 43 |
| §22 | The Whole-Brain Child | 4 sur 40 |
| §8 | The War of Art | 4 sur 35 |
| §9 | When Things Fall Apart | 5 sur 39 |
| §5 | Man's Search for Meaning | 5 sur 35 |
| §2 | Big Magic | 6 sur 40 |
| §20 | The Gifts of Imperfection | 6 sur 40 |
| §23 | Why We Sleep | 6 sur 40 |
| §24 | Why Zebras Don't Get Ulcers | 6 sur 40 |
| §1 | Atomic Habits | 7 sur 50 |

**Une vérification d'abord** : §28 (*Le pouvoir de la vulnérabilité*) et §29 (*Un rien
peut tout changer*) sont à 0 %. Ils sont peut-être la version française de *Daring
Greatly* (§12) et d'*Atomic Habits* (§1). Si c'est le cas, n'y puise pas et signale-le.

Répartis les idées : **pas plus de 5 idées d'un même livre** dans ce lot, et chaque idée
une seule fois.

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

Un fichier `reformulation/livres-lot6.md`, **sans toucher au JSON**. Pour chaque pas :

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
- ta réponse sur §28 et §29.

## Fichiers à ne pas toucher

- les fichiers de Relations : `GRAMMAIRE_RELATIONS.md`, `data/corpus/rel_*.json`,
  `moteur/lecture_relations.py`, `tests/test_lecture_relations.py`,
  `maquettes/relations_pilote.html` ;
- `data/corpus/nombres_detail.json` ;
- `data/corpus/ciel_signe_*.json`.
