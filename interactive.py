import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

from simulation.fish import Fish
from simulation.controllers import PDController
from simulation.bubbles import BubbleSensor

fish = Fish(position=[5, 5], velocity=[0, 0])
controller = PDController(kp=64.0, kd=16.0)
sensor = BubbleSensor(noise_std=0.3)

target_position = np.array([5.0, 5.0])
dt = 0.02

bubble_interval = 0.4
time_since_bubble = 0.0
num_total_bubbles = 10

bubble_positions = []

fig, ax = plt.subplots(figsize=(8, 8))

ax.set_xlim(0, 10)
ax.set_ylim(0, 10)
ax.set_aspect("equal")
ax.set_facecolor("#428b85")
ax.set_title("Ripples - Fish Simulation")

fish_marker, = ax.plot([], [], "o", color="orange", markersize=12)
target_marker, = ax.plot([], [], "+", color="white", markersize=10)
bubble_marker = ax.scatter(
    [], [],
    s=30,
    facecolors="none",
    edgecolors="lightcyan",
    alpha=0.7
)

def on_mouse_move(event):
    if event.inaxes == ax:
        target_position[:] = [event.xdata, event.ydata]


fig.canvas.mpl_connect("motion_notify_event", on_mouse_move)

def update_frame(frame):
    global time_since_bubble

    acceleration = controller.compute_acceleration(
        fish.position,
        fish.velocity,
        target_position
    )
    
    fish.update(dt, acceleration)

    time_since_bubble += dt

    if time_since_bubble >= bubble_interval:
        bubble_measurement = sensor.measure(fish.state)

        bubble_positions.append(bubble_measurement)

        time_since_bubble -= bubble_interval
        
    # Keep only the (num_total_bubbles) most recent bubbles
    if len(bubble_positions) > num_total_bubbles:
        bubble_positions.pop(0)

    if bubble_positions:
        bubble_marker.set_offsets(
            np.array(bubble_positions)
        )

    fish_marker.set_data(
        [fish.position[0]], [fish.position[1]]
    )

    target_marker.set_data(
        [target_position[0]], [target_position[1]]
    )

    return fish_marker, target_marker, bubble_marker

animation = FuncAnimation(
    fig,
    update_frame,
    interval=dt * 1000,
    blit=True,
    cache_frame_data=False
)

plt.show()