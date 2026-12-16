#!/usr/bin/env python3
"""Minutes 13 — effets sonores et musiques de fond composés en code (libres de droits par construction).

Rien n'est téléchargé : chaque son est calculé (bruit filtré, sinusoïdes, corde pincée de Karplus-Strong),
avec une graine fixe. Même commande, même fichier, au bit près. Aucune réclamation Content ID possible.

Usage :
  python outils/sons.py sfx                                   # écrit sons/*.wav (bibliothèque d'effets)
  python outils/sons.py musique --humeur enquete --duree 300 --graine 7 --out musique/ep01-enquete.wav
  python outils/sons.py apercu                                 # sons/apercu-sfx.mp3 + musique/apercu-*.mp3 (à écouter)

Humeurs : ouverture (nappe grave + battement lent), enquete (arpège mineur feutré), tension (pulsation
cardiaque + drone dissonant), chute (descente lente, cloche lointaine), lecon (accords calmes, résolution).
"""
import argparse, subprocess, sys
from pathlib import Path
import numpy as np
from scipy.signal import butter, lfilter, sosfilt

RACINE = Path(__file__).resolve().parent.parent
SR = 48000


# ---------- briques ----------
def t_(d): return np.arange(int(d * SR)) / SR

def env(n, a=.005, r=.1, courbe=4.0):
    """Enveloppe attaque linéaire, extinction exponentielle (en s)."""
    x = np.arange(n) / SR
    e = np.minimum(1, x / max(a, 1e-4)) * np.exp(-np.maximum(0, x - a) / max(r, 1e-4) * (courbe / 4))
    return e

def bp(x, lo, hi, ordre=2):
    sos = butter(ordre, [lo / (SR / 2), min(hi / (SR / 2), .99)], btype='band', output='sos'); return sosfilt(sos, x)

def lp(x, fc, ordre=2):
    sos = butter(ordre, min(fc / (SR / 2), .99), btype='low', output='sos'); return sosfilt(sos, x)

def hp(x, fc, ordre=2):
    sos = butter(ordre, fc / (SR / 2), btype='high', output='sos'); return sosfilt(sos, x)

def norm(x, pic=.89):
    m = np.max(np.abs(x)) or 1; return x / m * pic

def reverb(x, duree=1.6, mix=.25, graine=1, clair=6000):
    """Réverbération par convolution avec une réponse impulsionnelle de bruit décroissant (salle sombre)."""
    r = np.random.default_rng(graine); n = int(duree * SR)
    ir = r.standard_normal(n) * np.exp(-np.arange(n) / SR * 6.9 / duree)
    ir = lp(ir, clair); ir[:int(.012 * SR)] *= np.linspace(0, 1, int(.012 * SR)); ir /= np.sqrt(np.sum(ir ** 2))
    from scipy.signal import fftconvolve
    w = fftconvolve(x, ir)[:len(x) + n]
    sec = np.concatenate([x, np.zeros(n)])
    w = np.pad(w, (0, len(sec) - len(w)))
    return (1 - mix) * sec + mix * w * .5

def pluck(freq, duree, graine=0, clair=.5):
    """Corde pincée (Karplus-Strong) : timbre de piano feutré / harpe."""
    r = np.random.default_rng(graine); n = int(duree * SR); p = max(2, int(SR / freq))
    buf = lp(r.uniform(-1, 1, p * 4), 1500 + 4000 * clair)[-p:].copy(); out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % p]
        buf[i % p] = .4985 * (buf[i % p] + buf[(i + 1) % p])
    return out * env(n, .002, duree * .45)

def mtof(m): return 440 * 2 ** ((m - 69) / 12)

def ecrire(x, chemin):
    chemin = Path(chemin); chemin.parent.mkdir(parents=True, exist_ok=True)
    y = np.clip(x, -1, 1); y = (y * 32767).astype('<i2')
    import wave
    with wave.open(str(chemin), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(y.tobytes())
    return chemin


# ---------- effets ----------
def frappe(g):
    """Touche de machine à écrire : clic métallique + choc sourd du marteau."""
    r = np.random.default_rng(100 + g); n = int(.09 * SR)
    clic = bp(r.standard_normal(n), 1800 + 300 * (g % 4), 6500) * env(n, .0006, .012)
    choc = np.sin(2 * np.pi * (140 + 15 * (g % 3)) * t_(.09)) * env(n, .001, .02)
    tige = bp(r.standard_normal(n), 600, 1400) * env(n, .003, .03) * .5
    return norm(clic * 1.0 + choc * .6 + tige, .8)

def retour():
    """Retour chariot : cliquetis puis petite cloche."""
    r = np.random.default_rng(9); n = int(.75 * SR); x = np.zeros(n)
    for i in range(9):
        k = int((.02 + i * .028) * SR); m = int(.012 * SR)
        x[k:k + m] += bp(r.standard_normal(m), 2000, 7000) * env(m, .0005, .004) * (.5 + .05 * i)
    k = int(.3 * SR); d = n - k
    cloche = (np.sin(2 * np.pi * 2093 * t_(d / SR)) + .4 * np.sin(2 * np.pi * 5232 * t_(d / SR))) * env(d, .001, .18)
    x[k:] += cloche * .5
    return norm(x, .7)

def feutre(duree=.7, g=0):
    """Feutre ou stylo qui écrit : grattement modulé, trait par trait."""
    r = np.random.default_rng(200 + g); n = int(duree * SR); tt = t_(duree)
    mod = .55 + .45 * np.sin(2 * np.pi * (9 + 3 * r.random()) * tt + r.random() * 6) ** 2
    x = bp(r.standard_normal(n), 2500, 9000) * mod
    fade = np.minimum(1, np.minimum(tt / .03, (duree - tt) / .08))
    return norm(x * fade, .45)

def surligneur():
    """Surligneur qui balaie une ligne en 0,9 s : souffle feutré, régulier."""
    r = np.random.default_rng(31); d = .9; n = int(d * SR); tt = t_(d)
    x = bp(r.standard_normal(n), 1200, 5000) * (1 + .15 * np.sin(2 * np.pi * 5 * tt))
    fade = np.minimum(1, np.minimum(tt / .05, (d - tt) / .12))
    return norm(x * fade, .4)

def souffle(duree=.38, g=0):
    """Coupe « focus » : souffle doux dont le filtre monte puis redescend (pas un whoosh de bande-annonce)."""
    r = np.random.default_rng(300 + g); n = int(duree * SR); x = r.standard_normal(n); out = np.zeros(n)
    blocs = 24
    for i in range(blocs):
        a, b = i * n // blocs, (i + 1) * n // blocs; k = i / (blocs - 1)
        fc = 500 + 3500 * np.sin(np.pi * k)
        out[a:b] = bp(x, fc * .6, fc * 1.6)[a:b]
    tt = t_(duree); e = np.sin(np.pi * np.clip(tt / duree, 0, 1)) ** 1.5
    return norm(out * e, .35)

def tampon():
    """Tampon encreur sur papier : choc grave + claquement."""
    r = np.random.default_rng(41); n = int(.35 * SR)
    sourd = np.sin(2 * np.pi * 70 * t_(.35) * (1 - .3 * t_(.35))) * env(n, .001, .07)
    clac = bp(r.standard_normal(n), 900, 5000) * env(n, .0005, .015)
    return norm(reverb(sourd + clac * .7, .5, .15, 4)[:int(.6 * SR)], .85)

def tictac(n_coups=4, g=0):
    """Tic-tac de chronomètre, un coup par seconde."""
    r = np.random.default_rng(51 + g); d = n_coups; x = np.zeros(int(d * SR))
    for i in range(n_coups):
        k = int(i * SR); m = int(.03 * SR)
        x[k:k + m] += bp(r.standard_normal(m), 3000 if i % 2 else 2400, 9000) * env(m, .0003, .005)
    return norm(x, .55)

def page():
    """Page de dossier qu'on tourne."""
    r = np.random.default_rng(61); d = .55; n = int(d * SR); tt = t_(d)
    crep = (r.random(n) > .996) * r.standard_normal(n) * 3
    x = bp(r.standard_normal(n) * .5 + crep, 800, 8000) * np.sin(np.pi * tt / d) ** 2
    return norm(x, .45)

def impact():
    """Révélation : coup sourd grave qui s'éteint longuement (une ou deux fois par film)."""
    r = np.random.default_rng(71); d = 2.6; n = int(d * SR); tt = t_(d)
    f = 55 * (1 - .25 * np.minimum(1, tt / .4))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .004, .7)
    x += lp(r.standard_normal(n), 300) * env(n, .002, .12) * .6
    return norm(reverb(x, 2.2, .35, 7, 2000)[:n], .9)

def onde():
    """Cercles rouges C4 : impulsion grave et douce, comme un sonar lointain."""
    d = 2.2; n = int(d * SR); tt = t_(d)
    x = (np.sin(2 * np.pi * 330 * tt) * .6 + np.sin(2 * np.pi * 165 * tt)) * env(n, .01, .35)
    return norm(reverb(x, 1.8, .45, 8, 3000)[:n], .5)

def trait(duree=.3, g=0):
    """Trait de carte ou de schéma tracé à la plume."""
    return feutre(duree, 50 + g) * .8

def projecteur(duree=4.0):
    """Projecteur de film (boucle) pour les extraits d'archives : cliquetis à 24 Hz + ronronnement."""
    r = np.random.default_rng(81); n = int(duree * SR); tt = t_(duree); x = np.zeros(n)
    for k in range(int(duree * 24)):
        a = int(k / 24 * SR); m = int(.006 * SR)
        x[a:a + m] += bp(r.standard_normal(m), 1500, 6000) * env(m, .0003, .002)
    x += lp(r.standard_normal(n), 400) * .25 + np.sin(2 * np.pi * 48 * tt) * .08
    return norm(x, .35)

def ambiance_papier(duree=6.0):
    """Fond de bureau calme : souffle très bas, pour ne jamais avoir un silence numérique."""
    r = np.random.default_rng(91); n = int(duree * SR)
    return norm(lp(r.standard_normal(n), 900) * .3, .08)

EFFETS = {
    **{f'frappe-{g}': (lambda g=g: frappe(g)) for g in range(8)},
    'retour': retour, 'feutre': feutre, 'feutre-court': lambda: feutre(.35, 1), 'surligneur': surligneur,
    **{f'souffle-{g}': (lambda g=g: souffle(.38, g)) for g in range(3)},
    'tampon': tampon, 'tictac': tictac, 'page': page, 'impact': impact, 'onde': onde,
    'trait': trait, 'projecteur': projecteur, 'ambiance-papier': ambiance_papier,
}


# ---------- musique ----------
GAMMES = {  # notes MIDI relatives (mineur naturel, dorien)
    'mineur': [0, 2, 3, 5, 7, 8, 10], 'dorien': [0, 2, 3, 5, 7, 9, 10]}
HUMEURS = {
    #           tonique, gamme, tempo (bpm), progression (degrés), pulsation, arpège, densité des notes
    'ouverture': (38, 'mineur', 64, [0, 5, 3, 4], .0, .0, .15),
    'enquete':   (45, 'dorien', 76, [0, 3, 6, 4], .0, .55, .35),
    'tension':   (40, 'mineur', 70, [0, 1, 0, 5], .9, .0, .12),
    'chute':     (43, 'mineur', 60, [0, 6, 5, 4], .0, .0, .2),
    'lecon':     (41, 'dorien', 66, [0, 3, 4, 0], .0, .25, .25),
    'grave':     (36, 'mineur', 58, [0, 5, 3, 0], .0, .0, .14),
    'calme':     (43, 'dorien', 62, [0, 3, 0, 4], .0, .2, .18),
    'ironie':    (47, 'dorien', 84, [0, 4, 3, 6], .35, .45, .3),
}

def nappe(freqs, d, graine):
    """Accord tenu : dents de scie désaccordées, filtrées très bas, qui respirent."""
    r = np.random.default_rng(graine); tt = t_(d); x = np.zeros(len(tt))
    for f in freqs:
        for det in (-.12, 0, .1):
            ph = r.random() * 2 * np.pi; ff = f * 2 ** (det / 12)
            saw = 2 * ((ff * tt + ph / (2 * np.pi)) % 1) - 1
            x += saw * .3
    x = lp(x, 700, 2) + lp(x, 1800, 2) * .15
    resp = .75 + .25 * np.sin(2 * np.pi * tt / (d * 1.3) + r.random() * 6)
    fade = np.minimum(1, np.minimum(tt / 1.2, (d - tt) / 1.4)).clip(0)
    return x * resp * fade

def ajouter(out, b, p, g):
    """Ajoute p à out à partir de l'échantillon b, en coupant ce qui dépasse (une note peut tomber après la fin)."""
    if 0 <= b < len(out):
        p = p[:len(out) - b]; out[b:b + len(p)] += p * g

def musique(humeur='enquete', duree=60.0, graine=1):
    ton, gam, bpm, prog, puls, arp, dens = HUMEURS.get(humeur, HUMEURS['enquete'])   # humeur inconnue : enquête
    r = np.random.default_rng(graine)
    ton += int(r.integers(-2, 3))                      # chaque épisode dans une tonalité un peu différente
    g = GAMMES[gam]; mesure = 4 * 60 / bpm; acc_d = mesure * 2
    n = int(duree * SR); out = np.zeros(n + 4 * SR)
    deg = lambda k: ton + 12 * (k // 7) + g[k % 7]
    i = 0; t0 = 0.0
    while t0 < duree:
        k = prog[i % len(prog)]
        notes = [deg(k) + 12, deg(k + 2) + 12, deg(k + 4) + 12, deg(k)]
        a = int(t0 * SR); bloc = nappe([mtof(m) for m in notes], acc_d + 1.4, graine * 31 + i)
        ajouter(out, a, bloc, .22)
        # arpège feutré (enquête, leçon)
        if arp:
            pas = mesure / 4
            for j in range(8):
                if r.random() < arp:
                    m = deg(k + [0, 2, 4, 7][j % 4]) + 24
                    b = int((t0 + j * pas) * SR); p = pluck(mtof(m), 1.6, graine * 97 + i * 8 + j, .3)
                    ajouter(out, b, p, .16)
        # notes isolées, rares, aiguës (piano lointain)
        if r.random() < dens:
            m = deg(k + int(r.integers(0, 7))) + 24; b = int((t0 + r.random() * mesure) * SR)
            p = pluck(mtof(m), 3.0, graine * 13 + i, .2); ajouter(out, b, p, .2)
        # pulsation cardiaque (tension)
        if puls:
            for j in range(int(acc_d * bpm / 60)):
                b = int((t0 + j * 60 / bpm) * SR)
                for dt, amp in ((0, 1), (.22, .6)):
                    c = int(dt * SR) + b; m = int(.18 * SR)
                    if c + m < len(out):
                        out[c:c + m] += np.sin(2 * np.pi * 52 * np.arange(m) / SR) * env(m, .004, .05) * .35 * amp * puls
        t0 += acc_d; i += 1
    # basse tenue sur toute la durée (drone)
    tt = np.arange(len(out)) / SR                     # même longueur que out (t_(duree + 4) pouvait faire 1 échantillon de moins)
    out += lp(np.sin(2 * np.pi * mtof(ton) * tt) + .3 * np.sin(2 * np.pi * mtof(ton + 7) * tt), 300) * .035
    out = hp(reverb(out, 3.0, .35, graine, 4500)[:n], 90, 2)
    tt = np.arange(len(out)) / SR; fade = np.minimum(1, np.minimum(tt / 3, (duree - tt) / 4)).clip(0)
    return norm(out * fade, .7)


def mp3(wav, out):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(wav), '-b:a', '160k', str(out)], check=True)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('cmd', choices=['sfx', 'musique', 'apercu'])
    ap.add_argument('--humeur', default='enquete', choices=list(HUMEURS)); ap.add_argument('--duree', type=float, default=60)
    ap.add_argument('--graine', type=int, default=1); ap.add_argument('--out')
    a = ap.parse_args()
    if a.cmd == 'sfx':
        for nom, fn in EFFETS.items(): ecrire(fn(), RACINE / 'sons' / f'{nom}.wav')
        print(f'{len(EFFETS)} effets écrits dans sons/')
    elif a.cmd == 'musique':
        out = Path(a.out or RACINE / 'musique' / f'{a.humeur}-{a.graine}.wav')
        ecrire(musique(a.humeur, a.duree, a.graine), out); print(out)
    else:
        sons = [frappe(i % 8) for i in range(14)] + [retour(), feutre(), surligneur(), souffle(), tampon(), tictac(), page(), trait(), impact(), onde(), projecteur(2)]
        gap = np.zeros(int(.35 * SR)); x = np.concatenate([np.concatenate([s, gap]) for s in sons])
        w = ecrire(x, RACINE / 'sons' / 'apercu-sfx.wav'); mp3(w, RACINE / 'sons' / 'apercu-sfx.mp3'); print(RACINE / 'sons' / 'apercu-sfx.mp3')
        for h in HUMEURS:
            w = ecrire(musique(h, 40, 1), RACINE / 'musique' / f'apercu-{h}.wav'); mp3(w, w.with_suffix('.mp3')); print(w.with_suffix('.mp3'))


if __name__ == '__main__':
    main()
