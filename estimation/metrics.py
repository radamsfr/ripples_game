import numpy as np
from collections import deque


class EstimationMetrics:
    def __init__(self, window_size=200):
        self.sum_squared_error = 0.0
        self.num_samples = 0

        self.sum_recent_squared_errors = 0.0
        self.recent_squared_errors = deque(maxlen=window_size)

    def incorporate_error(self, true_position, estimated_position):
        error = true_position - estimated_position
        squared_error = error @ error

        # Subtract the oldest error if the window is full
        if len(self.recent_squared_errors) == self.recent_squared_errors.maxlen:
            self.sum_recent_squared_errors -= self.recent_squared_errors[0]

        # Append automatically discards the oldest element if full
        self.recent_squared_errors.append(squared_error)
        self.sum_recent_squared_errors += squared_error

        # Update cumulative statistics
        self.sum_squared_error += squared_error
        self.num_samples += 1

    @property
    def rmse(self):
        if self.num_samples == 0:
            return None
        
        return np.sqrt(self.sum_squared_error / self.num_samples)
    
    @property
    def rolling_rmse(self):
        if len(self.recent_squared_errors) == 0:
            return None

        return np.sqrt(
            max(0.0, self.sum_recent_squared_errors) /
            len(self.recent_squared_errors)
        )

    def reset(self):
        self.sum_squared_error = 0.0
        self.num_samples = 0
        self.sum_recent_squared_errors = 0.0
        self.recent_squared_errors.clear()