#!/usr/bin/env python3
"""Minutes 13 — voix off avec Fish Audio (section 5 de CLAUDE.md).

Usage :
  python outils/fish_tts.py episodes/01-louvre/script.txt --out episodes/01-louvre/voix/voix.mp3
  python outils/fish_tts.py episodes/01-louvre/short.txt  --out episodes/01-louvre/voix/voix-short.mp3
  python outils/fish_tts.py SCRIPT --out X.mp3 --regenerer 4,7     # régénère seulement les morceaux 4 et 7
  python outils/fish_tts.py SCRIPT --out X.mp3 --reprendre-de ANCIENNE.mp3 --regenerer 41
      # sans cache local : les autres morceaux sont découpés dans la voix déjà assemblée (temps de X.morceaux.json),
      # le morceau 41 est régénéré puis ramené au volume de l'ancien. Un seul appel Fish.
  python outils/fish_tts.py --test-balises "Et là, personne ne remarque rien." --out-dir episodes/01-louvre/voix/test
  python outils/fish_tts.py SCRIPT --decoupe                         # montre le découpage, sans appel réseau

Format du script :
  - « ## Titre de partie » sépare les 7 parties (0,8 s de silence entre deux parties) ;
  - une ligne vide sépare les paragraphes (0,35 s de silence) ;
  - « # Titre » (un seul dièse) et les lignes commençant par « // » ne sont pas lues ;
  - balises d'émotion entre crochets permises : [softly] … (avec parcimonie) ;
  - « [pause] » insère 0,6 s de silence réel à cet endroit (coupe le morceau en deux).

Prononciation : si recherche/prononciation.md existe à côté du script (ou --prononciation), chaque ligne
de tableau « | Nom | Écriture pour la voix | … » remplace le nom par son écriture phonétique avant l'envoi.

Cache : voix/cache/<empreinte>.mp3, l'empreinte dépend du texte envoyé, de la voix et du modèle. Un morceau
dont le texte n'a pas changé n'est jamais régénéré.

Secrets : FISH_API_KEY, FISH_MODEL, FISH_VOICE_ID sont lus dans l'environnement ou dans .env, sans jamais
être affichés. Dans l'environnement cloud, la clé peut être injectée par le proxy : FISH_API_KEY peut alors
rester vide (une valeur factice est envoyée et remplacée par le proxy).
"""
import argparse, hashlib, json, os, re, subprocess, sys, time, urllib.request, urllib.error
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
API = 'https://api.fish.audio/v1/tts'
MODELE_DEFAUT, MODELE_SECOURS = 's3-pro-free', 's2.1-pro-free'
MAX_CAR = 1500
SIL_PARA, SIL_PARTIE, SIL_PAUSE = 0.35, 0.8, 0.6


def charger_env():
    env = {}
    f = RACINE / '.env'
    if f.exists():
        for l in f.read_text(encoding='utf-8').splitlines():
            m = re.match(r'\s*([A-Z0-9_]+)\s*=\s*(.*)\s*$', l)
            if m and not l.strip().startswith('#'):
                env[m.group(1)] = m.group(2).strip().strip('"').strip("'")
    for k in ('FISH_API_KEY', 'FISH_MODEL', 'FISH_VOICE_ID'):
        if os.environ.get(k):
            env[k] = os.environ[k]
    return env


def lire_prononciation(chemin):
    reps = []
    if chemin and Path(chemin).exists():
        for l in Path(chemin).read_text(encoding='utf-8').splitlines():
            c = [x.strip() for x in l.strip().strip('|').split('|')]
            if l.strip().startswith('|') and len(c) >= 2 and c[0] and c[1] and not set(c[0]) <= set('-: ') \
                    and c[0].lower() not in ('nom', 'mot', 'terme'):
                reps.append((c[0], c[1]))
    reps.sort(key=lambda r: -len(r[0]))
    return reps


def appliquer(texte, reps):
    for a, b in reps:
        texte = re.sub(r'(?<![\wÀ-ÿ])' + re.escape(a) + r'(?![\wÀ-ÿ])', b, texte)
    return texte


def couper(texte, maxi=MAX_CAR):
    """Coupe un paragraphe trop long aux fins de phrase, sans dépasser maxi caractères."""
    if len(texte) <= maxi:
        return [texte]
    phrases, out, cur = re.split(r'(?<=[.!?…])\s+', texte), [], ''
    for p in phrases:
        if cur and len(cur) + 1 + len(p) > maxi:
            out.append(cur); cur = p
        else:
            cur = (cur + ' ' + p).strip()
    if cur:
        out.append(cur)
    return out


def decouper(script, reps):
    """Renvoie la liste des morceaux : {id, partie, titre_partie, texte_script, texte_envoye, silence_apres}."""
    parties, titre, paras, buf = [], None, [], []
    def fin_para():
        if buf:
            paras.append(' '.join(buf)); buf.clear()
    for l in script.splitlines():
        s = l.strip()
        if s.startswith('## '):
            fin_para()
            if paras or titre is not None:
                parties.append((titre, paras)); paras = []
            titre = s[3:].strip(); continue
        if s.startswith('#') or s.startswith('//'):
            continue
        if not s:
            fin_para(); continue
        buf.append(s)
    fin_para()
    if paras:
        parties.append((titre, paras))
    morceaux = []
    for ip, (t, ps) in enumerate(parties):
        for iq, p in enumerate(ps):
            segments = [x.strip() for x in p.split('[pause]')]
            for isg, sg in enumerate(segments):
                if not sg:
                    continue
                for ic, c in enumerate(couper(sg)):
                    morceaux.append({'partie': ip + 1, 'titre_partie': t, 'texte_script': c,
                                     'texte_envoye': appliquer(c, reps), 'silence_apres': 0.0})
                if isg < len(segments) - 1 and morceaux:
                    morceaux[-1]['silence_apres'] = SIL_PAUSE
            if morceaux:
                morceaux[-1]['silence_apres'] = SIL_PARTIE if iq == len(ps) - 1 else SIL_PARA
    if morceaux:
        morceaux[-1]['silence_apres'] = 0.0
    for i, m in enumerate(morceaux, 1):
        m['id'] = i
    return morceaux


def empreinte(texte, voix, modele):
    return hashlib.sha256(f'{modele}\x00{voix}\x00{texte}'.encode()).hexdigest()[:20]


class ArretFish(Exception):
    pass


def appel(texte, env, modele, dest):
    corps = json.dumps({'text': texte, 'reference_id': env.get('FISH_VOICE_ID') or None, 'format': 'mp3',
                        'mp3_bitrate': 192, 'normalize': True, 'latency': 'normal'}).encode()
    cle = env.get('FISH_API_KEY') or 'injectee-par-le-proxy'
    req = urllib.request.Request(API, data=corps, method='POST', headers={
        'Authorization': f'Bearer {cle}', 'model': modele, 'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=180) as r:
        data = r.read()
    if len(data) < 1000:
        raise ArretFish(f'réponse trop courte ({len(data)} octets)')
    dest.write_bytes(data)


def synthese(texte, env, modele, dest, essais=2):
    """1 appel + 2 nouvelles tentatives au plus. 429 ou crédit : arrêt immédiat."""
    for n in range(essais + 1):
        try:
            appel(texte, env, modele, dest); return modele
        except urllib.error.HTTPError as e:
            corps = e.read()[:300].decode('utf-8', 'replace')
            if e.code == 429:
                raise ArretFish('limite de débit atteinte (HTTP 429). Arrêt : on reprendra plus tard.')
            if e.code in (401, 403):
                raise ArretFish(f'accès refusé (HTTP {e.code}) : clé absente ou invalide. Détail : {corps}')
            if e.code == 402:
                raise ArretFish(f'crédit insuffisant (HTTP 402). Détail : {corps}')
            if e.code in (400, 404, 422) and 'model' in corps.lower() and modele != MODELE_SECOURS:
                print(f'  ⚠ modèle {modele} refusé ({e.code}) : essai avec {MODELE_SECOURS}. À signaler.')
                modele = MODELE_SECOURS; continue
            if n == essais:
                raise ArretFish(f'échec HTTP {e.code} après {essais} nouvelles tentatives : {corps}')
        except (urllib.error.URLError, TimeoutError, ArretFish) as e:
            if isinstance(e, ArretFish) and 'trop courte' not in str(e):
                raise
            if n == essais:
                raise ArretFish(f'échec réseau après {essais} nouvelles tentatives : {e}')
        time.sleep(3 * (n + 1))
    raise ArretFish('échec')


def sonie(f):
    """Sonie intégrée (LUFS) d'un fichier audio."""
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(f), '-af', 'loudnorm=print_format=json', '-f', 'null', '-'],
                       capture_output=True, text=True)
    return float(json.loads(r.stderr[r.stderr.rfind('{'):r.stderr.rfind('}') + 1])['input_i'])


def ajuster_volume(f, gain_db, dest=None):
    tmp = f.with_name(f.stem + '_vol' + f.suffix)
    codec = ['-c:a', 'pcm_s16le'] if f.suffix == '.wav' else ['-c:a', 'libmp3lame', '-b:a', '192k']
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(f), '-af', f'volume={gain_db:.2f}dB', '-ar', '44100',
                    *codec, str(tmp)], check=True)
    tmp.replace(dest or f)


def caler_sur_voisins(fichiers, k, exclus, tmp=None):
    """Ramène le morceau k à la sonie médiane de ses voisins (3 de chaque côté, hors morceaux régénérés)."""
    v = sorted(sonie(fichiers[j]) for j in range(max(0, k - 3), min(len(fichiers), k + 4)) if j != k and j not in exclus)
    if not v:
        return 0.0
    g = v[len(v) // 2] - sonie(fichiers[k])
    if abs(g) > 0.3:
        if tmp is not None:   # morceau pris du cache : copie ajustée, le cache reste intact
            dest = tmp / f'cale_{k:03d}{fichiers[k].suffix}'
            ajuster_volume(fichiers[k], g, dest=dest); fichiers[k] = dest
        else:
            ajuster_volume(fichiers[k], g)
    return g


def amorcer_cache(ancienne, morceaux_json, cache):
    """Découpe chaque morceau de la voix déjà assemblée vers cache/<empreinte>.wav (si absent du cache)."""
    M = json.loads(Path(morceaux_json).read_text(encoding='utf-8'))
    n = 0
    for m in M['morceaux']:
        h = Path(m['cache']).stem
        if (cache / f'{h}.mp3').exists() or (cache / f'{h}.wav').exists():
            continue
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(ancienne), '-ss', f"{m['debut_s']:.3f}", '-t', f"{m['duree_s']:.3f}",
                        '-ar', '44100', '-ac', '1', str(cache / f'{h}.wav')], check=True)
        n += 1
    print(f'Cache amorcé depuis {ancienne} : {n} morceaux découpés')


def duree(f):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)],
                       capture_output=True, text=True)
    return float(r.stdout.strip() or 0)


def silence(tmp, d):
    s = tmp / f'sil_{d:.2f}.wav'
    if not s.exists():
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=mono', '-t', str(d), str(s)], check=True)
    return s


def assembler(morceaux, fichiers, sortie, avant=0.0, apres=0.0):
    tmp = sortie.parent / '_assemblage'; tmp.mkdir(exist_ok=True)
    liste, t = [], 0.0
    if avant > 0:
        liste.append(silence(tmp, avant)); t += avant
    for m, f in zip(morceaux, fichiers):
        wav = tmp / f'{m["id"]:03d}.wav'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(f), '-ar', '44100', '-ac', '1', str(wav)], check=True)
        liste.append(wav)
        m['debut_s'] = round(t, 3); d = duree(wav); m['duree_s'] = round(d, 3); t += d
        if m['silence_apres'] > 0:
            liste.append(silence(tmp, m['silence_apres'])); t += m['silence_apres']
    if apres > 0:
        liste.append(silence(tmp, apres)); t += apres
    lst = tmp / 'liste.txt'
    lst.write_text(''.join(f"file '{p.resolve()}'\n" for p in liste))
    brut = tmp / 'brut.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(lst), '-c', 'copy', str(brut)], check=True)
    # loudnorm en deux passes, cible -14 LUFS
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(brut), '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json',
                        '-f', 'null', '-'], capture_output=True, text=True)
    mes = json.loads(r.stderr[r.stderr.rfind('{'):r.stderr.rfind('}') + 1])
    filtre = ('loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={input_i}:measured_TP={input_tp}:measured_LRA={input_lra}:'
              'measured_thresh={input_thresh}:offset={target_offset}:linear=true').format(**mes)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(brut), '-af', filtre, '-ar', '44100',
                    '-c:a', 'libmp3lame', '-b:a', '192k', str(sortie)], check=True)
    return t


def main():
    ap = argparse.ArgumentParser(description='Voix off Fish Audio avec cache')
    ap.add_argument('script', nargs='?')
    ap.add_argument('--out')
    ap.add_argument('--prononciation')
    ap.add_argument('--regenerer', default='', help='ids de morceaux à régénérer malgré le cache, ex. 4,7')
    ap.add_argument('--reprendre-de', help='voix déjà assemblée dont on découpe les morceaux (avec son .morceaux.json)')
    ap.add_argument('--egaliser', default='', help='ids de morceaux à ramener au volume de leurs voisins, sans appel Fish')
    ap.add_argument('--decoupe', action='store_true', help='affiche le découpage sans appel réseau')
    ap.add_argument('--test-balises', help='phrase de test : génère 3 variantes avec balises')
    ap.add_argument('--balises', default='[softly],[whispering],[serious]')
    ap.add_argument('--out-dir')
    ap.add_argument('--avant', type=float, default=0.0, help='silence de tête en s (intro logo : 3)')
    ap.add_argument('--apres', type=float, default=0.0, help='silence de queue en s (logo de fin)')
    a = ap.parse_args()
    env = charger_env()
    modele = env.get('FISH_MODEL') or MODELE_DEFAUT
    voix = env.get('FISH_VOICE_ID', '')

    if a.test_balises:
        od = Path(a.out_dir or 'voix-test'); od.mkdir(parents=True, exist_ok=True)
        variantes = [('sans', a.test_balises)] + [(b.strip('[] '), f'{b} {a.test_balises}') for b in a.balises.split(',')]
        for nom, txt in variantes:
            d = od / f'balise-{nom}.mp3'
            try:
                synthese(txt, env, modele, d); print(f'{d}  ({duree(d):.2f} s)')
            except ArretFish as e:
                sys.exit(f'Arrêt Fish Audio : {e}')
        print('Transcris chaque fichier : une balise lue à voix haute est une balise non respectée.')
        return

    if not a.script:
        ap.error('script manquant')
    script = Path(a.script)
    pron = a.prononciation or script.parent / 'recherche' / 'prononciation.md'
    morceaux = decouper(script.read_text(encoding='utf-8'), lire_prononciation(pron))
    if a.decoupe:
        for m in morceaux:
            print(f"{m['id']:3d}  partie {m['partie']}  {len(m['texte_envoye']):4d} car.  +{m['silence_apres']:.2f} s  {m['texte_envoye'][:70]}")
        return
    if not voix:
        sys.exit('FISH_VOICE_ID manquant (.env ou environnement) : la même voix doit servir à tous les épisodes.')
    sortie = Path(a.out or script.with_suffix('.mp3'))
    sortie.parent.mkdir(parents=True, exist_ok=True)
    cache = sortie.parent / 'cache'; cache.mkdir(exist_ok=True)
    forcer = {int(x) for x in a.regenerer.split(',') if x.strip()}
    if a.reprendre_de:
        anc = Path(a.reprendre_de)
        mj = anc.with_suffix('.morceaux.json')
        if not mj.exists():
            mj = sortie.with_suffix('.morceaux.json')
        amorcer_cache(anc, mj, cache)
    fichiers, nouveaux, a_caler = [], 0, []
    for m in morceaux:
        h = empreinte(m['texte_envoye'], voix, modele)
        f = cache / f'{h}.mp3'
        ancien = next((x for x in (f, cache / f'{h}.wav') if x.exists()), None)
        m['cache'] = f.name
        if ancien and m['id'] not in forcer:
            fichiers.append(ancien); continue
        ref = sonie(ancien) if ancien else None
        print(f"  morceau {m['id']}/{len(morceaux)} ({len(m['texte_envoye'])} car.)…", flush=True)
        try:
            utilise = synthese(m['texte_envoye'], env, modele, f)
        except ArretFish as e:
            json.dump(morceaux, open(sortie.with_suffix('.morceaux.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            sys.exit(f"Arrêt Fish Audio au morceau {m['id']} : {e}\nLes morceaux déjà générés restent en cache.")
        if utilise != modele:
            modele = utilise
        if ref is not None:
            # même volume que la version remplacée, pour que la retouche ne s'entende pas
            g = ref - sonie(f)
            if abs(g) > 0.3:
                ajuster_volume(f, g)
            print(f'  morceau {m["id"]} régénéré, volume ajusté de {g:+.1f} dB')
            if ancien.suffix == '.wav':
                ancien.unlink()
        elif a.reprendre_de:
            a_caler.append(len(fichiers))   # texte nouveau : pas d'ancienne version, on se cale sur les voisins
        nouveaux += 1; fichiers.append(f)
        time.sleep(1.0)
    for k in a_caler:
        print(f'  morceau {morceaux[k]["id"]} (texte nouveau) calé sur ses voisins : {caler_sur_voisins(fichiers, k, set(a_caler)):+.1f} dB')
    egal = {int(x) for x in a.egaliser.split(',') if x.strip()}
    if egal:
        tmp = sortie.parent / '_assemblage'; tmp.mkdir(exist_ok=True)
        idx = [k for k, m in enumerate(morceaux) if m['id'] in egal]
        for k in idx:
            print(f'  morceau {morceaux[k]["id"]} égalisé sur ses voisins : {caler_sur_voisins(fichiers, k, set(idx), tmp):+.1f} dB')
    total = assembler(morceaux, fichiers, sortie, a.avant, a.apres)
    json.dump({'modele': modele, 'sortie': sortie.name, 'avant_s': a.avant, 'apres_s': a.apres, 'duree_s': round(duree(sortie), 3), 'morceaux': morceaux},
              open(sortie.with_suffix('.morceaux.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'{sortie} : {len(morceaux)} morceaux ({nouveaux} générés, {len(morceaux) - nouveaux} depuis le cache), '
          f'{duree(sortie):.1f} s, normalisé à -14 LUFS, modèle {modele}')


if __name__ == '__main__':
    main()
