"""Méthode avancée : Hill Climbing (amélioration d'un niveau existant).

Principe :
1. On part d'un niveau généré par l'approche constructive.
2. On lui donne une note avec fitness() (fitness.py, Basma).
3. On fait une petite modification au hasard parmi plusieurs possibles.
4. Si le niveau modifié reste valide et que sa note ne baisse pas,
   on garde la modification. Sinon, on revient en arrière.
5. On recommence un certain nombre de fois.

Il y a une modification pour chaque critère de la fitness :
- Variété du terrain          -> change_ground_height (monter/descendre une colonne)
- Répartition des trous       -> move_gap             (déplacer un trou)
- Répartition des plateformes -> move_platform        (déplacer une plateforme)
- Répartition des pièces      -> move_coin            (déplacer une pièce)
- Obstacles                   -> move_obstacle / add_obstacle

Un niveau est représenté par un tuple (heights, platforms, objects).
"""

import copy
import random

from fitness import fitness
from playability import is_playable
from rules import (
    COIN, ENEMY, SPIKE, OBSTACLES, LEVEL_ROWS, MAX_LEVEL_HEIGHT,
    MAX_GAP_WIDTH, platform_cells, validate_full_level,
)


def copy_level(level):
    heights, platforms, objects = level
    return list(heights), list(platforms), copy.deepcopy(objects)


# ---------------------------------------------------------------------------
# Modifications (chacune renvoie un nouveau niveau, ou None si impossible)
# ---------------------------------------------------------------------------

def move_coin(level, rng):
    """Déplace une pièce d'au plus 3 colonnes, à une hauteur où une pièce
    a le droit d'être (1 ou 2 cases au-dessus du sol ou d'une plateforme)."""
    heights, platforms, objects = copy_level(level)
    coins = [o for o in objects if o["type"] == COIN]
    if not coins:
        return None

    coin = rng.choice(coins)
    new_x = coin["x"] + rng.randint(-3, 3)
    if not 0 <= new_x < len(heights):
        return None

    possible_y = []
    if heights[new_x] > 0:
        possible_y += [heights[new_x] + 1, heights[new_x] + 2]
    for px, py in platform_cells(platforms):
        if px == new_x:
            possible_y += [py + 1, py + 2]
    possible_y = [y for y in possible_y if y < LEVEL_ROWS]
    if not possible_y:
        return None

    coin["x"] = new_x
    coin["y"] = rng.choice(possible_y)
    return heights, platforms, objects


def move_obstacle(level, rng):
    """Déplace un obstacle d'au plus 5 colonnes, posé sur le sol."""
    heights, platforms, objects = copy_level(level)
    obstacles = [o for o in objects if o["type"] in OBSTACLES]
    if not obstacles:
        return None

    obstacle = rng.choice(obstacles)
    new_x = obstacle["x"] + rng.randint(-5, 5)
    if not 0 <= new_x < len(heights) or heights[new_x] == 0:
        return None

    obstacle["x"] = new_x
    obstacle["y"] = heights[new_x]
    return heights, platforms, objects


def add_obstacle(level, rng):
    """Ajoute un obstacle, seulement s'il y en a moins de 2
    (pour ne pas remplir le niveau d'obstacles)."""
    heights, platforms, objects = copy_level(level)
    if sum(o["type"] in OBSTACLES for o in objects) >= 2:
        return None

    x = rng.randrange(len(heights))
    if heights[x] == 0:
        return None

    objects.append({"type": rng.choice([ENEMY, SPIKE]), "x": x, "y": heights[x]})
    return heights, platforms, objects


def move_platform(level, rng):
    """Déplace une plateforme entière d'au plus 3 colonnes
    (et d'au plus 1 ligne), avec les pièces posées dessus."""
    heights, platforms, objects = copy_level(level)
    if not platforms:
        return None

    # regrouper les tuiles en plateformes : tuiles voisines sur la même ligne
    groups = []
    for x, y in sorted(platforms, key=lambda p: (p[1], p[0])):
        if groups and groups[-1][-1] == (x - 1, y):
            groups[-1].append((x, y))
        else:
            groups.append([(x, y)])

    group = rng.choice(groups)
    dx = rng.randint(-3, 3)
    dy = rng.randint(-1, 1)
    if dx == 0 and dy == 0:
        return None

    # pièces posées sur cette plateforme (y compté depuis le bas)
    columns = {x for x, _ in group}
    top = MAX_LEVEL_HEIGHT - 1 - group[0][1]
    for o in objects:
        if o["type"] == COIN and o["x"] in columns and o["y"] in (top + 1, top + 2):
            o["x"] += dx
            o["y"] -= dy          # la ligne d'image descend quand y augmente

    platforms = [p for p in platforms if p not in group]
    platforms += [(x + dx, y + dy) for x, y in group]
    return heights, platforms, objects


def change_ground_height(level, rng):
    """Monte ou descend une colonne de sol d'une case,
    avec les objets posés sur cette colonne."""
    heights, platforms, objects = copy_level(level)
    x = rng.randrange(len(heights))
    if heights[x] == 0:
        return None

    delta = rng.choice([-1, 1])
    old_height = heights[x]
    heights[x] += delta

    for o in objects:
        if o["x"] == x and old_height <= o["y"] <= old_height + 2:
            o["y"] += delta
    return heights, platforms, objects


def move_gap(level, rng):
    """Déplace un trou ailleurs dans le niveau.
    L'ancien trou est rebouché à la hauteur de la colonne de gauche."""
    heights, platforms, objects = copy_level(level)
    width = len(heights)

    # trouver les trous : (début, largeur)
    gaps, x = [], 0
    while x < width:
        if heights[x] == 0:
            start = x
            while x < width and heights[x] == 0:
                x += 1
            gaps.append((start, x - start))
        else:
            x += 1
    if not gaps:
        return None

    start, gap_width = rng.choice(gaps)
    fill = heights[start - 1] if start > 0 else heights[start + gap_width]
    for c in range(start, start + gap_width):
        heights[c] = fill

    # nouvelle position (pas au début ni à la fin, comme dans generator.py)
    new_start = rng.randint(3, width - MAX_GAP_WIDTH - 1)
    new_columns = range(new_start, new_start + gap_width)
    if any(o["x"] in new_columns for o in objects):
        return None                # on ne crée pas de trou sous un objet
    for c in new_columns:
        heights[c] = 0
    return heights, platforms, objects


MODIFICATIONS = [
    move_coin,
    move_obstacle,
    add_obstacle,
    move_platform,
    change_ground_height,
    move_gap,
]


# ---------------------------------------------------------------------------
# Algorithme
# ---------------------------------------------------------------------------

def hill_climbing(heights, platforms, objects, iterations=2000, seed=None):
    """Améliore un niveau.

    Renvoie (heights, platforms, objects, note finale, historique des notes)."""
    rng = random.Random(seed)

    current = (heights, platforms, objects)
    current_score = fitness(*current)
    history = [current_score]

    for _ in range(iterations):
        modification = rng.choice(MODIFICATIONS)
        candidate = modification(current, rng)
        if candidate is None:
            continue

        # la modification doit respecter toutes les règles du niveau
        valid, _ = validate_full_level(*candidate)
        if not valid:
            continue

        # et le niveau doit rester jouable du début à la fin
        if not is_playable(*candidate):
            continue

        candidate_score = fitness(*candidate)

        # on garde la modification si la note ne baisse pas.
        # Accepter aussi une note égale permet d'avancer pas à pas
        # quand un seul pas ne suffit pas à faire monter la note.
        if candidate_score >= current_score:
            current = candidate
            current_score = candidate_score

        history.append(current_score)

    heights, platforms, objects = current
    return heights, platforms, objects, current_score, history


# ---------------------------------------------------------------------------
# Test : python hill_climbing.py
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    from generator import generate_heights
    from platforms import generate_platforms
    from objects import place_objects
    from display import display_level

    heights = generate_heights()
    platforms = generate_platforms(heights)
    objects = place_objects(heights, platforms)

    print("Note initiale :", fitness(heights, platforms, objects))
    print("Jouable       :", is_playable(heights, platforms, objects))
    display_level(heights, platforms, objects)

    heights, platforms, objects, final_score, history = hill_climbing(
        heights, platforms, objects
    )
    print("Note finale   :", final_score)
    print("Niveau valide :", validate_full_level(heights, platforms, objects)[0])
    print("Jouable       :", is_playable(heights, platforms, objects))
    display_level(heights, platforms, objects)
