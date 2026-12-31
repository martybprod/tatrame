"""« Est-ce que ça te ressemble ? » : la réponse, les phrases soulignées, les mots (2026-12-30)."""
import json
import pathlib
import re

import pytest

import app as A
from moteur import ressemblance as RES

RACINE = pathlib.Path(__file__).resolve().parents[1]
URL, CLE = "/api/journal/essai/ressemble", "soleil_poissons"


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


def garder(client, **champs):
    return client.put(URL, json={"cle": CLE, **champs})


def test_chaque_champ_se_garde_seul(client):
    assert client.get(URL).get_json() == {}
    garder(client, reponse="non")
    garder(client, phrases=["Une phrase.", "Une phrase.", " Une autre. "])
    page = garder(client, mots="  Mes mots.  ").get_json()
    assert page == {"reponse": "non", "phrases": ["Une phrase.", "Une autre."], "mots": "Mes mots."}
    assert client.get(URL).get_json() == {CLE: page}
    # Changer sa réponse ne touche ni aux phrases ni aux mots.
    assert garder(client, reponse=None).get_json() == {"phrases": page["phrases"], "mots": "Mes mots."}


def test_une_page_vide_disparait(client):
    garder(client, mots="Un mot.")
    assert garder(client, mots="").get_json() == {}
    assert client.get(URL).get_json() == {}


@pytest.mark.parametrize("champs", [
    {}, {"reponse": "peut-être"}, {"phrases": "texte"}, {"phrases": [3]}, {"phrases": [""]}, {"mots": 4},
    {"mots": "a" * (RES.MAX_MOTS + 1)}, {"phrases": ["x"] * (RES.MAX_PHRASES + 1)}, {"cle": "soleil_dragon", "reponse": "oui"},
    {"cle": None, "reponse": "oui"}])
def test_ce_qui_est_faux_est_refuse(client, champs):
    assert garder(client, **champs).status_code == 400
    assert client.get(URL).get_json() == {}


def test_le_verrou_et_le_journal(client):
    garder(client, mots="À moi.")
    assert client.get("/api/journal/essai").get_json() == []      # une réponse n'est pas une page du journal
    assert (A.JOURNAL / "ressemble" / "essai.json").exists()       # dans le volume persistant
    autre = A.app.test_client()
    assert autre.get(URL).status_code == 401
    assert autre.put(URL, json={"cle": CLE, "mots": "x"}).status_code == 401
    assert client.get("/api/journal/inconnu/ressemble").status_code == 404


def test_l_autre_lecture_parle_clairement():
    for f in (RACINE / "data/corpus").glob("ciel_maison_*.json"):
        for cle, x in json.loads(f.read_text()).get("astre_maison", {}).items():
            assert x["resume"].strip(), cle
            assert not re.search(r"\bl'autre\b|—", x["resume"], re.I), cle


def test_la_page_se_lit_seule_et_l_atelier_s_ouvre_sur_demande():
    """Martin (2026-12-30) : par défaut, rien d'envahissant. Une petite ligne, puis l'atelier à qui le veut."""
    page = (RACINE / "templates/index.html").read_text()
    # Uranus, Neptune et Pluton parlent d'une génération : la ligne ne s'y montre pas.
    assert "question: !!ts && !ts.generationnel" in page
    for x in ("let ouvert = false", "Affiner cette lecture", "Revoir ce que j’ai noté", "Touche ce qui te ressemble, ou dis-le à ta façon.",
              "'Ça me ressemble peu'", "'Terminer'", "Cette page se remplit avec toi.", "Commencer par mon Soleil", ".libre .ph{background-size:0 1px,6px 2px}"):
        assert x in page, x
    for x in ("Est-ce que ça te ressemble\\u00a0", "Pas vraiment", "MAISON_EST"):
        assert x not in page, x


def test_le_crayon_fait_son_geste_une_seconde_puis_se_repose():
    page = (RACINE / "templates/index.html").read_text()
    assert ".bouge .crayon{animation:unTrait 1s ease-in-out .7s 1}" in page
    assert ".atelier.vient,.bouge .crayon{animation:none}" in page
