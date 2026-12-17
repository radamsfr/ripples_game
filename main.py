import numpy as np
import matplotlib.pyplot as plt

from simulation.fish import Fish
from simulation.controllers import PDController

fish = Fish(position=[0, 0], velocity=[0, 8])
controller = PDController()

target = np.array([5.0, 3.0])

dt = 0.01
duration = 3.0

trajectory = [fish.position]

for _ in range(int(duration / dt)):
    acceleration = controller.compute_acceleration(
        fish.position,
        fish.velocity,
        target
    )

    fish.update(dt, acceleration)
    trajectory.append(fish.position)

trajectory = np.array(trajectory)

plt.plot(trajectory[:, 0], trajectory[:, 1], label="Fish")
plt.scatter(*target, color="orange", label="Target")
plt.scatter(*trajectory[0], color="green", label="Start")

plt.xlabel("X")
plt.ylabel("Y")
plt.axis("equal")
plt.grid()
plt.legend()
plt.show()