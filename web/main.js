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

    for (const file of files) {
        const response = await fetch(`../${file}`);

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


function startAnimation(pyodide, renderer, output) {
    const dt = 0.02;

    let previousTime = null;
    let accumulator = 0.0;

    let cursorPosition = null;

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

            renderer.render(snapshot);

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
        from web.bridge import get_simulation_snapshot

        simulation = RipplesSimulation()

        get_simulation_snapshot(simulation)
    `);

    // Initialize the renderer
    const canvas = document.getElementById("pond");
    const renderer = new PondRenderer(canvas);

    // Initialize pond controls
    setupPondControls(renderer);

    // Render the initial state
    renderer.render(JSON.parse(result));

    // Start the animation
    startAnimation(pyodide, renderer, output);
}


main().catch(error => {
    console.error(error);
    document.getElementById("output").textContent = error.message;
});