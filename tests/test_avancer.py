"""« Ce qui t'aide à avancer » : le Soleil relié à Mercure, Vénus et Mars (Le Ciel)."""
import json
import re

import app as application
from moteur import synthese
from moteur.aspects import SIGNES

D = json.loads((application.RACINE / "data/corpus/avancer.json").read_text())
SOLEILS, ENTENTES = D["avancer_soleil"], D["avancer_ententes"]


def _corps(soleil, mercure, venus, mars):
    return {n: {"signe": s} for n, s in zip(("soleil", "mercure", "venus", "mars"), (soleil, mercure, venus, mars))}


def test_tous_les_signes_et_toutes_les_distances_possibles():
    assert set(SOLEILS) == {application._plier_signe(s) for s in SIGNES}
    assert set(ENTENTES) == {f"{a}_{d}" for a, loin in synthese.OUTILS.items() for d in range(loin + 1)}
    assert len(set(SOLEILS.values())) == 12 and len({v["question"] for v in ENTENTES.values()}) == 12


def test_les_textes_suivent_la_charte():
    textes = [*SOLEILS.values(), *(v[c] for v in ENTENTES.values() for c in ("texte", "question"))]
    for t in textes:
        assert not re.search(r"—|l'autre\b|tu dois|il faut|en rond|[{|]", t, re.I), t
        assert all(len(p.split()) <= 22 for p in re.split(r"(?<=[.!?]) ", t)), t
    assert all(t.startswith("Tu avances quand") for t in SOLEILS.values())
    assert all(v["question"].endswith("?") and v["question"].count("?") == 1 for v in ENTENTES.values())


def test_les_questions_sont_nouvelles_et_reliees_au_corpus():
    ailleurs = "".join((application.RACINE / f"data/corpus/{f}.json").read_text() for f in ("objectifs", "a_travailler", "accord_voix"))
    assert not [v["question"] for v in ENTENTES.values() if json.dumps(v["question"], ensure_ascii=False) in ailleurs]
    assert all(re.fullmatch(r"§\d+\.\d+", v["source_idee"]) and v["source_livre"] for v in ENTENTES.values())


def test_la_lecture_suit_la_distance_entre_les_signes():
    r = application._avancer(_corps("Taureau", "Gémeaux", "Cancer", "Lion"))
    assert r["soleil"] == SOLEILS["taureau"]
    assert [(x["astre"], x["distance"]) for x in r["outils"]] == [("mercure", 1), ("venus", 2), ("mars", 3)]
    assert [x["texte"] for x in r["outils"]] == [ENTENTES[k]["texte"] for k in ("mercure_1", "venus_2", "mars_3")]
    assert "source" not in json.dumps(r)


def test_la_lecture_existe_pour_tous_les_ciels():
    for i, s in enumerate(SIGNES):
        for m in (-1, 0, 1):
            for v in (-2, -1, 0, 1, 2):
                for mars in SIGNES:
                    assert application._avancer(_corps(s, SIGNES[(i + m) % 12], SIGNES[(i + v) % 12], mars))


def test_l_origine_garde_l_astre_et_les_deux_signes():
    bonne = {"avancer": "mars", "signes": ["Poissons", "Bélier"]}
    assert application._origine_valide(bonne) == bonne
    for fausse in ({**bonne, "avancer": "lune"}, {**bonne, "avancer": []}, {"avancer": "mars"},
                   {**bonne, "signes": ["Poissons"]}, {**bonne, "signes": ["Poissons", 3]}, {**bonne, "signes": "Poissons"}):
        assert application._origine_valide(fausse) is None
