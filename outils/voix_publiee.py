#!/usr/bin/env python3
"""Minutes 13 — réutiliser une voix off déjà générée et publiée (pré-version GitHub « voix-rNN »).

Les mp3 ne sont pas dans git. Après chaque génération Fish Audio, on note dans episodes/NN/voix/source.json
la pré-version qui les contient et l'empreinte des textes lus (script.txt, short.txt, recherche/prononciation.md).

  python outils/voix_publiee.py episodes/NN-slug --marquer voix-r3   # après une génération
  python outils/voix_publiee.py episodes/NN-slug                     # télécharge si les textes n'ont pas changé

Code de sortie : 0 = voix.mp3 et voix-short.mp3 sont en place (aucun appel Fish nécessaire), 1 = il faut générer.
Le téléchargement utilise la commande gh (GH_TOKEN dans GitHub Actions).
"""
import hashlib, json, subprocess, sys, tempfile, shutil
from pathlib import Path

FICHIERS = ['script.txt', 'short.txt', 'recherche/prononciation.md']


def empreinte(ep: Path) -> str:
    h = hashlib.sha256()
    for f in FICHIERS:
        p = ep / f
        h.update(f.encode() + b'\0' + (p.read_bytes() if p.exists() else b'') + b'\0')
    return h.hexdigest()


def main():
    args = sys.argv[1:]
    if not args:
        sys.exit(__doc__)
    ep = Path(args[0]); n = ep.name; src = ep / 'voix' / 'source.json'
    if '--marquer' in args:
        tag = args[args.index('--marquer') + 1]
        src.parent.mkdir(parents=True, exist_ok=True)
        src.write_text(json.dumps({'release': tag, 'empreinte': empreinte(ep),
                                   'fichiers': {'voix.mp3': f'{n}-voix.mp3', 'voix-short.mp3': f'{n}-voix-short.mp3'}},
                                  ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
        print(f'{src} : voix publiée dans {tag}')
        return 0
    if not src.exists():
        print(f'{n} : aucune voix publiée notée ({src} absent)'); return 1
    s = json.loads(src.read_text(encoding='utf-8'))
    if s.get('empreinte') != empreinte(ep):
        print(f'{n} : le texte a changé depuis {s.get("release")} : nouvelle génération nécessaire'); return 1
    if not (ep / 'voix' / 'voix.morceaux.json').exists():
        print(f'{n} : voix.morceaux.json absent : nouvelle génération nécessaire'); return 1
    with tempfile.TemporaryDirectory() as d:
        for local, distant in s['fichiers'].items():
            r = subprocess.run(['gh', 'release', 'download', s['release'], '-p', distant, '-D', d, '--clobber'],
                               capture_output=True, text=True)
            if r.returncode != 0 or not (Path(d) / distant).exists():
                print(f'{n} : {distant} introuvable dans {s["release"]} ({r.stderr.strip()[:200]})'); return 1
            shutil.move(str(Path(d) / distant), ep / 'voix' / local)
    print(f'{n} : voix reprise de {s["release"]} (texte inchangé, aucun appel Fish)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
