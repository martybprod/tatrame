"""Pas de négatif gratuit (« sans drame ») dans les messages du jour et les transits lents.

Martin, 2026-12-29 : à quoi ça sert, si personne n'y pensait ? Une négation qui répond
à une pensée déjà là (« pas un échec », « tu n'as pas à… ») est au contraire souvent le
cœur du message : elle se garde, et ce filet la laisse passer. Voir CHARTE.md, tic E.
"""
import json
import re
from pathlib import Path

import pytest

CORPUS = Path(__file__).parent.parent / "data/corpus"

TICS = re.compile(r"\bsans (?:aucun |grand |cet |presque )?(?:drame|casse|heurts?|effort|lutte|conflit)\b", re.I)


def _textes(o, cle=()):
    if isinstance(o, dict):
        for k, v in o.items():
            yield from _textes(v, cle + (str(k),))
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from _textes(v, cle + (str(i),))
    elif isinstance(o, str) and not cle[-1].startswith("_"):
        yield "/".join(cle), o.replace("’", "'")


@pytest.mark.parametrize("nom", ["transits", "fil", "transits_lents"])
def test_aucun_negatif_gratuit(nom):
    corpus = json.loads((CORPUS / f"{nom}.json").read_text(encoding="utf-8"))
    fautes = []
    for cle, texte in _textes(corpus):
        for phrase in re.split(r"(?<=[.!?…])\s+", texte):
            if TICS.search(phrase):
                fautes.append(f"{cle} : {phrase}")
    assert not fautes, "\n".join(fautes[:20])
