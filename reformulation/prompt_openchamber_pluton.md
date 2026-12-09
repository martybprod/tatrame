Tu travailles dans le dépôt de **Ta Trame** (dossier ASTRO_PLUS_APP), une app d'astrologie en français.

## Ta tâche

Réécris les **12 entrées Pluton** (`pluton_1` à `pluton_12`) de la section `astre_maison` du fichier
`data/corpus/ciel_maison_3.json`. Chaque entrée a 5 champs : `resume`, `ou_ca_se_joue`, `au_quotidien`, `le_revers`, `pourquoi_c_est_personnel`.
Ne touche à rien d'autre : ni Uranus, ni Neptune, ni aucun autre fichier. Ne commite rien.

## Le but

Un texte en langage clair, chaleureux et aéré, que n'importe qui comprend à la première lecture.
On retire les redites, **jamais la clarté**.

## Les règles

1. **Ne change jamais le sens.** N'ajoute aucun conseil ni aucune idée absente de l'original.
2. **Chaque phrase a un sujet et un verbe**, et le sujet est « tu » quand c'est toi qui agis.
   Pas de phrase nominale, pas de « X : Y » télégraphique. Préfère un verbe à un adjectif.
3. **Pas d'image obscure.** Une image se garde avec sa phrase d'explication, ou ne se garde pas.
   Interdit : « ce terrain… », « la salle des machines », « le laboratoire de ta tête », « la clef du lieu »,
   « Saturé, … », « Loin d'une X, c'est Y », « La X y est étrangère », « X devient ici la salle de… ».
   Ne remplace jamais un mot courant par un mot plus rare.
4. **En positif.** Pas de « Ce n'est pas X, c'est Y », ni de « ça ne vient pas de… ». Dis ce qui EST.
5. **Tutoiement**, jamais de « vous » (même au pluriel : écris « à deux », « le groupe »…).
6. **Genre.** Quand un accord est inévitable, utilise un repère : `{attaché|attachée}`. Sinon, tourne la phrase
   sans accord. Pas de « seul », « en solo », « content », « prêt » sans repère.
7. **Français standard**, compris en France comme au Québec : ni régionalisme ni familier
   (pas de « boulot », « dingue », « capoter », « souper »). Pas de montant en euros ni en dollars.
8. **Longueur** : même nombre de mots ou un peu moins, champ par champ. Jamais plus de +10 %.
   Le `resume` reste sous 30 mots environ.
9. **Pas d'écho** entre les 4 champs d'une même entrée, ni d'une entrée à l'autre : varie les débuts
   (surtout ceux des `le_revers` : évite « Quand ce besoin prend trop de place » et « Poussé trop loin » en série).

## Vérification avant de rendre

```bash
./venv/bin/python outils/redites.py ciel_maison_3
./venv/bin/python -m pytest -q
```

Les tests doivent rester verts. En particulier, `test_la_profondeur_est_reelle` exige plus de 400 mots
par lecture signe + maison : ne raccourcis pas trop.

Relis chaque phrase réécrite **toute seule** : syntaxe, rattachement, sens.

## Ton rapport

Dis-moi en quelques lignes :
- les 12 entrées traitées ;
- le résultat de pytest ;
- les phrases dont tu doutes.

Ne prétends pas avoir fini ce que tu n'as pas fait.

## Leçons de Mars, Jupiter, Saturne, Uranus et Neptune (à appliquer d'emblée)

- **Les premières phrases** étaient presque toutes obscures : « Ta personne tient lieu de champ d'action »,
  « Ton jeu prend feu », « L'ennui tient au sas manquant ». Commence chaque champ par une phrase simple :
  « Ton énergie se dépense… », « Tu agis surtout… ».
- **« Le terrain », « le domaine de X », « le champ »** : à bannir comme sujet de phrase.
- **« on »** à la place de « tu » : écris « tu ».
- **Un mot ambigu dans l'original** (par exemple « l'argent compté, disputé ou tu », où « tu » vient du verbe taire) : garde le sens d'origine, ne devine pas.
- **Les listes** comme « le couple, les associés, les partenaires » ne se répètent pas mot pour mot d'un champ à l'autre.
- **Les résumés** de Jupiter restaient abstraits (« Ton jeu a du volume », « Ce qui s'élargit, c'est le domaine
  des ressources »). Un résumé nomme simplement ce que fait Pluton dans ce domaine de vie :
  « Tu vis de grandes transformations dans… », « Tu vas au fond des choses dans… ».
- **Pas de tic de remplacement des négations** : « X décrit mal ce mécanisme », « La paresse joue un rôle mineur ».
  Dis directement ce qui est.
- **Les adjectifs et participes qui s'accordent** passaient inaperçus : « méfiant », « le premier », « rejeté », « surpris », « libre et heureux ». Mets un repère `{surpris|surprise}` ou tourne la phrase (« éveille ta méfiance »).
- **Un résumé ne doit pas inventer une idée.** « Ton retrait demande autant d'efforts que le reste de ta vie » trahissait l'original. Garde l'idée de l'original, en plus simple.
- **Pas de phrase floue** comme « au point où tu peux croire qu'elle te concerne personnellement ». Si l'original dit « un retard qui semble personnel et ne l'est pas », écris-le clairement.
- **`pourquoi_c_est_personnel`** suit les mêmes règles : il explique pourquoi ce placement te concerne toi, en phrases simples.
- **Une même formule d'ouverture pour les 12 entrées** (« Tes ressources portent le besoin de neuf », « Ton jeu porte le besoin de neuf »…) : interdit. Chaque `ou_ca_se_joue` commence par une phrase simple et différente qui nomme le domaine de vie.
- **Pas de remplissage** du type « suivent cette marque, et la traduction est claire », « et ça produit une situation curieuse ».
- **Ne termine pas un `le_revers` par un conseil** absent de l'original (« Tu peux retrouver… », « Avec le temps, tu peux… »). Garde la chute de l'original.
- **Les listes reprises d'Uranus et Neptune** (« tes frères et sœurs s'il y en a », « ce que tu crées, ce qui t'amuse, tes amours », « les groupes que tu traverses ») : formule-les autrement.
- **Une même formule en 2e phrase** (« …portent l'imaginaire, et le résultat se voit nettement ») est aussi interdite : la répétition ne doit se cacher ni dans la 1re ni dans la 2e phrase.
- **Images obscures à éviter** : « l'argent se lit au flou », « la page garde un bord mou », « là où ça finit, la ligne manque ».
- **Adjectifs à surveiller** : « vidé », « doux », « distant », « imprécis », « insatisfait », « amoureux », « mystérieux », « emballé », « relié », « parti », « allé ».
