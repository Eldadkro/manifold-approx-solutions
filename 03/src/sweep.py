"""Measure periodic four-point subdivision on fixed control polygons."""

import argparse
import csv
from collections.abc import Iterable
from pathlib import Path

import numpy as np

from src.four_point import as_points, refine
from src.metrics import edge_metrics, level_change

DEFAULT_OMEGAS = (-0.5, *(m / 64 for m in range(-20, 21)), 0.5)


def load_polygon(path: Path) -> np.ndarray:
    with path.open() as file:
        if file.readline().strip() != "x,y":
            raise ValueError(f"{path}: expected x,y header")
        return as_points(np.loadtxt(file, delimiter=",", ndmin=2))


def level_rows(polygon, points, omega, levels):
    """Yield levels zero through levels, with no change beyond the last row."""
    for level in range(levels):
        d, j = edge_metrics(points, level)
        refined = refine(points, omega, boundary="periodic")
        yield polygon, omega, level, len(points), d, j, level_change(points, refined)
        points = refined

    d, j = edge_metrics(points, levels)
    yield polygon, omega, levels, len(points), d, j, None


def run_sweep(
    inputs: Iterable[Path], output: Path, *, omegas=DEFAULT_OMEGAS, levels=10
) -> None:
    if levels < 0:
        raise ValueError("levels must be nonnegative")
    omegas = tuple(omegas)
    polygons = [(path.stem, load_polygon(path)) for path in inputs]
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["polygon", "omega", "level", "n", "D", "J", "E_to_next"])
        for name, points in polygons:
            for omega in omegas:
                writer.writerows(level_rows(name, points, omega, levels))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path, nargs="*", help="polygon CSVs (default: data/*.csv)")
    parser.add_argument("--levels", type=int, default=10, help="last level (default: 10)")
    parser.add_argument("--omega", type=float, action="append",
                        help="select a tension (repeat for multiple values; default: full grid)")
    parser.add_argument("--output", type=Path, default=Path("results/metrics.csv"))
    args = parser.parse_args()
    inputs = args.inputs or sorted(Path("data").glob("*.csv"))
    if not inputs:
        parser.error("no input polygons found")
    run_sweep(inputs, args.output, omegas=args.omega or DEFAULT_OMEGAS, levels=args.levels)


if __name__ == "__main__":
    main()
