import numpy as np
import matplotlib.pyplot as plt

from matplotlib.animation import FuncAnimation
from matplotlib.widgets import Button, Slider

from visualization.pond import PondRenderer
from simulation.engine import RipplesSimulation

simulation = RipplesSimulation()
dt = 0.02
cursor_in_pond = False
duck_pov = False
show_params = False

cursor_position = np.array([5.0, 5.0])

parameter_axes = []
parameter_widgets = []

### Visualization setup
pond_layout_closed = [0.10, 0.15, 0.80, 0.75]
pond_layout_open = [0.05, 0.15, 0.50, 0.75]

fig, ax = plt.subplots(figsize=(8, 8))
renderer = PondRenderer(ax, simulation)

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
    valinit=simulation.sensor.noise_std,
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

    renderer.update_scale()


def on_resize(event):
    update_pond_layout()
    fig.canvas.draw_idle()


update_pond_layout()
fig.canvas.mpl_connect("resize_event", on_resize)


### Event Handlers
# Mouse event handlers
def on_mouse_move(event):
    if event.inaxes == ax:
        cursor_position[:] = [event.xdata, event.ydata]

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

    renderer.set_duck_pov(duck_pov)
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
    simulation.sensor.set_noise_std(value)

bubble_spread_slider.on_changed(on_bubble_spread_change)


def update_frame(frame):
    # Two simulation steps per rendered frame
    for _ in range(2):
        simulation.step(
            dt,
            target_position=cursor_position if cursor_in_pond else None
        )

    renderer.update_frame(simulation)


animation = FuncAnimation(
    fig,
    update_frame,
    interval=dt * 1000,
    blit=False,
    cache_frame_data=False
)

plt.show()