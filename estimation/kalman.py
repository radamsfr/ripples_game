import numpy as np


class KalmanFilter:
    def __init__(self, acceleration_noise_std=5.0, 
                 measurement_noise_std=0.3):

        self.acceleration_noise_std = acceleration_noise_std
        self.measurement_noise_std = measurement_noise_std

        self._estimated_state = None
        self.P = None

        # H is basically an extract position function
        self.H = np.array([
            [1, 0, 0, 0],
            [0, 1, 0, 0]
        ], dtype=float)

        self.R = np.eye(2) * self.measurement_noise_std**2
    
    
    def set_measurement_noise_std(self, noise_std):
        self.measurement_noise_std = noise_std
        self.R = np.eye(2) * noise_std**2
        
    def set_acceleration_noise_std(self, noise_std):
        self.acceleration_noise_std = noise_std

    def compute_process_covariance(self, dt):
        B = np.array([
                    [0.5 * dt ** 2, 0],
                    [0, 0.5 * dt ** 2],
                    [dt, 0],
                    [0, dt]
                ], dtype=float)

        acceleration_covariance = np.eye(2) * self.acceleration_noise_std**2

        Q = B @ acceleration_covariance @ B.T

        return Q
    
    
    def predict(self, dt):
        if self._estimated_state is None:
            return

        # Construct the state transition matrix F
        F = np.array([
            [1, 0, dt, 0],
            [0, 1, 0, dt],
            [0, 0, 1, 0],
            [0, 0, 0, 1]
        ], dtype=float)

        # Compute process noise covariance Q
        Q = self.compute_process_covariance(dt)

        # Propagate the estimated state
        self._estimated_state = F @ self._estimated_state

        # Propagate the state covariance
        self.P = F @ self.P @ F.T + Q
        
        
    def incorporate_measurement(self, measurement):
        measurement = np.asarray(measurement, dtype=float)

        if self._estimated_state is None:
            self._estimated_state = np.array([
                measurement[0],
                measurement[1],
                0.0,
                0.0
            ])

            self.P = np.diag([
                self.R[0, 0],
                self.R[1, 1],
                4.0,
                4.0
            ])

            return None

        # Compute the innovation (residual) y
        y = measurement - self.H @ self._estimated_state

        # Compute the innovation covariance S
        S = self.H @ self.P @ self.H.T + self.R

        # Compute the Kalman gain K
        # equivalent to K = self.P @ self.H.T @ np.linalg.inv(S)
        K = np.linalg.solve(S, self.H @ self.P).T

        # Correct the estimated state
        self._estimated_state = self._estimated_state + K @ y

        # Correct the covariance
        # equivalent to self.P = (np.eye(4) - K @ self.H) @ self.P (below is the Joseph form, which is numerically more stable)
        I_KH = np.eye(4) - K @ self.H
        self.P = I_KH @ self.P @ I_KH.T + K @ self.R @ K.T
        
        # return innovation and innovation covariance -> NIS calculation
        return y, S
        
    @property
    def estimated_position(self):
        if self._estimated_state is None:
            return None
        
        return self._estimated_state[:2].copy()

    @property
    def estimated_velocity(self):
        if self._estimated_state is None:
            return None

        return self._estimated_state[2:4].copy()
    
    @property
    def estimated_state(self):
        if self._estimated_state is None:
            return None

        return self._estimated_state.copy()
    
    @property
    def position_covariance(self):
        if self.P is None:
            return None

        return self.P[:2, :2].copy()