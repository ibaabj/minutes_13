# Analyse des références — EN ATTENTE

**État au 15/12/2026 : les deux vidéos de référence ne sont pas dans le dépôt.**
`references/ref-documentaire.mp4` et `references/ref-collage.mp4` sont introuvables dans l'environnement cloud.
L'analyse de la section 8.1 (mesure de chaque geste en images) ne peut donc pas encore être faite.

Dès que les fichiers sont déposés dans `references/` :
1. `bash analyse/extraire.sh` (5 img/s, 8 images autour de chaque coupe, gros plans typo/grain/vignettage) ;
2. mesure image par image de D1 à D6 et de C1 à C4, consignée ci-dessous ;
3. report des valeurs mesurées dans `motion-studio/dossier.js` et dans le style 11 (`motion-studio/styles/styles.md`), et nouveau plan d'essai si les mesures contredisent les valeurs provisoires.

## Valeurs provisoires utilisées par le plan d'essai (issues du cahier des charges et des règles [mesuré] du skill)

| Geste | Valeur provisoire | Source |
|---|---|---|
| Coupe focus, sortie | net → flou en 4 images (16 px) | cahier des charges 8.1 (3-4 images) |
| Coupe focus, entrée | flou → net en 5 images | cahier des charges 8.1 (4-5 images) |
| Machine à écrire | 1,6 caractère par image, curseur plein puis clignotant toutes les 8 images | style 11 / règle M39 [mesuré] |
| Bandeau noir | s'étire en 10 images (courbe expo) | exemple 5 du skill |
| « Chapitre N » | d'un bloc, entrée amortie en 2-3 images | M25 [mesuré], M43 |
| Titre maigre | 0,5 s (15 images) après « Chapitre N », balayage de 8 images | cahier des charges D1 |
| Cadran de chronomètre | trait depuis le chiffre en 9 images, cercle en 12, graduations à 0,8 image d'écart | à mesurer |
| Chiffres manuscrits | un caractère toutes les 2,4 images | à mesurer |
| Poussée | +7 % sur le plan, freinée, sans accélération de sortie | M15 [mesuré] (≈ 8 %) |
| Grain / vignettage | grain animé 0,22 ; vignettage ovale (72 % x 78 %), bords à 66 % de noir | style 5 / à mesurer |
| Surligneur D5 | 0,9 s (27 images) | cahier des charges D5 |
| Frontières D6 | tracées en 0,3 s (9 images) | cahier des charges D6 |
