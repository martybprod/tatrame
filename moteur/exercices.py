"""« T'y exercer un peu » : un geste à essayer quelques jours, au moment choisi par la personne (2026-12-30).

Maquette approuvée : maquettes/sexercer.html. Le geste vient de la question à laquelle
elle a répondu (data/corpus/sexercer.json). Une entrée du journal comme une autre :
`texte` porte le moment choisi, avec en plus `exercice: {en_cours, depuis}`.
Un seul geste à la fois ; rien à cocher, rien de compté. Pur : aucun accès disque.
"""
import datetime as dt

DELAI = 4                                  # jours avant « Comment c'était, ces jours-ci ? »

APRES = "d'après "


def textes(corpus, origine):
    """{geste, pourquoi, sources} pour {astre, signe, vers}, ou None."""
    g = corpus.lire("sexercer", "sexercer", f"{origine['astre']}_{origine['signe']}", origine["vers"])
    if not g:
        return None
    fin = corpus.lire("sexercer", "sexercer_final")
    return {"geste": g["geste"], "pourquoi": f"{g['pourquoi']} {fin['texte']}",
            "sources": f"{APRES.capitalize()}{g['source_livre'].removeprefix(APRES)} et {fin['source_livre'].removeprefix(APRES)}"}


def en_cours(entrees):
    """Le geste en cours, ou None."""
    return next((e for e in reversed(entrees) if (e.get("exercice") or {}).get("en_cours")), None)


def a_raconter(entree, date):
    """Quelques jours ont passé depuis le moment choisi, ou depuis les derniers mots."""
    return (date - dt.date.fromisoformat(entree["exercice"]["depuis"][:10])).days >= DELAI


def choisir(entrees, ident, texte, origine, nom, geste, maintenant):
    """Garder un moment. Le même geste, pas encore raconté, change de moment ; sinon une page neuve
    commence et l'ancienne s'arrête, avec ses mots."""
    actuel = en_cours(entrees)
    if actuel and actuel.get("origine") == origine and not any(e.get("reponse_a") == actuel["id"] for e in entrees):
        actuel["texte"], actuel["exercice"]["depuis"] = texte, maintenant
        return actuel
    if actuel:
        actuel["exercice"]["en_cours"] = False
    entree = {"id": ident, "texte": texte, "cree_le": maintenant, "source_nom": nom, "source_texte": geste,
              "origine": origine, "exercice": {"en_cours": True, "depuis": maintenant}}
    entrees.append(entree)
    return entree
