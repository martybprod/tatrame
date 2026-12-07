"""Accord en genre des textes du corpus — rendu au moment de servir.

Syntaxe du repère (dans n'importe quelle chaîne du corpus JSON) :

    {attaché|attachée}             masculin | féminin
    {attaché|attachée|lié de près} masculin | féminin | forme pour « non précisé »
    {b:prêt|prête}                 même chose, mais accordé sur la personne B
                                   (relations : profil ou contact en face)

Règles du rendu (décision de Martin, 2026-12-07) :
  - genre « m » → 1re forme ; « f » → 2e forme ;
  - genre « x » (non précisé, ou absent) → 3e forme si le rédacteur l'a
    fournie, sinon la 1re (masculine).

Les textes neutres existants n'ont aucun repère : ils passent inchangés.
Une forme peut contenir des espaces et de la ponctuation, mais ni `{`, ni `}`,
ni `|`. Une forme vide est permise (ex. « {|e} » pour un simple « e » final).
"""
import re

GENRES = ("f", "m", "x")

# Un repère : {  [b:]  forme1 | forme2 [ | forme3 ]  }
REPERE = re.compile(r"\{(b:)?([^{}|]*)\|([^{}|]*)(?:\|([^{}|]*))?\}")


def _forme(genre, masc, fem, neutre):
    if genre == "f":
        return fem
    if genre == "m":
        return masc
    return neutre if neutre is not None else masc


def accorder(texte, genre="x", genre_b="x"):
    """Rend une chaîne : chaque repère remplacé par la forme du bon genre."""
    if not isinstance(texte, str) or "{" not in texte:
        return texte
    return REPERE.sub(
        lambda m: _forme(genre_b if m.group(1) else genre, m.group(2), m.group(3), m.group(4)),
        texte)


def accorder_tout(obj, genre="x", genre_b="x"):
    """Rend récursivement une structure JSON (dict, list, str)."""
    if isinstance(obj, str):
        return accorder(obj, genre, genre_b)
    if isinstance(obj, list):
        return [accorder_tout(v, genre, genre_b) for v in obj]
    if isinstance(obj, dict):
        return {k: accorder_tout(v, genre, genre_b) for k, v in obj.items()}
    return obj


def reperes_mal_formes(texte):
    """Liste des repères mal formés d'une chaîne (garde des tests et du corpus).

    Mal formé : plus de 3 formes, accolade imbriquée ou non fermée autour
    d'une barre.
    """
    if not isinstance(texte, str):
        return []
    # Une fois les repères valides retirés, plus aucune barre ne doit traîner
    # près d'une accolade : sinon c'est un repère cassé (4 formes, imbriqué,
    # non fermé). Les variables `{astre}` (sans barre) restent permises.
    if "|" not in texte:
        return []
    reste = REPERE.sub("", texte)
    return re.findall(r"\{[^{}]*\||\|[^{}]*\}|\{[^{}]*\{[^{}]*\|", reste)
