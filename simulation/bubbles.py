import numpy as np


class BubbleSensor:
    def __init__(self, noise_std=0.3, seed=None):
        self.noise_std = noise_std
        self.rng = np.random.default_rng(seed)

        self.H = np.array([[1, 0, 0, 0],
                           [0, 1, 0, 0]])

        self.R = np.eye(2) * noise_std**2 # Covariance matrix of the measurement noise
        

    def measure(self, state):
        noise = self.rng.multivariate_normal(np.zeros(2), self.R)

        observation = self.H @ state + noise

        return observation

    def set_noise_std(self, noise_std):
        self.noise_std = noise_std

        self.R = np.eye(2) * noise_std**2