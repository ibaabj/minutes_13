// Motion Studio — gabarits de plans du style 11 « Dossier Minutes 13 ».
// À charger après engine.js et dossier.js. Une scène générée par outils/scenes.mjs contient seulement :
//   window.SCENE = { W, H, total, fond, ep:{n, rubrique}, plans:[{type, a, b, segs:[[a,b,var]…], …paramètres}] } ; monter(SCENE);
// Chaque plan est construit une fois (au premier render, polices chargées), puis render(f) reste une fonction pure de f.
// Côté Node (scenes.mjs), ce fichier exporte SONS (effets sonores par type) et les listes de types.
(function () {
const PAP = '#e6e6e3', INK = '#111111', GRI = '#7d7d7a', NOI = '#121212', ROU = '#B3261E', CLA = '#e8e8e6', GRC = '#9a9a96';

// ——— Icônes au trait, boîte 100 x 100 (tracées avec draw) ———
const ICONES = {
  oeil: 'M8 50Q50 12 92 50Q50 88 8 50ZM50 37a13 13 0 1 0 .1 0',
  cadenas: 'M26 48h48v40H26ZM50 62v12', anse: 'M35 48V33a15 15 0 0 1 30 0v15',
  cle: 'M14 50a15 15 0 1 0 30 0a15 15 0 1 0 -30 0M44 50h42M74 50v13M86 50v10',
  echelle: 'M30 94L46 6M70 94L54 6M34 76h32M38 56h24M42 36h16M45 18h10',
  camion: 'M6 28h54v42H6ZM60 42h18l16 16v12H60ZM22 80a8 8 0 1 0 .1 0M76 80a8 8 0 1 0 .1 0',
  scooter: 'M20 74a12 12 0 1 0 .1 0M80 74a12 12 0 1 0 .1 0M20 74L38 48h24l18 26M58 48l-6-16H40',
  chrono: 'M50 20A34 34 0 1 1 49.9 20M50 54V32M50 54l14 10M42 10h16M50 10v10',
  sac: 'M28 42Q16 92 50 92Q84 92 72 42ZM36 42l-8-20h44l-8 20M44 62h14M42 72h18',
  diamant: 'M30 20h40l18 22L50 88L12 42ZM12 42h76M40 20l-8 22 18 46 18-46-8-22',
  couronne: 'M14 72L8 28l24 22L50 16l18 34 24-22-6 44ZM16 86h68',
  colonnes: 'M8 38L50 10l42 28ZM18 40v42M34 40v42M50 40v42M66 40v42M82 40v42M6 88h88',
  porte: 'M26 92V10h48v82M64 52h.1M14 92h72',
  ordinateur: 'M14 18h72v48H14ZM4 82h92l-10-16H14Z',
  telephone: 'M32 6h36v88H32ZM44 82h12M42 14h16',
  avion: 'M50 6c6 0 6 10 6 18v16l36 20v10L56 60v18l12 10v6L50 88 32 94v-6l12-10V60L8 70V60l36-20V24c0-8 0-18 6-18Z',
  bateau: 'M6 66h88l-12 22H18ZM50 66V12M50 16l30 42H50M50 26L28 58h22',
  document: 'M22 6h40l18 18v70H22ZM62 6v18h18M32 44h36M32 56h36M32 68h24',
  billets: 'M6 28h88v44H6ZM50 50a11 11 0 1 0 .1 0M16 38v24M84 38v24',
  personne: 'M50 12a15 15 0 1 0 .1 0M20 92c0-26 13-42 30-42s30 16 30 42',
  menottes: 'M28 64a18 18 0 1 0 .1 0M72 64a18 18 0 1 0 .1 0M36 42c4-12 24-12 28 0',
  balance: 'M50 10v78M30 90h40M14 26h72M14 26L4 56h20ZM86 26l-10 30h20ZM4 56a10 7 0 0 0 20 0M76 56a10 7 0 0 0 20 0',
  loupe: 'M40 14a26 26 0 1 0 .1 0M59 59l29 29',
  camera: 'M12 30l58-12 8 24-58 12ZM70 36l18-4M34 50l6 26H20',
  lettre: 'M8 24h84v54H8ZM8 24l42 32 42-32',
  grille: 'M12 12h76v76H12ZM31 12v76M50 12v76M69 12v76M12 50h76',
  repere: 'M50 94S18 58 18 38a32 32 0 0 1 64 0c0 20-32 56-32 56ZM50 28a10 10 0 1 0 .1 0',
  voiture: 'M8 70V54l12-18h56l16 18v16ZM8 54h84M28 78a8 8 0 1 0 .1 0M72 78a8 8 0 1 0 .1 0',
  train: 'M24 8h52v64H24ZM24 46h52M34 22h32v14H34ZM30 90l10-18M70 90L60 72',
  piece: 'M50 14A36 36 0 1 1 49.9 14M42 30v40M42 30h12a9 9 0 0 1 0 18H42M42 48h14a11 11 0 0 1 0 22H42',
  tableau: 'M12 16h76v62H12ZM22 26h56v42H22ZM26 64l16-20 12 14 8-8 12 14',
  drapeau: 'M20 94V6M20 10h58l-10 18 10 18H20',
  calendrier: 'M12 20h76v70H12ZM12 38h76M30 10v18M70 10v18M28 54h10M46 54h10M64 54h10M28 70h10M46 70h10',
  tunnel: 'M8 90V50a42 42 0 0 1 84 0v40M26 90V52a24 24 0 0 1 48 0v38M4 90h92',
  parachute: 'M8 44a42 34 0 0 1 84 0ZM8 44l42 40 42-40M36 44l14 40M64 44L50 84M44 84h12v10H44Z',
  coffre: 'M12 14h76v70H12ZM50 49a15 15 0 1 0 .1 0M50 34v30M35 49h30M20 84v8M80 84v8',
  reseau: 'M50 14a8 8 0 1 0 .1 0M18 70a8 8 0 1 0 .1 0M82 70a8 8 0 1 0 .1 0M50 22L22 64M50 22l28 42M26 72h48',
  usine: 'M6 90V50l22-14v14l22-14v14l22-14V20h14v70ZM6 90h88',
  globe: 'M50 10A40 40 0 1 1 49.9 10M10 50h80M50 10c-18 22-18 58 0 80M50 10c18 22 18 58 0 80',
  disqueuse: 'M32 50a22 22 0 1 0 .1 0M32 50a5 5 0 1 0 .1 0M54 46h38v10H54ZM70 46V34',
  bidon: 'M22 24h46l12 12v56H22ZM32 24V12h18v12M36 46l30 30M66 46L36 76',
  casque: 'M14 70a36 36 0 0 1 72 0ZM6 70h88v9H6ZM50 34v-10M38 36l-4-8M62 36l4-8',
  gilet: 'M30 10l20 14 20-14 18 16v66H12V26ZM12 56h76M12 68h76M50 24v68',
  talkie: 'M34 24h32v70H34ZM42 24V6M42 38h16v18H42ZM40 68h20M40 78h20',
  chalumeau: 'M30 34h24v58H30ZM42 34V20h22l12-10M30 50h24',
};

// ——— Effets sonores par type (images locales au plan), lus par scenes.mjs ———
// d = durée du plan en images. db : niveau de l'effet (la musique est à −24 dB sous la voix ; les effets restent discrets).
const frappes = (t0, n, cpf = 1.6, db = -27, pas = 2) => { const c = []; for (let i = 0; i < n; i += pas * cpf) c.push({ t: Math.round(t0 + i / cpf), son: 'frappe-' + (Math.round(i) % 8), db }); return c; };
const SONS = {
  D1: (p) => [...frappes(0, 48, 1.6, -28, 3), { t: 3, son: 'trait', db: -30 }, { t: 30, son: 'trait', db: -30 }, { t: 37, son: 'tictac', db: -29 }, { t: 60, son: 'feutre', db: -28 }],
  D2: (p, d) => { const n = (p.blocs || []).length, st = cl((Math.min(d, 300) - 40) / Math.max(n, 1), 10, 30); return [{ t: 0, son: 'projecteur', db: -30 }, ...(p.blocs || []).map((b, i) => ({ t: Math.round(12 + i * st), son: 'trait', db: -29 }))]; },
  D3: (p) => [{ t: 12, son: p.icone === 'cadenas' || !p.icone ? 'impact' : 'trait', db: -26 }],
  D4: (p, d) => (p.objets || []).map((o, i) => ({ t: 6 + i * Math.round(cl((Math.min(d, 240) - 30) / (p.objets.length || 1), 8, 24)), son: 'page', db: -30 })),
  D5: (p) => [{ t: 0, son: 'page', db: -28 }, ...frappes(4, Math.min(60, (p.source || '').length + 10), 1.6, -30, 4), { t: 34, son: 'surligneur', db: -25 }],
  D6: (p) => [{ t: 2, son: 'trait', db: -28 }, ...(p.pts || []).map((q, i) => ({ t: 22 + i * 8 + (p.nzones || 0) * 6, son: 'feutre-court', db: -30 }))],
  photo: (p) => (p.c2 ? [{ t: 0, son: 'page', db: -27 }] : []).concat(p.c4 ? [{ t: 8, son: 'onde', db: -24 }] : []),
  video: (p) => (p.c4 ? [{ t: 8, son: 'onde', db: -24 }] : []),
  chiffre: (p) => [{ t: 40, son: 'impact', db: -27 }],
  heure: (p) => [...frappes(0, (p.date || '').length, 1.6, -29, 3), { t: 14, son: 'tictac', db: -27 }],
  mot: (p) => [...frappes(0, (p.etiquette || '').length, 1.6, -29, 3), { t: 16, son: 'feutre', db: -28 }],
  frise: (p) => [{ t: 0, son: 'trait', db: -29 }, ...(p.evts || []).map((e, i) => ({ t: 12 + i * 12, son: 'feutre-court', db: -31 }))],
  C1: (p) => [{ t: 2, son: 'tampon', db: -26 }, ...frappes(10, (p.etiquette || '').length, 1.6, -29, 3)],
  C3: (p) => [{ t: 0, son: 'page', db: -27 }, ...frappes(8, (p.phrase || '').length, 1.6, -27, 2)],
  cta: (p) => [{ t: 4, son: 'tampon', db: -24 }],
  intro: (p) => [{ t: 0, son: 'page', db: -24 }, ...frappes(8, 26, 1.6, -26, 2), { t: 40, son: 'tampon', db: -22 }],
  fin: (p) => [...frappes(p.t1 || 6, 15, 1.6, -26, 2), ...frappes(p.t2 || 60, 38, 1.6, -26, 2), { t: (p.tl || 110) + 6, son: 'tampon', db: -22 }],
};
function cl(x, a = 0, b = 1) { return Math.min(b, Math.max(a, x)); }
// Touche collage (C1 à C4) portée par un plan : null si plan documentaire.
const COLLAGE = p => p.type === 'C1' ? 'C1' : p.type === 'C3' ? 'C3' : p.c2 ? 'C2' : p.c4 ? 'C4' : null;
const TYPES_LONG = ['D1', 'D2', 'D3', 'D4', 'D5', 'D6', 'photo', 'video', 'chiffre', 'heure', 'mot', 'frise', 'C1', 'C3', 'intro', 'fin'];
const TYPES_SHORT = ['D3', 'D4', 'D5', 'D6', 'photo', 'video', 'chiffre', 'heure', 'mot', 'C1', 'C3', 'cta'];
if (typeof module !== 'undefined' && module.exports) { module.exports = { SONS, COLLAGE, ICONES, TYPES_LONG, TYPES_SHORT }; return; }

// ——— Outils navigateur ———
const mk = (parent, tag, css = '', html = '', cls = '') => { const e = document.createElement(tag); if (cls) e.className = cls; if (css) e.style.cssText = css; if (html) e.innerHTML = html; parent.appendChild(e); return e; };
const esc = s => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const svgIn = (parent, Wd, Hd) => { parent.insertAdjacentHTML('beforeend', `<svg class="c" width="${Wd}" height="${Hd}" viewBox="0 0 ${Wd} ${Hd}" fill="none" style="overflow:visible;width:${Wd}px;height:${Hd}px"></svg>`); return parent.lastElementChild; };
const ico = (nom, x, y, size, col, sw = 3, cls = '') => `<path class="${cls}" d="${ICONES[nom] || ICONES.document}" transform="translate(${x} ${y}) scale(${size / 100})" stroke="${col}" stroke-width="${sw}" vector-effect="non-scaling-stroke" stroke-linecap="round" stroke-linejoin="round"/>`;
function fit(el, maxW, s0, min) { let s = s0; el.style.fontSize = s + 'px'; while (el.offsetWidth > maxW && s > min) { s -= 2; el.style.fontSize = s + 'px'; } return s; }
function theme(C, force) { const f = force || C.fond; return f === 'noir' ? { cls: 'noir', ink: CLA, sub: GRC, bg: NOI } : { cls: 'papier fibre', ink: INK, sub: GRI, bg: PAP }; }
function legende(cam, C, nom, date, x, y, th) {
  if (!nom && !date) return null;
  const V = C.V, box = mk(cam, 'div', `position:absolute;left:${x}px;top:${y}px;background:${PAP};color:${INK};padding:${V ? '14px 22px' : '10px 18px'};box-shadow:0 2px 0 rgba(0,0,0,.25)`);
  if (nom) mk(box, 'div', `font:700 ${V ? 42 : 30}px Archivo;letter-spacing:-.5px;white-space:nowrap`, esc(nom));
  if (date) mk(box, 'div', `font:400 ${V ? 40 : 24}px 'Courier Prime';color:${GRI};white-space:nowrap;margin-top:2px`, esc(date));
  return box;
}
function anneaux(cam, C, x, y) {   // C4 : cercles rouges concentriques
  const s = svgIn(cam, C.W, C.H);
  s.innerHTML = [0, 1, 2].map(i => `<circle class="c4" cx="${x}" cy="${y}" r="10" stroke="${ROU}" stroke-width="5"/>`).join('');
  return [...s.querySelectorAll('.c4')];
}
function anneauxRender(rs, t, t0 = 8) { rs.forEach((c, i) => { const k = P(t, t0 + i * 7, 26); c.setAttribute('r', 14 + 190 * E.out(k)); c.style.opacity = k > 0 && k < 1 ? (1 - k) * .95 : 0; }); }
function reco(sh) { mk(sh, 'div', '', 'RECONSTITUTION', 'etiquette-reco'); }
function img(parent, src, css) { const i = mk(parent, 'img', css); i.src = src; i.decoding = 'sync'; return i; }

// ——— Les gabarits : build(p, cam, C, sh) -> état ; render(t, d, p, s, C) avec t = image locale au plan ———
const G = {};

// D1 — ouverture de chapitre
G.D1 = {
  fond: (p, C) => C.fond,
  build(p, cam, C) {
    const th = theme(C), s = {};
    s.hd = mk(cam, 'div', `position:absolute;left:300px;top:292px;font-size:27px;letter-spacing:3px;white-space:nowrap;color:${th.ink}`, 'MINUTES 13 — DOSSIER N° 13 — PIÈCE À CONVICTION', 'mono');
    s.bar = mk(cam, 'div', `position:absolute;left:300px;top:340px;height:40px;background:${th.ink};color:${th.bg};font-size:22px;letter-spacing:3px;padding:7px 16px;white-space:nowrap;transform-origin:0 50%`, `ÉPISODE ${String(C.ep.n).padStart(2, '0')} &nbsp;│&nbsp; ${esc(C.ep.rubrique || '').toUpperCase()}`, 'mono');
    s.ch = mk(cam, 'div', `position:absolute;left:288px;top:384px;font-size:172px;font-weight:700;letter-spacing:-6px;line-height:1;white-space:nowrap;color:${th.ink}`, `Chapitre <span>${p.n}</span>`);
    s.ti = mk(cam, 'div', `position:absolute;left:296px;top:584px;font-weight:300;letter-spacing:-4px;line-height:1.05;white-space:nowrap;color:${th.ink}`, esc(p.titre));
    fit(s.ti, C.W - 300 - 160, 124, 72);
    const dg = s.ch.firstElementChild, X0 = s.ch.offsetLeft + dg.offsetLeft + dg.offsetWidth + 8, Y0 = s.ch.offsetTop + 40;
    s.cx = Math.min(X0 + 270, C.W - 260); s.cy = Y0 - 10; const R = 52, cx = s.cx, cy = s.cy;
    const sv = svgIn(cam, C.W, C.H);
    sv.innerHTML = `<path class="ln" d="M${X0} ${Y0}C${X0 + 60} ${Y0 - 6} ${cx - R - 70} ${cy} ${cx - R - 8} ${cy}" stroke="${th.ink}" stroke-width="2"/>`
      + stopwatchSVG('sw' + p.n, cx, cy, R).replaceAll('#111', th.ink)
      + `<path class="ar" d="M${cx + 74} ${cy + 196}q-6 -54 -44 -100" stroke="${th.ink}" stroke-width="3" stroke-linecap="round"/>`
      + `<path class="ah" d="M${cx + 14} ${cy + 112}l15 -18l9 22" stroke="${th.ink}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>`;
    s.ln = sv.querySelector('.ln'); s.ar = sv.querySelector('.ar'); s.ah = sv.querySelector('.ah');
    s.note = mk(cam, 'div', `left:${cx + 20}px;top:${cy + 200}px;font-size:84px;white-space:nowrap;color:${th.ink}`, esc(p.note || ''), 'hand');
    return s;
  },
  render(t, d, p, s) {
    push(s.cam, t, 0, d, { amt: .07, ox: 820, oy: 520 });
    typeCursor(s.hd, t, 0);
    s.bar.style.transform = `scaleX(${E.expo(P(t, 3, 10))})`;
    enter(s.ch, t, 12, { dy: 26 });
    s.ti.style.clipPath = `inset(-10% ${100 - 100 * E.out(P(t, 27, 8))}% -10% 0)`;
    draw(s.ln, E.io(P(t, 30, 9)));
    stopwatch('sw' + p.n, t, 37, s.cx, s.cy);
    draw(s.ar, E.out(P(t, 54, 7))); draw(s.ah, P(t, 60, 3));
    writeHand(s.note, t, 60, 2.4);
  },
};

// D2 — schéma du plan sur fond noir quadrillé : titre flou -> net, blocs tramés 01 à 04 reliés, icône au-dessus
G.D2 = {
  fond: () => 'noir',
  build(p, cam, C) {
    const s = {}, V = C.V, bl = (p.blocs || []).slice(0, 4), n = bl.length;
    s.ti = mk(cam, 'div', `position:absolute;left:0;width:${C.W}px;top:${V ? 260 : 150}px;text-align:center;font:700 ${V ? 64 : 62}px Archivo;letter-spacing:-1.5px;color:${CLA}`, esc(p.titre || ''));
    const bw = V ? 520 : (n <= 3 ? 360 : 300), bh = V ? 190 : 200, gap = V ? 150 : (n <= 3 ? 150 : 110);
    const tot = V ? n * bh + (n - 1) * gap : n * bw + (n - 1) * gap;
    const x0 = V ? (C.W - bw) / 2 + 60 : (C.W - tot) / 2, y0 = V ? (C.H - tot) / 2 + 160 : 470;
    s.bl = []; const sv = svgIn(cam, C.W, C.H); let h = '';
    bl.forEach((b, i) => {
      const x = V ? x0 : x0 + i * (bw + gap), y = V ? y0 + i * (bh + gap) : y0;
      const box = mk(cam, 'div', `position:absolute;left:${x}px;top:${y}px;width:${bw}px;height:${bh}px;border:1.5px dashed ${CLA}`, '', 'trame');
      mk(box, 'div', `position:absolute;left:-2px;top:-2px;background:${NOI};color:${CLA};font:700 ${V ? 40 : 28}px 'Courier Prime';padding:2px 10px`, String(i + 1).padStart(2, '0'));
      const lab = mk(cam, 'div', `position:absolute;left:${V ? x - 40 : x - 30}px;width:${bw + (V ? 80 : 60)}px;top:${y + bh + (V ? 14 : 22)}px;text-align:center;font:700 ${V ? 44 : 34}px Archivo;color:${CLA};line-height:1.1`, esc(b.t) + (b.s ? `<div style="font:300 ${V ? 40 : 26}px Archivo;color:${GRC};margin-top:6px">${esc(b.s)}</div>` : ''));
      const isz = V ? 110 : 96, ix = V ? x - isz - 40 : x + bw / 2 - isz / 2, iy = V ? y + bh / 2 - isz / 2 : y - isz - 26;
      h += ico(b.i, ix, iy, isz, CLA, 3, 'ic' + i);
      if (i > 0) h += V ? `<path class="lk${i}" d="M${x + bw / 2} ${y - gap + 8 + (V ? 60 : 0)}V${y - 8}" stroke="${CLA}" stroke-width="1.5"/>`
        : `<path class="lk${i}" d="M${x - gap + 8} ${y + bh / 2}H${x - 8}" stroke="${CLA}" stroke-width="1.5"/>`;
      s.bl.push({ box, lab, cx: x + bw / 2, cy: y + bh / 2 });
    });
    sv.innerHTML = h; s.sv = sv; s.n = n;
    s.step = cl((Math.min(p._d, 300) - 40) / Math.max(n, 1), 10, 30);
    return s;
  },
  render(t, d, p, s) {
    push(s.cam, t, 0, d, { amt: .06 });
    const k = E.out(P(t, 0, 10)); s.ti.style.filter = k < 1 ? `blur(${(1 - k) * 16}px)` : 'none'; s.ti.style.opacity = cl(k * 2);
    s.bl.forEach((b, i) => {
      const t0 = 12 + i * s.step;
      enter(b.box, t, t0, { dy: 18 }); enter(b.lab, t, t0 + 3, { dy: 10 });
      const ic = s.sv.querySelector('.ic' + i); draw(ic, E.out(P(t, t0 + 2, 10)));
      const lk = s.sv.querySelector('.lk' + i); if (lk) draw(lk, E.io(P(t, t0 - 6, 7)));
    });
  },
};

// D3 — raccord : bascule de mise au point en 4 images, puis un seul geste
G.D3 = {
  fond: () => 'noir',
  build(p, cam, C) {
    const s = {}, nom = p.icone || 'cadenas', sz = C.V ? 360 : 300, cx = C.W / 2, cy = C.H / 2 - (p.legende ? 40 : 0);
    s.bg = mk(cam, 'div', `position:absolute;inset:0`);
    [[-.3, -.18], [.28, .22], [-.22, .3], [.33, -.25]].forEach(([dx, dy], i) => mk(s.bg, 'div', `position:absolute;left:${cx + dx * C.W - 150}px;top:${cy + dy * C.H - 90}px;width:300px;height:180px;border:1.5px dashed ${CLA};opacity:.5`, '', 'trame'));
    const sv = svgIn(cam, C.W, C.H); s.sv = sv; s.cx = cx; s.cy = cy; s.sz = sz;
    sv.innerHTML = `<g class="g">${ico(nom, cx - sz / 2, cy - sz / 2, sz, CLA, 5)}${nom === 'cadenas' ? `<g class="an">${ico('anse', cx - sz / 2, cy - sz / 2, sz, CLA, 5)}</g>` : ''}</g>`;
    s.g = sv.querySelector('.g'); s.an = sv.querySelector('.an');
    if (p.legende) s.lg = mk(cam, 'div', `position:absolute;left:0;width:${C.W}px;top:${cy + sz / 2 + 40}px;text-align:center;font:300 ${C.V ? 52 : 44}px Archivo;color:${CLA}`, esc(p.legende));
    return s;
  },
  render(t, d, p, s) {
    push(s.cam, t, 0, d, { amt: .05, ox: s.cx, oy: s.cy });
    const k = E.io(P(t, 2, 4));            // bascule de mise au point : le fond part dans le flou, l'objet devient net
    s.bg.style.filter = `blur(${2 + 12 * k}px)`; s.bg.style.opacity = 1 - .55 * k;
    s.sv.style.filter = k < 1 ? `blur(${(1 - k) * 14}px)` : 'none';
    const top = s.cy - s.sz * .32;
    if (s.an) { s.an.style.transform = `translateY(${-s.sz * .12 * E.back(P(t, 12, 7))}px)`; }
    const u = t - (s.an ? 19 : 12), sw = u > 0 ? 9 * Math.sin(u * .33) * Math.exp(-u / 16) : 0;   // se balance puis s'immobilise
    s.g.style.transformOrigin = `${s.cx}px ${top}px`; s.g.style.transform = `rotate(${sw}deg)`;
    if (s.lg) enter(s.lg, t, 14, { dy: 10 });
  },
};

// D4 — inventaire : objets détourés alignés sur papier quadrillé, légende sur deux lignes, panoramique latéral
G.D4 = {
  fond: () => 'quad',
  build(p, cam, C) {
    const s = {}, V = C.V, ob = (p.objets || []).slice(0, V ? 3 : 5), n = ob.length;
    const sw = V ? 760 : Math.min(400, 1560 / n), x0 = V ? (C.W - sw) / 2 : (C.W - sw * n) / 2, hImg = V ? 340 : (n > 3 ? 280 : 340);
    if (p.titre) s.hd = mk(cam, 'div', `position:absolute;left:${V ? 90 : 200}px;top:${V ? 150 : 140}px;font-size:${V ? 40 : 26}px;letter-spacing:3px;color:${INK}`, esc(p.titre.toUpperCase()), 'mono');
    s.it = ob.map((o, i) => {
      const x = V ? x0 : x0 + i * sw, y = V ? 330 + i * 500 : 300;
      const it = mk(cam, 'div', `position:absolute;left:${x}px;top:${y}px;width:${sw}px;text-align:center`);
      const vis = mk(it, 'div', `height:${hImg}px;display:flex;align-items:flex-end;justify-content:center`);
      if (o.img) img(vis, C.base + o.img, `max-width:${sw - 40}px;max-height:${hImg}px;filter:drop-shadow(0 10px 12px rgba(0,0,0,.28))`);
      else { const sv = svgIn(vis, sw - 40, hImg); sv.style.position = 'static'; sv.innerHTML = ico(o.icone, (sw - 40) / 2 - hImg * .4, hImg * .1, hImg * .8, INK, 4); }
      mk(it, 'div', `margin-top:22px;font:700 ${V ? 46 : 30}px Archivo;letter-spacing:-.5px;color:${INK};line-height:1.1`, esc(o.nom));
      if (o.date) mk(it, 'div', `margin-top:6px;font:400 ${V ? 40 : 24}px 'Courier Prime';color:${GRI}`, esc(o.date));
      return it;
    });
    s.step = cl((Math.min(p._d, 240) - 30) / Math.max(n, 1), 8, 24);
    if (p.c4) s.rings = anneaux(cam, C, p.c4.x * C.W / 100, p.c4.y * C.H / 100);
    return s;
  },
  render(t, d, p, s, C) {
    push(s.cam, t, 0, d, C.V ? { amt: .05, dy: -60 } : { amt: .04, dx: -140 });
    if (s.hd) typeCursor(s.hd, t, 0);
    s.it.forEach((it, i) => enter(it, t, 6 + i * s.step, { dy: 22 }));
    if (s.rings) anneauxRender(s.rings, t, 8 + s.it.length * s.step);
  },
};

// D5 — document : flou -> net, très gros plan sur 3 lignes, surligneur noir qui balaie une expression en 0,9 s
G.D5 = {
  fond: () => 'papier',
  build(p, cam, C) {
    const s = {}, V = C.V, L = V ? 90 : 220, maxW = C.W - 2 * L;
    s.src = mk(cam, 'div', `position:absolute;left:${L}px;top:${V ? 560 : 300}px;font-size:${V ? 40 : 26}px;letter-spacing:2px;color:${GRI};white-space:nowrap`, esc(((p.resume ? 'Résumé — ' : 'Extrait — ') + (p.source || '')).toUpperCase()), 'mono');
    fit(s.src, maxW, V ? 40 : 26, V ? 40 : 22);
    const txt = mk(cam, 'div', `position:absolute;left:${L}px;top:${V ? 680 : 380}px;width:${maxW}px;font-family:'Courier Prime';font-weight:400;line-height:1.55;color:${INK}`);
    // mots, avec l'expression surlignée découpée en segments par ligne après mesure
    const cit = String(p.citation).replace(/\s+/g, ' ').trim(), i0 = p.surligne ? cit.toLowerCase().indexOf(String(p.surligne).toLowerCase()) : -1, i1 = i0 + String(p.surligne || '').length;
    let pos = 0; const mots = cit.split(' ').map(w => { const a = pos; pos += w.length + 1; return { w, h: i0 >= 0 && a < i1 && a + w.length > i0 }; });
    txt.innerHTML = mots.map(m => `<span class="w${m.h ? ' h' : ''}">${esc(m.w)}</span>`).join(' ');
    let fs = V ? 60 : 60; txt.style.fontSize = fs + 'px';
    const lignes = () => new Set([...txt.children].map(c => c.offsetTop)).size;
    while (lignes() > 3 && fs > (V ? 44 : 40)) { fs -= 2; txt.style.fontSize = fs + 'px'; }
    // un bandeau noir (avec le texte en blanc) par ligne touchée par l'expression
    const hs = [...txt.querySelectorAll('.h')], parL = {};
    hs.forEach(h => (parL[h.offsetTop] = parL[h.offsetTop] || []).push(h));
    s.bars = Object.values(parL).map(g => {
      const x0 = g[0].offsetLeft, x1 = g[g.length - 1].offsetLeft + g[g.length - 1].offsetWidth, y = g[0].offsetTop;
      const b = mk(txt, 'div', `position:absolute;left:${x0 - 10}px;top:${y + fs * .12}px;height:${fs * 1.3}px;width:${x1 - x0 + 20}px;background:${INK};color:${PAP};white-space:nowrap;padding-left:10px;line-height:${fs * 1.3}px`, g.map(h => h.textContent).join(' '));
      return b;
    });
    s.txt = txt; s.ox = L + maxW * .5; s.oy = (V ? 680 : 380) + fs * 1.5;
    if (p.reference) s.ref = mk(cam, 'div', `position:absolute;left:${L}px;top:${(V ? 680 : 380) + fs * 1.55 * lignes() + 40}px;font:300 ${V ? 40 : 28}px Archivo;color:${GRI}`, esc(p.reference));
    return s;
  },
  render(t, d, p, s) {
    const k = E.out(P(t, 0, 12));            // flou -> net, de loin
    s.cam.style.filter = k < 1 ? `blur(${(1 - k) * 12}px)` : 'none';
    const z = E.io(P(t, 10, 20)), dr = E.out(P(t, 30, Math.max(d - 30, 30) * 1.15));
    s.cam.style.transformOrigin = `${s.ox}px ${s.oy}px`;
    s.cam.style.transform = `scale(${.86 + .3 * z + .05 * dr})`;   // très gros plan sur les lignes, puis dérive lente
    typeCursor(s.src, t, 2);
    const n = s.bars.length || 1;
    s.bars.forEach((b, i) => { const q = P(t, 32 + i * 27 / n, 27 / n); b.style.clipPath = `inset(0 ${100 - 100 * q}% 0 0)`; });
    if (s.ref) enter(s.ref, t, 20, { dy: 8 });
  },
};

// D6 — carte au trait : frontières tracées en 0,3 s, zones remplies en noir par vagues, symboles un par un
G.D6 = {
  fond: () => 'quad',
  build(p, cam, C) {
    const s = {}, sv = svgIn(cam, C.W, C.H), V = C.V; let h = '';
    (p.geo || []).forEach((g, i) => { h += `<path class="pays${g.u >= 0 ? ' z' : ''}" data-u="${g.u}" d="${g.d}" stroke="${INK}" stroke-width="1.6" fill="${INK}" fill-opacity="0" stroke-linejoin="round"/>`; });
    if (p.trajet && (p.pts || []).length > 1) h += `<path class="route" d="M${p.pts.map(q => q.x + ' ' + q.y).join('L')}" stroke="${INK}" stroke-width="${V ? 6 : 4}" stroke-linecap="round" stroke-linejoin="round"/>`;
    (p.pts || []).forEach((q, i) => { h += `<g class="pt"><circle cx="${q.x}" cy="${q.y}" r="${V ? 26 : 20}" stroke="${q.rouge ? ROU : INK}" stroke-width="3" fill="none"/><circle cx="${q.x}" cy="${q.y}" r="${V ? 11 : 8}" fill="${q.rouge ? ROU : INK}"/></g>`; });
    sv.innerHTML = h; s.sv = sv;
    s.pays = [...sv.querySelectorAll('.pays')]; s.z = [...sv.querySelectorAll('.z')]; s.pt = [...sv.querySelectorAll('.pt')]; s.route = sv.querySelector('.route');
    s.nz = Math.max(0, ...s.z.map(z => +z.dataset.u + 1));
    s.lab = (p.pts || []).map(q => q.l ? mk(cam, 'div', `position:absolute;left:${q.x + (q.g ? -(V ? 40 : 30) : (V ? 40 : 30))}px;top:${q.y - (V ? 34 : 24)}px;transform:${q.g ? 'translateX(-100%)' : 'none'};background:${PAP};padding:2px 10px;font:700 ${V ? 44 : 32}px Archivo;color:${INK};white-space:nowrap;letter-spacing:-.5px`, esc(q.l)) : null);
    if (p.titre) s.hd = mk(cam, 'div', `position:absolute;left:${V ? 90 : 160}px;top:${V ? 150 : 110}px;font-size:${V ? 40 : 26}px;letter-spacing:3px;color:${INK};background:${PAP};padding:2px 8px`, esc(p.titre.toUpperCase()), 'mono');
    const pts = p.pts || []; s.ox = pts.length ? pts.reduce((a, q) => a + q.x, 0) / pts.length : C.W / 2; s.oy = pts.length ? pts.reduce((a, q) => a + q.y, 0) / pts.length : C.H / 2;
    if (p.c4 && pts.length) { const q = pts[pts.length - 1]; s.rings = anneaux(cam, C, q.x, q.y); }
    if (p.echelle) { s.ech = mk(cam, 'div', `position:absolute;left:${V ? 90 : 160}px;top:${C.H - (V ? 260 : 170)}px;font:400 ${V ? 40 : 24}px 'Courier Prime';color:${INK};background:${PAP};padding:4px 8px`);
      s.ech.innerHTML = `<div style="width:${p.echelle.px}px;height:10px;border:2px solid ${INK};border-top:0;margin-bottom:6px"></div>${p.echelle.km} km`; }
    return s;
  },
  render(t, d, p, s) {
    push(s.cam, t, 0, d, { amt: .08, ox: s.ox, oy: s.oy });
    if (s.hd) typeCursor(s.hd, t, 0);
    s.pays.forEach(e => draw(e, E.out(P(t, 2, 9))));
    s.z.forEach(e => e.setAttribute('fill-opacity', E.out(P(t, 12 + (+e.dataset.u) * 6, 6))));
    const tp = 22 + s.nz * 6;
    s.pt.forEach((g, i) => enter(g, t, tp + i * 8, { s: .6 }));
    s.lab.forEach((l, i) => l && enter(l, t, tp + i * 8 + 3, { dx: -10, keep: (p.pts[i] || {}).g ? 'translateX(-100%)' : '' }));
    if (s.ech) enter(s.ech, t, 10, { dy: 6 });
    if (s.route) draw(s.route, E.io(P(t, tp + 6, Math.max(12, s.pt.length * 8))));
    if (s.rings) anneauxRender(s.rings, t, tp + s.pt.length * 8 + 6);
  },
};

// Photo d'archive : plein cadre (poussée, recul ou panoramique), tirage sur papier, ou C2 (bord déchiré + ombre dure)
function cadrePhoto(p, cam, C, s, el) {
  const mise = p.c2 ? 'c2' : (p.mise || 'plein');
  if (mise === 'plein') { el.style.cssText = `position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:${p.cadrage ? p.cadrage.x + '% ' + p.cadrage.y + '%' : '50% 50%'}`; cam.appendChild(el); return; }
  const r = rng(p._i * 31 + 7), rot = ((r() - .5) * 3).toFixed(2), maxW = C.W * (C.V ? .86 : .72), maxH = C.H * (C.V ? .56 : .74);
  s.keep = `translate(-50%,-50%) rotate(${rot}deg)`;
  const wrap = mk(cam, 'div', `position:absolute;left:50%;top:${C.V ? 46 : 50}%;transform:${s.keep};filter:${mise === 'c2' ? 'drop-shadow(16px 18px 0 rgba(0,0,0,.88))' : 'drop-shadow(0 12px 18px rgba(0,0,0,.35))'}`);
  const inner = mk(wrap, 'div', mise === 'c2' ? `clip-path:${torn(p._i * 13 + 5, 14)};background:${PAP};padding:0` : `background:#f4f4f1;padding:18px 18px 18px`);
  el.style.cssText = `display:block;max-width:${maxW}px;max-height:${maxH}px`; inner.appendChild(el); s.wrap = wrap;
}
function manque(cam, C, nom) { mk(cam, 'div', `position:absolute;inset:0;display:flex;align-items:center;justify-content:center;background:#2a2a29;color:${CLA};font:700 ${C.V ? 44 : 34}px 'Courier Prime';letter-spacing:2px;text-align:center;padding:80px`, 'MÉDIA À TROUVER<br>' + esc(nom)); }
G.photo = {
  fond: (p, C) => (p.c2 || p.mise === 'tirage') ? C.fond : 'noir',
  build(p, cam, C, sh) {
    const s = {}; if (p.manque) { manque(cam, C, p.img); return s; } s.img = document.createElement('img'); s.img.src = C.base + p.img; cadrePhoto(p, cam, C, s, s.img);
    s.lg = legende(cam, C, p.legende, p.date, C.V ? 70 : 120, C.V ? C.H - 420 : C.H - 230);
    if (p.c4) s.rings = anneaux(cam, C, p.c4.x * C.W / 100, p.c4.y * C.H / 100);
    if (p.reco) reco(sh);
    const r = rng(p._i * 17 + 3); s.mv = p.mouvement || ['avant', 'arriere', 'gauche', 'droite'][Math.floor(r() * 4)];
    return s;
  },
  render(t, d, p, s, C) {
    if (p.manque) { push(s.cam, t, 0, d, { amt: .05 }); return; }
    const ox = p.cadrage ? p.cadrage.x * C.W / 100 : C.W / 2, oy = p.cadrage ? p.cadrage.y * C.H / 100 : C.H / 2;
    const o = { avant: { amt: .09, ox, oy }, arriere: { amt: .09, dir: -1, ox, oy }, gauche: { amt: .12, dx: -110, ox, oy }, droite: { amt: .12, dx: 110, ox, oy } }[s.mv] || { amt: .08 };
    push(s.cam, t, 0, d, o);
    if (s.wrap) enter(s.wrap, t, 0, { dy: 30, keep: s.keep });
    if (s.lg) enter(s.lg, t, 10, { dx: -14 });
    if (s.rings) anneauxRender(s.rings, t);
  },
};
// Extrait vidéo : séquence JPG à 30 img/s, image choisie selon f (pas de balise video), léger mouvement de caméra
G.video = {
  fond: () => 'noir',
  build(p, cam, C, sh) {
    const s = {}; if (p.manque) { manque(cam, C, p.dossier); return s; }
    s.img = document.createElement('img'); s.img.src = C.base + p.dossier + '/0001.jpg'; cadrePhoto(p, cam, C, s, s.img);
    s.lg = legende(cam, C, p.legende, p.date, C.V ? 70 : 120, C.V ? C.H - 420 : C.H - 230);
    if (p.c4) s.rings = anneaux(cam, C, p.c4.x * C.W / 100, p.c4.y * C.H / 100);
    if (p.reco) reco(sh);
    return s;
  },
  render(t, d, p, s, C) {
    if (p.manque) { push(s.cam, t, 0, d, { amt: .05 }); return; }
    const n = p.n || 90, k = (p.debut || 0) + Math.min(n - 1 - (p.debut || 0), Math.max(0, Math.floor(t)));
    const src = C.base + p.dossier + '/' + String(k + 1).padStart(4, '0') + '.jpg';
    if (s.img.dataset.k !== String(k)) { s.img.dataset.k = k; s.img.src = src; }
    push(s.cam, t, 0, d, { amt: .06 });
    if (s.lg) enter(s.lg, t, 10, { dx: -14 });
    if (s.rings) anneauxRender(s.rings, t);
  },
};

// Chiffre : compteur qui freine, unité en maigre, légende ; petit soulignement rouge à l'arrivée
G.chiffre = {
  fond: (p, C) => C.fond,
  build(p, cam, C) {
    const th = theme(C), s = {}, V = C.V;
    s.box = mk(cam, 'div', `position:absolute;left:0;width:${C.W}px;top:${V ? 700 : 330}px;text-align:center;color:${th.ink}`);
    s.num = mk(s.box, 'div', `display:inline-block;font:700 ${V ? 190 : 230}px Archivo;letter-spacing:-8px;line-height:1;white-space:nowrap`);
    s.num.innerHTML = `${esc(p.prefixe || '')}<span>${esc(fmt(p.valeur, p.dec))}</span><span style="font-weight:300;font-size:.5em;letter-spacing:-2px">${p.unite ? ' ' + esc(p.unite) : ''}</span>`;
    fit(s.num, C.W - (V ? 120 : 300), V ? 190 : 230, V ? 90 : 120);
    s.v = s.num.children[0];
    s.lg = mk(s.box, 'div', `margin-top:${V ? 40 : 34}px;font:300 ${V ? 54 : 46}px Archivo;color:${th.sub};padding:0 ${V ? 80 : 300}px;line-height:1.2`, esc(p.legende || ''));
    const sv = svgIn(cam, C.W, C.H), y = s.box.offsetTop + s.num.offsetHeight + 6, x0 = (C.W - s.num.offsetWidth) / 2 + 20, x1 = x0 + s.num.offsetWidth * .55;
    sv.innerHTML = `<path class="u" d="M${x0} ${y}C${x0 + 120} ${y - 6} ${x1 - 120} ${y + 8} ${x1} ${y - 2}" stroke="${ROU}" stroke-width="6" stroke-linecap="round"/>`;
    s.u = sv.querySelector('.u');
    return s;
  },
  render(t, d, p, s) {
    push(s.cam, t, 0, d, { amt: .07, oy: 520 });
    const D = Math.min(40, Math.max(20, d * .45));
    s.v.textContent = fmt(counter(t, 2, D, p.de || 0, p.valeur, Math.min(15, D * .4)), p.dec);
    enter(s.num, t, 0, { dy: 16 });
    enter(s.lg, t, 10, { dy: 10 });
    draw(s.u, E.out(P(t, D + 2, 8)));
  },
};
function fmt(v, dec = 0) { return dec ? v.toFixed(dec).replace('.', ',').replace(/\B(?=(\d{3})+(?!\d))/g, ' ') : fr(v); }

// Heure : date tapée, heure en grand chiffre par chiffre, cadran de chronomètre
G.heure = {
  fond: (p, C) => C.fond,
  build(p, cam, C) {
    const th = theme(C), s = {}, V = C.V;
    s.dt = mk(cam, 'div', `position:absolute;left:${V ? 90 : 300}px;top:${V ? 560 : 300}px;font-size:${V ? 42 : 30}px;letter-spacing:3px;white-space:nowrap;color:${th.ink}`, esc((p.date || '').toUpperCase()), 'mono');
    s.h = mk(cam, 'div', `position:absolute;left:${V ? 80 : 284}px;top:${V ? 640 : 350}px;font:700 ${V ? 220 : 260}px Archivo;letter-spacing:-8px;line-height:1;white-space:nowrap;color:${th.ink}`);
    s.h.innerHTML = [...String(p.heure)].map(c => `<span style="display:inline-block;white-space:pre">${esc(c)}</span>`).join('');
    const cx = V ? C.W / 2 : s.h.offsetLeft + s.h.offsetWidth + 190, cy = V ? 1180 : s.h.offsetTop + s.h.offsetHeight / 2, R = V ? 110 : 96;
    const sv = svgIn(cam, C.W, C.H); sv.innerHTML = stopwatchSVG('hw' + p._i, cx, cy, R).replaceAll('#111', th.ink); s.cx = cx; s.cy = cy;
    if (p.lieu) s.lg = mk(cam, 'div', `position:absolute;left:${V ? 90 : 300}px;top:${V ? 1380 : s.h.offsetTop + s.h.offsetHeight + 40}px;font:300 ${V ? 54 : 46}px Archivo;color:${th.sub};white-space:nowrap`, esc(p.lieu));
    return s;
  },
  render(t, d, p, s) {
    push(s.cam, t, 0, d, { amt: .07, ox: s.cx, oy: s.cy });
    typeCursor(s.dt, t, 0);
    [...s.h.children].forEach((c, i) => enter(c, t, 6 + i * 3, { dy: 30 }));
    stopwatch('hw' + p._i, t, 10, s.cx, s.cy);
    if (s.lg) enter(s.lg, t, 18, { dy: 8 });
  },
};

// Mot clé (jamais une phrase de la voix) : étiquette tapée, terme en grasse, soulignement et annotation à la main
G.mot = {
  fond: (p, C) => C.fond,
  build(p, cam, C) {
    const th = theme(C), s = {}, V = C.V, L = V ? 90 : 300;
    if (p.etiquette) s.et = mk(cam, 'div', `position:absolute;left:${L}px;top:${V ? 700 : 360}px;font-size:${V ? 42 : 28}px;letter-spacing:3px;white-space:nowrap;color:${th.sub}`, esc(p.etiquette.toUpperCase()), 'mono');
    s.m = mk(cam, 'div', `position:absolute;left:${L - 10}px;top:${V ? 770 : 410}px;font-weight:700;letter-spacing:-5px;line-height:1;white-space:nowrap;color:${th.ink}`, esc(p.texte));
    fit(s.m, C.W - L - (V ? 90 : 260), V ? 150 : 190, 80);
    const y = s.m.offsetTop + s.m.offsetHeight + 14, x0 = L, x1 = L + s.m.offsetWidth;
    const sv = svgIn(cam, C.W, C.H);
    sv.innerHTML = `<path class="u" d="M${x0} ${y}C${x0 + 200} ${y - 10} ${x1 - 200} ${y + 12} ${x1} ${y}" stroke="${p.rouge ? ROU : th.ink}" stroke-width="${p.rouge ? 7 : 4}" stroke-linecap="round"/>`;
    s.u = sv.querySelector('.u');
    if (p.note) { s.n = mk(cam, 'div', `left:0;top:${y + 30}px;font-size:${V ? 80 : 76}px;white-space:nowrap;color:${th.ink}`, esc(p.note), 'hand'); s.n.style.left = Math.max(L, Math.min(V ? L : x1 - 240, C.W - (V ? 90 : 160) - s.n.offsetWidth)) + 'px'; }
    return s;
  },
  render(t, d, p, s) {
    push(s.cam, t, 0, d, { amt: .07, ox: 700, oy: 500 });
    if (s.et) typeCursor(s.et, t, 0);
    enter(s.m, t, 4, { dy: 24 });
    draw(s.u, E.out(P(t, 14, 9)));
    if (s.n) writeHand(s.n, t, 22, 2.4);
  },
};

// Frise chronologique : trait tracé, événements un par un, point rouge sur le dernier
G.frise = {
  fond: (p, C) => C.fond,
  build(p, cam, C) {
    const th = theme(C), s = {}, ev = (p.evts || []).slice(0, 5), n = ev.length, x0 = n > 3 ? 330 : 420, x1 = C.W - x0, y = 560;
    const sv = svgIn(cam, C.W, C.H); let h = `<path class="ax" d="M${x0 - 60} ${y}H${x1 + 60}" stroke="${th.ink}" stroke-width="2"/>`;
    const step = n > 1 ? (x1 - x0) / (n - 1) : 0;
    s.ev = ev.map((e, i) => {
      const x = n > 1 ? x0 + i * step : C.W / 2, last = i === n - 1;
      h += `<g class="tk"><path d="M${x} ${y - 16}V${y + 16}" stroke="${th.ink}" stroke-width="2"/><circle cx="${x}" cy="${y}" r="${last ? 11 : 8}" fill="${last ? ROU : th.ink}"/></g>`;
      const w = Math.min(380, step || 600);
      const a = mk(cam, 'div', `position:absolute;left:${x - w / 2}px;width:${w}px;top:${y - 110}px;text-align:center;font:700 44px Archivo;letter-spacing:-1px;color:${th.ink};white-space:nowrap`, esc(e.t));
      const b = mk(cam, 'div', `position:absolute;left:${x - w / 2 + 10}px;width:${w - 20}px;top:${y + 40}px;text-align:center;font:300 32px Archivo;line-height:1.2;color:${th.sub}`, esc(e.l || ''));
      return { a, b };
    });
    sv.innerHTML = h; s.ax = sv.querySelector('.ax'); s.tk = [...sv.querySelectorAll('.tk')];
    if (p.titre) s.hd = mk(cam, 'div', `position:absolute;left:${x0 - 60}px;top:250px;font-size:26px;letter-spacing:3px;color:${th.ink}`, esc(p.titre.toUpperCase()), 'mono');
    return s;
  },
  render(t, d, p, s) {
    push(s.cam, t, 0, d, { amt: .05, dx: -50 });
    if (s.hd) typeCursor(s.hd, t, 0);
    draw(s.ax, E.io(P(t, 0, 12)));
    const st = cl((Math.min(d, 200) - 24) / Math.max(s.ev.length, 1), 6, 14);
    s.ev.forEach((e, i) => { const t0 = 12 + i * st; enter(s.tk[i], t, t0, { s: .5 }); enter(e.a, t, t0 + 2, { dy: 12 }); enter(e.b, t, t0 + 5, { dy: 8 }); });
  },
};

// C1 — silhouette noire cernée de blanc (personnes sans image libre ou non condamnées)
const SIL = {
  buste: { w: 400, h: 470, d: 'M200 30c-54 0-88 42-88 100 0 42 18 76 46 94-74 18-132 64-144 154-4 30-6 58-6 92h384c0-34-2-62-6-92-12-90-70-136-144-154 28-18 46-52 46-94 0-58-34-100-88-100z' },
  debout: { w: 300, h: 720, d: 'M150 18a52 52 0 1 0 .1 0zM88 138h124c28 0 44 18 48 46l20 190c2 18-10 30-26 30-14 0-24-10-26-26l-14-128v392c0 22-16 36-34 36s-32-14-34-36l-4-196-4 196c-2 22-16 36-34 36s-34-14-34-36V250l-14 128c-2 16-12 26-26 26-16 0-28-12-26-30l20-190c4-28 20-46 48-46z' },
};
G.C1 = {
  fond: (p, C) => C.fond === 'noir' ? 'papier' : C.fond,
  build(p, cam, C) {
    const s = {}, V = C.V, sil = SIL[p.pose] || SIL.buste, n = cl(p.nombre || 1, 1, 4);
    const sc = (V ? 900 : 640) / sil.h / (n > 2 ? 1.25 : 1), w = sil.w * sc, h = sil.h * sc, gap = -w * .18, tot = n * w + (n - 1) * gap;
    const x0 = V ? (C.W - tot) / 2 : C.W * .36 - tot / 2, y0 = V ? 380 : C.H - h - 40;
    const sv = svgIn(cam, C.W, C.H); let g = '';
    for (let i = 0; i < n; i++) { const x = x0 + i * (w + gap), yy = y0 + (i % 2) * 18;
      g += `<g class="sil" transform="translate(${x} ${yy}) scale(${sc})"><path d="${sil.d}" fill="${INK}" stroke="${INK}" stroke-width="${30 / sc}" stroke-linejoin="round"/><path d="${sil.d}" fill="${INK}" stroke="${PAP}" stroke-width="${16 / sc}" stroke-linejoin="round"/><path d="${sil.d}" fill="${INK}"/></g>`; }
    sv.innerHTML = g; s.sil = [...sv.querySelectorAll('.sil')];
    const L = V ? 90 : C.W * .6;
    s.et = mk(cam, 'div', `position:absolute;left:${L}px;top:${V ? 1380 : 420}px;background:${INK};color:${PAP};font-size:${V ? 46 : 34}px;letter-spacing:3px;padding:6px 16px;white-space:nowrap`, esc((p.etiquette || 'Personne non identifiée').toUpperCase()), 'mono');
    if (p.statut) s.st = mk(cam, 'div', `position:absolute;left:${L}px;top:${V ? 1480 : 500}px;width:${V ? C.W - 180 : C.W * .32}px;font:300 ${V ? 50 : 40}px Archivo;line-height:1.2;color:${GRI}`, esc(p.statut));
    s.cx = x0 + tot / 2; s.cy = y0 + h * .3;
    return s;
  },
  render(t, d, p, s) {
    push(s.cam, t, 0, d, { amt: .06, ox: s.cx, oy: s.cy });
    s.sil.forEach((g, i) => { const k = E.out(P(t, i * 3, 10)); g.style.opacity = cl(k * 1.6); g.style.translate = `${(1 - k) * -50}px 0`; });
    typeCursor(s.et, t, 10);
    if (s.st) enter(s.st, t, 18, { dy: 8 });
  },
};

// C3 — phrase clé tapée sur une bande de papier rouge déchirée (une par chapitre au plus)
G.C3 = {
  fond: (p, C) => C.fond,
  build(p, cam, C) {
    const s = {}, V = C.V, fs = V ? 50 : 46;
    s.wrap = mk(cam, 'div', `position:absolute;left:50%;top:50%;transform:translate(-50%,-50%) rotate(-1.6deg);filter:drop-shadow(12px 14px 0 rgba(0,0,0,.85))`);
    s.strip = mk(s.wrap, 'div', `clip-path:${torn(p._i * 7 + 11, 16)};background:${ROU};padding:${V ? '34px 50px' : '28px 56px'};max-width:${V ? C.W - 120 : 1240}px`);
    s.t = mk(s.strip, 'div', `font-size:${fs}px;color:${INK};line-height:1.3;${V ? '' : 'white-space:nowrap'}`, esc(p.phrase), 'mono');
    s.t.style.minHeight = s.t.offsetHeight + 'px'; s.t.style.width = (s.t.offsetWidth + 2) + 'px';
    return s;
  },
  render(t, d, p, s) {
    push(s.cam, t, 0, d, { amt: .05 });
    enter(s.wrap, t, 0, { dy: -24, rot: -2, keep: 'translate(-50%,-50%) rotate(-1.6deg)' });
    typeCursor(s.t, t, 8);
  },
};

// Fin du Short : renvoi vers la chaîne (pièce estampillée, logo)
G.cta = {
  fond: () => 'papier',
  build(p, cam, C) {
    const s = {}; s.logo = logoEl(cam, C, C.W / 2, C.H * .42, C.V ? 640 : 520);
    s.tp = mk(cam, 'div', `position:absolute;left:0;width:${C.W}px;top:${C.H * .42 + (C.V ? 420 : 300)}px;text-align:center;font-size:${C.V ? 46 : 34}px;letter-spacing:4px;color:${INK}`, `DOSSIER N° ${String(C.ep.n).padStart(2, '0')} — VERSION LONGUE`, 'mono');
    return s;
  },
  render(t, d, p, s) { push(s.cam, t, 0, d, { amt: .06 }); enter(s.logo, t, 0, { dy: 30, keep: LOGO_T }); typeCursor(s.tp, t, 6); },
};

// Logo : marque/logo.png s'il existe, sinon logo typographique provisoire (signalé dans NOTES.md)
const LOGO_T = 'translate(-50%,-50%) rotate(-1.2deg)';
function logoEl(cam, C, cx, cy, w) {
  const box = mk(cam, 'div', `position:absolute;left:${cx}px;top:${cy}px;transform:translate(-50%,-50%) rotate(-1.2deg);background:#f4f4f1;padding:24px;box-shadow:0 14px 22px rgba(0,0,0,.3)`);
  if (C.logo) img(box, C.base + C.logo, `display:block;width:${w}px`);
  else {
    const t = mk(box, 'div', `width:${w}px;padding:${w * .08}px 0;text-align:center;color:${INK};border:3px solid ${INK}`);
    mk(t, 'div', `font:700 ${w * .17}px Archivo;letter-spacing:-${w * .006}px;line-height:1`, 'MINUTES 13');
    mk(t, 'div', `font:400 ${Math.max(22, w * .045)}px 'Courier Prime';letter-spacing:4px;margin-top:${w * .03}px;color:${GRI}`, 'TRUE CRIME — DOSSIERS');
  }
  return box;
}
G.intro = {
  fond: () => 'papier',
  build(p, cam, C) {
    const s = {}; s.logo = logoEl(cam, C, C.W / 2, C.H * .46, C.V ? 680 : 560);
    s.tp = mk(cam, 'div', `position:absolute;left:${C.W / 2 - 300}px;top:${C.H * .46 + 200}px;font-size:28px;letter-spacing:4px;color:${INK};white-space:nowrap`, `PIÈCE N° 0 — DOSSIER N° ${String(C.ep.n).padStart(2, '0')}`, 'mono');
    const sv = svgIn(cam, C.W, C.H), x = C.W / 2 - 250, y = C.H * .46 - 200;
    sv.innerHTML = `<path class="tr" d="M${x} ${y + 70}V${y - 10}a16 16 0 0 1 32 0v110a10 10 0 0 1-20 0V${y + 10}" stroke="${INK}" stroke-width="4" stroke-linecap="round"/>`;   // trombone
    s.tr = sv.querySelector('.tr');
    return s;
  },
  render(t, d, p, s) { push(s.cam, t, 0, d, { amt: .06 }); enter(s.logo, t, 0, { dy: 34, keep: LOGO_T }); draw(s.tr, E.out(P(t, 10, 10))); typeCursor(s.tp, t, 8); },
};
// Fin (6 s) : la phrase signature tapée sur papier au rythme de la voix, puis le logo
G.fin = {
  fond: () => 'papier',
  build(p, cam, C) {
    const s = {};
    s.p1 = mk(cam, 'div', `position:absolute;left:260px;top:400px;font-size:62px;color:${INK};white-space:nowrap`, 'Le crime paie…', 'mono');
    s.p2 = mk(cam, 'div', `position:absolute;left:260px;top:500px;font-size:62px;color:${INK};white-space:nowrap`, 'jusqu’au jour où il envoie la facture.', 'mono');
    fit(s.p2, C.W - 400, 62, 40); s.p1.style.fontSize = s.p2.style.fontSize;
    s.l2 = mk(cam, 'div', `position:absolute;inset:0;background:${PAP};display:none`, '', 'fibre');
    s.logo = logoEl(s.l2, C, C.W / 2, C.H * .48, 560);
    return s;
  },
  render(t, d, p, s) {
    const tl = p.tl || Math.max(60, d - 75), a = t < tl;
    s.l2.style.display = a ? 'none' : 'block';
    if (a) { push(s.cam, t, 0, tl, { amt: .05, ox: 700, oy: 480 }); typeCursor(s.p1, t, p.t1 || 4); typeCursor(s.p2, t, p.t2 || 50); s.cam.style.filter = (() => { const b = focusCut(t, 0, tl); return b > .05 ? `blur(${b}px)` : 'none'; })(); }
    else { s.cam.style.transform = 'none'; const b = focusCut(t, tl, d + 99); s.cam.style.filter = b > .05 ? `blur(${b}px)` : 'none'; enter(s.logo, t, tl + 2, { dy: 24, keep: LOGO_T }); s.logo.style.scale = 1 + .04 * E.out(P(t, tl, d - tl)); }
  },
};

// ——— Montage d'une scène ———
const FONDS = { papier: 'papier fibre', noir: 'noir', quad: 'quadp fibre' };
window.monter = function (S) {
  const C = { W: S.W, H: S.H, V: S.H > S.W, fond: S.fond || 'papier', ep: S.ep || {}, base: S.base || '../medias/', logo: S.logo || null };
  if (C.V) document.body.style.cssText = `width:${S.W}px;height:${S.H}px`;
  const plans = S.plans; let built = false;
  plans.forEach((p, i) => {
    p._i = (S.graine || 0) * 1000 + i; p._d = p.b - p.a;
    const g = G[p.type]; if (!g) throw new Error('Gabarit inconnu : ' + p.type);
    const f = g.fond(p, C), sh = mk(document.body, 'div', `width:${S.W}px;height:${S.H}px`, '', 'shot ' + (FONDS[f] || FONDS.papier));
    sh.id = 'p' + i; p._sh = sh;
    p._cadre = mk(sh, 'div', `position:absolute;inset:0`);
    p._cam = mk(p._cadre, 'div', `width:${S.W}px;height:${S.H}px`, '', 'c');
  });
  mk(document.body, 'div', '', '', '').id = 'vig';
  grain(.22);
  window.TOTAL = S.total;
  window.SHOTS = plans.map((p, i) => ['#p' + i, p.a, p.b]);
  function construire() {
    plans.forEach(p => {
      p._sh.style.display = 'block'; const s = G[p.type].build(p, p._cam, C, p._sh) || {}; s.cam = p._cam; p._s = s;
      // foyer du gros plan : centre de ce qui est posé dans le plan (textes, objets), sinon le centre de l'image
      let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9; const R0 = p._cam.getBoundingClientRect();
      p._cam.querySelectorAll('div,img,svg *').forEach(e => { const r = e.getBoundingClientRect(); if (!r.width || r.width > S.W * .9 || r.height > S.H * .9) return; x0 = Math.min(x0, r.left - R0.left); y0 = Math.min(y0, r.top - R0.top); x1 = Math.max(x1, r.right - R0.left); y1 = Math.max(y1, r.bottom - R0.top); });
      p._foyer = x1 > x0 ? [(x0 + x1) / 2, (y0 + y1) / 2] : [S.W / 2, S.H / 2];
      // boîte des textes (légendes, titres, étiquettes) : le gros plan du Short ne doit pas les pousser hors du cadre
      let t0 = 1e9, u0 = 1e9, t1 = -1e9, u1 = -1e9;
      p._cam.querySelectorAll('div,span,text').forEach(e => { if (e.classList.contains('curseur') || ![...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) return; const r = e.getBoundingClientRect(); if (!r.width) return; t0 = Math.min(t0, r.left - R0.left); u0 = Math.min(u0, r.top - R0.top); t1 = Math.max(t1, r.right - R0.left); u1 = Math.max(u1, r.bottom - R0.top); });
      p._textes = t1 > t0 ? [t0, u0, t1, u1] : null;
      p._sh.style.display = 'none';
    });
    built = true;
  }
  window.render = f => {
    if (!built) construire();
    const cur = shots(f, SHOTS); grainStep(f); if (!cur) return;
    const p = plans[+cur[0].slice(2)], t = f - p.a, d = p.b - p.a;
    G[p.type].render(t, d, p, p._s, C);
    // segments (plan long recoupé) : chaque segment a sa coupe focus et son cadrage (0 = plan large, 1+ = gros plan)
    const sg = (p.segs || [[p.a, p.b, 0]]).find(q => f >= q[0] && f < q[1]) || [p.a, p.b, 0];
    if (p.type !== 'fin') applyFocusCut(p._cadre, f, sg[0], sg[1]);
    if (sg[2] > 0) {   // gros plan : autour du foyer, légèrement décalé à chaque recoupe ; plus serré sur une photo
      const r = rng(p._i * 101 + sg[2]), ph = p.type === 'photo' || p.type === 'video', z = ph ? 1.26 + .06 * ((sg[2] - 1) % 3) : 1.14 + .04 * ((sg[2] - 1) % 2);
      let fx = ph ? (25 + r() * 50) * S.W / 100 : p._foyer[0] + (r() - .5) * S.W * .06, fy = ph ? (28 + r() * 44) * S.H / 100 : p._foyer[1] + (r() - .5) * S.H * .06, zz = z;
      if (C.V && p._textes) {   // Short : rien à moins de 40 px du bord (section 4.I), textes compris pendant le gros plan
        const M = 110, [a0, b0, a1, b1] = p._textes;   // 40 px + la poussée de caméra du plan (jusqu’'à 60-70 px)
        const zmax = (cx, cy) => Math.min(a0 < cx ? (cx - M) / (cx - a0) : 9, a1 > cx ? (S.W - M - cx) / (a1 - cx) : 9,
                                          b0 < cy ? (cy - M) / (cy - b0) : 9, b1 > cy ? (S.H - M - cy) / (b1 - cy) : 9);
        if (zmax(fx, fy) < zz) { fx = (a0 + a1) / 2; fy = (b0 + b1) / 2; }   // recentrer sur les textes avant de réduire le zoom
        zz = Math.max(1, Math.min(zz, zmax(fx, fy)));
      }
      p._cadre.style.transformOrigin = `${fx}px ${fy}px`; p._cadre.style.transform = `scale(${zz})`;
    }
    else p._cadre.style.transform = 'none';
    const imgs = [...p._sh.querySelectorAll('img')].filter(i => !i.complete || !i.naturalWidth);
    if (imgs.length) return Promise.all(imgs.map(i => i.decode().catch(() => 0)));
  };
};
})();
