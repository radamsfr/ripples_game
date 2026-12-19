import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.patches import Circle, Ellipse, Polygon, Wedge
from matplotlib.widgets import Button, Slider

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

# Visual dimensions in pond units (not screen points)
fish_radius = 0.14
duck_radius = 0.16
estimate_radius = 0.09
bubble_radius = 0.065
bubble_ring_width = 0.018
target_half_length = 0.12
target_half_width = 0.012

fish_marker = Circle(fish.position, fish_radius, facecolor="orange", edgecolor="none", zorder=4)
duck_marker = Circle(duck.position, duck_radius, facecolor="gold", edgecolor="none", zorder=4)
estimate_marker = Circle(
    (0, 0), estimate_radius, facecolor="#FFDBBB", edgecolor="none", visible=False, zorder=5
)

# A plus sign constructed in local pond coordinates
l, w = target_half_length, target_half_width
target_shape = np.array([
    [-w, -l], [w, -l], [w, -w], [l, -w],
    [l, w], [w, w], [w, l], [-w, l],
    [-w, w], [-l, w], [-l, -w], [-w, -w]
])
target_marker = Polygon(
    target_shape + target_position, closed=True,
    facecolor="white", edgecolor="none", zorder=5
)

# Reuse a fixed pool of hollow bubble patches
bubble_markers = [
    Wedge((0, 0), bubble_radius, 0, 360, width=bubble_ring_width,
          facecolor="lightcyan", edgecolor="none", alpha=0.7,
          visible=False, zorder=3)
    for _ in range(num_total_bubbles)
]

for marker in [fish_marker, duck_marker, estimate_marker,
               target_marker, *bubble_markers]:
    ax.add_patch(marker)

uncertainty_ellipse = Ellipse(
    xy=(0, 0),
    width=0,
    height=0,
    angle=0,
    facecolor="lightcyan",
    edgecolor="white",
    alpha=0.2,
    linestyle="--",
    linewidth=1.5,
    zorder=2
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
bubble_spread_ax = fig.add_axes([0.65, 0.60, 0.25, 0.025])

bubble_spread_slider = Slider(
    ax=bubble_spread_ax,
    label="",
    valmin=0.0,
    valmax=2.0,
    valinit=sensor.noise_std,
    valstep=0.05,
    valfmt="%.2f"
)

bubble_spread_ax.set_title(
    "Bubble spread (Sensor noise)",
    fontsize=10,
    loc="left"
)

parameter_axes.append(bubble_spread_ax)
parameter_widgets.append(bubble_spread_slider)

bubble_spread_ax.set_visible(show_params)
bubble_spread_slider.set_active(show_params)


# Keep the panel aligned and the ellipse outline proportional on resize
def update_pond_layout():
    ax.set_position(pond_layout_open if show_params else pond_layout_closed)
    ax.apply_aspect()

    pond_bbox = ax.get_position()
    if show_params:
        bubble_spread_ax.set_position([
            0.65,
            pond_bbox.y1 - 0.06,
            0.25,
            0.025
        ])

    # Matplotlib linewidths use points; convert a pond-unit width to points
    pixels_per_unit = ax.bbox.width / abs(ax.get_xlim()[1] - ax.get_xlim()[0])
    uncertainty_ellipse.set_linewidth(0.035 * pixels_per_unit * 72 / fig.dpi)


def on_resize(event):
    update_pond_layout()
    fig.canvas.draw_idle()


update_pond_layout()
fig.canvas.mpl_connect("resize_event", on_resize)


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

    update_pond_layout()

    for parameter_ax in parameter_axes:
        parameter_ax.set_visible(show_params)

    for widget in parameter_widgets:
        widget.set_active(show_params)

    params_button.label.set_text(
        "Adjust the params" if not show_params else "Hide params"
    )

    fig.canvas.draw_idle()

params_button.on_clicked(toggle_params)


# Slider event handlers
def on_bubble_spread_change(value):
    sensor.set_noise_std(value)

bubble_spread_slider.on_changed(on_bubble_spread_change)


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
    for index, marker in enumerate(bubble_markers):
        visible = index < len(bubble_positions)
        marker.set_visible(visible)
        if visible:
            marker.set_center(tuple(bubble_positions[index]))

    fish_marker.set_center(fish.position)
    target_marker.set_xy(target_shape + target_position)
    duck_marker.set_center(duck.position)

    estimated_position = estimator.estimated_position
    estimate_marker.set_visible(estimated_position is not None)

    if estimated_position is not None:
        estimate_marker.set_center(estimated_position)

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
        *bubble_markers,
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