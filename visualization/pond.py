import numpy as np
from matplotlib.patches import Circle, Ellipse, Polygon, Wedge

from visualization.uncertainty import compute_covariance_ellipse


class PondRenderer:
    def __init__(self, ax, simulation):
        self.ax = ax

        self._setup_pond()
        self._create_markers(simulation)

    def _setup_pond(self):
        self.ax.set_xlim(0, 10)
        self.ax.set_ylim(0, 10)
        self.ax.set_aspect("equal")
        self.ax.set_facecolor("#428b85")
        self.ax.set_title("Ripples")


    def _create_markers(self, simulation):
        # Visual dimensions in pond units (not screen points)
        fish_radius = 0.14
        duck_radius = 0.16
        bubble_radius = 0.065
        bubble_ring_width = 0.018
        target_half_length = 0.12
        target_half_width = 0.012
        
        # Visualization layers
        fish_zorder = 3
        bubble_zorder = 4
        duck_zorder = 5
        target_zorder = 6
        uncertainty_zorder = 2

        self.fish_marker = Circle(simulation.fish.position, fish_radius, facecolor="orange", edgecolor="none", zorder=fish_zorder)
        self.duck_marker = Circle(simulation.duck.position, duck_radius, facecolor="gold", edgecolor="none", zorder=duck_zorder)
        self.baseline_duck_marker = Circle(
            simulation.baseline_duck.position, duck_radius, facecolor="#C9A0DC", edgecolor="none", visible=False, zorder=duck_zorder
        )
        self.estimate_marker = Circle(
            (0, 0), fish_radius, facecolor="#FFA50055", edgecolor="#FFDBBB", linestyle="--", linewidth=1.0, visible=False, zorder=fish_zorder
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
            facecolor="white", edgecolor="none", zorder=target_zorder
        )

        # Reuse a fixed pool of hollow bubble patches
        self.bubble_markers = [
            Wedge((0, 0), bubble_radius, 0, 360, width=bubble_ring_width,
                facecolor="lightcyan", edgecolor="none", alpha=0.7,
                visible=False, zorder=bubble_zorder)
            for _ in range(simulation.num_total_bubbles)
        ]

        for marker in [
            self.fish_marker,
            self.duck_marker,
            self.baseline_duck_marker,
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
            zorder=uncertainty_zorder
        )
        self.ax.add_patch(self.uncertainty_ellipse)
        self.uncertainty_ellipse.set_visible(False)


    def update_frame(self, simulation):
        for index, marker in enumerate(self.bubble_markers):
            if index < len(simulation.bubble_positions):
                marker.set_center(tuple(simulation.bubble_positions[index]))
                marker.set_visible(True)
            else:
                marker.set_visible(False)

        self.fish_marker.set_center(simulation.fish.position)
        self.duck_marker.set_center(simulation.duck.position)
        self.baseline_duck_marker.set_center(simulation.baseline_duck.position)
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



    def set_fish_visible(self, visible):
        self.fish_marker.set_visible(visible)
        self.target_marker.set_visible(visible)
        
    def set_baseline_duck_visible(self, visible):
        self.baseline_duck_marker.set_visible(visible)

    def update_scale(self):
        pond_width = abs(
            self.ax.get_xlim()[1] - self.ax.get_xlim()[0]
        )

        pixels_per_unit = self.ax.bbox.width / pond_width

        linewidth = 0.035 * pixels_per_unit * 72 / self.ax.figure.dpi

        self.uncertainty_ellipse.set_linewidth(linewidth)