"""La LECTURE des Relations — six positions, six questions (GRAMMAIRE_RELATIONS.md).

`moteur/relations.py` CALCULE les axes (nombres, éléments, chinois, synastrie,
composite). Ce module-ci, pur lui aussi, les LIT : il transforme le résultat de
`croiser_relation` en une lecture courte, ordonnée, qui répond à six questions.

Trois étages, chacun testable seul :
  1. `constats(resultat)`   — chaque morceau du calcul reçoit {domaines, facette, force} ;
  2. `choisir(...)`         — les échos de domaine, puis le choix des six positions ;
  3. `composer(...)`        — les textes, lus dans le corpus fourni (aucun accès disque ici).

Tout est déterministe : force décroissante, puis rang du domaine selon le type de
relation, puis clé alphabétique. Aucun aléa, aucun LLM.
"""
from moteur.relations import POINTS_PERSO

# ------------------------------------------------------------------ domaines

DOMAINE_DU_POINT = {
    "soleil": "identite", "lune": "securite", "mercure": "parole",
    "venus": "tendresse", "mars": "initiative", "asc": "contact",
}
DOMAINES = ("identite", "securite", "parole", "tendresse",
            "initiative", "contact", "direction", "rythme")

# Le voisinage sert à trouver la ressource du nœud (§6) : un appui « à côté ».
VOISINS = {
    "initiative": "securite", "securite": "initiative",
    "parole": "tendresse", "tendresse": "parole",
    "identite": "contact", "contact": "identite",
    "direction": "rythme", "rythme": "direction",
}

# Le type de relation départage les domaines (§8). Habillage, jamais calcul.
ORDRE_DOMAINES = {
    "amour": ("tendresse", "securite", "initiative", "parole",
              "identite", "contact", "direction", "rythme"),
    "travail": ("parole", "direction", "rythme", "initiative",
                "identite", "contact", "securite", "tendresse"),
    "parent_enfant": ("securite", "tendresse", "parole", "rythme",
                      "identite", "initiative", "direction", "contact"),
    "ami": ("parole", "identite", "contact", "tendresse",
            "initiative", "rythme", "securite", "direction"),
    "famille": ("securite", "rythme", "tendresse", "parole",
                "identite", "initiative", "direction", "contact"),
}

# ------------------------------------------------------------------ forces
# Boutons de réglage (décision ouverte n° 5) : calibrés au pilote.
POIDS_ASPECT = {"conjonction": 1.0, "carre": 0.9, "opposition": 0.9,
                "trigone": 0.8, "sextile": 0.6}
FORCE_ELEMENT = 0.5
FORCE_ELEMENT_PARTAGE = 0.4
FORCE_NOMBRES = 0.5
FORCE_CHINOIS = 0.4
BONUS_COUCHE = 0.5

FACETTE_ASPECT = {"conjonction": "fusion", "sextile-trigone": "lumiere",
                  "carre-opposition": "ombre"}
FACETTE_HARMONIQUE = {"identiques": "lumiere", "ecart_deux": "lumiere",
                      "opposes": "ombre", "autre": None}
FACETTE_BRANCHE = {"harmonie": "lumiere", "trine": "lumiere",
                   "choc": "ombre", "nuisance": "ombre"}


def pole(facette):
    """Deux pôles pour les échos : ce qui porte (lumière, fusion) / ce qui bouge."""
    return "ombre" if facette == "ombre" else "lumiere"


def cle_paire(p1, p2):
    """Clé canonique d'une fiche-paire : l'ordre de POINTS_PERSO, pas l'alphabet."""
    i, j = POINTS_PERSO.index(p1), POINTS_PERSO.index(p2)
    return f"{p1}-{p2}" if i <= j else f"{p2}-{p1}"


# ------------------------------------------------------------ 1. constats

def constats(resultat, domaines_nombres):
    """Chaque morceau du calcul → {id, source, domaines, facette, force, …}.

    `domaines_nombres` : {cle Cap → [domaines]} (champ `domaines` de rel_nombres).
    Les constats sans facette (rien de marqué) ne sont pas retournés.
    """
    axes = resultat["axes"]
    out = []

    syn = axes.get("synastrie")
    if syn:
        for asp in syn["perso"]:
            pa, pb = asp["de_a"], asp["de_b"]
            cle = cle_paire(pa, pb)
            # Qui tient le premier point de la clé ? (A si paire identique.)
            p1_est_a = cle.split("-")[0] == pa
            out.append({
                "id": f"syn:{pa}:{pb}", "source": "synastrie",
                "fiche": cle, "p1": "a" if p1_est_a else "b",
                "points": {"a": pa, "b": pb},
                "domaines": sorted({DOMAINE_DU_POINT[pa], DOMAINE_DU_POINT[pb]}),
                "facette": FACETTE_ASPECT[asp["classe"]],
                "force": round(asp["exactitude"] * POIDS_ASPECT[asp["aspect"]], 4),
                "detail": asp,
            })

    for p in axes["elements"]["par_point"]:
        pt = p["point"]
        if p["etat"] == "neutre":           # même élément : un terrain partagé
            fac, force = "fusion", FORCE_ELEMENT_PARTAGE
        else:
            fac, force = ("lumiere" if p["etat"] == "resonance" else "ombre"), FORCE_ELEMENT
        out.append({
            "id": f"elt:{pt}", "source": "elements",
            "fiche": f"{pt}-{pt}", "p1": "a",
            "points": {"a": pt, "b": pt},
            "domaines": [DOMAINE_DU_POINT[pt]],
            "facette": fac, "force": force, "detail": p,
        })

    nb = axes["nombres"]
    fac = FACETTE_HARMONIQUE[nb["harmonique"]]
    if fac:
        out.append({
            "id": f"nb:{nb['cle']}", "source": "nombres", "fiche": None,
            "domaines": sorted(domaines_nombres.get(nb["cle"], ["direction"])),
            "facette": fac, "force": FORCE_NOMBRES, "detail": nb,
        })

    ch = axes["chinois"]
    fac = FACETTE_BRANCHE.get(ch["branche"])
    if fac:
        out.append({
            "id": f"ch:{ch['branche']}", "source": "chinois", "fiche": None,
            "domaines": ["rythme"], "facette": fac, "force": FORCE_CHINOIS,
            "detail": ch,
        })
    return out


# ------------------------------------------------------------ 2. choisir

def _rang(ordre, domaine):
    return ordre.index(domaine) if domaine in ordre else len(ordre)


def echos(liste, ordre):
    """Un domaine touché par AU MOINS DEUX sources différentes, dans le même pôle."""
    groupes = {}
    for c in liste:
        for d in c["domaines"]:
            groupes.setdefault((d, pole(c["facette"])), []).append(c)
    out = []
    for (d, pl), cs in groupes.items():
        sources = sorted({c["source"] for c in cs})
        if len(sources) < 2:
            continue
        cs = sorted(cs, key=lambda c: (-c["force"], c["id"]))
        out.append({"domaine": d, "pole": pl, "sources": sources,
                    "constats": cs,
                    "force": round(sum(c["force"] for c in cs)
                                   + BONUS_COUCHE * (len(sources) - 1), 4)})
    out.sort(key=lambda e: (-e["force"], _rang(ordre, e["domaine"]), e["domaine"]))
    return out


def _tri(cs, ordre):
    return sorted(cs, key=lambda c: (-c["force"],
                                     min(_rang(ordre, d) for d in c["domaines"]),
                                     c["id"]))


def _meneur(cs):
    """Dans un écho, le constat qui porte le texte : d'abord celui qui a une fiche."""
    avec = [c for c in cs if c.get("fiche")]
    return (avec or cs)[0]


def _seul(c):
    """Un constat seul, habillé comme un écho à une source (pas de phrase d'écho)."""
    return {"domaine": c["domaines"][0], "pole": pole(c["facette"]),
            "sources": [c["source"]], "constats": [c], "force": c["force"]}


def choisir(resultat, domaines_nombres, type_relation=None, fiches=None):
    """Les six positions, en clés (aucun texte). Voir GRAMMAIRE_RELATIONS §4–§6.

    `fiches` (facultatif) : les clés de fiches-paires réellement écrites. La
    ressource doit porter une question et un geste, donc une fiche : tant que le
    corpus est partiel (pilote), on ne choisit que parmi les fiches présentes.
    Corpus complet ⇒ aucun effet."""
    ecrite = (lambda c: bool(c.get("fiche"))) if fiches is None else \
        (lambda c: c.get("fiche") in fiches)
    type_relation = type_relation or resultat.get("type", "amour")
    ordre = ORDRE_DOMAINES.get(type_relation, ORDRE_DOMAINES["amour"])
    cs = constats(resultat, domaines_nombres)
    tous_echos = echos(cs, ordre)

    # ── 5. le nœud : l'écho « ombre » le plus fort, sinon le constat le plus fort
    noeud = next((e for e in tous_echos if e["pole"] == "ombre"), None)
    if noeud is None:
        ombres = _tri([c for c in cs if c["facette"] == "ombre"], ordre)
        noeud = _seul(ombres[0]) if ombres else None
    pris = set()
    dom_noeud = None
    if noeud:
        noeud["meneur"] = _meneur(noeud["constats"])
        dom_noeud = noeud["domaine"]
        pris.add(noeud["meneur"]["id"])

    # ── 4. l'appui : pôle lumière, jamais le domaine du nœud
    appui = next((e for e in tous_echos if e["pole"] == "lumiere"
                  and e["domaine"] != dom_noeud), None)
    if appui is None:
        lum = _tri([c for c in cs if c["facette"] != "ombre"
                    and dom_noeud not in c["domaines"] and c["id"] not in pris], ordre)
        appui = _seul(lum[0]) if lum else None
    if appui:
        appui["meneur"] = _meneur([c for c in appui["constats"] if c["id"] not in pris]
                                  or appui["constats"])
        pris.add(appui["meneur"]["id"])

    # ── 6. la ressource : un appui voisin du nœud, sinon l'appui
    ressource = None
    if dom_noeud:
        voisin = VOISINS[dom_noeud]
        cand = _tri([c for c in cs if c["facette"] != "ombre" and ecrite(c)
                     and voisin in c["domaines"]], ordre)
        ressource = cand[0] if cand else None
    if ressource is None and appui and ecrite(appui["meneur"]):
        ressource = appui["meneur"]
    if ressource is None:
        lum = _tri([c for c in cs if c["facette"] != "ombre" and ecrite(c)], ordre)
        ressource = lum[0] if lum else None

    # ── 1-2. les cœurs : Vénus ou Lune de chaque personne, sans reprendre 4–5
    def coeur(cote):
        cand = [c for c in cs if c.get("points")
                and c["points"][cote] in ("venus", "lune") and c["id"] not in pris]
        cand = _tri(cand, ordre)
        return cand[0] if cand else None

    coeur_a, coeur_b = coeur("a"), coeur("b")

    return {
        "type": type_relation,
        "coeur_a": coeur_a, "coeur_b": coeur_b,
        "terrain": _terrain(resultat, cs),
        "appui": appui, "noeud": noeud, "ressource": ressource,
        "echos": tous_echos,
    }


def _terrain(resultat, cs):
    elts = [c for c in cs if c["source"] == "elements"]
    n = {f: sum(1 for c in elts if c["facette"] == f) for f in ("lumiere", "ombre", "fusion")}
    if not elts:
        climat = "inconnu"
    elif n["fusion"] >= max(n["lumiere"], n["ombre"]) and n["fusion"] >= 2:
        climat = "partage"
    elif n["ombre"] > n["lumiere"]:
        climat = "contraste"
    else:
        climat = "accord"
    return {"climat_elements": climat,
            "composite_nombre": resultat["axes"]["nombres"]["composite"],
            "chinois": resultat["axes"]["chinois"]["branche"]}


# ------------------------------------------------------------ 3. composer

_VOYELLE = tuple("AEIOUYÉÈÊÀÂÎÔHaeiouyéèêàâîôh")


def _remplir(texte, valeurs):
    """Remplace les jetons, avec l'élision devant un prénom à voyelle
    (« de Alexandra » → « d'Alexandra », « que Ève » → « qu'Ève »)."""
    for k, v in valeurs.items():
        if v and v.startswith(_VOYELLE):
            for mot, elide in (("de", "d'"), ("que", "qu'"), ("De", "D'"), ("Que", "Qu'")):
                texte = texte.replace(f"{mot} {{{k}}}", elide + v)
        texte = texte.replace("{" + k + "}", v)
    return texte


def _noms_fiche(c, prenom_a, prenom_b):
    """{p1}/{p2} = prénom de qui tient le 1er / 2e point de la fiche."""
    if c.get("p1", "a") == "a":
        return {"p1": prenom_a, "p2": prenom_b}
    return {"p1": prenom_b, "p2": prenom_a}


def _cote_fiche(c, cote):
    """Le côté de la fiche (p1/p2) tenu par la personne `cote` ('a' | 'b')."""
    return "p1" if (c.get("p1", "a") == cote) else "p2"


def composer(choix, corpus, prenom_a, prenom_b):
    """Les six positions en texte. `corpus` = dict des tables déjà chargées :
    rel_paires, rel_echos, rel_lecture, rel_nombres, rel_chinois,
    rel_composite_nombre, rel_types, repli (callable(constat) → texte).
    """
    paires = corpus["rel_paires"]
    lect = corpus["rel_lecture"]
    types = corpus.get("rel_types", {})
    libelles = lect["positions"]
    repli = corpus.get("repli") or (lambda c: "")
    noms = {"a": prenom_a, "b": prenom_b}
    pos = []

    def entete(cle, **jetons):
        L = libelles[cle]
        return {"cle": cle,
                "libelle": _remplir(L["libelle"], jetons),
                "question": _remplir(L["question"], jetons),
                "garde_fou": _remplir(L["garde_fou"], jetons)}

    # 1–2. les cœurs
    for cote, cle in (("a", "coeur_a"), ("b", "coeur_b")):
        moi, autre = noms[cote], noms["b" if cote == "a" else "a"]
        h = entete(cle, moi=moi, autre=autre)
        c = choix[cle]
        if c is None:
            h["texte"] = _remplir(
                lect["coeur_sans_donnee"].replace("{manque}", "les heures de naissance"),
                {"moi": moi, "autre": autre})
            h["resume"] = h["texte"].split(". ")[0] + "."
            h["repli"] = True
        else:
            pt = c["points"][cote]
            intro = _remplir(lect["coeur_intro"][pt], {"moi": moi})
            f = paires.get(c["fiche"])
            if f:
                corps = _remplir(f["vu_de_" + _cote_fiche(c, cote)],
                                 _noms_fiche(c, prenom_a, prenom_b))
                h["resume"] = _remplir(f["en_bref"], _noms_fiche(c, prenom_a, prenom_b))
                h["repli"] = False
            else:
                corps = repli(c)
                h["resume"] = intro
                h["repli"] = True
            h["texte"] = intro + " " + corps
            h["constat"] = c["id"]
        pos.append(h)

    # 3. le terrain
    t = choix["terrain"]
    h = entete("terrain")
    morceaux = [lect["terrain"][t["climat_elements"]]]
    comp = corpus["rel_composite_nombre"].get(str(t["composite_nombre"]))
    if comp:
        morceaux.append(comp["en_bref"] + " " + comp["l_atout"])
    br = corpus["rel_chinois"]["branches"].get(t["chinois"])
    if br and t["chinois"] not in ("neutre", "identique"):
        morceaux.append(br["en_bref"])
    h["texte"] = " ".join(morceaux)
    h["resume"] = comp["en_bref"] if comp else morceaux[0]
    pos.append(h)

    # 4–5. l'appui, le nœud
    for cle, groupe, champ in (("rapproche", choix["appui"], "rapproche"),
                               ("noeud", choix["noeud"], "noeud")):
        h = entete(cle)
        if groupe is None:
            h["texte"] = lect["sans_" + cle]
            h["resume"] = h["texte"]
            h["repli"] = True
            pos.append(h)
            continue
        m = groupe["meneur"]
        lignes = []
        if len(groupe["sources"]) >= 2:
            lignes.append(corpus["rel_echos"][groupe["domaine"]][groupe["pole"]])
        f = paires.get(m["fiche"]) if m.get("fiche") else None
        jetons = _noms_fiche(m, prenom_a, prenom_b) if m.get("fiche") else {}
        if f:
            lignes.append(_remplir(f["positions"][champ], jetons))
            if champ == "noeud":
                lignes.append(_remplir(f["ombre_issue"], jetons))
            h["resume"] = _remplir(f["en_bref"], jetons)
            h["repli"] = False
        else:
            txt = _texte_hors_fiche(m, corpus, champ) or repli(m)
            lignes.append(txt)
            h["resume"] = lignes[0]
            h["repli"] = m.get("fiche") is not None
        h["texte"] = " ".join(x for x in lignes if x)
        if f and champ == "noeud":
            h["perspectives"] = [_remplir(f["vu_de_p1"], jetons),
                                 _remplir(f["vu_de_p2"], jetons)]
        h["domaine"] = groupe["domaine"]
        h["sources"] = groupe["sources"]
        h["constat"] = m["id"]
        pos.append(h)

    # 6. ce que vous pouvez essayer
    h = entete("essayer")
    r = choix["ressource"]
    conseil = (types.get(choix["type"]) or {}).get("conseil", "")
    f = paires.get(r["fiche"]) if r and r.get("fiche") else None
    if f:
        jetons = _noms_fiche(r, prenom_a, prenom_b)
        pont = lect["pont_ressource"] if choix["noeud"] else lect["pont_sans_noeud"]
        h["texte"] = " ".join([pont, _remplir(f["positions"]["essayer"], jetons)])
        h["question_a_deux"] = _remplir(f["questions"][0], jetons)
        h["micro_geste"] = _remplir(f["micro_geste"], jetons)
        h["resume"] = h["micro_geste"]
        h["repli"] = False
        h["constat"] = r["id"]
    else:
        h["texte"] = lect["essayer_generique"]
        h["question_a_deux"] = lect["question_generique"]
        h["micro_geste"] = lect["geste_generique"]
        h["resume"] = h["micro_geste"]
        h["repli"] = True
    h["conseil"] = conseil
    pos.append(h)
    return pos


def _texte_hors_fiche(c, corpus, champ):
    """Les nombres et le chinois n'ont pas de fiche-paire : leurs textes existants."""
    if c["source"] == "nombres":
        p = corpus["rel_nombres"].get(c["detail"]["cle"], {})
        return p.get("frictions" if champ == "noeud" else "atouts", "")
    if c["source"] == "chinois":
        b = corpus["rel_chinois"]["branches"].get(c["detail"]["branche"], {})
        return b.get("texte", "")
    return ""


def lecture(resultat, corpus, prenom_a, prenom_b, type_relation=None):
    """Raccourci : constats → choix → six positions + liste des échos (vue Liens)."""
    dom_nb = {k: v.get("domaines", []) for k, v in corpus["rel_nombres"].items()
              if not k.startswith("_")}
    fiches = {k for k in corpus["rel_paires"] if not k.startswith("_")}
    ch = choisir(resultat, dom_nb, type_relation, fiches)
    return {"positions": composer(ch, corpus, prenom_a, prenom_b),
            "echos": [{"domaine": e["domaine"], "pole": e["pole"],
                       "sources": e["sources"], "force": e["force"],
                       "constats": [c["id"] for c in e["constats"]]}
                      for e in ch["echos"]]}
