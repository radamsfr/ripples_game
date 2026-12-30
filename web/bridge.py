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
        "bubble_timestamps": simulation.bubble_timestamps,
        "uncertainty_ellipse": uncertainty_ellipse,
        "metrics": get_metric_values(simulation),
        "expected_nees": int(simulation.fish.state.size),
        "expected_nis": int(simulation.sensor.H.shape[0])
    }

    return json.dumps(snapshot)


def get_parameter_values(simulation):
    parameter_values = {
        "bubble_spread": float(
            simulation.sensor.noise_std
        ),
        "bubble_uncertainty": float(
            simulation.estimator.measurement_noise_std
        ),
        "fish_unpredictability": float(
            simulation.estimator.acceleration_noise_std
        ),
        "bubble_frequency": float(
            1 / simulation.bubble_interval
        ),
        "swimming_speed": float(
            simulation.swimming_speed
        ),
        "missing_bubbles": float(
            simulation.sensor.dropout_probability * 100
        )
    }

    return json.dumps(parameter_values)


def set_parameter_value(simulation, parameter_id, value):
    value = float(value)

    parameter_setters = {
        "bubble_spread":
            simulation.sensor.set_noise_std,

        "bubble_uncertainty":
            simulation.estimator.set_measurement_noise_std,

        "fish_unpredictability":
            simulation.estimator.set_acceleration_noise_std,

        "bubble_frequency":
            lambda frequency:
                simulation.set_bubble_interval(1 / frequency),

        "swimming_speed":
            simulation.set_swimming_speed,

        "missing_bubbles":
            lambda percentage:
                simulation.sensor.set_dropout_probability(
                    percentage / 100
                )
    }
    
    parameter_setters[parameter_id](value)
    
    
def get_metric_values(simulation):
    metrics = simulation.metrics
    baseline_metrics = simulation.baseline_metrics

    def serialize(value):
        return float(value) if value is not None else None

    return {
        "KF RMSE": {
            "rolling": serialize(metrics.rolling_rmse),
            "total": serialize(metrics.rmse)
        },
        "Baseline RMSE": {
            "rolling": serialize(baseline_metrics.rolling_rmse),
            "total": serialize(baseline_metrics.rmse)
        },
        "ANEES": {
            "rolling": serialize(metrics.rolling_anees),
            "total": serialize(metrics.anees)
        },
        "ANIS": {
            "rolling": serialize(metrics.rolling_anis),
            "total": serialize(metrics.anis)
        }
    }
    

def reset_metrics(simulation):
    simulation.metrics.reset()
    simulation.baseline_metrics.reset()

    return get_simulation_snapshot(simulation)