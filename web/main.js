async function loadPythonFiles(pyodide) {
    const files = [
        "simulation/__init__.py",
        "simulation/controllers.py",
        "simulation/trajectories.py",
        "simulation/engine.py",
        "simulation/dynamics.py",
        "simulation/duck.py",
        "simulation/bubbles.py",
        "simulation/fish.py",
        "estimation/__init__.py",
        "estimation/baseline.py",
        "estimation/kalman.py",
        "estimation/metrics.py",
        "estimation/uncertainty.py",
        "web/bridge.py"
    ];

    const timestamp = Date.now();

    for (const file of files) {
        const response = await fetch(`../${file}?t=${timestamp}`, {
            cache: "no-store"
        });

        if (!response.ok) {
            throw new Error(`Failed to load ${file}`);
        }

        const content = await response.text();

        const path = `/ripples_game/${file}`;
        const directory = path.substring(0, path.lastIndexOf("/"));

        pyodide.FS.mkdirTree(directory);
        pyodide.FS.writeFile(path, content);
    }

    pyodide.runPython(`
import sys
sys.path.insert(0, "/ripples_game")
    `);
}


async function setupParameterPanel(pyodide) {
    // Load shared UI configuration
    const response = await fetch(
        `../ui_config.json?t=${Date.now()}`,
        { cache: "no-store" }
    );

    if (!response.ok) {
        throw new Error("Failed to load UI configuration");
    }

    const config = await response.json();

    // Retrieve current simulation parameters
    const parameterValues = JSON.parse(
        pyodide.runPython(`
            get_parameter_values(simulation)
        `)
    );

    const container =
        document.getElementById("parameter-content");

    const parameterPanel = new ParameterPanel(container);

    // Generate sliders from configuration
    for (const parameter of config.parameters) {
        parameterPanel.addSlider(
            parameter,
            parameterValues[parameter.id],
            (value) => {
                pyodide.runPython(`
                    set_parameter_value(
                        simulation,
                        ${JSON.stringify(parameter.id)},
                        ${value}
                    )
                `);
            }
        );
    }

    parameterPanel.createMetricsTable(config.metric_tooltips);

    parameterPanel.createResetButtons(
        () => {
            parameterPanel.resetParameters(parameterValues);
        },
        () => {
            const result = pyodide.runPython(`
                reset_metrics(simulation)
            `);

            const snapshot = JSON.parse(result);

            parameterPanel.updateMetrics(
                snapshot.metrics,
                snapshot.expected_nees,
                snapshot.expected_nis
            );
        }
    );

    return parameterPanel;
}


function startAnimation(pyodide, renderer, output, parameterPanel, initialSnapshot) {
    const dt = 0.02;

    let previousTime = null;
    let accumulator = 0.0;

    let isPaused = false;
    let latestSnapshot = initialSnapshot;
    let cursorPosition = null;

    // Pause and resume controls
    const pauseButton = document.getElementById("pause-button");

    pauseButton.disabled = false;

    pauseButton.addEventListener("click", () => {
        isPaused = !isPaused;

        pauseButton.textContent = isPaused ? "Resume" : "Pause";

        previousTime = null;
        accumulator = 0.0;
    });

    // Cursor tracking
    renderer.canvas.addEventListener("mousemove", (event) => {
        const rect = renderer.canvas.getBoundingClientRect();

        const canvasX =
            (event.clientX - rect.left) *
            (renderer.canvas.width / rect.width);

        const canvasY =
            (event.clientY - rect.top) *
            (renderer.canvas.height / rect.height);

        cursorPosition = renderer.canvasToWorld([
            canvasX,
            canvasY
        ]);
    });

    renderer.canvas.addEventListener("mouseleave", () => {
        cursorPosition = null;
    });

    function updateFrame(currentTime) {
        if (previousTime === null) {
            previousTime = currentTime;
        }

        // Convert milliseconds to seconds
        const elapsedTime = (currentTime - previousTime) / 1000;
        previousTime = currentTime;

        // Render the frozen simulation state while paused
        if (isPaused) {
            renderer.render(latestSnapshot);

            requestAnimationFrame(updateFrame);
            return;
        }

        // Accumulate elapsed simulation time
        accumulator += Math.min(elapsedTime, 0.1);

        // Determine how many simulation steps to perform
        const numSteps = Math.floor(accumulator / dt);

        if (numSteps > 0) {
            accumulator -= numSteps * dt;

            const targetPosition = cursorPosition === null ? "None" : JSON.stringify(cursorPosition);

            const result = pyodide.runPython(`
                for _ in range(${numSteps}):
                    simulation.step(
                        ${dt},
                        target_position=${targetPosition}
                    )

                get_simulation_snapshot(simulation)
            `);

            const snapshot = JSON.parse(result);
            latestSnapshot = snapshot;

            renderer.render(snapshot);

            parameterPanel.updateMetrics(
                snapshot.metrics,
                snapshot.expected_nees,
                snapshot.expected_nis
            );

            output.textContent =
                `Simulation time: ${snapshot.simulation_time.toFixed(2)} s`;
        }

        requestAnimationFrame(updateFrame);
    }

    requestAnimationFrame(updateFrame);
}


function setupPondControls(renderer) {
    const duckPovButton =
        document.getElementById("duck-pov-button");

    const compareDucksButton =
        document.getElementById("compare-ducks-button");

    // Duck POV
    duckPovButton.addEventListener("click", () => {
        renderer.fishIsVisible = !renderer.fishIsVisible;

        duckPovButton.textContent = renderer.fishIsVisible
            ? "Duck POV"
            : "Show Fish";
    });

    // Duck comparison
    compareDucksButton.addEventListener("click", () => {
        renderer.comparisonIsVisible =
            !renderer.comparisonIsVisible;

        compareDucksButton.textContent = renderer.comparisonIsVisible
            ? "Hide Second Duck"
            : "Compare Ducks";
    });

    // Enable controls after initialization
    duckPovButton.disabled = false;
    compareDucksButton.disabled = false;
}


function setupKeyboardShortcuts() {
    document.addEventListener("keydown", (event) => {
        // Ignore repeated presses and browser shortcuts
        if (
            event.repeat ||
            event.ctrlKey ||
            event.metaKey ||
            event.altKey ||
            event.defaultPrevented
        ) {
            return;
        }

        const target = event.target;

        // Preserve normal text input
        if (
            target.isContentEditable ||
            target.closest("input:not([type='range']), textarea, select")
        ) {
            return;
        }

        const key = event.key.toLowerCase();

        // Preserve native Space behavior on focused controls
        if (
            key === " " &&
            target.closest("button, input, summary, a")
        ) {
            return;
        }

        const shortcuts = {
            " ": "pause-button",
            "d": "duck-pov-button",
            "c": "compare-ducks-button",
            "r": event.shiftKey
                ? "reset-params-button"
                : "reset-metrics-button"
        };

        if (key === "a") {
            const panel = document.getElementById("parameter-panel");

            panel.open = !panel.open;

            event.preventDefault();
        } else if (shortcuts[key]) {
            document.getElementById(shortcuts[key]).click();

            event.preventDefault();
        }
    });
}


async function main() {
    const output = document.getElementById("output");

    // Initialize Python
    const pyodide = await loadPyodide();

    // Load NumPy
    await pyodide.loadPackage("numpy");

    // Load Ripples Python modules
    await loadPythonFiles(pyodide);

    // Initialize the simulation
    const result = pyodide.runPython(`
        from simulation.engine import RipplesSimulation
        from web.bridge import (
            get_simulation_snapshot,
            get_parameter_values,
            set_parameter_value,
            reset_metrics
        )

        simulation = RipplesSimulation()

        get_simulation_snapshot(simulation)
    `);

    // Initialize the renderer
    const canvas = document.getElementById("pond");
    const renderer = new PondRenderer(canvas);

    // Initialize pond controls
    setupPondControls(renderer);

    // Initialize parameter panel
    const parameterPanel = await setupParameterPanel(pyodide);

    // Initialize and render the simulation snapshot
    const initialSnapshot = JSON.parse(result);
    renderer.render(initialSnapshot);

    // Start the animation
    startAnimation(pyodide, renderer, output, parameterPanel, initialSnapshot);

    // Initialize keyboard shortcuts
    setupKeyboardShortcuts();
}


function setupIntroScreen() {
    const introScreen = document.getElementById("intro-screen");
    const pondApp = document.getElementById("pond-app");

    introScreen.addEventListener("click", () => {
        introScreen.hidden = true;
        pondApp.hidden = false;

        main().catch(error => {
            console.error(error);
            document.getElementById("output").textContent = error.message;
        });
    }, { once: true });
}

setupIntroScreen();