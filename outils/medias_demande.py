#!/usr/bin/env python3
"""Minutes 13 — collecte des médias pilotée par fichier (exécutée sur GitHub Actions : Commons et Openverse
refusent les requêtes depuis l'environnement cloud de Claude).

  python outils/medias_demande.py episodes/01-louvre

Lit episodes/NN/medias/demande.json :
  {"chercher": [{"q": "Galerie d'Apollon", "sources": "commons,openverse,loc", "type": "image", "n": 12}, …],
   "prendre":  [{"id": "commons:145443910", "nom": "galerie-apollon", "traitement": "photo"},
                {"id": "commons:142544063", "nom": "diademe-saphirs", "traitement": "objet"},
                {"id": "archive:xyz", "nom": "quai-1960", "traitement": "video", "debut": 12, "duree": 4}, …]}
traitement : photo (N&B, grain, vignettage), objet (détourage rembg, pour D4), video (extrait 2 à 6 s), aucun.
Fait ce qui n'a pas encore été fait (suivi dans medias/demande-fait.json) :
  - chaque recherche réussie -> candidats.json + une planche d'aperçus medias/candidats/<requête>.jpg (id, licence, taille) ;
    une recherche refusée (limite de débit) n'est pas marquée faite : elle sera retentée au prochain passage ;
  - chaque prise -> original + crédit (collecte.py), puis version traitée (traitement.py).
"""
import os, json, re, subprocess, sys, time, unicodedata, io
from pathlib import Path

OUTILS = Path(__file__).resolve().parent
sys.path.insert(0, str(OUTILS))
import collecte  # noqa: E402


def slug(s):
    s = unicodedata.normalize('NFD', s.lower()); s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')[:60]


def apercu(c):
    """URL d'aperçu en largeur standard. Les vignettes d'Openverse (api.openverse.org/…/thumb/) échouent souvent :
    on repasse par l'original sur Wikimedia ou Flickr quand on le connaît."""
    m = c.get('url_media') or ''
    w = re.match(r'https://upload\.wikimedia\.org/wikipedia/commons/([0-9a-f])/([0-9a-f]{2})/([^/]+)$', m)
    if w and not m.lower().endswith(('.tif', '.tiff', '.webm', '.ogv', '.pdf', '.djvu')):
        a, b, nom = w.groups()
        return f'https://upload.wikimedia.org/wikipedia/commons/thumb/{a}/{b}/{nom}/330px-{nom}'
    if 'staticflickr.com' in m:
        return re.sub(r'(_[a-z])?\.(jpg|png)$', r'_n.\2', m)
    url = c.get('url_apercu') or m
    return re.sub(r'/\d+px-', '/330px-', url)   # largeur standard de Wikimedia


def planche(ep, q, cands):
    from PIL import Image, ImageDraw, ImageFont
    cands = [c for c in cands if c['accepte']][:16]
    if not cands:
        return None
    W, H, L, cols = 360, 270, 64, 4
    rows = (len(cands) + cols - 1) // cols
    P = Image.new('RGB', (cols * W, rows * (H + L)), (240, 240, 236)); d = ImageDraw.Draw(P)
    try:
        font = ImageFont.load_default(size=15)
    except TypeError:
        font = ImageFont.load_default()
    for i, c in enumerate(cands):
        x, y = (i % cols) * W, (i // cols) * (H + L)
        # plusieurs adresses possibles (vignette reconstruite, vignette de l'API), avec nouvelles tentatives sur 429
        urls = [u for u in dict.fromkeys([apercu(c), re.sub(r'/\d+px-', '/330px-', c.get('url_apercu') or '')]) if u]
        err = 'aucune URL'
        for url in urls:
            try:
                time.sleep(1.2)
                im = Image.open(io.BytesIO(collecte.get(url, essais=2, brut=True, headers={'Accept': 'image/*'}))).convert('RGB')
                im.thumbnail((W - 8, H - 8)); P.paste(im, (x + (W - im.width) // 2, y + (H - im.height) // 2))
                err = None; break
            except Exception as e:
                err = f'HTTP {e.code}' if hasattr(e, 'code') else type(e).__name__
        if err:
            print(f'  aperçu indisponible {c["id"]} : {err}', file=sys.stderr)
            d.text((x + 10, y + H // 2), f'aperçu indisponible ({err})', fill=(120, 0, 0), font=font)
        d.text((x + 6, y + H + 4), c['id'], fill=(0, 0, 0), font=font)
        d.text((x + 6, y + H + 22), f"{c['licence'][:22]}  {c['taille']}", fill=(60, 60, 60), font=font)
        d.text((x + 6, y + H + 40), c['titre'][:44], fill=(60, 60, 60), font=font)
    out = Path(ep) / 'medias' / 'candidats' / f'{slug(q)}.jpg'; out.parent.mkdir(parents=True, exist_ok=True)
    P.save(out, quality=82); return out


def main():
    ep = Path(sys.argv[1]); dem_f = ep / 'medias' / 'demande.json'
    if not dem_f.exists():
        return print(f'{ep} : pas de demande')
    dem = json.loads(dem_f.read_text(encoding='utf-8'))
    fait_f = ep / 'medias' / 'demande-fait.json'
    fait = json.loads(fait_f.read_text()) if fait_f.exists() else {'chercher': [], 'prendre': []}
    echecs_total = 0
    # « planches_version » : l'augmenter dans demande.json refait toutes les planches depuis candidats.json, sans rechercher
    if dem.get('planches_version', 0) > fait.get('planches_version', 0):
        cf = ep / 'medias' / 'candidats.json'
        cands = json.loads(cf.read_text(encoding='utf-8')) if cf.exists() else {}
        for r in dem.get('chercher', []):
            liste = [c for c in cands.values() if c.get('requete') == r['q']]
            if liste:
                print(f"planche refaite : {planche(ep, r['q'], liste)}")
        fait['planches_version'] = dem['planches_version']
        fait_f.write_text(json.dumps(fait, ensure_ascii=False, indent=1))
    for r in dem.get('prendre', []):
        if r['nom'] in fait['prendre'] or r['nom'] in fait.get('refuses', []):
            continue
        time.sleep(4)   # Wikimedia limite le débit des vignettes : un téléchargement toutes les quelques secondes
        print(f"\n=== prendre {r['id']} -> {r['nom']} ({r.get('traitement', 'photo')})")
        try:
            collecte.prendre(ep, r['id'], r['nom'])
            t = r.get('traitement', 'photo')
            if t == 'auto':   # item Internet Archive : photo ou vidéo selon ce que l'item contient
                cands = json.loads((ep / 'medias' / 'candidats.json').read_text(encoding='utf-8'))
                t = 'video' if cands.get(r['id'], {}).get('type') == 'video' else 'photo'
            typ = 'videos' if t == 'video' else 'images'
            src = next((ep / 'medias' / typ / 'originaux').glob(r['nom'] + '.*'))
            if t in ('photo', 'objet'):
                subprocess.run([sys.executable, str(OUTILS / 'traitement.py'), t, str(ep), str(src)], check=True)
            elif t == 'video':
                subprocess.run([sys.executable, str(OUTILS / 'traitement.py'), 'video', str(ep), str(src),
                                '--debut', str(r.get('debut', 0)), '--duree', str(r.get('duree', 4))], check=True)
            fait['prendre'].append(r['nom'])
        except (Exception, SystemExit) as e:
            if str(e).startswith(('Refusé', 'Aucun fichier', 'Pas d')) or 'introuvable sur Commons' in str(e):
                fait.setdefault('refuses', []).append(r['nom']); print(f'  ✗ écarté définitivement : {e}')
            else:
                echecs_total += 1; print(f'  ⚠ échec : {e}')
        fait_f.write_text(json.dumps(fait, ensure_ascii=False, indent=1))
    seul = os.environ.get('MEDIAS_PRENDRE_SEULEMENT', '') in ('1', 'oui', 'true')
    if seul:
        print('Mode « prendre seulement » : aucune nouvelle recherche.')
    for r in ([] if seul else dem.get('chercher', [])):
        cle = f"{r['q']}|{r.get('sources', 'commons,openverse,loc')}|{r.get('type', 'image')}"
        if cle in fait['chercher']:
            continue
        print(f"\n=== {r['q']}")
        tous, echecs = collecte.chercher(ep, r['q'], r.get('sources', 'commons,openverse,loc').split(','), r.get('type', 'image'), r.get('n', 12))
        p = planche(ep, r['q'], tous)
        if p:
            print(f'planche : {p}')
        if echecs:
            echecs_total += 1
        else:
            fait['chercher'].append(cle)
        fait_f.write_text(json.dumps(fait, ensure_ascii=False, indent=1))
    print(f'\n{ep} : {len(fait["chercher"])} recherches faites, {len(fait["prendre"])} médias pris, {echecs_total} échecs à retenter')
    # Échec visible (job rouge) si un média choisi n'est pas traité ou si un fichier attend encore dans arrivee/ :
    # l'étape de commit du workflow tourne quand même (if: always()), donc le travail fait est gardé.
    faits = set(fait['prendre']) | set(fait.get('refuses', []))
    non_traites = [r['nom'] for r in dem.get('prendre', []) if r['nom'] not in faits]
    restes = sorted(f.name for f in (OUTILS.parent / 'arrivee' / ep.name).glob('*')) if (OUTILS.parent / 'arrivee' / ep.name).is_dir() else []
    if non_traites or restes:
        if non_traites:
            print(f'::error::{ep.name} : {len(non_traites)} média(s) choisi(s) non traité(s) : {", ".join(non_traites)}')
        if restes:
            print(f'::error::{ep.name} : fichier(s) encore dans arrivee/{ep.name}/ : {", ".join(restes)}')
        sys.exit(1)


if __name__ == '__main__':
    main()
