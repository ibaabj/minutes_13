# Règles de mouvement

Valeurs à 30 images par seconde. « img » = une image. Les règles marquées **[mesuré]** viennent de l'analyse image par image de vidéos de référence ; les autres sont des principes de métier.

## Rythme des plans

- **M1** [mesuré] Un plan dure entre 2,8 et 3,6 s. Jamais plus de 5 s sans coupe ni événement majeur.
- **M2** [mesuré] Jamais moins de 1,2 s : l'œil n'a pas le temps de lire.
- **M3** Alterne les durées. Trois plans de 3,3 s à la suite créent une cadence mécanique ; vise par exemple 3,4 / 2,8 / 3,6.
- **M4** Un plan = un événement principal, plus un ou deux détails secondaires qui arrivent après lui.
- **M5** L'événement principal tombe dans le premier tiers du plan. Le reste du plan le laisse vivre.

## Jamais immobile

- **M6** [mesuré] Aucune image figée : sur 2 180 images mesurées, une seule était immobile. Tolérance : 0,4 s.
- **M7** Quand tous les éléments sont posés, la caméra continue de dériver (règle M12).
- **M8** Ajoute une vie secondaire à tout élément qui reste plus d'une seconde : rotation lente, pulsation de 2 à 4 %, parallaxe du fond, grain.
- **M9** Un fond n'est jamais plat : dégradé, halo, forme floue qui dérive, texture ou grille.

## Caméra

- **M10** [mesuré] Sortie de plan : la caméra accélère sur les 10 dernières images (zoom de 11,5 % ou glissement d'environ 120 px). `cam(..., {out: ±1})`.
- **M11** [mesuré] Entrée de plan : le plan suivant démarre dans le même sens et freine (environ 15 % sur le premier tiers). `cam(..., {inn: ±1})`. La caméra semble traverser la coupe.
- **M12** [mesuré] Entre les deux : dérive lente de 2 à 4 % par seconde. `drift: .02` à `.04`.
- **M13** Le sens se conserve à travers la coupe : sortie en zoom avant, entrée en zoom avant. Inverser le sens casse l'élan.
- **M14** Change de geste d'un plan à l'autre : zoom avant, zoom arrière, glissement latéral, bascule verticale. Pas trois fois le même.
- **M15** [mesuré] Style documentaire : un seul geste par plan, un zoom lent qui freine (environ 8 % sur le plan), sans accélération à la sortie.
- **M16** [mesuré] Style pixel : chaque plan démarre zoomé de 20 % et retombe. `punch()`.
- **M17** Quand un objet se déplace loin (courbe, trajet), la caméra le suit puis s'arrête avant lui : le monde est plus grand que le cadre.
- **M18** Le centre du zoom est le sujet du plan, pas le centre de l'écran. Règle `ox` et `oy`.
- **M19** Pas de rotation de caméra de plus de 3 degrés, sauf effet voulu.

## Coupes et transitions

- **M20** [mesuré] Coupe franche partout. Aucun fondu enchaîné.
- **M21** La coupe tombe sur le mouvement, pas à l'arrêt.
- **M22** Match cut : une forme (cercle, losange, ligne) garde sa place et sa taille d'un plan à l'autre et change de rôle. À utiliser une ou deux fois par vidéo, sur les idées qui se répondent.
- **M23** Gros plan par coupe : pour insister, coupe vers le même sujet agrandi de 150 à 300 %, sans mouvement intermédiaire.
- **M24** Entre deux plans de couleurs très différentes, la coupe franche suffit. Entre deux plans proches, change au moins l'échelle ou le cadrage.

## Entrées des éléments

- **M25** [mesuré] Un bloc apparaît en 2 à 3 images d'opacité, avec une échelle de 94,5 % à 100 % amortie et un glissement de 26 à 46 px. `enter()`.
- **M26** [mesuré] Décalage entre deux gros blocs : 7 à 8 images. Entre petits objets en série : 3 à 4 images.
- **M27** Ordre d'arrivée : du plus important au moins important, ou dans le sens de lecture. Jamais au hasard.
- **M28** Chaque élément arrive depuis une direction logique : depuis l'extérieur du groupe, ou depuis l'élément qui le « produit ».
- **M29** Un détail secondaire (étoiles, pastille, sous-titre) arrive 6 à 10 images après son bloc.
- **M30** Rien ne sort du cadre en fondu. Un élément disparaît à la coupe, ou sort par un mouvement.

## Courbes de vitesse

- **M31** Fluide : toutes les images. Saccadé : l'état est calculé sur `Math.floor(f / 3) * 3` (10 images par seconde), pour un rendu « fait main ». Le choix vaut pour toute la vidéo.
- **M32** Varie les courbes dans un même plan : une entrée amortie (`enter`), un tracé en `E.io`, un compteur linéaire puis freiné, une apparition instantanée.
- **M33** Ce qui entre freine (`E.out`, `E.expo`). Ce qui sort accélère (`E.in`). Ce qui se déplace à l'écran fait les deux (`E.io`).
- **M34** Pas de rebond élastique sur du texte ni sur des chiffres. `E.back` est réservé aux petits objets (pastilles, marqueurs, boutons).
- **M35** Aucune interpolation linéaire visible, sauf compteurs, barres de chargement et machines à écrire.

## Texte

- **M36** [mesuré] Mot par mot : un mot toutes les 3,6 images (0,12 s), chaque mot passe de flou à net en 3 images. `words()`.
- **M37** [mesuré] Pause de 8 images avant le groupe de mots à mettre en valeur.
- **M38** [mesuré] La ligne entière glisse de 120 à 140 px en freinant pendant que les mots arrivent.
- **M39** [mesuré] Machine à écrire : 1,6 caractère par image.
- **M40** Avec une voix off, les mots arrivent aux images de `plan.json` (`wordsTimed`), jamais plus de 3 images avant la voix.
- **M41** [mesuré] Cadre de sélection autour d'un mot : le premier bord se trace en accélérant sur 16 images, le reste en 10, les poignées apparaissent ensuite à une image d'écart.
- **M42** [mesuré] Surligneur : balaie le mot en 0,5 s, le texte change de couleur quand le surligneur passe.
- **M43** Un titre peut apparaître d'un bloc en 2 images ; son sous-titre se révèle ensuite en 6 à 8 images.

## Chiffres, tracés, graphiques

- **M44** [mesuré] Compteur : vitesse constante, puis freinage sur la dernière demi-seconde. `counter()`.
- **M45** [mesuré] Chute brutale : 96 % du trajet en 0,25 s, la fin en 0,75 s (décroissance exponentielle).
- **M46** Le bloc qui contient un compteur grossit légèrement pendant qu'il monte (4 à 9 %).
- **M47** Un tracé (courbe, bordure, flèche) se dessine en 0,4 à 1,2 s selon sa longueur, avec une tête visible si c'est le sujet.
- **M48** Barres d'un graphique : une toutes les 2 à 3 images, chacune monte en 9 images.
- **M49** Un anneau de progression se remplit en même temps que son chiffre, avec la même courbe.
- **M50** [mesuré] Barre de vie ou de stock : la valeur tombe d'un cran, un segment « fantôme » reste 8 images puis se vide en 10.

## Mise au point et hiérarchie

- **M51** [mesuré] Pour passer d'un sujet à un autre dans le même plan : le premier devient flou et sombre, le second reçoit un halo, en 12 images. `focus()`.
- **M52** Flou vers net à l'ouverture d'un plan : 8 à 9 images.
- **M53** Un seul point d'attention à la fois. Si deux choses bougent fort en même temps, décale l'une de 8 images.
- **M54** Impact : secousse de 4 images et flash blanc de 3 images. `shake()`.
- **M55** [mesuré] Personnage en pixel art : une pose tenue 5 images, 4 poses par cycle de marche, déplacement continu.
