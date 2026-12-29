import numpy as np

from estimation.metrics import EstimationMetrics


def test_empty_metrics():
    metrics = EstimationMetrics()

    assert metrics.rmse is None
    assert metrics.rolling_rmse is None
    assert metrics.anees is None
    assert metrics.rolling_anees is None
    assert metrics.anis is None
    assert metrics.rolling_anis is None
    
def test_rmse():
    metrics = EstimationMetrics()

    metrics.incorporate_error(
        np.array([3.0, 4.0]),
        np.array([0.0, 0.0])
    )

    metrics.incorporate_error(
        np.array([1.0, 0.0]),
        np.array([0.0, 0.0])
    )

    np.testing.assert_allclose(metrics.rmse, np.sqrt(13))
    assert metrics.num_rmse_samples == 2
    
def test_anees():
    metrics = EstimationMetrics()

    covariance = np.eye(4)
    estimated_state = np.zeros(4)

    metrics.incorporate_nees(
        np.array([1.0, 1.0, 1.0, 1.0]),
        estimated_state,
        covariance
    )

    metrics.incorporate_nees(
        np.array([2.0, 2.0, 2.0, 2.0]),
        estimated_state,
        covariance
    )

    np.testing.assert_allclose(metrics.anees, 10.0)
    assert metrics.num_nees_samples == 2
    
def test_anis():
    metrics = EstimationMetrics()

    innovation_covariance = np.eye(2)

    metrics.incorporate_nis(
        np.array([1.0, 1.0]),
        innovation_covariance
    )

    metrics.incorporate_nis(
        np.array([2.0, 2.0]),
        innovation_covariance
    )

    np.testing.assert_allclose(metrics.anis, 5.0)
    assert metrics.num_nis_samples == 2
    
def test_rolling_rmse():
    metrics = EstimationMetrics(window_size=2)

    for error in [1.0, 2.0, 3.0]:
        metrics.incorporate_error(
            np.array([error, 0.0]),
            np.zeros(2)
        )

    np.testing.assert_allclose(
        metrics.rolling_rmse,
        np.sqrt(6.5)
    )

    np.testing.assert_allclose(
        metrics.rmse,
        np.sqrt(14 / 3)
    )
    
def test_rolling_anees():
    metrics = EstimationMetrics(window_size=2)

    for error in [1.0, 2.0, 3.0]:
        metrics.incorporate_nees(
            np.full(4, error),
            np.zeros(4),
            np.eye(4)
        )

    np.testing.assert_allclose(metrics.rolling_anees, 26.0)
    np.testing.assert_allclose(metrics.anees, 56 / 3)


def test_rolling_anis():
    metrics = EstimationMetrics(nis_window_size=2)

    for error in [1.0, 2.0, 3.0]:
        metrics.incorporate_nis(
            np.full(2, error),
            np.eye(2)
        )

    np.testing.assert_allclose(metrics.rolling_anis, 13.0)
    np.testing.assert_allclose(metrics.anis, 28 / 3)
    
def test_reset_metrics():
    metrics = EstimationMetrics()

    metrics.incorporate_error(np.ones(2), np.zeros(2))

    metrics.incorporate_nees(
        np.ones(4), np.zeros(4), np.eye(4)
    )

    metrics.incorporate_nis(np.ones(2), np.eye(2))

    metrics.reset()

    assert metrics.rmse is None
    assert metrics.rolling_rmse is None

    assert metrics.anees is None
    assert metrics.rolling_anees is None

    assert metrics.anis is None
    assert metrics.rolling_anis is None

    assert metrics.num_rmse_samples == 0
    assert metrics.num_nees_samples == 0
    assert metrics.num_nis_samples == 0

    # Verify that metric collection works after resetting
    metrics.incorporate_error(np.ones(2), np.zeros(2))

    np.testing.assert_allclose(metrics.rmse, np.sqrt(2))
    np.testing.assert_allclose(
        metrics.rolling_rmse, np.sqrt(2)
    )