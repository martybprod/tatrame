"""La reformulation de « Ce que tu peux travailler » (data/corpus/a_travailler.json).

    python outils/reformulation_travailler.py exporter
        → reformulation/travailler-lot1.md à travailler-lot3.md, à coller dans ChatGPT
    Le retour va dans reformulation/travailler-lot1.reformule.md (même nom).
    python outils/reformulation_travailler.py integrer reformulation/travailler-lot1.reformule.md [--appliquer]
        → contrôles et rapport ; le corpus n'est écrit qu'avec --appliquer
"""
import json
import pathlib
import re
import sys

import reformulation_objectifs as base

CORPUS = base.RACINE / "data" / "corpus" / "a_travailler.json"
LOTS = (("soleil", "lune"), ("asc", "mercure"), ("venus", "mars"))
PLANETES = {"soleil": ("Soleil", "ce que la personne est au fond"), "lune": ("Lune", "ce dont elle a besoin"),
            "asc": ("Ascendant", "ce que les autres voient d'abord"),
            "mercure": ("Mercure", "sa façon de penser et de parler"),
            "venus": ("Vénus", "sa façon d'aimer"), "mars": ("Mars", "sa façon d'agir")}
SIGNES = {"belier": "Bélier", "taureau": "Taureau", "gemeaux": "Gémeaux", "cancer": "Cancer", "lion": "Lion",
          "vierge": "Vierge", "balance": "Balance", "scorpion": "Scorpion", "sagittaire": "Sagittaire",
          "capricorne": "Capricorne", "verseau": "Verseau", "poissons": "Poissons"}
CHAMPS = (("Force", "force"), ("Arrive", "arrive"), ("Avec toi", "avec_toi"), ("Avec les autres", "avec_les_autres"))
MOTS_PHRASE, MOTS_QUESTION = 30, 18

CONSIGNES = f"""## Consignes, à lire avant tout

Ces textes viennent de **Ta Trame**, une app d'astrologie et de développement personnel. Dans son portrait, la personne
lit d'abord comment elle fonctionne. Ensuite vient cette partie, « Ce que tu peux travailler », qui a quatre lignes :

- **Force** : ce qu'elle fait déjà bien ;
- **Arrive** : ce qui peut parfois lui arriver, dit sans reproche ;
- **Avec toi** : une question pour elle-même ;
- **Avec les autres** : une question sur ses liens.

Elle choisit une question et l'emporte dans son carnet, où elle écrit son propre objectif.

**Ta tâche : reformuler chaque ligne pour qu'elle sonne juste, comme si une personne attentive la disait à voix haute.**
Laisse un texte tel quel s'il est déjà très bon.

**Le ton**
1. **Invite, ne dirige jamais.** Aucun ordre, aucune tâche, aucun conseil : pas de « tu dois », « il faut », « essaie ».
2. **Aucun reproche, aucun verdict.** Garde les « parfois », « il t'arrive », « tu peux » : ils laissent la porte ouverte.
3. **Ne suppose rien.** La personne n'a peut-être ni couple, ni enfant, ni emploi, ni parents.
4. **De vraies questions ouvertes**, délicates et chaleureuses. Rien de scolaire, rien de thérapeutique.

**La langue**
5. **Mots de tous les jours**, compris à la première lecture. Aucune image à décoder.
6. **Aussi simple que l'original, ou plus simple.** Si ta version est plus longue sans être plus claire, garde l'original.
7. **On sait toujours de qui on parle.** N'écris jamais « l'autre » ; pas de « il » ou de « ils » sans dire qui c'est.
8. **Français standard**, naturel en France comme au Québec, et tutoiement partout.
9. **Évite les mots qui s'accordent avec la personne.** S'il le faut, garde la forme {{masculin|féminin}}, comme {{fier|fière}}.
10. **Varie les tournures** d'un texte à l'autre. Aucun tiret long (—), aucun deux-points.

**Les limites**
11. **Garde l'idée.** Ne change ni le sujet ni le sens.
12. **Force** et **Arrive** : une ou deux phrases, {MOTS_PHRASE} mots au plus en tout.
13. **Questions** : une seule phrase, {MOTS_QUESTION} mots au plus. Deux questions ne doivent jamais se ressembler.
14. Si un texte te paraît mal posé, écris dessous une ligne `Note : À REVOIR, pourquoi` plutôt que de deviner.

**Le format de retour**
- Rends toute ta réponse dans **un seul bloc de code Markdown** (entre ```markdown et ```), sans recopier ces consignes.
- Garde les lignes `#### [identifiant]` telles quelles, et les étiquettes `Force :`, `Arrive :`, `Avec toi :` et `Avec les autres :`.
- Un texte par ligne. Rends tous les éléments, même ceux que tu ne changes pas.
"""


def _lire(v, cle):
    return v[cle]["question"] if cle.startswith("avec") else v[cle]


def _ecrire(v, cle, texte):
    if cle.startswith("avec"):
        v[cle]["question"] = texte
    else:
        v[cle] = texte


def _du_lot(textes, n):
    return [c for c in textes if c.split("_")[0] in LOTS[n - 1]]


def exporter(dossier=base.DOSSIER):
    textes = json.loads(CORPUS.read_text())["a_travailler"]
    for n in range(1, len(LOTS) + 1):
        lignes = [f"# Ta Trame, « Ce que tu peux travailler », lot {n} sur {len(LOTS)}", "", CONSIGNES, "## Les textes", ""]
        for cle in _du_lot(textes, n):
            astre, signe = cle.split("_")
            lignes += [f"#### [travailler:{cle}] {PLANETES[astre][0]} en {SIGNES[signe]}, {PLANETES[astre][1]}", ""]
            for etiquette, c in CHAMPS:
                lignes += [f"{etiquette} : {_lire(textes[cle], c)}", ""]
        f = dossier / f"travailler-lot{n}.md"
        f.write_text("\n".join(lignes))
        print(f"{f.name} : {len(_du_lot(textes, n))} éléments")


def _retour(texte):
    elements, courant = {}, None
    for l in texte.splitlines():
        if t := re.match(r"\W*\[travailler:([a-z]+_[a-z]+)\]", l.strip()):
            courant = elements.setdefault(t.group(1), {})
        elif courant is not None and (c := re.match(r"\W*(Force|Arrive|Avec toi|Avec les autres|Note)\W*?\s*:\W*?\s+(.+)$", l.strip())):
            courant[c.group(1)] = base._propre(c.group(2))
    return elements


def _refus(cle, texte):
    r, n = [], base.redites._norm(texte)
    mots = len(re.sub(r"\{[^}]*\}", "x", re.sub(r"[?«»]", "", texte)).split())
    question = cle.startswith("avec")
    if mots > (MOTS_QUESTION if question else MOTS_PHRASE):
        r.append(f"{mots} mots")
    if question and not re.search(r"\?( »)?$", texte):
        r.append("pas une question")
    if not question and "?" in texte:
        r.append("une question à la place d'une phrase")
    if re.search(r"[—–:]", texte):
        r.append("tiret long ou deux-points")
    if re.search(r"(?<!rendez-)(?<!rendez )(?<!entre )\bvous\b|\bvos\b", n):
        r.append("vouvoiement")
    if re.search(r"\b(tu dois|tu devrais|devrais-tu|dois-tu|il faut|faudrait|prends le temps|essaie)\b", n):
        r.append("ton directif")
    if re.search(r"\bl'autre\b", n):
        r.append("« l'autre » : on ne sait pas de qui on parle")
    return r


def integrer(chemin, appliquer=False):
    chemin = pathlib.Path(chemin)
    if not chemin.name.endswith(".reformule.md"):
        sys.exit("Le fichier à intégrer doit finir par .reformule.md")
    d, idees = json.loads(CORPUS.read_text()), base._idees()
    textes, retour = d["a_travailler"], _retour(chemin.read_text())
    if not retour:
        sys.exit("Aucun élément « #### [travailler:…] » trouvé dans le retour.")
    lot = re.search(r"lot(\d)", chemin.name)
    attendus = _du_lot(textes, int(lot.group(1))) if lot else list(retour)
    refuses, changes, notes, idem = [f"- **{c}** : identifiant inconnu" for c in retour if c not in textes], [], [], 0
    manquants = [f"- {c} ({e})" for c in attendus for e, _ in CHAMPS if e not in retour.get(c, {})]
    for cle, recu in retour.items():
        if cle not in textes:
            continue
        if "Note" in recu:
            notes.append(f"- **{cle}** : {recu['Note']}")
        for etiquette, champ in CHAMPS:
            avant, neuf = _lire(textes[cle], champ), recu.get(etiquette)
            if neuf is None:
                continue
            if neuf == avant:
                idem += 1
                continue
            raisons = _refus(champ, neuf)
            if champ.startswith("avec") and any(
                    base.redites._norm(_lire(v, c)) == base.redites._norm(neuf) for k, v in textes.items()
                    for c in ("avec_toi", "avec_les_autres") if (k, c) != (cle, champ)):
                raisons.append("question déjà posée ailleurs")
            if raisons:
                refuses.append(f"- **{cle}** ({etiquette}), {' ; '.join(raisons)}\n  - proposé : {neuf}")
                continue
            source = textes[cle][champ]["source_idee"] if champ.startswith("avec") else None
            changes.append(f"- **{cle}** ({etiquette})\n  - avant : {avant}\n  - après : {neuf}"
                           + (f"\n  - idée {source} : {idees.get(source, '?')}" if source else ""))
            _ecrire(textes[cle], champ, neuf)
    bilan = (f"Changés : {len(changes)} · inchangés : {idem} · refusés : {len(refuses)} · "
             f"manquants : {len(manquants)}" + ("" if appliquer else " (rien n'est écrit)"))
    rapport = [f"# Rapport, {chemin.name}", "", bilan, ""]
    for titre, lignes in (("Refusés", refuses), ("Manquants", manquants), ("Notes de ChatGPT", notes),
                          ("À relire un par un : le ton, le sens, le lien avec l'idée", changes)):
        if lignes:
            rapport += [f"## {titre}", "", *lignes, ""]
    chemin.with_name(chemin.name.replace(".reformule.md", ".rapport.md")).write_text("\n".join(rapport))
    if appliquer:
        CORPUS.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n")
    print(bilan)
    return {"changes": len(changes), "inchanges": idem, "refuses": len(refuses), "manquants": len(manquants)}


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["exporter"]:
        exporter()
    elif a[:1] == ["integrer"] and len(a) >= 2:
        integrer(a[1], "--appliquer" in a)
    else:
        print(__doc__)
