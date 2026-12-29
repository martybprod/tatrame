"""Le signet tissé du Portrait : la part de voyelles de chaque colonne (rose = Source)."""
from moteur import numerologie as N


def test_les_voyelles_font_partie_du_compte():
    a = N.appuis(["Camille", "Test"])
    assert sum(a["voyelles"].values()) == 4          # a, i, e, e
    assert all(0 <= a["voyelles"][v] <= a["compte"][v] for v in range(1, 10))


def test_le_geste_est_la_colonne_1():
    noms = ["Marie", "Jeanne", "Exemple"]
    assert N.reduire_total(N.appuis(noms)["compte"][1]) == N.geste(noms)


def test_voyelles_et_consonnes_redonnent_source_et_trace():
    noms = ["Camille", "Test"]
    a = N.appuis(noms)
    voy = sum(v * n for v, n in a["voyelles"].items())
    con = sum(v * (a["compte"][v] - a["voyelles"][v]) for v in a["compte"])
    assert N.reduire_total(voy) == N.source(noms)["base"]
    assert N.reduire_total(con) == N.trace(noms)["base"]
