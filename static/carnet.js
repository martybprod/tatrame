/* ═══════════════════════════════════════════════════════════════════
   LE CARNET — les pages de la semaine, du mois et de l'année (2026-12-28)
   Maquettes approuvées : maquettes/objectif_semaine_carnet.html,
   objectif_mois_doux.html et objectif_annee_douce.html

   Une petite feuille dans « Aujourd'hui », sous le message du jour ;
   touchée, elle ouvre la page de carnet par-dessus le métier à tisser
   (#angle-plein). Trois onglets : semaine, mois, année. Chacun a trois moments,
   choisis par le serveur et par ce qui est déjà écrit : écrire, vivre, relire.
   L'objectif du mois se voit au-dessus de celui de la semaine, et celui de
   l'année au-dessus de celui du mois.

   Les mots de la personne restent dans le champ tant qu'ils ne sont pas
   gardés : ni une coupure de réseau, ni un toucher à côté ne les efface.

   Dépend des globaux du script principal : $, T, MOIS, profilId, profils,
   icono, ICONES_JOUR, ouvrirAnglePlein, urlCarte, miniUrl — appelés seulement au rendu.
   ═══════════════════════════════════════════════════════════════════ */
(function () {
'use strict';

const JOURS = ['dimanche', 'lundi', 'mardi', 'mercredi', 'jeudi', 'vendredi', 'samedi'];
const SOLEIL = `<circle cx="12" cy="12" r="4.5"/><path d="M8.1 10.4H15.9M8.1 13.6H15.9"/>
  <path d="M12 2.8V5M12 19v2.2M2.8 12H5M19 12h2.2M5.5 5.5l1.55 1.55M16.95 16.95l1.55 1.55M18.5 5.5l-1.55 1.55M7.05 16.95L5.5 18.5"/>`;
const TRAME = '<path d="M8 4v16M12 4v16M16 4v16M4 8h16M4 12h16M4 16h16"/>';
const CARTE = '<rect x="7" y="3.5" width="10" height="17" rx="1.8"/><path d="M12 9l1.6 3-1.6 3-1.6-3z"/>';
const JUPITER = '<circle cx="12" cy="12" r="7.5"/><path d="M5.2 9.2H18.8M4.7 13.6H19.3"/><path d="M13.4 16.6h2.6"/>';
/* Une ligne à écrire (2026-12-30, maquettes/crayon_semaine.html) : il disparaît dès que les mots sont là. */
const CRAYON = `<svg class="crayon" viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
  <path d="M3 21l1.3-5.1L16.6 3.6a1.7 1.7 0 0 1 2.4 0l1.4 1.4a1.7 1.7 0 0 1 0 2.4L8.1 19.7z"/><path d="M14.4 5.8l3.8 3.8"/></svg>`;
window.CRAYON = CRAYON;                         // le même crayon invite à écrire dans Le Ciel
/* Jamais un « ? » seul au début d'une ligne, ni un guillemet ouvert à la fin. */
const dire = t => T(t).replace(/ ([?!:;»])/g, '\u00a0$1').replace(/« /g, '«\u00a0');

let pages = null;       // les réponses du serveur : { semaine, mois, annee }, avec `profil` et `date`
let tome = 'semaine';   // l'onglet ouvert
let vues = {};          // un moment choisi par la personne, par onglet ; vide : le moment du jour
let brouillons = {};    // les mots pas encore gardés, par champ et par période

const local = iso => { const [a, m, j] = iso.split('-').map(Number); return new Date(a, m - 1, j); };
const iso = d => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
const aujourdhui = () => iso(new Date());
const jourMois = d => `${d.getDate() === 1 ? '1er' : d.getDate()} ${MOIS[d.getMonth()]}`;
const nomMois = premier => MOIS[local(premier).getMonth()];
const deMois = premier => (/^[aeiouâéè]/.test(nomMois(premier)) ? "d'" : 'de ') + nomMois(premier);
const majuscule = t => t[0].toUpperCase() + t.slice(1);

/* « 4 au 10 janvier », « 28 décembre au 3 janvier » */
function joursSemaine(lundi) {
  const du = local(lundi), au = new Date(du.getFullYear(), du.getMonth(), du.getDate() + 6);
  const debut = du.getMonth() === au.getMonth() ? (du.getDate() === 1 ? '1er' : du.getDate()) : jourMois(du);
  return `${debut} au ${jourMois(au)}`;
}
const an = premier => premier.slice(0, 4);
/* « Semaine du 4 au 10 janvier », « Janvier 2027 », « Année 2027 » */
const nomPeriode = (duree, debut) => duree === 'annee' ? `Année ${an(debut)}` : duree === 'mois'
  ? `${majuscule(nomMois(debut))} ${local(debut).getFullYear()}` : `Semaine du ${joursSemaine(debut)}`;

/* Le jeudi décide du mois d'une semaine, comme dans moteur/objectifs.py. */
function moisDe(lundi) {
  const d = local(lundi);
  d.setDate(d.getDate() + 3);
  return iso(new Date(d.getFullYear(), d.getMonth(), 1));
}
const semainesDu = (premier, entrees) => entrees
  .filter(e => e.objectif?.duree === 'semaine' && moisDe(e.objectif.periode) === premier)
  .sort((a, b) => a.objectif.periode < b.objectif.periode ? -1 : 1);
const moisDeLAnnee = (premier, entrees) => entrees
  .filter(e => e.objectif?.duree === 'mois' && an(e.objectif.periode) === an(premier))
  .sort((a, b) => a.objectif.periode < b.objectif.periode ? -1 : 1);

const page = () => pages[tome];
function momentDuJour(t = tome) {
  const p = pages[t];
  if (p.a_relire && !p.a_relire.objectif.bilan) return 'bilan';
  return p.entree ? 'vivre' : 'ecrire';
}
const moment = () => vues[tome] || momentDuJour();
/* Relire peut attendre (« Tourner la page ») : l'accueil suit alors la page ouverte. */
const momentAccueil = t => momentDuJour(t) === 'bilan' && (!vues[t] || vues[t] === 'bilan') ? 'bilan'
  : pages[t].entree ? 'vivre' : 'ecrire';
const aVenir = (t = tome) => pages[t].du > pages.date;
/* Passé la première semaine, on parle du reste du mois. */
const enChemin = () => !aVenir('mois') && local(pages.date).getDate() > 7;
/* Passé janvier, on parle du reste de l'année. */
const anneeEnChemin = () => !aVenir('annee') && local(pages.date).getMonth() > 0;
const ecritPour = (t, periode) => pages[t] && [pages[t].entree, pages[t].a_relire]
  .find(e => e && e.objectif.periode === periode);
/* L'objectif du mois où tombe la semaine ouverte ; celui de l'année où tombe le mois ouvert. */
const butDuMois = () => ecritPour('mois', moisDe(pages.semaine.du));
const butDeLAnnee = () => ecritPour('annee', `${an(pages.mois.du)}-01-01`);

async function charger() {
  const pid = profilId, date = aujourdhui();
  // La semaine suffit pour ouvrir le carnet : un mois ou une année en panne ne la cache pas.
  const [s, m, a, x] = await Promise.all(['objectif/semaine', 'objectif/mois', 'objectif/annee', 'exercice'].map(d =>
    fetch(`/api/journal/${pid}/${d}?date=${date}`).catch(e => { if (d === 'objectif/semaine') throw e; return { ok: false }; })));
  if (pid !== profilId) return false;             // changé de profil entre-temps
  if (s.status === 429 || s.status >= 500) throw new Error('serveur');   // passager : on réessaiera
  if (!s.ok) { pages = null; return false; }      // carnet fermé à clé
  const neuves = { semaine: await s.json(), mois: m.ok ? await m.json() : null,
    annee: a.ok ? await a.json() : null, exercice: x.ok ? (await x.json()).en_cours : null, profil: pid, date };
  if (pid !== profilId) return false;
  if (!pages || pages.profil !== pid) brouillons = {};
  pages = neuves;
  arrete = '';
  vues = {};
  if (!pages[tome]) tome = 'semaine';
  return true;
}

/* ─── La petite feuille, dans « Aujourd'hui » ─── */
function feuilleDuJour() {
  invitationAnnee();
  const zone = $('#carnet-jour');
  if (!zone || !pages) return;
  const p = pages.semaine, m = momentAccueil('semaine'), avance = aVenir('semaine');
  const e = m === 'bilan' ? p.a_relire : p.entree;
  const annonce = m === 'ecrire' ? (avance ? 'La semaine qui vient' : 'Ta semaine')
    : m === 'bilan' ? (local(pages.date).getDay() === 0 ? "Ta semaine s'achève" : 'Ta semaine dernière')
    : (avance ? 'Pour la semaine qui vient' : 'Ta semaine');
  // Le mois ne s'annonce qu'à son début et à sa fin. Le reste du temps, son onglet suffit.
  const mm = pages.mois && momentAccueil('mois');
  const mois = mm === 'bilan' ? `Relire ton mois ${deMois(pages.mois.a_relire.objectif.periode)}`
    : mm === 'ecrire' && !enChemin() && !$('#invitation-annee .du-mois') ? `Ouvrir ton mois ${deMois(pages.mois.du)}` : '';
  // L'année non plus : à la fin de décembre, puis à la relecture. En janvier, invitationAnnee() s'en charge.
  const ma = pages.annee && momentAccueil('annee');
  const annee = ma === 'bilan' ? `Relire ton année ${an(pages.annee.a_relire.objectif.periode)}`
    : ma === 'ecrire' && aVenir('annee') ? `Ouvrir ton année ${an(pages.annee.du)}` : '';
  const lien = (id, mots) => mots ? `<button type="button" class="lien-page" id="${id}">${mots}</button><br>` : '';
  zone.innerHTML = `<div class="jour-partie">${signe('<path d="M12 20c-2-1.5-5-2-8-1.6V5.4C7 5 10 5.5 12 7c2-1.5 5-2 8-1.6v13C17 18 14 18.5 12 20zM12 7v13"/>')}
    <h2 class="titre-page">${annonce}</h2>
    ${m === 'ecrire'
      ? `<button type="button" class="entree" id="carnet-ouvrir"><span class="rang"><b>Qu'est-ce qui te ferait envie${avance ? '' : ' cette semaine'}\u00a0?</b></span>
          <span class="ligne-vide">${CRAYON}<span>${avance ? 'La semaine qui vient' : 'Cette semaine'}, j'aimerais…</span></span></button>`
      : `<button type="button" class="carnet-main reglure jour-mots" id="carnet-ouvrir">${T(e.texte)}</button>`}
    ${exerciceJour()}${lien('carnet-mois', mois)}${lien('carnet-annee', annee)}</div>`;
  $('#carnet-ouvrir').onclick = () => ouvrir('semaine');
  clic('exercice-ouvrir', () => pages.exercice.raconter ? raconterExercice() : pageExercice());
  if (mois) $('#carnet-mois').onclick = () => ouvrir('mois');
  if (annee) $('#carnet-annee').onclick = () => ouvrir('annee');
}

/* ─── L'invitation de janvier (2026-12-29) ───
   Maquette approuvée : maquettes/janvier_invitation.html. Sous la date du jour, tout le
   mois : lire son année ; puis, plus petite, écrire son objectif ; puis plus rien.
   Ce qui est lu ou remis à plus tard reste sur l'appareil ; l'objectif vient du serveur. */
const cleAnnee = () => 'tt_annee_' + profilId;
function anneeLue() {
  try {
    const v = JSON.parse(localStorage.getItem(cleAnnee()) || 'null');
    return v && v.annee === an(pages.date) ? v : null;
  } catch (e) { return null; }
}
function noterAnnee(revenir = '') {
  try { localStorage.setItem(cleAnnee(), JSON.stringify({ annee: an(pages.date), revenir })); } catch (e) { /* mémoire fermée */ }
}
/* ─── Les vœux du Nouvel An et l'ouverture de chaque mois (2027-01-01) ───
   Maquette approuvée : maquettes/nouvel_an_nouveau_mois.html. Du 1er au 7 : en janvier, des vœux ;
   les autres mois, une ouverture plus légère. Ils restent là quand les mots sont écrits, et les montrent.
   Le souhait et la phrase viennent du corpus (annees_detail.souhait, mois_detail.ouverture). */
const prenom = () => ((profils.find(x => x.id === profilId) || {}).nom_affiche || '').trim().split(/\s+/)[0];
const passageDu = d => d.getDate() > 7 ? '' : d.getMonth() ? 'mois' : 'annee';
window.bonneAnnee = d => passageDu(d) === 'annee' ? `<p class="ps-bonne">Bonne année${prenom() ? `, ${T(prenom())}` : ''}</p>` : '';
const LUEUR = '<defs><radialGradient id="ps-lueur"><stop offset="0" stop-color="#fbeec0" stop-opacity=".75"/><stop offset="1" stop-color="#dcbc5f" stop-opacity="0"/></radialGradient></defs>';
function rondAnnee(annee) {
  const c = 'M100 18A82 82 0 1 1 99.9 18', points = [...Array(12)].map((_, i) => {
    const a = -Math.PI / 2 + i * Math.PI / 6, x = (100 + 82 * Math.cos(a)).toFixed(1), y = (100 + 82 * Math.sin(a)).toFixed(1);
    return `${i ? '' : `<circle class="ps-halo" cx="${x}" cy="${y}" r="20"/>`}<circle class="ps-point${i ? '' : ' ps-ici'}" style="animation-delay:${(.3 + i * .26).toFixed(2)}s" cx="${x}" cy="${y}" r="${i ? 3 : 5.5}"/>`;
  }).join('');
  return `<svg viewBox="0 0 200 200" width="200" height="200" aria-hidden="true">${LUEUR}<path class="ps-fond" d="${c}"/><path class="ps-fil" pathLength="1" d="${c}"/>
    <path class="ps-eclat" pathLength="1" d="${c}"/>${points}<text x="100" y="113" font-size="38" text-anchor="middle">${annee}</text></svg>`;
}
function arcMois(m) {
  const d = 'M20 52Q80 19 140 19', nom = (i, x, y, cote) => `<text class="ps-nom${cote ? ' ps-cote' : ''}" x="${x}" y="${y}" text-anchor="middle">${MOIS[(i + 12) % 12]}</text>`;
  return `<svg viewBox="0 0 280 84" width="280" height="84" aria-hidden="true">${LUEUR}<path class="ps-fond" d="M20 52Q140 -14 260 52"/><path class="ps-fil" style="animation-duration:2s" pathLength="1" d="${d}"/>
    <path class="ps-eclat" pathLength="1" d="${d}"/><circle class="ps-point" cx="20" cy="52" r="3"/><circle class="ps-halo" cx="140" cy="19" r="20"/>
    <circle class="ps-point ps-ici" style="animation-delay:1.8s" cx="140" cy="19" r="5.5"/><circle cx="260" cy="52" r="3" stroke="#b3a68a" opacity=".5"/>${nom(m - 1, 20, 76, 1)}${nom(m, 140, 48)}${nom(m + 1, 260, 76, 1)}</svg>`;
}
/* Vrai si les vœux ou l'ouverture du mois occupent la place de l'invitation. */
function passage(zone) {
  const d = new Date(), t = passageDu(d), enAnnee = t === 'annee', a = enAnnee ? anneeDuJour : moisDuJour;
  if (!t || a?.profil !== profilId || (enAnnee ? a.an !== String(d.getFullYear()) : a.mois !== aujourdhui().slice(0, 7))) return false;
  const dit = enAnnee ? a.detail?.souhait : a.detail?.ouverture, nom = enAnnee ? String(d.getFullYear()) : MOIS[d.getMonth()];
  if (!dit) return false;
  // Un carnet fermé à clé garde les vœux et la lecture, sans l'invitation à écrire.
  const p = pages && pages.profil === profilId && pages[t], e = p && p.du.slice(0, 7) === aujourdhui().slice(0, 7) && p.entree;
  const cle = [t, profilId, nom, a.valeur, !!p, e ? e.texte : ''].join('|');
  if (zone.dataset.passage === cle && zone.innerHTML) return true;     // déjà là : le dessin ne recommence pas
  zone.dataset.passage = cle;
  zone.innerHTML = `<section class="ps ${enAnnee ? 'de-l-an' : 'du-mois'}">${enAnnee ? rondAnnee(nom) : arcMois(d.getMonth())}
    <h2>${enAnnee ? `Bonne année${prenom() ? `, ${T(prenom())}` : ''}` : "Un nouveau mois s'ouvre"}</h2>
    <p class="ps-voeu">${dire(enAnnee ? `Pour ${nom}, Ta Trame te souhaite ${dit}.` : dit)}</p>
    ${e ? `<button type="button" class="ps-mots" id="passage-ecrire"><span class="petit ital">Pour ${nom}, tu as écrit</span><span class="carnet-main">${T(e.texte)}</span></button>`
      : p ? `<button type="button" class="ps-ecrire" id="passage-ecrire">${enAnnee ? 'Écrire mes intentions' : 'Écrire mes objectifs'}</button>` : ''}
    <button type="button" class="lien-page" id="passage-lire">Lire mon ${enAnnee ? 'année' : 'mois'} ${enAnnee ? nom : deMois(aujourdhui())}</button></section>`;
  clic('passage-ecrire', () => ouvrir(t, 'ecrire'));
  clic('passage-lire', enAnnee ? lireAnnee : lireMois);
  return true;
}
const SPIRALE = () => signe(ICONES_JOUR.cycle);
function invitationAnnee() {
  const zone = $('#invitation-annee');
  if (!zone || passage(zone)) return;
  zone.innerHTML = '';
  delete zone.dataset.passage;
  const a = anneeDuJour, p = pages && pages.profil === profilId && pages.annee;
  // Une page du jour restée au 31 décembre porte encore l'ancienne année : on attend la neuve.
  if (!p || p.entree || a?.profil !== profilId || a.an !== an(p.du) || aVenir('annee') || anneeEnChemin()) return;
  const lue = anneeLue();
  if (lue && lue.revenir > pages.date) return;
  if (!lue && a.detail) {
    const mots = ['nombre', 'carte'].map(s => p.inspirations.find(i => i.source === s)?.contexte).filter(Boolean);
    zone.innerHTML = `<section class="jour-partie janvier">${SPIRALE()}<h2 class="titre-page">Ton année ${an(p.du)}</h2>
      <div class="duo">${carteAnnee(p.carte)}<p>${dire(mots.join(' '))}</p></div>
      <button type="button" class="debut" id="annee-lire">Lire mon année</button></section>`;
    $('#annee-lire').onclick = lireAnnee;
    return;
  }
  zone.innerHTML = `<section class="jour-partie janvier">${SPIRALE()}
    <button type="button" class="entree" id="annee-ecrire"><span class="petit ital">Ton année ${an(p.du)}</span>
      <span class="rang"><b>Comment aimerais-tu vivre cette année\u00a0?</b></span></button>
    <button type="button" class="lien-page petit ital plus-tard" id="annee-plus-tard">Plus tard</button></section>`;
  $('#annee-ecrire').onclick = () => ouvrir('annee', 'ecrire');
  $('#annee-plus-tard').onclick = () => {
    const d = local(pages.date);
    d.setDate(d.getDate() + 7);
    noterAnnee(iso(d));
    zone.innerHTML = `<p class="petit ital" role="status">${d.getMonth() === 0
      ? "L'invitation reviendra dans une semaine." : "Tu retrouveras cette page dans ton carnet, à l'onglet Année."}</p>`;
  };
}
const carteAnnee = c => c ? `<button type="button" class="carte-an" aria-label="Voir la carte ${T(c.nom)} en grand"><img src="${miniUrl(urlCarte(c.numero))}" alt="" onerror="this.parentNode.remove()"></button>` : '';
/* Toucher la carte de l'année l'ouvre en grand, avec sa lecture : la même vue que partout ailleurs. */
document.addEventListener('click', e => {
  const c = e.target.closest?.('.carte-an') && anneeDuJour?.carte;
  if (c) ouvrirCartePleinDonnees({ src: urlCarte(c.numero), nom: T(c.nom),
    invitation: c.correspondance ? `Côté ciel · ${T(c.correspondance[1])}` : '', lecture: T(c.lecture || '') });
});

const PLIS_ANNEE = [['de_quoi_il_s_agit', "De quoi il s'agit"], ['ce_qui_arrive_souvent', 'Ce qui arrive souvent'],
  ['ce_qui_aide', 'Ce qui aide'], ['ce_qui_nuit', 'Ce qui nuit'], ['la_place_dans_le_cycle', 'Ta place dans le cycle'],
  ['comment_savoir_que_c_est_reussi', 'Comment savoir que ça a marché']];
const PLIS_MOIS = [['ce_qui_arrive_souvent', 'Ce qui arrive souvent'], ['geste', 'Un geste à essayer'],
  ['de_quoi_il_s_agit', "De quoi il s'agit"], ['la_place_dans_l_annee', "Sa place dans l'année"]];
const plisDe = (plis, d) => plis.filter(([k]) => d[k]).map(([k, nom]) => `<details class="pli"><summary><span class="rang"><b>${TY(nom)}</b></span></summary>
    <div class="texte">${enParagraphes(d[k])}</div></details>`).join('');
/* La fin d'une lecture : écrire, ou relire ce qui est écrit. Rien si le carnet est fermé à clé. */
const finLecture = (t, invite) => !(pages && pages[t]) ? '' : (pages[t].entree ? '' : `<h3>Et toi\u00a0?</h3><div class="texte"><p>${invite}</p></div>`)
  + `<button type="button" class="debut" id="lecture-vers-carnet">${pages[t].entree ? "Relire ce que j'ai écrit" : t === 'annee' ? 'Écrire mes intentions' : 'Écrire mes objectifs'}</button>`;
const brancherFin = t => clic('lecture-vers-carnet', () => { fermerLecture(); ouvrir(t, 'ecrire'); });
function lireMois() {
  const { detail: d, valeur } = moisDuJour, nom = deMois(aujourdhui());
  ouvrirLecture({ mois: () => ({
    sur: `Un mois ${valeur} dans tes nombres`, titre: `Ton mois ${nom}`,
    corps: `${chapeau(d.miroir)}<div class="plis">${plisDe(PLIS_MOIS, d)}</div>
      ${finLecture('mois', 'Tu peux noter ce que tu aimerais voir grandir ce mois-ci. Quelques mots suffisent, et tu pourras les changer.')}`,
    pret: () => brancherFin('mois'),
  }) }, 'mois', 'Le Jour');
}
function lireAnnee() {
  const a = anneeDuJour, d = a.detail, c = a.carte, plis = plisDe(PLIS_ANNEE, d);
  ouvrirLecture({ annee: () => ({
    sur: `Une année ${a.valeur} dans tes nombres`, titre: `Ton année ${a.an}`,
    corps: `${chapeau(d.resume)}<div class="plis">${plis}</div>
      ${c?.message ? `<h3>Ta carte de l'année</h3><div class="duo">${carteAnnee(c)}<p>${TY(c.message)}</p></div>` : ''}
      ${finLecture('annee', 'Tu peux noter ce que tu aimerais vivre cette année. Quelques mots suffisent, et tu pourras les changer.')}`,
    pret: () => brancherFin('annee'),
  }) }, 'annee', 'Le Jour');
  noterAnnee();
  invitationAnnee();
}

/* Au démarrage, une réponse peut manquer (connexion qui se réveille, serveur occupé).
   On réessaie deux fois, puis on laisse un bouton : la semaine ne disparaît jamais en silence. */
let essai = 0;
window.carnetRafraichir = async function () {
  const moi = ++essai;
  if (!$('#carnet-jour')) return;
  if (pages && pages.profil === profilId && pages.date === aujourdhui()) feuilleDuJour();
  for (const pause of [0, 1500, 4000]) {
    if (pause) await new Promise(r => setTimeout(r, pause));
    if (moi !== essai) return;                    // un appel plus récent a pris le relais
    try {
      const ouvert = await charger();
      if (moi !== essai) return;
      if (ouvert) feuilleDuJour(); else { $('#carnet-jour').innerHTML = ''; invitationAnnee(); }
      return;
    } catch (e) { /* on réessaie */ }
  }
  const zone = $('#carnet-jour');
  if (moi !== essai || !zone || (pages && pages.profil === profilId)) return;
  zone.innerHTML = `<div class="jour-partie"><h2 class="titre-page">Ta semaine</h2>
    <p class="quoi">Ta page de la semaine s'ouvrira dès que la connexion reviendra.</p>
    <button type="button" class="lien-page" id="carnet-reessayer">Réessayer</button></div>`;
  $('#carnet-reessayer').onclick = () => window.carnetRafraichir();
};
window.addEventListener('online', () => { if ($('#carnet-reessayer')) window.carnetRafraichir(); });

/* ─── La page ─── */
const champ = (id, libelle, amorce) => `<div class="carnet-lignes">
  <textarea id="${id}" class="carnet-main" rows="4" aria-label="${libelle}" placeholder="${amorce}"></textarea></div>`;
const message = '<p class="carnet-msg" id="carnet-msg" role="status"></p>';
const liste = lignes => lignes.length ? `<div class="carnet-pas">${lignes.map(([quand, texte]) =>
  `<p class="carnet-main"><span class="carnet-ctx">${quand}</span>${T(texte)}</p>`).join('')}</div>` : '';
/* Sous l'objectif : les mots notés en route (la semaine), les semaines (le mois), ou les
   mois (l'année). À la relecture, douze mois prennent toute la page : on les replie. */
function pasHTML(e, entrees, replier) {
  if (e.objectif.duree !== 'annee') return pasCourts(e, entrees);
  const mois = liste(moisDeLAnnee(e.objectif.periode, entrees || pages.annee.mois)
    .map(m => [majuscule(nomMois(m.objectif.periode)), m.texte]));
  return mois && replier ? `<details class="carnet-plies"><summary class="carnet-discret">Relire mes mois</summary>${mois}</details>` : mois;
}
const pasCourts = (e, entrees) => liste(e.objectif.duree === 'mois'
  ? semainesDu(e.objectif.periode, entrees || pages.mois.semaines).map(s => [joursSemaine(s.objectif.periode), s.texte])
  : e.objectif.pas.map(p => [JOURS[new Date(p.le).getDay()], p.texte]));
const butHTML = e => `<p class="carnet-main carnet-but">${T(e.texte)}</p>`;
const feuille = (titre, corps, onglets = '') => `<div class="carnet-tranche">${onglets}<div class="carnet-feuille">
  <p class="carnet-date">${titre}</p>${corps}</div></div>`;
const ongletsHTML = () => pages.mois || pages.annee ? `<div class="carnet-onglets" role="group" aria-label="Pages du carnet">${
  [['semaine', 'Semaine'], ['mois', 'Mois'], ['annee', 'Année']].filter(([t]) => pages[t]).map(([t, nom]) =>
    `<button type="button" data-tome="${t}" aria-pressed="${t === tome}">${nom}</button>`).join('')}</div>` : '';

/* Ce qui change entre la semaine, le mois et l'année. */
const DES_NOMBRES = 'Les nombres de ton mois et de ton année donnent chacun un thème. Une planète active dans le ciel choisit la question.';
const MOTS = {
  semaine: {
    titre: nom => `Bonne semaine${nom}`,
    accueil: () => aVenir() ? "Voici ce qui t'accompagnera." : "Voici ce qui t'accompagne ces jours-ci.",
    appel: () => butDuMois() ? "Y a-t-il un petit pas qui te ferait envie cette semaine\u00a0?"
      : "Et toi, qu'est-ce qui te ferait envie cette semaine\u00a0?",
    libelle: 'Ton objectif de la semaine', amorce: () => "Cette semaine, j'aimerais…",
    lune: "L'autre question vient de la Lune, selon la phase de la semaine et le domaine de ta vie où elle passe.",
    ecrit: () => aVenir() ? 'Pour la semaine qui vient, tu as écrit' : 'Cette semaine, tu as écrit',
    finit: () => local(pages.date).getDay() === 0 ? "Ta semaine s'achève" : 'Ta semaine dernière',
    regard: "Qu'est-ce que cette semaine t'a apporté\u00a0?", surLa: 'Ton regard sur la semaine',
    exemples: 'Une surprise, une fierté, une chose apprise sur toi…',
    autre: 'Ma semaine a pris un autre chemin', suivre: () => 'Poursuivre cet objectif', neuve: 'Nouvelle semaine',
    changer: 'Changer mon objectif', fin: 'À la fin de la semaine', source: () => DES_NOMBRES,
  },
  mois: {
    titre: nom => enChemin() ? `Le reste ${deMois(page().du)}` : `Bon mois ${deMois(page().du)}${nom}`,
    accueil: () => aVenir() ? "Voici ce qui t'accompagnera." : "Voici ce qui t'accompagne ce mois-ci.",
    appel: () => `${butDeLAnnee() ? "Qu'est-ce" : "Et toi, qu'est-ce"} que tu aimerais voir grandir ${enChemin() ? "d'ici la fin du mois" : 'ce mois-ci'}\u00a0?`,
    libelle: 'Ton objectif du mois',
    amorce: () => `${enChemin() ? `D'ici la fin ${deMois(page().du)}` : `En ${nomMois(page().du)}`}, j'aimerais…`,
    lune: "L'autre question vient de la pleine Lune du mois et du domaine de ta vie où elle passe.",
    ecrit: () => aVenir() ? `Pour ${nomMois(page().du)}, tu as écrit` : 'Ce mois-ci, tu as écrit',
    finit: () => { const p = page().a_relire.objectif.periode;
      return p === pages.date.slice(0, 8) + '01' ? `${majuscule(nomMois(p))} s'achève` : `Ton mois ${deMois(p)}`; },
    regard: "Quand tu regardes ce mois, qu'est-ce qui te touche\u00a0?", surLa: 'Ton regard sur le mois',
    exemples: 'Un moment, une personne, un changement en toi…',
    autre: 'Mon mois a pris un autre chemin', suivre: () => `Poursuivre en ${nomMois(page().du)}`, neuve: 'Nouveau mois',
    changer: 'Changer mon mois', fin: 'À la fin du mois', source: () => DES_NOMBRES,
    plusPetit: ['semaine', 'Ma semaine'],
  },
  annee: {
    titre: nom => anneeEnChemin() ? `Le reste de ${an(page().du)}` : `Bonne année${nom}`,
    accueil: () => `Voici ce qui t'accompagne${aVenir() ? 'ra' : ''} en ${an(page().du)}.`,
    appel: () => `Et toi, comment aimerais-tu vivre ${anneeEnChemin() ? "le reste de l'année" : 'cette année'}\u00a0?`,
    libelle: "Ton objectif de l'année",
    amorce: () => `${anneeEnChemin() ? "D'ici la fin de" : 'En'} ${an(page().du)}, j'aimerais…`,
    lune: "Jupiter fait le tour du ciel en douze ans. L'autre question vient du domaine de ta vie où il passe.",
    ecrit: () => `${aVenir() ? 'Pour' : 'En'} ${an(page().du)}, tu as écrit`,
    finit: () => { const a = an(page().a_relire.objectif.periode);
      return a === an(pages.date) ? `${a} s'achève` : `Ton année ${a}`; },
    regard: 'Quelle image gardes-tu de cette année\u00a0?', surLa: "Ton regard sur l'année",
    exemples: 'Un moment, un visage, une force découverte en toi…',
    autre: 'Mon année a pris un autre chemin', suivre: () => `Poursuivre en ${an(page().du)}`, neuve: 'Nouvelle année',
    changer: 'Changer mon année', fin: "À la fin de l'année",
    source: () => `Ton jour et ton mois de naissance, ajoutés à ${an(page().du)}, donnent le nombre de ton année et ta carte. Chaque nombre a huit questions, et le ciel choisit la tienne.`,
    plusPetit: ['mois', 'Mon mois'],
  },
};

/* L'objectif du mois au-dessus de celui de la semaine ; celui de l'année au-dessus du mois. */
function rappel() {
  const e = tome === 'semaine' ? butDuMois() : tome === 'mois' && butDeLAnnee();
  return e ? `<div class="carnet-du-mois"><p class="carnet-ctx">Ton ${tome === 'semaine'
      ? `mois ${deMois(e.objectif.periode)}` : `année ${an(e.objectif.periode)}`}</p>
    <p class="carnet-main carnet-extrait">${T(e.texte)}</p></div>` : '';
}

const PAGES = {
  ecrire() {
    const p = page(), mots = MOTS[tome], but = rappel();
    const signes = { lune: ICONES_JOUR.phase, mois: TRAME, annee: SOLEIL, nombre: SOLEIL, carte: CARTE, jupiter: JUPITER };
    const raisons = p.inspirations.filter(i => i.pourquoi).map(i =>
      `<p>${i.source === 'nombre' ? T(i.pourquoi)
        : `${i.source === 'mois' ? 'Pour ton mois' : 'Pour ton année'}, ${T(i.pourquoi[0].toLowerCase() + i.pourquoi.slice(1))}`}</p>`).join('');
    // La semaine commence par la Lune, qui change le plus vite ; le mois, par son nombre.
    const ordre = [...p.inspirations].sort((a, b) => tome === 'semaine' ? (b.source === 'lune') - (a.source === 'lune') : 0);
    // Quand le mois a son objectif, la page de la semaine reste légère : une question, les autres sur demande.
    const replier = tome === 'semaine' && but && ordre.length > 1;
    return feuille(nomPeriode(tome, p.du), `
      ${p.carte ? `<img class="carnet-carte" src="${miniUrl(urlCarte(p.carte.numero))}" alt="${T(p.carte.nom)}, ta carte de l'année" width="104" onerror="this.remove()">` : ''}
      <h2 class="carnet-titre">${mots.titre(prenom() ? `, ${T(prenom())}` : '')}</h2>
      ${but}<p class="carnet-invite">${mots.accueil()}<br>Prends ce qui te parle.</p>
      <ul class="carnet-insp">${ordre.map((i, n) => `<li${replier && n ? ' hidden' : ''}>
        <span class="carnet-signe">${icono(signes[i.source] || '', 20)}</span>
        <p class="carnet-ctx">${dire(i.contexte)}</p><p class="carnet-q">${dire(i.question)}</p></li>`).join('')}</ul>
      ${replier ? '<button type="button" class="carnet-discret carnet-autres" id="carnet-autres">Voir d\'autres questions</button>' : ''}
      <p class="carnet-appel">${mots.appel()}${but ? '<span class="carnet-ctx carnet-permis">Il peut aussi parler de tout autre chose.</span>' : ''}</p>
      ${champ('carnet-but', mots.libelle, mots.amorce())}${message}
      <div class="carnet-pied">
        <button type="button" class="carnet-discret" id="carnet-pourquoi" aria-expanded="false" aria-controls="carnet-source">D'où viennent ces questions\u00a0?</button>
        <button type="button" class="carnet-garder" id="carnet-garder">Garder ces mots</button></div>
      <div class="carnet-source" id="carnet-source" hidden>
        <p>${mots.source()}</p>
        ${raisons}${p.inspirations.some(i => i.source === 'lune' || i.source === 'jupiter') ? `<p>${mots.lune}</p>` : ''}</div>`, ongletsHTML());
  },
  vivre() {
    const p = page(), e = p.entree, mots = MOTS[tome];
    if (mots.plusPetit) return feuille(nomPeriode(tome, p.du), `${rappel()}
      <p class="carnet-invite">${mots.ecrit()}</p>${butHTML(e)}${pasHTML(e)}
      <div class="carnet-pied"><button type="button" class="carnet-discret" id="carnet-changer">${mots.changer}</button>
        <button type="button" class="carnet-garder" id="carnet-plus-petit">${mots.plusPetit[1]}</button></div>`, ongletsHTML());
    const pas = e.objectif.pas;
    // La question de taille ne sert qu'au moment d'écrire ; ensuite, on demande des nouvelles.
    const nouveau = !pas.length && (aVenir() || iso(new Date(e.cree_le)) === pages.date);
    const suite = aVenir() && pas.length ? '' : `
      <p class="carnet-appel">${nouveau ? dire(p.taille) : 'Comment ça se passe pour toi\u00a0?'}</p>
      ${champ('carnet-pas', 'Quelques mots', "Quelques mots, si le cœur t'en dit…")}`;
    return feuille(nomPeriode(tome, p.du), `${rappel()}
      <p class="carnet-invite">${mots.ecrit()}</p>
      ${butHTML(e)}${pasHTML(e)}${suite}${message}
      <div class="carnet-pied">
        <button type="button" class="carnet-discret" id="carnet-changer">${mots.changer}</button>
        ${suite ? '<button type="button" class="carnet-garder" id="carnet-garder">Garder</button>' : ''}</div>`, ongletsHTML());
  },
  bilan() {
    const e = page().a_relire, mots = MOTS[tome];
    return feuille(nomPeriode(tome, e.objectif.periode), `
      <h2 class="carnet-titre">${mots.finit()}</h2>
      <p class="carnet-invite">Tu avais écrit</p>${butHTML(e)}${pasHTML(e, null, true)}
      <div id="carnet-regard"><p class="carnet-appel">${mots.regard}</p></div>
      ${champ('carnet-bilan', mots.surLa, mots.exemples)}
      <button type="button" class="carnet-discret" id="carnet-autre">${mots.autre}</button>${message}
      <div class="carnet-pied">
        <button type="button" class="carnet-discret" id="carnet-tourner">Tourner la page</button>
        <button type="button" class="carnet-garder" id="carnet-garder">Déposer dans mon journal</button></div>`, ongletsHTML());
  },
  depose() {
    const e = page().a_relire, mots = MOTS[tome], ouverte = page().entree;
    return feuille(nomPeriode(tome, e.objectif.periode), `
      <h2 class="carnet-titre">C'est dans ton journal</h2>
      ${butHTML(e)}${pasHTML(e, null, true)}<p class="carnet-main carnet-lu">${T(e.objectif.bilan.texte)}</p>
      <div class="carnet-pied">
        ${ouverte ? '' : `<button type="button" class="carnet-discret" id="carnet-suivre">${mots.suivre()}</button>`}
        <button type="button" class="carnet-garder" id="carnet-tourner">${ouverte ? 'Tourner la page' : mots.neuve}</button></div>`, ongletsHTML());
  },
};

/* `m` : le moment voulu, quand on vient écrire alors qu'une page attend sa relecture. */
async function ouvrir(t, m) {
  if (pages.date !== aujourdhui() || pages.profil !== profilId) {    // l'app est restée ouverte la nuit
    try { await charger(); } catch (e) { /* hors connexion : la page déjà là reste lisible */ }
  }
  if (!pages) return;
  tome = pages[t] ? t : 'semaine';
  if (m && tome === t && !page().entree) vues[t] = m;
  dessiner();
}

function aller(m) { vues[tome] = m; dessiner(); }

/* Poser une page de carnet ; `redessiner` : ce que fait un onglet touché. */
function poser(html, redessiner) {
  ouvrirAnglePlein('', html, 'carnet');
  $('.angle-plein-corps').scrollTop = 0;
  feuilleDuJour();
  document.querySelectorAll('.carnet-onglets button').forEach(b => {
    b.onclick = () => { tome = b.dataset.tome; redessiner(); $(`.carnet-onglets [data-tome="${tome}"]`)?.focus({ preventScroll: true }); };
  });
}
/* Le champ garde ses mots d'une page à l'autre, tant qu'ils ne sont pas reçus. */
function lier(id, cle, garder) {
  const c = $('#' + id), bouton = $('#carnet-garder');
  if (!c) return;
  const hauteur = () => { c.style.height = 'auto'; c.style.height = Math.max(4, Math.ceil(c.scrollHeight / 36)) * 36 + 'px'; };
  c.value = brouillons[cle] || '';
  const suivre = () => { brouillons[cle] = c.value; bouton.disabled = !c.value.trim(); hauteur(); };
  c.oninput = suivre;
  suivre();
  document.fonts?.ready.then(hauteur);
  bouton.onclick = () => garder(c.value.trim(), cle);
}
const clic = (id, f) => { const b = $('#' + id); if (b) b.onclick = f; };

function dessiner() {
  const m = moment(), p = page();
  emportee = null;
  poser(PAGES[m](), dessiner);
  const tourner = () => aller(p.entree ? 'vivre' : 'ecrire');

  if (m === 'ecrire') {
    lier('carnet-but', cleBut(), garderObjectif);
    clic('carnet-autres', ev => {
      document.querySelectorAll('.carnet-insp li').forEach(l => { l.hidden = false; });
      ev.currentTarget.remove();
    });
    clic('carnet-pourquoi', ev => {
      const s = $('#carnet-source');
      s.hidden = !s.hidden;
      ev.currentTarget.setAttribute('aria-expanded', !s.hidden);
    });
  } else if (m === 'vivre') {
    lier('carnet-pas', 'pas' + p.entree.id, garderPas);
    clic('carnet-changer', () => { reprendre(p.entree.texte); });
    clic('carnet-plus-petit', () => { tome = pages[MOTS[tome].plusPetit[0]] ? MOTS[tome].plusPetit[0] : 'semaine'; dessiner(); });
  } else if (m === 'bilan') {
    lier('carnet-bilan', 'bilan' + p.a_relire.id, garderBilan);
    clic('carnet-autre', ev => {
      const a = p.autre_chemin;
      $('#carnet-regard').innerHTML = `<p class="carnet-appel carnet-appel-doux"><span class="carnet-ctx">${dire(a.contexte)}</span>${dire(a.question)}</p>`;
      $('#carnet-bilan').placeholder = 'Du repos, du temps, un coup de main…';
      ev.currentTarget.remove();
      $('#carnet-bilan').focus();
    });
    clic('carnet-tourner', tourner);
  } else {
    clic('carnet-suivre', () => {
      // « En janvier, j'aimerais… » devient « En février, j'aimerais… » ; « En 2027 », « En 2028 ».
      const nom = { mois: nomMois, annee: an }[tome];
      reprendre(nom ? p.a_relire.texte.replace(new RegExp(`^(En |D['’]ici la fin d(e |['’]))${nom(p.a_relire.objectif.periode)}(?=[\\s,])`, 'i'),
        `En ${nom(p.du)}`) : p.a_relire.texte);
    });
    clic('carnet-tourner', tourner);
  }
}

const cleBut = () => 'but' + tome + page().du;
function reprendre(texte) {
  const cle = cleBut();
  if (!(brouillons[cle] || '').trim()) brouillons[cle] = texte;
  aller('ecrire');
}

/* ─── Garder ─── Les mots ne quittent le champ qu'une fois reçus par le serveur. */
async function envoyer(methode, route, corps, cle, pid = pages.profil) {
  const bouton = $('#carnet-garder'), avertir = t => { const m = $('#carnet-msg'); if (m) m.textContent = t; };
  if (bouton) bouton.disabled = true;
  avertir('');
  try {
    const r = await fetch(`/api/journal/${pid}${route && '/' + route}`, {
      method: methode, headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(corps) });
    const d = await r.json().catch(() => ({}));
    if (r.ok) { delete brouillons[cle]; return d; }
    avertir(d.erreur === 'verrouille' ? 'Tes mots restent ici. Reconnecte-toi à ton compte pour les garder.'
      : r.status < 500 && d.erreur ? d.erreur : "Tes mots restent ici. Réessaie dans un moment.");
  } catch (e) {
    avertir('Pas de connexion pour le moment. Tes mots restent ici, tu pourras les garder dès son retour.');
  }
  if (bouton) bouton.disabled = !!$('#echo-mots') && !$('#echo-mots').value.trim();
  return null;
}

/* La personne a pu changer d'onglet pendant l'envoi : on range la réponse à sa place. */
function ranger(t, cle, e, m) {
  noter(t, cle, e, m);
  if (t === tome && !emportee && $('#angle-plein.carnet')) dessiner(); else feuilleDuJour();
}
function noter(t, cle, e, m) {
  pages[t][cle] = e;
  vues[t] = m;
  const remplacer = l => [...l.filter(x => x.id !== e.id), e];
  if (e.objectif.duree === 'semaine' && pages.mois) pages.mois.semaines = remplacer(pages.mois.semaines);
  if (e.objectif.duree === 'mois' && pages.annee) pages.annee.mois = remplacer(pages.annee.mois);
}
async function garderObjectif(texte, cle) {
  const t = tome, p = page();
  const e = await envoyer('PUT', `objectif/${t}`, { texte, date: p.du > pages.date ? p.du : pages.date }, cle);
  if (e) ranger(t, 'entree', e, 'vivre');
}
async function garderPas(texte, cle) {
  const t = tome, e = await envoyer('PATCH', page().entree.id, { pas: texte }, cle);
  if (e) ranger(t, 'entree', e, 'vivre');
}
async function garderBilan(texte, cle) {
  const t = tome, e = await envoyer('PATCH', page().a_relire.id, { bilan: texte }, cle);
  if (e) ranger(t, 'a_relire', e, 'depose');
}

/* ─── Une question emportée du portrait d'un astre (2026-12-29) ───
   Maquette approuvée : maquettes/portrait_vers_carnet.html. La personne écrit son
   objectif à partir de la question. Si la période en a déjà un, il ne bouge pas :
   ses mots deviennent une note de son journal.
   `q` : { origine, cle, question, nom, de, retour, revenir } — `de` : « ta Lune en Scorpion » ;
   `retour` : les mots du bouton ; `revenir(garde)` rouvre la page d'où vient la question. */
let emportee = null;
window.carnetEmporter = async function (q) {      // rend un message si le carnet reste fermé
  const pid = profilId;
  try {
    if (!(await charger())) return pid === profilId ? 'Reconnecte-toi à ton compte pour ouvrir ton carnet.' : '';
  } catch (e) {
    return "Ton carnet s'ouvrira dès que la connexion reviendra.";
  }
  emportee = q;
  tome = 'semaine';
  dessinerEmportee();
  return '';
};

function dessinerEmportee() {
  const q = emportee, p = page(), e = p.entree, mots = MOTS[tome];
  poser(feuille(nomPeriode(tome, p.du), `
    <p class="carnet-ctx">Une question venue de ${T(q.de)}</p>
    <p class="carnet-q carnet-emportee">${dire(q.question)}</p>
    ${e ? `<p class="carnet-invite">${mots.ecrit()}</p>${butHTML(e)}
      <p class="carnet-appel">Qu'est-ce que cette question t'inspire\u00a0?<span class="carnet-ctx carnet-permis">Ton objectif reste tel quel. Ces mots iront dans ton journal.</span></p>`
    : `<p class="carnet-appel">${mots.appel()}</p>`}
    ${champ('carnet-emport', e ? 'Quelques mots' : mots.libelle, e ? "Quelques mots, si le cœur t'en dit…" : mots.amorce())}${message}
    <div class="carnet-pied">
      <button type="button" class="carnet-discret" id="carnet-portrait">${q.retour}</button>
      <button type="button" class="carnet-garder" id="carnet-garder">Garder ces mots</button></div>`, ongletsHTML()), dessinerEmportee);
  lier('carnet-emport', `emport-${q.cle}`, garderEmportee);
  clic('carnet-portrait', () => { emportee = null; q.revenir(false); });
}

async function garderEmportee(texte, cle) {
  const q = emportee, t = tome, p = page(), origine = q.origine;
  const e = p.entree
    ? await envoyer('POST', '', { texte, source_nom: q.nom, source_texte: q.question, origine }, cle)
    : await envoyer('PUT', `objectif/${t}`, { texte, date: p.du > pages.date ? p.du : pages.date, origine }, cle);
  if (!e) return;
  if (e.objectif && pages.profil === profilId) noter(t, 'entree', e, 'vivre');
  feuilleDuJour();
  // Encore sur cette page ? On revient d'où vient la question, où les mots l'attendent.
  if (emportee !== q || !$('#angle-plein.ouvert.carnet')) return;
  emportee = null;
  q.revenir(true);
}

/* Les mots nés d'une page du portrait ; `entrees` : tout le journal, du plus récent au plus ancien. */
window.carnetTrace = function (entrees, deLa) {
  const mots = entrees.filter(e => e.origine && !e.exercice && deLa(e.origine));
  // Sous la dernière réponse à chaque question : un geste pour s'y exercer, ou celui qui est en cours.
  const vues = new Set(), exercer = e => {
    const { astre, signe, vers } = e.origine, cle = `${astre}|${signe}|${vers}`;
    if (!vers || vues.has(cle)) return '';
    vues.add(cle);
    const x = entrees.find(y => y.exercice?.en_cours && ['astre', 'signe', 'vers'].every(c => y.origine[c] === e.origine[c]));
    return `<div class="exercer">${x ? momentHTML(x) : `<button type="button" class="lien-page" data-exercer="${cle}" data-nom="${T(e.source_nom || '').replace(/"/g, '&quot;')}">T'y exercer un peu</button>`}</div>`;
  };
  const quand = e => {
    const o = e.objectif;
    if (!o) return `Dans ton journal, le ${jourMois(new Date(e.cree_le))}`;
    return `Dans ton carnet, ${o.duree === 'annee' ? `en ${an(o.periode)}` : o.duree === 'mois'
      ? `en ${nomMois(o.periode)} ${an(o.periode)}` : `la semaine du ${jourMois(local(o.periode))}`}`;
  };
  const un = e => `<p class="carnet-ctx">${quand(e)}, tu as écrit</p>${butHTML(e)}${e.objectif?.bilan
    ? `<p class="carnet-ctx">À la fin, tu as ajouté</p><p class="carnet-main carnet-lu">${T(e.objectif.bilan.texte)}</p>` : ''}${exercer(e)}`;
  return mots.length ? un(mots[0]) + (mots.length > 1
    ? `<details class="carnet-plies"><summary class="carnet-discret">Relire mes autres mots</summary>${mots.slice(1).map(un).join('')}</details>` : '') : '';
};

/* ─── Relire, depuis le journal ─── `entrees` : tout le journal, pour les semaines du mois et les mois de l'année. */
window.carnetNomPeriode = o => nomPeriode(o.duree, o.periode);
window.carnetRelire = function (e, entrees) {
  const b = e.objectif.bilan, o = e.objectif;
  ouvrirAnglePlein('', feuille(nomPeriode(o.duree, o.periode), `<p class="carnet-invite">Tu avais écrit</p>
    ${butHTML(e)}${pasHTML(e, entrees)}${b ? `<p class="carnet-ctx carnet-regard-lu">${MOTS[o.duree].fin}</p>
    <p class="carnet-main carnet-lu">${T(b.texte)}</p>` : ''}
    <div class="carnet-pied"><button type="button" class="carnet-discret" id="carnet-retour">Revenir au journal</button></div>`), 'carnet');
  $('.angle-plein-corps').scrollTop = 0;
  $('#carnet-retour').onclick = () => ouvrirJournal();
};

/* ─── Relire son chemin (2026-12-30) ───
   Maquette approuvée : maquettes/relecture_temps.html. Une fois par mois au plus, une page
   ancienne revient sous « Ton journal » ; le serveur la choisit (moteur/relecture.py).
   La personne y répond si elle veut : un fil relie alors les deux pages, ici et dans
   « Le tour de ton année ». L'app rapporte ses mots, sans les compter ni les interpréter. */
let chemin = null;                              // { date, pages, echo, annees, profil }
const jourPage = e => local((e.objectif?.periode || e.cree_le).slice(0, 10));
const enTexte = d => `${jourMois(d)} ${d.getFullYear()}`;
const nombreDu = d => chemin?.annees[d.getFullYear()]?.mois[d.getMonth()];
const deLaPage = d => (/^[aeiouâéè]/.test(MOIS[d.getMonth()]) ? "d'" : 'de ') + MOIS[d.getMonth()];

window.carnetEcho = async function () {
  const pid = profilId, zone = $('#echo-jour');
  if (!zone) return;
  try {
    const r = await fetch(`/api/journal/${pid}/chemin?date=${aujourdhui()}`);
    if (pid !== profilId) return;
    if (!r.ok) { $('#echo-jour')?.replaceChildren(); return; }
    chemin = { ...await r.json(), profil: pid };
  } catch (e) { return; }                       // hors connexion : ce qui est déjà là reste
  if (pid === profilId) dessinerEcho();
};
function dessinerEcho() {
  const zone = $('#echo-jour');
  if (!zone || chemin?.profil !== profilId) return;
  const { echo, pages: combien } = chemin;
  let bloc = '';
  if (echo) {
    const d = jourPage(echo.page), ici = local(chemin.date), memeAn = d.getFullYear() === ici.getFullYear();
    const mois = MOIS[d.getMonth()] + (memeAn ? '' : ` ${d.getFullYear()}`);
    const ctx = echo.reponse ? `Aujourd'hui, tu as répondu à ta page ${echo.raison === 'mois' ? deLaPage(d) : `du ${jourMois(d)}`}`
      : echo.raison === 'mois' ? `En ${mois}, tu vivais aussi un mois ${nombreDu(d)}. Tu écrivais` : 'Il y a trois mois, tu écrivais';
    bloc = `<button type="button" class="echo" id="echo-ouvrir"><span class="carnet-ctx">${ctx}</span>
      <span class="carnet-main carnet-extrait">${T((echo.reponse || echo.page).texte)}</span></button>`;
  }
  zone.innerHTML = bloc + (combien ? '<button type="button" class="lien-page petit ital" id="annee-tour">Voir ton année</button>' : '');
  if (bloc) $('#echo-ouvrir').onclick = pageEcho;
  if (combien) $('#annee-tour').onclick = () => tourAnnee();
}

/* Les deux moments, l'un sous l'autre. */
function deuxPages(page, titres, suite, liees) {
  return `<div class="deux-pages${liees ? ' reliees' : ''}"><div class="temps avant"><i></i><span class="carnet-ctx">${titres[0]}</span>
      <p class="carnet-main carnet-but">${T(page.texte)}</p></div>
    <div class="temps"><i class="${liees ? '' : 'vide'}"></i><span class="carnet-ctx">${titres[1]}</span><div id="echo-suite">${suite}</div></div></div>`;
}
const reponseHTML = r => `<p class="carnet-main carnet-but">${T(r.texte)}</p>
  <button type="button" class="lien-page" id="echo-annee">Voir ces deux pages dans ton année</button>`;
function titresEcho({ page, raison }) {
  const d = jourPage(page), ici = local(chemin.date), nom = x => `${majuscule(MOIS[x.getMonth()])} ${x.getFullYear()}`;
  return raison === 'mois' ? [`${nom(d)}, un mois ${nombreDu(d)}`, `${nom(ici)}, de nouveau un mois ${nombreDu(ici)}`]
    : [`Le ${enTexte(d)}`, `Aujourd'hui, le ${jourMois(ici)}`];
}
function pageEcho() {
  const e = chemin.echo, d = jourPage(e.page), ici = local(chemin.date);
  const pourquoi = e.raison === 'mois'
    ? `Tes mois personnels suivent un cycle de 1 à 9. ${majuscule(MOIS[ici.getMonth()])} est pour toi un mois ${nombreDu(ici)}, comme ${MOIS[d.getMonth()]}${
      d.getFullYear() === ici.getFullYear() ? '' : ' ' + d.getFullYear()}. Le même climat revient, et tu peux voir comment tu le vis cette fois-ci.`
    : "Tu as écrit ces mots il y a trois mois. Ta Trame te les rapporte pour que tu les relises avec tes yeux d'aujourd'hui.";
  ouvrirAnglePlein('', feuille('Une page de ton carnet', `${deuxPages(e.page, titresEcho(e), e.reponse ? reponseHTML(e.reponse)
    : `<h3>En relisant ces mots, qu'est-ce qui te vient\u00a0?</h3>
      ${champ('echo-mots', 'Répondre à ta page', "Quelques mots, si le cœur t'en dit…")}${message}
      <div class="carnet-pied"><button type="button" class="carnet-discret" id="echo-dormir">Laisser dormir cette page</button>
        <button type="button" class="carnet-garder" id="carnet-garder">Garder ces mots</button></div>`, !!e.reponse)}
    <button type="button" class="carnet-discret" id="echo-pourquoi" aria-expanded="false">Pourquoi cette page\u00a0?</button>
    <div class="carnet-source" id="echo-source" hidden><p>${pourquoi}</p></div>`), 'carnet');
  $('.angle-plein-corps').scrollTop = 0;
  clic('echo-pourquoi', ev => { const s = $('#echo-source'); s.hidden = !s.hidden; ev.currentTarget.setAttribute('aria-expanded', !s.hidden); });
  clic('echo-annee', () => tourAnnee({ reponse: e.reponse }));
  clic('echo-dormir', dormir);
  if (!e.reponse) lier('echo-mots', 'echo' + e.page.id, garderReponse);
}
async function garderReponse(texte, cle) {
  const pid = chemin.profil, page = chemin.echo.page;
  const r = await envoyer('POST', '', { texte, reponse_a: page.id }, cle, pid);
  if (!r || pid !== profilId) return;
  chemin.echo.reponse = r;
  dessinerEcho();
  const deux = $('#angle-plein.ouvert .deux-pages');
  if (!deux || !$('#echo-suite')) return;
  $('#echo-suite').innerHTML = reponseHTML(r);
  clic('echo-annee', () => tourAnnee({ reponse: r, neuf: true }));
  void deux.offsetHeight;                       // la page d'abord sans fil, puis le fil descend
  deux.classList.add('reliees', 'neuves');
}
async function dormir() {
  const pid = chemin.profil;
  if (!await envoyer('PATCH', chemin.echo.page.id, { dort: true }, '', pid) || pid !== profilId) return;
  chemin.echo = null;
  dessinerEcho();
  fermerAnglePlein();
}
/* Depuis le journal : une réponse se relit avec la page qui l'a inspirée. */
window.carnetReliees = function (page, reponse) {
  ouvrirAnglePlein('', feuille('Deux pages de ton carnet', `${deuxPages(page, [page, reponse].map(e => `Le ${enTexte(jourPage(e))}`),
    `<p class="carnet-main carnet-but">${T(reponse.texte)}</p>`, true)}
    <div class="carnet-pied"><button type="button" class="carnet-discret" id="carnet-retour">Revenir au journal</button></div>`), 'carnet');
  $('.angle-plein-corps').scrollTop = 0;
  $('#carnet-retour').onclick = () => ouvrirJournal();
};

/* ─── Le tour de ton année ─── un point par page, un nœud par objectif du mois ou de
   l'année, un fil entre une page et sa réponse. `neuf` : ce fil-là se trace. */
const ABREGES = ['janv.', 'févr.', 'mars', 'avr.', 'mai', 'juin', 'juil.', 'août', 'sept.', 'oct.', 'nov.', 'déc.'];
const angleDu = d => -Math.PI / 2 + (d.getMonth() + (d.getDate() - 1) / 31) * Math.PI / 6;
const surCercle = (a, r) => [160 + r * Math.cos(a), 160 + r * Math.sin(a)].map(x => +x.toFixed(1));
async function tourAnnee({ annee, reponse, neuf } = {}) {
  const pid = profilId;
  let entrees;
  try {
    const r = await fetch(`/api/journal/${pid}`);
    if (!r.ok) throw new Error();
    entrees = await r.json();
    if (pid !== profilId) return;
  } catch (e) {
    if (pid === profilId) ouvrirAnglePlein('', feuille('Le tour de ton année', "<p class=\"carnet-invite\">Ton année s'ouvrira dès que la connexion reviendra.</p>"), 'carnet');
    return;
  }
  const ici = local(chemin.date), par = new Map(entrees.map(e => [e.id, e]));
  const ans = [...new Set([ici.getFullYear(), ...entrees.map(e => jourPage(e).getFullYear())])].sort();
  annee = annee || ici.getFullYear();
  const lesPages = entrees.filter(e => jourPage(e).getFullYear() === annee).sort((a, b) => jourPage(a) - jourPage(b) || (a.cree_le < b.cree_le ? -1 : 1));
  const nombres = chemin.annees[annee];
  const occupes = lesPages.map(e => jourPage(e).getMonth());
  let choisi = annee === ici.getFullYear() ? ici.getMonth() : occupes[occupes.length - 1] ?? 0;
  const noeud = e => ['mois', 'annee'].includes(e.objectif?.duree);
  const secteurs = ABREGES.map((nom, i) => {
    const a = -Math.PI / 2 + i * Math.PI / 6, b = a + Math.PI / 6;
    const [p, q, r, s, t, u, v] = [[a, 142], [b, 142], [b, 92], [a, 92], [(a + b) / 2, 125], [a, 100], [a, 108]].map(x => surCercle(...x));
    return `<g class="m" data-m="${i}" role="button" tabindex="0" aria-pressed="${i === choisi}" aria-label="${majuscule(MOIS[i])}">
      <path class="fond" d="M${p}A142,142 0 0 1 ${q}L${r}A92,92 0 0 0 ${s}Z"/><path d="M${u}L${v}" stroke="var(--encre3)" stroke-width=".8"/><text x="${t[0]}" y="${t[1]}">${nom}</text></g>`;
  }).join('');
  const fils = lesPages.filter(e => par.has(e.reponse_a) && jourPage(par.get(e.reponse_a)).getFullYear() === annee).map(e => {
    const trace = neuf && reponse?.id === e.id;
    return `<path d="M${surCercle(angleDu(jourPage(par.get(e.reponse_a))), 104)} Q160,160 ${surCercle(angleDu(jourPage(e)), 104)}" pathLength="1"${trace ? ' class="fil-neuf"' : ''} fill="none" stroke="var(--accent)" stroke-width="1.3" stroke-linecap="round" opacity=".85"/>`;
  }).join('');
  const points = lesPages.map(e => {
    const [x, y] = surCercle(angleDu(jourPage(e)), 104);
    return noeud(e) ? `<circle cx="${x}" cy="${y}" r="5" fill="var(--accent)"/>`
      : `<circle cx="${x}" cy="${y}" r="3.6" fill="#211c16" stroke="var(--accent-doux)" stroke-width="1.2"/>`;
  }).join('');
  const voisine = (n, avant) => ans.includes(n) ? `<button type="button" class="lien-page petit ital" data-an="${n}">${avant ? `‹ ${n}` : `${n} ›`}</button>` : '<span></span>';
  const voisines = ans.includes(annee - 1) || ans.includes(annee + 1) ? `<div class="annees-voisines">${voisine(annee - 1, true)}${voisine(annee + 1)}</div>` : '';
  ouvrirAnglePlein('', feuille('Le tour de ton année', `<svg class="anneau" viewBox="0 0 320 320" role="group" aria-label="Ton année ${annee}">
      <circle cx="160" cy="160" r="104" fill="none" stroke="var(--bord)"/>${secteurs}${fils}<g pointer-events="none">${points}</g>
      <circle cx="160" cy="160" r="33" fill="#241f19"/><text x="160" y="${nombres ? 153 : 160}" style="font-size:22px;fill:var(--encre)">${annee}</text>
      ${nombres ? `<text x="160" y="175">année ${nombres.annee}</text>` : ''}</svg>${voisines}<div id="annee-mois" aria-live="polite"></div>
    <p class="carnet-source"><span style="color:var(--accent)">●</span> un objectif du mois ou de l'année · ○ une page de ton journal<br>Un fil relie deux pages quand tu as répondu à l'une d'elles.</p>`), 'carnet');
  $('.angle-plein-corps').scrollTop = 0;

  const titre = e => ({ annee: "Ton objectif de l'année", mois: 'Ton objectif du mois', semaine: `Ton objectif, semaine du ${e.objectif && joursSemaine(e.objectif.periode)}` })[e.objectif?.duree]
    || `Le ${jourMois(jourPage(e))}${e.exercice ? ', un moment pour t\'exercer' : ''}`;
  const lien = e => {
    const autres = [par.get(e.reponse_a), ...entrees.filter(x => x.reponse_a === e.id)].filter(Boolean).map(jourPage)
      .map(d => d.getFullYear() === annee ? jourMois(d) : enTexte(d));
    return autres.length ? `<span class="carnet-ctx">Un fil la relie au ${autres.join(' et au ')}.</span>` : '';
  };
  const montrer = () => {
    const n = nombres?.mois[choisi], du = lesPages.filter(e => jourPage(e).getMonth() === choisi);
    du.sort((a, b) => noeud(b) - noeud(a));
    $('#annee-mois').innerHTML = `<h2 class="carnet-titre">${majuscule(MOIS[choisi])}${n ? `, un mois ${n}` : ''}</h2>${du.map(e => `<div class="annee-mot">
      <span class="carnet-ctx">${titre(e)}</span><p class="carnet-main plie">${T(e.texte)}</p>${e.objectif?.bilan
      ? `<span class="carnet-ctx">À la fin, tu as ajouté</span><p class="carnet-main carnet-lu plie">${T(e.objectif.bilan.texte)}</p>` : ''}${lien(e)}</div>`).join('')
      || '<p class="carnet-invite">Une page blanche.</p>'}`;
    // Une longue page se déplie sur place.
    document.querySelectorAll('#annee-mois .plie').forEach(p => {
      if (p.scrollHeight <= p.clientHeight + 4) return;
      p.insertAdjacentHTML('afterend', '<button type="button" class="carnet-discret">Lire la suite</button>');
      p.nextElementSibling.onclick = ev => { p.classList.remove('plie'); ev.currentTarget.remove(); };
    });
  };
  document.querySelectorAll('.anneau .m').forEach(g => {
    const choisir = () => {
      choisi = +g.dataset.m;
      document.querySelectorAll('.anneau .m').forEach(x => x.setAttribute('aria-pressed', x === g));
      montrer();
    };
    g.onclick = choisir;
    g.onkeydown = ev => { if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); choisir(); } };
  });
  document.querySelectorAll('[data-an]').forEach(b => { b.onclick = () => tourAnnee({ annee: +b.dataset.an }); });
  montrer();
}

/* ─── « Et toi, comment le dirais-tu ? » (2026-12-30) ───
   Maquette approuvée : maquettes/ca_me_ressemble.html. Les mots de la personne sur un
   astre de son ciel ; la page de lecture attend dessous. `garde(page)` les y rapporte. */
window.carnetRessemble = function (q) {
  const cle = `ressemble-${q.pid}-${q.cle}`;
  if (q.mots && !brouillons[cle]) brouillons[cle] = q.mots;
  const envoi = async mots => {
    const p = await envoyer('PUT', 'ressemble', { cle: q.cle, mots }, cle, q.pid);
    if (!p || q.pid !== profilId) return;
    q.garde(p);
    if ($('#ressemble-mots')) fermerAnglePlein();
  };
  poser(feuille(T(q.de), `<p class="carnet-appel">Et toi, comment le <span style="white-space:nowrap">dirais-tu\u00a0?</span><span class="carnet-ctx carnet-permis">Quelques mots suffisent. Tu pourras les changer.</span></p>
    ${champ('ressemble-mots', 'Dans tes mots', q.exemple)}${message}${piedHTML('ressemble-tard', 'Une autre fois', 'Garder ces mots')}
    ${q.mots ? '<button type="button" class="carnet-discret" id="ressemble-retirer">Retirer mes mots</button>' : ''}`));
  lier('ressemble-mots', cle, envoi);
  clic('ressemble-tard', () => { if (q.mots) delete brouillons[cle]; fermerAnglePlein(); });
  clic('ressemble-retirer', () => envoi(''));
};

/* ─── T'y exercer un peu (2026-12-30) ───
   Maquette approuvée : maquettes/sexercer.html. Sous une question du portrait à laquelle
   la personne a répondu : un geste, et le moment qu'elle choisit pour l'essayer. Ses mots
   l'attendent dans « Ta semaine » ; quelques jours plus tard, elle dit comment c'était.
   Un seul geste à la fois. Rien à cocher, rien de compté (moteur/exercices.py). */
const momentHTML = e => `<p class="carnet-ctx">Ces jours-ci, tu t'exerces</p><p class="carnet-main carnet-but">${T(e.texte)}</p>`;
const TITRE_EX = "T'y exercer un peu", COURS_EX = "Ces jours-ci, tu t'exerces";
let arrete = '';                                // le profil qui vient de s'arrêter là : dit une fois, puis plus rien
function exerciceJour() {
  const x = pages.exercice;
  if (!x) return arrete === pages.profil ? '<p class="petit ital" role="status">C\'est dans ton journal.</p>' : '';
  arrete = '';
  return `<button type="button" class="echo geste-jour" id="exercice-ouvrir"><span class="carnet-ctx">${x.raconter ? "Comment c'était, ces jours-ci\u00a0?" : COURS_EX}</span>
    <span class="carnet-main carnet-extrait">${T(x.entree.texte)}</span></button>`;
}
const noterExercice = (pid, x) => { if (pages && pages.profil === pid) pages.exercice = x.entree.exercice.en_cours ? x : null; };
const piedHTML = (id, gauche, droite) => `<div class="carnet-pied"><button type="button" class="carnet-discret" id="${id}">${gauche}</button>
  <button type="button" class="carnet-garder" id="carnet-garder">${droite}</button></div>`;

/* Le lien sous les mots de la personne. Écouté ici : la page de lecture se redessine sans nous. */
document.addEventListener('click', async ev => {
  const b = ev.target.closest?.('[data-exercer]');
  if (!b || b.disabled) return;
  const pid = profilId, [astre, signe, vers] = b.dataset.exercer.split('|'), origine = { astre, signe, vers };
  let d = null;
  b.disabled = true;
  try {
    const r = await fetch(`/api/journal/${pid}/exercice?${new URLSearchParams({ date: aujourdhui(), ...origine })}`);
    d = r.ok ? await r.json() : { ferme: true };
  } catch (e) { /* hors connexion */ }
  b.disabled = false;
  if (pid !== profilId) return;
  if (!d?.geste) {
    poser(feuille(TITRE_EX, `<p class="carnet-invite">${d ? 'Reconnecte-toi à ton compte pour ouvrir ton carnet.' : "Ce geste s'ouvrira dès que la connexion reviendra."}</p>`));
    return;
  }
  choisirMoment({ pid, origine, nom: b.dataset.nom, ...d.geste, ailleurs: !!d.en_cours, retour: 'Revenir à la lecture',
    garde: e => { const z = b.closest('.exercer'); if (z) z.innerHTML = momentHTML(e); } });
});

/* 1. Le geste, et son moment. `moment` : celui qu'on change. */
function choisirMoment(q) {
  const cle = 'moment' + Object.values(q.origine).join('-');
  if (q.moment && !brouillons[cle]) brouillons[cle] = q.moment;
  poser(feuille(TITRE_EX, `<p class="carnet-ctx">Une façon d'essayer</p><p class="idee">${dire(q.geste)}</p>
    <p class="carnet-appel">À quel moment aimerais-tu l'essayer\u00a0?<span class="carnet-ctx carnet-permis">Tu peux aussi l'adapter à ta façon.</span></p>
    ${champ('exercice-moment', 'Le moment choisi', 'La prochaine fois que…')}${message}
    ${q.ailleurs ? '<p class="carnet-ctx carnet-permis">Ce geste prendra la place de celui de ces jours-ci. Tes mots, eux, restent dans ton journal.</p>' : ''}
    ${piedHTML('exercice-tard', 'Une autre fois', 'Garder ce moment')}
    ${q.pourquoi ? `<button type="button" class="carnet-discret" id="exercice-pourquoi" aria-expanded="false" aria-controls="exercice-source">Pourquoi ce geste\u00a0?</button>
    <div class="carnet-source" id="exercice-source" hidden><p>${dire(q.pourquoi)}</p><p>${T(q.sources)}</p></div>` : ''}`));
  clic('exercice-tard', () => { delete brouillons[cle]; fermerAnglePlein(); });
  clic('exercice-pourquoi', ev => { const s = $('#exercice-source'); s.hidden = !s.hidden; ev.currentTarget.setAttribute('aria-expanded', !s.hidden); });
  lier('exercice-moment', cle, async texte => {
    const x = await envoyer('POST', 'exercice', { texte, origine: q.origine, source_nom: q.nom }, cle, q.pid);
    if (!x) return;
    noterExercice(q.pid, x);
    if (q.pid !== profilId) return;
    q.garde?.(x.entree);
    feuilleDuJour();
    if (!$('#exercice-moment')) return;         // la page a été fermée pendant l'envoi
    poser(feuille(TITRE_EX, `<h2 class="carnet-titre">C'est dans ton carnet</h2>${butHTML(x.entree)}
      <p class="carnet-invite">Tu retrouveras ces mots dans Le Jour. Dans quelques jours, tu pourras noter comment c'était.</p>
      <div class="carnet-pied"><button type="button" class="carnet-garder" id="exercice-fini">${q.retour}</button></div>`));
    clic('exercice-fini', fermerAnglePlein);
  });
}
const changerMoment = moment => {
  const x = pages.exercice;
  choisirMoment({ pid: pages.profil, origine: x.entree.origine, nom: x.entree.source_nom, geste: x.geste, pourquoi: x.pourquoi,
    sources: x.sources, moment, retour: 'Revenir au Jour' });
};

/* 2. En chemin : relire, changer son moment, noter un mot. */
function pageExercice() {
  const x = pages.exercice;
  poser(feuille(COURS_EX, `<p class="idee">${dire(x.geste)}</p><p class="carnet-ctx">Tu as choisi ton moment</p>${butHTML(x.entree)}
    ${piedHTML('exercice-changer', 'Changer mon moment', 'Noter un mot')}`));
  clic('exercice-changer', () => changerMoment(x.entree.texte));
  clic('carnet-garder', raconterExercice);
}

/* 3. Comment c'était. Un fil relie les deux moments ; la suite reste au choix. */
function raconterExercice() {
  const x = pages.exercice, pid = pages.profil, id = x.entree.id, cle = 'retour' + id;
  poser(feuille(x.raconter ? 'Quelques jours plus tard' : COURS_EX, deuxPages(x.entree, ['Tu avais choisi ce moment', "Aujourd'hui"],
    `<h3>Comment c'était\u00a0?</h3>${champ('exercice-retour', "Comment c'était", 'Ce que tu as remarqué, même un détail…')}${message}
     ${piedHTML('exercice-pas-venue', "L'occasion n'est pas venue", 'Garder ces mots')}`)));
  lier('exercice-retour', cle, async texte => {
    const r = await envoyer('POST', `exercice/${id}`, { texte }, cle, pid);
    if (!r) return;
    noterExercice(pid, r);
    if (pid !== profilId) return;
    feuilleDuJour();
    window.carnetEcho();
    const deux = $('#angle-plein.ouvert .deux-pages');
    if (!deux || !$('#exercice-retour')) return;
    suites(`<p class="carnet-main carnet-but">${T(texte)}</p>`);
    void deux.offsetHeight;                     // la page d'abord sans fil, puis le fil descend
    deux.classList.add('reliees', 'neuves');
  });
  clic('exercice-pas-venue', () => suites('<p class="carnet-invite">Elle viendra peut-être un autre jour.</p>'));

  function suites(avant) {
    $('#echo-suite').innerHTML = `${avant}<p class="carnet-appel">Et maintenant\u00a0?</p><div class="suites">
      <button type="button" id="suite-continuer">Continuer quelques jours</button><button type="button" id="suite-moment">Choisir un autre moment</button>
      <button type="button" id="suite-arreter">M'arrêter là, pour le moment</button></div>${message}`;
    const choix = suite => async () => {
      const r = await envoyer('POST', `exercice/${id}`, { suite }, cle, pid);
      if (!r) return;
      noterExercice(pid, r);
      if (suite === 'arreter') arrete = pid;
      if (pid !== profilId) return;
      feuilleDuJour();
      if ($('.suites')) fermerAnglePlein();
    };
    clic('suite-continuer', choix('continuer'));
    clic('suite-arreter', choix('arreter'));
    clic('suite-moment', () => changerMoment(''));
  }
}

/* Ce fichier peut arriver APRÈS la page du jour (bundle déjà en mémoire, fichier neuf
   après une mise à jour) : l'appel de chargerJour() est alors tombé dans le vide. */
window.carnetEcho();
window.carnetRafraichir();
})();
