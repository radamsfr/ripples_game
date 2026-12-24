import numpy as np
from matplotlib.patches import Circle, Ellipse, Polygon, Wedge

from visualization.uncertainty import compute_covariance_ellipse


class PondRenderer:
    def __init__(self, ax, simulation):
        self.ax = ax

        self._setup_pond()
        self._create_markers(simulation)
        self._create_metrics_display()


    def _setup_pond(self):
        self.ax.set_xlim(0, 10)
        self.ax.set_ylim(0, 10)
        self.ax.set_aspect("equal")
        self.ax.set_facecolor("#428b85")
        self.ax.set_title("Ripples - Fish Simulation")


    def _create_markers(self, simulation):
        # Visual dimensions in pond units (not screen points)
        fish_radius = 0.14
        duck_radius = 0.16
        estimate_radius = 0.09
        bubble_radius = 0.065
        bubble_ring_width = 0.018
        target_half_length = 0.12
        target_half_width = 0.012

        self.fish_marker = Circle(simulation.fish.position, fish_radius, facecolor="orange", edgecolor="none", zorder=4)
        self.duck_marker = Circle(simulation.duck.position, duck_radius, facecolor="gold", edgecolor="none", zorder=4)
        self.estimate_marker = Circle(
            (0, 0), estimate_radius, facecolor="#FFDBBB", edgecolor="none", visible=False, zorder=5
        )

        # A plus sign constructed in local pond coordinates
        l, w = target_half_length, target_half_width
        self.target_shape = np.array([
            [-w, -l], [w, -l], [w, -w], [l, -w],
            [l, w], [w, w], [w, l], [-w, l],
            [-w, w], [-l, w], [-l, -w], [-w, -w]
        ])
        self.target_marker = Polygon(
            self.target_shape + simulation.target_position, closed=True,
            facecolor="white", edgecolor="none", zorder=5
        )

        # Reuse a fixed pool of hollow bubble patches
        self.bubble_markers = [
            Wedge((0, 0), bubble_radius, 0, 360, width=bubble_ring_width,
                facecolor="lightcyan", edgecolor="none", alpha=0.7,
                visible=False, zorder=3)
            for _ in range(simulation.num_total_bubbles)
        ]

        for marker in [
            self.fish_marker, 
            self.duck_marker, 
            self.estimate_marker,
            self.target_marker,
            *self.bubble_markers
        ]:
            self.ax.add_patch(marker)

        self.uncertainty_ellipse = Ellipse(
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
        self.ax.add_patch(self.uncertainty_ellipse)
        self.uncertainty_ellipse.set_visible(False)
        
    def _create_metrics_display(self):
        self.metrics_text = self.ax.annotate(
            "Rolling RMSE: --    |    Cumulative RMSE: --\n"
            "Rolling ANEES: --    |    Cumulative ANEES: --\n"
            "Rolling ANIS: --    |    Cumulative ANIS: --\n"
            "Expected NEES: 4.0    |    Expected NIS: 2.0",
            xy=(0.5, 0),
            xycoords="axes fraction",
            xytext=(0, -24),
            textcoords="offset points",
            ha="center",
            va="top",
            fontsize=10,
            linespacing=1.6
        )
        
    def _update_metrics_display(self, simulation):
        metrics = simulation.metrics

        def format_metric(value, decimals):
            return "--" if value is None else f"{value:.{decimals}f}"

        self.metrics_text.set_text(
            f"Rolling RMSE: {format_metric(metrics.rolling_rmse, 3)}    |    "
            f"Cumulative RMSE: {format_metric(metrics.rmse, 3)}\n"
            f"Rolling ANEES: {format_metric(metrics.rolling_anees, 2)}    |    "
            f"Cumulative ANEES: {format_metric(metrics.anees, 2)}\n"
            f"Rolling ANIS: {format_metric(metrics.rolling_anis, 2)}    |    "
            f"Cumulative ANIS: {format_metric(metrics.anis, 2)}\n"
            f"Expected NEES: {simulation.fish.state.size:.1f}    |    "
            f"Expected NIS: {simulation.sensor.H.shape[0]:.1f}"
        )


    def update_frame(self, simulation):
        for index, marker in enumerate(self.bubble_markers):
            if index < len(simulation.bubble_positions):
                marker.set_center(tuple(simulation.bubble_positions[index]))
                marker.set_visible(True)
            else:
                marker.set_visible(False)

        self.fish_marker.set_center(simulation.fish.position)
        self.duck_marker.set_center(simulation.duck.position)
        self.target_marker.set_xy(self.target_shape + simulation.target_position)

        estimated_position = simulation.estimator.estimated_position
        self.estimate_marker.set_visible(estimated_position is not None)

        if estimated_position is not None:
            self.estimate_marker.set_center(estimated_position)

            position_covariance = simulation.estimator.position_covariance

            if position_covariance is not None:
                width, height, angle = compute_covariance_ellipse(
                    position_covariance
                )

                self.uncertainty_ellipse.set_visible(True)
                self.uncertainty_ellipse.set_center(estimated_position)
                self.uncertainty_ellipse.set_width(width)
                self.uncertainty_ellipse.set_height(height)
                self.uncertainty_ellipse.set_angle(angle)
            else:
                self.uncertainty_ellipse.set_visible(False)
        else:
            self.uncertainty_ellipse.set_visible(False)
            
        self._update_metrics_display(simulation)



    def set_fish_visible(self, visible):
        self.fish_marker.set_visible(visible)
        self.target_marker.set_visible(visible)


    def update_scale(self):
        pond_width = abs(
            self.ax.get_xlim()[1] - self.ax.get_xlim()[0]
        )

        pixels_per_unit = self.ax.bbox.width / pond_width

        linewidth = 0.035 * pixels_per_unit * 72 / self.ax.figure.dpi

        self.uncertainty_ellipse.set_linewidth(linewidth)