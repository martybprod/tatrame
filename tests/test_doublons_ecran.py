"""Le pas des couches lentes évite les familles déjà prises à l'écran.

Chantier « doublons d'écran » (2026-12-06, BRIEF_doublons_famille_ecran.md).
Deux conseils de la même famille sur un même écran s'affaiblissent l'un
l'autre : le pas du jour, choisi parmi `geste` + `gestes_variantes`, prend
donc une famille neuve quand c'est possible — sans jamais casser le rythme
(tous les 7 jours pour l'année et le mois) ni le déterminisme.
"""
import datetime as dt

import app
from moteur.familles import famille

# Trois pas, trois familles sûres : lien, corps, écriture.
PAS = ["Appelle une amie aujourd'hui.",       # lien
       "Marche vingt minutes ce matin.",      # corps
       "Note trois mots dans ton carnet."]    # écriture
ENTREE = {"miroir": "m", "geste": PAS[0], "gestes_variantes": PAS[1:]}
NON_CLASSE = "Tourne la clé dans la serrure deux fois."     # famille « autre »

NAISSANCE = dict(annee=1975, mois=7, jour=16, heure=14, minute=30,
                 lat=48.1266, lon=-69.1697, fuseau="America/Toronto")
PROFIL = {"id": "test-doublons", "complet": True, "fold": 0,
          "prenoms_nom": "Test Doublons", "naissance": dict(NAISSANCE)}


def _date_au_pas(i, rythme=1):
    """Une date dont le pas donné par la date (seule) est PAS[i]."""
    base = dt.date(2026, 12, 6).toordinal()
    return dt.date.fromordinal(base + (i - base) % len(PAS))


def _gestes(date):
    """Les pas affichés d'un vrai jour calculé (chemin brut, sans mémo)."""
    d = app._jour_pour_calcule(PROFIL, date)
    return {g: (t or {}).get("geste") for g, t in (d.get("textes") or {}).items()}


# ------------------------------------------------ le choix du pas, à l'unité

def test_un_doublon_evitable_prend_une_famille_neuve():
    """Le pas de la date tombe dans une famille déjà à l'écran, et une autre
    famille existe dans la liste : la variante choisie doit être neuve."""
    d = _date_au_pas(0)                            # le pas de la date : lien
    s = app._choisir_geste(ENTREE, d, 1, {"lien"})
    assert s["geste"] != PAS[0]
    assert famille(s["geste"]) not in {"lien", "autre"}


def test_sans_famille_neuve_le_pas_de_la_date_reste():
    """Toutes les familles sont prises : le rythme vaut plus que l'écran."""
    d = _date_au_pas(0)
    s = app._choisir_geste(ENTREE, d, 1, {"lien", "corps", "ecriture"})
    assert s["geste"] == PAS[0]


def test_le_pas_de_la_date_ne_bouge_pas_sans_collision():
    d = _date_au_pas(1)
    assert app._choisir_geste(ENTREE, d, 1, {"lien"})["geste"] == PAS[1]


def test_la_famille_autre_ne_compte_jamais():
    """Un pas non classé n'est jamais un doublon : il reste celui de la date,
    même quand l'écran est chargé."""
    entree = {"miroir": "m", "geste": NON_CLASSE, "gestes_variantes": PAS[1:]}
    d = _date_au_pas(0)
    s = app._choisir_geste(entree, d, 1, {"corps", "ecriture"})
    assert s["geste"] == NON_CLASSE


def test_on_ne_fuit_pas_vers_l_inclassable():
    """Une variante « autre » n'est pas une échappatoire : on la passe et on
    prend la première vraie famille neuve."""
    entree = {"miroir": "m", "geste": PAS[0],
              "gestes_variantes": [NON_CLASSE, PAS[1]]}
    d = _date_au_pas(0)
    s = app._choisir_geste(entree, d, 1, {"lien"})
    assert famille(s["geste"]) == "corps"


def test_le_balayage_revient_au_debut_de_la_liste():
    entree = {"miroir": "m", "geste": PAS[0], "gestes_variantes": [PAS[1]]}
    d = _date_au_pas(1)                            # le pas de la date : corps
    s = app._choisir_geste(entree, d, 1, {"corps"})
    assert s["geste"] == PAS[0]                    # lien, trouvé en revenant au début


def test_le_pas_du_prochain_tour_n_est_pas_pris_d_avance():
    """Le pas juste après celui de la date sera servi demain par la rotation :
    l'esquive passe outre quand une autre famille neuve existe — sinon le même
    pas s'afficherait deux jours (ou deux semaines) de suite."""
    d = _date_au_pas(0)                            # pas de la date : lien
    s = app._choisir_geste(ENTREE, d, 1, {"lien"})
    assert s["geste"] == PAS[2]                    # écriture, PAS corps (demain)


def test_le_pas_du_prochain_tour_est_le_seul_recours():
    """Quand le pas du prochain tour est la SEULE famille neuve, on le prend
    quand même : un doublon évité vaut mieux qu'un texte répété."""
    entree = {"miroir": "m", "geste": PAS[0], "gestes_variantes": [PAS[1]]}
    d = _date_au_pas(0)
    s = app._choisir_geste(entree, d, 1, {"lien"})
    assert famille(s["geste"]) == "corps"


def test_hebdo_le_pas_de_la_semaine_prochaine_jamais_deux_fois():
    """La même situation en HEBDO : prendre le pas de la semaine prochaine
    le servirait deux semaines de suite — on garde celui de la date, doublon
    compris (le rythme vaut plus que l'écran)."""
    entree = {"miroir": "m", "geste": PAS[0], "gestes_variantes": [PAS[1]]}
    base = dt.date(2026, 12, 6).toordinal()
    d = dt.date.fromordinal((base // 7 + (0 - base // 7) % 2) * 7)   # idx 0
    assert (d.toordinal() // 7) % 2 == 0
    s = app._choisir_geste(entree, d, 7, {"lien"})
    assert s["geste"] == PAS[0]                    # celui de la date, gardé


def test_la_fuite_tourne_entre_les_candidats():
    """Plusieurs pas de familles neuves : celui qui est pris tourne avec la
    date, pour que des jours qui se suivent ne fuient pas vers le même."""
    cinq = {"miroir": "m", "geste": PAS[0],
            "gestes_variantes": [PAS[1], PAS[2],
                                 "Remercie quelqu'un pour un service rendu.",   # gratitude
                                 "Parle-toi comme à une amie ce soir."]}        # douceur
    base = dt.date(2026, 12, 6).toordinal()
    d1 = dt.date.fromordinal(base - base % 5)      # index 0 dans la liste de cinq
    d2 = d1 + dt.timedelta(days=5)                 # même index, un tour plus loin
    assert app._choisir_geste(cinq, d2, 1, set())["geste"] == PAS[0]
    a = app._choisir_geste(cinq, d1, 1, {"lien"})["geste"]
    b = app._choisir_geste(cinq, d2, 1, {"lien"})["geste"]
    assert a != b
    assert famille(a) != "corps" and famille(b) != "corps"   # jamais le pas de demain


def test_sans_familles_la_rotation_de_la_date_reste_intacte():
    """Sans écran donné, la fonction garde son comportement historique : le
    pas ne dépend que de la date (testé aussi dans test_variantes_gestes)."""
    d = _date_au_pas(2)
    assert app._choisir_geste(ENTREE, d, 1)["geste"] == PAS[2]
    assert app._choisir_geste(ENTREE, d, 1, set())["geste"] == PAS[2]


# ------------------------------------------------- la période hebdomadaire

def test_debut_periode_coupe_sur_le_premier_du_mois():
    """La semaine de rotation peut chevaucher le 1er : la période du mois
    commence alors au 1er, celle de l'année au début de la semaine."""
    d = dt.date(2026, 12, 3)
    assert app._debut_periode("mois_perso", d) == dt.date(2026, 12, 1)
    assert app._debut_periode("annee_perso", d) == dt.date(2026, 11, 29)


def test_debut_periode_coupe_sur_le_premier_de_l_annee():
    d = dt.date(2027, 1, 2)
    assert app._debut_periode("annee_perso", d) == dt.date(2027, 1, 1)
    assert app._debut_periode("mois_perso", d) == dt.date(2027, 1, 1)


def test_debut_periode_est_stable():
    """Le premier jour d'une période est dans sa propre période (pas de
    récursion infinie quand le jour s'ancrage se calcule lui-même)."""
    for d in (dt.date(2026, 12, 3), dt.date(2026, 12, 9), dt.date(2027, 1, 2)):
        for genre in ("annee_perso", "mois_perso"):
            debut = app._debut_periode(genre, d)
            assert app._debut_periode(genre, debut) == debut


# --------------------------------------------- le jour calculé, de bout en bout

def test_le_pas_hebdo_tient_toute_la_periode():
    """L'année et le mois changent de pas chaque semaine, pas en cours de
    semaine : sur une période entière (semaine × entrée), un seul pas."""
    milieu = dt.date(2026, 12, 9)                  # semaine du 6 au 12 décembre
    for genre in ("annee_perso", "mois_perso"):
        debut = app._debut_periode(genre, milieu)
        jours = [debut + dt.timedelta(days=i) for i in range(7)]
        assert all(app._debut_periode(genre, d) == debut for d in jours)
        vus = {_gestes(d)[genre] for d in jours}
        assert len(vus) == 1, f"{genre} a changé de pas en cours de semaine : {vus}"


def test_deux_calculs_du_meme_jour_donnent_les_memes_textes():
    """La thèse déterministe, sur le chemin complet : une note du journal
    retrouve son miroir en recalculant le jour (mémo vidée entre les deux)."""
    d = dt.date(2026, 12, 9)
    a = _gestes(d)
    app._MEMO_JOURS.clear()
    assert _gestes(d) == a



# ---- « Autre piste pour aujourd'hui » (2026-12-07) ----
import datetime as _dt
from moteur import familles as _F


def test_autre_piste_change_de_famille():
    couches = [("Ton mois", "Note trois idées dans ton carnet."),
               ("La Lune aujourd'hui", "Savoure ton café en silence.")]
    p = _F.autre_piste(_dt.date(2026, 12, 7), "Écris une liste de tes envies.", couches)
    assert p["origine"] == "La Lune aujourd'hui" and p["famille"] == "savourer"


def test_autre_piste_ecarte_la_veille_et_reste_deterministe():
    couches = [("Ton mois", "Savoure ton repas."), ("La phase", "Marche dix minutes.")]
    d = _dt.date(2026, 12, 7)
    a = _F.autre_piste(d, "Écris.", couches)
    assert a == _F.autre_piste(d, "Écris.", couches)
    b = _F.autre_piste(d, "Écris.", couches, exclus=(a["texte"],))
    assert b and b["texte"] != a["texte"]
