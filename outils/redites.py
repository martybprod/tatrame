"""La passe anti-redites — repérer ce qui se répète sans rien apporter.

Elle mesure quatre choses, par fichier du corpus :
  1. formules  : les tournures-tampons qui reviennent d'un texte à l'autre
                 (« tu es en train d'apprendre à », « ce qu'ils ne voient pas »…) ;
  2. mots      : un mot plein répété 3 fois ou plus dans un même texte ;
  3. negatives : les tournures « ce n'est pas X, c'est Y », « ne vient pas de »…
                 (Ta Trame dit ce qui EST, pas ce qui n'est pas) ;
  4. echos     : les bouts de phrase (6 mots) qu'un texte partage avec un AUTRE
                 texte affiché sur le même écran (Portrait : Cap + Soleil, etc.).

Ce qu'on retire : la redite. Ce qu'on garde : la chaleur, l'explication, l'air.
Un texte épuré reste aéré — on enlève la phrase qui redit, jamais celle qui explique.

Usage :
    python outils/redites.py                  # tableau de bord, tout le corpus
    python outils/redites.py nombres_detail   # détail texte par texte
    python outils/redites.py --cliquet        # abaisse les plafonds après une passe
"""
import json
import pathlib
import re
import sys
from collections import Counter

CORPUS = pathlib.Path(__file__).resolve().parents[1] / "data" / "corpus"

# Les tournures-tampons repérées à l'inventaire du 2026-12-04. Une par ligne,
# en minuscules, apostrophes droites.
FORMULES = [
    "tu es en train d'apprendre",
    "le seul point à travailler",
    "on t'a peut-être appris",
    "ce qui se joue au fond",
    "ce qu'ils ne voient pas",
    "ne voient pas non plus",
    "de l'intérieur, ça se sent comme",
    "quand personne ne regarde",
    "tu es en train de porter",
    "rien à voir avec",
    "c'est autre chose",
    "il y a une chose que",
    "le paradoxe vaut d'être connu",
    "quelque chose de plus grand que",
]

NEGATIVES = re.compile(
    r"\b(ce n'est pas|ça n'est pas|c'est autre chose|ne vient pas d|n'a rien à voir"
    r"|ça n'a rien d|sans en être|n'est pas un[e]? )",
    re.I,
)

# Mots pleins trop courants pour compter comme redite.
VIDES = set("""
avec dans pour plus mais tout tous toute toutes être fait faire cette celle celui
ceux elle elles ils leur leurs nous vous même comme quand quoi dont sans sous entre
vers chez très aussi alors encore jamais rien personne autre autres chose choses
quelque quelqu peut sont était avoir avait déjà juste moins bien fois deux trois
ton tes ta toi ce ça cela ceci qui que est pas une des les aux
""".split())

# Les écrans : quels fichiers s'affichent ensemble. Les échos sont cherchés
# entre ces fichiers (et à l'intérieur de chacun).
ECRANS = {
    "portrait": ["nombres_detail", "ciel_signe_1", "ciel_signe_2", "ciel_signe_3",
                 "ciel_maison_1", "ciel_maison_2", "ciel_maison_3"],
    "ciel": ["ciel_global", "ciel", "aspects_1", "aspects_2", "aspects_3", "aspects_4"],
    "cycles": ["noeuds", "periodes", "mois_detail", "annees_detail", "ages_detail"],
}


def _norm(t):
    return t.replace("’", "'").lower()


def textes(stem):
    """(chemin, texte) de chaque chaîne de prose d'un fichier (≥ 12 mots)."""
    def marche(o, chemin):
        if isinstance(o, str):
            if len(o.split()) >= 12:
                yield chemin, o
        elif isinstance(o, dict):
            for k, v in o.items():
                if not str(k).startswith("_"):
                    yield from marche(v, f"{chemin}.{k}" if chemin else str(k))
        elif isinstance(o, list):
            for i, v in enumerate(o):
                yield from marche(v, f"{chemin}[{i}]")
    return list(marche(json.loads((CORPUS / f"{stem}.json").read_text()), ""))


def mots_repetes(t):
    mots = [m for m in re.findall(r"[a-zàâçéèêëîïôûùüœ]+", _norm(t)) if len(m) > 3 and m not in VIDES]
    return sorted(m for m, n in Counter(mots).items() if n >= 3)


def _ngrammes(t, n=6):
    w = re.findall(r"[a-zàâçéèêëîïôûùüœ']+", _norm(t))
    return {" ".join(w[i:i + n]) for i in range(len(w) - n + 1)}


def mesurer(stem):
    """Compteurs bruts d'un fichier (sans les échos inter-fichiers)."""
    tx = textes(stem)
    formules = sum(_norm(t).count(f) for _, t in tx for f in FORMULES)
    mots = sum(1 for _, t in tx if mots_repetes(t))
    neg = sum(len(NEGATIVES.findall(_norm(t))) for _, t in tx)
    return {"textes": len(tx), "formules": formules, "mots": mots, "negatives": neg}


def echos(stems):
    """Nombre de bouts de 6 mots présents dans 2 textes ou plus du même écran,
    par fichier."""
    vu = {}
    par = Counter()
    for s in stems:
        for chemin, t in textes(s):
            for g in _ngrammes(t):
                vu.setdefault(g, set()).add((s, chemin))
    for g, ou in vu.items():
        if len(ou) >= 2:
            for s, _ in ou:
                par[s] += 1
    return par


# Chantier Relations en cours (GRAMMAIRE_RELATIONS.md) : mesurés à part, plus tard.
HORS_CLIQUET = {"rel_echos", "rel_lecture", "rel_paires", "rel_nombres"}


def tableau():
    res = {}
    for f in sorted(CORPUS.glob("*.json")):
        if f.stem in HORS_CLIQUET:
            continue
        m = mesurer(f.stem)
        if m["textes"]:
            m["echos"] = 0
            res[f.stem] = m
    for stems in ECRANS.values():
        for s, n in echos([s for s in stems if s in res]).items():
            res[s]["echos"] = n
    return res


def detail(stem):
    for chemin, t in textes(stem):
        n = _norm(t)
        f = [x for x in FORMULES if x in n]
        r = mots_repetes(t)
        g = NEGATIVES.findall(n)
        if f or r or g:
            print(f"— {chemin} ({len(t.split())} mots)")
            if f:
                print("   formules :", ", ".join(f))
            if r:
                print("   mots ×3+ :", ", ".join(r))
            if g:
                print("   négatives:", ", ".join(g))


PLAFONDS = pathlib.Path(__file__).resolve().parents[1] / "tests" / "golden" / "plafonds_redites.json"


def fixer_plafonds():
    """Abaisse les plafonds au niveau actuel (cliquet : jamais à la hausse)."""
    ancien = json.loads(PLAFONDS.read_text()) if PLAFONDS.exists() else {}
    neuf = {}
    for s, m in tableau().items():
        a = ancien.get(s, m)
        neuf[s] = {k: min(m[k], a.get(k, m[k])) for k in ("formules", "mots", "negatives", "echos")}
    PLAFONDS.write_text(json.dumps(neuf, ensure_ascii=False, indent=1) + "\n")
    print(f"plafonds écrits : {PLAFONDS}")


if __name__ == "__main__":
    if sys.argv[1:] == ["--cliquet"]:
        fixer_plafonds()
    elif len(sys.argv) > 1:
        detail(sys.argv[1])
    else:
        print(f"{'fichier':22}{'textes':>7}{'formules':>9}{'mots×3':>8}{'négat.':>8}{'échos':>7}")
        for s, m in tableau().items():
            print(f"{s:22}{m['textes']:>7}{m['formules']:>9}{m['mots']:>8}{m['negatives']:>8}{m['echos']:>7}")

