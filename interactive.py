import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

from simulation.fish import Fish
from simulation.controllers import PDController

fish = Fish(position=[5, 5], velocity=[0, 0])
controller = PDController(kp=64.0, kd=16.0)

target_position = np.array([5.0, 5.0])
dt = 0.02

fig, ax = plt.subplots(figsize=(8, 8))

ax.set_xlim(0, 10)
ax.set_ylim(0, 10)
ax.set_aspect("equal")
ax.set_facecolor("#428b85")
ax.set_title("Ripples - Fish Simulation")

fish_marker, = ax.plot([], [], "o", color="orange", markersize=12)
target_marker, = ax.plot([], [], "+", color="white", markersize=10)

def on_mouse_move(event):
    if event.inaxes == ax:
        target_position[:] = [event.xdata, event.ydata]


fig.canvas.mpl_connect("motion_notify_event", on_mouse_move)

def update_frame(frame):
    acceleration = controller.compute_acceleration(
        fish.position,
        fish.velocity,
        target_position
    )
    
    fish.update(dt, acceleration)

    fish_marker.set_data([fish.position[0]], [fish.position[1]])

    target_marker.set_data([target_position[0]], [target_position[1]])

    return fish_marker, target_marker

animation = FuncAnimation(
    fig,
    update_frame,
    interval=dt * 1000,
    blit=True,
    cache_frame_data=False
)

plt.show()