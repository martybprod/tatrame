"""Les inspirations de la semaine (moteur/objectifs.py).

Deux promesses : le ciel et les nombres choisissent, jamais le hasard ; et la
même question ne revient pas trop vite. Le profil est fictif.
"""
import datetime as dt
import json
import re
from collections import Counter, defaultdict

import pytest
from skyfield import almanac

import app as application
from moteur import objectifs as O
from moteur import temps as T

EPH = application.moteur.eph
CORPUS = application.corpus
TABLE = CORPUS.tables["objectifs"]
MONTREAL = T.fuseau("America/Toronto")
JOUR, MOIS = 3, 7                        # né un 3 juillet : année 3 en 2027
QUESTIONS = [f for n in TABLE["nombres"].values() for f in n.values()] + [
    q for m in TABLE["maisons"].values() for p in O.NOMS_PHASES for q in m[p]]
DU_MOIS = [f["mois"] for n in TABLE["nombres"].values() for f in n.values()] + [
    q for m in TABLE["maisons"].values() for q in m["mois"]]


@pytest.fixture(scope="module")
def theme():
    return application.moteur.theme_natal(1975, MOIS, JOUR, 23, 0, 48.12, -69.17,
                                          "America/Toronto")


def _semaine(date, theme=None, **k):
    return O.inspirations(EPH, CORPUS, date, k.get("jour", JOUR), k.get("mois", MOIS),
                          MONTREAL, theme)


# ------------------------------------------------------------------ le corpus

def test_le_corpus_est_complet():
    assert set(TABLE["nombres"]) == set("123456789")
    for nombre, facettes in TABLE["nombres"].items():
        assert len(facettes) == 8 and set(facettes) <= set(O.PLANETES), nombre
    assert set(TABLE["maisons"]) == {str(m) for m in range(1, 13)}
    for m in TABLE["maisons"].values():
        assert m["lieu"] and set(m) == {"lieu", "mois", *O.NOMS_PHASES}
        assert all(len(m[p]) == 2 for p in O.NOMS_PHASES)
    assert len(QUESTIONS) == 168
    assert len(DU_MOIS) == 96 and all(len(m["mois"]) == 2 for m in TABLE["maisons"].values())


def test_chaque_question_est_unique_courte_et_ouverte():
    textes = [q["question"] for q in QUESTIONS + DU_MOIS]
    assert len(set(textes)) == 168 + 96
    for t in textes:
        assert t.endswith(" ?") and len(t.split()) <= 20, t


def test_chaque_question_vient_du_corpus_de_croissance():
    """Une idée par question, et aucun auteur au-dessus de 15 %."""
    idees = [q["source_idee"] for q in QUESTIONS]
    assert all(re.fullmatch(r"§\d+\.\d+", i) for i in idees)
    assert len(set(idees)) == 168
    assert max(Counter(q["source_livre"] for q in QUESTIONS).values()) <= 25


# ------------------------------------------------------------------ la semaine

def test_la_semaine_de_la_maquette(theme):
    """Semaine du 4 janvier 2027 : mois 4, année 3, nouvelle Lune dans les amitiés."""
    s = _semaine(dt.date(2027, 1, 6), theme)
    assert (s["du"], s["au"]) == ("2027-01-04", "2027-01-10")
    mois, annee, lune = s["inspirations"]
    assert (mois["nombre"], annee["nombre"]) == (4, 3)
    assert mois["contexte"].startswith("Ton mois est un temps ")
    assert annee["contexte"].startswith("Ton année est un temps ")
    assert (lune["maison"], lune["phase"], lune["date"]) == (11, "nouvelle", "2027-01-07")
    assert lune["contexte"] == "La nouvelle Lune passe jeudi dans tes amitiés et tes projets."
    assert lune["question"] == "Y a-t-il quelqu'un dont tu aimerais te rapprocher ?"


def test_toute_la_semaine_donne_les_memes_questions(theme):
    lundi = dt.date(2027, 5, 10)
    vues = {json.dumps(_semaine(lundi + dt.timedelta(days=i), theme), sort_keys=True)
            for i in range(7)}
    assert len(vues) == 1


def test_le_jeudi_decide_du_mois_et_de_l_annee():
    # Du lundi 31 août au dimanche 6 septembre 2026 : une semaine de septembre.
    assert _semaine(dt.date(2026, 8, 31))["inspirations"][0]["nombre"] == \
        application.mois_personnel(JOUR, MOIS, 2026, 9)
    # Du lundi 28 décembre 2026 au dimanche 3 janvier 2027 : jeudi est en 2026.
    assert _semaine(dt.date(2027, 1, 2))["inspirations"][1]["nombre"] == \
        application.annee_personnelle(JOUR, MOIS, 2026)


@pytest.mark.parametrize("annee", [2026, 2027, 2028])
def test_les_semaines_pavent_l_annee(annee):
    lundis = O.semaines_de(annee)
    assert len(lundis) in (52, 53)
    assert lundis[-1] + dt.timedelta(days=7) == O.semaines_de(annee + 1)[0]


# ------------------------------------------------------- le ciel et la mémoire

@pytest.mark.parametrize("avec_theme", [True, False])
@pytest.mark.parametrize("naissance", [(3, 7), (16, 7), (27, 2)])
def test_la_memoire_evite_les_redites(theme, avec_theme, naissance):
    choix = O.facettes_de_l_annee(EPH, CORPUS, theme if avec_theme else None,
                                  *naissance, 2027)
    suites = defaultdict(list)
    for semaine in choix.values():
        assert semaine["mois"][1] != semaine["annee"][1], "deux fois la même planète"
        for nombre, planete in semaine.values():
            assert planete not in suites[nombre][-O.MEMOIRE:]
            suites[nombre].append(planete)
    # Les huit facettes de l'année sortent toutes.
    assert len({s["annee"][1] for s in choix.values()}) == 8


def test_le_ciel_decide_vraiment(theme):
    """Le plus souvent, une des trois planètes les plus actives est retenue."""
    choix = O.facettes_de_l_annee(EPH, CORPUS, theme, JOUR, MOIS, 2027)
    bons = total = 0
    for semaine, activite in zip(choix.values(), O.activites(EPH, theme, 2027)):
        for nombre, planete in semaine.values():
            facettes = TABLE["nombres"][str(nombre)]
            tete = sorted(facettes, key=lambda p: -activite[p])[:3]
            bons, total = bons + (planete in tete), total + 1
    assert bons / total > 0.7


def test_deux_themes_ne_recoivent_pas_les_memes_questions(theme):
    autre = application.moteur.theme_natal(1988, MOIS, JOUR, 6, 10, 48.12, -69.17,
                                           "America/Toronto")
    a, b = (O.facettes_de_l_annee(EPH, CORPUS, t, JOUR, MOIS, 2027) for t in (theme, autre))
    assert sum(a[l] != b[l] for l in a) > len(a) / 2


def test_les_positions_sont_celles_du_reste_de_l_app():
    positions, vitesses = O._ciel_annee(EPH, 2027)[2]        # mercredi 6 janvier
    attendu = application._ciel_leger(None, dt.date(2027, 1, 6))
    for p in O.PLANETES:
        assert positions[p] == pytest.approx(attendu[p]["lon"], abs=1e-6)
        assert vitesses[p] == pytest.approx(attendu[p]["vitesse_lon"], abs=1e-4)


# --------------------------------------------------------------------- la Lune

def test_les_phases_concordent_avec_skyfield():
    """Contre-épreuve indépendante sur trois ans : aucune phase inventée, et une
    absence seulement quand la semaine n'en contient vraiment aucune."""
    noms = ["nouvelle", "premier_quartier", "pleine", "dernier_quartier"]
    debut, fin = O.semaines_de(2026)[0], O.semaines_de(2029)[0]
    t0, t1 = (EPH.ts.from_datetime(dt.datetime.combine(d, dt.time(), tzinfo=MONTREAL))
              for d in (debut, fin))
    reelles = defaultdict(dict)
    for t, y in zip(*almanac.find_discrete(t0, t1, almanac.moon_phases(EPH.eph))):
        quand = t.astimezone(MONTREAL)
        reelles[O.lundi_de(quand.date())][noms[y]] = quand
    for annee in (2026, 2027, 2028):
        for lundi in O.semaines_de(annee):
            p = O.phase_de_la_semaine(EPH, lundi, MONTREAL)
            if p is None:
                assert not reelles[lundi], lundi
            else:
                ecart = abs((p["quand"] - reelles[lundi][p["phase"]]).total_seconds())
                assert ecart < 60, (lundi, p, ecart)
                if len(reelles[lundi]) > 1:
                    assert p["phase"] in ("nouvelle", "pleine")


def test_la_question_de_la_lune_change_a_chaque_passage(theme):
    """Sur deux ans, Nouvel An compris : jamais la même avant deux mois."""
    vues, retours = {}, 0
    cases = {}
    for lundi in O.semaines_de(2027) + O.semaines_de(2028):
        p = O.passage_de_la_lune(EPH, theme, lundi, MONTREAL)
        if not p:
            continue
        case = (p["maison"], p["phase"])
        if case in cases and (lundi - cases[case]).days <= 35:
            retours += 1
        cases[case] = lundi
        question = (*case, p["serie"])
        if question in vues:
            assert (lundi - vues[question]).days >= 56, (lundi, question)
        vues[question] = lundi
    assert retours, "le profil d'essai doit contenir des passages rapprochés"


def test_une_semaine_sans_phase_montre_deux_inspirations(theme):
    s = _semaine(dt.date(2027, 3, 3), theme)
    assert [i["source"] for i in s["inspirations"]] == ["mois", "annee"]


def test_sans_theme_complet_ni_lune_ni_ciel_personnel():
    s = _semaine(dt.date(2027, 1, 6))
    assert [i["source"] for i in s["inspirations"]] == ["mois", "annee"]
    assert all(i["pourquoi"].endswith("dans le ciel.") for i in s["inspirations"])


def test_les_sources_restent_internes(theme):
    sortie = json.dumps(_semaine(dt.date(2027, 1, 6), theme), ensure_ascii=False)
    assert "source_livre" not in sortie and "§" not in sortie and "facette" not in sortie


def test_une_idee_ne_sert_pas_plus_de_trois_fois_dans_l_app():
    """outils/sources.py compte les conseils ; on y ajoute les questions."""
    import sys
    sys.path.insert(0, str(application.RACINE / "outils"))
    import sources
    ailleurs = sources.usages_idees()
    ici = Counter(q["source_idee"] for q in QUESTIONS + DU_MOIS + DE_L_ANNEE)
    trop = [i for i, n in ici.items() if ailleurs[i] + n > sources.MAX_USAGES_IDEE]
    assert not trop


# --------------------------------------------------------------------- le mois

def _mois(premier, theme=None, aujourdhui=None, naissance=(JOUR, MOIS)):
    return O.inspirations_du_mois(EPH, CORPUS, premier, aujourdhui or premier, *naissance,
                                  MONTREAL, theme)


def test_les_questions_du_mois_viennent_du_corpus_de_croissance():
    assert all(re.fullmatch(r"§\d+\.\d+", q["source_idee"]) for q in DU_MOIS)
    assert max(Counter(q["source_livre"] for q in DU_MOIS).values()) <= 0.15 * len(DU_MOIS)


def test_le_mois_de_la_maquette(theme):
    """Janvier 2027 : mois 4, année 3, pleine Lune du 22 dans le quotidien."""
    m = _mois(dt.date(2027, 1, 1), theme)
    assert (m["du"], m["au"]) == ("2027-01-01", "2027-01-31")
    mois, annee, lune = m["inspirations"]
    assert (mois["nombre"], annee["nombre"]) == (4, 3)
    assert mois["contexte"].startswith("Janvier est pour toi un temps ")
    assert lune["contexte"] == "La pleine Lune du 22 passe dans ton quotidien et ta santé."


def test_seul_le_temps_du_verbe_change_au_fil_du_mois(theme):
    debut, fin = (_mois(dt.date(2027, 1, 1), theme, dt.date(2027, 1, j)) for j in (22, 23))
    assert " passe dans " in debut["inspirations"][2]["contexte"]
    assert " est passée dans " in fin["inspirations"][2]["contexte"]
    assert [i["question"] for i in debut["inspirations"]] == [i["question"] for i in fin["inspirations"]]


@pytest.mark.parametrize("avec_theme", [True, False])
@pytest.mark.parametrize("naissance", [(3, 7), (16, 7), (27, 2)])
def test_les_mois_ne_se_repetent_pas(theme, avec_theme, naissance):
    choix = O.facettes_des_mois(EPH, CORPUS, theme if avec_theme else None, *naissance, 2027)
    assert list(choix) == [dt.date(2027, m, 1) for m in range(1, 13)]
    suites = defaultdict(list)
    for c in choix.values():
        assert set(c) == {"mois", "annee"} and c["mois"][1] != c["annee"][1]
        for nombre, planete in c.values():
            assert planete not in suites[nombre][-O.MEMOIRE:]
            suites[nombre].append(planete)


def test_la_pleine_lune_du_mois_change_de_question(theme):
    """Trois ans : la même question de la Lune ne revient jamais deux mois de suite."""
    avant, sans = None, []
    for annee in (2026, 2027, 2028):
        for m in range(1, 13):
            lune = [i for i in _mois(dt.date(annee, m, 1), theme)["inspirations"] if i["source"] == "lune"]
            if not lune:
                sans.append((annee, m))
                continue
            assert lune[0]["date"].startswith(f"{annee}-{m:02d}")
            assert lune[0]["question"] != avant
            avant = lune[0]["question"]
    assert all(m == 2 for _, m in sans)      # seul février peut manquer de pleine Lune


@pytest.mark.parametrize("date, ouvert, relu", [
    ("2027-01-31", "2027-02-01", "2027-01-01"),     # le dernier jour : relire, puis ouvrir
    ("2027-02-01", "2027-02-01", "2027-01-01"),
    ("2027-02-03", "2027-02-01", "2027-01-01"),
    ("2027-02-04", "2027-02-01", None),
    ("2027-12-31", "2028-01-01", "2027-12-01"),
    ("2028-01-02", "2028-01-01", "2027-12-01"),
    ("2028-02-28", "2028-02-01", None),             # année bissextile : il reste un jour
])
def test_les_pages_du_mois(date, ouvert, relu):
    ecrits = {f"{a}-{m:02d}-01": f"{a}-{m:02d}-01" for a in (2027, 2028) for m in range(1, 13)}
    premier, a_relire = O.pages_du_mois(dt.date.fromisoformat(date), ecrits)
    assert (premier.isoformat(), a_relire) == (ouvert, relu)


# -------------------------------------------------------------------- l'année

DE_L_ANNEE = [f["annee"] for n in TABLE["nombres"].values() for f in n.values()] + [
    q for s in TABLE["annee"].values() for q in s.values()]


def _annee(annee, theme=None, aujourdhui=None, naissance=(JOUR, MOIS)):
    premier = dt.date(annee, 1, 1)
    return O.inspirations_de_l_annee(EPH, CORPUS, premier, aujourdhui or premier, *naissance, theme)


def test_les_questions_de_l_annee_sont_completes_et_uniques():
    a = TABLE["annee"]
    assert set(a) == {"cartes", "jupiter"} and set(a["jupiter"]) == {str(m) for m in range(1, 13)}
    textes = [q["question"] for q in QUESTIONS + DU_MOIS + DE_L_ANNEE]
    assert len(DE_L_ANNEE) == 98 and len(set(textes)) == 168 + 96 + 98
    assert all(q["question"].endswith(" ?") and len(q["question"].split()) <= 20 for q in DE_L_ANNEE)
    assert max(Counter(q["source_livre"] for q in DE_L_ANNEE).values()) <= 0.15 * len(DE_L_ANNEE)


def test_chaque_carte_de_l_annee_a_sa_question_jusqu_en_2044():
    from moteur.tarot import carte_de_l_annee
    jours = [dt.date(2024, 1, 1) + dt.timedelta(days=i) for i in range(366)]
    cartes = {carte_de_l_annee(j.day, j.month, a)["numero"] for a in range(2026, 2045) for j in jours}
    assert {str(c) for c in cartes} <= set(TABLE["annee"]["cartes"])


def test_l_annee_de_la_maquette(theme):
    """2027 pour un 3 juillet : année 3, Perspective, Jupiter dans le quotidien puis les relations."""
    a = _annee(2027, theme)
    assert (a["du"], a["au"], a["carte"]["nom"]) == ("2027-01-01", "2027-12-31", "Perspective")
    nombre, carte, jupiter = a["inspirations"]
    assert nombre["nombre"] == 3 and nombre["contexte"].startswith("2027 est pour toi un temps ")
    assert carte["contexte"] == "Ta carte de l'année est Perspective, celle d'un autre regard."
    assert jupiter["contexte"] == "Jusqu'à la mi-août, Jupiter passe dans ton quotidien et ta santé."


def test_en_cours_d_annee_jupiter_parle_du_temps_qui_reste(theme):
    debut, automne = _annee(2027, theme), _annee(2027, theme, dt.date(2027, 9, 10))
    assert automne["inspirations"][:2] == debut["inspirations"][:2]
    assert automne["inspirations"][2]["contexte"] == "D'ici la fin de l'année, Jupiter passe dans tes liens à deux."


def test_jupiter_est_au_meme_endroit_que_dans_le_reste_de_l_app():
    jour = EPH.ts.utc(2027, 8, 14, 12)
    assert O._jupiter(EPH, 2027)[225] == pytest.approx(EPH.longitude("jupiter", jour)[0], abs=1e-6)
    assert (len(O._jupiter(EPH, 2027)), len(O._jupiter(EPH, 2028))) == (365, 366)


def test_l_annee_sans_theme_complet_et_sans_source_visible(theme):
    assert [i["source"] for i in _annee(2027)["inspirations"]] == ["nombre", "carte"]
    sortie = json.dumps(_annee(2027, theme), ensure_ascii=False)
    assert "source_livre" not in sortie and "§" not in sortie


@pytest.mark.parametrize("date, ouvert, relu", [
    ("2026-12-25", "2026-01-01", None),
    ("2026-12-26", "2027-01-01", "2026-01-01"),
    ("2027-01-01", "2027-01-01", "2026-01-01"),
    ("2027-01-15", "2027-01-01", "2026-01-01"),
    ("2027-01-16", "2027-01-01", None),
])
def test_les_pages_de_l_annee(date, ouvert, relu):
    ecrits = {f"{a}-01-01": f"{a}-01-01" for a in (2025, 2026, 2027)}
    premier, a_relire = O.pages_de_l_annee(dt.date.fromisoformat(date), ecrits)
    assert (premier.isoformat(), a_relire) == (ouvert, relu)


def test_le_ciel_choisit_la_facette_de_l_annee(theme):
    """Des personnes de la même année personnelle ne reçoivent pas toutes la même question."""
    choix = Counter(O.planete_de_l_annee(EPH, CORPUS, theme, n, a) for n in range(1, 10) for a in range(2026, 2032))
    assert len(choix) >= 5
    autre = application.moteur.theme_natal(1988, MOIS, JOUR, 6, 30, 45.5, -73.6, "America/Toronto")
    assert any(O.planete_de_l_annee(EPH, CORPUS, theme, 3, a) != O.planete_de_l_annee(EPH, CORPUS, autre, 3, a)
               for a in range(2026, 2032))
