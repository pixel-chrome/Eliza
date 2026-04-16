### Entreprise :
**Entreprise de Tech qui possède plusieurs projets**



### Workflow IA :
On arrive sur la page, on choisit le projet informatique dans lequel on est, et ensuite, l'ia nous donne une explication de l'architecture puis répond aux questions si jamais on est perdu
C'est un peut le google maps du projet, surtout pour les architecture tentaculaires


### Ce que je dois faire :

**Partie A : Le "Data Ingestor" (Le Préparateur)**

Sa mission : Transformer un dossier plein de fichiers de code en une liste de "morceaux" propres et intelligents.

    Travail en solo : Créer un script qui parcourt le dossier cloné par le Backend.

    La logique : Il doit ignorer les fichiers inutiles (.git, node_modules, .png) et découper le code (Chunking).

    Le petit plus "Expert" : Il ne doit pas couper une fonction en deux. Il doit détecter le début et la fin des fonctions/classes pour que chaque morceau garde son sens.

    Le contrat : Il doit fournir en sortie un fichier JSON ou une liste d'objets : [{"file": "auth.py", "content": "def login()..."}, ...].
📥 Partie A : Le "Data Ingestor" (Le Découpeur)

Il travaille sur un script qui scanne un dossier local (il peut prendre n'importe quel petit projet sur son ordi).

    Son objectif : Réussir à sortir un fichier test_data.json qui ressemble à ça :
    [{"file": "main.py", "content": "print('hello')"}, {"file": "utils.py", "content": "def add(a,b): return a+b"}]

    Indépendance : Il s'en fiche de ce que font les autres, il doit juste perfectionner son "découpage".