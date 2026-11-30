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
