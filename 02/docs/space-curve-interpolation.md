# Interpolating ordered samples of a regular space curve

The first experiment should compare a cubic spline with uniform knots, the same spline with chord-length knots, and centripetal Catmull–Rom. All three need only ordered positions. The first pair tests the effect of measuring distance in 3D when placing knots. Catmull–Rom tests a local construction with a theoretical result about cusps, directly relevant to the README. A circular-arc-based spline adds a test of whether recognizing a geometric primitive helps.

## What is measured?

Let $r$ be the original curve. Its $i$-th observed position is $P_i=r(t_i)\in\mathbb R^3$, where $t_i$ is the original parameter value when the sample was taken. The index $i$ records the order in which the samples were taken.

Let $C$ be the fitted curve: it takes a scalar parameter $u$ and returns a position $C(u)$ in 3D. We assign each sample $P_i$ a parameter value $u_i$, called a **knot**. The interpolation condition $C(u_i)=P_i$ means that the fitted curve passes exactly through the $i$-th sample at its assigned knot. For $u_i<u<u_{i+1}$, the point $C(u)$ is the method’s estimate of a position along the path between the two samples. The knots $u_i$ need not equal the original values $t_i$: what agrees at each sample is the position, $C(u_i)=r(t_i)$.

The README’s nonzero-velocity assumption is $\|r'(t)\|>0$ everywhere. A regular curve can have zero curvature, as on a straight segment, and can revisit an earlier position. Using a scalar parameter allows all three coordinates to turn around.

If the recorded $t_i$ are times and the target is position at a given time, use those times for the reference cubic. If only positions and their order are available, the knot values $u_i$ are a modeling choice. The points alone cannot identify the original speed or uniquely determine the path between measurements. For example, the same two endpoints admit both a straight segment and circular arcs.

## Candidates for the positions-only experiment

For a step-by-step explanation of how each method draws a span between two samples, see [Four ways to connect the same ordered points](interpolation-candidates.md).

| Interpolant | How geometry enters | What to look for |
| --- | --- | --- |
| Parametric cubic spline with uniform knots | Assign $u_i=i$ and fit the same scalar cubic spline operator to each coordinate. Use the same boundary rule on every axis. | A global $C^2$ baseline. Unequally spaced samples reveal the effect of giving a long and a short chord equal parameter intervals. [SciPy cubic spline](https://docs.scipy.org/doc/scipy/reference/generated/scipy.interpolate.CubicSpline.html) |
| Chord-length cubic spline | Set $u_0=0$ and $u_{i+1}-u_i=\|P_{i+1}-P_i\|$. Keep the baseline's spline and boundary rule. Chord length estimates the distance traveled along a sufficiently short arc. | Still $C^2$. For ordered samples along a line traversed in one direction, position is affine in cumulative chord length, so the fit reproduces the segment even for highly uneven spacing. A long chord can substantially underestimate the length of a bend. [Floater and Surazhsky, *Parameterization for curve interpolation*](https://www.mn.uio.no/math/english/people/aca/michaelf/papers/curve_survey.pdf) |
| Centripetal Catmull–Rom | Use knot increments $\|P_{i+1}-P_i\|^{1/2}$ and the nonuniform Catmull–Rom formula. Each interior cubic segment uses its two endpoints and their immediate outside neighbors. | $C^1$ joins, so curvature can jump. Yuksel, Schaefer and Keyser prove cusp and self-intersection avoidance **within individual segments** for the centripetal choice. Distant segments can still cross. At a knot an exact reversal of the incoming chord gives a zero tangent, so check joins separately. [Yuksel et al., 2011](https://www.cemyuksel.com/research/catmullrom_param/catmullrom_cad.pdf) |
| Yuksel’s local $C^2$ interpolating splines | Construct local interpolants through overlapping triples of positions and blend them between shared points. The choice of local interpolant controls which shapes the method can reproduce. | Four points determine each interior segment. Include the circular construction on a sampled circular arc to test exact shape reproduction, then use a helix to see how it behaves as the planes of successive triples change. Follow the construction’s treatment of collinear triples for the straight-line case. [Yuksel, 2020, paper and reference demo](https://www.cemyuksel.com/research/interpolating_curves/) |

The baseline already respects rigid changes of coordinates. With fixed knots and, for example, not-a-knot end conditions, the cubic fit has the form $C(u)=\sum_i w_i(u)P_i$, with scalar weights summing to one. Rotating or translating every point therefore rotates or translates the fit. Chord-length knots preserve that property while changing the weights in response to the distances between samples. To isolate the effect of local tangent selection, add a cubic spline with the **same centripetal knots** used by Catmull–Rom.

For open curves, use not-a-knot conditions for the global cubic runs and linearly extrapolated end neighbors for Catmull–Rom. These are proposed experimental choices. Report the two end intervals separately since their construction differs. Distance-based knots require positive adjacent chord lengths. A repeated adjacent position in time-stamped data can represent a full return trip, which the chord cannot resolve.

### Why these four methods?

The four candidates answer different questions about the path **between** samples. Passing through the samples is a requirement, not a reason to prefer one method over another.

| Candidate | Advantage | Disadvantage | Why it was chosen |
| --- | --- | --- | --- |
| Uniform-knot cubic spline | Gives a $C^2$ curve from positions and order alone, without estimating distances or tangents. | A short chord gets as much parameter time as a long one. With clustered samples this can distort the path; moving one sample can also change distant spans. | Establishes the baseline: how well does coordinate-wise interpolation work when only sample order determines the knots? |
| Chord-length cubic spline | Allocates more parameter time to longer chords while retaining $C^2$ joins. On a straight path traversed in one direction it gives constant speed even with uneven spacing. | A chord measures the shortcut across a bend, not the distance around it. Like the baseline, the fit responds globally to a local edit. | Paired with the uniform cubic, it changes only the knots. Comparing the two on clustered samples isolates the effect of using 3D distances. |
| Centripetal Catmull–Rom | Uses only four points per interior span and avoids cusps and self-intersections inside that span. | Joins are $C^1$, not necessarily $C^2$: curvature can jump. The within-span guarantee does not rule out a stationary point at a reversal knot or a crossing between distant spans. | Tests whether choosing tangents from nearby points helps preserve regularity. A global cubic with the same centripetal knots separates the tangent rule from the choice of knots. |
| Yuksel’s local circular spline | Combines local support with $C^2$ joins and can reproduce a circular arc exactly rather than merely pass through its samples. | The construction is more involved: collinear triples need a straight-line case, and arcs from successive triples need not lie in the same plane. Exact circle reproduction gives no corresponding guarantee for a helix. | Tests the value of fitting a known shape locally. The circle tests the case the method is designed to reproduce; the helix tests what happens when the path bends out of the plane. |

These trade-offs motivate the experiments; they are not measured rankings. In particular, $C^2$ continuity describes how pieces join, not how close they stay to the original path.

## When additional measurements are available

With measured velocities, a piecewise cubic Hermite interpolant matches each position and its derivative. Sharing the derivative at a knot gives a $C^1$ join. A unit tangent supplies direction only, so its magnitude in the chosen parameter still needs to be specified or estimated. With synthetic data, an exact-derivative run measures the value of having velocity observations. A positions-only run must estimate its tangents from the samples. [SciPy cubic Hermite spline](https://docs.scipy.org/doc/scipy/reference/generated/scipy.interpolate.CubicHermiteSpline.html)

If the experiment supplies the distance traveled between successive measurements, Huard et al. give a spatial $C^2$ Pythagorean-hodograph quintic spline formulation that interpolates positions subject to those lengths. The derivative components satisfy $x'^2+y'^2+z'^2=\sigma^2$ for a polynomial $\sigma$, making the length constraints algebraically tractable. This is a distinct information regime. On a curved span, prescribing the straight chord length would force any regular interpolating path of that length to follow the straight segment. [Huard et al., 2014](https://doi.org/10.1016/j.gmod.2013.10.005)

## How to decide which method helps

See [What can go wrong when interpolating a C² space curve?](c2-space-curve-fitting-risks.md) for counterexamples and diagnostics behind these tests.

1. Sample a straight line, a parabola, a sinusoid with inflections, a circular arc, and a helix with nonzero pitch. Rotate the planar examples into 3D. The line tests regularity at zero curvature, the circle tests arc reproduction, and the helix tests changing osculating planes. Use identical ordered samples across fits, first spaced evenly in arc length and then clustered to leave a long chord next to a short one.
2. Verify the maximum node residual $\max_i\|C(u_i)-P_i\|$. Score accuracy **between** nodes. For ordered open curves, compare fitted and true positions at equal fractions of their respective arc lengths and report RMS and maximum distance. Also report relative total-length error. If predicting timed motion, evaluate position error at held-out original times for fits defined in that time parameter.
3. Check the quantity the README assumes, minimum speed. On a cubic span, minimize $\|C'(u)\|^2$ at the endpoints and every real root of $C'(u)\cdot C''(u)=0$ inside the span. For a constant-speed span, one evaluation suffices. This catches stationary points a plot can miss. Normalize the parameter domain before comparing speed magnitudes.
4. Repeat at increasing sample densities and record the largest true arc-length gap. Plot errors against that gap and display the sparsest fit at equal spatial axis scales. Report end-interval and interior errors so that boundary artifacts are visible. The predicted advantages above are hypotheses for these experiments.
