"""La lecture des Relations en six positions — GRAMMAIRE_RELATIONS.md §10.

Le moteur est pur : les personnes sont montées à la main (aucune éphéméride).
On verrouille la structure, le déterminisme, les règles de choix (échos, nœud,
ressource) et la déontologie du texte composé. Jamais la « justesse » astrologique.
"""
import json
import pathlib
import re

import pytest

from moteur import relations as R
from moteur import lecture_relations as L

CORPUS = pathlib.Path(__file__).resolve().parent.parent / "data" / "corpus"


def _c(nom):
    return json.loads((CORPUS / f"{nom}.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def corpus():
    return {n: _c(n) for n in ("rel_paires", "rel_echos", "rel_lecture", "rel_nombres",
                               "rel_chinois", "rel_composite_nombre", "rel_types")}


def _personne(cap, elements, positions, branche=0, element="bois"):
    return {"cap": cap, "elements": elements, "positions": positions,
            "chinois": {"i_branche": branche, "element": element}}


# Charles × Brigitte, simplifié : Lune(A) carré Mars(B) serré, Mars en éléments
# opposés (Feu / Eau), Cap 1 et 9 (opposés) → l'écho « initiative » à 3 sources.
A = _personne(1, {"soleil": "Feu", "lune": "Eau", "venus": "Air", "mars": "Eau", "asc": "Air"},
              {"soleil": 130.0, "lune": 280.0, "mercure": 160.0, "venus": 200.0,
               "mars": 95.0, "asc": 60.0})
B = _personne(9, {"soleil": "Feu", "lune": "Eau", "venus": "Eau", "mars": "Feu", "asc": "Feu"},
              {"soleil": 132.0, "lune": 20.0, "mercure": 250.0, "venus": 105.0,
               "mars": 10.5, "asc": 40.0}, branche=3, element="feu")


def _lire(a, b, corpus, type_relation="amour", noms=("Charles", "Brigitte")):
    res = R.croiser_relation(a, b, type_relation)
    return L.lecture(res, corpus, *noms)


def _recit(lec):
    """Les textes lus par la lectrice (hors libellés, questions et garde-fous)."""
    out = []
    for p in lec["positions"]:
        out.append(p["texte"])
        out += p.get("perspectives", [])
    return out


# ═══════════════════════════════════════════ structure et déterminisme

def test_six_positions_dans_l_ordre(corpus):
    lec = _lire(A, B, corpus)
    assert [p["cle"] for p in lec["positions"]] == [
        "coeur_a", "coeur_b", "terrain", "rapproche", "noeud", "essayer"]
    for p in lec["positions"]:
        assert p["libelle"] and p["question"] and p["garde_fou"] and p["texte"]
        assert p["resume"]


def test_rejouable(corpus):
    assert _lire(A, B, corpus) == _lire(A, B, corpus)


def test_symetrie_les_memes_constats_au_coeur(corpus):
    ab = _lire(A, B, corpus)
    ba = _lire(B, A, corpus, noms=("Brigitte", "Charles"))
    pab = {p["cle"]: p for p in ab["positions"]}
    pba = {p["cle"]: p for p in ba["positions"]}
    assert pab["noeud"]["domaine"] == pba["noeud"]["domaine"]
    assert pab["rapproche"].get("domaine") == pba["rapproche"].get("domaine")


# ═══════════════════════════════════════════ les règles de choix

def test_l_echo_le_plus_fort_devient_le_noeud(corpus):
    noeud = {p["cle"]: p for p in _lire(A, B, corpus)["positions"]}["noeud"]
    assert noeud["domaine"] == "initiative"
    assert set(noeud["sources"]) >= {"synastrie", "elements", "nombres"}
    # La phrase d'écho ouvre le nœud.
    assert noeud["texte"].startswith(corpus["rel_echos"]["initiative"]["ombre"])


def test_un_echo_exige_deux_sources_differentes():
    cs = [{"id": "x", "source": "synastrie", "domaines": ["parole"], "facette": "ombre", "force": 1},
          {"id": "y", "source": "synastrie", "domaines": ["parole"], "facette": "ombre", "force": 1}]
    assert L.echos(cs, L.ORDRE_DOMAINES["amour"]) == []


def test_un_domaine_une_fois_dans_les_positions_3_a_6(corpus):
    pos = {p["cle"]: p for p in _lire(A, B, corpus)["positions"]}
    if pos["rapproche"].get("domaine") and pos["noeud"].get("domaine"):
        assert pos["rapproche"]["domaine"] != pos["noeud"]["domaine"]


def test_coeurs_distincts_des_positions_4_et_5(corpus):
    pos = {p["cle"]: p for p in _lire(A, B, corpus)["positions"]}
    pris = {pos["rapproche"].get("constat"), pos["noeud"].get("constat")}
    for c in ("coeur_a", "coeur_b"):
        assert pos[c].get("constat") not in pris


def test_cloture_sur_un_appui(corpus):
    res = R.croiser_relation(A, B, "amour")
    dom = {k: v.get("domaines", []) for k, v in corpus["rel_nombres"].items()
           if not k.startswith("_")}
    ch = L.choisir(res, dom)
    assert ch["ressource"] is not None
    assert ch["ressource"]["facette"] in ("lumiere", "fusion")


def test_sans_heure_de_naissance_la_lecture_tient(corpus):
    a = _personne(1, {}, None)
    b = _personne(9, {}, None, branche=6)
    lec = _lire(a, b, corpus)
    assert len(lec["positions"]) == 6
    pos = {p["cle"]: p for p in lec["positions"]}
    assert "heures de naissance" in pos["coeur_a"]["texte"]


def test_le_type_ne_change_pas_les_constats(corpus):
    dom = {k: v.get("domaines", []) for k, v in corpus["rel_nombres"].items()
           if not k.startswith("_")}
    c1 = L.constats(R.croiser_relation(A, B, "amour"), dom)
    c2 = L.constats(R.croiser_relation(A, B, "travail"), dom)
    assert c1 == c2


# ═══════════════════════════════════════════ déontologie du texte composé

TECHNIQUE = re.compile(r"\b(carré|trigone|sextile|opposition|conjonction|orbe|°)|\((Lune|Vénus|Mars|Soleil|Mercure|Ascendant)\)")
ASTRES = ("Le Soleil", "La Lune", "Mercure", "Vénus", "Mars", "L'Ascendant", "Ta Lune", "Ta Vénus")


def test_pas_de_technique_dans_le_recit(corpus):
    for t in _recit(_lire(A, B, corpus)):
        assert not TECHNIQUE.search(t), t


def test_prenoms_plutot_que_l_un(corpus):
    for t in _recit(_lire(A, B, corpus)):
        assert "l'un " not in t.lower() and "l'une " not in t.lower(), t
        assert "{" not in t, t          # aucun jeton oublié


def test_longueur_du_recit(corpus):
    mots = sum(len(t.split()) for t in _recit(_lire(A, B, corpus)))
    assert 250 <= mots <= 650, mots


# ═══════════════════════════════════════════ le corpus pilote

def _fiches(corpus):
    return {k: v for k, v in corpus["rel_paires"].items() if not k.startswith("_")}


def test_fiches_completes(corpus):
    for cle, f in _fiches(corpus).items():
        p1, p2 = cle.split("-")
        assert cle == L.cle_paire(p1, p2), cle
        for champ in ("en_bref", "ombre_issue", "vu_de_p1", "vu_de_p2", "micro_geste"):
            assert f[champ].strip(), (cle, champ)
        assert set(f["positions"]) == {"rapproche", "noeud", "essayer"}
        assert 2 <= len(f["questions"]) <= 3
        assert set(f["domaines"]) <= set(L.DOMAINES)


def _ngrammes(t, n=8):
    m = re.findall(r"\w+", t.lower())
    return {tuple(m[i:i + n]) for i in range(len(m) - n + 1)}


def test_positions_differentes(corpus):
    for cle, f in _fiches(corpus).items():
        pos = list(f["positions"].values())
        for i in range(len(pos)):
            for j in range(i + 1, len(pos)):
                assert not (_ngrammes(pos[i]) & _ngrammes(pos[j])), cle


def test_pas_d_astre_en_ouverture(corpus):
    textes = []
    for f in _fiches(corpus).values():
        textes += list(f["positions"].values()) + [f["ombre_issue"], f["vu_de_p1"], f["vu_de_p2"]]
    textes += [v[p] for k, v in corpus["rel_echos"].items() if not k.startswith("_") for p in v]
    for t in textes:
        assert not t.startswith(ASTRES), t


@pytest.mark.parametrize("champ,bas,haut", [("rapproche", 40, 90), ("noeud", 40, 90), ("essayer", 35, 90)])
def test_longueurs_des_positions(corpus, champ, bas, haut):
    for cle, f in _fiches(corpus).items():
        n = len(f["positions"][champ].split())
        assert bas <= n <= haut, (cle, champ, n)


def test_style_peu_de_tirets_et_deux_points(corpus):
    tout = " ".join(t for f in _fiches(corpus).values() for t in f["positions"].values())
    phrases = max(1, len(re.findall(r"[.!?]", tout)))
    assert tout.count("—") * 100 / phrases < 8
    assert tout.count(" :") * 100 / phrases < 10


def test_echos_couvrent_les_huit_domaines(corpus):
    for d in L.DOMAINES:
        assert set(corpus["rel_echos"][d]) == {"lumiere", "ombre"}


def test_les_45_paires_de_cap_ont_des_domaines(corpus):
    nb = {k: v for k, v in corpus["rel_nombres"].items() if not k.startswith("_")}
    assert len(nb) == 45
    for k, v in nb.items():
        assert 1 <= len(v["domaines"]) <= 2 and set(v["domaines"]) <= set(L.DOMAINES), k


def test_elision_devant_un_prenom_a_voyelle(corpus):
    lec = _lire(A, B, corpus, noms=("Alexandra", "Brigitte"))
    for p in lec["positions"]:
        for t in [p["texte"], p["libelle"], p["question"], p["garde_fou"]] + p.get("perspectives", []):
            assert "de Alexandra" not in t and "que Alexandra" not in t, t


def test_la_ressource_a_toujours_une_fiche_quand_il_en_existe(corpus):
    pos = {p["cle"]: p for p in _lire(A, B, corpus)["positions"]}
    assert pos["essayer"]["repli"] is False


def test_les_echos_ne_nomment_pas_une_couche_precise(corpus):
    """Une phrase d'écho sert quelles que soient les sources : elle ne doit pas
    affirmer « vos nombres » ou « votre ciel » si ce n'est pas le cas."""
    for k, v in corpus["rel_echos"].items():
        if k.startswith("_"):
            continue
        for t in v.values():
            assert "nombres" not in t and "ciel" not in t, t
