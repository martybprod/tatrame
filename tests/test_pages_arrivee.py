"""Après le mot de passe : l'écran d'accueil, puis les rappels (maquettes/arrivee.html, 2026-12-29)."""
import pathlib
import re

RACINE = pathlib.Path(__file__).resolve().parents[1]
PAGE = (RACINE / "templates" / "index.html").read_text(encoding="utf-8")


def _morceau(debut, fin):
    i = PAGE.index(debut)
    return PAGE[i:PAGE.index(fin, i)]


ACCUEIL = _morceau("function pageEcranAccueil(", "/* Les rappels, à l'arrivée")
RAPPELS = _morceau("function rappelsHTML(", "/* ═══ LA CARTE DU CIEL")
ARRIVEE = _morceau("function ouvrirEtapeRappels(", "/* iPhone, première ouverture")


def test_l_icone_vient_avant_les_rappels():
    assert "inviterInstallationPWA(() => ouvrirEtapeRappels(demarrer))" in PAGE


def test_sur_iphone_les_rappels_attendent_l_ouverture_depuis_l_icone():
    """Dans Safari, un iPhone n'a pas de rappels : on ne les propose que là où ils existent."""
    assert "if (!rappelsPossibles()) return ensuite();" in ARRIVEE
    regle = _morceau("const rappelsAProposer", ";\n")
    for condition in ("surIPhone()", "depuisIcone()", "rappelsPossibles()", "!localStorage.getItem(CLE_RAPPELS_VUS)"):
        assert condition in regle
    demarrage = _morceau("async function demarrer()", "dessinerPuce()")
    assert demarrage.index("if (!profilId)") < demarrage.index("rappelsAProposer()")


def test_une_seule_page_de_rappels():
    assert "rappelsHTML(" in ARRIVEE and "brancherRappels(" in ARRIVEE
    reglages = _morceau("async function ouvrirReglagesRappels()", "/* ═══ LA CARTE DU CIEL")
    assert "rappelsHTML(" in reglages and "brancherRappels(" in reglages


def test_les_mots():
    for page in (ACCUEIL, RAPPELS, ARRIVEE):
        assert not re.search(r"[^/*]—", re.sub(r"/\*.*?\*/|//.*", "", page, flags=re.S))
    assert "au bas de la page Le Jour" in RAPPELS and "au bas de la page Le Jour" in ARRIVEE
    assert "jamais optimisés" not in PAGE and "ne supporte pas" not in PAGE


def test_les_images_existent():
    assert (RACINE / "static/ta-trame-icone-192.png").exists()
    assert all((RACINE / f"static/img/tuto-pwa/{i}.webp").exists() for i in range(1, 5))
