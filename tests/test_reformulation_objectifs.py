"""L'aller-retour avec ChatGPT pour les questions de la semaine."""
import json
import re
import sys

import pytest

import app as application

sys.path.insert(0, str(application.RACINE / "outils"))
import reformulation_objectifs as RO  # noqa: E402


@pytest.fixture
def atelier(tmp_path, monkeypatch):
    """Une copie du corpus et des pilotes : le vrai fichier n'est jamais touché."""
    for nom in ("CORPUS", "PILOTES"):
        source = getattr(RO, nom)
        copie = tmp_path / source.name
        if source.exists():
            copie.write_text(source.read_text())
        monkeypatch.setattr(RO, nom, copie)
    return tmp_path


def _retour(atelier, lot, transforme=lambda t: t):
    textes = (atelier / f"objectifs-lot{lot}.md").read_text().split("## Les textes")[1]
    f = atelier / f"objectifs-lot{lot}.reformule.md"
    f.write_text("Voici :\n```markdown\n" + transforme(textes) + "\n```\n")
    return f


def test_un_aller_retour_sans_changement_ne_change_rien(atelier):
    avant = RO.CORPUS.read_text()
    RO.exporter(atelier)
    total = 0
    for lot in range(1, 5):
        r = RO.integrer(_retour(atelier, lot), appliquer=True)
        assert (r["changes"], r["refuses"], r["manquants"]) == (0, 0, 0)
        total += r["inchanges"]
    assert total == 72 * 2 + 96 + 12
    assert RO.CORPUS.read_text() == avant


def test_les_changements_arrivent_au_bon_endroit(atelier):
    RO.exporter(atelier)
    d = json.loads(RO.CORPUS.read_text())
    f = d["nombres"]["1"]["mars"]
    neuf = "Quelle petite chose as-tu envie de mettre en route ?"
    # Apostrophe courbe et espace insécable : ce que ChatGPT rend souvent.
    r = RO.integrer(_retour(atelier, 1, lambda t: t.replace(
        f["question"], neuf.replace(" ?", "\u00a0?")).replace(
        f"temps {f['temps']}.", "temps pour lancer quelque chose d’heureux.")), appliquer=True)
    assert (r["changes"], r["refuses"], r["manquants"]) == (2, 0, 0)
    g = json.loads(RO.CORPUS.read_text())["nombres"]["1"]["mars"]
    assert g == {**f, "question": neuf, "temps": "pour lancer quelque chose d'heureux"}


@pytest.mark.parametrize("mauvaise", [
    "Tu devrais commencer quoi ?",
    "Commence une chose cette semaine.",
    "Que voulez-vous commencer ?",
    "Et toi ? Que commences-tu ?",
    "Qu'est-ce que tu aimerais " + "vraiment " * 18 + "commencer ?",
])
def test_les_questions_hors_ton_sont_refusees(atelier, mauvaise):
    avant = RO.CORPUS.read_text()
    RO.exporter(atelier)
    question = json.loads(avant)["nombres"]["1"]["mars"]["question"]
    r = RO.integrer(_retour(atelier, 1, lambda t: t.replace(question, mauvaise)), appliquer=True)
    assert (r["changes"], r["refuses"]) == (0, 1)
    assert RO.CORPUS.read_text() == avant


def test_un_doublon_et_un_oubli_sont_signales(atelier):
    RO.exporter(atelier)
    n = json.loads(RO.CORPUS.read_text())["nombres"]["1"]
    r = RO.integrer(_retour(atelier, 1, lambda t: t.replace(
        n["mars"]["question"], n["jupiter"]["question"])))
    assert r["refuses"] == 1
    r = RO.integrer(_retour(atelier, 1, lambda t: re.sub(
        r"#### \[objectifs:nombres:1-mars\].*?(?=####)", "", t, flags=re.S)))
    assert r["manquants"] == 1
