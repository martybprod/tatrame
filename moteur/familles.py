"""Les familles de conseils (partagées par le moteur et les outils de mesure).

Chantier « variété des conseils » (2026-12-06, voir SIMULATION_CONSEILS.md).
Le classement se fait par mots-clés : il est approximatif, mais il suffit pour
comparer des textes et éviter deux conseils de la même famille sur l'écran
du jour (app.py). Aucun LLM, aucun tirage : tout dépend de la date.
"""
import re

# La recette « choisis UNE seule chose » — aussi mesurée par outils/sources.py.
FOCALISATION = re.compile(
    r"\b(une|un) seule?s? (chose|t[âa]che|priorit[ée]|action|pas|objectif|affaire|"
    r"décision|intention|projet|sujet|dossier|étape|question|geste|préoccupation|"
    r"croyance|renoncement|plaisir|camp)\b"
    r"|\bune? seule? (?!fois\b)(?!et\b)\w+"          # « un seul cran », « une seule limite »…
    r"|\bpas (deux|trois|dix|une liste)\b"           # « …, pas dix »
    r"|\bune chose,? (une seule|à la fois)"
    r"|\bconcentre[- ]toi\b|\bà la fois\b|\bpriorit"
    r"|\bchoisis (une|un) (chose|t[âa]che|action|seule|seul|petite? \w+)",
    re.I)

# Première famille reconnue gagne : l'ordre compte.
FAMILLES = [
    ("focalisation", FOCALISATION.pattern),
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
_FAM_RE = [(n, re.compile(p, re.I)) for n, p in FAMILLES]

def famille(texte):
    for n, p in _FAM_RE:
        if p.search(texte or ""):
            return n
    return "autre"
