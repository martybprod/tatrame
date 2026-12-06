# BRIEF — Variété des conseils, Lot 4 (transits, mineures, chinois, arcanes)

*2026-12-06 · Pour OpenChamber, après le Lot 3 du fil. Circuit : OpenChamber rédige →
Claude Code révise → ChatGPT (touche finale) → Claude Code intègre.*

## Ce qu'on a mesuré

`python3 outils/sources.py` trouve encore la recette « choisis UNE seule chose » dans
42 textes :
- `transits.json`, champ `geste` : 22 sur 256 ;
- `mineurs.json`, champ `invitation` : 12 sur 112 ;
- `chinois_detail.json`, champ `geste` : 6 sur 30 ;
- `arcanes.json`, champ `invitation_personnelle` : 2 sur 45.

Ces quatre tables n'ont encore aucune source. Chaque texte réécrit en reçoit une.

## La règle n° 1 : le sens avant la longueur

Au Lot 3, la limite de longueur a produit des phrases obscures (« La soupape s'ouvre »,
« Ce moteur-là dure, l'autre use »). **Ici, le sens passe avant la longueur.** Chaque
texte dit en clair :
1. quoi faire ;
2. pourquoi ça aide.

Une lectrice ordinaire doit comprendre dès la première lecture. La longueur de l'ancien
texte sert de repère, avec une marge de ±30 %. Ce n'est pas un plafond strict.

## Les autres règles

- **Réécris seulement le passage qui porte la recette** (le conseil). Garde l'état des
  lieux du début, surtout dans les mineures, dont les invitations commencent par décrire
  la journée.
- **Garde les images de la carte**, comme le feu, la montgolfière ou la terre.
- **Les mots à éviter** : « une seule », « un seul », « à la fois », « suffit », « pas
  dix », « le reste peut attendre ». N'ouvre aucune phrase par « Choisis ».
- **Formule en positif.** Reste neutre en genre : écris « coincé » ou « sûr » sans
  accord, ou contourne l'adjectif (plusieurs mineures accordent au masculin
  aujourd'hui). Emploie des mots courants au Québec comme en France : pas de « poser un
  geste », de « souper » ni de « créneau ».
- **Les sources** : ouvre la carte de concepts (`../_distillation/cartes_de_concepts.md`,
  §livre.idée) avant d'écrire. Reprends l'idée, jamais la phrase. Les 42 idées ci-dessous
  ne servent encore nulle part et sont toutes distinctes. Si une idée colle mal, propose
  une autre idée jamais utilisée (`python3 outils/sources.py --idees`) et signale-le.

## Transits (22) — `transits.json`

| Chemin | Source | Piste |
|---|---|---|
| `transits_generiques.saturne_conjonction` | Lyubomirsky §26.13 | se demander si un engagement est tenu par envie ou par honte |
| `transits_generiques.saturne_sextile-trigone` | Lyubomirsky §26.20 | écrire l'avenir où ce projet a abouti, puis faire son premier quart d'heure |
| `transits_precis.soleil_carre-opposition_soleil.coeur` | André §27.9 | deux ou trois minutes de souffle conscient quand l'urgence pousse |
| `transits_precis.lune_conjonction_venus` | André §27.38 | goûter un petit plaisir sans s'y agripper |
| `transits_precis.venus_carre-opposition_venus` | Emmons §30.15 | remarquer à nouveau un plaisir devenu invisible par habitude |
| `transits_precis.venus_carre-opposition_mars` | Lyubomirsky §26.31 | donner à l'autre sans aller jusqu'à l'épuisement |
| `transits_precis.soleil_conjonction_mars` | Tharp §7.7 | les peurs du départ sont normales et partagées : prendre la parole quand même |
| `transits_precis.mars_carre-opposition_mars` | Neff §25.45 | les deux envies arrivent seules ; on choisit ce qu'on en fait |
| `transits_precis.mercure_carre-opposition_mercure` | Tharp §7.26 | trouver l'intention simple de ce qu'on veut dire, et la redire |
| `transits_precis.venus_carre-opposition_mercure` | Chapman §18.38 | dans un lien sûr, dire sa pensée simplement |
| `transits_precis.lune_carre-opposition_saturne` | Emmons §30.55 | tu vaux plus que ce que tu produis : alléger et recevoir |
| `transits_precis.lune_carre-opposition_jupiter` | Dweck §19.20 | appuyer sa confiance sur l'effort, pas sur l'humeur |
| `transits_precis.mercure_carre-opposition_jupiter` | Lyubomirsky §26.63 | confier son idée à quelqu'un qui suivra où tu en es |
| `transits_precis.mars_conjonction_jupiter` | Tharp §7.23 | un plan léger comme un échafaudage, pour canaliser l'élan |
| `transits_precis.venus_conjonction_mc` | Lyubomirsky §26.8 | regarder à nouveau ce que tu as accompli, au lieu de t'y habituer |
| `transits_precis.soleil_carre-opposition_mc.coeur` | Neff §25.27 | sortir de la course à être vu ; avancer à ton rythme |
| `transits_precis.lune_carre-opposition_uranus` | André §27.52 | dans l'envie de tout envoyer promener, s'arrêter et respirer |
| `transits_precis.mercure_carre-opposition_uranus` | Dweck §19.40 | une voix différente protège un groupe de la pensée unique |
| `transits_precis.soleil_conjonction_uranus` | Tharp §7.10 | montrer ta façon à toi de regarder ou de faire |
| `transits_precis.mars_conjonction_neptune` | Tharp §7.16 | écrire ton intention et la garder sous les yeux avant d'agir |
| `transits_precis.mercure_carre-opposition_pluton` | André §27.28 | reconnaître d'abord ce qui est difficile, puis dire une phrase honnête |
| `transits_precis.mars_carre-opposition_pluton` | Neff §25.44 | laisser redescendre la colère avant d'insister |

## Mineures (12) — `mineurs.json`

| Clé | Source | Piste |
|---|---|---|
| `batons_2` | Tharp §7.25 | attendre le moment parfait est un piège : se lancer par un petit essai |
| `batons_7` | Weekes §16.47 | rester en place malgré l'inconfort, la force est de l'autre côté |
| `batons_8` | André §27.33 | quand tout s'accélère, élargir l'attention au lieu de tout contrôler |
| `batons_cavalier` | André §27.17 | remarquer qu'on s'emballe, c'est déjà revenir |
| `epees_2` | Neff §25.50 | aucun choix n'est parfait ; trancher avec indulgence pour soi |
| `epees_8` | Lyubomirsky §26.50 | ressasser n'est pas chercher : bouger, faire autre chose qui accroche |
| `deniers_2` | André §27.2 | revenir à ce qui se passe maintenant, ici |
| `deniers_8` | Lyubomirsky §26.64 | la répétition finit par alléger l'effort |
| `feu_chevalier` | Tharp §7.40 | créer une bulle sans distraction pour mettre ton feu au même endroit |
| `feu_2` | Tharp §7.32 | lister beaucoup de pistes : les meilleures viennent après les premières |
| `feu_5` | Lyubomirsky §26.32 | dans une tâche à plusieurs, demander avant d'aider |
| `terre_2` | André §27.20 | écouter vraiment ce qui se passe, sans commenter |

## Chinois (6) — `chinois_detail.json` (`relations.…`)

| Clé | Source | Piste |
|---|---|---|
| `choc_terre` | André §27.6 | le souffle bouge et reste au même endroit : un ancrage quand le sol bouge |
| `choc_bois` | Emmons §30.16 | regarder ce qui est déjà là avant de vouloir tout faire |
| `trine_metal` | Tharp §7.9 | retirer une distraction pour faire de la place |
| `nuisance_bois` | Chapman §18.30 | dire oui par envie plutôt que par culpabilité |
| `identique_metal` | Dweck §19.23 | faire à ta manière pour apprendre, sans te noter |
| `identique_bois` | Tharp §7.18 | les grandes idées naissent de petites idées notées |

## Arcanes (2) — `arcanes.json` (`invitation_personnelle`)

| Clé | Source | Piste |
|---|---|---|
| `arcanes.7` | Dweck §19.29 | la volonté a besoin d'appuis : un moment, un lieu, un rappel |
| `arcanes.11` | André §27.50 | accepter ce qui est là, puis agir sans forcer |

## Livrable attendu

`reformulation/variete-lot4.md` : pour chaque texte, le chemin, la source, l'ancien texte
et le nouveau. **Ne modifie aucun JSON.**
