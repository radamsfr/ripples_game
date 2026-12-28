class ParameterPanel {
    constructor(container) {
        this.container = container;
        this.sliders = new Map();
    }

    addSlider(parameter, initialValue, callback) {
        const row = document.createElement("div");
        row.className = "parameter-row";

        // Parameter label
        const label = document.createElement("label");

        label.htmlFor = parameter.id;
        label.textContent = parameter.label;

        const concept = document.createElement("span");
        concept.className = "parameter-concept";
        concept.textContent = parameter.concept;

        label.append(" ", concept);

        // Slider
        const slider = document.createElement("input");

        slider.type = "range";
        slider.id = parameter.id;
        slider.min = parameter.min;
        slider.max = parameter.max;
        slider.step = parameter.step;
        slider.value = initialValue;

        // Displayed numerical value
        const valueDisplay = document.createElement("span");

        valueDisplay.className = "parameter-value";

        function updateValueDisplay() {
            const value = Number(slider.value);

            valueDisplay.textContent =
                value.toFixed(parameter.decimals) +
                (parameter.suffix ?? "");
        }

        updateValueDisplay();

        // Slider event handler
        slider.addEventListener("input", () => {
            updateValueDisplay();
            callback(Number(slider.value));
        });

        // Horizontal slider and value layout
        const sliderRow = document.createElement("div");
        sliderRow.className = "slider-row";

        sliderRow.append(slider, valueDisplay);
        row.append(label, sliderRow);

        this.container.appendChild(row);

        this.sliders.set(parameter.id, slider);
    }
}