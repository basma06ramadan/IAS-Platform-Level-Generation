
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Rectangle
from objects import draw_objects


def display_level(heights, platforms=None, objects=None):

    max_height = 12
    width = len(heights)

    level = np.zeros((max_height, width))

    # Generate the ground
    for x, height in enumerate(heights):
        for y in range(height):
            level[max_height - 1 - y, x] = 1

    colors = ListedColormap([
        "#87CEEB",  # Sky
        "#8B4513"   # Ground
    ])

    fig, ax = plt.subplots(figsize=(12, 5))

    ax.imshow(
        level,
        cmap=colors,
        interpolation="nearest",
        vmin=0,
        vmax=1
    )

    # Add grass on the ground
    grass_height = 0.25

    for x, height in enumerate(heights):
        if height > 0:
            top_y = max_height - height

            grass = Rectangle(
                (x - 0.5, top_y - 0.5),
                1,
                grass_height,
                facecolor="#65B84A",
                edgecolor="none"
            )

            ax.add_patch(grass)

    # Add floating platforms
    if platforms:
        for x, y in platforms:

            platform = Rectangle(
                (x - 0.5, y - 0.5),
                1,
                1,
                facecolor="#C99054",
                edgecolor="none"
            )

            ax.add_patch(platform)

            grass = Rectangle(
                (x - 0.5, y - 0.5),
                1,
                grass_height,
                facecolor="#65B84A",
                edgecolor="none"
            )

            ax.add_patch(grass)

    if objects:
        draw_objects(ax, objects, max_height)

    ax.set_title("Procedurally Generated Platform Level")
    ax.set_xlabel("Columns")
    ax.set_ylabel("Rows")

    plt.show()
