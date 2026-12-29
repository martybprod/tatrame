"""« L'accord de tes trois voix » : 72 situations et 21 ententes, assemblables dans tous les sens."""
import json
import pathlib
import re
import sys
from collections import Counter

RACINE = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "outils"))
import reformulation_accord as outil  # noqa: E402

D = json.loads(outil.CORPUS.read_text())
SITUATIONS, ENTENTES = D["accord_situations"], D["accord_ententes"]
DEBUTS = {"vu": "Les gens voient d'abord ", "fond": "Toi, tu ", "elan": "Au fond, tu ",
          "besoin": "Pour te sentir bien, tu as besoin ", "visage": "Quand quelque chose te dérange, ",
          "dedans": "À l'intérieur, "}


def test_tous_les_signes_et_toutes_les_distances():
    assert set(SITUATIONS) == {f"{v}_{s}" for v in DEBUTS for s in outil.SIGNES}
    assert set(ENTENTES) == {f"{l[0]}_{i}" for l in outil.LIENS for i in range(7)}
    assert len(set(SITUATIONS.values())) == 72


def test_chaque_situation_garde_le_debut_qui_relie_les_morceaux():
    assert not [c for c, t in SITUATIONS.items() if not t.startswith(DEBUTS[c.split("_")[0]])]


def test_les_textes_respectent_les_consignes():
    refus = [(c, r) for c, t in SITUATIONS.items() if (r := outil._refus("Situation", t))]
    refus += [(c, e, r) for c, v in ENTENTES.items() for e, (champ, _) in outil.CHAMPS.items()
              if (r := outil._refus(e, v[champ]))]
    assert not refus


def test_les_questions_sont_nouvelles_et_reliees_au_corpus():
    questions = [v["question"] for v in ENTENTES.values()]
    ailleurs = "".join((RACINE / f"data/corpus/{f}.json").read_text() for f in ("objectifs", "a_travailler"))
    assert len(set(questions)) == 21
    assert not [q for q in questions if json.dumps(q, ensure_ascii=False) in ailleurs]
    assert all(re.fullmatch(r"§\d+\.\d+", v["source_idee"]) for v in ENTENTES.values())
    assert max(Counter(v["source_livre"] for v in ENTENTES.values()).values()) <= 0.15 * 21


def test_aller_retour_de_la_reformulation(tmp_path):
    outil.exporter(tmp_path)
    for n in (1, 2, 3):
        r = tmp_path / f"accord-lot{n}.reformule.md"
        r.write_text((tmp_path / f"accord-lot{n}.md").read_text())
        assert outil.integrer(r) == {"changes": 0, "inchanges": 45, "refuses": 0, "manquants": 0}
