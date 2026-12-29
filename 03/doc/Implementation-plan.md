# Four-point subdivision: implementation and test plan

Companion to [Experiment-setup.md](Experiment-setup.md). **First milestone: a tested one-step NumPy function.** Only after it passes do we add measurements, a sweep over fixed control polygons, and plots.

## 1. One step, two boundary conventions

Proposed API in `src/four_point.py`:

```python
refine(points, omega, *, boundary) -> np.ndarray
```

Take an ordered `(n, 2)` array, at least four finite points, and a finite real scalar. Return a new floating-point array without modifying the input. Accept negative and large tensions: they are part of the experiment. Require the caller to choose a boundary convention explicitly.

| `boundary` | Edges receiving new points (zero-based) | Old points retained at `out[::2]` | Output length |
|---|---|---|---:|
| `"periodic"` | All, including last to first, using modular indices | `points` | $2n$ |
| `"interior"` | $i=1,\ldots,n-3$, where all four neighbors exist | `points[1:-1]` | $2n-5$ |

Use periodic data for the sweep. Store each vertex once; repeat the first vertex only when drawing. Interior mode is for checking polynomial reproduction without wrapping the ends of a polynomial together. It crops the domain at each step; it is **not** an endpoint rule for a full open curve.

Implement the odd rule once for four aligned arrays $A,B,C,D$:

$$
M_\omega(B,C)=\tfrac12(B+C)+\omega\big[(B-A)+(C-D)\big].
$$

Use slices for interior neighbors and rolls along axis 0 for periodic neighbors. Interleave retained and inserted points in a fresh array. No level loop, file I/O, or plotting in `refine`.

## 2. Tests before experiments

Start with `uv add numpy` and `uv add --dev pytest` in the assignment's local `uv` project. Write the expected outputs in `tests/test_four_point.py` before implementing the corresponding behavior. Run `uv run python -m pytest -q` from the assignment root. Use exact equality for copied points and explicit tolerances for arithmetic (e.g. `atol=rtol=1e-12` for these small fixtures).

### First tests: can we trust the indexing and weights?

1. **Hand calculation.** For the periodic square `[(0,0), (2,0), (2,2), (0,2)]` at $\omega=1/16$, the odd rows in order must be `[(1,-1/4), (9/4,1), (1,9/4), (-1/4,1)]`. This checks the sign, fractional output from integer input, and closing edge.
2. **Interpolation.** Check both shapes and even rows from the table. After $k$ periodic steps, `level[::2**k]` must equal the input. Verify that the original array has not changed.
3. **Independent reference.** On an asymmetric seven-vertex fixture, compare every periodic output against a short scalar loop using the original four weights from the setup, not the implementation helper. Try $\omega=-0.3,0,1/16,0.2$. A symmetric square alone can hide indexing errors.
4. **Input contract.** Reject wrong shapes, fewer than four rows, nonfinite values, and unknown boundary modes. Include repeated vertices as valid data.

### Reproduction and invariance

- **Constants and lines.** A constant polygon stays constant. For interior samples $P_i=a+ib$ with a non-axis-aligned $b$, every inserted point is the midpoint for any tested tension. Unequally spaced collinear points remain on the line but can move along it as $\omega$ changes.
- **Cubic, $\omega=1/16$.** Sample $P(t)=(t,t^3-2t^2+t+1)$ at integers $-4,\ldots,4$. Repeat four interior steps. At each step form the expected parameter grid independently with `np.linspace(t[1], t[-2], 2*len(t)-5)` using the previous grid `t`. Compare all rows with $P$ on the new grid. This is exact polynomial reproduction up to roundoff, not convergence to an arbitrary cubic spline.
- **Piecewise linear, $\omega=0$.** Use a polygon with corners. After $k$ periodic steps compare each original edge's $2^k$ samples with $(1-s)P_i+sP_{i+1}$ at $s=j/2^k$, $0\le j<2^k$. A straight line alone would pass even if the code ignored $\omega$.
- **Affine equivariance.** Translating, shearing, or scaling all inputs before refinement gives the same result as transforming the output. A cyclic shift of one input vertex shifts the periodic output by two rows.
- **Dependence on tension.** For a *single step on the same input*, verify $S_\omega=(1-16\omega)S_0+16\omega S_{1/16}$. This is a convex combination for $0\le\omega\le1/16$ and extrapolation outside. It does not say the final curves are the same blend.

### Contraction and a genuine failure case

Let $d_i=P_{i+1}-P_i$ and $D_k=\max_i\|d_i^{[k]}\|_2$, including the closing edge. The two new edges are

$$
d'_{2i},\ d'_{2i+1}=\tfrac12 d_i\ \pm\ \omega(d_{i-1}-d_{i+1})
$$

with the plus sign first. Use the following as regression checks on fixed periodic fixtures:

- $D_{k+1}\le(1/2+2|\omega|)D_k$. This proves strict contraction for $|\omega|<1/4$. Losing this bound above the threshold does **not** prove divergence.
- At **both** $\omega=\pm1/4$, check $D_{k+2}\le 3D_k/4$ up to roundoff. To see why, apply the edge rule twice. The rows below multiply $(d_{i-2},d_{i-1},d_i,d_{i+1})/16$; the other two rows are reflections on the shifted stencil. The largest absolute row sum is $12/16$.

| $\omega$ | $d''_{4i}$ coefficients | $d''_{4i+1}$ coefficients |
|---|---|---|
| $+1/4$ | $(-1,5,3,-3)$ | $(1,-1,5,-1)$ |
| $-1/4$ | $(-1,-3,7,1)$ | $(1,-1,1,3)$ |

- **Nonconvergence fixture.** Use the periodic points `[(0,0), (1,1), (2,1), (0,3), (-2,1), (-1,1)]` at $\omega=-1/2$. The first point stays fixed. Its two nearest neighbors on each side all have height 1. The stencil for the first insertion has heights $(1,0,1,1)$ and weights $(1/2,0,0,1/2)$, so the new nearest height is again 1. The other side is symmetric, and the old nearest becomes the next neighbor. Test this invariant for six levels. Thus $D_k\ge1$ even as the parameter spacing tends to zero, ruling out a continuous limit for this input.

**Stop here for review.** No plots or parameter sweep are needed to decide whether the stencil works.

## 3. Measurements, then a fixed-input sweep

### What changes from level $k$ to level $k+1$?

Let $C_k(t)$ be the piecewise linear curve joining $P_i^{[k]}$ at $t=i/2^k$. Define

$$
E_k=\max_t\|C_{k+1}(t)-C_k(t)\|_2
=\max_i\left\|P_{2i+1}^{[k+1]}-\frac{P_i^{[k]}+P_{i+1}^{[k]}}{2}\right\|_2.
$$

At the old vertices the two curves agree. Halfway through each old parameter interval, the old curve is at the edge midpoint and the new curve is at the inserted point. Between these nodes their difference varies linearly, so the largest displacement occurs at a midpoint parameter. Include the closing edge for a periodic polygon.

For the square in the hand calculation, the bottom midpoint $(1,0)$ becomes $(1,-1/4)$ at $\omega=1/16$. By symmetry all four displacements have length $1/4$, so $E_0=1/4$. This measures change between levels, not error against a known limit. If $\sum_k E_k$ is finite, the curves converge uniformly; $E_k\to0$ alone is not sufficient in general.

### Implementation order

1. **`src/metrics.py` and `tests/test_metrics.py`.** Track $D_k$, the maximum distance $E_k$ of new odd points from old edge midpoints, and the maximum jump in parameter slopes $J_k=2^k\max_i\|d_i^{[k]}-d_{i-1}^{[k]}\|_2$. Here the initial parameter spacing is one. $E_k$ is exactly the sup distance between consecutive piecewise linear curves at matching parameters. Check the midpoint baseline: $D_k=2^{-k}D_0$, $E_k=0$, and $J_k=J_0$ on a square. Shrinking edges alone do not imply $C^1$; in particular $\omega=0$ keeps corners.
2. **Freeze the inputs in `data/`.** Proposed first pair: a regular hexagon for symmetry and a second, asymmetric polygon with a sharp corner for overshoot. Agree on the coordinates and order before sweeping; save one `x,y` CSV per polygon. No resampling or randomization between runs.
3. **`src/sweep.py`.** Restart from the same original points for each `(polygon, omega)` pair. First try levels 0–10 and the 43 tensions $\{-1/2,1/2\}\cup\{m/64: m=-20,\ldots,20\}$. This retains the original grid around $0,1/16,1/8,\pm1/4$ and adds two extreme cases. Save `results/metrics.csv` with `polygon,omega,level,n,D,J,E_to_next` (last change blank). Keep only adjacent levels in memory. Smoke-test one polygon and two tensions before running the full grid.
4. **`src/plot_sweep.py` (optional).** Add Matplotlib only here. Plot selected refined polygons against the original with equal aspect and common limits per input. Show $D_k$ and $J_k$ versus level for the same tensions. Compare near the milestones in the setup, treating finite-level trends as observations, not proofs of sharp convergence or smoothness thresholds. Save figures under `results/` for direct use by the paper.
