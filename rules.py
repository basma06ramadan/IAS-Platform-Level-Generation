MIN_HEIGHT = 2
MAX_HEIGHT = 6
MAX_GAP_WIDTH = 2
GAP_PROBABILITY = 0.15
MIN_GROUND_BETWEEN_GAPS = 2

# Level dimensions
MAX_LEVEL_HEIGHT = 12

# Platform constraints
NUMBER_OF_PLATFORMS = 3

MIN_PLATFORM_WIDTH = 2
MAX_PLATFORM_WIDTH = 4

MIN_SPACE_ABOVE = 3
MIN_CLEARANCE = 1

MAX_JUMP_HEIGHT = 3
MAX_JUMP_DISTANCE = 3


def validate_level(heights):

    gap_width = 0
    ground_since_gap = MIN_GROUND_BETWEEN_GAPS
    previous_height = None

    for height in heights:

        if height == 0:

            if (
                gap_width == 0
                and ground_since_gap < MIN_GROUND_BETWEEN_GAPS
            ):
                return False

            gap_width += 1
            ground_since_gap = 0

            if gap_width > MAX_GAP_WIDTH:
                return False

        else:

            if not MIN_HEIGHT <= height <= MAX_HEIGHT:
                return False

            if previous_height is not None:
                if abs(height - previous_height) > 1:
                    return False

            gap_width = 0
            ground_since_gap += 1

        previous_height = height if height != 0 else None

    return True


def validate_platforms(heights, platforms, max_height=MAX_LEVEL_HEIGHT):

    if not platforms:
        return True

    if len(set(platforms)) != len(platforms):
        return False

    platform_set = set(platforms)

    # Group neighboring tiles belonging to the same platform
    groups = []
    visited = set()

    for x, y in sorted(platform_set):

        if (x, y) in visited:
            continue

        group = []
        current_x = x

        while (current_x, y) in platform_set:
            group.append((current_x, y))
            visited.add((current_x, y))
            current_x += 1

        groups.append(group)

    if len(groups) > NUMBER_OF_PLATFORMS:
        return False

    occupied_columns = set()

    for group in groups:

        x_start = group[0][0]
        y = group[0][1]
        width = len(group)

        # Check platform width
        if not MIN_PLATFORM_WIDTH <= width <= MAX_PLATFORM_WIDTH:
            return False

        # Check horizontal and vertical boundaries
        if (
            x_start < 1
            or x_start + width >= len(heights)
            or y < MIN_SPACE_ABOVE
            or y >= max_height
        ):
            return False

        platform_columns = set(
            range(x_start, x_start + width)
        )

        # Check separation between platforms
        for col in platform_columns:
            if (
                col - 1 in occupied_columns
                or col in occupied_columns
                or col + 1 in occupied_columns
            ):
                return False

        occupied_columns.update(platform_columns)

        # Check ground directly below and nearby
        start = max(0, x_start - 1)
        end = min(len(heights), x_start + width + 1)

        surrounding_ground = heights[start:end]

        for height in surrounding_ground:

            if height > 0:
                ground_y = max_height - height

                if y > ground_y - MIN_CLEARANCE - 1:
                    return False

        # Check maximum height above underlying ground
        ground = heights[x_start:x_start + width]
        ground_heights = [h for h in ground if h > 0]

        if ground_heights:
            highest_ground_y = max_height - max(ground_heights)

            vertical_distance = highest_ground_y - y

            if vertical_distance > MAX_JUMP_HEIGHT:
                return False

        # Check simplified theoretical reachability
        reachable = False

        for ground_x, height in enumerate(heights):

            if height == 0:
                continue

            ground_y = max_height - height

            horizontal_distance = min(
                abs(ground_x - col)
                for col in platform_columns
            )

            jump_height = ground_y - y

            if (
                horizontal_distance <= MAX_JUMP_DISTANCE
                and 1 <= jump_height <= MAX_JUMP_HEIGHT
            ):
                reachable = True
                break

        if not reachable:
            return False

    return True


# Types d'objets
COIN = "coin"      # pièce à ramasser (récompense, pas un obstacle)
ENEMY = "enemy"    # ennemi posé sur le sol
SPIKE = "spike"    # piques (obstacle fixe)

OBSTACLES = (ENEMY, SPIKE)

LEVEL_ROWS = MAX_LEVEL_HEIGHT   # nombre de lignes du niveau (même valeur que display.py)
JUMP_HEIGHT = MAX_JUMP_HEIGHT   # hauteur max qu'un joueur peut atteindre en sautant
SAFE_START = 3             # colonnes sans obstacle au début
SAFE_END = 3               # colonnes sans obstacle à la fin
MIN_OBSTACLE_SPACING = 4   # distance min entre deux obstacles
ENEMY_PROBABILITY = 0.40
SPIKE_PROBABILITY = 0.40
COIN_ROW_PROBABILITY = 0.15
COIN_OVER_GAP_PROBABILITY = 0.6
COIN_ON_PLATFORM_PROBABILITY = 0.7


def is_flat(heights, x):
    """Vrai si la colonne x et ses deux voisines ont la même hauteur (> 0).
    Un obstacle n'est posé que sur du sol plat : jamais au bord d'un trou
    ni au pied d'une marche, sinon il serait impossible à éviter."""
    if x <= 0 or x >= len(heights) - 1:
        return False
    h = heights[x]
    return h > 0 and heights[x - 1] == h and heights[x + 1] == h


def platform_cells(platforms, max_height=MAX_LEVEL_HEIGHT):
    """Cases occupées par les plateformes, avec y compté depuis le bas
    (les plateformes de platforms.py ont y compté depuis le haut)."""
    return {(x, max_height - 1 - y) for x, y in (platforms or [])}


def validate_objects(heights, objects, platforms=None):
    """Vérifie que les objets respectent les règles de placement.
    Renvoie (True, []) si tout est bon, sinon (False, liste des erreurs)."""
    errors = []
    width = len(heights)
    obstacles = sorted((o for o in objects if o["type"] in OBSTACLES), key=lambda o: o["x"])
    blocked = platform_cells(platforms)
    platform_columns = {x for x, _ in blocked}

    for o in objects:
        x, y = o["x"], o["y"]
        if not (0 <= x < width and 0 <= y < LEVEL_ROWS):
            errors.append(f"{o['type']} en dehors du niveau ({x}, {y})")
            continue
        if heights[x] > y:
            errors.append(f"{o['type']} dans le sol ({x}, {y})")
        if (x, y) in blocked:
            errors.append(f"{o['type']} dans une plateforme ({x}, {y})")

        if o["type"] in OBSTACLES:
            if heights[x] == 0 or y != heights[x]:
                errors.append(f"{o['type']} pas posé sur le sol ({x}, {y})")
            if x < SAFE_START or x >= width - SAFE_END:
                errors.append(f"{o['type']} dans la zone de départ/arrivée ({x})")
            if not is_flat(heights, x):
                errors.append(f"{o['type']} au bord d'un trou ou d'une marche ({x})")
            if x in platform_columns:
                errors.append(f"{o['type']} sous une plateforme ({x})")

        if o["type"] == COIN:
            # la pièce doit être atteignable depuis le sol le plus proche
            nearby = [h for h in heights[max(0, x - 2):x + 3] if h > 0]
            nearby += [py + 1 for px, py in blocked if abs(px - x) <= 2]
            if not nearby or y - max(nearby) > JUMP_HEIGHT:
                errors.append(f"pièce inaccessible ({x}, {y})")

    for a, b in zip(obstacles, obstacles[1:]):
        if b["x"] - a["x"] < MIN_OBSTACLE_SPACING:
            errors.append(f"obstacles trop proches ({a['x']} et {b['x']})")

    positions = [(o["x"], o["y"]) for o in objects]
    if len(positions) != len(set(positions)):
        errors.append("deux objets sur la même case")

    return len(errors) == 0, errors




def validate_full_level(heights, platforms, objects):
    errors = []

    # Validate ground
    if not validate_level(heights):
        errors.append("Invalid ground")

    # Validate platforms
    if not validate_platforms(heights, platforms):
        errors.append("Invalid platforms")

    # Validate objects
    objects_valid, object_errors = validate_objects(
        heights, objects, platforms
    )

    if not objects_valid:
        errors.extend(object_errors)

    return len(errors) == 0, errors
