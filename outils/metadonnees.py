#!/usr/bin/env python3
"""Minutes 13 — métadonnées YouTube (étape J de CLAUDE.md).

Usage :
  python outils/metadonnees.py episodes/01-louvre

Lit dans le dossier de l'épisode :
  fiche.md                      titre Notion (ligne « Titre YouTube : … »), rubrique, zone
  script.txt                    parties « ## Titre » ; le premier paragraphe de l'accroche sert de résumé par défaut
  chapitres.json                [{"n":1,"titre":"…","debut_s":3.0}, …] temps dans le FILM FINAL (écrit à l'étape D/I)
     sinon voix/voix.morceaux.json (début de chaque partie) + plan.json
  publication.json (facultatif, écrit à la main à l'étape J) :
     {"titres":[3 titres], "resume":"…", "tags":[…], "hashtags":[…], "decalage_s":3.0}
  recherche/faits.md            URLs des sources (dédoublonnées)
  medias/credits.csv, medias/credits-description.txt
Écrit export/youtube.md et signale tout dépassement (titre > 70 car., description > 5 000 car., tags > 500 car.,
chapitres non conformes : premier à 0:00, au moins 3, 10 s au moins chacun).
"""
import csv, json, re, sys, collections
from pathlib import Path

SIGNATURE = 'Le crime paie… jusqu\'au jour où il envoie la facture.'
MOTS_VIDES = set('''le la les un une des de du d l et à au aux en dans sur pour par avec sans qui que quoi dont où ce cet cette ces
son sa ses leur leurs il elle ils elles on nous vous je tu y a est sont été être avoir fait plus moins pas ne n se s qu c
mais ou donc or ni car comme tout tous toute toutes très aussi alors puis jusqu jour crime paie facture envoie'''.split())


def hms(s):
    s = int(round(s)); h, m, s = s // 3600, s % 3600 // 60, s % 60
    return f'{h}:{m:02d}:{s:02d}' if h else f'{m}:{s:02d}'


def lire(p):
    return p.read_text(encoding='utf-8') if p.exists() else ''


def parties(script):
    out, cur = [], None
    for l in script.splitlines():
        if l.startswith('## '):
            cur = {'titre': l[3:].strip(), 'texte': []}; out.append(cur)
        elif cur is not None and l.strip() and not l.startswith('#') and not l.startswith('//'):
            cur['texte'].append(re.sub(r'\[[^\]]+\]', '', l).strip())
    return out


def chapitres(ep, parts, decalage):
    f = ep / 'chapitres.json'
    if f.exists():
        d = json.loads(f.read_text())
        if isinstance(d, dict):   # format d'outils/scenes.mjs : temps du film final, intro comprise
            return [(s['debut_s'], s['titre']) for s in d['scenes'] if s.get('chapitre')]
        return [(c['debut_s'], c['titre']) for c in d]
    m = ep / 'voix' / 'voix.morceaux.json'
    if m.exists():
        M = json.loads(m.read_text()); mor = M['morceaux']; vus, out = set(), []
        if 'avant_s' in M:
            decalage = 0.0   # debut_s compte déjà le silence de tête
        for x in mor:
            if x['partie'] not in vus:
                vus.add(x['partie']); out.append((x['debut_s'] + decalage, x['titre_partie'] or f'Partie {x["partie"]}'))
        return out
    return []


def tags_auto(script, titre, rubrique, zone):
    noms = collections.Counter(m for m in re.findall(r'\b[A-ZÀ-Ý][\wÀ-ÿ\'-]{2,}(?:\s+[A-ZÀ-Ý][\wÀ-ÿ\'-]{2,})*', script)
                               if m.lower() not in MOTS_VIDES and not m.isupper())
    base = ['true crime', 'true crime français', 'documentaire', 'faits divers', 'histoire vraie', 'Minutes 13']
    if rubrique:
        base.append(rubrique.lower())
    return base + [n for n, k in noms.most_common(14) if k >= 2][:12]


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    ep = Path(sys.argv[1]); fiche = lire(ep / 'fiche.md'); script = lire(ep / 'script.txt')
    pub = json.loads(lire(ep / 'publication.json') or '{}')
    g = lambda k: (re.search(rf'^{k}\s*:\s*(.+)$', fiche, re.M) or [None, ''])[1].strip()
    titre_notion, rubrique, zone = g('Titre YouTube'), g('Rubrique'), g('Zone')
    parts = parties(script)
    decalage = pub.get('decalage_s', 3.0)
    alertes = []

    titres = (pub.get('titres') or [t for t in [titre_notion] if t])[:3]
    if len(titres) < 3:
        alertes.append(f'{3 - len(titres)} titre(s) manquant(s) : à écrire dans publication.json')
    for t in titres:
        if len(t) > 70:
            alertes.append(f'titre trop long ({len(t)} car.) : « {t} »')

    resume = pub.get('resume') or ''
    if not resume and parts:
        for ph in re.split(r'(?<=[.!?…])\s+', ' '.join(parts[0]['texte'])):
            if len(resume) + len(ph) > 450:
                break
            resume = (resume + ' ' + ph).strip()
    chs = chapitres(ep, parts, decalage)
    if chs:
        chs[0] = (0.0, chs[0][1])
        if len(chs) < 3:
            alertes.append('moins de 3 chapitres : YouTube ne les affichera pas')
        for (a, _), (b, t) in zip(chs, chs[1:]):
            if b - a < 10:
                alertes.append(f'chapitre trop court avant « {t} » ({b - a:.1f} s)')
    else:
        alertes.append('aucun chapitre : chapitres.json ou voix/voix.morceaux.json manquant')

    urls = []
    for u in re.findall(r'https?://[^\s)>\]|]+', lire(ep / 'recherche' / 'faits.md')):
        u = u.rstrip('.,;')
        if u not in urls:
            urls.append(u)
    credits = lire(ep / 'medias' / 'credits-description.txt').strip()
    flora = []
    if (ep / 'medias' / 'credits.csv').exists():
        for l in csv.DictReader(open(ep / 'medias' / 'credits.csv', encoding='utf-8')):
            if 'FLORA' in l['licence'] and '/traitees/' not in l['fichier']:
                flora.append(l)

    from urllib.parse import unquote
    entete = [resume.strip(), '']
    if chs:
        entete += ['Chapitres'] + [f'{hms(t)} {n}' for t, n in chs] + ['']
    pied = []
    if flora:
        pied += ['Reconstitutions', f'{len(flora)} plan(s) de cette vidéo sont des reconstitutions générées par IA (FLORA), '
                 'signalées à l\'écran par la mention « RECONSTITUTION ». Ce ne sont pas des images d\'archive.', '']
    pied += ['Narration : voix de synthèse. Les personnes non condamnées sont présumées innocentes.',
             'Minutes 13 raconte des affaires réelles à partir de sources publiques. Aucune méthode n\'est détaillée.', '', SIGNATURE]
    renvoi = 'Suite des sources et des crédits : commentaire épinglé.'
    blocs = [('Sources (vérifiées)', [f'- {re.sub(r"^https?://(www\\.)?", "", unquote(u))}' for u in urls]),
             ('Crédits images et vidéos', [re.sub(r'<[^>]+>|\u200e', '', unquote(l)) for l in credits.splitlines() if l.strip()])]
    # Les crédits passent avant les sources dans la description (licences CC BY / BY-SA) ;
    # ce qui dépasse 5 000 caractères part dans le commentaire épinglé.
    garde = {t: [] for t, _ in blocs}; reste = {t: [] for t, _ in blocs}
    def total():
        corps = []
        for t, _ in blocs:
            if garde[t]:
                corps += [t] + garde[t] + ['']
        if any(reste.values()):
            corps += [renvoi, '']
        return len('\n'.join(entete + corps + pied))
    for t, lignes in reversed(blocs):
        for l in lignes:
            garde[t].append(l)
            if total() + len(renvoi) + 2 > 4900:
                garde[t].pop(); reste[t].append(l)
    corps = []
    for t, _ in blocs:
        if garde[t]:
            corps += [t] + garde[t] + ['']
    if any(reste.values()):
        corps += [renvoi, '']
    description = '\n'.join(entete + corps + pied)
    commentaire = []
    for t, _ in blocs:
        if reste[t]:
            commentaire += [t + ' (suite)'] + reste[t] + ['']
    # Commentaire épinglé (10 000 car. au plus) puis, si besoin, des réponses à ce commentaire.
    morceaux, cur = [], []
    for l in commentaire:
        if len('\n'.join(cur + [l])) > 9800:
            morceaux.append('\n'.join(cur).strip()); cur = []
        cur.append(l)
    if '\n'.join(cur).strip():
        morceaux.append('\n'.join(cur).strip())
    commentaire = morceaux
    if len(description) > 5000:
        alertes.append(f'description trop longue ({len(description)} car. > 5 000)')

    tags = pub.get('tags') or tags_auto(script, titre_notion, rubrique, zone)
    tags_txt = ', '.join(dict.fromkeys(tags))
    if len(tags_txt) > 500:
        alertes.append(f'tags trop longs ({len(tags_txt)} car. > 500)')
    hashtags = (pub.get('hashtags') or ['#truecrime', '#documentaire', '#' + re.sub(r'\W', '', (rubrique or 'enquete').split()[0].lower())])[:3]

    synth = bool(flora)
    raison = (f'Oui : {len(flora)} reconstitution(s) réaliste(s) générée(s) par IA (lieux ou objets) apparaissent dans la vidéo.'
              if synth else 'Non : images d\'archive sous licence libre et animations graphiques ; aucune image réaliste générée, '
              'aucune personne réelle imitée. La narration de synthèse ne fait parler aucune personne réelle.')

    out = ['# YouTube — ' + (ep.name), '', '## Titres proposés (70 caractères au plus)']
    out += [f'{i}. {t}  ({len(t)} car.)' for i, t in enumerate(titres, 1)] + ['', '## Description', '', '```', description, '```', '',
             '## Tags', '', tags_txt, f'({len(tags_txt)} car.)', '', '## Hashtags', '', ' '.join(hashtags), '',
             '## Contenu modifié ou synthétique', '', raison, '']
    bloc = []
    for i, c in enumerate(commentaire):
        bloc += [('## Commentaire épinglé (à publier avec la vidéo)' if i == 0 else f'## Réponse {i} au commentaire épinglé'),
                 '', '```', c, '```', f'({len(c)} car.)', '']
    out[out.index('## Tags'):out.index('## Tags')] = bloc
    if alertes:
        out += ['## ⚠ À corriger', ''] + [f'- {a}' for a in alertes] + ['']
    (ep / 'export').mkdir(exist_ok=True)
    (ep / 'export' / 'youtube.md').write_text('\n'.join(out), encoding='utf-8')
    print(f"{ep / 'export' / 'youtube.md'} écrit" + (f' — {len(alertes)} alerte(s) :\n  ' + '\n  '.join(alertes) if alertes else ' — aucune alerte'))


if __name__ == '__main__':
    main()
