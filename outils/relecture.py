#!/usr/bin/env python3
"""Minutes 13 — réécoute automatique de la voix off (section 5 de CLAUDE.md).

Compare la transcription (mots.json, transcribe.py) au script, morceau par morceau (voix/voix.morceaux.json),
et liste les morceaux où des mots sont sautés ou mal prononcés. Écrit export/relecture[-short].md.
  python outils/relecture.py episodes/01-louvre [--short] [--seuil 0.85]
Code de sortie 0 dans tous les cas : le rapport sert à décider quels morceaux régénérer
(python outils/fish_tts.py … --regenerer 12,31 après correction de recherche/prononciation.md).
Les nombres écrits en chiffres par la transcription (« 2025 » pour « deux mille vingt-cinq ») ne sont pas des erreurs :
ils sont signalés à part.
"""
import argparse, difflib, json, re, sys, unicodedata
from pathlib import Path


def norm(w):
    w = unicodedata.normalize('NFD', w.lower())
    return re.sub(r'[^a-z0-9]', '', ''.join(c for c in w if unicodedata.category(c) != 'Mn'))


def cle(w):
    """Forme de comparaison : sans accents, sans marque de pluriel ni de féminin, pour ne pas compter
    « gilets » / « gilet » ou « vendue » / « vendu » comme des fautes de lecture (inaudibles en français)."""
    return re.sub(r'(es|e|s|x|ent)$', '', w) if len(w) > 3 else w


def en_lettres(w):
    """« 9h30 » -> « neuf heures trente », « 1925 » -> « mille neuf cent vingt-cinq » (si num2words est installé)."""
    try:
        from num2words import num2words
    except ImportError:
        return [w]
    m = re.fullmatch(r'(\d+)h(\d*)', w)
    if m:
        out = num2words(int(m.group(1)), lang='fr').replace('-', ' ').split() + ['heures']
        return out + (num2words(int(m.group(2)), lang='fr').replace('-', ' ').split() if m.group(2) else [])
    if re.fullmatch(r'\d+', w):   # les décimaux (« 6,72 » dit « six millions sept cent vingt mille ») restent en chiffres : écart « ≈ »
        try:
            return num2words(int(w), lang='fr').replace('-', ' ').split()
        except Exception:
            return [w]
    return [w]


NOMBRES = None


def nombre(w):
    """Mot qui fait partie d'un nombre dit en lettres (« huit cent millions »)."""
    global NOMBRES
    if NOMBRES is None:
        NOMBRES = {cle(norm(x)) for x in ('zéro un une deux trois quatre cinq six sept huit neuf dix onze douze treize quatorze '
                                          'quinze seize vingt vingts trente quarante cinquante soixante cent cents mille '
                                          'million millions milliard milliards et virgule').split()}
    return w in NOMBRES


def mots(texte):
    """Découpe aux espaces, apostrophes et traits d'union, des deux côtés de la comparaison."""
    out = []
    texte = re.sub(r'(\d)[\s\u202f\u00a0]+(?=\d{3}\b)', r'\1', texte)   # « 300 000 » -> « 300000 »
    texte = re.sub(r'(\d)\s*,(?=\d)', r'\1,', texte)                        # « 64 ,8 » -> « 64,8 » (pas « 1441, 1476 »)
    for t in re.split(r"[\s'’\-–—]+", texte):
        t = t.lower().strip('.,;:!?«»"()…')
        if not t:
            continue
        for x in en_lettres(t.replace('%', '')):
            x = norm(x)
            if x:
                out.append(cle(x))
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('episode'); ap.add_argument('--short', action='store_true')
    ap.add_argument('--seuil', type=float, default=0.85)
    a = ap.parse_args(); ep = Path(a.episode); suf = '-short' if a.short else ''
    M = json.loads((ep / 'voix' / f'voix{suf}.morceaux.json').read_text(encoding='utf-8'))
    T = json.loads((ep / f'mots{suf}.json').read_text(encoding='utf-8'))
    lignes, a_refaire, total_ok, total = [], [], 0, 0
    for m in M['morceaux']:
        d0, d1 = m['debut_s'] - 0.3, m['debut_s'] + m['duree_s'] + 0.3
        dit = mots(' '.join(w['w'] for w in T if d0 <= (w['t0'] + w['t1']) / 2 <= d1))
        attendu = mots(re.sub(r'\[[^\]]*\]', ' ', m['texte_script']))
        dit, attendu = [w for w in dit if w], [w for w in attendu if w]
        sm = difflib.SequenceMatcher(a=attendu, b=dit, autojunk=False)
        ok = sum(b.size for b in sm.get_matching_blocks()); total_ok += ok; total += len(attendu)
        ratio = ok / max(1, len(attendu))
        ecarts = []
        for op, i1, i2, j1, j2 in sm.get_opcodes():
            if op == 'equal':
                continue
            att, ent = ' '.join(attendu[i1:i2]), ' '.join(dit[j1:j2])
            chiffres = bool(re.search(r'\d', ent)) and not re.search(r'\d', att)
            ecarts.append(('≈ ' if chiffres else '') + f'« {att or "∅"} » → « {ent or "∅"} »')
        vrais = [e for e in ecarts if not e.startswith('≈')]
        # mots sautés : 3 mots du script ou plus sans rien d'entendu en face (ou presque rien)
        saut = any(op in ('delete', 'replace') and (i2 - i1) - (j2 - j1) >= 3 and (j2 - j1) * 3 <= (i2 - i1)
                   and not re.search(r'\d', ' '.join(dit[j1:j2]))
                   and not all(nombre(w) for w in attendu[i1:i2])
                   for op, i1, i2, j1, j2 in sm.get_opcodes())
        if (ratio < a.seuil and vrais) or saut:
            a_refaire.append(m['id'])
        if ecarts:
            etat = 'mots sautés' if saut else 'à vérifier' if m['id'] in a_refaire else 'ok'
            lignes.append(f"| {m['id']} | {m['partie']} | {ratio:.0%} | {etat} | {'<br>'.join(ecarts[:6])} |")
    out = ep / 'export' / f'relecture{suf}.md'; out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(f"# Réécoute automatique — voix{suf}.mp3\n\nMots du script retrouvés dans la transcription : "
                   f"{total_ok}/{total} ({total_ok / max(1, total):.1%}). Seuil par morceau : {a.seuil:.0%}.\n\n"
                   f"Morceaux à vérifier à l'oreille puis régénérer : {', '.join(map(str, a_refaire)) or 'aucun'}\n\n"
                   "« ≈ » : nombre transcrit en chiffres, ce n'est pas une faute de lecture.\n\n"
                   "| Morceau | Partie | Mots retrouvés | État | Écarts (script → entendu) |\n|---|---|---|---|---|\n"
                   + '\n'.join(lignes) + '\n', encoding='utf-8')
    print(f'{out} : {total_ok}/{total} mots retrouvés ; à vérifier : {a_refaire or "aucun"}')


if __name__ == '__main__':
    main()
