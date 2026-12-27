import numpy as np
import matplotlib.pyplot as plt

from matplotlib.animation import FuncAnimation
from matplotlib.widgets import Button

from visualization.pond import PondRenderer
from visualization.parameter_panel import ParameterPanel
from simulation.engine import RipplesSimulation

from ui_config import UI_CONFIG

class RipplesApp:
    def __init__(self):
        # Configuration
        self.dt = 0.02
        self.steps_per_frame = 2

        self.pond_layout_closed = [0.10, 0.15, 0.80, 0.75]
        self.pond_layout_open = [0.05, 0.15, 0.50, 0.75]

        # Interaction state
        self.cursor_in_pond = False
        self.fish_is_visible = True
        self.show_comparison = False
        self.cursor_position = np.array([5.0, 5.0])

        # Simulation
        self.simulation = RipplesSimulation()

        # Visualization
        self.fig, self.ax = plt.subplots(figsize=(8, 8))
        self.fig.subplots_adjust(bottom=0.15)

        self.renderer = PondRenderer(self.ax, self.simulation)
        self.parameter_panel = ParameterPanel(self.fig)

        # Application setup
        self._setup_buttons()
        self._setup_parameters()
        self._connect_events()
        self._update_pond_layout()

        self.animation = None
        
    def _setup_buttons(self):
        # Duck POV button
        duck_pov_ax = self.fig.add_axes([0.10, 0.04, 0.22, 0.05])
        self.duck_pov_button = Button(duck_pov_ax, "Duck POV")
        self.duck_pov_button.on_clicked(self._toggle_duck_pov)
        
        # Estimator comparison
        comparison_ax = self.fig.add_axes([0.39, 0.04, 0.22, 0.05])
        self.comparison_button = Button(comparison_ax, "Compare ducks")
        self.comparison_button.on_clicked(self._toggle_comparison)

        # Parameter adjustment button
        params_button_ax = self.fig.add_axes([0.68, 0.04, 0.22, 0.05])
        self.params_button = Button(params_button_ax, "Adjust the params")
        self.params_button.on_clicked(self._toggle_params)

    def _setup_parameters(self):
        sim = self.simulation

        parameter_setup = {
            "bubble_spread": (
                sim.sensor.noise_std,
                sim.sensor.set_noise_std
            ),
            "bubble_uncertainty": (
                sim.estimator.measurement_noise_std,
                sim.estimator.set_measurement_noise_std
            ),
            "fish_unpredictability": (
                sim.estimator.acceleration_noise_std,
                sim.estimator.set_acceleration_noise_std
            ),
            "bubble_frequency": (
                1.0 / sim.bubble_interval,
                lambda value: sim.set_bubble_interval(1.0 / value)
            ),
            "swimming_speed": (
                sim.swimming_speed,
                sim.set_swimming_speed
            ),
            "missing_bubbles": (
                sim.sensor.dropout_probability * 100,
                lambda value: sim.sensor.set_dropout_probability(value / 100)
            )
        }

        for param in UI_CONFIG["parameters"]:
            initial_value, callback = parameter_setup[param["id"]]

            # Escape literal percent signs for Matplotlib's valfmt
            suffix = param["suffix"].replace("%", "%%")

            self.parameter_panel.add_slider(
                title=f'{param["label"]} ({param["concept"]})',
                valmin=param["min"],
                valmax=param["max"],
                valinit=initial_value,
                valstep=param["step"],
                valfmt=f'%.{param["decimals"]}f{suffix}',
                callback=callback,
                tooltip=param["tooltip"]
            )

        self.parameter_panel.add_button(
            title="Reset params",
            callback=self._reset_params
        )

        self.parameter_panel.add_button(
            title="Reset metrics",
            callback=self._reset_metrics
        )
        
    def _update_pond_layout(self):
        self.ax.set_position(
            self.pond_layout_open if self.parameter_panel.visible else self.pond_layout_closed
        )
        self.ax.apply_aspect()

        pond_bbox = self.ax.get_position()
        if self.parameter_panel.visible:
            self.parameter_panel.update_layout(pond_bbox)

        self.renderer.update_scale()
    
    def _on_resize(self, event):
        self.parameter_panel.hide_tooltip()
        self._update_pond_layout()
        self.fig.canvas.draw_idle()
        
    def _on_mouse_move(self, event):
        self.parameter_panel.on_mouse_move(event)

        if event.inaxes == self.ax:
            self.cursor_position[:] = [event.xdata, event.ydata]

    def _on_axes_enter(self, event):
        if event.inaxes == self.ax:
            self.cursor_in_pond = True

    def _on_axes_leave(self, event):
        if event.inaxes == self.ax:
            self.cursor_in_pond = False

    def _on_figure_leave(self, event):
        self.cursor_in_pond = False
        self.parameter_panel.hide_tooltip()
    
    def _connect_events(self):
        self.fig.canvas.mpl_connect(
            "resize_event", self._on_resize
        )
        self.fig.canvas.mpl_connect(
            "motion_notify_event", self._on_mouse_move
        )
        self.fig.canvas.mpl_connect(
            "axes_enter_event", self._on_axes_enter
        )
        self.fig.canvas.mpl_connect(
            "axes_leave_event", self._on_axes_leave
        )
        self.fig.canvas.mpl_connect(
            "figure_leave_event", self._on_figure_leave
        )
    
    
    def _toggle_duck_pov(self, event):
        self.fish_is_visible = not self.fish_is_visible

        self.renderer.set_fish_visible(self.fish_is_visible)
        
        self.duck_pov_button.label.set_text(
            "Duck POV" if self.fish_is_visible else "Show fish"
        )

        self.fig.canvas.draw_idle()
        
    def _toggle_comparison(self, event):
        self.show_comparison = not self.show_comparison

        self.renderer.set_baseline_duck_visible(self.show_comparison)

        self.comparison_button.label.set_text(
            "Hide second duck" if self.show_comparison else "Compare ducks"
        )

        self.fig.canvas.draw_idle()
        
    def _toggle_params(self, event):
        self.parameter_panel.set_visible(not self.parameter_panel.visible)
        
        self._update_pond_layout()

        self.params_button.label.set_text(
            "Adjust the params" if not self.parameter_panel.visible else "Hide the params"
        )

        self.fig.canvas.draw_idle()


    def _reset_params(self, event):
        self.parameter_panel.reset()
        self.fig.canvas.draw_idle()
        
    def _reset_metrics(self, event):
        self.simulation.metrics.reset()
        self.simulation.baseline_metrics.reset()
        
    
    def _update_frame(self, frame):
        for _ in range(self.steps_per_frame):
            self.simulation.step(
                self.dt,
                target_position=self.cursor_position if self.cursor_in_pond else None
            )

        self.renderer.update_frame(self.simulation)

        if self.parameter_panel.visible:
            self.parameter_panel.update_metrics_display(self.simulation)
    
    def run(self):
        self.animation = FuncAnimation(
            self.fig,
            self._update_frame,
            interval=self.dt * self.steps_per_frame * 1000,
            blit=False,
            cache_frame_data=False
        )
        plt.show()


if __name__ == "__main__":
    app = RipplesApp()
    app.run()