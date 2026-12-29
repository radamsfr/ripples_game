import numpy as np

from estimation.uncertainty import compute_covariance_ellipse


def test_isotropic_covariance():
    covariance = np.eye(2)

    width, height, angle = compute_covariance_ellipse(
        covariance
    )

    np.testing.assert_allclose(width, height)
    np.testing.assert_allclose(width, 4.89549366)
    
def test_anisotropic_covariance():
    covariance = np.diag([1.0, 4.0])

    width, height, angle = compute_covariance_ellipse(
        covariance
    )

    np.testing.assert_allclose(height / width, 2.0)
    
def test_confidence_scaling():
    covariance = np.eye(2)

    width_90, height_90, _ = compute_covariance_ellipse(
        covariance, confidence=0.90
    )

    width_95, height_95, _ = compute_covariance_ellipse(
        covariance, confidence=0.95
    )

    assert width_95 > width_90
    assert height_95 > height_90
    
def test_ellipse_orientation():
    covariance = np.array([
        [2.5, -1.5],
        [-1.5, 2.5]
    ])

    width, height, angle = compute_covariance_ellipse(
        covariance
    )

    np.testing.assert_allclose(angle % 180, 45.0)
    
