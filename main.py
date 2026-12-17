import numpy as np
from simulation.bubbles import BubbleSensor

sensor = BubbleSensor(noise_std=0.3, seed=42)

state = np.array([5.0, 3.0, 2.0, 1.0])

measurements = np.array([
    sensor.measure(state)
    for _ in range(10000)
])

print("Sample mean:")
print(np.mean(measurements, axis=0))

print("Sample covariance:")
print(np.cov(measurements, rowvar=False))