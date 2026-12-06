"""La carte du matin : l'amorce du message du jour par défaut, une autre couche
quand sa famille vient d'être servie (moteur/familles.py)."""
import datetime as dt

from moteur import familles as F

D = dt.date(2026, 12, 7)
MSG = ("Aujourd'hui", "Appelle quelqu'un que tu aimes ce soir.")          # lien
COUCHES = [("La Lune aujourd'hui", "Savoure ton café au soleil ce matin."),  # savourer
           ("Ton mois", "Marche vingt minutes après le repas.")]             # corps


def test_message_garde_la_carte_si_famille_neuve():
    assert F.conseil_du_matin(D, MSG, COUCHES, ["corps"])["origine"] == "Aujourd'hui"


def test_autre_couche_si_famille_deja_servie():
    c = F.conseil_du_matin(D, MSG, COUCHES, ["lien"])
    assert c["origine"] != "Aujourd'hui" and c["famille"] != "lien"


def test_recette_une_seule_chose_jamais_en_tete():
    msg = ("Aujourd'hui", "Choisis une seule chose à faire aujourd'hui.")
    assert F.conseil_du_matin(D, msg, COUCHES, [])["origine"] != "Aujourd'hui"


def test_deterministe():
    assert F.conseil_du_matin(D, MSG, COUCHES, ["lien"]) == F.conseil_du_matin(D, MSG, COUCHES, ["lien"])
