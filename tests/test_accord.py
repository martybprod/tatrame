"""Accord en genre du corpus (moteur/accord.py) et son branchement dans l'API."""
import json
import pathlib

import pytest

from moteur.accord import accorder, accorder_tout, reperes_mal_formes

CORPUS = pathlib.Path(__file__).resolve().parent.parent / "data" / "corpus"


@pytest.mark.parametrize("genre,attendu", [
    ("m", "Tu es attaché à ton coin."),
    ("f", "Tu es attachée à ton coin."),
    ("x", "Tu es attaché à ton coin."),          # x sans 3e forme → masculin
    (None, "Tu es attaché à ton coin."),
])
def test_deux_formes(genre, attendu):
    assert accorder("Tu es {attaché|attachée} à ton coin.", genre) == attendu


@pytest.mark.parametrize("genre,attendu", [
    ("m", "Tu es attaché"), ("f", "Tu es attachée"), ("x", "Tu es lié de près"),
])
def test_trois_formes(genre, attendu):
    assert accorder("Tu es {attaché|attachée|lié de près}", genre) == attendu


def test_forme_vide_et_plusieurs_reperes():
    t = "Tu es prêt{|e} et {seul|seule}."
    assert accorder(t, "f") == "Tu es prête et seule."
    assert accorder(t, "m") == "Tu es prêt et seul."


def test_personne_b():
    t = "Tu es {ravi|ravie} ; {b:il|elle} est {b:prêt|prête}."
    assert accorder(t, "m", "f") == "Tu es ravi ; elle est prête."
    assert accorder(t, "f", "x") == "Tu es ravie ; il est prêt."


def test_texte_neutre_inchange():
    t = "Le calme revient, de ton côté."
    assert accorder(t, "f") is t
    assert accorder(42, "f") == 42


def test_structure_recursive():
    d = {"a": ["{beau|belle}", {"b": "{b:lui|elle}"}], "n": 3}
    assert accorder_tout(d, "f", "m") == {"a": ["belle", {"b": "lui"}], "n": 3}


@pytest.mark.parametrize("genre", ["f", "m", "x"])
def test_garde_rien_de_brut(genre):
    t = "{a|b} {c|d|e} {b:f|g} {b:h|i|j} {|e}"
    rendu = accorder(t, genre, genre)
    assert "{" not in rendu and "|" not in rendu


@pytest.mark.parametrize("t", ["{a|b|c|d}", "{a|{b|c}}", "{a|b"])
def test_garde_mal_formes(t):
    assert reperes_mal_formes(t)


def test_garde_bien_formes():
    assert reperes_mal_formes("{a|b} {c|d|e} {b:f|g} sans repère") == []


def _chaines(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, list):
        for v in obj:
            yield from _chaines(v)
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from _chaines(v)


def test_corpus_reperes_bien_formes():
    """Garde : chaque repère du corpus a 2 ou 3 formes, et rendu il ne laisse
    ni `{…|…}` ni barre orpheline dans un texte qui en contenait un."""
    fautes = []
    for f in sorted(CORPUS.glob("*.json")):
        for s in _chaines(json.loads(f.read_text(encoding="utf-8"))):
            if "{" not in s:
                continue
            fautes += [(f.name, x) for x in reperes_mal_formes(s)]
            for g in ("f", "m", "x"):
                r = accorder(s, g, g)
                if r != s and "|" in r:       # {astre} et cie restent permis
                    fautes.append((f.name, r[:80]))
    assert not fautes, fautes[:10]


def test_api_rend_selon_le_genre(monkeypatch):
    """Le crochet after_request rend les repères avec le genre du profil."""
    import app as APP
    monkeypatch.setattr(APP, "_charger", lambda pid: {"genre": "f"})
    monkeypatch.setattr(APP, "_charger_entite", lambda g, i: {"genre": "m"})
    regle = "/api/_test_accord/<profil_id>/<b_genre>/<b_id>"
    if "_test_accord" not in APP.app.view_functions:
        APP.app.add_url_rule(regle, "_test_accord",
                             lambda **k: APP.jsonify({"t": "{prêt|prête} ; {b:il|elle}"}))
    rep = APP.app.test_client().get("/api/_test_accord/p1/contact/c1")
    assert rep.get_json() == {"t": "prête ; il"}
