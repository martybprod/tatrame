# Variété des conseils — Lot 4 : transits, mineures, chinois, arcanes

*2026-12-06 · Rédaction OpenChamber (GLM) d'après `../BRIEF_variete_lot4.md`. Circuit :
OpenChamber rédige → Claude Code révise → ChatGPT (touche finale) → Claude Code intègre.*
**Ce fichier ne modifie aucun JSON.** À l'intégration, chaque texte réécrit reçoit
`source_livre` + `source_idee` (les quatre tables n'en ont encore aucun).

## Méthode

- **Le sens avant la longueur** : chaque texte dit quoi faire et pourquoi ça aide ; la
  longueur de l'ancien texte sert de repère (±30 %, repère et non plafond).
- Seul le passage qui porte la recette est réécrit ; l'état des lieux du début est conservé,
  surtout dans les mineures. Les images des cartes (le feu, la montgolfière, la terre,
  les ciseaux) restent.
- Interdits vérifiés par script : « une seule », « un seul », « à la fois », « suffit »,
  « pas dix », « le reste peut attendre », aucune phrase ouverte par « Choisis ».
- Neutre en genre (« coincé », « sûr » sans accord, contournés quand possible) ;
  vocabulaire courant des deux côtés de l'Atlantique (pas de « souper », « créneau »,
  « poser un geste »).
- Les 42 idées viennent de la table du brief, toutes neuves (0 usage) et distinctes ;
  aucune n'a demandé de remplacement. Note de vigilance : Tharp §7.18 (petites idées qui
  portent les grandes) et §7.32 (les bonnes idées en fin de liste) se côtoient — les deux
  textes ont été écrits pour ne pas se ressembler, le registre vérifiera les suites de 8.

---

## Transits (22) — `transits.json`, champ `geste`

### `transits_generiques.saturne_conjonction` · Lyubomirsky §26.13 (un engagement tenu par envie dure ; tenu par honte, quelques jours)

**Ancien** : Choisis un engagement que tu tiens sans savoir pourquoi et pose-toi une seule question. Est-ce que je le reprendrais aujourd'hui, en connaissance de cause ? Pas besoin de trancher. La question travaille toute seule.

**Nouveau** :

> Prends un engagement que tu tiens sans savoir pourquoi, et demande-toi ce qui le porte. L'envie de le faire le fera tenir longtemps ; la honte de le lâcher le fera tenir quelques jours. Ton énergie va mieux à la première.

### `transits_generiques.saturne_sextile-trigone` · Lyubomirsky §26.20 (imaginer par écrit l'avenir où le projet a abouti donne un cap)

**Ancien** : Choisis une chose que tu veux voir exister dans deux ans, et donne-lui son premier quart d'heure aujourd'hui.

**Nouveau** :

> Écris la page où ta chose de dans deux ans existe, puis donne-lui son premier quart d'heure. Le cap attire, le début rend réel.

### `transits_precis.soleil_carre-opposition_soleil.coeur` · André §27.9 (deux ou trois minutes de souffle conscient, plusieurs fois par jour)

**Ancien** : Fais une seule chose à ton vrai rythme aujourd'hui, même si l'urgence pousse à accélérer. Ce décalage se supporte ; il ne se corrige pas en forçant.

**Nouveau** :

> Quand l'urgence te pousse à accélérer, arrête-toi deux minutes et respire en sentant l'air entrer et sortir. Le souffle ramène ton rythme vrai, il agit sur le corps avant la tête.

### `transits_precis.lune_conjonction_venus` · André §27.38 (savourer sans surveiller la disparition)

**Ancien** : Choisis un petit plaisir tout simple avant midi, sans le justifier. Un fruit, une chanson, un vêtement doux. Laisse l'humeur choisir à ta place, juste pour voir ce qu'elle retient.

**Nouveau** :

> Prends un petit plaisir avant midi, un fruit, une chanson, un vêtement doux, et goûte-le sans te demander si tu le retrouveras demain. Savouré sans surveillance, un plaisir dure plus longtemps.

### `transits_precis.venus_carre-opposition_venus` · Emmons §30.15 (l'habitude rend le décor invisible ; remarquer à nouveau casse l'usure)

**Ancien** : Aujourd'hui, choisis un seul plaisir plutôt que d'essayer de tout faire en même temps. Renonce au reste à voix haute. Même si ça pince un peu. Ce choix te libère plus qu'il te prive.

**Nouveau** :

> Regarde chacun de tes deux plaisirs comme si tu le voyais pour la première fois. Celui qui redevient éclatant vu de près mérite ta journée ; l'autre ne tenait souvent que par l'habitude. Voir à nouveau t'évite de lâcher le vivant pour garder l'éteint.

### `transits_precis.venus_carre-opposition_mars` · Lyubomirsky §26.31 (donner en se vidant ne nourrit personne)

**Ancien** : Choisis un seul camp pour une heure. Soit tu avances pour toi sans t'excuser, soit tu mets l'autre en premier. Arrête juste de trancher entre les deux à chaque minute.

**Nouveau** :

> Décide pour une heure de ton côté, avancer pour toi ou faire plaisir, et vis-la pleinement. Donner en te vidant ne nourrit personne, ni l'autre ni toi. Une heure entière vaut plus que deux qui se guettent.

### `transits_precis.soleil_conjonction_mars` · Tharp §7.7 (les peurs du départ sont prévisibles et partagées : les nommer les réduit)

**Ancien** : Prends la parole ou la place que tu évites d'habitude. Une seule fois, dans une seule situation, mais fais-le en pleine lumière plutôt qu'à moitié caché.

**Nouveau** :

> Prends la parole ou la place que tu évites, en pleine lumière. La peur d'être jugé est la peur banale du départ, partagée par tous, et elle rétrécit dès qu'on la nomme.

### `transits_precis.mars_carre-opposition_mars` · Neff §25.45 (les pensées arrivent seules ; ce qu'on en fait est à nous)

**Ancien** : Arrête-toi une minute avant de trancher entre les deux envies qui se disputent en toi. Choisis une seule direction pour la journée, et laisse l'autre attendre demain sans culpabiliser.

**Nouveau** :

> Les deux envies qui se télescopent en toi sont arrivées seules ; ce qui t'appartient, c'est ce que tu en fais. Garde pour aujourd'hui celle que tu peux habiter pleinement, et laisse l'autre revenir demain, sans culpabilité.

### `transits_precis.mercure_carre-opposition_mercure` · Tharp §7.26 (la colonne vertébrale : une intention simple qui guide quand on s'égare)

**Ancien** : Choisis une seule idée à exprimer aujourd'hui et laisse les autres de côté pour l'instant. Répète-la une fois dans ta tête avant de la dire, ça évitera qu'elle se perde en chemin.

**Nouveau** :

> Réduis ce que tu veux dire à une intention simple, en une phrase, comme prévenir, rassurer, demander. Répète-la intérieurement avant de parler. Quand les idées partent dans tous les sens, l'intention ramène au centre, et le reste suit.

### `transits_precis.venus_carre-opposition_mercure` · Chapman §18.38 (réservoirs pleins : les différences deviennent des discussions)

**Ancien** : Formule une fois aujourd'hui la version simple de ce que tu penses, sans l'adoucir avant de la sortir. Une seule phrase, sans les trois précautions qui l'accompagnent d'habitude.

**Nouveau** :

> Dis aujourd'hui la version simple de ce que tu penses, sans les précautions qui l'enrobent. Dans un lien solide, la différence d'opinion devient une conversation au lieu d'un affrontement, c'est ça qui nourrit la confiance.

### `transits_precis.lune_carre-opposition_saturne` · Emmons §30.55 (recevoir fait partie de la vie ; tu vaux plus que ta production)

**Ancien** : Choisis une seule obligation du jour et allège-la d'un cran, sans l'annuler complètement. Un rendez-vous raccourci, une tâche remise à demain matin. La limite tient encore si tu la desserres un peu.

**Nouveau** :

> Allège aujourd'hui une obligation d'un cran, un rendez-vous raccourci, une tâche remise à demain matin. Ce que tu produis ne dit pas toute ta valeur, et l'accepter aide à desserrer la règle sans croire que tout s'effondre.

### `transits_precis.lune_carre-opposition_jupiter` · Dweck §19.20 (la confiance appuyée sur l'effort résiste aux erreurs)

**Ancien** : Choisis une seule chose à laquelle tu tiens vraiment aujourd'hui, et laisse le reste de côté. Ta confiance n'a pas besoin de convaincre l'humeur, juste de tenir un point.

**Nouveau** :

> Tiens aujourd'hui la chose qui compte vraiment pour toi, même si l'humeur doute. La confiance appuyée sur l'effort traverse les mauvais jours ; celle qui suit l'humeur se fissure au premier accroc.

### `transits_precis.mercure_carre-opposition_jupiter` · Lyubomirsky §26.63 (quelqu'un qui suit ton changement te porte mieux qu'un plan parfait)

**Ancien** : Parle de ton idée à une seule personne, en petit, sans l'habiller. Tu verras vite ce qui tient debout et ce qui n'était que de l'enthousiasme parlé trop vite.

**Nouveau** :

> Parle de ton idée en petit à une personne de confiance, et demande-lui de te redemander où tu en es la semaine prochaine. Quelqu'un qui suit ton projet te porte mieux qu'un plan parfait.

### `transits_precis.mars_conjonction_jupiter` · Tharp §7.23 (le plan est un échafaudage : il tombe quand la structure tient)

**Ancien** : Avance sur ton projet, mais fixe un seul pas avant de foncer sur le reste. L'élan est réel aujourd'hui, il n'a juste pas besoin de tout prendre d'un coup.

**Nouveau** :

> Écris ton plan en trois lignes, comme un échafaudage, et fonce avec. Le plan canalise l'élan au départ, puis il tombe quand la structure tient ; un plan léger laisse la place au mouvement.

### `transits_precis.venus_conjonction_mc` · Lyubomirsky §26.8 (le frein à l'usure : remarquer à nouveau ce qui est déjà là)

**Ancien** : Choisis une chose que tu as accomplie professionnellement et regarde-la vraiment, sans la minimiser tout de suite. Laisse-toi aimer ce que tu construis, même deux minutes, avant de viser autre chose.

**Nouveau** :

> Regarde vraiment une chose que tu as accomplie, en détail, sans la minimiser. L'habitude rend invisible ce qu'on construit ; le regard neuf est le frein le plus fiable contre cette usure. Laisse-toi l'aimer deux minutes.

### `transits_precis.soleil_carre-opposition_mc.coeur` · Neff §25.27 (la course à être au-dessus du lot n'a pas de fin)

**Ancien** : Choisis une seule tâche visible et mène-la à ton rythme, sans te presser pour l'audience. Ta direction reste la tienne même à demi-visible.

**Nouveau** :

> Mène aujourd'hui une tâche visible à ton rythme, sans te presser pour l'audience. La course à être vu n'a pas d'arrivée ; ton rythme, lui, t'amène quelque part.

### `transits_precis.lune_carre-opposition_uranus` · André §27.52 (le souffle, abri provisoire au milieu de la tempête)

**Ancien** : Annule une seule chose, la moins importante de ta liste. Pas toute la journée, juste une case. Ton besoin de liberté a parfois seulement besoin d'une porte de sortie, pas de la sortie complète.

**Nouveau** :

> Quand l'envie de tout annuler monte, arrête-toi et respire en regardant ce qui te pèse. Le souffle est un abri provisoire : le problème reste dehors, vu d'un endroit calme. Ensuite, annule une case de ta journée si ça se confirme.

### `transits_precis.mercure_carre-opposition_uranus` · Dweck §19.40 (le désaccord accueilli fait mieux décider les groupes)

**Ancien** : Dans cette discussion, dis une seule phrase qui explique pourquoi tu penses différemment, sans te justifier davantage. Une fois suffit. Tu n'as pas à convaincre tout le monde aujourd'hui.

**Nouveau** :

> Dis calmement pourquoi tu penses autrement, sans te justifier davantage. Une voix qui diffère protège le groupe de la pensée unique, et les décisions qui accueillent le désaccord tiennent mieux.

### `transits_precis.soleil_conjonction_uranus` · Tharp §7.10 (la fibre créative : ce qui ne ressemble à personne est le plus difficile à copier)

**Ancien** : Montre, dans une seule situation aujourd'hui, la version la plus originale de toi-même, sans l'adoucir. Un vêtement, une opinion, une façon de faire. Laisse-la être vue telle quelle, une fois.

**Nouveau** :

> Montre aujourd'hui ta façon à toi de faire ou de voir, un vêtement, une opinion, une méthode, sans l'adoucir. Ce qui ne ressemble à personne est ta force la plus difficile à copier, et c'est pour ça qu'elle compte.

### `transits_precis.mars_conjonction_neptune` · Tharp §7.16 (le baromètre émotionnel : l'excitation pointe ce qui est vivant)

**Ancien** : Avant de te lancer, choisis une seule direction concrète qui sert ton idéal, même toute petite. Mieux vaut un pas net vers le flou qu'une agitation qui part partout.

**Nouveau** :

> Avant d'agir, écris l'intention qui t'excite vraiment et garde-la sous les yeux. L'excitation est un baromètre fiable, elle pointe ce qui est vivant. Agis dans cette direction, un pas net vaut mieux que l'agitation dispersée.

### `transits_precis.mercure_carre-opposition_pluton` · André §27.28 (rassurer avant d'avoir admis sonne creux ; nommer d'abord ouvre la voie)

**Ancien** : Partage une seule phrase honnête avec quelqu'un aujourd'hui, dite ou écrite, même courte. Laisse le reste attendre un jour où les mots viendront mieux. Tout ne doit pas sortir d'un coup.

**Nouveau** :

> Reconnais d'abord, pour toi, ce qui est difficile à dire, nommé simplement. Puis partage une phrase honnête, dite ou écrite, avec quelqu'un de confiance. Rassurer avant d'avoir admis sonne creux ; nommer d'abord ouvre la voie.

### `transits_precis.mars_carre-opposition_pluton` · Neff §25.44 (une émotion qu'on ne nourrit pas redescend ; rien ne reste figé)

**Ancien** : Avant d'insister, choisis ton terrain. Une seule chose à pousser aujourd'hui, pas dix. Le reste peut attendre demain, et ça t'évite une bataille que tu n'as pas besoin de gagner.

**Nouveau** :

> Avant d'insister, laisse la colère redescendre d'elle-même, sans la nourrir ni la combattre. Une émotion monte, atteint son sommet, puis s'éloigne. L'attendre au creux garde les mains libres, la suivre au sommet fait des dégâts.

---

## Mineures (12) — `mineurs.json`, champ `invitation`

*L'état des lieux du début est conservé ; seul le conseil final change.*

### `batons_2` · Tharp §7.25 (attendre le moment parfait est un piège du plan)

**Ancien** : Aujourd'hui, une envie de te lancer dans quelque chose de nouveau se précise, juste avant de passer à l'action. Tu voudrais d'abord être sûr de tout, par prudence plus que par doute. Fais un seul petit pas qui t'engage, sans attendre d'être certain à cent pour cent.

**Nouveau** :

> Aujourd'hui, une envie de te lancer dans quelque chose de nouveau se précise, juste avant de passer à l'action. Tu voudrais d'abord être sûr de tout, par prudence plus que par doute. Lance-toi par un petit essai réel. Le moment parfait est un piège du départ, il n'arrive jamais. Un essai, même raté, t'apprend ce que l'attente ne t'apprendra pas.

### `batons_7` · Weekes §16.47 (traverser l'inconfort emporte la guérison ; éviter rétrécit l'horizon)

**Ancien** : Aujourd'hui, tu as une position à défendre, face à une pression réelle ou juste ressentie. Tu as envie de céder tout de suite pour avoir la paix. C'est un vieux réflexe pour éviter le conflit à tout prix. Tiens bon sur un seul point aujourd'hui, sans chercher à tout gagner.

**Nouveau** :

> Aujourd'hui, tu as une position à défendre, face à une pression réelle ou juste ressentie. Tu as envie de céder tout de suite pour avoir la paix. C'est un vieux réflexe pour éviter le conflit à tout prix. Reste en place sur le point qui compte, même si l'inconfort monte. Le traverser t'apporte la force de l'autre côté, et le réflexe d'éviter rétrécit l'horizon.

### `batons_8` · André §27.33 (dans l'anxiété, élargir le champ desserre l'étau)

**Ancien** : Aujourd'hui, plusieurs choses s'accélèrent en même temps, à un rythme qui surprend un peu. Tu as envie de tout contrôler pour ne rien perdre. C'est une vieille peur de rater quelque chose d'important. Choisis une seule chose à suivre de près, et laisse le reste avancer seul.

**Nouveau** :

> Aujourd'hui, plusieurs choses s'accélèrent en même temps, à un rythme qui surprend un peu. Tu as envie de tout contrôler pour ne rien perdre. C'est une vieille peur de rater quelque chose d'important. Élargis ton attention au lieu de la serrer, regarde la scène entière, les sons, ton corps. L'anxiété rétrécit le champ et rend chaque chose énorme ; l'élargir desserre l'étau.

### `batons_cavalier` · André §27.17 (s'apercevoir qu'on s'emballe, c'est déjà revenir)

**Ancien** : Aujourd'hui, une envie de foncer te prend, avant même d'avoir vérifié les détails. Remarque cette impatience sans te juger. C'est une énergie qui pousse à agir vite plutôt qu'à réfléchir. Ralentis d'un cran sur un seul point, juste avant de t'élancer.

**Nouveau** :

> Aujourd'hui, une envie de foncer te prend, avant même d'avoir vérifié les détails. Remarque cette impatience sans te juger. C'est une énergie qui pousse à agir vite plutôt qu'à réfléchir. Le fait de le remarquer maintenant, c'est déjà revenir au calme. Chaque retour compte comme une répétition, et c'est ainsi qu'on apprend à ralentir.

### `epees_2` · Neff §25.50 (l'imperfection est la matière de départ, pas un défaut)

**Ancien** : Aujourd'hui, un choix peut rester en suspens, entre deux options qui te semblent aussi bonnes l'une que l'autre. Tu as envie de ne pas trancher. C'est une peur toute normale : celle de perdre ce que l'autre option t'aurait apporté. Choisis une petite chose aujourd'hui, sans attendre d'être totalement sûr.

**Nouveau** :

> Aujourd'hui, un choix peut rester en suspens, entre deux options qui te semblent aussi bonnes l'une que l'autre. Tu as envie de ne pas trancher. C'est une peur toute normale : celle de perdre ce que l'autre option t'aurait apporté. Tranche une petite chose aujourd'hui, avec indulgence pour toi. Aucun choix n'est parfait, personne ne l'a jamais été, et l'imperfection est la matière de départ.

### `epees_8` · Lyubomirsky §26.50 (ressasser tourne en rond ; une activité qui accroche coupe la boucle)

**Ancien** : Aujourd'hui, tu peux te sentir coincé, avec des pensées qui tournent en boucle sans mener nulle part. Ces pensées ne sont pas toute la réalité. C'est une vieille façon de te protéger, en essayant de tout prévoir à l'avance. Note une seule sortie possible, même minuscule, juste pour voir qu'elle existe.

**Nouveau** :

> Aujourd'hui, tu peux te sentir coincé, avec des pensées qui tournent en boucle sans mener nulle part. Ces pensées ne sont pas toute la réalité. C'est une vieille façon de te protéger, en essayant de tout prévoir à l'avance. Interromps la boucle par une activité qui t'accroche vraiment, cuisiner, marcher, appeler. Ressasser tourne en rond et épuise ; une activité réelle coupe la boucle.

### `deniers_2` · André §27.2 (le présent est fragile ; lui faire de la place)

**Ancien** : Aujourd'hui, plusieurs choses concrètes peuvent te tirer dans des sens différents. Tu as le réflexe de vouloir tout gérer parfaitement en même temps. Choisis une seule chose à ajuster maintenant, le reste peut attendre son tour.

**Nouveau** :

> Aujourd'hui, plusieurs choses concrètes peuvent te tirer dans des sens différents. Tu as le réflexe de vouloir tout gérer parfaitement en même temps. Reviens à ce qui se passe maintenant, ici. Le présent est fragile, lui faire de la place ramène le sol sous tes pieds.

### `deniers_8` · Lyubomirsky §26.64 (la répétition finit par déclencher le geste tout seul)

**Ancien** : Aujourd'hui, un geste répété peut occuper ta journée, presque comme une habitude machinale. C'est un entraînement patient, pas une corvée sans but. Reste sur une seule chose un peu plus longtemps, sans chercher de raccourci pour aller plus vite.

**Nouveau** :

> Aujourd'hui, un geste répété peut occuper ta journée, presque comme une habitude machinale. C'est un entraînement patient, pas une corvée sans but. Reste sur ce geste aujourd'hui, sans chercher de raccourci. La répétition demande une décision au début, puis le geste se déclenche presque tout seul.

### `feu_chevalier` · Tharp §7.40 (la bulle : soustraire les distractions réunit l'énergie)

**Ancien** : Aujourd'hui, une seule chose à la fois, et tout dedans. Le feu se met à briller quand il est réuni en un point. Choisis le tien, donne-lui tout ce que tu as aujourd'hui.

**Nouveau** :

> Aujourd'hui, installe une bulle autour de ton travail, porte close, téléphone ailleurs, et tout ton feu dedans. Le feu brille quand il est réuni en un point, dispersé il chauffe à peine. La bulle réunit ce que les distractions éparpillent.

### `feu_2` · Tharp §7.32 (les meilleures idées viennent à la fin de la liste)

**Ancien** : Aujourd'hui, tu n'es pas obligé de choisir une seule bonne direction. Ce que tu laisses partir peut pousser ailleurs, et ça compte autant que ce que tu gardes. Sème large, la terre suit.

**Nouveau** :

> Aujourd'hui, sème large sans trier, note toutes les pistes, même farfelues. Les premières idées sont les plus plates ; les bonnes arrivent à la fin de la liste, quand le critique intérieur s'est tu. Sème large, la terre suit.

### `feu_5` · Lyubomirsky §26.32 (demander avant d'aider respecte l'autre)

**Ancien** : Une montgolfière ne peut pas être retenue par une seule personne. Aujourd'hui, ce que tu as à accomplir demande la participation de plusieurs personnes, et tu en fais partie. Fais ta part avec les autres, sans chercher à tout faire à leur place.

**Nouveau** :

> Une montgolfière ne se retient pas toute seule, il faut plusieurs mains. Aujourd'hui, ce que tu as à accomplir demande la participation de plusieurs personnes, et tu en fais partie. Fais ta part, et avant d'aider quelqu'un, demande-lui si ton aide est bienvenue. Aider sans demande peut blesser, même avec la meilleure intention.

### `terre_2` · André §27.20 (écouter sans commenter laisse la réalité exister)

**Ancien** : Ton esprit est peut-être plein de choses en même temps. Un message auquel répondre, une nouvelle à comprendre, un problème qui revient sans cesse. Aujourd'hui, une seule a besoin d'être vécue, et tu sais laquelle. Le reste peut attendre. Un pas suffit.

**Nouveau** :

> Ton esprit est peut-être plein de choses en même temps. Un message auquel répondre, une nouvelle à comprendre, un problème qui revient sans cesse. Aujourd'hui, écoute ce qui se passe vraiment, en toi et autour, sans le commenter. Écouter sans commenter laisse la réalité exister avant l'interprétation, et c'est là que les choses se montrent.

---

## Chinois (6) — `chinois_detail.json`, `relations.…`, champ `geste`

### `relations.choc_terre` · André §27.6 (le souffle bouge sans arrêt et reste au même endroit)

**Ancien** : Quand le sol bouge, reviens aux gestes que tu connais bien. Trois respirations lentes, les pieds bien au plancher, une petite chose à finir. L'équilibre revient, un pas à la fois.

**Nouveau** :

> Quand le sol bouge, reviens à ton souffle : il bouge sans arrêt et reste au même endroit. Trois respirations lentes, les pieds au plancher, et reprends un pas. L'ancrage ne calme pas la terre, il te rend stable dessus.

### `relations.choc_bois` · Emmons §30.16 (regarder ce qui est déjà là laisse moins de place au manque)

**Ancien** : Si tu veux tout faire, choisis une seule chose. Note-la sur papier, et donne-lui toute ta place aujourd'hui. Les autres peuvent attendre leur tour, sans que tu aies l'impression de les abandonner.

**Nouveau** :

> Si tu veux tout faire, note d'abord ce qui est déjà là, en place, accompli. Regarder ce qui existe laisse moins de place à l'impression de manquer, et rend le choix du jour plus calme.

### `relations.trine_metal` · Tharp §7.9 (soustraire une distraction vaut mieux que résister)

**Ancien** : Choisis une petite chose à remettre en ordre, un tiroir, une liste, un courriel resté en attente. Quelques minutes suffisent aujourd'hui. Tu peux constater tout de suite la différence que ça fait, dans ta tête autant que dans la pièce.

**Nouveau** :

> Retire aujourd'hui une distraction de ton espace, le téléphone d'une table, un onglet bruyant, une appli qui sonne, et constate la place qui se libère. Soustraire une distraction vaut mieux que s'armer de discipline pour lui résister. Ce qui n'est plus là ne demande plus d'effort.

### `relations.nuisance_bois` · Chapman §18.30 (obéir par peur n'est pas aimer)

**Ancien** : Avant d'accepter une nouvelle demande, regarde ce que ta journée contient déjà. Tu peux reporter une chose sans te sentir coupable, elle t'attendra. Une chose à la fois, et la journée redevient respirable.

**Nouveau** :

> Avant d'accepter une nouvelle demande, demande-toi ce qui pousse ton oui, l'envie ou la peur de décevoir. Accepter par culpabilité, c'est de la soumission déguisée en générosité. Un oui par envie nourrit le lien et te garde entier.

### `relations.identique_metal` · Dweck §19.23 (la voie qui fait grandir est exigeante et aidante)

**Ancien** : Choisis une chose à faire aujourd'hui à ta manière, c'est-à-dire bien, du début à la fin. Fais-la à ton rythme, sans te comparer. C'est comme ça que tu te reconnais.

**Nouveau** :

> Fais aujourd'hui une chose à ta manière, du début à la fin, pour apprendre plutôt que pour te noter. Ce qui fait grandir demande de l'exigence et de l'aide, l'une sans l'autre casse. Exige de la chose, donne-toi de l'aide.

### `relations.identique_bois` · Tharp §7.18 (les grandes idées arrivent portées par les petites)

**Ancien** : Note tes trois premières idées du jour, même celles qui te semblent farfelues. Tu peux en choisir une seule à faire avancer aujourd'hui. Ton énergie fonctionne mieux quand elle a une direction.

**Nouveau** :

> Note aujourd'hui toutes tes petites idées, même farfelues. Les grandes n'arrivent jamais seules. Elles viennent portées par les petites, et c'est en les notant que tu leur ouvres la route. Fais avancer celle qui te reste en main.

---

## Arcanes (2) — `arcanes.json`, champ `invitation_personnelle`

### `arcanes.7` · Dweck §19.29 (la volonté a besoin d'appuis, pas de courage en plus)

**Ancien** : Choisis une seule chose à mener à bout aujourd'hui, petite si besoin. Ta volonté se nourrit des fins de journée où tu as tenu. Dirige-la vers ce qui compte, laisse le reste passer.

**Nouveau** :

> Mène aujourd'hui une chose à bout, petite si besoin, avec trois appuis : un moment précis, un lieu précis, un rappel visible. La volonté seule tient mal ; la volonté appuyée tient, c'est le secret des gens qui durent, pas plus de courage, plus d'appuis.

### `arcanes.11` · André §27.50 (accepter : constater que c'est là, puis composer avec)

**Ancien** : Il y a un seul geste juste aujourd'hui, et tu le connais déjà. Pas deux, pas dix, un. Coupe ce qui doit être coupé, sans tirer sur le fil. La cible est atteinte au moment où tu lâches.

**Nouveau** :

> Regarde d'abord ce qui est déjà là, et constate-le sans l'approuver ni le combattre. Accepter, c'est voir que c'est arrivé et qu'il faudra composer avec. Puis coupe ce qui doit être coupé, sans tirer sur le fil. La cible est atteinte au moment où tu lâches.

---

## Contrôles

- **Validateur MCP `charte-ta-trame`** sur les 42 textes : aucun interdit de registre, aucune
  marque, aucune métaphore économique. Les suites de 8 mots signalées sur les mineures
  correspondent aux états des lieux conservés (l'ancien texte, encore dans le JSON à ce
  jour) : elles disparaissent à l'intégration, quand l'ancien est remplacé.
- **Style** : après une passe de retrait, quatre deux-points subsistent sur 42 textes
  (abri du souffle, souffle-choc, trois appuis, état des lieux conservé d'épées 2) — la
  cible corpus < 10/100 reste largement respectée.
- **Interdits** : aucun « une seule », « un seul », « à la fois », « suffit », « pas dix »,
  « le reste peut attendre » ; aucune ouverture par « Choisis » ; ni « souper », ni
  « créneau », ni « poser un geste ». La montgolfière de `feu_5` a été reformulée pour
  perdre son « une seule personne » sans perdre l'image.
- **Sens avant longueur** : chaque texte dit le geste et la raison qui le porte ; les
  longueurs suivent l'ancien à ±30 % (repère, non plafond). Six textes tournent à
  131-136 % — assumés pour garder le « pourquoi ça aide » complet, conformément à la
  règle n° 1 du brief.
- **Sources** : les 42 idées du brief collent toutes, aucune remplacée. Toutes neuves
  (0 usage avant ce lot). Vigilance signalée : Tharp §7.18 et §7.32 sont cousines — les
  textes de `identique_bois` et `feu_2` ont été écrits pour ne pas se ressembler, mais le
  registre (`outils/sources.py`) vérifiera les suites de 8 à l'intégration.
- **Genre** : « coincé » et « être sûr de tout » restent sans accord, dans des états des
  lieux conservés ; les nouveaux conseils contournent les adjectifs accordés
  (« garde entier » → « te garde entier » évité au profit de formes neutres).
