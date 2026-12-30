"""Relire son chemin : une page ancienne revient, choisie par les nombres ou la date (2026-12-30).

La personne est inventée : née un 9 mars, mars et décembre 2026 sont pour elle des mois 7.
"""
import datetime as dt
import json
import pathlib

import pytest

import app as A
from moteur import relecture as R

RACINE = pathlib.Path(__file__).resolve().parents[1]
NEE = (9, 3)
FIN = dt.date(2026, 12, 30)


def _note(ident, jour, texte="Des mots.", **plus):
    return {"id": ident, "texte": texte, "cree_le": f"{jour}T20:00:00-05:00", **plus}


def _objectif(ident, premier):
    return _note(ident, premier, objectif={"duree": "mois", "periode": premier, "pas": [], "bilan": None})


def _choix(entrees, date=FIN, nee=NEE):
    r = R.page_a_relire(entrees, date, nee)
    return r and (r["page"]["id"], r["raison"], bool(r["reponse"]))


def test_le_meme_mois_personnel_passe_avant_les_trois_mois():
    pages = [_note("mars", "2026-03-12"), _note("sept", "2026-09-30")]
    assert _choix(pages) == ("mars", "mois", False)
    assert _choix(pages[1:]) == ("sept", "trois_mois", False)
    assert _choix(pages, nee=None) == ("sept", "trois_mois", False)


def test_les_mots_du_journal_passent_avant_un_objectif():
    assert _choix([_note("note", "2026-03-02"), _objectif("obj", "2026-03-01")])[0] == "note"
    assert _choix([_objectif("obj", "2026-03-01")])[0] == "obj"


def test_rien_a_relire():
    assert _choix([]) is None
    assert _choix([_note("a", "2026-12-02"), _note("b", "2026-11-02")]) is None      # trop récent
    assert _choix([_note("t", "2026-03-12", texte="Tirage gardé.")]) is None         # une donne sans mots
    assert _choix([_note("s", "2026-09-30")], dt.date(2026, 12, 29)) is None         # pas encore trois mois


def test_une_seule_page_par_mois():
    pages = [_note("mars", "2026-03-12"), _note("mars2", "2026-03-10"), _note("rep", "2026-12-30", reponse_a="mars")]
    assert _choix(pages) == ("mars", "mois", True)                      # le jour même, la réponse reste
    assert _choix(pages, dt.date(2026, 12, 31)) is None                 # ensuite, plus rien
    assert _choix(pages[1:], dt.date(2026, 12, 30)) is None             # la page d'origine a été effacée


def test_une_page_qui_dort_ne_revient_pas():
    pages = [_note("mars", "2026-03-12", dort="2026-12-05T08:00:00-05:00"), _note("sept", "2026-09-10")]
    assert _choix(pages) is None                                        # rien d'autre ce mois-ci
    pages[0]["dort"] = "2026-11-05T08:00:00-05:00"
    assert _choix(pages)[0] == "sept"


def test_le_choix_est_toujours_le_meme():
    pages = [_note(f"p{m}{j}", f"2026-{m:02d}-{j:02d}") for m in range(1, 13) for j in (3, 17)]
    for mois in range(1, 13):
        date = dt.date(2026, mois, 28)
        assert _choix(pages, date) == _choix(pages[::-1], date)


@pytest.fixture
def client(tmp_path, monkeypatch):
    for nom in ("PROFILS", "JOURNAL"):
        (tmp_path / nom).mkdir()
        monkeypatch.setattr(A, nom, tmp_path / nom)
    (A.PROFILS / "essai.json").write_text(json.dumps({"id": "essai", "naissance": {"jour": 9, "mois": 3}}))
    (A.JOURNAL / "essai.json").write_text(json.dumps([_note("mars", "2026-03-12"), _note("sept", "2026-09-30")]))
    c = A.app.test_client()
    with c.session_transaction() as s:
        s["deverrouilles"] = ["essai"]
    return c


def test_repondre_puis_laisser_dormir(client):
    chemin = client.get("/api/journal/essai/chemin?date=2026-12-30").get_json()
    assert chemin["echo"]["page"]["id"] == "mars" and chemin["pages"] == 2
    assert chemin["annees"]["2026"]["mois"][2] == chemin["annees"]["2026"]["mois"][11] == 7
    r = client.post("/api/journal/essai", json={"texte": "Aujourd'hui, je respire.", "reponse_a": "mars"}).get_json()
    assert r["reponse_a"] == "mars"
    for faux in ("inconnue", 4, ["mars"], {"a": 1}):
        assert "reponse_a" not in client.post("/api/journal/essai", json={"texte": "x", "reponse_a": faux}).get_json()
    dort = client.patch("/api/journal/essai/sept", json={"dort": True}).get_json()
    assert dort["dort"] and dort["texte"] == "Des mots."                # les mots restent intacts
    assert client.patch("/api/journal/essai/rien", json={"dort": True}).status_code == 404
    assert client.patch("/api/journal/essai/mars", json={"dort": "oui"}).status_code == 400


def test_les_mots_restent_a_la_personne(client):
    assert client.get("/api/journal/essai/chemin?date=demain").status_code == 400
    with client.session_transaction() as s:
        s.clear()
    assert client.get("/api/journal/essai/chemin").status_code in (401, 403)


def test_la_page_annonce_la_relecture():
    page = (RACINE / "templates/index.html").read_text(encoding="utf-8")
    carnet = (RACINE / "static/carnet.js").read_text(encoding="utf-8")
    assert 'id="echo-jour"' in page and "carnetReliees(ancienne, e)" in page
    assert "Le tour de ton année" in carnet and "en rond" not in carnet
