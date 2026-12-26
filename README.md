# Ripples 🦆 - a Kalman filtering playground

![Ripples interactive pond](images/pond.png)

I wanted to get more familiar with Kalman filtering 
so I made this interactive visualizer + exposed useful 
metrics to see the filter's performance.

A fish (moving autonomously or following your cursor)
swims beneath the surface, leaving behind bubbles that
provide noisy measurements of its position. A duck, unable to
see the fish directly, uses a Kalman filter to estimate its
motion and follow it.

The phantom fish represents the Kalman filter's estimated
position, while the surrounding ellipse represents its
95% position uncertainty region.

## Play Around!

- Move your cursor around the pond to guide the fish.
- **Duck POV:** Hide the true fish and see what the duck sees.
- **Compare ducks:** Introduce a second duck that follows
  only the most recent bubble measurement.
- **Adjust the params:** Experiment with the Kalman filter
  and observe its performance in real time.

## Experiment with the Filter

![Ripples parameter panel](images/params_and_metrics.png)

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
controllers, allowing us to compare their estimation strategies.

## Project Structure

```text
estimation/       Kalman filtering and estimation metrics
simulation/       System dynamics, controllers, and sensor models
visualization/    Pond rendering and interactive parameter controls
tests/            Unit tests and simulation diagnostics
images/           Project screenshots
interactive.py    Interactive application entry point
```

## Play With It Yourself!

Clone the repository:

```bash
git clone https://github.com/radamsfr/ripples_game.git
cd ripples_game
```

Install the dependencies:

```bash
pip install -r requirements.txt
```

Launch the interactive simulation:

```bash
python interactive.py
```
