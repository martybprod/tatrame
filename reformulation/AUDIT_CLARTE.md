# Audit de clarté — passe anti-redites + touche finale ChatGPT

Date : 2026-12-07. Grille : skill `langage-clair` (Ginette, compréhension à la première lecture).
Comparaison : état initial `3b8cb5b` → état actuel (commits `6626c86` à `4109148`).
Aucun JSON modifié.

## (a) Verdict global

**Le problème est réel mais localisé.** La passe a fait beaucoup de bien : elle a retiré les « Ce n'est pas… c'est… », les « ça te coûte », les sujets abstraits et les « on » impersonnels. La plupart des champs sont **plus clairs** qu'avant. Les pertes viennent de **phrases isolées** (souvent une ou deux par champ), pas de textes entiers. Une restauration en bloc ferait perdre plus qu'elle ne rendrait.

Échantillon : 2 entrées tirées au hasard par fichier, tous les champs lus (38 champs en tout).

| Fichier | Champs modifiés / total | Champs échantillonnés | Champs avec au moins une phrase moins claire | Estimation |
|---|---|---|---|---|
| `nombres_detail` (Portrait) | 336 / 384 | 14 | 4 | ~30 % |
| `ciel_signe_1` (Soleil, Lune, Mercure) | 144 / 144 | 8 | 1–2 | ~15–25 % |
| `ciel_signe_2` (Vénus, Mars, Ascendant) | 143 / 144 | 8 | 5 | ~60 % |
| `ciel_signe_3` (Jupiter → MC) | 235 / 252 | 8 | 5 | ~60 % |

⚠️ L'échantillon est petit : les pourcentages sont des ordres de grandeur. Tendance nette : **les derniers lots (signe_2, signe_3) sont les plus abîmés** — compression plus forte, et le genre neutre y est obtenu par des tournures plus tordues. Dans un champ « abîmé », en moyenne **1 à 2 phrases** sont à reprendre ; le reste est bon.

## (b) Catégories de perte, avec exemples

### 1. Sens inversé ou déplacé (le plus grave)
Le passage au positif ou la condensation a changé ce que le texte dit.
- `cap/6/le_mouvement` — AVANT : « La responsabilité **attrapée au vol** épuise. » APRÈS : « Une responsabilité **qu'on te confie sans te demander ton avis** t'épuise. » → L'original parle de ce que *tu* prends toi-même par réflexe ; l'après accuse les autres. C'est le contraire du message du Cap 6.
- `cap/6/si_tu_ne_te_reconnais_pas` — AVANT : « il ne devient pas vrai parce qu'il est long ». APRÈS : « Des mots justes sur ta vie se reconnaissent vite, même dans un texte court. » → Idée différente, et peu compréhensible ici.
- `asc_scorpion/le_revers` — la chute « Tu peux leur laisser découvrir ce qui se trouve derrière » ajoute un conseil absent de l'original.

### 2. Tournures tordues pour neutraliser le genre
Pour éviter « entré », « contrarié », « fatigué », la phrase change de sujet ou prend une forme rare.
- `mc_lion/au_quotidien` — « Ton nom circule dans des salles **inconnues de toi**. » (avant : « où tu n'es jamais entré »). → Mieux : « Ton nom circule dans des salles où tu n'as jamais mis les pieds. »
- `asc_gemeaux/au_quotidien` — « **On te donne souvent moins que ton âge.** » / « **Ta simple fatigue inquiète tout le monde** ». → Mieux : « Les gens te donnent souvent moins que ton âge. » / « Les jours où tu manques simplement d'énergie, on te demande ce qui ne va pas. »
- `asc_scorpion/comment_ca_marche` — « **Ta présence** laisse rarement de marbre. **On la croit** difficile d'accès, grave… » → le sujet glisse de « tu » à « ta présence » ; Ginette perd qui est qui.

### 3. Ellipses télégraphiques et « X : Y »
- `cap/6/les_canaux` — « **Deux garde-fous, non négociables.** » (avant : « Il faut deux garde-fous, et ils ne sont pas négociables. »)
- `asc_gemeaux/resume` — « **Ta première impression : de la vivacité, de la curiosité, un abord facile.** » → phrase sans verbe, et « ta première impression » veut dire l'inverse (celle que tu as, pas celle que tu donnes).
- `voix/1/resume` — « Tu sors franchement. » (« sortir » au sens de « s'exprimer » est obscur, déjà avant).

### 4. Image privée de son explication
La condensation a gardé la métaphore mais coupé la phrase qui la posait.
- `asc_scorpion/comment_ca_marche` — AVANT : « On décrit ici la porte d'entrée, pas la maison. » APRÈS : « **On parle ici du seuil.** » → mot plus rare, image moins parlante.
- `asc_gemeaux/le_revers` — « les autres ont simplement pris **ton entrée pour toute la maison** » : l'image de la maison n'est plus préparée dans ce champ.
- `mc_lion/le_revers` — « Tu sais tenir une salle entière, et **t'accorder une pause reste un exercice**. » → vague.

### 5. Redites créées par la réécriture (ironique pour une passe anti-redites)
- `jupiter_scorpion/comment_ca_marche` — « Ici, la confiance vient de ce que tu as traversé. Elle s'appuie sur l'expérience d'une épreuve difficile que tu as traversée. »
- `mc_lion/comment_ca_marche` — « Ce que tu fais porte ton nom **personnel**. On cite ton nom plutôt que celui du service. »
- `jupiter_scorpion/le_revers` — « Tu peux creuser un sujet sans fin, même après que l'essentiel a été compris. Des mois de réflexion peuvent suivre une première semaine où tu as déjà tout appris. » → deux phrases pour une idée, la seconde confuse.

## (c) Recommandation

**Retouche ciblée, phrase par phrase. Pas de restauration en bloc.**

1. **Repérer toutes les phrases fautives** dans les 858 champs modifiés (on n'en a lu que 38). Méthode proposée : un script qui sort, champ par champ, AVANT / APRÈS côte à côte, et une relecture par lots de 40 champs en priorité sur `ciel_signe_3`, puis `ciel_signe_2`, puis le Portrait, puis `ciel_signe_1`. Charge estimée : ~200 à 300 phrases à reprendre au total.
2. **Corriger en priorité la catégorie 1** (sens changé) : c'est la seule qui trompe la lectrice.
3. **Restauration partielle depuis git** : seulement quand la phrase d'origine était déjà claire *et* déjà neutre (ex. « Il faut deux garde-fous, et ils ne sont pas négociables »). Sinon, réécrire.
4. Chaque retouche : genre neutre, positif, tutoiement, français France + Québec, relue seule à voix haute, puis `pytest -q` (dont `test_redites.py`).

Liste des phrases déjà repérées à retoucher : toutes celles citées en (b) — 15 phrases dans 13 champs.

## Règles à ajouter aux prompts OpenChamber / ChatGPT (pour `ciel_maison_*`)

1. **Ne change jamais le sens.** Condenser = dire la même chose en moins de mots. Si une phrase est retournée au positif, vérifie qu'elle dit toujours *qui fait quoi*. Interdit d'ajouter un conseil ou une idée absente de l'original.
2. **Chaque phrase a un sujet et un verbe, et le sujet est « tu » quand c'est toi qui agis.** Pas de phrase nominale (« Deux garde-fous, non négociables. »), pas de « X : Y » pour remplacer une explication. Pour neutraliser le genre, préfère un verbe à un adjectif (« tu manques d'énergie » plutôt que « fatigué·e »), jamais « inconnu de toi » ou « ta présence » comme faux sujet.
3. **Une image se garde avec sa phrase d'explication, ou ne se garde pas.** Ne remplace pas une image courante par un mot plus rare (« seuil », « faîte », « crête »). Le plus clair, pas le plus court : une phrase de plus vaut mieux qu'une phrase à décoder.
