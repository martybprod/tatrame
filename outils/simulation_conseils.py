#!/usr/bin/env python3
"""Ce que la lectrice VIT — la richesse des conseils sur N jours, profil par profil.

Chantier « variété des conseils » (2026-12-06). Le comptage par table (outils/sources.py)
dit ce que le corpus CONTIENT ; ce simulateur dit ce qu'une personne CROISE : il appelle
le vrai calcul du Jour (`app._jour_pour_calcule`) jour après jour et relève chaque conseil
affiché à l'écran (les pas du fil, du transit, du ciel… et les invitations des trois cartes).

Par profil, sur la période :
  conseils    : nombre de conseils affichés ;
  distincts   : textes différents (le reste = répétitions) ;
  rep_max     : le conseil le plus revu, et combien de jours ;
  familles    : familles de gestes croisées (classement approximatif par mots-clés) ;
  livres      : livres-sources croisés (là où le corpus porte `source_livre`) ;
  focal       : jours où au moins un conseil suit la recette « une seule chose » ;
  doublon_fam : jours où deux conseils du même écran sont de la même famille.

Lecture seule : aucun fichier de profil ni du corpus n'est modifié.

    python outils/simulation_conseils.py               # 10 profils, 60 jours depuis aujourd'hui
    python outils/simulation_conseils.py --jours 30 --profils 5
"""
import argparse
import datetime as dt
import json
import pathlib
import re
import sys
from collections import Counter

RACINE = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE))
sys.path.insert(0, str(RACINE / "outils"))

import sources  # noqa: E402

# Familles de gestes — même grille que l'analyse (ANALYSE_VARIETE_CONSEILS.md § 3),
# première famille reconnue. Approximatif : sert à comparer, pas à juger un texte.
FAMILLES = [
    ("focalisation", sources.FOCALISATION.pattern),
    ("savourer", r"savour|goûte|plaisir|lève ton verre|célèbre"),
    ("gratitude", r"merci|remercie|gratitude|reconnaissan"),
    ("douceur", r"comme (à|tu parlerais à) (une? ami|quelqu)|doux avec toi|indulgen|sans te (juger|reprocher)|accorde-toi"),
    ("corps", r"\b(marche|bouge|étire|respire|respiration|corps|épaules|mains|danse|dors|couche-toi|sieste|eau)\b"),
    ("dehors", r"dehors|ciel|arbre|lumière du jour|fenêtre|nature"),
    ("lien", r"\b(appelle|écris à|texte|message|un proche|une amie?|quelqu'un|personne)\b"),
    ("parole", r"\b(dis|demande|propose|réponds|exprime|parle)\b"),
    ("ecriture", r"\b(écris|note|liste|carnet|papier)\b"),
    ("observation", r"\b(remarque|observe|repère|regarde|écoute|nomme|identifie)\b"),
    ("pause", r"\b(attends|pause|ralentis|prends le temps|avant de répondre)\b"),
    ("limite", r"\b(refuse|dis non|limite|délègue|laisse tomber|renonce)\b"),
    ("concret", r"\b(range|trie|termine|finis|répare|nettoie|prépare)\b"),
    ("acceptation", r"\b(laisse|accepte|permets|pardonne)\b"),
]
FAM_RE = [(n, re.compile(p, re.I)) for n, p in FAMILLES]


def famille(texte):
    for n, p in FAM_RE:
        if p.search(texte):
            return n
    return "autre"


def conseils_du_jour(jour):
    """(case, texte, source) pour chaque conseil affiché à l'écran ce jour-là."""
    out = []
    for genre, t in (jour.get("textes") or {}).items():
        if isinstance(t, dict) and isinstance(t.get("geste"), str) and t["geste"].strip():
            out.append((genre, t["geste"].strip(), t.get("source_livre", "")))
    for carte in ("carte_jour", "carte_min", "carte_perso"):
        inv = (jour.get(carte) or {}).get("invitation")
        if isinstance(inv, str) and inv.strip():
            out.append((carte, inv.strip(), ""))
    return out


def simuler(profil, debut, jours, app):
    vus, fams, livres = Counter(), Counter(), Counter()
    focal = doublons = total = 0
    for i in range(jours):
        jour = app._jour_pour_calcule(profil, debut + dt.timedelta(days=i))
        cs = conseils_du_jour(jour)
        total += len(cs)
        f_jour = [famille(t) for _, t, _ in cs]
        fams.update(f_jour)
        if any(f == "focalisation" for f in f_jour):
            focal += 1
        if len([f for f in f_jour if f != "autre"]) > len({f for f in f_jour if f != "autre"}):
            doublons += 1
        for _, t, src in cs:
            vus[t] += 1
            for a in sources.auteurs(src):
                livres[a] += 1
    texte_max, rep_max = vus.most_common(1)[0] if vus else ("", 0)
    return {
        "conseils": total, "distincts": len(vus), "rep_max": rep_max,
        "rep_max_texte": texte_max[:90], "familles": len(fams), "fam_detail": fams,
        "livres": len(livres), "focal": focal, "doublon_fam": doublons,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jours", type=int, default=60)
    ap.add_argument("--profils", type=int, default=10)
    ap.add_argument("--debut", default=dt.date.today().isoformat())
    ap.add_argument("--json", help="écrire le détail brut dans ce fichier")
    a = ap.parse_args()

    import app  # noqa: E402 — lourd (éphémérides) : importé seulement ici

    debut = dt.date.fromisoformat(a.debut)
    profils, vues = [], set()
    for p in sorted(app.PROFILS.glob("*.json")):
        try:
            d = json.loads(p.read_text())
        except (json.JSONDecodeError, OSError):
            continue
        # Un même thème copié dans plusieurs profils fausserait la moyenne.
        sig = json.dumps(d.get("naissance"), sort_keys=True)
        if d.get("complet") and d.get("naissance") and sig not in vues:
            vues.add(sig)
            profils.append(d)
        if len(profils) >= a.profils:
            break

    res, cumul = {}, Counter()
    print(f"{a.jours} jours dès le {debut} · {len(profils)} profils\n")
    print(f"{'profil':>7}{'conseils':>10}{'distincts':>11}{'rep max':>9}{'familles':>10}"
          f"{'livres':>8}{'j. focal':>10}{'j. doublon':>12}")
    for k, p in enumerate(profils, 1):
        r = simuler(p, debut, a.jours, app)
        res[f"P{k}"] = r
        cumul.update(r["fam_detail"])
        # Les profils sont anonymisés : P1, P2… (jamais de nom dans la sortie).
        print(f"{'P'+str(k):>7}{r['conseils']:10}{r['distincts']:11}{r['rep_max']:9}"
              f"{r['familles']:10}{r['livres']:8}{r['focal']:10}{r['doublon_fam']:12}")
    tot = sum(cumul.values()) or 1
    print("\nFamilles croisées (tous profils) :")
    for f, n in cumul.most_common():
        print(f"  {f:14}{n:6}  {100*n/tot:5.1f} %")
    print("\nConseil le plus revu, par profil :")
    for k, r in res.items():
        print(f"  {k} ({r['rep_max']} j.) : {r['rep_max_texte']}…")
    if a.json:
        pathlib.Path(a.json).write_text(json.dumps(
            {k: {**v, "fam_detail": dict(v["fam_detail"])} for k, v in res.items()},
            ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
