"""LES TRANSITS LENTS — « Que traverses-tu en ce moment ? » (2026-12-07)

Jupiter, Saturne et Pluton restent des semaines, des mois, parfois des
années sur un même point du thème. `jour.transits` les voit, mais seulement
le jour même. Ici on calcule la FENÊTRE de chaque passage actif à une date :
quand il commence, quand il est exact (une à trois fois, à cause des
rétrogradations), quand il se termine.

📐 Méthode : on parcourt les éphémérides autour de la date, à pas de
`PAS_JOURS`, sur une durée propre à chaque astre (Pluton avance si lentement
qu'un passage dans son orbe de 3° peut durer des années). Un passage est
« actif » si l'astre est dans l'orbe du jour (`jour.ORBES_TRANSIT`). Les
sorties d'orbe brèves (une boucle de rétrogradation qui ressort puis revient)
sont fusionnées : c'est UN même passage, avec plusieurs points exacts.

Le moteur ne lit pas le ciel lui-même : on lui passe `serie(astre, jours)`
qui rend les longitudes. L'app branche Skyfield (vectorisé, voir
`serie_skyfield`) ; les tests branchent un mouvement fabriqué. 100 %
déterministe : (thème, date) → fenêtres.
"""
import datetime as dt

from moteur import aspects as A
from moteur.jour import ORBES_TRANSIT

ASTRES = ("jupiter", "saturne", "pluton")
POINTS = ("soleil", "lune", "asc", "mc")
# Demi-largeur de la recherche, en jours. Jupiter : un passage avec ses
# trois contacts tient en ~6 mois. Saturne : jusqu'à ~11 mois. Pluton : son
# orbe de 3° peut couvrir 3 ans et plus.
PORTEE = {"jupiter": 300, "saturne": 420, "pluton": 1200}
PAS_JOURS = 1
# Deux morceaux d'un même passage séparés par moins que ça sont fusionnés.
ECART_FUSION = 250
# Un passage qui a commencé depuis moins que ça est « nouveau ».
JOURS_NOUVEAU = 14


def _signe(lon, cible):
    """Écart signé (−180, 180] entre une longitude et une cible."""
    return (lon - cible + 180.0) % 360.0 - 180.0


def _cibles(lon_natal, angle):
    if angle in (0.0, 180.0):
        return [(lon_natal + angle) % 360.0]
    return [(lon_natal + angle) % 360.0, (lon_natal - angle) % 360.0]


def points_natals(theme):
    pts = {}
    for p in ("soleil", "lune"):
        c = theme.get("corps", {}).get(p)
        if c:
            pts[p] = c["lon"]
    angles = theme.get("angles") or {}
    for p in ("asc", "mc"):
        if angles.get(p) and angles[p].get("lon") is not None:
            pts[p] = angles[p]["lon"]
    return pts


def _passages(jours, s, orbe):
    """Les passages dans l'orbe : morceaux contigus [i, j], fusionnés quand
    une boucle de rétrogradation les sépare de moins de `ECART_FUSION`."""
    morceaux, i, n = [], 0, len(s)
    while i < n:
        if abs(s[i]) <= orbe:
            j = i
            while j + 1 < n and abs(s[j + 1]) <= orbe:
                j += 1
            if morceaux and (jours[i] - jours[morceaux[-1][1]]).days <= ECART_FUSION:
                morceaux[-1][1] = j
            else:
                morceaux.append([i, j])
            i = j + 1
        else:
            i += 1
    return morceaux


def _exacts(jours, s, debut, fin):
    """Les jours où l'astre passe sur la cible (changement de signe)."""
    exacts = []
    for k in range(debut, fin):
        a, b = s[k], s[k + 1]
        if a == 0.0 or (a * b < 0 and abs(a - b) < 90):   # pas un saut à ±180
            jour = jours[k] if abs(a) <= abs(b) else jours[k + 1]
            if not exacts or exacts[-1] != jour:
                exacts.append(jour)
    return exacts


def transits_lents(theme, date, serie):
    """Les passages lents actifs à `date`, chacun avec sa fenêtre.

    `serie(astre, jours)` → liste des longitudes écliptiques (degrés) de
    l'astre à ces jours (midi UTC). Un passage reste actif entre ses
    contacts exacts, même quand la rétrogradation l'éloigne un temps de
    l'orbe (`dans_orbe` le dit). Liste triée, du plus serré au plus large.
    """
    pts = points_natals(theme)
    trouves = []
    for astre in ASTRES:
        portee = PORTEE[astre]
        jours = [date + dt.timedelta(days=d) for d in range(-portee, portee + 1, PAS_JOURS)]
        i0 = portee // PAS_JOURS
        assert jours[i0] == date
        lons = serie(astre, jours)
        orbe = ORBES_TRANSIT[astre]
        for point, lon_n in pts.items():
            for a_nom, (angle, _, classe) in A.ASPECTS.items():
                for cible in _cibles(lon_n, angle):
                    sg = [_signe(l, cible) for l in lons]
                    passage = next((m for m in _passages(jours, sg, orbe)
                                    if m[0] <= i0 <= m[1]), None)
                    if passage is None:
                        continue
                    debut, fin = passage
                    exacts = _exacts(jours, sg, debut, fin)
                    ecart = abs(sg[i0])
                    d_ouvert = debut == 0
                    f_ouvert = fin == len(jours) - 1
                    avant = abs(sg[i0 - 1])
                    trouves.append({
                        "cle": f"{astre}_{classe}_{point}",
                        "astre": astre,
                        "aspect": a_nom,
                        "classe": classe,
                        "point": point,
                        "orbe": round(ecart, 3),
                        "dans_orbe": ecart <= orbe,
                        "applicatif": ecart < avant,
                        "debut": jours[debut].isoformat(),
                        "fin": jours[fin].isoformat(),
                        "exacts": [e.isoformat() for e in exacts],
                        "debut_ouvert": d_ouvert,
                        "fin_ouvert": f_ouvert,
                        "nouveau": (not d_ouvert
                                    and (date - jours[debut]).days < JOURS_NOUVEAU),
                    })
                    break
    trouves.sort(key=lambda t: (t["orbe"] / ORBES_TRANSIT[t["astre"]], t["cle"]))
    return trouves


def serie_skyfield(eph):
    """Fabrique `serie` à partir de `moteur.ephemerides.Ephemerides`, en UN
    appel vectorisé par astre (des centaines de dates d'un coup)."""
    from skyfield.framelib import ecliptic_frame
    from moteur.ephemerides import CORPS

    def serie(astre, jours):
        t = eph.ts.utc([j.year for j in jours], [j.month for j in jours],
                       [j.day for j in jours], 12)
        pos = eph.terre.at(t).observe(eph.eph[CORPS[astre]]).apparent()
        _, lon, _ = pos.frame_latlon(ecliptic_frame)
        return [float(x) % 360.0 for x in lon.degrees]
    return serie
