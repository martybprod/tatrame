/* ═══════════════════════════════════════════════════════════════════
   LE GUIDE DE LECTURE — « Les questions et la trame » (2026-12-07)
   Maquette validée : maquettes/guide_questions_trame.html

   Les textes sur soi (≈ 22 000 mots) ne se lisent plus par système
   (l'astre, puis le nombre, puis l'animal) mais par QUESTION DE VIE :
   chaque système y répond à sa façon (une « voix »). Chaque voix lue
   allume un point dans une rosace brodée propre à la personne (rotation
   et courbure tirées de la date de naissance).

   100 % déterministe : AUCUN nouvel appel réseau. Le guide relit le
   bundle déjà chargé au démarrage (window.TRAME_BUNDLE) et n'utilise
   que des textes du corpus. La question du jour suit trois règles
   fixes (saison qui commence → maison de la Lune → première question
   non terminée).

   Mémoire : localStorage `trame.guide.<profil>`. Chaque voix lue garde
   l'EMPREINTE de son texte : une mise à jour de l'app ne remet rien à
   zéro, seule une voix dont le texte a changé redevient « à lire ».

   Dépend des globaux du script principal (même portée lexicale) :
   profilId, T, LEX, nomMaison, ORDRE_DETAIL, montrer… — appelés
   seulement au rendu, donc jamais avant qu'ils existent.
   ═══════════════════════════════════════════════════════════════════ */
(function () {
'use strict';

const CLE = 'trame.guide.';
const MOTS_MIN = 230;            // vitesse de lecture moyenne (mots/minute)
const COUL = { ciel: '#d9b95c', nombre: '#c9805a', animal: '#7fa88f', carte: '#9c86c4' };
const QUI = { ciel: 'Ton ciel répond', nombre: 'Tes nombres répondent', animal: 'Ton animal répond', carte: 'Tes cartes répondent' };
const MOUVEMENT_REDUIT = matchMedia('(prefers-reduced-motion: reduce)');

/* ── Petits outils ─────────────────────────────────────────────── */
const esc = s => (typeof T === 'function' ? T(s) : String(s ?? ''));
// L'espace insécable devant ? : ! (typographie française) — jamais de « ? » seul en début de ligne.
const typo = s => String(s ?? '').replace(/ ([?:!;])/g, '\u00a0$1');
const mots = s => String(s || '').split(/\s+/).filter(Boolean).length;
function empreinte(s) {           // FNV-1a 32 bits — stable, sans dépendance
  let h = 0x811c9dc5;
  for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 0x01000193); }
  return (h >>> 0).toString(36);
}
// Le nom sans article (« la Lune » → « Lune ») : on écrit « ta Lune », « ton Ascendant ».
const nomAstre = k => String((LEX?.planetes?.[k]?.nom) || ({ asc: 'Ascendant', mc: 'Milieu du Ciel' }[k]) || k).replace(/^(le |la |l')/i, '');
const LIB = Object.fromEntries((typeof ORDRE_DETAIL !== 'undefined' ? ORDRE_DETAIL : []));
Object.assign(LIB, {
  comment_ca_marche: 'Comment ça marche', le_revers: 'Le revers', generationnel: 'Toute une génération',
  pourquoi_c_est_personnel: "Pourquoi c'est personnel", si_tu_ne_te_reconnais_pas: 'Si tu ne te reconnais pas',
  alimenter: 'Ce qui la nourrit', contrarie: 'Quand elle est contrariée', invitation_personnelle: "L'invitation",
  pour_l_annee: "Pour l'année",
});

/* Une liste de [intertitre, texte] à partir d'un objet du corpus, dans un
   ordre donné ; `resume` passe en tête sans intertitre. */
function sections(obj, ordre) {
  if (!obj) return [];
  const out = [];
  if (obj.resume) out.push(['', obj.resume]);
  for (const k of ordre) if (obj[k] && typeof obj[k] === 'string') out.push([LIB[k] || '', obj[k]]);
  return out;
}
const ORDRE_ASTRE = ['comment_ca_marche', 'au_quotidien', 'generationnel', 'le_revers'];
const ORDRE_NOMBRE = ['le_mouvement', 'de_quoi_il_s_agit', 'le_ciel_derriere', 'ce_qui_se_transmet', 'au_quotidien',
  'ce_qui_arrive_souvent', 'ce_que_tu_peux_en_faire', 'avec_les_autres', 'les_canaux', 'ce_qui_aide', 'ce_qui_nuit',
  'le_piege', 'la_place_dans_le_cycle', 'la_place_dans_l_annee', 'comment_savoir_que_c_est_reussi', 'si_tu_ne_te_reconnais_pas'];

/* ── Les voix : chaque fonction lit le bundle et rend {titre, de, sections}
   ou null (texte absent, thème incomplet…) — la voix est alors sautée. ── */
function voixAstre(B, cle) {
  const a = B.ciel?.astres?.[cle];
  if (!a?.textes) return null;
  const s = sections(a.textes.signe, ORDRE_ASTRE);
  const m = a.textes.maison;
  if (m) {
    s.push([`Où ça se joue — ${nomMaison(a.maison)}`, m.ou_ca_se_joue || '']);
    if (m.resume) s.push(['', m.resume]);
    for (const k of ['au_quotidien', 'pourquoi_c_est_personnel', 'le_revers'])
      if (m[k]) s.push([k === 'au_quotidien' ? 'Au quotidien, sur ce terrain' : LIB[k], m[k]]);
  }
  if (!s.length) return null;
  return { titre: `${cle === 'asc' || cle === 'mc' ? 'Ton' : (cle === 'lune' || cle === 'venus') ? 'Ta' : 'Ton'} ${nomAstre(cle)} en ${a.signe}`,
           de: a.maison && m ? `${nomAstre(cle)} en ${a.signe}, en maison ${a.maison}` : `${nomAstre(cle)} en ${a.signe}`,
           sections: s.filter(x => x[1]) };
}
function voixNombre(B, cle, nom) {
  const t = B.portrait?.textes?.[cle];
  const n = B.portrait?.nombres?.[cle];
  if (!t?.detail) return null;
  const val = n?.valeur ?? n?.base ?? '';
  return { titre: `${nom}${val !== '' ? ' : ' + val : ''}`, de: `${nom}${val !== '' ? ' · ' + val : ''}${t.detail.en_un_mot ? ' · ' + t.detail.en_un_mot : ''}`,
           sections: sections(t.detail, ORDRE_NOMBRE) };
}
function voixArcane(B, cle, nom) {
  const a = B.portrait?.textes?.[cle];
  if (!a) return null;
  const s = [];
  if (a.lecture) s.push(['', a.lecture]);
  if (a.lecture_etat) s.push(['Dans ton ciel', a.lecture_etat]);
  for (const k of ['alimenter', 'contrarie', 'invitation_personnelle']) if (a[k]) s.push([LIB[k], a[k]]);
  return s.length ? { titre: `${nom} : ${a.nom}`, de: `${nom} · ${a.nom}`, sections: s } : null;
}
function voixGlobaux(B, filtre) {
  const g = B.ciel?.globaux || {};
  const s = Object.entries(g).filter(([k]) => filtre(k)).map(([, v]) => [v.titre || '', v.texte || '']).filter(x => x[1]);
  return s;
}
function voixDetail(obj, titre, de) {
  if (!obj) return null;
  const s = sections(obj, ORDRE_NOMBRE);
  return s.length ? { titre, de, sections: s } : null;
}

/* Les 11 questions. Chaque voix : [id, système, fonction(B) → voix|null]. */
const QUESTIONS = [
  { id: 'qui', q: 'Qui es-tu au fond ?', voix: [
    ['soleil', 'ciel', B => voixAstre(B, 'soleil')],
    ['asc', 'ciel', B => voixAstre(B, 'asc')],
    ['periode', 'ciel', B => { const p = B.portrait?.textes?.periode_soleil; return p ? { titre: p.nom, de: `Ta période du Soleil · ${p.nom}`, sections: [['', p.essence], ['', p.texte]].filter(x => x[1]) } : null; }],
    ['chinois', 'animal', B => { const c = B.apercu?.chinois; if (!c?.portrait) return null;
      return { titre: c.signe, de: `${c.signe}${c.portrait.en_un_mot ? ' · ' + c.portrait.en_un_mot : ''}`,
        sections: [['', c.portrait.resume], ['', c.portrait.portrait], [c.nuance ? `La nuance de l'élément${c.nuance.en_un_mot ? ' · ' + c.nuance.en_un_mot : ''}` : '', c.nuance?.nuance]].filter(x => x[1]) }; }],
  ]},
  { id: 'besoin', q: 'De quoi as-tu besoin pour être bien ?', voix: [
    ['lune', 'ciel', B => voixAstre(B, 'lune')],
    ['foyer', 'nombre', B => voixNombre(B, 'foyer', 'Ton nombre du foyer')],
  ]},
  { id: 'aimer', q: 'Comment aimes-tu ?', voix: [
    ['venus', 'ciel', B => voixAstre(B, 'venus')],
  ]},
  { id: 'parler', q: 'Comment penses-tu et parles-tu ?', voix: [
    ['mercure', 'ciel', B => voixAstre(B, 'mercure')],
    ['voix', 'nombre', B => voixNombre(B, 'voix', 'Ton nombre de la voix')],
  ]},
  { id: 'avancer', q: "Qu'est-ce qui te fait avancer ?", voix: [
    ['mars', 'ciel', B => voixAstre(B, 'mars')],
    ['elan', 'nombre', B => voixNombre(B, 'elan', "Ton nombre de l'élan")],
    ['mc', 'ciel', B => voixAstre(B, 'mc')],
  ]},
  { id: 'vie', q: 'Vers quoi te mène ta vie ?', voix: [
    ['cap', 'nombre', B => voixNombre(B, 'cap', 'Ton but de vie')],
    ['lois', 'nombre', B => { const l = B.portrait?.textes?.lois; if (!l?.length) return null;
      const s = []; l.forEach(x => { s.push([`${x.nom}${x.en_un_mot ? ' · ' + x.en_un_mot : ''}`, x.le_principe]); if (x.le_pas) s.push(['Le pas', x.le_pas]); });
      return { titre: 'Les lois de ton but', de: `Les lois de ton but · ${l.length}`, sections: s.filter(x => x[1]) }; }],
    ['arcane_naissance', 'carte', B => voixArcane(B, 'arcane_naissance', 'Ta carte de naissance')],
  ]},
  { id: 'grandir', q: 'Où grandis-tu le plus facilement ?', voix: [
    ['jupiter', 'ciel', B => voixAstre(B, 'jupiter')],
    ['motifs_force', 'ciel', B => { const s = voixGlobaux(B, k => /^(element_dominant|modalite_dominante|maitre)/.test(k));
      return s.length ? { titre: 'Ce qui porte ton ciel', de: 'Élément, rythme et astre maître', sections: s } : null; }],
  ]},
  { id: 'temps', q: "Qu'est-ce qui te demande du temps ?", voix: [
    ['saturne', 'ciel', B => voixAstre(B, 'saturne')],
    ['arcane_fond', 'carte', B => voixArcane(B, 'arcane_fond', 'Ta carte de fond')],
  ]},
  { id: 'racines', q: "D'où viens-tu, où vas-tu ?", voix: [
    ['noeuds', 'ciel', B => { const n = B.portrait?.textes?.noeuds; if (!n) return null;
      const s = [[n.sud?.signe ? `D'où tu viens · ${n.sud.signe}` : "D'où tu viens", n.sud?.texte], [n.nord?.signe ? `Où tu vas · ${n.nord.signe}` : 'Où tu vas', n.nord?.texte]].filter(x => x[1]);
      return s.length ? { titre: "D'où tu viens, où tu vas", de: 'Les nœuds de la Lune', sections: s } : null; }],
    ['heritages', 'nombre', B => { const h = B.portrait?.textes?.heritages; if (!h || !Object.keys(h).length) return null;
      const s = []; Object.entries(h).forEach(([num, x]) => { s.push([`L'héritage ${num}${x.en_un_mot ? ' · ' + x.en_un_mot : ''}`, '']); s.push(...sections(x, ORDRE_NOMBRE)); });
      return { titre: 'Tes héritages', de: `Tes héritages · ${Object.keys(h).join(', ')}`, sections: s.filter(x => x[0] || x[1]) }; }],
    ['pluton', 'ciel', B => voixAstre(B, 'pluton')],
  ]},
  { id: 'unique', q: "Qu'est-ce qui te rend unique ?", voix: [
    ['uranus', 'ciel', B => voixAstre(B, 'uranus')],
    ['neptune', 'ciel', B => voixAstre(B, 'neptune')],
    ['motifs_trait', 'ciel', B => { const s = voixGlobaux(B, k => !/^(element_dominant|modalite_dominante|maitre)/.test(k));
      return s.length ? { titre: 'Les motifs de ton ciel', de: 'Ce qui se remarque dans ton ciel', sections: s } : null; }],
  ]},
  { id: 'saison', q: 'Quelle saison traverses-tu ?', saison: true, voix: [
    ['annee_perso', 'nombre', B => { const a = B.jour?.textes?.annee_perso; const n = B.jour?.jour?.annee_personnelle;
      return voixDetail(a?.detail, `Ton année ${n ?? ''}`.trim(), `Ton année personnelle${n != null ? ' · ' + n : ''}`); }],
    ['mois_perso', 'nombre', B => { const m = B.jour?.textes?.mois_perso; const n = B.jour?.jour?.mois_personnel;
      return voixDetail(m?.detail || m, `Ton mois ${n ?? ''}`.trim(), `Ton mois personnel${n != null ? ' · ' + n : ''}`); }],
    ['traversee', 'nombre', B => { const v = B.jour?.vie; return voixDetail(v?.corpus, `Ta traversée · ${v?.age_ans ?? ''} ans`, `Ta traversée de vie${v?.corpus?.en_un_mot ? ' · ' + v.corpus.en_un_mot : ''}`); }],
  ]},
];
/* La maison que la Lune éclaire → la question qui lui répond. */
const MAISON_QUESTION = { 1: 'qui', 2: 'grandir', 3: 'parler', 4: 'besoin', 5: 'unique', 6: 'temps',
  7: 'aimer', 8: 'racines', 9: 'grandir', 10: 'avancer', 11: 'vie', 12: 'unique' };

/* ── État ──────────────────────────────────────────────────────── */
let ETAT = null, ETAT_PROFIL = null, MODELE = null;
function charger() {
  if (ETAT_PROFIL === profilId && ETAT) return;
  ETAT_PROFIL = profilId;
  let d = null;
  try { d = JSON.parse(localStorage.getItem(CLE + profilId) || 'null'); } catch (e) {}
  ETAT = (d && typeof d.lus === 'object') ? d : { lus: {}, pos: null, saison: null, vue: null };
}
function sauver() { try { localStorage.setItem(CLE + profilId, JSON.stringify(ETAT)); } catch (e) {} }
const estLue = v => ETAT.lus[v.id] === v.emp;

/* Le modèle : les questions avec leurs voix résolues sur le bundle. */
function construire(B) {
  return QUESTIONS.map(q => {
    const voix = q.voix.map(([id, sys, f]) => {
      let r = null;
      try { r = f(B); } catch (e) { r = null; }
      if (!r || !r.sections?.length) return null;
      const brut = r.sections.map(s => s.join(' ')).join(' ');
      return { id, sys, ...r, mots: mots(brut), emp: empreinte(brut) };
    }).filter(Boolean);
    return { ...q, voix, mots: voix.reduce((a, v) => a + v.mots, 0) };
  }).filter(q => q.voix.length);
}
const minutes = n => Math.max(1, Math.round(n / MOTS_MIN));
const lusDe = q => q.voix.filter(estLue).length;

/* La question du jour — trois règles, la première qui s'applique gagne. */
function questionDuJour(B) {
  const j = B.jour?.jour || {};
  const saisonCle = `${j.annee_personnelle}-${j.mois_personnel}`;
  const qSaison = MODELE.find(q => q.saison);
  // 1. Une saison commence : mois ou année personnelle a changé depuis la dernière visite.
  if (ETAT.saison && ETAT.saison.cle !== saisonCle) ETAT.saison = { cle: saisonCle, depuis: B.jour?.date };
  if (!ETAT.saison) ETAT.saison = { cle: saisonCle, depuis: null };   // première fois : pas de « nouveau »
  sauver();
  const recente = ETAT.saison.depuis && B.jour?.date &&
    (new Date(B.jour.date) - new Date(ETAT.saison.depuis)) / 864e5 < 3;
  if (recente && qSaison && lusDe(qSaison) < qSaison.voix.length)
    return { q: qSaison, pourquoi: `Ton mois ${j.mois_personnel} commence : voici ce que cette nouvelle saison t'apporte.` };
  // 2. La maison que la Lune éclaire aujourd'hui.
  const m = j.lune?.maison;
  const qLune = m && MODELE.find(q => q.id === MAISON_QUESTION[m]);
  if (qLune && lusDe(qLune) < qLune.voix.length) {
    const quoi = LEX?.maisons?.[m]?.quoi;
    return { q: qLune, pourquoi: `Aujourd'hui, la Lune éclaire ta maison ${m}${quoi ? ' : ' + quoi : ''}. Un bon moment pour lire cette question.` };
  }
  // 3. La première question pas encore terminée.
  const suite = MODELE.find(q => lusDe(q) < q.voix.length);
  if (suite) return { q: suite, pourquoi: lusDe(suite) ? 'Tu avais commencé cette question : elle t\'attend là où tu l\'as laissée.' : 'La suite de ta lecture.' };
  return { q: qLune || MODELE[0], fini: true, pourquoi: 'Toutes tes questions sont lues. Ta rosace est complète : relis celle que tu veux.' };
}

/* ── La rosace brodée ──────────────────────────────────────────── */
function graine(B) {
  const n = B.portrait?.profil?.naissance || {};
  return (n.jour || 1) * 31 + (n.mois || 1) * 12 + (n.annee || 2000);
}
function rosace(B, opts = {}) {
  const W = 320, H = 300, cx = W / 2, cy = H / 2, n = MODELE.length;
  const g = graine(B), rot = (g % 360) * Math.PI / 180, courbe = .35 + (g % 7) / 20;
  let fils = '', points = '';
  const fond = `<circle cx="${cx}" cy="${cy}" r="132" fill="none" stroke="var(--bord)" stroke-width=".6"/>`
    + `<circle cx="${cx}" cy="${cy}" r="3" fill="${COUL.ciel}"/>`;
  MODELE.forEach((q, i) => {
    const a = rot + i * 2 * Math.PI / n;
    let px = cx, py = cy, tout = `M${cx},${cy}`, lu = `M${cx},${cy}`, continu = true;
    q.voix.forEach((v, k) => {
      const r = 52 + k * 24, b = a + courbe * k * .18;
      const x = cx + r * Math.cos(b), y = cy + r * Math.sin(b);
      const mx = (px + x) / 2 + 9 * Math.cos(b + Math.PI / 2), my = (py + y) / 2 + 9 * Math.sin(b + Math.PI / 2);
      const seg = ` Q${mx.toFixed(1)},${my.toFixed(1)} ${x.toFixed(1)},${y.toFixed(1)}`;
      tout += seg;
      const ok = estLue(v);
      if (ok && continu) lu += seg; else continu = false;
      points += ok
        ? `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="8" fill="${COUL[v.sys]}" opacity=".14"/><circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="4.2" fill="${COUL[v.sys]}"/>`
        : `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="2.6" fill="none" stroke="var(--encre3)" stroke-opacity=".7" stroke-width="1"/>`;
      px = x; py = y;
    });
    fils += `<path d="${tout}" fill="none" stroke="${opts.classe === 'gd-medaillon' ? 'var(--encre3)' : 'var(--bord)'}" stroke-width="${opts.classe === 'gd-medaillon' ? 1.6 : .9}" stroke-dasharray="2 4"/>`;
    if (lu.length > 12) fils += `<path d="${lu}" fill="none" stroke="${COUL.ciel}" stroke-width="1.4" stroke-linecap="round"`
      + `${opts.neuve === q.id && !MOUVEMENT_REDUIT.matches ? ' class="gd-neuf" pathLength="1"' : ''}/>`;
  });
  const total = MODELE.reduce((a, q) => a + q.voix.length, 0), nbLus = MODELE.reduce((a, q) => a + lusDe(q), 0);
  return `<svg class="${opts.classe || 'gd-rosace'}" viewBox="0 0 ${W} ${H}" role="img" aria-label="Ta rosace : ${nbLus} voix lues sur ${total}">${fond}${fils}${points}</svg>`;
}

/* ── Styles (injectés une fois) ────────────────────────────────── */
function styles() {
  if (document.getElementById('gd-styles')) return;
  const css = `
.gd-carte{position:relative;border-color:#5a4a26;background:linear-gradient(180deg,#221d15,#1b1713);margin-top:14px}
.gd-carte .chapo{padding-right:92px}
.gd-carte .gd-q{font-family:var(--serif);font-size:23px;line-height:1.3;color:var(--encre);padding-right:70px;margin-top:2px}
.gd-carte .gd-pourquoi{font-size:14.5px;color:var(--encre2);line-height:1.55;margin-top:8px}
.gd-carte .gd-medaillon{position:absolute;top:10px;right:8px;width:92px;height:86px;opacity:.95;pointer-events:none}
.gd-puces{display:flex;gap:6px;flex-wrap:wrap;margin-top:12px}
.gd-puce{font-size:12px;color:var(--encre2);border:1px solid var(--bord);border-radius:999px;padding:3px 10px 3px 8px;display:inline-flex;align-items:center;gap:6px}
.gd-puce i{width:14px;height:3px;border-radius:2px;display:block}
.gd-rangee{display:flex;align-items:center;gap:12px;flex-wrap:wrap;margin-top:14px}
.gd-bouton{background:var(--accent);color:#1a150c;border:0;border-radius:999px;font:600 14.5px var(--sans);padding:10px 20px;cursor:pointer}
.gd-bouton.discret{background:none;color:var(--accent-doux);border:1px solid var(--bord)}
.gd-lien{background:none;border:0;color:var(--encre2);font:13px var(--sans);cursor:pointer;text-decoration:underline;text-underline-offset:3px;padding:0}
.gd-min{font-size:12.5px;color:var(--encre3)}
#guide{position:fixed;inset:0;z-index:60;background:var(--papier);overflow-y:auto;overscroll-behavior:contain;-webkit-overflow-scrolling:touch}
#guide[hidden]{display:none}
.gd-barre{position:sticky;top:0;z-index:2;display:flex;justify-content:space-between;align-items:center;gap:10px;padding:12px 16px;background:color-mix(in srgb,var(--papier) 92%,transparent);backdrop-filter:blur(6px);border-bottom:1px solid var(--bord)}
.gd-barre button{background:none;border:0;color:var(--encre2);font:14px var(--sans);cursor:pointer;padding:6px 4px}
.gd-barre .gd-compte{font-size:12.5px;color:var(--encre3)}
.gd-prog{position:absolute;left:0;bottom:-1px;height:2px;background:var(--accent);width:0;transition:width .2s}
.gd-page{max-width:640px;margin:0 auto;padding:18px 20px 80px}
.gd-page h2{font-family:var(--serif);font-weight:500;font-size:28px;line-height:1.25;color:var(--encre)}
.gd-page .gd-sous{font-size:14px;color:var(--encre2);margin-top:6px;line-height:1.55}
.gd-cadre{margin:16px 0 6px;border:1px solid var(--bord);border-radius:14px;background:var(--papier2);padding:6px}
.gd-rosace{display:block;width:100%;max-width:420px;height:auto;margin:0 auto}
.gd-legende{display:flex;gap:14px;flex-wrap:wrap;font-size:12px;color:var(--encre3);margin:10px 2px 4px}
.gd-legende span{display:inline-flex;align-items:center;gap:6px}
.gd-legende i{width:12px;height:3px;border-radius:2px;display:block}
.gd-groupe{font-size:11px;text-transform:uppercase;letter-spacing:.13em;color:var(--encre3);margin:22px 0 4px}
.gd-question{display:flex;align-items:center;gap:12px;width:100%;text-align:left;background:none;border:0;border-bottom:1px solid var(--bord);padding:13px 2px;cursor:pointer;color:inherit;font:inherit}
.gd-question .gd-fils{flex:none;display:flex;gap:2px}
.gd-question .gd-fils i{width:4px;height:22px;border-radius:2px;background:var(--bord)}
.gd-question .gd-t{flex:1;font-family:var(--serif);font-size:17px;line-height:1.3;color:var(--encre)}
.gd-question.lue .gd-t{color:var(--encre2)}
.gd-question .gd-t small{display:block;font:12.5px var(--sans);color:var(--accent-doux);margin-top:3px}
.gd-question .gd-m{font-size:12px;color:var(--encre3);white-space:nowrap}
.gd-question.jour{background:var(--papier2);border:1px solid #4a3d22;border-radius:10px;padding:12px 10px}
.gd-neuf-etiq{font:10px var(--sans);text-transform:uppercase;letter-spacing:.1em;color:#1a150c;background:var(--accent-doux);border-radius:999px;padding:2px 7px;margin-left:6px;vertical-align:2px}
.gd-lecture{font-family:var(--serif);font-size:var(--gd-taille,18.5px);line-height:1.65;color:var(--encre)}
.gd-voix{margin-top:30px;padding-left:16px;border-left:3px solid var(--c)}
.gd-voix .gd-qui{font:600 11px var(--sans);letter-spacing:.13em;text-transform:uppercase;color:var(--c)}
.gd-voix .gd-de{font:13px var(--sans);color:var(--encre3);margin:3px 0 12px;line-height:1.5}
.gd-voix h4{font:600 12px var(--sans);letter-spacing:.12em;text-transform:uppercase;color:var(--encre2);margin:22px 0 8px}
.gd-voix p+p{margin-top:13px}
.gd-voix .gd-lu{margin-top:16px;font:13px var(--sans);color:var(--encre3);background:none;border:1px solid var(--bord);border-radius:999px;padding:6px 12px;cursor:pointer}
.gd-voix .gd-lu[aria-pressed="true"]{color:var(--accent-doux);border-color:#5a4a26}
.gd-voix.depot{animation:gd-depot 1.6s ease}
@keyframes gd-depot{0%,40%{background:color-mix(in srgb,var(--accent) 10%,transparent)}100%{background:transparent}}
.gd-fin{margin-top:40px;text-align:center;border-top:1px solid var(--bord);padding-top:26px}
.gd-fin p{font-family:var(--serif);font-size:19px;color:var(--encre)}
.gd-fin .gd-min{display:block;margin-top:6px}
.gd-fin .gd-rangee{justify-content:center}
.gd-fin .gd-rosace{max-width:300px;margin:14px auto 4px}
.gd-taille{display:flex;gap:4px}
.gd-neuf{stroke-dasharray:1;stroke-dashoffset:1;animation:gd-trace 1.6s cubic-bezier(.2,0,0,1) .3s forwards}
@keyframes gd-trace{to{stroke-dashoffset:0}}
@media (prefers-reduced-motion:reduce){.gd-voix.depot{animation:none}.gd-prog{transition:none}}`;
  const st = document.createElement('style');
  st.id = 'gd-styles'; st.textContent = css;
  document.head.appendChild(st);
}

const court = v => /^(Ton|Ta) /.test(v.titre) ? v.titre.replace(/^T/, 't').split(' en ')[0].split(' : ')[0].split(' · ')[0] : v.titre.split(' : ')[0];
const puces = q => q.voix.map(v => `<span class="gd-puce"><i style="background:${COUL[v.sys]}"></i>${esc(court(v))}</span>`).join('');
const prenom = B => (B.portrait?.profil?.prenoms_nom?.[0]) || (B.portrait?.profil?.nom_affiche || '').split(' ')[0] || '';

/* ── ① La carte dans Le Jour ───────────────────────────────────── */
function carteJour() {
  const B = window.TRAME_BUNDLE, hote = document.getElementById('guide-jour');
  if (!hote || typeof profilId === 'undefined') return;
  // Bundle absent, d'un autre profil (bascule sans rechargement) ou thème incomplet : rien.
  if (!B || B.jour?.complet === false || (B.jour?.profil_id && B.jour.profil_id !== profilId)) { hote.innerHTML = ''; return; }
  styles(); charger();
  MODELE = construire(B);
  if (!MODELE.length) { hote.innerHTML = ''; return; }
  const { q, pourquoi, fini } = questionDuJour(B);
  const reste = q.voix.filter(v => !estLue(v)), nom = prenom(B);
  const min = minutes((fini ? q.voix : reste).reduce((a, v) => a + v.mots, 0));
  hote.innerHTML = `<div class="carte gd-carte">
    ${rosace(B, { classe: 'gd-medaillon' })}
    <div class="chapo">${nom ? esc(nom) + ', une' : 'Une'} question pour toi aujourd'hui</div>
    <div class="gd-q">${esc(typo(q.q))}</div>
    <p class="gd-pourquoi">${esc(pourquoi)}</p>
    <div class="gd-puces">${puces(q)}</div>
    <div class="gd-rangee">
      <button class="gd-bouton" type="button" data-gd="lire">${fini ? 'Relire' : lusDe(q) ? 'Reprendre' : 'Lire'}</button>
      <span class="gd-min">${q.voix.length} voix · ≈ ${min} min · à ton rythme</span>
    </div>
    <div class="gd-rangee" style="margin-top:10px"><button class="gd-lien" type="button" data-gd="trame">${nom ? 'En apprendre plus sur ' + esc(nom) : 'Toutes tes questions'}</button></div>
  </div>`;
  hote.querySelector('[data-gd="lire"]').onclick = () => ouvrir({ question: q.id });
  hote.querySelector('[data-gd="trame"]').onclick = () => ouvrir({});
}

/* ── ② et ③ : le plein écran ───────────────────────────────────── */
let OBS = null, TEMPS = new Map(), ENTREE = new Map(), QUESTION_OUVERTE = null;
function racine() {
  let g = document.getElementById('guide');
  if (!g) {
    g = document.createElement('div');
    g.id = 'guide'; g.hidden = true;
    g.setAttribute('role', 'dialog'); g.setAttribute('aria-modal', 'true'); g.setAttribute('aria-label', 'Ta trame');
    document.body.appendChild(g);
    document.addEventListener('keydown', e => { if (e.key === 'Escape' && !g.hidden) fermer(); });
    g.addEventListener('scroll', () => suivreDefilement(g), { passive: true });
  }
  return g;
}
function ouvrir({ question } = {}) {
  const g = racine();
  g.hidden = false;
  document.documentElement.style.overflow = 'hidden';
  if (question) pageQuestion(question); else pageTrame();
  try { journalActivite?.('guide', question || 'trame'); } catch (e) {}
}
function fermer() {
  const g = racine();
  g.hidden = true; QUESTION_OUVERTE = null;
  document.documentElement.style.overflow = '';
  OBS?.disconnect();
  carteJour();
}

function pageTrame(neuve) {
  const B = window.TRAME_BUNDLE, g = racine();
  QUESTION_OUVERTE = null; OBS?.disconnect();
  const total = MODELE.reduce((a, q) => a + q.voix.length, 0), nbLus = MODELE.reduce((a, q) => a + lusDe(q), 0);
  const qLues = MODELE.filter(q => lusDe(q) === q.voix.length).length;
  const resteMin = minutes(MODELE.reduce((a, q) => a + q.voix.filter(v => !estLue(v)).reduce((b, v) => b + v.mots, 0), 0));
  const duJour = questionDuJour(B).q, nom = prenom(B);
  const ligne = q => {
    const l = lusDe(q), fini = l === q.voix.length, jour = q.id === duJour.id;
    const fils = q.voix.map(v => `<i style="${estLue(v) ? 'background:' + COUL[v.sys] : ''}"></i>`).join('');
    const neuf = q.saison && ETAT.saison?.depuis && !fini;
    return `<button type="button" class="gd-question ${fini ? 'lue' : ''} ${jour ? 'jour' : ''}" data-q="${q.id}">
      <span class="gd-fils" aria-hidden="true">${fils}</span>
      <span class="gd-t">${esc(typo(q.q))}${neuf ? '<span class="gd-neuf-etiq">nouveau</span>' : ''}${l && !fini ? `<small>${l} voix lue${l > 1 ? 's' : ''} sur ${q.voix.length}</small>` : ''}</span>
      <span class="gd-m">${fini ? 'lue' : '≈ ' + minutes(q.voix.filter(v => !estLue(v)).reduce((a, v) => a + v.mots, 0)) + ' min'}</span></button>`;
  };
  g.innerHTML = `<div class="gd-barre"><button type="button" data-gd="fermer">‹ Le Jour</button><span class="gd-compte">${nbLus} voix sur ${total}</span></div>
    <div class="gd-page">
      <h2>${nom ? 'La trame de ' + esc(nom) : 'Ta trame'}</h2>
      <p class="gd-sous">${qLues} question${qLues > 1 ? 's' : ''} lue${qLues > 1 ? 's' : ''} sur ${MODELE.length}${nbLus < total ? ` · il reste ≈ ${resteMin} min, à lire quand tu veux` : ' · toutes tes voix sont lues'}.
        Chaque question réunit ce que ton ciel, tes nombres, tes cartes et ton animal en disent ; chaque voix lue allume un point de ta rosace.</p>
      <div class="gd-cadre">${rosace(B, { neuve })}</div>
      <div class="gd-legende">${Object.keys(COUL).map(k => `<span><i style="background:${COUL[k]}"></i>${{ ciel: 'ton ciel', nombre: 'tes nombres', animal: 'ton animal', carte: 'tes cartes' }[k]}</span>`).join('')}</div>
      <div class="gd-groupe">La question du jour</div>
      ${ligne(duJour)}
      <div class="gd-groupe">Toutes les questions</div>
      ${MODELE.filter(q => q.id !== duJour.id).map(ligne).join('')}
    </div>`;
  g.querySelector('[data-gd="fermer"]').onclick = fermer;
  g.querySelectorAll('[data-q]').forEach(b => b.onclick = () => pageQuestion(b.dataset.q));
  g.scrollTop = 0;
}

function pageQuestion(id) {
  const B = window.TRAME_BUNDLE, g = racine();
  const q = MODELE.find(x => x.id === id);
  if (!q) return pageTrame();
  QUESTION_OUVERTE = q.id;
  TEMPS = new Map(); ENTREE = new Map();
  const voixHtml = q.voix.map(v => `<section class="gd-voix" style="--c:${COUL[v.sys]}" data-v="${v.id}">
      <div class="gd-qui">${QUI[v.sys]}</div>
      <div class="gd-de">${esc(v.de)} · ≈ ${minutes(v.mots)} min</div>
      ${v.sections.map(([h, t]) => `${h ? `<h4>${esc(h)}</h4>` : ''}${t ? `<p>${esc(t)}</p>` : ''}`).join('')}
      <button type="button" class="gd-lu" aria-pressed="${estLue(v)}">${estLue(v) ? 'Lue ✓' : 'Marquer comme lue'}</button>
      <span class="gd-sentinelle" aria-hidden="true"></span>
    </section>`).join('');
  const taille = ETAT.taille || 18.5;
  g.innerHTML = `<div class="gd-barre" style="position:sticky"><button type="button" data-gd="trame">‹ Ta trame</button>
      <span class="gd-taille"><button type="button" data-gd="moins" aria-label="Texte plus petit">A−</button><button type="button" data-gd="plus" aria-label="Texte plus grand">A+</button></span>
      <span class="gd-compte" data-gd="compte"></span><i class="gd-prog"></i></div>
    <div class="gd-page gd-lecture" style="--gd-taille:${taille}px">
      <h2>${esc(typo(q.q))}</h2>
      <p class="gd-sous" style="font-family:var(--sans)">${q.voix.length > 1 ? `${q.voix.length} voix te répondent. Lis-les dans l'ordre ou une seule aujourd'hui : chaque voix lue allume un point de ta rosace.` : 'Une voix te répond ; une fois lue, elle allume un point de ta rosace.'}</p>
      ${voixHtml}
      <div class="gd-fin" data-gd="fin"></div>
    </div>`;
  g.querySelector('[data-gd="trame"]').onclick = () => pageTrame();
  const regler = d => { ETAT.taille = Math.min(24, Math.max(15.5, (ETAT.taille || 18.5) + d)); sauver(); g.querySelector('.gd-lecture').style.setProperty('--gd-taille', ETAT.taille + 'px'); };
  g.querySelector('[data-gd="moins"]').onclick = () => regler(-1.5);
  g.querySelector('[data-gd="plus"]').onclick = () => regler(1.5);
  g.querySelectorAll('.gd-voix').forEach(s => {
    const v = q.voix.find(x => x.id === s.dataset.v);
    s.querySelector('.gd-lu').onclick = () => basculer(q, v, !estLue(v));
  });
  majFin(q);
  // Reprise : dépose sur la première voix non lue (ou la position gardée).
  const pos = ETAT.pos?.q === q.id ? ETAT.pos : null;
  const cible = (pos && g.querySelector(`[data-v="${pos.v}"]`)) || g.querySelector(`[data-v="${(q.voix.find(v => !estLue(v)) || {}).id}"]`);
  g.scrollTop = 0;
  if (cible && (pos || lusDe(q))) {
    requestAnimationFrame(() => {
      const y = cible.getBoundingClientRect().top + g.scrollTop - 70 + (pos?.dy || 0);
      g.scrollTo({ top: Math.max(0, y), behavior: 'auto' });
      cible.classList.add('depot'); setTimeout(() => cible.classList.remove('depot'), 1700);
    });
  }
  observer(q);
  suivreDefilement(g);
}

/* Lu = vraiment lu : la fin de la voix a été vue ET la voix est restée
   sous les yeux au moins le tiers de son temps de lecture estimé (8 s min.).
   Le bouton tranche dans les deux sens. */
function observer(q) {
  OBS?.disconnect();
  const g = racine();
  OBS = new IntersectionObserver(entrees => {
    const t = performance.now();
    for (const e of entrees) {
      const s = e.target.closest('.gd-voix'), id = s?.dataset.v;
      if (!id) continue;
      const v = q.voix.find(x => x.id === id);
      if (e.target.classList.contains('gd-sentinelle')) {
        if (e.isIntersecting && !estLue(v)) {
          const deja = (TEMPS.get(id) || 0) + (ENTREE.has(id) ? t - ENTREE.get(id) : 0);
          if (deja >= Math.max(8000, v.mots / MOTS_MIN * 60000 / 3)) basculer(q, v, true);
        }
        continue;
      }
      if (e.isIntersecting) ENTREE.set(id, t);
      else if (ENTREE.has(id)) { TEMPS.set(id, (TEMPS.get(id) || 0) + t - ENTREE.get(id)); ENTREE.delete(id); }
    }
  }, { root: g, threshold: [0, .01] });
  g.querySelectorAll('.gd-voix, .gd-sentinelle').forEach(el => OBS.observe(el));
}

function basculer(q, v, valeur) {
  if (valeur) ETAT.lus[v.id] = v.emp; else { delete ETAT.lus[v.id]; TEMPS.delete(v.id); ENTREE.delete(v.id); }
  sauver();
  const b = racine().querySelector(`[data-v="${v.id}"] .gd-lu`);
  if (b) { b.setAttribute('aria-pressed', String(valeur)); b.textContent = valeur ? 'Lue ✓' : 'Marquer comme lue'; }
  majFin(q, valeur ? q.id : null);
  suivreDefilement(racine());
}

function majFin(q, neuve) {
  const B = window.TRAME_BUNDLE, fin = racine().querySelector('[data-gd="fin"]');
  if (!fin) return;
  const l = lusDe(q), total = MODELE.reduce((a, x) => a + x.voix.length, 0), nbLus = MODELE.reduce((a, x) => a + lusDe(x), 0);
  const suivante = MODELE.find(x => x.id !== q.id && lusDe(x) < x.voix.length);
  if (l < q.voix.length) {
    fin.innerHTML = `<span class="gd-min">${l} voix lue${l > 1 ? 's' : ''} sur ${q.voix.length} — le reste t'attend ici, à ton rythme.</span>
      <div class="gd-rangee"><button type="button" class="gd-bouton discret" data-gd="trame2">Voir ta rosace</button></div>`;
  } else {
    fin.innerHTML = `<p>${q.voix.length > 1 ? 'Toutes les voix de cette question sont lues.' : 'Cette voix est lue.'}</p>
      ${rosace(B, { neuve })}
      <span class="gd-min">${nbLus} voix lues sur ${total}</span>
      <div class="gd-rangee">
        <button type="button" class="gd-bouton discret" data-gd="trame2">Voir ta rosace</button>
        ${suivante ? `<button type="button" class="gd-bouton" data-gd="suite">${esc(typo(suivante.q))}</button>` : ''}
      </div>
      <p class="gd-min" style="margin-top:14px">Demain, une autre question t'attendra dans Le Jour.</p>`;
    fin.querySelector('[data-gd="suite"]')?.addEventListener('click', () => pageQuestion(suivante.id));
  }
  fin.querySelector('[data-gd="trame2"]').onclick = () => pageTrame();
}

/* La barre : progression dans la question + position gardée pour la reprise. */
function suivreDefilement(g) {
  if (!QUESTION_OUVERTE || g.hidden) return;
  const q = MODELE.find(x => x.id === QUESTION_OUVERTE);
  const max = g.scrollHeight - g.clientHeight;
  const p = max > 0 ? g.scrollTop / max : 1;
  const prog = g.querySelector('.gd-prog'); if (prog) prog.style.width = Math.round(p * 100) + '%';
  const c = g.querySelector('[data-gd="compte"]');
  if (c) c.textContent = `${lusDe(q)} sur ${q.voix.length}`;
  // la voix sous le haut de l'écran = position de reprise
  const voix = [...g.querySelectorAll('.gd-voix')];
  const ici = voix.filter(s => s.getBoundingClientRect().top < 120).pop();
  if (ici) {
    const dy = 120 - ici.getBoundingClientRect().top - 50;
    ETAT.pos = { q: q.id, v: ici.dataset.v, dy: Math.max(0, Math.round(dy)) };
    clearTimeout(suivreDefilement.t);
    suivreDefilement.t = setTimeout(sauver, 400);
  }
}

/* Points d'entrée publics — appelés par le script principal. */
window.guideRafraichir = carteJour;
window.guideOuvrir = ouvrir;
if (window.TRAME_BUNDLE) carteJour();
})();
