import numpy as np


def circular_trajectory(
    angle,
    center=(5.0, 5.0),
    radius=3.0
):
    x = center[0] + radius * np.cos(angle)
    y = center[1] + radius * np.sin(angle)

    return np.array([x, y])