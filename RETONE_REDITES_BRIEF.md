# Brief de chaîne — passe « anti-redites » : Le Portrait (Ta Trame)

> **Statut** : outil + 2 pilotes posés par Claude Code (2026-12-04), **en attente de validation de Martin**.
> À exécuter dans **OpenChamber** (la rédaction), puis Claude Code relit et lance les tests.
> Cibles, dans l'ordre : `data/corpus/nombres_detail.json` (Caps 1 à 33, sauf Cap 1 déjà fait),
> puis `ciel_signe_1.json`, `ciel_signe_2.json`, `ciel_signe_3.json`, `ciel_maison_1/2/3.json`.
> Suit `data/corpus/CHARTE.md`, le skill `langage-clair` et `PLAN_LANGAGE_CLAIR.md`.

## 0. Le but en une phrase
Retirer ce qui se répète sans rien apporter, et garder tout ce qui rend le texte chaleureux,
concret et agréable à lire.

Le texte final reste **aéré** : des phrases courtes, des scènes, de l'air entre les idées.
On vise environ **15 à 25 % de mots en moins**, jamais plus. Un texte sec ou télégraphique est un raté.

## 1. Ce qu'on retire
1. **La redite dans un même texte.** Une idée dite deux fois avec d'autres mots : on garde la
   meilleure des deux. Un mot plein qui revient trois fois : on varie ou on regroupe.
2. **La redite sur un même écran.** Le Portrait affiche ensemble le Cap (`nombres_detail`) et les
   astres (`ciel_signe_*`, `ciel_maison_*`). Une scène déjà prise ailleurs (le robinet, la file à la
   caisse, « tu ne l'ajoutes pas à une liste », l'irritation « dans la nuque ») ne revient pas.
   Chaque texte garde ses propres scènes.
3. **Les ouvertures-réflexes.** « Mardi, dix heures. », « Le soir, … » au début de chaque
   `au_quotidien` : on varie le décor (épicerie, restaurant, bureau, auto, cuisine…).
4. **Les formules-tampons** (liste complète dans `outils/redites.py`, `FORMULES`) :
   « tu es en train d'apprendre à », « ce qu'ils ne voient pas » / « ne voient pas non plus »,
   « on t'a peut-être appris que », « ce qui se joue au fond, c'est », « de l'intérieur, ça se sent
   comme », « rien à voir avec », « c'est autre chose », « le paradoxe vaut d'être connu ».
5. **Les tournures négatives.** « Ce n'est pas X, c'est Y », « ça ne vient pas de… », « n'est pas un
   échec / un verdict » : on dit directement Y, ce qui EST. Règle ferme de Ta Trame.

## 2. Ce qu'on garde
- Le **fond** : le constat juste, les scènes concrètes, l'explication du « pourquoi ».
- Le **tutoiement**, la chaleur, l'image limpide (une par texte au plus).
- La **structure** des champs (mêmes clés, même rôle pour chaque champ).
- Les **listes rythmées** qui donnent de l'air (« Lancer, défricher, ouvrir une porte… »).
- La **fin tournée vers l'avant** (`le_piege` / `le_revers` finissent sur le don, voir
  `RETONE_TON_V2_BRIEF.md`).
- Le **gender-safe** : pas d'adjectif accordé pour décrire la personne quand on peut l'éviter.

## 2 bis. Chaque phrase modifiée reste correcte et limpide
Relis chaque phrase retouchée SEULE, à voix haute : syntaxe juste, sens identique, aucun
rattachement ambigu. Contre-exemple réel (Cap 1, 2026-12-04) : « tu prends le premier paquet
correct au lieu de comparer les prix » est devenu « le premier paquet qui convient sans comparer
les prix » — on lit que c'est le paquet qui ne compare pas. Dans le doute, garde l'original.
Le rapport d'intégration (`outils/reformulation.py integrer`) liste désormais chaque phrase
nouvelle avec sa phrase d'origine : Claude Code les relit une par une avant `--appliquer`.

## 3. Pilotes-étalons (déjà écrits)
- `nombres_detail.json` → `cap.1` (tous les champs).
- `ciel_signe_1.json` → `astre_signe.soleil_belier` (tous les champs).

Exemple tiré du Cap 1, `le_mouvement` :
- ❌ « De l'extérieur, ça ressemble à de l'impatience. C'est autre chose. C'est une façon de penser.
  […] Cette poussée ne vient pas d'un désir de gagner. Elle vient d'un besoin plus simple. »
- ✅ « De l'extérieur, on croit à de l'impatience. En fait, c'est ta façon de penser. […] Au fond,
  tu veux que ta décision soit vraiment la tienne. »

Exemple tiré du Cap 1, `avec_les_autres` :
- ❌ « Ce qu'ils ne voient pas, c'est ce qui se passe avant. Tu n'es pas en train d'imposer […]
  Ils ne voient pas non plus que… Ça n'a rien à voir avec l'orgueil. »
- ✅ « Ce qui leur échappe, c'est ce qui se passe avant. Tu cherches surtout à rester en vie […]
  Et te faire devancer te touche plus qu'on le croit. »

## 4. Contrôle (Claude Code, après chaque fichier)
```bash
./venv/bin/python outils/redites.py nombres_detail   # liste les textes encore signalés
./venv/bin/python -m pytest -q                        # style + cliquet
./venv/bin/python outils/redites.py --cliquet        # abaisse les plafonds une fois validé
```
Un signalement n'oblige pas à réécrire : un mot répété peut être voulu. L'outil montre où regarder.

## 5. Touche finale (Martin + ChatGPT)
Après OpenChamber et la relecture de Claude Code : par lot (un Cap, un astre), Claude Code donne
à Martin le texte + un prompt prêt à coller ; Martin le passe dans ChatGPT et colle la réponse ;
Claude Code l'intègre dans le JSON, relance `outils/redites.py` et `pytest`.
