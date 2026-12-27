import json

from estimation.uncertainty import compute_covariance_ellipse


def get_simulation_snapshot(simulation):
    estimated_position = simulation.estimator.estimated_position
    position_covariance = simulation.estimator.position_covariance

    # Compute the covariance ellipse
    uncertainty_ellipse = None

    if estimated_position is not None and position_covariance is not None:
        width, height, angle = compute_covariance_ellipse(position_covariance)

        uncertainty_ellipse = {
            "width": float(width),
            "height": float(height),
            "angle": float(angle)
        }

    snapshot = {
        "simulation_time": simulation.simulation_time,
        "fish_position": simulation.fish.position.tolist(),
        "duck_position": simulation.duck.position.tolist(),
        "baseline_duck_position": simulation.baseline_duck.position.tolist(),
        "target_position": simulation.target_position.tolist(),
        "estimated_position": (
            estimated_position.tolist()
            if estimated_position is not None
            else None
        ),
        "bubble_positions": [
            bubble.tolist()
            for bubble in simulation.bubble_positions
        ],
        "uncertainty_ellipse": uncertainty_ellipse
    }

    return json.dumps(snapshot)