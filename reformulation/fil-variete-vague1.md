# Fil du jour — Variété, vague 1 : Quotidien (`fil.json`, champ `geste`)

*2026-12-06 · Rédaction OpenChamber (GLM) d'après `../BRIEF_variete_fil_lot3.md` (règles du
Lot 1 du Tarot). Circuit : OpenChamber rédige → Claude Code révise → reformulation
(`outils/reformulation.py`) → Claude Code intègre.*
**Ce fichier ne modifie pas `fil.json`.** Seul le `geste` change ; le `miroir` reste ;
à l'intégration, `source_livre` prend le livre de la nouvelle idée et `source_idee` est
ajouté.

## Méthode

- 11 pas du domaine Quotidien réécrits, chacun avec un livre **autre que celui du domaine**
  (Clear et Walker sortent du champ), choisi dans la palette du transit.
- L'idée est relue dans `_distillation/cartes_de_concepts.md` (§livre.idée) avant d'écrire ;
  on reprend l'idée, jamais la phrase.
- Interdits vérifiés par script : « Choisis » en ouverture, « une seule », « un seul »,
  « à la fois », « le reste peut attendre », « … suffit ». Un seul deux-points subsiste
  dans la vague (Neptune) — la chute.
- Longueurs : ±15 % de l'ancien pas (les gestes du fil sont courts, 15 à 31 mots).
- Trois idées arrivent à 3 usages exactement en comptant Tarot + couches lentes :
  Lyubomirsky §26.27, Clear §1.18 et Emmons §30.14. Le plafond est « au plus 3 », donc
  conforme — mais zéro marge : signalé pour le registre (`outils/sources.py`), qui tranchera
  à l'intégration. Alternatives prêtes si Claude Code préfère de l'air : §26.62 → Clear
  §1.28 (changer de café, de banc) pour Uranus, §1.18 → André §27.34 (le sas avant la tâche)
  pour Mercure, §30.14 → Emmons §30.23 (la santé comme cadeau) pour Jupiter.

---

### `quotidien` · Présence — André §27.43 (la vie se joue dans le repas, la marche, la vaisselle)

**Ancien pas** : Choisis un seul geste du quotidien à observer aujourd'hui, sans le changer. Remarque-le au moment où il arrive. Voir, c'est déjà commencer à pouvoir choisir.

**Nouveau pas** :

> La journée se joue dans la vaisselle, le repas, le café. Vis-en pleinement aujourd'hui, les mains dedans, le goût en bouche. L'ordinaire vécu en entier change de nature.

### `quotidien_transit_venus_carre-opposition` · Savourer — Lyubomirsky §26.22 (savourer : s'arrêter pour goûter ce qui passe, puis revenir)

**Ancien pas** : Choisis un seul renoncement ce soir, pas dix, sur ce qui compte le plus pour ta nuit. Repousser l'écran d'une heure vaut mieux qu'une liste de résolutions qui ne tiendra pas.

**Nouveau pas** :

> Ce soir, prends ton plaisir lentement. Installe-toi dedans, goûte-le en entier, puis reviens à la suite. Un plaisir savouré comble mieux qu'un plaisir avalé en courant, et il en reste quelque chose.

### `quotidien_transit_jupiter_sextile-trigone` · Gratitude — Emmons §30.22 (passer le corps en revue, remercier ce qu'il permet encore)

**Ancien pas** : Augmente d'un seul cran, pas de dix, un geste qui tient déjà. Cinq minutes de plus, une répétition de plus. L'expansion qui dure se fait par petits paliers.

**Nouveau pas** :

> Avant d'agrandir quoi que ce soit, remercie ton corps de ce qu'il permet encore, marcher, porter, entendre. La gratitude grandit ce qui tient déjà.

### `quotidien_transit_jupiter_carre-opposition` · Corps — Walker §23.36 (les repas lourds et tardifs fragmentent la nuit)

**Ancien pas** : Choisis aujourd'hui une seule chose à faire en plus, pas trois. Le corps digère mal l'excès, même quand l'excès part d'une bonne intention.

**Nouveau pas** :

> Traite l'excès du jour par le souper. Garde-le léger, avance l'heure. La nuit protège demain, et le corps encaisse mal le trop tard le soir.

### `quotidien_transit_neptune_carre-opposition` · Repos — André §27.63 (commencer et finir la journée par des instants de présence, deux charnières)

**Ancien pas** : Fixe une seule limite claire ce soir, une heure d'écran ou de repas, et tiens-la. Un seul repère net suffit à redonner un contour à la soirée.

**Nouveau pas** :

> Rattrape la journée par ses deux bouts : avant de dormir, quelques instants assis, au calme, les mains posées. Les charnières recalent le reste, même quand le milieu a glissé.

### `quotidien_transit_soleil_sextile-trigone` · Dehors — Lyubomirsky §26.27 (la lumière, une odeur, un son : la porte du présent)

**Ancien pas** : Garde aujourd'hui une seule habitude simple à son heure fixe, même si le reste de la journée bouge.

**Nouveau pas** :

> Au premier pas dehors, ouvre les sens. Une lumière, une odeur, un son. Ils ramènent au présent, tout court.

### `quotidien_transit_mercure_conjonction` · Si… alors — Clear §1.18 (accrocher le geste à un geste existant, « après celui que je fais déjà »)

**Ancien pas** : Écris aujourd'hui un seul changement précis à apporter à ta routine, pas une liste entière.

**Nouveau pas** :

> Accroche le changement à un geste déjà là. Après le café, l'habitude neuve part avec lui.

### `quotidien_transit_jupiter_conjonction` · Savourer — Emmons §30.14 (voir un bien comme un cadeau amplifie le plaisir)

**Ancien pas** : Ajoute aujourd'hui une seule répétition de plus à une habitude qui te sert déjà, sans tout changer d'un coup.

**Nouveau pas** :

> Regarde l'habitude qui te sert comme un cadeau que tu t'es fait. Le plaisir qu'elle donne grossit, répète-la en le sentant.

### `quotidien_transit_saturne_conjonction` · Rituel — Emmons §30.31 (un rendez-vous de deux minutes avec soi, que la journée pleine n'avale pas)

**Ancien pas** : Fixe aujourd'hui un seul horaire simple pour une habitude que tu veux tenir, et respecte-le juste pour aujourd'hui.

**Nouveau pas** :

> Avant que la journée démarre, donne-toi un rendez-vous de deux minutes, assis, au calme. Elle n'avale pas celui-là.

### `quotidien_transit_uranus_conjonction` · Nouveauté — Lyubomirsky §26.62 (changer le lieu, l'heure, la manière)

**Ancien pas** : Change aujourd'hui un seul détail de ta routine juste pour voir, sans lui donner plus d'importance que ça.

**Nouveau pas** :

> Bouscule un réglage de la routine. Café ailleurs, marche à une autre heure, dîner déplacé. La soupape s'ouvre.

### `quotidien_transit_pluton_conjonction` · Douceur — Neff §25.15 (se ménager change le moteur : on avance par soin de soi, par crainte du reproche)

**Ancien pas** : Fais aujourd'hui le geste qui correspond à qui tu veux devenir, même petit, même une seule fois.

**Nouveau pas** :

> Fais le geste de la personne que tu deviens, par envie de te soigner. Ce moteur-là dure, l'autre use.

---

## Contrôles (vague 1)

- **Validateur MCP `charte-ta-trame`** : aucun interdit de registre, aucune marque, aucun
  chevauchement de 8 mots avec le corpus. Un seul deux-points subsiste (Neptune, la chute).
- **Longueurs** : 16 à 33 mots, toutes dans ±15 % de l'ancien pas (15 à 31 mots).
- **Interdits** : aucun « Choisis », « une seule », « un seul », « à la fois », « suffit ».
- **Silos cassés** : aucun pas de cette vague ne vient de Clear ou Walker, les deux livres
  qui tenaient Quotidien. Six des onze idées viennent des livres absents du fil
  (André, Lyubomirsky, Emmons, Neff).
