import numpy as np


class LatestMeasurementEstimator:
    def __init__(self):
        self._estimated_position = None

    def incorporate_measurement(self, measurement):
        self._estimated_position = np.array(
            measurement, dtype=float
        )

    @property
    def estimated_position(self):
        if self._estimated_position is None:
            return None

        return self._estimated_position.copy()