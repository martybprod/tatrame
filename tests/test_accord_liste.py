"""« L'accord de tes trois voix » : la liste parle de la personne, pas seulement des catégories (2026-12-31)."""
import json
import re
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent


def test_la_premiere_phrase_de_chaque_cote_se_lit_seule():
    """Elle remonte dans la liste du Ciel : courte, et sans mot qui renvoie à une phrase absente."""
    textes = json.loads((RACINE / "data/corpus/accord_voix.json").read_text())["accord_situations"]
    assert len(textes) == 72
    for cle, t in textes.items():
        une = re.split(r"(?<=[.!?])\s", t)[0]
        assert 20 < len(une) <= 90, (cle, une)
        assert not re.match(r"(Il|Elle|Ils|Elles|Ça|Cela|Mais|Et|Alors)\b", une), (cle, une)


def test_la_liste_montre_ce_qui_parle_de_la_personne():
    page = (RACINE / "templates/index.html").read_text()
    assert "l.situations.map(x => enPhrases(x)[0]).join(' ')" in page
