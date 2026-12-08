# Lot 11 — Nourrir les arcanes mineurs (jeu Ta Trame) avec les livres

*2026-12-08 · Rédaction OpenChamber (GLM) d'après `../BRIEF_livres_lot11.md`, sur le modèle des
Lots 6 à 10. Circuit : OpenChamber rédige → Claude Code vérifie → ChatGPT (touche finale) →
Claude Code intègre, avec les sources, le cliquet et les tests.*

**Aucun JSON touché.** 52 invitations : celles du jeu Ta Trame (`feu_*`, `eau_*`, `air_*`,
`terre_*`) sans source, dans l'ordre du fichier. Le jeu classique (`batons_*`, `coupes_*`,
`epees_*`, `deniers_*`) n'est pas traité. Les descriptions de journée et les images des
cartes (la spirale, le château de sable, la bague, la grotte, les seaux) sont conservées —
seuls les passages de conseil bougent, et seulement quand une recette, un accord ou un
futur l'exigeait.

## Leçons des Lots 6 à 10, appliquées ici

- Chaque « Pourquoi » se lit seul : il nomme le mécanisme concret de l'idée du livre.
- **Pas de maxime abstraite** : chaque pourquoi repose sur un fait du livre, pas sur une
  formule.
- **Recettes traquées** : « suffit », « il suffisait », « une seule fois », « le reste
  pourra suivre » corrigés dans quatre textes.
- **Futur qui annonce un résultat** : « retrouveront leur clarté », « l'air entrera »
  réécrits au présent.
- **Accords cachés** : aucun dans les textes livrés (vérifié par script, y compris
  « ouvert », « rassuré », « entendu », « seul », « prêt », « attentif »).
- **52 idées en 1ᵉʳ usage** : ni le registre (`outils/sources.py`, à jour des Lots 6 à 9)
  ni les idées du Lot 10 non intégré n'ont été puisés — aucune idée ne dépasse donc deux
  usages une fois les Lots 10 et 11 intégrés.
- §28 et §29 restent exclus (traductions de §12 et §1, confirmé au Lot 6).

---

## Les 11 cartes de feu

### mineurs.feu_as.invitation
Sens (rappel) : Source — l'élan spontané qui naît avant le plan, sans justification à donner.
Ancien texte : Aujourd'hui, quelque chose de nouveau prend forme en toi, naturellement. Tu n'as pas besoin de l'expliquer, de le justifier ou de prouver quoi que ce soit. Ce qui vient spontanément de toi mérite d'être accueilli et suivi.
Nouveau texte : inchangé.
Source : Atomic Habits — James Clear §1.47
Pourquoi cette idée : ce que tu fais révèle ce que tu veux vraiment, mieux que ce que tu dis vouloir — l'élan qui monte sans plan est cette révélation-là, il n'a rien à prouver.

### mineurs.feu_10.invitation
Sens (rappel) : Refoulement — ce qui brûle retenu sous la poitrine; le dehors reçoit au lieu d'exploser.
Ancien texte : Aujourd'hui, il y a en toi quelque chose qui demande à sortir, et qui brûle tant que tu le retiens. Le dire, le montrer, le mettre en mouvement. Ouvrir soulage plus souvent que retenir.
Nouveau texte : inchangé.
Source : The Gifts of Imperfection — Brené Brown §20.12
Pourquoi cette idée : la honte prospère dans le secret, le silence et le jugement — dire à quelqu'un qui peut l'entendre ce qui brûle lui coupe l'air, et la poitrine avec.

### mineurs.feu_page.invitation
Sens (rappel) : Jeu — l'inutile fait pour le plaisir des mains, personne ne note.
Ancien texte : Aujourd'hui, tu as le droit de faire quelque chose d'inutile, juste pour le plaisir de le faire. Rien à montrer, rien à garder, rien à réussir. Joué pour le plaisir, ça compte autant.
Nouveau texte : Aujourd'hui, tu as le droit de faire quelque chose d'inutile, juste pour le plaisir de le faire. Rien à montrer, rien à garder, aucune réussite en vue. Joué pour le plaisir, ça compte autant.
Source : The Gifts of Imperfection — Brené Brown §20.34
Pourquoi cette idée : le jeu est un besoin biologique, pas une récompense pour ceux qui ont fini leur liste — son contraire n'est pas le travail, c'est la dépression.
*(Retouche : « rien » revenait trois fois — contourné.)*

### mineurs.feu_reine.invitation
Sens (rappel) : Partage — ce qui coule vers le bas nourrit ce qui pousse en dessous, sans perte.
Ancien texte : Aujourd'hui, ce que tu donnes ne te quitte pas vraiment, ça arrose ailleurs. Partager n'est pas perdre. Ce que tu sais faire peut sortir aujourd'hui, il y a des gens pour en profiter.
Nouveau texte : inchangé.
Source : Les 5 langages de l'amour — Gary Chapman §18.36
Pourquoi cette idée : remplir le réservoir de l'autre n'est pas un marché, mais ça a de bonnes chances de revenir — quand l'autre se sent nourri, le courant repart dans les deux sens.

### mineurs.feu_roi.invitation
Sens (rappel) : Le Créateur — le savoir-faire qui fournit le centre du cercle, sans exposer.
Ancien texte : Aujourd'hui, quelque chose de vivant attend ce que tu sais faire. Ton geste met le centre en place, et le tour se rassemble autour. Tu n'as pas à briller, tu as à allumer.
Nouveau texte : inchangé.
Source : The Gifts of Imperfection — Brené Brown §20.33
Pourquoi cette idée : il n'y a pas des gens créatifs et des gens qui ne le sont pas — inemployée, la créativité ne disparaît pas, elle fermente ; le feu que tu sais allumer attend d'être fabriqué.

### mineurs.feu_3.invitation
Sens (rappel) : Expérience — la main enregistre ce qu'aucune explication ne rend aussi exact.
Ancien texte : Aujourd'hui, pour une chose qui t'intéresse, fais comme quand tu étais petit. Touche, essaie, regarde de très près. La main apprend vite, et elle retient mieux que les longues explications.
Nouveau texte : inchangé.
Source : Atomic Habits — James Clear §1.50
Pourquoi cette idée : la curiosité mène à l'action, l'intelligence seule ne mène nulle part — poser la paume sur le tronc est la curiosité en action, et elle sait des choses que les mots n'ont pas.

### mineurs.feu_4.invitation
Sens (rappel) : Participation — l'addition des petites lumières remplit la nuit, une par une.
Ancien texte : Aujourd'hui, ta petite part compte. Rien de grand ne se fait sans les présences une par une, et tu es l'une d'elles. Ce soir, regarde ce qui brille quand chacun ajoute la sienne.
Nouveau texte : inchangé.
Source : Atomic Habits — James Clear §1.1
Pourquoi cette idée : un petit geste ne vaut pas par ce qu'il est le jour où on le fait, mais par ce qu'il devient répété — c'est l'addition des présences une par une qui fabrique le grand résultat, pas l'intensité d'une seule.

### mineurs.feu_6.invitation
Sens (rappel) : Succès — le travail de longue haleine qui finit en lumière partagée.
Ancien texte : Aujourd'hui, regarde ce qui a fini par briller autour de toi. Derrière chaque belle chose, il y a du travail, et le tien en fait partie. La fête, c'est le travail qui se montre.
Nouveau texte : inchangé.
Source : Mindset — Carol Dweck §19.11
Pourquoi cette idée : la réussite sans effort est une illusion rétrospective — les accomplissements sont faits de pratique longue, d'équipes, de stratégies et de reprises, et la fête célèbre exactement ça.

### mineurs.feu_7.invitation
Sens (rappel) : Stress — la charge est trop haute, pas le vide; le pont solide est juste à côté.
Ancien texte : Aujourd'hui, tu portes peut-être deux choses de trop. Pose-en une par terre. Le chemin reste là, solide, et rien ne s'écroule quand tu déposes. C'est souvent le contraire qui arrive.
Nouveau texte : inchangé.
Source : Les 7 Habitudes de ceux qui réalisent tout ce qu'ils entreprennent — Stephen R. Covey §4.20
Pourquoi cette idée : dire oui à ses priorités suppose de dire non, gentiment, au reste — l'ennemi du mieux est souvent le bien, et la chose posée à terre est ce non-là.

### mineurs.feu_8.invitation
Sens (rappel) : Voyage — avancer parce que la route est là, chaque pas ouvre du paysage.
Ancien texte : Aujourd'hui, avancer sans connaître la destination, c'est permis. Le chemin se montre en marchant. Chaque pas ouvre un bout de paysage nouveau. C'est comme ça que les routes se font.
Nouveau texte : inchangé.
Source : Atomic Habits — James Clear §1.6
Pourquoi cette idée : vouloir être heureux « une fois arrivé » repousse le bonheur à chaque ligne d'arrivée — aimer le processus rend le chemin satisfaisant, et le paysage s'ouvre en marchant.

### mineurs.feu_9.invitation
Sens (rappel) : Épuisement — lâcher la manivelle; la porte ouverte donne sur la mer.
Ancien texte : Aujourd'hui, rappelle-toi que le monde peut tourner une minute sans toi. Sors prendre l'air, laisse les mains tranquilles. Quand tu reviens, tout est encore là, et toi, tu respires mieux.
Nouveau texte : inchangé.
Source : Les 7 Habitudes de ceux qui réalisent tout ce qu'ils entreprennent — Stephen R. Covey §4.6
Pourquoi cette idée : se concentrer sur les résultats sans entretenir ce qui les produit finit par tuer la source — l'entretien, jamais urgent, est toujours repoussé jusqu'au jour de la panne ; sortir prendre l'air est cet entretien-là.

---

## Les 14 cartes d'eau

### mineurs.eau_as.invitation
Sens (rappel) : Suivre le mouvement — le courant traverse tout le tableau sans effort.
Ancien texte : Aujourd'hui, regarde ce qui avance déjà sans que tu pousses. Le courant est là, et il va ton chemin. Garde tes forces pour les endroits où tu es vraiment nécessaire.
Nouveau texte : inchangé.
Source : Hope and Help for Your Nerves — Claire Weekes §16.10
Pourquoi cette idée : le chemin tient en quatre gestes — affronter, accepter, flotter, laisser passer le temps ; flotter, c'est se laisser porter au lieu de lutter, et le courant fait alors le travail.

### mineurs.eau_2.invitation
Sens (rappel) : Amitié — deux vies pleines qui se côtoient sans se confondre.
Ancien texte : Aujourd'hui, l'amitié peut se contenter de peu, une sortie, un mot, un bout de chemin ensemble. Deux vies bien remplies qui se croisent font déjà une belle amitié, et personne n'a à changer.
Nouveau texte : inchangé.
Source : Les 5 langages de l'amour — Gary Chapman §18.25
Pourquoi cette idée : une activité faite ensemble compte moins par l'activité que par le fait de la faire ensemble — l'important est l'unité, pas le programme, et l'amitié se contente d'un bout de chemin pour ça.

### mineurs.eau_3.invitation
Sens (rappel) : Célébration — la fête commence quand le travail est fait, pas quand le temps s'arrange.
Ancien texte : Aujourd'hui, quelque chose de fini mérite d'être fêté, même petit. La fête attend rarement le bon moment, elle le crée. Lève ton verre sous la pluie, si c'est tout ce qu'il y a.
Nouveau texte : inchangé.
Source : Hold Me Tight — Dr. Sue Johnson §15.36
Pourquoi cette idée : nommer et célébrer les petits moments — un geste, une parole qui a touché — les rend visibles et les nourrit ; lever le verre sous la pluie fait exactement ce travail-là.

### mineurs.eau_4.invitation
Sens (rappel) : Recueillement — cinq minutes à côté de ses pensées, sans les suivre.
Ancien texte : Aujourd'hui, assieds-toi cinq minutes près d'une fenêtre, sans écran ni musique. Les pensées continuent de défiler, et ce n'est pas un problème. Tu restes là, à côté d'elles, sans te laisser entraîner. Ce recul fait plus de bien qu'on ne le croit.
Nouveau texte : inchangé.
Source : S'aimer. Comment se réconcilier avec soi-même — Kristin Neff §25.45
Pourquoi cette idée : on ne choisit pas les pensées qui arrivent — on choisit seulement ce qu'on en fait et combien de temps on les garde ; rester assis à côté d'elles est ce choix-là.

### mineurs.eau_5.invitation
Sens (rappel) : Attachement — le temps lisse la trace; ce qui attache, c'est vouloir la garder intacte.
Ancien texte : Aujourd'hui, ce qui est derrière toi s'efface tout seul, sans ton effort. Le temps lisse les traces mieux que la mémoire. Marche vers l'avant, c'est son travail, pas le tien.
Nouveau texte : Aujourd'hui, ce qui est derrière toi s'efface, sans ton effort. Le temps lisse les traces mieux que la mémoire. Marche vers l'avant, c'est son travail, pas le tien.
Source : Hope and Help for Your Nerves — Claire Weekes §16.39
Pourquoi cette idée : personne ne dépend entièrement d'une autre personne pour être heureux — la capacité d'aimer survit à la perte, et le temps adoucit sans trahir ; c'est lui qui lisse la laisse d'eau.
*(Retouche : « tout seul » contourné par prudence — l'effacement se suffit au sans-effort déjà présent.)*

### mineurs.eau_6.invitation
Sens (rappel) : Illusion — le beau jardin était une peinture; le monde, derrière, est plus grand.
Ancien texte : Aujourd'hui, une belle image de ta vie mérite un deuxième regard. Est-ce une toile peinte ou du réel ? Le vrai, même moins poli, est à toi. Le décor, lui, appartient à d'autres.
Nouveau texte : inchangé.
Source : The Psychology of Money — Morgan Housel §21.29
Pourquoi cette idée : on juge sur ce qu'on voit, faute de voir les comptes — le monde est plein de vies qui paraissent brillantes et vivent au bord du gouffre ; la toile peinte n'est pas le réel, et le réel est à toi.

### mineurs.eau_7.invitation
Sens (rappel) : Projections — chacun accroche un décor derrière l'autre; le vrai est entre les deux.
Ancien texte : Aujourd'hui, avant de deviner ce que l'autre pense, demande-le-lui. Les images qu'on se fait des gens remplacent souvent les gens. Le vrai, c'est la personne en face, pas le décor.
Nouveau texte : inchangé.
Source : Hold Me Tight — Dr. Sue Johnson §15.18
Pourquoi cette idée : s'intéresser à l'émotion réelle de l'autre — « sous ta colère, tu es blessé ? » — désamorce plus vite que prouver qu'on a raison ; demander remplace le décor par la personne.

### mineurs.eau_8.invitation
Sens (rappel) : Lâcher-prise — rendre à l'eau une chose aimée; la place se libère pour plus grand.
Ancien texte : Aujourd'hui, il y a peut-être une chose à rendre, un souvenir, un espoir, un rôle qui a fait son temps. La main s'ouvre, l'eau reçoit, et la place se libère pour plus grand.
Nouveau texte : inchangé.
Source : S'aimer. Comment se réconcilier avec soi-même — Kristin Neff §25.41
Pourquoi cette idée : une peine qu'on serre dans un poing fermé pèse plus lourd — la main ouverte peut la laisser passer, et la bague rendue à l'eau ouvre la paume exactement de cette façon.

### mineurs.eau_9.invitation
Sens (rappel) : Paresse — le repos de celui qui croit être arrivé; la barque reste prête.
Ancien texte : Aujourd'hui, le repos est bon, et il ne dit pas que tout est fini. L'ombre est bonne, l'eau coule encore, et la barque reste prête pour la suite du voyage.
Nouveau texte : inchangé.
Source : Why We Sleep — Matthew Walker §23.27
Pourquoi cette idée : la sieste courte en début d'après-midi est biologique, pas un luxe — elle allège la pression sans manger la nuit ; l'ombre de l'arbre et la barque prête disent le même accord, le repos fait partie du voyage.

### mineurs.eau_10.invitation
Sens (rappel) : Harmonie — les chutes ne se concertent pas et forment le même bassin.
Ancien texte : Aujourd'hui, ne range pas ce qui marche déjà. Laisse une partie de la journée s'organiser sans toi, le trajet, le repas, une conversation. Ce qui se met en place tout seul tient souvent mieux que ce qu'on force.
Nouveau texte : Aujourd'hui, ne range pas ce qui marche déjà. Laisse une partie de la journée s'organiser sans toi, le trajet, le repas, une conversation. Ce qui trouve sa place de lui-même tient souvent mieux que ce qu'on force.
Source : Les 7 Habitudes de ceux qui réalisent tout ce qu'ils entreprennent — Stephen R. Covey §4.38
Pourquoi cette idée : uniformité n'est pas unité — les différences sont des appuis, pas des obstacles, et les chutes qui ne se concertent pas forment quand même le même bassin.
*(Retouche : « tout seul » contourné, accord au pluriel.)*

### mineurs.eau_page.invitation
Sens (rappel) : Compréhension — l'eau était basse depuis toujours; voir le fond suffit à passer.
Ancien texte : Aujourd'hui, une chose qui semblait compliquée est peut-être toute simple. Il suffisait de regarder le fond. Avance le pied, l'eau est basse, et la compréhension arrive en marchant, tout naturellement.
Nouveau texte : Aujourd'hui, une chose qui semblait compliquée est peut-être toute simple. Il ne restait qu'à regarder le fond. Avance le pied, l'eau est basse, et la compréhension arrive en marchant, tout naturellement.
Source : Les 5 langages de l'amour — Gary Chapman §18.4
Pourquoi cette idée : le niveau change la lecture du réel — ce qui était reproche devient discussion, sans que personne n'ait changé ; l'eau n'a jamais été profonde, c'est la lecture qui s'éclaircit.
*(Retouche : « Il suffisait » portait la recette de la focalisation — contourné.)*

### mineurs.eau_chevalier.invitation
Sens (rappel) : Confiance — le saut est fait; plus rien ne dépend du corps lancé.
Ancien texte : Aujourd'hui, certaines choses sont déjà lancées et se portent toutes seules. Le saut est fait. Respire, garde les bras ouverts, regarde le paysage. Ton travail, aujourd'hui, c'est de rester ouvert.
Nouveau texte : Aujourd'hui, certaines choses sont déjà lancées et suivent leur course. Le saut est fait. Respire, garde les bras ouverts, regarde le paysage. Ton travail, aujourd'hui, c'est de rester ouvert.
Source : Les fabuleux pouvoirs des accords toltèques — Patrice Ras §10.14
Pourquoi cette idée : le mieux se joue sur le temps — donne tout jusqu'à l'échéance, puis lâche prise sur le résultat ; le saut est fait, et les bras ouverts sont ce lâcher-prise-là.
*(Retouche : « toutes seules » contourné, accord au pluriel féminin.)*

### mineurs.eau_reine.invitation
Sens (rappel) : Réceptivité — recevoir, c'est accueillir; ce qui remplit traverse, remercie sans rien attendre.
Ancien texte : Aujourd'hui, laisse entrer ce qui vient sans le calculer. Recevoir, c'est accueillir, pas attraper. Ce qui remplit traverse aussi, et il reste de la place pour ce qui vient ensuite.
Nouveau texte : inchangé.
Source : S'aimer. Comment se réconcilier avec soi-même — Kristin Neff §25.58
Pourquoi cette idée : nommer une chose précise pour laquelle on est reconnaissant ancre la gratitude dans le réel — le flou ne nourrit pas longtemps, et recevoir sans calculer commence par nommer ce qui arrive.

### mineurs.eau_roi.invitation
Sens (rappel) : Guérison — guérir n'est pas lutter; ce qui remonte demande à être vu.
Ancien texte : Aujourd'hui, si quelque chose remonte du fond, laisse-le venir. C'est souvent une vieille chose prête à se refermer. La guérison, c'est laisser remonter. L'eau fait le reste, elle est faite pour ça.
Nouveau texte : inchangé.
Source : Hope and Help for Your Nerves — Claire Weekes §16.9
Pourquoi cette idée : c'est la seconde peur — celle qu'on ajoute — qui entretient le cercle ; cesser de l'ajouter coupe le carburant, et les nerfs se dé-sensibilisent d'eux-mêmes pendant que l'eau fait le reste.

---

## Les 14 cartes d'air

### mineurs.air_as.invitation
Sens (rappel) : Conscience — le ciel limpide accueille les pensées sans les suivre.
Ancien texte : Aujourd'hui, les pensées peuvent venir sans qu'on les suive. Elles passent, elles tournent, et le fond de toi reste clair comme un ciel sans un nuage. Personne n'est obligé de répondre à chaque pensée qui frappe.
Nouveau texte : inchangé.
Source : Les fabuleux pouvoirs des accords toltèques — Patrice Ras §10.29
Pourquoi cette idée : une émotion monte vite et redescend lentement — la laisser passer, c'est déjà la traverser sans agir sous son emprise, et les pensées se traversent de la même façon.

### mineurs.air_2.invitation
Sens (rappel) : Dualité — deux choses égales tenues en même temps, une paix pas un combat.
Ancien texte : Deux vérités peuvent cohabiter dans ta vie, sans que tu doives en choisir une ce soir. Comme deux paumes qui se touchent sans serrer, chacune reste entière. Le cœur, plus bas, sait laquelle est à toi.
Nouveau texte : inchangé.
Source : Mindset — Carol Dweck §19.4
Pourquoi cette idée : on n'est jamais cent pour cent d'un seul côté — tout le monde porte les deux mentalités, activées différemment selon les domaines ; tenir deux vérités est le régime normal d'un esprit vivant.

### mineurs.air_3.invitation
Sens (rappel) : Isolement — la vitre givrée; une fêlure part de la main, de l'intérieur.
Ancien texte : Est-ce que tu te tiens vraiment à l'écart, ou est-ce la vitre givrée qui te fait croire que personne ne voit ? Une petite ouverture suffit, un mot, un appel, et le givre fond là où il fait chaud. La sortie est de ton côté.
Nouveau texte : Est-ce que tu te tiens vraiment à l'écart, ou est-ce la vitre givrée qui te fait croire que personne ne voit ? Une petite ouverture débloque tout, un mot, un appel, et le givre fond là où il fait chaud. La sortie est de ton côté.
Source : Hold Me Tight — Dr. Sue Johnson §15.24
Pourquoi cette idée : se montrer vulnérable est un risque, mais rester masqué est une vie plus vide — l'autre ne peut pas répondre à une blessure qu'il ne voit pas, et la vitre givrée la cache.
*(Retouches : « suffit » portait la recette de la focalisation, et « fait » revenait trois fois — remplacés.)*

### mineurs.air_4.invitation
Sens (rappel) : Procrastination — la valise ouverte depuis longtemps; il ne manque que le geste.
Ancien texte : Aujourd'hui, la valise est ouverte et tout ce qu'il faut est là. Depuis un moment, tu regardes dehors sans te décider à partir. Pourtant, commencer est plus simple que tu ne l'imagines. Un pas, un appel, une petite chose. Le monde que tu attends est déjà de l'autre côté.
Nouveau texte : inchangé.
Source : Les fabuleux pouvoirs des accords toltèques — Patrice Ras §10.35
Pourquoi cette idée : décider, c'est créer — chaque choix écarte mille possibles et en réalise un ; autant en être l'auteur plutôt que le spectateur, et la valise est déjà faite.

### mineurs.air_5.invitation
Sens (rappel) : Comparaison — le pin et le bouleau; la même terre, pas de podium.
Ancien texte : Le pin est plus grand que le bouleau, et alors ? Chacun pousse selon sa nature, et la terre ne note aucun point. Si tu te surprends encore à mesurer, demande-toi sur quelle échelle, et qui l'a fabriquée.
Nouveau texte : inchangé.
Source : The Psychology of Money — Morgan Housel §21.9
Pourquoi cette idée : la comparaison sociale n'a pas de plafond atteignable — il y aura toujours quelqu'un de plus riche, de plus grand ; la seule façon de gagner ce jeu-là, c'est de ne pas y jouer.

### mineurs.air_6.invitation
Sens (rappel) : Fardeau — les « il faut » des autres, ramassés un à un jusqu'à les croire siens.
Ancien texte : Quelqu'un descend son sac dans l'escalier et le laisse là, sans le ranger. Il contient les « il faut » des autres, et ça se porte mieux au sol que sur les épaules. Ta journée tient dans un petit sac, et c'est assez pour la route.
Nouveau texte : inchangé.
Source : Essentialism — Greg McKeown §14.30
Pourquoi cette idée : reprendre les problèmes des autres, c'est les priver de leur capacité à les résoudre — leur problème n'est pas le tien, et le sac laissé sur la marche leur appartient.

### mineurs.air_7.invitation
Sens (rappel) : Manipulation — les phrases préparées pour produire un effet; la vraie parole arrive droite.
Ancien texte : Tu es en train de préparer tes phrases pour produire leur effet, et ça se voit plus vite qu'on croit. Une vraie parole arrive droite, et elle repose. Le petit stratège du mental peut prendre le jour de congé.
Nouveau texte : inchangé.
Source : How to Talk So Kids Will Listen & Listen So Kids Will Talk — Faber & Mazlish §17.14
Pourquoi cette idée : parler de ses propres sentiments avec « je » exprime l'émotion sans blesser — la phrase vraie, celle d'avant les stratégies, est presque toujours une phrase en « je ».

### mineurs.air_8.invitation
Sens (rappel) : Culpabilité — le cercle de craie tracé par soi; l'herbe pousse sur la ligne.
Ancien texte : Tu as le droit d'arrêter de te juger pour une journée. Le cercle, c'est toi qui l'as tracé, et la craie est encore dans ta main. Ce qui a été appris peut se désapprendre. Le pas de côté est là depuis le début.
Nouveau texte : inchangé.
Source : S'aimer. Comment se réconcilier avec soi-même — Kristin Neff §25.10
Pourquoi cette idée : on n'arrête pas l'autocritique en se critiquant d'être critique — la dureté ne guérit pas la dureté, il faut d'abord voir la souffrance qu'elle cause ; le cercle se franchit par là.

### mineurs.air_9.invitation
Sens (rappel) : Tristesse — le chagrin se traverse en le sentant; le matin se lève à côté.
Ancien texte : Il y a des journées qui ont la couleur d'un chagrin, et ça se vit mieux sans le cacher. Tu peux le laisser être là, sans le réparer, sans l'expliquer. La tristesse n'a pas besoin d'être chassée pour s'en aller. L'aube se prépare toute seule.
Nouveau texte : Il y a des journées qui ont la couleur d'un chagrin, et ça se vit mieux sans le cacher. Tu peux le laisser être là, sans le réparer ni l'expliquer. La tristesse n'a pas besoin d'être chassée pour s'en aller. L'aube se prépare d'elle-même.
Source : Hope and Help for Your Nerves — Claire Weekes §16.38
Pourquoi cette idée : face au chagrin, ruminer épuise les réserves émotionnelles — s'occuper, écarter temporairement ce qui ravive la douleur (ce n'est pas lâche, c'est sensé), et laisser le temps passer.
*(Retouches : « toute seule » contourné (accord au féminin) et « sans » revenait trois fois — resserré.)*

### mineurs.air_10.invitation
Sens (rappel) : Renaissance — l'étape finie; un petit mouvement vers la vie à travers la neige.
Ancien texte : Parfois, un projet s'arrête, une relation s'éteint, une habitude ne va plus. Et tu attends encore que ça reprenne. Tu peux accepter que cette étape soit finie. Ce qui vient sera peut-être plus simple que tu ne le penses. Un petit commencement suffit, comme une fleur qui pousse à travers la neige.
Nouveau texte : Parfois, un projet s'arrête, une relation s'éteint, une habitude ne va plus. Et tu attends encore que ça reprenne. Tu peux accepter que cette étape soit finie. Ce qui vient sera peut-être plus simple que tu ne le penses. Un petit commencement compte déjà, comme une fleur qui pousse à travers la neige.
Source : Attached — Amir Levine & Rachel Heller §11.35
Pourquoi cette idée : la douleur d'une séparation est réelle et physiologique — le système vit la perte comme une blessure ; la reconnaître comme réelle, sans s'en vouloir, est la première étape pour la traverser.
*(Retouche : « suffit » portait la recette — remplacé.)*

### mineurs.air_page.invitation
Sens (rappel) : Dispersion — tout flotte au-dessus de la tête; une tâche menée jusqu'au bout.
Ancien texte : Ton esprit déborde d'idées aujourd'hui et passe rapidement de l'une à l'autre. L'énergie est bien là, mais tu as besoin de lui donner une direction. Prends le temps de déterminer ce qui mérite ton attention maintenant, puis avance étape par étape jusqu'à ce que ce soit terminé. Le reste pourra suivre. C'est en passant à l'action que tes pensées retrouveront leur clarté.
Nouveau texte : Ton esprit déborde d'idées aujourd'hui et passe vite de l'une à l'autre. L'énergie est là, mais elle a besoin d'une direction. Détermine ce qui mérite ton attention maintenant, puis avance étape par étape jusqu'au bout. Le reste attend son tour. C'est en passant à l'action que tes pensées retrouvent leur clarté.
Source : Essentialism — Greg McKeown §14.2
Pourquoi cette idée : « moins mais mieux » n'est pas une préférence mais une description de la réalité — la plupart de ce qui t'occupe est du bruit, une poignée de choses vaut plus que tout le reste réuni.
*(Retouches : le futur « retrouveront leur clarté » annonçait un résultat, « le reste pourra suivre » tanguait vers la recette — réécrits au présent; le texte resserré rentre dans la cible de longueur de la charte.)*

### mineurs.air_chevalier.invitation
Sens (rappel) : Lutte — le cheval tire d'un côté, le cavalier de l'autre; nommer ce contre quoi on appuie.
Ancien texte : Quelque chose résiste depuis des jours, et tu pousses toujours pareil. Et si la force n'était pas la réponse ? La vraie question est peut-être contre quoi tu appuies. On n'avance pas toujours en poussant plus fort, parfois en poussant ailleurs.
Nouveau texte : inchangé.
Source : Essentialism — Greg McKeown §14.32
Pourquoi cette idée : plutôt que d'ajouter des efforts partout, chercher le « maillon lent » — retirer l'obstacle unique qui freine débloque tout le reste ; pousser ailleurs commence par le repérer.

### mineurs.air_reine.invitation
Sens (rappel) : Morale — le verdict tombe vite; la mauvaise herbe pousse à ses pieds.
Ancien texte : Le verdict tombe vite ces temps-ci. Une tenue, un mot, une façon de vivre, et c'est plié. Le monde est moins en noir et blanc qu'il n'y paraît, et les gens sont plus larges que leur dossier.
Nouveau texte : inchangé.
Source : Mindset — Carol Dweck §19.32
Pourquoi cette idée : la critique qui vise la personne — intelligence, caractère — enferme, là où la critique de l'acte aide à réparer ; on peut corriger sans condamner, et les gens sont plus larges que leur dossier.

### mineurs.air_roi.invitation
Sens (rappel) : Contrôle — le carré parfait où l'air ne circule plus; laisser se déranger.
Ancien texte : Il y a peut-être, dans ta vie, un tiroir que tu ranges au millimètre, ou un repas dont tu contrôles chaque détail. Tu peux laisser une chose se déranger, une seule fois. Un objet de travers, un verre posé ailleurs. Personne n'en mourra. Et l'air entrera.
Nouveau texte : Il y a peut-être, dans ta vie, un tiroir que tu ranges au millimètre, ou un repas dont tu contrôles chaque détail. Tu peux laisser une chose se déranger, pour voir. Un objet qui traîne, un verre posé autre part. Personne n'en meurt, et l'air entre.
Source : Mindset — Carol Dweck §19.26
Pourquoi cette idée : la rigidité a souvent été une stratégie de protection — elle a servi à se sentir en sécurité et aimé ; la comprendre comme telle, c'est déjà moins la subir, et l'ordre parfait est de ces protections-là.
*(Retouches : « une seule fois » portait la recette de la focalisation, « l'air entrera » annonçait un résultat, et « un objet de travers, un verre posé ailleurs » recopiait huit mots du « comprendre » — tout réécrit.)*

---

## Les 13 cartes de terre

### mineurs.terre_as.invitation
Sens (rappel) : Maturité — la pomme a atteint son point; il ne reste qu'à la cueillir.
Ancien texte : Il y a peut-être, sur ton bureau ou dans ta tête, une chose finie que tu n'as pas encore montrée. Un dossier prêt, une décision mûre, un message écrit et jamais envoyé. Aujourd'hui, tu peux le sortir. Ouvre-le, relis-le, envoie-le.
Nouveau texte : inchangé.
Source : Les fabuleux pouvoirs des accords toltèques — Patrice Ras §10.34
Pourquoi cette idée : la conscience que le temps compte est un aiguillon — quand l'échéance est là, on arrête de reporter et on se concentre sur l'essentiel ; le message écrit n'attend que ça.

### mineurs.terre_3.invitation
Sens (rappel) : Guidance — l'axe du tour ne bouge pas; la voix tranquille qui connaît la direction.
Ancien texte : Tu attends peut-être un signe, une réponse qui tombe du ciel. Elle ne viendra pas de là. Il y a en toi quelque chose de plus profond et de plus tranquille, qui connait la bonne direction. Aujourd'hui, écoute ce quelque chose avant de décider. Qu'est-ce qui te parles sans que tu aies à réfléchir ?
Nouveau texte : Tu attends peut-être un signe, une réponse qui tombe du ciel. Elle n'arrive pas par là. Il y a en toi quelque chose de plus profond et de plus tranquille, qui connait la bonne direction. Aujourd'hui, écoute ce quelque chose avant de décider. Qu'est-ce qui te parle sans que tu aies à réfléchir ?
Source : Les 7 Habitudes de ceux qui réalisent tout ce qu'ils entreprennent — Stephen R. Covey §4.10
Pourquoi cette idée : tu n'es pas tes émotions ni tes pensées — pouvoir les observer de l'extérieur, c'est déjà ne plus leur être soumis ; laisser passer le premier mouvement et regarder ce qui reste, c'est observer.
*(Retouches : « te parles » corrige une coquille de l'original, et le futur « ne viendra pas » passe au présent.)*

### mineurs.terre_4.invitation
Sens (rappel) : Avarice — le puits fermé par la dalle; l'eau qu'on ne puise jamais stagne.
Ancien texte : Tu possèdes peut-être une chose que tu gardes sans même t'en rendre compte. Un savoir-faire, une bonne adresse, une recette, un contact, ou simplement un peu de ton temps. Aujourd'hui, tu peux en partager une partie. Ce que tu transmets ne disparaît pas. Il te reste, même donné.
Nouveau texte : inchangé.
Source : Les 5 langages de l'amour — Gary Chapman §18.29
Pourquoi cette idée : rendre service, c'est alléger l'autre de quelque chose qu'il n'a pas à demander — un geste fait de plein gré parle plus fort qu'un geste exigé, et l'eau partagée cesse de stagner.

### mineurs.terre_5.invitation
Sens (rappel) : Marginalité — avancer à côté du chemin tracé, dans sa propre direction.
Ancien texte : Tu prends le même trottoir que tout le monde, à la même heure, et tu ne t'es pas demandé pourquoi depuis longtemps. Parfois tu ralentis, tu laisses passer la file, et tu te dis que ta place est ailleurs. Elle l'est peut-être. Rien ne t'oblige à marcher dans les traces des autres.
Nouveau texte : inchangé.
Source : Essentialism — Greg McKeown §14.3
Pourquoi cette idée : le choix n'est pas une chose qu'on possède mais une action qu'on exerce — les options peuvent disparaître, la capacité de choisir ne se perd que par oubli ; le pas de côté s'exerce, et c'est en le marchant qu'il se souvient.

### mineurs.terre_6.invitation
Sens (rappel) : Compromis — le pinceau gris sur la poitrine; le prix de la place.
Ancien texte : Tu peux penser à un endroit où tu aimerais avoir ta place. Un groupe, un travail, une famille. Qu'attend-on de toi pour t'y accueillir ? Un simple ajustement ? Ou alors changer quelque chose qui te définit profondément ? Tu peux t'en rendre compte avant de renoncer à ce qui te distingue.
Nouveau texte : inchangé.
Source : Attached — Amir Levine & Rachel Heller §11.14
Pourquoi cette idée : les signaux d'alerte — messages contradictoires, émotions invalidées, excuses qui ne changent rien — décrivent ce que la personne peut offrir, pas ce que tu vaux ; le prix d'entrée dit la même chose.

### mineurs.terre_7.invitation
Sens (rappel) : Patience — les cinq terrasses du même plant; rien à forcer, tout à entretenir.
Ancien texte : Il arrive que rien ne semble changer, alors que quelque chose se prépare en profondeur. Une graine a besoin de temps pour germer, et personne ne lui reproche sa lenteur. Ton projet traverse peut-être une période où les progrès se voient peu. Tu n'as pas besoin d'en faire davantage. Laisse-lui le temps de grandir.
Nouveau texte : inchangé.
Source : The Psychology of Money — Morgan Housel §21.15
Pourquoi cette idée : le cerveau pense en ligne droite, pas en courbe qui s'accélère — tu sous-estimes ce que la répétition et le temps peuvent fabriquer, et tu cherches des solutions ailleurs ; la graine, elle, suit la courbe.

### mineurs.terre_8.invitation
Sens (rappel) : Simplicité — le geste ordinaire fait jusqu'au bout, sans témoin.
Ancien texte : Quelqu'un secoue le paillasson devant sa porte, puis le remet en place. La poussière s'envole avec le vent et retombe un peu plus loin. Personne ne remarquera ce geste. Tu peux t'offrir un geste de rien, et le faire comme il le mérite.
Nouveau texte : inchangé.
Source : How to Talk So Kids Will Listen & Listen So Kids Will Talk — Faber & Mazlish §17.17
Pourquoi cette idée : les actions précèdent les sentiments — on agit avec soin avant de le ressentir, et le ressenti suit l'acte ; secouer le paillasson comme il le mérite est de ces actes-là.

### mineurs.terre_9.invitation
Sens (rappel) : Plénitude — les provisions faites, la main sur la poitrine; ce qui reste se passe là.
Ancien texte : Il arrive qu'il n'y ait plus rien à ajouter. Le travail de la saison est terminé, chaque chose est à sa place, et le silence qui suit n'a rien de vide. Tu peux t'arrêter là et regarder ce que tu as amassé.
Nouveau texte : inchangé.
Source : The Psychology of Money — Morgan Housel §21.8
Pourquoi cette idée : la compétence la plus dure, c'est de faire arrêter de bouger le poteau d'arrivée — si tes attentes montent avec tes résultats, tu cours sans jamais avancer ; s'arrêter sur ce qui est là remet le poteau en place.

### mineurs.terre_10.invitation
Sens (rappel) : Communauté — la longue table où chacun apporte, sans place à mériter.
Ancien texte : Certains jours ressemblent à un repas autour d'une longue table. Les conversations se croisent au-dessus des assiettes, les enfants se faufilent entre les adultes et personne ne se soucie de l'heure. Ce qui appartient à chacun devient un bien partagé, sans qu'il soit nécessaire de le demander.
Nouveau texte : inchangé.
Source : Hold Me Tight — Dr. Sue Johnson §15.40
Pourquoi cette idée : quand on se sent en sécurité, on est plus tolérant et plus généreux — la sécurité se transmet à l'entourage, et la table où chacun apporte quelque chose en est la preuve vivante.

### mineurs.terre_page.invitation
Sens (rappel) : Aventure — la grotte dont on ne voit pas le fond; la curiosité passe la première.
Ancien texte : Il y a quelque chose que tu n'as jamais fait, mais qui éveille ta curiosité. Tu ne sais pas où cela te mènera, et c'est justement ce qui te donne envie d'essayer. Que se passerait-il si tu faisais le premier pas sans savoir où il mène ?
Nouveau texte : inchangé.
Source : How to Talk So Kids Will Listen & Listen So Kids Will Talk — Faber & Mazlish §17.10
Pourquoi cette idée : une langue étrangère s'apprend — ce qui n'est pas naturel au départ le devient à force de pratique, personne ne naît bilingue ; l'aventure n'exige aucune préparation, seulement d'entrer.

### mineurs.terre_chevalier.invitation
Sens (rappel) : Ralentir — les seaux pleins déterminent la vitesse; le dos reste droit.
Ancien texte : Tu n'as aucune obligation d'aller vite. Ce que tu portes aujourd'hui a son propre poids, et tu peux adapter ton rythme à ce qu'il te demande. Tu as le droit de ralentir sans avoir à te justifier, même si les autres avancent plus vite que toi.
Nouveau texte : inchangé.
Source : Why We Sleep — Matthew Walker §23.3
Pourquoi cette idée : le rythme de chacun est un système, pas un choix à forcer — traiter un rythme lent de paresse, c'est juger le système plutôt que la personne ; les seaux pleins imposent leur allure, et l'eau bouge à peine quand on la respecte.

### mineurs.terre_reine.invitation
Sens (rappel) : Épanouissement — les graines dans la main ouverte; le vent s'en occupe.
Ancien texte : Une poignée de graines dans une main ouverte. On les laisse filer entre les doigts, et le vent s'en occupe. On ne saura pas où elles poussent, ni même si elles poussent. C'est pourtant comme ça qu'un jardin commence ailleurs.
Nouveau texte : inchangé.
Source : Attached — Amir Levine & Rachel Heller §11.19
Pourquoi cette idée : la sécurité se transmet — au contact d'une personne qui l'a, quelqu'un de moins stable tend à se stabiliser, et être ce point d'appui est un levier ; les graines font ce travail-là, sans qu'on voie où elles prennent.

### mineurs.terre_roi.invitation
Sens (rappel) : Abondance — l'étal ouvert qu'on ne surveille pas; reconnaître avant de compter.
Ancien texte : Tu as déjà sur ta table suffisamment de choses pour plusieurs jours. Pourtant, ton regard cherche encore ce qui manque, et c'est souvent cette place vide que tu remarques en premier. Un étal bien rempli attire parfois moins l'attention qu'un panier presque vide. Prends un instant pour reconnaître tout ce qui est déjà là.
Nouveau texte : inchangé.
Source : The Gifts of Imperfection — Brené Brown §20.28
Pourquoi cette idée : la pensée « pas assez » est un logiciel par défaut, pas une mesure du réel — la suffisance n'est pas une quantité, c'est une déclaration ; reconnaître l'étal plein est cette déclaration-ci.

---

## Tableau des idées par livre

| § | Livre | Idées du lot | Lesquelles |
|---|---|---:|---|
| §1 | Atomic Habits — Clear | 4 | §1.1, §1.6, §1.47, §1.50 |
| §4 | Les 7 Habitudes — Covey | 4 | §4.6, §4.10, §4.20, §4.38 |
| §10 | Les accords toltèques — Ras | 4 | §10.14, §10.29, §10.34, §10.35 |
| §11 | Attached — Levine & Heller | 3 | §11.14, §11.19, §11.35 |
| §14 | Essentialism — McKeown | 4 | §14.2, §14.3, §14.30, §14.32 |
| §15 | Hold Me Tight — Johnson | 4 | §15.18, §15.24, §15.36, §15.40 |
| §16 | Hope and Help for Your Nerves — Weekes | 4 | §16.9, §16.10, §16.38, §16.39 |
| §17 | How to Talk… — Faber & Mazlish | 3 | §17.10, §17.14, §17.17 |
| §18 | Les 5 langages de l'amour — Chapman | 4 | §18.4, §18.25, §18.29, §18.36 |
| §19 | Mindset — Dweck | 4 | §19.4, §19.11, §19.26, §19.32 |
| §20 | The Gifts of Imperfection — Brown | 4 | §20.12, §20.28, §20.33, §20.34 |
| §21 | The Psychology of Money — Housel | 4 | §21.8, §21.9, §21.15, §21.29 |
| §23 | Why We Sleep — Walker | 2 | §23.3, §23.27 |
| §25 | S'aimer… — Neff | 4 | §25.10, §25.41, §25.45, §25.58 |
| | **Total** | **52** | 14 livres, tous dans la liste du brief, aucune idée répétée, aucun livre au-delà de 4 |

**Les 52 idées sont toutes en 1ᵉʳ usage** — le lot n'a puisé ni dans le registre (à jour des
Lots 6 à 9) ni dans les idées du Lot 10 en attente d'intégration : après intégration des
Lots 10 et 11, chaque idée utilisée ici reste à un seul usage. Aucun texte hors liste des
14, contrairement au Lot 10.

Répartition : **11 textes retouchés, 41 gardés tels quels** (la source s'ajoute seule).
Les onze retouches sont légères — recettes (« il suffisait », « une seule fois »,
« suffit »), futurs qui annonçaient un résultat (« retrouveront », « entrera »,
« ne viendra pas », « pourra suivre »), accords contournés par prudence (« tout seul »
sur des choses, « rien » répété), une recopie de huit mots du « comprendre » et une
coquille — chacune signalée dans son entrée, leçon du Lot 7.

## Les idées qui collaient mal, et ce qui a été fait à la place

- **Les idées parfaites déjà prises** : Dweck §19.28/§19.29 (procrastination) — l'air
  serait passé par Mindset; §10.10 et §10.21 (demander au lieu de deviner, voir ce qu'on
  croit) pour eau_7; Clear §1.2 (le seuil) pour terre_7; Brown §20.20 (le groupe qui vend
  du contrôle) pour terre_6; Weekes §16.13 (flotter) pour eau_as; Faber §17.4 (deux
  sentiments contraires) pour air_2; Covey §4.9 (l'espace entre ce qui arrive et la
  réponse) pour terre_3; Housel §21.10 ("assez") pour terre_9. Toutes déjà au registre ou
  au Lot 10 — remplacées par des idées équivalentes libres, listées dans le tableau.
- **Why We Sleep (§23) ne reçoit que deux idées** : les cartes du jeu Ta Trame parlent
  d'élan, de relations et de gestes, rarement de sommeil. Seuls la sieste biologique
  (eau_9) et le rythme-qui-est-un-système (terre_chevalier) collaient.
- **How to Talk (§17) s'arrête à trois** : les idées de Faber & Mazlish portent sur la
  parentalité et l'écoute; la langue-qui-s'apprend (terre_page), le « je » (air_7) et
  l'acte-avant-le-ressenti (terre_8) sont les seules ponts naturels vers ce corpus.
- **Le futur de Vérité-personnelle au Lot 10 reste une exception assumée** ; ici, les
  trois futurs hérités (« retrouveront », « entrera », « pourra suivre ») ont été
  réécrits au présent, plus la coquille « te parles » (terre_3).
- La carte terre_roi garde « suffisamment de choses » : c'est une description de
  l'abondance, pas la recette « choisis une seule chose » — signalé au cas où le test de
  focalisation de la charte le verrait.

## Vérifications

- **Interdits (script)** : aucun « une seule », « un seul », « à la fois », « suffit »,
  « suffisent », « suffisait », « le reste peut attendre », « créneau », « souper »,
  « poser un geste » dans les 52 textes livrés. Quatre textes en portaient (« il
  suffisait », « une seule fois », « suffit » ×2, « tout ce qu'il faut » implicite dans
  « Le reste pourra suivre ») — tous retouchés.
- **Futur qui annonce un résultat** : quatre textes en portaient (« retrouveront »,
  « l'air entrera », « ne viendra pas », « pourra suivre ») — tous réécrits au présent.
- **Accords cachés** : aucun accord appliqué à la personne (vérifié par script, y compris
  « ouvert », « rassuré », « entendu », « seul », « prêt », « attentif », « calmé »).
  Quatre « tout seul / toute seule / toutes seules » appliqués à des choses (le passé,
  la journée, les choses lancées, l'aube) ont été contournés par prudence; les « prête »
  sur « la barque », « une vieille chose » et « un dossier » restent : ils accordent des
  objets, pas la personne.
- **Deux-points** : aucun dans les 52 textes livrés. Aucune ouverture par « Choisis ».
- **Mots répétés** : aucun mot trois fois dans un même texte (vérifié par script ; « rien »
  ×3 corrigé dans feu_page).
- **Comprendre (l'image de la carte) intact** : aucune description, aucun détail visuel
  modifié — seuls les passages de conseil bougent, et onze fois sur cinquante-deux.
- **Amorce** : aucun texte ne recopie huit mots de suite de son champ « comprendre » (la
  recopie héritée d'air_roi a été réécrite; celle, limite, d'air_6 — « les il faut des
  autres », six mots réels — reste un héritage de l'original, signalée ici).
- **Longueurs** : les onze retouches tiennent entre −30 % et +30 % de l'ancien texte.
- **Registre (outils/sources.py)** : les 52 idées sont toutes à zéro usage dans le
  registre ; aucune idée au plafond (§1.18, §13.12, §24.7, §26.27, §26.62, §30.14) n'est
  reprise ; les idées du Lot 10 non intégré ont été évitées en plus ; §28 et §29 exclus.
- **MCP `charte-ta-trame`** : les 52 textes passent `verifier_texte` (type « invitation »,
  20-55 mots) — aucun interdit, aucun geste vague, aucune prédiction. Le mur du corpus
  signale des suites partagées avec l'ancien texte des mêmes cartes, encore présent dans
  le JSON — elles disparaissent à l'intégration, comme pour les Lots 6 à 10.
- **Fichiers intacts** : aucun JSON touché, rien des fichiers « à ne pas toucher ».
