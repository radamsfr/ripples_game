from matplotlib.widgets import Slider


class ParameterPanel:
    def __init__(self, fig):
        self.fig = fig

        self.axes = []
        self.widgets = []
        self.visible = False

        # Layout configuration
        self.left = 0.65
        self.width = 0.25
        self.slider_height = 0.025
        self.top_margin = 0.06
        self.vertical_spacing = 0.075

    def add_slider(
        self,
        title,
        valmin,
        valmax,
        valinit,
        valstep,
        valfmt,
        callback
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

        ax.set_title(title, fontsize=10, loc="left")
        slider.on_changed(callback)

        self.axes.append(ax)
        self.widgets.append(slider)
        
        ax.set_visible(self.visible)
        slider.set_active(self.visible)

        return slider

    def set_visible(self, visible):
        self.visible = visible
        for ax, widget in zip(self.axes, self.widgets):
            ax.set_visible(visible)
            widget.set_active(visible)

    def update_layout(self, pond_bbox):
        vertical_pos = pond_bbox.y1 - self.top_margin - self.slider_height

        for index, ax in enumerate(self.axes):
            ax.set_position([
                self.left,
                vertical_pos - index * self.vertical_spacing,
                self.width,
                self.slider_height
            ])

    def reset(self):
        for widget in self.widgets:
            widget.reset()