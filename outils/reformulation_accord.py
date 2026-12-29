"""La reformulation de « L'accord de tes trois voix » (data/corpus/accord_voix.json).

    python outils/reformulation_accord.py exporter
        → reformulation/accord-lot1.md à accord-lot3.md (un lot par lien), à coller dans ChatGPT
    Le retour va dans reformulation/accord-lot1.reformule.md (même nom).
    python outils/reformulation_accord.py integrer reformulation/accord-lot1.reformule.md [--appliquer]
        → contrôles et rapport ; le corpus n'est écrit qu'avec --appliquer
"""
import json
import pathlib
import re
import sys

import reformulation_objectifs as base
from reformulation_travailler import SIGNES, _refus as _refus_ton

CORPUS = base.RACINE / "data" / "corpus" / "accord_voix.json"
LIENS = (("al", "vu", "fond", "Ce que les autres voient et ce que tu es au fond"),
         ("ab", "elan", "besoin", "Ce que tu es au fond et ce dont tu as besoin"),
         ("vb", "visage", "dedans", "Ce que les autres voient et ce dont tu as besoin"))
DISTANCES = ("le même signe", "deux signes voisins, bien différents", "deux signes qui s'aident",
             "deux signes en tension", "deux signes qui se ressemblent", "deux signes sans point commun",
             "deux signes opposés, qui se complètent")
CHAMPS = {"En bref": ("en_bref", 18), "Texte": ("texte", 45), "Question": ("question", 18)}
MOTS_SITUATION = 32

CONSIGNES = f"""## Consignes, à lire avant tout

Ces textes viennent de **Ta Trame**, une app d'astrologie et de développement personnel. Dans cette partie, « L'accord
de tes trois voix », la personne voit comment deux côtés d'elle s'entendent.

**L'app assemble trois morceaux, dans cet ordre :**
1. une **première situation** (12 au choix) ;
2. une **deuxième situation** (12 au choix) ;
3. **l'entente** entre les deux (7 au choix) : une ligne « En bref », un « Texte », puis une « Question » pour le carnet.

**N'importe quel morceau peut suivre n'importe quel autre.** Chacun doit donc rester vrai et clair dans toutes les
combinaisons. L'entente parle de « tes deux côtés » sans jamais nommer un trait précis, comme le calme ou l'énergie.

**Ta tâche : reformuler chaque ligne pour qu'elle sonne juste, comme si une personne attentive la disait à voix haute.**
Laisse un texte tel quel s'il est déjà très bon.

**Le ton**
1. **Invite, ne dirige jamais.** Aucun ordre, aucune tâche, aucun conseil : pas de « tu dois », « il faut », « essaie ».
2. **Aucun reproche, aucun verdict.** Garde les « parfois », « souvent », « tu peux » : ils laissent la porte ouverte.
3. **Ne suppose rien.** La personne n'a peut-être ni couple, ni enfant, ni emploi, ni parents.
4. **De vraies questions ouvertes**, délicates et chaleureuses. Rien de scolaire, rien de thérapeutique.

**La langue**
5. **Mots de tous les jours**, compris à la première lecture. Aucune image à décoder.
6. **Aussi simple que l'original, ou plus simple.** Si ta version est plus longue sans être plus claire, garde l'original.
7. **On sait toujours de qui on parle.** N'écris jamais « l'autre » pour une personne ; pas de « il » ou de « ils » sans dire qui c'est.
8. **Français standard**, naturel en France comme au Québec, et tutoiement partout.
9. **Évite les mots qui s'accordent avec la personne.** S'il le faut, garde la forme {{masculin|féminin}}, comme {{fier|fière}}.
10. Aucun tiret long (—), aucun deux-points.

**Les limites**
11. **Garde l'idée**, et garde le début de chaque situation (« Les gens voient d'abord », « Toi, », « Au fond, »,
    « Pour te sentir bien, », « Quand quelque chose te dérange, », « À l'intérieur, ») : il relie les morceaux.
12. **Situation** : deux phrases, {MOTS_SITUATION} mots au plus en tout.
13. **En bref** : une phrase, 18 mots au plus. **Texte** : 45 mots au plus. **Question** : une phrase, 18 mots au plus.
14. Si un texte te paraît mal posé, écris dessous une ligne `Note : À REVOIR, pourquoi` plutôt que de deviner.

**Le format de retour**
- Rends toute ta réponse dans **un seul bloc de code Markdown** (entre ```markdown et ```), sans recopier ces consignes.
- Garde les lignes `#### [identifiant]` telles quelles, et les étiquettes `Situation :`, `En bref :`, `Texte :` et `Question :`.
- Un texte par ligne. Rends tous les éléments, même ceux que tu ne changes pas.
"""


def _du_lot(d, n):
    lien, a, b, _ = LIENS[n - 1]
    return ([c for c in d["accord_situations"] if c.split("_")[0] in (a, b)]
            + [c for c in d["accord_ententes"] if c.split("_")[0] == lien])


def exporter(dossier=base.DOSSIER):
    d = json.loads(CORPUS.read_text())
    for n, (lien, a, b, titre) in enumerate(LIENS, 1):
        lignes = [f"# Ta Trame, « L'accord de tes trois voix », lot {n} sur {len(LIENS)}", "",
                  f"Le lien de ce lot : **{titre}**.", "", CONSIGNES]
        for prefixe, nom in ((a, "Première situation"), (b, "Deuxième situation")):
            lignes += [f"## {nom}", ""]
            for s, signe in SIGNES.items():
                lignes += [f"#### [accord:{prefixe}_{s}] {signe}", "",
                           f"Situation : {d['accord_situations'][f'{prefixe}_{s}']}", ""]
        lignes += ["## L'entente entre les deux", ""]
        for i, sens in enumerate(DISTANCES):
            lignes += [f"#### [accord:{lien}_{i}] {sens}", ""]
            for etiquette, (champ, _) in CHAMPS.items():
                lignes += [f"{etiquette} : {d['accord_ententes'][f'{lien}_{i}'][champ]}", ""]
        f = dossier / f"accord-lot{n}.md"
        f.write_text("\n".join(lignes))
        print(f"{f.name} : {len(_du_lot(d, n))} éléments")


def _retour(texte):
    elements, courant = {}, None
    for l in texte.splitlines():
        if t := re.match(r"\W*\[accord:([a-z]+_[a-z0-9]+)\]", l.strip()):
            courant = elements.setdefault(t.group(1), {})
        elif courant is not None and (c := re.match(r"\W*(Situation|En bref|Texte|Question|Note)\W*?\s*:\W*?\s+(.+)$", l.strip())):
            courant[c.group(1)] = base._propre(c.group(2))
    return elements


def _refus(etiquette, texte):
    limite = MOTS_SITUATION if etiquette == "Situation" else CHAMPS[etiquette][1]
    mots = len(re.sub(r"\{[^}]*\}", "x", re.sub(r"[?«»]", "", texte)).split())
    r = [x for x in _refus_ton("avec" if etiquette == "Question" else "force", texte) if not x.endswith(" mots")]
    return r + ([f"{mots} mots"] if mots > limite else [])


def _lignes(d, cle):
    """Les textes d'un élément : {étiquette: (dictionnaire, clé)}, pour lire et pour écrire."""
    if cle in d["accord_situations"]:
        return {"Situation": (d["accord_situations"], cle)}
    return {e: (d["accord_ententes"][cle], champ) for e, (champ, _) in CHAMPS.items()}


def integrer(chemin, appliquer=False):
    chemin = pathlib.Path(chemin)
    if not chemin.name.endswith(".reformule.md"):
        sys.exit("Le fichier à intégrer doit finir par .reformule.md")
    d, idees, retour = json.loads(CORPUS.read_text()), base._idees(), _retour(chemin.read_text())
    if not retour:
        sys.exit("Aucun élément « #### [accord:…] » trouvé dans le retour.")
    connus = {**d["accord_situations"], **d["accord_ententes"]}
    lot = re.search(r"lot(\d)", chemin.name)
    attendus = _du_lot(d, int(lot.group(1))) if lot else [c for c in retour if c in connus]
    refuses, changes, notes, idem = [f"- **{c}** : identifiant inconnu" for c in retour if c not in connus], [], [], 0
    manquants = [f"- {c} ({e})" for c in attendus for e in _lignes(d, c) if e not in retour.get(c, {})]
    for cle, recu in retour.items():
        if cle not in connus:
            continue
        if "Note" in recu:
            notes.append(f"- **{cle}** : {recu['Note']}")
        for etiquette, (ou, champ) in _lignes(d, cle).items():
            avant, neuf = ou[champ], recu.get(etiquette)
            if neuf is None:
                continue
            if neuf == avant:
                idem += 1
                continue
            if raisons := _refus(etiquette, neuf):
                refuses.append(f"- **{cle}** ({etiquette}), {' ; '.join(raisons)}\n  - proposé : {neuf}")
                continue
            source = ou["source_idee"] if etiquette == "Question" else None
            changes.append(f"- **{cle}** ({etiquette})\n  - avant : {avant}\n  - après : {neuf}"
                           + (f"\n  - idée {source} : {idees.get(source, '?')}" if source else ""))
            ou[champ] = neuf
    bilan = (f"Changés : {len(changes)} · inchangés : {idem} · refusés : {len(refuses)} · "
             f"manquants : {len(manquants)}" + ("" if appliquer else " (rien n'est écrit)"))
    rapport = [f"# Rapport, {chemin.name}", "", bilan, ""]
    for titre, lignes in (("Refusés", refuses), ("Manquants", manquants), ("Notes de ChatGPT", notes),
                          ("À relire un par un : le ton, le sens, toutes les combinaisons", changes)):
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
