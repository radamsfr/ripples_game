import numpy as np

from estimation.kalman import KalmanFilter


def test_uninitialized_filter():
    kf = KalmanFilter()

    assert kf.estimated_state is None
    assert kf.estimated_position is None
    assert kf.estimated_velocity is None
    assert kf.position_covariance is None

    kf.predict(0.02)

    assert kf.estimated_state is None
    
def test_initialization():
    kf = KalmanFilter(measurement_noise_std=0.3)

    measurement = np.array([3.0, 5.0])

    kf.incorporate_measurement(measurement)

    np.testing.assert_allclose(
        kf.estimated_state,
        [3.0, 5.0, 0.0, 0.0]
    )

    np.testing.assert_allclose(
        kf.P,
        np.diag([0.09, 0.09, 4.0, 4.0])
    )
    
def test_process_covariance():
    kf = KalmanFilter(acceleration_noise_std=2.0)

    expected_Q = np.array([
        [1, 0, 2, 0],
        [0, 1, 0, 2],
        [2, 0, 4, 0],
        [0, 2, 0, 4]
    ])

    np.testing.assert_allclose(
        kf.compute_process_covariance(1.0),
        expected_Q
    )
    
def test_covariance_prediction():
    kf = KalmanFilter(
        acceleration_noise_std=2.0,
        measurement_noise_std=1.0
    )

    kf.incorporate_measurement([2.0, 3.0])
    kf.predict(1.0)

    expected_P = np.array([
        [6, 0, 6, 0],
        [0, 6, 0, 6],
        [6, 0, 8, 0],
        [0, 6, 0, 8]
    ])

    np.testing.assert_allclose(kf.P, expected_P)
    
def test_measurement_correction():
    kf = KalmanFilter(
        acceleration_noise_std=2.0,
        measurement_noise_std=1.0
    )

    kf.incorporate_measurement([2.0, 3.0])
    kf.predict(1.0)

    kf.incorporate_measurement([9.0, -4.0])

    np.testing.assert_allclose(
        kf.estimated_state,
        [8.0, -3.0, 6.0, -6.0]
    )
    
def test_state_prediction():
    kf = KalmanFilter(
        acceleration_noise_std=2.0,
        measurement_noise_std=1.0
    )

    kf.incorporate_measurement([2.0, 3.0])
    kf.predict(1.0)
    kf.incorporate_measurement([9.0, -4.0])

    kf.predict(0.5)

    np.testing.assert_allclose(
        kf.estimated_state,
        [11.0, -6.0, 6.0, -6.0]
    )
    
def test_uncertainty_growth():
    kf = KalmanFilter()

    kf.incorporate_measurement([5.0, 5.0])

    initial_trace = np.trace(kf.position_covariance)

    for _ in range(100):
        kf.predict(0.02)

    assert np.trace(kf.position_covariance) > initial_trace
    
def test_uncertainty_reduction():
    kf = KalmanFilter()

    kf.incorporate_measurement([5.0, 5.0])
    kf.predict(1.0)

    prior_trace = np.trace(kf.position_covariance)

    kf.incorporate_measurement([6.0, 5.0])

    posterior_trace = np.trace(kf.position_covariance)

    assert posterior_trace < prior_trace
    
def test_covariance_validity():
    kf = KalmanFilter()
    rng = np.random.default_rng(42)

    kf.incorporate_measurement([5.0, 5.0])

    for _ in range(1000):
        kf.predict(0.02)

        measurement = rng.normal(5.0, 0.3, size=2)
        kf.incorporate_measurement(measurement)

        np.testing.assert_allclose(
            kf.P,
            kf.P.T,
            atol=1e-10
        )

        eigenvalues = np.linalg.eigvalsh(kf.P)

        assert np.all(eigenvalues >= -1e-10)
