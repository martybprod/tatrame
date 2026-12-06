"""Les variantes de pas des couches lentes (chantier variété, 2026-12-06).

Une entrée d'année, de mois, de phase ou de Lune en maison peut porter des
`gestes_variantes` : le pas affiché tourne avec la date (chaque semaine pour
l'année et le mois, chaque jour pour la phase et la Lune en maison).
"""
import datetime as dt

import app


ENTREE = {"miroir": "m", "geste": "A", "gestes_variantes": ["B", "C"]}


def test_sans_variantes_rien_ne_change():
    e = {"miroir": "m", "geste": "A"}
    assert app._choisir_geste(e, dt.date(2026, 12, 6), 7) is e


def test_rotation_quotidienne_couvre_tous_les_pas():
    vus = {app._choisir_geste(ENTREE, dt.date(2026, 12, 6) + dt.timedelta(days=i), 1)["geste"]
           for i in range(3)}
    assert vus == {"A", "B", "C"}


def test_rotation_hebdomadaire_stable_dans_la_semaine():
    lundi = dt.date.fromordinal((dt.date(2026, 12, 6).toordinal() // 7) * 7)
    semaine = {app._choisir_geste(ENTREE, lundi + dt.timedelta(days=i), 7)["geste"] for i in range(7)}
    assert len(semaine) == 1
    assert app._choisir_geste(ENTREE, lundi + dt.timedelta(days=7), 7)["geste"] not in semaine


def test_deterministe_et_variantes_jamais_exposees():
    d = dt.date(2027, 3, 14)
    a, b = app._choisir_geste(ENTREE, d, 1), app._choisir_geste(ENTREE, d, 1)
    assert a == b and "gestes_variantes" not in a


def test_le_detail_suit_le_pas_choisi():
    e = {**ENTREE, "detail": dict(ENTREE)}
    s = app._choisir_geste(e, dt.date(2026, 12, 7), 1)
    assert s["detail"]["geste"] == s["geste"] and "gestes_variantes" not in s["detail"]
