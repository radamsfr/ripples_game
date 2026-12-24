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

Toggle Duck POV to hide the fish, or open the parameter panel 
to experiment with the filter yourself! (for instructions, see below)

## Experiment with the Filter

![Ripples parameter panel](images/params_and_metrics.png)

| Parameter | State Estimation Concept |
| --- | --- |
| Bubble spread | True measurement noise |
| Bubble uncertainty | Assumed measurement noise covariance (determines R) |
| Fish unpredictability | Assumed process noise covariance (determines Q) |
| Bubble interval | Measurement sampling period |
| Swimming speed | Autonomous reference trajectory speed |

Estimation performance is evaluated in real time using:

| Metric | Purpose |
| --- | --- |
| RMSE | Position estimation accuracy |
| ANEES | State estimation consistency |
| ANIS | Measurement-space consistency |

Both cumulative and rolling statistics are available to explore
the effects of changing filter parameters.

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
