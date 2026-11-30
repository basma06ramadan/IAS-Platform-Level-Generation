MIN_HEIGHT = 2
MAX_HEIGHT = 6
MAX_GAP_WIDTH = 2
GAP_PROBABILITY = 0.15
MIN_GROUND_BETWEEN_GAPS = 2

def validate_level(heights):

    gap_width = 0

    for height in heights:

        if height == 0:
            gap_width += 1

            if gap_width > MAX_GAP_WIDTH:
                return False

        else:
            if not MIN_HEIGHT <= height <= MAX_HEIGHT:
                return False

            gap_width = 0

    return True


# Types d'objets
COIN = "coin"      # pièce à ramasser (récompense, pas un obstacle)
ENEMY = "enemy"    # ennemi posé sur le sol
SPIKE = "spike"    # piques (obstacle fixe)

OBSTACLES = (ENEMY, SPIKE)

# Paramètres
LEVEL_ROWS = 8             # nombre de lignes du niveau (même valeur que display.py)
JUMP_HEIGHT = 3            # hauteur max qu'un joueur peut atteindre en sautant
SAFE_START = 3             # colonnes sans obstacle au début
SAFE_END = 3               # colonnes sans obstacle à la fin
MIN_OBSTACLE_SPACING = 4   # distance min entre deux obstacles
ENEMY_PROBABILITY = 0.12
SPIKE_PROBABILITY = 0.08
COIN_ROW_PROBABILITY = 0.15
COIN_OVER_GAP_PROBABILITY = 0.6


def is_flat(heights, x):
    """Vrai si la colonne x et ses deux voisines ont la même hauteur (> 0).
    Un obstacle n'est posé que sur du sol plat : jamais au bord d'un trou
    ni au pied d'une marche, sinon il serait impossible à éviter."""
    if x <= 0 or x >= len(heights) - 1:
        return False
    h = heights[x]
    return h > 0 and heights[x - 1] == h and heights[x + 1] == h


def validate_objects(heights, objects):
    """Vérifie que les objets respectent les règles de placement.
    Renvoie (True, []) si tout est bon, sinon (False, liste des erreurs)."""
    errors = []
    width = len(heights)
    obstacles = sorted((o for o in objects if o["type"] in OBSTACLES), key=lambda o: o["x"])

    for o in objects:
        x, y = o["x"], o["y"]
        if not (0 <= x < width and 0 <= y < LEVEL_ROWS):
            errors.append(f"{o['type']} en dehors du niveau ({x}, {y})")
            continue
        if heights[x] > y:
            errors.append(f"{o['type']} dans le sol ({x}, {y})")

        if o["type"] in OBSTACLES:
            if heights[x] == 0 or y != heights[x]:
                errors.append(f"{o['type']} pas posé sur le sol ({x}, {y})")
            if x < SAFE_START or x >= width - SAFE_END:
                errors.append(f"{o['type']} dans la zone de départ/arrivée ({x})")
            if not is_flat(heights, x):
                errors.append(f"{o['type']} au bord d'un trou ou d'une marche ({x})")

        if o["type"] == COIN:
            # la pièce doit être atteignable depuis le sol le plus proche
            nearby = [h for h in heights[max(0, x - 2):x + 3] if h > 0]
            if not nearby or y - max(nearby) > JUMP_HEIGHT:
                errors.append(f"pièce inaccessible ({x}, {y})")

    for a, b in zip(obstacles, obstacles[1:]):
        if b["x"] - a["x"] < MIN_OBSTACLE_SPACING:
            errors.append(f"obstacles trop proches ({a['x']} et {b['x']})")

    positions = [(o["x"], o["y"]) for o in objects]
    if len(positions) != len(set(positions)):
        errors.append("deux objets sur la même case")

    return len(errors) == 0, errors
