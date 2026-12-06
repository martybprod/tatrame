# BRIEF — Variété des conseils, Lot 3 (le fil du jour : `data/corpus/fil.json`, champ `geste`)

*2026-12-06 · Pour OpenChamber, après les Lots 1 et 2 du Tarot. Mêmes règles d'écriture
(voir `../TAROT_APP/data/corpus/BRIEF_variete_lot1.md`).
Circuit : OpenChamber rédige → Claude Code révise → **reformulation** avec
`outils/reformulation.py` (export du lot → ChatGPT → `integrer`) → Claude Code intègre.*

## Ce qu'on a mesuré

- **49 pas sur 420 (12 %)** contiennent « un seul » ou « une seule » (« un seul cran »,
  « une seule limite », « un seul renoncement, pas dix »…). Le compteur strict de
  `outils/sources.py` n'en voit que 21 : le reste est la même recette sous une autre forme.
- Les domaines les plus touchés : **Quotidien 11**, **Traversée 8**, Métier 5, Soi 4,
  Échanges 4, Création 4, Sens 4.
- Les domaines sont des silos : Ressources est à 100 % Housel, et Quotidien vient surtout de
  Clear et Walker. Neff, Lyubomirsky, André et Emmons ne servent jamais.

## Le principe

1. **Réécrire les 49 pas** qui portent « un seul / une seule », en changeant de famille de
   geste. Chaque pas réécrit prend un livre **autre que celui de son domaine**, choisi dans la
   palette de la planète du transit (voir la proposition, § 3.1). C'est ce qui casse le silo.
2. **Garder le `miroir`** : seul le `geste` change. Le `source_livre` de l'entrée devient
   celui de la nouvelle idée, et le `source_idee` est ajouté.
3. **Ne rien réécrire d'autre.** Les pas sans tic restent tels quels, même dans un silo :
   on enrichit, on ne remplace pas ce qui marche.

## Vague 1 — Quotidien (11 pas, sources proposées)

| Clé | Famille | Source | Piste |
|---|---|---|---|
| `quotidien` | Présence | André §27.43 | la vie se passe dans la vaisselle, le repas, la marche : en vivre une pleinement |
| `quotidien_transit_venus_carre-opposition` | Savourer | Lyubomirsky §26.22 | goûter le plaisir du soir en s'y arrêtant, plutôt que de l'enchaîner |
| `quotidien_transit_jupiter_sextile-trigone` | Gratitude | Emmons §30.22 | remercier le corps pour ce qu'il permet encore, en le passant en revue |
| `quotidien_transit_jupiter_carre-opposition` | Corps | Walker §23.36 | un repas du soir plus léger, plus tôt, pour la nuit |
| `quotidien_transit_neptune_carre-opposition` | Repos | André §27.63 | finir la journée par quelques instants de présence avant de dormir |
| `quotidien_transit_soleil_sextile-trigone` | Dehors | Lyubomirsky §26.27 | une lumière, une odeur, un son, au premier pas dehors |
| `quotidien_transit_mercure_conjonction` | Si… alors | Clear §1.18 | accrocher le geste voulu à un geste déjà fait chaque jour |
| `quotidien_transit_jupiter_conjonction` | Savourer | Emmons §30.14 | voir une habitude qui te sert comme un cadeau que tu te fais |
| `quotidien_transit_saturne_conjonction` | Rituel | Emmons §30.31 | un rendez-vous de deux minutes avec soi, avant de démarrer la journée |
| `quotidien_transit_uranus_conjonction` | Nouveauté | Lyubomirsky §26.62 | changer le lieu, l'heure ou la manière d'un geste habituel |
| `quotidien_transit_pluton_conjonction` | Douceur | Neff §25.15 | avancer par envie de prendre soin de soi, pas par peur |

## Vague 2 — les 39 autres pas (sources proposées)

Liste tirée de `python3 outils/sources.py fil` (motif élargi, 2026-12-06). Le compte est
39 et non 38 : `quotidien_transit_pluton_conjonction` est sorti du compteur, et trois pas
hors Quotidien y sont entrés. Les 39 idées sont toutes neuves (0 usage) et distinctes.
Aucune ne reprend une idée de la vague 1 ou de Ressources. La « piste » donne une
direction, pas un texte imposé. Ouvre la carte de concepts (§livre.idée) avant d'écrire.

| Clé | Famille | Source | Piste |
|---|---|---|---|
| `soi_transit_saturne_sextile-trigone` | Fierté | Dweck §19.14 | nommer un effort fait cette semaine, saluer le processus |
| `soi_transit_mars_carre-opposition` | Corps | Neff §25.32 | main sur le cœur, quelques souffles, avant de répondre |
| `soi_transit_venus_carre-opposition` | Écriture | Neff §25.28 | s'écrire trois lignes comme le ferait un ami |
| `soi_transit_uranus_carre-opposition` | Observation | André §27.19 | regarder une pensée sur soi comme une pensée, sans la croire tout de suite |
| `echanges` | Écoute | Chapman §18.24 | écouter quelqu'un jusqu'au bout, pour comprendre avant de proposer une solution |
| `echanges_transit_saturne_sextile-trigone` | Parole | Chapman §18.21 | redire une phrase habituelle sur un ton plus doux |
| `echanges_transit_jupiter_carre-opposition` | Parole | Chapman §18.20 | encourager quelqu'un dans ce qu'il désire déjà faire |
| `echanges_transit_uranus_carre-opposition` | Observation | André §27.46 | remarquer l'élan vers le téléphone avant de le suivre |
| `racines_transit_saturne_sextile-trigone` | Lien | Chapman §18.25 | un moment en famille où compte le fait d'être ensemble |
| `racines_transit_jupiter_carre-opposition` | Dehors | Lyubomirsky §26.58 | une sortie dehors en famille, une marche, un parc |
| `creation_tension` | Faire | Tharp §7.8 | produire un brouillon imparfait mais réel |
| `creation_transit_jupiter_conjonction` | Jeu | Tharp §7.19 | combiner deux idées notées pour en voir naître une troisième |
| `creation_transit_jupiter_carre-opposition` | Écriture | Tharp §7.12 | ranger les idées dans une boîte ou un carnet où elles attendent |
| `creation_transit_saturne_conjonction` | Jeu | Tharp §7.24 | se donner une contrainte joueuse pour la séance |
| `autre_transit_lune_conjonction` | Parole | Chapman §18.5 | demander l'attention dans la forme qui te parle (un mot, un geste, du temps) |
| `autre_transit_saturne_conjonction` | Corps | Lyubomirsky §26.35 | un câlin franc, les deux bras, quelques secondes |
| `autre_transit_pluton_carre-opposition` | Parole | Chapman §18.12 | changer un reproche qui revient en demande claire |
| `traversee_transit_pluton_carre-opposition` | Acceptation | Weekes §16.20 | laisser la vague monter et passer, sans la combattre |
| `traversee_transit_saturne_conjonction` | Gratitude | Emmons §30.34 | une posture de gratitude dans l'épreuve, sans forcer le sentiment |
| `traversee_transit_saturne_carre-opposition` | Douceur | Neff §25.30 | les quatre phrases : je souffre, c'est humain… |
| `traversee_transit_uranus_carre-opposition` | Corps | André §27.14 | debout, épaules ouvertes, dix respirations |
| `traversee_transit_soleil_conjonction` | Lien | Weekes §16.44 | rester entouré, passer un moment avec quelqu'un |
| `traversee_transit_soleil_carre-opposition` | Douceur | Neff §25.34 | se tenir les bras, se bercer doucement |
| `traversee_transit_jupiter_carre-opposition` | Écriture | Lyubomirsky §26.44 | écrire ce que l'épreuve remue, sans se relire |
| `sens` | Gratitude | Emmons §30.17 | ce soir, repenser à qui a rendu ta journée possible |
| `sens_transit_jupiter_conjonction` | Apprentissage | Tharp §7.38 | se rappeler que la maîtrise vient après des centaines d'essais ; en faire un de plus |
| `sens_transit_saturne_carre-opposition` | Pause | André §27.47 | entre deux actions, respirer et laisser retomber |
| `sens_transit_uranus_carre-opposition` | Acceptation | André §27.54 | tolérer de ne pas savoir encore |
| `sens_transit_mars_carre-opposition` | Nouveauté | Weekes §16.37 | regarder le problème sous un autre angle, ou par les yeux d'un proche |
| `metier` | Sens | Lyubomirsky §26.41 | voir ce que ton travail apporte à quelqu'un |
| `metier_transit_mars_carre-opposition` | Jeu | Lyubomirsky §26.40 | faire d'une corvée un petit jeu (chrono, compte) |
| `metier_transit_mercure_carre-opposition` | Si… alors | Dweck §19.28 | un plan précis : quand, où, comment |
| `metier_transit_uranus_conjonction` | Nouveauté | Tharp §7.33 | inverser une hypothèse sur ton travail |
| `metier_transit_uranus_carre-opposition` | Douceur | Lyubomirsky §26.14 | repérer la pratique qui t'épuise et l'alléger |
| `communaute` | Savourer | André §27.60 | se réjouir du bonheur de quelqu'un du groupe |
| `communaute_transit_lune_carre-opposition` | Douceur | Neff §25.3 | se rappeler que d'autres vivent la même chose |
| `communaute_transit_uranus_carre-opposition` | Lien | Lyubomirsky §26.60 | approcher un groupe qui partage une cause qui te ressemble |
| `retrait_transit_uranus_carre-opposition` | Pause | André §27.35 | une parenthèse de calme dans la journée |
| `retrait_transit_jupiter_carre-opposition` | Douceur | Emmons §30.20 | main sur le cœur en pensant à quelqu'un qu'on aime |

## Ressources — casser le silo sans réécrire

Six pas de Ressources parlent déjà de gratitude, de don ou d'« assez ». On change seulement
leur source, sans toucher au texte :
- `ressources_tension` (« j'aurai assez quand ») → Emmons §30.28 ;
- `ressources_transit_saturne_sextile-trigone` (se remercier) → Emmons §30.1 ;
- `ressources_transit_venus_sextile-trigone` (geste généreux) → Lyubomirsky §26.29 ;
- `ressources_transit_venus_conjonction` (vers une personne) → Lyubomirsky §26.33 ;
- `ressources_transit_lune_conjonction` (nommer l'émotion) → André §27.24 ;
- `ressources_transit_mars_carre-opposition` (attendre demain) → André §27.48.

## Outil à ajuster (Claude Code, avant la vague 2)

Élargir le motif `FOCALISATION` de `outils/sources.py` à « un seul cran / une seule limite /
pas dix / pas trois ». Il faudra exclure les emplois neutres comme « une seule fois », puis
relancer `--cliquet`.

## Livrable attendu

`reformulation/fil-variete-vague1.md` et `reformulation/fil-variete-vague2.md` : clé,
famille, source, ancien pas, nouveau pas. Si une idée colle mal au transit, propose une
autre idée jamais utilisée du même livre et signale-le.
Ne modifie pas `fil.json`.
