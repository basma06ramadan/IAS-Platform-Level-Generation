"""Placement des objets sur le terrain (pièces et obstacles).

Les règles (paramètres et validation) sont dans rules.py.

Entrée : la liste `heights` produite par generator.generate_heights()
         (une hauteur par colonne, 0 = trou).
Sortie : une liste d'objets, chaque objet étant un dictionnaire
         {"type": "coin" | "enemy" | "spike", "x": colonne, "y": ligne}
         où y est compté depuis le bas (y = 0 est la ligne du bas).
         Un objet posé sur une colonne de hauteur h est donc en y = h.
"""

import os
import random

import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, Polygon, Rectangle, Wedge

from rules import (
    COIN, ENEMY, SPIKE, OBSTACLES,
    LEVEL_ROWS, SAFE_START, SAFE_END, MIN_OBSTACLE_SPACING,
    ENEMY_PROBABILITY, SPIKE_PROBABILITY,
    COIN_ROW_PROBABILITY, COIN_OVER_GAP_PROBABILITY,
    COIN_ON_PLATFORM_PROBABILITY,
    is_flat, platform_cells,
)


def far_from_obstacles(objects, x):
    """Vrai si aucun obstacle n'est à moins de MIN_OBSTACLE_SPACING colonnes."""
    return all(abs(o["x"] - x) >= MIN_OBSTACLE_SPACING
               for o in objects if o["type"] in OBSTACLES)


def is_free(objects, x, y, blocked=()):
    """Vrai si la case (x, y) n'est occupée ni par un objet ni par une plateforme."""
    if (x, y) in blocked:
        return False
    return all(not (o["x"] == x and o["y"] == y) for o in objects)


def place_obstacles(heights, objects, rng, blocked=()):
    width = len(heights)
    platform_columns = {px for px, _ in blocked}
    for x in range(SAFE_START, width - SAFE_END):
        if not is_flat(heights, x) or not far_from_obstacles(objects, x):
            continue
        if x in platform_columns:   # pas d'obstacle sous une plateforme
            continue
        r = rng.random()
        if r < SPIKE_PROBABILITY:
            objects.append({"type": SPIKE, "x": x, "y": heights[x]})
        elif r < SPIKE_PROBABILITY + ENEMY_PROBABILITY:
            objects.append({"type": ENEMY, "x": x, "y": heights[x]})


def place_coins_on_platforms(objects, rng, blocked):
    """Une rangée de pièces sur certaines plateformes : elles récompensent la montée."""
    cells = sorted(blocked, key=lambda c: (c[1], c[0]))
    groups = []
    for x, y in cells:
        if groups and groups[-1][-1] == (x - 1, y):
            groups[-1].append((x, y))
        else:
            groups.append([(x, y)])
    for group in groups:
        if rng.random() < COIN_ON_PLATFORM_PROBABILITY:
            for x, y in group:
                if y + 1 < LEVEL_ROWS and is_free(objects, x, y + 1, blocked):
                    objects.append({"type": COIN, "x": x, "y": y + 1})


def place_coins(heights, objects, rng, blocked=()):
    width = len(heights)
    x = 1
    while x < width - 1:
        if heights[x] == 0 and heights[x - 1] > 0:
            if rng.random() < COIN_OVER_GAP_PROBABILITY:
                gap_end = x
                while gap_end < width and heights[gap_end] == 0:
                    gap_end += 1
                y = min(heights[x - 1] + 2, LEVEL_ROWS - 1)
                for cx in range(x, gap_end):
                    if is_free(objects, cx, y, blocked):
                        objects.append({"type": COIN, "x": cx, "y": y})
                x = gap_end
                continue

        if heights[x] > 0 and rng.random() < COIN_ROW_PROBABILITY:
            length = rng.randint(2, 4)
            offset = rng.randint(1, 2)
            for cx in range(x, min(x + length, width - 1)):
                if heights[cx] == 0:
                    break
                y = heights[cx] + offset
                if y < LEVEL_ROWS and is_free(objects, cx, y, blocked):
                    objects.append({"type": COIN, "x": cx, "y": y})
            x += length + 2
            continue
        x += 1


def place_objects(heights, platforms=None, seed=None):
    """Renvoie la liste des objets placés sur le terrain et les plateformes."""
    rng = random.Random(seed)
    objects = []
    blocked = platform_cells(platforms)
    place_obstacles(heights, objects, rng, blocked)
    place_coins_on_platforms(objects, rng, blocked)
    place_coins(heights, objects, rng, blocked)
    return objects


ASSETS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")

def load_sprite(name):
    path = os.path.join(ASSETS_DIR, f"{name}.png")
    if not os.path.exists(path):
        return None
    img = plt.imread(path)
    h, w = img.shape[:2]
    if w > h:
        img = img[:, :h]
    return img


def draw_sprite(ax, img, x, row):
    ax.imshow(img, extent=(x - 0.5, x + 0.5, row + 0.5, row - 0.5),
              interpolation="nearest", zorder=3)


def draw_spike(ax, x, row):
    """Piques métalliques : deux pointes argentées sur un petit socle."""
    bottom = row + 0.5
    ax.add_patch(Rectangle((x - 0.48, bottom - 0.1), 0.96, 0.1,
                           facecolor="#5a5a6e", edgecolor="#2b2b38", lw=0.8, zorder=3))
    for cx in (x - 0.24, x + 0.24):
        tip = bottom - 0.62
        ax.add_patch(Polygon([(cx - 0.23, bottom - 0.1), (cx, tip), (cx + 0.23, bottom - 0.1)],
                             facecolor="#c9ccd6", edgecolor="#2b2b38", lw=0.8, zorder=3))
        
        ax.add_patch(Polygon([(cx - 0.15, bottom - 0.12), (cx - 0.01, tip + 0.1), (cx - 0.01, bottom - 0.12)],
                             facecolor="#f2f3f7", edgecolor="none", zorder=3))


def draw_enemy(ax, x, row):
    """Ennemi : une petite créature gélatineuse avec des yeux et des pieds."""
    bottom = row + 0.5
    body = "#7b3fa0"
    # pieds
    for fx in (x - 0.2, x + 0.2):
        ax.add_patch(Ellipse((fx, bottom - 0.05), 0.24, 0.12,
                             facecolor="#3d1f50", edgecolor="none", zorder=3))
    # corps en dôme
    ax.add_patch(Wedge((x, bottom - 0.08), 0.42, 180, 360,
                       facecolor=body, edgecolor="#3d1f50", lw=1, zorder=3))
    ax.add_patch(Ellipse((x, bottom - 0.08), 0.84, 0.12,
                         facecolor=body, edgecolor="none", zorder=3))
    # reflet
    ax.add_patch(Ellipse((x - 0.18, bottom - 0.36), 0.12, 0.08,
                         facecolor="#c79be0", edgecolor="none", zorder=3))
    # yeux
    for ex in (x - 0.12, x + 0.12):
        ax.add_patch(Ellipse((ex, bottom - 0.27), 0.15, 0.2,
                             facecolor="white", edgecolor="#3d1f50", lw=0.6, zorder=4))
        ax.add_patch(Circle((ex + 0.03, bottom - 0.25), 0.045,
                            facecolor="black", edgecolor="none", zorder=5))


def draw_coin(ax, x, row):
    """Pièce dorée avec un contour, un motif central et un reflet."""
    ax.add_patch(Circle((x, row), 0.28, facecolor="#f7c41a", edgecolor="#a86b00", lw=1.2, zorder=3))
    ax.add_patch(Ellipse((x, row), 0.1, 0.3, facecolor="#e0a100", edgecolor="none", zorder=4))
    ax.add_patch(Circle((x - 0.1, row - 0.1), 0.05, facecolor="#fff3b0", edgecolor="none", zorder=4))


DRAWERS = {"spike": draw_spike, "enemy": draw_enemy, "coin": draw_coin}


def draw_objects(ax, objects, max_height):
    """Dessine tous les objets sur les axes `ax` de display.py."""
    xlim, ylim = ax.get_xlim(), ax.get_ylim()
    sprites = {name: load_sprite(name) for name in DRAWERS}

    for obj in objects:
        x = obj["x"]
        row = max_height - 1 - obj["y"]
        if sprites.get(obj["type"]) is not None:
            draw_sprite(ax, sprites[obj["type"]], x, row)
        elif obj["type"] in DRAWERS:
            DRAWERS[obj["type"]](ax, x, row)

    ax.set_xlim(xlim)
    ax.set_ylim(ylim)
