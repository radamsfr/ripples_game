import numpy as np

from estimation.metrics import EstimationMetrics


metrics = EstimationMetrics()

true_state = np.ones(4)
estimated_state = np.zeros(4)

# Correctly normalized error
assert np.isclose(
    metrics.compute_nees(true_state, estimated_state, np.eye(4)),
    4.0
)

# Larger reported uncertainty
assert np.isclose(
    metrics.compute_nees(true_state, estimated_state, 2 * np.eye(4)),
    2.0
)

# Smaller reported uncertainty
assert np.isclose(
    metrics.compute_nees(true_state, estimated_state, 0.5 * np.eye(4)),
    8.0
)

# Perfect state estimate
assert np.isclose(
    metrics.compute_nees(true_state, true_state, np.eye(4)),
    0.0
)

# Correlated estimation errors
covariance = np.array([
    [2.0, 1.0],
    [1.0, 2.0]
])

assert np.isclose(
    metrics.compute_nees(np.ones(2), np.zeros(2), covariance),
    2.0 / 3.0
)

# Test cumulative and rolling ANEES
metrics = EstimationMetrics(window_size=2)

assert metrics.anees is None
assert metrics.rolling_anees is None

for scale in [1.0, 2.0, 0.5]:
    metrics.incorporate_nees(
        true_state,
        estimated_state,
        scale * np.eye(4)
    )

assert np.isclose(metrics.anees, 14.0 / 3.0)
assert np.isclose(metrics.rolling_anees, 5.0)
assert metrics.num_nees_samples == 3

# Test reset
metrics.reset()

assert metrics.anees is None
assert metrics.rolling_anees is None
assert metrics.num_nees_samples == 0
assert metrics.sum_nees == 0.0
assert metrics.sum_recent_nees == 0.0
assert len(metrics.recent_nees) == 0
print("All NEES tests passed!")