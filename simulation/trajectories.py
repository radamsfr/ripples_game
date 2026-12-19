import numpy as np


def circular_trajectory(
    time,
    center=(5.0, 5.0),
    radius=3.0,
    angular_frequency=0.5
):
    x = center[0] + radius * np.cos(angular_frequency * time)
    y = center[1] + radius * np.sin(angular_frequency * time)

    return np.array([x, y])