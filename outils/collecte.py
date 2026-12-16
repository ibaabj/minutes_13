#!/usr/bin/env python3
"""Minutes 13 — recherche et téléchargement de médias libres, avec crédits automatiques (section 6 de CLAUDE.md).

Usage :
  # 1. chercher (n'écrit rien dans l'épisode ; garde les candidats dans <episode>/medias/candidats.json)
  python outils/collecte.py chercher episodes/01-louvre "Galerie d'Apollon" --sources commons,openverse,archive --type image -n 12
  # 2. télécharger un candidat retenu, sous un nom parlant
  python outils/collecte.py prendre episodes/01-louvre commons:12345678 --nom galerie-apollon
  # 3. lister ce qui est déjà pris
  python outils/collecte.py credits episodes/01-louvre

Sources :
  images : commons (Wikimedia Commons), openverse, loc (Library of Congress), gallica, europeana (EUROPEANA_API_KEY),
           nara (NARA_API_KEY)
  vidéos : commons (webm/ogv), archive (Internet Archive), nara ; pexels et pixabay seulement si PEXELS_API_KEY /
           PIXABAY_API_KEY sont remplis.

Licences acceptées : domaine public, CC0, CC BY, CC BY-SA (toutes versions). Tout le reste est refusé
(NC, ND, absente, douteuse). Les crédits mentionnant une agence de presse sont refusés.
Les originaux sont rangés dans medias/images/originaux/ ou medias/videos/originaux/ ; traitement.py écrit les
versions traitées à côté. credits.csv et credits-description.txt sont mis à jour à chaque prise.
"""
import argparse, csv, html, json, os, re, shutil, sys, time, urllib.parse, urllib.request, urllib.error
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
UA = 'Minutes13-Studio/1.0 (documentary production; media licence checker)'
COLONNES = ['fichier', 'titre', 'auteur', 'url_source', 'licence', 'url_licence', 'modifications']
AGENCES = re.compile(r'\b(AFP|Agence France[- ]Presse|Reuters|Getty|AP Photo|Associated Press|EPA|Sipa|Corbis|'
                     r'Alamy|Shutterstock|Bridgeman|Magnum|Gamma|Abaca|Keystone|Rapho|Roger[- ]Viollet)\b', re.I)


def env(k):
    if os.environ.get(k):
        return os.environ[k]
    f = RACINE / '.env'
    if f.exists():
        for l in f.read_text(encoding='utf-8').splitlines():
            m = re.match(rf'\s*{k}\s*=\s*(.*)$', l)
            if m:
                return m.group(1).strip().strip('"\'')
    return ''


# Politique User-Agent de Wikimedia (https://w.wiki/4wJS) : nom/version (contact) bibliothèque/version.
# Le contact (e-mail ou site) vient de WIKIMEDIA_CONTACT (.env ou variable du dépôt), jamais écrit en dur ici.
CONTACT_WIKIMEDIA = env('WIKIMEDIA_CONTACT')
UA_WIKIMEDIA = f'Minutes13MediaBot/1.1 ({CONTACT_WIKIMEDIA}) Python-urllib/{sys.version_info.major}.{sys.version_info.minor}'


def get(url, params=None, essais=3, brut=False, headers=None):
    if params:
        url += ('&' if '?' in url else '?') + urllib.parse.urlencode(params)
    if 'wikimedia.org' in url and not CONTACT_WIKIMEDIA:
        raise RuntimeError('WIKIMEDIA_CONTACT absent : la politique User-Agent de Wikimedia exige un contact '
                           '(e-mail ou site web). Renseigne-le dans .env ou en variable du dépôt, puis relance.')
    h = {'User-Agent': UA_WIKIMEDIA if 'wikimedia.org' in url else UA, 'Accept': '*/*' if brut else 'application/json'}
    h.update(headers or {})
    for n in range(essais + 1):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=60) as r:
                data = r.read()
                return data if brut else json.loads(data)
        except urllib.error.HTTPError as e:
            if e.code in (429, 503) and n < essais:
                attente = max(int(e.headers.get('Retry-After') or 0), 6 * 2 ** n)
                if attente > 120:   # attente démesurée (ex. 600 s sur les vignettes) : abandonner ce fichier, pas tout le travail
                    raise
                print(f'  … {urllib.parse.urlparse(url).netloc} limite le débit (HTTP {e.code}), attente {attente} s', file=sys.stderr)
                time.sleep(min(attente, 90)); continue
            raise


# ---------- licences ----------
def normaliser_licence(nom, url=''):
    """Renvoie (licence_normalisée, accepté). Refuse NC/ND, absence et doute."""
    t = f'{nom} {url}'.lower().replace('_', ' ').replace('-', ' ')
    if not t.strip():
        return ('absente', False)
    if re.search(r'\bnc\b|noncommercial|non commercial|\bnd\b|noderiv|no deriv|fair use|all rights reserved|copyright', t):
        return (nom or url, False)
    if re.search(r'\bcc0\b|cc zero|publicdomain/zero|zero/1\.0', t):
        return ('CC0', True)
    if re.search(r'public domain|domaine public|\bpd\b|\bpdm\b|publicdomain/mark|pd us|pd old|pd art|pd usgov|no known copyright', t):
        return ('Domaine public', True)
    m = re.search(r'cc by sa ?([\d.]+)?|by sa/([\d.]+)|licenses/by-sa/([\d.]+)', t) or re.search(r'by sa', t)
    if m:
        v = next((g for g in (m.groups() if m.groups() else []) if g), '')
        return (f'CC BY-SA {v}'.strip(), True)
    m = re.search(r'cc by ?([\d.]+)?|licenses/by/([\d.]+)|\bby ([\d.]+)', t)
    if m:
        v = next((g for g in m.groups() if g), '')
        return (f'CC BY {v}'.strip(), True)
    return (nom or url, False)


URL_LICENCES = {'CC0': 'https://creativecommons.org/publicdomain/zero/1.0/',
                'Domaine public': 'https://creativecommons.org/publicdomain/mark/1.0/'}


def url_licence(lic, donnee=''):
    if donnee:
        return donnee
    if lic in URL_LICENCES:
        return URL_LICENCES[lic]
    m = re.match(r'CC (BY(?:-SA)?) ?([\d.]*)', lic)
    if m:
        return f'https://creativecommons.org/licenses/{m.group(1).lower()}/{m.group(2) or "4.0"}/'
    return ''


def nettoyer(h):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', h or ''))).strip()


# ---------- sources ----------
def commons(q, typ, n):
    ext = 'filetype:bitmap|drawing' if typ == 'image' else 'filetype:video'
    d = get('https://commons.wikimedia.org/w/api.php', {
        'action': 'query', 'format': 'json', 'generator': 'search', 'gsrsearch': f'{q} {ext}', 'gsrnamespace': 6,
        'gsrlimit': n, 'prop': 'imageinfo', 'iiprop': 'url|extmetadata|mime|size', 'iiurlwidth': 330})   # 330 px : largeur de vignette standard de Wikimedia (les autres largeurs déclenchent des 429)
    if 'error' in d:   # Commons répond parfois 200 avec une erreur (limite de débit) : ne pas la confondre avec « aucun résultat »
        raise RuntimeError(f"Commons : {d['error'].get('code')} — {d['error'].get('info', '')[:120]}")
    out = []
    for p in (d.get('query', {}).get('pages', {}) or {}).values():
        ii = (p.get('imageinfo') or [{}])[0]; md = ii.get('extmetadata', {})
        v = lambda k: nettoyer(md.get(k, {}).get('value', ''))
        lic, ok = normaliser_licence(v('LicenseShortName') or v('License'), v('LicenseUrl'))
        if v('Copyrighted').lower() == 'false' and not ok:
            lic, ok = 'Domaine public', True
        out.append({'id': f"commons:{p['pageid']}", 'source': 'Wikimedia Commons', 'titre': v('ObjectName') or p['title'][5:],
                    'auteur': v('Artist') or v('Credit') or 'Inconnu', 'credit': v('Credit'),
                    'url_source': ii.get('descriptionurl', ''), 'url_media': ii.get('url', ''),
                    'url_apercu': ii.get('thumburl', ''), 'licence': lic, 'url_licence': url_licence(lic, v('LicenseUrl')),
                    'accepte': ok, 'mime': ii.get('mime', ''), 'taille': f"{ii.get('width')}x{ii.get('height')}",
                    'date': v('DateTimeOriginal')})
    return out


def openverse(q, typ, n):
    if typ != 'image':
        return []
    d = get('https://api.openverse.org/v1/images/', {'q': q, 'license_type': 'commercial,modification', 'page_size': n})
    out = []
    for r in d.get('results', []):
        lic, ok = normaliser_licence(f"{r.get('license', '')} {r.get('license_version', '')}", r.get('license_url', ''))
        out.append({'id': f"openverse:{r['id']}", 'source': f"Openverse / {r.get('source', '')}", 'titre': r.get('title') or '',
                    'auteur': r.get('creator') or 'Inconnu', 'credit': r.get('attribution', ''),
                    'url_source': r.get('foreign_landing_url', ''), 'url_media': r.get('url', ''),
                    'url_apercu': r.get('thumbnail', ''), 'licence': lic, 'url_licence': url_licence(lic, r.get('license_url', '')),
                    'accepte': ok, 'mime': f"image/{r.get('filetype') or 'jpeg'}", 'taille': f"{r.get('width')}x{r.get('height')}", 'date': ''})
    return out


def loc(q, typ, n):
    if typ != 'image':
        return []
    d = get('https://www.loc.gov/photos/', {'q': q, 'fo': 'json', 'c': n})
    out = []
    for r in d.get('results', []):
        # les droits ne sont pas dans la recherche : on lit la fiche de l'objet
        try:
            it = get(r.get('id', '').rstrip('/') + '/', {'fo': 'json'}).get('item', {})
        except Exception:
            it = {}
        liste = lambda v: v if isinstance(v, list) else ([v] if v else [])
        droits = nettoyer(' '.join(liste(it.get('rights_advisory')) + liste(it.get('rights'))))
        # LoC : seuls « No known restrictions » / « unaware of any copyright » sont retenus (domaine public présumé)
        ok = bool(re.search(r'no known restrictions|unaware of any copyright|public domain', droits, re.I)) and \
            not re.search(r'rights status not evaluated|use is restricted|permission (is )?required', droits[:200], re.I)
        img = (r.get('image_url') or [''])[-1]
        out.append({'id': f"loc:{r.get('id', '').rstrip('/').split('/')[-1]}", 'source': 'Library of Congress', 'titre': r.get('title', ''),
                    'auteur': ', '.join(r.get('contributor', []) or []) or 'Inconnu', 'credit': droits[:200],
                    'url_source': r.get('id', ''), 'url_media': img.split('#')[0], 'url_apercu': img.split('#')[0],
                    'licence': 'Domaine public présumé (LoC : aucune restriction connue)' if ok else (droits[:80] or 'absente'),
                    'url_licence': 'https://www.loc.gov/legal/' if ok else '', 'accepte': ok,
                    'mime': 'image/jpeg', 'taille': '', 'date': r.get('date', '')})
        time.sleep(0.5)
    return out


def archive(q, typ, n):
    mt = 'movies' if typ == 'video' else 'image'
    lic = '(licenseurl:*publicdomain* OR licenseurl:*creativecommons.org/licenses/by/* OR licenseurl:*creativecommons.org/licenses/by-sa/*)'
    d = get('https://archive.org/advancedsearch.php', {'q': f'({q}) AND mediatype:{mt} AND {lic}', 'fl[]': ['identifier', 'title', 'creator', 'licenseurl', 'date'],
                                                        'rows': n, 'output': 'json'})
    out = []
    for r in d.get('response', {}).get('docs', []):
        lu = r.get('licenseurl', '') if isinstance(r.get('licenseurl'), str) else (r.get('licenseurl') or [''])[0]
        lic, ok = normaliser_licence('', lu)
        cr = r.get('creator', '') if isinstance(r.get('creator'), str) else ', '.join(r.get('creator') or [])
        out.append({'id': f"archive:{r['identifier']}", 'source': 'Internet Archive', 'titre': r.get('title', ''), 'auteur': cr or 'Inconnu',
                    'credit': '', 'url_source': f"https://archive.org/details/{r['identifier']}", 'url_media': '', 'url_apercu':
                    f"https://archive.org/services/img/{r['identifier']}", 'licence': lic, 'url_licence': lu, 'accepte': ok,
                    'mime': 'video/*' if typ == 'video' else 'image/*', 'taille': '', 'date': r.get('date', '')})
    return out


def gallica(q, typ, n):
    if typ != 'image':
        return []
    cql = f'(gallica all "{q}") and dc.type all "image" and dc.rights all "domaine public"'
    x = get('https://gallica.bnf.fr/SRU', {'operation': 'searchRetrieve', 'version': '1.2', 'query': cql, 'maximumRecords': n},
            brut=True, headers={'Accept': 'application/xml'}).decode('utf-8', 'replace')
    out = []
    for rec in re.findall(r'<srw:recordData>(.*?)</srw:recordData>', x, re.S):
        g = lambda t: nettoyer((re.findall(rf'<dc:{t}[^>]*>(.*?)</dc:{t}>', rec, re.S) or [''])[0])
        ident = next((i for i in re.findall(r'<dc:identifier>(.*?)</dc:identifier>', rec) if 'ark:' in i), '')
        droits = ' '.join(re.findall(r'<dc:rights[^>]*>(.*?)</dc:rights>', rec))
        ok = 'domaine public' in droits.lower() or 'public domain' in droits.lower()
        out.append({'id': f"gallica:{ident.split('ark:')[-1]}", 'source': 'Gallica (BnF)', 'titre': g('title'), 'auteur': g('creator') or 'Inconnu',
                    'credit': 'Bibliothèque nationale de France', 'url_source': ident, 'url_media': ident + '/f1.highres' if ident else '',
                    'url_apercu': ident + '/f1.thumbnail' if ident else '', 'licence': 'Domaine public' if ok else droits,
                    'url_licence': 'https://gallica.bnf.fr/edit/und/conditions-dutilisation-des-contenus-de-gallica' if ok else '',
                    'accepte': ok, 'mime': 'image/jpeg', 'taille': '', 'date': g('date')})
    return out


def europeana(q, typ, n):
    cle = env('EUROPEANA_API_KEY')
    if not cle:
        print('  (europeana ignoré : EUROPEANA_API_KEY vide)', file=sys.stderr); return []
    d = get('https://api.europeana.eu/record/v2/search.json', {'wskey': cle, 'query': q, 'rows': n, 'media': 'true',
                                                              'qf': f'TYPE:{"IMAGE" if typ == "image" else "VIDEO"}', 'reusability': 'open'})
    out = []
    for r in d.get('items', []):
        lu = (r.get('rights') or [''])[0]; lic, ok = normaliser_licence('', lu)
        out.append({'id': f"europeana:{r['id']}", 'source': f"Europeana / {(r.get('dataProvider') or [''])[0]}", 'titre': (r.get('title') or [''])[0],
                    'auteur': (r.get('dcCreator') or ['Inconnu'])[0], 'credit': '', 'url_source': r.get('guid', ''),
                    'url_media': (r.get('edmIsShownBy') or [''])[0], 'url_apercu': (r.get('edmPreview') or [''])[0], 'licence': lic,
                    'url_licence': lu, 'accepte': ok, 'mime': '', 'taille': '', 'date': ''})
    return out


def nara(q, typ, n):
    cle = env('NARA_API_KEY')
    if not cle:
        print('  (nara ignoré : NARA_API_KEY vide — l\'API catalogue v2 exige une clé)', file=sys.stderr); return []
    d = get('https://catalog.archives.gov/api/v2/records/search', {'q': q, 'limit': n, 'availableOnline': 'true'},
            headers={'x-api-key': cle})
    out = []
    for h in d.get('body', {}).get('hits', {}).get('hits', []):
        rec = h.get('_source', {}).get('record', {})
        objs = rec.get('digitalObjects') or []
        o = next((x for x in objs if (typ == 'image' and 'image' in x.get('objectType', '').lower()) or
                  (typ == 'video' and 'video' in x.get('objectType', '').lower())), None)
        if not o:
            continue
        restr = json.dumps(rec.get('useRestriction', {})).lower()
        ok = 'unrestricted' in restr
        out.append({'id': f"nara:{rec.get('naId')}", 'source': 'U.S. National Archives (NARA)', 'titre': rec.get('title', ''),
                    'auteur': 'U.S. National Archives', 'credit': '', 'url_source': f"https://catalog.archives.gov/id/{rec.get('naId')}",
                    'url_media': o.get('objectUrl', ''), 'url_apercu': o.get('objectUrl', ''),
                    'licence': 'Domaine public (NARA : unrestricted)' if ok else 'restreint', 'url_licence':
                    'https://www.archives.gov/global-pages/privacy.html#copyright' if ok else '', 'accepte': ok, 'mime': '', 'taille': '', 'date': ''})
    return out


def pexels(q, typ, n):
    cle = env('PEXELS_API_KEY')
    if not cle:
        return []
    url = 'https://api.pexels.com/videos/search' if typ == 'video' else 'https://api.pexels.com/v1/search'
    d = get(url, {'query': q, 'per_page': n}, headers={'Authorization': cle})
    out = []
    for r in d.get('videos' if typ == 'video' else 'photos', []):
        media = (sorted(r.get('video_files', []), key=lambda v: -(v.get('width') or 0))[0]['link'] if typ == 'video'
                 else r['src']['original'])
        out.append({'id': f"pexels:{r['id']}", 'source': 'Pexels', 'titre': r.get('alt', '') or f"Pexels {r['id']}",
                    'auteur': (r.get('user') or {}).get('name') or r.get('photographer', 'Inconnu'), 'credit': '',
                    'url_source': r.get('url', ''), 'url_media': media, 'url_apercu': r.get('image', '') or r.get('src', {}).get('medium', ''),
                    'licence': 'Licence Pexels', 'url_licence': 'https://www.pexels.com/license/', 'accepte': True,
                    'mime': '', 'taille': f"{r.get('width')}x{r.get('height')}", 'date': ''})
    return out


SOURCES = {'commons': commons, 'openverse': openverse, 'loc': loc, 'archive': archive, 'gallica': gallica,
           'europeana': europeana, 'nara': nara, 'pexels': pexels}


def chercher(ep, q, sources, typ, n):
    tous, echecs = [], []
    for s in sources:
        try:
            r = SOURCES[s](q, typ, n)
        except Exception as e:
            print(f'  ⚠ {s} : ÉCHEC, résultats inconnus ({e})', file=sys.stderr); echecs.append(s); continue
        if not r:
            print(f'  · {s} : aucun résultat', file=sys.stderr)
        for c in r:
            if AGENCES.search(f"{c['auteur']} {c['credit']}"):
                c['accepte'] = False; c['licence'] += ' — REFUSÉ : agence de presse'
        tous += r
        time.sleep(1.5)
    f = Path(ep) / 'medias' / 'candidats.json'; f.parent.mkdir(parents=True, exist_ok=True)
    anciens = json.loads(f.read_text()) if f.exists() else {}
    anciens.update({c['id']: dict(c, requete=q, type=typ) for c in tous})
    f.write_text(json.dumps(anciens, ensure_ascii=False, indent=1))
    for c in tous:
        print(f"{'✓' if c['accepte'] else '✗'} {c['id']:<28} {c['licence'][:26]:<26} {c['taille']:<11} {c['titre'][:60]}  — {c['auteur'][:40]}")
    print(f"{sum(c['accepte'] for c in tous)} acceptés sur {len(tous)} (candidats gardés dans {f})")
    return tous, echecs


def fichier_archive(ident, typ):
    meta = get(f'https://archive.org/metadata/{ident}')
    fs = meta.get('files', [])
    if typ == 'video':
        ok = [x for x in fs if x.get('name', '').lower().endswith(('.mp4', '.ogv', '.webm', '.mpeg4'))]
    else:
        ok = [x for x in fs if x.get('name', '').lower().endswith(('.jpg', '.jpeg', '.png', '.tif'))]
    ok.sort(key=lambda x: -int(x.get('size') or 0) if typ == 'image' else int(x.get('size') or 0))
    if not ok:
        raise SystemExit('Aucun fichier exploitable dans cet item Internet Archive.')
    return f"https://archive.org/download/{ident}/{urllib.parse.quote(ok[0]['name'])}"


def resoudre(ident):
    """Fiche candidat pour un fichier repéré à la main : « fichier:File:Nom.jpg » (Commons) ou « archive:identifiant ».
    La licence est relue à la source et passe par normaliser_licence, comme pour une recherche."""
    if ident.startswith('fichier:'):
        titre = ident.split(':', 1)[1]
        titre = titre if titre.startswith('File:') else 'File:' + titre
        d = get('https://commons.wikimedia.org/w/api.php', {'action': 'query', 'format': 'json', 'titles': titre,
                'prop': 'imageinfo', 'iiprop': 'url|extmetadata|mime|size', 'iiurlwidth': 330})
        if 'error' in d:
            raise RuntimeError(f"Commons : {d['error'].get('code')}")
        p = next(iter((d.get('query', {}).get('pages', {}) or {}).values()), {})
        if 'missing' in p or not p.get('imageinfo'):
            raise SystemExit(f'{titre} introuvable sur Commons.')
        ii = p['imageinfo'][0]; md = ii.get('extmetadata', {})
        v = lambda k: nettoyer(md.get(k, {}).get('value', ''))
        lic, ok = normaliser_licence(v('LicenseShortName') or v('License'), v('LicenseUrl'))
        if v('Copyrighted').lower() == 'false' and not ok:
            lic, ok = 'Domaine public', True
        mime = ii.get('mime', '')
        url_media = ii.get('url', '')
        if mime == 'application/pdf' or url_media.lower().endswith(('.pdf', '.djvu', '.tif', '.tiff')):
            # page 1 en JPG, largeur standard de Wikimedia (les autres largeurs déclenchent des 429)
            m = re.match(r'(https://upload\.wikimedia\.org/wikipedia/commons)/([0-9a-f]/[0-9a-f]{2})/([^/]+)$', url_media)
            if m:
                base, dd, n = m.groups()
                pre = 'page1-' if n.lower().endswith(('.pdf', '.djvu')) else ''
                url_media = f'{base}/thumb/{dd}/{n}/{pre}1920px-{n}.jpg'
        return {'id': ident, 'source': 'Wikimedia Commons', 'titre': v('ObjectName') or p['title'][5:],
                'auteur': v('Artist') or v('Credit') or 'Inconnu', 'credit': v('Credit'), 'url_source': ii.get('descriptionurl', ''),
                'url_media': url_media, 'url_apercu': ii.get('thumburl', ''), 'licence': lic,
                'url_licence': url_licence(lic, v('LicenseUrl')), 'accepte': ok, 'mime': mime,
                'type': 'video' if mime.startswith('video') or mime.endswith('ogg') else 'image',
                'taille': f"{ii.get('width')}x{ii.get('height')}", 'date': v('DateTimeOriginal'), 'requete': '(repéré à la main)'}
    if ident.startswith('archive:'):
        meta = get(f"https://archive.org/metadata/{ident.split(':', 1)[1]}").get('metadata', {})
        lu = meta.get('licenseurl', '') or ''
        lic, ok = normaliser_licence(meta.get('rights', '') if not lu else '', lu)
        typ = 'video' if meta.get('mediatype') == 'movies' else 'image'
        return {'id': ident, 'source': 'Internet Archive', 'titre': meta.get('title', ''), 'auteur': meta.get('creator', '') or 'Inconnu',
                'credit': '', 'url_source': f"https://archive.org/details/{ident.split(':', 1)[1]}", 'url_media': '', 'url_apercu': '',
                'licence': lic, 'url_licence': url_licence(lic, lu), 'accepte': ok, 'mime': f'{typ}/*', 'type': typ,
                'taille': '', 'date': meta.get('date', ''), 'requete': '(repéré à la main)'}
    return None


def vignette_standard(url, taille, typ):
    """Wikimedia limite le téléchargement des originaux depuis les serveurs (HTTP 429 « use thumbnail images in sizes
    listed on https://w.wiki/GHai ») : pour une image plus large que 1920 px, on prend sa vignette standard de 1920 px,
    largement suffisante pour un film 1920x1080."""
    m = re.match(r'(https://upload\.wikimedia\.org/wikipedia/commons)/([0-9a-f]/[0-9a-f]{2})/([^/]+)$', url)
    try:
        w = int(str(taille).split('x')[0])
    except ValueError:
        w = 0
    if typ == 'image' and m and w > 1920 and url.lower().endswith(('.jpg', '.jpeg', '.png', '.tif', '.tiff')):
        base, dd, n = m.groups()
        suf = '.jpg' if n.lower().endswith(('.tif', '.tiff')) else ''
        return f'{base}/thumb/{dd}/{n}/1920px-{n}{suf}', 'aucune (vignette Wikimedia de 1920 px de large)'
    return url, 'aucune (original)'


def derive_commons(ident, typ):
    """Wikimedia demande aux robots de ne pas tirer les originaux (HTTP 429, https://w.wiki/GHai) mais les dérivés
    standard que donne l'API imageinfo : vignette de 1920 px (largeur standard) pour une image, transcodage WebM
    (1080p, sinon 720p, sinon 480p) pour une vidéo. Renvoie (url, modification) ou None."""
    pid = ident.split(':', 1)[1]
    try:
        if typ == 'video':
            d = get('https://commons.wikimedia.org/w/api.php', {'action': 'query', 'format': 'json', 'pageids': pid,
                    'prop': 'videoinfo', 'viprop': 'url|derivatives|size'})
            vi = next(iter(d['query']['pages'].values())).get('videoinfo', [{}])[0]
            der = {x.get('transcodekey'): x['src'] for x in vi.get('derivatives', [])}
            for k in ('1080p.vp9.webm', '720p.vp9.webm', '480p.vp9.webm'):
                if k in der:
                    return der[k].split('?')[0], f'aucune (transcodage Wikimedia {k.split(".")[0]})'
            return None
        d = get('https://commons.wikimedia.org/w/api.php', {'action': 'query', 'format': 'json', 'pageids': pid,
                'prop': 'imageinfo', 'iiprop': 'url|size', 'iiurlwidth': 1920})
        ii = next(iter(d['query']['pages'].values())).get('imageinfo', [{}])[0]
        if ii.get('thumburl') and int(ii.get('width') or 0) > 1920:
            return ii['thumburl'].split('?')[0], 'aucune (vignette Wikimedia standard de 1920 px de large)'
        if ii.get('thumburl') and ii.get('thumbwidth') == ii.get('width'):
            return ii['thumburl'].split('?')[0], 'aucune (original)'
    except Exception as e:  # noqa: BLE001
        print(f'  (API Commons indisponible : {e})', file=sys.stderr)
    return None


def get_patient(url, essais=8):
    """Téléchargement d'un fichier Wikimedia, un à la fois : en cas de limite de débit, on attend au moins 45 s
    (et au moins le Retry-After) avant de redemander. Pas de requêtes parallèles."""
    for n in range(essais + 1):
        try:
            return get(url, brut=True, headers={'Accept': '*/*'}, essais=0)
        except urllib.error.HTTPError as e:
            if e.code not in (429, 503) or n == essais:
                raise
            attente = max(int(e.headers.get('Retry-After') or 0), 45)
            print(f'  … Wikimedia limite le débit (HTTP {e.code}), nouvel essai dans {attente} s', file=sys.stderr)
            time.sleep(attente)


def prendre(ep, ident, nom):
    ep = Path(ep); cf = ep / 'medias' / 'candidats.json'
    cand = json.loads(cf.read_text()) if cf.exists() else {}
    if ident not in cand:
        c = resoudre(ident)
        if c:
            cand[ident] = c; cf.parent.mkdir(parents=True, exist_ok=True)
            cf.write_text(json.dumps(cand, ensure_ascii=False, indent=1))
    c = cand.get(ident) or sys.exit(f'{ident} absent de candidats.json : lance d\'abord « chercher ».')
    if AGENCES.search(f"{c.get('auteur', '')} {c.get('credit', '')}"):
        sys.exit('Refusé : agence de presse (section 6).')
    if not c['accepte']:
        sys.exit(f"Refusé : licence « {c['licence']} » non acceptée (section 6).")
    typ = c.get('type', 'image')
    arrive = next(iter(sorted((RACINE / 'arrivee' / ep.name).glob(f'{nom}.*'))), None)
    if arrive:   # fichier téléchargé à la main (navigateur) : voir arrivee/A-TELECHARGER.md
        dossier = ep / 'medias' / ('videos' if typ == 'video' else 'images') / 'originaux'; dossier.mkdir(parents=True, exist_ok=True)
        dest = dossier / f'{nom}{arrive.suffix.lower()}'
        shutil.move(str(arrive), dest)
        modif = 'aucune (original)'
        if typ == 'video':
            modif = 'aucune (transcodage WebM de Wikimedia)' if dest.suffix == '.webm' and 'commons' in c.get('url_source', '') else modif
        else:
            try:
                from PIL import Image
                w = Image.open(dest).width; w0 = int(str(c.get('taille', '0x0')).split('x')[0] or 0)
                if w0 and w < w0:
                    modif = f'aucune (vignette Wikimedia standard de {w} px de large)'
            except Exception:  # noqa: BLE001
                pass
        rel = dest.relative_to(ep / 'medias').as_posix()
        ecrire_credit(ep, {'fichier': rel, 'titre': c['titre'], 'auteur': c['auteur'], 'url_source': c['url_source'],
                           'licence': c['licence'], 'url_licence': c['url_licence'], 'modifications': modif})
        return print(f'{dest} (arrivé à la main, {dest.stat().st_size // 1024} Ko) — {c["licence"]} — crédit ajouté')
    url = c['url_media'] or (fichier_archive(ident.split(':', 1)[1], typ) if ident.startswith('archive:') else '')
    if not url:
        sys.exit('Pas d\'URL de média.')
    url, modif = vignette_standard(url, c.get('taille', ''), typ)
    derive = derive_commons(ident, typ) if ident.startswith('commons:') else None
    if derive:
        url, modif = derive
    ext = Path(urllib.parse.urlparse(url).path).suffix.lower() or ('.mp4' if typ == 'video' else '.jpg')
    if ext in ('.highres', '.thumbnail'):
        ext = '.jpg'
    dossier = ep / 'medias' / ('videos' if typ == 'video' else 'images') / 'originaux'; dossier.mkdir(parents=True, exist_ok=True)
    dest = dossier / f'{nom}{ext}'
    if 'wikimedia.org' in url:
        dest.write_bytes(get_patient(url))
    else:
        dest.write_bytes(get(url, brut=True, headers={'Accept': '*/*'}, essais=6))   # téléchargement choisi : patience
    rel = dest.relative_to(ep / 'medias').as_posix()
    ecrire_credit(ep, {'fichier': rel, 'titre': c['titre'], 'auteur': c['auteur'], 'url_source': c['url_source'],
                       'licence': c['licence'], 'url_licence': c['url_licence'], 'modifications': modif})
    print(f'{dest} ({dest.stat().st_size // 1024} Ko) — {c["licence"]} — crédit ajouté')


def ecrire_credit(ep, ligne):
    f = Path(ep) / 'medias' / 'credits.csv'; f.parent.mkdir(parents=True, exist_ok=True)
    lignes = list(csv.DictReader(open(f, encoding='utf-8'))) if f.exists() else []
    lignes = [l for l in lignes if l['fichier'] != ligne['fichier']] + [ligne]
    with open(f, 'w', newline='', encoding='utf-8') as o:
        w = csv.DictWriter(o, fieldnames=COLONNES); w.writeheader(); w.writerows(lignes)
    regenerer_description(ep)


def regenerer_description(ep):
    f = Path(ep) / 'medias' / 'credits.csv'
    vus, txt = set(), []
    for l in csv.DictReader(open(f, encoding='utf-8')):
        cle = (l['titre'], l['url_source'])
        if cle in vus or '/traitees/' in l['fichier']:
            continue
        vus.add(cle)
        txt.append(f"{l['titre']} — {l['auteur']} — {l['licence']} — {l['url_source'] or l['url_licence']}")
    (Path(ep) / 'medias' / 'credits-description.txt').write_text('\n'.join(txt) + '\n', encoding='utf-8')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest='cmd', required=True)
    a = sp.add_parser('chercher'); a.add_argument('episode'); a.add_argument('requete')
    a.add_argument('--sources', default='commons,openverse,archive,loc,gallica'); a.add_argument('--type', default='image', choices=['image', 'video'])
    a.add_argument('-n', type=int, default=10)
    b = sp.add_parser('prendre'); b.add_argument('episode'); b.add_argument('id'); b.add_argument('--nom', required=True)
    c = sp.add_parser('credits'); c.add_argument('episode')
    x = ap.parse_args()
    if x.cmd == 'chercher':
        srcs = [s for s in x.sources.split(',') if s]
        if x.type == 'video':
            srcs = [s for s in srcs if s in ('commons', 'archive', 'nara', 'pexels', 'europeana')]
        chercher(x.episode, x.requete, srcs, x.type, x.n)
    elif x.cmd == 'prendre':
        prendre(x.episode, x.id, re.sub(r'[^a-z0-9-]+', '-', x.nom.lower()).strip('-'))
    else:
        f = Path(x.episode) / 'medias' / 'credits.csv'
        print(f.read_text(encoding='utf-8') if f.exists() else 'Aucun crédit.')


if __name__ == '__main__':
    main()
