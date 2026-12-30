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


function setupPondControls(renderer) {
    const duckPovButton =
        document.getElementById("duck-pov-button");

    const compareDucksButton =
        document.getElementById("compare-ducks-button");

    const minimalModeButton =
        document.getElementById("minimal-mode-button");
    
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

    // Minimal mode
    minimalModeButton.addEventListener("click", () => {
        renderer.minimalMode = !renderer.minimalMode;

        minimalModeButton.setAttribute(
            "aria-pressed",
            String(renderer.minimalMode)
        );
    });

    // Enable controls after initialization
    duckPovButton.disabled = false;
    compareDucksButton.disabled = false;
    minimalModeButton.disabled = false;
}


function setupKeyboardShortcuts(renderer) {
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
            "m": "minimal-mode-button",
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


async function initializePond() {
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

    output.textContent = `Simulation time: ${initialSnapshot.simulation_time.toFixed(2)} s`;

    // Prepare the simulation animation
    return () => {
        startAnimation(
            pyodide,
            renderer,
            output,
            parameterPanel,
            initialSnapshot
        );

        setupKeyboardShortcuts(renderer);
    };
}


async function revealPond(x, y) {
    const pondApp = document.getElementById("pond-app");

    pondApp.hidden = false;

    // Radius required to cover the entire viewport
    const radius = Math.hypot(
        Math.max(x, window.innerWidth - x),
        Math.max(y, window.innerHeight - y)
    );

    const duration = 1200;
    const easing = "ease-out";

    // Reveal the pond from the click position
    const animation = pondApp.animate(
        [
            { clipPath: `circle(0px at ${x}px ${y}px)` },
            { clipPath: `circle(${radius}px at ${x}px ${y}px)` }
        ],
        {
            duration,
            delay: 250,
            easing,
            fill: "both"
        }
    );

    // Create staggered ripple rings
    const ripples = [];

    for (let i = 0; i < 3; i++) {
        const ripple = document.createElement("div");

        ripple.className = "entry-ripple";

        Object.assign(ripple.style, {
            left: `${x}px`,
            top: `${y}px`,
            width: `${radius * 2}px`,
            height: `${radius * 2}px`
        });

        document.body.appendChild(ripple);

        const rippleAnimation = ripple.animate(
            [
                {
                    transform: "translate(-50%, -50%) scale(0)",
                    opacity: 1
                },
                {
                    opacity: 0.85,
                    offset: 0.7
                },
                {
                    transform: "translate(-50%, -50%) scale(1)",
                    opacity: 0
                }
            ],
            {
                duration,
                delay: i * 150,
                easing,
                fill: "both"
            }
        );

        ripples.push({ ripple, rippleAnimation });
    }

    // Soften the intro text as the ripple expands
    const introElements = document.querySelectorAll(
        "#intro-title, .intro-description, #enter-pond-button"
    );

    const textAnimations = Array.from(introElements).map(element =>
        element.animate(
            [
                {
                    filter: "blur(0px)",
                    opacity: 1
                },
                {
                    filter: "blur(5px)",
                    opacity: 0.7,
                    offset: 0.5
                },
                {
                    filter: "blur(10px)",
                    opacity: 0
                }
            ],
            {
                duration: 800,
                easing: "ease-out",
                fill: "forwards"
            }
        )
    );

    await Promise.all([
        animation.finished,
        ...ripples.map(({ rippleAnimation }) =>
            rippleAnimation.finished
        ),
        ...textAnimations.map(animation =>
            animation.finished
        )
    ]);

    document.getElementById("intro-screen").hidden = true;

    animation.cancel();

    ripples.forEach(({ ripple }) => ripple.remove());
    textAnimations.forEach(animation => animation.cancel());
}


function setupIntroScreen() {
    const introScreen = document.getElementById("intro-screen");
    const enterButton = document.getElementById("enter-pond-button");
    const pondApp = document.getElementById("pond-app");

    // Initialize the pond in the background
    let pondIsReady = false;

    const pondReady = initializePond().then(
        start => {
            pondIsReady = true;
            return { start };
        },
        error => ({ error })
    );

    introScreen.addEventListener("click", async (event) => {
        const x = event.detail === 0
            ? window.innerWidth / 2
            : event.clientX;

        const y = event.detail === 0
            ? window.innerHeight / 2
            : event.clientY;

        if (!pondIsReady) {
            enterButton.textContent = "loading the pond...";
        }
        enterButton.disabled = true;

        const { start, error } = await pondReady;

        if (error) {
            console.error(error);
            enterButton.textContent = "Unable to load. Please refresh.";
            return;
        }

        start();

        if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
            introScreen.hidden = true;
            pondApp.hidden = false;
        } else {
            await revealPond(x, y);
        }

    }, { once: true });
}

setupIntroScreen();