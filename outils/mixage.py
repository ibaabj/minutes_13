#!/usr/bin/env python3
"""Minutes 13 — mixage final : voix + musique de fond (−24 dB sous la voix) + effets sonores, sortie à −14 LUFS.

Usage :
  python outils/mixage.py episodes/01-louvre                     # film long : voix/voix.mp3 -> export/mix-long.wav
  python outils/mixage.py episodes/01-louvre --short             # Short : voix/voix-short.mp3 -> export/mix-short.wav

Entrées lues dans le dossier de l'épisode :
  - voix/voix.mp3 (ou voix-short.mp3) : la voix déjà assemblée et normalisée par fish_tts.py ;
  - sons-cues.json (ou sons-cues-short.json), écrit par outils/scenes.mjs : effets à placer
    [{"t": secondes, "son": "frappe-3", "db": -20}, ...] et zones de musique
    {"musique": [{"de": s, "a": s, "humeur": "enquete"}, ...]} ;
  - musique/*.wav fournies par la personne (facultatif) : si episodes/NN/musique.txt nomme un fichier, il remplace
    la musique composée en code.
La musique composée en code (outils/sons.py) est libre de droits par construction : rien à créditer d'extérieur.
"""
import argparse, json, re, subprocess, sys, tempfile
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sons  # noqa: E402

RACINE = Path(__file__).resolve().parent.parent
SR = sons.SR


def lire(chemin):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(chemin), '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'],
                       capture_output=True, check=True)
    return np.frombuffer(r.stdout, '<f4').astype(np.float64)


def lufs(x):
    with tempfile.NamedTemporaryFile(suffix='.wav') as f:
        sons.ecrire(np.clip(x / (np.max(np.abs(x)) or 1) * .9, -1, 1), f.name)
        r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', f.name, '-af', 'ebur128', '-f', 'null', '-'],
                           capture_output=True, text=True)
        m = re.findall(r'I:\s+(-?[\d.]+) LUFS', r.stderr)
        brut = float(m[-1]) if m else -70.0
    return brut - 20 * np.log10(.9 / (np.max(np.abs(x)) or 1))   # niveau du signal d'origine


def piste_musique(zones, duree, graine, fichier=None):
    n = int(duree * SR); out = np.zeros(n)
    if fichier:                                       # musique fournie : bouclée avec fondu
        m = lire(fichier); reps = int(np.ceil(n / len(m))) + 1
        out = np.tile(m, reps)[:n]
    else:
        fondu = int(2.0 * SR)
        for i, z in enumerate(zones):
            a, b = int(z['de'] * SR), int(z['a'] * SR)
            seg = sons.musique(z['humeur'], (b - a) / SR + 2.0, graine * 10 + i)
            seg = seg[:min(len(seg), n - a)]
            rampe = np.ones(len(seg)); k = min(fondu, len(seg) // 2)
            rampe[:k] = np.linspace(0, 1, k); rampe[-k:] = np.linspace(1, 0, k)
            out[a:a + len(seg)] += seg * rampe
    fin = np.ones(n); k = int(min(4.0, duree / 4) * SR); fin[-k:] = np.linspace(1, 0, k)
    return out * fin


def mixer(dossier, short=False, ecart_db=24.0, graine=None):
    d = Path(dossier); suf = '-short' if short else ''
    voix = lire(d / 'voix' / f'voix{suf}.mp3'); duree = len(voix) / SR
    cues_f = d / f'sons-cues{suf}.json'
    cues = json.loads(cues_f.read_text()) if cues_f.exists() else {'effets': [], 'musique': [{'de': 0, 'a': duree, 'humeur': 'enquete'}]}
    m = re.match(r'(\d+)', d.name); graine = graine or (int(m.group(1)) if m else 1)
    perso = d / 'musique.txt'
    fichier = (RACINE / 'musique' / perso.read_text().strip()) if perso.exists() else None
    mus = piste_musique(cues['musique'], duree, graine, fichier)
    lv, lm = lufs(voix), lufs(mus)
    mus *= 10 ** ((lv - ecart_db - lm) / 20)          # musique à −24 dB sous la voix (section 4.I)
    fx = np.zeros(len(voix) + 3 * SR); cache = {}
    for c in cues.get('effets', []):
        nom = c['son']
        if nom not in cache:
            f = RACINE / 'sons' / f'{nom}.wav'
            if not f.exists(): subprocess.run([sys.executable, str(RACINE / 'outils' / 'sons.py'), 'sfx'], check=True)
            cache[nom] = lire(f)
        s = cache[nom] * 10 ** (c.get('db', -20) / 20); a = int(c['t'] * SR)
        if 0 <= a < len(fx): fx[a:a + len(s)] += s[:len(fx) - a]
    total = voix + mus + fx[:len(voix)]
    tmp = d / 'export' / f'mix{suf}-brut.wav'; tmp.parent.mkdir(parents=True, exist_ok=True)
    sons.ecrire(total / max(1, np.max(np.abs(total)) / .95), tmp)
    out = d / 'export' / f'mix{suf}.wav'
    # loudnorm en deux passes, comme la voix (−14 LUFS, crête −1,5 dBTP)
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(tmp), '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'],
                       capture_output=True, text=True)
    j = json.loads(r.stderr[r.stderr.rindex('{'):r.stderr.rindex('}') + 1])
    filt = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
            f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(tmp), '-af', filt, '-ar', str(SR), str(out)], check=True)
    tmp.unlink()
    print(f'{out} : {duree:.2f} s ; voix {lv:.1f} LUFS, musique {lv - ecart_db:.1f} LUFS ({len(cues.get("effets", []))} effets)')
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('episode'); ap.add_argument('--short', action='store_true')
    ap.add_argument('--ecart', type=float, default=24.0, help='écart voix/musique en dB (défaut 24)')
    a = ap.parse_args(); mixer(a.episode, a.short, a.ecart)
