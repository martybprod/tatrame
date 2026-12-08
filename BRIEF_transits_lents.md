# BRIEF — Les transits lents : « Que traverses-tu en ce moment ? »

*2026-12-07 · Pour OpenChamber. Circuit habituel : OpenChamber rédige → Claude Code
vérifie et corrige → ChatGPT (touche finale) → Claude Code intègre, avec les tests.*

## Pourquoi ce lot

Le guide de lecture (`static/guide.js`) fait lire à la personne tous les textes
durables qui parlent d'elle. Il lui manque une seule partie vivante : les **grands
passages** de sa vie. Un transit lent, c'est un astre lent du ciel actuel (Jupiter,
Saturne, Pluton) qui forme un angle avec un point clé de son thème de naissance, et qui
y **reste des semaines ou des mois**. Exemple : Saturne carré à ton Soleil, de janvier à
avril.

Aujourd'hui, le corpus n'a pour eux que de courts messages du jour
(`transits.json › transits_generiques`, ex. `saturne_carre-opposition`). Ce lot écrit
**un texte long par passage**, à lire en bouchées de 2 minutes dans le guide.

## Ce lot : 36 textes

**3 astres lents × 3 types d'angle × 4 points du thème = 36 entrées.**

- Astres lents : `jupiter`, `saturne`, `pluton`
- Types d'angle (mêmes classes que le reste du corpus) : `conjonction`,
  `carre-opposition`, `sextile-trigone`
- Points du thème : `soleil`, `lune`, `asc` (Ascendant), `mc` (Milieu du Ciel)

Clé de chaque entrée : `{astre}_{classe}_{point}`, exactement comme dans
`transits_precis`. Exemple : `saturne_carre-opposition_soleil`.

Uranus et Neptune viendront plus tard (ils touchent toute une génération à la fois).

## Le gabarit de chaque texte (≈ 600 à 800 mots en tout)

| Champ | Contenu | Longueur |
|---|---|---|
| `en_bref` | Une phrase qui nomme le passage en positif. | 1 phrase |
| `resume` | De quoi il s'agit, en clair : ce que cet astre lent apporte à ce point de toi. | 60-90 mots |
| `ce_qui_se_passe` | Comment ce passage se vit de l'intérieur. | 120-160 mots |
| `au_quotidien` | Des scènes concrètes de la vie ordinaire pendant ces mois. | 100-140 mots |
| `ce_qui_aide` | Ce qui rend le passage fécond : attitudes et gestes concrets. | 100-140 mots |
| `le_revers` | Ce qui arrive quand on résiste ou qu'on force, dit avec douceur. | 60-100 mots |
| `quand_ca_se_termine` | Ce qu'on garde une fois le passage fini. | 50-80 mots |

Chaque champ doit pouvoir se lire seul : le guide coupe le texte aux champs pour faire
des bouchées de 2 minutes.

## Ce qui distingue les trois astres et les trois angles

- **Jupiter** : ouverture, croissance, chance qu'on saisit, confiance. Dure quelques
  semaines (parfois 3 passages en quelques mois). Le revers : trop, trop vite, trop
  promis.
- **Saturne** : structure, maturité, ce qu'on construit pour durer, la responsabilité
  qu'on choisit. Dure quelques mois. Jamais une punition : un chantier.
- **Pluton** : transformation en profondeur, ce qui se défait pour laisser place. Dure
  longtemps (jusqu'à 2 ou 3 ans). Le ton le plus doux et le plus patient des trois.
- **conjonction** : le passage s'installe au cœur du point, tout est concerné.
- **carre-opposition** : une tension qui pousse à ajuster, un défi qui fait grandir.
- **sextile-trigone** : une porte ouverte, un appui disponible si on le prend.
- **Les points** : `soleil` = qui tu es, ton élan vital ; `lune` = tes besoins, ton
  intimité, ton foyer ; `asc` = ta manière d'aborder la vie, ton corps, ton allure ;
  `mc` = ta direction, ton métier, ce que tu montres au monde.

Les 36 textes doivent se distinguer vraiment : un Saturne carré à la Lune ne dit pas la
même chose qu'un Saturne carré au Milieu du Ciel.

## Les règles d'écriture (la charte, en bref)

- **Un miroir, jamais une prédiction.** Lis `data/corpus/CHARTE.md` avant d'écrire. On
  décrit un climat intérieur possible, pas des événements qui vont arriver. Pas de « tu
  vas perdre ton emploi », mais « ce que tu fais pour vivre peut te sembler plus lourd,
  et c'est souvent le moment de… ».
- **Langage clair** : une lectrice ordinaire comprend dès la première lecture (voir
  `data/corpus/ginette-lectrice-cible.md`). Phrases courtes, mots courants. Explique
  sans jargon ce qu'est un transit dans `resume`, en une demi-phrase.
- **Le tutoiement**, comme partout dans l'app.
- **Formule en positif.** Présente ce que le passage apporte, pas ce qu'il empêche.
- **Neutre en genre** : contourne les adjectifs accordés (« seul », « prêt »,
  « fatigué »…). Écris « personne », « on », ou reformule.
- **Français standard, compris au Québec comme en France** : ni régionalisme ni
  familier (pas de « capoter », « dingue », « souper », « poser un geste »).
- **Pas de dates ni de durée chiffrée dans le texte** : l'app affichera elle-même
  « de janvier à avril ». Dis plutôt « pendant ces mois ».
- **Pas de nom d'auteur ni de titre de livre dans le texte.**
- Varie les débuts de phrase, évite les deux-points et les listes à puces dans le texte.

## Ce que tu livres

Un fichier `reformulation/transits-lents.md`, **sans toucher au JSON**. Pour chaque
entrée :

```
### saturne_carre-opposition_soleil
en_bref : …
resume : …
ce_qui_se_passe : …
au_quotidien : …
ce_qui_aide : …
le_revers : …
quand_ca_se_termine : …
```

Dans l'ordre : les 12 de Saturne, puis les 12 de Jupiter, puis les 12 de Pluton.
À la fin, une courte liste des entrées dont tu doutes, avec la raison.

## Fichiers à ne pas toucher

- `data/corpus/*.json` (Claude Code intégrera après relecture) ;
- les fichiers de Relations : `GRAMMAIRE_RELATIONS.md`, `data/corpus/rel_*.json`,
  `moteur/lecture_relations.py`, `tests/test_lecture_relations.py` ;
- `static/guide.js`, `templates/index.html`, `moteur/`.
