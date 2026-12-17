import numpy as np


def compute_covariance_ellipse(covariance, confidence=0.95):

    # Principal directions and variances
    eigenvalues, eigenvectors = np.linalg.eigh(covariance)

    # Confidence region scaling
    scale = np.sqrt(-2 * np.log(1 - confidence))

    # Full axis lengths
    width = 2 * scale * np.sqrt(eigenvalues[0])
    height = 2 * scale * np.sqrt(eigenvalues[1])

    # Orientation of the first principal axis
    angle = np.degrees(
        np.arctan2(eigenvectors[1, 0], eigenvectors[0, 0])
    )

    return width, height, angle