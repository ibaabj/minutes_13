#!/usr/bin/env python3
"""Minutes 13 — réutiliser une voix off déjà générée et publiée (pré-version GitHub « voix-rNN »).

Les mp3 ne sont pas dans git. Après chaque génération Fish Audio, on note dans episodes/NN/voix/source.json
la pré-version qui les contient et l'empreinte des textes lus (script.txt, short.txt, recherche/prononciation.md).

  python outils/voix_publiee.py episodes/NN-slug --marquer voix-r3   # après une génération
  python outils/voix_publiee.py episodes/NN-slug                     # télécharge si les textes n'ont pas changé

  python outils/voix_publiee.py episodes/NN-slug --retoucher voix-r4 # régénère les morceaux de voix/retouches.json

Code de sortie : 0 = voix.mp3 et voix-short.mp3 sont en place (aucun appel Fish nécessaire), 1 = il faut générer,
2 = en place, mais des morceaux listés dans voix/retouches.json ({"voix": [41], "voix-short": [], "motif": "..."})
n'ont pas encore été régénérés (réécoute : mots sautés par la synthèse).
Le téléchargement utilise la commande gh (GH_TOKEN dans GitHub Actions).
"""
import hashlib, json, os, subprocess, sys, tempfile, shutil
from pathlib import Path

FICHIERS = ['script.txt', 'short.txt', 'recherche/prononciation.md']


def empreinte(ep: Path) -> str:
    h = hashlib.sha256()
    for f in FICHIERS:
        p = ep / f
        h.update(f.encode() + b'\0' + (p.read_bytes() if p.exists() else b'') + b'\0')
    return h.hexdigest()


def retouches(ep: Path) -> dict:
    f = ep / 'voix' / 'retouches.json'
    if not f.exists():
        return {}
    r = json.loads(f.read_text(encoding='utf-8'))
    return {k: sorted(set(r.get(k) or [])) for k in ('voix', 'voix-short') if r.get(k)}


def retoucher(ep: Path, tag: str) -> int:
    """Régénère seulement les morceaux listés, les autres sont découpés dans la voix publiée."""
    a_faire = retouches(ep)
    sauve = ep / 'voix' / '_retouche'; sauve.mkdir(exist_ok=True)
    texte = {'voix': 'script.txt', 'voix-short': 'short.txt'}
    # chaque voix est reconstruite : morceaux listés + morceaux dont le texte a changé régénérés, les autres découpés
    for nom in texte:
        ids = a_faire.get(nom, [])
        mp3, mj = ep / 'voix' / f'{nom}.mp3', ep / 'voix' / f'{nom}.morceaux.json'
        shutil.copy(mp3, sauve / f'{nom}.mp3'); shutil.copy(mj, sauve / f'{nom}.morceaux.json')
        M = json.loads(mj.read_text(encoding='utf-8'))
        cmd = [sys.executable, str(Path(__file__).parent / 'fish_tts.py'), str(ep / texte[nom]), '--out', str(mp3),
               '--avant', str(M.get('avant_s', 0)), '--apres', str(M.get('apres_s', 0)),
               '--reprendre-de', str(sauve / f'{nom}.mp3')] + (['--regenerer', ','.join(map(str, ids))] if ids else [])
        print(' '.join(cmd[1:]), flush=True)
        if subprocess.run(cmd).returncode != 0:
            return 1
    src = ep / 'voix' / 'source.json'
    s = json.loads(src.read_text(encoding='utf-8'))
    s.update({'release': tag, 'empreinte': empreinte(ep), 'retouches': a_faire})
    src.write_text(json.dumps(s, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(f'{src} : retouches {a_faire} publiées dans {tag}')
    return 0


def main():
    args = sys.argv[1:]
    if not args:
        sys.exit(__doc__)
    ep = Path(args[0]); n = ep.name; src = ep / 'voix' / 'source.json'
    if '--retoucher' in args:
        return retoucher(ep, args[args.index('--retoucher') + 1])
    if '--marquer' in args:
        tag = args[args.index('--marquer') + 1]
        src.parent.mkdir(parents=True, exist_ok=True)
        src.write_text(json.dumps({'release': tag, 'empreinte': empreinte(ep), 'retouches': retouches(ep),
                                   'fichiers': {'voix.mp3': f'{n}-voix.mp3', 'voix-short.mp3': f'{n}-voix-short.mp3'}},
                                  ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
        print(f'{src} : voix publiée dans {tag}')
        return 0
    if not src.exists():
        print(f'{n} : aucune voix publiée notée ({src} absent)'); return 1
    s = json.loads(src.read_text(encoding='utf-8'))
    if not (ep / 'voix' / 'voix.morceaux.json').exists():
        print(f'{n} : voix.morceaux.json absent : nouvelle génération nécessaire'); return 1
    change = s.get('empreinte') != empreinte(ep)
    with tempfile.TemporaryDirectory() as d:
        for local, distant in s['fichiers'].items():
            r = subprocess.run(['gh', 'release', 'download', s['release'], '-p', distant, '-D', d, '--clobber'],
                               capture_output=True, text=True)
            if r.returncode != 0 or not (Path(d) / distant).exists():
                print(f'{n} : {distant} introuvable dans {s["release"]} ({r.stderr.strip()[:200]})'); return 1
            shutil.move(str(Path(d) / distant), ep / 'voix' / local)
    if change:
        # texte modifié : seuls les morceaux dont le texte envoyé a changé seront régénérés (--retoucher)
        print(f'{n} : le texte a changé depuis {s.get("release")} : retouche des morceaux modifiés'); return 2
    print(f'{n} : voix reprise de {s["release"]} (texte inchangé, aucun appel Fish)')
    if retouches(ep) != s.get('retouches', {}):
        print(f'{n} : morceaux à régénérer : {retouches(ep)} (voix/retouches.json)'); return 2
    return 0


if __name__ == '__main__':
    sys.exit(main())
