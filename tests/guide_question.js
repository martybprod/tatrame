/* Joue static/guide.js sans navigateur : une ouverture (ou plus) par jour.
   Entrée : {bundle, jours:[{date, mois, annee, maison, lire}]} ; sortie : ce que montre la carte. */
const fs = require('fs'), vm = require('vm');
const { bundle, jours, memoire = {} } = JSON.parse(fs.readFileSync(0, 'utf8'));
const hote = { innerHTML: '', querySelector: () => ({ dataset: {} }) };
const style = { textContent: '' };
const ctx = {
  console, JSON, Math, Date, profilId: 'fictif', LEX: bundle.lexique, T: x => String(x ?? ''),
  localStorage: { getItem: k => memoire[k] ?? null, setItem: (k, v) => { memoire[k] = v; } },
  matchMedia: () => ({ matches: true }), setTimeout, clearTimeout,
  document: { getElementById: id => id === 'guide-jour' ? hote : id === 'guide' ? null : style,
    createElement: () => ({ ...style, setAttribute() {}, appendChild() {}, addEventListener() {} }),
    head: { appendChild() {} }, body: { appendChild() {} }, addEventListener() {} },
};
ctx.window = ctx;
const code = fs.readFileSync('static/guide.js', 'utf8')
  .replace('window.guideRafraichir = carteJour;', `window.guideRafraichir = carteJour;
window.essaiLire = n => { const q = MODELE.find(x => x.id === ETAT.jour.q); for (let k = 0; k < n; k++) { const p = prochaine(q); if (p) marquer(p.v, p.i, true); } return q.id; };
window.essaiFinies = () => MODELE.filter(finie).length + '/' + MODELE.length;`);
const montrer = () => { hote.innerHTML = ''; vm.runInContext('window.guideRafraichir()', c);
  return { q: hote.innerHTML.match(/gd-q">([^<]*)/)?.[1], pourquoi: hote.innerHTML.match(/gd-pourquoi">([^<]*)/)?.[1] }; };
const c = vm.createContext(ctx), sortie = [];
for (const j of jours) {
  bundle.jour.date = j.date;
  Object.assign(bundle.jour.jour, { mois_personnel: j.mois, annee_personnelle: j.annee, lune: { ...bundle.jour.jour.lune, maison: j.maison } });
  ctx.TRAME_BUNDLE = bundle;
  vm.runInContext(code, c);                 // une vraie réouverture : la mémoire vient du téléphone
  const matin = montrer();
  if (j.lire) vm.runInContext(`window.essaiLire(${j.lire})`, c);
  sortie.push({ date: j.date, matin, apres: montrer(), finies: vm.runInContext('window.essaiFinies()', c) });
}
console.log(JSON.stringify(sortie));
