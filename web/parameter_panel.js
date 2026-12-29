class ParameterPanel {
    constructor(container) {
        this.container = container;
        this.sliders = new Map();
        this.metricValues = new Map();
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

        // tooltip
        const labelRow = document.createElement("div");
        labelRow.className = "parameter-label-row";

        const tooltip = this.createTooltip(
            parameter.label,
            parameter.tooltip
        );

        labelRow.append(label, tooltip);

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
        row.append(labelRow, sliderRow);

        this.container.appendChild(row);

        this.sliders.set(parameter.id, slider);
    }


    createMetricsTable(metricTooltips) {
        const table = document.createElement("table");
        table.className = "metrics-table";

        table.innerHTML = `
            <thead>
                <tr>
                    <th>Metric</th>
                    <th>Rolling</th>
                    <th>Total</th>
                </tr>
            </thead>
            <tbody></tbody>
        `;

        const body = table.querySelector("tbody");

        const metrics = [
            "KF RMSE",
            "Baseline RMSE",
            "ANEES",
            "ANIS"
        ];

        for (const name of metrics) {
            const row = body.insertRow();

            const label = document.createElement("th");
            label.scope = "row";
            
            if (name === "KF RMSE" || name === "Baseline RMSE") {
                const marker = document.createElement("span");

                marker.className =
                    name === "KF RMSE"
                        ? "legend-marker kalman-duck-icon"
                        : "legend-marker baseline-duck-icon";

                label.append(marker);
            }

            label.append(name);

            label.append(
                this.createTooltip(name, metricTooltips[name])
            );

            row.appendChild(label);

            const rolling = row.insertCell();
            const total = row.insertCell();

            rolling.textContent = "--";
            total.textContent = "--";

            this.metricValues.set(name, {
                rolling,
                total
            });
        }

        this.container.appendChild(table);

        const expectedValues = document.createElement("div");
        expectedValues.className = "expected-metrics";

        this.expectedNEES = document.createElement("span");
        this.expectedNIS = document.createElement("span");

        expectedValues.append(
            this.expectedNEES,
            this.expectedNIS
        );

        this.container.appendChild(expectedValues);
    }

    updateMetrics(metrics, expectedNEES, expectedNIS) {
        for (const [name, cells] of this.metricValues) {
            const values = metrics[name];

            const decimals = name.includes("RMSE") ? 3 : 2;

            const format = (value) =>
                value === null ? "--" : value.toFixed(decimals);

            cells.rolling.textContent = format(values.rolling);
            cells.total.textContent = format(values.total);
        }

        this.expectedNEES.textContent =
            `Expected NEES: ${expectedNEES.toFixed(1)}`;

        this.expectedNIS.textContent =
            `Expected NIS: ${expectedNIS.toFixed(1)}`;
    }


    resetParameters(defaultValues) {
        for (const [id, slider] of this.sliders) {
            slider.value = defaultValues[id];

            slider.dispatchEvent(new Event("input"));
        }
    }


    createResetButtons(onResetParams, onResetMetrics) {
        const container = document.createElement("div");
        container.className = "reset-controls";

        const resetParamsButton = document.createElement("button");

        resetParamsButton.id = "reset-params-button";
        resetParamsButton.type = "button";
        resetParamsButton.textContent = "Reset params";
        resetParamsButton.addEventListener("click", onResetParams);

        const resetMetricsButton = document.createElement("button");

        resetMetricsButton.id = "reset-metrics-button";
        resetMetricsButton.type = "button";
        resetMetricsButton.textContent = "Reset metrics";
        resetMetricsButton.addEventListener("click", onResetMetrics);

        container.append(resetParamsButton, resetMetricsButton);

        this.container.appendChild(container);
    }


    createTooltip(name, description) {
        const wrapper = document.createElement("span");
        wrapper.className = "info-tooltip";

        const icon = document.createElement("button");

        icon.type = "button";
        icon.className = "info-icon";
        icon.setAttribute("aria-label", `More information about ${name}`);

        icon.innerHTML = `
            <svg viewBox="0 0 24 24" aria-hidden="true">
                <circle cx="12" cy="12" r="10" />
                <path d="M12 11 V17" stroke-width="1.8" />
                <circle cx="12" cy="7" r="1"
                        fill="currentColor" stroke="none" />
            </svg>
        `;

        const tooltip = document.createElement("span");

        tooltip.className = "tooltip-text";
        tooltip.textContent = description;
        tooltip.setAttribute("role", "tooltip");

        tooltip.id = `tooltip-${name.toLowerCase().replaceAll(" ", "-")}`;
        icon.setAttribute("aria-describedby", tooltip.id);

        wrapper.append(icon, tooltip);

        return wrapper;
    }
}