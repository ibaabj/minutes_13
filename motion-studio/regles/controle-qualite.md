# Contrôle qualité avant rendu

Lance `node render.mjs scenes/film.html --mode controle`, lis le rapport, **ouvre la planche** et passe cette liste. Le rendu final n'est lancé que lorsque tout est coché ou justifié.

## Ce que le rapport vérifie tout seul

- **Q1** Images figées de plus de 0,4 s : ajoute une dérive de caméra ou une vie secondaire (M6 à M9).
- **Q2** Texte sous 20 px : agrandis-le ou supprime-le.
- **Q3** Texte hors cadre : acceptable seulement pendant une entrée ou une sortie de caméra ; sinon recompose.
- **Q4** Plans de plus de 5 s ou de moins de 1,2 s : recoupe ou fusionne.
- **Q5** Erreurs JavaScript ou fichiers manquants : zéro toléré. Une police manquante se voit par une police de remplacement à l'image.

## Ce que tu vérifies sur la planche

- **Q6** Chaque vignette est-elle compréhensible sans le son ?
- **Q7** Deux vignettes voisines ont-elles des compositions différentes ?
- **Q8** Y a-t-il un sujet clair dans chaque vignette, plus grand que tout le reste ?
- **Q9** La palette est-elle tenue d'un bout à l'autre ?
- **Q10** Un élément se chevauche-t-il avec un autre sans que ce soit voulu ?
- **Q11** Un texte est-il coupé, collé à un bord ou illisible sur son fond ?
- **Q12** Les polices sont-elles bien celles du style, avec leurs accents ?
- **Q13** Y a-t-il une vignette qui ressemble à une diapositive (titre, puces, fond uni) ? Refais ce plan.

## Ce que tu vérifies image par image

Rends 3 images autour de chaque coupe (`--mode images --images 98,100,103`) :

- **Q14** La dernière image avant la coupe est-elle en mouvement ?
- **Q15** La première image après la coupe est-elle déjà lisible (pas un écran vide) ?
- **Q16** Le sens de la caméra se conserve-t-il à travers la coupe ?
- **Q17** Un compteur affiche-t-il bien sa valeur finale exacte, sans décimale parasite ?
- **Q18** Les tracés sont-ils complets à la fin du plan ?

## Avec une voix off

- **Q19** La durée de la vidéo égale-t-elle celle de la voix, à 0,5 s près ?
- **Q20** Chaque mot clé apparaît-il à l'image du mot prononcé, à 3 images près ?
- **Q21** Les coupes tombent-elles entre deux phrases, pas au milieu d'un mot ?

## Exactitude

- **Q22** Chaque chiffre affiché est-il juste ? Refais le calcul.
- **Q23** Chaque nom, date et lieu est-il correct ? En cas de doute, vérifie ou retire.
- **Q24** Chaque image utilisée a-t-elle une source et une licence notées ?

## Après le rendu

- **Q25** Extrais une planche du fichier final (`ffmpeg -i film.mp4 -vf "fps=1,scale=320:-1,tile=6x2" -frames:v 1 final.jpg`) et regarde-la : le fichier livré est-il bien celui que tu as contrôlé ?
- **Q26** Annonce ce qui reste imparfait. Ne dis pas « c'est prêt » si un point de cette liste n'est pas tenu.
