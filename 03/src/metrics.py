"""Measurements for periodic polygons stored without a repeated endpoint."""

import numpy as np


def edge_metrics(points: np.ndarray, level: int) -> tuple[float, float]:
    """Return the longest edge D and largest parameter-slope jump J."""
    points = np.asarray(points, dtype=float)
    edges = np.roll(points, -1, axis=0) - points
    jumps = edges - np.roll(edges, 1, axis=0)
    length = np.linalg.norm(edges, axis=1).max()
    jump = 2**level * np.linalg.norm(jumps, axis=1).max()
    return float(length), float(jump)


def level_change(points: np.ndarray, refined: np.ndarray) -> float:
    """Return the maximum displacement E after one interpolatory step."""
    points = np.asarray(points, dtype=float)
    refined = np.asarray(refined, dtype=float)
    if refined.shape != (2 * len(points), 2) or not np.array_equal(refined[::2], points):
        raise ValueError("expected consecutive levels of periodic interpolatory refinement")
    midpoints = (points + np.roll(points, -1, axis=0)) / 2
    return float(np.linalg.norm(refined[1::2] - midpoints, axis=1).max())
