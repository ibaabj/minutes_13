#!/usr/bin/env node
// Minutes 13 — génère les scènes d'un épisode à partir de storyboard.json, du script et de la voix.
//   node outils/scenes.mjs episodes/01-louvre              film long : scenes/intro.html, ch1..ch7.html, fin.html
//   node outils/scenes.mjs episodes/01-louvre --short      Short : scenes/short.html (1080x1920)
//   --estimation   sans voix : durées estimées depuis le script (aperçu, storyboard) — jamais pour le rendu final
// Écrit aussi : chapitres.json (découpage en images), sons-cues.json (effets et zones de musique pour outils/mixage.py),
// storyboard.md (tableaux de la validation 2 : plans, durées, phrases, visuels, médias, codes, % de collage).
//
// Temps des mots, du plus précis au moins précis :
//   1. mots.json (transcribe.py) aligné mot à mot sur le script ;
//   2. voix/voix.morceaux.json (fish_tts.py) : début et durée réels de chaque morceau, mots répartis à la longueur ;
//   3. --estimation : 2,5 mots par seconde avec les silences de fish_tts (0,35 s, 0,8 s, [pause] 0,6 s, 3 s de tête).
import fs from 'node:fs'; import path from 'node:path'; import vm from 'node:vm'; import { fileURLToPath } from 'node:url';

const RACINE = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), MS = path.join(RACINE, 'motion-studio');
const argv = process.argv.slice(2), EP = path.resolve(argv.find(a => !a.startsWith('--')) || '.');
const SHORT = argv.includes('--short'), ESTIM = argv.includes('--estimation'), SUF = SHORT ? '-short' : '', FPS = 30;
const lib = { exports: {} }; vm.runInNewContext(fs.readFileSync(path.join(MS, 'gabarits.js'), 'utf8'), { module: lib, Math });
const { SONS, COLLAGE, TYPES_LONG, TYPES_SHORT } = lib.exports;
const avert = [], err = m => { console.error('ERREUR : ' + m); process.exit(1); };
const F = s => Math.round(s * FPS), lire = f => JSON.parse(fs.readFileSync(f, 'utf8')), existe = f => fs.existsSync(f);

// ——— 1. Script -> mots, avec partie et paragraphe (mêmes règles que fish_tts.py) ———
const sb = lire(path.join(EP, 'storyboard.json'));
const scriptTxt = fs.readFileSync(path.join(EP, SHORT ? 'short.txt' : 'script.txt'), 'utf8');
const norm = w => w.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().replace(/[^a-z0-9]/g, '');
const mots = []; const parties = []; let partie = SHORT ? 1 : 0, para = 0, pause = false, nouveauPara = true;
if (SHORT) parties.push('Short');
for (const ligne of scriptTxt.split('\n')) {
  const l = ligne.trim();
  if (l.startsWith('## ')) { partie++; parties.push(l.slice(3).trim()); nouveauPara = true; continue; }
  if (l.startsWith('#') || l.startsWith('//')) continue;
  if (!l) { nouveauPara = true; continue; }
  if (nouveauPara) { para++; nouveauPara = false; }
  for (const tok of l.replace(/\[pause\]/g, ' ⏸ ').replace(/\[[^\]]*\]/g, ' ').split(/\s+/).filter(Boolean)) {
    if (tok === '⏸') { pause = true; continue; }
    const n = norm(tok); if (!n) { if (mots.length) mots[mots.length - 1].w += ' ' + tok; continue; }
    mots.push({ w: tok, n, partie, para, pause }); pause = false;
  }
}
if (!mots.length) err('script vide');

// ——— 2. Temps des mots ———
const morcF = path.join(EP, 'voix', `voix${SUF}.morceaux.json`), motsF = path.join(EP, SHORT ? 'mots-short.json' : 'mots.json');
let duree, source;
if (!ESTIM && existe(morcF)) {
  const M = lire(morcF); duree = M.duree_s; source = 'voix (morceaux)';
  // répartition dans chaque morceau à la longueur des mots : on retrouve les mots du morceau dans l'ordre
  let k = 0;
  for (const m of M.morceaux) {
    const toks = String(m.texte_script).replace(/\[[^\]]*\]/g, ' ').split(/\s+/).map(norm).filter(Boolean), grp = [];
    for (const t of toks) { while (k < mots.length && mots[k].n !== t) k++; if (k < mots.length) grp.push(mots[k++]); }
    const tot = grp.reduce((a, w) => a + w.n.length + 2, 0); let t = m.debut_s;
    for (const w of grp) { const d = m.duree_s * (w.n.length + 2) / tot; w.t0 = t; w.t1 = t + d * .92; t += d; }
  }
  if (existe(motsF)) { aligner(lire(motsF)); source = 'voix (mots.json aligné)'; }
} else if (!ESTIM) err(`${path.relative(RACINE, morcF)} introuvable : génère la voix (fish_tts.py) ou lance avec --estimation`);
else {
  source = 'estimation'; const AV = SHORT ? 0 : 3, AP = SHORT ? 1.5 : 3; let t = AV, prev = null;
  for (const w of mots) {
    if (prev) { if (w.partie !== prev.partie) t += .8; else if (w.para !== prev.para) t += .35; }
    if (w.pause) t += .6;
    const d = (1 / 3.2) * (0.55 + Math.min(w.n.length, 12) / 10); w.t0 = t; w.t1 = t + d; t += d;   // ≈ 150 mots/min avec les silences
    if (/[.!?…:]$/.test(w.w)) t += .28; else if (/[,;—]$/.test(w.w)) t += .12;
    prev = w;
  }
  duree = t + AP;
}
mots.forEach((w, i) => { if (w.t0 === undefined) { const a = mots[i - 1]; w.t0 = a ? a.t1 : 0; w.t1 = w.t0 + .3; } });

function aligner(T) {   // plus longue sous-suite commune entre le script et la transcription, puis interpolation
  const a = mots.map(w => w.n), b = T.map(w => norm(w.w)), n = a.length, m = b.length;
  const L = new Uint16Array((n + 1) * (m + 1)), ix = (i, j) => i * (m + 1) + j;
  for (let i = n - 1; i >= 0; i--) for (let j = m - 1; j >= 0; j--) L[ix(i, j)] = a[i] === b[j] && a[i] ? L[ix(i + 1, j + 1)] + 1 : Math.max(L[ix(i + 1, j)], L[ix(i, j + 1)]);
  const ok = new Array(n).fill(null); let i = 0, j = 0;
  while (i < n && j < m) { if (a[i] === b[j] && a[i]) { ok[i] = T[j]; i++; j++; } else if (L[ix(i + 1, j)] >= L[ix(i, j + 1)]) i++; else j++; }
  const nb = ok.filter(Boolean).length; if (nb < n * .6) avert.push(`alignement faible : ${nb}/${n} mots du script retrouvés dans la transcription`);
  ok.forEach((t, k) => { if (t) { mots[k].t0 = t.t0; mots[k].t1 = t.t1; } });   // les autres gardent la répartition par morceau
}

// ——— 3. Ancres : une expression du script -> indice du mot ———
let curseur = 0;
function ancre(expr, partieMin, quoi) {
  const toks = String(expr).split(/\s+/).map(norm).filter(Boolean);
  for (let i = curseur; i + toks.length <= mots.length; i++) {
    if (mots[i].partie < partieMin) continue;
    if (toks.every((t, j) => mots[i + j].n === t)) { curseur = i + 1; return i; }
  }
  err(`ancre introuvable (${quoi}) : « ${expr} » — elle doit reprendre mot pour mot le script, dans l'ordre`);
}
const rechercheDerniere = toks => { for (let i = mots.length - toks.length; i >= 0; i--) if (toks.every((t, j) => mots[i + j].n === t)) return i; return -1; };

// ——— 4. Découpage du temps ———
const TOTAL = F(duree), ep = { n: sb.episode, rubrique: sb.rubrique || '' };
const logoSrc = path.join(RACINE, 'marque', 'logo.png'); let logo = null;
if (existe(logoSrc)) { fs.mkdirSync(path.join(EP, 'medias', 'marque'), { recursive: true }); fs.copyFileSync(logoSrc, path.join(EP, 'medias', 'marque', 'logo.png')); logo = 'marque/logo.png'; }
else avert.push('marque/logo.png absent : logo typographique provisoire dans l’intro, la fin et le Short');
const scenes = [];   // {nom, de, a, fond, plans}

function placer(plansSb, de, a, partieMin, debutAuto) {
  // plansSb : [{mot, type, …}] ; renvoie les plans en images locales avec segments
  const out = [], starts = [];
  plansSb.forEach((p, i) => {
    if (i === 0 && debutAuto !== undefined && !p.mot) { starts.push(debutAuto); return; }
    const k = ancre(p.mot, partieMin, `${p.type} n° ${i + 1}`);
    p._mot = k; starts.push(Math.max(de, F(mots[k].t0) - 4));
  });
  for (let i = 0; i < starts.length; i++) {
    const min = i === 0 ? de : starts[i - 1] + 30;
    if (starts[i] < min) { avert.push(`plan ${plansSb[i].type} « ${plansSb[i].mot || ''} » décalé de ${((min - starts[i]) / FPS).toFixed(1)} s (plans trop rapprochés)`); starts[i] = min; }
  }
  if (starts[0] !== de) starts[0] = de;
  // une ouverture D1 garde 2,5 s : le plan suivant attend un peu (au plus 0,8 s après son mot) si c'est possible
  if (plansSb[0].type === 'D1' && starts.length > 1 && starts[1] - de < 75) {
    const cible = Math.min(de + 75, starts[1] + 24), lim = (starts[2] ?? a) - 54;
    if (Math.min(cible, lim) > starts[1]) starts[1] = Math.min(cible, lim);
  }
  plansSb.forEach((p, i) => {
    const A = starts[i], B = i + 1 < starts.length ? starts[i + 1] : a, d = B - A;
    if (B <= A) err(`plan vide : ${p.type} « ${p.mot} »`);
    const q = { ...p, a: A - de, b: B - de }; delete q.mot; delete q._mot;
    q._phrase = phrase(p._mot ?? null, i + 1 < plansSb.length ? plansSb[i + 1]._mot : null, A, B);
    if (d < 54 && !['D3', 'cta'].includes(p.type)) avert.push(`plan court (${(d / FPS).toFixed(1)} s < 1,8 s) : ${p.type} « ${p.mot || ''} »`);
    const n = p.recoupe === false || p.type === 'fin' ? 1 : Math.max(1, Math.ceil(d / 108));
    q.segs = Array.from({ length: n }, (_, s) => [Math.round(q.a + s * d / n), Math.round(q.a + (s + 1) * d / n), s]);
    out.push(q);
  });
  return out;
}
function phrase(k0, k1, A, B) {   // texte dit pendant le plan
  const ws = mots.filter(w => F(w.t0) >= A - 2 && F(w.t0) < B - 2).map(w => w.w);
  return ws.join(' ');
}

if (!SHORT) {
  const chaps = sb.chapitres || []; if (chaps.length !== parties.length) err(`storyboard : ${chaps.length} chapitres pour ${parties.length} parties dans le script`);
  const premier = p => mots.find(w => w.partie === p), dernier = p => [...mots].reverse().find(w => w.partie === p);
  const debuts = chaps.map((c, i) => i === 0 ? Math.min(F(3), F(premier(1).t0)) : F((dernier(i).t1 + premier(i + 1).t0) / 2));
  const sig = rechercheDerniere(['le', 'crime', 'paie']);
  if (sig < 0) err('phrase signature introuvable à la fin du script');
  const jus = rechercheDerniere(['jusquau']), fac = rechercheDerniere(['facture']);
  const finDe = F(mots[sig].t0) - 9;
  scenes.push({ nom: 'intro', de: 0, a: debuts[0], fond: 'papier', plans: [{ type: 'intro', a: 0, b: debuts[0], segs: [[0, debuts[0], 0]], _phrase: '(silence de tête : logo)' }] });
  chaps.forEach((c, i) => {
    const de = debuts[i], a = i + 1 < chaps.length ? debuts[i + 1] : finDe, fond = c.fond || (i % 2 ? 'noir' : 'papier');
    curseur = mots.findIndex(w => w.partie === i + 1);
    const d1 = { type: 'D1', n: i + 1, titre: c.titre, note: c.note || '' };
    const liste = (c.plans || []).map(p => ({ ...p }));
    const plans = placer([d1, ...liste], de, a, i + 1, de);
    if (plans[0].b - plans[0].a < 60) avert.push(`chapitre ${i + 1} : ouverture D1 de ${((plans[0].b - plans[0].a) / FPS).toFixed(1)} s (2 s au moins conseillées) — décale la première ancre`);
    plans.forEach(p => { if (!TYPES_LONG.includes(p.type)) err(`type inconnu dans le chapitre ${i + 1} : ${p.type}`); });
    scenes.push({ nom: 'ch' + (i + 1), chapitre: i + 1, titre: c.titre, humeur: c.humeur, de, a, fond, plans });
  });
  const fin = { type: 'fin', a: 0, b: TOTAL - finDe, t1: F(mots[sig].t0) - finDe, t2: jus > 0 ? F(mots[jus].t0) - finDe : 60, segs: [[0, TOTAL - finDe, 0]] };
  fin.tl = Math.min(fin.b - 45, (fac > 0 ? F(mots[fac].t1) - finDe : fin.t2 + 40) + 14);
  fin._phrase = mots.slice(sig).map(w => w.w).join(' ');
  scenes.push({ nom: 'fin', de: finDe, a: TOTAL, fond: 'papier', plans: [fin] });
} else {
  const S = sb.short || err('storyboard.json : section « short » absente');
  curseur = 0;
  const liste = (S.plans || []).map(p => ({ ...p }));
  const cta = rechercheDerniere(['le', 'dossier', 'complet']);
  if (cta >= 0 && !liste.some(p => p.type === 'cta')) liste.push({ type: 'cta', mot: 'Le dossier complet' });
  const plans = placer(liste, 0, TOTAL, 1);
  plans.forEach(p => { if (!TYPES_SHORT.includes(p.type)) err(`type non prévu pour le Short : ${p.type}`); });
  if (plans[0].a !== 0) err('le premier plan du Short doit commencer à 0 (accroche dans les 2 premières secondes)');
  scenes.push({ nom: 'short', de: 0, a: TOTAL, fond: S.fond || 'papier', plans });
}

// ——— 5. Cartes D6 : projection Mercator au format de l'écran ———
const W = SHORT ? 1080 : 1920, H = SHORT ? 1920 : 1080;
const besoinCarte = scenes.some(s => s.plans.some(p => p.type === 'D6'));
if (besoinCarte) {
  const { projeter } = await import(new URL('../motion-studio/carte.mjs', import.meta.url));
  for (const s of scenes) for (const p of s.plans) if (p.type === 'D6') {
    if (p.centre) {
      const r = projeter({ centre: p.centre, zoom: p.zoom || 1650, pays: p.pays || [], points: p.points || [], W, H });
      p.geo = r.geo; p.pts = r.pts; p.nzones = (p.pays || []).length; if (p.echelle !== false) p.echelle = r.echelle;
      if (r.introuvables.length) avert.push(`carte : pays introuvables ${r.introuvables.join(', ')}`);
    } else p.pts = (p.points || []).map(q => ({ ...q, x: Math.round(q.x * W / 100), y: Math.round(q.y * H / 100) }));
    delete p.points;
  }
}

// ——— 5 bis. Médias : présence sur le disque, nombre d'images des extraits vidéo ———
const STRICT = argv.includes('--strict'), manquants = new Set();
for (const s of scenes) for (const p of s.plans) {
  if (p.type === 'photo' && p.img && !existe(path.join(EP, 'medias', p.img))) { p.manque = true; manquants.add(p.img); }
  if (p.type === 'video' && p.dossier) {
    const dir = path.join(EP, 'medias', p.dossier);
    if (!existe(path.join(dir, '0001.jpg'))) { p.manque = true; manquants.add(p.dossier); }
    else p.n = fs.readdirSync(dir).filter(f => /^\d{4}\.jpg$/.test(f)).length;
  }
  for (const o of p.objets || []) if (o.img && !existe(path.join(EP, 'medias', o.img))) { manquants.add(o.img); o._img = o.img; o.icone = o.icone || 'document'; delete o.img; }
}
if (manquants.size) { const m = `${manquants.size} médias absents (repère « média à trouver » ou icône à la place)`; if (STRICT) err(m + ' : rendu final impossible\n  ' + [...manquants].join('\n  ')); avert.push(m); }

// ——— 6. Écriture des scènes ———
const dirS = path.join(EP, 'scenes'); fs.mkdirSync(dirS, { recursive: true });
const relMS = path.relative(dirS, MS).split(path.sep).join('/');
for (const [i, s] of scenes.entries()) {
  const data = { W, H, total: s.a - s.de, fond: s.fond, ep, logo, graine: sb.episode * 10 + i, base: '../medias/',
    plans: s.plans.map(p => JSON.parse(JSON.stringify(p, (k, v) => k.startsWith('_') ? undefined : v))) };
  fs.writeFileSync(path.join(dirS, s.nom + '.html'), `<!doctype html><html><head><meta charset="utf-8"><title>Minutes 13 — épisode ${ep.n} — ${s.nom}</title>
<!-- Généré par outils/scenes.mjs depuis storyboard.json (${source}). Ne pas modifier à la main : modifier le storyboard. -->
<link rel="stylesheet" href="${relMS}/dossier.css"></head><body>
<script src="${relMS}/engine.js"></script><script src="${relMS}/dossier.js"></script><script src="${relMS}/gabarits.js"></script>
<script>monter(${JSON.stringify(data)});</script></body></html>\n`);
}

// ——— 7. Sons : effets aux temps des plans, souffle à chaque coupe, zones de musique ———
const HUM = ['tension', 'enquete', 'enquete', 'tension', 'chute', 'chute', 'lecon'];
const cues = { fps: FPS, source, effets: [], musique: [] };
let nCoupe = 0;
for (const s of scenes) for (const p of s.plans) {
  const d = p.b - p.a, fn = SONS[p.type];
  for (const c of fn ? fn(p, d) : []) if (c.t >= 0 && c.t < d) cues.effets.push({ t: +((s.de + p.a + c.t) / FPS).toFixed(3), son: c.son, db: c.db });
  for (const g of p.segs || []) if (s.de + g[0] > 0) cues.effets.push({ t: +((s.de + g[0] - 3) / FPS).toFixed(3), son: 'souffle-' + (nCoupe++ % 3), db: -33 });
}
cues.effets.sort((x, y) => x.t - y.t);
if (!SHORT) {
  cues.musique.push({ de: 0, a: +(scenes[1].a / FPS).toFixed(2), humeur: 'ouverture' });
  scenes.filter(s => s.chapitre > 1).forEach(s => cues.musique.push({ de: +(s.de / FPS).toFixed(2), a: +(s.a / FPS).toFixed(2), humeur: s.humeur || HUM[s.chapitre - 1] || 'enquete' }));
  const fin = scenes[scenes.length - 1]; cues.musique.push({ de: +(fin.de / FPS).toFixed(2), a: +(fin.a / FPS).toFixed(2), humeur: 'lecon' });
} else cues.musique.push({ de: 0, a: +(TOTAL / FPS).toFixed(2), humeur: sb.short.humeur || 'tension' });
fs.writeFileSync(path.join(EP, `sons-cues${SUF}.json`), JSON.stringify(cues, null, 1));

// ——— 8. chapitres.json (découpage pour le rendu et metadonnees.py) ———
const decoupe = { fps: FPS, total: TOTAL, duree_s: +duree.toFixed(3), source, taille: `${W}x${H}`,
  scenes: scenes.map(s => ({ nom: s.nom, fichier: `scenes/${s.nom}.html`, de: s.de, a: s.a, chapitre: s.chapitre || null, titre: s.titre || null, debut_s: +(s.de / FPS).toFixed(2) })) };
fs.writeFileSync(path.join(EP, SHORT ? 'chapitres-short.json' : 'chapitres.json'), JSON.stringify(decoupe, null, 1));

// ——— 9. storyboard.md (validation 2) ———
const media = p => [p.img, p.dossier, ...(p.objets || []).map(o => o._img || o.img)].filter(Boolean);
const voit = p => p.voir || ({
  D1: `Ouverture : « Chapitre ${p.n} — ${p.titre} », chronomètre, note « ${p.note || ''} »`,
  D2: `Schéma « ${p.titre || ''} » : ${(p.blocs || []).map((b, i) => `${String(i + 1).padStart(2, '0')} ${b.t}`).join(' → ')}`,
  D3: `Raccord : ${p.icone || 'cadenas'}${p.legende ? ' — ' + p.legende : ''}`,
  D4: `Inventaire : ${(p.objets || []).map(o => o.nom).join(', ')}`,
  D5: `Document (${p.source || ''}) : « ${String(p.citation || '').slice(0, 80)}… », surligné « ${p.surligne || ''} »`,
  D6: `Carte${p.titre ? ' « ' + p.titre + ' »' : ''} : ${(p.pts || []).map(q => q.l).filter(Boolean).join(' → ')}${p.pays ? ' ; zones : ' + p.pays.join(', ') : ''}`,
  photo: `Photo : ${p.legende || p.img}${p.c2 ? ' (tirage déchiré, ombre dure)' : ''}`,
  video: `Extrait vidéo : ${p.legende || p.dossier}`,
  chiffre: `Chiffre : ${p.prefixe || ''}${p.valeur}${p.unite ? ' ' + p.unite : ''} — ${p.legende || ''}`,
  heure: `Heure : ${p.heure} (${p.date || ''})${p.lieu ? ' — ' + p.lieu : ''}`,
  mot: `Mot clé : « ${p.texte} »${p.note ? ' + note « ' + p.note + ' »' : ''}`,
  frise: `Frise : ${(p.evts || []).map(e => e.t + ' ' + (e.l || '')).join(' / ')}`,
  C1: `Silhouette (${p.nombre || 1}) : ${p.etiquette || ''}${p.statut ? ' — ' + p.statut : ''}`,
  C3: `Bande rouge : « ${p.phrase} »`, cta: 'Renvoi vers le film long (logo, dossier n°)',
  intro: 'Logo posé comme une pièce du dossier', fin: 'Phrase signature tapée, puis logo',
}[p.type] || p.type);
const GESTE = { D1: 'poussée lente', D2: 'poussée lente', D3: 'bascule de point + geste', D4: 'panoramique latéral', D5: 'flou → net, très gros plan', D6: 'poussée vers les points', photo: 'mouvement lent', video: 'poussée légère', chiffre: 'poussée lente', heure: 'poussée vers le cadran', mot: 'poussée lente', frise: 'panoramique latéral', C1: 'poussée lente', C3: 'poussée lente', cta: 'poussée lente', intro: 'poussée lente', fin: 'poussée, puis logo' };
const code = p => { const c = COLLAGE(p); const base = /^D\d$/.test(p.type) ? p.type : ({ photo: 'Archive photo', video: 'Archive vidéo', chiffre: 'Doc. chiffre', heure: 'Doc. heure', mot: 'Doc. mot clé', frise: 'Doc. frise', intro: 'Intro', fin: 'Fin', cta: 'Fin du Short', C1: '', C3: '' })[p.type]; return [base, c].filter(Boolean).join(' + '); };
const tc = f => { const s = f / FPS; return `${Math.floor(s / 60)}:${(s % 60).toFixed(1).padStart(4, '0')}`; };
let md = `# Storyboard — épisode ${ep.n}${SHORT ? ' — Short' : ''}\n\nGénéré par \`outils/scenes.mjs\` depuis \`storyboard.json\`. Durées : **${source}**${source === 'estimation' ? ' (à recalculer après la voix ; les plans suivront les mots, pas les secondes)' : ''}. Durée totale : ${tc(TOTAL)}.\n\nCadrage « gros plan » = plan long recoupé automatiquement (coupe focus, nouveau cadrage) pour rester entre 2 et 4 s.\n`;
let nPlans = 0, nColl = 0, nC4 = 0; const aTrouver = new Map(), c3parChap = {};
for (const s of scenes) {
  md += `\n## ${s.nom === 'intro' ? 'Intro (3 s)' : s.nom === 'fin' ? 'Fin' : s.nom === 'short' ? 'Short (1080x1920)' : `Chapitre ${s.chapitre} — ${s.titre}`}  \n_${tc(s.de)} → ${tc(s.a)} · fond ${s.fond}_\n\n| # | Début | Durée | Phrase | Ce qu'on voit | Caméra | Médias | Code |\n|---|---|---|---|---|---|---|---|\n`;
  s.plans.forEach((p, i) => {
    const m = media(p).map(x => { const ok = existe(path.join(EP, 'medias', x)) || existe(path.join(EP, 'medias', x, '0001.jpg')); if (!ok) aTrouver.set(x, p); return (ok ? '✔ ' : '✗ ') + x; }).join('<br>') || '—';
    const segs = (p.segs || []).length; nPlans += segs;
    const c = COLLAGE(p); if (c) nColl++; if (c === 'C4') nC4++; if (c === 'C3') c3parChap[s.nom] = (c3parChap[s.nom] || 0) + 1;
    md += `| ${i + 1} | ${tc(s.de + p.a)} | ${((p.b - p.a) / FPS).toFixed(1)} s${segs > 1 ? ` (${segs} plans)` : ''} | ${(p._phrase || '').replace(/\|/g, '/').slice(0, 140)} | ${voit(p).replace(/\|/g, '/')} | ${GESTE[p.type] || ''}${segs > 1 ? ' + gros plan' : ''} | ${m} | ${code(p)} |\n`;
  });
}
const nAvecPlans = scenes.reduce((a, s) => a + s.plans.length, 0), pc = 100 * nColl / nAvecPlans;
md += `\n## Bilan\n\n- Plans du storyboard : ${nAvecPlans} (${nPlans} plans à l'écran après recoupe des plans longs).\n- Plans avec une touche collage (C1 à C4) : ${nColl}, soit **${pc.toFixed(1)} %** (limite : moins de 20 %).\n- Cercles rouges C4 : ${nC4} (2 au plus par film).\n`;
if (pc >= 20) avert.push(`collage : ${pc.toFixed(1)} % (limite 20 %)`);
if (nC4 > 2) avert.push(`C4 utilisé ${nC4} fois (2 au plus)`);
for (const [k, v] of Object.entries(c3parChap)) if (v > 1) avert.push(`${k} : ${v} bandes rouges C3 (une par chapitre)`);
md += `\n### Médias à trouver (${aTrouver.size})\n\n` + ([...aTrouver.keys()].map(x => `- \`medias/${x}\``).join('\n') || '- aucun : tout est sur le disque') + '\n';
if (avert.length) md += `\n### Avertissements du générateur\n\n` + avert.map(a => '- ' + a).join('\n') + '\n';
fs.writeFileSync(path.join(EP, SHORT ? 'storyboard-short.md' : 'storyboard.md'), md);

console.log(`${path.relative(RACINE, EP)} : ${scenes.length} scènes, ${nAvecPlans} plans (${nPlans} à l'écran), ${tc(TOTAL)} — temps : ${source} — collage ${pc.toFixed(1)} % — ${cues.effets.length} effets`);
for (const a of avert) console.log('  ! ' + a);
