import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

from simulation.fish import Fish
from simulation.duck import Duck
from estimation.baseline import LatestMeasurementEstimator
from estimation.kalman import KalmanFilter
from simulation.controllers import PDController
from simulation.bubbles import BubbleSensor


fish = Fish(position=[5, 5], velocity=[0, 0])
fish_controller = PDController(kp=64.0, kd=16.0)
sensor = BubbleSensor(noise_std=0.3)

duck = Duck(position=[2, 2], velocity=[0, 0])
duck_controller = PDController(kp=9.0, kd=6.0)
estimator = KalmanFilter(
    acceleration_noise_std=5.0,
    measurement_noise_std=0.3
)


bubble_interval = 0.2
time_since_bubble = 0.0
num_total_bubbles = 10

bubble_positions = []


target_position = np.array([5.0, 5.0])  #initial target position
dt = 0.02

fig, ax = plt.subplots(figsize=(8, 8))

ax.set_xlim(0, 10)
ax.set_ylim(0, 10)
ax.set_aspect("equal")
ax.set_facecolor("#428b85")
ax.set_title("Ripples - Fish Simulation")

fish_marker, = ax.plot([], [], "o", color="orange", markersize=12)
target_marker, = ax.plot([], [], "+", color="white", markersize=10)
duck_marker, = ax.plot(
    [], [], "o", color="gold",
    markersize=14, label="Duck"
)
estimate_marker, = ax.plot(
    [], [], "x", color="red",
    markersize=8, label="Estimate"
)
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

    # Fish dynamics
    fish_acceleration = fish_controller.compute_acceleration(
        fish.position,
        fish.velocity,
        target_position
    )

    fish.update(dt, fish_acceleration)
    
    # Duck dynamics
    duck_target = estimator.estimated_position

    if duck_target is not None:
        duck_acceleration = duck_controller.compute_acceleration(
            duck.position,
            duck.velocity,
            duck_target
        )

        duck.update(dt, duck_acceleration)
    
    # Estimator prediction
    estimator.predict(dt)

    # Bubble generation
    time_since_bubble += dt

    if time_since_bubble >= bubble_interval:
        bubble_measurement = sensor.measure(fish.state)

        bubble_positions.append(bubble_measurement)

        # Measurement incorporation
        estimator.incorporate_measurement(bubble_measurement)

        time_since_bubble -= bubble_interval

    if len(bubble_positions) > num_total_bubbles:
        bubble_positions.pop(0)

    # Visualization
    if bubble_positions:
        bubble_marker.set_offsets(np.array(bubble_positions))

    fish_marker.set_data(
        [fish.position[0]], [fish.position[1]]
    )

    target_marker.set_data(
        [target_position[0]], [target_position[1]]
    )

    duck_marker.set_data(
        [duck.position[0]], [duck.position[1]]
    )
    
    estimated_position = estimator.estimated_position

    if estimated_position is not None:
        estimate_marker.set_data(
            [estimated_position[0]],
            [estimated_position[1]]
        )

    return (
        fish_marker,
        target_marker,
        bubble_marker,
        duck_marker,
        estimate_marker
    )

animation = FuncAnimation(
    fig,
    update_frame,
    interval=dt * 1000,
    blit=True,
    cache_frame_data=False
)

plt.show()