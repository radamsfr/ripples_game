from estimation.metrics import EstimationMetrics
import numpy as np

rmse = EstimationMetrics()

pos_list = [(np.array([0, 0]), np.array([3, 4])),
            (np.array([0, 0]), np.array([0, 0])),
            (np.array([0, 0]), np.array([1, 1]))]

for true_pos, estimate_pos in pos_list:
    rmse.incorporate_error(true_pos, estimate_pos)
    
assert np.isclose(rmse.rmse, 3.0)

print("RMSE test passed!")