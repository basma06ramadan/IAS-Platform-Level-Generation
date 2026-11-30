from generator import generate_heights
from platforms import generate_platforms
from display import display_level
from rules import validate_level, validate_platforms


def main():

    heights = generate_heights()

    platforms = generate_platforms(heights)

    print("Generated level heights:")
    print(heights)

    print("Generated platforms:")
    print(platforms)

    print("Level valid:", validate_level(heights))

    print("Platforms valid:", validate_platforms(heights, platforms))git add .
    display_level(heights, platforms)


if __name__ == "__main__":
    main()