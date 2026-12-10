"""Le Tarot ne connaît pas le genre de la personne (aucun profil) : ses textes
doivent rester épicènes.

Le 2026-12-10, « Les autres te trouvent réfléchie » et « tu es passée à autre
chose » s'affichaient dans un compte masculin : la fiche était accordée au
féminin, en dur. On ne peut pas deviner le genre côté Tarot (l'app est aussi
ouverte seule, hors Ta Trame) ; la règle est donc l'accord neutre.

Ce test attrape la classe de faute qui a été signalée : un accord genré collé
au verbe dont « tu » est le sujet, ou juste après « te trouvent / te voient ».
Il ne remplace pas une relecture : « une personne réfléchie » reste correct.
"""
import json
import pathlib
import re

import pytest

CARTES = pathlib.Path(__file__).resolve().parent.parent / "data" / "corpus" / "cartes"

# Un mot entier, repéré par sa terminaison (le radical varie : réfléchie,
# passée, attentive…). « ie/ies » attrape les participes en -ie (réfléchie).
FEM = r"[\wÀ-ÿ'-]*(?:ée|ées|ive|ives|euse|euses|ante|antes|ette|ettes|ienne|iennes|ière|ières|ie|ies)"
MASC = (
    "seul|prêt|certain|obligé|forcé|tenté|déçu|épuisé|blessé|touché|concerné|"
    "impliqué|engagé|reconnu|estimé|apprécié|aimé|installé|habitué|présent|"
    "productif|motivé|débordé|dispersé|dépassé|méfiant|exigeant|considéré|"
    "persuadé|convaincu|entré|resté|arrivé|devenu|né|venu|revenu|senti|"
    "intéressé|attentif|inquiet|perdu|fatigué|prêt"
)

# « tu es fatiguée », « tu sembles intéressée », « tu te sens fort »,
# « tu t'es sentie », « te trouvent réfléchie », « te voient autonome »…
INTERDITS = [
    re.compile(rf"\btu (?:es|sembles|restes|deviens|parais|te\s+sens|te\s+trouves)\s+(?:{FEM}|{MASC})\b", re.I),
    re.compile(rf"\btu t'es\s+(?:{FEM}|{MASC})\b", re.I),
    re.compile(rf"\bte (?:trouvent|voient|décrivent|considèrent|prêtent|pensent)\s+(?:un\s+|une\s+)?(?:{FEM})\b", re.I),
]


def _chaines(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, list):
        for v in obj:
            yield from _chaines(v)
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from _chaines(v)


def _phrases(texte):
    return re.split(r"(?<=[.!?])\s+|\n+", texte)


def test_aucun_accord_genre_adresse_au_lecteur():
    fautes = []
    for f in sorted(CARTES.glob("*.json")):
        fiche = json.loads(f.read_text(encoding="utf-8"))
        for texte in _chaines(fiche):
            for phrase in _phrases(texte):
                for rx in INTERDITS:
                    if rx.search(phrase):
                        fautes.append((f.name, phrase.strip()[:140]))
    assert not fautes, "\n".join(f"{n} :: {p}" for n, p in fautes)
