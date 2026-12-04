"""Spatial utility functions for NCR health facilities pipeline."""

import numpy as np

# NCR bounding box constants
NCR_LON_MIN = 120.90
NCR_LON_MAX = 121.15
NCR_LAT_MIN = 14.35
NCR_LAT_MAX = 14.80

# Approximate Makati-Taguig EMBO border bounding box
EMBO_LON_MIN = 121.045
EMBO_LON_MAX = 121.075
EMBO_LAT_MIN = 14.540
EMBO_LAT_MAX = 14.565


def in_ncr_bounds(lon, lat):
    """
    Check whether longitude and latitude coordinates fall within NCR bounds.

    Parameters
    ----------
    lon : float or array-like
        Longitude values.
    lat : float or array-like
        Latitude values.

    Returns
    -------
    bool or np.ndarray of bool
        True where coordinates are within NCR bounds.
    """
    lon_arr = np.asarray(lon, dtype=np.float64)
    lat_arr = np.asarray(lat, dtype=np.float64)
    return (
        (lon_arr >= NCR_LON_MIN)
        & (lon_arr <= NCR_LON_MAX)
        & (lat_arr >= NCR_LAT_MIN)
        & (lat_arr <= NCR_LAT_MAX)
    )


def nearest_labeled_lgu(points, labeled_points, labels):
    """
    Assign each unlabeled point to the LGU of the nearest labeled point
    using a vectorized NumPy distance matrix.

    Parameters
    ----------
    points : array-like of shape (M, 2)
        Unlabeled [lon, lat] coordinates.
    labeled_points : array-like of shape (N, 2)
        Labeled [lon, lat] coordinates.
    labels : array-like of shape (N,)
        LGU labels corresponding to labeled_points.

    Returns
    -------
    np.ndarray of shape (M,)
        Predicted LGU label for each point in `points`.
    """
    pts = np.asarray(points, dtype=np.float64)
    ref_pts = np.asarray(labeled_points, dtype=np.float64)
    ref_labels = np.asarray(labels)

    if pts.ndim != 2 or pts.shape[1] != 2:
        raise ValueError("`points` must have shape (M, 2).")
    if ref_pts.ndim != 2 or ref_pts.shape[1] != 2:
        raise ValueError("`labeled_points` must have shape (N, 2).")
    if len(ref_pts) != len(ref_labels):
        raise ValueError("`labeled_points` and `labels` must have the same length.")
    if len(pts) == 0:
        return np.array([], dtype=ref_labels.dtype)

    # Vectorized pairwise squared Euclidean distance matrix: shape (M, N)
    diff = pts[:, np.newaxis, :] - ref_pts[np.newaxis, :, :]
    dist_sq = np.sum(diff ** 2, axis=2)

    nearest_idx = np.argmin(dist_sq, axis=1)
    return ref_labels[nearest_idx]


def flag_embo_border(lon, lat):
    """
    Flag coordinates located near the Makati/Taguig EMBO border zone.

    Parameters
    ----------
    lon : float or array-like
        Longitude values.
    lat : float or array-like
        Latitude values.

    Returns
    -------
    bool or np.ndarray of bool
        True for points inside the EMBO border zone.
    """
    lon_arr = np.asarray(lon, dtype=np.float64)
    lat_arr = np.asarray(lat, dtype=np.float64)
    return (
        (lon_arr >= EMBO_LON_MIN)
        & (lon_arr <= EMBO_LON_MAX)
        & (lat_arr >= EMBO_LAT_MIN)
        & (lat_arr <= EMBO_LAT_MAX)
    )