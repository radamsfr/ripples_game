import json


def get_simulation_snapshot(simulation):
    estimated_position = simulation.estimator.estimated_position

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
        ]
    }

    return json.dumps(snapshot)