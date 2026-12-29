"""Les inspirations de la semaine, du mois et de l'année : quelles questions poser, et pourquoi.

Une fois par semaine, par mois et par année, l'app invite la personne à écrire son propre objectif.
Elle l'aide avec deux ou trois questions du corpus (data/corpus/objectifs.json).
Rien n'est tiré au hasard et rien ne défile dans l'ordre (Martin, 2026-12-28) :

  1. LA NUMÉROLOGIE donne le nombre du mois et celui de l'année.
  2. LE CIEL donne la facette. Chaque nombre a huit facettes, chacune reliée à
     une planète. La planète la plus active cette semaine, comparée à son
     habitude de l'année CHEZ CETTE PERSONNE, désigne la facette. Sans cette
     comparaison, les planètes lentes gagneraient des mois de suite.
  3. LA LUNE donne sa question : la maison où tombe la phase de la semaine, et
     la phase elle-même. Chaque case a deux questions, servies en alternance.
     Sans thème complet, pas de maison, donc pas de Lune.
  4. UNE MÉMOIRE évite les redites. Elle ne lit aucun historique enregistré :
     on rejoue l'année depuis sa première semaine. Même profil, même semaine,
     mêmes questions, sur tous les appareils.

⚖️ CONVENTIONS ALIGN
  - La semaine va du lundi au dimanche. Son jeudi décide du mois et de l'année
    auxquels elle appartient (la règle ISO) : c'est là que tombe la majorité
    de ses jours.
  - La mémoire des nombres repart à neuf avec l'année.
  - La même phase peut tomber dans la même maison deux ou trois mois de suite :
    la question change à chaque passage. Elle change aussi d'une année à l'autre.
  - Le mois suit les mêmes règles à son échelle : chaque facette a sa question du
    mois, l'activité d'une planète est la moyenne des semaines du mois, et la
    Lune du mois est la pleine Lune.
  - L'année a trois questions : son nombre, sa carte, et le domaine où passe
    Jupiter. Le nombre a ses huit facettes : la planète la plus active, comparée
    à son habitude des cinq années voisines, désigne la facette. Aucune mémoire : un nombre et une carte ne reviennent qu'après
    neuf ans, Jupiter après douze.

Ce module CALCULE et assemble. Les textes viennent tous du corpus.
"""
import datetime as dt
from functools import lru_cache

from moteur import aspects as A
from moteur import jour as J
from moteur.numerologie import annee_personnelle, mois_personnel
from moteur.tarot import carte_de_l_annee

PLANETES = ("soleil", "lune", "mercure", "venus", "mars", "jupiter",
            "saturne", "uranus", "neptune", "pluton")

#: Une facette attend que cinq autres du même nombre soient passées. Il en
#: reste toujours au moins deux de libres sur huit, donc le ciel garde le choix.
MEMOIRE = 5

#: Les quatre phases principales, par écart Lune − Soleil. Deux d'entre elles
#: tombent parfois dans la même semaine : la nouvelle et la pleine passent devant.
PHASES = ((0.0, "nouvelle"), (180.0, "pleine"),
          (90.0, "premier_quartier"), (270.0, "dernier_quartier"))

NOMS_PHASES = {"nouvelle": "La nouvelle Lune", "premier_quartier": "La Lune en premier quartier",
               "pleine": "La pleine Lune", "dernier_quartier": "La Lune en dernier quartier"}
NOMS_PLANETES = {"soleil": "le Soleil", "lune": "la Lune", "mercure": "Mercure",
                 "venus": "Vénus", "mars": "Mars", "jupiter": "Jupiter",
                 "saturne": "Saturne", "uranus": "Uranus", "neptune": "Neptune",
                 "pluton": "Pluton"}
MOIS = ("janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août",
        "septembre", "octobre", "novembre", "décembre")
JOURS = ("lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche")


# ---------------------------------------------------------------- la semaine

def lundi_de(date):
    return date - dt.timedelta(days=date.weekday())


def semaines_de(annee):
    """Les lundis de toutes les semaines rattachées à une année (52 ou 53)."""
    lundi = lundi_de(dt.date(annee, 1, 4))      # le 4 janvier est toujours en semaine 1
    lundis = []
    while (lundi + dt.timedelta(days=3)).year == annee:
        lundis.append(lundi)
        lundi += dt.timedelta(days=7)
    return lundis


def premier_du_mois(date):
    return date.replace(day=1)


def mois_suivant(date):
    return premier_du_mois(premier_du_mois(date) + dt.timedelta(days=31))


def premier_de_l_annee(date):
    return date.replace(month=1, day=1)


# ------------------------------------------------------------------- le ciel

@lru_cache(maxsize=12)
def _ciel_annee(eph, annee):
    """Positions et vitesses à midi UTC, chaque jour des semaines de l'année.

    Un seul appel vectorisé par astre : le ciel est le même pour tout le monde,
    on ne le paie qu'une fois par année.
    """
    from skyfield.framelib import ecliptic_frame
    from moteur.ephemerides import CORPS, PAS_VITESSE

    jours = [l + dt.timedelta(days=i) for l in semaines_de(annee) for i in range(7)]
    midi = eph.ts.utc([j.year for j in jours], [j.month for j in jours],
                      [j.day for j in jours], 12)

    def longitudes(corps, t):
        pos = eph.terre.at(t).observe(eph.eph[CORPS[corps]]).apparent()
        return pos.frame_latlon(ecliptic_frame)[1].degrees

    ciel = [({}, {}) for _ in jours]
    for corps in PLANETES:
        lon = longitudes(corps, midi)
        avant = longitudes(corps, eph.ts.tt_jd(midi.tt - PAS_VITESSE))
        apres = longitudes(corps, eph.ts.tt_jd(midi.tt + PAS_VITESSE))
        for i, (positions, vitesses) in enumerate(ciel):
            positions[corps] = float(lon[i]) % 360.0
            vitesses[corps] = float((apres[i] - avant[i] + 180.0) % 360.0 - 180.0) / (2 * PAS_VITESSE)
    return ciel


def _contacts(theme, positions, vitesses):
    """Les (planètes concernées, force) d'un jour.

    Avec un thème : les transits, comptés pour la planète qui passe ET pour
    celle qu'elle touche. Sans thème : les aspects des planètes entre elles,
    les mêmes pour tout le monde.
    """
    if theme is not None:
        return [({t["transit"], t["natal"]}, t["force"])
                for t in J.transits(theme, positions, vitesses)]
    return [(set(a["corps"]), a["exactitude"]) for a in A.aspects_entre(positions)]


def activites(eph, theme, annee):
    """Pour chaque semaine : l'activité de chaque planète, 1 = son habitude."""
    ciel = _ciel_annee(eph, annee)
    semaines = []
    for debut in range(0, len(ciel), 7):
        total = dict.fromkeys(PLANETES, 0.0)
        for positions, vitesses in ciel[debut:debut + 7]:
            for corps, force in _contacts(theme, positions, vitesses):
                for c in corps & total.keys():
                    total[c] += force
        semaines.append(total)
    habitude = {p: sum(s[p] for s in semaines) / len(semaines) for p in PLANETES}
    return [{p: (s[p] / habitude[p] if habitude[p] else 0.0) for p in PLANETES}
            for s in semaines]


# --------------------------------------------------------------- les facettes

def facettes_de_l_annee(eph, corpus, theme, jour, mois, annee):
    """{lundi: {"mois": (nombre, planète), "annee": (nombre, planète)}}.

    On rejoue l'année entière, dans l'ordre : c'est ce qui rend la mémoire
    reproductible sans rien enregistrer.
    """
    return _rejouer(corpus, jour, mois, annee, (
        (lundi, (lundi + dt.timedelta(days=3)).month, activite)
        for lundi, activite in zip(semaines_de(annee), activites(eph, theme, annee))))


def facettes_des_mois(eph, corpus, theme, jour, mois, annee):
    """La même chose pour les douze mois : {1er du mois: {"mois": …, "annee": …}}.

    L'activité d'un mois est la moyenne de ses semaines.
    """
    par_mois = {}
    for lundi, activite in zip(semaines_de(annee), activites(eph, theme, annee)):
        par_mois.setdefault((lundi + dt.timedelta(days=3)).month, []).append(activite)
    return _rejouer(corpus, jour, mois, annee, (
        (dt.date(annee, m, 1), m, {p: sum(s[p] for s in semaines) / len(semaines)
                                   for p in PLANETES})
        for m, semaines in sorted(par_mois.items())))


def _rejouer(corpus, jour, mois, annee, periodes):
    """Une facette pour le mois et une pour l'année, période après période.

    `periodes` : des (premier jour, mois du calendrier, activité), dans l'ordre.
    """
    vues, resultat = {}, {}
    n_annee = annee_personnelle(jour, mois, annee)
    for debut, mois_calendrier, activite in periodes:
        n_mois = mois_personnel(jour, mois, annee, mois_calendrier)
        prises, choix = set(), {}
        for quoi, nombre in (("mois", n_mois), ("annee", n_annee)):
            facettes = corpus.lire("objectifs", "nombres", nombre, defaut={})
            historique = vues.setdefault(nombre, [])
            # L'ordre de PLANETES départage deux activités égales : jamais de hasard.
            libres = [p for p in PLANETES if p in facettes
                      and p not in historique[-MEMOIRE:] and p not in prises]
            if not libres:
                continue                        # trou de corpus : on se tait
            planete = max(libres, key=lambda p: activite[p])
            historique.append(planete)
            prises.add(planete)
            choix[quoi] = (nombre, planete)
        resultat[debut] = choix
    return resultat


# -------------------------------------------------------------------- la Lune

@lru_cache(maxsize=512)
def phase_de_la_semaine(eph, lundi, fuseau):
    """La phase principale de la semaine et son instant, ou None.

    `fuseau` : le fuseau de la personne (tzinfo). Une pleine Lune à 23 h un
    dimanche à Montréal tombe déjà le lundi à Paris.
    """
    debut = dt.datetime.combine(lundi, dt.time(), tzinfo=fuseau)
    fin = dt.datetime.combine(lundi + dt.timedelta(days=7), dt.time(), tzinfo=fuseau)
    a, b = (eph.ts.from_datetime(x).tt for x in (debut, fin))

    def ecart(tt):
        t = eph.ts.tt_jd(tt)
        return (eph.longitude("lune", t)[0] - eph.longitude("soleil", t)[0]) % 360.0

    depart = ecart(a)
    parcouru = (ecart(b) - depart) % 360.0      # environ 85° en sept jours
    for angle, nom in PHASES:
        cible = (angle - depart) % 360.0
        if cible >= parcouru:
            continue
        bas, haut = a, b
        while haut - bas > 1e-5:                # moins d'une seconde
            milieu = (bas + haut) / 2
            if (ecart(milieu) - depart) % 360.0 < cible:
                bas = milieu
            else:
                haut = milieu
        t = eph.ts.tt_jd(haut)
        return {"phase": nom, "quand": t.astimezone(fuseau),
                "lon_lune": eph.longitude("lune", t)[0]}
    return None


def passage_de_la_lune(eph, theme, lundi, fuseau):
    """La phase de la semaine, sa maison, et laquelle des deux questions servir.

    Une phase revient après 29,5 jours, donc quatre ou cinq semaines plus tard.
    On remonte les passages de proche en proche tant que la maison est la même :
    aucun historique à garder, et le Nouvel An ne coupe pas la suite.
    """
    def case(l):
        p = phase_de_la_semaine(eph, l, fuseau)
        return p and (p["phase"], J.lune_du_jour(theme, p["lon_lune"])["maison"])

    ici = case(lundi)
    if ici is None:
        return None
    rang, debut = 0, lundi
    while True:
        avant = next((debut - dt.timedelta(weeks=n) for n in (4, 5)
                      if case(debut - dt.timedelta(weeks=n)) == ici), None)
        if avant is None:
            break
        rang, debut = rang + 1, avant
    annee = (debut + dt.timedelta(days=3)).year
    phase = phase_de_la_semaine(eph, lundi, fuseau)
    return {"phase": ici[0], "maison": ici[1], "quand": phase["quand"],
            "serie": (annee + rang + 1) % 2}


# --------------------------------------------------------------- l'assemblage

def inspirations(eph, corpus, date, jour, mois, fuseau, theme=None):
    """Les inspirations de la semaine qui contient `date`.

    `jour`, `mois` : la naissance. `theme` : le thème natal, ou None quand
    l'heure ou le lieu de naissance manque.
    """
    lundi = lundi_de(date)
    annee = (lundi + dt.timedelta(days=3)).year
    choix = facettes_de_l_annee(eph, corpus, theme, jour, mois, annee)[lundi]
    ciel = "ton ciel" if theme is not None else "le ciel"

    sortie = []
    for quoi, sujet in (("mois", "Ton mois"), ("annee", "Ton année")):
        if quoi not in choix:
            continue
        nombre, planete = choix[quoi]
        f = corpus.lire("objectifs", "nombres", nombre, planete)
        sortie.append({
            "source": quoi, "nombre": nombre, "planete": planete,
            "contexte": f"{sujet} est un temps {f['temps']}.",
            "question": f["question"],
            "pourquoi": f"Cette semaine, {NOMS_PLANETES[planete]} est "
                        f"{'active' if planete in ('lune', 'venus') else 'actif'} dans {ciel}.",
        })

    phase = passage_de_la_lune(eph, theme, lundi, fuseau) if theme is not None else None
    if phase:
        maison = phase["maison"]
        lieu = corpus.lire("objectifs", "maisons", maison, "lieu")
        questions = corpus.lire("objectifs", "maisons", maison, phase["phase"], defaut=[])
        if lieu and questions:
            sortie.append({
                "source": "lune", "maison": maison, "phase": phase["phase"],
                "date": phase["quand"].date().isoformat(),
                "contexte": f"{NOMS_PHASES[phase['phase']]} passe "
                            f"{JOURS[phase['quand'].weekday()]} dans {lieu}.",
                "question": questions[phase["serie"] % len(questions)]["question"],
            })
    return {"du": lundi.isoformat(), "au": (lundi + dt.timedelta(days=6)).isoformat(),
            "inspirations": sortie}


def pleine_lune_du_mois(eph, theme, premier, fuseau):
    """Le passage de la pleine Lune du mois, ou None (certains mois de février).

    Deux pleines Lunes dans le même mois : la première, celle qui l'ouvre.
    """
    lundi = lundi_de(premier)
    while lundi < mois_suivant(premier):
        phase = phase_de_la_semaine(eph, lundi, fuseau)
        if phase and phase["phase"] == "pleine" and phase["quand"].date().replace(day=1) == premier:
            return passage_de_la_lune(eph, theme, lundi, fuseau)
        lundi += dt.timedelta(days=7)
    return None


def inspirations_du_mois(eph, corpus, premier, aujourdhui, jour, mois, fuseau, theme=None):
    """Les inspirations du mois qui commence le `premier`.

    `aujourdhui` ne change que le temps du verbe : la pleine Lune « passe » ou
    « est passée ». Les questions restent les mêmes tout le mois.
    """
    choix = facettes_des_mois(eph, corpus, theme, jour, mois, premier.year)[premier]
    ciel = "ton ciel" if theme is not None else "le ciel"
    nom = MOIS[premier.month - 1]

    sortie = []
    for quoi, sujet in (("mois", f"{nom.capitalize()} est pour toi"), ("annee", "Ton année est")):
        if quoi not in choix:
            continue
        nombre, planete = choix[quoi]
        f = corpus.lire("objectifs", "nombres", nombre, planete)
        sortie.append({
            "source": quoi, "nombre": nombre, "planete": planete,
            "contexte": f"{sujet} un temps {f['temps']}.",
            "question": f["mois"]["question"],
            "pourquoi": f"Ce mois-ci, {NOMS_PLANETES[planete]} est "
                        f"{'active' if planete in ('lune', 'venus') else 'actif'} dans {ciel}.",
        })

    lune = pleine_lune_du_mois(eph, theme, premier, fuseau) if theme is not None else None
    if lune:
        lieu = corpus.lire("objectifs", "maisons", lune["maison"], "lieu")
        questions = corpus.lire("objectifs", "maisons", lune["maison"], "mois", defaut=[])
        if lieu and questions:
            quand = lune["quand"].date()
            sortie.append({
                "source": "lune", "maison": lune["maison"], "phase": "pleine",
                "date": quand.isoformat(),
                "contexte": f"La pleine Lune du {'1er' if quand.day == 1 else quand.day} "
                            f"{'est passée' if quand < aujourdhui else 'passe'} dans {lieu}.",
                "question": questions[lune["serie"] % len(questions)]["question"],
            })
    return {"du": premier.isoformat(),
            "au": (mois_suivant(premier) - dt.timedelta(days=1)).isoformat(),
            "inspirations": sortie}


# --------------------------------------------------------------------- l'année

#: Deux ans avant, deux ans après : assez pour savoir ce qui est habituel chez
#: quelqu'un, et le même calcul quel que soit le jour où l'on ouvre la page.
VOISINES = 2


def planete_de_l_annee(eph, corpus, theme, nombre, annee):
    """La facette du nombre de l'année, désignée par le ciel de l'année.

    Un jour par semaine suffit : l'année se joue sur les passages qui durent.
    """
    totaux = {}
    for a in range(annee - VOISINES, annee + VOISINES + 1):
        total = totaux[a] = dict.fromkeys(PLANETES, 0.0)
        jours = _ciel_annee(eph, a)[3::7]
        for positions, vitesses in jours:
            for corps, force in _contacts(theme, positions, vitesses):
                for c in corps & total.keys():
                    total[c] += force / len(jours)
    facettes = corpus.lire("objectifs", "nombres", nombre, defaut={})
    habitude = {p: sum(t[p] for t in totaux.values()) for p in PLANETES}
    return max((p for p in PLANETES if p in facettes), default=None,
               key=lambda p: totaux[annee][p] / habitude[p] if habitude[p] else 0.0)


@lru_cache(maxsize=8)
def _jupiter(eph, annee):
    """La longitude de Jupiter à midi UTC, chaque jour de l'année."""
    from skyfield.framelib import ecliptic_frame
    from moteur.ephemerides import CORPS
    jours = (dt.date(annee + 1, 1, 1) - dt.date(annee, 1, 1)).days
    midi = eph.ts.utc(annee, 1, range(1, jours + 1), 12)
    pos = eph.terre.at(midi).observe(eph.eph[CORPS["jupiter"]]).apparent()
    return [float(l) % 360.0 for l in pos.frame_latlon(ecliptic_frame)[1].degrees]


def _moment_du_mois(date):
    """« mi-mars », « fin de juillet » : Jupiter avance lentement, le jour exact n'apporte rien."""
    nom = MOIS[date.month - 1]
    de = "d'" if nom[0] in "ao" else "de "
    return (f"début {de}{nom}" if date.day <= 10 else f"mi-{nom}" if date.day <= 20
            else f"fin {de}{nom}")


def jupiter_dans_l_annee(eph, theme, depuis):
    """La maison où Jupiter passe le plus de temps, de `depuis` au 31 décembre.

    Rend {"maison", "quand"} : `quand` ouvre la phrase de l'app.
    """
    premier = premier_de_l_annee(depuis)
    jours = [(premier + dt.timedelta(days=i), J.lune_du_jour(theme, lon)["maison"])
             for i, lon in enumerate(_jupiter(eph, depuis.year))]
    reste = [(j, m) for j, m in jours if j >= depuis]
    durees = {}
    for _, m in reste:                              # à égalité, la première visitée
        durees[m] = durees.get(m, 0) + 1
    maison = max(durees, key=durees.get)
    dedans = [j for j, m in reste if m == maison]
    debut, fin = dedans[0], dedans[-1]
    d_un_trait = (fin - debut).days + 1 == len(dedans)
    depuis_le_debut, jusqu_a_la_fin = debut == depuis, fin == reste[-1][0]
    if len(durees) == 1:
        quand = f"En {depuis.year}, " if depuis == premier else "D'ici la fin de l'année, "
    elif d_un_trait and depuis_le_debut:
        moment = _moment_du_mois(fin)
        quand = f"Jusqu'{'au' if moment.startswith('début') else 'à la'} {moment}, "
    elif d_un_trait and jusqu_a_la_fin:
        moment = _moment_du_mois(debut)
        quand = f"À partir {'du' if moment.startswith('début') else 'de la'} {moment}, "
    else:
        quand = None                                # il y revient : « passe surtout »
    return {"maison": maison, "quand": quand}


def inspirations_de_l_annee(eph, corpus, premier, aujourdhui, jour, mois, theme=None):
    """Les inspirations de l'année qui commence le `premier`.

    Le nombre et la carte valent toute l'année. Pour Jupiter, une personne qui
    arrive en cours de route reçoit le domaine du temps qui reste.
    """
    annee, sortie = premier.year, []
    nombre = annee_personnelle(jour, mois, annee)
    planete = planete_de_l_annee(eph, corpus, theme, nombre, annee)
    if planete:
        f = corpus.lire("objectifs", "nombres", nombre, planete)
        sortie.append({
            "source": "nombre", "nombre": nombre, "planete": planete,
            "contexte": f"{annee} est pour toi un temps {f['temps']}.",
            "question": f["annee"]["question"],
            "pourquoi": f"En {annee}, {NOMS_PLANETES[planete]} est plus "
                        f"{'active' if planete in ('lune', 'venus') else 'actif'} que d'habitude dans "
                        f"{'ton ciel' if theme is not None else 'le ciel'}.",
        })
    carte = carte_de_l_annee(jour, mois, annee)
    c = corpus.lire("objectifs", "annee", "cartes", carte["numero"])
    if c:
        sortie.append({"source": "carte", "carte": carte["numero"],
                       "contexte": f"Ta carte de l'année est {carte['nom']}, celle {c['celle']}.",
                       "question": c["question"]})
    if theme is not None:
        jup = jupiter_dans_l_annee(eph, theme, max(premier, aujourdhui))
        lieu = corpus.lire("objectifs", "maisons", jup["maison"], "lieu")
        q = corpus.lire("objectifs", "annee", "jupiter", jup["maison"])
        if lieu and q:
            sortie.append({"source": "jupiter", "maison": jup["maison"],
                           "contexte": f"{jup['quand']}Jupiter passe dans {lieu}." if jup["quand"]
                                       else f"En {annee}, Jupiter passe surtout dans {lieu}.",
                           "question": q["question"]})
    return {"du": premier.isoformat(), "au": f"{annee}-12-31",
            "carte": {"numero": carte["numero"], "nom": carte["nom"]}, "inspirations": sortie}


# Une fois l'objectif écrit, une seule question aide à lui trouver sa taille.
# La planète du mois la choisit : les liens (Lune, Vénus, Neptune) demandent un
# appui, le temps et l'organisation (Mercure, Saturne) un moment, l'élan des
# autres une version plus petite.
_TAILLES = {"lune": "appui", "venus": "appui", "neptune": "appui",
            "mercure": "moment", "saturne": "moment"}


def question_de_taille(corpus, semaine):
    """La question facultative qui suit l'objectif, pour la semaine donnée."""
    mois = next((i for i in semaine["inspirations"] if i["source"] == "mois"), {})
    cle = _TAILLES.get(mois.get("planete"), "plus_petit")
    return corpus.lire("objectifs", "taille", cle, "question")


def pages_du_carnet(date, objectifs):
    """La semaine ouverte à l'écriture et l'objectif à relire, ce jour-là.

    `objectifs` : les objectifs de la semaine, par lundi. Le dimanche, on relit
    la semaine qui finit et on ouvre la suivante. Le lundi, on peut encore
    relire celle d'avant. Rend (lundi ouvert, objectif à relire ou None).
    """
    lundi, semaine = lundi_de(date), dt.timedelta(days=7)
    if date.weekday() == 6:
        return lundi + semaine, objectifs.get(lundi.isoformat())
    if date.weekday() == 0:
        return lundi, objectifs.get((lundi - semaine).isoformat())
    return lundi, None


#: Jusqu'au 3, on peut encore relire le mois d'avant : tout le monde n'ouvre
#: pas l'app le dernier jour du mois.
RELIRE_LE_MOIS = 3


def pages_du_mois(date, objectifs):
    """Comme pages_du_carnet, pour le mois. `objectifs` : par premier du mois.

    Le dernier jour, on relit le mois qui finit et on ouvre le suivant.
    """
    premier, suivant = premier_du_mois(date), mois_suivant(date)
    if date + dt.timedelta(days=1) == suivant:
        return suivant, objectifs.get(premier.isoformat())
    if date.day <= RELIRE_LE_MOIS:
        avant = premier_du_mois(premier - dt.timedelta(days=1))
        return premier, objectifs.get(avant.isoformat())
    return premier, None


#: Entre Noël et le jour de l'An, on a le temps de relire son année et d'ouvrir
#: la suivante ; jusqu'à la mi-janvier, on peut encore relire celle d'avant.
OUVRIR_L_ANNEE = 26
RELIRE_L_ANNEE = 15


def pages_de_l_annee(date, objectifs):
    """Comme pages_du_mois, pour l'année. `objectifs` : par premier janvier."""
    premier = premier_de_l_annee(date)
    if date.month == 12 and date.day >= OUVRIR_L_ANNEE:
        return dt.date(date.year + 1, 1, 1), objectifs.get(premier.isoformat())
    if date.month == 1 and date.day <= RELIRE_L_ANNEE:
        return premier, objectifs.get(dt.date(date.year - 1, 1, 1).isoformat())
    return premier, None
