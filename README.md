# IAS – Platform Level Generation

**Basma RAMADAN – Mouna LAKHOUIT**  
Projet IAS – Génération de niveaux de jeux de plateformes 2D  
**Langage :** Python

## 1. Présentation du projet

Le but de ce projet est de générer automatiquement des niveaux de jeux de plateformes 2D, inspirés de Mario.

Nous avons d'abord développé un générateur basé sur des règles et des contraintes. Nous avons ensuite utilisé la méthode **Hill Climbing** pour essayer d'améliorer les niveaux obtenus.

## 2. Génération des niveaux

Notre programme génère plusieurs éléments :

- **Terrain :** colonnes de différentes hauteurs et trous de largeur limitée.
- **Plateformes :** plateformes suspendues de 2 à 4 cases, placées en respectant certaines distances et contraintes d'accessibilité.
- **Pièces :** placées sur le terrain ou sur les plateformes.
- **Obstacles :** ennemis et piques placés sur des zones adaptées.

Nous avons regroupé les contraintes dans `rules.py`. Ce fichier permet de vérifier que le terrain, les plateformes et les objets sont correctement générés.

Nous avons aussi ajouté `playability.py` pour vérifier qu'il est possible d'atteindre la fin du niveau. Cette vérification utilise un parcours en largeur, avec des règles simplifiées pour les déplacements et les sauts.

## 3. Amélioration avec Hill Climbing

Pour améliorer les niveaux générés, nous avons défini une fonction `fitness()` qui attribue une note sur 100 points selon cinq critères :

| Critère | Points |
|---|---:|
| Variété et relief du terrain | 20 |
| Répartition des trous | 15 |
| Répartition des plateformes | 20 |
| Répartition et placement des pièces | 25 |
| Présence et répartition des obstacles | 20 |
| **Total** | **100** |

Un niveau invalide reçoit un score de -1.

L'algorithme Hill Climbing effectue 2000 tentatives de modification. À chaque itération, il propose une petite modification du niveau, vérifie qu'elle respecte les contraintes et la jouabilité, puis la conserve si le score ne diminue pas.

Pendant nos tests, nous avons remarqué que certains critères de fitness pouvaient favoriser des résultats peu intéressants. Nous avons donc ajouté un critère sur le relief du terrain et un autre sur la présence de pièces sur les plateformes.

**Résultats :** nous avons effectué 20 tests avec des niveaux différents. Pour chacun, le score fitness a augmenté après l'application de Hill Climbing. Les niveaux obtenus sont restés valides et jouables selon les vérifications de notre programme.

## 4. Installation et exécution

Le projet a été développé en Python 3.12.

Cloner le dépôt :

```bash
git clone https://github.com/basma06ramadan/IAS-Platform-Level-Generation.git
cd IAS-Platform-Level-Generation
```

Créer un environnement virtuel :

```bash
python -m venv .venv
```

Sous Windows PowerShell, activer l'environnement :

```powershell
.\.venv\Scripts\Activate.ps1
```

Installer les dépendances :

```bash
python -m pip install -r requirements.txt
```
Pour générer un niveau :

```bash
python main.py
```

Pour lancer Hill Climbing :

```bash
python hill_climbing.py
```

Le programme affiche le niveau généré ainsi que les résultats des validations et de la fitness. Avec Hill Climbing, il affiche également le niveau amélioré et les scores avant et après optimisation.

## 5. Niveaux sélectionnés

Nous avons choisi trois niveaux parmi les 20 testés pour présenter différents résultats de Hill Climbing.

- **Niveau 13 – Variété du terrain :** score final de 91,97. Le terrain présente différentes hauteurs, avec des montées, des descentes et des trous répartis dans le niveau. [Voir l'image](selected_levels/photo1_terrain_niveau13.png).

- **Niveau 11 – Répartition des éléments :** score final de 94,02. Les plateformes sont réparties sur toute la largeur du niveau et les deux groupes de piques sont éloignés. C'est aussi le meilleur score final parmi les 20 niveaux testés. [Voir l'image](selected_levels/photo2_repartition_niveau11.png).

- **Niveau 17 – Plus forte progression :** le score passe de 45,74 à 89,08 (+43,34 points). Nous avons choisi ce niveau car les changements sont particulièrement visibles sur le terrain, les plateformes et les obstacles. [Voir l'image](selected_levels/photo3_amelioration_niveau17.png).

Chaque image montre le niveau avant et après Hill Climbing.


## 6. Limites et améliorations possibles

Notre vérification de jouabilité repose sur des déplacements simplifiés, sans véritable personnage ni moteur physique.

Avec plus de temps, nous aimerions tester le **recuit simulé**, qui permettrait d'accepter temporairement certaines modifications moins bonnes pour éviter de rester bloqué dans un optimum local.

Nous pourrions aussi améliorer les modifications proposées par Hill Climbing, notamment en permettant d'ajouter ou de supprimer des plateformes et de mieux contrôler le nombre de trous.

## 7. Utilisation de l'IA

Nous avons utilisé ChatGPT et Claude comme outils d'aide pendant le projet, notamment pour comprendre certains concepts, développer et améliorer des parties du code, résoudre des difficultés et préparer la documentation. Nous avons ensuite adapté et testé les solutions proposées.