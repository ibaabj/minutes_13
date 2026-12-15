# Pistes de médias libres — Épisode 10 (L'évasion d'Alcatraz, 1962)

Repérées le 15/12/2026. **Rien n'est encore téléchargé** : ce sont des pistes à prendre avec `python outils/collecte.py prendre …` (étape F), en vérifiant de nouveau la licence sur la page source.
Licences acceptées (section 6) : domaine public, CC0, CC BY, CC BY-SA. Refusées : NC, ND, licence absente ou douteuse, agences de presse (AP Wirephoto, UPI Telephoto…), films de fiction, YouTube.
Rappel : les œuvres d'employés fédéraux américains (FBI, Bureau of Prisons, National Park Service, U.S. Marshals, Historic American Buildings Survey) sont dans le domaine public ({{PD-USGov}}). Morris, John et Clarence Anglin et Allen West ont été **condamnés** (avant l'évasion) : leurs photos d'identité judiciaire sont permises si elles sont du domaine public. Aucun proche vivant (neveux, sœurs) ne doit apparaître. La « photo du Brésil » (1975) est **exclue** : personnes non identifiées, droits inconnus.
Limites rencontrées : l'API de Wikimedia Commons renvoie HTTP 429 depuis cet environnement (les pages de fichiers ont été lues une par une, en texte brut) ; fbi.gov et usmarshals.gov renvoient 403 ; l'exposition virtuelle du musée d'Alcatraz du NPS a été retirée (redirection) ; l'API de la Library of Congress répond, mais lentement.

Légende de la colonne « Verdict » : **OK** = licence claire et compatible ; **à vérifier** = probablement libre, un point à confirmer ; **refusé** = ne pas utiliser.

---

## 1. Les quatre hommes (photos d'identité judiciaire)

| Titre | Source | URL de la page | Licence indiquée | Verdict |
| --- | --- | --- | --- | --- |
| Frank Morris, photo d'identité judiciaire d'Alcatraz, 1960 | Wikimedia Commons | https://commons.wikimedia.org/wiki/File:Frank_Morris.jpg | {{PD-USGov}} (« US Federal Government », 1960) | **OK**, avec réserve : aucune URL d'origine. Chercher l'original au NARA San Francisco (photos d'identification des détenus, RG 129) pour la provenance. |
| John Anglin, photo d'identité judiciaire, 1960 | Wikimedia Commons | https://commons.wikimedia.org/wiki/File:John_Anglin.jpg | {{PD-USGov}} ; source : site *America's Most Wanted* (amw.com), auteur « US Federal Government » | **à vérifier** : provenance faible (site de télévision). Préférer la version recadrée de l'avis de recherche du FBI (ligne suivante). |
| Avis de recherche du FBI pour John Anglin, 18/06/1962 (et son extrait « John Anglin 1960 Mugshot by FBI (cropped).jpg ») | Wikimedia Commons, d'après le catalogue du musée NPS (objet GOGA 18324) | https://commons.wikimedia.org/wiki/File:WantedJohnAnglin.jpg | {{PD-USGov-FBI}} | **OK**. Document d'époque parfait pour un plan D5 (document surligné). Vérifier s'il existe les avis équivalents pour Morris et Clarence dans la catégorie Commons ci-dessous. |
| Clarence Anglin, photo, vers 1962 | Wikimedia Commons (copiée en 2008 depuis l'article du FBI « A Byte Out of History ») | https://commons.wikimedia.org/wiki/File:Clarence_Anglin.jpg | {{PD-USGov}} | **OK**, mais très petite (128 x 115 px) : chercher une meilleure version (NARA, avis du FBI). |
| Allen West, photo d'identité judiciaire | Wikimedia Commons | https://commons.wikimedia.org/wiki/File:Allen_West_(criminal).jpg | CC BY-SA 4.0 « own work » d'un utilisateur, pour une photo d'identité des années 1950 | **refusé** : licence douteuse (une photo judiciaire ne peut pas être l'« œuvre personnelle » d'un contributeur de 2008). Piste : NARA San Francisco (matricules 1130 et 1335). Sinon, silhouette C1. |
| Photos d'identification des détenus d'Alcatraz (originaux) | National Archives at San Francisco, RG 129 (« prisoner identification photographs ») | https://www.archives.gov/san-francisco/finding-aids/alcatraz-alpha | Archives fédérales, domaine public | **à vérifier** : pas de téléchargement direct ; demande à faire au NARA (clé `NARA_API_KEY` pour l'API du catalogue). Matricules : Morris 1441, John Anglin 1476, Clarence Anglin 1485, West 1130 et 1335, Scott 1403. |
| Portraits vieillis par ordinateur (2012, vers 2014, 2022) et avis de recherche des Marshals | U.S. Marshals Service | https://usmarshals.gov/sites/default/files/media/document/Poster-California-Northern-Anglin-John-William.pdf (et Clarence, Morris) | Œuvre fédérale, domaine public (rendus fournis par le FBI) | **à vérifier** : HTTP 403 depuis l'environnement. Essayer la copie archivée de 2012 : https://webarchive.library.unt.edu/web/20121007015511/http:/www.usmarshals.gov/news/chron/2012/anglin-c.pdf. Ne pas utiliser les copies de médias (KTVU, PetaPixel, Fox). |
| Catégorie « June 1962 Alcatraz escape » | Wikimedia Commons | https://commons.wikimedia.org/wiki/Category:June_1962_Alcatraz_escape | variable | **à parcourir** à l'étape F (non listée en entier à cause des 429). |

## 2. Les objets de l'évasion (plans D4 inventaire, D3)

| Titre | Source | URL de la page | Licence indiquée | Verdict |
| --- | --- | --- | --- | --- |
| Tête factice trouvée dans la cellule de Morris, vue de profil, 1962 | Wikimedia Commons (source : FBI, « A Byte Out of History », 2007) | https://commons.wikimedia.org/wiki/File:Dummy_head_made_by_Frank_Morris_to_facilitate_his_escape_from_Alcatraz_in_1962.jpg | {{PD-USGov-FBI}} | **OK**. Pièce maîtresse (miniature, accroche). Détourage rembg possible pour l'inventaire D4. |
| Grille d'aération creusée dans une cellule (photo de 2009) | Wikimedia Commons | https://commons.wikimedia.org/wiki/File:Alcatraz_cell_vent.JPG | {{PD-self}} (domaine public, auteur Benlechlitner) | **OK**. |
| Le couloir technique, avec les deux trous des cellules (photo de 2010, prise à travers une vitre) | Wikimedia Commons | https://commons.wikimedia.org/wiki/File:Alcatraz_escape_utility_corridor.JPG | CC BY-SA 3.0 / GFDL (auteur Tom.k) | **OK** (CC BY-SA : créditer, partage dans les mêmes conditions). |
| Objets du musée (têtes, fausses grilles, outil, « périscope », numéro de *Popular Mechanics*) : GOGA 350, 353, 356, 375, 406, 407… | National Park Service, collection du musée de Golden Gate NRA | anciennes pages : https://www.nps.gov/museum/exhibits/alca/exb/FederalPrison/Inmates/Escapes/1962Escape/goga407_head_exb.html (retirées) ; chercher dans le catalogue NPS https://npgallery.nps.gov/ ou le Web Catalog des musées NPS | Photos NPS, en principe domaine public | **à vérifier** : pages retirées ; retrouver les images et leur mention de droits. Ne jamais montrer l'outil de façon à expliquer son usage. Le numéro de *Popular Mechanics* (mars 1962) est sous droits : **refusé** en gros plan. |
| Photos du FBI (têtes dans les lits, trous, radeau reconstitué) | FBI (fbi.gov, The Vault, compte Flickr du FBI) | https://www.fbi.gov/history/famous-cases/alcatraz-escape ; https://vault.fbi.gov/Alcatraz%20Escape | Œuvres fédérales, domaine public | **à vérifier** : fbi.gov en 403. Les copies sur Commons (catégorie ci-dessus) sont la voie la plus sûre. |

## 3. L'île et la prison

| Titre | Source | URL de la page | Licence indiquée | Verdict |
| --- | --- | --- | --- | --- |
| « Alcatraz Island, March 1962 » (diapositive Kodachrome numérisée, Angel Island au fond) | Wikimedia Commons | https://commons.wikimedia.org/wiki/File:Alcatraz_Island_March_1962.jpg | CC BY 3.0 (auteur Jdreed, « own work », scan de sa diapositive) | **OK**. Prise trois mois avant l'évasion : idéal pour l'accroche et le contexte (passée en N&B). |
| Relevés HABS du bâtiment cellulaire (« Alcatraz, Cell House », CA-1498) : photos (dont « 12. Detail of roof, looking south », « 29. View in prisoner dining room ») et plans (« Partial Basement Plan ») | Library of Congress, Historic American Buildings Survey | https://www.loc.gov/pictures/collection/hh/item/ca1498/ | HABS : domaine public (« No known restrictions ») | **OK** (à confirmer sur chaque fiche). Le toit et les plans servent pour la carte D6 et le schéma D2 du trajet. |
| Relevés HABS des autres bâtiments : centrale électrique (ca1513, près du point de départ selon le FBI), tour de garde (ca1522), maison du directeur (ca1510), bâtiment des industries (ca1511), blanchisserie (ca1512), entrepôt-boulangerie (ca1514) | Library of Congress, HABS | https://www.loc.gov/pictures/collection/hh/item/ca1513/ (et ca1510 à ca1522, ca4132) | domaine public | **OK** (à confirmer). « General view of north end of island showing industries building, water tower, power plant » : bon plan pour la rive nord-est. |
| « View of Alcatraz, San Francisco », 1937, Arnold Genthe | Library of Congress, Genthe Collection | https://www.loc.gov/item/2018718054/ | « No known restrictions on publication » | **OK** (déjà repéré pour l'épisode 2). |
| « Alcatraz Island, government prison », 1934 ; « Alcatraz Island, San Francisco Bay », 1926 ; « Alcatraz », 1938 | Library of Congress | https://www.loc.gov/item/98511032/ ; https://www.loc.gov/item/2025662645/ ; https://www.loc.gov/item/2001695056/ | fiches non lues | **à vérifier** (repérés pour l'épisode 2). |
| Angel Island, Golden Gate Bridge, Fort Point (lieux de la « bascule » et de l'évasion de Scott) | Wikimedia Commons, Library of Congress (HABS/HAER du Golden Gate Bridge et de Fort Point) | https://www.loc.gov/pictures/collection/hh/ (chercher « Fort Point », « Golden Gate Bridge ») | HABS/HAER : domaine public | **à vérifier** (non cherché en détail). |

## 4. Vidéos d'époque

| Titre | Source | URL de la page | Licence indiquée | Verdict |
| --- | --- | --- | --- | --- |
| Universal Newsreel vol. 35, release 49 (14/06/1962) : sujet « Three convicts escape Alcatraz » (« The spoon proves mightier than the bars ») | Internet Archive, collection FedFlix (copie des Archives nationales) | https://archive.org/details/200-un-v35-r49_2Mbps | Aucune licence dans les métadonnées ; les actualités Universal données aux Archives nationales sont en principe dans le domaine public | **à vérifier**, et **à faire valider** : c'est une actualité filmée (cas limite de l'interdit « journaux télévisés » de la section 6). Si accepté : extraits de 2 à 6 s de l'île et des cellules, sans visage de gardien en gros plan. Film non visionné. |
| Universal Newsreel vol. 36, release 26 (25/03/1963) : « Last prisoners leave Alcatraz » (journalistes dans les couloirs et les cellules) | Internet Archive, FedFlix | https://archive.org/details/un-un-v36-r26 | idem | **à vérifier / à faire valider** (même remarque). Idéal pour la fermeture. |
| « [Alcatraz Prison Scenes & Tom Mooney Rally] », 1938 | Internet Archive, Prelinger Archives | https://archive.org/details/0795_Alcatraz_Prison_Scenes_Tom_Mooney_Rally_10_01_04_00 | aucune licence dans les métadonnées | **à vérifier** (repéré pour l'épisode 2). |
| Films amateurs « San Francisco and Pacific Coast Highway, 1962 », « San Francisco » (1950), « Golden Gate City: San Francisco » (1939) | Internet Archive, Prelinger | https://archive.org/details/0902_HM_San_Francisco_and_Pacific_Coast_Highway_1962_02_11_16_15 ; https://archive.org/details/Golden_Gate_City_San_Francisco | Prelinger : souvent domaine public, pas toujours | **à vérifier** (regarder si la baie ou l'île apparaissent). |
| *Birdman of Alcatraz* (1962), *Escape from Alcatraz* (1979) | — | — | films sous droits | **refusé** (section 6 : films). On peut citer le film de 1979, pas en montrer d'image. |

## 5. Documents (plans D5)

| Titre | Source | URL de la page | Licence indiquée | Verdict |
| --- | --- | --- | --- | --- |
| Pages de *The Key West Citizen* (dépêches AP) des 12, 13, 15 et 18 juin 1962, 16 juillet 1962 | Library of Congress, Chronicling America | https://www.loc.gov/resource/sn83016244/1962-06-13/ed-1/?sp=4 (et les autres de faits.md, S04-S09) | Chronicling America : la LoC indique en général « no known copyright restrictions », mais pour un journal de 1962, à confirmer ; le texte est une dépêche AP | **à vérifier**. Si c'est accepté : plan D5 sur un titre (« Sharpened Spoon Is Dig-Out Tool »). **Refusé** : la photo AP Wirephoto (schéma de l'île) de la page du 12 juin (agence de presse). Solution sûre : retaper la phrase citée en Courier Prime (citation courte, sourcée). |
| Liste des anciens détenus d'Alcatraz (matricules) | NARA San Francisco | https://www.archives.gov/san-francisco/finding-aids/alcatraz-alpha | domaine public | **OK** comme source de texte ; à recomposer en D5 (les 4 matricules surlignés). |
| Lettre de 2013 signée « John Anglin » | CBS San Francisco (KPIX) | https://www.cbsnews.com/news/alcatraz-inmates-survived-infamous-1962-escape-letter-suggests | image de presse, sous droits | **refusé** : ne pas montrer le document. Citer 2 ou 3 phrases, retapées et annoncées comme citation (pas de « fausse lettre » reconstituée). |

## Manques (à combler à l'étape F, ou par Flora / dessin en code à l'étape G)

- **La baie, la nuit, sans personne** (bascule) : chercher d'abord une photo libre de la baie nocturne ; sinon Flora, « RECONSTITUTION » (eau sombre, lumières de San Francisco au loin, sans bateau ni personne).
- **L'atelier en haut du bloc cellulaire** : pas d'image libre connue ; Flora possible (ambiance de passerelle technique, tuyaux, sans objet fabriqué ni personne), ou dessin en code (schéma D2/D3 du trajet).
- **Le radeau d'imperméables** : ne **pas** générer de « faux radeau d'époque » présenté comme vrai ; préférer un pictogramme dessiné (inventaire D4) ou la photo du FBI d'une reconstitution, si elle est retrouvée avec sa licence.
- **Carte de la baie (D6)** : Alcatraz, Angel Island, Marin, San Francisco, Golden Gate, Fort Point, Treasure Island, à tracer en code (distances de faits.md F05). Fond de carte libre possible : OpenStreetMap (ODbL, à créditer) ou dessin pur.
- **Les personnes sans photo libre** (Allen West si la licence reste douteuse ; les gardiens ; la famille) : silhouette C1.
- **Projet de réouverture 2025-2026** : pas d'image du président ni des ministres nécessaire ; un plan sur un document (« 152 millions de dollars », D5 retapé) suffit.
