"""Touche finale par l'outil de reformulation externe (ChatGPT) — même recette que MOC.

1. EXPORT  : un lot = un fichier Markdown (consignes + éléments), à coller dans ChatGPT.
       python outils/reformulation.py exporter nombres_detail cap 1 2 3
   → reformulation/nombres_detail-cap-1-2-3.md
2. RETOUR  : Martin colle la réponse de ChatGPT dans le même dossier, nommée
   `<lot>.reformule.md` (même nom, suffixe .reformule.md).
3. INTÉGRER : contrôles automatiques, puis écriture dans le JSON + rapport.
       python outils/reformulation.py integrer reformulation/nombres_detail-cap-1-2-3.reformule.md
       python outils/reformulation.py integrer … --appliquer
   Sans --appliquer : simple rapport (rien n'est écrit).
   Rapport : `<lot>.rapport.md` (seuls les refus sont à relire par Martin).

Format d'un élément :
    #### [nombres_detail:cap:1] Cap 1 — l'initiative
    Résumé : …une seule ligne…
    Le mouvement : …
"""
import json
import pathlib
import re
import sys

RACINE = pathlib.Path(__file__).resolve().parents[1]
CORPUS = RACINE / "data" / "corpus"
DOSSIER = RACINE / "reformulation"
sys.path.insert(0, str(RACINE / "outils"))
import redites  # noqa: E402

# Étiquette lisible ↔ clé JSON. L'ordre est celui de l'affichage.
ETIQUETTES = {
    "resume": "Résumé",
    "le_mouvement": "Le mouvement",
    "au_quotidien": "Au quotidien",
    "avec_les_autres": "Avec les autres",
    "les_canaux": "Les canaux",
    "le_piege": "Le piège",
    "si_tu_ne_te_reconnais_pas": "Si tu ne te reconnais pas",
    "comment_ca_marche": "Comment ça marche",
    "le_revers": "Le revers",
    "ou_ca_se_joue": "Où ça se joue",
    # transits_lents (2026-12-07)
    "en_bref": "En bref",
    "ce_qui_se_passe": "Ce qui se passe",
    "de_quoi_il_s_agit": "De quoi il s'agit",
    "ce_qui_arrive_souvent": "Ce qui arrive souvent",
    "ce_qui_aide": "Ce qui aide",
    "quand_ca_se_termine": "Quand ça se termine",
    # aspects_1 à aspects_4 (2026-12-18)
    "texte": "Texte",
    # annees_detail (2026-12-18)
    "ce_qui_nuit": "Ce qui nuit",
    "la_place_dans_le_cycle": "Ta place dans le cycle",
    "comment_savoir_que_c_est_reussi": "Comment savoir que ça a marché",
}
CLES = {v: k for k, v in ETIQUETTES.items()}

CONSIGNES = """## Consignes pour l'outil de reformulation — à lire avant tout

Ces textes viennent de **Ta Trame**, une app d'astrologie, de numérologie et de tarot en français standard, compris en France comme au Québec.
Ils ont déjà été retravaillés une fois. Ta tâche : **la touche finale**, pour qu'ils soient très agréables à lire.

**Relis CHAQUE champ avec ces critères et améliore-le. Laisse un texte tel quel seulement s'il les respecte déjà tous.**

1. **Langage clair, chaleureux.** Une idée par phrase, mots de tous les jours, verbes actifs, le sujet d'abord.
   Le lecteur comprend à la première lecture. Le ton reste celui d'un ami lucide et bienveillant.
2. **Retire les redites, pas la chaleur.** Une idée dite deux fois : garde la meilleure. Un mot plein qui revient
   trois fois : varie. Mais garde les scènes concrètes, les exemples et les explications. Le texte reste **aéré** :
   jamais compact, jamais télégraphique, jamais sec.
   **RÈGLE ABSOLUE DE LONGUEUR : ne rallonge JAMAIS un texte.** Chaque champ a un plafond de mots, donné dans
   la liste « Plafonds » plus bas. Compte tes mots avant de rendre ta version. Au-dessus du plafond, elle est
   refusée automatiquement et tout ton travail sur ce champ est perdu. Pour clarifier, remplace : ne rajoute pas.
3. **Dis ce qui EST, jamais ce que ce n'est pas.** Pas de « Ce n'est pas X, c'est Y », pas de « ça ne vient pas de… »,
   pas de « ce n'est pas un verdict / un échec ». Formule directement en positif.
3b. **Ne change jamais le sens.** Interdit d'ajouter un conseil ou une idée absente de l'original.
3c. **Chaque phrase a un sujet et un verbe**, et le sujet est « tu » quand c'est toi qui agis. Pas de phrase
   nominale, pas de « X : Y » télégraphique. Préfère un verbe à un adjectif (« tu manques d'énergie »).
3d. **Une image se garde avec sa phrase d'explication, ou ne se garde pas.** Ne remplace jamais un mot courant
   par un mot plus rare. Le plus clair, pas le plus court.
4. **Évite ces formules toutes faites** : « tu es en train d'apprendre à », « ce qu'ils ne voient pas »,
   « ils ne voient pas non plus », « on t'a peut-être appris que », « ce qui se joue au fond, c'est »,
   « de l'intérieur, ça se sent comme », « rien à voir avec », « c'est autre chose », « le paradoxe vaut d'être connu ».
5. **Pas de tic d'écriture** : pas de tiret cadratin (—) pour faire une chute, peu de deux-points, pas de phrase-choc
   à la fin de chaque paragraphe. Une seule image par texte, simple à comprendre.
6. **Québécois d'abord**, sans joual (« pantoute », « pogner ») ni tic de France (« du coup », « un truc », « bosser »).
   **Tutoiement** partout.
7. **Neutre en genre** : n'accorde aucun adjectif qui décrit la personne (« seul », « prêt », « fatigué »…) quand on peut
   l'éviter ; préfère un verbe ou une autre tournure. Surtout « seul » : écris « en solo », « sans personne »,
   « dans ta bulle », « de ton côté ». Et « tu es posé / calme / doux » devient « le calme revient », etc.
7b. **Repères d'accord `{masculin|féminin}`** : si un texte contient `{attaché|attachée}` (ou une 3e forme
   `{attaché|attachée|lié de près}`, ou `{b:prêt|prête}` pour l'autre personne), garde-le TEL QUEL avec ses accolades
   et ses barres : l'app choisit la forme selon le genre. Tu peux en écrire un plutôt que tordre une phrase.
8. **Même fond** : ne change pas le sens, n'ajoute aucune idée, aucune prédiction, aucun conseil médical.
   Un « piège » ou un « revers » finit toujours sur une note tournée vers l'avant.
9. **Chaque phrase modifiée doit rester correcte et limpide.** Relis-la seule, à voix haute : syntaxe juste,
   sens identique à l'original, aucun rattachement ambigu (ex. « le paquet qui convient sans comparer » :
   qui ne compare pas ?). Dans le doute, garde la phrase d'origine.
10. Si un champ te paraît mal posé, écris sous lui une ligne `Note : À REVOIR — pourquoi` plutôt que de deviner.

**Format de retour** (c'est ce qui permet de reprendre ton travail) :
- **Rends toute ta réponse dans UN SEUL bloc de code Markdown** (entre ```markdown et ```).
- Garde les lignes de titre `#### [identifiant]` telles quelles, et les étiquettes (`Résumé :`, `Le mouvement :`…).
- Réécris le texte après les deux-points, **sur une seule ligne par champ**. Tu peux omettre un champ que tu ne changes pas.
- N'ajoute, ne fusionne et ne déplace aucun élément.
"""


def _charger(stem):
    return json.loads((CORPUS / f"{stem}.json").read_text())


def _indent(stem):
    """Indentation d'origine du fichier (1 ou 2 espaces) — pour un diff propre."""
    for ligne in (CORPUS / f"{stem}.json").read_text().splitlines()[1:3]:
        n = len(ligne) - len(ligne.lstrip(" "))
        if n:
            return n
    return 2


def _ecrire(stem, donnees):
    (CORPUS / f"{stem}.json").write_text(
        json.dumps(donnees, ensure_ascii=False, indent=_indent(stem)) + "\n")


def exporter(stem, section, cles):
    d = _charger(stem)
    DOSSIER.mkdir(exist_ok=True)
    nom = f"{stem}-{section}-{'-'.join(cles)}"
    lignes = [f"# Ta Trame — {stem} · {section} {', '.join(cles)}", "",
              f"*Fichier `{nom}.md` : renvoie-le en entier, mêmes identifiants.*", "", CONSIGNES,
              "## Ce lot", "",
              "Les textes d'un même élément s'affichent ensemble, sur le même écran : "
              "évite qu'ils se répètent entre eux.", ""]
    plafonds = ["**Plafonds de mots (à ne jamais dépasser) :**", ""]
    for c in cles:
        e = d[section][c]
        plafonds.append(f"- {c} : " + " · ".join(
            f"{et} ≤ {len(e[k].split())}" for k, et in ETIQUETTES.items() if isinstance(e.get(k), str)))
    lignes += plafonds + [""]
    n = 0
    for c in cles:
        e = d[section][c]
        titre = e.get("en_un_mot", "")
        lignes += [f"#### [{stem}:{section}:{c}] {section.capitalize()} {c}" + (f" — {titre}" if titre else ""), ""]
        for k, et in ETIQUETTES.items():
            if isinstance(e.get(k), str):
                lignes += [f"{et} : {e[k]}", ""]
                n += 1
    f = DOSSIER / f"{nom}.md"
    if len(f.name) > 120:   # neuf clés d'aspects dépassent la limite du système
        f = f.with_name(f"{stem}-{cles[0]}-et-{len(cles) - 1}-autres.md")
    f.write_text("\n".join(lignes))
    print(f"{f.relative_to(RACINE)} — {len(cles)} éléments, {n} champs")


def _lire_retour(chemin):
    txt = pathlib.Path(chemin).read_text()
    # Le bloc de code ENGLOBANT : de la première ligne ``` à la dernière (les
    # consignes recopiées contiennent elles-mêmes « ```markdown »).
    lignes = txt.splitlines()
    bornes = [i for i, l in enumerate(lignes) if l.strip().startswith("```")]
    if len(bornes) >= 2:
        txt = "\n".join(lignes[bornes[0] + 1:bornes[-1]])
    txt = txt.replace("\\####", "####")
    elements = {}
    courant = champ = None
    for ligne in txt.splitlines():
        # Le « #### » se perd parfois au copier-coller : on accepte « [id] » seul en début de ligne.
        t = re.match(r"(?:#+\s*)?\[([a-z_0-9]+:[a-z_0-9]+:[a-z_0-9-]+)\]", ligne.strip())
        if t:
            courant, champ = elements.setdefault(t.group(1), {}), None
            continue
        if courant is None:
            continue
        c = re.match(r"\s*([^:]{3,40}?)\s*:\s+(.+)$", ligne)
        if c and c.group(1) in CLES:
            champ = CLES[c.group(1)]
            courant[champ] = c.group(2).strip()
        elif c and c.group(1).lower() == "note":
            champ = None
            courant.setdefault("_notes", []).append(c.group(2).strip())
        elif champ and ligne.strip() and not re.match(r"\s*(?:---+|#+\s)", ligne):
            # Un champ peut compter plusieurs paragraphes (annees_detail).
            courant[champ] += "\n\n" + ligne.strip()
    return elements


def _controles(avant, apres):
    """Liste des raisons de refus (vide = accepté)."""
    r = []
    na, nb = len(avant.split()), len(apres.split())
    if nb < 0.6 * na:
        r.append(f"trop condensé ({na} → {nb} mots, plus de 40 % en moins)")
    if nb > 1.2 * na:
        r.append(f"allongé ({na} → {nb} mots)")
    n = redites._norm(apres)
    f = [x for x in redites.FORMULES if x in n and x not in redites._norm(avant)]
    if f:
        r.append("formule toute faite ajoutée : " + ", ".join(f))
    if len(redites.NEGATIVES.findall(n)) > len(redites.NEGATIVES.findall(redites._norm(avant))):
        r.append("tournure négative ajoutée")
    if "—" in apres and "—" not in avant:
        r.append("tiret cadratin ajouté")
    if re.search(r"\b(du coup|un truc|bosser|pantoute|pogner)\b", n):
        r.append("tic de langue (du coup / truc / bosser / joual)")
    if re.search(r"\b(vous|votre|vos)\b", n) and not re.search(r"\b(vous|votre|vos)\b", redites._norm(avant)):
        r.append("vouvoiement")
    return r


def _phrases(t):
    return [p.strip() for p in re.split(r"(?<=[.!?])\s+", t) if p.strip()]


def _phrases_changees(ident, etiquette, avant, apres):
    """Phrases de `apres` absentes de `avant`, chacune avec la plus proche d'origine."""
    import difflib
    anciennes = _phrases(avant)
    lignes = []
    for p in _phrases(apres):
        if p in anciennes:
            continue
        proche = difflib.get_close_matches(p, anciennes, n=1, cutoff=0.3)
        lignes += [f"- **{ident} · {etiquette}**", f"  - avant : {proche[0] if proche else '(nouvelle)'}",
                   f"  - après : {p}"]
    return lignes


def integrer(chemin, appliquer=False):
    if not str(chemin).endswith(".reformule.md"):   # sinon le rapport écraserait le lot
        sys.exit("Le fichier à intégrer doit finir par .reformule.md")
    chemin = pathlib.Path(chemin)
    retour = _lire_retour(chemin)
    if not retour:
        sys.exit("Aucun élément « #### [identifiant] » trouvé dans le retour.")
    par_fichier = {}
    rapport = [f"# Rapport — {chemin.name}", ""]
    acc = ref = idem = 0
    relire = []
    for ident, champs in retour.items():
        stem, section, cle = ident.split(":")
        d = par_fichier.setdefault(stem, _charger(stem))
        e = d.get(section, {}).get(cle)
        if e is None:
            rapport.append(f"- **{ident}** : identifiant inconnu — ignoré")
            continue
        for n in champs.pop("_notes", []):
            rapport.append(f"- **{ident}** · note de l'outil : {n}")
        for k, neuf in champs.items():
            if k not in e:
                rapport.append(f"- **{ident} · {ETIQUETTES[k]}** : champ absent de l'original — ignoré")
                continue
            if neuf == e[k]:
                idem += 1
                continue
            raisons = _controles(e[k], neuf)
            if raisons:
                ref += 1
                rapport += [f"- **{ident} · {ETIQUETTES[k]}** — REFUSÉ : {' ; '.join(raisons)}",
                            f"  - proposé : {neuf}", ""]
            else:
                acc += 1
                relire += _phrases_changees(ident, ETIQUETTES[k], e[k], neuf)
                e[k] = neuf
    rapport[1:1] = [f"Appliqués : {acc} · inchangés : {idem} · refusés : {ref}"
                    + ("" if appliquer else " — (simulation : rien n'est écrit)"), ""]
    if relire:
        # Les contrôles automatiques mesurent la forme, pas le sens : chaque phrase
        # nouvelle est relue seule (syntaxe, rattachements, sens) avant d'appliquer.
        rapport += ["", "## Phrases nouvelles à relire une par une (sens et syntaxe)", ""] + relire
    sortie = chemin.with_name(chemin.name.replace(".reformule.md", ".rapport.md"))
    sortie.write_text("\n".join(rapport) + "\n")
    if appliquer:
        for stem, d in par_fichier.items():
            _ecrire(stem, d)
    print("\n".join(rapport[:3]))
    print(f"Rapport : {sortie.relative_to(RACINE) if sortie.is_relative_to(RACINE) else sortie}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["exporter"] and len(a) >= 4:
        exporter(a[1], a[2], a[3:])
    elif a[:1] == ["integrer"] and len(a) >= 2:
        integrer(a[1], "--appliquer" in a)
    else:
        print(__doc__)
