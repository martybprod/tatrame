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

## Vague 2 — les 38 autres pas

Ces clés figurent dans la liste qu'affiche `python outils/sources.py fil` une fois le motif
élargi (voir plus bas). Elles se traitent domaine par domaine :
- **Traversée (8)** : Neff, Weekes, Emmons §30.34-35 ;
- **Métier (5)** : Tharp, Dweck, Lyubomirsky (forces) ;
- **Soi (4)** : Neff, Lyubomirsky ;
- **Échanges (4)** : Lyubomirsky §26.34, Chapman ;
- **Création (4)** : Tharp, Cameron ;
- **Sens (4)** : André, Emmons ;
- **les autres domaines (9)** : selon la palette de la planète.

Claude Code prépare la table source par source avant de lancer cette vague.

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

`reformulation/fil-variete-vague1.md` : clé, famille, source, ancien pas, nouveau pas.
Ne modifie pas `fil.json`.
