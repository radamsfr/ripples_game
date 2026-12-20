import numpy as np


class EstimationMetrics:
    def __init__(self):
        self.sum_squared_error = 0.0
        self.num_samples = 0

    def incorporate_error(self, true_position, estimated_position):
        error = true_position - estimated_position
        
        squared_error = error @ error
        
        self.sum_squared_error += squared_error
        self.num_samples += 1

    @property
    def rmse(self):
        if self.num_samples == 0:
            return None
        
        return np.sqrt(self.sum_squared_error / self.num_samples)

    def reset(self):
        self.sum_squared_error = 0.0
        self.num_samples = 0