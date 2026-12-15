#!/usr/bin/env node
// Motion Studio — veille et références via What Ships (whatships.com), annuaire de vidéos de lancement publiées sur X.
// Lecture seule, sans compte. À utiliser quand le connecteur MCP « whatships » n'est pas branché ; sinon appelle ses outils directement.
//   node veille.mjs videos "fintech" [--categorie ai] [--limite 10]     références pour un sujet
//   node veille.mjs video <slug>                                        fiche complète d'une vidéo
//   node veille.mjs stats [--categorie motion]                          durées et audiences des 50 dernières vidéos
//   node veille.mjs outils [--categorie skills|motion|editor|mockup|ai|resources] ["mot"]
//   node veille.mjs studios [--type studio|person] ["mot"]
// Catégories de vidéos : all, ai, developer-tools, design, motion, productivity, consumer, hardware, other.
const URL_MCP = 'https://whatships.com/mcp/';
const [cmd, ...rest] = process.argv.slice(2);
const opt = (k, d) => { const i = rest.indexOf('--' + k); return i < 0 ? d : rest[i + 1]; };
const free = rest.filter((a, i) => !a.startsWith('--') && !(rest[i - 1] || '').startsWith('--'))[0] || '';
async function call(name, args) {
  let r;
  try {
    r = await fetch(URL_MCP, { method: 'POST', headers: { 'Content-Type': 'application/json', Accept: 'application/json, text/event-stream' }, body: JSON.stringify({ jsonrpc: '2.0', id: 1, method: 'tools/call', params: { name, arguments: args } }) });
  } catch (e) { console.error('What Ships est injoignable (' + (e.cause?.code || e.message) + '). Continue sans : la veille est une aide, pas une étape obligatoire.'); process.exit(2); }
  const txt = await r.text(), json = JSON.parse(txt.startsWith('{') ? txt : txt.split('\n').find(l => l.startsWith('data:')).slice(5));
  if (json.error) { console.error('Erreur What Ships : ' + json.error.message); process.exit(2); }
  return json.result.structuredContent || {};
}
const cite = v => `   fiche : ${v.url}\n   post d'origine : ${v.tweetUrl}`;
const med = a => { const s = [...a].sort((x, y) => x - y); return s.length ? s[Math.floor(s.length / 2)] : 0; };
if (cmd === 'videos') {
  const d = await call('search_videos', { query: free, category: opt('categorie', 'all'), limit: Number(opt('limite', 10)) });
  console.log(`${d.totalMatched} vidéos trouvées, ${d.returned} affichées :\n`);
  for (const v of d.videos) console.log(`• ${v.title} — ${v.company} · ${v.categoryLabel} · ${v.publishedDate} · ${v.duration} · ${v.viewsFormatted} vues\n   ${v.description}\n   slug : ${v.slug}\n${cite(v)}\n`);
} else if (cmd === 'video') {
  const { video: v } = await call('get_video', { slug: free }); console.log(JSON.stringify(v, null, 1));
} else if (cmd === 'stats') {
  const cat = opt('categorie', 'all'), d = await call('search_videos', { query: free, category: cat, limit: 50 });
  const dur = d.videos.map(v => v.durationSeconds).filter(Boolean), q = p => [...dur].sort((a, b) => a - b)[Math.floor(dur.length * p)];
  console.log(`Catégorie « ${cat} » : ${d.totalMatched} vidéos au total, statistiques sur les ${d.returned} plus récentes.`);
  console.log(`Durée : médiane ${med(dur)} s · la moitié des vidéos entre ${q(.25)} s et ${q(.75)} s · de ${Math.min(...dur)} s à ${Math.max(...dur)} s`);
  console.log(`Moins de 30 s : ${dur.filter(x => x < 30).length} · 30 à 60 s : ${dur.filter(x => x >= 30 && x <= 60).length} · 60 à 120 s : ${dur.filter(x => x > 60 && x <= 120).length} · plus de 120 s : ${dur.filter(x => x > 120).length}`);
  console.log(`Vues (relevé ponctuel, pas un classement) : médiane ${med(d.videos.map(v => v.views || 0))}`);
  console.log('\nLes 5 plus vues de cet échantillon, à regarder comme références :');
  for (const v of [...d.videos].sort((a, b) => (b.views || 0) - (a.views || 0)).slice(0, 5)) console.log(`• ${v.title} — ${v.duration} · ${v.viewsFormatted} vues\n${cite(v)}`);
} else if (cmd === 'outils') {
  const d = await call('list_tools', { category: opt('categorie', 'all'), query: free });
  console.log(`${d.count} outils :\n`); for (const t of d.tools) console.log(`• ${t.name} (${t.categoryLabel}) — ${t.tagline}\n   ${t.description}\n   ${t.url}${t.install ? '\n   installation : ' + t.install : ''}\n`);
} else if (cmd === 'studios') {
  const d = await call('list_studios', { kind: opt('type', 'all'), query: free });
  console.log(`${d.count} studios et designers :\n`); for (const s of d.studios) console.log(`• ${s.name} (${s.kindLabel}) — ${s.tagline}\n   ${s.description}\n   ${s.url}\n`);
} else { console.error('Usage : node veille.mjs videos|video|stats|outils|studios  (voir l\'en-tête du fichier)'); process.exit(1); }
