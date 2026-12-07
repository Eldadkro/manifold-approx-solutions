# Agent guide

We sample known smooth, regular curves in 3D, fit geometry-aware interpolants, and compare them with coordinate-wise interpolation using plots and error measurements. See [README.md](README.md) for the research question and plan.

Use `uv` to manage the Python environment and dependencies: `uv add` for packages and `uv run` for scripts and tests.

## Directory index

- [docs/](docs/INDEX.md) — research notes, references, and open questions.
- [references/](references/INDEX.md) — local papers on continuous-time trajectory estimation and interpolation.
- [src/](src/INDEX.md) — reusable curve generators, interpolation methods, and error metrics.
- [experiments/](experiments/INDEX.md) — reproducible comparisons using the code in `src/`.
- [results/](results/INDEX.md) — plots and error tables produced by experiments.
- [tests/](tests/INDEX.md) — checks for the reusable code.

Keep each main directory’s `INDEX.md` current as files move or are added. When adding a main directory, link its index here.
