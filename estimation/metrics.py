import numpy as np
from collections import deque


class EstimationMetrics:
    def __init__(self, window_size=200):
        if window_size <= 0:
            raise ValueError("window_size must be positive")
        
        self.sum_squared_error = 0.0
        self.num_rmse_samples = 0

        self.sum_recent_squared_errors = 0.0
        self.recent_squared_errors = deque(maxlen=window_size)
        
        self.sum_nees = 0.0
        self.num_nees_samples = 0

        self.sum_recent_nees = 0.0
        self.recent_nees = deque(maxlen=window_size)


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
        self.num_rmse_samples += 1

        
    def compute_nees(self, true_state, estimated_state, covariance):
        error = true_state - estimated_state
        
        # equivalent to e^T @ P^-1 @ e
        return error.T @ np.linalg.solve(covariance, error)

    def incorporate_nees(self, true_state, estimated_state, covariance):
        nees = self.compute_nees(true_state, estimated_state, covariance)

        # Subtract the oldest NEES if the window is full
        if len(self.recent_nees) == self.recent_nees.maxlen:
            self.sum_recent_nees -= self.recent_nees[0]

        # Update rolling statistics
        self.recent_nees.append(nees)
        self.sum_recent_nees += nees

        # Update cumulative statistics
        self.sum_nees += nees
        self.num_nees_samples += 1



    @property
    def rmse(self):
        if self.num_rmse_samples == 0:
            return None
        
        return np.sqrt(self.sum_squared_error / self.num_rmse_samples)
    
    @property
    def rolling_rmse(self):
        if len(self.recent_squared_errors) == 0:
            return None

        return np.sqrt(
            max(0.0, self.sum_recent_squared_errors) /
            len(self.recent_squared_errors)
        )
        
    @property
    def anees(self):
        if self.num_nees_samples == 0:
            return None

        return self.sum_nees / self.num_nees_samples

    @property
    def rolling_anees(self):
        if len(self.recent_nees) == 0:
            return None

        return max(0.0, self.sum_recent_nees) / len(self.recent_nees)
    


    def reset(self):
        self.sum_squared_error = 0.0
        self.num_rmse_samples = 0
        self.sum_recent_squared_errors = 0.0
        self.recent_squared_errors.clear()
        
        self.sum_nees = 0.0
        self.num_nees_samples = 0
        self.sum_recent_nees = 0.0
        self.recent_nees.clear()