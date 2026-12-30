"""Relire son chemin : quelle page ancienne revient, et pourquoi (2026-12-30).

Maquette approuvée : maquettes/relecture_temps.html. L'app rapporte les mots de
la personne, elle ne les interprète pas. Rien n'est tiré au hasard :

  1. le dernier mois passé qui portait le MÊME nombre personnel : le même climat
     revient, et la personne peut voir comment elle le vit cette fois-ci ;
  2. sinon, une page écrite il y a trois mois.

Une page par mois civil, au plus : répondre, ou « laisser dormir », suffit
jusqu'au mois suivant. Pur : des entrées du journal et une date, aucun accès disque.
"""
import datetime as dt

from moteur.numerologie import annee_personnelle, mois_personnel

SANS_MOTS = "Tirage gardé."               # une donne gardée sans note : rien à relire


def jour_de(entree):
    """Le jour d'une page : le début de sa période pour un objectif, sinon le jour où elle est écrite."""
    return dt.date.fromisoformat(((entree.get("objectif") or {}).get("periode") or entree["cree_le"])[:10])


def _mois(d):
    return d.year * 12 + d.month - 1


def raison(page, date, naissance):
    """« mois » si les deux moments partagent leur nombre personnel, sinon « trois_mois »."""
    d = jour_de(page)
    return "mois" if naissance and _mois(d) != _mois(date) and \
        mois_personnel(*naissance, d.year, d.month) == mois_personnel(*naissance, date.year, date.month) else "trois_mois"


def page_a_relire(entrees, date, naissance):
    """{page, reponse, raison} ou None. `naissance` : (jour, mois), ou None."""
    # Un moment choisi pour s'exercer et ses suites (moteur/exercices.py) ne disent rien, seuls.
    entrees = [e for e in entrees if not e.get("exercice") and not e.get("retour")]
    ici = _mois(date)
    par_id = {e["id"]: e for e in entrees}
    du_mois = [e for e in entrees if e.get("reponse_a") and _mois(jour_de(e)) == ici]
    if du_mois:
        # Le jour même, la réponse reste sous les yeux ; ensuite, plus rien jusqu'au mois prochain.
        r = max(du_mois, key=lambda e: e["cree_le"])
        page = par_id.get(r["reponse_a"])
        return {"page": page, "reponse": r, "raison": raison(page, date, naissance)} \
            if page and jour_de(r) == date else None
    if any(e.get("dort") and _mois(dt.date.fromisoformat(e["dort"][:10])) == ici for e in entrees):
        return None

    relues = {e.get("reponse_a") for e in entrees}
    libres = [e for e in entrees if e["texte"] != SANS_MOTS and not e.get("dort")
              and e["id"] not in relues and _mois(jour_de(e)) < ici]
    # Dans un même mois, les mots du journal passent avant les objectifs.
    note = lambda e: not e.get("objectif")
    if naissance:
        meme = [e for e in libres if raison(e, date, naissance) == "mois"]
        if meme:
            dernier = max(_mois(jour_de(e)) for e in meme)
            page = max((e for e in meme if _mois(jour_de(e)) == dernier),
                       key=lambda e: (note(e), jour_de(e), e["cree_le"]))
            return {"page": page, "reponse": None, "raison": "mois"}
    # Il y a trois mois : la première page de ce mois-là qui a vraiment trois mois.
    trois = [e for e in libres if _mois(jour_de(e)) == ici - 3 and jour_de(e).day <= date.day]
    if trois:
        page = min(trois, key=lambda e: (not note(e), jour_de(e), e["cree_le"]))
        return {"page": page, "reponse": None, "raison": "trois_mois"}
    return None


def annees(entrees, date, naissance):
    """Les nombres du tour de l'année, pour chaque année où il y a des pages, et celle en cours."""
    nombres = lambda a: naissance and {"annee": annee_personnelle(*naissance, a),
                                       "mois": [mois_personnel(*naissance, a, m) for m in range(1, 13)]}
    return {str(a): nombres(a) for a in {date.year, *(jour_de(e).year for e in entrees)}}
