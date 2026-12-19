import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.patches import Ellipse
from matplotlib.widgets import Button

from visualization.uncertainty import compute_covariance_ellipse

from simulation.fish import Fish
from simulation.duck import Duck
from estimation.baseline import LatestMeasurementEstimator
from estimation.kalman import KalmanFilter
from simulation.controllers import PDController
from simulation.bubbles import BubbleSensor
from simulation.trajectories import circular_trajectory

# Simulation variables
simulation_time = 0.0
cursor_in_pond = False
duck_pov = False
show_params = False

parameter_axes = []
parameter_widgets = []

# Simulation objects
fish = Fish(position=[5, 5], velocity=[0, 0])
fish_controller = PDController(kp=64.0, kd=16.0)
sensor = BubbleSensor(noise_std=0.3)

duck = Duck(position=[2, 2], velocity=[0, 0])
duck_controller = PDController(kp=9.0, kd=6.0)
estimator = KalmanFilter(
    acceleration_noise_std=8.0,
    measurement_noise_std=0.3
)

bubble_interval = 0.2
time_since_bubble = 0.0
num_total_bubbles = 10

bubble_positions = []

pond_layout_closed = [0.10, 0.15, 0.80, 0.75]
pond_layout_open = [0.05, 0.15, 0.50, 0.75]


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
    [], [], "o", color="#FFDBBB",
    markersize=8, label="Estimate"
)
bubble_marker = ax.scatter(
    [], [],
    s=30,
    facecolors="none",
    edgecolors="lightcyan",
    alpha=0.7
)
uncertainty_ellipse = Ellipse(
    xy=(0, 0),
    width=0,
    height=0,
    angle=0,
    facecolor="lightcyan",
    edgecolor="white",
    alpha=0.2,
    linestyle="--",
    linewidth=1.5
)
ax.add_patch(uncertainty_ellipse)
uncertainty_ellipse.set_visible(False)

# Buttons
fig.subplots_adjust(bottom=0.15)

duck_pov_ax = fig.add_axes([0.15, 0.04, 0.20, 0.05])

duck_pov_button = Button(
    duck_pov_ax,
    "Duck POV"
)

params_button_ax = fig.add_axes([0.625, 0.04, 0.25, 0.05])

params_button = Button(
    params_button_ax,
    "Adjust the params"
)

# Parameter adjustment axes
placeholder_ax = fig.add_axes([0.65, 0.25, 0.30, 0.50])
placeholder_ax.set_title("Parameters")
placeholder_ax.set_visible(show_params)
placeholder_ax.set_xticks([])
placeholder_ax.set_yticks([])

parameter_axes.append(placeholder_ax)


# Mouse event handlers
def on_mouse_move(event):
    if event.inaxes == ax:
        target_position[:] = [event.xdata, event.ydata]

fig.canvas.mpl_connect("motion_notify_event", on_mouse_move)

def on_axes_enter(event):
    global cursor_in_pond
    
    if event.inaxes == ax:
        cursor_in_pond = True

fig.canvas.mpl_connect("axes_enter_event", on_axes_enter)

def on_axes_leave(event):
    global cursor_in_pond
    
    if event.inaxes == ax:
        cursor_in_pond = False

fig.canvas.mpl_connect("axes_leave_event", on_axes_leave)

def on_figure_leave(event):
    global cursor_in_pond
    cursor_in_pond = False

fig.canvas.mpl_connect("figure_leave_event", on_figure_leave)


# Button event handlers
def toggle_duck_pov(event):
    global duck_pov

    duck_pov = not duck_pov

    fish_marker.set_visible(not duck_pov)
    target_marker.set_visible(not duck_pov)
    duck_pov_button.label.set_text("Duck POV" if not duck_pov else "Show Fish")

    fig.canvas.draw_idle()

duck_pov_button.on_clicked(toggle_duck_pov)

def toggle_params(event):
    global show_params

    show_params = not show_params

    if show_params:
        ax.set_position(pond_layout_open)
        ax.apply_aspect()

        pond_bbox = ax.get_position()

        placeholder_ax.set_position([
            0.65,
            pond_bbox.y0,
            0.30,
            pond_bbox.height
        ])
    else:
        ax.set_position(pond_layout_closed)

    for parameter_ax in parameter_axes:
        parameter_ax.set_visible(show_params)

    for widget in parameter_widgets:
        widget.set_active(show_params)

    params_button.label.set_text(
        "Adjust the params" if not show_params else "Hide params"
    )

    fig.canvas.draw_idle()

params_button.on_clicked(toggle_params)


def update_frame(frame):
    global time_since_bubble, simulation_time

    simulation_time += dt

    # Autonomous mode if the cursor is not in the pond
    if not cursor_in_pond:
        target_position[:] = circular_trajectory(
            simulation_time,
            center=(5.0, 5.0),
            radius=3.0,
            angular_frequency=1.0
        )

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
        
        # Compute the covariance ellipse for visualization
        position_covariance = estimator.position_covariance

        if position_covariance is not None:
            width, height, angle = compute_covariance_ellipse(position_covariance)

            uncertainty_ellipse.set_visible(True)
            uncertainty_ellipse.set_center(estimated_position)
            uncertainty_ellipse.set_width(width)
            uncertainty_ellipse.set_height(height)
            uncertainty_ellipse.set_angle(angle)
        else:
            uncertainty_ellipse.set_visible(False)
    else:
        uncertainty_ellipse.set_visible(False)

    return (
        fish_marker,
        target_marker,
        bubble_marker,
        duck_marker,
        estimate_marker,
        uncertainty_ellipse
    )

animation = FuncAnimation(
    fig,
    update_frame,
    interval=dt * 1000,
    blit=False,
    cache_frame_data=False
)

plt.show()