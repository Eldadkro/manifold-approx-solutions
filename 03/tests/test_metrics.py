import numpy as np
import pytest

from src.metrics import edge_metrics, level_change


SQUARE = np.array([[0, 0], [2, 0], [2, 2], [0, 2]])


def test_closing_edge_is_longest_and_first_vertex_has_largest_jump():
    points = np.array([[0, 0], [3, 0], [3, 2], [3, 4]])
    length, jump = edge_metrics(points, level=2)

    assert length == pytest.approx(5)
    # At the first vertex the edge changes from (-3, -4) to (3, 0).
    assert jump == pytest.approx(4 * np.sqrt(52), rel=1e-12)


def test_midpoint_subdivision_halves_edges_but_preserves_corner_jumps():
    points = SQUARE
    for level in range(5):
        length, jump = edge_metrics(points, level)
        assert length == 2 / 2**level
        assert jump == pytest.approx(2 * np.sqrt(2), rel=1e-12)

        refined = np.empty((2 * len(points), 2))
        refined[::2] = points
        refined[1::2] = (points + np.roll(points, -1, axis=0)) / 2
        assert level_change(points, refined) == 0
        points = refined


def test_level_change_for_square_at_one_sixteenth():
    refined = np.array([
        [0, 0], [1, -0.25], [2, 0], [2.25, 1],
        [2, 2], [1, 2.25], [0, 2], [-0.25, 1],
    ])
    assert level_change(SQUARE, refined) == 0.25


def test_level_change_includes_displacement_on_closing_edge():
    refined = np.array([
        [0, 0], [1, 0], [2, 0], [2, 1],
        [2, 2], [1, 2], [0, 2], [-0.3, 1.4],
    ])
    assert level_change(SQUARE, refined) == pytest.approx(0.5, rel=1e-12)


def test_level_change_requires_two_matching_periodic_levels():
    with pytest.raises(ValueError):
        level_change(SQUARE, SQUARE)
    with pytest.raises(ValueError):
        level_change(SQUARE, np.zeros((8, 2)))
