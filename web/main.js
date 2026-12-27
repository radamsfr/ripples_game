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
        "estimation/metrics.py"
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

async function main() {
    const output = document.getElementById("output");

    // Initialize Python
    const pyodide = await loadPyodide();

    // Load NumPy
    await pyodide.loadPackage("numpy");

    // Load Ripples Python modules
    await loadPythonFiles(pyodide);

    // Initialize and test the simulation
    const result = pyodide.runPython(`
from simulation.engine import RipplesSimulation

simulation = RipplesSimulation()

for _ in range(1000):
    simulation.step(0.02)

f"""
Simulation time: {simulation.simulation_time:.2f}
Fish position: {simulation.fish.position}
Kalman duck position: {simulation.duck.position}
Baseline duck position: {simulation.baseline_duck.position}
Estimated position: {simulation.estimator.estimated_position}
Kalman RMSE: {simulation.metrics.rmse:.3f}
"""
    `);

    output.textContent = result;
}

main().catch(error => {
    console.error(error);
    document.getElementById("output").textContent = error.message;
});