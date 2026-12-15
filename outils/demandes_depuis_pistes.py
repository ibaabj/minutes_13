#!/usr/bin/env python3
"""Crée ou complète episodes/NN/medias/demande.json à partir de recherche/medias-pistes.md :
- « prendre » : les lignes au verdict **OK** qui pointent vers un fichier Commons ou un item Internet Archive
  (la licence est relue à la source au moment de prendre) ;
- « chercher » : les requêtes d'images et d'extraits vidéo passées en argument (fichier JSON {épisode: {image: [...], video: [...]}}).
Les actualités filmées (newsreels) et journaux télévisés sont exclus d'office (section 6).
  python outils/demandes_depuis_pistes.py outils/requetes-medias.json
"""
import json, re, sys, unicodedata, urllib.parse
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
EXCLUS = re.compile(r'newsreel|actualit|universal|pathé|pathe|journal télévisé|JT\b|INA\b', re.I)
VIDEO = re.compile(r'\.(webm|ogv|ogg|mpg|mpeg|mp4)$', re.I)


def slug(s):
    s = unicodedata.normalize('NFD', s.lower()); s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')[:50]


def pistes(md):
    out = []
    for l in md.read_text(encoding='utf-8').splitlines():
        if not l.startswith('|'):
            continue
        cells = [c.strip() for c in l.strip().strip('|').split('|')]
        if not cells or not cells[-1].startswith('**OK') or EXCLUS.search(l):
            continue
        for u in re.findall(r'https://commons\.wikimedia\.org/wiki/File:[^\s|]+|https://archive\.org/details/[^\s|)/]+', l):
            if 'commons' in u:
                nom = urllib.parse.unquote(u.split('File:', 1)[1]).rstrip('.,;')
                while nom.endswith(')') and nom.count(')') > nom.count('('):
                    nom = nom[:-1].rstrip('.,;')
                video = bool(VIDEO.search(nom))
                out.append({'id': 'fichier:File:' + nom, 'nom': slug(Path(nom).stem),
                            'traitement': 'video' if video else 'photo', **({'debut': 2, 'duree': 5} if video else {})})
            else:
                ident = u.rsplit('/', 1)[1]
                out.append({'id': 'archive:' + ident, 'nom': slug(ident), 'traitement': 'auto', 'debut': 10, 'duree': 5})
            break   # une piste par ligne
    vus, uniques = set(), []
    for p in out:
        if p['nom'] not in vus:
            vus.add(p['nom']); uniques.append(p)
    return uniques


def main():
    req = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
    for ep, q in req.items():
        d = RACINE / 'episodes' / ep
        f = d / 'medias' / 'demande.json'; f.parent.mkdir(parents=True, exist_ok=True)
        dem = json.loads(f.read_text(encoding='utf-8')) if f.exists() else {'chercher': [], 'prendre': []}
        deja = {(r['q'], r.get('type', 'image')) for r in dem['chercher']}
        for typ, sources, n in (('image', 'commons,openverse,loc', 10), ('video', 'commons,archive', 8)):
            for x in q.get(typ, []):
                if (x, typ) not in deja:
                    dem['chercher'].append({'q': x, 'sources': sources, 'type': typ, 'n': n})
        noms = {p['nom'] for p in dem['prendre']}
        md = d / 'recherche' / 'medias-pistes.md'
        for p in (pistes(md) if md.exists() else []):
            if p['nom'] not in noms:
                dem['prendre'].append(p)
        f.write_text(json.dumps(dem, ensure_ascii=False, indent=1), encoding='utf-8')
        print(f"{ep} : {len(dem['chercher'])} recherches, {len(dem['prendre'])} prises")


if __name__ == '__main__':
    main()
