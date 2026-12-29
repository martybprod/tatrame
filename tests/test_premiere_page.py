"""La première page (maquettes/premiere_page.html, 2026-12-29)."""
import pathlib
import re

PAGE = (pathlib.Path(__file__).resolve().parents[1] / "templates" / "index.html").read_text(encoding="utf-8")
PREMIERE = PAGE[PAGE.index("function premierePage()"):PAGE.index("function pagePersonne(")]


def test_une_personne_qui_arrive_voit_le_terrain():
    assert "if (!profil && !profils.length) { premierePage(); return; }" in PAGE
    for phrase in ("Ton ciel de naissance ressemble à un terrain.",
                   "C’est toi qui choisis ce que tu y fais pousser."):
        assert phrase in PREMIERE


def test_les_champs_utiles_y_sont_sans_tiret_long():
    for champ in ("pp-nom", "pp-date", "pp-heure", "rc-lieu", "pp-code"):
        assert re.search(rf"champ\('{champ}'", PREMIERE), champ
    assert "—" not in PREMIERE


def test_un_lieu_sans_heure_ne_se_calcule_jamais_a_minuit():
    """Avant, l'heure absente devenait 0 h sans que la personne le sache."""
    assert PAGE.count("L’heure et le lieu vont ensemble") == 2
    assert "if (!!lieuChoisi !== !isNaN(nb('#f-heure')))" in PAGE
