#!/usr/bin/env python3
"""Les sources des conseils — qui nourrit quoi, et la part de « une seule chose ».

Chantier « variété des conseils » (2026-12-06, voir PROPOSITION_REPARTITION_SOURCES.md).
Les conseils (pas, invitations, issues, micro-gestes) puisent dans les 30 ouvrages
distillés de `../_distillation/cartes_de_concepts.md`. La source reste une étiquette
INTERNE (`source_livre`, `source_idee` = « §26.12 ») : jamais affichée dans l'app.

Par table, l'outil mesure :
  conseils     : nombre de textes de conseil ;
  focalisation : ceux qui reprennent la recette « choisis UNE seule chose » ;
  sources      : ceux qui portent un `source_livre` ;
  livres       : nombre de livres distincts ;
  part_max     : part (%) du livre le plus présent parmi les textes sourcés.
Et, sur toute l'app (Jour + Tarot), l'usage de chaque idée `source_idee`.

Cibles (validées le 2026-12-06) : focalisation ≤ 5 % par table · un livre ≤ 15 %
· au moins 5 livres par table de plus de 30 conseils · une idée ≤ 3 usages.
Les plafonds de focalisation baissent par cliquet, lot après lot.

Usage :
    python outils/sources.py               # tableau de bord
    python outils/sources.py fil           # détail : les textes en focalisation
    python outils/sources.py --idees       # idées utilisées plus de 3 fois / réserve
    python outils/sources.py --cliquet     # abaisse les plafonds après un lot
"""
import json
import pathlib
import re
import sys
from collections import Counter, defaultdict

RACINE = pathlib.Path(__file__).resolve().parents[1]
CORPUS = RACINE / "data" / "corpus"
CARTES_TAROT = RACINE / "tarot" / "data" / "corpus" / "cartes"
PLAFONDS = RACINE / "tests" / "golden" / "plafonds_sources.json"
CONCEPTS = RACINE.parent / "_distillation" / "cartes_de_concepts.md"

CHAMPS_CONSEIL = {"geste", "invitation", "invitation_personnelle", "micro_geste",
                  "issue", "ce_que_tu_peux_en_faire"}
MAX_USAGES_IDEE = 3

sys.path.insert(0, str(RACINE))
from moteur.familles import FOCALISATION  # noqa: E402 — une seule définition

# Le nom court d'un livre, quelle que soit la façon dont `source_livre` l'écrit
# (« d'après Brené Brown », « les concepts de Brown — Daring Greatly »…).
AUTEURS = ["housel", "clear", "brown", "tolle", "ras", "chödrön", "mckeown",
           "pressfield", "frankl", "covey", "faber", "newport", "siegel", "walker",
           "dweck", "johnson", "levine", "rubin", "weekes", "sapolsky", "gilbert",
           "chapman", "cameron", "tharp", "neff", "lyubomirsky", "andré", "emmons"]


def auteurs(source):
    s = source.lower()
    return [a for a in AUTEURS if re.search(rf"\b{a}\b", s)] or ([s.strip()] if s.strip() else [])


def _cueillir(noeud, table, sortie, parent=None):
    """Chaque texte de conseil d'une table, avec la source de son entrée."""
    if isinstance(noeud, dict):
        src = noeud.get("source_livre", "")
        idee = noeud.get("source_idee", "")
        for k, v in noeud.items():
            if k == "gestes_variantes" and isinstance(v, list):   # couches lentes
                # chaque variante porte sa propre source (`sources_variantes`, parallèle)
                srcs = noeud.get("sources_variantes") or []
                for i, g in enumerate(v):
                    if isinstance(g, str):
                        s = srcs[i] if i < len(srcs) else src
                        sortie.append({"table": table, "champ": "geste", "texte": g,
                                       "source": s, "idee": " ".join(re.findall(r"§\d+\.\d+", s)) or idee})
            elif isinstance(v, str) and k in CHAMPS_CONSEIL and parent != "image":
                # une entrée à deux textes (invitation + invitation_personnelle
                # des arcanes) peut sourcer chaque champ à part (Lot 10)
                sortie.append({"table": table, "champ": k, "texte": v,
                               "source": noeud.get(f"source_livre_{k}", src),
                               "idee": noeud.get(f"source_idee_{k}", idee)})
            elif isinstance(v, (dict, list)):
                # une sous-entrée sans source hérite de celle de son parent (phases)
                if isinstance(v, dict) and src and "source_livre" not in v:
                    v = {**v, "source_livre": src, "source_idee": v.get("source_idee", idee)}
                _cueillir(v, table, sortie, k)
    elif isinstance(noeud, list):
        for v in noeud:
            _cueillir(v, table, sortie, parent)


def conseils():
    sortie = []
    for p in sorted(CORPUS.glob("*.json")):
        _cueillir(json.loads(p.read_text()), p.stem, sortie)
    for p in sorted(CARTES_TAROT.glob("*.json")):
        carte = json.loads(p.read_text())
        # la source d'une carte du Tarot porte sur son ombre (issue) et son micro-geste,
        # qui la résume : la carte compte pour UN usage de l'idée (`porteur`).
        debut = len(sortie)
        _cueillir(carte, "tarot_cartes", sortie)
        for c in sortie[debut:]:
            c["porteur"] = p.stem
    return sortie


def tableau(liste=None):
    liste = liste if liste is not None else conseils()
    par_table = defaultdict(list)
    for c in liste:
        par_table[c["table"]].append(c)
    res = {}
    for t, cs in par_table.items():
        livres = Counter(a for c in cs for a in auteurs(c["source"]))
        sources = sum(1 for c in cs if c["source"].strip())
        res[t] = {
            "conseils": len(cs),
            "focalisation": sum(1 for c in cs if FOCALISATION.search(c["texte"])),
            "sources": sources,
            "livres": len(livres),
            "part_max": round(100 * max(livres.values()) / sources) if sources else 0,
        }
    return res


def usages_idees(liste=None):
    liste = liste if liste is not None else conseils()
    u, vus = Counter(), set()
    for n, c in enumerate(liste):
        for i in re.findall(r"§\d+\.\d+", c["idee"] or ""):
            cle = (i, c.get("porteur") or n)      # une carte du Tarot = un usage
            if cle not in vus:
                vus.add(cle)
                u[i] += 1
    return u


# Traductions françaises d'un livre déjà distillé : §28 = Daring Greatly (§12),
# §29 = Atomic Habits (§1). Hors réserve, sinon la réserve compte deux fois le
# même livre (constaté au Lot 6, 2026-12-07).
LIVRES_ALIAS = {"28", "29"}


def idees_disponibles():
    """Toutes les idées des cartes de concepts (§livre.n → (livre, texte))."""
    if not CONCEPTS.exists():
        return {}
    idees, livre = {}, None
    for ligne in CONCEPTS.read_text().splitlines():
        m = re.match(r"## (\d+)\. (.+)", ligne)
        if m:
            livre = (m[1], m[2].strip())
            continue
        m = re.match(r"\s*(\d+)\. `\[[^\]]+\]` (.+)", ligne)
        if m and livre and livre[0] not in LIVRES_ALIAS:
            idees[f"§{livre[0]}.{m[1]}"] = (livre[1], m[2])
    return idees


def main(args):
    liste = conseils()
    if "--cliquet" in args:
        anciens = json.loads(PLAFONDS.read_text()) if PLAFONDS.exists() else {}
        neufs = {}
        for t, m in tableau(liste).items():
            avant = anciens.get(t, {}).get("focalisation", m["focalisation"])
            neufs[t] = {"focalisation": min(avant, m["focalisation"])}
        PLAFONDS.write_text(json.dumps(dict(sorted(neufs.items())), ensure_ascii=False, indent=2) + "\n")
        print(f"Plafonds écrits : {PLAFONDS.relative_to(RACINE)}")
        return
    if "--idees" in args:
        u = usages_idees(liste)
        trop = {i: n for i, n in u.items() if n > MAX_USAGES_IDEE}
        print(f"Idées utilisées : {len(u)} · au-delà de {MAX_USAGES_IDEE} usages : {trop or 'aucune'}")
        dispo = idees_disponibles()
        print(f"Réserve jamais utilisée : {len(set(dispo) - set(u))} idées sur {len(dispo)}")
        return
    if args:
        for c in liste:
            if c["table"] == args[0] and FOCALISATION.search(c["texte"]):
                print(f"- [{c['champ']}] {c['texte'][:160]}")
        return
    print(f"{'table':24}{'conseils':>9}{'focal.':>8}{'%':>6}{'sourcés':>9}{'livres':>8}{'part max':>10}")
    for t, m in sorted(tableau(liste).items(), key=lambda x: -x[1]["conseils"]):
        pct = 100 * m["focalisation"] / m["conseils"]
        print(f"{t:24}{m['conseils']:9}{m['focalisation']:8}{pct:6.1f}{m['sources']:9}"
              f"{m['livres']:8}{m['part_max']:9}%")


if __name__ == "__main__":
    main(sys.argv[1:])
