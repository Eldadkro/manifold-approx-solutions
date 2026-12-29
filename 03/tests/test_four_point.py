import numpy as np
import pytest
from numpy.testing import assert_array_equal

from src.four_point import refine


@pytest.fixture
def polygon():
    return np.array([(0, 1), (2, -1), (5, 0), (4, 2), (6, 5), (1, 4), (-2, 3)], dtype=float)


def assert_close(actual, expected):
    np.testing.assert_allclose(actual, expected, atol=1e-12, rtol=1e-12)


def test_square_inserts_fractional_points_including_closing_edge():
    square = np.array([(0, 0), (2, 0), (2, 2), (0, 2)])
    result = refine(square, 1 / 16, boundary="periodic")
    assert np.issubdtype(result.dtype, np.floating)
    assert_close(result[1::2], [(1, -0.25), (2.25, 1), (1, 2.25), (-0.25, 1)])


@pytest.mark.parametrize("boundary", ["periodic", "interior"])
def test_interpolates_retained_points_without_mutating_input(polygon, boundary):
    original = polygon.copy()
    result = refine(polygon, 0.2, boundary=boundary)
    retained = original if boundary == "periodic" else original[1:-1]
    length = 2 * len(original) if boundary == "periodic" else 2 * len(original) - 5
    assert result.shape == (length, 2)
    assert_array_equal(result[::2], retained)
    assert_array_equal(polygon, original)
    assert not np.shares_memory(result, polygon)


def test_original_vertices_survive_periodic_refinement(polygon):
    points = polygon.copy()
    for k in range(1, 5):
        points = refine(points, 1 / 16, boundary="periodic")
        assert_array_equal(points[::2**k], polygon)


@pytest.mark.parametrize("omega", [-0.3, 0, 1 / 16, 0.2])
def test_periodic_matches_four_weight_reference(polygon, omega):
    n = len(polygon)
    weights = (-omega, 0.5 + omega, 0.5 + omega, -omega)
    expected = []
    for i, point in enumerate(polygon):
        expected.append(point)
        expected.append(sum(w * polygon[(i + j - 1) % n] for j, w in enumerate(weights)))
    assert_close(refine(polygon, omega, boundary="periodic"), expected)


@pytest.mark.parametrize("shape", [(6,), (3, 2), (4, 3), (4, 2, 1)])
def test_rejects_invalid_shape(shape):
    with pytest.raises(ValueError):
        refine(np.zeros(shape), 0, boundary="periodic")


@pytest.mark.parametrize("value", [np.nan, np.inf, -np.inf])
def test_rejects_nonfinite_tension_or_coordinate(polygon, value):
    with pytest.raises(ValueError):
        refine(polygon, value, boundary="periodic")
    polygon[0, 0] = value
    with pytest.raises(ValueError):
        refine(polygon, 0, boundary="interior")


def test_requires_explicit_known_boundary(polygon):
    with pytest.raises(TypeError):
        refine(polygon, 0)
    with pytest.raises(ValueError):
        refine(polygon, 0, boundary="open")


def test_constant_polygon_stays_constant():
    points = np.tile([3, -2], (4, 1))
    assert_close(refine(points, 2, boundary="periodic"), np.tile([3, -2], (8, 1)))


@pytest.mark.parametrize("omega", [-0.3, 1 / 16, 0.5])
def test_uniform_line_inserts_midpoints(omega):
    points = [1, 4] + np.arange(7)[:, None] * [2, -3]
    result = refine(points, omega, boundary="interior")
    assert_close(result[1::2], (points[1:-2] + points[2:-1]) / 2)


def test_nonuniform_line_allows_motion_along_line():
    x = np.array([0, 1, 3, 7])
    points = np.column_stack((x, 2 * x + 1))
    u, v = refine(points, 1 / 16, boundary="interior")[1]
    assert_close(v, 2 * u + 1)
    assert not np.isclose(u, 2)


def test_interior_reproduces_cubic_at_one_sixteenth():
    def cubic(t):
        return np.column_stack((t, t**3 - 2 * t**2 + t + 1))

    t = np.arange(-4, 5)
    points = cubic(t)
    for _ in range(4):
        points = refine(points, 1 / 16, boundary="interior")
        t = np.linspace(t[1], t[-2], 2 * len(t) - 5)
        assert_close(points, cubic(t))


def test_zero_tension_samples_each_original_edge_linearly(polygon):
    points = polygon
    for _ in range(3):
        points = refine(points, 0, boundary="periodic")
    s = np.arange(8)[:, None] / 8
    for i, start in enumerate(polygon):
        end = polygon[(i + 1) % len(polygon)]
        assert_close(points[8 * i : 8 * (i + 1)], (1 - s) * start + s * end)


def test_refinement_commutes_with_affine_transform(polygon):
    def transform(points):
        return points @ [[2, 0.5], [0, -3]] + [4, -1]

    result = refine(polygon, 0.2, boundary="periodic")
    assert_close(refine(transform(polygon), 0.2, boundary="periodic"), transform(result))


def test_periodic_shift_doubles_after_refinement(polygon):
    result = refine(polygon, 0.2, boundary="periodic")
    shifted = refine(np.roll(polygon, 1, axis=0), 0.2, boundary="periodic")
    assert_close(shifted, np.roll(result, 2, axis=0))


@pytest.mark.parametrize("omega", [1 / 32, -0.2])
def test_one_step_is_affine_in_tension(polygon, omega):
    baseline = refine(polygon, 0, boundary="periodic")
    cubic = refine(polygon, 1 / 16, boundary="periodic")
    expected = (1 - 16 * omega) * baseline + 16 * omega * cubic
    assert_close(refine(polygon, omega, boundary="periodic"), expected)


def max_edge(points):
    edges = np.diff(points, axis=0, append=points[:1])
    return np.linalg.norm(edges, axis=1).max()


@pytest.mark.parametrize("omega", [-0.3, -0.25, 1 / 16, 0.25])
def test_one_step_edge_bound(polygon, omega):
    result = refine(polygon, omega, boundary="periodic")
    assert max_edge(result) <= (0.5 + 2 * abs(omega)) * max_edge(polygon) + 1e-12


@pytest.mark.parametrize("omega", [-0.25, 0.25])
def test_two_steps_contract_edges_at_quarter_tension(polygon, omega):
    first = refine(polygon, omega, boundary="periodic")
    second = refine(first, omega, boundary="periodic")
    assert max_edge(second) <= 0.75 * max_edge(polygon) + 1e-12


def test_negative_half_preserves_height_gap_at_origin():
    points = np.array([(0, 0), (1, 1), (2, 1), (0, 3), (-2, 1), (-1, 1)])
    for _ in range(6):
        points = refine(points, -0.5, boundary="periodic")
        assert_array_equal(points[0], [0, 0])
        assert_close(points[[-2, -1, 1, 2], 1], np.ones(4))
        assert max_edge(points) >= 1
