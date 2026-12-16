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
Le téléchargement utilise la commande gh (GH_TOKEN dans GitHub Actions) : d'abord la pré-version, sinon l'artefact
« voix-<épisode> » du run qui a produit la voix (source.json : « run »), gardé 90 jours. Le jeton d'Actions de ce dépôt
ne peut plus créer de pré-version (HTTP 403 depuis le passage 2) : l'artefact est la copie de référence.
"""
import hashlib, io, json, os, subprocess, sys, tempfile, shutil, zipfile
from pathlib import Path

FICHIERS = ['script.txt', 'short.txt', 'recherche/prononciation.md']


def empreinte(ep: Path) -> str:
    h = hashlib.sha256()
    for f in FICHIERS:
        p = ep / f
        h.update(f.encode() + b'\0' + (p.read_bytes() if p.exists() else b'') + b'\0')
    return h.hexdigest()


def depot() -> str:
    if os.environ.get('GITHUB_REPOSITORY'):
        return os.environ['GITHUB_REPOSITORY']
    url = subprocess.run(['git', 'remote', 'get-url', 'origin'], capture_output=True, text=True).stdout.strip()
    return url.rstrip('/').removesuffix('.git').split('github.com/')[-1].split('github.com:')[-1].split('/git/')[-1]


def origine() -> dict:
    """Run et artefact qui contiendront la voix produite maintenant (dans GitHub Actions)."""
    return {'run': os.environ['GITHUB_RUN_ID']} if os.environ.get('GITHUB_RUN_ID') else {}


def depuis_artefact(ep: Path, run: str) -> bool:
    nom = f'voix-{ep.name}'
    r = subprocess.run(['gh', 'api', f'repos/{depot()}/actions/runs/{run}/artifacts?per_page=100'], capture_output=True, text=True)
    if r.returncode != 0:
        print(f'{ep.name} : artefacts du run {run} illisibles ({r.stderr.strip()[:200]})'); return False
    art = next((a for a in json.loads(r.stdout).get('artifacts', []) if a['name'] == nom and not a.get('expired')), None)
    if not art:
        print(f'{ep.name} : artefact {nom} absent ou expiré dans le run {run}'); return False
    z = subprocess.run(['gh', 'api', f'repos/{depot()}/actions/artifacts/{art["id"]}/zip'], capture_output=True)
    if z.returncode != 0:
        print(f'{ep.name} : téléchargement de {nom} impossible'); return False
    with zipfile.ZipFile(io.BytesIO(z.stdout)) as zf:
        for local in ('voix.mp3', 'voix-short.mp3'):
            (ep / 'voix' / local).write_bytes(zf.read(f'voix/{local}'))
    print(f'{ep.name} : voix reprise de l\'artefact {nom} (run {run})')
    return True


def retouches(ep: Path) -> dict:
    f = ep / 'voix' / 'retouches.json'
    if not f.exists():
        return {}
    r = json.loads(f.read_text(encoding='utf-8'))
    out = {k: sorted(set(r.get(k) or [])) for k in ('voix', 'voix-short') if r.get(k)}
    for k, ids in (r.get('egaliser') or {}).items():   # {"egaliser": {"voix": [46]}} : volume seulement, sans appel Fish
        if ids:
            out[f'egaliser:{k}'] = sorted(set(ids))
    return out


def retoucher(ep: Path, tag: str) -> int:
    """Régénère seulement les morceaux listés, les autres sont découpés dans la voix publiée."""
    a_faire = retouches(ep)
    src = ep / 'voix' / 'source.json'
    deja = json.loads(src.read_text(encoding='utf-8')).get('retouches', {}) if src.exists() else {}
    sauve = ep / 'voix' / '_retouche'; sauve.mkdir(exist_ok=True)
    texte = {'voix': 'script.txt', 'voix-short': 'short.txt'}
    # chaque voix est reconstruite : morceaux listés + morceaux dont le texte a changé régénérés, les autres découpés
    for nom in texte:
        ids = sorted(set(a_faire.get(nom, [])) - set(deja.get(nom, [])))          # déjà régénérés : on garde la prise publiée
        egal = sorted(set(a_faire.get(f'egaliser:{nom}', [])) - set(deja.get(f'egaliser:{nom}', [])))
        mp3, mj = ep / 'voix' / f'{nom}.mp3', ep / 'voix' / f'{nom}.morceaux.json'
        shutil.copy(mp3, sauve / f'{nom}.mp3'); shutil.copy(mj, sauve / f'{nom}.morceaux.json')
        M = json.loads(mj.read_text(encoding='utf-8'))
        cmd = [sys.executable, str(Path(__file__).parent / 'fish_tts.py'), str(ep / texte[nom]), '--out', str(mp3),
               '--avant', str(M.get('avant_s', 0)), '--apres', str(M.get('apres_s', 0)),
               '--reprendre-de', str(sauve / f'{nom}.mp3')] + (['--regenerer', ','.join(map(str, ids))] if ids else [])
        if egal:
            cmd += ['--egaliser', ','.join(map(str, egal))]
        print(' '.join(cmd[1:]), flush=True)
        if subprocess.run(cmd).returncode != 0:
            return 1
    s = json.loads(src.read_text(encoding='utf-8'))
    s.update({'release': tag, **origine(), 'empreinte': empreinte(ep), 'retouches': a_faire})
    if not origine():
        s.pop('run', None)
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
        src.write_text(json.dumps({'release': tag, **origine(), 'empreinte': empreinte(ep), 'retouches': retouches(ep),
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
    ok = False
    with tempfile.TemporaryDirectory() as d:
        for local, distant in s['fichiers'].items():
            r = subprocess.run(['gh', 'release', 'download', s['release'], '-p', distant, '-D', d, '--clobber'],
                               capture_output=True, text=True)
            if r.returncode != 0 or not (Path(d) / distant).exists():
                print(f'{n} : {distant} introuvable dans la pré-version {s["release"]} ({r.stderr.strip()[:120]})'); break
            shutil.move(str(Path(d) / distant), ep / 'voix' / local)
        else:
            ok = True
    if not ok and not (s.get('run') and depuis_artefact(ep, s['run'])):
        return 1
    if change:
        # texte modifié : seuls les morceaux dont le texte envoyé a changé seront régénérés (--retoucher)
        print(f'{n} : le texte a changé depuis {s.get("release")} : retouche des morceaux modifiés'); return 2
    print(f'{n} : voix publiée reprise (texte inchangé, aucun appel Fish)')
    if retouches(ep) != s.get('retouches', {}):
        print(f'{n} : morceaux à régénérer : {retouches(ep)} (voix/retouches.json)'); return 2
    return 0


if __name__ == '__main__':
    sys.exit(main())
