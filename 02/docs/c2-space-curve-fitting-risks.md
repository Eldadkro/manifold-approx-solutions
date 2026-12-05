# What can go wrong when interpolating a $C^2$ curve in $\mathbb R^3$?

Suppose the observations are ordered positions $P_i=r(t_i)$ on an unknown curve $r:[a,b]\to\mathbb R^3$. Saying that $r$ is $C^2$ means its velocity $r'$ and acceleration $r''$ exist and are continuous. The project also assumes **regularity**: $\|r'(t)\|>0$ everywhere. These are distinct conditions. Neither condition says how much of a bend can occur between measurements. A fitted curve $C$ can therefore be $C^2$ and satisfy $C(u_i)=P_i$ at every knot yet have the wrong shape, speed, or crossings between knots.

## 1. A bend can be invisible in the samples

Consider samples at $t=0,1,2,3$. Both $r_0(t)=(t,0,0)$ and $r_A(t)=(t,A\sin^2(\pi t),0)$ give exactly the same four positions. Both are smooth and regular: their first velocity component is always 1. Yet at every half-integer the paths differ by $|A|$. Even knowing the sampling times does not resolve the ambiguity. The example is planar, so it is already a counterexample in 3D.

**Consequence:** zero error at the knots checks implementation, not reconstruction accuracy. A short chord is not evidence of a short path: the curve might leave the chord and return. Where possible, collect intermediate samples. In synthetic tests vary the largest *true arc-length gap*, and use the known path to measure between-sample error. Without a quantitative bound on bending or motion, $C^2$ alone gives no useful bound on the size of a missed excursion.

## 2. The wrong parameter can masquerade as a shape error

The input order tells us which measurement comes next, not how long the trip took. Equal knot intervals give a long chord and a short chord equal parameter time. Chord-length knots instead approximate distance traveled, but underestimate distance around bends. In a cubic spline, changing these intervals changes the derivative constraints and can change the spatial path, not just how fast it is traversed.

**Distinguish two questions.** If predicting motion, fit in the recorded time and compare positions at held-out times. If predicting the path, compare the curves at equal fractions of their respective arc lengths and report total-length error separately. Otherwise a fit that traces the right path at the wrong speed can appear geometrically poor. Consecutive identical positions require particular care: distance-based knots coincide, but distinct timestamps could represent a full return trip rather than a duplicate record.

## 3. A smooth fit can stop, double back, or cross itself

Imagine following the fitted point $C(u)$ as $u$ increases. A plot shows **where** the point went, but not necessarily **how** it got there. Three different things can happen:

- **Stop without turning back.** Take $C(u)=(u^3,0,0)$ for $-1\le u\le 1$. The point moves right before and after zero, but its velocity is $(3u^2,0,0)$, exactly zero at $u=0$. The plotted path is a straight line with no cusp. The fit fails the project’s nonzero-velocity requirement even though its shape looks right.
- **Double back.** Now take $C(u)=(u^2,0,0)$ on the same interval. The point starts at $x=1$, moves left to $x=0$, then moves right to $x=1$, retracing the segment. Here the velocity $(2u,0,0)$ vanishes **and changes direction** at zero. If the true samples came from a one-way traversal of a line, a reversal between knots would be a fitting error that a static plot of the line could hide. A reversal in just one coordinate of a space curve is not enough to conclude this: the point may still be moving in the other two coordinates.
- **Cross without stopping.** Think of a figure eight. At the crossing there are two different parameter values $u<v$ with $C(u)=C(v)$: the point passes through the same location twice, potentially with nonzero velocity on both visits. This is a question about *two visits*, not about velocity at a single instant. A regular target curve can itself cross, so a crossing is an error only when the reference path does not make it.

All three behaviors are compatible with $C^2$ smoothness. Continuity of velocity means it cannot **jump**; it can still decrease smoothly to zero. Nor does continuity require different parameter values to give different positions.

**How to check.** For a stop, minimize squared speed $s(u)=\|C'(u)\|^2$ on each cubic span. Check both endpoints and every interior root of $s'(u)=2C'(u)\cdot C''(u)=0$; if $s$ is constant, one evaluation suffices. A zero minimum means a stop, not necessarily a reversal. On the straight-line test, also inspect the sign of $C'(u)\cdot d$, where $d$ is the intended forward unit direction: a negative value means backward travel. For a crossing, compare positions from distinct parts of the curve in **all three coordinates**. Two strands can overlap in the plot but pass at different depths. Check across spans even for centripetal Catmull–Rom: its no-crossing guarantee applies only within an individual span.

## 4. Positions can look accurate while curvature is wrong

Position tells us *where* we are; the unit tangent tells us *which way* we are heading. Curvature measures how quickly that heading changes per unit of distance traveled. A straight line has curvature zero even if the point speeds up along it. A circle of radius $R$ has curvature $1/R$: a smaller circle turns more sharply.

**Why a small position error can hide a large curvature error.** Imagine a fit that wiggles from side to side inside a narrow tube around a straight reference line. Making the tube narrow keeps every fitted position close to the line. It does not limit how many times the fit can change heading inside the tube. For example, $C(u)=(u,\varepsilon\sin(ku),0)$ stays within $\varepsilon$ of the line. At a crest its tangent points along the line, yet its curvature is $\varepsilon k^2$. Increasing the wiggle frequency $k$ makes the bend sharper without increasing the maximum position error.

**Why 3D adds another difficulty.** Curvature has a magnitude, but a circular fit also needs a *plane* in which to bend. Take two endpoints on the $x$-axis. Move their midpoint a tiny distance in $y$: the three points define a circle in the $xy$-plane. Move it the same tiny distance in $z$ instead: the plane is now the $xz$-plane. A tiny change in data has rotated the inferred plane by 90 degrees. With the midpoint exactly on the line there is no unique circle or bending direction; zero curvature is not a failure of regularity.

**What to check.** Report position, tangent direction, and curvature errors separately. Compute curvature as $\|C'\times C''\|/\|C'\|^3$ only where speed is safely nonzero. For a $C^1$ fit such as Catmull–Rom, check curvature from each side of a knot: those values can differ. Do not require classical torsion (the twisting of the bending plane) as a benchmark everywhere: it generally needs a third derivative and nonzero curvature, neither guaranteed by regularity and $C^2$ alone.

## 5. Exact interpolation also fits measurement noise

Suppose the true path is the $x$-axis. At three equally spaced times $-h,0,h$, the true heights are all zero, but a sensor reports heights $0,\varepsilon,0$. An exact interpolant must rise to the middle reading and come back down. It has zero error against the *recorded* heights at all three knots, yet invents a bend in a straight path. From those three readings alone, it cannot tell a sensor error from a real bump.

The apparent vertical velocities on the two intervals are $+\varepsilon/h$ and $-\varepsilon/h$: the same height error looks steeper when the readings are closer in time. Their difference divided by $h$ gives the centered acceleration estimate $-2\varepsilon/h^2$, although the true vertical acceleration is zero. Halving $h$ with the same sensor error doubles the apparent slopes and quadruples this acceleration estimate. These are finite-difference estimates, not a claim that every spline has exactly those derivatives.

**What to check.** Fit the same synthetic path twice at the same times, first with clean positions and then with known perturbations. Score both against the *clean* path between samples. If the goal is to estimate a physical trajectory rather than hit every sensor reading, also test a smoothing fit: it is allowed to miss a noisy point to avoid inventing a bend. Report that residual rather than describing the smoother as an exact interpolant.

## 6. End conditions impose information that was not measured

At an interior sample we see where the path came **from** and where it went **next**. At the first sample we see only the next point. The first chord gives an average direction over an interval, not the instantaneous heading at the start. For example, on the unit circle $r(t)=(\cos t,\sin t,0)$, the initial tangent at $t=0$ points straight along $+y$, but the chord to any nearby later sample points partly toward $-x$. Both a straight segment and the circular arc connect the same two endpoints, with different starting tangents.

An endpoint rule fills in what the measurements did not supply. Different rules fill it in differently:

- A **natural cubic** sets $C''=0$ at both ends. For the circle above, $r''(0)=(-1,0,0)$: forcing zero acceleration makes the fit start with the wrong curvature even though its starting position is exact.
- The experiment’s **not-a-knot cubic** does not force zero acceleration. Instead, it uses one cubic polynomial across the first two intervals in each coordinate (and likewise across the last two, for four or more samples). That is a modeling choice, not evidence that the true path follows one cubic there.
- For **Catmull–Rom**, the first segment lacks the preceding neighbor used to estimate its starting tangent. The proposed extrapolation supplies an artificial point $P_{-1}=2P_0-P_1$, putting the starting tangent along the first chord. On the circle, that is not the true tangent either.

**What to check.** Measure errors *inside* the first and last intervals separately from the interior; measuring only at their endpoints would show zero position error by construction. Use the same endpoint rule when comparing uniform and chord-length cubic splines so the test isolates knot placement. If exact endpoint velocities are available in a synthetic timed test, run a separate fit constrained by those velocities and label it as using extra information.

## Implication for the experiment

Start with clean samples from a straight line, a circle, and a helix. The line tests whether uneven spacing induces a stop or reversal without any true bending. The circle tests curvature and arc reproduction. The helix tests out-of-plane bending and exposes the difference between projected crossings and spatial intersections. For each, verify node residuals, then report between-node position errors, length error, and minimum fitted speed on a common parameter domain. Repeat with clustered sampling before introducing noise, so the effects can be distinguished. See the [candidate guide](interpolation-candidates.md) for the methods and the [experiment plan](space-curve-interpolation.md) for comparison metrics and references.
