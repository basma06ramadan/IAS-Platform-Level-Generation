from generator import generate_heights
from platforms import generate_platforms
from display import display_level
from rules import validate_level, validate_platforms, validate_objects
from objects import place_objects


def main():

    heights = generate_heights()

    platforms = generate_platforms(heights)

    print("Generated level heights:")
    print(heights)

    print("Generated platforms:")
    print(platforms)

    print("Level valid:", validate_level(heights))

    print("Platforms valid:", validate_platforms(heights, platforms))

    objects = place_objects(heights, platforms)

    objects_valid, errors = validate_objects(heights, objects, platforms)
    print("Objects valid:", objects_valid)
    for error in errors:
        print("  -", error)

    display_level(heights, platforms, objects)


if __name__ == "__main__":
    main()
    