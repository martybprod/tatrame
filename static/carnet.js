/* ═══════════════════════════════════════════════════════════════════
   LE CARNET — la page de la semaine (2026-12-28)
   Maquette approuvée : maquettes/objectif_semaine_carnet.html

   Une petite feuille dans « Aujourd'hui », sous le message du jour ;
   touchée, elle ouvre la page de carnet par-dessus le métier à tisser
   (#angle-plein). Trois moments, choisis par le serveur et par ce qui est
   déjà écrit : écrire, vivre la semaine, la relire (dimanche et lundi).

   Les mots de la personne restent dans le champ tant qu'ils ne sont pas
   gardés : ni une coupure de réseau, ni un toucher à côté ne les efface.

   Dépend des globaux du script principal : $, T, MOIS, profilId, profils,
   icono, ICONES_JOUR, ouvrirAnglePlein — appelés seulement au rendu.
   ═══════════════════════════════════════════════════════════════════ */
(function () {
'use strict';

const JOURS = ['dimanche', 'lundi', 'mardi', 'mercredi', 'jeudi', 'vendredi', 'samedi'];
const SOLEIL = `<circle cx="12" cy="12" r="4.5"/><path d="M8.1 10.4H15.9M8.1 13.6H15.9"/>
  <path d="M12 2.8V5M12 19v2.2M2.8 12H5M19 12h2.2M5.5 5.5l1.55 1.55M16.95 16.95l1.55 1.55M18.5 5.5l-1.55 1.55M7.05 16.95L5.5 18.5"/>`;

const TRAME = '<path d="M8 4v16M12 4v16M16 4v16M4 8h16M4 12h16M4 16h16"/>';
/* Jamais un « ? » seul au début d'une ligne. */
const dire = t => T(t).replace(/ ([?!:;»])/g, '\u00a0$1');

let page = null;        // la réponse du serveur, avec `profil`
let vue = null;         // un moment choisi par la personne ; null : le moment du jour
let brouillons = {};    // les mots pas encore gardés, par champ et par semaine

const local = iso => { const [a, m, j] = iso.split('-').map(Number); return new Date(a, m - 1, j); };
const iso = d => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
const aujourdhui = () => iso(new Date());
const jourMois = d => `${d.getDate() === 1 ? '1er' : d.getDate()} ${MOIS[d.getMonth()]}`;

/* « Semaine du 4 au 10 janvier », « Semaine du 28 décembre au 3 janvier » */
function nomSemaine(lundi) {
  const du = local(lundi), au = new Date(du.getFullYear(), du.getMonth(), du.getDate() + 6);
  const debut = du.getMonth() === au.getMonth() ? (du.getDate() === 1 ? '1er' : du.getDate()) : jourMois(du);
  return `Semaine du ${debut} au ${jourMois(au)}`;
}

function momentDuJour() {
  if (page.a_relire && !page.a_relire.objectif.bilan) return 'bilan';
  return page.entree ? 'vivre' : 'ecrire';
}
const moment = () => vue || momentDuJour();
const aVenir = () => page.du > page.date;

async function charger() {
  const pid = profilId;
  const r = await fetch(`/api/journal/${pid}/objectif/semaine?date=${aujourdhui()}`);
  if (pid !== profilId) return false;             // changé de profil entre-temps
  if (!r.ok) { page = null; return false; }
  if (!page || page.profil !== pid) brouillons = {};
  page = { ...await r.json(), profil: pid };
  vue = null;
  return true;
}

/* ─── La petite feuille, dans « Aujourd'hui » ─── */
function feuilleDuJour() {
  const zone = $('#carnet-jour');
  if (!zone || !page) return;
  // Relire peut attendre (« Tourner la page ») : la feuille suit alors la semaine ouverte.
  const m = momentDuJour() === 'bilan' && (!vue || vue === 'bilan') ? 'bilan' : page.entree ? 'vivre' : 'ecrire';
  const e = m === 'bilan' ? page.a_relire : page.entree;
  const annonce = m === 'ecrire' ? (aVenir() ? 'La semaine qui vient' : 'Ta semaine')
    : m === 'bilan' ? (local(page.date).getDay() === 0 ? "Ta semaine s'achève" : 'Ta semaine dernière')
    : (aVenir() ? 'Pour la semaine qui vient' : 'Ta semaine');
  zone.innerHTML = `<button type="button" class="carnet-feuille carnet-petite" id="carnet-ouvrir">
    <span class="carnet-ctx">${annonce}</span>
    ${m === 'ecrire'
      ? `<span class="carnet-q">Qu'est-ce qui te ferait envie${aVenir() ? '' : ' cette semaine'}\u00a0?</span>`
      : `<span class="carnet-main carnet-extrait">${T(e.texte)}</span>`}
    <span class="chev-plein" aria-hidden="true">⌄</span></button>`;
  $('#carnet-ouvrir').onclick = ouvrir;
}

window.carnetRafraichir = async function () {
  const zone = $('#carnet-jour');
  if (!zone) return;
  if (page && page.profil === profilId && page.date === aujourdhui()) feuilleDuJour();
  try {
    if (await charger()) feuilleDuJour(); else zone.innerHTML = '';
  } catch (e) {
    if (!page || page.profil !== profilId)
      zone.innerHTML = `<p class="quoi">Ta page de la semaine s'ouvrira dès que la connexion reviendra.</p>`;
  }
};

/* ─── La page ─── */
const champ = (id, libelle, amorce) => `<div class="carnet-lignes">
  <textarea id="${id}" class="carnet-main" rows="4" aria-label="${libelle}" placeholder="${amorce}"></textarea></div>`;
const message = '<p class="carnet-msg" id="carnet-msg" role="status"></p>';
const pasHTML = e => e.objectif.pas.length ? `<div class="carnet-pas">${e.objectif.pas.map(p =>
  `<p class="carnet-main"><span class="carnet-ctx">${JOURS[new Date(p.le).getDay()]}</span>${T(p.texte)}</p>`).join('')}</div>` : '';
const butHTML = e => `<p class="carnet-main carnet-but">${T(e.texte)}</p>`;
const feuille = (lundi, corps) => `<div class="carnet-tranche"><div class="carnet-feuille">
  <p class="carnet-date">${nomSemaine(lundi)}</p>${corps}</div></div>`;

const PAGES = {
  ecrire() {
    const prenom = ((profils.find(p => p.id === profilId) || {}).nom_affiche || '').trim().split(/\s+/)[0];
    const signes = { lune: ICONES_JOUR.phase, mois: TRAME, annee: SOLEIL };
    const raisons = page.inspirations.filter(i => i.pourquoi).map(i =>
      `<p>${i.source === 'mois' ? 'Pour ton mois' : 'Pour ton année'}, ${T(i.pourquoi[0].toLowerCase() + i.pourquoi.slice(1))}</p>`).join('');
    // La Lune d'abord : c'est elle qui change le plus vite.
    const ordre = [...page.inspirations].sort((a, b) => (b.source === 'lune') - (a.source === 'lune'));
    return feuille(page.du, `
      <h2 class="carnet-main carnet-titre">Bonne semaine${prenom ? `, ${T(prenom)}` : ''}</h2>
      <p class="carnet-invite">${aVenir() ? "Voici ce qui t'accompagnera." : "Voici ce qui t'accompagne ces jours-ci."}<br>Prends ce qui te parle.</p>
      <ul class="carnet-insp">${ordre.map(i => `<li>
        <span class="carnet-signe">${icono(signes[i.source] || '', 20)}</span>
        <p class="carnet-ctx">${dire(i.contexte)}</p><p class="carnet-q">${dire(i.question)}</p></li>`).join('')}</ul>
      <p class="carnet-appel">Et toi, qu'est-ce qui te ferait envie cette semaine\u00a0?</p>
      ${champ('carnet-but', 'Ton objectif de la semaine', "Cette semaine, j'aimerais…")}${message}
      <div class="carnet-pied">
        <button type="button" class="carnet-discret" id="carnet-pourquoi" aria-expanded="false" aria-controls="carnet-source">D'où viennent ces questions\u00a0?</button>
        <button type="button" class="carnet-garder" id="carnet-garder">Garder ces mots</button></div>
      <div class="carnet-source" id="carnet-source" hidden>
        <p>Les nombres de ton mois et de ton année donnent chacun un thème. Une planète active dans le ciel choisit la question.</p>
        ${raisons}${page.inspirations.some(i => i.source === 'lune')
          ? "<p>L'autre question vient de la Lune, selon la phase de la semaine et le domaine de ta vie où elle passe.</p>" : ''}</div>`);
  },
  vivre() {
    const e = page.entree, pas = e.objectif.pas;
    // La question de taille ne sert qu'au moment d'écrire ; ensuite, on demande des nouvelles.
    const nouveau = !pas.length && (aVenir() || iso(new Date(e.cree_le)) === page.date);
    const suite = aVenir() && pas.length ? '' : `
      <p class="carnet-appel">${nouveau ? dire(page.taille) : 'Comment ça se passe pour toi\u00a0?'}</p>
      ${champ('carnet-pas', 'Quelques mots', "Quelques mots, si le cœur t'en dit…")}`;
    return feuille(page.du, `
      <p class="carnet-invite">${aVenir() ? 'Pour la semaine qui vient, tu as écrit' : 'Cette semaine, tu as écrit'}</p>
      ${butHTML(e)}${pasHTML(e)}${suite}${message}
      <div class="carnet-pied">
        <button type="button" class="carnet-discret" id="carnet-changer">Changer mon objectif</button>
        ${suite ? '<button type="button" class="carnet-garder" id="carnet-garder">Garder</button>' : ''}</div>`);
  },
  bilan() {
    const e = page.a_relire, fin = local(page.date).getDay() === 0;
    return feuille(e.objectif.periode, `
      <h2 class="carnet-main carnet-titre">${fin ? "Ta semaine s'achève" : 'Ta semaine dernière'}</h2>
      <p class="carnet-invite">Tu avais écrit</p>${butHTML(e)}${pasHTML(e)}
      <div id="carnet-regard"><p class="carnet-appel">Qu'est-ce que cette semaine t'a apporté\u00a0?</p></div>
      ${champ('carnet-bilan', 'Ton regard sur la semaine', 'Une surprise, une fierté, une chose apprise sur toi…')}
      <button type="button" class="carnet-discret" id="carnet-autre">Ma semaine a pris un autre chemin</button>${message}
      <div class="carnet-pied">
        <button type="button" class="carnet-discret" id="carnet-tourner">Tourner la page</button>
        <button type="button" class="carnet-garder" id="carnet-garder">Déposer dans mon journal</button></div>`);
  },
  depose() {
    const e = page.a_relire;
    return feuille(e.objectif.periode, `
      <h2 class="carnet-main carnet-titre">C'est dans ton journal</h2>
      ${butHTML(e)}${pasHTML(e)}<p class="carnet-main carnet-lu">${T(e.objectif.bilan.texte)}</p>
      <div class="carnet-pied">
        ${page.entree ? '' : '<button type="button" class="carnet-discret" id="carnet-suivre">Poursuivre cet objectif</button>'}
        <button type="button" class="carnet-garder" id="carnet-tourner">${page.entree ? 'Tourner la page' : 'Nouvelle semaine'}</button></div>`);
  },
};

async function ouvrir() {
  if (page.date !== aujourdhui() || page.profil !== profilId) {      // l'app est restée ouverte la nuit
    try { await charger(); } catch (e) { /* hors connexion : la page déjà là reste lisible */ }
  }
  if (page) dessiner();
}

function aller(m) { vue = m; dessiner(); }

function dessiner() {
  const m = moment();
  ouvrirAnglePlein('', PAGES[m](), 'carnet');
  $('.angle-plein-corps').scrollTop = 0;
  feuilleDuJour();
  const bouton = $('#carnet-garder');
  const lier = (id, cle, garder) => {
    const c = $('#' + id);
    if (!c) return;
    const hauteur = () => { c.style.height = 'auto'; c.style.height = Math.max(4, Math.ceil(c.scrollHeight / 36)) * 36 + 'px'; };
    c.value = brouillons[cle] || '';
    const suivre = () => { brouillons[cle] = c.value; bouton.disabled = !c.value.trim(); hauteur(); };
    c.oninput = suivre;
    suivre();
    document.fonts?.ready.then(hauteur);
    bouton.onclick = () => garder(c.value.trim(), cle);
  };
  const clic = (id, f) => { const b = $('#' + id); if (b) b.onclick = f; };

  if (m === 'ecrire') {
    lier('carnet-but', 'but' + page.du, garderObjectif);
    clic('carnet-pourquoi', ev => {
      const s = $('#carnet-source');
      s.hidden = !s.hidden;
      ev.currentTarget.setAttribute('aria-expanded', !s.hidden);
    });
  } else if (m === 'vivre') {
    lier('carnet-pas', 'pas' + page.entree.id, garderPas);
    clic('carnet-changer', () => { reprendre(page.entree.texte); });
  } else if (m === 'bilan') {
    lier('carnet-bilan', 'bilan' + page.a_relire.id, garderBilan);
    clic('carnet-autre', ev => {
      const a = page.autre_chemin;
      $('#carnet-regard').innerHTML = `<p class="carnet-appel carnet-appel-doux"><span class="carnet-ctx">${dire(a.contexte)}</span>${dire(a.question)}</p>`;
      $('#carnet-bilan').placeholder = 'Du repos, du temps, un coup de main…';
      ev.currentTarget.remove();
      $('#carnet-bilan').focus();
    });
    clic('carnet-tourner', () => aller(page.entree ? 'vivre' : 'ecrire'));
  } else {
    clic('carnet-suivre', () => reprendre(page.a_relire.texte));
    clic('carnet-tourner', () => aller(page.entree ? 'vivre' : 'ecrire'));
  }
}

function reprendre(texte) {
  const cle = 'but' + page.du;
  if (!(brouillons[cle] || '').trim()) brouillons[cle] = texte;
  aller('ecrire');
}

/* ─── Garder ─── Les mots ne quittent le champ qu'une fois reçus par le serveur. */
async function envoyer(methode, chemin, corps, cle) {
  const bouton = $('#carnet-garder'), avertir = t => { const m = $('#carnet-msg'); if (m) m.textContent = t; };
  bouton.disabled = true;
  avertir('');
  try {
    const r = await fetch(`/api/journal/${page.profil}/${chemin}`, {
      method: methode, headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(corps) });
    const d = await r.json().catch(() => ({}));
    if (r.ok) { delete brouillons[cle]; return d; }
    avertir(d.erreur === 'verrouille' ? 'Tes mots restent ici. Reconnecte-toi à ton compte pour les garder.'
      : r.status < 500 && d.erreur ? d.erreur : "Tes mots restent ici. Réessaie dans un moment.");
  } catch (e) {
    avertir('Pas de connexion pour le moment. Tes mots restent ici, tu pourras les garder dès son retour.');
  }
  bouton.disabled = false;
  return null;
}

async function garderObjectif(texte, cle) {
  const e = await envoyer('PUT', 'objectif/semaine', { texte, date: page.du > page.date ? page.du : page.date }, cle);
  if (e) { page.entree = e; aller('vivre'); }
}
async function garderPas(texte, cle) {
  const e = await envoyer('PATCH', page.entree.id, { pas: texte }, cle);
  if (e) { page.entree = e; aller('vivre'); }
}
async function garderBilan(texte, cle) {
  const e = await envoyer('PATCH', page.a_relire.id, { bilan: texte }, cle);
  if (e) { page.a_relire = e; aller('depose'); }
}

/* ─── Relire, depuis le journal ─── */
window.carnetNomSemaine = nomSemaine;
window.carnetRelire = function (e) {
  const b = e.objectif.bilan;
  ouvrirAnglePlein('', feuille(e.objectif.periode, `<p class="carnet-invite">Tu avais écrit</p>
    ${butHTML(e)}${pasHTML(e)}${b ? `<p class="carnet-ctx carnet-regard-lu">À la fin de la semaine</p>
    <p class="carnet-main carnet-lu">${T(b.texte)}</p>` : ''}
    <div class="carnet-pied"><button type="button" class="carnet-discret" id="carnet-retour">Revenir au journal</button></div>`), 'carnet');
  $('.angle-plein-corps').scrollTop = 0;
  $('#carnet-retour').onclick = () => ouvrirJournal();
};
})();
