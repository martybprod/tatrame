# BRIEF — Lot 11 : nourrir les arcanes mineurs avec les livres

*2026-12-08 · Pour OpenChamber, après le Lot 10. Circuit habituel : OpenChamber rédige → Claude Code
vérifie et corrige → ChatGPT (touche finale) → Claude Code intègre, avec les sources,
le cliquet et les tests.*

## Où on en est

Les transits, les arcanes majeurs et le signe chinois ont tous une source. Il reste les
mineurs.

`mineurs.json` contient **deux jeux de 56 cartes** :
- le jeu **Ta Trame** (`feu_*`, `eau_*`, `air_*`, `terre_*`), celui que l'app affiche ;
- le jeu **classique** (`batons_*`, `coupes_*`, `epees_*`, `deniers_*`), qui ne sert que
  de secours quand une carte Ta Trame manque. Toutes sont dessinées, il n'est donc plus
  affiché. **On ne le traite pas.**

## Ce lot : 52 invitations

**Les 52 invitations du jeu Ta Trame** qui n'ont pas de source, dans l'ordre du fichier.

```bash
python3 - <<'PY'
import json
m = json.load(open("data/corpus/mineurs.json"))
for k, v in m.items():
    if k.startswith(("feu_", "eau_", "air_", "terre_")) and not v.get("source_livre"):
        print(k, "|", v.get("nom", ""), "|", v["invitation"][:60])
PY
```

**Lis aussi le champ `comprendre`** de chaque carte : il décrit son image. L'invitation
doit rester fidèle à cette image et au nom de la carte.

**Particularité des invitations** : elles commencent souvent par décrire la journée,
puis donnent le conseil. **Garde la description de la journée et les images de la
carte.** Ne touche qu'au passage qui porte le conseil, et seulement s'il faut le relier
à l'idée du livre.

## Les livres à privilégier

Ce sont les 14 livres les moins utilisés. `python3 outils/sources.py --idees` liste les idées
jamais utilisées.

| § | Livre | Idées utilisées |
|---|---|---|
| §20 | The Gifts of Imperfection | 13 sur 40 |
| §23 | Why We Sleep | 13 sur 40 |
| §16 | Hope and Help for Your Nerves | 16 sur 47 |
| §11 | Attached | 14 sur 40 |
| §14 | Essentialism | 14 sur 40 |
| §19 | Mindset | 14 sur 40 |
| §25 | S'aimer. Comment se réconcilier avec soi-même | 22 sur 61 |
| §4 | Les 7 Habitudes de ceux qui réalisent tout ce qu'ils entreprennent | 16 sur 43 |
| §15 | Hold Me Tight | 15 sur 40 |
| §1 | Atomic Habits | 19 sur 50 |
| §18 | Les 5 langages de l'amour | 15 sur 39 |
| §17 | How to Talk So Kids Will Listen & Listen So Kids Will Talk | 17 sur 43 |
| §10 | Les fabuleux pouvoirs des accords toltèques | 14 sur 35 |
| §21 | The Psychology of Money | 16 sur 40 |

Répartis les idées : **pas plus de 4 idées d'un même livre** dans ce lot, chaque idée une
seule fois, et aucune idée déjà utilisée trois fois ailleurs.

**Leçons des Lots 6 à 10** (ce que la révision a dû corriger) :
- **Pas de phrase abstraite ou de maxime.** Des phrases comme « la saison des portes
  ouvertes se traverse » ou « ce qu'on délaisse se décale » ont été réécrites. La phrase du
  « pourquoi » doit se comprendre seule, sans relire le miroir.
- **Pas d'accord caché** dans les participes ou les pronoms : « qui t'a irrité »,
  « calmé », « chez lui », « bien traité », « un cerveau fatigué ».
- **Le pas ne recopie pas 8 mots de l'amorce**, ni à l'aller ni au retour.
- **Pas de mot répété trois fois dans un même pas.**
- **Pas d'accord caché non plus dans « ouvert », « rassuré », « entendu » appliqués à la personne.**
- **Pas de futur qui annonce un résultat** (« ça va clarifier », « tu verras ») : un test le refuse.
- **Pas de « poser un geste »**, même dans un pas gardé (un est passé au Lot 9).
- **Pas de « Choisis » en début de phrase**, même au milieu d'un texte (ChatGPT l'a remis deux fois).
- **Une retouche d'accord dans un pas « inchangé » compte comme une réécriture** : signale-la.

## Comment travailler chaque pas

1. **Lis la carte en entier** (son nom, son `comprendre` et son invitation). Le conseil
   doit répondre au sens de la carte et à son élément (feu, eau, air, terre).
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

Un fichier `reformulation/livres-lot11.md`, **sans toucher au JSON**. Pour chaque texte, avec son chemin JSON complet :

```
### mineurs.feu_as.invitation
Sens (rappel) : …
Ancien texte : …
Nouveau texte : …      (ou « inchangé » si seule la source s'ajoute)
Source : Titre — Auteur §NN.n
Pourquoi cette idée : une phrase
```

À la fin, ajoute :
- un tableau du nombre d'idées par livre ;
- les idées qui collaient mal, et ce que tu as fait à la place.

## Fichiers à ne pas toucher

- les fichiers de Relations : `GRAMMAIRE_RELATIONS.md`, `data/corpus/rel_*.json`,
  `moteur/lecture_relations.py`, `tests/test_lecture_relations.py`,
  `maquettes/relations_pilote.html` ;
- `data/corpus/nombres_detail.json` ;
- `data/corpus/ciel_signe_*.json`.
