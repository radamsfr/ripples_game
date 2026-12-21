from matplotlib.widgets import Slider, Button


class ParameterPanel:
    def __init__(self, fig):
        self.fig = fig

        self.sliders = []
        self.buttons = []
        self.visible = False

        # Layout configuration
        self.left = 0.65
        self.width = 0.25
        self.slider_height = 0.025
        self.top_margin = 0.06
        self.vertical_spacing = 0.075
        
        self.button_height = 0.04
        self.button_gap = 0.015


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
        

    def update_layout(self, pond_bbox):
        # Scale vertical dimensions relative to the pond height
        scale = pond_bbox.height / 0.5

        slider_height = self.slider_height * scale
        top_margin = self.top_margin * scale
        vertical_spacing = self.vertical_spacing * scale
        button_height = self.button_height * scale

        # Position sliders vertically
        vertical_pos = pond_bbox.y1 - top_margin - slider_height

        for index, slider in enumerate(self.sliders):
            slider.ax.set_position([
                self.left,
                vertical_pos - index * vertical_spacing,
                self.width,
                slider_height
            ])

        # Position buttons horizontally at the bottom
        num_buttons = len(self.buttons)

        if num_buttons > 0:
            button_width = (self.width - (num_buttons - 1) * self.button_gap) / num_buttons

            for index, button in enumerate(self.buttons):
                button.ax.set_position([
                    self.left + index * (button_width + self.button_gap),
                    pond_bbox.y0,
                    button_width,
                    button_height
                ])
    
    def set_visible(self, visible):
        self.visible = visible

        for widget in self.sliders + self.buttons:
            widget.ax.set_visible(visible)
            widget.set_active(visible)
    
    def reset(self):
        for slider in self.sliders:
            slider.reset()