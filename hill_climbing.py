"""Méthode avancée : Hill Climbing (amélioration d'un niveau existant).

Principe :
1. On part d'un niveau généré par l'approche constructive.
2. On lui donne une note avec fitness().
3. On fait une petite modification : déplacer une pièce.
4. Si le niveau modifié reste valide et que sa note ne baisse pas,
   on garde la modification. Sinon, on revient en arrière.
5. On recommence un certain nombre de fois.

La fonction fitness(heights, platforms, objects) est écrite par Basma
dans fitness.py. Tant que ce fichier n'existe pas, une note temporaire
(temporary_fitness) est utilisée pour pouvoir tester l'algorithme.
"""

import copy
import random

from rules import COIN, LEVEL_ROWS, platform_cells, validate_full_level


# ---------------------------------------------------------------------------
# Note temporaire (remplacée par la fitness de Basma dès qu'elle existe)
# ---------------------------------------------------------------------------

def temporary_fitness(heights, platforms, objects):
    """Note sur 100 : les pièces sont-elles bien réparties sur la largeur ?
    On découpe le niveau en zones de 3 colonnes et on compte les zones
    qui contiennent au moins une pièce."""
    coins = [o for o in objects if o["type"] == COIN]
    if not coins:
        return 0
    zone_size = 3
    number_of_zones = (len(heights) + zone_size - 1) // zone_size
    zones_with_coin = {o["x"] // zone_size for o in coins}
    best_possible = min(number_of_zones, len(coins))
    return round(100 * len(zones_with_coin) / best_possible)


try:
    from fitness import fitness
except ImportError:
    fitness = temporary_fitness


# ---------------------------------------------------------------------------
# Modification : déplacer une pièce
# ---------------------------------------------------------------------------

MAX_MOVE_DISTANCE = 3   # une pièce se déplace d'au plus 3 colonnes


def coin_heights_at(heights, platforms, x):
    """Hauteurs possibles pour une pièce dans la colonne x :
    1 ou 2 cases au-dessus du sol, ou juste au-dessus d'une plateforme."""
    possible = []
    if heights[x] > 0:
        possible += [heights[x] + 1, heights[x] + 2]
    for px, py in platform_cells(platforms):
        if px == x:
            possible += [py + 1, py + 2]
    return [y for y in possible if y < LEVEL_ROWS]


def move_one_coin(heights, platforms, objects, rng):
    """Renvoie une copie du niveau où une pièce a été déplacée.
    Renvoie None s'il n'y a aucune pièce à déplacer."""
    coins = [i for i, o in enumerate(objects) if o["type"] == COIN]
    if not coins:
        return None

    new_objects = copy.deepcopy(objects)
    coin = new_objects[rng.choice(coins)]

    # nouvelle colonne proche de l'ancienne
    new_x = coin["x"] + rng.randint(-MAX_MOVE_DISTANCE, MAX_MOVE_DISTANCE)
    new_x = max(0, min(new_x, len(heights) - 1))

    possible_y = coin_heights_at(heights, platforms, new_x)
    if not possible_y:
        return None

    coin["x"] = new_x
    coin["y"] = rng.choice(possible_y)
    return new_objects


# ---------------------------------------------------------------------------
# Algorithme
# ---------------------------------------------------------------------------

def hill_climbing(heights, platforms, objects, iterations=500, seed=None):
    """Améliore la position des pièces d'un niveau.

    Renvoie (objets améliorés, note finale, historique des notes)."""
    rng = random.Random(seed)

    current_objects = objects
    current_score = fitness(heights, platforms, current_objects)
    history = [current_score]

    for _ in range(iterations):
        candidate = move_one_coin(heights, platforms, current_objects, rng)
        if candidate is None:
            continue

        # la modification doit respecter toutes les règles du niveau
        valid, _ = validate_full_level(heights, platforms, candidate)
        if not valid:
            continue

        candidate_score = fitness(heights, platforms, candidate)

        # on garde la modification si la note ne baisse pas.
        # Accepter aussi une note égale permet aux pièces de se déplacer
        # pas à pas vers une meilleure position, même quand un seul pas
        # ne suffit pas à faire monter la note (sinon on reste bloqué).
        if candidate_score >= current_score:
            current_objects = candidate
            current_score = candidate_score

        history.append(current_score)

    return current_objects, current_score, history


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

    if fitness is temporary_fitness:
        print("(fitness.py introuvable : note temporaire utilisée)")

    initial_score = fitness(heights, platforms, objects)
    print("Note initiale :", initial_score)
    display_level(heights, platforms, objects)

    best_objects, final_score, history = hill_climbing(heights, platforms, objects)
    print("Note finale   :", final_score)
    print("Niveau valide :", validate_full_level(heights, platforms, best_objects)[0])
    display_level(heights, platforms, best_objects)
    