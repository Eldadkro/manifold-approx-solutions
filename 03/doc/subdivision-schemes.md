# Subdivision schemes: from a polygon to a curve

A **subdivision scheme** repeatedly applies a local rule to a sequence of control points. Connect the points after each step and you get a sequence of polygons. If these polygons converge, the limiting curve is defined by the rule and the initial points, without needing an explicit formula for the curve.

The key question is **what happens at a corner**. Inserting a midpoint on every edge doubles the number of edges but leaves every corner intact. Cutting across each corner changes the shape and can produce a smooth curve. The choice of weights determines which behavior we get.

## 1. A first refinement by hand

Take three consecutive points $A=(0,0)$, $B=(2,0)$ and $C=(2,2)$. Chaikin's corner-cutting scheme puts two points on each edge, one quarter and three quarters of the way along it:

| Edge | First point | Second point |
|---|---|---|
| $A\to B$ | $(0.5,0)$ | $(1.5,0)$ |
| $B\to C$ | $(2,0.5)$ | $(2,1.5)$ |

Connect the four points in order. The segment from $(1.5,0)$ to $(2,0.5)$ cuts diagonally across the corner at $B$. The old vertex $B$ is no longer a control point. Repeat the same operation on the new edges, including the diagonal.

This is an **approximating** scheme: the limit need not pass through the input points. An **interpolatory** scheme instead retains every old point at every refinement level. Both kinds can give smooth limits.

## 2. Writing a refinement rule

Let $p_i^k\in\mathbb R^d$ be point $i$ at refinement level $k$, with $p^0$ the input. For a closed polygon with $N$ initial vertices, read indices modulo $2^kN$ at level $k$. For an open polygon the interior formulas below need separate endpoint rules.

A **binary** scheme produces two outputs per input index in the interior. Write $p_i=p_i^k$ and $q_i=p_i^{k+1}$. Chaikin's rule is

$$
q_{2i}=\tfrac34 p_i+\tfrac14 p_{i+1},\qquad
q_{2i+1}=\tfrac14 p_i+\tfrac34 p_{i+1}.
$$

Both outputs use the **old** sequence. Updating $p$ in place while computing the next level can change the rule.

More generally, a stationary linear binary scheme uses a fixed list of weights called a **mask** $a$:

$$
q_j=(S_a p)_j=\sum_i a_{j-2i}p_i.
$$

Only finitely many weights are nonzero for a local scheme. The factor $2$ gives the even and odd outputs different weights. For example, the Chaikin formulas above correspond to

$$
(a_{-2},a_{-1},a_0,a_1)=(1,3,3,1)/4.
$$

To check the indexing, set $j=2i$. The coefficients of $p_i$ and $p_{i+1}$ are $a_0=3/4$ and $a_{-2}=1/4$, respectively.

A useful first test is to set every input equal to the same point $c$. Both outputs should equal $c$, which requires

$$
\sum_r a_{2r}=1,\qquad \sum_r a_{2r+1}=1.
$$

These conditions also ensure that translating all input points translates every output by the same amount. They do **not** guarantee smoothness.

## 3. Comparing common rules

### Midpoint subdivision: preserve the polygon

$$
q_{2i}=p_i,\qquad q_{2i+1}=\tfrac12(p_i+p_{i+1}).
$$

Every new segment lies on an old edge. The limit is the original piecewise linear curve, generally continuous but not differentiable at its corners. This makes midpoint refinement a useful baseline for simulations.

### Cubic B-spline subdivision: smooth the old vertices

$$
q_{2i}=\tfrac18(p_{i-1}+6p_i+p_{i+1}),\qquad
q_{2i+1}=\tfrac12(p_i+p_{i+1}).
$$

The inserted points are the same as in midpoint subdivision. The difference is the even rule:

$$
q_{2i}-p_i=\tfrac18(p_{i-1}-2p_i+p_{i+1}).
$$

The expression in parentheses is a second difference. It vanishes on equally spaced straight runs. At the corner in Section 1, it moves $B$ to $(1.75,0.25)$. The uniform cubic B-spline limit is $C^2$, whereas Chaikin's uniform quadratic B-spline limit is $C^1$.

### Four-point subdivision: smooth while interpolating

$$
q_{2i}=p_i,\qquad
q_{2i+1}=\frac{-p_{i-1}+9p_i+9p_{i+1}-p_{i+2}}{16}.
$$

The odd rule evaluates the cubic interpolant through four equally spaced parameter samples at the middle of the central interval. The standard rule above has a $C^1$ limit. Unlike the B-spline rules, it uses negative weights, so an inserted point can leave the convex hull of its neighbors. For example, scalar heights $(0,1,1,0)$ give a new central height of $18/16=1.125$.

These smoothness statements concern uniform, bi-infinite or periodic data. Endpoint rules can change the behavior of open curves. Also, $C^1$ means the parameter derivative is continuous, not necessarily that it is nonzero everywhere.

## 4. Why does corner cutting converge?

Let $P^k$ be the piecewise linear curve joining $p_i^k$ at parameter values $i2^{-k}$. Convergence means there is a curve $P$ such that

$$
\|P^k-P\|_\infty=\sup_t\|P^k(t)-P(t)\|\longrightarrow 0.
$$

For a closed polygon, take the supremum over one period $[0,N]$. To see why Chaikin's rule converges, track the longest edge $D_k=\max_i\|p_{i+1}^k-p_i^k\|$. There are two types of new edges:

$$
q_{2i+1}-q_{2i}=\tfrac12(p_{i+1}-p_i),\qquad
q_{2i+2}-q_{2i+1}=\tfrac14(p_{i+2}-p_i).
$$

The triangle inequality gives $D_{k+1}\le D_k/2$ in both cases. Now compare the two polygons at the same parameter values:

- At even fine-grid nodes, compare $q_{2i}$ with $p_i$.
- At odd fine-grid nodes, compare $q_{2i+1}$ with the old edge midpoint.

In each case the distance is at most $D_k/4$. Between nodes the difference is linear, so the same bound holds everywhere. Summing the remaining changes gives

$$
\|P-P^k\|_\infty\le \sum_{j=k}^{\infty}\frac{D_j}{4}
\le \frac{D_k}{2}\le \frac{D_0}{2^{k+1}}.
$$

The summable bound makes the polygons uniformly Cauchy, so they converge to a continuous curve. It also gives a stopping rule: for a desired tolerance $\varepsilon$, stop when $D_k\le 2\varepsilon$. This argument proves convergence, **not** differentiability. Midpoint subdivision also halves edge lengths and still keeps sharp corners.

## 5. What changes on a manifold?

In Euclidean space, $(1-t)x+ty$ is the point a fraction $t$ along the line from $x$ to $y$. On a sphere, the Euclidean midpoint of two distinct points lies inside the sphere. If the output must stay on the sphere, the ordinary averaging rule fails.

One alternative is to replace the line segment by a shortest geodesic. Where the logarithm is uniquely defined, write

$$
G_t(x,y)=\operatorname{Exp}_x\!\left(t\operatorname{Log}_x(y)\right).
$$

A geodesic version of Chaikin's rule uses $G_{1/4}(p_i,p_{i+1})$ and $G_{3/4}(p_i,p_{i+1})$. On the unit sphere these points lie on the shorter great-circle arc. Antipodal endpoints have no unique shortest arc, so the rule needs a restriction or an explicit choice there.

For rules involving more than two points, different orders of pairwise geodesic averaging can yield different answers. The Euclidean mask alone no longer specifies the algorithm, and Euclidean smoothness results need separate justification.

## 6. A first numerical experiment

Start with the closed square $((0,0),(2,0),(2,2),(0,2))$. Do not duplicate the first vertex; use periodic indexing. Apply each rule for six levels and overlay levels 0, 1, 3 and 6 with equal axis scales.

1. **Check the implementation.** Level $k$ should contain $4\cdot 2^k$ points. A constant input should remain constant. For interpolatory rules, verify $p_{2^ki}^k=p_i^0$.
2. **Measure change between levels.** Compare the refined points with a midpoint refinement of the previous polygon. The maximum pointwise distance equals $\|P^{k+1}-P^k\|_\infty$ because both polygons are linear on each fine interval. It should be zero for midpoint subdivision and at most $D_k/4$ for Chaikin's rule.
3. **Inspect corners and overshoot.** Which curves still pass through the square's vertices? Which stay in the square? Check the four-point rule on the bottom edge: the first inserted point is $(1,-1/4)$.
4. **Distinguish refinement from smoothing.** Plot the scaled edge vectors $2^k(p_{i+1}^k-p_i^k)$ against parameter. These are the slopes of $P^k$. Persistent jumps at the original corners reveal why a shrinking edge length alone is not evidence of a smooth limit.
