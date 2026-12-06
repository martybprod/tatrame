"""Cliquet « variété des conseils » : la recette « choisis UNE seule chose » ne regagne
jamais de terrain, et aucune idée des livres distillés ne sert plus de 3 fois.

Les plafonds (tests/golden/plafonds_sources.json) sont le niveau du dernier lot.
Après un lot : `python outils/sources.py --cliquet`. Ils ne remontent jamais.
Cible : focalisation ≤ 5 % de chaque table (voir outils/sources.py).
"""
import json
import pathlib
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "outils"))
import sources  # noqa: E402

PLAFONDS = json.loads(sources.PLAFONDS.read_text())
LISTE = sources.conseils()
MESURES = sources.tableau(LISTE)


@pytest.mark.parametrize("table", sorted(PLAFONDS))
def test_focalisation_ne_remonte_pas(table):
    m = MESURES.get(table, {"focalisation": 0})
    plafond = PLAFONDS[table]["focalisation"]
    assert m["focalisation"] <= plafond, (
        f"{table} : {m['focalisation']} conseils « une seule chose » (plafond {plafond}). "
        f"`python outils/sources.py {table}` pour les voir.")


def test_une_idee_sert_au_plus_trois_fois():
    trop = {i: n for i, n in sources.usages_idees(LISTE).items() if n > sources.MAX_USAGES_IDEE}
    assert not trop, f"idées trop utilisées : {trop}"


def test_la_source_reste_interne():
    """`source_idee` n'est jamais un texte affiché : il a la forme « §26.12 »."""
    mal = [c["idee"] for c in LISTE if c["idee"] and not all(
        __import__("re").fullmatch(r"§\d+\.\d+", x.strip()) for x in c["idee"].split(","))]
    assert not mal, f"source_idee mal formée : {mal[:5]}"
