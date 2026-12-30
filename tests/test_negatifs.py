"""Les messages du jour n'amènent pas un négatif pour le nier (« sans drame »).

Martin, 2026-12-29 : la négation fait entrer une idée à laquelle la personne ne
pensait pas. On dit ce qui est là. Voir CHARTE.md, « Le ton positif », tic E.
"""
import json
import re
from pathlib import Path

import pytest

CORPUS = Path(__file__).parent.parent / "data/corpus"

TICS = re.compile(
    r"\bsans (?:\w+ )?(?:drame|honte|culpabilité|peur|crainte|jugement|reproche|regret|casse|heurt|"
    r"violence|lutte|combat|conflit|effort|forcer|lutter|t'excuser|te juger|te justifier|te presser|"
    r"te forcer|craindre|brusquer|avoir à)\b"
    r"|\bce (?:n'est|n'était|ne sont) (?:pas|ni)\b"
    r"|\b(?:pas besoin d|n'as pas à|n'as pas besoin|n'as rien à|rien ne t'oblige)"
    r"|\bn'a rien d"
    r"|, pas (?:de |d'|un |une |le |la |les |l'|ta |ton |par |pour |contre )",
    re.I)

# Relues et gardées : la négation y dit quelque chose de vrai et d'utile.
GARDEES = (
    "en te disant que ce n'est pas le moment",
    "ce n'est pas à elle de deviner",
    "pas par « je suis »",      # des consignes d'écriture précises
    "pas par « tu »",
)


def _textes(o, cle=()):
    if isinstance(o, dict):
        for k, v in o.items():
            yield from _textes(v, cle + (str(k),))
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from _textes(v, cle + (str(i),))
    elif isinstance(o, str) and not cle[-1].startswith("_"):
        yield "/".join(cle), o.replace("’", "'")


@pytest.mark.parametrize("nom", ["transits", "fil"])
def test_aucun_negatif_pose_pour_etre_nie(nom):
    corpus = json.loads((CORPUS / f"{nom}.json").read_text(encoding="utf-8"))
    fautes = []
    for cle, texte in _textes(corpus):
        for phrase in re.split(r"(?<=[.!?…])\s+", texte):
            if TICS.search(phrase) and not any(g in phrase for g in GARDEES):
                fautes.append(f"{cle} : {phrase}")
    assert not fautes, "\n".join(fautes[:20])
