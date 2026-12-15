#!/usr/bin/env node
// Motion Studio — transforme un script (texte) ou une transcription (mots.json) en plan de tournage chiffré.
//   node timing.mjs script.txt            -> durées estimées (2,7 mots par seconde, pause aux ponctuations)
//   node timing.mjs mots.json             -> durées réelles, à partir de transcribe.py
// Écrit plan.json : une ligne par plan, avec l'image d'apparition de chaque mot (pour wordsTimed).
import fs from 'node:fs';
const src = process.argv[2]; if (!src) { console.error('Usage : node timing.mjs script.txt | mots.json [--mps 2.7]'); process.exit(1); }
const FPS = 30, i = process.argv.indexOf('--mps'), MPS = i > 0 ? Number(process.argv[i + 1]) : 2.7;
let words;
if (src.endsWith('.json')) words = JSON.parse(fs.readFileSync(src, 'utf8')).map(w => ({ w: w.w, t0: w.t0, t1: w.t1 }));
else {
  let t = 0; words = [];
  for (const w of fs.readFileSync(src, 'utf8').split(/\s+/).filter(Boolean)) {
    const d = (1 / MPS) * (0.6 + Math.min(w.length, 12) / 10); words.push({ w, t0: t, t1: t + d }); t += d;
    if (/[.!?…:]$/.test(w)) t += 0.45; else if (/[,;—]$/.test(w)) t += 0.2;
  }
}
// Découpage : une phrase = une idée = un plan ; on recoupe au-delà de 4,5 s et on fusionne en dessous de 1,6 s
let groups = [], cur = [];
for (const w of words) { cur.push(w); if (/[.!?…]$/.test(w.w)) { groups.push(cur); cur = []; } } if (cur.length) groups.push(cur);
const dur = g => g[g.length - 1].t1 - g[0].t0;
let split = [];
for (const g of groups) {
  if (dur(g) <= 4.5) { split.push(g); continue; }
  let part = [];
  for (const w of g) { part.push(w); const long = w.t1 - part[0].t0; if ((/[,;:—]$/.test(w.w) && long > 2) || long > 4.2) { split.push(part); part = []; } }
  if (part.length) split.push(part);
}
const merged = [];
for (const g of split) { const last = merged[merged.length - 1]; if (last && (dur(g) < 1.6 || dur(last) < 1.6) && dur(last) + dur(g) < 4.5) last.push(...g); else merged.push([...g]); }
const plan = merged.map((g, n) => {
  const start = n === 0 ? 0 : Math.round(g[0].t0 * FPS) - 2, end = n === merged.length - 1 ? Math.round(g[g.length - 1].t1 * FPS) + 20 : Math.round(merged[n + 1][0].t0 * FPS) - 2;
  return { plan: n + 1, debut: start, fin: end, duree_s: +((end - start) / FPS).toFixed(2), texte: g.map(w => w.w).join(' '), mots: g.map(w => Math.round(w.t0 * FPS) - start), idee: '', visuel: '', composants: [] };
});
fs.writeFileSync('plan.json', JSON.stringify({ fps: FPS, total: plan[plan.length - 1].fin, source: src.endsWith('.json') ? 'voix' : 'estimation', plans: plan }, null, 1));
console.log(`plan.json : ${plan.length} plans, ${(plan[plan.length - 1].fin / FPS).toFixed(1)} s (${src.endsWith('.json') ? 'durées réelles' : 'durées estimées à ' + MPS + ' mots/s'})`);
for (const p of plan) console.log(` ${String(p.plan).padStart(2)}  ${String(p.debut).padStart(4)}–${String(p.fin).padEnd(4)} ${p.duree_s.toFixed(1).padStart(4)} s  ${p.texte.slice(0, 70)}`);
