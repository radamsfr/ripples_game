import numpy as np


class DoubleIntegrator:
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

    def update(self, dt, acceleration=None):
        if acceleration is None:
            acceleration = np.zeros(2, dtype=float)

        u = np.array(acceleration, dtype=float)

        F = np.array([
            [1, 0, dt, 0],
            [0, 1, 0, dt],
            [0, 0, 1, 0],
            [0, 0, 0, 1]
        ], dtype=float)
        
        B = np.array([
            [0.5 * dt ** 2, 0],
            [0, 0.5 * dt ** 2],
            [dt, 0],
            [0, dt]
        ], dtype=float)

        self.state = F @ self.state + B @ u 