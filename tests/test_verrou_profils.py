"""Aucune adresse qui parle d'un profil ne s'ouvre sans mot de passe.

Le journal a longtemps répondu à tout le monde : il manquait dans la boucle de
_verrou_profils (trouvé le 2026-12-28). Le dernier test parcourt TOUTES les
routes de l'app : une route nouvelle qui oublierait le verrou le fait échouer.
"""
import json

import pytest

import app as application

PID = "jean-verrou"
NOTE = {"id": "abc", "texte": "note fictive", "cree_le": "2026-12-28T10:00:00"}


@pytest.fixture
def espace(tmp_path, monkeypatch):
    for nom in ("journal", "profils"):
        (tmp_path / nom).mkdir()
    monkeypatch.setattr(application, "JOURNAL", tmp_path / "journal")
    monkeypatch.setattr(application, "PROFILS", tmp_path / "profils")
    for pid in (PID, "autre-compte"):
        (tmp_path / "profils" / f"{pid}.json").write_text(json.dumps({
            "id": pid, "nom_affiche": pid, "prenoms_nom": ["Jean", "Verrou"], "genre": "x",
            "naissance": {"annee": 1975, "mois": 7, "jour": 16}, "complet": False}),
            encoding="utf-8")
    (tmp_path / "journal" / f"{PID}.json").write_text(json.dumps([NOTE]), encoding="utf-8")
    application.app.config["TESTING"] = True
    return tmp_path


def _client(*comptes):
    c = application.app.test_client()
    with c.session_transaction() as s:
        s["deverrouilles"] = list(comptes)
    return c


def _notes(espace):
    return json.loads((espace / "journal" / f"{PID}.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("comptes", [(), ("autre-compte",)], ids=["sans session", "autre compte"])
def test_le_journal_est_ferme(espace, comptes):
    c = _client(*comptes)
    lu = c.get(f"/api/journal/{PID}")
    assert lu.status_code == 401 and "note fictive" not in lu.get_data(as_text=True)
    assert c.post(f"/api/journal/{PID}", json={"texte": "intrus"}).status_code == 401
    assert c.delete(f"/api/journal/{PID}/abc").status_code == 401
    assert _notes(espace) == [NOTE]


def test_un_identifiant_deforme_ne_contourne_pas_le_verrou(espace):
    """Le nom du fichier est nettoyé (« jean-verrou! » → « jean-verrou »)."""
    for forme in (f"{PID}!", f"{PID}.", f"%20{PID}"):
        assert _client().get(f"/api/journal/{forme}").status_code == 401


def test_le_proprietaire_garde_l_usage_de_son_journal(espace):
    c = _client(PID)
    assert c.get(f"/api/journal/{PID}").get_json() == [NOTE]
    e = c.post(f"/api/journal/{PID}", json={"texte": "à moi"}).get_json()
    assert c.delete(f"/api/journal/{PID}/{e['id']}").status_code == 200
    assert _notes(espace) == [NOTE]


def test_le_carnet_d_un_profil_supprime_reste_ferme(espace):
    (espace / "profils" / f"{PID}.json").unlink()
    assert _client().get(f"/api/journal/{PID}").status_code == 404


def test_toutes_les_routes_de_profil_sont_fermees(espace):
    ouvertes = []
    for regle in application.app.url_map.iter_rules():
        if "profil_id" not in regle.arguments or application._ROUTES_COMPTE.match(
                regle.rule.replace("<profil_id>", PID)):
            continue
        if regle.rule.startswith("/api/_test_"):
            continue                    # route factice posée par test_accord.py
        chemin = regle.rule.replace("<profil_id>", PID)
        for arg in regle.arguments - {"profil_id"}:
            chemin = chemin.replace(f"<{arg}>", "x")
        for methode in regle.methods - {"HEAD", "OPTIONS"}:
            if _client().open(chemin, method=methode, json={}).status_code != 401:
                ouvertes.append(f"{methode} {regle.rule}")
    assert ouvertes == []
