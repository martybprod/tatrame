"""La question du jour change chaque jour, lue ou non (Martin, 2026-12-29).

On joue le vrai static/guide.js pendant plusieurs semaines, avec Node, sur le
thème d'un profil fictif : l'app est « rouverte » chaque matin.
"""
import datetime as dt
import json
import pathlib
import re
import shutil
import subprocess

import pytest

import app as application

RACINE = pathlib.Path(__file__).resolve().parents[1]
pytestmark = pytest.mark.skipif(not shutil.which("node"), reason="Node absent")


@pytest.fixture(scope="module")
def bundle(tmp_path_factory):
    dossier = tmp_path_factory.mktemp("guide")
    (dossier / "fictif.json").write_text(json.dumps({
        "id": "fictif", "complet": True, "fold": 0, "prenoms_nom": ["Camille Test"], "nom_affiche": "Camille",
        "genre": "f", "cree_le": "2026-01-01",
        "naissance": dict(annee=1988, mois=3, jour=21, heure=9, minute=15, lat=45.5088, lon=-73.5878,
                          fuseau="America/Toronto", lieu="Montréal")}), encoding="utf-8")
    with pytest.MonkeyPatch.context() as m:
        m.setattr(application, "PROFILS", dossier)
        c = application.app.test_client()
        with c.session_transaction() as s:
            s["deverrouilles"] = ["fictif"]
        r = c.get("/api/bundle/fictif")
    assert r.status_code == 200
    return r.get_json()


def _jouer(bundle, n, lire=0, saut=1, memoire=None, effacer=False):
    jours = []
    for k in range(0, n * saut, saut):
        d = dt.date(2026, 12, 29) + dt.timedelta(days=k)
        # La Lune reste deux à trois jours dans une maison ; le mois personnel suit le calendrier.
        jours.append({"date": d.isoformat(), "mois": (d.month + d.year) % 9 + 1, "annee": d.year % 9 + 1,
                      "maison": int(k * 12 / 27.3) % 12 + 1, "lire": lire, "effacer": effacer})
    r = subprocess.run(["node", "tests/guide_question.js"], cwd=RACINE, capture_output=True, text=True, timeout=60,
                       input=json.dumps({"bundle": bundle, "jours": jours, "memoire": memoire or {}}))
    assert r.returncode == 0, r.stderr[-800:]
    return json.loads(r.stdout)


@pytest.mark.parametrize("lire", [0, 1, 4])
def test_elle_change_chaque_jour_lue_ou_non(bundle, lire):
    jours = _jouer(bundle, 60, lire)
    assert all(j["matin"]["q"] for j in jours)
    assert not [b["date"] for a, b in zip(jours, jours[1:]) if a["matin"]["q"] == b["matin"]["q"]]


def test_elle_reste_la_meme_toute_la_journee(bundle):
    for lire in (0, 1, 30):
        assert not [j for j in _jouer(bundle, 30, lire) if j["matin"]["q"] != j["apres"]["q"]]


def test_elle_change_aussi_apres_une_absence(bundle):
    for saut in (2, 9, 27):
        jours = _jouer(bundle, 20, 1, saut)
        assert not [b["date"] for a, b in zip(jours, jours[1:]) if a["matin"]["q"] == b["matin"]["q"]]


def test_toutes_les_questions_reviennent_dans_le_mois(bundle):
    vues = {j["matin"]["q"] for j in _jouer(bundle, 30)}
    assert len(vues) >= 9


def test_une_lecture_commencee_garde_sa_place(bundle):
    assert any("la suite t'attend" in j["matin"]["pourquoi"] for j in _jouer(bundle, 30, 1))


def test_la_memoire_d_avant_ne_repropose_pas_la_question_restee(bundle):
    """Un téléphone qui affichait « Qu'est-ce qui te fait avancer ? » en propose une autre dès la mise à jour."""
    premier = _jouer(bundle, 1, 1, memoire=None)[0]
    m = {}
    # la mémoire telle que l'ancienne version la gardait : des parties lues, sans question du jour
    r = subprocess.run(["node", "-e", """
const fs=require('fs');const s=fs.readFileSync('tests/guide_question.js','utf8')
 .replace("console.log(JSON.stringify(sortie))","const e=JSON.parse(memoire['trame.guide.fictif']);delete e.jour;delete e.passages;console.log(JSON.stringify({'trame.guide.fictif':JSON.stringify(e)}))");
new Function('require','console',s)(require,console)"""], cwd=RACINE, capture_output=True, text=True, timeout=60,
                       input=json.dumps({"bundle": bundle, "jours": [{"date": "2026-12-29", "mois": 9, "annee": 6,
                                                                       "maison": 1, "lire": 1}]}))
    assert r.returncode == 0, r.stderr[-800:]
    m = json.loads(r.stdout)
    assert _jouer(bundle, 1, 0, memoire=m)[0]["matin"]["q"] != premier["matin"]["q"]


def test_une_fois_lue_un_noeud_se_pose_dans_la_marge_jusqu_au_soir(bundle):
    """maquettes/lu_aujourdhui.html : rien avant la lecture, le nœud et « lu » après, plus rien le lendemain."""
    for j in _jouer(bundle, 20, 1):
        assert not j["matin"]["noeud"] and j["matin"]["marge"] != "lu"
        assert j["apres"]["noeud"] and j["apres"]["marge"] == "lu"
        assert j["apres"]["pourquoi"].startswith("C'est lu pour aujourd'hui.")
    assert not any(j["apres"]["noeud"] for j in _jouer(bundle, 5))


def test_marquer_non_lu_retire_le_noeud(bundle):
    assert not any(j["efface"]["noeud"] for j in _jouer(bundle, 5, 1, effacer=True))


def test_le_fil_ne_se_trace_qu_une_fois_par_jour(bundle):
    jours = _jouer(bundle, 12, 1)
    assert all(j["fil"]["trace"] == [True, False] for j in jours)
    for j in jours:
        fils = re.findall(r'<path[^>]*pathLength="([\d.]+)"[^>]*class="gd-neuf"', j["fil"]["dessin"])
        # une voix entière touche son point ; une partie s'arrête en chemin
        assert len(fils) == 1 and (float(fils[0]) == 1) == j["fil"]["complet"]
    assert {j["fil"]["complet"] for j in jours} == {True, False}
