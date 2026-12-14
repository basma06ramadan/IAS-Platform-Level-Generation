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
- **Pièces :** placées au-dessus du terrain ou sur les plateformes.
- **Obstacles :** ennemis et piques placés sur des zones adaptées.

Le niveau est représenté par une liste de hauteurs pour le terrain, une liste de coordonnées pour les plateformes et une liste d'objets pour les pièces et les obstacles.

Nous avons regroupé les contraintes dans `rules.py`. Ce fichier permet de vérifier que le terrain, les plateformes et les objets respectent les règles définies.

Nous avons aussi ajouté `playability.py` pour estimer si le joueur peut atteindre la fin du niveau. Cette vérification utilise un parcours en largeur, avec des règles simplifiées pour les déplacements et les sauts.

## 3. Amélioration avec Hill Climbing

Pour évaluer la qualité des niveaux générés, nous avons défini une fonction `fitness()` qui attribue une note sur 100 points selon cinq critères :

| Critère | Points |
|---|---:|
| Variété et relief du terrain | 20 |
| Répartition des trous | 15 |
| Répartition des plateformes | 20 |
| Répartition et placement des pièces | 25 |
| Présence et répartition des obstacles | 20 |
| **Total** | **100** |

Un niveau invalide reçoit un score de -1. Cette fonction permet de comparer les niveaux valides et de guider leur amélioration avec Hill Climbing.

L'algorithme Hill Climbing effectue **2 000 tentatives de modification**. À chaque itération, il choisit au hasard une petite modification : déplacer une pièce, un obstacle, une plateforme ou un trou, ajouter un obstacle ou modifier une hauteur du terrain.

Il vérifie ensuite que le niveau respecte toujours les contraintes et reste jouable. La modification est conservée uniquement si le nouveau score est supérieur ou égal au précédent.

Pendant nos tests, nous avons remarqué que certains critères de fitness pouvaient favoriser des résultats peu intéressants. Nous avons donc ajouté un critère sur le relief du terrain et un autre sur la présence de pièces sur les plateformes.

**Résultats :** nous avons effectué 20 tests avec des niveaux différents. Dans tous ces tests, nous avons observé une augmentation du score fitness après l'application de Hill Climbing. Les niveaux obtenus sont restés valides et jouables selon les vérifications de notre programme.

## 4. Installation et exécution

Le projet a été développé en **Python 3.12**.

**Cloner le dépôt :**

```bash
git clone https://github.com/basma06ramadan/IAS-Platform-Level-Generation.git
cd IAS-Platform-Level-Generation
```

**Créer un environnement virtuel :**

```bash
python -m venv .venv
```

**Sous Windows PowerShell, activer l'environnement :**

```powershell
.\.venv\Scripts\Activate.ps1
```

**Installer les dépendances :**

```bash
python -m pip install -r requirements.txt
```

**Pour générer un niveau :**

```bash
python main.py
```

**Pour lancer Hill Climbing :**

```bash
python hill_climbing.py
```

Le programme affiche le niveau généré ainsi que les résultats des validations et de la fitness. Avec Hill Climbing, il affiche également le niveau amélioré et les scores avant et après optimisation.

## 5. Niveaux sélectionnés

Nous avons choisi trois niveaux parmi les 20 testés pour présenter différents résultats de Hill Climbing.

- **Niveau 13 – Variété du terrain :** score final de **91,97**. Le terrain présente différentes hauteurs, avec des montées, des descentes et des trous répartis dans le niveau. [Voir l'image](selected_levels/photo1_terrain_niveau13.png).

- **Niveau 11 – Répartition des éléments :** score final de **94,02**. Les plateformes sont réparties sur une grande partie de la largeur du niveau et les deux groupes de piques sont éloignés. C'est aussi le meilleur score final parmi les 20 niveaux testés. [Voir l'image](selected_levels/photo2_repartition_niveau11.png).

- **Niveau 17 – Plus forte progression :** le score passe de **45,74 à 89,08**, soit une amélioration de **43,34 points**. Nous avons choisi ce niveau car les changements sont particulièrement visibles sur le terrain, les plateformes et les obstacles. [Voir l'image](selected_levels/photo3_amelioration_niveau17.png).

Chaque image montre le niveau avant et après Hill Climbing.

## 6. Limites et améliorations possibles

Notre vérification de jouabilité utilise des règles de déplacement et de saut simplifiées, sans simuler les mouvements réels d'un personnage.

De plus, Hill Climbing peut rester bloqué dans un **optimum local**, car il n'accepte pas les modifications qui diminuent le score.

Avec plus de temps, nous aimerions donc tester le **recuit simulé**, qui permettrait d'accepter parfois une baisse temporaire du score pour essayer de trouver de meilleures solutions.

Nous pourrions aussi améliorer Hill Climbing en lui permettant d'ajouter ou de supprimer des plateformes, et de mieux contrôler la génération des trous.

## 7. Éthique et impact sociétal

- **Une IA explicable :** contrairement à un réseau de neurones, chaque décision de notre programme peut être expliquée. On sait pourquoi une modification a été acceptée ou refusée par Hill Climbing.
- **Des choix humains dans la fitness :** la fitness reflète nos propres critères d'un « bon » niveau. Pendant nos tests, Hill Climbing a exploité ces critères, par exemple avec un terrain en dents de scie qui gagnait des points sans être intéressant. Cela montre qu'un algorithme optimise ce qu'on mesure, pas forcément ce qu'on veut, et que la définition de l'objectif reste une responsabilité humaine.
- **Impact sur les métiers :** la génération automatique peut aider les concepteurs de niveaux, par exemple en produisant des brouillons ou un grand nombre de variantes, mais elle ne remplace pas leur créativité : il faut toujours un humain pour définir les règles et les critères.
- **Faible coût énergétique :** notre méthode ne demande ni données d'entraînement ni GPU. Hill Climbing s'exécute en moins d'une seconde sur un ordinateur classique.

## 8. Utilisation de l'IA

Nous avons utilisé ChatGPT et Claude comme outils d'aide pendant le projet, notamment pour comprendre certains concepts, développer et améliorer des parties du code, résoudre des difficultés et préparer la documentation.

Nous avons ensuite adapté et testé les solutions proposées afin de les intégrer à notre projet.
