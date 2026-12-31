"""Les nombres du Portrait : la part de voyelles de chaque qualité, et l'origine d'un héritage."""
import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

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


# ---------------------------------------------- d'où vient un héritage

@pytest.mark.skipif(not shutil.which("node"), reason="node absent")
def test_chaque_heritage_dit_qui_le_recoit_et_d_ou_il_vient():
    """Toutes sortes de naissances et de noms (inventés) : jamais de phrase à trou."""
    html = Path(__file__).parent.parent.joinpath("templates/index.html").read_text(encoding="utf-8")
    js = html[html.index("const NB_TIENS"):html.index("/* Tes trois fils")]
    cas = []
    for noms in (["Camille", "Dubois"], ["Alix", "Marie", "Roy"], ["Marie", "Lise", "Dupont"], ["Nour", "Benali"]):
        for annee in range(1950, 2005, 3):
            for mois in range(1, 13):
                for jour in (1, 9, 13, 18, 19, 28):
                    p = N.portrait(noms, jour, mois, annee)
                    n = {k: p[k] for k in ("cap", "voix", "foyer", "source", "trace")}
                    assert not p["elan"]["heritages"]          # l'Élan n'en reçoit jamais
                    cas += [[n, v] for v in sorted({h for x in n.values() for h in x["heritages"]})]
    r = subprocess.run(["node", "-e", js + "\nconst C=JSON.parse(require('fs').readFileSync(0,'utf8'));"
                        "console.log(JSON.stringify(C.map(([n,v])=>heritageVenu(n,v))))"],
                       input=json.dumps(cas), capture_output=True, text=True, check=True)
    phrases = json.loads(r.stdout)
    assert len(phrases) == len(cas) > 1000
    for (n, v), dit in zip(cas, phrases):
        assert re.match(rf"Héritage {v}, reçu par t(on|a) \w+.*\. (On le trouve|Il vient) .+\.$", dit), dit
        assert "undefined" not in dit and not re.search(r"\de ", dit), dit
        if v in n["cap"]["heritages"]:
            e = n["cap"]["etapes"]
            assert ("/".join(map(str, e)) if v in e else f"ses chiffres est {e[0]}.") in dit
