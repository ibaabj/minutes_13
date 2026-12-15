# Règles de design

## Composition

- **D1** Marge de sécurité : rien d'important à moins de 96 px des bords en 16:9, 120 px en haut et 260 px en bas en 9:16 (zones couvertes par les applications).
- **D2** Le sujet occupe 40 à 70 % de la largeur. Plus petit, il flotte ; plus grand, il étouffe.
- **D3** Un seul axe d'alignement par plan : tout part de la même verticale ou du même centre.
- **D4** Décentre volontairement un plan sur deux (sujet aux deux tiers) pour laisser la caméra bouger vers quelque chose.
- **D5** Laisse du vide dans la direction où le sujet va se déplacer.
- **D6** Les groupes se lisent par proximité : 16 à 24 px entre éléments d'un groupe, 64 px ou plus entre groupes.
- **D7** Une grille en mosaïque utilise des blocs de tailles différentes (un grand, deux moyens, deux petits), jamais des cases égales.
- **D8** En 9:16, empile verticalement et agrandis les textes de 30 %. Ne réutilise pas la mise en page 16:9.
- **D9** La profondeur vient de 3 couches : fond qui dérive lentement, sujet, détails au premier plan qui dérivent plus vite.

## Typographie

- **T1** Deux familles par vidéo, trois au maximum si l'une est une écriture manuscrite d'annotation.
- **T2** Tailles en 1080p : titre 84 à 170 px, texte courant 34 à 54 px, légende 22 à 28 px. Jamais sous 20 px.
- **T3** Contraste de graisse franc : un titre à 700 ou 800 contre un texte à 400 ou 500.
- **T4** Interlettrage négatif sur les grands titres (−1 à −6 px), nul ou positif sur les petites capitales.
- **T5** Une ligne de titre ne dépasse pas 28 caractères ; coupe en deux lignes par groupes de sens.
- **T6** Les chiffres importants sont 2 à 3 fois plus grands que leur unité.
- **T7** Séparateur de milliers avec une espace insécable (`fr()`), virgule décimale, unité après le nombre.
- **T8** Aligne à gauche par défaut. Centre uniquement une phrase isolée ou un chiffre seul.
- **T9** Une police manuscrite sert aux annotations et aux flèches, jamais au texte principal.
- **T10** Vérifie que la police choisie contient les accents français avant de composer.
- **T11** Pas de texte en capitales sur plus de 4 mots, sauf police conçue pour cela.

## Couleur

- **C1** Une couleur de fond, une couleur de texte, une couleur d'accent. Une quatrième seulement pour signaler un danger ou une réussite.
- **C2** L'accent couvre moins de 15 % de l'image, sauf plan en aplat voulu.
- **C3** Contraste du texte sur son fond : au moins 4,5 pour 1.
- **C4** Les fonds sombres ne sont pas noirs purs : teinte-les (bleu nuit, vert profond, brun).
- **C5** Les blancs ne sont pas purs sur fond sombre : utilise un blanc cassé accordé à la teinte.
- **C6** Vert pour ce qui monte ou réussit, rouge pour ce qui chute ou alerte : ne détourne pas ces codes.
- **C7** La palette reste la même sur toute la vidéo. Un changement de palette marque un changement de chapitre.
- **C8** Un halo lumineux reprend la couleur de l'objet qu'il entoure, flouté de 60 à 110 px, à 40–60 % d'opacité.

## Matière et finition

- **F1** Les styles « papier » et « document » portent un grain animé (`grain(.2)`) et un vignettage.
- **F2** Les styles « interface » n'ont pas de grain : dégradés propres, bordures de 1,5 à 2,5 px, rayons de 14 à 34 px.
- **F3** Une ombre portée suit la matière : dure et courte pour le papier, large et colorée pour le néon, absente en aplat.
- **F4** Les traits ont une épaisseur cohérente dans toute la vidéo : choisis-en deux (fin et épais) et tiens-les.
- **F5** Les icônes sont dessinées dans le même style que le reste (même épaisseur de trait, mêmes angles). Pas de mélange de bibliothèques.
- **F6** Une photo ou une capture est traitée pour entrer dans la palette : bichromie, niveaux de gris ou teinte.
- **F7** Les bords de papier sont déchirés (`torn()`), jamais des rectangles parfaits.
- **F8** En pixel art, tout est aligné sur la grille de pixels : un canevas basse définition agrandi sans lissage.

## Données et interfaces

- **I1** Une carte d'interface contient : un libellé, une valeur, un contexte (période, variation). Pas une valeur seule.
- **I2** Un graphique montre une seule série, ou deux si le sujet est leur comparaison.
- **I3** Mets en évidence un seul point du graphique : celui dont parle la voix.
- **I4** Les valeurs affichées sont plausibles et cohérentes entre elles (un total égale la somme de ses parties).
- **I5** Une carte géographique montre les contours voisins en trait fin pour situer, et remplit seulement les zones concernées.
