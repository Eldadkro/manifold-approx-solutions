# Four-point subdivision

Run these commands from the assignment directory (`03/`). `uv` sets up the local environment from `pyproject.toml` and `uv.lock`.

## 1. Verify the scheme

```sh
uv run python -m pytest -q tests/test_four_point.py
uv run python -m pytest -q
```

The first command tests the stencil independently of the experiments. The second includes metrics and CSV output. See `doc/Implementation-plan.md` for the mathematical checks.

```python
import numpy as np
from src.four_point import refine
from src.metrics import edge_metrics, level_change

p = np.array([(0, 0), (2, 0), (2, 2), (0, 2)])
q = refine(p, 1 / 16, boundary="periodic")
d, j = edge_metrics(p, level=0)
e = level_change(p, q)  # 0.25
```

`periodic` includes the closing edge. Use `interior` for polynomial tests: each step discards the two outermost points and returns `2*n - 5` rows. Only periodic data are supported by the diagnostics and sweep.

## 2. Reproduce the small comparison

```sh
uv run python -m src.sweep data/hexagon.csv --levels 3 --omega 0 --omega 0.0625 --output results/smoke/metrics.csv
uv run python -m src.plot_sweep --metrics results/smoke/metrics.csv
```

Open `results/smoke/hexagon.png` to compare midpoint refinement with cubic reproduction. The CSV reports the longest edge `D`, largest scaled slope jump `J`, and maximum displacement from the previous edge midpoints `E_to_next` for the step from the current level to the next. The final level has no next step, so its `E_to_next` field is blank.

## 3. Run the experiment after choosing the inputs

Run `uv run python -m src.plot_controls` to preview `data/hexagon.csv`, `data/asymmetric.csv`, and `data/staircase.csv` in `results/control_polygons.png`. The staircase has four equal steps and five equally spaced points along each of its two long straight sides.

Each CSV has an `x,y` header and one vertex per row in traversal order. Do not repeat the first vertex at the end. Keep the inputs unchanged between the sweep and plotting: the plotter reconstructs the displayed curves from those points.

```sh
uv run python -m src.sweep
uv run python -m src.plot_sweep
```

By default, the sweep restarts each polygon in `data/*.csv` for all 43 tensions (the 41 values `m/64` for `m = -20,...,20`, plus `-1/2` and `1/2`). It writes levels 0–10 to `results/metrics.csv`. To select a single polygon, pass its path as in the small comparison. The plotter connects the final vertices in order, including the closing edge, without fitting a spline. For the default sweep, read the figures in two stages:

1. `results/overview.png` compares all 43 tensions across the three inputs. The quantities are normalized by the initial longest edge or initial largest slope jump. The final change is `E_9` (level 9 to 10). The vertical dotted line marks `1/16`; the horizontal dashed line indicates unchanged slope jump. The isolated points at `±1/2` are not joined across the unsampled gaps.
2. `results/hexagon.png`, `results/asymmetric.png`, and `results/staircase.png` show the final piecewise linear curves for eight tensions. Dots mark original vertices and dashed lines mark the input polygon. Each sheet uses a common spatial scale except for `+1/2`, which has its own scale. The colors match the three metric histories below. Zero values are omitted on logarithmic axes; at `omega = 0`, every level change is zero.

The figures show finite-level behavior, not a proof of convergence or differentiability.
