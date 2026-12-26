from simulation.engine import RipplesSimulation

simulation = RipplesSimulation()

dt = 0.02
num_steps = 1000

for _ in range(num_steps):
    simulation.step(dt)

print("Simulation time:", simulation.simulation_time)

print("True fish position:", simulation.fish.position)
print("Kalman duck position:", simulation.duck.position)
print("Baseline duck position:", simulation.baseline_duck.position)

print("Kalman estimate:", simulation.estimator.estimated_position)
print("Baseline estimate:", simulation.baseline_estimator.estimated_position)

print("Estimated position:", simulation.estimator.estimated_position)
print("Position covariance:", simulation.estimator.position_covariance)
print("Number of stored bubbles:", len(simulation.bubble_positions))

print("Kalman RMSE:", simulation.metrics.rmse)
print("Baseline RMSE:", simulation.baseline_metrics.rmse)

print("Kalman rolling RMSE:", simulation.metrics.rolling_rmse)
print("Baseline rolling RMSE:", simulation.baseline_metrics.rolling_rmse)

print("Number of error samples:", simulation.metrics.num_rmse_samples)
print("Average NEES:", simulation.metrics.anees)
print("Rolling ANEES:", simulation.metrics.rolling_anees)
print("Number of NEES samples:", simulation.metrics.num_nees_samples)
print("Average NIS:", simulation.metrics.anis)
print("Rolling ANIS:", simulation.metrics.rolling_anis)
print("Number of NIS samples:", simulation.metrics.num_nis_samples)