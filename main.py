from generator import generate_heights
from display import display_level
from rules import validate_level, validate_objects
from objects import place_objects


def main():

    heights = generate_heights()

    print("Generated level heights:")
    print(heights)

    print("Level valid:", validate_level(heights))

    objects = place_objects(heights)

    objects_valid, errors = validate_objects(heights, objects)
    print("Objects valid:", objects_valid)
    for error in errors:
        print("  -", error)

    display_level(heights, objects)


if __name__ == "__main__":
    main()
    