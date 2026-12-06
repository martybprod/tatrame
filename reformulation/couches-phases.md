# Couches lentes — Phases lunaires (`ciel.json` → `phases`)

*2026-12-06 · Rédaction OpenChamber (GLM) d'après `../BRIEF_variete_couches_lentes.md`.
Circuit : OpenChamber rédige → Claude Code révise → reformulation (ChatGPT) → Claude Code intègre.*
**Ce fichier ne modifie aucun JSON.** À l'intégration : les nouveaux pas vont dans `gestes_variantes`,
leurs sources dans `sources_variantes`. Le pas actuel reste le geste par défaut.

## Méthode

- Le miroir de la phase reste la boussole ; la palette de livres est celle du brief
  (nouvelle → Cameron/Gilbert/André, croissante → Clear/Tharp, etc.).
- 8 entrées × **3 nouveaux pas** = 24. Familles toutes différentes au sein d'une entrée,
  dont **au moins une** parmi savourer, gratitude, douceur envers soi, corps, dehors.
- Rythme de la couche : les pas se vivent **aujourd'hui** (la phase tourne vite,
  chaque jour un pas différent peut s'afficher).
- Interdits respectés (vérifié par script) ; durées variées ; pas de 25 à 50 mots.

---

### `nouvelle`

**Miroir (rappel)** : Rien n'est visible aujourd'hui, et c'est précisément ce qui inquiète. Quelque chose commence sans fournir la moindre preuve, et l'envie d'en montrer une tout de suite est forte.

**Pas actuel — gardé** :

> Note en trois mots ce que tu voudrais voir démarrer, sur un papier que tu ne montres à personne. Range-le. Ne l'annonce pas aujourd'hui.

**Nouveaux pas :**

1. **Dehors** · Cameron — la marche (méditation en mouvement)
   > Sors marcher aujourd'hui sans musique ni but. Les commencements cheminent bien avec des pas lents, et la tête se vide en marchant, ce qui laisse de la place au neuf.

2. **Observation** · Gilbert §2.8 (l'inspiration laisse des traces repérables — frissons, idées qui reviennent)
   > Fais attention aujourd'hui aux signes discrets. Une phrase qui revient, un frisson, une envie minuscule deux fois. Ce qui naît prévient rarement à voix haute, il laisse des traces.

3. **Présence (sas)** · André §27.34 (se recueillir avant une tâche : respirer debout, se rappeler pourquoi)
   > Avant de commencer quoi que ce soit aujourd'hui, arrête-toi debout, trois respirations, et rappelle-toi pourquoi tu t'y mets. Ce petit sas change la qualité de ce qui suit.

### `croissante`

**Miroir (rappel)** : Ça pousse. L'Élan est là, un peu brut, un peu trop pressé. Et il cherche partout à la fois plutôt qu'au seul endroit où il servirait vraiment.

**Pas actuel — gardé** :

> Reprends la chose que tu as commencée cette semaine et donne-lui dix minutes maintenant. Pas une idée neuve. Celle-là, déjà entamée, déjà à toi.

**Nouveaux pas :**

1. **Rituel** · Tharp §7.5 (un geste déclencheur place l'esprit en mode travail)
   > Donne-toi aujourd'hui un geste déclencheur. Une même chanson, une même lampe, un même carnet ouvert. Le début devient automatique quand il a son signal, et l'élan suit le signal.

2. **Si… alors** · Clear §1.24 (accrocher ce qu'on a besoin de faire à ce qu'on a envie de faire)
   > Accouple aujourd'hui le nécessaire à l'agréable. Ton dossier avec ta boisson préférée, ton appel en marchant dehors. Le plaisir attendu porte l'effort, et l'effort garde le cap.

3. **Dehors** · Clear §1.28 (changer de café, de banc, de pièce casse les vieux réflexes)
   > Travaille aujourd'hui ailleurs que d'habitude. Un autre café, un autre banc, une autre table. Le lieu neuf installe vite ce qui pousse, et l'élan y trouve sa page.

### `premier_quartier`

**Miroir (rappel)** : Quelque chose résiste. Un obstacle concret, une objection, une fatigue. La tentation est de lire ça comme le signe qu'il fallait renoncer. C'est simplement l'endroit où le travail commence.

**Pas actuel — réécrit** (hors liste des 8 : finissait par « Dix minutes suffisent », interdit par la règle 5 ; à trancher en révision) :

> Ancien : Repère le point exact qui bloque et écris-le en une phrase. Pas la solution, le blocage, nommé précisément. Dix minutes suffisent.
>
> Nouveau : Repère aujourd'hui le point exact qui bloque, et écris-le. Le blocage, nommé précisément, plutôt que la solution. Le nom précis ouvre plus de portes que le plan parfait.

**Nouveaux pas :**

1. **Apprentissage (tes forces)** · Dweck §19.8 (après un échec, réparer le problème plutôt que l'estime)
   > Face au mur d'aujourd'hui, répare le problème plutôt que ton estime. Une stratégie changée, un outil ajouté, une aide demandée. L'obstacle est une information sur quoi travailler.

2. **Douceur envers soi** · Neff §25.2 (se parler comme à quelqu'un qu'on aime)
   > Parle-toi aujourd'hui comme à quelqu'un que tu aimes, en plein milieu de la difficulté. Le ton change, l'énergie revient. La dureté paralyse, la douceur remet en marche.

3. **Premier pas** · Pressfield §8.21 (agir malgré la peur ; elle reflue dans l'action)
   > Fais aujourd'hui le geste précis que la résistance entoure, le temps réglé d'avance. L'action fait refluer la peur. L'endroit qui résiste est l'endroit du travail.

### `gibbeuse`

**Miroir (rappel)** : Le doute arrive au moment le plus bête, quand c'est presque fait. L'envie de tout reprendre depuis le début se déguise très bien en exigence de qualité.

**Pas actuel — réécrit** (liste des 8 : « un seul détail ») :

> Ancien : Choisis un seul détail à corriger, corrige-le, et arrête là. Le reste attendra demain, ou n'avait pas besoin de toi.
>
> Nouveau : Corrige aujourd'hui le détail qui te chiffonne le plus, puis déclare la chose prête à partir. Une fin imparfaite apprend plus qu'un recommencement, et elle existe.

**Nouveaux pas :**

1. **Rythme** · Tharp §7.34 (s'arrêter avant l'épuisement, en sachant ce qu'on ferait ensuite)
   > Arrête-toi aujourd'hui avant l'épuisement, en notant le prochain geste par écrit. Le pont vers demain se construit en fin de journée, et il garde l'élan en vie.

2. **Lien** · Rubin §6.19 (ouvrir l'œuvre à quelqu'un pour l'entendre, pas pour un verdict)
   > Montre aujourd'hui le presque-fini à une personne de confiance, pour l'entendre à voix haute plutôt que pour un verdict. Le retour en dit plus sur celui qui le donne que sur ton travail.

3. **Dehors** · Rubin §6.29 (s'éloigner du travail est une étape ; l'adaptation se fait dans le repos)
   > Éloigne-toi cet après-midi du presque-fini. Une marche, un café, le temps que la vue se recule. Le recul se prend de loin, et il fait faire des bonds.

### `pleine`

**Miroir (rappel)** : Tout est éclairé d'un coup, y compris ce qu'on préférait laisser dans l'ombre. Les émotions arrivent en grand format et les mots sortent plus vite que d'habitude.

**Pas actuel — gardé** :

> Avant d'envoyer quoi que ce soit d'important aujourd'hui, écris-le, puis attends une heure. Relis. Envoie seulement si ça tient encore debout.

**Nouveaux pas :**

1. **Savourer** · Lyubomirsky §26.25 (rejouer un bon moment en détail prolonge le plaisir)
   > Arrête-toi aujourd'hui sur un bon moment de la journée et revois-le en détail, comme un film qu'on rembobine. Le plaisir dure plus longtemps que l'événement, et il s'allonge à volonté.

2. **Gratitude** · Emmons §30.39 (prendre un bienfait et l'ouvrir en morceaux)
   > Ouvre aujourd'hui une bonne chose en morceaux. Qui l'a faite, comment elle est arrivée, ce qu'il a fallu pour qu'elle soit là. Le détail empêche le merci de devenir une formule.

3. **Corps** · André §27.24 (une émotion s'exprime par le corps : bouger, respirer, changer de position)
   > Si l'émotion du jour monte en grand format, laisse ton corps la traverser. Marche, respire, change de position. Les mots seuls calment rarement ce que le corps porte.

### `diffusante`

**Miroir (rappel)** : Il y a du trop-plein à évacuer, et ça cherche une oreille. Raconter ce qui vient de se passer n'est pas du bavardage aujourd'hui. C'est la manière dont ça se range.

**Pas actuel — gardé** :

> Appelle quelqu'un et raconte-lui une chose que tu as comprise récemment. Dix minutes. Sans conseil demandé, sans conclusion à tirer.

**Nouveaux pas :**

1. **Bonté** · Lyubomirsky §26.30 (la bonté circule ; l'élan se propage sans toi)
   > Rends aujourd'hui un petit service à quelqu'un, sans rien attendre en retour. La bonté circule d'elle-même, et l'élan se propage parfois plus loin que ton trop-plein.

2. **Mettre en mots** · Faber & Mazlish §17.6 (donner un nom au sentiment réconforte)
   > Mets aujourd'hui un mot juste sur ce qui déborde. Déçu, fier, las, soulagé. Nommer le sentiment le rend plus léger à porter, et plus facile à raconter.

3. **Gratitude** · Emmons §30.38 (le carnet, trois lignes, le soir)
   > Note ce soir trois petits instants de la journée. Un mot, une lumière, un sourire reçu. Le trop-plein se range mieux quand le bon tient sur papier.

### `dernier_quartier`

**Miroir (rappel)** : Quelque chose demande à être coupé, et tu le sais déjà. La difficulté n'est pas de le savoir. Elle est de le faire sans se raconter que ce n'est pas encore le moment.

**Pas actuel — gardé** :

> Prends une chose finie que tu traînes encore : un dossier, une conversation, un onglet. Termine-la aujourd'hui. La plus petite des trois.

**Nouveaux pas :**

1. **Acceptation** · Chödrön §9.20 (chaque fin est une petite mort ; les laisser passer détend)
   > Ce que tu coupes aujourd'hui, laisse-le partir comme une petite fin. Les expirations font partie du souffle, et ce qui s'en va libère la main pour la suite.

2. **Douceur envers soi** · Neff §25.40 (une part de la peine vient du fait, l'autre du refus du fait)
   > Devant ce que tu termines aujourd'hui, sépare les deux peines. Celle du fait, qui se traverse, et celle du refus, qui s'allège dès que tu la regardes. La deuxième t'appartient.

3. **Recul** · Housel §21.22 (juge-toi sur l'ensemble, pas sur chaque ligne)
   > Regarde aujourd'hui la saison entière plutôt que la ligne du jour. Le bilan d'ensemble pardonne les pertes ponctuelles, et le jugement à la pièce loupe le tableau.

### `balsamique`

**Miroir (rappel)** : L'énergie est basse et ça n'a rien à voir avec ta volonté. La journée demande peu, et ce qu'on force ici se paie la semaine suivante, avec les intérêts.

**Pas actuel — réécrit** (liste des 8 : « Une seule ») :

> Ancien : Retire une chose de ta journée. Une seule, la plus optionnelle des trois qui te viennent. Ne la remplace par rien.
>
> Nouveau : Retire de ta journée la chose la plus optionnelle, et laisse la place vide. Ce qui se repose se répare, et la semaine te le rendra.

**Nouveaux pas :**

1. **Repos (corps)** · Walker §23.27 (la sieste courte en début d'après-midi est biologique, pas un luxe)
   > Cède au creux de l'après-midi. Ferme les yeux vingt minutes, tôt dans le jour. La sieste courte est biologique, elle allège la journée et protège la nuit.

2. **Douceur envers soi** · Weekes §16.12 (accepter ne veut pas dire être calme ; on se retend, on recommence)
   > Si tu te retends après t'être relâché, recommence, sans drame. Une minute de relâchement, puis une autre. Le calme s'installe par reprises, jamais en une fois.

3. **Savourer** · André §27.55 (le bien-être devient bonheur quand on le remarque)
   > Remarque aujourd'hui chaque petit bien-être. Le repas au chaud, le rire, la lumière sur la table. Sans conscience ça passe, avec elle ça reste, même dans une journée au ralenti.

---

## Contrôles (phases)

**Familles par entrée** :

| Phase | familles des nouveaux pas | famille rare présente |
|---|---|---|
| nouvelle | Dehors, Observation, Présence | Dehors |
| croissante | Rituel, Si… alors, Dehors | Dehors |
| premier_quartier | Apprentissage, Douceur envers soi, Premier pas | Douceur |
| gibbeuse | Rythme, Lien, Dehors | Dehors |
| pleine | Savourer, Gratitude, Corps | les trois |
| diffusante | Bonté, Mettre en mots, Gratitude | Gratitude |
| dernier_quartier | Acceptation, Douceur envers soi, Recul | Douceur |
| balsamique | Repos, Douceur envers soi, Savourer | Douceur, Savourer |

**Idées réutilisées d'ailleurs** (2ᵉ usage, plafond 3 respecté) : Lyubomirsky §26.25 (Tarot eau_03),
Cameron la marche (couche année de ce lot). Chödrön §9.20, André §27.55, Lyubomirsky §26.30
et Walker §23.27 comptent aussi un usage dans la couche année de ce lot — le registre
(`outils/sources.py`) le vérifiera à l'intégration.

**Longueurs** : 25 à 33 mots (fenêtre 25-50), comptage par script.

**Réécriture hors liste des 8** (à trancher en révision) : premier quartier, qui finissait par
« Dix minutes suffisent » (règle 5). Les pas actuels gardés de croissante et diffusante portent
« dix minutes » comme durée annoncée, sans le « suffisent » : conformes à la lettre de la règle,
à surveiller à la relecture d'assemblage.

**Validateur MCP `charte-ta-trame`** : style conforme sur les 27 textes (aucun deux-points,
aucun tiret après la passe), aucun chevauchement de 8 mots avec le corpus — la suite partagée
signalée sur la réécriture du premier quartier est celle de l'ancien pas qu'elle remplace.
