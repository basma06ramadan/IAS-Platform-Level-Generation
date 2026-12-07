"""Vérification de la jouabilité : peut-on traverser le niveau
de la première à la dernière colonne ?

Modèle du joueur (simplifié) :
- il se tient debout sur le dessus du sol ou d'une plateforme ;
- depuis une position, il peut sauter jusqu'à MAX_JUMP_DISTANCE colonnes
  plus loin et MAX_JUMP_HEIGHT cases plus haut ;
- il peut descendre d'autant qu'il veut (il tombe) ;
- une colonne de sol située entre le départ et l'arrivée du saut
  ne doit pas dépasser la hauteur maximale du saut ;
- il ne peut pas se poser sur un ennemi ou des piques,
  mais il peut sauter par-dessus ;
- on peut traverser une plateforme par le dessous (comme dans beaucoup
  de jeux de plateforme).

On cherche toutes les positions atteignables depuis le départ
(parcours en largeur). Le niveau est jouable si on atteint la dernière colonne.

Toutes les hauteurs (y) sont comptées depuis le bas.
"""

from collections import deque

from rules import MAX_JUMP_HEIGHT, MAX_JUMP_DISTANCE, OBSTACLES, platform_cells


def standing_positions(heights, platforms, objects):
    """Toutes les positions (x, y) où le joueur peut se tenir debout."""
    obstacle_cells = {(o["x"], o["y"]) for o in objects if o["type"] in OBSTACLES}
    positions = set()

    # sur le sol
    for x, height in enumerate(heights):
        if height > 0:
            positions.add((x, height))

    # sur les plateformes
    for x, y in platform_cells(platforms):
        positions.add((x, y + 1))

    # pas sur un obstacle
    return positions - obstacle_cells


def can_jump(heights, start, end):
    """Le joueur peut-il aller de start à end en un saut (ou en marchant) ?"""
    x1, y1 = start
    x2, y2 = end

    if abs(x2 - x1) > MAX_JUMP_DISTANCE:
        return False

    if y2 - y1 > MAX_JUMP_HEIGHT:      # trop haut
        return False

    # les colonnes traversées ne doivent pas dépasser le haut du saut
    highest_point = y1 + MAX_JUMP_HEIGHT
    step = 1 if x2 > x1 else -1
    for x in range(x1 + step, x2, step):
        if heights[x] > highest_point:
            return False

    return True


def reachable_positions(heights, platforms, objects):
    """Toutes les positions atteignables depuis le départ (colonne 0)."""
    positions = standing_positions(heights, platforms, objects)
    start = (0, heights[0])

    if start not in positions:
        return set()

    reached = {start}
    to_visit = deque([start])

    while to_visit:
        current = to_visit.popleft()

        for position in positions:
            if position not in reached and can_jump(heights, current, position):
                reached.add(position)
                to_visit.append(position)

    return reached


def is_playable(heights, platforms, objects):
    """Vrai si le joueur peut atteindre la dernière colonne."""
    last_column = len(heights) - 1
    return any(x == last_column for x, _ in reachable_positions(heights, platforms, objects))
