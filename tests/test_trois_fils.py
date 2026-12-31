"""Le portrait en trois fils : un vrai dessin pour toutes sortes de personnes (inventées)."""
import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from moteur import numerologie as N

HTML = Path(__file__).parent.parent.joinpath("templates/index.html").read_text(encoding="utf-8")


@pytest.mark.skipif(not shutil.which("node"), reason="node absent")
def test_chaque_personne_a_son_dessin():
    js = HTML[HTML.index("const NB_LISTE"):HTML.index("/* Un héritage dit")] \
        + HTML[HTML.index("const NB_FILS"):HTML.index("function filsInstaller")] \
        + HTML[HTML.index("const nombreEcrit"):].split("\n", 1)[0]
    cas = [N.portrait(noms, jour, mois, annee)
           for noms in (["Camille", "Dubois"], ["Alix", "Marie", "Roy"], ["Nour", "Benali"], ["Léa", "Fortin"])
           for annee in range(1950, 2005, 3) for mois in range(1, 13) for jour in (1, 11, 19, 28)]
    r = subprocess.run(["node", "-e", "const TY=x=>x,maj=x=>x[0].toUpperCase()+x.slice(1);" + js + """
      const C=JSON.parse(require('fs').readFileSync(0,'utf8')),m={cap:'a',voix:'b',foyer:'c',elan:'d'};
      console.log(JSON.stringify(C.map(n=>[troisFils(n,m,()=>true,false),troisFils(n,m,()=>true,true),nombresPareils(n)])))"""],
                       input=json.dumps(cas), capture_output=True, text=True, check=True)
    dessins = json.loads(r.stdout)
    assert len(dessins) == len(cas)
    formes = {}
    for n, (quatre, huit, pareils) in zip(cas, dessins):
        assert not re.search("undefined|NaN|null", quatre + huit + pareils)
        assert quatre.count("data-lire=") == huit.count("data-lire=") == 4 and huit.count('class="pt"') == 4
        principaux = [n[k] for k in ("cap", "voix", "foyer", "elan")]
        assert quatre.count('class="maitre"') == sum(x["valeur"] > 9 for x in principaux)
        assert bool(pareils) == (len({x["base"] for x in principaux}) < 4)
        # le calcul du Cap reste entier
        assert "/".join(map(str, n["cap"]["etapes"])) in quatre
        formes.setdefault(re.search("<svg.*</svg>", quatre, re.S)[0], set()).add(
            tuple((x["base"], x["valeur"] > 9) for x in principaux))
    assert len(formes) > 50 and all(len(v) == 1 for v in formes.values())


def test_les_quatre_nombres_ne_sont_montres_qu_une_fois():
    """Le chapitre « Tes nombres » est fondu dans le dessin ; ce qu'en dit le ciel passe dans la page du nombre."""
    page = HTML[HTML.index("async function chargerPortrait"):HTML.index("let ouvrirPagePortrait")]
    assert "chapitre('nombres'" not in page
    assert "nomEtat(p.accords[c].etat)" in page
    assert "signet" not in page
