
from rules import validate_full_level, OBSTACLES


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
    different_heights = len(set(h for h in heights if h > 0))

    terrain_score = 20 * min(
        different_heights - 1, 4
    ) / 4

    score += terrain_score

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

    # 4. Coin distribution (25 points)
    coins = [o for o in objects if o["type"] == "coin"]

    if coins:
        zones = [0, 0, 0]

        for coin in coins:
            zone = min(2, coin["x"] * 3 // width)
            zones[zone] += 1

        difference = max(zones) - min(zones)

        coin_score = 25 * (
            1 - difference / len(coins)
        )

        score += coin_score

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
