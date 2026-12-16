#!/usr/bin/env python3
"""Minutes 13 — passage des médias dans la palette du style 11 (section 6 de CLAUDE.md).

Usage :
  python outils/traitement.py photo   episodes/01-louvre medias/images/originaux/galerie-apollon.jpg
  python outils/traitement.py objet   episodes/01-louvre medias/images/originaux/couronne.jpg      # détourage rembg (inventaire D4)
  python outils/traitement.py video   episodes/01-louvre medias/videos/originaux/seine.webm --debut 12 --duree 4
  python outils/traitement.py tout    episodes/01-louvre                                            # toutes les photos non traitées

Sorties (l'original n'est jamais modifié) :
  photo  -> medias/images/traitees/<nom>.jpg     noir et blanc contrasté, grain, vignettage ovale, 2400 px de large au plus
  objet  -> medias/images/traitees/<nom>.png     détouré (fond transparent), noir et blanc contrasté, grain léger, sans vignettage
  video  -> medias/videos/traitees/<nom>/0001.jpg…  séquence JPG à 30 img/s (2 à 6 s), mêmes réglages, 1920 px de large
            + <nom>/info.json (nombre d'images) pour la balise <img> pilotée par f dans la scène.
La ligne correspondante est ajoutée à medias/credits.csv avec la colonne « modifications » remplie.
"""
import argparse, csv, json, shutil, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageOps, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from collecte import ecrire_credit, COLONNES  # noqa: E402

GRAIN, VIGNETTE, FPS = 0.22, 0.55, 30
MODIF_PHOTO = 'passage en noir et blanc, contraste renforcé, grain, vignettage, redimensionnement'
MODIF_OBJET = 'détourage (rembg), noir et blanc, contraste renforcé, grain léger'
MODIF_VIDEO = 'extrait de {d:.1f} s, noir et blanc, contraste renforcé, grain, vignettage, séquence d\'images 30 img/s'


def courbe(g):
    """Noir et blanc contrasté : autocontraste 1 %, courbe en S douce, noirs profonds sans boucher."""
    g = ImageOps.autocontrast(g, cutoff=1)
    a = np.asarray(g, dtype=np.float32) / 255.0
    a = 0.5 + (a - 0.5) * 1.18
    a = np.clip(a, 0, 1)
    a = a * a * (3 - 2 * a) * 0.55 + a * 0.45          # S-curve mélangée
    return a


def grain(a, force=GRAIN, graine=13):
    r = np.random.default_rng(graine)
    bruit = r.normal(0, 1, a.shape).astype(np.float32)
    bruit = np.asarray(Image.fromarray(((bruit * 40) + 128).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6)),
                       dtype=np.float32) / 255.0 - 0.5
    return np.clip(a + bruit * force * 0.9, 0, 1)


def vignette(a, force=VIGNETTE):
    h, w = a.shape
    y, x = np.ogrid[-1:1:h * 1j, -1:1:w * 1j]
    d = np.sqrt((x / 1.0) ** 2 + (y / 0.92) ** 2)          # ovale
    m = 1 - force * np.clip((d - 0.55) / 0.85, 0, 1) ** 1.6
    return a * m


def photo(ep, src, largeur=2400):
    ep, src = Path(ep), Path(src) if Path(src).exists() else Path(ep) / src
    im = Image.open(src); im = ImageOps.exif_transpose(im).convert('L')
    if im.width > largeur:
        im = im.resize((largeur, round(im.height * largeur / im.width)), Image.LANCZOS)
    a = vignette(grain(courbe(im)))
    out = ep / 'medias' / 'images' / 'traitees' / (src.stem + '.jpg'); out.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray((a * 255).astype(np.uint8)).save(out, quality=90)
    credit(ep, src, out, MODIF_PHOTO)
    print(out)
    return out


def objet(ep, src):
    ep, src = Path(ep), Path(src) if Path(src).exists() else Path(ep) / src
    try:
        from rembg import remove
    except ImportError:
        sys.exit('rembg n\'est pas installé : pip install rembg onnxruntime')
    rgba = remove(ImageOps.exif_transpose(Image.open(src)).convert('RGBA'))
    alpha = rgba.getchannel('A')
    bbox = alpha.getbbox()
    a = grain(courbe(rgba.convert('L')), force=GRAIN * 0.6)
    g = Image.fromarray((a * 255).astype(np.uint8))
    out_im = Image.merge('LA', (g, alpha)).crop(bbox) if bbox else Image.merge('LA', (g, alpha))
    out = ep / 'medias' / 'images' / 'traitees' / (src.stem + '.png'); out.parent.mkdir(parents=True, exist_ok=True)
    out_im.save(out)
    credit(ep, src, out, MODIF_OBJET)
    print(out)


def sequence(extrait, out):
    """Extrait traité (mp4) -> séquence JPG à 30 img/s, numérotée 0001.jpg…"""
    out.mkdir(parents=True, exist_ok=True)
    # les extraits récents sont commités sans grain (le grain, bruit pur, rendait un mp4 de 5 s lourd de 70 à 100 Mo) :
    # on l'ajoute ici, comme pour les photos. Les anciens extraits (sans l'étiquette) l'ont déjà.
    tag = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format_tags=comment', '-of', 'csv=p=0', str(extrait)],
                         capture_output=True, text=True).stdout.strip()
    vf = f'fps={FPS}' + (f',noise=alls={int(GRAIN * 60)}:allf=t' if tag == 'minutes13-sans-grain' else '')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(extrait), '-vf', vf, '-q:v', '3', str(out / '%04d.jpg')], check=True)


def sequences(ep):
    """Régénère toutes les séquences JPG d'un épisode depuis medias/videos/extraits/ (rendu sur GitHub Actions)."""
    ep = Path(ep)
    for ext in sorted((ep / 'medias' / 'videos' / 'extraits').glob('*.mp4')):
        out = ep / 'medias' / 'videos' / 'traitees' / ext.stem
        if not (out / '0001.jpg').exists():
            sequence(ext, out); print(f'{out} : {len(list(out.glob("*.jpg")))} images')


def video(ep, src, debut, duree, largeur=1920):
    if not 2 <= duree <= 6:
        sys.exit('Un extrait dure de 2 à 6 s (section 6).')
    ep, src = Path(ep), Path(src) if Path(src).exists() else Path(ep) / src
    out = ep / 'medias' / 'videos' / 'traitees' / src.stem
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    filtre = (f'fps={FPS},scale={largeur}:-2:flags=lanczos,format=gray,eq=contrast=1.25:brightness=-0.02,'
              f'vignette=angle=PI/3.2:mode=forward,format=yuvj420p')   # grain ajouté par sequence()
    # l'extrait traité (léger, commité) sert à régénérer la séquence JPG sur GitHub Actions : traitement.py sequences
    ext = ep / 'medias' / 'videos' / 'extraits' / (src.stem + '.mp4'); ext.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(debut), '-t', str(duree), '-i', str(src), '-an', '-vf', filtre,
                    '-c:v', 'libx264', '-crf', '18', '-preset', 'slow', '-pix_fmt', 'yuv420p',
                    '-metadata', 'comment=minutes13-sans-grain', str(ext)], check=True)
    sequence(ext, out)
    n = len(list(out.glob('*.jpg')))
    (out / 'info.json').write_text(json.dumps({'images': n, 'fps': FPS, 'debut_source_s': debut, 'duree_s': duree}))
    credit(ep, src, out / '0001.jpg', MODIF_VIDEO.format(d=duree), dossier=out)
    print(f'{out} : {n} images')


def credit(ep, src, out, modif, dossier=None):
    f = ep / 'medias' / 'credits.csv'
    rel_src = src.resolve().relative_to((ep / 'medias').resolve()).as_posix()
    base = next((l for l in csv.DictReader(open(f, encoding='utf-8')) if l['fichier'] == rel_src), None) if f.exists() else None
    if not base:
        print(f'  ⚠ {rel_src} n\'a pas de ligne dans credits.csv : ajoute-la (collecte.py prendre, ou Flora).', file=sys.stderr)
        base = {k: '' for k in COLONNES}
    rel = (dossier or out).resolve().relative_to((ep / 'medias').resolve()).as_posix()
    if dossier:
        rel += '/'
    flora = 'FLORA' in (base.get('licence') or '')
    ecrire_credit(ep, dict(base, fichier=rel, modifications=modif + (' (reconstitution générée par IA)' if flora else '')))


def tout(ep):
    ep = Path(ep)
    for d in ('images/originaux', 'flora'):
        for src in sorted((ep / 'medias' / d).glob('*')):
            if src.suffix.lower() in ('.jpg', '.jpeg', '.png', '.tif', '.tiff', '.webp') and \
                    not (ep / 'medias' / 'images' / 'traitees' / (src.stem + '.jpg')).exists():
                photo(ep, src)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('mode', choices=['photo', 'objet', 'video', 'tout', 'sequences'])
    ap.add_argument('episode'); ap.add_argument('source', nargs='?')
    ap.add_argument('--debut', type=float, default=0); ap.add_argument('--duree', type=float, default=4)
    a = ap.parse_args()
    if a.mode == 'tout':
        return tout(a.episode)
    if a.mode == 'sequences':
        return sequences(a.episode)
    if not a.source:
        ap.error('source manquante')
    {'photo': lambda: photo(a.episode, a.source), 'objet': lambda: objet(a.episode, a.source),
     'video': lambda: video(a.episode, a.source, a.debut, a.duree)}[a.mode]()


if __name__ == '__main__':
    main()
