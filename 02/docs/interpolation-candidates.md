# Four ways to connect the same ordered points

Each candidate takes positions $P_0,\ldots,P_n$ in traversal order and returns a curve $C$. Evaluating $C(u)$ gives one position in 3D. At the knot $u_i$ assigned to sample $i$, every candidate must give $C(u_i)=P_i$. The choice is how to draw the path **between** samples when neither the travel time nor the tangent is known. The [experiment plan](space-curve-interpolation.md) describes how to measure the resulting differences.

## 1. Uniform-knot cubic spline: give every span equal parameter time

Assign $u_i=i$. On each interval, represent $x(u)$, $y(u)$ and $z(u)$ by cubic polynomials. Their endpoint values must be the measured coordinates. That alone leaves many possible cubics. To choose among them, require neighboring pieces to agree in both first and second derivatives: as $u$ crosses a knot, neither the velocity vector nor its rate of change jumps. This is what **$C^2$ continuity** means; it does not require the velocity to be nonzero.

For open curves the experiment uses *not-a-knot* end conditions: for four or more samples, the first two spans share a cubic polynomial in each coordinate, as do the last two. The constraints are solved together, so moving one point can change distant spans. This is the baseline: its knot spacing knows the order of the points but not their distances. A span ten times as long as its neighbor still gets just one unit of $u$.

Source: [SciPy, `CubicSpline` and its boundary conditions](https://docs.scipy.org/doc/scipy/reference/generated/scipy.interpolate.CubicSpline.html).

## 2. Chord-length cubic spline: change the knots, not the fitting rule

A *chord* is the straight segment joining two samples. Start at $u_0=0$ and advance the parameter by the chord length: $u_{i+1}=u_i+\|P_{i+1}-P_i\|$. Then fit **the same cubic spline with the same end conditions** as in candidate 1. The method does not draw straight chords; it uses their lengths to decide how much parameter to allocate before drawing the cubics.

For example, take four points on the $x$-axis at $x=0,1,4,5$. Uniform knots are $0,1,2,3$, so the average advance in $x$ per parameter unit is $1,3,1$. Chord-length knots are $0,1,4,5$, so $C(u)=(u,0,0)$ already satisfies every constraint. Both fits lie on the same axis, but only the latter moves at constant speed. On a bend, changing the knots can change the spatial path too. A chord can underestimate the distance around a bend, so these knots approximate, rather than measure, distance traveled. Adjacent identical points give a zero interval and cannot be used as distinct knots.

Source: [Floater and Surazhsky, *Parameterization for curve interpolation*](https://www.mn.uio.no/math/english/people/aca/michaelf/papers/curve_survey.pdf).

## 3. Centripetal Catmull–Rom: estimate tangents from neighbors

Advance $u$ by the **square root** of each chord length. If two chords have lengths 1 and 9, their parameter intervals are 1 and 3, rather than 1 and 1 (uniform) or 1 and 9 (chord length). Again, adjacent points must be distinct.

Instead of solving for all spans together, estimate a tangent vector at each interior point from its two neighboring chords. In detail, let $h_i=u_{i+1}-u_i$ and $v_i=(P_{i+1}-P_i)/h_i$. The tangent at $P_i$ is $(h_i v_{i-1}+h_{i-1}v_i)/(h_{i-1}+h_i)$. On the span from $P_i$ to $P_{i+1}$, draw the unique cubic matching both endpoint positions and both endpoint tangents (a cubic Hermite segment). Thus only four points affect an interior span. For the first and last spans, the experiment supplies the missing neighbor by linear extrapolation.

Adjacent cubics share a tangent, giving a $C^1$ join, but need not share a second derivative. The centripetal choice avoids cusps and self-intersections **inside each segment**; it does not prevent two distant segments from crossing or guarantee nonzero velocity at a reversal knot. To test whether local tangent selection helps, compare against a global cubic using these same square-root knots.

Source: [Yuksel, Schaefer and Keyser, *Parameterization of Catmull–Rom Curves*](https://www.cemyuksel.com/research/catmullrom_param/catmullrom_cad.pdf).

## 4. Yuksel’s local circular spline: fit arcs before blending

Three noncollinear points in 3D determine a plane and a circle in that plane. The circular member of Yuksel’s spline family uses this fact: for the span from $P_i$ to $P_{i+1}$, one local arc comes from $(P_{i-1},P_i,P_{i+1})$ and another from $(P_i,P_{i+1},P_{i+2})$. Both pass through the span endpoints. Between them, the construction gradually shifts weight from the first arc to the second. It uses prescribed arc parameters and blending weights so that adjoining spans match through the second derivative. Simply splicing the two circles, or averaging arbitrary points on them, does not give that guarantee.

Why blend arcs rather than cubics? Imagine four ordered points on a short arc of one circle. Both triples recover the same circle and traverse the same shared arc. With the construction’s matched parameterization, the two positions being blended coincide, so the result traces the arc itself, not a polynomial approximation. On a helix the triples generally lie in different planes: the blend gives a space curve, not an exact helix. This makes the circle a test of shape reproduction and the helix a test beyond that special case. Like Catmull–Rom the construction is local; unlike Catmull–Rom it gives $C^2$ joins. Collinear triples do not determine a unique circle: use the source’s straight-line case rather than attempting a circle fit.

Source: [Yuksel, *A Class of C² Interpolating Splines*, paper and reference demo](https://www.cemyuksel.com/research/interpolating_curves/).
