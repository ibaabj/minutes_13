# Minutes 13 — bible de la chaîne

Chaîne YouTube « Minutes 13 » : true crime raconté en documentaire, chaîne sans visage, en français, monétisable.
Ce fichier est relu au début de chaque session. Il contient les sections 2, 3, 4, 6, 7, 8 et 9 du cahier des charges, recopiées telles quelles, puis une section « Installation » qui décrit l'outillage.

## Outils
- Notion (MCP) : base « Épisodes », source de données `collection://4375ac4d-b11b-810f-ad81-000bad96ceb6`. Propriétés : Épisode, N°, Rubrique, Zone, Lancement, Statut (Idée / Script long / Production / Publié), Titre YouTube, Accroche Short. Les épisodes 1 à 10 ont déjà un « Script complet de l'épisode long ». Les épisodes 11 à 50 n'ont qu'un plan et un script de Short.
- Recherche web (WebSearch, WebFetch) : pour tous les faits.
- Skill motion-studio : pour toute l'animation. Le moteur est copié dans `motion-studio/` (travailler dans cette copie). Lire son SKILL.md en entier avant la première scène et respecter ses étapes, règles absolues, interdits et sa section « Droits et honnêteté ».
- Plugin Flora : seulement pour les reconstitutions (section 7). Avant le premier usage, lire les skills du plugin (flora_discover_skills) et appeler flora_get_usage.
- Fish Audio (API, modèle gratuit) : pour toutes les voix off (section 5, résumée plus bas). Clés dans `.env` ou injectées par le proxy de l'environnement cloud. Ne jamais afficher une clé ni l'écrire dans un fichier.
- ffmpeg, Python, Node : pour le reste.

---

## 2. La ligne éditoriale
- Ton : narrateur posé et précis, phrases courtes, rythme de documentaire. Humour pince-sans-rire qui vise la bêtise, l'arrogance ou l'audace des criminels, jamais les victimes. On raconte une histoire, pas un cours.
- Chaque épisode long finit par la phrase signature : « Le crime paie… jusqu'au jour où il envoie la facture. »
- Structure du film long, en 7 parties : Accroche (on ouvre sur le moment le plus fort), Contexte, Le plan, Bascule (ce qui dérape), La chute (enquête et arrestation), Verdict, Leçon (une conclusion courte et ironique).
- Durée : 15 à 20 min, soit environ 2 300 à 3 000 mots à 150 mots par minute.
- Short : 45 à 60 s (130 à 160 mots). Une accroche dans les 2 premières secondes, il s'arrête sur un suspense, puis « Le dossier complet est sur la chaîne ».
- Chaque épisode doit être vraiment différent (recherche, angle, visuels) : pas de vidéo fabriquée à la chaîne sur un modèle, à cause de la règle YouTube sur le contenu non authentique.

## 3. Règles sur les faits et les personnes (non négociables)
- Tout fait affiché ou dit (date, chiffre, nom, citation, peine) doit venir d'au moins 2 sources fiables et indépendantes : décisions de justice, communiqués officiels, grands médias, livres, archives. Wikipedia sert de point de départ, pas de source finale.
- Si les sources se contredisent, dis-le dans le script (« selon… ») ou retire le fait. N'invente jamais un détail, un dialogue ou une pensée. Une reconstitution est toujours annoncée comme telle.
- Affaires en cours ou personnes non jugées : présomption d'innocence (« suspect », « mis en examen », « présumé »), pas de nom de personne non condamnée sauf si elle est publiquement mise en cause par une autorité, et jamais sa photo ni son visage. Vérifie toujours l'état le plus récent de l'affaire et note la date de vérification.
- Personne condamnée ou historique : photo seulement si elle est sous licence libre. Pas de victime identifiable sans nécessité.
- On raconte comment c'est arrivé, pas comment le refaire : aucune méthode technique reproductible (effraction, fraude, piratage, arme).
- Aucune image de violence, de corps ou de scène choquante.

## 4. Pipeline d'un épisode (/episode N)
A. Fiche : lis la page Notion de l'épisode N (plan, Short, « À vérifier », titre, rubrique, zone). Crée episodes/NN-slug/.
B. Recherche : rassemble les faits dans recherche/faits.md, un fait par ligne avec ses sources (titre, média, date, URL) et la date de vérification. Ajoute une ligne « État actuel de l'affaire » et une liste « Points incertains ». Pour les épisodes 1 à 10, vérifie chaque fait du script existant et liste ce qui a changé.
C. Script : écris script.txt (ou mets à jour le script existant) et short.txt, selon la section 2, uniquement à partir de faits.md. Chaque phrase factuelle du script doit renvoyer à une ligne de faits.md (garde la correspondance dans recherche/correspondance.md). Écris aussi recherche/prononciation.md avec les noms difficiles et leur prononciation phonétique.
→ VALIDATION 1 : montre-moi faits.md (points incertains en premier), le script et le Short. Attends mon accord. Cette validation est toujours obligatoire.
D. Voix : génère voix.mp3 et voix-short.mp3 avec Fish Audio (section 5). Puis python transcribe.py et node timing.mjs du skill pour obtenir mots.json et plan.json. Découpe plan.json en 7 chapitres.
E. Storyboard : un tableau par chapitre (plan, durée, phrase, ce qu'on voit, geste de caméra, médias, code de référence D1 à D6 ou C1 à C4, section 8). Donne en bas le pourcentage de plans collage (moins de 20 %) et la liste des médias à trouver.
→ VALIDATION 2 : storyboard et liste des médias.
F. Médias libres : collecte et traitement (section 6).
G. Reconstitutions Flora : seulement pour les trous que la section 6 ne comble pas (section 7).
H. Animation : un fichier de scène par chapitre, style 11, avec la méthode du skill (images de contrôle après chaque plan, --mode controle avant chaque rendu, comparaison avec analyse/).
I. Rendu :
  - chapitre par chapitre, avec la voix découpée aux temps de plan.json, puis concat ffmpeg. La durée finale égale celle de voix.mp3 à 0,5 s près ;
  - musique facultative depuis musique/, à -24 dB sous la voix ;
  - Short 1080x1920 recomposé, sans recadrer (rien sous 40 px) ;
  - export/miniature-base.png en 1280x720, sans texte.
J. Publication :
  - outils/metadonnees.py produit export/youtube.md : 3 propositions de titre (70 caractères au plus), description (résumé, chapitres horodatés, sources, crédits médias, mention des reconstitutions), tags séparés par des virgules, 3 hashtags, et la réponse oui ou non à « Contenu modifié ou synthétique » avec la raison ;
  - mets à jour la page Notion : Statut = Production, Titre YouTube, et une section « Sources vérifiées ». Ne mets jamais Statut = Publié : c'est moi qui publie.
→ VALIDATION 3 : montre-moi 6 images clés du film, le Short et youtube.md.

Ordre : épisodes 1 à 10 d'abord (Lancement), puis 11 à 50 dans l'ordre de N°. Un seul épisode à la fois. Après l'épisode 3, si je dis « mode autonome », tu peux sauter la validation 2, jamais la validation 1.

## 5. Voix off avec Fish Audio (gratuit) — rappel
- API : POST https://api.fish.audio/v1/tts, en-têtes « Authorization: Bearer $FISH_API_KEY » et « model: $FISH_MODEL » (s3-pro-free). Si ce modèle est refusé, essaie s2.1-pro-free et préviens-moi. Corps : text, reference_id = $FISH_VOICE_ID (la même voix pour tous les épisodes), format mp3.
- Découpe le script par paragraphe (1 500 caractères au plus par appel). Pas plus de 2 nouvelles tentatives par morceau : en cas d'échec ou de limite de débit, arrête-toi et dis-le-moi.
- Balises d'émotion entre crochets avec parcimonie (par exemple [softly] avant une révélation). Pour le premier épisode, teste 3 balises sur une phrase et garde seulement celles que le modèle respecte. La phrase signature est dite lentement, avec une pause avant « jusqu'au jour ».
- Assemble avec 0,35 s de silence entre les paragraphes et 0,8 s entre les parties, puis normalise à -14 LUFS (loudnorm de ffmpeg).
- Réécoute : transcris voix.mp3 avec transcribe.py et compare au script. Tout mot mal prononcé ou sauté : corrige l'orthographe phonétique dans prononciation.md et régénère ce morceau seulement.
- Outil : `python outils/fish_tts.py` (voir plus bas).

## 6. Collecte d'images et d'extraits vidéo libres
- Images : Wikimedia Commons (API MediaWiki, champ extmetadata pour la licence, l'auteur et l'URL), Openverse (usage commercial et modification autorisés), Library of Congress, National Archives (NARA), Gallica, Europeana.
- Vidéos : Wikimedia Commons (webm), Internet Archive (domaine public), NARA. Pexels et Pixabay seulement si PEXELS_API_KEY est rempli.
- Licences acceptées : domaine public, CC0, CC BY, CC BY-SA. Refusées : NC, ND, licence absente ou douteuse.
- Interdit : agences de presse (AFP, Reuters, Getty…), journaux télévisés, YouTube, films, images trouvées sans licence claire.
- Tout est stocké dans medias/ (images, videos, flora, marque). Aucune URL externe dans les scènes. Garde l'original non modifié à côté de la version traitée.
- Traitement : noir et blanc contrasté, grain, vignettage. Détourage avec rembg seulement pour les inventaires d'objets. Extraits de 2 à 6 s convertis en séquences JPG à 30 img/s, affichés par une balise img qui dépend de f (pas de balise video), toujours avec un léger mouvement de caméra.
- Crédits : medias/credits.csv (fichier, titre, auteur, URL source, licence, URL de licence, modifications) et medias/credits-description.txt (« Titre — Auteur — Licence — lien »).

## 7. Reconstitutions avec Flora
- Usage autorisé : un lieu, un objet ou une ambiance d'époque dont aucune image libre n'existe (une salle de musée la nuit, une prison vue de loin, une valise de billets, un bureau des années 1920). Courts plans vidéo de 3 à 5 s possibles avec le même usage.
- Interdit : toute personne réelle reconnaissable, tout faux document, faux article, fausse photo d'archive ou fausse preuve présentés comme vrais, et toute scène violente.
- Style : décris-le dans chaque demande (photographie documentaire en noir et blanc, grain de film, lumière naturelle, sans texte, sans visage reconnaissable). Puis passe le résultat dans outils/traitement.py comme une photo.
- À l'écran, chaque plan Flora porte une petite étiquette « RECONSTITUTION » en Courier Prime.
- Coût : avant chaque série de générations, donne-moi le coût estimé et attends mon accord. Ne dépasse jamais FLORA_BUDGET_EPISODE_USD par épisode. En cas d'erreur de facturation ou de crédit, arrête Flora sans réessayer et remplace par un visuel dessiné en code.
- Note chaque génération dans credits.csv (modèle, prompt, identifiant de génération, licence « Image générée par IA — FLORA ») et liste-les dans export/NOTES.md.

## 8. Direction artistique
8.1 Références (analyse une seule fois, dans analyse/ANALYSE.md) :
- ref-documentaire.mp4 est LA référence : 80 % des plans au moins sont en pur style documentaire. Extrais 5 images par seconde, 8 images autour de chaque coupe et des gros plans sur la typo, le grain et le vignettage. Mesure chaque geste en images.
- ref-collage.mp4 est secondaire. N'en prends que les 4 touches C1 à C4, jamais ses couleurs (pas de jaune acide, pas de vert, pas de kraft en fond).
- N'en recopie aucun texte, logo, marque ni élément graphique.

Les plans de la référence documentaire :
- D1, ouverture de chapitre sur papier clair : en-tête tapé avec curseur, bandeau noir, « Chapitre N » en grasse puis le titre en maigre 0,5 s après, petit symbole tracé depuis le chiffre, flèche manuscrite et nombre écrit chiffre par chiffre, poussée lente.
- D2, schéma sur fond noir quadrillé : le titre passe du flou au net, puis des blocs blancs en pointillé tramé, numérotés 01 à 04, apparaissent un par un, reliés par des traits fins, avec une icône au-dessus de chacun.
- D3, raccord : zoom dans le schéma, bascule de mise au point en environ 4 images, puis un seul geste (par exemple un cadenas qui s'ouvre et se balance).
- D4, inventaire : objets détourés alignés sur papier quadrillé, avec une légende sur deux lignes (nom en gras, date en gris), panoramique latéral.
- D5, document : il passe du flou au net, puis très gros plan sur 3 lignes, et un surligneur noir balaie une expression en 0,9 s (texte blanc sur noir).
- D6, carte au trait : frontières tracées en 0,3 s, zones remplies en noir par vagues, symboles un par un.

Règles globales :
- Monochrome, grain papier et film, vignettage ovale fort.
- Jamais d'image figée.
- Plans de 2 à 4 s.
- Coupes « focus » : le plan sortant passe du net au flou en 3-4 images, coupe sèche, et le plan entrant passe du flou au net en 4-5 images. Jamais de fondu.

Les 4 touches collage :
- C1 : silhouette noire cernée de blanc, représentation obligatoire des personnes sans image libre ou non condamnées.
- C2 : bord de papier déchiré (torn) et ombre dure sur une photo d'archive ou une étiquette.
- C3 : une phrase clé par chapitre, tapée sur une bande de papier rouge déchirée.
- C4 : cercles rouges concentriques qui s'élargissent, 2 fois au plus par film.
Une touche collage au maximum par plan.

8.2 Style « 11. Dossier Minutes 13 », à ajouter à ta copie de styles/styles.md avec ses 7 décisions. Base : style 5 Documentaire ; ouvre exemples/5-documentaire.html comme référence de niveau.
- 16:9, 1920x1080, 30 img/s, mouvement fluide.
- Palette : papier #e6e6e3, encre #111111, gris #7d7d7a, noir #121212, un seul accent, le rouge #B3261E, sur moins de 10 % de l'image.
- Changement de chapitre : alternance fond papier clair et fond noir quadrillé, sans nouvelle couleur.
- Polices : Archivo 700 et 300, Courier Prime (machine à écrire, 1,6 caractère par image, curseur), Reenie Beanie (annotations). Rien d'autre.
- Matière : grain 0,22, vignettage ovale, quadrillage fin, pointillé tramé.
- focusCut(f, début, fin) en fonction pure, à chaque coupe.
- Formes fixes : le plan du crime en schéma D2/D3, les objets en inventaire D4, les citations et verdicts en document surligné D5, les lieux et trajets en carte D6.
- Ouverture de chaque chapitre (D1) :
  1. En-tête tapé « MINUTES 13 — DOSSIER N° 13 — PIÈCE À CONVICTION ».
  2. Bandeau noir.
  3. « Chapitre N » en Archivo 700, puis le titre en Archivo 300.
  4. Petit cadran de chronomètre tracé depuis le chiffre.
  5. Annotation manuscrite tirée du script.
- Intro de 3 s : marque/logo.png posé comme une pièce du dossier. Fin de 6 s : la phrase signature tapée sur papier, puis le logo.

## 9. Livrables de chaque épisode (dans episodes/NN-slug/export/)
- minutes13-epNN-long.mp4
- minutes13-epNN-short.mp4
- miniature-base.png
- youtube.md
- NOTES.md : reconstitutions et éléments générés, choix faits sans moi, à améliorer
- ../medias/credits.csv et ../medias/credits-description.txt
- ../recherche/faits.md

Ne me dis jamais qu'une vidéo ou une voix est bonne sans l'avoir regardée ou réécoutée. À chaque validation, montre-moi les images ou extraits concernés.

---

## Installation (outillage du dépôt)

```
CLAUDE.md                      cette bible
.claude/commands/episode.md    /episode N : pipeline complet de la section 4
motion-studio/                 copie de travail du moteur du skill (npm install déjà fait ; node_modules ignoré par git)
  styles/styles.md             copie des styles du skill + style 11 « Dossier Minutes 13 »
  dossier.js / dossier.css     bibliothèque du style 11 (focusCut, D1…D6, C1…C4)
  scenes/                      scènes de test du style
outils/fish_tts.py             voix off Fish Audio, avec cache par morceau
outils/collecte.py             recherche et téléchargement de médias libres + crédits
outils/traitement.py           palette N&B/grain/vignettage, détourage, vidéo -> JPG 30 img/s
outils/metadonnees.py          export/youtube.md à partir du script et de plan.json
analyse/ANALYSE.md             analyse des deux vidéos de référence (section 8.1)
references/                    ref-documentaire.mp4 et ref-collage.mp4 (à déposer)
marque/logo.png                logo de la chaîne (à déposer)
musique/                       musiques libres facultatives
episodes/NN-slug/              un dossier par épisode
```

Arborescence d'un épisode :
```
episodes/NN-slug/
  fiche.md                 copie de la page Notion
  script.txt  short.txt
  recherche/faits.md  recherche/correspondance.md  recherche/prononciation.md
  voix/                    morceaux + cache Fish Audio ; voix.mp3, voix-short.mp3
  mots.json  plan.json  chapitres.json  storyboard.md
  medias/images  medias/videos  medias/flora  medias/marque  medias/credits.csv  medias/credits-description.txt
  scenes/ch1.html … ch7.html, intro.html, fin.html, short.html
  export/                  livrables de la section 9
```

Règles pratiques :
- Secrets : uniquement dans `.env` (ignoré par git) ou dans les secrets réseau de l'environnement cloud. Les outils lisent `.env` sans jamais afficher les valeurs.
- Wikimedia et Openverse limitent le débit depuis les IP du cloud (HTTP 429) : collecte.py attend et réessaie avec un délai croissant, puis passe à la source suivante.
- Les gros médias et rendus (mp4, séquences JPG) ne sont pas commités : voir `.gitignore`.
- Rendu dans le cloud : `export CHROME_PATH=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome` avant `node render.mjs` (Chromium préinstallé ; ne pas réinstaller Playwright).
- Gallica (BnF) renvoie HTTP 403 depuis l'environnement cloud ; NARA et Europeana exigent une clé (`NARA_API_KEY`, `EUROPEANA_API_KEY`). Sources qui marchent sans clé : Library of Congress, Internet Archive, Wikimedia Commons et Openverse (ces deux-là avec limites de débit).
- Plan d'essai du style 11 : `motion-studio/scenes/essai-style11.html` → `analyse/essai-style11.mp4`.
