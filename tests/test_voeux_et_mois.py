"""Les vœux du Nouvel An et l'ouverture de chaque mois : du 1er au 7, même quand tout est écrit."""
import json
import pathlib
import re
import shutil
import subprocess

import pytest

RACINE = pathlib.Path(__file__).resolve().parents[1]
CARNET = (RACINE / "static/carnet.js").read_text(encoding="utf-8")
ANNEES = json.loads((RACINE / "data/corpus/annees_detail.json").read_text(encoding="utf-8"))["annee_perso"]
MOIS = json.loads((RACINE / "data/corpus/mois_detail.json").read_text(encoding="utf-8"))["mois_perso"]


@pytest.mark.parametrize("n", [str(x) for x in range(1, 10)])
def test_chaque_nombre_a_son_souhait_et_son_ouverture(n):
    souhait, ouverture = ANNEES[n]["souhait"], MOIS[n]["ouverture"]
    # « Pour 2027, Ta Trame te souhaite … . » : la suite d'une phrase, sans point final.
    assert re.match(r"(de |d'|des |du )", souhait) and not souhait.endswith(".")
    assert ouverture.startswith("Ce mois-ci") and ouverture.endswith(".")
    for t in (souhait, ouverture):
        assert len(t) < 130 and "l'autre" not in t and "—" not in t and "résolution" not in t.lower()
    assert len({x["souhait"] for x in ANNEES.values()}) == len({x["ouverture"] for x in MOIS.values()}) == 9


def _rendre(jour, entree=None, carnet=True, profil_du_jour="a"):
    """Joue passage() à une date donnée, sans navigateur."""
    bloc = CARNET[CARNET.index("const prenom = ()"):CARNET.index("const SPIRALE = ()")]
    outils = CARNET[CARNET.index("const local = iso"):CARNET.index("/* « 4 au 10 janvier »")]
    pages = {"profil": "a", "date": jour,
             "annee": {"du": jour[:4] + "-01-01", "entree": entree},
             "mois": {"du": jour[:7] + "-01", "entree": entree}} if carnet else None
    js = f"""
      const window={{}},V=Date;Date=class extends V{{constructor(...a){{a.length?super(...a):super({json.dumps(jour)}+'T09:00:00')}}}};
      const MOIS=['janvier','février','mars','avril','mai','juin','juillet','août','septembre','octobre','novembre','décembre'];
      const T=x=>String(x).replace(/</g,'&lt;'),dire=T,clic=()=>{{}},lireAnnee=0,lireMois=0,profilId='a',profils=[{{id:'a',nom_affiche:'Camille Test'}}];
      const pages={json.dumps(pages)},P={json.dumps(profil_du_jour)};
      const anneeDuJour={{profil:P,an:{json.dumps(jour[:4])},valeur:5,detail:{json.dumps(ANNEES['5'])}}};
      const moisDuJour={{profil:P,mois:{json.dumps(jour[:7])},valeur:7,detail:{json.dumps(MOIS['7'])}}};
      {outils}{bloc}
      const z={{dataset:{{}},innerHTML:''}},r=passage(z);
      console.log(JSON.stringify([r,z.innerHTML,window.bonneAnnee(new Date())]))"""
    return json.loads(subprocess.run(["node", "-e", js], capture_output=True, text=True, check=True).stdout)


sans_node = pytest.mark.skipif(not shutil.which("node"), reason="node absent")


@sans_node
@pytest.mark.parametrize("jour,sorte", [("2027-01-01", "de-l-an"), ("2027-01-07", "de-l-an"), ("2027-01-08", None),
                                        ("2027-02-01", "du-mois"), ("2027-12-07", "du-mois"), ("2027-02-08", None)])
def test_du_premier_au_sept(jour, sorte):
    vu, html, ouverture = _rendre(jour)
    assert vu == bool(sorte) and (not sorte or sorte in html)
    assert "undefined" not in html
    assert bool(ouverture) == (sorte == "de-l-an")
    if sorte == "de-l-an":
        assert "Bonne année, Camille" in html and "Écrire mes intentions" in html and "Lire mon année 2027" in html
    elif sorte:
        assert "Écrire mes objectifs" in html and "Bonne année" not in html


@sans_node
@pytest.mark.parametrize("jour", ["2027-01-02", "2027-08-02"])
def test_les_voeux_restent_quand_c_est_ecrit(jour):
    vu, html, _ = _rendre(jour, entree={"texte": "Marcher <plus>"})
    assert vu and "tu as écrit" in html and "Marcher &lt;plus>" in html and "ps-ecrire" not in html


@sans_node
def test_carnet_ferme_et_autre_profil():
    vu, html, _ = _rendre("2027-01-01", carnet=False)
    assert vu and "passage-lire" in html and "passage-ecrire" not in html
    assert _rendre("2027-01-01", profil_du_jour="b")[0] is False      # le jour d'un autre profil : on attend


def test_la_carte_de_l_annee_s_ouvre_en_grand():
    """Dans la lecture de l'année comme dans l'invitation, la carte est un vrai bouton."""
    bouton = CARNET[CARNET.index("const carteAnnee = c"):CARNET.index("const PLIS_ANNEE")]
    assert '<button type="button" class="carte-an" aria-label=' in bouton
    assert "closest?.('.carte-an')" in bouton and "ouvrirCartePleinDonnees(" in bouton and "lecture:" in bouton
    assert CARNET.count("${carteAnnee(") == 2
