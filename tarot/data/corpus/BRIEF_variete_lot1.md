# BRIEF — Variété des conseils, Lot 1 (Tarot : `ombre.issue` et `micro_geste`)

*2026-12-06 · v2, avec les sources. Pour OpenChamber (rédaction).
Le circuit : OpenChamber rédige → Claude Code révise → **reformulation ChatGPT** (la touche
finale habituelle, par lot) → Claude Code intègre les JSON.
Références : `../ASTRO_PLUS_APP/ANALYSE_VARIETE_CONSEILS.md`,
`../ASTRO_PLUS_APP/PROPOSITION_REPARTITION_SOURCES.md`,
idées des livres : `../_distillation/cartes_de_concepts.md` (§livre.idée).*

## Le problème

27 conseils sur 158 (`issue` + `micro_geste`) reprennent la même recette : « Choisis une
seule chose / une tâche / un seul pas… ». Chacun est bon, mais ensemble ils forment un
refrain. **But : passer de 27 à 4**, et nourrir chaque conseil d'une idée précise d'un livre.

## Les règles

1. **Lis l'idée-source dans `cartes_de_concepts.md`** (le numéro §), puis la fiche entière
   de la carte. Le geste naît de leur rencontre : l'idée donne le fond, la carte (image,
   tension `pousse` / `retient`, ombre) donne la scène.
2. **Reprends l'idée, jamais la phrase.** On ne copie aucune formulation, pas même la ligne
   de la carte de concepts. Le nom du livre n'apparaît jamais dans le texte.
3. **Change le TYPE de geste.** « Repère une chose » ou « Nomme une chose » reprend la même
   recette : c'est raté.
4. **N'ouvre pas** la phrase par « Choisis ». Évite aussi « une seule », « un seul »,
   « à la fois », « le reste peut attendre », « … suffit ».
5. **Le micro-geste résume l'issue en une phrase** (≤ 25 mots), avec le même geste.
6. **Garde la longueur actuelle de l'issue** (± 15 %), le tutoiement et un langage clair.
   Formule tout en positif : dis ce qu'on FAIT, jamais « ne… pas », « évite », « au lieu de ».
7. **Ne touche à aucun autre champ** de la fiche.

## Les 27 textes — famille et idée-source

Les champs `source_livre` et `source_idee` de la fiche (internes, jamais affichés)
reçoivent la colonne « Source ».

**On garde la focalisation (4 textes)**, puisque c'est le sujet de la carte. Il faut alléger
la tournure, sans « Choisis une seule » :

| Carte | Champ | Source | Piste |
|---|---|---|---|
| `feu_chevalier` Intensité | issue | André §27.44, §27.45 | faire une chose en ne faisant qu'elle ; réserver son créneau à l'important |
| `feu_chevalier` Intensité | micro_geste | André §27.44 | idem, en une phrase |
| `air_page` Dispersion | issue | Tharp §7.15 | une boîte ou un carnet où déposer toutes les idées, pour libérer la tête |
| `feu_05` Totalité | issue | Lyubomirsky §26.39 | l'absorption : le défi à la hauteur de ses moyens |

**On change de famille (23 textes)** :

| Carte | Champ | Famille | Source | Piste |
|---|---|---|---|---|
| `feu_05` Totalité | micro_geste | Corps | Sapolsky §24.6 | donner au corps la dépense qu'il attend : y aller à plein geste |
| `air_04` Procrastination | issue | Si… alors | Clear §1.18, §1.31 | accrocher le début à un geste existant ; deux minutes pour commencer |
| `eau_03` Célébration | issue | Savourer | Lyubomirsky §26.25 ; Emmons §30.14 | rejouer le moment en détail ; le voir comme un cadeau |
| `eau_06` Illusion | issue | Mettre en mots | Chödrön §9.24 | écrire ce qu'on tient pour sûr, et à côté ce qu'on imagine |
| `eau_08` Lâcher-prise | issue | Corps | Neff §25.41 ; Weekes §16.19 | la main qui s'ouvre, les épaules qui tombent |
| `eau_chevalier` Confiance | issue | Tes forces | Dweck §19.25 ; Brown §12.4 | « qu'est-ce que je vais apprendre ? » plutôt que « vais-je réussir ? » |
| `feu_02` Possibilités | issue | Curiosité | Gilbert §2.35 ; Rubin §6.15 | suivre plusieurs petites pistes d'intérêt, jouer avec les combinaisons |
| `feu_03` Expérience | issue | Curiosité | Rubin §6.12 | baisser l'enjeu : c'est une expérience, pas l'œuvre d'une vie |
| `feu_03` Expérience | micro_geste | Curiosité | Rubin §6.12 | idem, en une phrase |
| `feu_08` Voyage | issue | Dehors / nouveauté | Lyubomirsky §26.62, §26.27 | changer le lieu, l'heure, le chemin ; les sens en éveil |
| `feu_10` Refoulement | issue | Création / jeu | Brown §20.40 | le dire en chantant, en dansant, en riant |
| `major_01` Existence | issue | Lien | Johnson §15.3, §15.22 | demander directement le soutien ; dépendre des autres est humain |
| `major_10` Changement | issue | Gratitude | Emmons §30.35 ; Chödrön §9.19 | raconter l'histoire de la perte vers ce qui en est sorti |
| `major_10` Changement | micro_geste | Gratitude | Emmons §30.35 | idem, en une phrase |
| `major_11` Justesse | issue | Douceur envers soi | Neff §25.33, §25.10 | se parler comme un ami proche le ferait ; la dureté ne répare pas |
| `major_13` Transformation | issue | Bonté | Emmons §30.53 ; Chapman §18.28 | transmettre ce qu'on n'a plus besoin de garder, comme un cadeau |
| `master` Éveil | issue | Tes forces | Neff §25.57 ; Lyubomirsky §26.11 | reconnaître ce qu'on sait déjà, sans se croire supérieur |
| `terre_07` Patience | issue | Dehors | Weekes §16.16 ; André §27.40 | « laisser passer le temps » ; attendre devient un moment vivant |
| `terre_08` Simplicité | issue | Repos / rythme | McKeown §14.11 | réserver un temps vide, sans rien y programmer |
| `terre_08` Simplicité | micro_geste | Repos / rythme | McKeown §14.11 | idem, en une phrase |
| `terre_chevalier` Ralentir | issue | Corps | André §27.44 ; Lyubomirsky §26.23 | marcher en ne faisant que marcher ; ralentir sur un repas ou un trajet |
| `terre_page` Aventure | issue | Curiosité | André §27.41 | regarder le lieu comme s'il était neuf, avec des yeux d'enfant |
| `terre_reine` Épanouissement | issue | Lien | Lyubomirsky §26.21 | faire visiter à quelqu'un ce qu'on a fait avec soin |

Chaque idée sert au plus 3 fois dans toute l'app : le test `tests/test_sources.py` le vérifie.
Si l'image de la carte appelle mieux une autre idée, prends-la et explique ton choix en une ligne.

## Livrable attendu

Un fichier `reformulations/variete_lot1.md` avec, pour chaque entrée : `id`, champ, famille,
source retenue, ancien texte, nouveau texte. **Ne modifie pas les JSON.**

## Après OpenChamber

1. **Claude Code révise** : charte, langage clair, formulation positive, longueur, idée bien
   rendue sans copie.
2. **Reformulation** : Claude Code prépare le lot pour ChatGPT (consignes + éléments) ; Martin
   rapporte la réponse dans `reformulations/` ; Claude Code contrôle et intègre.
3. **Intégration** : JSON de `TAROT_APP` (avec `source_livre` / `source_idee`), puis
   `outils/sync_tarot.sh` vers Align ; anciens gestes dans `data/gestes_retires.json`
   (`outils/registre_gestes.py`) ; `python outils/sources.py --cliquet` ; tests verts.
