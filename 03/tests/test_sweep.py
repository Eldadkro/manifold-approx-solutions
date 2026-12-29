import csv

import pytest

from src.sweep import DEFAULT_OMEGAS, run_sweep


def test_default_grid_includes_both_extremes_and_all_64ths():
    assert len(DEFAULT_OMEGAS) == 43
    assert DEFAULT_OMEGAS[0] == -0.5
    assert DEFAULT_OMEGAS[-1] == 0.5
    assert [64 * w for w in DEFAULT_OMEGAS[1:-1]] == list(range(-20, 21))


def test_sweep_restarts_square_and_records_midpoint_baseline(tmp_path):
    square = tmp_path / "square.csv"
    square.write_text("x,y\n0,0\n2,0\n2,2\n0,2\n")
    output = tmp_path / "results" / "metrics.csv"
    run_sweep([square], output, omegas=(1 / 16, 0), levels=2)

    with output.open(newline="") as file:
        reader = csv.DictReader(file)
        assert reader.fieldnames == ["polygon", "omega", "level", "n", "D", "J", "E_to_next"]
        rows = list(reader)

    assert [row["polygon"] for row in rows] == ["square"] * 6
    assert [float(row["omega"]) for row in rows] == [1 / 16] * 3 + [0] * 3
    assert [int(row["level"]) for row in rows] == [0, 1, 2] * 2
    assert [int(row["n"]) for row in rows] == [4, 8, 16] * 2
    assert float(rows[0]["E_to_next"]) == 0.25
    assert rows[2]["E_to_next"] == rows[5]["E_to_next"] == ""

    midpoint = rows[3:]
    assert [float(row["D"]) for row in midpoint] == [2, 1, 0.5]
    assert [float(row["J"]) for row in midpoint] == pytest.approx([8**0.5] * 3)
    assert [float(row["E_to_next"]) for row in midpoint[:-1]] == [0, 0]


def test_level_change_bound_on_asymmetric_polygon(tmp_path):
    source = tmp_path / "polygon.csv"
    source.write_text("x,y\n-2,-1\n1,0\n3,2\n1,1\n-1,3\n")
    output = tmp_path / "metrics.csv"
    run_sweep([source], output, omegas=(-0.5, 0, 1 / 16, 0.5), levels=5)
    with output.open(newline="") as file:
        for row in csv.DictReader(file):
            if row["E_to_next"]:
                bound = 2 * abs(float(row["omega"])) * float(row["D"])
                assert float(row["E_to_next"]) <= bound + 1e-12
