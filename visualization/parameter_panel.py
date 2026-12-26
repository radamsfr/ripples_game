from matplotlib.widgets import Slider, Button
from textwrap import fill

class ParameterPanel:
    def __init__(self, fig):
        self.fig = fig
        self.visible = False

        # Widgets
        self.sliders = []
        self.buttons = []

        # Layout configuration
        self.left = 0.65
        self.width = 0.25
        self.slider_height = 0.025
        self.top_margin = 0.035
        self.vertical_spacing = 0.055
        self.button_height = 0.04
        self.button_gap = 0.015

        # Tooltip state
        self.info_icons = {}
        self._active_icon = None

        # Create persistent display artists
        self._create_tooltip()
        self._create_metrics_display()


    # Parameter controls

    def add_slider(
        self,
        title,
        valmin,
        valmax,
        valinit,
        valstep,
        valfmt,
        callback,
        tooltip=None
    ):
        ax = self.fig.add_axes([
            self.left,
            0.5,
            self.width,
            self.slider_height
        ])

        slider = Slider(
            ax=ax,
            label="",
            valmin=valmin,
            valmax=valmax,
            valinit=valinit,
            valstep=valstep,
            valfmt=valfmt
        )

        title_artist = ax.set_title(
            title,
            fontsize=10,
            loc="left"
        )

        if tooltip is not None:
            self._add_info_icon(ax, title_artist, tooltip)
        
        slider.on_changed(callback)

        self.sliders.append(slider)
        
        ax.set_visible(self.visible)
        slider.set_active(self.visible)

        return slider
    
    def add_button(self, title, callback):
        ax = self.fig.add_axes([
            self.left,
            0.5,
            self.width,
            self.button_height
        ])

        button = Button(
            ax=ax,
            label=title
        )

        button.on_clicked(callback)

        self.buttons.append(button)

        ax.set_visible(self.visible)
        button.set_active(self.visible)

        return button


    # Metrics display

    def _create_metrics_display(self):
        self.metrics_ax = self.fig.add_axes([
            self.left,
            0.2,
            self.width,
            0.15
        ])

        self.metrics_ax.set_axis_off()

        # Helper for creating text in axes-relative coordinates
        def add_text(x, y, text, ha="left"):
            return self.metrics_ax.text(
                x,
                y,
                text,
                transform=self.metrics_ax.transAxes,
                ha=ha,
                va="center",
                fontsize=10
            )

        # Column headers
        add_text(0.0, 0.94, "Metric")
        add_text(0.58, 0.94, "Rolling", ha="right")
        add_text(1.0, 0.94, "Total", ha="right")

        # Header separator
        self.metrics_ax.plot(
            [0, 1],
            [0.82, 0.82],
            transform=self.metrics_ax.transAxes,
            color="gray",
            linewidth=0.8
        )
        
        metric_descriptions = {
            "KF RMSE": (
                "Root Mean Squared Error. Measures the magnitude "
                "of the fish's position estimation error. "
                "Lower values indicate more accurate position estimates."
            ),
            "Baseline RMSE": (
                "Root Mean Squared Error of the baseline estimator "
                "(purple duck). Only uses the most recent bubble "
                "measurement."
            ),
            "ANEES": (
                "Average Normalized Estimation Error Squared. "
                "Measures whether the filter's uncertainty agrees "
                "with its actual estimation errors. Values consistently "
                "above 4 suggest overconfidence, while values below 4 "
                "suggest excessive uncertainty."
            ),
            "ANIS": (
                "Average Normalized Innovation Squared. "
                "Measures whether measurement residuals agree with "
                "their predicted uncertainty. Values consistently "
                "above 2 suggest underestimated innovation uncertainty, "
                "while values below 2 suggest overestimated uncertainty. "
                "Does not require ground truth."
            )
        }
        
        metric_colors = {
            "KF RMSE": "gold",
            "Baseline RMSE": "#C9A0DC"
        }

        # Metric rows
        self.metric_values = {}

        for name, y in zip(
            ["KF RMSE", "Baseline RMSE", "ANEES", "ANIS"],
            [0.70, 0.53, 0.36, 0.19]
        ):
            label_x = 0.0

            if name in metric_colors:
                self.metrics_ax.plot(
                    0.015, y,
                    marker="o",
                    markersize=6,
                    color=metric_colors[name],
                    linestyle="none",
                    transform=self.metrics_ax.transAxes
                )

                label_x = 0.06

            label = add_text(label_x, y, name)

            self._add_info_icon(
                self.metrics_ax,
                label,
                metric_descriptions[name],
                next_to_label=True
            )

            rolling = add_text(0.58, y, "--", ha="right")
            total = add_text(1.0, y, "--", ha="right")

            self.metric_values[name] = (rolling, total)

        # Expected values
        self.expected_nees_text = add_text(
            0.0, 0.03, "Expected NEES: 4.0"
        )

        self.expected_nis_text = add_text(
            1.0, 0.03, "Expected NIS: 2.0", ha="right"
        )

        self.metrics_ax.set_visible(self.visible)
        
    def update_metrics_display(self, simulation):
        metrics = simulation.metrics
        baseline_metrics = simulation.baseline_metrics

        def format_metric(value, decimals):
            return "--" if value is None else f"{value:.{decimals}f}"

        values = {
            "KF RMSE": (metrics.rolling_rmse, metrics.rmse, 3),
            "Baseline RMSE": (baseline_metrics.rolling_rmse, baseline_metrics.rmse, 3),
            "ANEES": (metrics.rolling_anees, metrics.anees, 2),
            "ANIS": (metrics.rolling_anis, metrics.anis, 2)
        }

        for name, (rolling, total, decimals) in values.items():
            rolling_text, total_text = self.metric_values[name]

            rolling_text.set_text(format_metric(rolling, decimals))
            total_text.set_text(format_metric(total, decimals))

        self.expected_nees_text.set_text(
            f"Expected NEES: {simulation.fish.state.size:.1f}"
        )

        self.expected_nis_text.set_text(
            f"Expected NIS: {simulation.sensor.H.shape[0]:.1f}"
        )


    # Info icons and tooltips

    def _create_tooltip(self):
        self.tooltip = self.fig.text(
            0.0,
            0.0,
            "",
            fontsize=10,
            ha="right",
            va="top",
            multialignment="left",
            visible=False,
            zorder=100,
            bbox=dict(
                boxstyle="round,pad=0.5",
                facecolor="#FFFFF0",
                edgecolor="gray",
                alpha=0.95
            )
        )

    def _add_info_icon(self, ax, label, description, *, next_to_label=False):
        xycoords = label if next_to_label else (ax.transAxes, label)
        x_offset = 9 if next_to_label else -5

        icon = ax.annotate(
            "i",
            xy=(1.0, 0.5),
            xycoords=xycoords,
            xytext=(x_offset, 0),
            textcoords="offset points",
            ha="center",
            va="center",
            fontsize=8,
            fontweight="bold",
            color="gray",
            annotation_clip=False,
            bbox=dict(
                boxstyle="circle,pad=0.2",
                facecolor="none",
                edgecolor="gray",
                linewidth=0.8
            )
        )

        self.info_icons[icon] = description

    def on_mouse_move(self, event):
        if not self.visible:
            return

        for icon, description in self.info_icons.items():
            contains, _ = icon.contains(event)

            if contains:
                if self._active_icon is icon:
                    return

                self._active_icon = icon

                x, y = self.fig.transFigure.inverted().transform(
                    (event.x, event.y)
                )

                self.tooltip.set_position((x - 0.015, y))
                self.tooltip.set_text(fill(description, width=40))
                self.tooltip.set_visible(True)

                self.fig.canvas.draw_idle()
                return

        self.hide_tooltip()

    def hide_tooltip(self):
        self._active_icon = None

        if self.tooltip.get_visible():
            self.tooltip.set_visible(False)
            self.fig.canvas.draw_idle()


    # Responsive layout

    def update_layout(self, pond_bbox):
        # Scale vertical dimensions relative to the original pond height
        scale = pond_bbox.height / 0.5

        self._layout_sliders(pond_bbox, scale)
        self._layout_metrics(pond_bbox)
        self._layout_buttons(pond_bbox, scale)
        self._scale_metrics_text()

    def _layout_sliders(self, pond_bbox, scale):
        slider_height = self.slider_height * scale
        top_margin = self.top_margin * scale
        vertical_spacing = self.vertical_spacing * scale

        vertical_pos = pond_bbox.y1 - top_margin - slider_height
        
        # Reserve space for the metrics section
        metrics_top = pond_bbox.y0 + 0.40 * pond_bbox.height
        metrics_gap = 0.04 * pond_bbox.height

        # Lowest permitted slider position
        lowest_slider_pos = metrics_top + metrics_gap

        # Available vertical space for arranging sliders
        available_height = vertical_pos - lowest_slider_pos

        num_sliders = len(self.sliders)

        if num_sliders > 1:
            vertical_spacing = min(
                vertical_spacing,
                available_height / (num_sliders - 1)
            )

        for index, slider in enumerate(self.sliders):
            slider.ax.set_position([
                self.left,
                vertical_pos - index * vertical_spacing,
                self.width,
                slider_height
            ])

    def _layout_metrics(self, pond_bbox):
        metrics_bottom = pond_bbox.y0 + 0.11 * pond_bbox.height
        metrics_height = 0.29 * pond_bbox.height

        self.metrics_ax.set_position([
            self.left,
            metrics_bottom,
            self.width,
            metrics_height
        ])

    def _layout_buttons(self, pond_bbox, scale):
        num_buttons = len(self.buttons)

        if num_buttons == 0:
            return

        button_height = self.button_height * scale
        button_width = (
            self.width - (num_buttons - 1) * self.button_gap
        ) / num_buttons

        for index, button in enumerate(self.buttons):
            button.ax.set_position([
                self.left + index * (button_width + self.button_gap),
                pond_bbox.y0,
                button_width,
                button_height
            ])

    def _scale_metrics_text(self):
        # Convert the metrics axes dimensions to points
        figure_width, figure_height = self.fig.get_size_inches()
        metrics_bbox = self.metrics_ax.get_position()

        metrics_width_points = metrics_bbox.width * figure_width * 72
        metrics_height_points = metrics_bbox.height * figure_height * 72

        font_size = min(
            12.0,
            metrics_width_points / 28,
            metrics_height_points / 8
        )

        for text in self.metrics_ax.texts:
            if text in self.info_icons:
                text.set_fontsize(min(8, font_size))
            else:
                text.set_fontsize(font_size)

    # Panel visibility

    def set_visible(self, visible):
        self.visible = visible

        for widget in self.sliders + self.buttons:
            widget.ax.set_visible(visible)
            widget.set_active(visible)

        self.metrics_ax.set_visible(visible)
        
        if not visible:
            self.hide_tooltip()
    
    def reset(self):
        for slider in self.sliders:
            slider.reset()