from math import isfinite
from numbers import Real

import numpy as np


def as_points(points) -> np.ndarray:
    """Validate the input and use floating-point arithmetic even for integer data."""
    p = np.asarray(points)
    if p.ndim != 2 or p.shape[1] != 2 or len(p) < 4:
        raise ValueError("points must have shape (n, 2) with n >= 4")
    if p.dtype.kind not in "iuf" or not np.isfinite(p).all():
        raise ValueError("points must contain finite real coordinates")
    return p.astype(float, copy=False)


def refine(points, omega: float, *, boundary: str) -> np.ndarray:
    """Return a new array after one four-point step on n planar points.

    'periodic' wraps the last edge to the first vertex (2n rows).
    'interior' retains points[1:-1] and refines between them (2n - 5 rows).
    """
    p = as_points(points)
    if not isinstance(omega, Real) or not isfinite(omega):
        raise ValueError("omega must be a finite real scalar")

    if boundary == "periodic":
        retained = p
        a, b = np.roll(p, 1, axis=0), p
        c, d = np.roll(p, -1, axis=0), np.roll(p, -2, axis=0)
    elif boundary == "interior":
        retained = p[1:-1]
        a, b, c, d = p[:-3], p[1:-2], p[2:-1], p[3:]
    else:
        raise ValueError("boundary must be 'periodic' or 'interior'")

    out = np.empty((len(retained) + len(b), 2))
    out[::2] = retained
    out[1::2] = 0.5 * (b + c) + float(omega) * ((b - a) + (c - d))
    return out
