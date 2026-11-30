
import random

from rules import (
    MAX_LEVEL_HEIGHT,
    NUMBER_OF_PLATFORMS,
    MIN_PLATFORM_WIDTH,
    MAX_PLATFORM_WIDTH,
    MIN_SPACE_ABOVE,
    MIN_CLEARANCE,
    MAX_JUMP_HEIGHT,
    MAX_JUMP_DISTANCE
)


def generate_platforms(heights, max_height=MAX_LEVEL_HEIGHT):

    platforms = []
    occupied_columns = set()

    for _ in range(NUMBER_OF_PLATFORMS):

        possible_positions = []

        # Try different platform widths
        for platform_width in range(
            MIN_PLATFORM_WIDTH,
            MAX_PLATFORM_WIDTH + 1
        ):

            # Try horizontal positions
            for x in range(
                1, len(heights) - platform_width
            ):

                ground = heights[x:x + platform_width]

                # Include neighboring columns
                start = max(0, x - 1)
                end = min(
                    len(heights),
                    x + platform_width + 1
                )

                surrounding_ground = heights[start:end]

                # Try vertical positions
                for y in range(MIN_SPACE_ABOVE, max_height):

                    # Check clearance from ground
                    enough_space = True

                    for height in surrounding_ground:

                        if height > 0:
                            ground_y = max_height - height

                            if y > ground_y - MIN_CLEARANCE - 1:
                                enough_space = False
                                break

                    if not enough_space:
                        continue

                    # Check vertical distance from ground
                    ground_heights = [
                        h for h in ground if h > 0
                    ]

                    if ground_heights:

                        highest_ground_y = (
                            max_height - max(ground_heights)
                        )

                        vertical_distance = (
                            highest_ground_y - y
                        )

                        if vertical_distance > MAX_JUMP_HEIGHT:
                            continue

                    # Check theoretical jump reachability
                    reachable = False

                    for ground_x, height in enumerate(heights):

                        if height == 0:
                            continue

                        ground_y = max_height - height

                        horizontal_distance = min(
                            abs(ground_x - col)
                            for col in range(x, x + platform_width)
                        )

                        jump_height = ground_y - y

                        if (
                            horizontal_distance <= MAX_JUMP_DISTANCE
                            and 1 <= jump_height <= MAX_JUMP_HEIGHT
                        ):
                            reachable = True
                            break

                    if not reachable:
                        continue

                    # Avoid overlaps and adjacent platforms
                    platform_columns = set(
                        range(x, x + platform_width)
                    )

                    blocked_columns = set()

                    for col in occupied_columns:
                        blocked_columns.update(
                            [col - 1, col, col + 1]
                        )

                    if platform_columns & blocked_columns:
                        continue

                    # Prefer platforms above gaps
                    contains_gap = 0 in ground

                    possible_positions.append(
                        (x, y, platform_width, contains_gap)
                    )

        if not possible_positions:
            break

        # Weighted random selection
        weights = [
            4 if position[3] else 1
            for position in possible_positions
        ]

        x, y, platform_width, _ = random.choices(
            possible_positions,
            weights=weights,
            k=1
        )[0]

        # Register platform tiles
        for i in range(platform_width):
            platforms.append((x + i, y))
            occupied_columns.add(x + i)

    return platforms
