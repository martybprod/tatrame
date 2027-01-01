"""L'invitation de janvier : une seule à la fois, et de quoi la remplir pour chaque personne."""
import datetime as dt
import json
import pathlib

import pytest

import app as A

RACINE = pathlib.Path(__file__).resolve().parents[1]
PAGE = (RACINE / "templates/index.html").read_text(encoding="utf-8")
CARNET = (RACINE / "static/carnet.js").read_text(encoding="utf-8")


@pytest.fixture
def client(tmp_path, monkeypatch):
    for nom in ("PROFILS", "JOURNAL"):
        (tmp_path / nom).mkdir()
        monkeypatch.setattr(A, nom, tmp_path / nom)
    c = A.app.test_client()
    with c.session_transaction() as s:
        s["deverrouilles"] = ["essai"]
    return c


def _profil(jour):
    (A.PROFILS / "essai.json").write_text(json.dumps({
        "id": "essai", "complet": True, "fold": 0, "prenoms_nom": ["Camille Test"],
        "nom_affiche": "Camille", "genre": "f", "cree_le": "2026-01-01",
        "naissance": {"annee": 1983, "mois": 3, "jour": jour, "heure": 6, "minute": 20,
                      "lat": 46.8139, "lon": -71.2080, "fuseau": "America/Toronto", "lieu": "Québec"},
    }), encoding="utf-8")


@pytest.mark.parametrize("jour", range(1, 10))
def test_chaque_annee_a_ses_deux_phrases_et_sa_lecture(client, jour):
    """Neuf jours de suite donnent les neuf années personnelles."""
    _profil(jour)
    page = client.get("/api/journal/essai/objectif/annee?date=2027-01-05").get_json()
    contextes = {i["source"]: i["contexte"] for i in page["inspirations"]}
    assert contextes["nombre"] and contextes["carte"] and page["carte"]["nom"]
    j = client.get("/api/jour/essai?date=2027-01-05").get_json()
    detail = j["textes"]["annee_perso"]["detail"]
    for cle in ("resume", "de_quoi_il_s_agit", "ce_qui_arrive_souvent", "ce_qui_aide", "ce_qui_nuit",
                "la_place_dans_le_cycle", "comment_savoir_que_c_est_reussi"):
        assert detail[cle]
    assert j["carte_annee"]["message"] and j["carte_annee"]["numero"] == page["carte"]["numero"]


def test_objectif_ecrit_l_invitation_n_a_plus_lieu(client):
    """L'écran se fie à `entree` : elle est vide avant, remplie après."""
    _profil(9)
    date = dt.date.today().isoformat()
    lire = lambda: client.get(f"/api/journal/essai/objectif/annee?date={date}").get_json()
    if lire()["du"] > date:                       # fin de décembre : la page de l'an prochain
        date = lire()["du"]
    assert lire()["entree"] is None
    assert client.put("/api/journal/essai/objectif/annee",
                      json={"texte": "En forêt plus souvent.", "date": date}).status_code < 300
    assert lire()["entree"]["texte"] == "En forêt plus souvent."


def test_une_seule_invitation_en_janvier():
    assert "if (!lu || enJanvier || d.getDate() <= 7)" in PAGE, "la bannière du cycle se tait quand le carnet invite"
    assert "ma === 'ecrire' && aVenir('annee')" in CARNET, "« Ouvrir ton année » s'arrête au 31 décembre"
    assert PAGE.count('id="invitation-annee"') == 1
