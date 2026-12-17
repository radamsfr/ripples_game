import numpy as np


class Fish:
    def __init__(self, position, velocity):
        self.state = np.array(
            [*position, *velocity],
            dtype=float
        )

    @property
    def position(self):
        return self.state[:2].copy()

    @property
    def velocity(self):
        return self.state[2:].copy()

    def update(self, dt):
        F = np.array([
            [1, 0, dt, 0],
            [0, 1, 0, dt],
            [0, 0, 1, 0],
            [0, 0, 0, 1]
        ], dtype=float)

        self.state = F @ self.state

        pass