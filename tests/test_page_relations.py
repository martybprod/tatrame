"""La page Relations : la lecture en six questions, accordée au type de lien."""
import datetime as dt
import json
import re

import pytest

import app
from moteur import relations as REL

ROMANCE = re.compile(r"attiran|désir|En amour|couple")
JETONS = re.compile(r"\{\w+\}|None| — |\((Lune|Mars|Vénus|Mercure|Soleil|Ascendant)\)")


def _personne(annee, mois, jour, heure=9):
    n = dict(annee=annee, mois=mois, jour=jour)
    if heure is not None:
        n.update(heure=heure, minute=5, lat=46.8, lon=-71.2, lieu="x", fuseau="America/Toronto")
    return app._personne_relations({"naissance": n, "genre": "x"})[0]


PERSONNES = [_personne(1983, 3, 9), _personne(1973, 10, 10, 23), _personne(1961, 6, 2, 4), _personne(2004, 12, 21, 16)]


def _lire(a, b, type_):
    r = REL.croiser_relation(a, b, type_)
    pouls = {"transit": "mars", "natal": "mars", "classe": "conjonction"} if r["composite"] else None
    tx = app._textes_relations(r, "Camille Test", "Élise Roy", pouls)
    return tx, app._lecture_relations(r, tx, "Camille Test", "Élise Roy")


@pytest.mark.parametrize("type_", sorted(REL.LENTILLES))
def test_six_questions_sans_jeton_ni_technique(type_):
    for i, a in enumerate(PERSONNES):
        for b in PERSONNES[i + 1:]:
            _, lec = _lire(a, b, type_)
            assert len(lec["positions"]) == 6
            for p in lec["positions"]:
                assert p["texte"] and p["resume"]
                for t in [p["texte"], p["resume"], p["garde_fou"]] + [x["texte"] for x in p.get("perspectives", [])]:
                    assert not JETONS.search(t), t


@pytest.mark.parametrize("type_", sorted(set(REL.LENTILLES) - {"amour"}))
def test_pas_de_vocabulaire_amoureux_hors_de_l_amour(type_):
    for i, a in enumerate(PERSONNES):
        for b in PERSONNES[i + 1:]:
            tx, lec = _lire(a, b, type_)
            vus = [lec["positions"], tx["elements"], tx["nombres"]["paire"], tx["pouls"],
                   tx["cadrage_lien"], tx["composite"]["luminaires"]]
            t = json.dumps(vus, ensure_ascii=False)
            assert not ROMANCE.search(t), ROMANCE.search(t)


def test_date_seule_la_lecture_tient():
    _, lec = _lire(_personne(1983, 3, 9, None), _personne(1973, 10, 10, None), "ami")
    assert len(lec["positions"]) == 6
    assert not any(JETONS.search(p["texte"] + p["resume"]) for p in lec["positions"])


def test_le_lien_d_un_contact_est_valide():
    assert app._lien_valide({"lien": "ami", "role": "enfant"}) == {"lien": "ami"}
    assert app._lien_valide({"lien": "parent_enfant", "role": "enfant"}) == {"lien": "parent_enfant", "role": "enfant"}
    assert app._lien_valide({"lien": "autre"}) == {}


def test_une_question_de_lien_n_accepte_qu_une_personne_connue():
    assert app._origine_valide({"relation": "contact:inconnu-zz", "page": "essayer"}) is None
    assert app._origine_valide({"relation": "contact:../x", "page": "essayer"}) is None
    assert app._origine_valide({"relation": 3, "page": "essayer"}) is None


# ---------------------------------------------- une personne notée reste à son compte

@pytest.fixture
def client(tmp_path, monkeypatch):
    (tmp_path / "contacts").mkdir()
    monkeypatch.setattr(app, "CONTACTS", tmp_path / "contacts")
    app.app.config["TESTING"] = True
    with app.app.test_client() as c:
        yield c


def _compte(client, nom):
    with client.session_transaction() as s:
        s["deverrouilles"] = [nom]


ELISE = {"id": "c-essai", "prenoms_nom": ["Élise"], "jour": 10, "mois": 10, "annee": 1973, "genre": "f", "lien": "ami"}


def test_un_autre_compte_ne_touche_pas_a_un_contact(client):
    _compte(client, "camille")
    assert client.post("/api/contact", json=ELISE).status_code == 200
    _compte(client, "intrus")
    assert client.post("/api/contact", json={**ELISE, "prenoms_nom": ["Autre"]}).status_code == 401
    assert client.post("/api/contact/c-essai/lien", json={"lien": "travail"}).status_code == 401
    assert client.get("/api/contacts").get_json() == []
    _compte(client, "camille")
    vu = client.get("/api/contacts").get_json()
    assert [(c["prenoms_nom"], c["lien"]) for c in vu] == [(["Élise"], "ami")]


def test_changer_puis_completer(client):
    _compte(client, "camille")
    client.post("/api/contact", json=ELISE)
    assert client.post("/api/contact/c-essai/lien", json={"lien": "parent_enfant", "role": "enfant"}).status_code == 200
    vu = client.get("/api/contacts").get_json()[0]
    assert (vu["lien"], vu["role"]) == ("parent_enfant", "enfant")
    assert client.post("/api/contact/c-essai/lien", json={"lien": "zzz"}).status_code == 400
    assert client.post("/api/contact/c-inconnu/lien", json={"lien": "ami"}).status_code == 404


# ---------------------------------------------- « À la maison » : ce qui apaise chaque personne

LIEU = dict(lat=46.8, lon=-71.2, lieu="x", fuseau="America/Toronto")


def _entite(annee, mois, jour, **reste):
    return {"naissance": dict(annee=annee, mois=mois, jour=jour, **reste), "genre": "x"}


def test_la_lune_sans_heure_n_est_dite_que_si_elle_est_sure():
    dites = 0
    for mois in range(1, 13):
        for jour in range(1, 28, 3):
            sans = app._signe_sur(_entite(1983, mois, jour, **LIEU), "lune")
            vues = {app._signe_sur(_entite(1983, mois, jour, heure=h, minute=m, **LIEU), "lune")
                    for h, m in ((0, 0), (12, 0), (23, 59))}
            assert sans is None or vues == {sans}
            # Sans lieu non plus, on n'en dit jamais plus qu'avec le lieu.
            assert app._signe_sur(_entite(1983, mois, jour), "lune") in (None, sans)
            dites += sans is not None
    assert 40 < dites < 108


def test_chaque_lune_a_ses_textes_et_les_noms_s_elident(monkeypatch):
    for signe in app.A.SIGNES:
        monkeypatch.setattr(app, "_signe_sur", lambda e, astre, s=signe: s)
        m = app._maison_relations("ami", {"a": {}, "b": {}}, {"a": "Camille", "b": "Élise"})
        for c in "ab":
            for cle in ("apaise", "quand_ca_deborde", "ce_qui_aide", "question", "qui"):
                assert m[c][cle] and not JETONS.search(m[c][cle]), (signe, cle)
            assert not re.search(r"\b(que|de) Élise", " ".join(m[c].values()))
        assert m["b"]["signe"] == signe and "Élise" in m["b"]["apaise"] and "Camille" in m["a"]["apaise"]


def test_a_la_maison_absente_au_travail_et_muette_dans_le_doute(monkeypatch):
    noms = {"a": "Camille", "b": "Élise"}
    monkeypatch.setattr(app, "_signe_sur", lambda e, astre: e.get(astre))
    gens = {"a": {"lune": "Lion"}, "b": {}}
    assert app._maison_relations("travail", gens, noms) is None
    m = app._maison_relations("amour", gens, noms)
    assert m["b"] is None and m["a"]["signe"] == "Lion"


def test_la_question_de_la_maison_va_au_carnet(monkeypatch):
    monkeypatch.setattr(app, "_charger_entite", lambda g, i: {"id": i})
    for page in ("maison-a", "maison-b"):
        assert app._origine_valide({"relation": "contact:c-1", "page": page}) == {"relation": "contact:c-1", "page": page}
    assert app._origine_valide({"relation": "contact:c-1", "page": "maison-z"}) is None


# ---------------------------------------------- comprendre son parent

SIGNES_CLES = ["belier", "taureau", "gemeaux", "cancer", "lion", "vierge",
               "balance", "scorpion", "sagittaire", "capricorne", "verseau", "poissons"]


def _brut(annee, mois, jour, **plus):
    return {"naissance": dict(annee=annee, mois=mois, jour=jour, **plus)}


@pytest.mark.parametrize("signe", app.A.SIGNES)
def test_chaque_signe_du_parent_a_ses_trois_pages(monkeypatch, signe):
    assert app._plier_signe(signe) in SIGNES_CLES
    monkeypatch.setattr(app, "_signe_sur", lambda e, astre: signe)
    p = app._parent_relations(_brut(1983, 3, 9), _brut(1952, 5, 14), "Élise", dt.date(2026, 12, 29))
    assert [x["astre"] for x in p["pages"]] == ["lune", "venus", "mars"]
    for x in p["pages"]:
        for k in ("titre", "fonctionnement", "vu_par_l_enfant", "question", "sens"):
            assert x[k] and not JETONS.search(x[k])
            assert not re.search(r"\b(que|de) Élise", x[k]), x[k]


def test_les_pages_sur_le_parent_attendent_l_age_adulte():
    parent = _brut(1952, 5, 14)
    lire = lambda jour: app._parent_relations(_brut(2008, 12, 30), parent, "Paul", jour)
    assert lire(dt.date(2026, 12, 29)) is None
    assert lire(dt.date(2026, 12, 30))


def test_un_signe_incertain_du_parent_n_a_pas_de_page(monkeypatch):
    monkeypatch.setattr(app, "_signe_sur", lambda e, astre: None if astre == "lune" else "Lion")
    p = app._parent_relations(_brut(1983, 3, 9), _brut(1952, 5, 14), "Paul", dt.date(2026, 12, 29))
    assert [x["astre"] for x in p["pages"]] == ["venus", "mars"]
    monkeypatch.setattr(app, "_signe_sur", lambda e, astre: None)
    assert app._parent_relations(_brut(1983, 3, 9), _brut(1952, 5, 14), "Paul", dt.date(2026, 12, 29)) is None


def test_la_question_sur_le_parent_va_au_carnet(monkeypatch):
    monkeypatch.setattr(app, "_charger_entite", lambda g, i: {"id": i})
    for page in ("parent-lune", "parent-venus", "parent-mars"):
        assert app._origine_valide({"relation": "contact:c-1", "page": page}) == {"relation": "contact:c-1", "page": page}
    assert app._origine_valide({"relation": "contact:c-1", "page": "parent-soleil"}) is None


def test_au_travail_les_fiches_d_affection_se_taisent():
    """Entre collègues, ni tendresse ni affection ; les autres liens les gardent."""
    muettes = set(app.corpus.lire("rel_page", "sans_fiches", "travail"))
    assert {k for k in app.corpus.lire("rel_paires") if "venus" in k} <= muettes
    for i, a in enumerate(PERSONNES):
        for b in PERSONNES[i + 1:]:
            tx, lec = _lire(a, b, "travail")
            assert "élans du cœur" not in json.dumps(tx["synastrie"], ensure_ascii=False)
            for p in lec["positions"]:
                vu = " ".join([p["texte"], p["resume"]] + [x["texte"] for x in p.get("perspectives", [])])
                assert not re.search(r"affection|tendresse|élans du cœur", vu), vu
