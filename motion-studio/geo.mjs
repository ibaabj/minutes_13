#!/usr/bin/env node
// Motion Studio — fabrique une carte animable (contours de pays en SVG) pour n'importe quelle région.
//   node geo.mjs --centre 2,14 --zoom 1650 --pays "Benin,Togo,Niger" --out cartes/ma-carte.js
// Noms de pays en anglais (Natural Earth). La scène charge le fichier puis lit window.GEO : [{n, u, c:[x,y], d}]
//   n = nom, u = rang dans --pays (ou -1), c = centre à l'écran, d = tracé SVG pour un cadre 1920x1080.
import { readFileSync, writeFileSync } from 'node:fs';
import { feature } from 'topojson-client';
import { geoMercator, geoPath } from 'd3-geo';
const arg = (k, d) => { const i = process.argv.indexOf('--' + k); return i < 0 ? d : process.argv[i + 1]; };
const [lon, lat] = arg('centre', '2,14').split(',').map(Number), zoom = Number(arg('zoom', 1650)), list = arg('pays', '').split(',').map(s => s.trim()).filter(Boolean), out = arg('out', 'cartes/carte.js');
const w = JSON.parse(readFileSync(new URL('./node_modules/world-atlas/countries-50m.json', import.meta.url)));
const path = geoPath(geoMercator().center([lon, lat]).scale(zoom).translate([960, 560])), res = [];
for (const f of feature(w, w.objects.countries).features) {
  const b = path.bounds(f); if (b[1][0] < -300 || b[0][0] > 2300 || b[1][1] < -300 || b[0][1] > 1400) continue;
  const d = path(f); if (!d) continue;
  res.push({ n: f.properties.name, u: list.indexOf(f.properties.name), c: path.centroid(f).map(Math.round), d: d.replace(/(\.\d)\d+/g, '$1') });
}
writeFileSync(out, 'window.GEO=' + JSON.stringify(res));
const miss = list.filter(n => !res.some(r => r.n === n));
console.log(`${out} : ${res.length} pays visibles, ${res.filter(r => r.u >= 0).length} mis en avant` + (miss.length ? ` — introuvables : ${miss.join(', ')}` : ''));
