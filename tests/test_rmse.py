import numpy as np

from estimation.metrics import EstimationMetrics


metrics = EstimationMetrics(window_size=2)

# Test empty metrics
assert metrics.rmse is None
assert metrics.rolling_rmse is None

# Test error accumulation
pos_list = [
    (np.array([0, 0]), np.array([3, 4])),
    (np.array([0, 0]), np.array([0, 0])),
    (np.array([0, 0]), np.array([1, 1]))
]

for true_pos, estimate_pos in pos_list:
    metrics.incorporate_error(true_pos, estimate_pos)

# Test cumulative RMSE
assert np.isclose(metrics.rmse, 3.0)

# Test rolling RMSE
assert np.isclose(metrics.rolling_rmse, 1.0)

# Test sample count and rolling window
assert metrics.num_rmse_samples == 3
assert len(metrics.recent_squared_errors) == 2
assert np.isclose(metrics.sum_recent_squared_errors, 2.0)

# Test reset
metrics.reset()

assert metrics.num_rmse_samples == 0
assert metrics.sum_squared_error == 0.0
assert metrics.sum_recent_squared_errors == 0.0
assert len(metrics.recent_squared_errors) == 0
assert metrics.rmse is None
assert metrics.rolling_rmse is None

print("All RMSE tests passed!")