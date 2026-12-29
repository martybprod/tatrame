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
    for lot in range(1, 7):
        r = RO.integrer(_retour(atelier, lot), appliquer=True)
        assert (r["changes"], r["refuses"], r["manquants"]) == (0, 0, 0)
        total += r["inchanges"]
    assert total == 72 * 2 + 96 + 12 + 96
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


def test_les_lots_du_mois_ont_leurs_propres_consignes(atelier):
    RO.exporter(atelier, lots=[5, 6])
    assert {f.name for f in atelier.glob("objectifs-lot*.md")} == {"objectifs-lot5.md", "objectifs-lot6.md"}
    texte = (atelier / "objectifs-lot5.md").read_text()
    consignes, textes = texte.split("## Les textes")
    for mot in ("Chaque lundi", "Contexte", "Domaine", "nouvelle Lune"):
        assert mot not in consignes
    assert re.findall(r"^(\d+)\. ", consignes, re.M) == [str(n) for n in range(1, 17)]
    assert textes.count("Question : ") == textes.count("Déjà posée : ") == 40


def test_un_retour_du_mois_arrive_au_bon_endroit(atelier):
    RO.exporter(atelier, lots=[5, 6])
    d = json.loads(RO.CORPUS.read_text())
    f, l = d["nombres"]["1"]["mars"], d["maisons"]["7"]["mois"][1]
    # ChatGPT peut oublier les lignes « Déjà posée » : elles ne comptent pas.
    sans = lambda t: re.sub(r"Déjà posée : .*\n", "", t)  # noqa: E731
    r5 = RO.integrer(_retour(atelier, 5, lambda t: sans(t).replace(
        f["mois"]["question"], "Quel projet te ferait plaisir ?")), appliquer=True)
    r6 = RO.integrer(_retour(atelier, 6, lambda t: sans(t).replace(
        l["question"], "Quels mots voudrais-tu offrir ?")), appliquer=True)
    assert all((r["changes"], r["refuses"], r["manquants"]) == (1, 0, 0) for r in (r5, r6))
    neuf = json.loads(RO.CORPUS.read_text())
    assert neuf["nombres"]["1"]["mars"] == {**f, "mois": {**f["mois"], "question": "Quel projet te ferait plaisir ?"}}
    assert neuf["maisons"]["7"]["mois"][1]["question"] == "Quels mots voudrais-tu offrir ?"


def test_les_lots_de_l_annee_font_l_aller_retour(atelier):
    RO.exporter(atelier, lots=[7, 8])
    d = json.loads(RO.CORPUS.read_text())
    consignes, textes = (atelier / "objectifs-lot7.md").read_text().split("## Les textes")
    for mot in ("Chaque lundi", "Au début du mois", "Domaine", "nouvelle Lune", "ce mois-ci"):
        assert mot not in consignes
    assert textes.count("Question : ") == 40
    assert (atelier / "objectifs-lot8.md").read_text().split("## Les textes")[1].count("Question : ") == 32 + 14 + 12
    f, c = d["nombres"]["3"]["mercure"]["annee"], d["annee"]["cartes"]["12"]
    r7 = RO.integrer(_retour(atelier, 7, lambda t: t.replace(f["question"], "Qu'as-tu envie de dire au monde ?")), appliquer=True)
    r8 = RO.integrer(_retour(atelier, 8, lambda t: t.replace(c["celle"], "d'un nouveau regard")), appliquer=True)
    assert all((r["changes"], r["refuses"], r["manquants"]) == (1, 0, 0) for r in (r7, r8))
    neuf = json.loads(RO.CORPUS.read_text())
    assert neuf["nombres"]["3"]["mercure"]["annee"]["question"] == "Qu'as-tu envie de dire au monde ?"
    assert neuf["annee"]["cartes"]["12"] == {**c, "celle": "d'un nouveau regard"}
