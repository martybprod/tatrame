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
   que des textes du corpus. La question du jour change
   CHAQUE jour, lue ou non (Martin, 2026-12-29) : le ciel d'abord (un
   passage ou une saison qui commence, la Lune qui change de maison),
   puis le jour personnel. Une lecture entamée garde sa place.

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
  conditionnement: 'Ce qui se rejoue en toi',
  ce_qui_se_passe: 'Ce qui se passe', quand_ca_se_termine: 'Quand ça se termine',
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
  for (const k of ['conditionnement', 'alimenter', 'contrarie', 'invitation_personnelle']) if (a[k]) s.push([LIB[k], a[k]]);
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

/* Les liens d'un astre : ses aspects avec les autres astres. Chaque aspect
   n'est lu QU'UNE fois — il revient à l'astre qui vient en premier dans
   l'ordre des questions (Vénus–Uranus se lit avec Vénus, pas avec Uranus). */
const ORDRE_ASTRES = ['soleil', 'asc', 'lune', 'venus', 'mercure', 'mars', 'mc', 'jupiter', 'saturne', 'pluton', 'uranus', 'neptune'];
const rangAstre = k => { const i = ORDRE_ASTRES.indexOf(k); return i < 0 ? 99 : i; };
const article = k => (k === 'lune' || k === 'venus') ? 'ta' : 'ton';
function voixLiens(B, cle) {
  const a = B.ciel?.astres?.[cle];
  const liste = (a?.textes?.aspects || []).filter(x => x?.corpus?.texte &&
    [...(x.corps || [])].sort((m, n) => rangAstre(m) - rangAstre(n))[0] === cle);
  if (!liste.length) return null;
  const s = [];
  for (const x of liste) {
    const autre = (x.corps || []).find(c => c !== cle) || x.autre;
    const nomAsp = LEX?.aspects?.[x.aspect]?.nom || x.aspect;
    s.push([`${nomAstre(cle)} et ${nomAstre(autre)} · ${nomAsp}`, '']);
    if (x.corpus.en_bref) s.push(['', x.corpus.en_bref]);
    s.push(['', x.corpus.texte]);
  }
  return { titre: `Les liens de ${article(cle)} ${nomAstre(cle)}`, de: `Les liens de ${article(cle)} ${nomAstre(cle)} · ${liste.length} aspect${liste.length > 1 ? 's' : ''}`, sections: s };
}
const A = k => [[k, 'ciel', B => voixAstre(B, k)], ['liens_' + k, 'ciel', B => voixLiens(B, k)]];

/* LES PASSAGES EN COURS (2026-12-07) — « Que traverses-tu en ce moment ? »
   Chaque transit lent actif (Jupiter, Saturne, Pluton sur Soleil, Lune, Asc,
   MC ; calculé par moteur/transits_lents.py, livré dans B.jour.transits_lents)
   est une voix. Les textes ne portent aucune date : c'est l'app qui affiche
   la fenêtre (« d'octobre 2026 à juin 2027 »). L'id de la voix inclut le
   début du passage : un nouveau passage sur le même point se relit. */
const MOIS = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre'];
const deMois = m => (/^[aeiouéèêàâîôûy]/i.test(m) ? "d'" : 'de ') + m;
function fenetre(t) {
  const d = new Date(t.debut + 'T12:00:00'), f = new Date(t.fin + 'T12:00:00');
  const md = MOIS[d.getMonth()], mf = MOIS[f.getMonth()];
  const memeAn = d.getFullYear() === f.getFullYear();
  if (memeAn && md === mf) return `en ${md} ${d.getFullYear()}`;
  const de = t.debut_ouvert ? `depuis au moins ${md} ${d.getFullYear()}` : `${deMois(md)}${memeAn ? '' : ' ' + d.getFullYear()}`;
  const a = t.fin_ouvert ? `jusqu'après ${mf} ${f.getFullYear()}` : `à ${mf} ${f.getFullYear()}`;
  return `${de} ${a}`;
}
const ORDRE_PASSAGE = ['en_bref', 'ce_qui_se_passe', 'au_quotidien', 'ce_qui_aide', 'le_revers', 'quand_ca_se_termine'];
function voixPassages(B) {
  return (B.jour?.transits_lents || []).map(t => {
    const astre = nomAstre(t.astre), point = `${article(t.point)} ${nomAstre(t.point)}`;
    const verbe = LEX?.aspects?.[t.classe]?.nom || t.aspect;
    const titre = `${astre} ${verbe} ${point}`;
    return ['tl_' + t.cle + '_' + t.debut, 'ciel', () => {
      const s = sections(t.texte, ORDRE_PASSAGE);
      if (!s.length) return null;
      return { titre, de: `${titre} · ${fenetre(t)}`, nouveau: !!t.nouveau, sections: s };
    }];
  });
}

/* Les 11 questions. Chaque voix : [id, système, fonction(B) → voix|null]. */
const QUESTIONS = [
  { id: 'qui', q: 'Qui es-tu au fond ?', voix: [
    ...A('soleil'),
    ...A('asc'),
    ['periode', 'ciel', B => { const p = B.portrait?.textes?.periode_soleil; return p ? { titre: p.nom, de: `Ta période du Soleil · ${p.nom}`, sections: [['', p.essence], ['', p.texte]].filter(x => x[1]) } : null; }],
    ['chinois', 'animal', B => { const c = B.apercu?.chinois; if (!c?.portrait) return null;
      return { titre: c.signe, de: `${c.signe}${c.portrait.en_un_mot ? ' · ' + c.portrait.en_un_mot : ''}`,
        sections: [['', c.portrait.resume], ['', c.portrait.portrait], [c.nuance ? `La nuance de l'élément${c.nuance.en_un_mot ? ' · ' + c.nuance.en_un_mot : ''}` : '', c.nuance?.nuance]].filter(x => x[1]) }; }],
  ]},
  { id: 'besoin', q: 'De quoi as-tu besoin pour être bien ?', voix: [
    ...A('lune'),
    ['foyer', 'nombre', B => voixNombre(B, 'foyer', 'Ton nombre du foyer')],
  ]},
  { id: 'aimer', q: 'Comment aimes-tu ?', voix: [
    ...A('venus'),
  ]},
  { id: 'parler', q: 'Comment penses-tu et parles-tu ?', voix: [
    ...A('mercure'),
    ['voix', 'nombre', B => voixNombre(B, 'voix', 'Ton nombre de la voix')],
  ]},
  { id: 'avancer', q: "Qu'est-ce qui te fait avancer ?", voix: [
    ...A('mars'),
    ['elan', 'nombre', B => voixNombre(B, 'elan', "Ton nombre de l'élan")],
    ...A('mc'),
  ]},
  { id: 'vie', q: 'Vers quoi te mène ta vie ?', voix: [
    ['cap', 'nombre', B => voixNombre(B, 'cap', 'Ton but de vie')],
    ['lois', 'nombre', B => { const l = B.portrait?.textes?.lois; if (!l?.length) return null;
      const s = []; l.forEach(x => { s.push([`${x.nom}${x.en_un_mot ? ' · ' + x.en_un_mot : ''}`, x.le_principe]); if (x.le_pas) s.push(['Le pas', x.le_pas]); });
      return { titre: 'Les lois de ton but', de: `Les lois de ton but · ${l.length}`, sections: s.filter(x => x[1]) }; }],
    ['arcane_naissance', 'carte', B => voixArcane(B, 'arcane_naissance', 'Ta carte de naissance')],
  ]},
  { id: 'grandir', q: 'Où grandis-tu le plus facilement ?', voix: [
    ...A('jupiter'),
    ['motifs_force', 'ciel', B => { const s = voixGlobaux(B, k => /^(element_dominant|modalite_dominante|maitre)/.test(k));
      return s.length ? { titre: 'Ce qui porte ton ciel', de: 'Élément, rythme et astre maître', sections: s } : null; }],
  ]},
  { id: 'temps', q: "Qu'est-ce qui te demande du temps ?", voix: [
    ...A('saturne'),
    ['arcane_fond', 'carte', B => voixArcane(B, 'arcane_fond', 'Ta carte de fond')],
  ]},
  { id: 'racines', q: "D'où viens-tu, où vas-tu ?", voix: [
    ['noeuds', 'ciel', B => { const n = B.portrait?.textes?.noeuds; if (!n) return null;
      const s = [[n.sud?.signe ? `D'où tu viens · ${n.sud.signe}` : "D'où tu viens", n.sud?.texte], [n.nord?.signe ? `Où tu vas · ${n.nord.signe}` : 'Où tu vas', n.nord?.texte]].filter(x => x[1]);
      return s.length ? { titre: "D'où tu viens, où tu vas", de: 'Les nœuds de la Lune', sections: s } : null; }],
    ['heritages', 'nombre', B => { const h = B.portrait?.textes?.heritages; if (!h || !Object.keys(h).length) return null;
      const s = []; Object.entries(h).forEach(([num, x]) => { s.push([`L'héritage ${num}${x.en_un_mot ? ' · ' + x.en_un_mot : ''}`, '']); s.push(...sections(x, ORDRE_NOMBRE)); });
      return { titre: 'Tes héritages', de: `Tes héritages · ${Object.keys(h).join(', ')}`, sections: s.filter(x => x[0] || x[1]) }; }],
    ...A('pluton'),
  ]},
  { id: 'unique', q: "Qu'est-ce qui te rend unique ?", voix: [
    ...A('uranus'),
    ...A('neptune'),
    ['motifs_trait', 'ciel', B => { const s = voixGlobaux(B, k => !/^(element_dominant|modalite_dominante|maitre)/.test(k));
      return s.length ? { titre: 'Les motifs de ton ciel', de: 'Ce qui se remarque dans ton ciel', sections: s } : null; }],
  ]},
  { id: 'traverser', q: 'Que traverses-tu en ce moment ?', passages: true, voix: voixPassages },
  { id: 'saison', q: 'Quelle saison traverses-tu ?', saison: true, voix: [
    ['annee_perso', 'nombre', B => { const a = B.jour?.textes?.annee_perso; const n = B.jour?.jour?.annee_personnelle;
      return voixDetail(a?.detail, `Ton année ${n ?? ''}`.trim(), `Ton année personnelle${n != null ? ' · ' + n : ''}`); }],
    ['mois_perso', 'nombre', B => { const m = B.jour?.textes?.mois_perso; const n = B.jour?.jour?.mois_personnel;
      return voixDetail(m?.detail || m, `Ton mois ${n ?? ''}`.trim(), `Ton mois personnel${n != null ? ' · ' + n : ''}`); }],
    ['univers', 'nombre', B => { const u = B.jour?.textes?.annee_perso?.univers; const n = B.jour?.jour?.annee_personnelle; if (!u) return null;
      const s = [['', `Le monde est en année ${u.universelle}${u.en_un_mot ? ', ' + u.en_un_mot : ''}.${n != null ? ` Toi, tu es en année ${n}.` : ''}`], ['', u.climat], [u.titre || '', u.texte], ['', u.decalage]].filter(x => x[1]);
      return { titre: "L'année du monde", de: `L'année du monde · ${u.universelle}`, sections: s }; }],
    ['carte_annee', 'carte', B => { const c = B.jour?.carte_annee; if (!c?.lecture) return null;
      return { titre: `Ta carte de l'année : ${c.nom}`, de: `Ta carte de l'année · ${c.nom}`, sections: [['', c.lecture], ['Son message', c.message]].filter(x => x[1]) }; }],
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
  ETAT = (d && typeof d.lus === 'object') ? d : { lus: {}, pos: null, saison: null, vue: null, lune: null };
}
function sauver() { try { localStorage.setItem(CLE + profilId, JSON.stringify(ETAT)); } catch (e) {} }

/* LES BOUCHÉES (2026-12-07, retour de Martin : « des plus petites
   bouchées ») — chaque voix est coupée en parties d'environ 2 minutes, aux
   frontières de ses propres sections (jamais au milieu d'un paragraphe).
   La carte du Jour propose UNE bouchée ; on continue si on en a envie.
   Une voix est lue quand toutes ses bouchées le sont ; la rosace allume
   le point à moitié en cours de route. */
const BOUCHEE_CIBLE = 380, BOUCHEE_MIN = 140;     // mots (≈ 1,5 à 2,5 min)
function decouper(sections) {
  const parts = [];
  let cur = [], n = 0;
  const motsSec = s => mots(s[0]) + mots(s[1]);
  sections.forEach((s, i) => {
    // un intertitre seul (ex. le nom d'un aspect) reste collé à son texte
    const titreSeul = s[0] && !s[1];
    if (n >= BOUCHEE_CIBLE && !(cur.length && cur[cur.length - 1][0] && !cur[cur.length - 1][1])) { parts.push(cur); cur = []; n = 0; }
    cur.push(s); n += motsSec(s);
    if (titreSeul) return;
  });
  if (cur.length) {
    const nCur = cur.reduce((a, s) => a + motsSec(s), 0);
    if (parts.length && nCur < BOUCHEE_MIN) parts[parts.length - 1].push(...cur); else parts.push(cur);
  }
  return parts.map(secs => {
    const brut = secs.map(s => s.join(' ')).join(' ');
    return { sections: secs, mots: mots(brut), emp: empreinte(brut) };
  });
}

/* Lu ? Une bouchée garde l'empreinte de SON texte. Les voix lues avant le
   découpage (clé = id de la voix, empreinte de la voix entière) comptent
   comme entièrement lues — personne ne perd ce qu'il a déjà lu. */
const lueEntiere = v => ETAT.lus[v.id] === v.emp;
const bLue = (v, i) => lueEntiere(v) || ETAT.lus[`${v.id}#${i}`] === v.bouchees[i].emp;
const nbBLues = v => v.bouchees.filter((_, i) => bLue(v, i)).length;
const estLue = v => nbBLues(v) === v.bouchees.length;
const enCours = v => !estLue(v) && nbBLues(v) > 0;
const motsRestants = v => v.bouchees.reduce((a, b, i) => a + (bLue(v, i) ? 0 : b.mots), 0);
function marquer(v, i, valeur) {
  if (lueEntiere(v) && !valeur) {           // ancienne voix entière : on la déplie en bouchées
    delete ETAT.lus[v.id];
    v.bouchees.forEach((b, k) => { if (k !== i) ETAT.lus[`${v.id}#${k}`] = b.emp; });
  }
  if (valeur) ETAT.lus[`${v.id}#${i}`] = v.bouchees[i].emp; else delete ETAT.lus[`${v.id}#${i}`];
  sauver();
}

/* Le modèle : les questions avec leurs voix résolues sur le bundle. */
function construire(B) {
  return QUESTIONS.map(q => {
    const liste = typeof q.voix === 'function' ? q.voix(B) : q.voix;
    const voix = liste.map(([id, sys, f]) => {
      let r = null;
      try { r = f(B); } catch (e) { r = null; }
      if (!r || !r.sections?.length) return null;
      r.sections = r.sections.map(([h, t]) => [h || '', t == null ? '' : String(t)]).filter(x => x[0] || x[1]);
      const brut = r.sections.map(s => s.join(' ')).join(' ');
      return { id, sys, ...r, mots: mots(brut), emp: empreinte(brut), bouchees: decouper(r.sections) };
    }).filter(Boolean);
    return { ...q, voix, mots: voix.reduce((a, v) => a + v.mots, 0) };
  }).filter(q => q.voix.length);
}
const minutes = n => Math.max(1, Math.round(n / MOTS_MIN));
const lusDe = q => q.voix.filter(estLue).length;
const finie = q => lusDe(q) === q.voix.length;
const entamee = q => q.voix.some(v => nbBLues(v) > 0);
/* La prochaine bouchée à lire dans une question : {v, i} ou null. */
function prochaine(q) {
  for (const v of q.voix) for (let i = 0; i < v.bouchees.length; i++) if (!bLue(v, i)) return { v, i };
  return null;
}

/* Le jour personnel (1 à 9) change chaque matin : mois personnel + quantième.
   Chaque nombre a ses questions, d'après ce que l'app dit déjà de lui. */
const JOUR_QUESTION = {
  1: ['les débuts', 'avancer', 'qui'], 2: ["l'écoute et les liens", 'aimer', 'besoin'],
  3: ['la parole', 'parler', 'unique'], 4: ["ce qui se construit pas à pas", 'temps', 'grandir'],
  5: ['le changement', 'unique', 'grandir'], 6: ['les proches et le foyer', 'besoin', 'aimer'],
  7: ['le calme et la réflexion', 'qui', 'vie'], 8: ['ce que tu réalises', 'grandir', 'avancer'],
  9: ["ce qui s'achève", 'racines', 'vie'],
};
const jourPersonnel = j => (((+j.jour?.mois_personnel || 0) + (+String(j.date || '').slice(8, 10) || 0) + 8) % 9) + 1;

/* La question du jour (Martin, 2026-12-29) : elle change CHAQUE jour, que
   celle de la veille ait été lue ou non, et reste la même toute la journée.
   Le ciel passe d'abord (un passage ou une saison qui commence, la Lune qui
   change de maison), puis le jour personnel. Une lecture commencée n'est pas
   perdue : elle reprend où elle en était quand sa question revient, ou depuis
   « En apprendre plus ». */
function questionDuJour(B) {
  const jour = B.jour || {}, j = jour.jour || {}, trouver = id => MODELE.find(q => q.id === id);
  const deja = ETAT.jour && trouver(ETAT.jour.q);
  let choix = deja && jour.date <= ETAT.jour.date ? { q: deja, pourquoi: ETAT.jour.pourquoi } : null;
  if (!choix) {
    // Avant cette règle, une question commencée restait affichée : c'est elle, la veille.
    const hier = ETAT.jour ? ETAT.jour.q : MODELE.find(q => entamee(q) && !finie(q))?.id;
    choix = choisirQuestion(jour, j, hier);
    ETAT.jour = { date: jour.date, q: choix.q.id, pourquoi: choix.pourquoi };
    sauver();
  }
  const { q } = choix;
  if (MODELE.every(finie)) return { q, fini: true, pourquoi: 'Toutes tes questions sont lues. Ta rosace est complète : relis celle que tu veux.' };
  if (finie(q)) return { q, fini: true, pourquoi: "Tu l'as déjà lue. Relis-la quand tu veux, ou choisis-en une autre." };
  return { q, pourquoi: choix.pourquoi + (entamee(q) ? " Tu avais commencé à la lire : la suite t'attend." : '') };
}

function choisirQuestion(jour, j, hier) {
  const libre = q => q && q.id !== hier && !finie(q);
  // La saison : le mois ou l'année personnelle a changé depuis la dernière visite.
  const cle = `${j.annee_personnelle}-${j.mois_personnel}`;
  const nouvelleSaison = ETAT.saison && ETAT.saison.cle !== cle;
  if (nouvelleSaison || !ETAT.saison) ETAT.saison = { cle, depuis: nouvelleSaison ? jour.date : null };
  const m = j.lune?.maison, luneChange = m != null && ETAT.lune !== m;
  ETAT.lune = m ?? ETAT.lune;

  // 1. Un passage lent commence : annoncé une fois, puis il reste dans la liste.
  const qPassage = MODELE.find(q => q.passages), annonces = ETAT.passages || (ETAT.passages = []);
  const neuf = libre(qPassage) && qPassage.voix.find(v => v.nouveau && !estLue(v) && !annonces.includes(v.id));
  if (neuf) {
    annonces.push(neuf.id);
    return { q: qPassage, pourquoi: `Un passage commence : ${neuf.titre}, ${neuf.de.split(' · ').pop()}.` };
  }
  // 2. Une saison commence.
  const qSaison = MODELE.find(q => q.saison);
  if (nouvelleSaison && libre(qSaison))
    return { q: qSaison, pourquoi: `Ton mois ${j.mois_personnel} commence : voici ce que cette nouvelle saison t'apporte.` };
  // 3. La Lune entre dans une autre maison.
  const qLune = m && MODELE.find(q => q.id === MAISON_QUESTION[m]), quoi = m && LEX?.maisons?.[m]?.quoi;
  if (luneChange && libre(qLune))
    return { q: qLune, pourquoi: `Aujourd'hui, la Lune éclaire ta maison ${m}${quoi ? ' : ' + quoi : ''}.` };
  // 4. Le jour personnel.
  const n = jourPersonnel(jour), [theme, ...ids] = JOUR_QUESTION[n];
  const qJour = ids.map(id => MODELE.find(q => q.id === id)).find(libre);
  if (qJour) return { q: qJour, pourquoi: `Dans tes nombres, c'est un jour ${n}, tourné vers ${theme}.` };
  // 5. La suivante dans la liste : pas encore lue, sinon à relire ; jamais celle de la veille.
  const i = MODELE.findIndex(q => q.id === hier), suite = [...MODELE.slice(i + 1), ...MODELE.slice(0, Math.max(i, 0))];
  return { q: suite.find(libre) || suite[0] || MODELE[0], pourquoi: 'La suite de ta lecture.' };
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
  // l'écart entre deux points se resserre quand une question a beaucoup de voix
  const maxV = Math.max(...MODELE.map(q => q.voix.length)), pas = Math.min(24, 76 / Math.max(1, maxV - 1));
  MODELE.forEach((q, i) => {
    const a = rot + i * 2 * Math.PI / n;
    let px = cx, py = cy, tout = `M${cx},${cy}`, lu = `M${cx},${cy}`, continu = true;
    q.voix.forEach((v, k) => {
      const r = 52 + k * pas, b = a + courbe * k * .18;
      const x = cx + r * Math.cos(b), y = cy + r * Math.sin(b);
      const mx = (px + x) / 2 + 9 * Math.cos(b + Math.PI / 2), my = (py + y) / 2 + 9 * Math.sin(b + Math.PI / 2);
      const seg = ` Q${mx.toFixed(1)},${my.toFixed(1)} ${x.toFixed(1)},${y.toFixed(1)}`;
      tout += seg;
      const ok = estLue(v);
      if (ok && continu) lu += seg; else continu = false;
      // Les passages partiels (2026-12-10) : une voix entamée mais coupée
      // par le ciel allume SON segment au prorata des bouchées lues — la
      // lecture en pause reste visible sur la rosace, elle n'attend plus.
      if (enCours(v)) {
        const frac = Math.min(1, nbBLues(v) / Math.max(1, v.bouchees.length));
        fils += `<path d="M${px.toFixed(1)},${py.toFixed(1)}${seg}" pathLength="1" fill="none" stroke="${COUL[v.sys]}" stroke-width="1.3" stroke-linecap="round" stroke-dasharray="${frac.toFixed(2)} 1" stroke-opacity=".5"/>`;
      }
      points += enCours(v)
        ? `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="3.6" fill="${COUL[v.sys]}" fill-opacity=".4" stroke="${COUL[v.sys]}" stroke-width="1"/>`
        : ok
        ? `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="8" fill="${COUL[v.sys]}" opacity=".14"/><circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="4.2" fill="${COUL[v.sys]}"/>`
        : `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="2.6" fill="none" stroke="var(--encre3)" stroke-opacity=".7" stroke-width="1"/>`;
      px = x; py = y;
    });
    fils += `<path d="${tout}" fill="none" stroke="${opts.classe === 'gd-medaillon' ? 'var(--encre3)' : 'var(--bord)'}" stroke-width="${opts.classe === 'gd-medaillon' ? 1.6 : .9}" stroke-dasharray="2 4"/>`;
    if (lu.length > 12) fils += `<path d="${lu}" fill="none" stroke="${COUL.ciel}" stroke-width="1.4" stroke-linecap="round"`
      + `${opts.neuve === q.id && !MOUVEMENT_REDUIT.matches ? ' class="gd-neuf" pathLength="1"' : ''}/>`;
  });
  const total = MODELE.reduce((a, q) => a + q.voix.length, 0), nbLus = MODELE.reduce((a, q) => a + lusDe(q), 0);
  const enCoursTotal = MODELE.reduce((a, q) => a + q.voix.filter(enCours).length, 0);
  return `<svg class="${opts.classe || 'gd-rosace'}" viewBox="0 0 ${W} ${H}" role="img" aria-label="Ta rosace : ${nbLus} voix lues sur ${total}${enCoursTotal ? `, ${enCoursTotal} en cours` : ''}">${fond}${fils}${points}</svg>`;
}

/* ── Styles (injectés une fois) ────────────────────────────────── */
function styles() {
  if (document.getElementById('gd-styles')) return;
  const css = `
/* Carte discrète du Jour (2026-12-08, Martin) : une rangée, rosace touchable = bulle d'explication. */
.gd-carte{position:relative;z-index:5;overflow:visible;display:flex;align-items:center;gap:12px;padding:12px 14px;margin-top:14px}
.gd-rose{position:relative;flex:none;width:48px;height:46px;background:none;border:0;padding:0;cursor:pointer;border-radius:50%}
.gd-rose .gd-medaillon{width:48px;height:46px;display:block;pointer-events:none}
.gd-rose .gd-i{position:absolute;right:-3px;bottom:-2px;width:15px;height:15px;border-radius:50%;background:var(--papier);border:1px solid var(--bord);color:var(--encre3);font:italic 600 10px/13px var(--serif);text-align:center}
.gd-rose:focus-visible{outline:1px solid var(--accent);outline-offset:3px}
.gd-corps{flex:1;min-width:0;cursor:pointer}
.gd-carte .gd-q{font-family:var(--serif);font-size:17px;line-height:1.3;color:var(--encre)}
.gd-carte .gd-pourquoi{font-size:13.5px;line-height:1.45;color:var(--encre2);margin:3px 0 0}
.gd-carte .gd-sous{display:flex;gap:10px;flex-wrap:wrap;align-items:baseline;margin-top:4px;font-size:12.5px;color:var(--encre3)}
.gd-carte .gd-sous b{font-weight:500;color:var(--accent-doux)}
.gd-carte .bulle-place{top:68px;left:4px;--fleche:28px}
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
.gd-bouchee{display:flex;align-items:center;gap:8px;margin-top:14px;font-size:14px;color:var(--encre2)}
.gd-bouchee b{color:var(--encre);font-weight:600}
.gd-pt{width:8px;height:8px;border-radius:50%;flex:none}
.gd-surtitre{font:13px var(--sans);color:var(--encre3);letter-spacing:.02em;margin-bottom:-12px}
.gd-fin .gd-lien{font-size:13px}
.gd-neuf{stroke-dasharray:1;stroke-dashoffset:1;animation:gd-trace 1.6s cubic-bezier(.2,0,0,1) .3s forwards}
@keyframes gd-trace{to{stroke-dashoffset:0}}
@media (prefers-reduced-motion:reduce){.gd-voix.depot{animation:none}.gd-prog{transition:none}}`;
  const st = document.createElement('style');
  st.id = 'gd-styles'; st.textContent = css;
  document.head.appendChild(st);
}

const court = v => /^(Ton|Ta) /.test(v.titre) ? v.titre.replace(/^T/, 't').split(' en ')[0].split(' : ')[0].split(' · ')[0] : v.titre.split(' : ')[0];
const puces = q => q.voix.filter(v => !v.id.startsWith('liens_')).map(v => `<span class="gd-puce"><i style="background:${COUL[v.sys]}"></i>${esc(court(v))}</span>`).join('');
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
  const { q, pourquoi, fini } = questionDuJour(B), nom = prenom(B);
  const p = prochaine(q);
  hote.innerHTML = `<div class="carte gd-carte">
    <button class="gd-rose" type="button" data-gd="aide" aria-expanded="false" aria-label="À quoi sert cette carte ?">
      ${rosace(B, { classe: 'gd-medaillon' })}<span class="gd-i" aria-hidden="true">i</span></button>
    <div class="gd-corps" data-gd="lire" role="button" tabindex="0">
      <div class="gd-q">${esc(typo(q.q))}</div>
      <p class="gd-pourquoi">${esc(typo(pourquoi))}</p>
      <div class="gd-sous"><b>${fini ? 'Relire ›' : `Lire · ${minutes(p.v.bouchees[p.i].mots)} min ›`}</b>
        <button class="gd-lien" type="button" data-gd="trame">${nom ? 'En apprendre plus sur ' + esc(nom) : 'Toutes tes questions'}</button></div>
    </div>
  </div>`;
  const carte = hote.querySelector('.gd-carte'), corps = hote.querySelector('[data-gd="lire"]'), rose = hote.querySelector('[data-gd="aide"]');
  corps.onclick = e => { if (!e.target.closest('[data-gd="trame"]')) ouvrir({ question: q.id }); };
  corps.onkeydown = e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); ouvrir({ question: q.id }); } };
  hote.querySelector('[data-gd="trame"]').onclick = e => { e.stopPropagation(); ouvrir({}); };
  rose.onclick = e => { e.stopPropagation(); basculerAide(carte, rose); };
}

/* Bulle « Ta rosace » : même bulle que celles du Jour (bulle-trame + bulle-place). */
function basculerAide(carte, rose) {
  const ouverte = carte.querySelector('.bulle-place');
  if (ouverte) { ouverte.remove(); rose.setAttribute('aria-expanded', 'false'); return; }
  const b = document.createElement('div');
  b.className = 'bulle-trame bulle-place'; b.setAttribute('role', 'dialog'); b.setAttribute('aria-label', 'Ta rosace');
  b.innerHTML = `<h3>Ta rosace</h3><p>Ces textes ne changent pas d'un jour à l'autre : ils décrivent ton thème complet (ton ciel de naissance, tes nombres, tes cartes). Chaque jour, une question t'en propose une petite partie, choisie selon le ciel du moment. Chaque point de la rosace est un de ces textes, et il s'allume quand tu l'as lu.</p>`;
  carte.appendChild(b); rose.setAttribute('aria-expanded', 'true');
  const fermer = ev => {
    if (ev.type === 'keydown' && ev.key !== 'Escape') return;
    if (ev.type === 'click' && b.contains(ev.target)) return;
    b.remove(); rose.setAttribute('aria-expanded', 'false');
    document.removeEventListener('click', fermer); document.removeEventListener('keydown', fermer);
  };
  setTimeout(() => { document.addEventListener('click', fermer); document.addEventListener('keydown', fermer); });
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
  const qLues = MODELE.filter(finie).length;
  const resteMin = minutes(MODELE.reduce((a, q) => a + q.voix.reduce((b, v) => b + motsRestants(v), 0), 0));
  const duJour = questionDuJour(B).q, nom = prenom(B);
  const ligne = q => {
    const fini = finie(q), jour = q.id === duJour.id;
    const nbB = q.voix.reduce((a, v) => a + v.bouchees.length, 0), lusB = q.voix.reduce((a, v) => a + nbBLues(v), 0);
    const fils = q.voix.map(v => `<i style="${estLue(v) ? 'background:' + COUL[v.sys] : enCours(v) ? `background:${COUL[v.sys]};opacity:.45` : ''}"></i>`).join('');
    const neuf = !fini && ((q.saison && ETAT.saison?.depuis) || (q.passages && q.voix.some(v => v.nouveau)));
    return `<button type="button" class="gd-question ${fini ? 'lue' : ''} ${jour ? 'jour' : ''}" data-q="${q.id}">
      <span class="gd-fils" aria-hidden="true">${fils}</span>
      <span class="gd-t">${esc(typo(q.q))}${neuf ? '<span class="gd-neuf-etiq">nouveau</span>' : ''}${lusB && !fini ? `<small>${lusB} partie${lusB > 1 ? 's' : ''} lue${lusB > 1 ? 's' : ''} sur ${nbB}</small>` : ''}</span>
      <span class="gd-m">${fini ? 'lue' : '≈ ' + minutes(q.voix.reduce((a, v) => a + motsRestants(v), 0)) + ' min'}</span></button>`;
  };
  g.innerHTML = `<div class="gd-barre"><button type="button" data-gd="fermer">‹ Le Jour</button><span class="gd-compte">${nbLus} voix sur ${total}</span></div>
    <div class="gd-page">
      <h2>${nom ? 'La trame de ' + esc(nom) : 'Ta trame'}</h2>
      <p class="gd-sous">${qLues} question${qLues > 1 ? 's' : ''} lue${qLues > 1 ? 's' : ''} sur ${MODELE.length}${nbLus < total ? ` · il reste ≈ ${resteMin} min, par petites parties de 2 minutes` : ' · toutes tes voix sont lues'}.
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

const barreLecture = () => `<div class="gd-barre"><button type="button" data-gd="trame">‹ Ta trame</button>
      <span class="gd-taille"><button type="button" data-gd="moins" aria-label="Texte plus petit">A−</button><button type="button" data-gd="plus" aria-label="Texte plus grand">A+</button></span>
      <span class="gd-compte" data-gd="compte"></span><i class="gd-prog"></i></div>`;
function cablerBarre(g) {
  g.querySelector('[data-gd="trame"]').onclick = () => pageTrame();
  const regler = d => { ETAT.taille = Math.min(24, Math.max(15.5, (ETAT.taille || 18.5) + d)); sauver(); g.querySelector('.gd-lecture').style.setProperty('--gd-taille', ETAT.taille + 'px'); };
  g.querySelector('[data-gd="moins"]').onclick = () => regler(-1.5);
  g.querySelector('[data-gd="plus"]').onclick = () => regler(1.5);
}
const htmlSections = secs => secs.map(([h, t]) => `${h ? `<h4>${esc(h)}</h4>` : ''}${t ? `<p>${esc(t)}</p>` : ''}`).join('');

/* ③ Une question : par défaut UNE bouchée (la prochaine à lire). Une
   question déjà toute lue s'ouvre en entier, pour la relire d'un trait ;
   « Lire toute la question » donne aussi ce mode à tout moment. */
function pageQuestion(id, opts = {}) {
  const q = MODELE.find(x => x.id === id);
  if (!q) return pageTrame();
  const p = opts.v ? { v: q.voix.find(v => v.id === opts.v), i: opts.i || 0 } : prochaine(q);
  if (opts.tout || !p || !p.v) return pageEntiere(q);
  pageBouchee(q, p.v, p.i);
}

function pageBouchee(q, v, i) {
  const g = racine(), b = v.bouchees[i];
  QUESTION_OUVERTE = q.id; TEMPS = new Map(); ENTREE = new Map();
  const nbB = q.voix.reduce((a, x) => a + x.bouchees.length, 0);
  const rang = q.voix.slice(0, q.voix.indexOf(v)).reduce((a, x) => a + x.bouchees.length, 0) + i + 1;
  g.innerHTML = `${barreLecture()}
    <div class="gd-page gd-lecture" style="--gd-taille:${ETAT.taille || 18.5}px">
      <p class="gd-surtitre">${esc(typo(q.q))}</p>
      <section class="gd-voix" style="--c:${COUL[v.sys]}" data-v="${v.id}" data-b="${i}">
        <div class="gd-qui">${QUI[v.sys]}</div>
        <div class="gd-de">${esc(v.de)}${v.bouchees.length > 1 ? ` · partie ${i + 1} sur ${v.bouchees.length}` : ''} · ≈ ${minutes(b.mots)} min</div>
        ${htmlSections(b.sections)}
        <button type="button" class="gd-lu" aria-pressed="${bLue(v, i)}">${bLue(v, i) ? 'Lue ✓' : 'Marquer comme lue'}</button>
        <span class="gd-sentinelle" aria-hidden="true"></span>
      </section>
      <div class="gd-fin" data-gd="fin"></div>
    </div>`;
  g.querySelector('[data-gd="compte"]').textContent = `partie ${rang} sur ${nbB}`;
  cablerBarre(g);
  g.querySelector('.gd-lu').onclick = () => basculer(q, v, i, !bLue(v, i));
  finBouchee(q, v, i);
  g.scrollTop = 0;
  observer(q);
  suivreDefilement(g);
}

/* La fin d'une bouchée : on continue (2 min de plus) ou on s'arrête là. */
function finBouchee(q, v, i, neuve) {
  const B = window.TRAME_BUNDLE, fin = racine().querySelector('[data-gd="fin"]');
  if (!fin) return;
  // la suite : dans la même question d'abord, puis la question suivante
  let suite = null;
  const ordre = q.voix.flatMap(x => x.bouchees.map((_, k) => ({ v: x, i: k })));
  const ici = ordre.findIndex(o => o.v === v && o.i === i);
  suite = ordre.slice(ici + 1).find(o => !bLue(o.v, o.i)) || ordre.slice(0, ici).find(o => !bLue(o.v, o.i));
  const autreQ = !suite && MODELE.find(x => x.id !== q.id && !finie(x));
  const voixFinie = estLue(v), questionFinie = finie(q);
  const titre = questionFinie ? (q.voix.length > 1 ? 'Toutes les voix de cette question sont lues.' : 'Cette question est lue.')
    : voixFinie ? 'Cette voix est lue : un point de plus dans ta rosace.' : '';
  fin.innerHTML = `${titre ? `<p>${titre}</p>` : ''}
    ${voixFinie ? rosace(B, { neuve }) : ''}
    <div class="gd-rangee">
      ${suite ? `<button type="button" class="gd-bouton" data-gd="suite">Continuer · ${esc(court(suite.v))} · ${minutes(suite.v.bouchees[suite.i].mots)} min</button>`
        : autreQ ? `<button type="button" class="gd-bouton" data-gd="autre">${esc(typo(autreQ.q))}</button>` : ''}
      <button type="button" class="gd-bouton discret" data-gd="demain">C'est assez pour aujourd'hui</button>
    </div>
    <p class="gd-min" style="margin-top:14px"><button type="button" class="gd-lien" data-gd="tout">Lire toute la question</button> · <button type="button" class="gd-lien" data-gd="trame2">Voir ta rosace</button></p>`;
  // « Continuer » vaut lecture : on a atteint la fin de la bouchée.
  const lire = () => { if (!bLue(v, i)) marquer(v, i, true); };
  fin.querySelector('[data-gd="suite"]')?.addEventListener('click', () => { lire(); pageBouchee(q, suite.v, suite.i); });
  fin.querySelector('[data-gd="autre"]')?.addEventListener('click', () => { lire(); pageQuestion(autreQ.id); });
  fin.querySelector('[data-gd="demain"]').onclick = () => { lire(); fermer(); };
  fin.querySelector('[data-gd="tout"]').onclick = () => pageEntiere(q);
  fin.querySelector('[data-gd="trame2"]').onclick = () => pageTrame();
}

/* La question entière (relecture, ou au choix) : toutes les voix d'un trait. */
function pageEntiere(q) {
  const g = racine();
  QUESTION_OUVERTE = q.id; TEMPS = new Map(); ENTREE = new Map();
  const voixHtml = q.voix.map(v => `<section class="gd-voix" style="--c:${COUL[v.sys]}" data-v="${v.id}" data-b="tout">
      <div class="gd-qui">${QUI[v.sys]}</div>
      <div class="gd-de">${esc(v.de)} · ≈ ${minutes(v.mots)} min</div>
      ${htmlSections(v.sections)}
      <button type="button" class="gd-lu" aria-pressed="${estLue(v)}">${estLue(v) ? 'Lue ✓' : 'Marquer comme lue'}</button>
      <span class="gd-sentinelle" aria-hidden="true"></span>
    </section>`).join('');
  g.innerHTML = `${barreLecture()}
    <div class="gd-page gd-lecture" style="--gd-taille:${ETAT.taille || 18.5}px">
      <h2>${esc(typo(q.q))}</h2>
      <p class="gd-sous" style="font-family:var(--sans)">${q.voix.length > 1 ? `${q.voix.length} voix te répondent, ici d'un seul tenant.` : 'Une voix te répond.'}</p>
      ${voixHtml}
      <div class="gd-fin" data-gd="fin"></div>
    </div>`;
  cablerBarre(g);
  g.querySelectorAll('.gd-voix').forEach(s => {
    const v = q.voix.find(x => x.id === s.dataset.v);
    s.querySelector('.gd-lu').onclick = () => basculer(q, v, 'tout', !estLue(v));
  });
  finEntiere(q);
  const pos = ETAT.pos?.q === q.id ? ETAT.pos : null;
  const cible = (pos && g.querySelector(`[data-v="${pos.v}"]`)) || g.querySelector(`[data-v="${(q.voix.find(v => !estLue(v)) || {}).id}"]`);
  g.scrollTop = 0;
  if (cible && (pos || lusDe(q))) {
    requestAnimationFrame(() => {
      g.scrollTo({ top: Math.max(0, cible.getBoundingClientRect().top + g.scrollTop - 70 + (pos?.dy || 0)), behavior: 'auto' });
      cible.classList.add('depot'); setTimeout(() => cible.classList.remove('depot'), 1700);
    });
  }
  observer(q);
  suivreDefilement(g);
}
function finEntiere(q, neuve) {
  const B = window.TRAME_BUNDLE, fin = racine().querySelector('[data-gd="fin"]');
  if (!fin) return;
  const l = lusDe(q), total = MODELE.reduce((a, x) => a + x.voix.length, 0), nbLus = MODELE.reduce((a, x) => a + lusDe(x), 0);
  const suivante = MODELE.find(x => x.id !== q.id && !finie(x));
  fin.innerHTML = l < q.voix.length
    ? `<span class="gd-min">${l} voix lue${l > 1 ? 's' : ''} sur ${q.voix.length} — le reste t'attend ici, à ton rythme.</span>
       <div class="gd-rangee"><button type="button" class="gd-bouton discret" data-gd="trame2">Voir ta rosace</button></div>`
    : `<p>${q.voix.length > 1 ? 'Toutes les voix de cette question sont lues.' : 'Cette voix est lue.'}</p>
       ${rosace(B, { neuve })}
       <span class="gd-min">${nbLus} voix lues sur ${total}</span>
       <div class="gd-rangee">
         <button type="button" class="gd-bouton discret" data-gd="trame2">Voir ta rosace</button>
         ${suivante ? `<button type="button" class="gd-bouton" data-gd="suite">${esc(typo(suivante.q))}</button>` : ''}
       </div>`;
  fin.querySelector('[data-gd="suite"]')?.addEventListener('click', () => pageQuestion(suivante.id));
  fin.querySelector('[data-gd="trame2"]').onclick = () => pageTrame();
}

/* Lu = vraiment lu : la fin du passage a été vue ET il est resté sous les
   yeux au moins le tiers de son temps de lecture estimé (6 s min.).
   Le bouton tranche dans les deux sens. */
function observer(q) {
  OBS?.disconnect();
  const g = racine();
  OBS = new IntersectionObserver(entrees => {
    const t = performance.now();
    for (const e of entrees) {
      const s = e.target.closest('.gd-voix'), id = s?.dataset.v;
      if (!id) continue;
      const v = q.voix.find(x => x.id === id), bi = s.dataset.b;
      const cle = id + '#' + bi;
      if (e.target.classList.contains('gd-sentinelle')) {
        const dejaLu = bi === 'tout' ? estLue(v) : bLue(v, +bi);
        if (e.isIntersecting && !dejaLu) {
          const n = bi === 'tout' ? v.mots : v.bouchees[+bi].mots;
          const deja = (TEMPS.get(cle) || 0) + (ENTREE.has(cle) ? t - ENTREE.get(cle) : 0);
          if (deja >= Math.max(6000, n / MOTS_MIN * 60000 / 3)) basculer(q, v, bi === 'tout' ? 'tout' : +bi, true);
        }
        continue;
      }
      if (e.isIntersecting) ENTREE.set(cle, t);
      else if (ENTREE.has(cle)) { TEMPS.set(cle, (TEMPS.get(cle) || 0) + t - ENTREE.get(cle)); ENTREE.delete(cle); }
    }
  }, { root: g, threshold: [0, .01] });
  g.querySelectorAll('.gd-voix, .gd-sentinelle').forEach(el => OBS.observe(el));
}

/* Marquer une bouchée (i) ou toute la voix ('tout'), puis remettre la fin à jour. */
function basculer(q, v, i, valeur) {
  if (i === 'tout') v.bouchees.forEach((_, k) => marquer(v, k, valeur)); else marquer(v, i, valeur);
  if (!valeur) [...TEMPS.keys()].filter(k => k.startsWith(v.id + '#')).forEach(k => { TEMPS.delete(k); ENTREE.delete(k); });
  const s = racine().querySelector(`[data-v="${v.id}"]`), b = s?.querySelector('.gd-lu');
  const ok = i === 'tout' ? estLue(v) : bLue(v, i);
  if (b) { b.setAttribute('aria-pressed', String(ok)); b.textContent = ok ? 'Lue ✓' : 'Marquer comme lue'; }
  if (i === 'tout') finEntiere(q, valeur ? q.id : null); else finBouchee(q, v, i, valeur && estLue(v) ? q.id : null);
  suivreDefilement(racine());
}

/* La barre : progression dans la page + position gardée (mode entier). */
function suivreDefilement(g) {
  if (!QUESTION_OUVERTE || g.hidden) return;
  const q = MODELE.find(x => x.id === QUESTION_OUVERTE);
  const max = g.scrollHeight - g.clientHeight;
  const p = max > 0 ? g.scrollTop / max : 1;
  const prog = g.querySelector('.gd-prog'); if (prog) prog.style.width = Math.round(p * 100) + '%';
  const voix = [...g.querySelectorAll('.gd-voix[data-b="tout"]')];
  if (!voix.length) return;
  const c = g.querySelector('[data-gd="compte"]');
  if (c) c.textContent = `${lusDe(q)} sur ${q.voix.length}`;
  const ici = voix.filter(s => s.getBoundingClientRect().top < 120).pop();
  if (ici) {
    ETAT.pos = { q: q.id, v: ici.dataset.v, dy: Math.max(0, Math.round(120 - ici.getBoundingClientRect().top - 50)) };
    clearTimeout(suivreDefilement.t);
    suivreDefilement.t = setTimeout(sauver, 400);
  }
}

/* Points d'entrée publics — appelés par le script principal. */
window.guideRafraichir = carteJour;
window.guideOuvrir = ouvrir;
if (window.TRAME_BUNDLE) carteJour();
})();
