// Service worker d'Align — le cache du jour.
//
// Trois jobs : afficher un rappel push reçu, ramener au premier plan quand
// on le touche, et servir depuis le cache du téléphone ce que le déterminisme
// rend cacheable SANS mentir :
//   - les statiques sont versionnés par `?v=` (empreinte de static/, voir
//     app.py::_empreinte_statique) : un fichier = des octets immuables →
//     cache-d'abord, zéro aller-retour transatlantique ;
//   - la page (le JS/CSS vit inline dedans) : cache-d'abord + revalidation en
//     arrière-plan (stale-while-revalidate) → l'app s'ouvre instantanément,
//     la version suivante arrive pour la PROCHAINE ouverture. Un déploiement
//     se voit donc au ré-open suivant, jamais à des semaines. PORTÉE : la
//     RACINE seulement — les autres navigations (/album, /admin…) vont au
//     réseau, sinon le worker rendrait la page précédente à la mauvaise
//     adresse (bogue corrigé le 2026-10-12, voir page_swr) ;
//   - le bundle du jour (/api/bundle) : RÉSEAU d'abord — c'est la donnée
//     vivante de la journée, le serveur reste la source de vérité. Le cache
//     ne parle qu'en repli (hors-ligne / réseau coupé) : il sert alors la
//     dernière journée calculée, datée d'elle-même — la page affiche la date
//     qu'elle montre, donc le repli ne ment pas, il retarde.
// Ce qui reste JAMAIS en cache : les autres /api (activité, profils,
// commentaires…), les POST — rien qui doive être frais à chaque lecture.
//
// Le pré-remplissage des caches (la page entière + les 79 miniatures de
// cartes) ne vit PAS ici mais dans la PAGE (`precharger_cache`, index.html) :
// elle seule connaît l'empreinte `?v=` du déploiement courant, et
// window.caches est accessible à la page autant qu'au worker — même stockage,
// zéro plomberie de messages.
//
// Servi à la racine (`/sw.js`, pas `/static/sw.js`) pour que sa portée couvre
// toute la page — un service worker enregistré sous /static/ ne pourrait
// contrôler que /static/, jamais l'app elle-même.
//
// ⚠️ PRISE DE CONTRÔLE IMMÉDIATE (Martin, 2026-08-27 : « sur mon iPhone, ça
// ne change rien, même sur Safari, alors que ça marche pour mon ami »).
// Par défaut, un NOUVEAU service worker reste en attente (« waiting ») tant
// que tous les onglets/l'app contrôlés par l'ANCIEN n'ont pas été fermés —
// et sur certains appareils, ce moment n'arrive jamais vraiment (l'app reste
// toujours ouverte quelque part, en arrière-plan ou suspendue). `skipWaiting()`
// + `clients.claim()` forcent CE service worker à prendre le contrôle
// sur-le-champ. La purge de `caches` ci-dessous réinitialise les trois caches
// à CHAQUE activation d'une NOUVELLE version du worker : c'est le garde-fou
// qui garantit qu'un worker périmé n'hérite jamais d'un cache périmé.
self.addEventListener("install", () => self.skipWaiting());

self.addEventListener("activate", (event) => {
  event.waitUntil(
    Promise.all([
      self.clients.claim(),
      // seuls les caches qui ne sont PLUS les nôtres partent (2026-11-16) :
      // avant, toute mise à jour du worker vidait aussi les images — et le
      // téléphone retéléchargeait tout le jeu à chaque nouvelle version
      caches.keys().then((noms) => Promise.all(noms
        .filter((n) => ![CACHE_PAGES, CACHE_STATIQUE, CACHE_JOUR].includes(n))
        .map((n) => caches.delete(n)))),
    ])
  );
});

// ─── Les trois caches (purgés à chaque activation d'une nouvelle version) ───
// v1 → v2 le 2026-10-17 : le déploiement de l'amorce du matin ne touchait
// NI sw.js NI static/ (templates + corpus seulement) — le worker n'était
// donc pas mis à jour et les appareils qui reviennent servaient encore
// l'ancienne page depuis CACHE_PAGES. Le changement de nom force la purge
// à la prochaine navigation de chaque appareil.
// v2 → v3 le 2026-11-16 : le zoom maison des cartes vit dans la page —
// sans purge, l'iPhone gardait l'ancienne page (« aucune différence »).
// v3 → v4 le 2026-11-16 : le chapô de l'onglet Tarot nomme les trois croix —
// même raison, la page est en stale-while-revalidate.
// v4 → v5 (pages, jour) le 2026-11-16 : le bundle du jour passe en « cache du
// jour d'abord ». Le cache STATIQUE garde son nom : les ?v= le rendent déjà
// immuable, inutile de faire retélécharger les images.
// v5 → v6 (pages) le 2026-11-25 : le journal ne changeait NI sw.js NI static/
// (templates + app seulement) — les appareils servaient donc l'ancienne page
// (« aucune différence », le retour du piège du 2026-11-16). La page porte
// désormais la réouverture complète des notes (carte cliquable : date +
// message d'origine + note).
// Ces trois noms sont LUS par app.py (noms_caches) et injectés dans la page :
// une seule source — precharger_cache() a écrit des mois dans des caches
// que ce worker ne lisait plus.
// v14 → v15 (pages) le 2026-12-07 : le guide de lecture (static/guide.js)
// est appelé par la page — sans purge, la page gardée ne le chargeait pas.
// v15 → v16 (pages) le 2026-12-07 : le guide passe aux bouchées de 2 min.
// v17 → v18 (pages) le 2026-12-28 : la page de la semaine (static/carnet.js).
// v18 → v19 (pages) le 2026-12-28 : la page du mois.
// v19 → v20 (pages) le 2026-12-28 : la page de l'année.
// v20 → v21 (pages) le 2026-12-29 : « Ce que tu peux travailler », du portrait au carnet.
// v21 → v22 (pages) le 2026-12-29 : « L'accord de tes trois voix ».
// v22 → v23 (pages) le 2026-12-29 : la question du jour change chaque jour (static/guide.js).
// v23 → v24 (pages) le 2026-12-29 : le thème du carnet (page, static/guide.js, static/carnet.js).
// v24 → v25 (pages) le 2026-12-29 : Relations en vieux carnet, le calcul entier du Cap.
// v25 → v26 (pages) le 2026-12-29 : un seul conseil par jour ; « Ta semaine » toujours là au démarrage (static/carnet.js).
// v26 → v27 (pages) le 2026-12-29 : la première page, « Tes trois outils » dans Le Ciel.
// v27 → v28 (pages) le 2026-12-29 : l'invitation de janvier (static/carnet.js).
// v28 → v29 (pages) le 2026-12-29 : les pages du mot de passe et de connexion.
// v29 → v30 (pages) le 2026-12-29 : « À la maison » dans Relations.
// v30 → v31 (pages) le 2026-12-29 : l'écran d'accueil et les rappels en vieux carnet.
// v31 → v32 (pages) le 2026-12-29 : « Comprendre » son parent, dans Relations.
// v32 → v33 (pages) le 2026-12-29 : le signet dit le calcul du Cap et l'origine d'un héritage.
// v33 → v34 (pages) le 2026-12-29 : les signes centrés dans la marge.
// v34 → v35 (pages) le 2026-12-30 : relire son chemin, et le tour de l'année.
// v35 → v36 (pages) le 2026-12-30 : T'y exercer un peu, et le crayon de la semaine.
// v36 → v37 (pages) le 2026-12-30 : « Est-ce que ça te ressemble ? » dans Le Ciel.
// v37 → v38 (pages) le 2026-12-30 : « Ce qui t'aide à avancer » dans Le Ciel, et le texte du logo.
// v38 → v39 (pages) le 2026-12-30 : « Affiner cette lecture » remplace « Est-ce que ça te ressemble ? ».
// v39 → v40 (pages) le 2026-12-31 : l'accord des trois voix parle de la personne ; l'explication du fil du jour retirée.
// v40 → v41 (pages) le 2026-12-31 : le portrait en trois fils, à la place du signet.
// v41 → v42 (pages) le 2027-01-01 : les vœux du Nouvel An, et l'ouverture de chaque mois (static/carnet.js).
// v42 → v43 (pages) le 2027-01-02 : la carte de l'année s'ouvre en grand depuis la lecture de l'année.
const CACHE_PAGES = "tatrame-pages-v43";     // la page elle-même (SWR)
const CACHE_STATIQUE = "tatrame-statique-v4"; // ?v= — immuable, cache-d'abord
const CACHE_JOUR = "tatrame-jour-v5";       // le bundle du jour (repli hors-ligne)

// ─── Page : stale-while-revalidate ──────────────────────────────────────────
// Stockée TOUJOURS sous la clé `/` (match avec ignoreSearch) : les navigations
// arrivent avec des requêtes (`/?carte=…` des rappels push) qui ne doivent
// pas multiplier les entrées ni rater le cache.
//
// ⚠️ PORTÉE — la clé `/` contient le CORPS de la dernière navigation, quelle
// qu'elle soit. Servir cette entrée pour une AUTRE adresse rendait donc la
// mauvaise page : Martin ouvre `/admin/commentaires`, le worker lui rend
// l'album mis en cache à l'instant d'avant — formulaire de connexion jamais
// vu, bouton d'édition jamais atteint (vécu le 2026-10-12). Le fetch ne route
// donc QUE la racine ici ; tout le reste des navigations va au réseau.
async function page_swr(event) {
  const cache = await caches.open(CACHE_PAGES);
  const en_cache = await cache.match("/", { ignoreSearch: true });
  const frais = fetch(event.request)
    .then((reponse) => {
      if (reponse && reponse.ok) cache.put("/", reponse.clone());
      return reponse;
    })
    .catch(() => null);
  if (en_cache) return en_cache;   // instantané ; la fraîche part en arrière-plan
  return frais;                    // première visite : le réseau, simplement
}

// ─── Bundle du jour : le cache DU JOUR d'abord, rafraîchi en arrière-plan ──
// Au redémarrage, l'app attendait le réseau à chaque fois (un aller-retour
// transatlantique + l'ouverture d'une connexion chiffrée, ~1 s sur cellulaire).
// Un bundle déjà reçu AUJOURD'HUI (même date locale, en-tête Date) s'affiche
// tout de suite ; le frais part en arrière-plan pour la prochaine ouverture.
// Le lendemain, ou sans cache, c'est le réseau d'abord comme avant.
const memeJour = (reponse) => {
  const d = new Date(reponse.headers.get("Date") || 0);
  return d.toDateString() === new Date().toDateString();
};
async function jour_cache_du_jour(event) {
  const cache = await caches.open(CACHE_JOUR);
  const en_cache = await cache.match(event.request);
  if (en_cache && memeJour(en_cache)) {
    event.waitUntil(fetch(event.request)
      .then((r) => { if (r.ok) return cache.put(event.request, r); })
      .catch(() => {}));
    return en_cache;
  }
  return jour_reseau_dabord(event);
}
async function jour_reseau_dabord(event) {
  const cache = await caches.open(CACHE_JOUR);
  try {
    const reponse = await fetch(event.request);
    if (reponse.ok) cache.put(event.request, reponse.clone());
    return reponse;
  } catch (e) {
    const en_cache = await cache.match(event.request);
    if (en_cache) return en_cache;
    throw e;
  }
}

// ─── Statiques : cache-d'abord (les ?v= garantissent l'immuabilité) ─────────
async function statique_cache_dabord(event) {
  const cache = await caches.open(CACHE_STATIQUE);
  const en_cache = await cache.match(event.request);
  if (en_cache) return en_cache;
  const reponse = await fetch(event.request);
  if (reponse.ok) cache.put(event.request, reponse.clone());
  return reponse;
}

self.addEventListener("fetch", (event) => {
  if (event.request.method !== "GET") return;
  const url = new URL(event.request.url);
  if (url.origin !== self.location.origin) return;   // rien d'étranger

  if (url.pathname.startsWith("/api/bundle/")) {
    event.respondWith(jour_cache_du_jour(event));
    return;
  }
  if (event.request.mode === "navigate") {
    // SEULE la page de l'app (« / ») passe par le cache : voir page_swr.
    // Les autres navigations (l'album, l'admin) sont servies par le RÉSEAU —
    // sinon le worker rend le corps de la précédente, à la mauvaise adresse.
    if (url.pathname === "/") {
      event.respondWith(page_swr(event));
    }
    return;
  }
  if (url.pathname.startsWith("/static/")) {
    event.respondWith(statique_cache_dabord(event));
  }
});

self.addEventListener("push", (event) => {
  let titre = "Ta Trame";
  let corps = "";
  let data = {};                          // {carte, domaine, profil} — pour le clic
  try {
    const payload = event.data ? event.data.json() : {};
    titre = payload.titre || titre;
    corps = payload.corps || "";
    data = payload;                       // on garde tout : le clic lira carte/domaine/profil
  } catch (e) {
    corps = event.data ? event.data.text() : "";
  }
  event.waitUntil(
    self.registration.showNotification(titre, {
      body: corps,
      icon: "/static/icone.svg",
      badge: "/static/icone.svg",
      data: data,                         // attaché à la notification, relu au clic
    })
  );
});

// Le clic doit ouvrir l'app DIRECTEMENT sur la carte du rappel (message du jour,
// fil du jour, à méditer). On transporte le choix dans l'URL (`/?carte=…`) : si
// une fenêtre est déjà ouverte, on la ramène au premier plan ET on lui envoie
// l'info par postMessage (une navigation d'URL ne recharge pas une PWA déjà
// vivante) ; sinon on ouvre une nouvelle fenêtre sur l'URL, que l'app lira au
// démarrage. Les deux chemins finissent au même endroit.
self.addEventListener("notificationclick", (event) => {
  event.notification.close();
  const d = event.notification.data || {};
  const params = new URLSearchParams();
  if (d.carte) params.set("carte", d.carte);
  if (d.domaine) params.set("domaine", d.domaine);
  if (d.profil) params.set("profil", d.profil);
  const cible = params.toString() ? `/?${params.toString()}` : "/";
  event.waitUntil(
    clients.matchAll({ type: "window", includeUncontrolled: true }).then((tous) => {
      for (const fenetre of tous) {
        if ("focus" in fenetre) {
          fenetre.postMessage({ type: "rappel", carte: d.carte, domaine: d.domaine, profil: d.profil });
          return fenetre.focus();
        }
      }
      if (clients.openWindow) return clients.openWindow(cible);
    })
  );
});
