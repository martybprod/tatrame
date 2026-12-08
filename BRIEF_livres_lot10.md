# BRIEF — Lot 10 : nourrir les arcanes majeurs et le signe chinois avec les livres

*2026-12-08 · Pour OpenChamber, après le Lot 9. Circuit habituel : OpenChamber rédige → Claude Code
vérifie et corrige → ChatGPT (touche finale) → Claude Code intègre, avec les sources,
le cliquet et les tests.*

## Où on en est

Les Lots 6 à 9 ont sourcé toute la table des transits (256 pas sur 256). Il reste trois
tables avec des textes sans source :
- `arcanes.json` (les majeurs) : 21 `invitation` et 20 `invitation_personnelle` ;
- `chinois_detail.json` : 24 `geste` ;
- `mineurs.json` : 100 `invitation`, qui feront le Lot 11.

## Ce lot : 65 textes

1. **Les 41 invitations des arcanes majeurs** sans source (`arcanes.json`, sous
   `arcanes.<numéro>`, champs `invitation` et `invitation_personnelle`).
2. **Les 24 pas du signe chinois** sans source (`chinois_detail.json`, champ `geste`).

Pour les lister :

```bash
python3 - <<'PY'
import sys; sys.path.insert(0, "outils"); import sources
for c in sources.conseils():
    if c["table"] in ("arcanes", "chinois_detail") and not c["source"].strip():
        print(c["table"], c["champ"], "|", c["texte"][:70])
PY
```

Pour retrouver le chemin exact d'un texte, cherche son début dans le fichier JSON.

**Particularité des invitations de cartes** : elles commencent souvent par décrire la
journée ou l'image de la carte, puis donnent le conseil. **Garde la description et les
images de la carte** (le feu, la montgolfière, la terre…). Ne touche qu'au passage qui
porte le conseil, et seulement s'il faut le relier à l'idée du livre.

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

**Leçons des Lots 6 à 9** (ce que la révision a dû corriger) :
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
- **Une retouche d'accord dans un pas « inchangé » compte comme une réécriture** : signale-la.

## Comment travailler chaque pas

1. **Lis l'entrée en entier** (pour une carte : son nom, sa lecture, ses deux
   invitations ; pour le chinois : l'amorce, le miroir et le pas). Le conseil doit
   répondre au sens de la carte ou de la relation.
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

Un fichier `reformulation/livres-lot10.md`, **sans toucher au JSON**. Pour chaque texte, avec son chemin JSON complet :

```
### arcanes.arcanes.7.invitation_personnelle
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
