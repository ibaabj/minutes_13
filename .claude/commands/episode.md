---
description: Produit l'épisode N de Minutes 13 de bout en bout (pipeline de la section 4 de CLAUDE.md)
argument-hint: N (numéro de l'épisode, 1 à 50)
---

Produis l'épisode **$ARGUMENTS** de Minutes 13 en suivant **exactement** la section 4 de `CLAUDE.md`, avec les règles des sections 2, 3, 5, 6, 7, 8 et 9. Relis `CLAUDE.md` avant de commencer.

Pré-requis à vérifier avant tout :
- Un seul épisode à la fois : si un autre épisode est en cours (Statut = Production sans livrables complets), signale-le et attends.
- Ordre : 1 à 10 d'abord, puis 11 à 50 dans l'ordre de N°. Si N saute un épisode non terminé, signale-le.
- `analyse/ANALYSE.md` existe et le style 11 a été validé (sinon : section 1 du cahier des charges d'abord).
- Skill motion-studio lu (SKILL.md en entier) avant la première scène de la session.

Étapes (cocher dans `episodes/NN-slug/NOTES-avancement.md` au fur et à mesure) :

A. **Fiche** — Notion, source `collection://4375ac4d-b11b-810f-ad81-000bad96ceb6`, ligne N° = $ARGUMENTS. Lis la page entière (plan, script long s'il existe, Short, « À vérifier », titre, rubrique, zone). Crée `episodes/NN-slug/` (NN sur 2 chiffres, slug court sans accents) et copie la page dans `fiche.md`.

B. **Recherche** — `recherche/faits.md` : un fait par ligne, au moins 2 sources fiables et indépendantes (titre, média, date, URL), date de vérification. Ligne « État actuel de l'affaire » (vérifiée aujourd'hui). Liste « Points incertains ». Épisodes 1 à 10 : vérifie chaque fait du script existant et liste « Ce qui a changé ».

C. **Script** — `script.txt` (7 parties : Accroche, Contexte, Le plan, Bascule, La chute, Verdict, Leçon ; 2 300 à 3 000 mots ; titre de partie sur une ligne `## Partie`), `short.txt` (130 à 160 mots), `recherche/correspondance.md` (phrase → ligne de faits.md), `recherche/prononciation.md`. Phrase signature à la fin du long.
→ **VALIDATION 1 (toujours obligatoire)** : montre faits.md (points incertains en premier), le script et le Short. **Arrête-toi et attends l'accord.**

D. **Voix** — `python outils/fish_tts.py episodes/NN-slug/script.txt --out episodes/NN-slug/voix/voix.mp3` et idem pour le Short. Puis dans `motion-studio/` : `python transcribe.py` et `node timing.mjs` → `mots.json`, `plan.json`. Réécoute (comparaison transcription / script), régénère seulement les morceaux fautifs. Découpe `plan.json` en 7 chapitres (`chapitres.json`).

E. **Storyboard** — `storyboard.md` : un tableau par chapitre (plan, durée, phrase, ce qu'on voit, geste de caméra, médias, code D1–D6 / C1–C4). En bas : % de plans collage (< 20 %) et liste des médias à trouver.
→ **VALIDATION 2** : storyboard + liste des médias. Attends l'accord (sauf « mode autonome » accordé après l'épisode 3).

F. **Médias libres** — `python outils/collecte.py …` puis `python outils/traitement.py …` (section 6). Crédits automatiques.

G. **Reconstitutions Flora** — seulement pour les trous restants. Coût estimé annoncé et accord demandé avant chaque série ; budget `FLORA_BUDGET_EPISODE_USD`.

H. **Animation** — une scène par chapitre dans `episodes/NN-slug/scenes/`, style 11 (`motion-studio/dossier.js`, `dossier.css`). Images de contrôle après chaque plan, `--mode controle` avant chaque rendu, comparaison avec `analyse/`.

I. **Rendu** — chapitre par chapitre avec la voix découpée aux temps de plan.json, concat ffmpeg ; durée = voix.mp3 ± 0,5 s ; musique facultative à −24 dB ; Short 1080x1920 recomposé ; `export/miniature-base.png` 1280x720 sans texte.

J. **Publication** — `python outils/metadonnees.py episodes/NN-slug` → `export/youtube.md`. Notion : Statut = Production, Titre YouTube, section « Sources vérifiées ». **Jamais Statut = Publié.**
→ **VALIDATION 3** : 6 images clés du film, le Short, youtube.md.

Ne dis jamais qu'une vidéo ou une voix est bonne sans l'avoir regardée ou réécoutée.
