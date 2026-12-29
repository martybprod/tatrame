"""« Ce que tu peux travailler » : 72 textes, deux questions chacun, tous reliés au corpus."""
import json
import pathlib
import re
import sys
from collections import Counter

RACINE = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "outils"))
import reformulation_travailler as outil  # noqa: E402

TEXTES = json.loads(outil.CORPUS.read_text())["a_travailler"]
QUESTIONS = [v[c] for v in TEXTES.values() for c in ("avec_toi", "avec_les_autres")]


def test_un_texte_par_astre_et_par_signe():
    assert set(TEXTES) == {f"{a}_{s}" for a in outil.PLANETES for s in outil.SIGNES}


def test_aucune_question_posee_deux_fois_meme_avec_les_objectifs():
    objectifs = (RACINE / "data/corpus/objectifs.json").read_text()
    textes = [q["question"] for q in QUESTIONS]
    assert len(set(textes)) == 144
    assert not [t for t in textes if json.dumps(t, ensure_ascii=False) in objectifs]


def test_les_idees_sont_variees():
    assert all(re.fullmatch(r"§\d+\.\d+", q["source_idee"]) for q in QUESTIONS)
    assert max(Counter(q["source_idee"] for q in QUESTIONS).values()) <= 3
    assert max(Counter(q["source_livre"] for q in QUESTIONS).values()) <= 0.15 * len(QUESTIONS)


def test_chaque_texte_passe_les_controles_de_l_outil():
    mal = {(c, champ): r for c, v in TEXTES.items() for _, champ in outil.CHAMPS
           if (r := outil._refus(champ, outil._lire(v, champ)))}
    assert not mal


def test_un_lot_rendu_tel_quel_ne_change_rien(tmp_path):
    outil.exporter(tmp_path)
    for n in (1, 2, 3):
        retour = tmp_path / f"travailler-lot{n}.reformule.md"
        retour.write_text((tmp_path / f"travailler-lot{n}.md").read_text().split("## Les textes")[1])
        assert outil.integrer(retour) == {"changes": 0, "inchanges": 96, "refuses": 0, "manquants": 0}
