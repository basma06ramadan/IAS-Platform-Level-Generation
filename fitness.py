
from rules import validate_full_level, OBSTACLES, platform_cells


def fitness(heights, platforms, objects):

    # Validate the complete level
    valid, errors = validate_full_level(
        heights, platforms, objects
    )

    if not valid:
        return -1

    score = 0
    width = len(heights)

    # 1. Terrain variety (20 points)
    # 1a. Different heights (10 points)
    different_heights = len(set(h for h in heights if h > 0))

    score += 10 * min(different_heights - 1, 4) / 4

    # 1b. Relief (10 points)
    # Share of neighboring columns with a different height (target: 50 %).
    # A single-column bump (up then immediately down) does not count:
    # we want real slopes and steps, not isolated peaks.
    changes = 0
    pairs = 0

    for x in range(1, width):
        if heights[x] > 0 and heights[x - 1] > 0:
            pairs += 1

            if heights[x] != heights[x - 1]:
                is_bump = (
                    0 < x < width - 1
                    and heights[x + 1] == heights[x - 1]
                ) or (
                    x >= 2
                    and heights[x - 2] == heights[x]
                )

                if not is_bump:
                    changes += 1

    if pairs:
        score += 10 * min(changes / pairs / 0.5, 1)

    # 2. Gap distribution (15 points)
    gap_zones = set()

    for x, height in enumerate(heights):
        if height == 0:
            zone = min(2, x * 3 // width)
            gap_zones.add(zone)

    gap_score = 15 * len(gap_zones) / 3

    score += gap_score

    # 3. Platform distribution (20 points)
    if platforms:
        platform_x = [x for x, y in platforms]

        distance = max(platform_x) - min(platform_x)

        platform_score = 20 * distance / (width - 1)

        score += platform_score

    # 4. Coins (25 points)
    coins = [o for o in objects if o["type"] == "coin"]

    if coins:
        # 4a. Coin distribution (15 points)
        zones = [0, 0, 0]

        for coin in coins:
            zone = min(2, coin["x"] * 3 // width)
            zones[zone] += 1

        difference = max(zones) - min(zones)

        coin_score = 15 * (
            1 - difference / len(coins)
        )

        score += coin_score

        # 4b. Coins on platforms (10 points)
        # Share of platforms with at least one coin placed on top
        if platforms:
            coin_positions = {(c["x"], c["y"]) for c in coins}

            # Group neighboring tiles belonging to the same platform
            groups = []

            for x, y in sorted(platforms, key=lambda p: (p[1], p[0])):
                if groups and groups[-1][-1] == (x - 1, y):
                    groups[-1].append((x, y))
                else:
                    groups.append([(x, y)])

            platforms_with_coin = 0

            for group in groups:
                cells = platform_cells(group)   # y counted from the bottom

                if any((x, y + 1) in coin_positions for x, y in cells):
                    platforms_with_coin += 1

            score += 10 * platforms_with_coin / len(groups)

    # 5. Obstacle distribution (20 points)
    obstacles = [
        o for o in objects
        if o["type"] in OBSTACLES
    ]

    if obstacles:
        # Reward the presence of obstacles
        obstacle_score = 5 * min(len(obstacles), 2)

        # Reward obstacle distribution
        if len(obstacles) >= 2:
            obstacle_x = [o["x"] for o in obstacles]

            distance = max(obstacle_x) - min(obstacle_x)

            obstacle_score += 10 * distance / (width - 1)

        score += obstacle_score

    return round(score, 2)
