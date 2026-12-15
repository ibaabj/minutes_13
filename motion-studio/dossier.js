// Style 11 — Dossier Minutes 13. À charger après engine.js. Toutes les fonctions sont pures : même f, même image.

// Coupe « focus » : entrée flou -> net en 5 images, sortie net -> flou en 4 images. Renvoie le flou en px.
function focusCut(f, a, b, o = {}) {
  const { inn = 5, out = 4, max = 16 } = o;
  const kin = 1 - E.out(P(f, a, inn));            // 1 au premier plan, 0 après 5 images
  const kout = E.in(P(f, b - out, out));          // 0 puis 1 sur les 4 dernières images
  return max * Math.max(kin, kout);
}
function applyFocusCut(el, f, a, b, o) { const bl = focusCut(f, a, b, o); el.style.filter = bl > .05 ? `blur(${bl.toFixed(2)}px)` : 'none'; }

// Poussée lente documentaire : un seul geste, qui freine, sans accélération de sortie (M15). dir = +1 avant, -1 arrière.
function push(el, f, a, b, o = {}) {
  const { amt = .075, dir = 1, ox = W / 2, oy = H / 2, dx = 0, dy = 0 } = o;
  const t = E.out(P(f, a, (b - a) * 1.15));        // freine en douceur, ne s'arrête jamais avant la coupe
  const s = dir > 0 ? 1 + amt * t : 1 + amt * (1 - t);
  el.style.transformOrigin = `${ox}px ${oy}px`;
  el.style.transform = `translate(${dx * t}px,${dy * t}px) scale(${s})`;
}

// Machine à écrire avec curseur : 1,6 caractère par image ; curseur plein pendant la frappe, clignote ensuite (8 images).
function typeCursor(el, f, t0, cpf = 1.6) {
  if (el.dataset.full === undefined) el.dataset.full = el.textContent;
  const full = el.dataset.full, n = Math.floor(cl((f - t0) * cpf, 0, full.length)), done = n >= full.length;
  const vis = f >= t0 && (!done || Math.floor((f - t0 - full.length / cpf) / 8) % 2 === 0);
  el.innerHTML = full.slice(0, n).replace(/&/g, '&amp;').replace(/</g, '&lt;') + `<span class="curseur" style="opacity:${vis ? 1 : 0}"></span>`;
  el.style.visibility = f >= t0 ? 'visible' : 'hidden';
}

// Texte manuscrit écrit caractère par caractère (chaque glyphe balayé de gauche à droite en `per` images).
function prepHand(el) { if (el.dataset.ok) return; el.dataset.ok = 1; el.innerHTML = [...el.textContent].map(c => `<span style="display:inline-block;white-space:pre">${c}</span>`).join(''); }
function writeHand(el, f, t0, per = 3) {
  prepHand(el);
  [...el.children].forEach((s, i) => { const k = P(f, t0 + i * per, per * 1.2); s.style.clipPath = `inset(-20% ${100 - 100 * k}% -20% -5%)`; });
}

// Cadran de chronomètre (SVG) : cercle, 12 graduations, bouton, aiguille rouge. Renvoie le balisage.
function stopwatchSVG(id, cx, cy, r) {
  let ticks = '';
  for (let i = 0; i < 12; i++) { const a = i / 12 * 2 * Math.PI, r1 = r * (i % 3 ? .82 : .72), r2 = r * .93;
    ticks += `<path class="${id}-t" d="M${(cx + r1 * Math.sin(a)).toFixed(1)} ${(cy - r1 * Math.cos(a)).toFixed(1)}L${(cx + r2 * Math.sin(a)).toFixed(1)} ${(cy - r2 * Math.cos(a)).toFixed(1)}" stroke="#111" stroke-width="${i % 3 ? 2 : 3.2}"/>`; }
  return `<g id="${id}" fill="none">
   <path id="${id}-c" d="M${cx} ${cy - r}A${r} ${r} 0 1 1 ${cx - .01} ${cy - r}" stroke="#111" stroke-width="3.2"/>
   <path id="${id}-b" d="M${cx} ${cy - r}V${cy - r - 14}M${cx - 11} ${cy - r - 15}H${cx + 11}M${cx + r * .72} ${cy - r * .72}l9 -9" stroke="#111" stroke-width="3.2" stroke-linecap="round"/>
   ${ticks}
   <path id="${id}-n" d="M${cx} ${cy + r * .14}V${cy - r * .78}" stroke="#B3261E" stroke-width="3.4" stroke-linecap="round"/>
   <circle id="${id}-p" cx="${cx}" cy="${cy}" r="4.5" fill="#111"/></g>`;
}
// Tracé du cadran depuis t0 : cercle (12 img), bouton, graduations une par une, puis l'aiguille tourne (vie secondaire).
function stopwatch(id, f, t0, cx, cy) {
  draw($(`#${id}-c`), E.io(P(f, t0, 12)));
  draw($(`#${id}-b`), E.out(P(f, t0 + 8, 6)));
  $$(`.${id}-t`).forEach((t, i) => draw(t, P(f, t0 + 10 + i * .8, 3)));
  const n = $(`#${id}-n`), k = P(f, t0 + 18, 4);
  n.style.opacity = k; n.style.transformOrigin = `${cx}px ${cy}px`;
  n.style.transform = `rotate(${Math.max(0, f - t0 - 18) * 6}deg)`;       // 6° par image : un tour en 2 s
  $(`#${id}-p`).style.opacity = k;
}
