import numpy as np

from simulation.fish import Fish
from simulation.duck import Duck
from simulation.controllers import PDController
from simulation.bubbles import BubbleSensor
from simulation.trajectories import circular_trajectory
from estimation.baseline import LatestMeasurementEstimator
from estimation.kalman import KalmanFilter
from estimation.metrics import EstimationMetrics


class RipplesSimulation:
    def __init__(self):
        # Simulation timing
        self.simulation_time = 0.0
        self.time_since_bubble = 0.0

        # Fish
        self.fish = Fish(position=[5, 5], velocity=[0, 0])
        self.fish_controller = PDController(kp=64.0, kd=16.0)

        # Ducks
        self.duck = Duck(position=[2, 2], velocity=[0, 0])
        self.duck_controller = PDController(kp=9.0, kd=6.0)
        
        self.baseline_duck = Duck(position=[2, 2], velocity=[0, 0])
        self.baseline_duck_controller = PDController(kp=9.0, kd=6.0)

        # Sensor
        self.sensor = BubbleSensor(noise_std=0.3, dropout_probability=0.0)

        # Estimators
        self.estimator = KalmanFilter(
            acceleration_noise_std=12.0,
            measurement_noise_std=0.3
        )
        self.baseline_estimator = LatestMeasurementEstimator()
        
        # Metrics
        self.metrics = EstimationMetrics(window_size=100, nis_window_size=10)
        self.baseline_metrics = EstimationMetrics(window_size=100)

        # Bubble configuration
        self.bubble_interval = 0.2
        self.num_total_bubbles = 10
        self.bubble_positions = []
        self.bubble_timestamps = []

        # Autonomous trajectory configuration
        self.swimming_speed = 3.0
        self.trajectory_center = (5.0, 5.0)
        self.trajectory_radius = 3.0
        self.trajectory_angle = 0.0

        # Fish target
        self.target_position = np.array([5.0, 5.0])
    
    
    def set_bubble_interval(self, interval):
        self.bubble_interval = interval
    
    def set_swimming_speed(self, speed):
        self.swimming_speed = speed
    
    
    def step(self, dt, target_position=None):
        self.simulation_time += dt
        
        self.trajectory_angle += (
            self.swimming_speed / self.trajectory_radius
        ) * dt

        self._update_target(target_position)
        self._update_fish(dt)
        self._update_duck(dt)
        self._update_baseline_duck(dt)

        self.estimator.predict(dt)

        self._update_measurements(dt)

        self._update_metrics()
        
    
    def _update_target(self, target_position):
        # Autonomous mode if the target position is not provided (e.g. cursor is not in the pond)
        if target_position is None:
            self.target_position[:] = circular_trajectory(
                self.trajectory_angle,
                center=self.trajectory_center,
                radius=self.trajectory_radius
            )
        else:
            self.target_position[:] = target_position
            
    def _update_fish(self, dt):
        fish_acceleration = self.fish_controller.compute_acceleration(
            self.fish.position,
            self.fish.velocity,
            self.target_position
        )

        self.fish.update(dt, fish_acceleration)
    
    def _update_duck(self, dt):
        estimated_fish_position = self.estimator.estimated_position
        
        if estimated_fish_position is not None:
            duck_acceleration = self.duck_controller.compute_acceleration(
                self.duck.position,
                self.duck.velocity,
                estimated_fish_position
            )

            self.duck.update(dt, duck_acceleration)
            
    def _update_baseline_duck(self, dt):
        estimated_fish_position = self.baseline_estimator.estimated_position
        
        if estimated_fish_position is not None:
            baseline_duck_acceleration = self.baseline_duck_controller.compute_acceleration(
                self.baseline_duck.position,
                self.baseline_duck.velocity,
                estimated_fish_position
            )
        
            self.baseline_duck.update(dt, baseline_duck_acceleration)

    
    def _update_measurements(self, dt):
        self.time_since_bubble += dt

        if self.time_since_bubble >= self.bubble_interval:
            bubble_measurement = self.sensor.measure(self.fish.state)
            self.time_since_bubble -= self.bubble_interval
            
            if bubble_measurement is None:
                return

            self.bubble_positions.append(bubble_measurement)
            self.bubble_timestamps.append(self.simulation_time)

            # Measurement incorporation
            innovation_data = self.estimator.incorporate_measurement(bubble_measurement)
            self.baseline_estimator.incorporate_measurement(bubble_measurement)
            
            if innovation_data is not None:
                innovation, innovation_covariance = innovation_data
                self.metrics.incorporate_nis(innovation, innovation_covariance)

        if len(self.bubble_positions) > self.num_total_bubbles:
            self.bubble_positions.pop(0)
            self.bubble_timestamps.pop(0)
            
    def _update_metrics(self):
        estimated_position = self.estimator.estimated_position
        baseline_estimated_position = self.baseline_estimator.estimated_position
        
        if estimated_position is not None:
            self.metrics.incorporate_error(
                self.fish.position,
                estimated_position
            )
            self.metrics.incorporate_nees(
                self.fish.state,
                self.estimator.estimated_state,
                self.estimator.P
            )
            
        if baseline_estimated_position is not None:
            self.baseline_metrics.incorporate_error(
                self.fish.position,
                baseline_estimated_position
            )