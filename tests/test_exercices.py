"""« T'y exercer un peu » : un geste par question, un moment choisi, puis quelques mots (2026-12-30)."""
import datetime as dt
import json
import pathlib
import re

import pytest

import app as A
from moteur import exercices as EX
from moteur import relecture as R

RACINE = pathlib.Path(__file__).resolve().parents[1]
GESTES = json.loads((RACINE / "data/corpus/sexercer.json").read_text())["sexercer"]
TOUS = [(c, v, g) for c, d in GESTES.items() for v, g in d.items()]
ORIGINE = {"astre": "soleil", "signe": "poissons", "vers": "avec_les_autres"}


def test_un_geste_par_question():
    questions = json.loads((RACINE / "data/corpus/a_travailler.json").read_text())["a_travailler"]
    assert {(c, v) for c, v, _ in TOUS} == {(c, v) for c in questions for v in A.ORIGINE_VERS}
    assert len({g["geste"] for *_, g in TOUS}) == len({g["pourquoi"] for *_, g in TOUS}) == 144


def test_les_gestes_restent_courts_et_clairs():
    for c, v, g in TOUS:
        assert len(g["geste"].split()) <= 45 and len(g["pourquoi"].split()) <= 32, (c, v)
        ensemble = g["geste"] + " " + g["pourquoi"]
        assert not re.search(r"(?<!d'un jour à )\bl'autre\b|—|\{|tu dois|il faut que", ensemble, re.I), (c, v)
        assert g["source_livre"].startswith("d'après ") and re.fullmatch(r"§\d+\.\d+", g.get("source_idee", "§0.0"))


@pytest.fixture
def client(tmp_path, monkeypatch):
    for nom in ("PROFILS", "JOURNAL"):
        (tmp_path / nom).mkdir()
        monkeypatch.setattr(A, nom, tmp_path / nom)
    (A.PROFILS / "essai.json").write_text(json.dumps({"id": "essai", "naissance": {"jour": 9, "mois": 3}}))
    c = A.app.test_client()
    with c.session_transaction() as s:
        s["deverrouilles"] = ["essai"]
    return c


URL = "/api/journal/essai/exercice"


def _journal(client):
    return client.get("/api/journal/essai").get_json()


def test_du_geste_au_dernier_mot(client):
    d = client.get(URL, query_string=ORIGINE).get_json()
    assert d["en_cours"] is None and "moment d'avance" in d["geste"]["pourquoi"]
    assert d["geste"]["sources"] == "D'après Christophe André et James Clear"
    x = client.post(URL, json={"texte": "Au prochain appel.", "origine": ORIGINE, "source_nom": "Soleil en Poissons"}).get_json()
    assert x["entree"]["source_texte"] == d["geste"]["geste"] and not x["raconter"]
    # changer de moment avant d'avoir raconté : la même page
    y = client.post(URL, json={"texte": "Au souper.", "origine": ORIGINE}).get_json()
    assert y["entree"]["id"] == x["entree"]["id"] and len(_journal(client)) == 1
    ident = f"{URL}/{x['entree']['id']}"
    for _ in range(2):                                                  # double toucher
        assert client.post(ident, json={"texte": "Un peu gênant."}).get_json()["entree"]["exercice"]["en_cours"]
    retours = [e for e in _journal(client) if e.get("retour")]
    assert [e["reponse_a"] for e in retours] == [x["entree"]["id"]]
    # un autre moment, après avoir raconté : une page neuve, et un seul geste en cours
    z = client.post(URL, json={"texte": "Demain matin.", "origine": ORIGINE}).get_json()
    assert z["entree"]["id"] != x["entree"]["id"]
    assert [e["id"] for e in _journal(client) if (e.get("exercice") or {}).get("en_cours")] == [z["entree"]["id"]]
    client.post(f"{URL}/{z['entree']['id']}", json={"suite": "arreter"})
    assert client.get(URL).get_json()["en_cours"] is None and len(_journal(client)) == 3


def test_la_question_attend_quelques_jours():
    e = {"exercice": {"en_cours": True, "depuis": "2026-12-30T21:00:00-05:00"}}
    assert not EX.a_raconter(e, dt.date(2027, 1, 2)) and EX.a_raconter(e, dt.date(2027, 1, 3))


def test_ce_qui_est_refuse(client):
    assert client.post(URL, json={"texte": " ", "origine": ORIGINE}).status_code == 400
    for faux in (None, {"outils": ["Bélier"] * 3}, {**ORIGINE, "vers": "x"}, {**ORIGINE, "astre": 3}):
        assert client.post(URL, json={"texte": "x", "origine": faux}).status_code == 400
    assert client.post(f"{URL}/rien", json={"suite": "continuer"}).status_code == 404
    x = client.post(URL, json={"texte": "x", "origine": ORIGINE}).get_json()["entree"]["id"]
    for faux in ({}, {"suite": "autre"}, {"suite": ["arreter"]}):
        assert client.post(f"{URL}/{x}", json=faux).status_code == 400
    with client.session_transaction() as s:
        s.clear()
    assert client.get(URL).status_code in (401, 403)
    assert client.post(URL, json={"texte": "x", "origine": ORIGINE}).status_code in (401, 403)


def test_un_geste_ne_revient_pas_seul_dans_la_relecture():
    note = lambda i, j, **p: {"id": i, "texte": "Des mots.", "cree_le": f"{j}T20:00:00-05:00", **p}
    pages = [note("a", "2026-03-12"), note("ex", "2026-03-20", exercice={"en_cours": False, "depuis": "2026-03-20"}),
             note("ret", "2026-12-28", reponse_a="ex", retour=True)]
    assert R.page_a_relire(pages, dt.date(2026, 12, 30), (9, 3))["page"]["id"] == "a"
