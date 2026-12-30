"""« Est-ce que ça te ressemble ? » : ce que la personne reconnaît dans son ciel (2026-12-30).

Maquette approuvée : maquettes/ca_me_ressemble.html. Pour un astre dans son signe
(« soleil_poissons ») : sa réponse, les phrases qu'elle souligne et ses propres mots.
La clé porte le signe : si la naissance est corrigée, l'ancienne page dort sans rien fausser.
Rien n'est compté ni interprété. Pur : aucun accès disque.
"""
REPONSES = ("oui", "non")
MAX_PHRASES, MAX_PHRASE, MAX_MOTS = 80, 600, 2000


def changements(corps):
    """Les champs envoyés, nettoyés : {reponse?, phrases?, mots?}. Lève ValueError si l'un est faux."""
    out = {}
    if "reponse" in corps:
        if corps["reponse"] is not None and corps["reponse"] not in REPONSES:
            raise ValueError("Cette réponse n'existe pas.")
        out["reponse"] = corps["reponse"]
    if "phrases" in corps:
        p = corps["phrases"]
        if not (isinstance(p, list) and len(p) <= MAX_PHRASES
                and all(isinstance(x, str) and 0 < len(x.strip()) <= MAX_PHRASE for x in p)):
            raise ValueError("Ces phrases n'ont pas pu être gardées.")
        out["phrases"] = list(dict.fromkeys(x.strip() for x in p))
    if "mots" in corps:
        m = corps["mots"]
        if not isinstance(m, str):
            raise ValueError("Il manque tes mots.")
        if len(m.strip()) > MAX_MOTS:
            raise ValueError(f"Trop long ({MAX_MOTS} caractères maximum).")
        out["mots"] = m.strip()
    if not out:
        raise ValueError("Rien à garder.")
    return out


def garder(tout, cle, champs):
    """Applique les champs à la page `cle` ; une page redevenue vide disparaît. Rend la page."""
    page = {c: v for c, v in {**tout.get(cle, {}), **champs}.items() if v}
    if page:
        tout[cle] = page
    else:
        tout.pop(cle, None)
    return page
