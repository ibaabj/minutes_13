# Épisode 01 — Le casse des bijoux de la Couronne au Louvre (2025) — avancement

- [x] A. Fiche (Notion lue le 15/12/2026, copiée dans fiche.md)
- [x] B. Recherche (faits.md, état actuel, points incertains, ce qui a changé) — 15/12/2026
- [x] C. Script (2 522 mots, ~16,8 min), Short (145 mots), correspondance, prononciation — 15/12/2026
- [x] VALIDATION 1 accordée le 15/12/2026 (« si c'est bon et que les sources sont bien vérifiées ») ; vérification finale : grille de 2003 et « trente secondes » relues dans le compte rendu n° 42 de l'AN, formulations ajustées
- [ ] D. Voix
- [ ] E. Storyboard
- [x] VALIDATION 2 accordée le 16/12/2026 (« oui fais ce qui est bon, compile ce qu'il faut … je veux les 10 vidéos à la fin »)
- [ ] F. Médias libres
- [ ] G. Reconstitutions
- [ ] H. Animation
- [ ] I. Rendu
- [ ] J. Publication
- [ ] VALIDATION 3

## Test des balises d'émotion (section 5) — 16/12/2026
Phrase : « Et là, personne ne remarque rien. » — modèle s3-pro-free, voix « Voix de documentaire » (pré-version voix-r1).
Transcription faster-whisper (small) : les 4 variantes donnent exactement la phrase, aucune balise n'est lue à voix haute.

| Variante | Durée | Volume moyen | Effet mesuré |
|---|---|---|---|
| sans balise | 2,53 s | −21,4 dB | référence |
| [serious] | 2,69 s | −22,2 dB | quasi nul : **écartée** |
| [softly] | 3,00 s | −26,9 dB | voix plus douce et plus lente : **gardée** (avant une révélation) |
| [whispering] | 2,77 s | −29,4 dB | chuchotée : **gardée**, très rarement |

Ces mesures disent si la balise change le rendu, pas si l'intention est réussie : à réécouter (fichiers dans la pré-version voix-r1).

## Extraits vidéo — 16/12/2026
- Ajoutés au storyboard à la demande « compiler avec videos » : seine-louvre-2022 (« Sauf que dehors »), galerie-apollon-video (« À l'intérieur, il y a des visiteurs »)
- Images récentes légendées « images récentes » quand elles illustrent un moment passé ; aucune source TV, YouTube ou IA.

## Choix du 16/12/2026
- Plan de 0:22 (« Sauf que dehors… au pied de la façade ») : photo facade-louvre-seine (quai François-Mitterrand) à la place de l'extrait de la Seine au pont des Arts, qui montrait la rive d'en face. Choix validé par l'utilisateur. L'extrait seine-louvre-2022 reste dans medias/ mais n'est plus utilisé.

## VALIDATION 3 — contrôle des livrables finaux (16/12/2026)
- Livrables : artefact GitHub Actions `livrables-01-louvre` (gardé 90 jours).
- Film long : 1920x1080, 1025.17 s pour une voix de 1025.20 s ; ? LUFS ; aucun noir ni image figée détecté.
- Short : 1080x1920, 59.6 s ; -14.5 LUFS.
- Planches regardées (long : 1 image toutes les 24 s ; Short : 1 toutes les 5 s).
- À améliorer : compteurs animés : pendant la montée on lit « 1 millions » une fraction de seconde (accord du pluriel).
- youtube.md : 3 titres, description sous 5 000 caractères, suite des sources en commentaire épinglé.
- Notion : Statut = Production, Titre YouTube, section « Sources vérifiées » (16/12/2026).
- [ ] VALIDATION 3 accordée
