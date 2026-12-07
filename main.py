
from generator import generate_heights
from platforms import generate_platforms
from display import display_level
from rules import validate_full_level
from objects import place_objects
from fitness import fitness


def main():

    # Generate ground
    heights = generate_heights()

    # Generate platforms
    platforms = generate_platforms(heights)

    # Generate coins and obstacles
    objects = place_objects(heights, platforms)

    print("Generated level heights:")
    print(heights)

    print("Generated platforms:")
    print(platforms)

    print("Generated objects:")
    print(objects)

    # Validate the complete level
    full_valid, errors = validate_full_level(
        heights, platforms, objects
    )

    print("Full level valid:", full_valid)

    if errors:
        print("Validation errors:")
        for error in errors:
            print("  -", error)

    score = fitness(heights, platforms, objects)

    print("Fitness score:", score)
    # Display the level
    display_level(heights, platforms, objects)


if __name__ == "__main__":
    main()
