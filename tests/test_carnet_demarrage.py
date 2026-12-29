"""« Ta semaine » ne doit jamais manquer au démarrage (retour de Martin, 2026-12-29)."""
import pathlib

RACINE = pathlib.Path(__file__).resolve().parents[1]


def test_les_fichiers_differes_se_rattrapent_seuls():
    """guide.js et carnet.js sont « defer » : ils peuvent arriver après chargerJour().
    Chacun doit donc remplir sa zone lui-même en arrivant."""
    fin = lambda f: (RACINE / "static" / f).read_text(encoding="utf-8")[-400:]
    assert "carteJour();\n})();" in fin("guide.js")
    assert "window.carnetRafraichir();\n})();" in fin("carnet.js")
