import numpy as np
from simulation.bubbles import BubbleSensor

state = np.array([5.0, 3.0, 1.0, 0.0])

def test_no_dropout():
    sensor = BubbleSensor(dropout_probability=0.0, seed=42)

    for _ in range(100):
        assert sensor.measure(state) is not None

def test_complete_dropout():
    sensor = BubbleSensor(dropout_probability=1.0, seed=42)

    for _ in range(100):
        assert sensor.measure(state) is None

def test_dropout_frequency():
    probability = 0.3
    sensor = BubbleSensor(
        dropout_probability=probability,
        seed=42
    )

    num_samples = 10000
    num_dropped = 0

    for _ in range(num_samples):
        if sensor.measure(state) is None:
            num_dropped += 1

    observed_probability = num_dropped / num_samples

    print(f"Expected dropout: {probability:.3f}")
    print(f"Observed dropout: {observed_probability:.3f}")

    assert abs(observed_probability - probability) < 0.02

def test_reproducibility():
    sensor1 = BubbleSensor(dropout_probability=0.3, seed=42)
    sensor2 = BubbleSensor(dropout_probability=0.3, seed=42)

    for _ in range(100):
        z1 = sensor1.measure(state)
        z2 = sensor2.measure(state)

        if z1 is None:
            assert z2 is None
        else:
            assert z2 is not None
            np.testing.assert_array_equal(z1, z2)