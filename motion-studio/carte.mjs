// Motion Studio — projection d'une carte D6 pour outils/scenes.mjs (même données que geo.mjs).
//   projeter({ centre:[lon,lat], zoom, pays:[noms anglais Natural Earth], points:[{lon,lat,l}], W, H })
//   -> { geo:[{d,u}], pts:[{x,y,l,…}], introuvables:[…] }   (u = rang dans pays, -1 sinon)
import { readFileSync } from 'node:fs';
import { feature } from 'topojson-client';
import { geoMercator, geoPath } from 'd3-geo';
let monde = null;
export function projeter({ centre = [2, 46], zoom = 1650, pays = [], points = [], W = 1920, H = 1080 }) {
  if (!monde) { const w = JSON.parse(readFileSync(new URL('./node_modules/world-atlas/countries-50m.json', import.meta.url))); monde = feature(w, w.objects.countries).features; }
  const proj = geoMercator().center(centre).scale(zoom).translate([W / 2, H / 2]), path = geoPath(proj), geo = [];
  for (const f of monde) {
    const b = path.bounds(f); if (!isFinite(b[0][0]) || b[1][0] < -200 || b[0][0] > W + 200 || b[1][1] < -200 || b[0][1] > H + 200) continue;
    const d = path(f); if (!d) continue;
    geo.push({ n: f.properties.name, u: pays.indexOf(f.properties.name), d: d.replace(/(\.\d)\d+/g, '$1') });
  }
  const pts = points.map(q => { const [x, y] = proj([q.lon, q.lat]); return { ...q, x: Math.round(x), y: Math.round(y) }; });
  // échelle : longueur d'un nombre rond de kilomètres, entre 120 et 320 px, au centre de la carte
  const [x0, y0] = proj(centre), lat = centre[1] * Math.PI / 180, kmpx = 6371 * (Math.PI / 180) / (proj([centre[0] + 1, centre[1]])[0] - x0) * Math.cos(lat);
  const km = [1, 2, 5, 10, 20, 50, 100, 200, 500, 1000].find(k => k / kmpx >= 120) || 1000, echelle = { km, px: Math.round(km / kmpx) };
  return { geo: geo.map(({ d, u }) => ({ d, u })), pts, echelle, introuvables: pays.filter(n => !geo.some(g => g.n === n)) };
}
