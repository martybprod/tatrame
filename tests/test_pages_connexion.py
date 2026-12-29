"""Les pages du mot de passe (maquettes/connexion.html, 2026-12-29)."""
import json
import pathlib

import pytest

import app as A
import auth

PAGE = (pathlib.Path(__file__).resolve().parents[1] / "templates" / "index.html").read_text(encoding="utf-8")


def _fonction(debut, fin):
    i = PAGE.index(debut)
    return PAGE[i:PAGE.index(fin, i)]


PAGES = {
    "nouveau": _fonction("function vueChoisirMotDePasse()", "/* Invite d'installation PWA"),
    "retour": _fonction("function vueConnexion()", "/* ─── Ce que les trois pages"),
    "autre": _fonction("async function demanderMotDePasseCompte(", "/* ── le formulaire, en création"),
}


@pytest.mark.parametrize("page", PAGES)
def test_chaque_page_partage_le_meme_champ_sans_tiret_long(page):
    assert "champMdp(" in PAGES[page] and "formulaireMdp(e," in PAGES[page]
    assert "—" not in PAGES[page]


def test_les_mots_de_la_maquette():
    assert "Tu les retrouveras sur tous tes appareils." in PAGES["nouveau"]
    assert "Mot de passe oublié" in PAGES["retour"] and "Content de te revoir" not in PAGE


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(A, "PROFILS", tmp_path)
    for pid, affiche in (("camille-test", "Cam"), ("camille-test-a1b2c3", "Camille Test")):
        (tmp_path / f"{pid}.json").write_text(json.dumps(
            {"id": pid, "nom_affiche": affiche, "prenoms_nom": ["Camille", "Test"]}), encoding="utf-8")
        auth.reinitialiser_echecs(pid)
    auth.definir_mot_de_passe(tmp_path, "camille-test", "un essai")
    auth.definir_mot_de_passe(tmp_path, "camille-test-a1b2c3", "autre essai")
    yield A.app.test_client()
    for pid in ("camille-test", "camille-test-a1b2c3"):
        auth.reinitialiser_echecs(pid)


def _connecter(client, nom, mdp):
    return client.post("/api/connexion", json={"nom": nom, "mot_de_passe": mdp})


def test_on_revient_avec_le_nom_de_la_creation(client):
    """Le nom affiché a changé ; c'est le nom de la création que la page rappelle."""
    assert _connecter(client, "Camille Test", "un essai").get_json()["profil"] == "camille-test"
    assert _connecter(client, "Cam", "un essai").status_code == 401
    assert "(rep.profil.prenoms_nom || []).join(' ')" in PAGE


def test_changer_de_profil_passe_par_l_identifiant(client):
    """Un nom affiché modifié empêchait d'ouvrir le profil ; un homonyme ne doit pas l'ouvrir."""
    assert _connecter(client, "camille-test-a1b2c3", "autre essai").get_json()["profil"] == "camille-test-a1b2c3"
    assert "connecter(racine," in PAGES["autre"] and "r.profil !== racine" in PAGES["autre"]


def test_la_pause_se_dit_clairement(client, monkeypatch):
    monkeypatch.setattr(auth, "bloque", lambda _: True)
    for secondes, mots in ((30, "dans 1 minute."), (840, "dans 14 minutes.")):
        monkeypatch.setattr(auth, "seconde_restante", lambda _, s=secondes: s)
        r = _connecter(client, "Camille Test", "x")
        assert r.status_code == 429 and mots in r.get_json()["erreur"]
