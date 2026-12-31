"""« Comprendre … » son parent : son caractère au présent, les souvenirs de l'enfant au passé (2026-12-31)."""
import json
import re
from pathlib import Path

CORPUS = Path(__file__).resolve().parent.parent / "data/corpus"
IMPARFAIT = re.compile(r"\b(?!(?:fait|sait|trait|souhait|parfait)\b)\w+(?:ait|aient)\b")


def test_le_parent_se_lit_au_present():
    """À l'imparfait, on croyait la personne disparue (Martin, 2026-12-31)."""
    textes = json.loads((CORPUS / "rel_parent.json").read_text())
    titres = json.loads((CORPUS / "rel_page.json").read_text())["parent"]["titre"]
    for astre in ("lune", "venus", "mars"):
        assert not IMPARFAIT.search(titres[astre]), titres[astre]
        assert len(textes[astre]) == 12
        for signe, x in textes[astre].items():
            t = x["fonctionnement"].replace("comme si de rien n'était", "")
            assert not IMPARFAIT.search(t), (astre, signe, t)
