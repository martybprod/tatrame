# Variété des conseils — analyse et plan de chantier

*2026-12-06 · Analyse seulement : rien n'est réécrit, rien n'est commité. À valider par Martin.*

## 1. Le constat en une phrase

Le conseil « choisis UNE seule chose et concentre-toi dessus » est bon, mais il est devenu le
réflexe par défaut des rédacteurs : **1 conseil sur 7 au sens large, 1 sur 4 dans les issues du
Tarot**. Comme l'écran du Jour en montre plusieurs à la fois, on le croise presque un jour sur deux.

## 2. Les chiffres

**Périmètre mesuré** : 1 076 conseils proprement dits (`geste`, `invitation`,
`invitation_personnelle`, `micro_geste`, `issue`, `ce_que_tu_peux_en_faire`) + 549 textes
voisins (`amorce`, `pensee_soir`, `lecon`). Sources : `data/corpus/*.json` (sauf `rel_*` et
`nombres_detail.json`, chantiers en cours ailleurs) et les 79 cartes de `tarot/data/corpus/cartes/`.
Les trois phases `approche / coeur / retrait` des transits sont comptées dans `transits.geste`.

### 2.1 La formule stricte

Motifs : « une seule chose / tâche / action / priorité… », « un seul pas / projet… »,
« choisis une chose / une tâche / une petite chose », « une chose à la fois », « concentre-toi ».

| Source | Touchés | Part |
|---|---:|---:|
| Tarot — `issue` (sortie de l'ombre) | 21 / 79 | **26,6 %** |
| `titres_voix.geste` | 3 / 13 | 23,1 % |
| `chinois_detail.geste` | 5 / 30 | 16,7 % |
| `ciel.geste` | 2 / 20 | 10,0 % |
| Tarot — `micro_geste` | 5 / 79 | 6,3 % |
| `transits.geste` (3 phases) | 14 / 256 | 5,5 % |
| `mineurs.invitation` | 5 / 112 | 4,5 % |
| `fil.geste` | 18 / 420 | 4,3 % |
| `arcanes.invitation` | 0 / 23 | 0 % |
| **Tout le corpus** | **92 / 1 625** | **5,7 %** |

Formes les plus fréquentes : « choisis une seule » (29), « une seule chose » (19),
« choisis une chose » (15), « choisis un seul » (5), « à la fois » (5).

### 2.2 Le gabarit élargi — ce que Martin ressent

La formule stricte n'explique pas tout. Le vrai tic est un **gabarit** : *verbe d'élection +
un objet unique + « le reste peut attendre » / « ça suffit »*.

- **148** conseils sur 1 076 (**13,8 %**) suivent « choisis / prends / note / repère / nomme… + une/un ».
- **109** contiennent « choisis » ; c'est le **2ᵉ premier mot** des conseils (84 fois), juste après « Aujourd'hui » (92).
- **46** finissent sur « … suffit » (« Une phrase suffit », « Quelques minutes suffisent »).

**Pourquoi ça se voit autant** : l'écran du Jour affiche ensemble le pas du fil, le pas du
transit dominant et les invitations du tirage (arcane du jour, mineure, arcane personnel). Avec
4 conseils à ~14 %, la probabilité d'en croiser au moins un dans la journée est d'environ
**45 %**. Une bonne idée lue un jour sur deux devient un refrain.

### 2.3 Exemples (tels quels)

- *Fil* : « Choisis une seule question à clarifier aujourd'hui, et laisse le reste attendre demain. »
- *Fil* : « Choisis aujourd'hui une seule chose à faire en plus, pas trois. »
- *Transit* : « Aujourd'hui, choisis un seul plaisir plutôt que d'essayer de tout faire en même temps. »
- *Mineure* : « Tu as le réflexe de vouloir tout gérer parfaitement en même temps. Choisis une seule chose à ajuster maintenant, le reste peut attendre. »
- *Chinois* : « Si tu veux tout faire, choisis une seule chose. Note-la sur papier, et donne-lui toute ta place aujourd'hui. »
- *Tarot, issue* : « Choisis une seule chose que tu portes par habitude et demande de l'aide pour cette tâche au cours de la semaine. »

À noter : la plupart de ces textes sont bons **pris un à un**. Le défaut naît de leur
assemblage — exactement ce que la CHARTE du Tarot a déjà diagnostiqué pour les mineures
(« la recette "une seule chose" revenait 20 fois », plafond fixé à ≤ 8 % par famille,
`tarot/data/corpus/CHARTE.md` l. 280 et 318). **Ce plafond n'a jamais été appliqué aux
`issue` du Tarot ni aux corpus du Jour**, et rien ne le vérifie automatiquement.

## 3. Inventaire des familles de conseils actuelles

Classement automatique par mots-clés (première famille reconnue, approximatif à ± 5 points ;
« autre » regroupe surtout des « fais un premier petit pas » et des invitations à agir sans verbe typé).

| Famille | Conseils | Part |
|---|---:|---:|
| Parole / demande (dis, demande, écris à, propose) | 185 | 17,2 % |
| **Focalisation (une seule chose)** | 152 | **14,1 %** |
| Lien / générosité (remercie, offre, aide un proche) | 122 | 11,3 % |
| Observation / attention (remarque, repère, nomme) | 96 | 8,9 % |
| Écriture / note | 85 | 7,9 % |
| Acceptation / douceur (accorde-toi, laisse) | 76 | 7,1 % |
| Corps / mouvement | 48 | 4,5 % |
| Pause / attente | 32 | 3,0 % |
| Célébration / savourer | 29 | 2,7 % |
| Rangement / concret | 15 | 1,4 % |
| Limite / refus | 11 | 1,0 % |
| Autre (non typé) | 225 | 20,9 % |

**Ce qui manque presque entièrement** (mots-clés trouvés dans les 1 076 conseils) :
savourer **2**, auto-compassion **1**, gratitude **16**, jeu / humour **17**, création **14**,
sommeil / repos **21**. Le corps (4,5 %) et la nature sont sous-représentés pour une app
qui parle d'éléments et de saisons.

Par source, la focalisation est la famille n° 1 du Tarot (`issue`/`micro_geste` : 38 cas)
et la n° 3 du fil (51 cas).

## 4. Les sources

### Déjà dans le projet

- **Cameron, *Libérez votre créativité*** (`liberez_creativite_extrait.txt`) : les *pages du
  matin* (écrire sans but, sans relire) et le *rendez-vous avec l'artiste* (une sortie seule,
  pour le plaisir, pour nourrir l'émerveillement). Deux familles entières absentes du corpus.
- **Greer, *Tarot for Your Self*** : décrire avant d'interpréter, entrer dans l'image, le
  journal et la relecture différée, la question qui ouvre.
- **Pollack** : l'élément absent devient le conseil — un levier de variété calculable.
- **Wen** : détection des répétitions, éthique « d'abord ne pas nuire ».
- **CHARTE du Tarot** : la banque de 7 *formes* (Météo, Miroir, Offre, Question, Permission,
  Image, Geste déguisé). Elle varie la **forme** ; il manque la même banque pour le **fond**
  (le type de geste). Les deux se combinent.
- **CHARTE du Jour** : le pas est « une action concrète, faisable aujourd'hui, petite », et
  les phases donnent déjà des fonds distincts (approche = observer, cœur = agir, retrait =
  garder une trace) — à faire respecter, pas à réinventer.

### Recherche en psychologie positive et changement de comportement

Pratiques dont l'effet est documenté, à transformer en gestes du quotidien :
savourer (Bryant & Veroff), gratitude et « trois bonnes choses » (Emmons ; Seligman),
auto-compassion (Neff), gestes de bonté (Lyubomirsky), lien social et réponse
« active-constructive » aux bonnes nouvelles (Gable), intentions d'implémentation
« si… alors » (Gollwitzer), activation comportementale (planifier une activité plaisante),
nature et mouvement (marche dehors), curiosité et nouveauté, forces de caractère utilisées
d'une façon nouvelle (Peterson & Seligman), écriture expressive (Pennebaker), mise en mots de
l'émotion (Lieberman), émerveillement (Keltner), repos et rythme.

*Ces références nourrissent le **fond** ; on n'en cite jamais le nom à l'écran et on n'en
copie aucune phrase.*

## 5. La banque de familles proposée (14 familles)

Chaque geste-étalon respecte la charte : tutoiement, langage clair, petit, faisable
aujourd'hui, formulé par ce qu'on FAIT. Ce sont des étalons de ton, pas des textes finaux.

| # | Famille | Gestes-étalons |
|---|---|---|
| 1 | **Savourer** | « Bois ton premier café assis, et goûte les trois premières gorgées. » · « Quand un bon moment arrive, reste dedans dix secondes de plus avant de passer à la suite. » |
| 2 | **Gratitude** | « Ce soir, écris trois choses qui ont bien été, même minuscules, et ce que tu y as mis. » · « Dis merci à quelqu'un pour un geste précis, en nommant le geste. » |
| 3 | **Douceur envers soi** | « Parle-toi comme tu parlerais à une amie qui vit la même chose. » · « Pose une main sur ta poitrine et dis-toi : c'est une journée chargée, je fais de mon mieux. » |
| 4 | **Corps** | « Lève-toi et étire-toi pendant une chanson. » · « Fais le prochain appel en marchant. » · « Bois un grand verre d'eau avant le dîner. » |
| 5 | **Dehors** | « Va regarder le ciel cinq minutes, sans téléphone. » · « Prends le chemin le plus long pour rentrer et remarque un arbre. » |
| 6 | **Lien** | « Écris à quelqu'un à qui tu penses, juste pour le lui dire. » · « Quand un proche t'annonce une bonne nouvelle, pose-lui deux questions pour qu'il la raconte. » |
| 7 | **Bonté** | « Fais une petite chose pour quelqu'un sans qu'il sache que c'est toi. » · « Laisse ta place, ton tour ou ton sourire à un inconnu. » |
| 8 | **Curiosité / nouveauté** | « Pose une question à quelqu'un sur un sujet que tu connais mal. » · « Change une petite habitude : un autre trajet, un autre plat, une autre place. » |
| 9 | **Création / jeu** | « Gribouille cinq minutes pendant un appel. » · « Chante la chanson qui te trotte dans la tête. » · « Offre-toi une heure de rendez-vous avec toi-même : une sortie juste pour le plaisir. » |
| 10 | **Mettre en mots** | « Écris trois pages au réveil, sans relire. » · « Nomme ce que tu ressens en un mot précis : fâché, déçu, inquiet, soulagé. » |
| 11 | **Prévoir le « si… alors »** | « Décide d'avance : si le message t'agace, alors tu attends dix minutes avant de répondre. » · « Si tu sens la fatigue à 15 h, alors tu sors marcher cinq minutes. » |
| 12 | **Tes forces** | « Repère ce que tu fais bien sans effort, et utilise-le d'une nouvelle façon aujourd'hui. » · « Demande à quelqu'un ce qu'il apprécie chez toi. » |
| 13 | **Repos / rythme** | « Couche-toi vingt minutes plus tôt ce soir. » · « Garde un vrai battement de quinze minutes entre deux obligations. » |
| 14 | **Focalisation** *(gardée, plafonnée)* | « Choisis la chose qui compte et donne-lui ta première heure. » — utile quand la carte ou le transit parle vraiment de dispersion. |

Les familles existantes bien portantes (parole/demande, observation, écriture, acceptation,
limite claire, rangement concret) restent ; elles sont simplement rééquilibrées.

### Le lien avec l'astrologie et le tarot (pour que le choix ne soit pas un dé)

La famille **suit ce que le texte décrit**, comme la forme suit la carte :

- **Élément** : Feu → corps, création/jeu, curiosité · Terre → corps, dehors, repos, rangement ·
  Air → mettre en mots, curiosité, lien (parole) · Eau → savourer, douceur envers soi, lien, gratitude.
- **Planète du transit** : Lune → repos, douceur · Vénus → savourer, lien · Mars → corps,
  « si… alors » · Mercure → mettre en mots, curiosité · Jupiter → gratitude, bonté, forces ·
  Saturne → focalisation, rythme, limite claire · Neptune → création, dehors · Uranus → nouveauté ·
  Pluton → mettre en mots, douceur.
- **Phase** : approche → observer / nommer · cœur → agir (corps, lien, si… alors) · retrait →
  gratitude, garder une trace.
- **Pollack** : quand un élément manque dans un tirage, le conseil vient de la famille de cet élément.

## 6. La règle de diversité proposée

1. **Plafond de la focalisation** : la famille « une seule chose » (formule stricte et gabarit
   élargi) **≤ 5 % par table** (fil, transits, mineurs, cartes du Tarot…), déjà au total ≤ 8 %
   dans la CHARTE Tarot — on aligne tout sur 5 %.
2. **Aucune famille au-dessus de 20 %** d'une même table, et **au moins 10 familles présentes**
   dans toute table de plus de 50 conseils.
3. **Premiers mots** : « Choisis » ≤ 4 % des débuts de conseil ; « Aujourd'hui, » ≤ 6 %.
4. **Le même écran ne montre pas deux fois la même famille** (règle d'assemblage, à vérifier
   côté moteur — chantier séparé, voir §8).

## 7. Le test-cliquet

Extension de l'outil existant, pas un nouvel outil :

- `outils/redites.py` gagne une mesure **`focalisation`** (les motifs de §2.1 et §2.2, une
  liste de regex comme `FORMULES`) et une mesure **`familles`** (le classement de §3, affiné).
  Elle couvre aussi les champs Tarot (`issue`, `micro_geste`) via `tarot/data/corpus/cartes/`.
- `tests/golden/plafonds_redites.json` reçoit, par table, le compte actuel de focalisation.
- `tests/test_redites.py` vérifie que ce compte **ne monte jamais** ; `--cliquet` l'abaisse
  après chaque lot. Quand une table atteint 5 %, le plafond devient la cible fixe.
- Le Tarot étant développé dans `../TAROT_APP` (copié par `outils/sync_tarot.sh`), le même
  test doit être branché là-bas pour bloquer à la source.

*(Le fichier `plafonds_redites.json` est en cours de modification dans la passe Portrait : on
ajoute des clés, on ne touche pas aux existantes.)*

## 8. Plan de chantier

| Lot | Contenu | Volume | Qui |
|---|---|---:|---|
| **0** | Outil + cliquet (§7), banque de familles et mapping élément/planète ajoutés aux deux CHARTES | — | Claude Code |
| **1** | Tarot `issue` + `micro_geste` (la pire zone : 26 issues en focalisation) | ~30 textes | OpenChamber rédige, Claude Code révise, touche finale ChatGPT |
| **2** | `fil.geste` — les 51 cas de focalisation élargie | ~51 | idem |
| **3** | `transits.geste` (3 phases, en respectant approche/cœur/retrait) | ~35 | idem |
| **4** | `mineurs.invitation`, `chinois_detail`, `ciel`, `titres_voix`, `nombres` | ~30 | idem |
| **5** | Rééquilibrage : faire entrer savourer, gratitude, douceur, corps, création, si… alors là où le thème s'y prête (pas seulement remplacer la focalisation) | ~80 | idem |
| **6** | (optionnel) Moteur : éviter deux conseils de la même famille sur le même écran du Jour | — | Claude Code |

**Méthode par lot** : la liste des textes visés + la famille cible de chacun (déduite de
l'élément/planète/phase) → brief OpenChamber → révision Claude Code (langage clair, formulation
positive, longueur 30-85 mots, cliquet vert) → lot envoyé à ChatGPT pour la touche finale →
intégration. Les gestes remplacés vont dans `data/gestes_retires.json` via
`outils/registre_gestes.py`, pour ne pas casser les notes du journal.

**Ce qu'on ne touche pas** : `nombres_detail.json` et les fichiers `rel_*` (autres chantiers).

## 9. Décisions à prendre (Martin)

1. Le plafond : **5 %** par table pour « une seule chose », ou autre chiffre ?
2. La banque de 14 familles : on la garde telle quelle, on en retire, on en ajoute ?
3. On commence par le **Lot 1 (Tarot, la pire zone)** ou par le **Lot 2 (le fil, le plus lu)** ?
4. Le Lot 6 (règle d'assemblage dans le moteur) : maintenant, plus tard, ou jamais ?
