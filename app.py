"""Align — serveur Flask.

100 % local, 100 % déterministe : aucun LLM, aucun réseau, aucun aléa.
Même profil + même date -> même réponse, toujours, pour toujours.

Port 5073 (hors liste des ports « unsafe » des navigateurs).
"""
import base64
import copy
import datetime as dt
import hashlib
import json
import mimetypes
# Les images WebP partaient en `application/octet-stream` en production (le
# conteneur n'a pas de /etc/mime.types qui connaisse .webp) : Safari devait
# deviner le format. Déclaré ici, une fois pour toutes (2026-11-16).
mimetypes.add_type("image/webp", ".webp")
import os
import pathlib
import re
import secrets
import threading
import unicodedata

from apscheduler.schedulers.background import BackgroundScheduler
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
from flask import (Flask, jsonify, redirect, render_template, render_template_string,
                    request, session)
from flask_compress import Compress
from py_vapid import Vapid
from pywebpush import webpush

import album as ALBUM
import auth
from moteur import accord as ACCORD
from moteur import ages
from moteur import aspects as A
from moteur import chinois
from moteur import notifications as notif
from moteur import noeuds as N
from moteur import periodes as PER
from moteur import lecture_relations as LR
from moteur import relations as REL
from moteur import routeur
from moteur import croisement as X
from moteur import familles as FAMILLES
from moteur import jour as J
from moteur import numerologie as NUM
from moteur import objectifs as OBJ
from moteur import relecture as RELECTURE
from moteur import exercices as EX
from moteur import ressemblance as RES
from moteur import tarot as TAR
from moteur import mineurs as MIN
from moteur import synthese
from moteur import temps as TEMPS
from moteur import transits_lents as TL
from moteur.corpus import Corpus
from moteur.geo import ATTRIBUTION, Lieux
from moteur.numerologie import (annee_personnelle, mois_personnel,
                                annee_universelle, decalage_au_monde, cap as cap_de)
from moteur.tarot import carte_de_l_annee, carte_du_jour
from moteur.theme import Moteur

RACINE = pathlib.Path(__file__).resolve().parent

# Le fuseau de l'AUDIENCE d'Align (Québec/Est canadien), pas celui du serveur.
# `date.today()` suit l'horloge système du processus : sur un poste local
# c'est déjà l'heure du Québec, mais un conteneur déployé tourne en UTC —
# passé 20h locale, il croirait déjà être demain. Voir `_date_demandee()`.
FUSEAU_APP = "America/Toronto"

PROFILS = RACINE / "data" / "profils"
PROFILS.mkdir(parents=True, exist_ok=True)
CONTACTS = RACINE / "data" / "contacts"
CONTACTS.mkdir(parents=True, exist_ok=True)
JOURNAL = RACINE / "data" / "journal"
JOURNAL.mkdir(parents=True, exist_ok=True)

# Les libellés français des 12 domaines du Fil du jour (Explorer). Pure
# présentation : les slugs et leur correspondance aux maisons vivent dans
# moteur/jour.py::MAISON_DOMAINE, seule source de vérité pour le calcul.
DOMAINE_LABELS = {
    "soi": "Toi", "ressources": "Argent", "echanges": "Mots",
    "racines": "Famille", "creation": "Créativité", "quotidien": "Habitudes",
    "autre": "Couple", "traversee": "Traversées", "sens": "Sens",
    "metier": "Métier", "communaute": "Communauté", "retrait": "Solitude",
}

app = Flask(__name__)
# gzip des pages, JSON et textes servis (les images, déjà compressées, sont
# exclues par mimetype) : la prod ne compresse PAS derrière Coolify — vérifié
# par en-têtes le 2026-09-23 (`content-length: 253561` nu sur `/`). Sur une
# liaison transatlantique, c'est le premier levier de poids, avant même le
# cache. Seulement gzip (pas de brotli) : un ZIP de moins à épingler, pour un
# gain marginal sur des textes déjà divisés par ~4.
Compress(app)
# Les statiques (cartes, fonds, icônes) ne changent qu'au déploiement : ils
# vivent donc LONGTEMPS dans le cache du téléphone, au lieu d'être revalidés
# un par un par un aller-retour 304 à chaque ouverture (le défaut Werkzeug
# sans max-age — jusqu'ici ~80 requêtes conditionnelles par visite, un
# aller-retour transatlantique chacune). Le rafraîchissement passe par le
# bust de version : chaque URL statique du gabarit et du front porte
# ?v=<empreinte> — voir `_empreinte_statique`.
app.config["SEND_FILE_MAX_AGE_DEFAULT"] = dt.timedelta(days=365)


def _empreinte_statique():
    """Une empreinte courte de TOUT static/ — sha1 des contenus, ordre stable.

    UN seul jeton pour toutes les URLs : si un fichier change, chaque `?v=`
    change et les caches repartent de zéro ; si rien ne change (redéploiement
    de code seul), l'empreinte est identique et les téléphones ne
    re-téléchargent rien. Calculée une fois au démarrage (~16 Mo à hacher,
    hors course). `/sw.js` reste hors contrat : l'after_request le sert en
    `no-cache`, sa revalidation à CHAQUE requête est voulue (piège du service
    worker resté actif, voir static/sw.js).
    """
    h = hashlib.sha1()
    racine = pathlib.Path(app.static_folder)
    for chemin in sorted(racine.rglob("*")):
        # sw.js n'est jamais appelé avec ?v= : le modifier ne doit pas faire
        # retélécharger toutes les images au téléphone (2026-11-16)
        if chemin.is_file() and chemin.name != "sw.js":
            h.update(str(chemin.relative_to(racine)).encode("utf-8"))
            h.update(chemin.read_bytes())
    return h.hexdigest()[:10]


VSTAT = _empreinte_statique()


def _noms_caches():
    """Les noms de cache du service worker, LUS dans static/sw.js — une seule
    source pour le worker et pour precharger_cache() côté page."""
    texte = (pathlib.Path(app.static_folder) / "sw.js").read_text(encoding="utf-8")
    trouve = lambda nom: re.search(rf'const {nom} = "([^"]+)"', texte).group(1)
    return {"pages": trouve("CACHE_PAGES"), "statique": trouve("CACHE_STATIQUE")}


NOMS_CACHES = _noms_caches()


@app.context_processor
def _injecter_vstat():
    """L'empreinte statique est disponible dans tous les gabarits (`vstat`)."""
    return {"vstat": VSTAT, "caches_sw": NOMS_CACHES}


moteur = Moteur()
corpus = Corpus()
lieux = Lieux()


# --------------------------------------------------- comptes (mise en ligne)
#
# Secrets persistés au premier démarrage (pattern Manto config.py : jamais codés en
# dur, jamais reperdus au redémarrage). Ta Trame n'a pas de config.py — ils vivent
# ici, lus de .env, sinon générés et ajoutés au fichier.

def _load_dotenv():
    """Mini-chargeur .env sans dépendance (porté de Manto config.py). SANS lui,
    _secret_persiste ne relit jamais le fichier .env au redémarrage : il ne
    voit rien dans os.environ, croit qu'aucun secret n'existe encore, et en
    RÉGÉNÈRE un nouveau à chaque lancement — c'est le bug qui empêchait le mot
    de passe admin de jamais correspondre d'un redémarrage à l'autre."""
    try:
        path = RACINE / ".env"
        if not path.exists():
            return
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                key, _, val = line.partition("=")
                os.environ.setdefault(key.strip(), val.strip().strip('"').strip("'"))
    except OSError:
        pass


_load_dotenv()

# Mode d'exécution. En conteneur (Coolify), poser TATRAME_ENV=prod dans les variables
# d'environnement : ça durcit les cookies de session et REFUSE de fabriquer un secret
# manquant (voir _secret_persiste). Absent/dev en local : comportement d'origine.
_EST_PROD = os.environ.get("TATRAME_ENV", "dev").strip().lower() == "prod"


def _secret_persiste(cle_env, nb_hex):
    """Valeur secrète lue de .env, générée et PERSISTÉE au premier démarrage sinon."""
    val = os.environ.get(cle_env)
    if val:
        return val
    # En conteneur, le système de fichiers est ÉPHÉMÈRE : générer + écrire dans .env
    # redonnerait un secret DIFFÉRENT à chaque redéploiement (toutes les sessions
    # déconnectées, signatures cassées). En prod on exige donc le secret via
    # l'environnement (variables Coolify) et on échoue clairement s'il manque — plutôt
    # que d'en fabriquer un silencieusement voué à changer au prochain déploiement.
    if _EST_PROD:
        raise RuntimeError(
            f"{cle_env} absent de l'environnement alors que TATRAME_ENV=prod. "
            f"Définir cette variable dans Coolify (ne pas compter sur .env en conteneur)."
        )
    val = secrets.token_hex(nb_hex)
    chemin = RACINE / ".env"
    try:
        with open(chemin, "a", encoding="utf-8") as f:
            f.write(f"\n{cle_env}={val}\n")
    except OSError:
        pass                              # tant pis pour la persistance ; reste utilisable ce run-ci
    os.environ[cle_env] = val
    return val


def _reecrire_env(cle, valeur):
    """Remplace (ou ajoute) une clé dans .env en RÉÉCRIVANT le fichier — contrairement à
    _secret_persiste qui se contente d'ajouter en fin de fichier (donc de ne rien faire
    si la clé existe déjà, même avec une valeur à écarter). Nécessaire pour remplacer un
    mot de passe admin trivial laissé par erreur (ex. "merci" au clavier) : il faut
    ÉCARTER l'ancienne valeur, pas seulement compléter une clé absente."""
    chemin = RACINE / ".env"
    lignes, trouve = [], False
    try:
        if chemin.exists():
            for ligne in chemin.read_text(encoding="utf-8").splitlines():
                if ligne.strip().startswith(f"{cle}="):
                    if not trouve:
                        lignes.append(f"{cle}={valeur}")
                        trouve = True
                    continue                 # dédup : toute autre occurrence de la clé disparaît
                lignes.append(ligne)
        if not trouve:
            lignes.append(f"{cle}={valeur}")
        chemin.write_text("\n".join(lignes) + "\n", encoding="utf-8")
    except OSError:
        pass                                  # tant pis pour la persistance ; reste utilisable ce run-ci
    os.environ[cle] = valeur


SECRET_KEY = _secret_persiste("SECRET_KEY", 32)
# Mot de passe ADMIN (réinitialisation des comptes des testeurs) — généré au premier
# démarrage si absent, mais Martin peut le CHOISIR lui-même à tout moment depuis
# /admin/commentaires (voir /admin/mot-de-passe) : jamais réécrasé automatiquement une
# fois qu'il l'a changé (une auto-correction ici entrerait en conflit avec son choix).
ADMIN_PASSWORD = _secret_persiste("ADMIN_PASSWORD", 4)

# Le compte d'administration : Martin y accède depuis l'app (une fois connecté
# à SON compte), sans retaper le mot de passe admin. Celui-ci reste un REPLI
# (autre appareil, session non connectée). Voir _est_admin().
COMPTE_ADMIN = "martin-boucher"

# Code d'invitation de la bêta FERMÉE : un secret PARTAGÉ que les proches invités saisissent
# pour créer leur compte (voir api_creer_profil). Volontairement simple — pour <20 personnes,
# un code partagé, révocable en changeant la variable, suffit ; des codes uniques par personne
# seraient l'étape suivante si le besoin apparaît. En prod on l'EXIGE (comme SECRET_KEY) ;
# en dev, absent = pas de porte (confort local).
CODE_INVITATION = os.environ.get("CODE_INVITATION")
if _EST_PROD and not CODE_INVITATION:
    raise RuntimeError(
        "CODE_INVITATION absent de l'environnement alors que TATRAME_ENV=prod. "
        "Définir cette variable dans Coolify (contrôle d'accès de la bêta fermée)."
    )

# Phase « entre amis » (décision de Martin, 2026-08-21) : les personnes qui utilisent
# Ta Trame sont encore des proches invités individuellement, pas des inconnus du grand
# public. Le premier mot de passe saisi pour un profil qui n'en a pas encore devient le
# sien (voir /api/connexion) — sans ça, chaque proche attend que Martin lui pose un mot
# de passe à la main. À repasser à False avant une diffusion plus large (un nom deviné
# pourrait alors réclamer un profil existant avant son propriétaire).
PHASE_AMIS = True

# ⚠️⚠️⚠️ TEMPORAIRE — MODE TEST DEMANDÉ PAR MARTIN (2026-08-22) ⚠️⚠️⚠️
# Le compte martin-boucher voit et peut ouvrir TOUS les thèmes existants, comme s'il
# les avait tous créés comme thèmes secondaires — pour tester Relations/Explorer/etc.
# sans avoir à se connecter séparément à chaque compte de la famille.
#
# Volontairement PAS implémenté en posant "proprietaire": "martin-boucher" sur les
# vrais profils des autres personnes : ça aurait cassé LEUR connexion indépendante
# (un thème secondaire n'est jamais connectable par son propre nom, voir
# /api/connexion) et exposé leurs profils à une suppression en cascade si le compte
# martin-boucher était supprimé un jour. Ce drapeau est une vue élargie de LA
# SESSION de Martin uniquement — aucun fichier profil n'est modifié, aucun autre
# compte n'est affecté.
#
# 🔴 À REPASSER À False avant une mise en ligne ou une diffusion plus large — sinon
# n'importe qui se connectant comme martin-boucher verrait les données de naissance
# de toute la famille. Un rappel s'affiche aussi dans le terminal au démarrage.
DEV_MARTIN_VOIT_TOUS_LES_THEMES = True

app.secret_key = SECRET_KEY
# Session = juste « quels profils ce navigateur a déverrouillés », rien de sensible
# dedans ; longue durée (365 j) pour ne pas redemander le mot de passe à chaque
# visite — indispensable au confort PWA (usage quotiden, écran d'accueil).
app.config["PERMANENT_SESSION_LIFETIME"] = 60 * 60 * 24 * 365

if not _EST_PROD:
    # En local, cookie à NOM PROPRE (2026-10-16) : les navigateurs ne distinguent pas les ports,
    # et sur 127.0.0.1 toutes les apps Flask au nom par défaut « session » s'écrasent
    # mutuellement (vécu : se connecter ici déconnectait Manto en pleine génération, et
    # inversement). En prod le domaine est propre : nom inchangé, aucune session perdue.
    app.config["SESSION_COOKIE_NAME"] = "tatrame_session"

if _EST_PROD:
    # Derrière le reverse proxy de Coolify (Traefik) qui termine le TLS : sans ça Flask
    # se croit en http (il ne voit que le trafic interne du proxy) et n'enverrait pas les
    # cookies marqués Secure. ProxyFix lui fait respecter X-Forwarded-Proto/Host.
    from werkzeug.middleware.proxy_fix import ProxyFix
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)
    app.config.update(
        SESSION_COOKIE_SECURE=True,     # cookie de session jamais transmis en clair (http)
        SESSION_COOKIE_HTTPONLY=True,   # hors de portée du JS (défaut Flask, explicité)
        SESSION_COOKIE_SAMESITE="Lax",  # limite l'envoi cross-site (protection CSRF de base)
    )

# ------------------------------------------------------- notifications push

VAPID_PRIVATE_KEY_PATH = RACINE / "data" / "vapid" / "private_key.pem"
# ⚠️ Placeholder — à remplacer par un vrai contact avant une mise en ligne
# réelle. Les claims VAPID exigent une adresse (mailto:) ou une URL (https:)
# permettant de joindre l'exploitant en cas d'abus signalé par un fournisseur
# push ; ce n'est pas un secret, juste un point de contact.
VAPID_CLAIMS = {"sub": "mailto:contact@example.com"}


def _vapid():
    """L'instance Vapid, ou None si les clés n'ont pas encore été générées
    (`scripts/generer_cles_vapid.py`) — les rappels restent indisponibles
    sans faire tomber le reste de l'app."""
    if not VAPID_PRIVATE_KEY_PATH.exists():
        return None
    return Vapid.from_file(str(VAPID_PRIVATE_KEY_PATH))


def _cle_publique_navigateur(v):
    """La clé publique VAPID au format attendu par `PushManager.subscribe`
    côté navigateur : le point EC brut non compressé (65 octets), encodé en
    base64 URL-safe sans padding. Différent du PEM que lit `pywebpush`."""
    brute = v.public_key.public_bytes(Encoding.X962, PublicFormat.UncompressedPoint)
    return base64.urlsafe_b64encode(brute).rstrip(b"=").decode()


# ------------------------------------------------------------- profils

def _chemin(profil_id):
    sur = "".join(c for c in profil_id if c.isalnum() or c in "-_")
    if not sur:
        raise ValueError("identifiant de profil invalide")
    return PROFILS / f"{sur}.json"


def _ecrire(chemin, donnees):
    """Écriture atomique : tmp + replace. Un profil ne se corrompt pas."""
    tmp = chemin.with_suffix(".tmp")
    tmp.write_text(json.dumps(donnees, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(chemin)


@app.after_request
def _pas_de_cache(reponse):
    # La page elle-même (le JS/CSS est inline dedans) est servie en `no-cache` :
    # revalidée par ETag à chaque visite — inchangée, elle ne renvoie que 304
    # (corps vide) au lieu des 254 Ko complets ; modifiée, elle s'impose
    # immédiatement. C'est le même contrat que /sw.js : le navigateur ne peut
    # JAMAIS ignorer une mise à jour silencieusement, mais une visite identique
    # ne coûte plus qu'un aller-retour de quelques octets. (L'ancien
    # `no-store` forçait le re-téléchargement complet à chaque ouverture —
    # ruineux sur une liaison transatlantique.)
    if request.path == "/" or request.path == "/album":
        reponse.headers["Cache-Control"] = "no-cache"
    # /sw.js : servi via send_static_file (app.py::service_worker), donc
    # caché par défaut plusieurs heures comme n'importe quel fichier statique.
    # C'est le piège précis vécu par Martin (2026-08-27, « sur mon iPhone, ça
    # ne change rien, même sur Safari ») : le NAVIGATEUR garde sa copie locale
    # du fichier du service worker lui-même, et ne revérifie même pas auprès
    # du serveur avant l'expiration du cache — un ancien service worker
    # (d'une itération antérieure) peut alors rester actif indéfiniment,
    # invisible, et contrôler CHAQUE visite de l'origine (PWA et Safari
    # normal, la portée d'un SW n'est pas limitée au mode standalone).
    # `no-cache` (pas `no-store`) est la pratique standard pour un fichier de
    # service worker : le navigateur revalide via ETag à CHAQUE requête,
    # sans re-télécharger si rien n'a changé — mais il ne peut plus jamais
    # ignorer silencieusement une mise à jour.
    if request.path == "/sw.js":
        reponse.headers["Cache-Control"] = "no-cache"
    return reponse


@app.after_request
def _accorder_genre(reponse):
    """Accord en genre du corpus (moteur/accord.py) — UN seul point de sortie.

    Toute réponse JSON de l'API passe ici : les repères `{masc|fém[|neutre]}`
    prennent le genre du profil de l'URL (`profil_id`), et `{b:…}` celui de la
    personne B des relations. Sans profil (lexique, corpus…), genre « x » : un
    repère n'arrive JAMAIS brut au navigateur. Enregistré après Compress(app),
    donc exécuté AVANT la compression (Flask déroule les after_request à
    l'envers). Le bundle passe ici une seule fois, en entier.
    """
    if (not request.path.startswith("/api/") or reponse.direct_passthrough
            or reponse.mimetype != "application/json"):
        return reponse
    corps = reponse.get_data()
    if b"|" not in corps:          # aucun repère possible : rien à faire
        return reponse
    va = request.view_args or {}
    genre = genre_b = "x"
    try:
        if va.get("profil_id"):
            genre = (_charger(va["profil_id"]) or {}).get("genre") or "x"
        if va.get("b_genre") in ("profil", "contact") and va.get("b_id"):
            genre_b = (_charger_entite(va["b_genre"], va["b_id"]) or {}).get("genre") or "x"
    except Exception:
        pass
    donnees = json.loads(corps)
    rendu = ACCORD.accorder_tout(donnees, genre, genre_b)
    if rendu != donnees:
        reponse.set_data(json.dumps(rendu, ensure_ascii=False))
    return reponse


# ------------------------------------------------ verrou serveur (comptes)
#
# Une seule porte pour tout l'app : avant CHAQUE requête, si l'URL parle d'un
# profil (ou d'un contact, qui est une identité de naissance aussi), on exige
# qu'il soit déverrouillé dans la session de CE navigateur. Un seul point de
# contrôle = aucune route oubliée — la route nouvelle héritera du verrou
# automatiquement (elle porte <profil_id> dans son URL).

_ROUTES_PROTOGEES = re.compile(
    r"^/api/(profil|portrait|jour|journal|explorer|ciel|apercu|relations|notifications|bundle)"
)

# Routes de gestion du compte : elles portent <profil_id> mais gèrent JUSTE le
# mot de passe — les verrouiller serait circulaire (changer son mot de passe
# exige d'être déverrouillé… sauf qu'on l'exige aussi pour se déverrouiller).
# Leur propre garde vérifie ce qu'il faut (session, ou mot de passe admin).
_ROUTES_COMPTE = re.compile(r"^/api/profil/[^/]+/(mot-de-passe|reinitialiser-mdp|activer)$")


def _proprietaire_de(pid):
    """Le COMPTE propriétaire d'un profil : lui-même s'il est racine (créé en
    premier, connectable par nom + mot de passe), sinon le compte qui l'a créé
    en second (thème secondaire — « le thème de ma fille », jamais connectable
    séparément, voir champ « proprietaire » posé par api_creer_profil)."""
    d = _charger(pid)
    if not d:
        return None
    return d.get("proprietaire") or pid


def _deverrouille(pid):
    """`session['deverrouilles']` ne contient QUE des comptes racines (jamais
    l'id d'un thème secondaire) — un thème secondaire est déverrouillé dès que
    le compte qui l'a créé l'est, sans jamais figurer lui-même dans la liste.

    ⚠️ TEMPORAIRE (voir DEV_MARTIN_VOIT_TOUS_LES_THEMES) : sur CET appareil
    uniquement, une fois connecté comme martin-boucher, tout profil se
    déverrouille — pour tester sans se reconnecter à chaque compte."""
    dv = session.get("deverrouilles") or []
    if DEV_MARTIN_VOIT_TOUS_LES_THEMES and "martin-boucher" in dv:
        return True
    return _proprietaire_de(pid) in dv


def _deverrouille_pour(pid):
    """Marque ce profil comme déverrouillé POUR CET APPAREIL (session longue durée)."""
    dv = set(session.get("deverrouilles") or [])
    dv.add(pid)
    session["deverrouilles"] = list(dv)
    session.permanent = True


@app.before_request
def _verrou_profils():
    if request.path == "/" or not request.path.startswith("/api/"):
        return None                      # page, service worker, santé : libres
    if _ROUTES_COMPTE.match(request.path):
        return None                      # gestion du mot de passe : garde propre à chaque route
    m = _ROUTES_PROTOGEES.match(request.path)
    if not m:
        return None                      # lieux, lexique, conventions… : données publiques
    # L'id cherché : dernier segment OU celui qui précède un segment non-id
    # (<profil_id>, <profil_id>/<domaine>, <profil_id>/<b_genre>/<b_id>…).
    segments = request.path.strip("/").split("/")
    pid = None
    for i, s in enumerate(segments):
        if s in ("portrait", "jour", "ciel", "apercu", "bundle") and i + 1 < len(segments):
            pid = segments[i + 1]
            break
        # notifications/cle-publique n'a pas de profil (route globale, comme
        # explorer/domaines) — sans cette exclusion, "cle-publique" était pris
        # pour un id de profil, jamais déverrouillé, et la route restait
        # bloquée en 401 pour TOUT LE MONDE (bug vécu : abonnement push
        # impossible, « la connexion a échoué » côté client).
        if s in ("profil", "relations", "notifications") and i + 1 < len(segments) \
                and not (s == "notifications" and segments[i + 1] == "cle-publique"):
            pid = segments[i + 1]
            break
        if s == "explorer" and i + 1 < len(segments) and segments[i + 1] != "domaines":
            pid = segments[i + 1]
            break
        # Le journal a longtemps manqué ici : sans profil trouvé, le verrou
        # laissait passer, et les notes s'ouvraient sans mot de passe
        # (corrigé le 2026-12-28, voir tests/test_verrou_profils.py).
        if s == "journal" and i + 1 < len(segments):
            pid = segments[i + 1]
            if _charger(pid) is None:
                # Les routes du journal ne vérifient pas que le profil existe :
                # un carnet resté après la suppression du profil reste fermé.
                return jsonify({"erreur": "Profil inconnu."}), 404
            break
    if pid is None or _charger(pid) is None:
        return None                      # profil inconnu : la route répondra 404
    if _deverrouille(pid):
        return None
    return jsonify({"erreur": "verrouille", "a_mdp": auth.a_mdp(PROFILS, pid)}), 401


@app.get("/")
def accueil():
    # L'onglet Tarot charge l'app sœur dans une iframe. Son adresse change selon
    # l'environnement : locale (port 5089) ou déployée (ex. https://tarot.tatrame.ca).
    # Une seule variable à poser dans Coolify : TAROT_URL.
    tarot_url = os.environ.get("TAROT_URL", "").strip()
    if not tarot_url and _EST_PROD:
        tarot_url = "/tarot/"     # même origine, monté par wsgi.py
    return render_template("index.html", tarot_url=tarot_url)


@app.get("/album")
def album_cartes():
    """L'album visuel des cartes (majeures + familles), lu à la source.

    Rien n'est figé : les images sont cherchées sur disque et les textes lus
    dans le corpus à CHAQUE visite — une carte ajoutée apparaît seule.

    ``admin`` décide seulement si l'écran propose le mode édition ; la vraie
    garde est côté écriture (api_album_enregistrer), pas ici.
    """
    return render_template("album.html", album=ALBUM.construire_album(),
                           admin=_session_est_admin())


@app.post("/api/album/enregistrer")
def api_album_enregistrer():
    """Écrit dans le corpus les textes modifiés depuis l'album.

    C'est la SEULE route de l'app qui modifie le corpus — tout le reste lit.
    Trois garde-fous, dans cet ordre :
      1. session admin (l'album se consulte, mais ne s'écrit pas) ;
      2. ``album.appliquer`` résout TOUTES les cibles avant d'écrire : une clé
         inconnue arrête le lot entier (jamais de demi-écriture) ;
      3. sauvegarde horodatée de chaque fichier touché, avant écriture.
    Ensuite le corpus est RELU : le Jour, les portraits, les rappels et le
    bundle parleront des nouveaux textes dès le prochain appel, sans redémarrer.
    """
    if not _session_est_admin():
        return jsonify({"erreur": "non-admin"}), 403
    body = request.get_json(silent=True) or {}
    modifications = body.get("modifications")
    if not isinstance(modifications, list) or not modifications:
        return jsonify({"erreur": "aucune modification reçue"}), 400
    try:
        rapport = ALBUM.appliquer(modifications)
    except ValueError as e:
        return jsonify({"erreur": str(e)}), 400
    except (OSError, json.JSONDecodeError) as e:
        return jsonify({"erreur": "écriture impossible : %s" % e}), 500

    corpus.recharger()
    # Les mémoïsations portent du texte déjà lu dans l'ancien corpus : on les
    # jette, elles se recalculent seules au prochain appel.
    _MEMO_JOURS.clear()
    _MEMO_CIEL.clear()
    return jsonify({"ok": True, "rapport": rapport})


@app.get("/api/lieux")
def api_lieux():
    q = (request.args.get("q") or "").strip()
    if len(q) < 2:
        return jsonify([])
    return jsonify([
        {"id": l["geonameid"], "nom": l["nom"], "pays": l["pays"],
         "admin1": l["admin1"], "lat": l["lat"], "lon": l["lon"],
         "fuseau": l["fuseau"], "population": l["population"]}
        for l in lieux.chercher(q, limite=8)
    ])


_GENRES = ("f", "m", "x")  # x = préfère ne pas préciser / non binaire


def _valider_genre(d):
    """Le genre, TOUJOURS facultatif. 'x' (non précisé) est un choix respecté,
    pas une erreur — le corpus reste gender-safe (verbes, pas d'accord) tant
    qu'un des deux genres d'un couple est 'x' ou manquant."""
    g = d.get("genre") or "x"
    if g not in _GENRES:
        raise ValueError("Genre invalide.")
    return g


def _construire(d):
    """Valide une saisie et en fait un profil. Lève ValueError si c'est faux.

    La validation vit ici, pas dans le navigateur : un profil mal formé
    donnerait un thème faux plutôt qu'une erreur — le pire des deux mondes.

    L'heure et le lieu de naissance sont FACULTATIFS — même patron que les
    contacts (voir _construire_contact) : sans eux, le profil se crée quand
    même, marqué "complet": False. Ta Trame ne devine jamais une heure ou un
    lieu ; la lecture se limite alors honnêtement aux nombres, aux cartes et
    à l'astrologie chinoise (calculables sur la date seule) plutôt que
    d'inventer un thème faux.
    """
    noms = [p.strip() for p in d.get("prenoms_nom", []) if p.strip()]
    if len(noms) < 2:
        raise ValueError("Il faut au moins un prénom et un nom.")

    an, mo, jo = int(d["annee"]), int(d["mois"]), int(d["jour"])
    try:
        dt.date(an, mo, jo)
    except ValueError:
        raise ValueError(f"Le {jo}/{mo}/{an} n'existe pas au calendrier.")
    if not 1800 <= an <= 2100:
        raise ValueError("L'année doit être comprise entre 1800 et 2100.")

    genre = _valider_genre(d)

    naissance = {"annee": an, "mois": mo, "jour": jo}
    complet = False
    if d.get("lieu_id"):
        lieu = lieux.par_id(int(d["lieu_id"]))
        if not lieu:
            raise ValueError("Ce lieu n'existe pas dans la base.")
        h, mi = int(d.get("heure", 0)), int(d.get("minute", 0))
        if not (0 <= h <= 23 and 0 <= mi <= 59):
            raise ValueError("L'heure doit être entre 00:00 et 23:59.")
        naissance.update({
            "heure": h, "minute": mi,
            "lieu": lieu["nom"], "lieu_id": lieu["geonameid"],
            "pays": lieu["pays"], "admin1": lieu["admin1"],
            "lat": lieu["lat"], "lon": lieu["lon"], "fuseau": lieu["fuseau"],
        })
        complet = True

    return {
        "id": d["id"],
        "nom_affiche": d.get("nom_affiche") or " ".join(noms),
        "prenoms_nom": noms,
        "genre": genre,
        "naissance": naissance,
        "complet": complet,
        "fold": int(d.get("fold", 0)),
    }


@app.post("/api/profil")
def api_creer_profil():
    # Déjà connecté sur cet appareil ? Le nouveau thème est SECONDAIRE — rattaché
    # à ce compte (« le thème de ma fille »), jamais lui-même un compte connectable
    # (voir _deverrouille/_proprietaire_de). Personne d'autre que Martin, décision
    # explicite : « je ne veux pas que chaque thème créé crée un nouveau compte ».
    # Ce rattachement n'est plus silencieux côté client : le formulaire exige une
    # confirmation avant le POST (voir câblerFormulaire dans index.html — piège
    # vécu trois fois par Martin en novembre 2026, compte admin enfermé chez les
    # autres).
    compte_actuel = (session.get("deverrouilles") or [None])[-1]
    # Bêta fermée : créer un COMPTE racine (le 1er profil de ce navigateur) exige le code
    # d'invitation partagé. Un thème secondaire (compte déjà connecté sur cet appareil) n'en
    # a pas besoin. Vérifié AVANT toute écriture ; porte active seulement si un code est
    # configuré (aucun en dev local). compare_digest : pas de fuite par temps de réponse.
    if not compte_actuel and CODE_INVITATION:
        corps = request.get_json(force=True, silent=True) or {}
        fourni = (corps.get("code_invitation") or "").strip()
        if not secrets.compare_digest(fourni, CODE_INVITATION):
            return jsonify({"erreur": "Code d'invitation invalide."}), 403
    try:
        d = request.get_json(force=True)
        # Anti-collision publique : deux « Martin Boucher » doivent coexister sur
        # tatrame.com (avant, l'id était fabriqué par le navigateur — le second
        # écrasait le premier). L'id reste lisible : slug du nom, ou slug + suffixe
        # court si déjà pris (pattern Manto). La connexion, elle, essaie TOUS les
        # candidats du slug (voir /api/connexion) — jamais un profil secondaire.
        base = auth.slug(" ".join(d.get("prenoms_nom") or [])) or "profil"
        d["id"] = base if not _chemin(base).exists() else f"{base}-{secrets.token_hex(3)}"
        profil = _construire(d)
    except (ValueError, KeyError, TypeError) as e:
        return jsonify({"erreur": str(e) or "Saisie incomplète."}), 400
    if compte_actuel:
        profil["proprietaire"] = compte_actuel
    _ecrire(_chemin(profil["id"]), profil)
    if not compte_actuel:
        # Premier profil de ce navigateur : DEVIENT le compte (racine, connectable
        # par nom + mot de passe — voir vueChoisirMotDePasse côté client).
        _deverrouille_pour(profil["id"])
    return jsonify({"ok": True, "profil": profil})


@app.put("/api/profil/<profil_id>")
def api_modifier_profil(profil_id):
    """Modifier un profil existant. L'oubli qui bloquait l'usage.

    L'identifiant ne change pas, même si le nom change : il sert de clé de
    fichier, et le renommer casserait le profil courant du navigateur.
    """
    existant = _charger(profil_id)
    if not existant:
        return jsonify({"erreur": "Profil inconnu."}), 404
    d = {**request.get_json(force=True), "id": profil_id}
    try:
        profil = _construire(d)
    except (ValueError, KeyError, TypeError) as e:
        return jsonify({"erreur": str(e) or "Saisie incomplète."}), 400
    # _construire ne connaît pas la propriété (compte racine vs thème secondaire) —
    # elle ne se décide qu'à la création, jamais au fil d'une édition.
    if existant.get("proprietaire"):
        profil["proprietaire"] = existant["proprietaire"]
    _ecrire(_chemin(profil_id), profil)
    return jsonify({"ok": True, "profil": profil})


@app.delete("/api/profil/<profil_id>")
def api_supprimer_profil(profil_id):
    chemin = _chemin(profil_id)
    if not chemin.exists():
        return jsonify({"erreur": "Profil inconnu."}), 404
    # Supprimer un COMPTE (racine) emporte tous ses thèmes secondaires — sinon
    # ils restent orphelins sur le disque, invisibles pour toujours (leur
    # « proprietaire » ne réapparaîtra plus jamais dans une session). Un thème
    # secondaire, lui, n'a jamais d'enfant : rien à cascader en le supprimant.
    for p in PROFILS.glob("*.json"):
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        if d.get("proprietaire") == profil_id:
            p.unlink()
    chemin.unlink()
    # Le compte disparaît avec le profil : on le retire aussi des déverrouillés
    # de la session (sinon le sélecteur liste un fantôme au prochain chargement).
    dv = set(session.get("deverrouilles") or [])
    dv.discard(profil_id)
    session["deverrouilles"] = list(dv)
    return jsonify({"ok": True})


def _charger(profil_id):
    chemin = _chemin(profil_id)
    if not chemin.exists():
        return None
    return json.loads(chemin.read_text(encoding="utf-8"))


@app.get("/api/profil/<profil_id>")
def api_lire_profil(profil_id):
    profil = _charger(profil_id)
    if not profil:
        return jsonify({"erreur": "Profil inconnu."}), 404

    # Les premiers profils ont été écrits sans identifiant de lieu : sans lui,
    # le formulaire de modification n'a rien à renvoyer et le profil devient
    # immodifiable — le blocage même qu'on lève. On le retrouve par les
    # coordonnées, qui, elles, ont toujours été enregistrées.
    n = profil["naissance"]
    if not n.get("lieu_id") and n.get("lat") is not None:
        trouve = lieux.par_coordonnees(n["lat"], n["lon"])
        if trouve:
            n["lieu_id"] = trouve["geonameid"]
    return jsonify(profil)


@app.get("/api/profils")
def api_profils():
    """UNIQUEMENT les profils déverrouillés dans la session de CE navigateur.

    Avant la mise en ligne, cette route listait tous les profils de tout le
    monde — acceptable sur un Mac familial, impensable sur tatrame.com (des
    données de naissance complètes, publiques). La connexion se fait désormais
    par SAISIE DU NOM (voir /api/connexion), jamais via une liste.
    """
    deverrouilles = set(session.get("deverrouilles") or [])
    # ⚠️ TEMPORAIRE (voir DEV_MARTIN_VOIT_TOUS_LES_THEMES) : martin-boucher voit
    # TOUS les thèmes existants, pas seulement les siens, pour tester sans se
    # reconnecter à chaque compte. Aucun fichier profil n'est modifié pour ça.
    voit_tout = DEV_MARTIN_VOIT_TOUS_LES_THEMES and "martin-boucher" in deverrouilles
    out = []
    # Le compte lui-même (racine) ET tous les thèmes secondaires qu'il a créés
    # (proprietaire == ce compte) — un thème secondaire n'est jamais lui-même
    # dans `deverrouilles`, il hérite du déverrouillage de son propriétaire.
    for p in sorted(PROFILS.glob("*.json")):
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue                       # un profil corrompu n'empêche pas les autres
        proprio = d.get("proprietaire") or d["id"]
        if not voit_tout and proprio not in deverrouilles:
            continue
        n = d["naissance"]
        out.append({
            "id": d["id"],
            "nom_affiche": d.get("nom_affiche") or " ".join(d["prenoms_nom"]),
            "naissance": f"{n['jour']:02d}/{n['mois']:02d}/{n['annee']}",
            "lieu": n.get("lieu", ""),
            "complet": bool(d.get("complet")),
            "secondaire": bool(d.get("proprietaire")),
            # la RACINE du compte (elle-même pour un compte racine, le compte
            # propriétaire pour un thème) — sert au client à exiger le mot de
            # passe quand on change de compte (voir vueProfils).
            "proprietaire": proprio,
            # le compte racine a-t-il déjà un mot de passe ? (utile à l'écran
            # « changer de compte » pour prévenir qu'un premier mot de passe
            # serait créé, pas vérifié)
            "a_mdp": auth.a_mdp(PROFILS, proprio),
        })
    return jsonify(out)


# ------------------------------------------------------- connexion (comptes)

@app.post("/api/connexion")
def api_connexion():
    """{nom, mot_de_passe} — connecte un profil, ou l'ACTIVE au passage s'il n'a pas
    encore de mot de passe (premier accès).

    Le nom saisi est résolu en slug (« Martin Boucher » → martin-boucher), puis
    on essaie CHAQUE candidat de ce slug (base et suffixés — les homonymes).

    Phase actuelle (PHASE_AMIS=True, décision de Martin) : les utilisateurs de
    Ta Trame sont encore des proches invités individuellement — comme Manto,
    le premier mot de passe saisi pour un profil qui n'en a pas encore devient
    le sien, sans intervention admin. C'est un compromis EXPLICITE : ça permet
    à chacun de créer son mot de passe seul, mais un inconnu qui devine un nom
    pourrait réclamer ce profil avant son propriétaire. À revoir avant une
    diffusion plus large (voir PHASE_AMIS plus haut, et /api/profil/<id>/activer,
    conservé pour la suite : poser un mot de passe SANS passer par un essai de
    connexion, réservé à l'admin).
    """
    body = request.get_json(silent=True) or {}
    nom = (body.get("nom") or "").strip()
    mdp = body.get("mot_de_passe") or ""
    if not nom or not mdp:
        return jsonify({"erreur": "Nom et mot de passe requis."}), 400

    base = auth.slug(nom)
    if auth.bloque(base):
        mn = max(1, auth.seconde_restante(base) // 60)
        return jsonify({"erreur": f"Trop d'essais pour le moment. Réessaie dans {mn} minute{'s' * (mn > 1)}."}), 429
    # Seuls les comptes RACINES (sans « proprietaire ») sont connectables par nom —
    # un thème secondaire créé par quelqu'un d'autre ne doit jamais se connecter lui-même.
    candidats = [pid for pid in [base] + [p.stem for p in PROFILS.glob(f"{base}-*.json")]
                 if not (_charger(pid) or {}).get("proprietaire")]
    for pid in candidats:
        if auth.a_mdp(PROFILS, pid) and auth.verifier_mot_de_passe(PROFILS, pid, mdp):
            auth.reinitialiser_echecs(base)
            _deverrouille_pour(pid)
            return jsonify({"ok": True, "profil": pid})
    if PHASE_AMIS:
        # Aucun mot de passe posé : premier accès — le mot de passe saisi devient
        # celui du PREMIER candidat existant (s'il y en a un).
        premier = next((pid for pid in candidats if _chemin(pid).exists()), None)
        if premier and not auth.a_mdp(PROFILS, premier):
            if not auth.definir_mot_de_passe(PROFILS, premier, mdp):
                return jsonify({"erreur": "Le mot de passe ne peut pas être vide."}), 400
            auth.reinitialiser_echecs(base)
            _deverrouille_pour(premier)
            return jsonify({"ok": True, "profil": premier, "cree": True})
    auth.enregistrer_echec(base)
    return jsonify({"erreur": "Nom ou mot de passe incorrect."}), 401


@app.post("/api/profil/<profil_id>/activer")
def api_activer_profil(profil_id):
    """{mot_de_passe_admin, mot_de_passe} — réservé à Martin (ADMIN_PASSWORD) : pose le
    mot de passe INITIAL d'un profil créé avant les comptes (les 16 profils existants).
    Distinct de /reinitialiser-mdp (qui EFFACE) — celui-ci POSE, et refuse d'écraser un
    mot de passe déjà choisi par la personne (sinon Martin pourrait reprendre un compte
    déjà activé sans le vouloir)."""
    body = request.get_json(silent=True) or {}
    if body.get("mot_de_passe_admin") != ADMIN_PASSWORD:
        return jsonify({"erreur": "mot de passe administrateur incorrect"}), 403
    if (_charger(profil_id) or {}).get("proprietaire"):
        return jsonify({"erreur": "Un thème secondaire n'a pas de mot de passe."}), 400
    if auth.a_mdp(PROFILS, profil_id):
        return jsonify({"erreur": "Ce profil a déjà un mot de passe."}), 409
    mdp = body.get("mot_de_passe") or ""
    if not auth.definir_mot_de_passe(PROFILS, profil_id, mdp):
        return jsonify({"erreur": "introuvable ou mot de passe vide"}), 400
    return jsonify({"ok": True})


# --------------------------------------------------------------- journal

# L'app suggère souvent d'écrire (les « en action ») — un petit espace perso
# pour le faire, à côté. Zéro corpus, zéro calcul : juste une note horodatée,
# rangée à part du profil pour la même raison que les abonnements push (voir
# moteur/notifications.py) — une donnée opérationnelle, pas une donnée
# d'identité, écrasée sinon à chaque sauvegarde du profil.
MAX_JOURNAL_TEXTE = 8000
# Le message d'origine (d'où vient le crayon cliqué) : un instantané figé au
# moment de l'écriture, pas un lien vers la page — le contenu du jour change
# chaque jour, un lien casserait ; l'instantané, lui, reste lisible plus tard.
MAX_JOURNAL_SOURCE_NOM = 120
MAX_JOURNAL_SOURCE_TEXTE = 4000


# Un TIRAGE de tarot gardé (2026-11-17) : la note du journal porte, en plus de
# son texte, de quoi rouvrir la donne EXACTE (un tirage est déterministe : la
# graine rejoue les mêmes cartes). Rien d'autre que ces champs n'est conservé.
_TIRAGES_TAROT = {"jour", "question", "trois", "diamant", "neuf", "croix", "relation"}
_MOTIF_ID = re.compile(r"^[a-z0-9_]{1,40}$")


def _tirage_valide(t):
    """Le tirage nettoyé, ou None s'il n'est pas de la forme attendue."""
    if not isinstance(t, dict):
        return None
    try:
        out = {"v": 1}
        tid = t.get("tirage")
        if tid not in _TIRAGES_TAROT:
            return None
        out["tirage"] = tid
        mode = t.get("mode")
        if mode not in (0, 1, 3, 5, 10, 11):
            return None
        out["mode"] = mode
        graine = t.get("graine")
        if graine is not None:
            if not isinstance(graine, int) or isinstance(graine, bool) or not 0 <= graine < 2 ** 53:
                return None
            out["graine"] = graine
        for cle in ("croix", "grille", "question"):
            v = t.get(cle)
            if v is not None:
                if not isinstance(v, str) or not _MOTIF_ID.match(v):
                    return None
                out[cle] = v
        choix = t.get("choix")
        if choix is not None:
            ids = (choix or {}).get("ids")
            if not isinstance(ids, list) or not 1 <= len(ids) <= 25 \
                    or not all(isinstance(i, str) and _MOTIF_ID.match(i) for i in ids):
                return None
            derniere = choix.get("derniere")
            if derniere is not None and not (isinstance(derniere, str) and _MOTIF_ID.match(derniere)):
                return None
            out["choix"] = {"ids": ids, "derniere": derniere}
        if "graine" not in out and "choix" not in out:
            return None                    # sans graine ni sélection, rien à rejouer
        nb = t.get("nb", 0)
        if not isinstance(nb, int) or not 0 <= nb <= 10:
            return None
        out["nb"] = nb
        rev = t.get("revelees", [])
        if not isinstance(rev, list) or len(rev) > 10 \
                or not all(isinstance(i, int) and 0 <= i <= 9 for i in rev):
            return None
        out["revelees"] = rev
        vue = t.get("vue", "ensemble")
        out["vue"] = vue if vue in ("recit", "ensemble", "liens") else "ensemble"
        recit = t.get("recit", 0)
        out["recit"] = recit if isinstance(recit, int) and 0 <= recit <= 30 else 0
        return out
    except (AttributeError, TypeError):
        return None


def _chemin_journal(profil_id):
    sur = "".join(c for c in profil_id if c.isalnum() or c in "-_")
    if not sur:
        raise ValueError("identifiant de profil invalide")
    return JOURNAL / f"{sur}.json"


def _lire_journal(profil_id):
    chemin = _chemin_journal(profil_id)
    if not chemin.exists():
        return []
    return json.loads(chemin.read_text(encoding="utf-8"))


# Lire, changer, réécrire un carnet : un seul geste à la fois. Sans ce verrou,
# deux gestes simultanés (double toucher, deux appareils) se croisent et le
# second efface le premier. En mémoire : l'app tourne sur un seul worker (wsgi.py).
_VERROU_JOURNAL = threading.Lock()


# D'OÙ VIENNENT LES MOTS (2026-12-29) : une question de « Ce que tu peux
# travailler », emportée du portrait d'un astre. L'entrée garde ce repère, et le
# portrait retrouve ainsi les mots de la personne. Facultatif : une app d'hier
# n'en envoie pas, et le lit sans le voir.
#
# « L'accord de tes trois voix » fait de même, avec {accord, signes} : le lien
# (al, ab ou vb) et ses deux signes.
ORIGINE_VERS = ("avec_toi", "avec_les_autres")


def _origine_valide(brut):
    """{astre, signe, vers}, {accord, signes}, {avancer, signes} ou {outils: [trois signes]} si la question existe au corpus, sinon None."""
    if not isinstance(brut, dict):
        return None
    if "relation" in brut:                 # {relation: "contact:<id>", page}
        ou, page = brut["relation"], brut.get("page")
        genre, _, id_ = ou.partition(":") if isinstance(ou, str) else ("", "", "")
        if genre not in ("profil", "contact") or page not in ("essayer", "portrait", "maison-a", "maison-b",
                                                               "parent-lune", "parent-venus", "parent-mars") \
                or not id_.replace("-", "").replace("_", "").isalnum() or not _charger_entite(genre, id_):
            return None
        return {"relation": ou, "page": page}
    if "accord" in brut:
        lien, signes = brut["accord"], brut.get("signes")
        if not (isinstance(lien, str) and lien in synthese.ACCORDS and isinstance(signes, list)
                and len(signes) == 2 and all(isinstance(s, str) and s in A.SIGNES for s in signes)):
            return None
        return {"accord": lien, "signes": signes}
    if "avancer" in brut:                  # « Ce qui t'aide à avancer » : l'astre, puis les signes du Soleil et de cet astre
        astre, signes = brut["avancer"], brut.get("signes")
        if not (isinstance(astre, str) and astre in synthese.OUTILS and isinstance(signes, list)
                and len(signes) == 2 and all(isinstance(s, str) and s in A.SIGNES for s in signes)):
            return None
        return {"avancer": astre, "signes": signes}
    if "outils" in brut:                   # « Tes trois outils » : les signes de Mercure, Vénus, Mars
        signes = brut["outils"]
        if not (isinstance(signes, list) and len(signes) == 3
                and all(isinstance(s, str) and s in A.SIGNES for s in signes)):
            return None
        return {"outils": signes}
    astre, signe, vers = (brut.get(c) for c in ("astre", "signe", "vers"))
    if vers not in ORIGINE_VERS or not (isinstance(astre, str) and isinstance(signe, str)):
        return None
    signe = _plier_signe(signe)
    if not corpus.lire("a_travailler", "a_travailler", f"{astre}_{signe}"):
        return None
    return {"astre": astre, "signe": signe, "vers": vers}


@app.get("/api/journal/<profil_id>")
def api_journal(profil_id):
    """Les notes du profil, la plus récente d'abord."""
    entrees = _lire_journal(profil_id)
    return jsonify(sorted(entrees, key=lambda e: e["cree_le"], reverse=True))


@app.post("/api/journal/<profil_id>")
def api_journal_ajouter(profil_id):
    body = request.get_json(silent=True) or {}
    texte = (body.get("texte") or "").strip()
    tirage = None
    if body.get("tirage") is not None:
        tirage = _tirage_valide(body.get("tirage"))
        if tirage is None:
            return jsonify({"erreur": "Tirage invalide."}), 400
        # un tirage gardé sans note reste une entrée : le journal a besoin d'un texte
        texte = texte or "Tirage gardé."
    if not texte:
        return jsonify({"erreur": "La note ne peut pas être vide."}), 400
    if len(texte) > MAX_JOURNAL_TEXTE:
        return jsonify({"erreur": f"Trop long ({MAX_JOURNAL_TEXTE} caractères maximum)."}), 400
    entree = {
        "id": secrets.token_hex(6),
        "texte": texte,
        # Horodaté dans le fuseau de l'app (Québec), pas celui du serveur —
        # même raison que _date_demandee() : voir FUSEAU_APP plus haut.
        "cree_le": dt.datetime.now(TEMPS.fuseau(FUSEAU_APP)).isoformat(),
    }
    source_nom = (body.get("source_nom") or "").strip()[:MAX_JOURNAL_SOURCE_NOM]
    source_texte = (body.get("source_texte") or "").strip()[:MAX_JOURNAL_SOURCE_TEXTE]
    # Le message COMPLET d'où venait le crayon (le miroir au-dessus du geste) :
    # sans lui, la note rouverte ne montrait que l'action, pas ce qui la portait
    # (retour bêta, 2026-11-25). Rétroactif pour les notes d'avant : voir
    # completer_journal_retro().
    source_miroir = (body.get("source_miroir") or "").strip()[:MAX_JOURNAL_SOURCE_TEXTE]
    if source_nom and source_texte:
        entree["source_nom"] = source_nom
        entree["source_texte"] = source_texte
        if source_miroir:
            entree["source_miroir"] = source_miroir
    if tirage:
        entree["tirage"] = tirage
    if origine := _origine_valide(body.get("origine")):
        entree["origine"] = origine
    with _VERROU_JOURNAL:
        entrees = _lire_journal(profil_id)
        # La réponse à une page plus ancienne (moteur/relecture.py) garde son fil.
        if body.get("reponse_a") in [e["id"] for e in entrees]:
            entree["reponse_a"] = body["reponse_a"]
        entrees.append(entree)
        _ecrire(_chemin_journal(profil_id), entrees)
    return jsonify(entree)


@app.delete("/api/journal/<profil_id>/<entree_id>")
def api_journal_supprimer(profil_id, entree_id):
    with _VERROU_JOURNAL:
        entrees = _lire_journal(profil_id)
        restantes = [e for e in entrees if e["id"] != entree_id]
        if len(restantes) == len(entrees):
            return jsonify({"erreur": "introuvable"}), 404
        _ecrire(_chemin_journal(profil_id), restantes)
    return jsonify({"ok": True})


@app.get("/api/journal/<profil_id>/chemin")
def api_journal_chemin(profil_id):
    """La page ancienne qui revient ce mois-ci, s'il y en a une, et les nombres de chaque
    année écrite. `?date=` : le jour de l'appareil. Sous /api/journal/ : même verrou."""
    profil = _charger(profil_id)
    if not profil:
        return jsonify({"erreur": "profil inconnu"}), 404
    try:
        date = _date_demandee()
    except ValueError:
        return jsonify({"erreur": "Date invalide."}), 400
    n = profil.get("naissance") or {}
    naissance = (n["jour"], n["mois"]) if n.get("jour") and n.get("mois") else None
    entrees = _lire_journal(profil_id)
    return jsonify({"date": date.isoformat(), "pages": len(entrees),
                    "echo": RELECTURE.page_a_relire(entrees, date, naissance),
                    "annees": RELECTURE.annees(entrees, date, naissance)})


# S'EXERCER UN PEU (2026-12-30, moteur/exercices.py) : le geste d'une question, et le
# moment que la personne choisit pour l'essayer. Sous /api/journal/ : même verrou.
def _page_exercice(entree, date):
    """Ce que l'écran montre du geste en cours. Le geste gardé avec la page sert de recours."""
    t = EX.textes(corpus, entree["origine"]) or {"geste": entree["source_texte"], "pourquoi": "", "sources": ""}
    return {"entree": entree, "raconter": EX.a_raconter(entree, date), **t}


@app.get("/api/journal/<profil_id>/exercice")
def api_exercice(profil_id):
    """Le geste en cours, s'il y en a un, et celui d'une question (`?astre=&signe=&vers=`)."""
    try:
        date = _date_demandee()
    except ValueError:
        return jsonify({"erreur": "Date invalide."}), 400
    actuel = EX.en_cours(_lire_journal(profil_id))
    origine = _origine_valide({c: request.args.get(c) for c in ("astre", "signe", "vers")})
    return jsonify({"en_cours": actuel and _page_exercice(actuel, date),
                    "geste": origine and EX.textes(corpus, origine)})


@app.post("/api/journal/<profil_id>/exercice")
def api_exercice_choisir(profil_id):
    """Garder le moment choisi : {texte, origine: {astre, signe, vers}}."""
    corps = _corps_json()
    texte, erreur = _mots(corps, "texte")
    if erreur:
        return jsonify({"erreur": erreur}), 400
    origine = _origine_valide(corps.get("origine"))
    t = EX.textes(corpus, origine) if origine and "astre" in origine else None
    if not t:
        return jsonify({"erreur": "Ce geste n'existe pas."}), 400
    nom = (corps.get("source_nom") or "").strip()[:MAX_JOURNAL_SOURCE_NOM] if isinstance(corps.get("source_nom"), str) else ""
    maintenant = dt.datetime.now(TEMPS.fuseau(FUSEAU_APP))
    with _VERROU_JOURNAL:
        entrees = _lire_journal(profil_id)
        entree = EX.choisir(entrees, secrets.token_hex(6), texte, origine, nom or "T'y exercer un peu",
                            t["geste"], maintenant.isoformat())
        _ecrire(_chemin_journal(profil_id), entrees)
    return jsonify(_page_exercice(entree, maintenant.date()))


@app.post("/api/journal/<profil_id>/exercice/<entree_id>")
def api_exercice_suite(profil_id, entree_id):
    """Raconter comment c'était ({texte}), puis continuer ou s'arrêter là ({suite})."""
    corps = _corps_json()
    suite = corps.get("suite")
    texte, erreur = (None, None) if suite else _mots(corps, "texte")
    if suite not in (None, "continuer", "arreter") or erreur:
        return jsonify({"erreur": erreur or "Rien à garder."}), 400
    maintenant = dt.datetime.now(TEMPS.fuseau(FUSEAU_APP))
    with _VERROU_JOURNAL:
        entrees = _lire_journal(profil_id)
        entree = next((e for e in entrees if e["id"] == entree_id and e.get("exercice")), None)
        if entree is None:
            return jsonify({"erreur": "introuvable"}), 404
        entree["exercice"]["en_cours"] = suite != "arreter" and entree["exercice"]["en_cours"]
        entree["exercice"]["depuis"] = maintenant.isoformat()
        if texte and not any(e.get("reponse_a") == entree_id and e["texte"] == texte for e in entrees):   # double toucher
            # `retour` : ces mots parlent d'un geste, moteur/relecture.py ne les ramène pas seuls.
            entrees.append({"id": secrets.token_hex(6), "texte": texte, "cree_le": maintenant.isoformat(),
                            "reponse_a": entree_id, "retour": True})
        _ecrire(_chemin_journal(profil_id), entrees)
    return jsonify(_page_exercice(entree, maintenant.date()))


# « EST-CE QUE ÇA TE RESSEMBLE ? » (2026-12-30, moteur/ressemblance.py) : à part du
# journal, parce qu'un « oui » n'est pas une page écrite. Le fichier vit dans un
# sous-dossier de data/journal : c'est ce dossier qui est monté en volume persistant.
def _chemin_ressemble(profil_id):
    return JOURNAL / "ressemble" / _chemin_journal(profil_id).name


def _lire_ressemble(profil_id):
    chemin = _chemin_ressemble(profil_id)
    return json.loads(chemin.read_text(encoding="utf-8")) if chemin.exists() else {}


@app.get("/api/journal/<profil_id>/ressemble")
def api_ressemble(profil_id):
    """{"soleil_poissons": {reponse, phrases, mots}} : seulement ce que la personne a gardé."""
    return jsonify(_lire_ressemble(profil_id))


@app.put("/api/journal/<profil_id>/ressemble")
def api_ressemble_garder(profil_id):
    """{cle, et au moins un de : reponse, phrases, mots} : seuls les champs envoyés changent."""
    corps = _corps_json()
    cle = corps.get("cle")
    if not isinstance(cle, str) or not corpus.lire("astre_signe", cle):
        return jsonify({"erreur": "Cette page n'existe pas."}), 400
    try:
        champs = RES.changements(corps)
    except ValueError as e:
        return jsonify({"erreur": str(e)}), 400
    with _VERROU_JOURNAL:
        tout = _lire_ressemble(profil_id)
        page = RES.garder(tout, cle, champs)
        chemin = _chemin_ressemble(profil_id)
        chemin.parent.mkdir(exist_ok=True)
        _ecrire(chemin, tout)
    return jsonify(page)


# L'OBJECTIF que la personne s'écrit (2026-12-28) : une entrée du journal comme
# une autre — `texte` porte ses mots, donc l'app d'hier l'affiche déjà — avec en
# plus un champ `objectif` : {duree, periode, pas: [{texte, le}], bilan}.
# `periode` est le premier jour de la période (le lundi, le 1er du mois ou le 1er janvier).
# L'identifiant EST la période : deux objectifs pour la même période sont
# impossibles, et un double toucher réécrit la même entrée.
_DEBUT_PERIODE = {"semaine": OBJ.lundi_de, "mois": OBJ.premier_du_mois,
                  "annee": OBJ.premier_de_l_annee}
MAX_OBJECTIF_PAS = 60


def _mots(corps, cle):
    """(le texte nettoyé, ou None) et (le message d'erreur, ou None)."""
    v = corps.get(cle)
    v = v.strip() if isinstance(v, str) else ""
    if not v:
        return None, "Il manque tes mots."
    if len(v) > MAX_JOURNAL_TEXTE:
        return None, f"Trop long ({MAX_JOURNAL_TEXTE} caractères maximum)."
    return v, None


def _corps_json():
    corps = request.get_json(silent=True)
    return corps if isinstance(corps, dict) else {}


@app.get("/api/journal/<profil_id>/objectif/<duree>")
def api_objectif_page(profil_id, duree):
    """La page de la semaine, du mois ou de l'année : ses inspirations, l'objectif
    écrit, et celui à relire. Le mois rassemble aussi les objectifs de la semaine,
    et l'année ceux des mois.

    `?date=` : le jour de l'appareil, comme pour l'écriture. Sous /api/journal/
    parce que la page porte les mots de la personne : même verrou.
    """
    if duree not in _DEBUT_PERIODE:
        return jsonify({"erreur": "Cette durée n'existe pas."}), 404
    profil = _charger(profil_id)
    if not profil:
        return jsonify({"erreur": "profil inconnu"}), 404
    try:
        date = _date_demandee()
    except ValueError:
        return jsonify({"erreur": "Date invalide."}), 400
    ecrits = {d: {} for d in _DEBUT_PERIODE}
    for e in _lire_journal(profil_id):
        o = e.get("objectif") or {}
        if o.get("duree") in ecrits:
            ecrits[o["duree"]][o["periode"]] = e
    n = profil["naissance"]
    theme = _theme_pour(profil) if profil.get("complet") else None
    fuseau = TEMPS.fuseau(FUSEAU_APP)
    autre = corpus.lire("objectifs", "autre_chemin")
    if duree == "annee":
        premier, a_relire = OBJ.pages_de_l_annee(date, ecrits["annee"])
        return jsonify({
            "date": date.isoformat(),
            **OBJ.inspirations_de_l_annee(moteur.eph, corpus, premier, date,
                                          n["jour"], n["mois"], theme),
            "autre_chemin": {"contexte": autre["contexte"], "question": autre["question_annee"]},
            "entree": ecrits["annee"].get(premier.isoformat()), "a_relire": a_relire,
            "mois": [ecrits["mois"][k] for k in sorted(ecrits["mois"])],
        })
    if duree == "mois":
        premier, a_relire = OBJ.pages_du_mois(date, ecrits["mois"])
        return jsonify({
            "date": date.isoformat(),
            **OBJ.inspirations_du_mois(moteur.eph, corpus, premier, date,
                                       n["jour"], n["mois"], fuseau, theme),
            "autre_chemin": {"contexte": autre["contexte"], "question": autre["question_mois"]},
            "entree": ecrits["mois"].get(premier.isoformat()), "a_relire": a_relire,
            "semaines": [ecrits["semaine"][k] for k in sorted(ecrits["semaine"])],
        })
    lundi, a_relire = OBJ.pages_du_carnet(date, ecrits["semaine"])
    semaine = OBJ.inspirations(moteur.eph, corpus, lundi, n["jour"], n["mois"], fuseau, theme)
    return jsonify({
        "date": date.isoformat(), **semaine,
        "taille": OBJ.question_de_taille(corpus, semaine),
        "autre_chemin": {"contexte": autre["contexte"], "question": autre["question"]},
        "entree": ecrits["semaine"].get(lundi.isoformat()), "a_relire": a_relire,
    })


@app.put("/api/journal/<profil_id>/objectif/<duree>")
def api_objectif_ecrire(profil_id, duree):
    """Écrire l'objectif de la période, ou le changer.

    Le changer garde les mots notés en route, le bilan et la date d'origine.
    `date` : le jour de l'appareil (son fuseau n'est pas toujours celui du
    Québec). Une semaine d'avance est permise : on peut poursuivre son objectif
    dès le dimanche, dès le dernier jour du mois, ou dès le
    26 décembre pour l'année. Jamais le passé, au-delà du décalage horaire.
    """
    if duree not in _DEBUT_PERIODE:
        return jsonify({"erreur": "Cette durée n'existe pas."}), 404
    corps = _corps_json()
    texte, erreur = _mots(corps, "texte")
    if erreur:
        return jsonify({"erreur": erreur}), 400
    maintenant = dt.datetime.now(TEMPS.fuseau(FUSEAU_APP))
    try:
        date = dt.date.fromisoformat(corps.get("date") or maintenant.date().isoformat())
    except (TypeError, ValueError):
        return jsonify({"erreur": "Date invalide."}), 400
    if not -1 <= (date - maintenant.date()).days <= 7:
        return jsonify({"erreur": "Cette page n'est pas ouverte à l'écriture."}), 400
    periode = _DEBUT_PERIODE[duree](date).isoformat()
    ident = f"objectif-{duree}-{periode}"
    with _VERROU_JOURNAL:
        entrees = _lire_journal(profil_id)
        entree = next((e for e in entrees if e["id"] == ident), None)
        if entree is None:
            entree = {"id": ident, "texte": texte, "cree_le": maintenant.isoformat(),
                      "objectif": {"duree": duree, "periode": periode, "pas": [], "bilan": None}}
            entrees.append(entree)
        else:
            entree["texte"] = texte
        if origine := _origine_valide(corps.get("origine")):
            entree["origine"] = origine
        _ecrire(_chemin_journal(profil_id), entrees)
    return jsonify(entree)


@app.patch("/api/journal/<profil_id>/<entree_id>")
def api_objectif_completer(profil_id, entree_id):
    """Ajouter à un objectif : des mots notés en route (`pas`) ou le `bilan`.

    Un bilan se réécrit ; un mot noté s'ajoute aux autres. Les notes ordinaires
    et les tirages ne se modifient pas : ils sont l'instantané d'un moment.
    """
    corps = _corps_json()
    if corps.get("dort") is True:          # « Laisser dormir cette page » : toute page, jamais ses mots
        with _VERROU_JOURNAL:
            entrees = _lire_journal(profil_id)
            entree = next((e for e in entrees if e["id"] == entree_id), None)
            if entree is None:
                return jsonify({"erreur": "introuvable"}), 404
            entree.setdefault("dort", dt.datetime.now(TEMPS.fuseau(FUSEAU_APP)).isoformat())
            _ecrire(_chemin_journal(profil_id), entrees)
        return jsonify(entree)
    presents = [c for c in ("pas", "bilan") if c in corps]
    if len(presents) != 1:
        return jsonify({"erreur": "Rien à garder."}), 400
    quoi = presents[0]
    texte, erreur = _mots(corps, quoi)
    if erreur:
        return jsonify({"erreur": erreur}), 400
    mots = {"texte": texte, "le": dt.datetime.now(TEMPS.fuseau(FUSEAU_APP)).isoformat()}
    with _VERROU_JOURNAL:
        entrees = _lire_journal(profil_id)
        entree = next((e for e in entrees if e["id"] == entree_id and e.get("objectif")), None)
        if entree is None:
            return jsonify({"erreur": "introuvable"}), 404
        objectif = entree["objectif"]
        if quoi == "bilan":
            objectif["bilan"] = mots
        elif not objectif["pas"] or objectif["pas"][-1]["texte"] != texte:   # double toucher
            if len(objectif["pas"]) >= MAX_OBJECTIF_PAS:
                return jsonify({"erreur": "Cet objectif est plein. Continue dans ton journal."}), 400
            objectif["pas"].append(mots)
        _ecrire(_chemin_journal(profil_id), entrees)
    return jsonify(entree)


# --- Rattrapage rétroactif du journal -----------------------------------------
# Les notes prises AVANT le 2026-11-25 ne portent que le geste (la partie
# « En action ») dans source_texte : à la réouverture, on voyait l'action sans
# le message qui la portait. Le Jour est DÉTERMINISTE (même profil + même date
# = mêmes textes, c'est la thèse de l'app) : on recalcule donc la journée de la
# note et on regreffe le miroir du bloc retrouvé. Idempotent — une note déjà
# complète est ignorée, une journée introuvable (profil disparu, corpus changé)
# est laissée telle quelle, jamais « complétée » à côté.

# Le registre des gestes retirés (outils/registre_gestes.py) : quand un geste du
# corpus a été reformulé depuis août, les vieilles notes qui le portaient ne
# trouvent plus leur miroir nulle part dans le corpus actuel — ce registre garde
# la dernière paire (geste → miroir) connue de l'histoire du corpus. Versionné,
# donc dans l'image ; absent ou abîmé, le rattrapage continue sans lui.
try:
    _REGISTRE_GESTES_RETIRES = json.loads(
        (RACINE / "data" / "gestes_retires.json").read_text(encoding="utf-8"))
    if not isinstance(_REGISTRE_GESTES_RETIRES, dict):
        _REGISTRE_GESTES_RETIRES = {}
except (OSError, json.JSONDecodeError):
    _REGISTRE_GESTES_RETIRES = {}

def _miroir_perdu(profil, jour_note, source_nom, geste):
    """Le miroir d'origine d'une note, recalculé — ou None s'il est introuvable."""
    d = _jour_pour(profil, jour_note)
    candidats = [("Aujourd'hui", d.get("titre") or {})]
    t = d.get("textes") or {}
    for cle, nom in (("transit", "Ce qui domine aujourd'hui"),
                     ("lune_maison", "La Lune aujourd'hui"),
                     ("phase", "Le moment du cycle")):
        if isinstance(t.get(cle), dict):
            candidats.append((nom, t[cle]))
    for cle in ("fil", "mois_perso", "annee_perso"):
        # Le nom affiché varie (label du domaine, « Ton mois 5 · … ») : ces blocs
        # ne se reconnaissent qu'à leur geste.
        if isinstance(t.get(cle), dict):
            candidats.append((None, t[cle]))
    # Les DOMAINES d'Explorer : la personne choisit SON domaine — chacun a SA
    # résolution du jour (même mécanique que /api/explorer), différente du fil
    # du jour quand la maison de la Lune n'est pas ce domaine. Sans ça, une
    # note prise sur « Mots » cherchait son geste dans l'entrée d'un autre
    # domaine (vécu du 2026-11-25 : 6 notes introuvables pour ça).
    if isinstance(d.get("jour"), dict):
        j = d["jour"]
        for slug, label in DOMAINE_LABELS.items():
            # Toutes les pistes servies, pas seulement celle du jour : une note
            # retrouve son geste quelle que soit la piste qui l'a montré.
            for texte in _fil_servis(j, slug):
                candidats.append((label, texte))
    # D'abord le bloc NOMMÉ par la note (et qui porte encore ce geste), sinon le
    # premier bloc qui porte exactement ce geste — les libellés d'angle ont pu
    # varier entre la prise de note et aujourd'hui.
    pour_nom = [b for nom, b in candidats
                if nom == source_nom and b.get("geste") == geste]
    pour_geste = [b for _nom, b in candidats if b.get("geste") == geste]
    for bloc in pour_nom + pour_geste:
        miroir = (bloc.get("miroir") or "").strip()
        if miroir:
            return miroir
    # Le ROUTAGE a pu changer depuis la prise de note (mur des voix, bascule
    # numérologique, pic lunaire) : le titre d'alors n'est plus le titre de
    # maintenant. Le geste reste l'empreinte fiable du bloc — on le cherche
    # donc aussi dans les voix du titre, hors routeur (petites tables, lectures
    # directes du corpus, zéro calcul de plus).
    n = profil["naissance"]
    voix = []
    sc = chinois.saillance_chinoise(n["annee"], n["mois"], n["jour"], jour_note)
    for cle in (f"{sc['relation']}_{chinois.ELEMENT_SLUG[sc['element_du_jour']]}",
                sc["relation"]):
        rel = corpus.lire("chinois_detail", "relations", cle)
        if isinstance(rel, dict):
            voix.append(rel)
    for num in (annee_personnelle(n["jour"], n["mois"], jour_note.year),
                mois_personnel(n["jour"], n["mois"], jour_note.year, jour_note.month)):
        for table in ("annee_numeros", "mois_numeros"):
            txt = corpus.lire("titres_voix", "numero", table, num)
            if isinstance(txt, dict):
                voix.append(txt)
    for quel in ("annee", "mois"):
        txt = corpus.lire("titres_voix", "numero", quel)
        if isinstance(txt, dict):
            voix.append(txt)
    for quel in ("nouvelle", "pleine"):
        txt = corpus.lire("titres_voix", "lune", quel)
        if isinstance(txt, dict):
            voix.append(txt)
    for bloc in voix:
        if bloc.get("geste") == geste:
            miroir = (bloc.get("miroir") or "").strip()
            if miroir:
                return miroir
    # Dernier recours : le geste a été RETIRÉ du corpus depuis la note (une
    # reformulation, une remise à la charte) — le registre garde sa dernière
    # paire (geste → miroir) connue de l'histoire du corpus.
    retire = _REGISTRE_GESTES_RETIRES.get(geste)
    if retire:
        miroir = (retire.get("miroir") or "").strip()
        if miroir:
            return miroir
    return None


def completer_journal_retro(rapport=False):
    """Regreffe le miroir aux notes du journal qui n'ont que leur geste.

    Appelé au démarrage (app.py en dev, wsgi.py en prod) : au premier boot qui
    suit le déploiement, toutes les notes des usagers récupèrent le message
    complet qu'elles montraient à l'écriture. Ne bloque JAMAIS l'app (données
    d'usage) : un fichier abîmé est sauté, pas « réparé » à la va-vite.

    Renvoie le nombre de notes complétées à cette exécution ; rapport=True
    imprime le détail (carnets vus, déjà complètes, complétées, gestes
    introuvables) — pour lire ce que le rattrapage a fait dans les logs de
    boot au lieu de le deviner.
    """
    stats = {"carnets": 0, "deja": 0, "tirages": 0, "sans_source": 0,
             "completees": 0, "introuvables": 0, "abimes": 0}
    completees = 0
    for chemin in sorted(JOURNAL.glob("*.json")):
        try:
            entrees = json.loads(chemin.read_text(encoding="utf-8"))
            if not isinstance(entrees, list):
                stats["abimes"] += 1
                continue
            profil = _charger(chemin.stem)
            stats["carnets"] += 1
            modifie = False
            for e in entrees:
                if not isinstance(e, dict):
                    stats["abimes"] += 1
                    continue
                if e.get("objectif"):
                    continue                    # les mots de la personne : rien à regreffer
                if e.get("source_miroir"):
                    stats["deja"] += 1          # déjà complète (ou déjà rattrapée)
                    continue
                if e.get("tirage"):
                    stats["tirages"] += 1       # un instantané lisible déjà stocké
                    continue
                geste = (e.get("source_texte") or "").strip()
                if not geste or not e.get("source_nom"):
                    stats["sans_source"] += 1   # écrite hors crayon : rien à regreffer
                    continue
                try:
                    jour_note = dt.datetime.fromisoformat(e["cree_le"]).date()
                    miroir = _miroir_perdu(profil, jour_note, e["source_nom"], geste) \
                        if profil and profil.get("complet") else None
                except (ValueError, KeyError):
                    miroir = None
                if miroir:
                    e["source_miroir"] = miroir[:MAX_JOURNAL_SOURCE_TEXTE]
                    modifie = True
                    completees += 1
                else:
                    stats["introuvables"] += 1  # jamais deviner : la note reste telle quelle
            if modifie:
                _ecrire(chemin, entrees)
        except (OSError, ValueError, KeyError):
            stats["abimes"] += 1                # un fichier abîmé n'empêche pas les autres
    if rapport:
        print(f"[journal] rattrapage : {stats['carnets']} carnet(s) — "
              f"{stats['deja']} déjà complète(s), {stats['completees']} complétée(s) à l'instant, "
              f"{stats['introuvables']} geste(s) introuvable(s), {stats['tirages']} tirage(s) intouché(s), "
              f"{stats['sans_source']} sans message d'origine, {stats['abimes']} entrée(s) abîmée(s).")
    return completees


@app.post("/api/deconnexion")
def api_deconnexion():
    """{profil} — referme CE profil sur cet appareil (les autres restent ouverts)."""
    body = request.get_json(silent=True) or {}
    pid = (body.get("profil") or "").strip()
    dv = set(session.get("deverrouilles") or [])
    dv.discard(pid)
    session["deverrouilles"] = list(dv)
    return jsonify({"ok": True})


@app.post("/api/profil/<profil_id>/mot-de-passe")
def api_definir_mdp(profil_id):
    """{mot_de_passe} — fixe ou change le mot de passe du profil DÉVERROUILLÉ sur cet
    appareil (le flux bêta : création → invitation à en choisir un). Refuse le vide ;
    liberté totale sinon — pas de longueur ni de caractères imposés."""
    if not _deverrouille(profil_id):
        return jsonify({"erreur": "verrouille"}), 401
    if (_charger(profil_id) or {}).get("proprietaire"):
        return jsonify({"erreur": "Un thème secondaire n'a pas de mot de passe — "
                                   "c'est le compte qui l'a créé qui se connecte."}), 400
    mdp = (request.get_json(silent=True) or {}).get("mot_de_passe") or ""
    if not auth.definir_mot_de_passe(PROFILS, profil_id, mdp):
        return jsonify({"erreur": "Le mot de passe ne peut pas être vide."}), 400
    return jsonify({"ok": True})


@app.post("/api/profil/<profil_id>/reinitialiser-mdp")
def api_reinitialiser_mdp(profil_id):
    """{mot_de_passe_admin} — réservé à Martin (ADMIN_PASSWORD dans .env, affiché au
    démarrage) : efface le mot de passe d'un testeur qui l'a oublié ; il sera
    réinvité à en choisir un nouveau à sa prochaine connexion. Ne déverrouille
    PAS lui-même (le testeur repasse par « connexion »).
    Accepte JSON (l'app) OU formulaire (la page locale reinitialiser_mdp.html —
    un POST de formulaire n'est pas soumis à CORS, contrairement à fetch depuis
    file://, qui échouait en « Load failed »)."""
    body = request.get_json(silent=True) or request.form or {}
    if body.get("mot_de_passe_admin") != ADMIN_PASSWORD:
        return jsonify({"erreur": "mot de passe administrateur incorrect"}), 403
    if auth.reinitialiser_mot_de_passe(PROFILS, ADMIN_PASSWORD, profil_id) is None:
        return jsonify({"erreur": "introuvable"}), 404
    return jsonify({"ok": True})


# ------------------------------------------------------------- contacts
#
# La personne B d'une lecture Relations : soit un profil existant, soit un
# « contact » léger, stocké séparément pour ne pas polluer le sélecteur de
# profils principaux (data/contacts/). Un contact n'a besoin QUE d'une date
# de naissance — heure et lieu sont optionnels. Align ne devine jamais une
# heure de naissance : sans elle, la lecture se limite honnêtement aux
# nombres et à l'astrologie chinoise (les deux calculables sur la date seule).

def _chemin_contact(contact_id):
    sur = "".join(c for c in contact_id if c.isalnum() or c in "-_")
    if not sur:
        raise ValueError("identifiant de contact invalide")
    return CONTACTS / f"{sur}.json"


def _construire_contact(d):
    noms = [p.strip() for p in d.get("prenoms_nom", []) if p.strip()]
    an, mo, jo = int(d["annee"]), int(d["mois"]), int(d["jour"])
    try:
        dt.date(an, mo, jo)
    except ValueError:
        raise ValueError(f"Le {jo}/{mo}/{an} n'existe pas au calendrier.")
    if not 1800 <= an <= 2100:
        raise ValueError("L'année doit être comprise entre 1800 et 2100.")

    naissance = {"annee": an, "mois": mo, "jour": jo}
    complet = False
    if d.get("lieu_id"):
        lieu = lieux.par_id(int(d["lieu_id"]))
        if not lieu:
            raise ValueError("Ce lieu n'existe pas dans la base.")
        h, mi = int(d.get("heure", 0)), int(d.get("minute", 0))
        if not (0 <= h <= 23 and 0 <= mi <= 59):
            raise ValueError("L'heure doit être entre 00:00 et 23:59.")
        naissance.update({
            "heure": h, "minute": mi,
            "lieu": lieu["nom"], "lieu_id": lieu["geonameid"],
            "pays": lieu["pays"], "admin1": lieu["admin1"],
            "lat": lieu["lat"], "lon": lieu["lon"], "fuseau": lieu["fuseau"],
        })
        complet = True

    return {
        "id": d["id"],
        "nom_affiche": d.get("nom_affiche") or (" ".join(noms) if noms else "Sans nom"),
        "prenoms_nom": noms,
        "genre": _valider_genre(d),
        "naissance": naissance,
        "fold": int(d.get("fold", 0)),
        "contact": True,
        **_lien_valide(d),
        "complet": complet,
    }


def _lien_valide(d):
    """Ce qui relie la personne à ce contact : {lien, role}, ou rien."""
    lien = d.get("lien")
    if lien not in REL.LENTILLES:
        return {}
    role = d.get("role") if d.get("role") in ("parent", "enfant") else "parent"
    return {"lien": lien, **({"role": role} if lien == "parent_enfant" else {})}


@app.post("/api/contact")
def api_creer_contact():
    """Créer un contact exige un profil déverrouillé (le contact appartient à
    ce compte : champ « proprietaire ») — sinon n'importe qui remplit le
    disque du serveur de fichiers anonymes."""
    if not (session.get("deverrouilles") or []):
        return jsonify({"erreur": "verrouille"}), 401
    try:
        c = _construire_contact(request.get_json(force=True))
    except (ValueError, KeyError, TypeError) as e:
        return jsonify({"erreur": str(e) or "Saisie incomplète."}), 400
    c["proprietaire"] = session["deverrouilles"][-1]
    # Compléter une personne déjà notée : seulement par le compte qui l'a créée.
    avant = _charger_contact(c["id"])
    if avant and avant.get("proprietaire"):
        if avant["proprietaire"] not in session["deverrouilles"]:
            return jsonify({"erreur": "verrouille"}), 401
        c["proprietaire"] = avant["proprietaire"]
    _ecrire(_chemin_contact(c["id"]), c)
    return jsonify({"ok": True, "contact": c})


@app.post("/api/contact/<contact_id>/lien")
def api_lien_contact(contact_id):
    """Changer ce qui relie la personne à ce contact (l'amour, l'amitié…)."""
    c = _charger_contact(contact_id)
    if not c:
        return jsonify({"erreur": "Contact inconnu."}), 404
    if c.get("proprietaire") not in (session.get("deverrouilles") or []):
        return jsonify({"erreur": "verrouille"}), 401
    lien = _lien_valide(request.get_json(silent=True) or {})
    if not lien:
        return jsonify({"erreur": "Type de relation inconnu."}), 400
    c.pop("role", None)
    c.update(lien)
    _ecrire(_chemin_contact(c["id"]), c)
    return jsonify({"ok": True})


@app.delete("/api/contact/<contact_id>")
def api_supprimer_contact(contact_id):
    """Un contact ne se supprime que par le compte qui l'a créé."""
    chemin = _chemin_contact(contact_id)
    if not chemin.exists():
        return jsonify({"erreur": "Contact inconnu."}), 404
    try:
        proprio = json.loads(chemin.read_text(encoding="utf-8")).get("proprietaire")
    except json.JSONDecodeError:
        proprio = None
    if proprio and proprio not in (session.get("deverrouilles") or []):
        return jsonify({"erreur": "verrouille"}), 401
    chemin.unlink()
    return jsonify({"ok": True})


def _charger_contact(contact_id):
    chemin = _chemin_contact(contact_id)
    if not chemin.exists():
        return None
    return json.loads(chemin.read_text(encoding="utf-8"))


@app.get("/api/contacts")
def api_contacts():
    """Les contacts de CE navigateur uniquement (même règle que /api/profils) :
    une date de naissance, même sans heure, ne devient pas publique parce
    qu'elle a servi à une lecture Relations."""
    deverrouilles = set(session.get("deverrouilles") or [])
    out = []
    for p in sorted(CONTACTS.glob("*.json")):
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        if d.get("proprietaire") not in deverrouilles:
            continue
        n = d["naissance"]
        out.append({
            "id": d["id"],
            "nom_affiche": d.get("nom_affiche") or " ".join(d.get("prenoms_nom") or ["Sans nom"]),
            "naissance": f"{n['jour']:02d}/{n['mois']:02d}/{n['annee']}",
            "complet": bool(d.get("complet")),
            "prenoms_nom": d.get("prenoms_nom") or [],
            "genre": d.get("genre", "x"),
            "lien": d.get("lien"), "role": d.get("role"),
        })
    return jsonify(out)


def _charger_entite(genre, id_):
    return _charger(id_) if genre == "profil" else _charger_contact(id_)


# ------------------------------------------------------------- lectures

# ------------------------------------------- mémoïsation (le calcul ne bouge pas)
#
# La thèse d'Align rend le cache TRIVIAL et sûr : tout est déterministe
# (même entrée -> même sortie, pour toujours — voir l'en-tête du fichier),
# donc un calcul déjà payé n'a jamais besoin de l'être deux fois. Le thème
# natal d'une naissance ne change jamais ; le ciel d'un jour non plus (il ne
# dépend même pas du profil) ; le Jour complet d'un profil ne change plus une
# fois sa date passée. Un profil à ~300 ms de calcul Skyfield par lecture,
# trois lectures par ouverture d'app et une relance mobile sur liaison
# transatlantique : sans mémo, on paie trois fois la même physique.
#
# Sûreté : les valeurs mémoïsées ne sont JAMAIS rendues telles quelles ni
# mutées après insertion — les consommateurs (X.croiser, qui injecte asc/mc
# dans corps) reçoivent une copie. Threads (gunicorn 1 worker × 4) : lire ou
# écrire une clé complète d'un dict est atomique (GIL) ; le pire cas est un
# calcul dupliqué par deux threads, qui produit la même valeur.

_MEMO_THEMES = {}   # signature de naissance -> thème natal brut
_MEMO_JOURS = {}    # (signature, date iso) -> jour complet d'un profil
_MEMO_CIEL = {}     # date iso -> ciel léger du jour (universel, sans profil)


def _signature(profil):
    """Ce qui détermine TOUT le calcul personnel : l'identité de naissance.
    Deux profils de même naissance et mêmes prénoms donnent le même Jour —
    la clé est une fonction des données, pas de l'id, donc une édition du
    profil (nouvelle heure, nouveau lieu) change la clé sans entretien."""
    return json.dumps(
        [profil.get("id"), profil.get("prenoms_nom"), profil.get("naissance"),
         profil.get("fold", 0)],
        ensure_ascii=False, sort_keys=True)


def _theme_pour(profil):
    """Le thème natal, mémoïsé — recalculé seulement si la naissance change."""
    cle = json.dumps([profil.get("naissance"), profil.get("fold", 0)],
                     ensure_ascii=False, sort_keys=True)
    theme = _MEMO_THEMES.get(cle)
    if theme is None:
        n = profil["naissance"]
        theme = moteur.theme_natal(
            n["annee"], n["mois"], n["jour"], n["heure"], n["minute"],
            n["lat"], n["lon"], n["fuseau"], fold=profil.get("fold", 0),
        )
        _MEMO_THEMES[cle] = theme
    return copy.deepcopy(theme)


def _croisement(profil, annee_courante):
    theme = _theme_pour(profil)
    n = profil["naissance"]
    return theme, X.croiser(theme, profil["prenoms_nom"],
                            n["jour"], n["mois"], n["annee"], annee_courante)


def _texte_nombre(nb, cle):
    """Le texte court ET le détail approfondi, chacun dans SA table.

    Un même chiffre ne dit pas la même chose selon le nombre : un 9 en
    Cap (ta direction) n'est pas un 9 en Voix (ton expression) ni en Foyer
    (ton intime). Chaque nombre lit donc sa propre table, jamais celle du
    Cap — sinon on afficherait un texte faux. Une table courte absente
    (la Voix et l'Élan n'en ont pas) renvoie None : le panneau montre
    alors le seul détail, sans jamais emprunter au Cap.
    """
    v = nb[cle]["valeur"]
    return {
        "court": corpus.lire("nombres", cle, v),
        "detail": corpus.lire("nombres_detail", cle, v),
    }


def _textes_heritages(nb):
    # Les héritages présents dans le thème (13/14/16/19), chacun avec son texte.
    # Un héritage est un DRAPEAU partagé par la lignée, pas une note : on l'écrit
    # une fois par nombre-héritage, jamais par (nombre porteur × héritage) — la
    # règle d'addition, encore.
    # La Source et la Trace en portent aussi : le signet tissé les montre.
    presents = sorted({h for c in ("cap", "voix", "foyer", "elan", "source", "trace")
                       for h in nb[c].get("heritages", [])})
    return {str(h): corpus.lire("heritages_detail", "heritages", h) for h in presents}


def _lois_du_cap(nb):
    # Les lois-leviers (distillées de Millman) qui travaillent ce but de vie.
    # On route par la BASE du Cap (1-9), jamais par sa valeur : un Cap maître
    # (11/22/33) hérite des leviers de sa base réduite — nb['cap']['base'] la
    # porte déjà. Table ADDITIVE : le routage lit lois.json::_routage[base],
    # 2-3 lois, jamais une matrice nombre × loi. Trou de corpus -> liste vide,
    # comme partout (le panneau se cache, l'app ne tombe pas).
    base = nb["cap"]["base"]
    slugs = corpus.lire("lois", "_routage", base, defaut=[]) or []
    lois = []
    for slug in slugs:
        loi = corpus.lire("lois", slug)
        if loi:
            lois.append({"cle": slug, **loi})
    return lois


@app.get("/api/portrait/<profil_id>")
def api_portrait(profil_id):
    profil = _charger(profil_id)
    if not profil:
        return jsonify({"erreur": "profil inconnu"}), 404

    aujourd_hui = _date_demandee()

    if not profil.get("complet"):
        # Sans heure ni lieu de naissance, pas de thème réel — mais les
        # nombres (prénoms + date) et les cartes (Arrien/Greer, date seule)
        # restent honnêtement calculables, voir _construire(). Pas de « pont »
        # ici (il lit le thème réel pour juger résonance/tension) : la carte
        # garde son seul sens de base, à l'état neutre.
        n = profil["naissance"]
        nb = NUM.portrait(profil["prenoms_nom"], n["jour"], n["mois"], n["annee"])
        cartes = TAR.profil(n["jour"], n["mois"], n["annee"], aujourd_hui.year)
        arcanes = corpus.lire("arcanes", "arcanes", defaut={}) or {}

        def texte_arcane_neutre(numero):
            a = arcanes.get(str(0 if numero == 22 else numero))
            return {**a, "lecture_etat": None} if a else None

        return jsonify({
            "profil": profil,
            "complet": False,
            "nombres": nb,
            "cartes": cartes,
            # Coquilles vides : pas de thème réel pour juger résonance/tension,
            # mais le frontend (chargerPortrait) les attend déjà toutes deux
            # falsy-safe (`if (pont)`, `a ? ... : ''`) — même code, sans branche
            # séparée à entretenir.
            "ponts": {"naissance": None, "fond": None},
            "accords": {},
            "textes": {
                "cap": _texte_nombre(nb, "cap"),
                "voix": _texte_nombre(nb, "voix"),
                "foyer": _texte_nombre(nb, "foyer"),
                "elan": _texte_nombre(nb, "elan"),
                "arcane_naissance": texte_arcane_neutre(cartes["naissance"]["numero"]),
                "arcane_fond": texte_arcane_neutre(cartes["fond"]["numero"]),
                "heritages": _textes_heritages(nb),
                # Les leviers du but de vie ne dépendent que de la date : ils
                # existent même sans heure ni lieu (profil incomplet).
                "lois": _lois_du_cap(nb),
            },
            "attribution": ATTRIBUTION,
        })

    theme, r = _croisement(profil, aujourd_hui.year)
    nb = r["nombres"]
    textes_heritages = _textes_heritages(nb)

    # Personologie : la sous-période du Soleil affine le signe (additif, ne le
    # remplace pas) ; l'axe des nœuds lit « d'où tu viens -> où tu vas » par
    # sous-période (résolution 48, pas 12 signes — origine = nœud sud,
    # destination = nœud nord). Pur calcul déjà fait par le moteur
    # (periodes.periode_de, noeuds.axe) ; ici on ne fait que résoudre les
    # clés de corpus, comme partout ailleurs dans ce fichier.
    cle_periode = PER.periode_de(theme["corps"]["soleil"]["lon"])["cle"]
    texte_periode = corpus.lire("periodes", cle_periode)
    axe_noeuds = N.axe(theme)
    cle_sud = axe_noeuds["sud"]["periode"]["cle"]
    cle_nord = axe_noeuds["nord"]["periode"]["cle"]
    textes_noeuds = {
        "sud": {**axe_noeuds["sud"], "texte": corpus.lire("noeuds", cle_sud, "origine")},
        "nord": {**axe_noeuds["nord"], "texte": corpus.lire("noeuds", cle_nord, "destination")},
    }

    arcanes = corpus.lire("arcanes", "arcanes", defaut={}) or {}

    def texte_arcane(numero, etat):
        a = arcanes.get(str(0 if numero == 22 else numero))
        if not a:
            return None
        return {**a, "lecture_etat": a.get(f"en_{etat}") if etat in ("resonance", "tension") else None}

    return jsonify({
        "profil": profil,
        "complet": True,
        "theme": theme,
        "nombres": nb,
        "cartes": r["cartes"],
        "ponts": r["ponts"],
        "accords": r["accords"],
        "bilan": r["bilan"],
        "stelliums": r["stelliums"],
        "textes": {
            "cap": _texte_nombre(nb, "cap"),
            "voix": _texte_nombre(nb, "voix"),
            "foyer": _texte_nombre(nb, "foyer"),
            "elan": _texte_nombre(nb, "elan"),
            "arcane_naissance": texte_arcane(
                r["cartes"]["naissance"]["numero"],
                (r["ponts"]["naissance"] or {}).get("etat", "neutre")),
            "arcane_fond": texte_arcane(
                r["cartes"]["fond"]["numero"],
                (r["ponts"]["fond"] or {}).get("etat", "neutre")),
            "heritages": textes_heritages,
            "periode_soleil": texte_periode,
            "noeuds": textes_noeuds,
            "lois": _lois_du_cap(nb),
        },
        "attribution": ATTRIBUTION,
    })


# ------------------------------------------------------------- relations
#
# Le lien entre DEUX personnes. Le moteur (moteur/relations.py) calcule des
# AXES sur des primitives (cap, éléments, positions, branches chinoises) ;
# ici, comme partout ailleurs dans ce fichier, on résout les clés qu'il
# produit vers le corpus. Jamais l'inverse : le texte ne guide aucun calcul.

LABEL_ASTRE = {
    "soleil": "Soleil", "lune": "Lune", "mercure": "Mercure", "venus": "Vénus",
    "mars": "Mars", "jupiter": "Jupiter", "saturne": "Saturne",
    "uranus": "Uranus", "neptune": "Neptune", "pluton": "Pluton",
    "asc": "Ascendant", "mc": "Milieu du Ciel",
}


def _personne_relations(entite):
    """Depuis un profil OU un contact -> le dict attendu par moteur.relations.

    Le Cap (date seule) et le pilier chinois d'année (date seule) sont
    TOUJOURS calculables. Les éléments et les positions ne le sont QUE si la
    naissance est complète (heure + lieu) : Align ne devine jamais une heure
    de naissance, il dit honnêtement ce qui manque plutôt que d'approximer.
    """
    n = entite["naissance"]
    jo, mo, an = n["jour"], n["mois"], n["annee"]
    valeur_cap = cap_de(jo, mo, an)["valeur"]
    pilier = chinois.pilier_annee(an, mo, jo)

    complet = all(k in n for k in ("heure", "minute", "lat", "lon", "fuseau"))
    elements, positions = {}, None
    if complet:
        theme = _theme_pour(entite)
        corps = theme["corps"]
        elements = {
            "soleil": A.ELEMENT_DE[corps["soleil"]["signe"]],
            "lune": A.ELEMENT_DE[corps["lune"]["signe"]],
            "venus": A.ELEMENT_DE[corps["venus"]["signe"]],
            "mars": A.ELEMENT_DE[corps["mars"]["signe"]],
            "asc": A.ELEMENT_DE[theme["angles"]["asc"]["signe"]],
        }
        positions = {nom: c["lon"] for nom, c in corps.items() if nom != "noeud_moyen"}
        positions["asc"] = theme["angles"]["asc"]["lon"]
        positions["mc"] = theme["angles"]["mc"]["lon"]

    personne = {"cap": valeur_cap, "elements": elements,
               "chinois": {"i_branche": pilier["i_branche"], "element": pilier["element"]},
               "positions": positions}
    return personne, complet


def _signe_sur(entite, astre):
    """Le signe d'un astre, ou None tant que la naissance laisse un doute.

    Sans l'heure (ou sans le lieu, donc sans fuseau), on regarde l'astre au
    début et à la fin de tout le temps possible : il n'est nommé que s'il n'a
    pas changé de signe entre les deux. La Lune change tous les deux jours et
    demi ; Vénus et Mars, beaucoup plus rarement.
    """
    n = entite["naissance"]
    if all(k in n for k in ("heure", "minute", "lat", "lon", "fuseau")):
        return _theme_pour(entite)["corps"][astre]["signe"]
    if "heure" in n:
        debut = fin = dt.datetime(n["annee"], n["mois"], n["jour"], n["heure"], n.get("minute", 0))
    else:
        debut = dt.datetime(n["annee"], n["mois"], n["jour"])
        fin = debut + dt.timedelta(days=1)
    if n.get("fuseau"):
        zone = TEMPS.fuseau(n["fuseau"])
        debut, fin = (x.replace(tzinfo=zone).astimezone(dt.timezone.utc) for x in (debut, fin))
    else:                                  # partout sur Terre : de UTC+14 à UTC-12
        debut, fin = debut - dt.timedelta(hours=14), fin + dt.timedelta(hours=12)
    signes = {A.SIGNES[int(moteur.eph.position(astre, moteur.eph.instant(
        x.year, x.month, x.day, x.hour, x.minute))["lon"] // 30)] for x in (debut, fin)}
    return signes.pop() if len(signes) == 1 else None


def _dire_prenom(texte, jeton, prenom):
    """Pose un prénom à la place de son jeton : « que {p} » devient « qu'Élise »."""
    return re.sub(r"(\b(?:que|de) )?\{" + jeton + r"\}",
                  lambda m: _elider(m.group(0).replace("{" + jeton + "}", prenom)), texte)


def _parent_relations(profil, parent, prenom, aujourd_hui):
    """« Comprendre … » : comment son parent fonctionne, au présent (rel_parent.json).

    Écrit pour une personne adulte qui repense à son enfance : rien avant 18
    ans. Un signe incertain n'a pas de page.
    """
    n = profil["naissance"]
    if (aujourd_hui.year - n["annee"] - ((aujourd_hui.month, aujourd_hui.day) < (n["mois"], n["jour"]))) < 18:
        return None
    cadre, pages = corpus.lire("rel_page", "parent"), []
    for astre in ("lune", "venus", "mars"):
        signe = _signe_sur(parent, astre)
        textes = signe and corpus.lire("rel_parent", astre, _plier_signe(signe))
        if textes:
            pages.append({"astre": astre, "signe": signe, "sens": cadre["sens"][astre],
                          "titre": _dire_prenom(cadre["titre"][astre], "parent", prenom),
                          **{k: _dire_prenom(v, "parent", prenom) for k, v in textes.items()}})
    return {"intro": cadre["intro"], "pages": pages} if pages else None


def _maison_relations(type_, entites, prenoms):
    """« À la maison » : ce qui apaise chaque personne, par sa Lune (rel_maison.json).

    B d'abord, puis A. Une Lune incertaine rend None à sa place. Un lien de
    travail n'a pas cette section.
    """
    if type_ == "travail":
        return None
    dire = lambda texte, prenom: _dire_prenom(texte, "p", prenom)
    cadre, rendu = corpus.lire("rel_page", "maison"), {}
    for c in ("b", "a"):
        signe = _signe_sur(entites[c], "lune")
        textes = signe and corpus.lire("rel_maison", _plier_signe(signe))
        rendu[c] = textes and {
            "signe": signe, **{k: dire(v, prenoms[c]) for k, v in textes.items()},
            "question": cadre["question_" + c], "qui": dire(cadre["qui_" + c], prenoms[c])}
    return {**rendu, "intro": cadre["intro"], "lune": cadre["lune"]}


_CLIMAT_CLE = {"resonance": "resonance_forte", "tension": "tension_forte",
              "mixte": "mixte", "neutre": "neutre"}


def _texte_pouls(pouls):
    """Le transit du jour sur le composite, résolu vers son corpus. Le message
    se compose : planète du jour + point du « vous » touché + climat de la classe."""
    if not pouls:
        return None
    cadre = corpus.lire("rel_pouls") or {}
    return {
        "cadre": cadre.get("cadre", ""),
        "pied": cadre.get("pied", ""),
        "astre": pouls["transit"],
        "touche": pouls["natal"],
        "planete_jour": LABEL_ASTRE.get(pouls["transit"], pouls["transit"]),
        "point": corpus.lire("rel_pouls", "point", pouls["natal"]) or "",
        "climat": corpus.lire("rel_pouls", "classe", pouls["classe"]) or "",
    }


def _prenom(nom):
    """Le prénom (premier mot) pour alléger une section qui répète les noms.
    Garde le libellé complet s'il n'y a rien à découper (ex. « cette personne »)."""
    return nom.split()[0] if nom and nom.split() else nom


def _de(nom):
    """« de Martin » / « d'Arianne » : élision propre devant voyelle ou h muet."""
    return f"d'{nom}" if nom[:1].lower() in "aeiouyéèêàhâî" else f"de {nom}"


_ASPECT_LABEL = {"conjonction": "conjonction", "sextile": "sextile",
                 "carre": "carré", "trigone": "trigone", "opposition": "opposition"}


def _cap(s):
    return s[0].upper() + s[1:] if s else s


def _texte_synastrie(asps, nom_a, nom_b, primaire="a"):
    """La synastrie en registre d'INTERACTION : chaque ligne dit quelle fonction
    de A rencontre quelle fonction de B, et ce que ça produit ENTRE eux — jamais
    un aspect natal en « toi » (qui décrirait une seule personne, à tort).

    Composition déterministe : phrase-fonction (corpus) × gabarit de classe, en
    nommant les personnes. Trois soins de style :
      - même fonction des deux côtés -> pronom de rappel (« l'envie d'agir de X
        et celle de Y »), pas la phrase répétée ;
      - une ouverture déjà vue -> on inverse l'ordre (le verbe est symétrique)
        pour ne pas répéter le même début de ligne ;
      - le tail tourne en round-robin PAR classe.
    Les aspects entre points PERSONNELS d'abord (le cœur du lien), angles ensuite ;
    une poignée, les plus serrés en tête. Chaque ligne porte aussi son `detail`
    technique (pour le tiroir « d'où vient ceci »).
    """
    if not asps:
        return None
    fonctions = corpus.lire("rel_synastrie", "fonctions") or {}
    rappels = corpus.lire("rel_synastrie", "rappels") or {}
    classes = corpus.lire("rel_synastrie", "classe") or {}
    a, b = _prenom(nom_a), _prenom(nom_b)

    ordre = sorted(asps, key=lambda x: (not x["perso"], x["orbe"]))[:6]
    tour = {}      # tails en round-robin par classe
    vues = set()   # ouvertures déjà utilisées, pour ne pas répéter un même début
    lignes = []
    for asp in ordre:
        da, db = asp["de_a"], asp["de_b"]
        fa = fonctions.get(da) or LABEL_ASTRE.get(da, da)
        fb = fonctions.get(db) or LABEL_ASTRE.get(db, db)
        cl = classes.get(asp["classe"]) or {}
        tails = cl.get("tails") or [""]
        i = tour.get(asp["classe"], 0)
        tour[asp["classe"]] = i + 1

        # Chaque fonction est suivie de son astre entre parenthèses (le nom
        # technique reste, discret, dans le texte ; le détail complet est au tiroir).
        def part(fonc, astre, nom, cap=False):
            ph = _cap(fonc) if cap else fonc
            return f"{ph} {_de(nom)} ({LABEL_ASTRE.get(astre, astre)})"

        # Le côté « primaire » mène par défaut : A d'ordinaire, mais le PARENT
        # quand le rôle est connu (le ciel du parent colore celui de l'enfant).
        p = (fb, db, b) if primaire == "b" else (fa, da, a)
        s = (fa, da, a) if primaire == "b" else (fb, db, b)

        if da == db:                       # même fonction des deux côtés
            rap = rappels.get(da, "la même")
            debut = f"{part(*p, cap=True)} et {rap} {_de(s[2])} ({LABEL_ASTRE.get(s[1], s[1])})"
        else:
            ouv_p = part(*p, cap=True)
            ouv_s = part(*s, cap=True)
            if ouv_p in vues and ouv_s not in vues:   # inverse pour ne pas répéter
                debut = f"{ouv_s} et {part(*p)}"
                vues.add(ouv_s)
            else:
                debut = f"{ouv_p} et {part(*s)}"
                vues.add(ouv_p)

        ecart = f"{asp['orbe']:.1f}".replace(".", ",")
        asp_nom = _ASPECT_LABEL.get(asp["aspect"], asp["aspect"])
        lignes.append({
            "texte": f"{debut} {cl.get('verbe', '')}. {tails[i % len(tails)]}",
            "detail": f"{LABEL_ASTRE.get(da, da)} de {a} — {asp_nom} — "
                      f"{LABEL_ASTRE.get(db, db)} {_de(b)} · écart {ecart}°",
            "perso": asp["perso"],
        })
    return lignes


def _texte_composite_aspects(aspects):
    """Les aspects INTERNES du composite, en registre « votre lien » (une seule
    entité, le couple) — jamais les 135 textes natals en « tu ». Deux facettes
    du « nous » qui se parlent : composé depuis les phrases-fonction (partagées
    avec la synastrie) et un gabarit de classe propre au composite. Les deux
    corps sont toujours différents (un point ne s'aspecte pas lui-même), donc pas
    de contraction ; on évite juste de répéter la même ouverture, et le tail
    tourne par classe. Chaque ligne porte son `detail` technique."""
    if not aspects:
        return []
    fonctions = corpus.lire("rel_synastrie", "fonctions") or {}
    classes = corpus.lire("rel_composite", "aspect_interne") or {}
    tour, vues, lignes = {}, set(), []
    for asp in aspects[:4]:
        da, db = asp["corps"]
        fa = fonctions.get(da) or LABEL_ASTRE.get(da, da)
        fb = fonctions.get(db) or LABEL_ASTRE.get(db, db)
        cl = classes.get(asp["classe"]) or {}
        tails = cl.get("tails") or [""]
        i = tour.get(asp["classe"], 0)
        tour[asp["classe"]] = i + 1

        pa = f"{fa} ({LABEL_ASTRE.get(da, da)})"   # minuscule : milieu de phrase
        pb = f"{fb} ({LABEL_ASTRE.get(db, db)})"
        if pa in vues:                          # inverse pour ne pas répéter l'ouverture
            pa, pb = pb, pa
        vues.add(pa)

        ecart = f"{asp['orbe']:.1f}".replace(".", ",")
        asp_nom = _ASPECT_LABEL.get(asp["aspect"], asp["aspect"])
        lignes.append({
            "texte": f"Au cœur de votre lien, {pa} et {pb} {cl.get('verbe', '')}. "
                     f"{_cap(tails[i % len(tails)])}",
            "detail": f"{LABEL_ASTRE.get(da, da)} — {asp_nom} — "
                      f"{LABEL_ASTRE.get(db, db)} · écart {ecart}°",
        })
    return lignes


_ELISION = re.compile(
    r"\b(que|de|ne|se|me|te|je|ce|le|la)\s+(?=[AEIOUYÉÈÀÂÊÎÔÛHaeiouyéèàâêîôûh])",
    re.IGNORECASE)


def _elider(texte):
    """Élide un petit mot devant un prénom à voyelle après substitution :
    « que Arianne » -> « qu'Arianne », « de Arianne » -> « d'Arianne »."""
    return _ELISION.sub(lambda m: m.group(1)[:-1] + "'", texte)


def _texte_elements(par_point, nom_a, nom_b, genre_a="x", genre_b="x"):
    """L'axe éléments, composé au rendu et NOMMÉ (doctrine « langage clair »).

    Chaque point personnel compare l'élément de A et de B. Le template
    rel_elements_v2 (clé `{point}_{cle}`) porte des jetons d'élément
    (`{feu}`/`{terre}`/`{air}`/`{eau}`) qu'on remplace par le prénom de la
    personne qui a CET élément sur ce point ; `{a}`/`{b}` quand les deux ont le
    même élément. Repli sur l'ancien rel_elements (registre « l'un/l'autre »)
    tant que le pilote ne couvre pas toutes les combinaisons — aucun couple
    n'est cassé. Gender-safe : les templates n'emploient que des verbes.

    Jetons de PRONOM (`{il:X}` / `{Il:X}`, X = feu/air/terre/eau ou a/b) : ils ne
    reprennent un « il »/« elle » QUE si les deux genres sont connus ET DIFFÉRENTS
    — un « il » et une « elle » restent toujours distinguables. Deux personnes du
    même sexe (ou un genre inconnu) rendent le pronom ambigu : dans ce cas le
    jeton retombe sur le PRÉNOM (le texte actuel, sans confusion possible). Règle
    d'écriture : `{il:X}` ne sert qu'à REPRENDRE un nom déjà cité, en position sujet."""
    a, b = _prenom(nom_a), _prenom(nom_b)
    # Pronoms actifs seulement si genres connus ET différents (sinon ambigu).
    accord = genre_a in ("f", "m") and genre_b in ("f", "m") and genre_a != genre_b
    out = []
    for pt in par_point:
        etat = pt["etat"]
        tpl = corpus.lire("rel_elements_v2", f"{pt['point']}_{pt['cle']}")
        if tpl and tpl.get("texte"):
            texte = tpl["texte"]
            if pt["element_a"] == pt["element_b"]:
                ids = {"a": (a, genre_a), "b": (b, genre_b)}
            else:
                ids = {pt["element_a"].lower(): (a, genre_a),
                       pt["element_b"].lower(): (b, genre_b)}
            for ident, (nom, genre) in ids.items():
                # pronom si accord possible, sinon le prénom (repli sans confusion)
                pron = ("elle" if genre == "f" else "il") if accord else nom
                texte = texte.replace("{Il:" + ident + "}", pron[0].upper() + pron[1:])
                texte = texte.replace("{il:" + ident + "}", pron)
                texte = texte.replace("{" + ident + "}", nom)
            texte = _elider(texte)         # « que Arianne » -> « qu'Arianne » ; « que il » -> « qu'il »
        else:                              # repli : l'ancien texte symétrique
            vieux = corpus.lire("rel_elements", pt["cle"]) or {}
            texte = f"{vieux.get('en_bref', '')} {vieux.get('texte', '')}".strip()
        out.append({"point": pt["point"], "etat": etat, "texte": texte})
    return out


def _texte_diagnostic(diag, nom_a, nom_b, cadre):
    """La ressemblance du composite (démocratie / féodal / étrangère), résolue
    vers son texte. Le cas féodal nomme le « souverain » et le « vassal » à partir
    de la personne visée par le calcul (aucun jugement : un simple repère)."""
    if not diag:
        return None
    texte = cadre.get(diag["cle"], "")
    if diag["cle"] == "feodal":
        souverain, vassal = (nom_a, nom_b) if diag["souverain"] == "a" else (nom_b, nom_a)
        texte = texte.replace("{souverain}", souverain).replace("{vassal}", vassal)
    return {
        "cle": diag["cle"],
        "amorce": cadre.get("_amorce", ""),
        "texte": texte,
        "pied": cadre.get("_pied", ""),
    }


def _textes_relations(resultat, nom_a, nom_b, pouls=None, parent=None,
                      genre_a="x", genre_b="x"):
    """Résout chaque axe CALCULÉ vers son texte de corpus. Que de la lecture.

    `parent` ('a' | 'b' | None) : dans un lien parent-enfant, qui est le parent.
    Il n'entre PAS dans le calcul (les axes restent symétriques) ; il oriente
    seulement la LECTURE — la synastrie se lit du parent vers l'enfant, et le
    conseil s'adresse au parent ou à l'enfant selon qui consulte (A = profil).

    `genre_a`/`genre_b` ('f'|'m'|'x') : facultatifs, jamais requis. Transportés
    jusqu'aux composeurs pour qu'un futur texte puisse accorder « il »/« elle »
    quand les DEUX genres sont connus. Le corpus actuel (rel_elements_v2) reste
    gender-safe par construction (verbes) : rien ne change tant qu'aucun texte
    n'exploite ces jetons — c'est le socle, pas la réécriture."""
    axes = resultat["axes"]
    type_dict = dict(corpus.lire("rel_types", resultat["type"]) or {})
    # Conseil orienté : si le consultant (A) est l'enfant, on lui parle en enfant.
    if parent == "b" and type_dict.get("conseil_enfant"):
        type_dict["conseil"] = type_dict["conseil_enfant"]
    textes = {"type": type_dict,
             "pouls": _texte_pouls(pouls)}

    nb = axes["nombres"]
    textes["nombres"] = {
        "paire": corpus.lire("rel_nombres", nb["cle"]),
        "harmonique": corpus.lire("rel_harmoniques", nb["harmonique"]),
        # Le composé : le « vous » comme entité (somme des Cap, réduite 1-9).
        # Pendant numérologique du thème composite astral (textes["composite"]).
        "composite": corpus.lire("rel_composite_nombre", nb["composite"]),
    }

    textes["elements"] = _texte_elements(axes["elements"]["par_point"], nom_a, nom_b, genre_a, genre_b)

    ch = axes["chinois"]
    textes["chinois"] = {
        "branche": corpus.lire("rel_chinois", "branches", ch["branche"]),
        "element": corpus.lire("rel_chinois", "elements", ch["element"]),
    }

    syn = axes["synastrie"]
    # La synastrie se lit dans SON registre (l'interaction entre deux personnes),
    # pas en empruntant les textes natals en « toi ». Voir _texte_synastrie.
    # Parent-enfant : le côté PARENT mène (son ciel colore celui de l'enfant),
    # et une intro l'annonce.
    textes["synastrie_intro"] = None
    if syn is not None:
        textes["synastrie"] = _texte_synastrie(
            syn["aspects"], nom_a, nom_b, primaire=(parent or "a"))
        if parent:
            p_nom, e_nom = (nom_a, nom_b) if parent == "a" else (nom_b, nom_a)
            intro = (type_dict.get("synastrie_intro") or "")
            textes["synastrie_intro"] = intro.replace(
                "{parent}", _prenom(p_nom)).replace("{enfant}", _prenom(e_nom))
    else:
        textes["synastrie"] = None

    comp = resultat.get("composite")
    if comp is not None:
        cadre = corpus.lire("rel_composite") or {}
        amorces = cadre.get("amorces", {})
        luminaires = []
        # Soleil, Lune, Vénus et Mars portent un texte (le « vous » en signe) ;
        # l'Ascendant n'a pas d'entrée, comme dans le thème natal, on le nomme
        # sans texte long. Vénus/Mars sont ce qu'un couple a de plus parlant —
        # l'amour et l'élan du lien — alors on les lit aussi, pas seulement les
        # deux luminaires.
        for pt in ("soleil", "lune", "venus", "mars", "asc"):
            c = comp["corps"].get(pt)
            if not c:
                continue
            # Le fond planète-en-signe reprend l'IMAGERIE de l'axe astre_signe,
            # mais re-voix en « vous » (le composite décrit le lien, pas une
            # personne) : corpus dédié rel_composite_signe.
            fond = (corpus.lire("rel_composite_signe", f"{pt}_{_plier_signe(c['signe'])}")
                    if pt != "asc" else None)
            luminaires.append({"point": pt, "signe": c["signe"],
                              "amorce": amorces.get(pt, ""), "fond": fond})
        textes["composite"] = {
            "cadrage": cadre.get("cadrage", ""),
            "amorce_aspect": cadre.get("aspect", ""),
            "pied": cadre.get("pied", ""),
            "luminaires": luminaires,
            "aspects": _texte_composite_aspects(comp["aspects"]),
            "diagnostic": _texte_diagnostic(resultat.get("diagnostic"),
                                            nom_a, nom_b, cadre.get("diagnostic", {})),
        }
    else:
        textes["composite"] = None

    cle_climat = _CLIMAT_CLE[resultat["synthese"]["climat"]]
    textes["synthese"] = {
        "dominante": corpus.lire("rel_synthese", "dominante", cle_climat),
        # Les étiquettes d'axe, pour que la synthèse d'intro NOMME les points
        # forts (top_appui/top_bouscule) ; le contenu précis vient du en_bref.
        "axes": corpus.lire("rel_synthese", "axes") or {},
        "pied": {
            "non_verdict": corpus.lire("rel_synthese", "pied", "non_verdict"),
            "conditions": corpus.lire("rel_synthese", "pied", "conditions"),
            "bidirectionnel": corpus.lire("rel_synthese", "pied", "bidirectionnel"),
        },
    }
    return textes


def _sans_tiret(x):
    """Les anciens textes de liens portent des tirets longs ; la page n'en met pas."""
    x = re.sub(r" — (et|ces|deux|juste|un|celui|chacun)\b", r", \1", x)
    return x.replace(" — ", " : ")


def _lecture_relations(resultat, textes, nom_a, nom_b, manque="les heures de naissance"):
    """La lecture en six questions (moteur/lecture_relations.py), prête pour la page.

    Le corpus a été écrit pour un couple : hors de l'amour, rel_page.json dit
    quelles fiches se taisent et quels mots changent. Une rencontre sans fiche
    garde le texte de sa famille d'aspect, sans vocabulaire technique.
    """
    page = corpus.lire("rel_page")
    type_ = resultat["type"]
    amour = type_ == "amour"
    a, b = _prenom(nom_a), _prenom(nom_b)
    attention = page["attention"] if type_ in page["attention"]["types"] else None

    # Les textes communs, accordés au type de lien.
    if not amour:
        hors = page["hors_amour"]
        for ligne, pt in zip(textes["elements"], resultat["axes"]["elements"]["par_point"]):
            if ligne["point"] == "venus":         # écrit « En amour, … »
                vieux = corpus.lire("rel_elements", pt["cle"]) or {}
                ligne["texte"] = f"{vieux.get('en_bref', '')} {vieux.get('texte', '')}".strip()
        paire = textes["nombres"]["paire"]
        if paire:
            textes["nombres"]["paire"] = {
                k: v.replace("Une forte attirance", "Une forte affinité") if isinstance(v, str) else v
                for k, v in paire.items()}
        if textes["composite"]:
            textes["composite"]["luminaires"] = [
                x for x in textes["composite"]["luminaires"]
                if x["point"] != "mars" and not (attention and x["point"] == "venus")]
        if textes["pouls"] and textes["pouls"]["touche"] == "mars":
            textes["pouls"]["point"] = hors["pouls_mars"]
    if textes["pouls"]:
        textes["pouls"]["pied"] = page["pouls_pied"]
    cadrage = (corpus.lire("rel_composite") or {}).get("cadrage", "")
    textes["cadrage_lien"] = cadrage if amour else page["hors_amour"]["cadrage_composite"]

    # Le corpus de la lecture : les tables, puis les remplacements de rel_page.
    muettes = set(page["sans_fiches"].get(type_, []))
    lect = dict(corpus.lire("rel_lecture"))
    lect["coeur_sans_donnee"] = lect["coeur_sans_donnee"].replace("{manque}", manque)
    lect["positions"] = {k: {**v, "garde_fou": page["garde_fou"].get(k, v["garde_fou"])}
                         for k, v in lect["positions"].items()}
    ech = dict(corpus.lire("rel_echos"))
    domaines = dict(page["domaines"])
    if attention:
        lect["coeur_intro"] = {**lect["coeur_intro"], "venus": attention["coeur_intro"]}
        ech["tendresse"] = {"lumiere": attention["lumiere"], "ombre": attention["ombre"]}
        domaines["tendresse"] = attention["domaine"]
        for s in textes["synastrie"] or []:       # la page « Vos deux ciels »
            s["texte"] = s["texte"].replace("élans du cœur", attention["venus"])
    par_point = {x["point"]: x["texte"] for x in textes["elements"] or []}

    def repli(c):
        if c["source"] == "elements":
            return par_point.get(c["points"]["a"], "")
        texte = _texte_synastrie([c["detail"]], nom_a, nom_b)[0]["texte"]
        if attention:                      # « les élans du cœur » : pas entre collègues ni amis
            texte = texte.replace("élans du cœur", attention["venus"])
        return re.sub(r" \([^)]*\)", "", texte)

    tables = {n: corpus.lire(n) for n in
              ("rel_nombres", "rel_chinois", "rel_composite_nombre", "rel_types")}
    if textes["nombres"]["paire"]:
        cle = resultat["axes"]["nombres"]["cle"]
        tables["rel_nombres"] = {**tables["rel_nombres"], cle: textes["nombres"]["paire"]}
    if not amour:
        tables["rel_composite_nombre"] = {
            k: {**v, "l_atout": v["l_atout"].replace("bien au-delà du couple", "bien au-delà de vous deux")}
            if isinstance(v, dict) and "l_atout" in v else v
            for k, v in tables["rel_composite_nombre"].items()}
    tables["rel_types"] = {**tables["rel_types"], type_: textes["type"]}
    tables.update(rel_lecture=lect, rel_echos=ech, repli=repli, rel_paires={
        k: v for k, v in corpus.lire("rel_paires").items() if k not in muettes})
    lecture = LR.lecture(resultat, tables, a, b)

    for pos in lecture["positions"]:
        for champ in ("texte", "resume"):
            pos[champ] = _sans_tiret(pos[champ])
        # Chaque côté porte son prénom, la personne qui lit d'abord.
        if pos.get("perspectives"):
            pa, pb = pos["constat"].split(":")[1], pos["constat"].split(":")[-1]
            noms = [a, b] if LR.cle_paire(pa, pb).split("-")[0] == pa else [b, a]
            cotes = sorted(zip(noms, pos["perspectives"]), key=lambda x: x[0] != a)
            pos["perspectives"] = [{"nom": n, "texte": x} for n, x in cotes]
        # Sans fiche, le résumé dit l'essentiel : la phrase d'écho sans son
        # amorce, sinon la première phrase.
        if pos["cle"] in ("rapproche", "noeud") and pos.get("domaine") and (
                pos["repli"] or not pos["constat"].startswith(("syn:", "elt:"))):
            phrases = re.split(r"(?<=[.!?]) ", pos["texte"])
            pos["resume"] = phrases[1] if len(pos["sources"]) > 1 and len(phrases) > 1 else phrases[0]
    lecture["domaines"] = domaines
    lecture["phrases"] = {d: v for d, v in ech.items() if not d.startswith("_")}
    return lecture


@app.get("/api/relations/<profil_id>/<b_genre>/<b_id>")
def api_relations(profil_id, b_genre, b_id):
    if b_genre not in ("profil", "contact"):
        return jsonify({"erreur": "Type de personne B invalide."}), 400
    type_relation = request.args.get("type", "amour")
    if type_relation not in REL.LENTILLES:
        return jsonify({"erreur": "Type de relation inconnu."}), 400
    # Le rôle n'a de sens que pour parent-enfant. role=parent -> A (le profil
    # consultant) est le parent ; role=enfant -> A est l'enfant (B est le parent).
    role = request.args.get("role")
    parent = None
    if type_relation == "parent_enfant" and role in ("parent", "enfant"):
        parent = "a" if role == "parent" else "b"

    profil_a = _charger(profil_id)
    if not profil_a:
        return jsonify({"erreur": "Profil A inconnu."}), 404
    # La personne B peut être le PROFIL d'un autre compte (via « Tes profils » du
    # navigateur) ou un contact. Un profil B n'est lisible que s'il est déverrouillé
    # sur CE navigateur (le verrou before_request ne protège que profil_id, le
    # segment A) ; un contact, s'il appartient à un compte déverrouillé.
    if b_genre == "profil" and not _deverrouille(b_id):
        return jsonify({"erreur": "verrouille"}), 401
    entite_b = _charger_entite(b_genre, b_id)
    if not entite_b:
        return jsonify({"erreur": "Personne B inconnue."}), 404
    if b_genre == "contact" and entite_b.get("proprietaire") \
            and entite_b["proprietaire"] not in (session.get("deverrouilles") or []):
        return jsonify({"erreur": "verrouille"}), 401

    pers_a, complet_a = _personne_relations(profil_a)
    pers_b, complet_b = _personne_relations(entite_b)
    resultat = REL.croiser_relation(pers_a, pers_b, type_relation)

    nom_a = profil_a.get("nom_affiche") or " ".join(profil_a["prenoms_nom"])
    nom_b = entite_b.get("nom_affiche") or " ".join(entite_b.get("prenoms_nom") or ["cette personne"])
    genre_a = profil_a.get("genre", "x")
    genre_b = entite_b.get("genre", "x")

    # Le pouls du jour : le transit du ciel réel sur le composite, seulement
    # quand le composite existe. Le ciel se lit à midi UTC de la date demandée
    # (rejouable via ?date=), même instant stable que /api/jour.
    pouls = None
    if resultat["composite"] is not None:
        date = _date_demandee()
        # Même lecture mémoïsée que le Jour : le ciel de midi UTC est
        # universel (par date, sans profil) — voir _ciel_leger.
        ciel = _ciel_leger(None, date)
        positions = {c: p["lon"] for c, p in ciel.items()}
        vitesses = {c: p["vitesse_lon"] for c, p in ciel.items()}
        pouls = REL.pouls_composite(resultat["composite"], positions, vitesses)

    textes = _textes_relations(resultat, nom_a, nom_b, pouls, parent, genre_a, genre_b)
    # Les deux cœurs se lisent dans le ciel des DEUX personnes : dire ce qu'il
    # manque, et à qui, plutôt que de l'imputer à la mauvaise.
    manque = ("vos heures et vos lieux de naissance" if not (complet_a or complet_b)
              else "ton heure et ton lieu de naissance" if complet_b
              else _dire_prenom("l'heure et le lieu de naissance de {p}", "p", _prenom(nom_b)))
    lecture = _lecture_relations(resultat, textes, nom_a, nom_b, manque)
    return jsonify({
        "nom_a": nom_a, "nom_b": nom_b,
        "complet_a": complet_a, "complet_b": complet_b,
        "resultat": resultat,
        "textes": textes,
        "lecture": lecture,
        "maison": _maison_relations(type_relation, {"a": profil_a, "b": entite_b},
                                    {"a": _prenom(nom_a), "b": _prenom(nom_b)}),
        "parent": _parent_relations(profil_a, entite_b, _prenom(nom_b), _date_demandee()) if parent == "b" else None,
        "prenom_a": _prenom(nom_a), "prenom_b": _prenom(nom_b),
        "personnes": {c: {"cap": p["cap"], "elements": p["elements"], "positions": p["positions"]}
                      for c, p in (("a", pers_a), ("b", pers_b))},
        "types": sorted(REL.LENTILLES),
    })


def _date_demandee():
    """La date lue, jamais devinée dans le moteur.

    `datetime.now()` vit ICI, dans la couche transport — jamais dans le
    moteur, qui reçoit toujours l'instant en paramètre. C'est ce qui rend
    chaque lecture rejouable : `?date=2026-07-16` redonne exactement la même.

    Le « aujourd'hui » par défaut se calcule dans `FUSEAU_APP`, jamais dans
    le fuseau système du processus — `date.today()` suivrait l'UTC du
    conteneur déployé et basculerait au jour suivant 4-5h avant le Québec.
    """
    q = request.args.get("date")
    if q:
        return dt.date.fromisoformat(q)
    return dt.datetime.now(TEMPS.fuseau(FUSEAU_APP)).date()


def bloc_univers(jour, mois, annee_civile):
    """Le croisement de l'année du MONDE avec l'année PERSONNELLE.

    Jusqu'ici rien ne reliait les deux — pourtant l'année personnelle EST
    l'année du monde, décalée par la date de naissance. Le décalage ne dépend
    QUE d'elle : il est donc constant toute la vie. On rend les deux nombres
    concrets (le monde est en tant, toi en tant) plus les deux textes de
    corpus : le climat collectif, et ce que ça fait de courir toujours avec le
    même écart sur son époque. Renvoie None si le corpus manque encore.
    """
    au = annee_universelle(annee_civile)
    d = decalage_au_monde(jour, mois)
    climat = corpus.lire("univers_detail", "univers", au) or {}
    ecart = corpus.lire("univers_detail", "decalage", d) or {}
    if not climat and not ecart:
        return None
    return {
        "annee_civile": annee_civile,
        "universelle": au,
        "en_un_mot": climat.get("en_un_mot"),
        "climat": climat.get("climat"),
        "decalage": d,
        "titre": ecart.get("titre"),
        "texte": ecart.get("texte"),
    }


def _bloc_vie(jour, mois, annee, date):
    """La traversée de la vie — la couche de temps la plus lente, universelle.

    Ne dépend que de l'âge (retour de Saturne à ~29½, opposition d'Uranus à
    ~42…). Renvoie le passage courant plus son texte de corpus, ou None si le
    corpus manque encore. Partagé par le Jour et l'aperçu « Tout ».
    """
    passage = ages.passage_de_vie(jour, mois, annee, date)
    if not passage:
        return None
    return {**passage,
            "corpus": corpus.lire("ages_detail", "passages", passage["passage"])}


def _sans_accent(s):
    """« métal » → « metal », « chèvre » → « chevre ». Les clés de corpus sont
    sans accent, alors que le moteur renvoie l'animal et l'élément accentués."""
    d = unicodedata.normalize("NFD", s)
    return "".join(c for c in d if unicodedata.category(c) != "Mn")


def _chinois_natal(n):
    """Le signe chinois de naissance — l'animal et l'élément, plus leurs textes.

    C'est un axe d'IDENTITÉ (comme les nombres ou le trio du ciel), pas la
    couche du jour : ici on décrit qui tu es (« Singe de Métal »), pas la
    relation du jour à ton animal. Additif : un portrait d'animal + une nuance
    d'élément, jamais 60 combinaisons.
    """
    pa = chinois.pilier_annee(n["annee"], n["mois"], n["jour"])
    animal, element = pa["animal"], pa["element"]
    liaison = "d'" if _sans_accent(element)[0] in "aeiou" else "de "
    return {
        "animal": animal, "element": element, "polarite": pa["polarite"],
        # « Singe de Métal », « Coq d'Eau » — le signe nommé d'un bloc.
        "signe": f"{animal.capitalize()} {liaison}{element.capitalize()}",
        "portrait": corpus.lire("chinois_natal", "animaux", _sans_accent(animal)),
        "nuance": corpus.lire("chinois_natal", "elements", _sans_accent(element)),
    }


# La chèvre est le seul animal féminin de la liste ; le reste prend « le ».
def _avec_article(animal):
    return ("la " if animal == "chèvre" else "le ") + animal.capitalize()


def _qualifiant_element(element):
    """L'élément en qualificatif du signe : « de métal », avec élision « d'eau »."""
    return ("d'" if element == "eau" else "de ") + element


def _sous_titre_chinois(sc):
    """La ligne qui nomme le signe du jour, calculée (l'app la met, pas le corpus).

    « Le Tigre de métal s'oppose à ton Singe. » L'élément du jour qualifie le
    signe (2026-09-11, Martin) : la ligne reflète la variante fine servie —
    même rotation que les textes relation_élément. Le texte du corpus, lui,
    ne nomme aucun animal : il décrit la dynamique de la relation. Séparation
    nette entre le calcul (ici) et la rédaction (là-bas).
    """
    natal = sc["animal_natal"].capitalize()
    jour = (_avec_article(sc["animal_du_jour"])
            + " " + _qualifiant_element(sc["element_du_jour"]))
    if sc["relation"] == "identique":
        jour = jour.replace("le ", "du ").replace("la ", "de la ")
        return f"C'est le jour {jour}, le tien."
    verbe = {
        "choc": "s'oppose à",
        "harmonie": "s'allie à",
        "trine": "est en affinité avec",
        "nuisance": "accroche un peu",
    }[sc["relation"]]
    phrase = f"{jour} {verbe} ton {natal}."
    return phrase[0].upper() + phrase[1:]   # majuscule de début (défaut ancien)


def _cles_texte_voix(date, ecart_lune, n, cle_dominante, sc=None):
    """La clé de TEXTE que chaque voix du routeur afficherait aujourd'hui.

    C'est elle que le mur des voix compare — la voix, elle, peut porter des
    textes différents : « annee » est UN texte pour toute l'année (seule
    l'amorce varie avec le numéro), « mois_numeros:4 » est le texte du mois
    4, le chinois se décline par relation × élément (repli sur la relation
    seule tant que la variante manque — la clé suit le REPLI, puisque c'est
    le texte affiché qu'on ne veut pas revoir). None = la voix n'a rien à
    montrer aujourd'hui : elle n'est jamais remplaçante au mur.
    """
    if sc is None:
        sc = chinois.saillance_chinoise(n["annee"], n["mois"], n["jour"], date)
    bascule = routeur.saillance_bascule(date)
    pic = routeur.saillance_pic_lunaire(ecart_lune)
    if bascule["quel"] == "annee":
        cle_numero = "numero:annee"
    else:
        num = mois_personnel(n["jour"], n["mois"], date.year, date.month)
        cle_numero = (f"numero:mois_numeros:{num}"
                      if corpus.lire("titres_voix", "numero", "mois_numeros", num)
                      else "numero:mois")
    fine = f"{sc['relation']}_{chinois.ELEMENT_SLUG[sc['element_du_jour']]}"
    rel_fine = corpus.lire("chinois_detail", "relations", fine) or {}
    rel_simple = corpus.lire("chinois_detail", "relations", sc["relation"]) or {}
    cle_chinois = (f"chinois:{fine}" if rel_fine.get("miroir")
                   else f"chinois:{sc['relation']}" if rel_simple.get("miroir")
                   else None)
    return {
        "ciel": f"ciel:{cle_dominante}" if cle_dominante else None,
        "numero": cle_numero,
        "lune": f"lune:{pic['quel']}",
        "chinois": cle_chinois,
    }


def _titre_du_jour(textes, force_transit, date, ecart_lune, n,
                   cle_dominante=None, titres_recents=None):
    """Le routeur du titre : quelle voix prend la tête aujourd'hui.

    Quatre saillances comparées (ciel, numéro, lune, chinois). Le ciel reste la
    voix du quotidien ; les trois autres ne le ravissent que sur leurs pics,
    et leur titre NOMME alors la voix — sous-titre calculé (« Année personnelle
    9 », « Nouvelle Lune », les animaux du chinois), même logique qu'un transit
    qui nomme le point natal touché. Si le corpus de la voix gagnante manque,
    on retombe proprement sur le ciel.

    `titres_recents` branche le MUR DES VOIX : un texte déjà affiché dans les
    derniers jours ne reprend pas la tête s'il reste une voix valable (voir
    `routeur.choisir_voix`). La clé de texte du ciel est celle de la dominante
    du jour, déjà murée par la sélection des transits — ce second mur ne sert
    que les jours où celle-ci a cédé (aucun autre contact valable dans le ciel).
    """
    sc = chinois.saillance_chinoise(n["annee"], n["mois"], n["jour"], date)
    if titres_recents is None:
        choix = routeur.router_du_jour(force_transit, date, ecart_lune,
                                       score_chinois=sc["score"])
    else:
        cles_voix = _cles_texte_voix(date, ecart_lune, n, cle_dominante, sc=sc)
        choix = routeur.router_du_jour(force_transit, date, ecart_lune,
                                       score_chinois=sc["score"],
                                       cles_texte=cles_voix,
                                       titres_recents=titres_recents)
    tr = textes.get("transit") or {}
    titre = {"source": "ciel", "amorce": tr.get("amorce"),
             "miroir": tr.get("miroir"), "geste": tr.get("geste")}
    voix = choix["voix"]
    if voix == "chinois":
        # Clé FINE d'abord : relation × élément du jour (ex. `choc_metal`).
        # Le pilier du jour tourne sur 60 jours (12 animaux × 5 éléments),
        # donc un texte fin ne se reverrait qu'à 60 jours de distance —
        # au lieu de 12 pour la relation seule, qui donnait l'impression
        # de « toujours le même message » (testeur, 2026-09-03). Repli sur
        # la clé simple tant que les variantes ne sont pas rédigées : le
        # comportement actuel EST le repli, jamais un texte manquant.
        fine = f"{sc['relation']}_{chinois.ELEMENT_SLUG[sc['element_du_jour']]}"
        rel = (corpus.lire("chinois_detail", "relations", fine)
               or corpus.lire("chinois_detail", "relations", sc["relation"])) or {}
        if rel.get("miroir"):
            titre = {"source": "chinois", "amorce": rel.get("amorce"),
                     "miroir": rel["miroir"],
                     "geste": rel.get("geste"), "en_bref": rel.get("en_bref"),
                     "sous_titre": _sous_titre_chinois(sc)}
    elif voix == "numero":
        # La bascule gagne : le titre nomme le numéro qui tourne (année ou mois
        # personnel), pas juste « un changement ». La bascule est un fait de
        # calendrier ; le numéro lui-même dépend de la naissance.
        quel = choix["details"]["numero"]["quel"]
        txt = None
        if quel == "annee":
            num = annee_personnelle(n["jour"], n["mois"], date.year)
            sous_titre = f"Année personnelle {num}"
            # La nouvelle année parle avec SA couleur : l'amorce écrite pour
            # le numéro qui commence (même logique que mois_numeros), posée
            # SUR les textes longs génériques de la bascule — repli complet
            # tant que la variante manque.
            variante = corpus.lire("titres_voix", "numero", "annee_numeros", num)
            txt = corpus.lire("titres_voix", "numero", "annee") or {}
            if variante and variante.get("amorce"):
                txt = {**txt, "amorce": variante["amorce"]}
        else:
            num = mois_personnel(n["jour"], n["mois"], date.year, date.month)
            sous_titre = f"Mois personnel {num}"
            # Le nouveau mois parle avec SA couleur : la variante écrite pour
            # le numéro qui commence (ce qui est favorisé, vite lu), avec
            # repli sur le texte générique de la bascule si elle manque.
            txt = corpus.lire("titres_voix", "numero", "mois_numeros", num)
        if txt is None:
            txt = corpus.lire("titres_voix", "numero", quel) or {}
        if txt.get("miroir"):
            titre = {"source": "numero", "amorce": txt.get("amorce"),
                     "miroir": txt["miroir"],
                     "geste": txt.get("geste"), "sous_titre": sous_titre}
    elif voix == "lune":
        # Pic lunaire gagnant : le titre nomme la phase, déjà affichée en
        # contexte dans l'en-tête — ici elle prend la grosse place.
        quel = choix["details"]["lune"]["quel"]
        txt = corpus.lire("titres_voix", "lune", quel) or {}
        if txt.get("miroir"):
            titre = {"source": "lune", "amorce": txt.get("amorce"),
                     "miroir": txt["miroir"],
                     "geste": txt.get("geste"),
                     "sous_titre": "Nouvelle Lune" if quel == "nouvelle" else "Pleine Lune"}
    # L'amorce du matin (le conseil court de la carte d'accueil et de la
    # notification) : résolue ici UNE fois pour toutes — amorce écrite,
    # sinon repli sur le miroir. Le front et la notification n'ont qu'un
    # champ à lire ; les messages longs restent entiers dans `miroir`.
    titre["amorce"] = titre.get("amorce") or titre.get("miroir")
    return titre, {"choix": choix, "chinois": sc}


def _phase_du_transit(dominante):
    """Où en est le contact dans son passage : approche, cœur, ou retrait.

    Dérivée de l'exactitude et du SENS (applicatif) du transit — donc du ciel
    réel, jamais d'un tirage. C'est ce qui permet à un même contact
    (ex. Mercure carré ton Soleil) de ne pas rendre EXACTEMENT le même texte
    à chaque passage : un aspect qui se construit, culmine, ou se referme,
    ce n'est pas la même expérience vécue.

    ⚠️ Le piège de la première version : « cœur » dès exactitude ≥ 0,66. Or un
    aspect serré TIENT à ce rendement pendant plusieurs jours — une station
    rétrograde, une semaine entière. Le texte se gelait sur « cœur » jour après
    jour, et l'utilisateur voyait le même message en boucle. Le sens du transit
    (applicatif) était ignoré tant que l'exactitude restait haute.

    D'où la règle actuelle : « cœur » ne désigne plus qu'une BANDE TRÈS SERRÉE
    autour du pic (le moment quasi exact). Les ailes du passage se distinguent
    par la DIRECTION — ce qui se resserre (applicatif) approche du pic, ce qui
    s'écarte s'en retire. Un passage de plusieurs jours progresse alors
    réellement : approche → cœur → retrait.
    """
    ex = dominante.get("exactitude", 0)
    if ex >= 0.92:
        return "coeur"
    return "approche" if dominante.get("applicatif") else "retrait"


def _resoudre_variantes(entree, dominante):
    """Une entrée du corpus des transits peut être un texte unique
    ({miroir, geste}) ou plusieurs variantes ({approche, coeur, retrait}).

    Les entrées non converties restent lisibles telles quelles — c'est la clé
    "miroir" qui distingue les deux formes.
    """
    if not isinstance(entree, dict) or entree is None or "miroir" in entree:
        return entree
    phase = _phase_du_transit(dominante)
    resolu = entree.get(phase) or entree.get("coeur") or next(iter(entree.values()), None)
    # L'amorce du matin vit au niveau HAUT de l'entrée : un conseil par
    # transit, les phases changent le ton, pas le conseil (passation §5.3).
    # On la regreffe dans la variante — même geste que pensee_soir côté route.
    if isinstance(resolu, dict) and not resolu.get("amorce") and entree.get("amorce"):
        resolu = {**resolu, "amorce": entree["amorce"]}
    return resolu


# Fenêtre de regard en arrière, en jours. Assez large pour briser les blocs
# de jours identiques (une station rétrograde tient une semaine), assez
# courte pour rester bon marché. DÉTERMINISTE : la fenêtre est une fonction
# fixe de (naissance, date), jamais d'un état — la thèse d'Align est intacte.
FENETRE_RECURRENCE = 7


def _ciel_leger(theme, date):
    """Le ciel d'un jour à midi UTC — version LÉGÈRE : ni corpus, ni cartes,
    juste les positions et vitesses. Sert aux regards en arrière.

    Mémoïsé PAR DATE (le paramètre `theme` ne sert qu'à la signature — le
    ciel du jour est le même pour tous les profils) : le rejeu de la fenêtre
    de récurrence réévalue sinon 7-15 fois les mêmes éphémérides à chaque
    lecture du Jour."""
    cle = date.isoformat()
    ciel = _MEMO_CIEL.get(cle)
    if ciel is None:
        t = moteur.eph.instant(date.year, date.month, date.day, 12, 0, 0)
        ciel = {c: moteur.eph.position(c, t) for c in moteur.eph.CORPS}
        _MEMO_CIEL[cle] = ciel
        if len(_MEMO_CIEL) > 64:            # garde-fou de taille : garder le récent
            today = dt.datetime.now(TEMPS.fuseau(FUSEAU_APP)).date()
            garde = today - dt.timedelta(days=30)
            for vieille in [k for k in _MEMO_CIEL if k < garde.isoformat()]:
                del _MEMO_CIEL[vieille]
    return {c: dict(p) for c, p in ciel.items()}   # copie : jamais partagé


def _declencheurs_pour(theme, date):
    """Déclencheurs classés par force pour une date — version LÉGÈRE : ni
    corpus, ni cartes, juste `J.transits` filtré. Sert à la fenêtre de regard
    en arrière, où l'on n'a besoin que des forces, pas du message du jour."""
    ciel = _ciel_leger(theme, date)
    positions = {c: p["lon"] for c, p in ciel.items()}
    vitesses = {c: p["vitesse_lon"] for c, p in ciel.items()}
    return [x for x in J.transits(theme, positions, vitesses)
            if x["etage"] == "declencheur"]


def _dominantes_fenetre(theme, date, fenetre=FENETRE_RECURRENCE):
    """Les clés dominantes des `fenetre` jours précédant `date`, offset par
    offset, mémoïsées — la règle de récurrence en UN seul endroit.

    On balaie la fenêtre de gauche à droite en appliquant LA MÊME règle de
    sélection (`J.choisir_dominante`), pour que « récent » reflète ce qui a
    vraiment été montré — pas seulement le dominant astronomique. Le bord
    gauche s'amorce en naïf : pas de passé connu, `choisir_dominante`
    départage alors par la force. Cela BORNE le regard en arrière à la
    fenêtre, sans cascade vers le passé lointain.

    Deux consommateurs partagent ce passé reconstruit — le transit dominant
    du jour (`_recents_pour`) et la rotation des cartes (`_carte_perso_pour`)
    — pour que la même fenêtre raconte la même histoire aux deux.
    """
    dominantes = {}   # offset (négatif) -> clé dominante (récurrence)

    def cle_a(offset):
        if offset in dominantes:
            return dominantes[offset]
        d = date + dt.timedelta(days=offset)
        decl = _declencheurs_pour(theme, d)
        # recents = clés déjà résolues parmi les `fenetre` jours précédents.
        rec = [dominantes[j] for j in range(offset - fenetre, offset)
               if j in dominantes]
        dom = J.choisir_dominante(decl, rec) if decl else None
        dominantes[offset] = dom["cle"] if dom else None
        return dominantes[offset]

    for offset in range(-fenetre, 0):
        cle_a(offset)
    return dominantes


def _recents_pour(theme, date, fenetre=FENETRE_RECURRENCE):
    """Les clés dominantes des `fenetre` jours précédant `date`, du plus
    ancien au plus récent (recents[-1] = hier). Voir `_dominantes_fenetre`.
    """
    passe = _dominantes_fenetre(theme, date, fenetre)
    return [passe[o] for o in range(-fenetre, 0)]


def _titres_recents_pour(theme, date, n, fenetre=J.FENETRE_NON_REPETITION):
    """Les textes de titre affichés les `fenetre` jours précédant `date`,
    du plus ancien au plus récent — UN jour = la liste des clés affichées
    (la voix élue ET le transit, qui se voit même quand il ne mène pas).

    Rejoue l'élection AVEC le mur, jour par jour — même logique que
    `_dominantes_fenetre` pour les transits — pour que « récent » reflète
    ce qui a vraiment été montré, pas seulement la voix la plus saillante.
    Le bord gauche s'amorce en naïf (pas de passé connu → élection simple),
    ce qui borne le regard en arrière. Déterministe : fonction pure de
    (naissance, date).
    """
    passe = _dominantes_fenetre(theme, date, fenetre)
    jours = []
    for offset in range(-fenetre, 0):
        d = date + dt.timedelta(days=offset)
        cle_dom = passe.get(offset)
        decls = _declencheurs_pour(theme, d)
        force = next((x["force"] for x in decls if x["cle"] == cle_dom), 0.0) \
            if cle_dom else 0.0
        ciel = _ciel_leger(theme, d)
        ecart = (ciel["lune"]["lon"] - ciel["soleil"]["lon"]) % 360.0
        cles_voix = _cles_texte_voix(d, ecart, n, cle_dom)
        choix = routeur.router_du_jour(force, d, ecart,
                                       score_chinois=chinois.saillance_chinoise(
                                           n["annee"], n["mois"], n["jour"], d)["score"],
                                       cles_texte=cles_voix, titres_recents=jours)
        affichees = [c for c in (cles_voix.get(choix["voix"]),
                                 cles_voix.get("ciel")) if c]
        jours.append(affichees)
    return jours


def _carte_perso_pour(theme, date, n, positions, jour, fenetre=FENETRE_RECURRENCE):
    """La carte majeure PERSONNELLE du jour : le vivier lu par la rotation.

    La rotation doit savoir ce qui a VRAIMENT été montré ces derniers jours :
    on rejoue donc la fenêtre jour par jour (dominantes mémoïsées via
    `_dominantes_fenetre`, vivier reconstruit avec le ciel de chaque jour),
    puis on applique la règle à aujourd'hui. Le bord gauche s'amorce en naïf —
    le passé inconnu ne prive aucune carte, il ouvre le jeu.
    """
    passe = _dominantes_fenetre(theme, date, fenetre)
    vus, pick = {}, None
    for offset in range(-fenetre, 1):
        d = date + dt.timedelta(days=offset)
        if offset == 0:
            dom, pots, pos = jour["dominante"], jour["potentiel"], positions
        else:
            ciel = _ciel_leger(theme, d)
            pos = {c: p["lon"] for c, p in ciel.items()}
            vitesses = {c: p["vitesse_lon"] for c, p in ciel.items()}
            pots = [t for t in J.transits(theme, pos, vitesses)
                    if t["etage"] == "potentiel"][:2]
            cle = passe.get(offset)
            # La clé porte tout ce que le vivier lit : « lune_sextile-trigone_jupiter ».
            dom = (dict(zip(("transit", "classe", "natal"), cle.split("_", 2)))
                   if cle else None)
        cands = TAR.candidats_du_jour(dom, pots, pos, theme,
                                      n["jour"], n["mois"], n["annee"], d.year)
        pick = TAR.choisir_personnelle(cands, vus)
        if pick:
            # Rang POSITIF et croissant avec la récence — la sentinelle -1 de
            # `choisir_personnelle` (jamais vu) doit rester la plus petite
            # valeur : un offset négatif la devancerait et figerait la carte.
            vus[pick["numero"]] = offset + fenetre
    return pick


# L'article fait partie du libellé quand la phrase l'exige : « la Lune »,
# « le Soleil », mais Mars sans article — les textes de cause placent
# toujours l'astre en milieu de phrase, jamais en tête.
_ARTICLE_ASTRE = {"lune": "la Lune", "soleil": "le Soleil"}


class _Libelles(dict):
    """Les variables des textes de cause. Une clé absente rend du vide : une
    coquille dans le corpus ne doit jamais casser la page du Jour."""

    def __missing__(self, cle):
        # Un repère d'accord {masc|fém} n'est pas une variable : on le rend
        # intact, l'after_request _accorder_genre l'accordera.
        return "{" + cle + "}" if "|" in cle else ""


def _texte_cause(carte_perso):
    """La cause de la carte, résolue en phrase : les slugs du vivier vers les
    mots affichés (Soleil, Ascendant, Vierge…). Le texte vit dans le corpus
    (majeure_perso.json) ; ici on ne fait que nommer les variables."""
    brut = corpus.lire("majeure_perso", "causes", carte_perso["cause"]) or {}
    astre = carte_perso.get("astre", "")
    libelles = _Libelles(
        astre=_ARTICLE_ASTRE.get(astre, LABEL_ASTRE.get(astre, "")),
        point=LABEL_ASTRE.get(carte_perso.get("point", ""), ""),
        signe=carte_perso.get("signe", ""),
        element=MIN.ELEMENT_NOM.get(carte_perso.get("element", ""), ""),
    )
    return (brut.get("texte") or "").format_map(libelles)


# Le rythme de rotation des pas, par couche lente : l'année et le mois changent de
# pas chaque semaine (leurs pas parlent « cette semaine ») ; la phase et la Lune
# en maison, chaque jour (elles reviennent tous les ~29 jours, ou restent 2-3 jours).
_RYTHME_VARIANTES = {"annee_perso": 7, "mois_perso": 7, "phase": 1, "lune_maison": 1}


def _debut_periode(genre, date):
    """Le premier jour de la période d'un pas HEBDOMADAIRE (année, mois).

    La semaine de rotation (`toordinal() // 7`) peut tomber à cheval sur un
    changement d'entrée — le 1er janvier pour l'année personnelle, le 1er du
    mois pour le mois personnel : la période commence alors à ce changement,
    sinon au début de la semaine. Un pas choisi pour l'écran reste donc stable
    tant que l'entrée ne change pas.
    """
    debut = dt.date.fromordinal((date.toordinal() // 7) * 7)
    borne = (dt.date(date.year, 1, 1) if genre == "annee_perso"
             else dt.date(date.year, date.month, 1))
    return max(debut, borne)


def _pas_variants(entree):
    """Les pas d'une entrée, dans l'ordre de rotation : `geste` d'abord, puis
    `gestes_variantes`. Vide si l'entrée n'a pas de variantes."""
    variantes = [g for g in (entree.get("gestes_variantes") or []) if isinstance(g, str) and g.strip()]
    if not variantes:
        return []
    return [entree.get("geste")] + variantes if entree.get("geste") else variantes


def _poser_geste(entree, choisi):
    """L'entrée prête à l'affichage : `geste` = le pas choisi, variantes
    retirées (le miroir reste celui de l'entrée ; le détail suit le pas)."""
    sortie = {k: v for k, v in entree.items() if k != "gestes_variantes"}
    sortie["geste"] = choisi
    if isinstance(sortie.get("detail"), dict):
        sortie["detail"] = {k: v for k, v in sortie["detail"].items() if k != "gestes_variantes"}
        if "geste" in sortie["detail"]:
            sortie["detail"]["geste"] = choisi
    return sortie


def _choisir_geste(entree, date, rythme, familles_ecran=None):
    """Le pas du jour parmi `geste` + `gestes_variantes` — la date d'abord,
    l'écran ensuite.

    Sans variantes, l'entrée est rendue telle quelle. Le pas de DÉPART ne dépend
    que de la date : une note du journal retrouve donc son miroir en recalculant
    le même jour. Quand `familles_ecran` est donnée et que ce pas tombe dans une
    famille déjà présente à l'écran (chantier « doublons d'écran »), on prend un
    pas de famille neuve, avec deux garde-fous contre la répétition :
      - les pas des tours VOISINS de la rotation (hier et demain, ou la
        semaine dernière et la semaine prochaine) sont écartés : l'un vient
        d'être servi, l'autre le sera de toute façon — les prendre, c'est se
        répéter. Une couche quotidienne garde le tour suivant en dernier
        recours (deux jours de suite, c'est peu) ; une hebdomadaire n'a AUCUN
        repli : deux SEMAINES de suite, c'est le refrain qu'on vient d'éteindre
        — on garde alors le pas de la date, doublon compris ;
      - parmi ceux qui restent, celui qui est pris tourne avec la date : des
        semaines qui se suivent ne fuient pas toutes vers le même pas.
    La famille « autre » ne compte jamais : elle ne bloque pas (un pas non
    classé reste celui de la date) et ne débloque pas (on ne fuit pas vers
    l'inclassable). Si aucune famille neuve n'existe, le pas de la date reste :
    l'écran ne doit pas casser le rythme pour rien.
    """
    pas = _pas_variants(entree)
    if not pas:
        return entree
    i = (date.toordinal() // rythme) % len(pas)
    choisi = pas[i]
    if familles_ecran:
        f = FAMILLES.famille(choisi)
        if f != "autre" and f in familles_ecran:
            precedent = pas[i - 1]
            suivant = pas[(i + 1) % len(pas)]
            cands = [c for c in pas[i + 1:] + pas[:i]
                     if FAMILLES.famille(c) != "autre"
                     and FAMILLES.famille(c) not in familles_ecran]
            # Le pas du tour PRÉCÉDENT vient d'être servi par la rotation, celui
            # du tour SUIVANT le sera de toute façon : les prendre, c'est se
            # répéter. Pour une couche quotidienne, seul le tour suivant compte
            # (et il reste un dernier recours : deux jours de suite, c'est peu).
            # Pour une hebdomadaire, les DEUX voisins sont écartés, sans
            # repli : deux SEMAINES de suite, c'est le refrain qu'on vient
            # d'éteindre — on garde alors le pas de la date, doublon compris.
            if rythme > 1:
                larges = [c for c in cands if c not in (precedent, suivant)]
            else:
                larges = [c for c in cands if c != suivant] or cands
            if larges:
                choisi = larges[(date.toordinal() // rythme) % len(larges)]
    return _poser_geste(entree, choisi)


def _transits_lents_pour(theme, date):
    """« Que traverses-tu en ce moment ? » — les passages lents actifs
    (Jupiter, Saturne, Pluton sur Soleil, Lune, Asc, MC) avec leur fenêtre,
    et leur texte. Le texte long vient de `transits_lents.json` (lot en
    rédaction) ; tant qu'il manque, repli sur le message court du jour
    (`transits_generiques`), marqué `provisoire`."""
    sortie = []
    for t in TL.transits_lents(theme, date, TL.serie_skyfield(moteur.eph)):
        texte = corpus.lire("transits_lents", "transits_lents", t["cle"])
        provisoire = False
        if not texte:
            court = corpus.lire("transits", "transits_generiques", f"{t['astre']}_{t['classe']}")
            texte = ({"resume": court.get("miroir"), "ce_qui_aide": court.get("geste")}
                     if court else None)
            provisoire = True
        sortie.append({**t, "texte": texte, "provisoire": provisoire})
    return sortie


def _jour_pour(profil, date):
    """Tout le calcul du Jour pour un profil, à une date — factorisé hors de
    la route pour que le scheduler des rappels push (voir `_envoyer_rappels`)
    puisse lire exactement le même `titre` que l'API, EN PROCESS, sans faire
    une requête HTTP vers son propre serveur.

    Mémoïsé par (identité de naissance, date) : le résultat coûte ~300 ms de
    Skyfield et ne dépend QUE de ces deux paramètres (aucun état, aucune
    horloge dans le calcul — c'est la thèse déterministe). La même journée,
    relue par l'app, un rappel push ou Explorer, est donc payée une fois.
    Le dictionnaire stocké n'est plus touché après insertion ; on rend une
    copie profonde, car certains consommateurs enrichissent le leur.
    """
    return _jour_brut(profil, date)


def _jour_brut(profil, date):
    """Le calcul mémoïsé (voir `_jour_pour`)."""
    cle = (_signature(profil), date.isoformat())
    en_memoire = _MEMO_JOURS.get(cle)
    if en_memoire is None:
        en_memoire = _jour_pour_calcule(profil, date)
        _MEMO_JOURS[cle] = en_memoire
        if len(_MEMO_JOURS) > 128:          # garde-fou de taille
            today = dt.datetime.now(TEMPS.fuseau(FUSEAU_APP)).date()
            garde = (today - dt.timedelta(days=3)).isoformat()
            for vieille in [k for k in _MEMO_JOURS if k[1] < garde]:
                del _MEMO_JOURS[vieille]
    return copy.deepcopy(en_memoire)


def _jour_pour_calcule(profil, date):
    """Le calcul du Jour lui-même — voir `_jour_pour` (mémoïsation)."""
    if not profil.get("complet"):
        # Le Fil du jour, le transit dominant, la Lune du jour : tout lit la
        # maison natale (donc l'ascendant) — sans heure ni lieu de naissance,
        # rien de tout ça n'est honnêtement calculable. Voir _construire.
        return {"complet": False, "date": date.isoformat(), "profil_id": profil["id"]}

    n = profil["naissance"]
    theme, r = _croisement(profil, date.year)

    # Le ciel de ce jour, à midi UTC — un instant stable et explicite.
    # Même lecture que les regards en arrière (`_ciel_leger`, mémoïsée par
    # date) : le Jour du matin puis Explorer à midi partagent le même calcul.
    ciel = _ciel_leger(theme, date)
    positions = {c: p["lon"] for c, p in ciel.items()}
    vitesses = {c: p["vitesse_lon"] for c, p in ciel.items()}

    # Année CIVILE pour les deux : elles s'affichent sur le même bloc et
    # doivent battre à la même horloge. Voir numerologie.annee_personnelle.
    ap = annee_personnelle(n["jour"], n["mois"], date.year)
    # La saison, entre le chapitre (l'année) et la journée (le ciel).
    mp = mois_personnel(n["jour"], n["mois"], date.year, date.month)
    carte_an = carte_de_l_annee(n["jour"], n["mois"], date.year)
    # Le message de la carte de l'année : la couleur qu'elle donne au chapitre,
    # additive au nombre d'année. Registre de l'ANNÉE, pas du jour. (22 ≡ 0.)
    carte_an["message"] = corpus.lire(
        "arcanes", "arcanes", str(0 if carte_an["numero"] == 22 else carte_an["numero"]),
        "pour_l_annee")
    # La lecture de fond (symboles + enseignement) : celle que le bouton
    # « Comprendre cette carte » déplie en plein écran (même clé que carte_jr
    # et carte_perso ci-dessous) — sans elle, zoomer la carte de l'année ne
    # montrait qu'une image nue.
    carte_an["lecture"] = corpus.lire(
        "arcanes", "arcanes", str(0 if carte_an["numero"] == 22 else carte_an["numero"]),
        "lecture")
    # La carte du jour : même méthode que la naissance, appliquée à la date du
    # jour. Un arcane-écho calculé qui colorie la journée (le ciel mène toujours).
    carte_jr = carte_du_jour(date.day, date.month, date.year)
    # Son message : une invitation du présent (jamais une prédiction), lue sous
    # le nom quand la carte se dévoile. L'arcane 22 est Foi, qui ferme la
    # boucle sur le 0 — on lit donc son texte à la clé « 0 ».
    carte_jr["invitation"] = corpus.lire(
        "arcanes", "arcanes", str(carte_jr["numero"]),
        "invitation")
    # La lecture de fond (symboles + enseignement), commune aux deux majeures :
    # c'est elle que le bouton « Comprendre cette carte » déplie en plein écran.
    carte_jr["lecture"] = corpus.lire(
        "arcanes", "arcanes", str(carte_jr["numero"]),
        "lecture")
    # La carte mineure PERSONNELLE : couleur = élément de la Lune transit
    # (partagé, change vite) ; rang = phase lunaire (Lune - Soleil) décalée par l'Ascendant natal
    # (personnel, change tous les ~2 jours). Toujours un calcul, jamais un tirage —
    # voir moteur/mineurs.py pour la convention et le piège mathématique évité.
    carte_min = MIN.carte_mineure(
        positions["lune"], positions["soleil"], theme["angles"]["asc"]["lon"])
    carte_min["invitation"] = corpus.lire("mineurs", carte_min["cle"], "invitation")
    # « Comprendre cette carte » + le nom Align, pour les familles produites
    # (Feu à ce jour). Repli sur les valeurs classiques pour les autres.
    carte_min["comprendre"] = corpus.lire("mineurs", carte_min["cle"], "comprendre", defaut="")
    carte_min["nom"] = corpus.lire("mineurs", carte_min["cle"], "nom", defaut=carte_min["nom"])
    # La fenêtre de regard en arrière : pour que la sélection brise les
    # blocs de jours identiques (un transit serré qui domine toute une
    # semaine). Déterministe — voir `_recents_pour`.
    recents = _recents_pour(theme, date)
    # La même mémoire pour les VOIX du titre (héros + transit affiché) :
    # le mur du routeur en a besoin — voir `_titres_recents_pour`.
    titres_recents = _titres_recents_pour(theme, date, n)
    j = J.journee(theme, positions, vitesses, ap, carte_an,
                  carte_jour=carte_jr, mois_perso=mp, recents=recents)
    # Le mur du transit a-t-il cédé (clé déjà montrée dans la fenêtre, sans
    # remplaçant valable) ? Si oui, l'interface le nomme — voir le marquage
    # côté template — au lieu de laisser croire à une erreur. C'est la même
    # fenêtre que la sélection : déterministe, fonction de (naissance, date).
    repetition_ciel = None
    dom = j.get("dominante")
    if dom and dom["cle"] in recents:
        jours = recents[::-1].index(dom["cle"]) + 1
        if jours <= J.FENETRE_NON_REPETITION:
            repetition_ciel = jours
    # La carte majeure PERSONNELLE : le vivier du jour (ciel + nombres) lu par
    # la rotation — le moins récemment montré gagne. Elle lit la dominante et
    # le potentiel du jour, donc elle vient après `J.journee`. L'invitation est
    # celle des 22 arcanes (déjà écrite) ; la cause dit pourquoi elle sort.
    carte_perso = _carte_perso_pour(theme, date, n, positions, j)
    # L'invitation PERSONNELLE (registre « tu ») quand elle est écrite — sinon
    # repli sur l'invitation commune, le temps que les 22 soient rédigées.
    carte_perso["invitation"] = (corpus.lire(
        "arcanes", "arcanes", str(carte_perso["numero"]), "invitation_personnelle")
        or corpus.lire("arcanes", "arcanes", str(carte_perso["numero"]), "invitation"))
    carte_perso["lecture"] = corpus.lire(
        "arcanes", "arcanes", str(carte_perso["numero"]), "lecture")
    carte_perso["cause_texte"] = _texte_cause(carte_perso)

    textes = {}
    for genre, cle in j["cles"]:
        if genre == "annee_perso":
            court = corpus.lire("nombres", "annee_perso", ap)
            detail = corpus.lire("annees_detail", "annee_perso", ap)
            # La couche du MONDE, greffée sur l'année personnelle : le climat
            # collectif et l'écart constant qui te sépare de ton époque.
            univers = bloc_univers(n["jour"], n["mois"], date.year)
            textes[genre] = ({**(court or {}), "detail": detail, "univers": univers}
                             if court else None)
        elif genre == "mois_perso":
            # La saison, entre le chapitre (l'année) et la journée (le ciel).
            # Le court et le détail vivent dans le même bloc ici : le corpus des
            # mois est né après la charte de style, il porte déjà les deux.
            detail = corpus.lire("mois_detail", "mois_perso", mp)
            textes[genre] = {**detail, "detail": detail} if detail else None
        elif genre == "phase":
            textes[genre] = corpus.lire("ciel", "phases", j["phase"]["phase"])
        elif genre == "lune_maison":
            textes[genre] = corpus.lire("ciel", "lune_maison", j["lune"]["maison"])
        elif genre == "transit" and j["dominante"]:
            d = j["dominante"]
            # Deux niveaux, du plus précis au plus général : une entrée dédiée
            # à ce contact exact (ex. « mars carré ton Soleil natal ») si elle
            # existe, sinon l'entrée générique de la planète et de la classe.
            # C'est l'addition de tables plutôt que leur produit : on écrit
            # 30 génériques + N précises, jamais 10×3×12 combinaisons.
            cle_generique = f"{d['transit']}_{d['classe']}"
            entree_precise = corpus.lire("transits", "transits_precis", d["cle"])
            entree_generique = corpus.lire("transits", "transits_generiques", cle_generique)
            brut = entree_precise or entree_generique
            resolu = _resoudre_variantes(brut, d)
            # La pensée du soir (« À méditer ») vit au niveau HAUT de l'entrée,
            # à côté des phases — une seule par transit, indépendante de
            # l'heure et de la phase. `_resoudre_variantes` ne renvoie que la
            # variante de phase (approche/coeur/retrait) et la laisserait
            # tomber ; on la regreffe donc explicitement. Repli en DEUX temps :
            # l'entrée précise si elle en a une, sinon la générique — même
            # logique que `brut` ci-dessus, nécessaire car les précises n'ont
            # pas encore leur pensée écrite (corpus en construction) et ne
            # doivent pas priver le générique de la sienne.
            pensee = ((entree_precise or {}).get("pensee_soir")
                      or (entree_generique or {}).get("pensee_soir"))
            if pensee and isinstance(resolu, dict) and "pensee_soir" not in resolu:
                resolu = {**resolu, "pensee_soir": pensee}
            textes[genre] = resolu
        elif genre == "fil":
            # Le Fil du jour : même pattern que "transit" ci-dessus — le
            # moteur émet les candidates (J._cles_fil), la première servie par
            # le corpus gagne. Ancre = le domaine (maison de la Lune) ; puis le
            # transit dominant (raffinement), puis la phase ou la tonalité (le
            # socle), puis le domaine seul (générique, résout toujours).
            # Rotation entre les pistes (rapide, lente, socle, base) : sans
            # elle, seule la piste rapide était jamais lue. Voir J.fil_pistes.
            textes[genre] = _fil_resolu(j, J.MAISON_DOMAINE.get(j["lune"]["maison"]), date)

    # Les couches LENTES (année, mois, phase, Lune en maison) restent à l'écran des
    # jours ou des semaines : un seul pas y devient un refrain (simulation du
    # 2026-12-06, SIMULATION_CONSEILS.md). Une entrée peut donc porter des
    # `gestes_variantes` : le pas affiché tourne avec la date — déterministe.
    #
    # Chantier « doublons d'écran » : deux conseils de la même famille sur un même
    # écran s'affaiblissent l'un l'autre. Le pas tourne donc AUSSI en évitant,
    # quand c'est possible, une famille déjà prise. Le décor — les conseils SANS
    # variantes : le pas du fil, celui du transit, les invitations des trois
    # cartes — est posé d'office ; puis les couches à variantes prennent leur
    # pas l'une après l'autre (les lentes d'abord : elles restent à l'écran des
    # semaines, les rapides s'ajustent autour, chaque jour).
    familles = {FAMILLES.famille(t) for t in (
        (textes.get("fil") or {}).get("geste"),
        (textes.get("transit") or {}).get("geste"),
        carte_jr.get("invitation"), carte_min.get("invitation"),
        carte_perso.get("invitation")) if t}
    familles.discard("autre")
    pas_semaine = {}
    for genre, rythme in _RYTHME_VARIANTES.items():
        if not isinstance(textes.get(genre), dict):
            continue
        choisi = None
        if rythme > 1:
            # L'année et le mois parlent « cette semaine » : leur pas ne doit pas
            # changer en cours de semaine. Le choix tenant compte de l'écran est
            # donc fait au PREMIER jour de la période (semaine × entrée — voir
            # `_debut_periode`), contre l'écran de ce jour-là, puis figé : les
            # jours suivants relisent le pas du jour d'ancrage, recalculé de la
            # même façon (mémoïsé par `_jour_brut` : fonction pure de la
            # naissance et de la date, la thèse déterministe tient).
            debut = _debut_periode(genre, date)
            if debut < date:
                anc = _jour_brut(profil, debut).get("pas_semaine") or {}
                choisi = anc.get(genre)
                if choisi:
                    pas_semaine[genre] = choisi
        if choisi:
            textes[genre] = _poser_geste(textes[genre], choisi)
        else:
            textes[genre] = _choisir_geste(textes[genre], date, rythme, familles)
            if rythme > 1 and textes[genre].get("geste"):
                pas_semaine[genre] = textes[genre]["geste"]
        f = FAMILLES.famille((textes[genre] or {}).get("geste") or "")
        if f != "autre":
            familles.add(f)

    # Deux gestes qui s'ouvrent pareil le même matin s'annulent l'un l'autre.
    # Les tables sont écrites séparément mais lues ensemble : c'est ici, et
    # nulle part ailleurs, qu'on peut le voir. On garde le premier (le plus
    # prioritaire) et on retire le geste du second — son miroir reste, lui.
    for garde, retire, _tete in J.gestes_redondants(textes):
        if isinstance(textes.get(retire), dict):
            textes[retire] = {**textes[retire], "geste": None, "geste_retire": True}

    # Le routeur : quelle voix prend le titre du jour. Le ciel mène par défaut ;
    # la voix chinoise le ravit quand sa relation est plus saillante. Le mur
    # des voix empêche un texte récemment montré de reprendre la tête.
    dom = j.get("dominante")
    force_transit = dom["force"] if dom else 0.0
    titre, routage = _titre_du_jour(textes, force_transit, date,
                                    j["phase"]["ecart"], n,
                                    cle_dominante=dom["cle"] if dom else None,
                                    titres_recents=titres_recents)

    return {
        "complet": True,
        "date": date.isoformat(),
        "profil_id": profil["id"],
        "jour": j,
        "textes": textes,
        "titre": titre,
        "routeur": routage,
        "repetition_ciel": repetition_ciel,
        "manque": [g for g, _ in j["cles"] if not textes.get(g)],
        "carte_annee": carte_an,
        "carte_jour": carte_jr,
        "carte_perso": carte_perso,
        "carte_min": carte_min,
        # Le pas de la semaine (année, mois), figé au premier jour de la
        # période : les jours suivants le relisent — voir le chantier
        # « doublons d'écran » plus haut.
        "pas_semaine": pas_semaine,
        # La couche la plus lente : la traversée de la vie, universelle.
        "vie": _bloc_vie(n["jour"], n["mois"], n["annee"], date),
        # Les grands passages en cours (fenêtres de dates) — lus par le guide.
        "transits_lents": _transits_lents_pour(theme, date),
    }


@app.get("/api/jour/<profil_id>")
def api_jour(profil_id):
    profil = _charger(profil_id)
    if not profil:
        return jsonify({"erreur": "profil inconnu"}), 404
    return jsonify(_jour_pour(profil, _date_demandee()))


@app.get("/api/explorer/<profil_id>/<domaine>")
def api_explorer(profil_id, domaine):
    """Explorer : la personne CHOISIT son domaine (au lieu de subir celui du
    jour, dicté par la maison de la Lune). La perle qui en sort continue de
    tourner avec le ciel réel — même mécanique de résolution que le Fil,
    juste avec le domaine forcé. Zéro corpus supplémentaire : `fil.json` sert
    les deux chemins.
    """
    profil = _charger(profil_id)
    if not profil:
        return jsonify({"erreur": "profil inconnu"}), 404
    if domaine not in J.MAISON_DOMAINE.values():
        return jsonify({"erreur": "domaine inconnu"}), 404
    if not profil.get("complet"):
        return jsonify({"complet": False, "domaine": domaine, "texte": None})

    d = _jour_pour(profil, _date_demandee())
    texte = _texte_domaine(d, domaine)
    return jsonify({"domaine": domaine, "date": d["date"], "texte": texte})


@app.get("/api/explorer/domaines")
def api_explorer_domaines():
    """Les 12 domaines, dans l'ordre des maisons — pour construire la grille
    d'Explorer. Une seule source de vérité (moteur/jour.py::MAISON_DOMAINE) ;
    les libellés français sont ici, pas dans le moteur (pure présentation)."""
    return jsonify([
        {"maison": m, "domaine": d, "label": DOMAINE_LABELS[d]}
        for m, d in sorted(J.MAISON_DOMAINE.items())
    ])


def _plier_signe(signe):
    """« Gémeaux » → « gemeaux ». Les clés de corpus sont sans accent."""
    s = unicodedata.normalize("NFD", signe.casefold())
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


def _accord_voix(trio):
    """« L'accord de tes trois voix » : trois liens, chacun assemblé de la
    situation du premier signe, de celle du second, puis de leur entente selon
    la distance entre les deux. Les sources du corpus restent internes."""
    liens = []
    for lien, points in synthese.ACCORDS.items():
        signes = [trio[astre]["signe"] for astre, _ in points]
        entente = corpus.lire("accord_voix", "accord_ententes", f"{lien}_{synthese.distance_signes(*signes)}")
        situations = [corpus.lire("accord_voix", "accord_situations", f"{famille}_{_plier_signe(signe)}")
                      for (_, famille), signe in zip(points, signes)]
        if entente and all(situations):
            liens.append({"lien": lien, "astres": [astre for astre, _ in points], "signes": signes,
                          "situations": situations,
                          **{c: entente[c] for c in ("en_bref", "texte", "question")}})
    return liens


def _avancer(corps):
    """« Ce qui t'aide à avancer » : ce qui donne de l'élan au Soleil, puis ce que
    Mercure, Vénus et Mars font avec lui, selon la distance entre les signes.
    La force de chaque astre est déjà dans ses propres textes."""
    soleil = corps["soleil"]["signe"]
    texte = corpus.lire("avancer", "avancer_soleil", _plier_signe(soleil))
    outils = []
    for astre in synthese.OUTILS:
        d = synthese.distance_signes(soleil, corps[astre]["signe"])
        if entente := corpus.lire("avancer", "avancer_ententes", f"{astre}_{d}"):
            outils.append({"astre": astre, "distance": d, "texte": entente["texte"], "question": entente["question"]})
    return {"soleil": texte, "outils": outils} if texte and len(outils) == 3 else None


@app.get("/api/ciel/<profil_id>")
def api_ciel(profil_id):
    """Le Ciel — l'idée globale d'abord, puis chaque astre en détail.

    « Une idée globale, mais qu'on peut facilement aller en demander plus. »
    Le tableau seul ne disait rien ; ici la synthèse vient en premier, et
    chaque astre porte ses deux lectures ADDITIVES : son signe (comment) et
    sa maison (où). Jamais leur produit — ce serait 120 × 120 entrées.
    """
    profil = _charger(profil_id)
    if not profil:
        return jsonify({"erreur": "Profil inconnu."}), 404
    if not profil.get("complet"):
        # Le Ciel entier (signes, maisons, aspects) exige l'ascendant — donc
        # l'heure ET le lieu de naissance. Sans eux, rien à montrer ici
        # d'honnête (voir _construire) ; Le Portrait, lui, garde ses nombres.
        return jsonify({"complet": False, "attribution": ATTRIBUTION})

    n = profil["naissance"]
    theme = _theme_pour(profil)
    s = synthese.synthetiser(theme)

    def textes_astre(nom, signe, maison):
        """Les deux axes, lus séparément puis additionnés à l'écran.

        Les aspects portent leur texte de corpus quand il existe (paires de
        planètes) ; un aspect à un angle (asc/mc) reste sans texte long et
        garde son rendu court par le lexique côté client.
        """
        cle_signe = f"{nom}_{_plier_signe(signe)}"
        aspects = []
        for a in synthese.aspects_d_un_astre(theme, nom):
            texte = corpus.lire("aspects_paires", a["cle"]) if a.get("cle") else None
            aspects.append({**a, "corpus": texte})
        travailler = corpus.lire("a_travailler", "a_travailler", cle_signe)
        return {
            "cle": cle_signe,
            # Soleil, Lune, Ascendant, Mercure, Vénus et Mars seulement. Les
            # sources du corpus restent internes : on ne sert que les textes.
            "travailler": travailler and {
                "force": travailler["force"], "arrive": travailler["arrive"],
                **{v: travailler[v]["question"] for v in ORIGINE_VERS}},
            "signe": corpus.lire("astre_signe", cle_signe),
            "maison": corpus.lire("astre_maison", f"{nom}_{maison}") if maison else None,
            "aspects": aspects,
        }

    astres = {}
    for nom, c in theme["corps"].items():
        if nom == "noeud_moyen":
            continue
        astres[nom] = {**c, "textes": textes_astre(nom, c["signe"], c["maison"])}
    astres["asc"] = {
        **theme["angles"]["asc"], "maison": 1,
        "textes": textes_astre("asc", theme["angles"]["asc"]["signe"], None),
    }
    astres["mc"] = {
        **theme["angles"]["mc"], "maison": 10,
        "textes": textes_astre("mc", theme["angles"]["mc"]["signe"], None),
    }

    globaux = {}
    for genre, cle in s["cles"]:
        globaux[f"{genre}.{cle}"] = corpus.lire("ciel_global", genre, cle)
    for bloc in ("trio", "maitre", "en_vue", "stellium"):
        globaux[bloc] = corpus.lire("ciel_global", bloc, "intro")

    return jsonify({
        "complet": True,
        "theme": theme,
        "synthese": s,
        "accord": _accord_voix(s["trio"]),
        "avancer": _avancer(theme["corps"]),
        "astres": astres,
        "globaux": globaux,
        "manque": [f"{g}.{c}" for g, c in s["cles"]
                   if not corpus.lire("ciel_global", g, c)],
        "attribution": ATTRIBUTION,
    })


@app.get("/api/apercu/<profil_id>")
def api_apercu(profil_id):
    """TOUT le thème d'un coup d'œil — chiffres, astres, cartes, sur un écran.

    « Il faut pouvoir bien comprendre facilement tout son thème, tous ces
    chiffres, numéros, et sa carte du ciel — les éléments importants,
    facilement. »

    Aujourd'hui il faut visiter trois écrans et cliquer partout pour se faire
    une idée. Ici : une seule vue, tout nommé (jamais un nombre nu), tout
    cliquable pour aller plus loin. C'est la carte d'identité du thème.
    """
    profil = _charger(profil_id)
    if not profil:
        return jsonify({"erreur": "Profil inconnu."}), 404
    if not profil.get("complet"):
        # Cet aperçu mélange nombres ET thème astro (asc, maisons) sur un seul
        # écran — sans heure ni lieu de naissance, la moitié manque. Plutôt
        # qu'un aperçu bancal, on renvoie vers Le Portrait (qui, lui, garde
        # honnêtement les nombres) — voir _construire.
        return jsonify({
            "complet": False,
            "attribution": ATTRIBUTION,
            # Même sans thème, l'aperçu dit DE QUI il est — et retombe sur les
            # prénoms pour les profils d'avant `nom_affiche` (jamais « None »).
            "profil": {"nom": profil.get("nom_affiche") or " ".join(profil["prenoms_nom"])},
        })

    date = _date_demandee()
    n = profil["naissance"]
    theme, r = _croisement(profil, date.year)
    s = synthese.synthetiser(theme)
    nb = r["nombres"]

    def nombre(cle):
        d = corpus.lire("nombres_detail", cle, nb[cle]["valeur"]) or {}
        return {
            "valeur": nb[cle]["valeur"],
            "base": nb[cle]["base"],
            "maitre": nb[cle]["maitre"],
            "heritages": nb[cle]["heritages"],
            "en_un_mot": d.get("en_un_mot"),
            "accord": (r["accords"].get(cle) or {}).get("etat"),
        }

    ap = annee_personnelle(n["jour"], n["mois"], date.year)
    mp = mois_personnel(n["jour"], n["mois"], date.year, date.month)

    return jsonify({
        "complet": True,
        # Les profils d'avant l'ajout de `nom_affiche` n'ont que `prenoms_nom` :
        # on retombe dessus plutôt que d'afficher « None ».
        "profil": {"nom": profil.get("nom_affiche") or " ".join(profil["prenoms_nom"]),
                   "naissance": f"{n['jour']:02d}/{n['mois']:02d}/{n['annee']}",
                   "heure": f"{n['heure']:02d}h{n['minute']:02d}",
                   "lieu": n["lieu"]},
        # les nombres, chacun nommé
        "nombres": {c: nombre(c) for c in ("cap", "voix", "foyer", "elan")},
        "chantiers": nb["appuis"]["chantiers"],
        # le ciel, l'essentiel
        "trio": s["trio"],
        "element_dominant": s["equilibres"]["element_dominant"],
        "element_creux": s["equilibres"]["element_creux"],
        "modalite": s["equilibres"]["modalite_dominante"],
        "equilibre": s["equilibres"]["equilibre"],
        "maitre_theme": s["maitre"],
        "en_vue": s["en_vue"],
        "stelliums": s["stelliums"],
        # le signe chinois de naissance — 4e axe d'identité (animal + élément)
        "chinois": _chinois_natal(n),
        # les cartes
        "cartes": r["cartes"],
        "pont": r["ponts"]["naissance"],
        # le temps, quatre échelles de la plus lente à la plus rapide : la vie
        # (l'âge, universel), l'année (le chapitre), le mois (la saison) —
        # la journée, elle, se lit dans le Jour.
        "temps": {
            "vie": _bloc_vie(n["jour"], n["mois"], n["annee"], date),
            "annee": {"valeur": ap,
                      "en_un_mot": (corpus.lire("annees_detail", "annee_perso", ap) or {}).get("en_un_mot"),
                      "carte": r["cartes"].get("annee", {}).get("nom"),
                      "univers": bloc_univers(n["jour"], n["mois"], date.year)},
            "mois": {"valeur": mp,
                     "en_un_mot": (corpus.lire("mois_detail", "mois_perso", mp) or {}).get("en_un_mot")},
        },
        "avis": theme["avis"],
        "limites": theme["limites"],
    })


@app.get("/api/lexique")
def api_lexique():
    """Le lexique de vulgarisation.

    Un nombre nu ne dit rien : « Le Cap 9 », « héritage 19 », « maison 10 »,
    « balsamique » sont opaques à qui n'y connaît rien. Le client s'en sert
    pour ne jamais afficher un terme technique sans son nom en français.
    """
    return jsonify(corpus.tables.get("lexique", {}))


@app.get("/api/corpus")
def api_corpus():
    """Ce que le corpus contient — Phase 1 l'affiche, plutôt que de le cacher."""
    return jsonify(corpus.inventaire())


@app.get("/api/conventions")
def api_conventions():
    """Les règles de calcul d'Align, publiées.

    C'est un angle mort du marché : deux conventions contradictoires coexistent
    en numérologie française (É = 5 comme E, ou é = 1 avec sa valeur propre),
    elles donnent des résultats DIFFÉRENTS pour le même nom, et aucune app ne
    dit laquelle elle applique. Ta Trame publie les siennes — c'est cohérent avec
    « déterministe » : reproductible ET auditable.

    Chaque règle dit sa source : ce qui est IMPRIMÉ dans un ouvrage, et ce
    que Ta Trame a TRANCHÉ là où les sources se taisent.
    """
    return jsonify({
        "accents": {
            "regle": "Transparents. É vaut 5, comme E. Idem è, ê, ë, ç, à, ù, ï.",
            "source": "imprimé",
            "detail": "C'est écrit noir sur blanc dans nos ouvrages de référence "
                      "(« é, è = e · ä = a · ç = c ») et leur propre exemple le confirme : "
                      "STÉPHANE = 34, un total qui n'est atteignable qu'avec É = 5.",
        },
        "trait_union": {
            "regle": "Ne fusionne pas. « Marie-Jeanne » compte pour deux unités "
                     "dont on additionne les totaux.",
            "source": "imprimé",
            "detail": "Spécifié dans nos ouvrages de référence. C'est ce qui fait "
                      "apparaître des sous-nombres qu'un mot unique masquerait.",
        },
        "apostrophes": {
            "regle": "Ignorées. « D'Artagnan » se calcule sur DARTAGNAN, en un seul mot.",
            "source": "tranché par Ta Trame",
            "detail": "Nos ouvrages de référence n'en parlent pas (aucune occurrence "
                      "sur 90 000 mots). L'apostrophe n'est pas un séparateur.",
        },
        "particules": {
            "regle": "Gardées, et soudées au nom qu'elles introduisent : "
                     "« de Gaulle » se calcule sur DEGAULLE.",
            "source": "tranché par Ta Trame",
            "detail": "Nos ouvrages de référence sont muets sur la graphie, mais leur "
                      "principe général tranche : ils exigent l'état civil EXACT — or "
                      "« de Gaulle » est l'état civil, « de » compris. "
                      "Rien n'est jeté. Une particule n'est pas un nom pour "
                      "autant : elle en introduit un, donc elle se soude, et l'unité de "
                      "calcul reste le nom civil entier. C'est la même règle que "
                      "l'apostrophe : élidée ou espacée, une particule se comporte pareil.",
        },
        "annee_personnelle": {
            "regle": "Bascule le 1er janvier, pas à l'anniversaire.",
            "source": "tranché par Ta Trame, appuyé sur les sources",
            "detail": "Une partie de nos ouvrages de référence l'affirme explicitement "
                      "(année civile), l'autre parle de « l'année en cours ». La carte "
                      "de l'année suit la même "
                      "horloge — les deux s'affichent ensemble. Le retour solaire, lui, "
                      "reste à l'anniversaire : c'est de l'astronomie, pas une convention. "
                      "Deux couches, deux horloges, qui s'additionnent sans se contredire.",
        },
        "mois_personnel": {
            "regle": "Ton année personnelle plus le numéro du mois, réduit. "
                     "Il bascule le 1er du mois.",
            "source": "tranché par Ta Trame",
            "detail": "À savoir : nos ouvrages de référence ne documentent pas le mois "
                      "personnel. L'un n'en parle nulle part, l'autre n'a aucun module de "
                      "prévision. La formule vient de la numérologie pythagoricienne "
                      "classique, où elle est standard et unanime. C'est donc un ajout "
                      "de Ta Trame, appuyé sur cette tradition commune plutôt que sur nos "
                      "ouvrages habituels. Le cycle de 9 mois ne se cale pas sur "
                      "les 12 du calendrier : il glisse d'un cran chaque année, donc un "
                      "même mois ne retombe jamais au même endroit.",
        },
        "annee_universelle": {
            "regle": "L'année civile réduite. 2026 vaut 1, comme pour tout le "
                     "monde. Ton écart à elle ne dépend que de ta date de "
                     "naissance, donc il est le même toute ta vie.",
            "source": "tranché par Ta Trame, appuyé sur la tradition commune",
            "detail": "L'année universelle (le climat collectif de l'époque) est "
                      "standard en numérologie pythagoricienne. Le lien avec "
                      "l'année personnelle est arithmétique et exact : l'année "
                      "personnelle est l'année universelle plus un décalage, "
                      "réduit — et ce décalage, réduit(jour + mois de naissance), "
                      "ne bouge jamais. Tu gardes le même nombre de crans "
                      "d'avance (ou de retard) sur ton époque, année après année. "
                      "Nos ouvrages de référence ne croisent pas les "
                      "deux couches : le croisement est un ajout de Ta Trame.",
        },
        "jour_personnel": {
            "regle": "Il n'y en a pas. Le jour vient du ciel.",
            "source": "tranché par Ta Trame",
            "detail": "Beaucoup d'apps proposent un « jour personnel » numérologique. "
                      "Ta Trame n'en a pas, et c'est délibéré : nos ouvrages de référence "
                      "n'en documentent aucun, et l'inventer serait de la doctrine maison. Ce "
                      "que tu lis chaque matin vient du ciel réel, qui bouge tout seul — "
                      "la Lune change de signe tous les deux jours et demi. C'est de là "
                      "que vient la variété, pas d'un calcul de plus.",
        },
        "carte_du_jour": {
            "regle": "La carte de naissance de la journée : quanti + mois + année, réduit vers 22.",
            "source": "tranché par Ta Trame",
            "detail": "Aucune des deux sources ne calcule de carte quotidienne. Ta Trame "
                      "prolonge la méthode de la carte de naissance à la journée — "
                      "exactement comme la carte de l'année la prolonge à l'année. Elle "
                      "change chaque jour, est la même pour tout le monde, toujours par "
                      "le même calcul. Cet arcane ne remplace pas "
                      "le ciel, il le colorie. La voix qui mène la journée reste le ciel "
                      "(voir le routeur) ; la carte du jour est un écho qui s'y ajoute. "
                      "« Le jour vient du ciel » reste vrai — la carte du jour ne le "
                      "contredit pas, elle s'y superpose.",
        },
        "carte_mineure_personnelle": {
            "regle": "Une carte MINEURE (parmi les 56, As et figures inclus) en plus de "
                     "la carte du jour universelle. La couleur (Bâtons/Coupes/Épées/"
                     "Deniers) vient de l'élément du signe où passe la Lune transit du "
                     "jour, partagée par tout le monde. Le rang (As, 2..10, Valet, "
                     "Cavalier, Reine, Roi) vient de l'écart entre le Soleil transit du "
                     "jour et TON Ascendant de naissance, divisé en 14 parts égales.",
            "source": "tranché par Ta Trame, sur une base Golden Dawn (Mathers, Book T, "
                      "1888, domaine public)",
            "detail": "Le Golden Dawn découpe le zodiaque à trois résolutions "
                      "superposées (décans de 10° pour les numérales, bandes de 20° "
                      "pour les figures, éléments pour les As) : un seul degré du ciel "
                      "appartient donc à plusieurs de ces couches à la fois, et aucune "
                      "source ne fournit de règle plate « un degré = une des 56 cartes ». "
                      "Ta Trame tranche avec deux axes, chacun porté par un astre "
                      "différent, pour que les 56 cartes restent toutes atteignables — "
                      "vérifié par calcul, pas supposé (voir moteur/mineurs.py). Cette "
                      "carte est personnelle et différente de la carte du jour "
                      "universelle (qui reste un majeur, calculé sur la date civile "
                      "seule, la même pour tout le monde) : les deux cohabitent, l'une "
                      "colore le climat commun, l'autre ta texture propre — toutes deux "
                      "issues du même calcul.",
        },
        "carte_majeure_personnelle": {
            "regle": "Un arcane majeur PERSONNEL chaque jour. Chaque jour, le ciel et "
                     "les nombres proposent un vivier de candidats : la planète du "
                     "transit dominant, le signe où elle parle, le signe du point natal "
                     "qu'elle touche, la planète lente en orb, l'élément de la Lune, la "
                     "carte de l'année, la carte de naissance. La carte montrée est "
                     "celle qu'on ne t'a pas montrée depuis le plus longtemps.",
            "source": "tranché par Ta Trame, sur une base Golden Dawn (Mathers, Book T, "
                      "1888, domaine public)",
            "detail": "Aucune source ne calcule de carte quotidienne personnelle — "
                      "convention Ta Trame, comme pour la carte du jour universelle. "
                      "Une main unique (le seul transit dominant) laisserait des "
                      "arcanes jamais montrés : un transit reste à l'orbe de ses "
                      "cibles natales, donc certaines cartes ne sortiraient jamais. "
                      "Le vivier fait tourner le jeu entier : les 22 arcanes sortent "
                      "en un an, vérifié par calcul, pas supposé "
                      "(_verif_majeure_perso.py). La rotation est déterministe : elle "
                      "rejoue la même fenêtre de récurrence que le transit dominant. "
                      "Chaque carte porte sa cause (« Mars parle aujourd'hui », « le "
                      "jour rejoue ta carte de naissance ») : elle colore la journée, "
                      "elle ne la remplace pas — le ciel mène, la carte échoit.",
        },
        "fil_du_jour": {
            "regle": "Un conseil de vie quotidien, choisi par le ciel. La maison où "
                     "passe la Lune donne le DOMAINE (le couple, l'argent, le travail, "
                     "la présence…) ; le transit dominant et la phase lunaire "
                     "choisissent l'entrée dans ce domaine.",
            "source": "imprimé (maisons) + tranché par Ta Trame (le reste)",
            "detail": "La correspondance maison → domaine de vie est classique et "
                      "imprimée : I = soi, II = ressources et argent, III = échanges et "
                      "communication, IV = foyer et racines, V = création et jeu, VI = "
                      "quotidien, santé et habitudes, VII = l'autre et le couple, VIII = "
                      "traversée et transformation, IX = sens et quête, X = métier, XI = "
                      "communauté, XII = retrait et intérieur. Ce que Ta Trame a TRANCHÉ : "
                      "que trois domaines « à processus » (création, quotidien, métier) "
                      "suivent le cycle des huit phases lunaires, et qu'ailleurs la "
                      "nuance vienne de la tonalité du transit dominant (fluide quand "
                      "l'aspect coule, tension quand il est dur). Les textes sont "
                      "distillés de nombreux ouvrages de développement personnel, "
                      "réécrits dans la voix de Ta Trame : les concepts sont repris, jamais "
                      "leur prose. Comme pour le reste, la variété vient du mouvement "
                      "réel de la Lune, qui change de maison tous les deux jours et "
                      "demi.",
        },
        "personologie": {
            "regle": "Le signe se découpe en 48 sous-périodes (cuspide d'entrée, "
                     "3 semaines, cuspide de sortie) qui l'affinent sans le "
                     "remplacer. L'axe des nœuds lunaires (le nœud sud, l'acquis ; "
                     "le nœud nord, le cap) donne une couche « d'où tu viens, où "
                     "tu vas », lue par signe.",
            "source": "structure reprise d'un système classique, vocabulaire et "
                      "textes tranchés par Ta Trame",
            "detail": "Le découpage de l'année en 48 périodes (12 cuspides de "
                      "±3,5° + 36 semaines de ~7,67°, une convention que Ta Trame "
                      "fixe elle-même) est une idée structurelle ancienne, mais "
                      "aucun nom ni texte d'un ouvrage n'est repris : Ta Trame "
                      "écrit son propre vocabulaire, à partir du sens "
                      "astrologique de chaque position, jamais des textes d'une "
                      "source. L'axe des nœuds est de l'astronomie pure (les "
                      "nœuds moyens de la Lune, déjà calculés dans le thème) : "
                      "le nœud sud n'est jamais présenté comme un défaut à fuir, "
                      "ni le nœud nord comme une obligation — les deux "
                      "s'intègrent, comme tout le reste chez Ta Trame, ils "
                      "s'additionnent.",
        },
        "annee_chinoise": {
            "regle": "Commence à Li Chun (立春, le « début du printemps »), fixé "
                     "au 4 février. Un natif d'avant cette date porte l'animal de "
                     "l'année précédente.",
            "source": "tranché par Ta Trame, appuyé sur Walters",
            "detail": "Le début de l'année chinoise a « autant que cinq choix "
                      "possibles » selon Walters. La majorité des astrologues "
                      "retient le calendrier SOLAIRE (Li Chun, début février), pas "
                      "le Nouvel An lunaire — c'est le choix de Ta Trame. ⚠️ La date "
                      "exacte de Li Chun DÉRIVE entre le 3 et le 5 février selon "
                      "l'année (Walters : ~5 février au début du XXe siècle, ~3 à "
                      "la fin du XXIe). Ta Trame la fixe au 4 février : une "
                      "approximation stable qui ne peut décaler que les natifs à un "
                      "jour près de la frontière. Le pilier du JOUR, lui, est "
                      "vérifié au calendrier de Joey Yap.",
        },
        "maisons": {
            "regle": "Placidus, avec repli sur Porphyry au-delà du cercle polaire.",
            "source": "consensus des ouvrages",
            "detail": "Les angles (Ascendant, Milieu du Ciel) sont identiques dans tous "
                      "les systèmes : seules les cuspides intermédiaires varient. "
                      "Au-delà du cercle polaire, Placidus n'est pas défini "
                      "mathématiquement — le repli est annoncé, jamais silencieux.",
        },
        "ephemerides": {
            "regle": "DE440s (JPL/NASA), positions apparentes, zodiaque tropical.",
            "source": "domaine public",
            "detail": "Le fichier est vendorisé et vérifié par empreinte au démarrage : "
                      "un fichier différent donnerait des thèmes différents, en silence. "
                      "Précision : les angles sont exacts à 0,000001° contre la référence "
                      "du métier, soit très en dessous du seuil astrologique (1 minute d'arc).",
        },
        "determinisme": {
            "regle": "Chaque lecture vient d'un texte écrit à l'avance, pour ton profil "
                     "exact et la date du jour.",
            "source": "conception",
            "detail": "Même profil + même date = même lecture, toujours — sans tirage "
                      "aléatoire, sans modèle de langage, sans appel réseau au moment de "
                      "la lecture. Les textes sont rédigés à l'avance ; l'app ne fait que "
                      "les lire. La variété vient du ciel réel, qui bouge tout seul — la "
                      "Lune change de signe tous les deux jours et demi.",
        },
    })


@app.get("/api/bundle/<profil_id>")
def api_bundle(profil_id):
    """Tout le démarrage de l'app en UNE réponse — lexique, conventions,
    jour, aperçu, portrait et ciel.

    Avant, la page du Jour déclenchait 6-7 requêtes distinctes, chacune un
    aller-retour transatlantique, chacune recalculant (avant mémoïsation) le
    même thème. Le bundle réunit le tout en un seul voyage. Il appelle les
    routes elles-mêmes : une seule source de vérité, zéro duplication de la
    logique de construction — ce que le bundle dit est EXACTEMENT ce que
    chaque vue seule dirait. Les calculs sont mémoïsés (voir _jour_pour et
    _theme_pour) : la première demande paie la physique, les suivantes lisent.

    `?date=` traverse (rejeu d'une journée, comme chaque route seule).
    """
    profil = _charger(profil_id)
    if not profil:
        return jsonify({"erreur": "profil inconnu"}), 404
    return jsonify({
        "lexique": api_lexique().get_json(),
        "conventions": api_conventions().get_json(),
        "jour": api_jour(profil_id).get_json(),
        "apercu": api_apercu(profil_id).get_json(),
        "portrait": api_portrait(profil_id).get_json(),
        "ciel": api_ciel(profil_id).get_json(),
    })


@app.get("/sw.js")
def service_worker():
    """Servi à la RACINE (pas `/static/sw.js`) : la portée d'un service worker
    est le dossier qui le sert — sous `/static/`, il ne pourrait contrôler que
    `/static/`, jamais l'app elle-même. Le piège classique du service worker
    enregistré avec une portée trop étroite."""
    return app.send_static_file("sw.js")


@app.get("/api/notifications/cle-publique")
def api_notifications_cle_publique():
    v = _vapid()
    if not v:
        return jsonify({"erreur": "clés VAPID non générées (scripts/generer_cles_vapid.py)"}), 503
    return jsonify({"cle": _cle_publique_navigateur(v)})


@app.get("/api/notifications/<profil_id>")
def api_notifications_lire(profil_id):
    """L'état du réglage — les trois créneaux et si un abonnement existe. Jamais
    l'abonnement brut lui-même (le client n'en a pas besoin pour afficher le
    panneau, et ce n'est pas à lui de le revoir)."""
    if not _charger(profil_id):
        return jsonify({"erreur": "profil inconnu"}), 404
    prefs = notif.lire(profil_id)
    return jsonify({"creneaux": prefs["creneaux"], "abonne": bool(prefs.get("subscription"))})


def _valider_creneaux(brut):
    """Ne garde que des réglages sûrs : trois créneaux, `actif` booléen, `heure`
    entière 0-23, domaine du midi connu. Un réglage hors-bornes venu du client
    ne doit jamais s'écrire tel quel — on part des défauts et on n'accepte que
    ce qui est valide (états invalides impossibles à stocker)."""
    brut = brut or {}
    out = notif.defaut()["creneaux"]
    domaines_ok = set(J.MAISON_DOMAINE.values())
    for creneau in notif.CRENEAUX:
        c = brut.get(creneau) or {}
        if "actif" in c:
            out[creneau]["actif"] = bool(c["actif"])
        heure = c.get("heure")
        if isinstance(heure, int) and 0 <= heure <= 23:
            out[creneau]["heure"] = heure
    dom = (brut.get("midi") or {}).get("domaine")
    if dom in domaines_ok:
        out["midi"]["domaine"] = dom
    return out


@app.put("/api/notifications/<profil_id>")
def api_notifications_maj(profil_id):
    """Enregistre les réglages des trois rappels et l'abonnement push du navigateur.

    Fichier séparé de l'identité du profil (voir `moteur/notifications.py`) —
    une édition du nom ou de la date de naissance ne touche jamais ceci.
    """
    if not _charger(profil_id):
        return jsonify({"erreur": "profil inconnu"}), 404
    d = request.get_json(force=True) or {}
    prefs = notif.lire(profil_id)
    prefs["creneaux"] = _valider_creneaux(d.get("creneaux"))
    un_actif = any(prefs["creneaux"][c]["actif"] for c in notif.CRENEAUX)
    if un_actif:
        prefs["subscription"] = d.get("subscription") or prefs.get("subscription")
        prefs["fuseau_notif"] = d.get("fuseau_notif") or prefs.get("fuseau_notif")
    else:
        # Tout désactivé : on efface l'abonnement plutôt que de le garder inerte —
        # une réactivation redemandera la permission proprement.
        prefs["subscription"] = None
    notif.ecrire(profil_id, prefs)
    return jsonify({"ok": True, "abonne": bool(prefs.get("subscription")),
                    "creneaux": prefs["creneaux"]})


def _envoyer_push(profil_id, subscription, contenu):
    """Envoie une notification, ou efface proprement l'abonnement en cause.

    `contenu` est le dict renvoyé par `_contenu_rappel` : `{titre, corps, carte,
    domaine?}`. `carte` (et `domaine` pour le midi) voyagent dans le payload
    pour que le service worker, au clic, ouvre l'app DIRECTEMENT sur cette carte
    en plein écran (`/?carte=…`) — voir static/sw.js.

    ⚠️ `pywebpush` peut échouer de plusieurs façons AVANT même la requête
    réseau (abonnement corrompu, clés mal encodées) — pas seulement via
    `WebPushException` (410 Gone, permission révoquée côté navigateur). On
    attrape large, DÉLIBÉRÉMENT : le job du scheduler itère TOUS les profils
    actifs, et un seul abonnement en mauvais état ne doit jamais empêcher
    l'envoi aux autres.
    """
    v = _vapid()
    if not v:
        return
    payload = {"titre": contenu["titre"], "corps": contenu["corps"],
               "carte": contenu["carte"], "domaine": contenu.get("domaine"),
               "profil": profil_id}  # pour rouvrir le BON compte au clic (multi-profils)
    try:
        webpush(
            subscription_info=subscription,
            data=json.dumps(payload, ensure_ascii=False),
            vapid_private_key=v,
            vapid_claims=dict(VAPID_CLAIMS),
        )
    except Exception as e:
        print(f"[notifications] échec d'envoi pour {profil_id!r}, "
              f"abonnement effacé : {e!r}")
        prefs = notif.lire(profil_id)
        prefs["subscription"] = None
        notif.ecrire(profil_id, prefs)


#: Le titre affiché en tête de la notification, par créneau — ce que la personne
#: voit d'un coup d'œil sur son écran verrouillé.
_TITRE_RAPPEL = {"matin": "Ton jour", "midi": "Le fil du jour", "soir": "À méditer"}


def _texte_domaine(jour_result, domaine):
    """La perle du « fil du jour » pour un domaine choisi — même résolution que
    la route Explorer (`api_explorer`), en process. None si le corpus n'a rien."""
    return _fil_resolu(jour_result["jour"], domaine,
                       dt.date.fromisoformat(jour_result["date"]))


def _fil_servis(j, domaine):
    """Les textes du Fil que le corpus sert pour ce domaine ce jour-là, une
    par piste (rapide, lente, socle, base — voir `J.fil_pistes`)."""
    servis = []
    for piste in J.fil_pistes(domaine, j.get("dominante"), j.get("potentiel"), j.get("phase")):
        for cle in piste:
            texte = corpus.lire("fil", cle)
            if texte:
                servis.append(texte)
                break
    return servis


def _fil_resolu(j, domaine, date):
    """LE texte du Fil pour ce domaine à cette date : la date tourne entre les
    pistes servies. Source unique du Fil du jour, d'Explorer et du Journal."""
    servis = _fil_servis(j, domaine)
    return servis[J.fil_rotation(date, len(servis))] if servis else None
    return None


def _contenu_rappel(profil, date_loc, creneau, prefs):
    """Le corps du rappel + le TYPE de carte à ouvrir au clic, pour ce créneau.

    Réutilise `_jour_pour` — le même calcul que `/api/jour` — pour que le
    contenu envoyé soit EXACTEMENT celui que l'app afficherait, jamais une
    version divergente calculée en double. Renvoie None si le corpus n'a rien
    à dire ce jour-là pour ce créneau : on saute en silence, jamais de
    notification vide ou bancale.
    """
    d = _jour_pour(profil, date_loc)
    if not d.get("complet"):
        return None
    if creneau == "matin":                    # Le conseil du matin (même que la carte d'accueil)
        t = d["titre"] or {}
        corps = t.get("amorce") or t.get("geste")   # le pas du jour, comme la carte
        carte = {"carte": "jour"}
    elif creneau == "soir":                    # À méditer = la pensée du soir du transit
        corps = (d["textes"].get("transit") or {}).get("pensee_soir")
        carte = {"carte": "mediter"}
    elif creneau == "midi":                    # Fil du jour, sur le domaine choisi
        domaine = notif.domaine_midi(prefs)
        corps = (_texte_domaine(d, domaine) or {}).get("miroir")
        carte = {"carte": "domaine", "domaine": domaine}
    else:
        return None
    if not corps:
        return None
    return {"titre": _TITRE_RAPPEL[creneau], "corps": corps, **carte}


def _a_ouvert_aujourdhui(profil_id, date_loc, fuseau):
    """Le profil a-t-il déjà touché l'app aujourd'hui (à SON heure locale) ?

    Sert au rappel du matin : inutile de notifier « voici ta carte du jour » à
    quelqu'un qui l'a déjà ouverte. Lit le journal d'activité déjà en place
    (data/activite.jsonl) — aucune plomberie nouvelle.
    """
    zone = TEMPS.fuseau(fuseau) if fuseau else dt.timezone.utc
    for e in _lire_activite():
        if e.get("profil") != profil_id:
            continue
        try:
            t = dt.datetime.fromisoformat(e["t"])
        except (KeyError, ValueError):
            continue
        if t.astimezone(zone).date() == date_loc:
            return True
    return False


def _envoyer_rappels():
    """Le job du scheduler : à chaque tick, quels créneaux doivent partir
    MAINTENANT (à l'heure locale de chacun), sans doublon, et — pour le matin —
    seulement si l'app n'a pas déjà été ouverte aujourd'hui.
    """
    maintenant = dt.datetime.now(dt.timezone.utc)
    for profil_id in notif.profils_actifs():
        prefs = notif.lire(profil_id)
        a_envoyer = notif.creneaux_a_envoyer(profil_id, prefs, maintenant)
        if not a_envoyer:
            continue
        fuseau = prefs.get("fuseau_notif")
        date_loc = notif.date_locale(maintenant, fuseau)
        date_iso = date_loc.isoformat()
        profil = _charger(profil_id)
        if not profil or not profil.get("complet"):
            continue
        for creneau in a_envoyer:
            # Le matin s'efface si la personne a déjà ouvert l'app aujourd'hui.
            if creneau == "matin" and _a_ouvert_aujourdhui(profil_id, date_loc, fuseau):
                continue
            contenu = _contenu_rappel(profil, date_loc, creneau, prefs)
            if not contenu:
                continue
            _envoyer_push(profil_id, prefs["subscription"], contenu)
            prefs = notif.marquer_envoye(prefs, creneau, date_iso)
            notif.ecrire(profil_id, prefs)


def _demarrer_scheduler():
    """Un scheduler IN-PROCESS suffit : le serveur tourne en un seul process
    long-lived (`run.sh` fait `exec`, pas de reloader ni de multi-workers,
    voir `.claude/launch.json`) — pas besoin de cron externe.

    ⚠️ Appelé uniquement depuis `if __name__ == "__main__":`, jamais à
    l'import du module — `tests/test_profils.py` importe `app`, et un import
    ne doit jamais démarrer un thread d'arrière-plan en silence.
    """
    sched = BackgroundScheduler(timezone="UTC")
    sched.add_job(_envoyer_rappels, "interval", minutes=10, id="rappels_du_jour")
    sched.start()
    return sched


# --------------------------------------------------------- accès admin
#
# Martin est admin de DEUX façons : (1) connecté à son compte dans l'app
# (COMPTE_ADMIN déverrouillé dans la session — le cas normal, un lien apparaît
# dans l'app), ou (2) le mot de passe admin (REPLI, depuis un appareil où il
# n'est pas connecté — voir la page de login /admin).

from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
# Jeton d'accès admin de COURTE durée, signé avec SECRET_KEY. Sert à contourner
# un bug des PWA iOS installées : les cookies de session posés par `fetch` ne
# sont pas toujours transmis lors d'une NAVIGATION de page (clic de lien vers
# /admin) — la session marche pour l'API mais pas pour /admin. L'app (qui parle
# en fetch, où la session FONCTIONNE) demande un jeton à /api/admin/jeton, puis
# ouvre /admin?t=<jeton>. Le jeton voyage dans l'URL, indépendant du cookie.
_admin_serializer = URLSafeTimedSerializer(SECRET_KEY, salt="admin-bord")
_JETON_ADMIN_TTL = 600   # 10 min : le temps d'ouvrir le tableau de bord


def _jeton_admin_valide(t):
    if not t:
        return False
    try:
        return _admin_serializer.loads(t, max_age=_JETON_ADMIN_TTL) == "ok"
    except (BadSignature, SignatureExpired):
        return False


def _session_est_admin():
    """Admin via la SESSION (cookie) — fiable pour les appels fetch de l'app."""
    return bool(session.get("admin_ok")
                or COMPTE_ADMIN in (session.get("deverrouilles") or []))


def _est_admin():
    """Admin via la session OU un jeton valide en query (?t=) — voir plus haut."""
    return _session_est_admin() or _jeton_admin_valide(request.args.get("t"))


@app.get("/api/admin/jeton")
def api_admin_jeton():
    """L'app (connectée à SON compte, session fetch valide) réclame un jeton
    d'accès au tableau de bord, à passer dans l'URL de /admin."""
    if not _session_est_admin():
        return jsonify({"erreur": "non-admin"}), 403
    return jsonify({"jeton": _admin_serializer.dumps("ok")})


# --------------------------------------------------------- journal d'activité
#
# Qui se connecte, quand, combien de temps, et quelles SECTIONS sont visitées.
# Données PERSONNELLES (Loi 25) : journal minimal, append-only, à part des
# profils, jamais committé (voir .gitignore). Une ligne JSON par événement :
#   {t, profil, nom, type: 'ouverture'|'nav'|'ping', vue}
# Le frontend l'alimente (journalActivite) : 'ouverture' au démarrage, 'nav' à
# chaque changement de section (pour la popularité des sections), 'ping' toutes
# les 60 s tant que l'app est au premier plan (pour estimer la DURÉE). Le
# serveur horodate et n'accepte que d'une session déverrouillée (pas un
# formulaire ouvert au monde).

# Dans son propre sous-dossier (pas un fichier nu sous data/) pour pouvoir
# monter un volume Coolify PERSISTANT dessus (voir DEPLOIEMENT.md) — sans ça,
# chaque redéploiement efface le journal (vécu, 2026-08-29 : activité et
# commentaires disparus après plusieurs déploiements le même jour).
ACTIVITE_PATH = RACINE / "data" / "activite" / "activite.jsonl"
#: Coupure de session : au-delà de ce silence, on considère une NOUVELLE session.
SESSION_TROU_MIN = 5


@app.post("/api/activite")
def api_activite():
    if not (session.get("deverrouilles") or []):
        return ("", 204)                 # pas connecté : on ignore, sans erreur
    body = request.get_json(silent=True) or {}
    type_ = (body.get("type") or "").strip()[:20]
    if type_ not in ("ouverture", "nav", "ping"):
        return ("", 204)
    profil = (body.get("profil") or "").strip()[:80]
    ligne = {
        "t": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "profil": profil,
        "nom": (_charger(profil) or {}).get("nom_affiche", "") if profil else "",
        "type": type_,
        "vue": (body.get("vue") or "").strip()[:40],
    }
    try:
        ACTIVITE_PATH.parent.mkdir(parents=True, exist_ok=True)
        with ACTIVITE_PATH.open("a", encoding="utf-8") as f:
            f.write(json.dumps(ligne, ensure_ascii=False) + "\n")
    except OSError:
        pass                             # jamais bloquer l'app pour du journal
    return ("", 204)


def _lire_activite():
    if not ACTIVITE_PATH.exists():
        return []
    lignes = []
    for l in ACTIVITE_PATH.read_text(encoding="utf-8").splitlines():
        l = l.strip()
        if not l:
            continue
        try:
            lignes.append(json.loads(l))
        except json.JSONDecodeError:
            continue
    return lignes


def _synthese_activite():
    """Agrège le journal : par testeur (dernière visite, nb de sessions, temps
    total estimé, en ligne ?, DÉTAIL DE LA DERNIÈRE SESSION) + popularité
    GLOBALE des sections."""
    evts = _lire_activite()
    par_profil = {}
    sections = {}
    for e in evts:
        pid = e.get("profil") or "?"
        par_profil.setdefault(pid, {"nom": e.get("nom") or pid, "evts": []})
        try:
            t = dt.datetime.fromisoformat(e["t"])
        except (KeyError, ValueError):
            continue
        par_profil[pid]["evts"].append(
            {"t": t, "type": e.get("type") or "", "vue": e.get("vue") or ""})
        if e.get("nom"):
            par_profil[pid]["nom"] = e["nom"]
        if e.get("type") == "nav" and e.get("vue"):
            sections[e["vue"]] = sections.get(e["vue"], 0) + 1

    maintenant = dt.datetime.now(dt.timezone.utc)
    trou = dt.timedelta(minutes=SESSION_TROU_MIN)

    def duree_s(session):
        """Durée estimée : du 1er au dernier événement ; un seul événement
        compte pour 1 min (même règle que le temps total)."""
        return max((session[-1]["t"] - session[0]["t"]).total_seconds(), 60)

    def sections_de(session):
        """Les sections d'une session, dans l'ordre, sans doublon consécutif."""
        vues = []
        for e in session:
            if e["type"] == "nav" and e["vue"] and (not vues or vues[-1] != e["vue"]):
                vues.append(e["vue"])
        return vues

    testeurs = []
    for pid, d in par_profil.items():
        evts_p = sorted(d["evts"], key=lambda e: e["t"])
        if not evts_p:
            continue
        # Découpe en sessions : un trou > SESSION_TROU_MIN ouvre une session.
        sessions, courant = [], [evts_p[0]]
        for prec, cur in zip(evts_p, evts_p[1:]):
            if cur["t"] - prec["t"] > trou:
                sessions.append(courant); courant = [cur]
            else:
                courant.append(cur)
        sessions.append(courant)
        derniere = evts_p[-1]["t"]
        testeurs.append({
            "nom": d["nom"], "profil": pid,
            "derniere": derniere, "nb_sessions": len(sessions),
            "total_min": round(sum(duree_s(s) for s in sessions) / 60),
            "en_ligne": (maintenant - derniere) < dt.timedelta(minutes=2),
            # Ce que Martin veut lire sous « dernière visite » : combien de
            # temps la personne est restée CE jour-là, et dans quelles sections.
            "derniere_session_min": round(duree_s(sessions[-1]) / 60),
            "derniere_session_sections": sections_de(sessions[-1]),
        })
    testeurs.sort(key=lambda x: x["derniere"], reverse=True)
    sections_tri = sorted(sections.items(), key=lambda kv: kv[1], reverse=True)
    return testeurs, sections_tri


# --------------------------------------------------------- commentaires bêta
#
# Un mot rapide pour Martin (bug, idée, impression), jamais visible des autres
# utilisateurs — lu uniquement via /admin/commentaires, gardé par le mot de
# passe admin (même secret que /activer et /reinitialiser-mdp).

# Même raison que ACTIVITE_PATH ci-dessus : sous-dossier dédié pour le volume
# Coolify persistant, pas un fichier nu sous data/.
COMMENTAIRES_PATH = RACINE / "data" / "commentaires" / "commentaires.json"


def _lire_commentaires():
    if not COMMENTAIRES_PATH.exists():
        return []
    try:
        return json.loads(COMMENTAIRES_PATH.read_text(encoding="utf-8")).get("entries", [])
    except json.JSONDecodeError:
        return []


def _ecrire_commentaires(entries):
    COMMENTAIRES_PATH.parent.mkdir(parents=True, exist_ok=True)
    _ecrire(COMMENTAIRES_PATH, {"entries": entries})


@app.post("/api/commentaire")
def api_commentaire():
    """{texte, profil, nom_affiche, vue} — exige d'être connecté à UN compte
    (n'importe lequel) : pas un formulaire ouvert au monde entier sans lien
    avec l'app, mais aucune vérification de PROPRIÉTÉ du profil déclaré (un
    champ de contexte facultatif, pas une donnée sensible)."""
    if not (session.get("deverrouilles") or []):
        return jsonify({"erreur": "verrouille"}), 401
    body = request.get_json(silent=True) or {}
    texte = (body.get("texte") or "").strip()[:4000]
    if not texte:
        return jsonify({"erreur": "Le commentaire est vide."}), 400
    entries = _lire_commentaires()
    entries.append({
        "id": f"c{len(entries) + 1:04d}-{secrets.token_hex(3)}",
        "texte": texte,
        "profil": (body.get("profil") or "").strip()[:80],
        "nom_affiche": (body.get("nom_affiche") or "").strip()[:120],
        "vue": (body.get("vue") or "").strip()[:40],
        "cree_le": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "lu": False,
    })
    _ecrire_commentaires(entries)
    return jsonify({"ok": True})


_ADMIN_COMMENTAIRES_TPL = """<!doctype html><html lang="fr"><head><meta charset="utf-8">
<title>Commentaires — Ta Trame</title>
<style>
body{font-family:-apple-system,sans-serif;max-width:720px;margin:40px auto;padding:0 20px;
  background:#141110;color:#eee}
.c{border:1px solid #333;border-radius:10px;padding:14px 16px;margin-bottom:14px}
.c.non-lu{border-color:#e9d494}
.meta{font-size:12px;color:#999;margin-bottom:8px}
.texte{white-space:pre-wrap;line-height:1.5}
a{color:#e9d494}
input,button{font:inherit;padding:8px 10px;border-radius:6px;border:1px solid #333;
  background:#1c1918;color:#eee}
button{background:#e9d494;color:#141110;border:none;cursor:pointer;padding:8px 12px}
details{margin-bottom:24px;font-size:14px;color:#bbb}
details form{margin-top:10px;display:flex;gap:8px;flex-wrap:wrap;align-items:center}
.ok{color:#9fd49f}
.onglets{margin-bottom:18px}
.onglets a{margin-right:16px}
</style></head><body>
<div class="onglets"><a href="/">← Ta Trame</a> · <a href="/admin?t={{ jeton }}">📊 Tableau de bord</a> · <b>Commentaires</b></div>
<h2>Commentaires bêta ({{ entries|length }})</h2>
<details{{ ' open' if maj else '' }}>
  <summary>Changer le mot de passe admin</summary>
  {% if maj %}<p class="ok">Mot de passe changé.</p>{% endif %}
  <form method="post" action="/admin/mot-de-passe">
    <input type="password" name="nouveau_mdp" placeholder="Nouveau mot de passe" autofocus>
    <button>Changer</button>
  </form>
</details>
{% for e in entries %}
<div class="c {{ 'non-lu' if not e.lu else '' }}">
  <div class="meta">{{ e.nom_affiche or e.profil or 'anonyme' }} · {{ e.vue or '?' }} · {{ e.cree_le }}
    {% if not e.lu %} · <a href="?lu={{ e.id }}&t={{ jeton }}">marquer lu</a>{% endif %}
    · <a href="?supprimer={{ e.id }}&t={{ jeton }}" onclick="return confirm('Supprimer ce commentaire ?')">supprimer</a></div>
  <div class="texte">{{ e.texte }}</div>
</div>
{% else %}
<p>Aucun commentaire pour l'instant.</p>
{% endfor %}
</body></html>"""

_ADMIN_LOGIN_TPL = """<!doctype html><html lang="fr"><head><meta charset="utf-8">
<title>Commentaires — Ta Trame</title>
<style>body{font-family:-apple-system,sans-serif;max-width:420px;margin:80px auto;
  padding:0 20px;background:#141110;color:#eee}
input,button{font:inherit;padding:9px 11px;border-radius:6px;border:1px solid #333;
  background:#1c1918;color:#eee;width:100%;margin-top:8px}
button{background:#e9d494;color:#141110;border:none;cursor:pointer}</style>
a{color:#e9d494}</style>
</head><body><p><a href="/">← Retour à Ta Trame</a></p>
<p>Mot de passe admin <small style="color:#999">(inutile si tu es connecté à ton compte)</small></p>
<form method="post"><input type="password" name="mdp" autofocus>
<button>Entrer</button></form></body></html>"""


@app.route("/admin/commentaires", methods=["GET", "POST"])
def admin_commentaires():
    """Réservé à Martin. Connexion par FORMULAIRE POST (le mot de passe ne
    doit jamais apparaître dans l'URL — visible dans l'historique du
    navigateur, les logs serveur, un partage d'écran) : une fois validé, un
    simple drapeau de session (`admin_ok`) tient la porte ouverte, comme la
    connexion normale d'un compte. Rendu server-side, aucun JS : Jinja
    échappe le texte des commentaires automatiquement (auto-escaping par
    défaut) — pas de risque d'injection depuis un mot laissé par un testeur."""
    if request.method == "POST":
        if request.form.get("mdp") == ADMIN_PASSWORD:
            session["admin_ok"] = True
            session.permanent = True
        return redirect("/admin/commentaires")
    if not _est_admin():
        return render_template_string(_ADMIN_LOGIN_TPL), 403
    jeton = request.args.get("t", "")
    lu_id = request.args.get("lu")
    supprimer_id = request.args.get("supprimer")
    entries = _lire_commentaires()
    if lu_id:
        for e in entries:
            if e["id"] == lu_id:
                e["lu"] = True
        _ecrire_commentaires(entries)
        return redirect(f"/admin/commentaires?t={jeton}")
    if supprimer_id:
        _ecrire_commentaires([e for e in entries if e.get("id") != supprimer_id])
        return redirect(f"/admin/commentaires?t={jeton}")
    entries.sort(key=lambda e: e.get("cree_le", ""), reverse=True)
    return render_template_string(_ADMIN_COMMENTAIRES_TPL, entries=entries,
                                   maj=request.args.get("maj"), jeton=jeton)


# La page d'admin du journal : l'état de chaque note face au rattrapage
# rétroactif — ce que Martin a sous la main quand une note « ne montre que
# l'action » : quelle note, quel geste, le rattrapage l'a-t-il regreffé, dans
# quel carnet, et un bouton pour relancer à chaud (sans redéploiement). Fragments
# seulement : un outil de diagnostic, pas une relecture des carnets.

_ADMIN_JOURNAL_TPL = """<!doctype html><html lang="fr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Journal — Ta Trame</title>
<style>
body{font-family:-apple-system,sans-serif;max-width:900px;margin:34px auto;padding:0 20px;
  background:#141110;color:#eee}
a{color:#e9d494}
.onglets{margin-bottom:18px}.onglets a{margin-right:16px}
h2{margin:26px 0 12px}
button{font:inherit;padding:8px 14px;border-radius:6px;border:none;cursor:pointer;
  background:#e9d494;color:#141110;margin-top:10px}
table{width:100%;border-collapse:collapse;font-size:13.5px;margin-top:14px}
th,td{text-align:left;padding:8px 8px;border-bottom:1px solid #2a2622;vertical-align:top}
th{color:#999;font-weight:600;font-size:11px;text-transform:uppercase;letter-spacing:.05em}
.etat-ok{color:#8fbf7f}.etat-ko{color:#d98a7a}.etat-neutre{color:#999}
.extrait{color:#bbb;font-size:12.5px}
.bandeau{background:#1c1918;border:1px solid #2a2622;border-radius:8px;padding:10px 14px;margin:14px 0}
</style>
</head><body>
<p class="onglets"><a href="/">← Ta Trame</a> · <a href="/admin/commentaires{% if jeton %}?t={{ jeton }}{% endif %}">Commentaires</a> · <b>Journal</b></p>
<h2>Journal — le rattrapage rétroactif</h2>
<div class="bandeau">
  {{ totals.notes }} note(s) à crayon · <b class="etat-ok">{{ totals.avec_miroir }} complète(s)</b> ·
  <b class="etat-ko">{{ totals.introuvables }} geste(s) introuvable(s)</b> ·
  {{ totals.tirages }} tirage(s) · {{ totals.sans_source }} sans message d'origine
  {% if fait %}<br><small>Dernière relance : {{ fait }} note(s) complétée(s) à l'instant.</small>{% endif %}
</div>
<form method="post"><button type="submit">Relancer le rattrapage maintenant</button></form>
<table>
<tr><th>Carnet</th><th>Profil</th><th>Date</th><th>Source</th><th>État</th><th>Geste (extrait)</th><th>Miroir (extrait)</th></tr>
{% for l in lignes %}
<tr>
  <td>{{ l.carnet }}</td>
  <td class="{{ l.profil_classe }}">{{ l.profil_etat }}</td>
  <td>{{ l.date }}</td>
  <td>{{ l.source or '—' }}</td>
  <td class="{{ l.classe }}">{{ l.etat }}</td>
  <td class="extrait">{{ l.geste }}</td>
  <td class="extrait">{{ l.miroir }}</td>
</tr>
{% else %}
<p>Aucune note pour l'instant.</p>
{% endfor %}
</table>
</body></html>"""


@app.route("/admin/journal", methods=["GET", "POST"])
def admin_journal():
    """Réservé à Martin — même porte que /admin/commentaires (formulaire POST,
    drapeau de session, jeton ?t= accepté). Le bouton de relance exécute
    completer_journal_retro() dans le conteneur VIVANT : regreffer une note
    ne doit pas attendre le prochain déploiement."""
    jeton = request.args.get("t", "")
    if request.method == "POST":
        if request.form.get("mdp") == ADMIN_PASSWORD:
            session["admin_ok"] = True
            session.permanent = True
            return redirect(f"/admin/journal?t={jeton}")
        if not _est_admin():
            return render_template_string(_ADMIN_LOGIN_TPL), 403
        fait = completer_journal_retro()
        return redirect(f"/admin/journal?t={jeton}&fait={fait}")
    if not _est_admin():
        return render_template_string(_ADMIN_LOGIN_TPL), 403
    lignes = []
    totals = {"notes": 0, "avec_miroir": 0, "introuvables": 0,
              "sans_source": 0, "tirages": 0}
    for chemin in sorted(JOURNAL.glob("*.json")):
        try:
            entrees = json.loads(chemin.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if not isinstance(entrees, list):
            continue
        carnet = chemin.stem
        profil = _charger(carnet)
        if profil is None:
            profil_etat, profil_classe = "absent", "etat-ko"
        elif not profil.get("complet"):
            profil_etat, profil_classe = "incomplet", "etat-ko"
        else:
            profil_etat, profil_classe = "✓", "etat-ok"
        for e in sorted(entrees, key=lambda x: x.get("cree_le", ""), reverse=True):
            if not isinstance(e, dict) or e.get("objectif"):
                continue                        # un objectif n'a pas de message d'origine
            geste = (e.get("source_texte") or "").strip()
            miroir = (e.get("source_miroir") or "").strip()
            if e.get("tirage"):
                etat, classe = "tirage (résumé embarqué)", "etat-neutre"
                totals["tirages"] += 1
            elif not e.get("source_nom") or not geste:
                etat, classe = "sans message d'origine", "etat-neutre"
                totals["sans_source"] += 1
            elif miroir:
                etat, classe = "complète", "etat-ok"
                totals["avec_miroir"] += 1
            else:
                etat, classe = "GESTE INTROUVABLE", "etat-ko"
                totals["introuvables"] += 1
            if e.get("source_nom") and geste and not e.get("tirage"):
                totals["notes"] += 1
            lignes.append({
                "carnet": carnet,
                "profil_etat": profil_etat, "profil_classe": profil_classe,
                "date": (e.get("cree_le") or "")[:16].replace("T", " "),
                "source": e.get("source_nom") or "",
                "etat": etat, "classe": classe,
                "geste": geste[:70] + ("…" if len(geste) > 70 else ""),
                "miroir": (miroir[:70] + ("…" if len(miroir) > 70 else "")) if miroir else "—",
            })
    lignes.sort(key=lambda l: l["date"], reverse=True)
    return render_template_string(_ADMIN_JOURNAL_TPL, lignes=lignes,
                                   totals=totals, fait=request.args.get("fait"),
                                   jeton=jeton)


_ADMIN_BORD_TPL = """<!doctype html><html lang="fr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Tableau de bord — Ta Trame</title>
<style>
body{font-family:-apple-system,sans-serif;max-width:760px;margin:34px auto;padding:0 20px;
  background:#141110;color:#eee}
a{color:#e9d494}
.onglets{margin-bottom:18px}.onglets a{margin-right:16px}
h2{margin:26px 0 12px}
table{width:100%;border-collapse:collapse;font-size:14px}
th,td{text-align:left;padding:9px 8px;border-bottom:1px solid #2a2622}
th{color:#999;font-weight:600;font-size:12px;text-transform:uppercase;letter-spacing:.05em}
.pastille{display:inline-block;width:8px;height:8px;border-radius:50%;background:#3a352e;margin-right:6px}
.pastille.on{background:#7ac07a;box-shadow:0 0 6px #7ac07a}
.barre{background:#2a2622;border-radius:5px;height:10px;overflow:hidden}
.barre span{display:block;height:100%;background:#e9d494}
.vide{color:#888;margin:20px 0}
.num{color:#cfc6b2;font-variant-numeric:tabular-nums}
.session{color:#888;font-size:12px}
</style></head><body>
<div class="onglets"><a href="/">← Ta Trame</a> · <b>Tableau de bord</b> · <a href="/admin/commentaires?t={{ jeton }}">💬 Commentaires</a></div>
<h2>Testeurs ({{ testeurs|length }})</h2>
{% if testeurs %}
<table><thead><tr><th>Testeur</th><th>Dernière visite</th><th class="num">Sessions</th><th class="num">Temps total</th></tr></thead>
<tbody>
{% for t in testeurs %}
<tr>
  <td><span class="pastille {{ 'on' if t.en_ligne else '' }}"></span>{{ t.nom }}</td>
  <td>{{ t.derniere_txt }}<br><span class="session">session : {{ t.derniere_session_txt }}</span></td>
  <td class="num">{{ t.nb_sessions }}</td>
  <td class="num">{{ t.total_txt }}</td>
</tr>
{% endfor %}
</tbody></table>
{% else %}<p class="vide">Aucune activité enregistrée pour l'instant.</p>{% endif %}

<h2>Sections les plus visitées</h2>
{% if sections %}
<table><tbody>
{% for nom, n, pct in sections %}
<tr>
  <td style="width:30%">{{ nom }}</td>
  <td><div class="barre"><span style="width:{{ pct }}%"></span></div></td>
  <td class="num" style="width:60px;text-align:right">{{ n }}</td>
</tr>
{% endfor %}
</tbody></table>
{% else %}<p class="vide">Aucune navigation enregistrée pour l'instant.</p>{% endif %}
</body></html>"""


def _fmt_duree(minutes):
    if minutes >= 60:
        h, m = divmod(minutes, 60)
        return f"{h} h {m:02d}" if m else f"{h} h"
    return f"{minutes} min"


def _fmt_depuis(quand):
    """« il y a 3 min », « il y a 2 h », « hier », « il y a 4 j »."""
    delta = dt.datetime.now(dt.timezone.utc) - quand
    s = delta.total_seconds()
    if s < 120:
        return "à l'instant"
    if s < 3600:
        return f"il y a {int(s // 60)} min"
    if s < 86400:
        return f"il y a {int(s // 3600)} h"
    j = int(s // 86400)
    return "hier" if j == 1 else f"il y a {j} j"


# Noms lisibles des sections (les `data-vue` techniques -> libellés de la nav).
_LIBELLES_VUE = {
    "jour": "Le Jour", "apercu": "Tout", "portrait": "Le Portrait",
    "ciel": "Le Ciel", "relations": "Relations", "regles": "Les Règles",
    "profils": "Profils", "tarot": "Tarot",
}


@app.get("/admin")
def admin_bord():
    """Tableau de bord d'activité — réservé à l'admin (compte de Martin, ou mot
    de passe admin en repli via /admin/commentaires)."""
    if not _est_admin():
        return redirect("/admin/commentaires")
    testeurs, sections = _synthese_activite()
    for t in testeurs:
        t["derniere_txt"] = _fmt_depuis(t["derniere"])
        t["total_txt"] = _fmt_duree(t["total_min"])
        vues = [_LIBELLES_VUE.get(v, v) for v in t["derniere_session_sections"]]
        t["derniere_session_txt"] = (
            _fmt_duree(t["derniere_session_min"])
            + (" · " + " → ".join(vues) if vues else ""))
    maxi = sections[0][1] if sections else 1
    sections_v = [(_LIBELLES_VUE.get(v, v), n, round(100 * n / maxi))
                  for v, n in sections]
    return render_template_string(_ADMIN_BORD_TPL, testeurs=testeurs,
                                   sections=sections_v, jeton=request.args.get("t", ""))


@app.get("/api/admin/donnees")
def api_admin_donnees():
    """Tableau de bord EN JSON, affiché DANS l'app (pas une page à naviguer).
    Gardé par la session — fiable ici car les `fetch` de l'app la transmettent
    (contrairement aux navigations de page, cassées en PWA iOS). C'est le
    chemin robuste, sans cookie de navigation ni jeton."""
    if not _session_est_admin():
        return jsonify({"erreur": "non-admin"}), 403
    testeurs, sections = _synthese_activite()
    maxi = sections[0][1] if sections else 1
    return jsonify({
        "testeurs": [{
            "nom": t["nom"], "derniere": _fmt_depuis(t["derniere"]),
            "nb_sessions": t["nb_sessions"], "total": _fmt_duree(t["total_min"]),
            "en_ligne": t["en_ligne"],
            "derniere_session": {
                "duree": _fmt_duree(t["derniere_session_min"]),
                "sections": [_LIBELLES_VUE.get(v, v)
                             for v in t["derniere_session_sections"]],
            },
        } for t in testeurs],
        "sections": [{"nom": _LIBELLES_VUE.get(v, v), "n": n,
                      "pct": round(100 * n / maxi)} for v, n in sections],
        "commentaires": sorted(_lire_commentaires(),
                               key=lambda e: e.get("cree_le", ""), reverse=True),
    })


@app.delete("/api/admin/commentaire/<cid>")
def api_admin_supprimer_commentaire(cid):
    """Supprime un commentaire bêta (le problème signalé est réglé, plus besoin
    de le garder) — même garde que le reste du tableau de bord."""
    if not _session_est_admin():
        return jsonify({"erreur": "non-admin"}), 403
    entries = _lire_commentaires()
    restants = [e for e in entries if e.get("id") != cid]
    if len(restants) == len(entries):
        return jsonify({"erreur": "introuvable"}), 404
    _ecrire_commentaires(restants)
    return jsonify({"ok": True})


@app.post("/admin/mot-de-passe")
def admin_changer_mdp():
    """Change le mot de passe admin depuis la page elle-même — le seul moyen VOULU
    de le fixer (le générer au hasard n'était qu'un repli au tout premier démarrage).
    Réservé à qui est déjà connecté comme admin (même garde que la liste elle-même) :
    changer ce mot de passe SANS déjà être admin serait la faille qu'on referme partout
    ailleurs dans l'app. Liberté totale sur le mot de passe choisi ; seul le vide est
    refusé (même règle que les mots de passe des comptes)."""
    global ADMIN_PASSWORD
    if not session.get("admin_ok"):
        return jsonify({"erreur": "verrouille"}), 401
    nouveau = (request.form.get("nouveau_mdp") or "").strip()
    if not nouveau:
        return redirect("/admin/commentaires")
    ADMIN_PASSWORD = nouveau
    _reecrire_env("ADMIN_PASSWORD", nouveau)
    return redirect("/admin/commentaires?maj=1")


@app.get("/health")
def health():
    """Contrat écosystème : 200 tant que le process vit."""
    inv = corpus.inventaire()
    total = sum(inv.values())
    return jsonify({
        "service": "align", "name": "Ta Trame", "port": 5073,
        "status": "ok" if total else "degraded",
        "detail": f"{total} entrées de corpus" if total else "corpus vide",
    })


if __name__ == "__main__":
    # Affiché une fois au démarrage — la seule fois où Martin doit aller le lire
    # (pattern Manto) : nécessaire pour activer les 16 profils créés avant les
    # comptes (/api/profil/<id>/activer) et pour réinitialiser un mot de passe oublié.
    print(f"[admin] mot de passe administrateur : {ADMIN_PASSWORD}")
    if DEV_MARTIN_VOIT_TOUS_LES_THEMES:
        print("[dev] ⚠️  martin-boucher voit TOUS les thèmes (mode test) — "
              "repasser DEV_MARTIN_VOIT_TOUS_LES_THEMES à False avant mise en ligne.")
    _demarrer_scheduler()
    # Le rattrapage rétroactif du journal (notes d'avant le 2026-11-25 : regreffer
    # le miroir manquant) — idempotent, ne coûte qu'au premier boot utile. Le
    # rapport passe dans la console : on lit ce qu'il a fait, on ne devine pas.
    completer_journal_retro(rapport=True)
    app.run(host="0.0.0.0", port=5073, debug=False)
