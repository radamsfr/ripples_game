# Ripples 🦆 - an interactive Kalman filtering visualizer

### [Play Ripples!](https://radamsfr.github.io/ripples_game/web/)

![Ripples thumbnail](images/ripples-thumbnail-big.png)

I wanted to get more familiar with Kalman filtering 
so I made this interactive visualizer + exposed useful 
metrics to see the filter's performance.

A fish (moving autonomously or following your cursor)
swims beneath the surface of the water, leaving behind bubbles 
that provide noisy measurements of its position. A duck, unable 
to see the fish directly, uses a Kalman filter to estimate its
motion and follow it.

The phantom fish represents the Kalman filter's estimated
position, while the surrounding ellipse represents its
95% position uncertainty region.

## Play Around!

- Move your cursor around the pond to guide the fish.
  On mobile, tap anywhere in the pond to set its target.
- **Duck POV:** Hide the true fish and see what the duck sees.
- **Pause / Resume:** Freeze the simulation to inspect
  its state and metrics.
- **Compare ducks:** Introduce a second duck that follows
  only the most recent bubble measurement.
- **Adjust the params:** Experiment with the Kalman filter
  and observe its performance in real time.
- **Minimal mode:** Hide decorative elements for a cleaner
  visualization of the simulation.

### Keyboard Shortcuts

| Key | Action |
| --- | --- |
| D | Duck POV |
| Space | Pause / Resume |
| C | Compare ducks |
| A | Adjust the params |
| R | Reset metrics |
| Shift + R | Reset params |
| M | Minimal mode |

## Experiment with the Filter

![Ripples parameter panel](images/ripples-fullscreen.png)

| Parameter | State Estimation Concept |
| --- | --- |
| Bubble spread | True measurement noise |
| Bubble uncertainty | Assumed measurement noise (R) |
| Fish unpredictability | Assumed process noise (Q) |
| Bubble frequency | Sensor measurement rate |
| Swimming speed | Autonomous reference trajectory speed |
| Missing bubbles | Measurement dropout probability |

Hover over the info icons to learn more about each parameter
and metric.

Estimation performance is evaluated in real time using:

| Metric | Purpose |
| --- | --- |
| KF RMSE | Kalman filter position estimation accuracy |
| Baseline RMSE | Latest measurement estimator accuracy |
| ANEES | State estimation consistency |
| ANIS | Measurement-space consistency |

Both cumulative and rolling statistics are available to explore
the effects of changing filter parameters.

The two ducks receive identical measurements and use identical
controllers so you can compare their estimation strategies.

## Implementation

Ripples is built around a Python simulation engine that runs
directly in the browser via Pyodide, with a frontend written
in HTML, CSS, and JavaScript.

A Matplotlib-based desktop visualization is also available.


## Project Structure

```text
estimation/       Kalman filtering and estimation metrics
simulation/       System dynamics, controllers, and sensor models
visualization/    Matplotlib rendering and parameter controls
web/              Web frontend and Python-JavaScript bridge
tests/            Unit tests and simulation diagnostics
images/           Project screenshots
ui_config.json    Shared parameter and tooltip configuration
interactive.py    Desktop application entry point
```

## Run Ripples Locally

Clone the repository:

```bash
git clone https://github.com/radamsfr/ripples_game.git
cd ripples_game
```

### Web Version

Start a local HTTP server from the repository root:

```bash
python -m http.server 8000
```

Open http://localhost:8000/web/ in your browser.

### Desktop Version

Install the dependencies:

```bash
pip install -r requirements.txt
```

Launch the interactive simulation:

```bash
python interactive.py
```

### Tests

```bash
python -m pytest -v
```