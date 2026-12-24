import numpy as np
from estimation.metrics import EstimationMetrics

metrics = EstimationMetrics()

# Test 1: Identity covariance
innovation = np.array([3.0, 4.0])
S = np.eye(2)

assert np.isclose(metrics.compute_nis(innovation, S), 25.0)

# Test 2: Larger uncertainty
S = 4.0 * np.eye(2)

assert np.isclose(metrics.compute_nis(innovation, S), 6.25)

# Test 3: Correlated uncertainty
innovation = np.array([1.0, 1.0])
S = np.array([
    [2.0, 1.0],
    [1.0, 2.0]
])

assert np.isclose(metrics.compute_nis(innovation, S), 2.0 / 3.0)

# Test 4: Zero innovation
innovation = np.zeros(2)

assert np.isclose(metrics.compute_nis(innovation, S), 0.0)

print("All NIS tests passed!")


metrics = EstimationMetrics(nis_window_size=3)

assert metrics.anis is None
assert metrics.rolling_anis is None

S = np.eye(2)

innovations = [
    np.array([1.0, 0.0]),
    np.array([2.0, 0.0]),
    np.array([3.0, 0.0]),
    np.array([4.0, 0.0])
]

for innovation in innovations:
    metrics.incorporate_nis(innovation, S)

# Test cumulative statistics
assert metrics.num_nis_samples == 4
assert np.isclose(metrics.anis, 7.5)

# Test rolling statistics
assert len(metrics.recent_nis) == 3
assert np.isclose(metrics.rolling_anis, 29.0 / 3.0)

# Test reset
metrics.reset()

assert metrics.num_nis_samples == 0
assert metrics.anis is None
assert metrics.rolling_anis is None
assert len(metrics.recent_nis) == 0
assert metrics.sum_nis == 0.0
assert metrics.sum_recent_nis == 0.0

print("All ANIS tests passed!")