from simulation.engine import RipplesSimulation

simulation = RipplesSimulation()

dt = 0.02
num_steps = 1000

for _ in range(num_steps):
    simulation.step(dt)

print("Simulation time:", simulation.simulation_time)
print("Fish position:", simulation.fish.position)
print("Duck position:", simulation.duck.position)
print("Estimated position:", simulation.estimator.estimated_position)
print("Position covariance:", simulation.estimator.position_covariance)
print("Number of stored bubbles:", len(simulation.bubble_positions))
print("Position RMSE:", simulation.metrics.rmse)
print("Number of error samples:", simulation.metrics.num_rmse_samples)
print("Average NEES:", simulation.metrics.anees)
print("Rolling ANEES:", simulation.metrics.rolling_anees)
print("Number of NEES samples:", simulation.metrics.num_nees_samples)
print("Average NIS:", simulation.metrics.anis)
print("Rolling ANIS:", simulation.metrics.rolling_anis)
print("Number of NIS samples:", simulation.metrics.num_nis_samples)