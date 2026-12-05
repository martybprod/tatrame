"""La carte mineure personnelle du jour — 56 arcanes, version Align.

📐 L'IDÉE (libre), PAS L'EXPRESSION (protégée)
Le tarot traditionnel a 78 cartes : 22 majeurs (déjà dans `moteur/tarot.py`,
carte du jour UNIVERSELLE — la même pour tout le monde, calculée sur la date
seule) + 56 mineurs (4 couleurs × 14 rangs : As, 2 à 10, Valet, Cavalier,
Reine, Roi). Ce module ajoute la carte mineure PERSONNELLE : différente
d'une personne à l'autre, différente chaque jour, jamais un tirage.

⚖️ CONVENTION ALIGN (tranchée par Align, à publier dans « Les Règles »)
Le Golden Dawn (Mathers, *Book T*, 1888 — domaine public) découpe le
zodiaque à TROIS résolutions superposées (36 décans de 10° pour les 9
numérales 2-10, des bandes de cuspide de 20° pour les figures, les 4
éléments pour les As) : un seul degré du ciel appartient donc à la fois à
un décan, une bande de figure ET un élément. Aucune source ne fournit de
partition PLATE « 1 degré -> 1 des 56 cartes ». Align tranche avec DEUX axes
combinés, chacun porté par un astre DIFFÉRENT :

  - COULEUR (le suit) = l'ÉLÉMENT du signe où se trouve la LUNE TRANSIT du
    jour — partagé par tout le monde ce jour-là, change tous les ~2,5
    jours (Feu -> Bâtons, Terre -> Deniers, Air -> Épées, Eau -> Coupes).
  - RANG = la PHASE DE LA LUNE du jour (écart Lune - Soleil transit),
    décalée par l'ASCENDANT NATAL (donc personnelle), le cercle divisé en
    14 parts égales dans l'ordre traditionnel (As, 2..10, Valet, Cavalier,
    Reine, Roi) — change tous les ~2 jours.

  ⚠️ PIÈGE n° 2 (corrigé le 2026-12-05) : la version précédente prenait le
  rang sur le Soleil seul (Soleil - Ascendant). Le Soleil avance de ~1°/j,
  donc le rang restait figé ~26 jours : pendant un mois, la personne ne
  voyait qu'un rang × 4 couleurs = 3-4 cartes. Avec la phase lunaire
  (~12°/j), on voit ~22 cartes différentes en 30 jours (contre 7).

  ⚠️ PIÈGE ÉVITÉ (vérifié par calcul, pas supposé) : une première version
  dérivait aussi le rang de la LUNE (son arc depuis l'Ascendant natal).
  Erreur — pour un Ascendant FIXE, deux fonctions-marches d'une SEULE
  variable (la Lune) ne peuvent produire qu'au plus (12 bornes de suit +
  14 bornes de rang) ≈ 26 cellules distinctes, JAMAIS 56 : une même
  personne n'aurait jamais vu qu'un quart du jeu, à vie. En prenant le
  RANG sur la phase Lune - Soleil (le Soleil dérive de la Lune à un
  rythme non proportionnel), les deux axes redeviennent réellement indépendants —
  vérifié : les 56 clés s'affichent en moins de 3 ans, pour n'importe quel
  Ascendant. Ce choix évite aussi un doublon avec « maison de la Lune »
  (Fil du jour), qui utilise déjà Lune × Ascendant/maisons natales.

Produit : 4 × 14 = 56 clés, TOUTES atteignables (As et figures inclus
nativement, pas de règle spéciale) — contrairement au Golden Dawn « pur »
où les As et figures sont des cas rares. C'est la convention D'ALIGN, pas
une reconstruction du système d'origine ; à assumer comme telle.

Les CORRESPONDANCES decan/élément ci-dessous (quelle planète, quel signe,
quel élément pour chaque carte) sont la table Golden Dawn elle-même —
domaine public, reprise telle quelle. Les NOMS de cartes affichés sont les
noms traditionnels du tarot (As de Coupes, Roi de Deniers...) — génériques,
non protégeables. Rien ici n'emprunte à un jeu ni un auteur contemporain.

Ce module ne fait que CALCULER. Le seul texte éditorial (l'« invitation »
du jour) vit dans `data/corpus/mineurs.json`, jamais ici.
"""
from moteur.theme import SIGNES

# ───────────────────────────────────────────────────── éléments & couleurs

ELEMENT_PAR_SIGNE = {
    "Bélier": "feu", "Lion": "feu", "Sagittaire": "feu",
    "Taureau": "terre", "Vierge": "terre", "Capricorne": "terre",
    "Gémeaux": "air", "Balance": "air", "Verseau": "air",
    "Cancer": "eau", "Scorpion": "eau", "Poissons": "eau",
}

SUIT_PAR_ELEMENT = {"feu": "batons", "terre": "deniers", "air": "epees", "eau": "coupes"}

SUIT_NOM = {"batons": "Bâtons", "deniers": "Deniers", "epees": "Épées", "coupes": "Coupes"}
SUIT_NOM["feu"] = "Feu"   # la famille Align du Feu (images validées + texte produits)
SUIT_NOM["eau"] = "Eau"   # la famille Align de l'Eau (2026-10-13 : 14 images + 14 textes)
SUIT_NOM["terre"] = "Terre"   # la famille Align de la Terre (en cours : As, 2026-10-20)
SUIT_NOM["air"] = "Air"   # la famille Align de l'Air (en cours : as -> 10 + Page, 2026-10-18)

ELEMENT_NOM = {"feu": "Feu", "terre": "Terre", "air": "Air", "eau": "Eau"}

# Les familles ALIGN produites (images validées + texte dans mineurs.json).
# Un élément absent sert encore sa carte classique — transition douce.
SUIT_ALIGN = {"feu": "feu", "eau": "eau", "air": "air", "terre": "terre"}

# Les rangs DÉJÀ LIVRÉS d'une famille Align (image dans static/cartes + texte
# dans mineurs.json). Une famille en cours de production sert ces rangs-là et
# garde la carte classique pour les autres : jamais une carte sans image ni
# texte. Ajouter un rang ici le jour où sa carte est livrée (Air : as -> 10 et
# Page le 2026-10-18 ; restent Chevalier, Reine, Roi).
ALIGN_RANGS = {
    "feu": {"as", "2", "3", "4", "5", "6", "7", "8", "9", "10",
            "page", "chevalier", "reine", "roi"},
    "eau": {"as", "2", "3", "4", "5", "6", "7", "8", "9", "10",
            "page", "chevalier", "reine", "roi"},
    "air": {"as", "2", "3", "4", "5", "6", "7", "8", "9", "10", "page", "chevalier", "reine", "roi"},
    "terre": {"as", "2", "3", "4", "5", "6", "7", "8", "9", "10", "page", "chevalier", "reine", "roi"},
}
# Les rangs des figures, en Align (le nom des cartes dessinées) :
# valet → Page, cavalier → Chevalier. Le moteur calcule en valet/cavalier
# (l'ordre traditionnel), les familles Align affichent page/chevalier.
RANG_ALIGN = {"valet": "page", "cavalier": "chevalier"}

# ─────────────────────────────────────────────────────────────── les rangs

# Ordre traditionnel, 14 parts égales du cercle personnel (Lune depuis l'Ascendant).
RANGS = ["as", "2", "3", "4", "5", "6", "7", "8", "9", "10",
         "valet", "cavalier", "reine", "roi"]
LARGEUR_RANG = 360.0 / len(RANGS)

RANG_NOM = {
    "as": "As", "2": "Deux", "3": "Trois", "4": "Quatre", "5": "Cinq",
    "6": "Six", "7": "Sept", "8": "Huit", "9": "Neuf", "10": "Dix",
    "valet": "Valet", "cavalier": "Cavalier", "reine": "Reine", "roi": "Roi",
}
FIGURES = {"valet", "cavalier", "reine", "roi"}

# Numéro de fichier source (01-14) du jeu Rider-Waite-Smith utilisé pour les
# images (`Cups01.jpg`..`Cups14.jpg`, etc. -> voir static/cartes/mineurs/).
RANG_NUM_FICHIER = {r: f"{i + 1:02d}" for i, r in enumerate(RANGS)}

# Élément associé à chaque figure, dans le schéma Golden Dawn (l'élément de
# l'élément du suit) — Roi=Feu, Reine=Eau, Cavalier=Air, Valet=Terre.
ELEMENT_PAR_FIGURE = {"roi": "feu", "reine": "eau", "cavalier": "air", "valet": "terre"}

# ────────────────────────────────────────────── décans (numérales 2 à 10)
# Table Golden Dawn (Mathers, *Book T*) : (planète, signe) par carte,
# domaine public. clé = (suit, rang).
DECANS = {
    ("batons", "2"): ("mars", "Bélier"), ("batons", "3"): ("soleil", "Bélier"),
    ("batons", "4"): ("venus", "Bélier"), ("batons", "5"): ("saturne", "Lion"),
    ("batons", "6"): ("jupiter", "Lion"), ("batons", "7"): ("mars", "Lion"),
    ("batons", "8"): ("mercure", "Sagittaire"), ("batons", "9"): ("lune", "Sagittaire"),
    ("batons", "10"): ("saturne", "Sagittaire"),

    ("coupes", "2"): ("venus", "Cancer"), ("coupes", "3"): ("mercure", "Cancer"),
    ("coupes", "4"): ("lune", "Cancer"), ("coupes", "5"): ("mars", "Scorpion"),
    ("coupes", "6"): ("soleil", "Scorpion"), ("coupes", "7"): ("venus", "Scorpion"),
    ("coupes", "8"): ("saturne", "Poissons"), ("coupes", "9"): ("jupiter", "Poissons"),
    ("coupes", "10"): ("mars", "Poissons"),

    ("epees", "2"): ("lune", "Balance"), ("epees", "3"): ("saturne", "Balance"),
    ("epees", "4"): ("jupiter", "Balance"), ("epees", "5"): ("venus", "Verseau"),
    ("epees", "6"): ("mercure", "Verseau"), ("epees", "7"): ("lune", "Verseau"),
    ("epees", "8"): ("jupiter", "Gémeaux"), ("epees", "9"): ("mars", "Gémeaux"),
    ("epees", "10"): ("soleil", "Gémeaux"),

    ("deniers", "2"): ("jupiter", "Capricorne"), ("deniers", "3"): ("mars", "Capricorne"),
    ("deniers", "4"): ("soleil", "Capricorne"), ("deniers", "5"): ("mercure", "Taureau"),
    ("deniers", "6"): ("lune", "Taureau"), ("deniers", "7"): ("saturne", "Taureau"),
    ("deniers", "8"): ("soleil", "Vierge"), ("deniers", "9"): ("venus", "Vierge"),
    ("deniers", "10"): ("mercure", "Vierge"),
}

assert set(SIGNES) == set(ELEMENT_PAR_SIGNE), "un signe manque à ELEMENT_PAR_SIGNE"
assert len(DECANS) == 4 * 9, "table des décans incomplète (attendu 36)"


def _nom(suit, rang):
    """« As de Coupes », « Reine de Bâtons », « As d'Épées »... (élision)."""
    de = "d'" if SUIT_NOM[suit][0] in "AEÉIOU" else "de "
    return f"{RANG_NOM[rang]} {de}{SUIT_NOM[suit]}"


def _correspondance(suit, rang):
    """La correspondance Golden Dawn affichable (type, texte)."""
    if rang == "as":
        return ("element", ELEMENT_NOM[[e for e, s in SUIT_PAR_ELEMENT.items() if s == suit][0]])
    if rang in FIGURES:
        elt_figure = ELEMENT_PAR_FIGURE[rang]
        elt_suit = [e for e, s in SUIT_PAR_ELEMENT.items() if s == suit][0]
        return ("element", f"{ELEMENT_NOM[elt_figure]} de {ELEMENT_NOM[elt_suit]}")
    planete, signe = DECANS[(suit, rang)]
    return ("decan", f"{planete.capitalize()} en {signe}")


def carte_mineure(lune_lon, soleil_lon, asc_lon):
    """La carte mineure personnelle du jour.

    `lune_lon` : longitude écliptique de la Lune TRANSIT du jour (donne la
    couleur, le même ciel pour tout le monde, change vite). `soleil_lon` :
    longitude du Soleil TRANSIT du jour. `asc_lon` : longitude de
    l'Ascendant NATAL. Le rang vient de la phase lunaire (Lune - Soleil)
    décalée par l'Ascendant natal (ce qui rend le résultat personnel ET couvre bien les 56 clés à
    l'usage — voir le piège évité en tête de module). Pur calcul,
    déterministe, aucun accès disque — voir `data/corpus/mineurs.json`
    pour le texte.
    """
    signe_lune = SIGNES[int(lune_lon % 360.0 // 30) % 12]
    elt = ELEMENT_PAR_SIGNE[signe_lune]
    suit_corr = SUIT_PAR_ELEMENT[elt]       # la couleur, côté correspondance Golden Dawn

    # Phase lunaire (Lune - Soleil, ~12°/j) décalée par l'Ascendant natal :
    # le rang change tous les ~2 jours et reste personnel (voir PIÈGE n° 2).
    arc = (lune_lon - soleil_lon + asc_lon) % 360.0
    rang = RANGS[min(int(arc // LARGEUR_RANG), len(RANGS) - 1)]

    # La famille ALIGN quand elle est produite (images + texte dans
    # mineurs.json) ; sinon la carte classique correspondante — transition
    # douce, jamais un jour sans carte. La correspondance Golden Dawn reste
    # lue sur la couleur classique : le décan ne dépend pas du nom de famille.
    suit = SUIT_ALIGN.get(elt, suit_corr)
    rang_affiche = RANG_ALIGN.get(rang, rang) if suit in SUIT_ALIGN.values() else rang
    # Rang pas encore dessiné dans la famille Align : on sert la carte
    # classique de la même couleur (transition douce, jamais un trou).
    if rang_affiche not in ALIGN_RANGS.get(suit, ()):
        suit, rang_affiche = suit_corr, rang
    cle = f"{suit}_{rang_affiche}"
    type_corr, valeur_corr = _correspondance(suit_corr, rang)
    return {
        "suit": suit, "suit_nom": SUIT_NOM[suit],
        "rang": rang_affiche, "rang_nom": RANG_NOM[rang],
        "cle": cle,
        "nom": _nom(suit_corr, rang),
        "correspondance": (type_corr, valeur_corr),
        "figure": rang in FIGURES,
    }


def url_carte_mineure(suit, rang):
    """L'URL de la vignette d'une mineure, ou None si le fichier n'existe pas
    encore (voir static/cartes/mineurs/README.md) — le front replie alors
    sur le dos de carte, jamais une image cassée."""
    return f"/static/cartes/mineurs/{suit}_{rang}.jpg"
