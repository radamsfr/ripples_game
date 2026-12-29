import json

import numpy as np
import pytest

from simulation.engine import RipplesSimulation
from web.bridge import (
    get_simulation_snapshot,
    get_parameter_values,
    set_parameter_value,
    reset_metrics
)


def test_initial_snapshot():
    simulation = RipplesSimulation()

    snapshot = json.loads(
        get_simulation_snapshot(simulation)
    )

    assert snapshot["simulation_time"] == 0.0
    assert snapshot["fish_position"] == [5.0, 5.0]
    assert snapshot["estimated_position"] is None
    assert snapshot["uncertainty_ellipse"] is None
    assert snapshot["bubble_positions"] == []

    assert snapshot["expected_nees"] == 4
    assert snapshot["expected_nis"] == 2
    
def test_simulation_snapshot():
    simulation = RipplesSimulation()

    for _ in range(100):
        simulation.step(0.02)

    snapshot = json.loads(
        get_simulation_snapshot(simulation)
    )

    assert snapshot["simulation_time"] == pytest.approx(2.0)
    assert snapshot["estimated_position"] is not None
    assert snapshot["uncertainty_ellipse"] is not None
    assert len(snapshot["bubble_positions"]) > 0

    assert snapshot["metrics"]["KF RMSE"]["total"] is not None
    assert snapshot["metrics"]["Baseline RMSE"]["total"] is not None

    # Verify strict JSON compatibility
    json.dumps(snapshot, allow_nan=False)
    
def test_parameter_values():
    simulation = RipplesSimulation()

    values = json.loads(
        get_parameter_values(simulation)
    )

    expected_values = {
        "bubble_spread": simulation.sensor.noise_std,
        "bubble_uncertainty": simulation.estimator.measurement_noise_std,
        "fish_unpredictability": simulation.estimator.acceleration_noise_std,
        "bubble_frequency": 1 / simulation.bubble_interval,
        "swimming_speed": simulation.swimming_speed,
        "missing_bubbles": simulation.sensor.dropout_probability * 100
    }

    assert values == pytest.approx(expected_values)
    
@pytest.mark.parametrize("parameter_id, value, alternate", [
    ("bubble_spread", 0.8, 1.2),
    ("bubble_uncertainty", 0.5, 0.7),
    ("fish_unpredictability", 20.0, 25.0),
    ("bubble_frequency", 10.0, 15.0),
    ("swimming_speed", 4.0, 5.0),
    ("missing_bubbles", 75.0, 50.0)
])
def test_parameter_setters(parameter_id, value, alternate):
    simulation = RipplesSimulation()

    initial_values = json.loads(
        get_parameter_values(simulation)
    )

    # Ensure the new value differs from the initial value
    if initial_values[parameter_id] == pytest.approx(value):
        value = alternate

    set_parameter_value(simulation, parameter_id, value)

    updated_values = json.loads(
        get_parameter_values(simulation)
    )

    # Verify that only the selected parameter was updated
    expected_values = initial_values.copy()
    expected_values[parameter_id] = value

    assert updated_values == pytest.approx(expected_values)
    
def test_parameter_conversions():
    simulation = RipplesSimulation()

    set_parameter_value(simulation, "bubble_frequency", 10)
    set_parameter_value(simulation, "missing_bubbles", 75)

    assert simulation.bubble_interval == pytest.approx(0.1)
    assert simulation.sensor.dropout_probability == pytest.approx(0.75)
    
def test_reset_metrics():
    simulation = RipplesSimulation()

    for _ in range(100):
        simulation.step(0.02)

    previous_time = simulation.simulation_time
    previous_position = simulation.fish.position.copy()

    snapshot = json.loads(reset_metrics(simulation))

    for metric in snapshot["metrics"].values():
        assert metric["rolling"] is None
        assert metric["total"] is None

    assert simulation.simulation_time == previous_time

    np.testing.assert_allclose(
        simulation.fish.position,
        previous_position
    )