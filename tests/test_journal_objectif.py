"""Garder son objectif de la semaine dans le journal (2026-12-28).

Ce sont les mots de la personne : rien ne se perd quand elle change d'avis,
quand elle touche deux fois le bouton, ou quand l'app se ferme.
"""
import datetime as dt
import json
from concurrent.futures import ThreadPoolExecutor

import pytest

import app as application
from moteur.objectifs import lundi_de

PID = "test-profil"
ANCIENNES = [
    {"id": "aaa", "texte": "une note", "cree_le": "2026-01-05T10:00:00-05:00"},
    {"id": "bbb", "texte": "Tirage gardé.", "cree_le": "2026-01-06T10:00:00-05:00",
     "tirage": {"v": 1, "tirage": "jour", "mode": 1, "graine": 4}},
]


@pytest.fixture
def espace(tmp_path, monkeypatch):
    for nom in ("journal", "profils"):
        (tmp_path / nom).mkdir()
    monkeypatch.setattr(application, "JOURNAL", tmp_path / "journal")
    monkeypatch.setattr(application, "PROFILS", tmp_path / "profils")
    (tmp_path / "profils" / f"{PID}.json").write_text(json.dumps({"id": PID}), encoding="utf-8")
    (tmp_path / "journal" / f"{PID}.json").write_text(json.dumps(ANCIENNES), encoding="utf-8")
    application.app.config["TESTING"] = True
    return tmp_path


@pytest.fixture
def client(espace):
    return _client()


def _client(*comptes):
    c = application.app.test_client()
    with c.session_transaction() as s:
        s["deverrouilles"] = list(comptes or (PID,))
    return c


def _aujourdhui():
    return dt.datetime.now(application.TEMPS.fuseau(application.FUSEAU_APP)).date()


def _ecrire(c, texte="Appeler un vieil ami", duree="semaine", **corps):
    return c.put(f"/api/journal/{PID}/objectif/{duree}", json={"texte": texte, **corps})


def _completer(c, ident, **corps):
    return c.patch(f"/api/journal/{PID}/{ident}", json=corps)


def _sur_disque(espace):
    return json.loads((espace / "journal" / f"{PID}.json").read_text(encoding="utf-8"))


def test_le_parcours_complet_survit_a_la_fermeture(espace, client):
    e = _ecrire(client).get_json()
    assert e["objectif"] == {"duree": "semaine", "periode": lundi_de(_aujourdhui()).isoformat(),
                             "pas": [], "bilan": None}
    _completer(client, e["id"], pas="J'ai retrouvé son numéro.")
    _completer(client, e["id"], pas="On s'est parlé une heure.")
    assert _completer(client, e["id"], bilan="Ça m'avait manqué.").status_code == 200
    # Une nouvelle session, comme après avoir fermé l'app.
    relu = next(x for x in _client().get(f"/api/journal/{PID}").get_json() if x["id"] == e["id"])
    assert relu["texte"] == "Appeler un vieil ami"
    assert [p["texte"] for p in relu["objectif"]["pas"]] == [
        "J'ai retrouvé son numéro.", "On s'est parlé une heure."]
    assert relu["objectif"]["bilan"]["texte"] == "Ça m'avait manqué."
    assert _sur_disque(espace)[:2] == ANCIENNES


def test_changer_son_objectif_garde_ce_qui_est_note(espace, client):
    e = _ecrire(client).get_json()
    _completer(client, e["id"], pas="un premier mot")
    _completer(client, e["id"], bilan="un bilan")
    neuf = _ecrire(client, "Écrire une lettre").get_json()
    assert neuf["id"] == e["id"] and neuf["cree_le"] == e["cree_le"]
    assert neuf["texte"] == "Écrire une lettre"
    assert neuf["objectif"]["pas"][0]["texte"] == "un premier mot"
    assert neuf["objectif"]["bilan"]["texte"] == "un bilan"
    assert len(_sur_disque(espace)) == 3             # un seul objectif par semaine


def test_la_semaine_suivante_a_son_propre_objectif(espace, client):
    a = _ecrire(client).get_json()
    b = _ecrire(client, "Poursuivre", date=(_aujourdhui() + dt.timedelta(days=7)).isoformat()).get_json()
    ecart = dt.date.fromisoformat(b["objectif"]["periode"]) - dt.date.fromisoformat(a["objectif"]["periode"])
    assert ecart.days == 7 and len(_sur_disque(espace)) == 4


def test_le_bilan_se_reecrit_et_un_double_toucher_ne_compte_qu_une_fois(client):
    ident = _ecrire(client).get_json()["id"]
    _completer(client, ident, bilan="premier")
    _completer(client, ident, bilan="second")
    _completer(client, ident, pas="pareil")
    o = _completer(client, ident, pas="pareil").get_json()["objectif"]
    assert o["bilan"]["texte"] == "second" and len(o["pas"]) == 1


@pytest.mark.parametrize("corps", [
    {"texte": ""}, {"texte": "   "}, {"texte": 12}, {"texte": None},
    {"texte": "x" * (application.MAX_JOURNAL_TEXTE + 1)},
    {"date": "hier"}, {"date": 20270104}, {"date": "2020-01-06"}, {"date": "2099-01-05"},
])
def test_un_objectif_mal_forme_est_refuse(espace, client, corps):
    r = _ecrire(client, **{"texte": "bon", **corps})
    assert r.status_code == 400 and r.get_json()["erreur"]
    assert _sur_disque(espace) == ANCIENNES


def test_les_autres_refus(espace, client):
    assert _ecrire(client, duree="decennie").status_code == 404
    assert client.put(f"/api/journal/{PID}/objectif/semaine", json=["x"]).status_code == 400
    ident = _ecrire(client).get_json()["id"]
    avant = _sur_disque(espace)
    for corps in ({}, {"pas": ""}, {"bilan": " "}, {"texte": "x"}, {"pas": "a", "bilan": "b"}):
        assert _completer(client, ident, **corps).status_code == 400
    # Une note ordinaire ou un tirage ne se modifie pas.
    for autre in ("aaa", "bbb", "inconnu"):
        assert _completer(client, autre, pas="x").status_code == 404
    assert _sur_disque(espace) == avant


def test_personne_d_autre_ne_peut_l_ecrire(espace, client):
    ident = _ecrire(client).get_json()["id"]
    avant, intrus = _sur_disque(espace), _client("autre-compte")
    assert _ecrire(intrus).status_code == 401
    assert _completer(intrus, ident, pas="x").status_code == 401
    assert _sur_disque(espace) == avant


def test_supprimer_l_objectif_laisse_les_notes(espace, client):
    ident = _ecrire(client).get_json()["id"]
    assert client.delete(f"/api/journal/{PID}/{ident}").status_code == 200
    assert _sur_disque(espace) == ANCIENNES


def test_des_gestes_simultanes_ne_s_effacent_pas(espace, client):
    ident = _ecrire(client).get_json()["id"]

    def geste(i):
        c = _client()
        if i % 2:
            return _completer(c, ident, pas=f"mot {i}").status_code
        return c.post(f"/api/journal/{PID}", json={"texte": f"note {i}"}).status_code

    with ThreadPoolExecutor(8) as fils:
        assert set(fils.map(geste, range(40))) == {200}
    entrees = _sur_disque(espace)
    assert len(entrees) == 3 + 20
    assert len(next(e for e in entrees if e["id"] == ident)["objectif"]["pas"]) == 20


def test_le_rattrapage_et_la_page_d_admin_l_ignorent(espace, client):
    ident = _ecrire(client, "MOTS PRIVÉS").get_json()["id"]
    _completer(client, ident, pas="AUTRES MOTS")
    avant = _sur_disque(espace)
    assert application.completer_journal_retro() == 0
    assert _sur_disque(espace) == avant
    with client.session_transaction() as s:
        s["admin_ok"] = True
    page = client.get("/admin/journal")
    assert page.status_code == 200
    html = page.get_data(as_text=True)
    assert "MOTS" not in html and html.count(f">{PID}<") <= len(ANCIENNES)


# ------------------------------------------------------- la page de la semaine

NAISSANCE = {"jour": 3, "mois": 7, "annee": 1975}
LUNDI = dt.date(2027, 1, 4)


@pytest.fixture
def carnet(espace):
    """Un profil fictif, sans heure de naissance, et deux semaines écrites."""
    (espace / "profils" / f"{PID}.json").write_text(json.dumps(
        {"id": PID, "complet": False, "naissance": NAISSANCE, "prenoms_nom": ["Test"]}), encoding="utf-8")

    def objectif(lundi):
        p = lundi.isoformat()
        return {"id": f"objectif-semaine-{p}", "texte": p, "cree_le": f"{p}T08:00:00-05:00",
                "objectif": {"duree": "semaine", "periode": p, "pas": [], "bilan": None}}
    (espace / "journal" / f"{PID}.json").write_text(json.dumps(
        ANCIENNES + [objectif(LUNDI - dt.timedelta(days=7)), objectif(LUNDI)]), encoding="utf-8")
    return _client()


def _page(c, date):
    return c.get(f"/api/journal/{PID}/objectif/semaine?date={date}")


@pytest.mark.parametrize("jours, ouverte, ecrite, a_relire", [
    (0, 0, True, -7),       # lundi : la semaine d'avant se relit encore
    (1, 0, True, None),     # mardi : plus que la semaine en cours
    (5, 0, True, None),
    (6, 7, False, 0),       # dimanche : on relit celle-ci, on ouvre la suivante
])
def test_la_page_suit_le_jour(carnet, jours, ouverte, ecrite, a_relire):
    p = _page(carnet, LUNDI + dt.timedelta(days=jours)).get_json()
    assert p["du"] == (LUNDI + dt.timedelta(days=ouverte)).isoformat()
    assert bool(p["entree"]) == ecrite
    relu = p["a_relire"] and p["a_relire"]["objectif"]["periode"]
    assert relu == (a_relire is not None and (LUNDI + dt.timedelta(days=a_relire)).isoformat() or None)


def test_la_page_porte_ses_questions(carnet):
    p = _page(carnet, LUNDI).get_json()
    assert [i["source"] for i in p["inspirations"]] == ["mois", "annee"]    # sans heure : pas de Lune
    assert p["taille"].endswith(" ?") and p["autre_chemin"]["question"].endswith(" ?")


def test_la_page_refuse_une_date_folle_et_un_autre_compte(carnet):
    assert _page(carnet, "hier").status_code == 400
    assert _page(_client("un-autre"), LUNDI).status_code == 401


# --------------------------------------------------------------- la page du mois

def test_le_mois_a_son_propre_objectif(espace, client):
    semaine, mois = _ecrire(client).get_json(), _ecrire(client, "Un mois doux", "mois").get_json()
    premier = _aujourdhui().replace(day=1).isoformat()
    assert mois["id"] == f"objectif-mois-{premier}" != semaine["id"]
    assert mois["objectif"] == {"duree": "mois", "periode": premier, "pas": [], "bilan": None}
    assert _completer(client, mois["id"], bilan="Ça m'a fait du bien.").status_code == 200
    relu = _ecrire(client, "Un mois plus doux", "mois").get_json()
    assert relu["objectif"]["bilan"]["texte"] == "Ça m'a fait du bien."
    assert len(_sur_disque(espace)) == len(ANCIENNES) + 2


def test_la_page_du_mois_rassemble_les_semaines(carnet, espace):
    fichier = espace / "journal" / f"{PID}.json"
    entrees = _sur_disque(espace) + [
        {"id": "objectif-mois-2027-01-01", "texte": "janvier", "cree_le": "2027-01-01T08:00:00-05:00",
         "objectif": {"duree": "mois", "periode": "2027-01-01", "pas": [], "bilan": None}}]
    fichier.write_text(json.dumps(entrees), encoding="utf-8")

    def page(date):
        return carnet.get(f"/api/journal/{PID}/objectif/mois?date={date}").get_json()
    p = page("2027-01-15")
    assert p["entree"]["texte"] == "janvier" and p["a_relire"] is None
    assert [s["texte"] for s in p["semaines"]] == ["2026-12-28", "2027-01-04"]
    assert p["autre_chemin"]["question"].endswith("ce mois-ci ?")
    fin = page("2027-01-31")
    assert (fin["du"], fin["entree"], fin["a_relire"]["texte"]) == ("2027-02-01", None, "janvier")
    # L'objectif du mois ne se mêle pas à celui de la semaine.
    assert _page(carnet, LUNDI).get_json()["entree"]["texte"] == "2027-01-04"


def test_la_page_du_mois_est_fermee_a_cle_et_refuse_l_inconnu(carnet):
    assert _client("un-autre").get(f"/api/journal/{PID}/objectif/mois").status_code == 401
    assert carnet.get(f"/api/journal/{PID}/objectif/decennie").status_code == 404
    assert carnet.get(f"/api/journal/{PID}/objectif/mois?date=hier").status_code == 400


# -------------------------------------------------------------- la page de l'année

def test_l_annee_a_son_objectif_et_rassemble_ses_mois(carnet, espace):
    fichier = espace / "journal" / f"{PID}.json"
    entrees = _sur_disque(espace) + [
        {"id": f"objectif-{d}-{p}", "texte": f"{d} {p}", "cree_le": f"{p}T08:00:00-05:00",
         "objectif": {"duree": d, "periode": p, "pas": [], "bilan": None}}
        for d, p in (("mois", "2027-02-01"), ("mois", "2027-01-01"), ("annee", "2026-01-01"))]
    fichier.write_text(json.dumps(entrees), encoding="utf-8")
    p = carnet.get(f"/api/journal/{PID}/objectif/annee?date=2027-01-02").get_json()
    assert p["du"] == "2027-01-01" and p["entree"] is None
    assert p["a_relire"]["objectif"]["periode"] == "2026-01-01"
    assert [m["objectif"]["periode"] for m in p["mois"]] == ["2027-01-01", "2027-02-01"]
    assert [i["source"] for i in p["inspirations"]] == ["nombre", "carte"]     # sans heure : pas de Jupiter
    assert p["autre_chemin"]["question"].endswith(" ?")


def test_ecrire_l_annee(espace, client):
    e = _ecrire(client, "Montrer ce que je crée", "annee").get_json()
    premier = _aujourdhui().replace(month=1, day=1).isoformat()
    assert e["id"] == f"objectif-annee-{premier}" and e["objectif"]["duree"] == "annee"
    assert _ecrire(_client("autre-compte"), duree="annee").status_code == 401


# ------------------- une question emportée du portrait d'un astre (2026-12-29)

ORIGINE = {"astre": "mars", "signe": "Balance", "vers": "avec_les_autres"}
GARDEE = {**ORIGINE, "signe": "balance"}


def test_l_objectif_garde_d_ou_vient_sa_question(espace, client):
    e = _ecrire(client, origine=ORIGINE).get_json()
    assert e["origine"] == GARDEE
    # Changer ses mots depuis le carnet ne perd pas le lien avec le portrait.
    assert _ecrire(client, "Autrement").get_json()["origine"] == GARDEE


def test_une_note_garde_aussi_sa_question(espace, client):
    r = client.post(f"/api/journal/{PID}", json={"texte": "mes mots", "origine": ORIGINE,
                                                "source_nom": "Mars en Balance", "source_texte": "Une question ?"})
    assert r.get_json()["origine"] == GARDEE and _sur_disque(espace)[:2] == ANCIENNES


def test_les_trois_outils_gardent_leur_question(espace, client):
    outils = {"outils": ["Cancer", "Vierge", "Taureau"]}
    assert _ecrire(client, origine=outils).get_json()["origine"] == outils


@pytest.mark.parametrize("origine", [
    {"outils": "Cancer"}, {"outils": ["Cancer"]}, {"outils": ["Cancer", "Vierge", 3]}, {"outils": ["Cancer", "Vierge", "Ailleurs"]},
    "mars", [], {}, {**ORIGINE, "vers": "ailleurs"}, {**ORIGINE, "vers": []}, {**ORIGINE, "astre": "pluton"},
    {**ORIGINE, "signe": 4}, {**ORIGINE, "astre": None},
])
def test_une_origine_inconnue_ne_coute_jamais_les_mots(espace, client, origine):
    r = _ecrire(client, origine=origine)
    assert r.status_code == 200 and "origine" not in r.get_json()


ACCORD = {"accord": "ab", "signes": ["Gémeaux", "Bélier"]}


def test_une_question_de_l_accord_garde_son_lien(espace, client):
    assert _ecrire(client, origine=ACCORD).get_json()["origine"] == ACCORD


@pytest.mark.parametrize("origine", [
    {**ACCORD, "accord": "zz"}, {**ACCORD, "accord": []}, {"accord": "ab"}, {**ACCORD, "signes": ["Gémeaux"]},
    {**ACCORD, "signes": "Gémeaux"}, {**ACCORD, "signes": ["Gémeaux", 4]}, {**ACCORD, "signes": ["Gémeaux", "Ailleurs"]},
])
def test_un_accord_inconnu_ne_coute_jamais_les_mots(espace, client, origine):
    r = _ecrire(client, origine=origine)
    assert r.status_code == 200 and "origine" not in r.get_json()


def test_l_accord_assemble_les_bons_textes():
    lire = lambda table, cle: application.corpus.lire("accord_voix", table, cle)   # noqa: E731
    trio = {"asc": {"signe": "Capricorne"}, "soleil": {"signe": "Gémeaux"}, "lune": {"signe": "Bélier"}}
    al, ab, vb = application._accord_voix(trio)
    assert (al["en_bref"], ab["en_bref"], vb["en_bref"]) == tuple(
        lire("accord_ententes", c)["en_bref"] for c in ("al_5", "ab_2", "vb_3"))
    assert al["situations"] == [lire("accord_situations", c) for c in ("vu_capricorne", "fond_gemeaux")]
    assert ab["situations"] == [lire("accord_situations", c) for c in ("elan_gemeaux", "besoin_belier")]
    assert vb["situations"] == [lire("accord_situations", c) for c in ("visage_capricorne", "dedans_belier")]


def test_l_accord_existe_pour_tous_les_ciels():
    from moteur import synthese
    from moteur.aspects import SIGNES
    for a in SIGNES:
        for b in SIGNES:
            trio = {"asc": {"signe": a}, "soleil": {"signe": b}, "lune": {"signe": a}}
            assert len(application._accord_voix(trio)) == 3
    assert [synthese.distance_signes("Bélier", s) for s in SIGNES] == [0, 1, 2, 3, 4, 5, 6, 5, 4, 3, 2, 1]


def test_le_ciel_sert_les_textes_accordes_et_sans_leurs_sources(monkeypatch):
    textes = application.corpus.lire("a_travailler", "a_travailler")
    profil = {"id": "fictif", "complet": True, "fold": 0, "prenoms_nom": ["Test Fictif"], "genre": "f",
              "naissance": dict(annee=1975, mois=7, jour=16, heure=14, minute=30,
                                lat=48.1266, lon=-69.1697, fuseau="America/Toronto")}
    monkeypatch.setattr(application, "_charger", lambda _: profil)
    c = application.app.test_client()
    with c.session_transaction() as s:
        s["deverrouilles"] = ["fictif"]
    ciel = c.get("/api/ciel/fictif").get_json()
    assert [l["lien"] for l in ciel["accord"]] == ["al", "ab", "vb"]
    assert "source" not in json.dumps(ciel["accord"]) and "{" not in "".join(
        [l["en_bref"] + l["texte"] + l["question"] + "".join(l["situations"]) for l in ciel["accord"]])
    astres = ciel["astres"]
    servis = {n: a["textes"]["travailler"] for n, a in astres.items() if a["textes"]["travailler"]}
    assert set(servis) == {"soleil", "lune", "asc", "mercure", "venus", "mars"}
    for nom, t in servis.items():
        assert set(t) == {"force", "arrive", "avec_toi", "avec_les_autres"}
        assert "|" not in "".join(t.values())
        attendu = textes[f"{nom}_{application._plier_signe(astres[nom]['signe'])}"]
        assert t["force"] == application.ACCORD.accorder(attendu["force"], "f")
