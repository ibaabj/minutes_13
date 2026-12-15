#!/usr/bin/env node
// Motion Studio — rendu, images de contrôle et contrôle qualité d'une scène HTML.
//   node render.mjs scene.html --mode images --images 10,60,120      -> quelques images à regarder
//   node render.mjs scene.html --mode controle                         -> planche + rapport (images figées, texte trop petit, durées)
//   node render.mjs scene.html --out film.mp4 [--audio voix.mp3] [--echelle 2] [--taille 1080x1920] [--prores] [--de 0 --a 90]
import puppeteer from 'puppeteer-core';
import { spawn, spawnSync } from 'node:child_process';
import fs from 'node:fs'; import path from 'node:path'; import os from 'node:os'; import { pathToFileURL } from 'node:url';

const argv = process.argv.slice(2);
if (!argv.length || argv[0].startsWith('--')) { console.error('Usage : node render.mjs scene.html [--mode rendu|images|controle] [options]'); process.exit(1); }
const scene = path.resolve(argv[0]);
const opt = (k, d) => { const i = argv.indexOf('--' + k); return i < 0 ? d : (argv[i + 1] && !argv[i + 1].startsWith('--') ? argv[i + 1] : true); };
const mode = opt('mode', 'rendu');
const [VW, VH] = String(opt('taille', '1920x1080')).split('x').map(Number);
const scale = Number(opt('echelle', 1));           // 2 = 4K à partir d'une scène 1920x1080
const prores = !!opt('prores', false);              // ProRes 4444 avec transparence
const base = scene.replace(/\.html?$/i, '');
const out = path.resolve(opt('out', base + (prores ? '.mov' : '.mp4')));

function findChrome() {
  const c = [process.env.CHROME_PATH,
    '/usr/bin/google-chrome', '/usr/bin/google-chrome-stable', '/usr/bin/chromium', '/usr/bin/chromium-browser',
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe', 'C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe',
    path.join(os.homedir(), 'AppData\\Local\\Google\\Chrome\\Application\\chrome.exe')].filter(Boolean);
  const hit = c.find(p => fs.existsSync(p));
  if (!hit) { console.error('Chrome introuvable. Installe Google Chrome ou définis CHROME_PATH.'); process.exit(1); }
  return hit;
}
async function findFfmpeg() {
  if (spawnSync('ffmpeg', ['-version']).status === 0) return 'ffmpeg';
  try { return (await import('ffmpeg-static')).default; } catch { console.error('ffmpeg introuvable. Lance « npm install » dans ce dossier (ffmpeg-static) ou installe ffmpeg.'); process.exit(1); }
}

const browser = await puppeteer.launch({ executablePath: findChrome(), headless: true, args: ['--no-sandbox', '--force-color-profile=srgb', '--hide-scrollbars', '--allow-file-access-from-files'] });
const page = await browser.newPage();
const errors = [];
page.on('pageerror', e => errors.push(String(e.message || e)));
page.on('requestfailed', r => { if (r.url().startsWith('file:')) errors.push('Fichier introuvable : ' + r.url()); });
await page.setViewport({ width: VW, height: VH, deviceScaleFactor: mode === 'controle' ? 0.5 : scale });
await page.goto(pathToFileURL(scene).href);
await page.evaluate(() => Promise.all([...document.fonts].map(f => f.load().catch(() => 0))));
await new Promise(r => setTimeout(r, 300));
const meta = await page.evaluate(() => ({ total: typeof TOTAL !== 'undefined' ? TOTAL : null, fps: typeof FPS !== 'undefined' ? FPS : 30, shots: typeof SHOTS !== 'undefined' ? SHOTS : null, ok: typeof window.render === 'function' }));
if (!meta.ok || !meta.total) { console.error('La scène doit définir TOTAL et window.render(f).', errors.join('\n')); await browser.close(); process.exit(1); }
if (prores) await page.addStyleTag({ content: 'html,body{background:transparent!important}.fond{display:none!important}' });
const from = Number(opt('de', 0)), to = Math.min(Number(opt('a', meta.total)), meta.total);
const ffmpeg = await findFfmpeg();

if (mode === 'images') {
  const list = String(opt('images', '')).split(',').filter(Boolean).map(Number);
  const frames = list.length ? list : Array.from({ length: 8 }, (_, i) => Math.round((i + .5) * meta.total / 8));
  for (const f of frames) { await page.evaluate(n => window.render(n), f); const p = `${base}_img${String(f).padStart(4, '0')}.jpg`; await page.screenshot({ path: p, type: 'jpeg', quality: 88 }); console.log(p); }
} else if (mode === 'controle') {
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'ms-')); const N = 12, pick = new Set(Array.from({ length: N }, (_, i) => Math.round((i + .5) * meta.total / N)));
  let prev = null, run = 0, start = 0, k = 0; const frozen = [], small = new Map(), outside = new Map();
  for (let f = 0; f < meta.total; f++) {
    await page.evaluate(n => window.render(n), f);
    const buf = Buffer.from(await page.screenshot({ type: 'jpeg', quality: 70 }));
    if (prev && buf.equals(prev)) { if (!run) start = f - 1; run++; } else { if (run >= 12) frozen.push([start, f - 1]); run = 0; }
    prev = buf;
    if (pick.has(f)) {
      fs.writeFileSync(path.join(tmp, `c${String(k++).padStart(3, '0')}.jpg`), buf);
      const rep = await page.evaluate(() => {
        const small = [], out = [];
        for (const el of document.querySelectorAll('body *')) {
          if (![...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim().length > 1)) continue;
          const rg = document.createRange(); rg.selectNodeContents(el); const r = rg.getBoundingClientRect(), cs = getComputedStyle(el); if (!r.width || !r.height || cs.visibility === 'hidden') continue;
          let o = 1, shown = true; for (let p = el; p && p !== document.body; p = p.parentElement) { const c = getComputedStyle(p); o *= +c.opacity; if (c.display === 'none') shown = false; }
          if (!shown || o < .5) continue;
          const er = el.getBoundingClientRect(), s = el.offsetWidth ? er.width / el.offsetWidth : 1, size = parseFloat(cs.fontSize) * s * (1080 / innerHeight), t = el.textContent.trim().slice(0, 40);
          if (size < 20) small.push([t, Math.round(size)]);
          if (r.left < -4 || r.top < -4 || r.right > innerWidth + 4 || r.bottom > innerHeight + 4) out.push(t);
        } return { small, out };
      });
      rep.small.forEach(([t, s]) => small.set(t, s)); rep.out.forEach(t => outside.set(t, f));
    }
  }
  if (run >= 12) frozen.push([start, meta.total - 1]);
  const sheet = base + '_controle.jpg';
  spawnSync(ffmpeg, ['-v', 'error', '-y', '-framerate', '1', '-i', path.join(tmp, 'c%03d.jpg'), '-vf', 'scale=480:-1,tile=4x3', '-frames:v', '1', '-q:v', '4', sheet]);
  const sec = n => (n / meta.fps).toFixed(2) + ' s';
  console.log(`\nCONTRÔLE — ${path.basename(scene)} : ${meta.total} images, ${sec(meta.total)} à ${meta.fps} img/s`);
  console.log('Planche de contrôle : ' + sheet + '  (à regarder avant le rendu final)');
  if (meta.shots) { console.log('Plans :'); for (const [n, a, b] of meta.shots) { const d = (b - a) / meta.fps; console.log(`  ${String(n).padEnd(20)} ${sec(b - a)}${d > 5 ? '   ⚠ plus de 5 s : couper ou ajouter un événement' : d < 1.2 ? '   ⚠ moins de 1,2 s : illisible' : ''}`); } }
  console.log(frozen.length ? '⚠ Images figées (plus de 0,4 s sans aucun mouvement) :\n' + frozen.map(([a, b]) => `  images ${a}–${b} (${sec(b - a + 1)})`).join('\n') : '✓ Aucune image figée de plus de 0,4 s');
  console.log(small.size ? '⚠ Texte de moins de 20 px (équivalent 1080p) :\n' + [...small].map(([t, s]) => `  « ${t} » : ${s} px`).join('\n') : '✓ Aucun texte sous 20 px');
  console.log(outside.size ? '⚠ Texte qui dépasse du cadre (normal seulement pendant un mouvement de caméra) :\n' + [...outside].map(([t, f]) => `  « ${t} » à l\'image ${f}`).join('\n') : '✓ Aucun texte hors cadre');
  console.log(errors.length ? '⚠ Erreurs de la page :\n  ' + [...new Set(errors)].join('\n  ') : '✓ Aucune erreur JavaScript ni fichier manquant');
} else {
  const audio = opt('audio', null); const tmpOut = out.replace(/(\.\w+)$/, '.tmp$1');
  const codec = prores ? ['-c:v', 'prores_ks', '-profile:v', '4444', '-pix_fmt', 'yuva444p10le', '-vendor', 'apl0'] : ['-c:v', 'libx264', '-crf', String(opt('crf', 18)), '-preset', 'veryfast', '-pix_fmt', 'yuv420p'];
  const ff = spawn(ffmpeg, ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(meta.fps), '-i', '-', ...codec, tmpOut], { stdio: ['pipe', 'inherit', 'inherit'] });
  const done = new Promise(r => ff.on('close', r));
  for (let f = from; f < to; f++) {
    await page.evaluate(n => window.render(n), f);
    const buf = prores ? await page.screenshot({ type: 'png', omitBackground: true }) : await page.screenshot({ type: 'jpeg', quality: 92 });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if ((f - from) % 60 === 0) process.stdout.write(`\r  image ${f}/${to}`);
  }
  ff.stdin.end(); const code = await done; process.stdout.write('\n');
  if (code !== 0) { console.error('ffmpeg a échoué'); await browser.close(); process.exit(1); }
  if (audio) { // la voix est ajoutée sans réencoder l'image
    const r = spawnSync(ffmpeg, ['-v', 'error', '-y', '-i', tmpOut, '-i', path.resolve(audio), '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', prores ? 'pcm_s16le' : 'aac', '-b:a', '192k', '-shortest', out]);
    if (r.status !== 0) { console.error('Ajout de la voix impossible : ' + r.stderr); process.exit(1); } fs.unlinkSync(tmpOut);
  } else fs.renameSync(tmpOut, out);
  console.log('Vidéo : ' + out); if (errors.length) console.log('⚠ Erreurs de la page :\n  ' + [...new Set(errors)].join('\n  '));
}
await browser.close();
