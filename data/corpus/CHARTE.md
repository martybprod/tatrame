# Charte éditoriale d'Align

> Toute entrée du corpus respecte ce document. Sans exception.
> Il n'est pas décoratif : **c'est le produit**. Le moteur calcule, la charte parle.

---

## Le principe fondateur

Align ne prédit rien. Align **tend un miroir**.

L'argument n'est pas un habillage marketing, il vient de la source même de la philosophie
qui inspire l'app. Osho, dans *The Further Shore* :

> « Whenever we are doing anything – astrology, future suggestion, horoscope-readings,
> palmistry, i ching, tarot – anything that is concerned with the future, it is basically
> **a reading of the unconscious of the person. It has nothing much to do with the future.** »

Il ne rejette pas ces outils : **il redéfinit leur objet**. Ils ne lisent pas l'avenir, ils
lisent le conditionnement présent. Donc :

- **Un calcul ne prédit pas. Il cartographie un conditionnement hérité pour permettre de s'en défaire.**
- La date de naissance n'est pas un destin, c'est un **point de départ**.
- Formulation-type : *« Voici le schéma que tu as reçu — non pour t'y enfermer, mais pour que tu le voies. »*

**Corollaire honnête, à assumer sans s'excuser** : l'astrologie n'a aucune validité prédictive
démontrée. Align ne prétend pas le contraire. Sa valeur est dans la réflexion qu'elle déclenche,
pas dans la véracité d'un signal. C'est dit dans l'app, en clair.

---

## Les quatre règles de rédaction

### 1. Recadrer en conditionnement, jamais en faute
Séquence : **constat → normalisation → déculpabilisation → apprentissage**.

- ✅ « Tu remets à demain ce qui te fait peur. C'est humain, et ça se travaille. »
- ❌ « Tu es procrastinateur. »

### 2. Désigner le système, jamais l'individu
La personne n'est pas coupable. Elle est la cible d'un mécanisme.

- ✅ « On t'a appris à te taire pour ne pas déranger. »
- ❌ « Tu n'oses pas t'affirmer. »

### 3. L'humour comme désamorçage
Le jeu qui inspire l'app parle des « *so-called* negative cards » — **il refuse la catégorie**.
Align aussi. Une tension n'est pas un mauvais présage : c'est l'endroit où il y a du travail,
donc l'endroit intéressant.

### 4. Le registre est CONSTATIF
- ✅ « Tu es en train de… » — présent, observable, non moral
- ❌ « Tu es… » — essentialisation, verdict
- ❌ « Tu vas… » — prédiction, et fausse

---

## Le cadrage qui vient de l'astrologie française

*« Bon thème, mauvais thème, peu importe ! »* Une énergie n'est ni bonne ni mauvaise :
**elle existe**. Un « mauvais » thème signifie seulement que les énergies « ne disposent pas
de canaux d'expression adaptés ».

→ **Le conseil du jour ouvre un canal d'expression. Il ne fait jamais subir un transit.**

Les trois autrices lues convergent sur le libre arbitre — « never depend upon astrology to make
decisions for you » ; des repères « pour éveiller ta réflexion, pas des *il faut* ».

---

## La forme

### Structure d'une entrée de portrait
Empruntée à la structure de la source numérologique (une **structure** n'est pas un texte) :

1. **Ce qui anime** — la poussée, nommée sans jugement
2. **Comment l'alimenter** — le canal d'expression qui convient
3. **Ce qui arrive si on ne l'alimente pas** — la version contrariée, décrite sans menace

### Structure d'une entrée du jour
1. **Le miroir** — une phrase. Ce qui se joue, au présent.
2. **Le pas** — une action concrète, faisable aujourd'hui, petite.

*(Le champ JSON historique reste `geste` — 250+ entrées, pas de migration. Mais à
l'écran on affiche « Le pas » : « Le Geste » est déjà une position numérologique
d'Align, un même mot ne peut pas nommer deux choses. Et un cap se tient pas à pas.
Les deux libellés affichés — Le miroir, Le pas — sont des constantes uniques dans
`templates/index.html` : `LBL_MIROIR` / `LBL_PAS`.)*

### Les trois phases (approche / cœur / retrait) — TROIS QUESTIONS, pas trois intensités

Un transit serré domine plusieurs jours de suite. Pour qu'un même passage ne
radote pas, l'entrée existe en trois variantes — **mais ce ne sont pas la même
scène à trois intensités**. C'est le défaut qui tue : trois paraphrases du même
constat, où l'utilisateur a l'impression de relire le même texte. Chaque phase
répond à une **question différente** du lecteur, et change donc d'OBJET :

| Phase | Question du lecteur | Ce qu'elle apporte de NEUF | Le geste |
|---|---|---|---|
| **approche** | *Comment vais-je reconnaître que ça commence ?* | Un **signal faible** précis : le détail concret, corporel ou situationnel, par lequel le transit se fait connaître *avant* de parler fort. | Observer, nommer — sans agir. Un repérage, une notation. |
| **cœur** | *Qu'est-ce que ça fait, là, au plus fort ?* | Le **vécu présent** à son intensité, et la mécanique précise que seul le sommet révèle (pourquoi ça cogne, ce qui se joue maintenant). | Une action concrète, celle qui marche au moment du pic. |
| **retrait** | *Qu'est-ce qu'il reste, quand ça lâche ?* | Le **résidu** : un enseignement, un changement durable, un repère pour la prochaine fois. Regard en arrière ou en avant, jamais le présent immédiat. | Garder une trace, tirer la leçon, préparer la suite. |

**Le test qui tranche** : si on peut résumer les trois phases par le même constat,
c'est raté — c'est de la reformulation. approche parle d'un *signal* (ce qui
s'installe), cœur d'un *vécu* (le pic), retrait d'un *résidu* (ce qui reste).
Trois objets différents, difficiles à paraphraser.

*La phase affichée est dérivée du ciel réel (exactitude + direction applicative),
voir `app.py::_phase_du_transit`. Une entrée à texte unique (`miroir`+`geste`) reste
valide ; la convertir en trois phases n'est obligatoire que pour les passages qui
dominent plusieurs jours (sinon le texte gèle sur « cœur »).*

### Longueurs
| Type | Cible |
|---|---|
| Portrait (nombre, arcane, signe) | 120-180 mots |
| Jour (miroir + geste) | 30-85 mots |
| Nuance / modulation | 20-40 mots |

---

## Le tutoiement

Align **tutoie**. Chaleureux, direct, jamais familier jusqu'à la désinvolture.
Le ton d'un ami lucide qui te connaît bien — pas d'un oracle, pas d'un coach de performance.

**Ce qu'on n'est pas** : le ton cinglant et anxiogène qui a fait le succès d'une app américaine
et qui lui vaut aujourd'hui le reproche d'attiser l'angoisse pour retenir l'attention.
Align assume d'être doux. C'est un positionnement, pas une timidité.

---

## ⚠️ LE STYLE — le chantier de la 3e passe d'usage

> Retour de Martin : *« On a un chantier important sur la manière de parler. Le vocabulaire ou la
> manière de tourner les phrases est parfois difficile d'approche. »*

**Le diagnostic, mesuré sur les 131 000 mots** — le problème n'est PAS la longueur des phrases
(médiane 15 mots, c'est bien). C'est que **le corpus écrit en aphorismes** : sur 8 565 phrases,
**1 363 tirets cadratins** et **1 728 deux-points**. Plus d'une phrase sur trois porte une chute.

**Et ce n'est pas un défaut de qualité, c'est un défaut de DENSITÉ.** « Le Diable n'est pas en toi,
il est dans le catalogue » est excellent. Mais quand *chaque* phrase veut placer sa formule, aucune
ne porte, et le lecteur doit se battre pour entrer. **Un ami lucide ne parle pas en aphorismes.**

*(Honnêteté sur l'origine : mes propres consignes ont produit ça, en poussant les rédacteurs à la
variété et à la formule sans jamais leur donner le droit d'être simples.)*

### La règle d'or

> **UNE chute par entrée, pas par phrase.**
> Le reste est plat, parlé, facile. Une phrase a le droit de ne rien prouver.

### Les quatre tics à tuer

| Tic | ❌ | ✅ |
|---|---|---|
| **1. Le concept abstrait en sujet** *(258 cas)* | « L'action, ici, se joue en silence. » | « Tu agis en silence. » |
| **2. La chute au tiret** *(393 cas)* | « On te remarque, on te propose — et la visibilité ne trie pas : elle amplifie. » | « On te remarque, on te propose. La visibilité ne trie pas. Elle amplifie tout. » |
| **3. Le deux-points aphoristique** *(1 728 cas)* | « Le désir de trancher : ça fait des mois qu'une situation traîne. » | « Ça fait des mois qu'une situation traîne, et l'envie de trancher monte. » |
| **4. Le verdict nié en ouverture** *(206 cas)* | « Ce n'est pas de la lâcheté — on t'a appris… » | « On t'a appris qu'il fallait être prêt. Personne ne l'est jamais. » |

### Cibles chiffrées (mesurées par `tests/test_style.py`)

| Mesure | Avant | Cible |
|---|---|---|
| Tirets cadratins / 100 phrases | 15-25 | **< 8** |
| Deux-points / 100 phrases | 17-30 | **< 10** |
| Ouvertures sur un concept abstrait / 100 | 0-6 | **< 3** |
| « Ce n'est pas… » en ouverture / 100 | — | **< 2** |

### Le test qui tranche, version style

Lis l'entrée **à voix haute**. Si tu dois reprendre ton souffle au milieu d'une phrase, ou si tu
t'entends « faire une phrase », c'est à réécrire. **Ça doit sonner comme quelqu'un qui te parle,
pas comme quelqu'un qui écrit.**

### Ce qu'on NE touche PAS

- Le **fond** : les scènes concrètes, les constats justes, le recadrage en conditionnement.
- Les **aphorismes qui portent vraiment** — un par entrée, gardé, à sa place.
- La **vulgarisation** déjà acquise.

**On ne réécrit pas ce qui est dit. On réécrit la façon de le dire.**

---

## Le ton positif — de la privation vers la ressource (chantier 2026-08-30)

> Retour de Martin, en particulier sur **les messages du jour** : le ton penche trop souvent
> vers le manque. On le retourne vers la ressource — **sans jamais sacrifier la lucidité**.

**On retourne la FORME, jamais le fond.** La substance (le constat juste, la boussole, la clarté
d'énergie) reste intacte ; seule la façon de la présenter passe de la privation à la ressource.

### Les cinq mouvements

| # | Le tic | ❌ | ✅ |
|---|---|---|---|
| **A. Le bon état dit par l'absence du mauvais** | « l'argent **ne te pèse pas** » | « **tu es plus tranquille** avec l'argent » |
| **B. Instruire par l'interdit** (dire quoi NE PAS faire) | « **Tu n'as pas à** suivre un rythme… », « écoutée, **pas dépassée** » | « **Écoute** ton rythme, **avance** à ta mesure » |
| **C. Le qualificatif à revers** (sous-entend que la norme est mauvaise) | « …aujourd'hui, **pour une fois** » | *(on le supprime — il vole la bonne nouvelle qu'il annonce)* |
| **D. Cadrer autour d'un manque** plutôt qu'une ouverture | « mérite d'être écoutée, **pas dépassée par principe** » | « **mérite toute ton attention** » |
| **E. Le négatif gratuit** (2026-12-29) | « … a trouvé où se poser, **sans drame** », « les mots viennent **sans effort** » | « … a trouvé **sa place** », « les mots viennent **facilement** » |

**La question pour E** : la personne pense-t-elle déjà à cette idée, à cause de ce qu'elle vit ou de ce que
le message vient de dire ? **Non** : on retire le négatif. **Oui** : on garde la négation, car elle porte le
contraste ou la permission (« C'est un moment inconfortable à traverser, pas un échec », « Tu n'as pas à tout
prendre ni à tout laisser »). Une réécriture doit être au moins aussi forte que l'original ; sinon, on garde
l'original. (Un premier tri trop large avait affaibli 151 messages, remis le jour même.)

### Le garde-fou — pas de positivisme toxique

- **On ne nie JAMAIS une vraie tension.** Pour un transit dur (carré/opposition), le positif =
  « voici l'ouverture, voici ce sur quoi tu as prise » (règle 3 : *la tension est l'endroit
  intéressant*), **jamais** « tout va bien ».
- **On garde les négations honnêtes et utiles** : celles qui répondent à une crainte, déculpabilisent, donnent
  une permission ou une consigne précise. Ce n'est **pas** un chercher-remplacer de tous les « ne… pas ».
  Filet pour les gratuites : `tests/test_negatifs.py`.

### Pense à Ginette

La lectrice-cible : **Ginette Tremblay** (*née le 03/11/1958*), peu d'éducation, mais elle aime
qu'on lui parle d'elle et d'astrologie **clairement**. Tout doit lui être compréhensible du
premier coup, **sans sacrifier le style**. Un mot qui demande de l'éducation ou un décodage
(« optimale », « porter l'argent ») → du courant.
Quand Martin dit **« Pense à Ginette »**, c'est le rappel de relire de son point de vue.
Profil complet et mises à jour : `data/corpus/ginette-lectrice-cible.md` — un ajustement qui
change sa lecture passe par là (voir `LOG_AJUSTEMENTS.md`).

### Le modèle de référence (validé avec Martin)

- **Métier** — ✅ « …**Écoute ton propre rythme et avance à la mesure de ton énergie. Cette clarté
  mérite toute ton attention.** »
- **Argent** — ✅ « Aujourd'hui, **tu es plus tranquille avec l'argent.** Pour savoir si une décision
  te convient, une question suffit souvent : est-ce qu'elle te laisse **dormir en paix** ? Ce que tu
  ressens compte parfois plus qu'un calcul parfait sur papier. »

### Comprendre à la première lecture (langage clair)

> Retour de bêta-testeurs (2026-08-19) : *les phrases sont parfois trop difficiles, trop
> « littéraires ».* La règle des aphorismes ci-dessus règle la DENSITÉ ; celle-ci règle la
> COMPRÉHENSION. Fondée sur *Oxford Guide to Plain English* (Cutts) et *Écrire pour le Web* (Gani).

**Le principe** : tout ce que dit Align doit être compris **du plus grand nombre, à la première
lecture**. On écrit pour un âge de lecture d'environ 13 ans (Cutts) — *4 Français sur 10 ne
comprennent pas ce qu'ils lisent* (Gani). Clair ne veut PAS dire bébête : la simplicité n'est
pas de la condescendance. On garde la finesse, on enlève l'effort.

**Les cinq réflexes :**

1. **Dire QUOI, concrètement.** Le lecteur ne doit jamais se demander « de quoi on parle ? ».
   - ❌ « Entre vous, ça chauffe vite et fort. » *(chauffe quoi ? comment ?)*
   - ✅ « L'un de vous agit vite, l'autre a besoin de temps pour sentir les choses. »
2. **Le mot de tous les jours**, pas le mot chic. Concret plutôt qu'abstrait.
   - ❌ « une intensité rare, à doser » · ✅ « c'est fort entre vous, et il faut trouver la bonne mesure »
3. **Verbes actifs, ordre naturel** (sujet → verbe → complément). Pas de participe détaché, pas
   d'inversion « littéraire ».
   - ❌ « Trouvé à deux, le bon dosage transforme… » · ✅ « À deux, vous trouvez la bonne mesure, et… »
4. **Une seule image par entrée, et limpide.** L'image est permise (c'est une force d'Align) mais
   **jamais deux empilées, jamais une qu'il faut décoder**. Si l'image demande un effort, on dit la
   chose en clair à la place. *(Cela affine la consigne antérieure « images riches et variées » :
   désormais une image FORTE et CLAIRE, pas plusieurs.)*
5. **Le test de la première lecture.** Si une phrase demande une relecture pour être comprise, on
   la coupe ou on la réécrit. Complète le test « à voix haute » ci-dessus.

**Registre québécois d'abord (France ensuite).** Le public visé est **québécois en premier**.
On écrit un français **standard, compris partout**, mais on **évite les tics hexagonaux** qui
sonnent étrangers à une oreille québécoise — et on **ne tombe pas dans le joual** (qui perdrait la
France et le registre soigné). Le naturel québécois, pas le folklore.

| ❌ Tic hexagonal | ✅ Neutre / québécois |
|---|---|
| « du coup » | « résultat, » · « alors » · rien du tout (couper) |
| « rien ne prend » | « ça reste froid » · « ça marche pas » |
| « un truc », « bosser », « carrément », « grave » | le mot standard |

*(À l'inverse, on n'écrit pas en joual — pas de « pantoute », « pogner », « niaiser » : ça exclurait
la France et casserait le ton. Le curseur : ce qu'un Québécois dirait sans y penser, qu'un Français
comprend sans effort.)*

**Ce qui ne change pas :** le fond, le recadrage en conditionnement, la chaleur, le non-verdict,
et « une chute par entrée ». On enlève l'effort de lecture, pas la justesse.

### Les leçons de la passe des messages du jour (2026-08-31 → 09-01)

> Issue de la revue « Ginette » sur les 56 mineurs + les transits (retrouvée dans les
> commits git, appliquée aux entrées du jour). Complète les réflexes ci-dessus ; ce qui
> y figure l'emporte.

**1. Le jargon de phase est interdit.** « culmine », « sommet », « intensité »,
« Maintenant, » racontent une courbe d'intensité que le lecteur ne vit pas — on écrit
le vécu au présent :

| ❌ | ✅ |
|---|---|
| « Quand le passage culmine, ton humeur… » | « Aujourd'hui, ton humeur… » |
| « Au sommet du passage, le conflit est net » | « Aujourd'hui, le conflit est net » |
| « À son intensité, tu te présentes sans préparation » | « Aujourd'hui, tu peux te présenter sans avoir besoin de tout préparer » |
| « Maintenant, la tension est nette » | « Aujourd'hui, la tension est nette » |

**2. Les métaphores économiques sont interdites.** « coûte », « coûté », « plus cher »
transforment une journée en facture. On nomme l'**effort demandé**, la **perte** ou le
**manque** — jamais un prix :

| ❌ | ✅ |
|---|---|
| « Le coût est bas aujourd'hui » | « elle te demandera moins d'effort » |
| « ça t'a coûté de ne pas t'en servir » | « ce que tu pourrais perdre en ne saisissant pas cette occasion » |
| « Voir grand te coûte moins cher » | « Voir grand te demande moins d'effort » |
| « est-ce que ça t'a vraiment coûté ? » | « est-ce que cela t'a vraiment manqué ? » |

**3. La temporalité suit la vitesse de la planète.** Une planète **rapide** (Lune, Mercure,
Vénus, Soleil, Mars) se dit « **aujourd'hui** ». Une planète **lente** (Jupiter, Saturne,
Uranus, Neptune) se dit « **ces temps-ci** ». Ne jamais dater un transit lent au jour près.

**4. « Dedans » et « se sent » impersonnels sont interdits.** « ton dedans », « ce qui se
sent », « une lourdeur du dedans » détachent le ressenti de la personne. On le rattache à
son sujet humain : « ton dedans » → « **ton humeur** » ; « ce que tu aimes se sent » →
« **tu sens** plus clairement ce que tu aimes » ; « une lourdeur du dedans » → « **une
lourdeur d'humeur** ».

**5. L'ouverture affirmative directe.** Commencer par la chose, pas par son absence :
« Il y a de la place à l'intérieur » → « **Tu es plus disponible à l'intérieur** ». Le
sujet en tête de phrase, la ressource, pas le constat clé en main.

**6. La déculpabilisation se varie, jamais en série.** Le « C'est qu'on t'a appris à… » est
puissant mais s'épuise à la répétition (corrigé dans la passe). Règle : **au plus un par
entrée**, et on alterne les formes — « par prudence plus que par peur », « une vieille
habitude », « c'est un vieux réflexe », « tu l'as appris il y a longtemps » — ou on le
supprime quand ce n'est pas indispensable.

**7. Le « d'où ça vient » n'est pas obligatoire.** L'explication du réflexe (le
« d'où ça vient ») se garde **seulement quand elle éclaire** (passe Deniers : 3 entrées la
gardent, 4 s'en passent). Si elle ajoute de la longueur sans ajouter de compréhension,
on la coupe.

---

## La banque de formes — les invitations des mineures (2026-10-21)

> Retour de Martin : *« Des messages des cartes, je trouve que très très souvent on nous
> donne un conseil du genre “Aujourd'hui, choisis une seule chose et donne-lui dix minutes.” »*

**Le diagnostic, mesuré.** 85 des 100 invitations de mineures ouvrent par « Aujourd'hui » ;
21 passent par « tu as envie de » ; 49 finissent sur un impératif ; la recette « une seule
chose » revient 20 fois, la durée imposée 13 fois. Chaque texte respectait la charte —
c'est leur **assemblage** qui formait un squelette unique : *ancrage → constat → envie →
normalisation → geste impératif*. Les tests comptaient les mots copiés (suites de 8), pas
les formules : ils n'ont rien vu. **La cause** : la règle 1 de la passe 2026-08-31
ci-dessus — « Aujourd'hui, … » était le remplacement du jargon de phase *pour les
transits* ; les rédacteurs l'ont appliquée à tout.

**La règle.** Une invitation de mineure adopte **une forme** prise dans la banque, et
**la forme suit ce que la carte est** — pas un dé, pas une rotation mécanique. On ne
paraphrase pas le même message : on change de geste d'écriture.

### La banque (7 formes)

| Forme | Ce qu'elle fait | Marqueur |
|---|---|---|
| **Météo** | le climat du jour posé sans adresse ni geste | « Certaines saisons ne montrent rien dehors… » |
| **Miroir** | renvoie un comportement observable, au présent | « Tu es en train de rester au bord d'un groupe… » |
| **Offre** | fait remarquer ce qui est déjà là | « Tu peux remarquer les endroits où… » |
| **Question** | la carte demande au lieu de prescrire | « Quelle chose concrète pourrait être ton premier indice ? » |
| **Permission** | lève une obligation, déculpabilise par le droit | « Tu as le droit d'ouvrir la main. » |
| **Image** | une seule image concrète et limpide porte le message | « Une plante ne demande pas la permission de fleurir. » |
| **Geste déguisé** | l'action dans une petite scène, jamais à l'impératif | « Quelqu'un lave sa tasse, les deux mains dessus. » |

### Le mapping — la forme suit la carte (indicatif, pas mécanique)

- **Un As** = une **Offre** (l'énergie neuve se remarque, elle ne se commande pas).
- **Un 5** = un **Miroir** (la friction s'observe avant de se corriger).
- **Une figure** (page, chevalier, reine, roi) = une **Permission** ou un **Geste déguisé**
  (une posture à s'autoriser, pas une tâche).
- **L'élément garde sa pente** : la Terre peut garder le geste concret (c'est sa nature),
  l'Air pose des questions, l'Eau donne des permissions, le Feu offre.
- La **Météo** reste le domaine des majeures ; une mineure peut l'emprunter, rarement.

### Les plafonds (mesurés par `tests/test_mineurs_corpus.py`)

| Mesure | Plafond |
|---|---|
| « Aujourd'hui » en **ouverture** | ≤ 30 % des invitations d'une famille à la banque *(il reste permis — il est devenu tic à 85 %)* |
| Chaque recette (« une seule chose », la durée imposée, « même petite ») | ≤ 8 % d'une famille, donc ~1 carte sur 14 |
| Une même forme | ≤ 3 cartes par famille de 14 |

- « Aujourd'hui » **en cours de texte** reste libre — seul l'ancrage systématique fatiguait.
- Les plafonds s'appliquent **par famille**, le jour où elle entre dans
  `FAMILLES_A_LA_BANQUE` (tests) — c'est-à-dire au rétroportage de ses invitations.
- Le **pilote Terre** (invitations des rangs non livrés, dans
  `_distillation/corpus_mineurs_terre.json`) est rédigé sous la banque et testé à part,
  avant toute migration dans `mineurs.json`.

---

## La description de la carte — décrire la carte, pas le prompt (2026-10-26)

> Retour de Martin, en relisant le **Huit de Terre** : *« le paragraphe de description de la carte est
> souvent rempli d'éléments inutiles qui proviennent du prompt qui a servi à composer l'image, mais qui
> sont tout à fait inutiles pour décrire la carte (ex : dans un pays chaud, plein de détails de couleurs
> non pertinents). »*

**Le diagnostic.** Le premier paragraphe du « comprendre » s'écrit en regardant l'image — et l'image
garde la trace de la **recette** qui l'a fabriquée : le pays (« dans un pays chaud »), les matières, la
liste des couleurs de la palette, les plantes ajoutées pour meubler, la lumière décrite comme une
consigne de rendu. Rien de tout cela n'aide le lecteur : **il a la carte sous les yeux**, et il ne
connaît pas la recette.

**La règle — un élément ne reste que s'il a une fonction.** Trois fonctions, pas quatre :

| Fonction | Exemple (Huit de Terre) |
|---|---|
| **Il est un symbole** de la carte, pris dans la grille | le **balai**, le **petit tas de feuilles**, les **dalles**, les **joints** où pousse l'herbe |
| **Il est indispensable pour lire la scène** (où, qui, quoi) | « une femme **pieds nus** sur la pierre chaude » ; « **personne** ne la regarde » |
| **Il porte une sortie visible** (R-M2) | la lumière du soir, si elle **sort** du cadre et tombe sur le geste |

Tout le reste est **du décor de prompt**, et il tombe. Le test : *si l'élément pouvait être remplacé ou
supprimé sans changer ce que la carte veut dire, c'est du décor.*

**Ce qui tombe, nommément :**

- le **nom du pays ou du climat** quand il n'est qu'une consigne de rendu (« dans un pays chaud »,
  « quelque part en Italie », « méditerranéen ») ;
- l'**inventaire des couleurs** (« ivoire, ocres, olive, vert-de-gris, pourpre ») — sauf si une couleur
  **est** un symbole de la carte. La palette se garde dans la **fiche** et dans la **recette**, jamais
  dans le texte ;
- les **objets ajoutés pour remplir** (une plante de plus, des collines à l'horizon, un oiseau, un outil
  qui ne sert pas le geste) ;
- la **lumière décrite comme une consigne** (« lumière basse venant de la gauche », « soleil hors
  cadre ») : on garde **ce qu'elle fait**, pas comment elle est réglée ;
- les **interdits de la recette retournés en prose** (« rien de tropical », « sans palmiers ») : on ne
  décrit pas ce qui **n'est pas** sur l'image.

**Les trois questions de contrôle, avant d'écrire le paragraphe :**

1. **Ce détail est-il dans la grille des symboles ?** Sinon, il ne reste que s'il faut le voir pour lire
   la scène.
2. **Un lecteur qui n'a que la carte et le texte comprend-il mieux avec ce détail ?** Si non, il part.
3. **Est-ce que je décris l'image, ou est-ce que je récite le prompt ?** Un texte qui pourrait servir de
   consigne de génération est un texte raté.

**Longueur et unité** : 5 à 8 phrases, **un seul sujet** (un lieu, une figure, un geste). Un paragraphe
qui énumère trois plans — le premier plan, le fond, le ciel — décrit un décor, pas une carte.

**L'exemple qui a fait la règle** (Huit de Terre) : « dans un pays chaud » et « la poussière monte dans
la lumière du soir » ont été **coupés par Martin**. Le premier était une consigne de la recette
(chauffer le pays pour éviter le tropical), le second un effet de lumière. La carte n'y perd rien : elle
tient par les dalles, le balai, les pieds nus et le visage.

*(Cette règle est **humaine** : elle ne se mesure pas par un test — comme « Pense à Ginette ». Elle se
relit à voix haute avant de livrer, en même temps que les tics de style.)*

---

## Les conventions de calcul — publiées, jamais tues

Align **affiche ses règles** (écran « Les Règles », `/api/conventions`), et dit pour chacune si
elle est **imprimée dans une source** ou **tranchée par Align** là où les sources se taisent.

C'est un angle mort du marché : deux conventions contradictoires coexistent en numérologie
française (É = 5 comme E, ou é = 1 avec sa valeur propre), **elles donnent des résultats différents
pour le même nom, et aucune app ne dit laquelle elle applique**. Se prétendre déterministe sans
publier ses règles n'aurait aucun sens — le déterminisme doit être *reproductible* **et**
*auditable*.

| Règle | Décision | Provenance |
|---|---|---|
| **Accents** | transparents — É = 5 comme E | **imprimé** (et confirmé par STÉPHANE = 34) |
| **Trait d'union** | ne fusionne pas — deux unités | **imprimé** |
| **Apostrophes** | ignorées — D'Artagnan → DARTAGNAN, un mot | **tranché par Align** |
| **Particules** | **gardées**, soudées au nom : de Gaulle → DEGAULLE | **tranché par Align** |
| **Année personnelle** | bascule le **1er janvier** | **tranché**, appuyé sur les sources |

*Les particules **comptent** : la source exige l'état civil EXACT, or « de Gaulle » **est** l'état
civil. Rien n'est jeté. Mais une particule n'est pas un nom — elle en introduit un : elle se soude
donc au mot qui suit, et l'unité de calcul reste le nom civil entier. Même règle que l'apostrophe :
élidée (D'Artagnan) ou espacée (de Gaulle), une particule se comporte pareil.*

*🔢 **Une élégance arithmétique à connaître** : « de » = D(4) + E(5) = **9**, et 9 est l'élément
neutre des racines numériques — ajouter « de » ne change donc **jamais** la valeur finale. Ce n'est
pas un hasard, c'est une nécessité. Mais ça décale la somme brute de 9, et **le sous-nombre, lui,
bascule** : « Caza » vaut 13 (un héritage), « de Caza » vaut 22 (un maître). Écarter les particules
aurait été invisible sur la valeur et pourtant destructeur sur la lecture fine — la meilleure raison
de les garder.*

### Deux horloges, et c'est voulu

- La couche **numérologique** bat sur le **calendrier** (année personnelle, carte de l'année).
- La couche **astrologique** bat sur l'**anniversaire** (le retour solaire, quand le Soleil
  retrouve son degré natal — de l'astronomie, pas une convention).

Elles ne se contredisent pas : ce sont des **tables indépendantes qu'on additionne**, jamais un
produit. Les forcer à s'aligner serait une élégance de façade, payée d'une infidélité aux deux
sources.

---

## Le vocabulaire d'Align

Notre métaphore est celle de l'**orientation** — accordée au nom. Elle est **originale** :
le vocabulaire de la source numérologique (arbre, racines, tronc, écorce, branches, feuilles,
fruits, « triangle fondamental », « dynamique de vie », « mémoire familiale ») relève d'une
marque déposée et n'est **jamais** employé.

### ⚠️ Ce qui est interdit, c'est la MÉTAPHORE — pas les mots français

Précision qui a manqué et qui a fait des dégâts : l'interdit porte sur **le système d'images
appliqué aux NOMBRES**, pas sur les mots eux-mêmes dans leur usage ordinaire.

| ❌ Interdit | ✅ Permis |
|---|---|
| « ta **racine** » pour désigner un nombre | « tes **racines** » = ta famille, d'où tu viens *(c'est le nom d'Align pour la maison 4)* |
| « ton **tronc** », « ton **écorce** » | « le **tronc** d'un arbre » dans une image ordinaire |
| « tes **fruits** » pour un nombre | « les **fruits** de ton travail » |

**Le test** : est-ce que le mot sert à NOMMER une position numérologique ? Alors non. Sinon, c'est
du français, et le français est à tout le monde.

*(Vécu : une consigne « jamais racine » a poussé des rédacteurs à réécrire quatre passages
parfaitement innocents — dont « un rapport instable aux racines », qui parlait de famille. Une
interdiction trop large coûte du texte juste et ne protège de rien de plus.)*

| Terme Align | Ce que c'est |
|---|---|
| **Le Cap** | la direction de fond |
| **La Voix** | ce qui s'exprime au-dehors |
| **Le Foyer** | le centre intérieur |
| **Le Reflet** | l'image renvoyée |
| **Le Geste** | la manière d'agir |
| **La Source** | ce qui nourrit affectivement |
| **La Trace** | ce qu'on cherche à accomplir |
| **L'Élan** | l'énergie de l'ensemble |
| **Les Héritages** | ce qui a été reçu (13/14/16/19) |
| **Les Frictions** | les écarts à travailler |
| **Les Appuis** | les qualités présentes |
| **Les Chantiers** | les qualités à construire |

**« Héritage » et « chantier », pas « dette » ni « manque ».** Le choix des mots *est* la charte :
on ne doit rien, on a reçu ; il ne manque rien, il y a à bâtir.

---

## Interdits absolus

### Juridiques
- ❌ Le nom « Osho », « Osho Zen Tarot », ses noms de cartes, ses images, ses textes.
  Marque UE valide (confirmée définitivement en 2017), images © 1994, textes protégés jusque ~2060.
  **On s'inspire de la philosophie — libre. On ne touche pas au jeu.**
- ❌ « Numérologie Stratégique® », « arbre personnel », « triangle fondamental » — marque INPI.
- ❌ Tout texte des ouvrages de référence. Ils donnent le **schéma de données**
  (quels axes, quelle granularité, quelle longueur), **jamais la prose**.

### Éditoriaux
- ❌ Prédire un événement (« tu rencontreras… »)
- ❌ Prescrire (« tu dois… », « il faut… »)
- ❌ Essentialiser (« tu es quelqu'un de… »)
- ❌ Faire peur pour retenir l'attention
- ❌ Flatter sans contenu
- ❌ Jargon non expliqué (« ton Saturne en maison XII est en carré… »)
- ❌ Énumérer. **Une** chose par jour.

---

## Le mur du corpus

Une app déterministe meurt de la **répétition**, pas du calcul. Le reproche fait à une app
concurrente est sans appel : *« les readings cessent de sembler personnels dès qu'on voit les
cinq mêmes descripteurs recyclés chez tous ses amis »*.

**Trois parades, toutes structurelles :**
1. **Additionner des tables indépendantes, jamais les multiplier.** On écrit N + M entrées,
   pas N × M. Le produit cartésien est un piège : il explose en centaines de milliers de cas.
2. **La variété vient du ciel réel**, qui bouge tout seul. Aucun tirage, jamais.
3. **Chaque entrée doit tenir seule.** Si elle pourrait s'appliquer à n'importe qui,
   elle est à réécrire.

**Le test qui tranche** : lis l'entrée en te demandant *« est-ce que ça pourrait être écrit
dans un horoscope de magazine ? »* Si oui, jette et recommence.
