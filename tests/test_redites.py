"""Cliquet anti-redites : aucun fichier du corpus ne doit gagner de redites.

Les plafonds (tests/golden/plafonds_redites.json) sont le niveau atteint à la
dernière passe. Après une passe d'épuration : `python outils/redites.py --cliquet`
pour les abaisser. Ils ne remontent jamais.
"""
import json
import sys
import pathlib

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "outils"))
import redites  # noqa: E402

PLAFONDS = json.loads(redites.PLAFONDS.read_text())
MESURES = redites.tableau()


@pytest.mark.parametrize("stem", sorted(MESURES))
def test_pas_plus_de_redites(stem):
    plafond = PLAFONDS.get(stem)
    assert plafond is not None, f"{stem} : nouveau fichier — lance `python outils/redites.py --cliquet`"
    m = MESURES[stem]
    for k, v in plafond.items():
        assert m[k] <= v, (
            f"{stem} : {k} = {m[k]} (plafond {v}). Une redite est revenue — "
            f"`python outils/redites.py {stem}` pour la trouver."
        )
