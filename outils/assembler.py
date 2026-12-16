#!/usr/bin/env python3
"""Minutes 13 — assemblage final d'un épisode (étape I de CLAUDE.md), après le rendu des scènes.

  python outils/assembler.py episodes/01-louvre --rendus rendus/01-louvre

Attend dans --rendus : intro.mp4, ch1.mp4 … ch7.mp4, fin.mp4 (vidéo seule, 1920x1080, 30 img/s) et short.mp4 (1080x1920).
Fait, dans l'ordre :
  1. concat des scènes (sans réencodage) et contrôle : nombre d'images = chapitres.json, durée = voix.mp3 à 0,5 s près ;
  2. mixage (outils/mixage.py : voix + musique −24 dB + effets, −14 LUFS) et pose du son -> export/minutes13-epNN-long.mp4 ;
  3. même chose pour le Short -> export/minutes13-epNN-short.mp4 (contrôle : 1080x1920, 45 à 60 s) ;
  4. export/miniature-base.png 1280x720 sans texte (storyboard.json « miniature » : {"img": "images/traitees/x.jpg"},
     sinon la première photo du storyboard présente sur le disque) ;
  5. export/controle/ : 6 images clés du film (une par chapitre 1 à 6, au milieu) et 3 du Short, pour la validation 3 ;
  6. export/NOTES.md : éléments générés, choix faits sans validation, points à améliorer (complété, jamais écrasé à la main).
Sort avec le code 1 si un contrôle échoue.
"""
import argparse, json, subprocess, sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
erreurs = []


def ff(*a):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *map(str, a)], check=True)


def sonde(f):
    r = subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-show_entries', 'stream=width,height,nb_read_packets:format=duration',
                        '-of', 'json', str(f)], capture_output=True, text=True, check=True)
    j = json.loads(r.stdout); v = next((s for s in j['streams'] if 'width' in s), j['streams'][0])
    return {'w': v.get('width'), 'h': v.get('height'), 'images': int(v.get('nb_read_packets', 0)), 'duree': float(j['format']['duration'])}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('episode'); ap.add_argument('--rendus', required=True)
    a = ap.parse_args(); ep, R = Path(a.episode).resolve(), Path(a.rendus).resolve()
    sb = json.loads((ep / 'storyboard.json').read_text(encoding='utf-8')); n = int(sb['episode']); NN = f'{n:02d}'
    ex = ep / 'export'; (ex / 'controle').mkdir(parents=True, exist_ok=True); tmp = ex / '_tmp'; tmp.mkdir(exist_ok=True)

    # 1. film long
    ch = json.loads((ep / 'chapitres.json').read_text())
    if ch['source'] == 'estimation':
        erreurs.append('chapitres.json vient d’une estimation : relancer scenes.mjs après la voix')
    lst = tmp / 'liste.txt'
    lst.write_text(''.join(f"file '{R / (s['nom'] + '.mp4')}'\n" for s in ch['scenes']))
    for s in ch['scenes']:
        f = R / (s['nom'] + '.mp4'); i = sonde(f)['images']
        if i != s['a'] - s['de']:
            erreurs.append(f"{s['nom']}.mp4 : {i} images au lieu de {s['a'] - s['de']}")
    video = tmp / 'long-video.mp4'
    ff('-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', video)
    voix = sonde(ep / 'voix' / 'voix.mp3')['duree']; sv = sonde(video)
    if abs(sv['duree'] - voix) > 0.5:
        erreurs.append(f"durée du film {sv['duree']:.2f} s ≠ voix {voix:.2f} s (écart > 0,5 s)")
    subprocess.run([sys.executable, str(RACINE / 'outils' / 'mixage.py'), str(ep)], check=True)
    long_ = ex / f'minutes13-ep{NN}-long.mp4'
    ff('-i', video, '-i', ex / 'mix.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
       '-movflags', '+faststart', long_)

    # 2. Short
    short = None
    if (R / 'short.mp4').exists():
        subprocess.run([sys.executable, str(RACINE / 'outils' / 'mixage.py'), str(ep), '--short'], check=True)
        short = ex / f'minutes13-ep{NN}-short.mp4'
        ff('-i', R / 'short.mp4', '-i', ex / 'mix-short.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac',
           '-b:a', '192k', '-movflags', '+faststart', short)
        s = sonde(short)
        if s['duree'] > 60.0:   # section 2 : Short de 60 s au plus
            # d'abord couper la fin muette (0,4 s après le dernier mot), puis, s'il le faut, accélérer image et son ensemble
            mots = json.loads((ep / 'mots-short.json').read_text(encoding='utf-8'))
            garde = min(s['duree'], mots[-1]['t1'] + 0.4); vit = max(1.0, garde / 59.6)
            brut = tmp / 'short-brut.mp4'; short.rename(brut)
            ff('-t', f'{garde:.3f}', '-i', brut, '-filter_complex',
               f"[0:v]setpts=PTS/{vit:.5f},fps=30[v];[0:a]atempo={vit:.5f},afade=t=out:st={garde / vit - 0.4:.3f}:d=0.4[a]",
               '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-pix_fmt', 'yuv420p',
               '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', short)
            note = f"Short ramené de {s['duree']:.1f} s à {sonde(short)['duree']:.1f} s : fin muette coupée" + \
                   (f", accéléré de {100 * (vit - 1):.1f} % (image et voix)" if vit > 1.0005 else '')
            print(note); (ex / 'short-duree.txt').write_text(note + '\n', encoding='utf-8')
            s = sonde(short)
        if (s['w'], s['h']) != (1080, 1920):
            erreurs.append(f"Short en {s['w']}x{s['h']} au lieu de 1080x1920")
        if not 45 <= s['duree'] <= 60.05:
            erreurs.append(f"Short de {s['duree']:.1f} s (attendu : 45 à 60 s)")
    else:
        erreurs.append('short.mp4 absent')

    # 3. miniature sans texte
    from PIL import Image, ImageOps
    cand = [sb.get('miniature', {}).get('img')] + [p.get('img') for c in sb['chapitres'] for p in c['plans'] if p.get('type') == 'photo']
    src = next((ep / 'medias' / c for c in cand if c and (ep / 'medias' / c).exists()), None)
    if src:
        ImageOps.fit(Image.open(src).convert('RGB'), (1280, 720), Image.LANCZOS).save(ex / 'miniature-base.png')
    else:
        erreurs.append('miniature : aucune photo disponible (storyboard « miniature »)')

    # 4. images clés
    for s in ch['scenes']:
        if s.get('chapitre') and s['chapitre'] <= 6:
            t = (s['de'] + (s['a'] - s['de']) * 0.55) / 30
            ff('-ss', f'{t:.2f}', '-i', long_, '-frames:v', '1', '-q:v', '3', ex / 'controle' / f"cle-{s['chapitre']}-{s['nom']}.jpg")
    if short:
        d = sonde(short)['duree']
        for k, f in enumerate((0.1, 0.5, 0.9), 1):
            ff('-ss', f'{d * f:.2f}', '-i', short, '-frames:v', '1', '-q:v', '3', ex / 'controle' / f'short-{k}.jpg')

    # 5. notes
    notes = ex / 'NOTES.md'
    if not notes.exists():
        notes.write_text(f"# Épisode {NN} — notes de production\n\n", encoding='utf-8')
    auto = [f"## Compilation automatique ({ch['source']})", '',
            f"- Film : {sonde(long_)['duree']:.1f} s ; voix : {voix:.1f} s.",
            (f"- Short : {sonde(short)['duree']:.1f} s." + (' ' + (ex / 'short-duree.txt').read_text(encoding='utf-8').strip() + '.'
             if (ex / 'short-duree.txt').exists() else '')) if short else '- Short : absent.',
            '- Musique de fond et effets sonores composés en code (outils/sons.py) : aucun droit tiers.',
            '- Logo : ' + ('marque/logo.png.' if (ep / 'medias' / 'marque' / 'logo.png').exists() else 'provisoire, typographique (marque/logo.png absent).'),
            '- Reconstitutions Flora : aucune (visuels dessinés en code à la place).',
            '- Contrôles : ' + ('tous passés.' if not erreurs else 'ÉCHECS — ' + ' ; '.join(erreurs)), '']
    txt = notes.read_text(encoding='utf-8'); cut = txt.find('## Compilation automatique')
    notes.write_text((txt[:cut] if cut >= 0 else txt) + '\n'.join(auto), encoding='utf-8')
    for f in tmp.iterdir():
        f.unlink()
    tmp.rmdir()
    print('\n'.join(auto))
    if erreurs:
        sys.exit(1)


if __name__ == '__main__':
    main()
