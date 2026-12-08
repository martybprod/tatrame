"""Les transits lents — fenêtres (début, points exacts, fin) des passages de
Jupiter, Saturne et Pluton sur le Soleil, la Lune, l'Ascendant et le MC.

Le moteur reçoit les longitudes par `serie` : ici, un ciel FABRIQUÉ (mouvement
linéaire, boucle de rétrogradation) dont on connaît les réponses d'avance.
Puis un contrôle de bout en bout sur les vraies éphémérides, via l'API.
"""
import datetime as dt
import math

from moteur import transits_lents as TL

from tests.test_profils import SAISIE, client   # noqa: F401 (fixture pytest)

J0 = dt.date(2027, 1, 1)
THEME = {"corps": {"soleil": {"lon": 100.0}, "lune": {"lon": 250.0}},
         "angles": {"asc": {"lon": 20.0}, "mc": {"lon": 290.0}}}
LOIN = 175.0          # une longitude qui ne touche aucun point de THEME


def ciel(saturne=None, jupiter=None, pluton=None):
    """Une `serie` fabriquée : chaque astre est une fonction (jours depuis J0) → lon."""
    f = {"saturne": saturne, "jupiter": jupiter, "pluton": pluton}

    def serie(astre, jours):
        g = f[astre] or (lambda t: LOIN)
        return [g((j - J0).days) % 360.0 for j in jours]
    return serie


def test_passage_direct_simple():
    # Saturne avance de 0,1°/jour et passe sur le Soleil (100°) à J0 :
    # orbe 1° → du jour −10 au jour +10.
    s = ciel(saturne=lambda t: 100.0 + 0.1 * t)
    r = TL.transits_lents(THEME, J0, s)
    assert [x["cle"] for x in r] == ["saturne_conjonction_soleil"]
    x = r[0]
    assert x["debut"] == (J0 - dt.timedelta(days=10)).isoformat()
    assert x["fin"] == (J0 + dt.timedelta(days=10)).isoformat()
    assert x["exacts"] == [J0.isoformat()]
    assert x["aspect"] == "conjonction" and x["point"] == "soleil"
    assert not x["debut_ouvert"] and not x["fin_ouvert"]


def test_la_fenetre_ne_bouge_pas_d_un_jour_a_l_autre():
    s = ciel(saturne=lambda t: 100.0 + 0.1 * t)
    fen = {(x["debut"], x["fin"], tuple(x["exacts"]))
           for d in range(-10, 11)
           for x in TL.transits_lents(THEME, J0 + dt.timedelta(days=d), s)}
    assert len(fen) == 1


def test_hors_orbe_rien():
    s = ciel(saturne=lambda t: 100.0 + 0.1 * t)
    assert TL.transits_lents(THEME, J0 + dt.timedelta(days=11), s) == []
    assert TL.transits_lents(THEME, J0 - dt.timedelta(days=11), s) == []


def test_retrogradation_trois_exacts_un_seul_passage():
    # Jupiter fait une boucle autour du carré au Soleil (190°) : trois
    # passages exacts, et des sorties d'orbe entre eux.
    # Écart à la cible : 10·(x/2 − sin x), x = 2πt/365 → exacts aux jours
    # 0 et ≈ ±110, et ~3,4° d'écart entre eux (hors de l'orbe de 1°).
    w = 2 * math.pi / 365.0
    lon = lambda t: 190.0 + 10.0 * (w * t / 2 - math.sin(w * t))
    s = ciel(jupiter=lon)
    r = [x for x in TL.transits_lents(THEME, J0, s) if x["cle"] == "jupiter_carre-opposition_soleil"]
    assert len(r) == 1
    x = r[0]
    assert len(x["exacts"]) == 3
    assert x["debut"] < x["exacts"][0] < x["exacts"][1] < x["exacts"][2] < x["fin"]
    # Entre deux exacts, hors orbe, le passage reste actif et le dit.
    milieu = dt.date.fromisoformat(x["exacts"][0]) + dt.timedelta(days=30)
    m = [y for y in TL.transits_lents(THEME, milieu, s) if y["cle"] == x["cle"]]
    assert m and m[0]["debut"] == x["debut"] and m[0]["fin"] == x["fin"]
    assert m[0]["dans_orbe"] is False


def test_sextile_trigone_des_deux_cotes_et_nouveau():
    # Pluton à 60° AVANT l'Ascendant (20° − 60° = 320°) : sextile, orbe 3°.
    s = ciel(pluton=lambda t: 316.5 + 0.01 * t)   # entre dans l'orbe (317°) au jour 50
    d = J0 + dt.timedelta(days=55)
    r = TL.transits_lents(THEME, d, s)
    assert [x["cle"] for x in r] == ["pluton_sextile-trigone_asc"]
    assert r[0]["aspect"] == "sextile" and r[0]["nouveau"] is True
    assert r[0]["debut"] == (J0 + dt.timedelta(days=50)).isoformat()
    assert r[0]["exacts"] == [(J0 + dt.timedelta(days=350)).isoformat()]
    assert r[0]["fin"] == (J0 + dt.timedelta(days=650)).isoformat()   # près de deux ans


def test_sans_angles_ni_heure():
    theme = {"corps": {"soleil": {"lon": 100.0}, "lune": {"lon": 250.0}}, "angles": {}}
    s = ciel(saturne=lambda t: 20.0 + 0.1 * t)    # sur l'Ascendant absent
    assert TL.transits_lents(theme, J0, s) == []


def test_api_jour_expose_les_fenetres(client):   # noqa: F811
    client.post("/api/profil", json=SAISIE)
    un = client.get("/api/jour/jean-test?date=2026-12-07").get_json()
    deux = client.get("/api/bundle/jean-test?date=2026-12-07").get_json()["jour"]
    tl = un["transits_lents"]
    assert isinstance(tl, list)
    assert tl == deux["transits_lents"]
    for x in tl:
        assert x["astre"] in TL.ASTRES and x["point"] in TL.POINTS
        assert x["cle"] == f"{x['astre']}_{x['classe']}_{x['point']}"
        assert x["debut"] <= "2026-12-07" <= x["fin"]
        assert x["texte"]
