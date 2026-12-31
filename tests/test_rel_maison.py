"""« À la maison » : la première phrase s'affiche seule dans la liste, elle doit être concrète (2026-12-31)."""
import json
import re
from pathlib import Path

CORPUS = Path(__file__).resolve().parent.parent / "data/corpus"


def test_la_premiere_phrase_se_comprend_seule():
    signes = {k: v for k, v in json.loads((CORPUS / "rel_maison.json").read_text()).items() if not k.startswith("_")}
    assert len(signes) == 12
    for signe, x in signes.items():
        une = re.split(r"(?<=\.)\s", x["apaise"])[0]
        assert "{p}" in une and len(une) <= 115, (signe, une)
        assert not re.search(r"d'aplomb|en mouvement|horizon|avant les mots|se poser|souffler", une), (signe, une)
