"""La reformulation des questions de la semaine (data/corpus/objectifs.json).

Même recette que outils/reformulation.py, pour des textes très courts : une
question se juge sur son ton, pas sur son nombre de mots.

    python outils/reformulation_objectifs.py exporter
        → reformulation/objectifs-lot1.md à objectifs-lot4.md, à coller dans ChatGPT
    Le retour va dans reformulation/objectifs-lot1.reformule.md (même nom).
    python outils/reformulation_objectifs.py integrer reformulation/objectifs-lot1.reformule.md
        → contrôles et rapport ; rien n'est écrit dans le corpus
    python outils/reformulation_objectifs.py integrer … --appliquer
        → écrit dans le corpus et dans PILOTES_OBJECTIFS.md

Le rapport met l'idée du corpus à côté de chaque question changée : la nouvelle
question doit encore venir de cette idée.
"""
import json
import pathlib
import re
import sys

RACINE = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "outils"))
import redites  # noqa: E402

CORPUS = RACINE / "data" / "corpus" / "objectifs.json"
DOSSIER = RACINE / "reformulation"
PILOTES = RACINE / "PILOTES_OBJECTIFS.md"
CARTES = RACINE.parent / "_distillation" / "cartes_de_concepts.md"

#: L'app écrit elle-même ces débuts : on les montre à ChatGPT pour qu'il juge
#: une phrase entière, puis on les retire au retour.
DEBUT_TEMPS = "Ton mois est un temps "
DEBUT_LIEU = "La nouvelle Lune passe jeudi dans "

PHASES = {"nouvelle": "Nouvelle Lune, ce qui pourrait commencer",
          "premier_quartier": "Premier quartier, ce qui aiderait à avancer",
          "pleine": "Pleine Lune, ce qui se voit clairement",
          "dernier_quartier": "Dernier quartier, ce qu'on pourrait alléger"}
LOTS = (("nombres", "12345"), ("nombres", "6789"),
        ("maisons", [str(m) for m in range(1, 7)]),
        ("maisons", [str(m) for m in range(7, 13)]))
MOTS_QUESTION, MOTS_TEMPS, MOTS_LIEU = 18, 14, 14

CONSIGNES = f"""## Consignes, à lire avant tout

Ces questions viennent de **Ta Trame**, une app d'astrologie, de numérologie et de développement personnel.
Chaque lundi, l'app en montre deux ou trois. Elles aident la personne à trouver **son propre objectif** de la
semaine, qu'elle écrit ensuite avec ses mots.

**Ta tâche : reformuler chaque question et chaque phrase de contexte pour qu'elles sonnent juste, comme si une
personne attentive les posait à voix haute.** Laisse un texte tel quel s'il est déjà très bon.

**Le ton**
1. **Invite, ne dirige jamais.** Aucun ordre, aucune tâche, aucun conseil : pas de « tu dois », « il faut »,
   « essaie », « prends le temps de ».
2. **Ne suppose rien.** La personne n'a peut-être ni couple, ni enfant, ni emploi, ni parents, ni problème.
   Quand le sujet est délicat ou peut manquer dans une vie, « Y a-t-il… » laisse la porte ouverte.
3. **Une vraie question ouverte**, à laquelle on a envie de répondre. Rien de scolaire, rien de thérapeutique.
4. **Délicat et chaleureux**, sans être mièvre ni solennel.

**La langue**
5. **Mots de tous les jours**, compris à la première lecture. Aucune image à décoder, aucun mot rare.
5b. **Aussi simple que l'original, ou plus simple.** Évite les tournures de formulaire : « dans quel domaine »,
   « quel aspect de », « de façon particulière », « réalisation », « activité physique ». Garde les mots concrets et
   chaleureux de l'original. Si ta version est plus longue sans être plus claire, garde l'original.
6. **Français standard**, naturel en France comme au Québec : ni régionalisme, ni expression familière.
7. **Tutoiement** partout.
8. **Évite les adjectifs qui s'accordent avec la personne** (« prêt », « seul », « fier ») : préfère un verbe ou
   un nom (« ta fierté »).
9. **Varie les tournures.** Plus de la moitié des questions contiennent « aimerais ». Garde-le là où il est le plus
   doux et trouve d'autres façons de dire ailleurs, sans devenir plus directif.
10. Dis les choses en positif. Aucun tiret long (—), aucun deux-points.

**Les limites**
11. **Garde l'idée.** Le titre de chaque élément dit de quoi parle la question. Ne change ni le sujet ni le sens.
12. **Une seule phrase par question**, {MOTS_QUESTION} mots au plus, qui finit par un point d'interrogation.
13. **Contexte** : garde exactement le début « {DEBUT_TEMPS.strip()} » et change seulement la suite ({MOTS_TEMPS} mots au plus).
    L'app écrit aussi « Ton année est un temps » devant la même suite : elle doit convenir aux deux.
14. **Domaine** : garde exactement le début « {DEBUT_LIEU.strip()} » et change seulement la suite ({MOTS_LIEU} mots au plus).
15. **Deux questions ne doivent jamais se ressembler.** La question ne répète pas non plus les mots de son contexte.
16. Si une question te paraît mal posée, écris sous elle une ligne `Note : À REVOIR, pourquoi` plutôt que de deviner.

**Le format de retour**
- Rends toute ta réponse dans **un seul bloc de code Markdown** (entre ```markdown et ```), sans recopier ces consignes.
- Garde les lignes `#### [identifiant]` telles quelles, et les étiquettes `Contexte :`, `Domaine :` et `Question :`.
- Un texte par ligne. Rends tous les éléments, même ceux que tu ne changes pas.
"""


def _elements(d, section, cles):
    """(identifiant, titre, [(étiquette, début, objet, clé)]) dans l'ordre de lecture."""
    for c in cles:
        if section == "nombres":
            for planete, f in d["nombres"][c].items():
                yield (f"objectifs:nombres:{c}-{planete}", f"Nombre {c}, {f['facette']}",
                       [("Contexte", DEBUT_TEMPS, f, "temps"), ("Question", "", f, "question")])
        else:
            m = d["maisons"][c]
            yield (f"objectifs:maisons:{c}-lieu", f"Maison {c}, le domaine",
                   [("Domaine", DEBUT_LIEU, m, "lieu")])
            for phase, esprit in PHASES.items():
                for i, q in enumerate(m[phase], 1):
                    yield (f"objectifs:maisons:{c}-{phase}-{i}", f"Maison {c}, {esprit}",
                           [("Question", "", q, "question")])


def _tous(d):
    return {ident: champs for section, cles in LOTS
            for ident, _, champs in _elements(d, section, cles)}


def _fin(debut, texte):
    """Le point final des phrases que l'app complète n'est pas dans le corpus."""
    return debut + texte + ("." if debut else "")


def exporter(dossier=DOSSIER):
    d = json.loads(CORPUS.read_text())
    dossier.mkdir(exist_ok=True)
    faits = []
    for n, (section, cles) in enumerate(LOTS, 1):
        elements = list(_elements(d, section, cles))
        lignes = [f"# Ta Trame, les questions de la semaine, lot {n} sur {len(LOTS)}", "",
                  CONSIGNES, "## Les textes", ""]
        for ident, titre, champs in elements:
            lignes += [f"#### [{ident}] {titre}", ""]
            for etiquette, debut, objet, cle in champs:
                lignes += [f"{etiquette} : {_fin(debut, objet[cle])}", ""]
        f = dossier / f"objectifs-lot{n}.md"
        f.write_text("\n".join(lignes))
        faits.append(f)
        print(f"{f.name} : {len(elements)} éléments")
    return faits


def _lire_retour(texte):
    lignes = texte.replace("\\####", "####").splitlines()
    bornes = [i for i, l in enumerate(lignes) if l.strip().startswith("```")]
    if len(bornes) >= 2:
        lignes = lignes[bornes[0] + 1:bornes[-1]]
    elements, courant = {}, None
    for l in lignes:
        # « #### » se perd parfois au copier-coller.
        t = re.match(r"(?:#+\s*)?\[(objectifs:[a-z]+:[a-z0-9_-]+)\]", l.strip())
        if t:
            courant = elements.setdefault(t.group(1), {})
            continue
        c = re.match(r"\W*(Contexte|Domaine|Question|Note)\W*?\s*:\W*?\s+(.+)$", l.strip())
        if c and courant is not None:
            courant[c.group(1)] = _propre(c.group(2))
    return elements


def _propre(t):
    """La typographie de l'app : apostrophe droite, espace simple avant « ? »."""
    t = re.sub(r"\s+", " ", t.replace("’", "'").replace("**", "")).strip()
    return re.sub(r"\s*\?$", " ?", t)


def _refus(etiquette, texte, avant):
    r, n = [], redites._norm(texte)
    limite = {"Question": MOTS_QUESTION, "Contexte": MOTS_TEMPS, "Domaine": MOTS_LIEU}[etiquette]
    # « ? » compte comme un mot pour split() : on l'enlève.
    if len(texte.replace("?", "").split()) > limite:
        r.append(f"plus de {limite} mots")
    if etiquette == "Question":
        if not texte.endswith(" ?") or texte.count("?") != 1 or re.search(r"[.!]", texte):
            r.append("pas une question en une seule phrase")
    elif re.search(r"[.!?]", texte):
        r.append("plus d'une phrase")
    if "—" in texte or "–" in texte or ":" in texte:
        r.append("tiret long ou deux-points")
    if re.search(r"\b(vous|votre|vos)\b", n):
        r.append("vouvoiement")
    if re.search(r"\b(tu dois|tu devrais|devrais-tu|dois-tu|il faut|faudrait|prends le temps|essaie)\b", n):
        r.append("ton directif")
    if redites.NEGATIVES.search(n) and not redites.NEGATIVES.search(redites._norm(avant)):
        r.append("tournure négative ajoutée")
    if re.search(r"\b(du coup|un truc|bosser|pantoute|pogner|capoter|dingue)\b", n):
        r.append("tic de langue")
    return r


def _idees():
    """{« 26.12 » : l'idée} ; vide si le corpus distillé n'est pas à côté de l'app."""
    livre, idees = None, {}
    for l in CARTES.read_text().splitlines() if CARTES.exists() else ():
        if l.startswith("## "):
            m = re.match(r"## (\d+)\. ", l)
            livre = m and m.group(1)
        elif livre and (m := re.match(r"(\d+)\. (`.+)$", l)):
            idees[f"§{livre}.{m.group(1)}"] = m.group(2)
    return idees


def integrer(chemin, appliquer=False):
    chemin = pathlib.Path(chemin)
    if not chemin.name.endswith(".reformule.md"):   # sinon le rapport écraserait le lot
        sys.exit("Le fichier à intégrer doit finir par .reformule.md")
    retour = _lire_retour(chemin.read_text())
    if not retour:
        sys.exit("Aucun élément « #### [identifiant] » trouvé dans le retour.")
    d = json.loads(CORPUS.read_text())
    tous, idees = _tous(d), _idees()
    # Le lot du fichier, pour signaler ce que ChatGPT aurait oublié de rendre.
    lot = re.search(r"lot(\d)", chemin.name)
    attendus = [i for i, *_ in _elements(d, *LOTS[int(lot.group(1)) - 1])] if lot else []
    notes, refuses, changes, remplacements, idem = [], [], [], [], 0
    manquants = [i for i in attendus if i not in retour]
    for ident, recu in retour.items():
        if ident not in tous:
            refuses.append(f"- **{ident}** : identifiant inconnu")
            continue
        if "Note" in recu:
            notes.append(f"- **{ident}** : {recu['Note']}")
        for etiquette, debut, objet, cle in tous[ident]:
            avant, neuf = objet[cle], recu.get(etiquette)
            if neuf is None:
                manquants.append(f"{ident} ({etiquette})")
                continue
            if debut:
                raisons = [] if neuf.startswith(debut) else [f"le début « {debut.strip()} » a changé"]
                neuf = neuf.removeprefix(debut).rstrip(".")
            else:
                raisons = []
            if neuf == avant:
                idem += 1
                continue
            raisons += _refus(etiquette, neuf, avant)
            if etiquette == "Question" and any(
                    e == "Question" and o is not objet and redites._norm(o[c]) == redites._norm(neuf)
                    for ch in tous.values() for e, _, o, c in ch):
                raisons.append("question déjà posée ailleurs")
            if raisons:
                refuses.append(f"- **{ident}** ({etiquette}), {' ; '.join(raisons)}\n  - proposé : {neuf}")
                continue
            source = objet.get("source_idee") if etiquette == "Question" else None
            changes.append(f"- **{ident}** ({etiquette})\n  - avant : {avant}\n  - après : {neuf}"
                           + (f"\n  - idée {source} : {idees.get(source, '?')}" if source else ""))
            remplacements.append((avant, neuf, etiquette))
            objet[cle] = neuf
    bilan = (f"Changés : {len(changes)} · inchangés : {idem} · refusés : {len(refuses)} · "
             f"manquants : {len(manquants)}" + ("" if appliquer else " (rien n'est écrit)"))
    rapport = [f"# Rapport, {chemin.name}", "", bilan, ""]
    for titre, lignes in (("Refusés", refuses), ("Manquants", [f"- {m}" for m in manquants]),
                          ("Notes de ChatGPT", notes),
                          ("À relire un par un : le ton, le sens, le lien avec l'idée", changes)):
        if lignes:
            rapport += [f"## {titre}", "", *lignes, ""]
    sortie = chemin.with_name(chemin.name.replace(".reformule.md", ".rapport.md"))
    sortie.write_text("\n".join(rapport))
    if appliquer:
        CORPUS.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n")
        if PILOTES.exists():
            page = PILOTES.read_text()
            for avant, neuf, etiquette in remplacements:
                a, b = ((f" : {avant}\n", f" : {neuf}\n") if etiquette == "Domaine"
                        else (f"| {avant} |", f"| {neuf} |"))
                page = page.replace(a, b)
            PILOTES.write_text(page)
    print(bilan)
    print(f"Rapport : {sortie}")
    return {"changes": len(changes), "inchanges": idem,
            "refuses": len(refuses), "manquants": len(manquants)}


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["exporter"]:
        exporter()
    elif a[:1] == ["integrer"] and len(a) >= 2:
        integrer(a[1], "--appliquer" in a)
    else:
        print(__doc__)
