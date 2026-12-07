# **Geometric curve interpolation and trajectory interpolation**

## **1. Fundamental distinction**

Both problems involve reconstructing a continuous curve in $\mathbb R^3$ from discrete observations. However, they differ in the information provided and the properties we wish to preserve.

| Property             | Geometric curve interpolation                | Trajectory interpolation                     |
| -------------------- | -------------------------------------------- | -------------------------------------------- |
| Input                | Spatial points $p_i$                     | Time-stamped points $(t_i,p_i)$          |
| Parameter            | Chosen or estimated                          | Given by physical time                       |
| Objective            | Reconstruct geometric shape                  | Reconstruct motion over time                 |
| Important quantities | Curvature, torsion, arc length               | Velocity, acceleration, jerk                 |
| Reparametrization    | Often desirable                              | Changes the physical motion                  |
| Physical dynamics    | Usually irrelevant                           | Potentially essential                        |
| Uncertainty          | Geometric ambiguity                          | Spatial and temporal uncertainty             |
| Applications         | CAD, computer graphics, shape reconstruction | Tracking, robotics, navigation, biomechanics |

The same spatial curve can describe infinitely many different trajectories, depending on how it is traversed in time.

The following summary includes the main methods, their mathematical motivation, the problems they address and their historical development.

**Historical note:** Many mathematical methods developed gradually. Where there is no definitive invention date, I use an approximate period or a recognized foundational publication rather than claiming an exact date of invention.

# **Part I — Geometric curve interpolation**

## **2. Problem formulation**

Given ordered spatial points

$$
p_0,p_1,\ldots,p_n\in\mathbb R^3,
$$

find a curve

$$
\gamma:[a,b]\rightarrow\mathbb R^3
$$

such that

$$
\gamma(u_i)=p_i.
$$

Both the curve $\gamma$ and its parameter values $u_i$ may initially be unknown.

The main difficulties are:

- Non-uniqueness of the interpolating curve.
- Choice of parametrization.
- Unwanted oscillations and overshooting.
- Preservation of geometric properties.
- Local control over the curve.
- Reconstruction from noisy or unordered observations.

## **3. Parametrization methods**

Before performing ordinary parametric interpolation, we usually assign parameter values according to

$$
\boxed{ u_i=u_{i-1}+\lVert p_i-p_{i-1}\rVert ^\alpha. }
$$

| Method       | $\alpha$ | Historical milestone                 | Purpose                          |
| ------------ | ------------ | ------------------------------------ | -------------------------------- |
| Uniform      | $0$      | Classical                            | Equal parameter intervals        |
| Chord length | $1$      | Classical; established in early CAGD | Approximate arc length           |
| Centripetal  | $1/2$    | 1989, E. T. Y. Lee                   | Reduce undesirable curve shapes  |
| Arc length   | —            | Classical differential geometry      | Exact unit-speed parametrization |

For the power-law parametrization, consecutive points are assumed distinct.

**Foundational paper:** Lee (1989), [Choosing Nodes in Parametric Curve Interpolation](https://doi.org/10.1016/0010-4485\(89\)90003-1?utm_source=chatgpt.com). This paper introduced the centripetal model as an alternative to uniform and chord-length parametrization.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://www.sciencedirect.com\&sz=32)

sciencedirect.com



## **4. Main geometric interpolation methods**

| Year      | Method                                       | What it solves                                  | Main limitation                                    |
| --------- | -------------------------------------------- | ----------------------------------------------- | -------------------------------------------------- |
| Ancient   | Piecewise linear                             | Connects consecutive observations               | Corners and discontinuous tangents                 |
| 1687–1795 | Newton and Lagrange polynomial interpolation | Exact global interpolation                      | Runge phenomenon and global sensitivity            |
| 1878      | Hermite interpolation                        | Incorporates tangent information                | Requires derivative data or estimates              |
| 1946      | Polynomial splines                           | Avoids high-degree global polynomials           | Depends on knots and boundary conditions           |
| 1957      | Natural cubic splines                        | Minimum squared second-derivative energy        | Not invariant under reparametrization              |
| 1959–1962 | Bézier curves                                | Intuitive geometric design and control          | Control points are not generally interpolated      |
| 1946–1972 | B-splines                                    | Local control and efficient representation      | Control points must be fitted for interpolation    |
| 1964–1965 | Nonlinear elastic splines                    | Geometric bending-energy minimization           | Nonlinear optimization and possible non-uniqueness |
| 1974      | Catmull–Rom splines                          | Local smooth interpolation through data points  | Generally only $C^1$ continuity                |
| 1975      | NURBS                                        | Flexible curves and exact conic representations | More complex fitting and weight selection          |

The historical development of these methods spans classical polynomial interpolation, Schoenberg's spline theory and the emergence of computer-aided geometric design (CAGD).&#x20;

[image](https://www.google.com/s2/favicons?domain=https://imagescience.org\&sz=32)

imagescience.org+4



## **5. Mathematical characterization of the main methods**

### **5.1 Polynomial interpolation — 1687–1795**

Represent the curve as

$$
\gamma(u)=\sum_{j=0}^{n}p_j\ell_j(u),
$$

where $\ell_j$ are the Lagrange basis functions.

**Motivation:** Obtain a unique polynomial interpolant through all observations for fixed, distinct parameter values.

**Problem:** Increasing the number of observations increases the polynomial degree, potentially introducing severe oscillations. This is associated with the Runge phenomenon (1901).

This is precisely the motivation for moving from global polynomials to splines in Lecture 1.&#x20;

lecture-1.pdf



### **5.2 Natural splines — 1946–1957**

The smoothest interpolant of order $m$ is defined by

$$
\boxed{ \min_{\substack{ \gamma\in H^m([a,b];\mathbb R^3)\\ \gamma(u_i)=p_i }} \int_a^b\lVert \gamma^{(m)}(u)\rVert ^2du. }
$$

The solution is a natural spline consisting of piecewise polynomials of degree at most $2m-1$, with continuity of order $2m-2$.

| $m$ | Spline degree | Continuity |
| ------- | ------------- | ---------- |
| 1       | Linear        | $C^0$  |
| 2       | Cubic         | $C^2$  |
| 3       | Quintic       | $C^4$  |
| 4       | Septic        | $C^6$  |

The existence, uniqueness and variational characterization of these splines are developed in Lectures 1–3, for sufficiently many distinct interpolation nodes. The vector-valued extension follows by applying the scalar results to each coordinate.&#x20;

lecture-3.pdf



**Foundational paper:** Holladay (1957), [A Smoothest Curve Approximation](https://doi.org/10.1090/S0025-5718-1957-0093894-6?utm_source=chatgpt.com).

### **5.3 B-splines and NURBS — 1946–1975**

A B-spline curve is represented as

$$
\gamma(u)=\sum_{j=0}^{k}c_jB_{j,d}(u),
$$

where $c_j\in\mathbb R^3$ are control points and $B_{j,d}$ are B-spline basis functions of degree $d$.

NURBS extend this representation using rational basis functions:

$$
\gamma(u)= \frac{\sum_j w_jc_jB_{j,d}(u)} {\sum_jw_jB_{j,d}(u)}.
$$

**Motivation:** Local support, efficient computation, geometric flexibility and independent control over different portions of the curve.

Important historical milestones:

- 1946 — Schoenberg introduces mathematical splines.
- 1972 — Cox and de Boor develop efficient recursive B-spline evaluation algorithms.
- 1975 — Versprille develops NURBS in his doctoral research.

These representations do not automatically interpolate the control points. Interpolation requires solving for control points that satisfy the prescribed observations.

### **5.4 Elastic curves — 1744; interpolation developed in the 1960s**

Unlike ordinary splines, elastic curves directly minimize geometric bending energy:

$$
\boxed{ E(\gamma)=\int_\gamma\kappa^2\,ds }
$$

where curvature is

$$
\kappa(u)= \frac{\lVert \gamma'(u)\times\gamma''(u)\rVert } {\lVert \gamma'(u)\rVert ^3}.
$$

Equivalently,

$$
E(\gamma)= \int_a^b \frac{\lVert \gamma'\times\gamma''\rVert ^2} {\lVert \gamma'\rVert ^5}\,du.
$$

The crucial property is **invariance under regular reparametrization**.

| Natural cubic spline                        | Elastic curve                  |
| ------------------------------------------- | ------------------------------ |
| Minimizes $\int\lVert \gamma''(u)\rVert ^2du$ | Minimizes $\int\kappa^2ds$ |
| Parametrization dependent                   | Parametrization invariant      |
| Linear system                               | Nonlinear variational problem  |
| Unique under standard assumptions           | Uniqueness not guaranteed      |

The geometric approach may require additional length or tangent constraints.

Its roots lie in Euler–Bernoulli elastic beam theory, with nonlinear spline interpolation developed by Birkhoff and de Boor in the 1960s.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://doi.org\&sz=32)

SIAM Publications Library+1



**Relevant paper:** [Variational Study of Nonlinear Spline Curves (1972)](https://doi.org/10.1137/1015004?utm_source=chatgpt.com).

### **5.5 Catmull–Rom splines — 1974**

Catmull–Rom splines construct local cubic interpolants whose tangents are determined from neighboring points.

For uniform parametrization, a common tangent choice is

$$
v_i=\frac{p_{i+1}-p_{i-1}}{2}.
$$

**Motivation:** Smooth interpolation with local control, without solving a global spline system.

A particularly important result was established in 2011: centripetal parametrization prevents cusps and self-intersections within individual cubic Catmull–Rom segments, assuming the usual nondegenerate control-point configuration.

**Relevant paper:** Yuksel, Schaefer & Keyser (2011), [Parameterization and Applications of Catmull–Rom Curves](https://doi.org/10.1016/j.cad.2010.08.008?utm_source=chatgpt.com).&#x20;

[image](https://www.google.com/s2/favicons?domain=https://www.sciencedirect.com\&sz=32)

sciencedirect.com



# **Part II — Trajectory interpolation**

## **6. Problem formulation**

Given time-stamped observations

$$
\mathcal D=\{(t_i,p_i)\}_{i=0}^{n},
$$

we seek a continuous trajectory

$$
\gamma:[0,T]\rightarrow\mathbb R^3.
$$

In the noiseless setting,

$$
\gamma(t_i)=p_i.
$$

In the noisy setting,

$$
p_i=\gamma(t_i)+\varepsilon_i.
$$

The time variable is now fixed by the observations, so its derivatives acquire physical meaning:

$$
\begin{aligned} \gamma'(t)&=v(t) &&\text{Velocity},\\ \gamma''(t)&=a(t) &&\text{Acceleration},\\ \gamma^{(3)}(t)&=j(t) &&\text{Jerk},\\ \gamma^{(4)}(t)& &&\text{Snap}. \end{aligned}
$$

## **7. Fundamental difficulties**

| Difficulty                | Consequence                          | Common solution                            |
| ------------------------- | ------------------------------------ | ------------------------------------------ |
| Sparse observations       | Multiple plausible motions           | Motion priors, variational methods         |
| Irregular timestamps      | Unequal reconstruction accuracy      | Nonuniform splines, continuous-time models |
| Measurement noise         | Overfitting observations             | Smoothing splines, Kalman smoothing        |
| Numerical differentiation | Noise amplification                  | Regularization, derivative estimation      |
| Outliers                  | Severe trajectory distortion         | Robust loss functions                      |
| Long observation gaps     | High uncertainty                     | Gaussian processes, stochastic models      |
| Physical constraints      | Impossible reconstructed motions     | Constrained optimization                   |
| Unknown dynamics          | Incorrect motion assumptions         | Adaptive or learned motion priors          |
| Computational complexity  | Expensive large-scale reconstruction | Sparse GPs, state-space models             |

## **8. Historical overview of trajectory interpolation methods**

| Year      | Method                                | Primary contribution                                              |
| --------- | ------------------------------------- | ----------------------------------------------------------------- |
| Classical | Linear interpolation                  | Piecewise constant-velocity reconstruction                        |
| 1878      | Hermite interpolation                 | Incorporates measured derivatives                                 |
| 1949      | Shannon interpolation                 | Exact reconstruction of sufficiently sampled band-limited signals |
| 1957      | Natural cubic spline                  | Minimum acceleration energy                                       |
| 1960      | Kalman filtering                      | Recursive state estimation                                        |
| 1964      | Savitzky–Golay filtering              | Local smoothing and derivative estimation                         |
| 1964      | Huber robust estimation               | Reduces sensitivity to outliers                                   |
| 1965      | RTS smoothing                         | State reconstruction using past and future observations           |
| 1967      | Smoothing splines                     | Balances measurement accuracy with smoothness                     |
| 1970      | Bayesian spline correspondence        | Connects stochastic processes and variational splines             |
| 1978–1996 | Gaussian process regression           | General probabilistic function reconstruction                     |
| 1980–1984 | PCHIP                                 | Monotonicity-preserving interpolation                             |
| 1985      | Minimum jerk motion model             | Models smooth human and robotic motion                            |
| 2011      | Minimum snap trajectory generation    | Smooth, dynamically motivated quadrotor trajectories              |
| 2014–2015 | Sparse continuous-time GP estimation  | Efficient stochastic trajectory reconstruction                    |
| 2015–2016 | Kinematic movement interpolation      | Incorporates movement-specific kinematic information              |
| 2019      | White-noise-on-jerk GP on $SE(3)$ | Higher-order stochastic rigid-body motion estimation              |

Kalman filtering, robust estimation and Gaussian processes are broader mathematical frameworks, not methods originally invented exclusively for trajectory interpolation. The dates correspond to their foundational developments.

## **9. Deterministic trajectory interpolation**

### **9.1 Linear and Hermite interpolation — classical / 1878**

Linear interpolation assumes constant velocity between observations:

$$
\gamma(t)=p_i+ \frac{t-t_i}{t_{i+1}-t_i}(p_{i+1}-p_i).
$$

Hermite interpolation additionally imposes

$$
\begin{aligned} \gamma(t_i)&=p_i,\\ \gamma'(t_i)&=v_i. \end{aligned}
$$

This allows the reconstruction to incorporate measured velocities and obtain continuous velocity across interpolation intervals.

**Trajectory-specific paper:** Long (2016), [Kinematic Interpolation of Movement Data](https://doi.org/10.1080/13658816.2015.1081909?utm_source=chatgpt.com).&#x20;

[image](https://www.google.com/s2/favicons?domain=https://doi.org\&sz=32)

doi.org



### **9.2 Minimum acceleration, jerk and snap — 1957–2011**

The general variational formulation is

$$
\boxed{ \min_{\gamma\in H^m} \int_0^T\lVert \gamma^{(m)}(t)\rVert ^2dt }
$$

subject to interpolation and suitable boundary conditions.

The corresponding Euler–Lagrange equation between observations is

$$
\gamma^{(2m)}(t)=0.
$$

Consequently, the solutions are piecewise polynomials.

| Method                  | Objective                          | Degree | Historical milestone |
| ----------------------- | ---------------------------------- | ------ | -------------------- |
| Minimum velocity energy | $\int\lVert \gamma'\rVert ^2dt$      | 1      | Classical            |
| Minimum acceleration    | $\int\lVert \gamma''\rVert ^2dt$     | 3      | 1957                 |
| Minimum jerk            | $\int\lVert \gamma^{(3)}\rVert ^2dt$ | 5      | 1985                 |
| Minimum snap            | $\int\lVert \gamma^{(4)}\rVert ^2dt$ | 7      | 2011                 |

The higher-order methods are not fundamentally different approximation mechanisms. They select different derivatives to regularize, thereby encoding different assumptions about motion.

**Foundational papers:**

| Year | Paper                                                                                                                                                 |
| ---- | ----------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1957 | Holladay — [A Smoothest Curve Approximation](https://doi.org/10.1090/S0025-5718-1957-0093894-6?utm_source=chatgpt.com)                                |
| 1985 | Flash & Hogan — [The Coordination of Arm Movements](https://pmc.ncbi.nlm.nih.gov/articles/PMC6565116/?utm_source=chatgpt.com)                         |
| 2011 | Mellinger & Kumar — [Minimum Snap Trajectory Generation and Control for Quadrotors](https://doi.org/10.1109/ICRA.2011.5980409?utm_source=chatgpt.com) |

Minimum jerk was developed as a model of human motion, whereas the cited minimum snap method was developed for quadrotor trajectory generation and control. Neither is a universal law of motion.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://pmc.ncbi.nlm.nih.gov\&sz=32)

pmc.ncbi.nlm.nih.gov+1



### **9.3 PCHIP — 1980–1984**

Piecewise Cubic Hermite Interpolating Polynomial methods choose derivatives that preserve scalar monotonicity.

**What it solves:** Artificial extrema and overshooting.

**Limitation:** Applying scalar PCHIP independently to the three spatial coordinates does not guarantee geometric shape preservation in $\mathbb R^3$.

Foundational papers:

Fritsch & Carlson (1980), [Monotone Piecewise Cubic Interpolation](https://doi.org/10.1137/0717021?utm_source=chatgpt.com).

Fritsch & Butland (1984), [A Method for Constructing Local Monotone Piecewise Cubic Interpolants](https://doi.org/10.1137/0905021?utm_source=chatgpt.com).

## **10. Regularized trajectory reconstruction**

When observations are noisy, exact interpolation is generally undesirable.

### **10.1 Smoothing splines — 1967**

Instead of imposing interpolation as a hard constraint, minimize

$$
\boxed{ \min_{\gamma\in H^m} \left[ \sum_i\lVert p_i-\gamma(t_i)\rVert ^2 +\lambda\int_0^T\lVert \gamma^{(m)}(t)\rVert ^2dt \right]. }
$$

The parameter $\lambda$ controls the trade-off between measurement fidelity and smoothness.

**Regularization**

λ = 3.2

Data fidelity

Smoothness

Illustration using discrete second-difference regularization, the discrete analogue of a smoothing-spline penalty.

**What it solves:** Measurement noise, unstable derivative estimation and excessive oscillations.

**Foundational paper:** Reinsch (1967), [Smoothing by Spline Functions](https://doi.org/10.1007/BF02162161?utm_source=chatgpt.com). Earlier smoothing ideas date back to Whittaker in 1923.

### **10.2 Robust smoothing — 1964 onwards**

Replace squared-error loss with a robust loss function:

$$
\min_\gamma \sum_i\rho(p_i-\gamma(t_i)) +\lambda\int_0^T\lVert \gamma''(t)\rVert ^2dt.
$$

Common choices include Huber loss and $L^1$ loss.

**What it solves:** Outliers, erroneous measurements and tracking failures.

**Foundational paper:** Huber (1964), [Robust Estimation of a Location Parameter](https://doi.org/10.1214/aoms/1177703732?utm_source=chatgpt.com).&#x20;

[image](https://www.google.com/s2/favicons?domain=https://doi.org\&sz=32)

doi.org



### **10.3 Savitzky–Golay filtering — 1964**

Fit a low-degree polynomial in a local temporal neighborhood:

$$
\min_{a_0,\ldots,a_d} \sum_{i\in\mathcal N(t)} \left\lVert  p_i-\sum_{k=0}^da_k(t_i-t)^k \right\rVert ^2.
$$

This allows us to estimate position and derivatives simultaneously:

$$
\hat\gamma^{(k)}(t)=k!a_k.
$$

**What it solves:** Local noise reduction and numerical differentiation. The generalized local regression formulation also accommodates irregular timestamps.

**Foundational paper:** Savitzky & Golay (1964), [Smoothing and Differentiation of Data by Simplified Least Squares Procedures](https://doi.org/10.1021/ac60214a047?utm_source=chatgpt.com).&#x20;

[image](https://www.google.com/s2/favicons?domain=https://pubs.acs.org\&sz=32)

pubs.acs.org



## **11. Probabilistic trajectory interpolation**

### **11.1 Gaussian process regression — 1950s–1996**

Instead of treating the trajectory as a fixed unknown function, model it as a stochastic process:

$$
\gamma(t)\sim\mathcal{GP}(m(t),K(t,s)).
$$

Given observations, calculate the posterior distribution

$$
p(\gamma\mid\mathcal D).
$$

Posterior mean

Posterior uncertainty

**What it solves:** Noisy observations, missing data, uncertainty quantification and the incorporation of prior knowledge.

Historical milestones include kriging in the 1950s, Bayesian GP regression in the 1970s and its introduction into modern machine learning by Williams and Rasmussen in 1996.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://gaussianprocess.org\&sz=32)

gaussianprocess.org



Recommended reference: Rasmussen & Williams (2006), [Gaussian Processes for Machine Learning](https://gaussianprocess.org/gpml/?utm_source=chatgpt.com).

### **11.2 Kalman filtering and smoothing — 1960–1965**

Model the trajectory using a latent state:

$$
X_i= \begin{pmatrix} \gamma_i\\ v_i \end{pmatrix}.
$$

Assume a stochastic dynamical system:

$$
\begin{aligned} X_{i+1}&=F_iX_i+w_i,\\ p_i&=H_iX_i+\varepsilon_i. \end{aligned}
$$

Kalman filtering estimates

$$
p(X_i\mid p_0,\ldots,p_i),
$$

while Kalman smoothing estimates

$$
p(X_i\mid p_0,\ldots,p_n).
$$

**What it solves:** Latent velocity estimation, measurement noise, uncertainty propagation and computationally efficient dynamic state estimation.

For offline trajectory reconstruction, smoothing is generally preferable to filtering.

| Year | Foundational paper                                                                                                                       |
| ---- | ---------------------------------------------------------------------------------------------------------------------------------------- |
| 1960 | Kalman — [A New Approach to Linear Filtering and Prediction Problems](https://doi.org/10.1115/1.3662552?utm_source=chatgpt.com)          |
| 1965 | Rauch, Tung & Striebel — [Maximum Likelihood Estimates of Linear Dynamic Systems](https://doi.org/10.2514/3.3166?utm_source=chatgpt.com) |

### **11.3 Continuous-time sparse Gaussian processes — 2014–2015**

Model the trajectory using an SDE:

$$
\boxed{ dX(t)=A(t)X(t)\,dt+L(t)\,dW(t). }
$$

For the white-noise-on-acceleration model,

$$
\begin{aligned} d\gamma(t)&=v(t)\,dt,\\ dv(t)&=\sqrt q\,dW(t). \end{aligned}
$$

The model defines a Gaussian process whose Markov structure produces a block-tridiagonal precision matrix.

**Covariance&#x20;**$K$

Generally dense

**Precision&#x20;**$K^{-1}$

Block-tridiagonal structure

**What it solves:**

Efficient continuous-time trajectory reconstruction, irregular timestamps, asynchronous sensor measurements and uncertainty estimation at arbitrary times.

For fixed state dimension and chain-structured linear Gaussian problems, it reduces the inference complexity from the $O(n^3)$ associated with standard dense GP implementations to $O(n)$.

**Foundational papers:**

Barfoot, Tong & Särkkä (2014), [Batch Continuous-Time Trajectory Estimation as Exactly Sparse Gaussian Process Regression](https://roboticsproceedings.org/rss10/p01.html?utm_source=chatgpt.com).

Anderson et al. (2015), [Batch Nonlinear Continuous-Time Trajectory Estimation as Exactly Sparse Gaussian Process Regression](https://arxiv.org/abs/1412.0630?utm_source=chatgpt.com).&#x20;

[image](https://www.google.com/s2/favicons?domain=https://roboticsproceedings.org\&sz=32)

roboticsproceedings.org+1



### **11.4 Higher-order stochastic motion priors — 2019 milestone**

The white-noise-on-jerk model extends the state:

$$
X(t)= \begin{pmatrix} \gamma(t)\\ v(t)\\ a(t) \end{pmatrix},
$$

and assumes

$$
\begin{aligned} d\gamma(t)&=v(t)\,dt,\\ dv(t)&=a(t)\,dt,\\ da(t)&=\sqrt q\,dW(t). \end{aligned}
$$

Unlike the white-noise-on-acceleration model, this model produces continuously differentiable velocities and continuous accelerations.

**What it solves:** Reconstruction of smoother motion when the constant-velocity assumption is insufficient.

**Relevant paper:** Tang, Yoon & Barfoot (2019; preprint 2018), [A White-Noise-on-Jerk Motion Prior for Continuous-Time Trajectory Estimation on SE(3)](https://arxiv.org/abs/1809.06518?utm_source=chatgpt.com).

The paper's contribution is specifically the development of such a prior for rigid-body motion on $SE(3)$, not the invention of integrated Brownian motion or white-noise-on-jerk models in general.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://arxiv.org\&sz=32)

arxiv.org



# **Part III — Unification of the methods**

## **12. The connection between splines, RKHS, Gaussian processes and SDEs**

One of the most important developments in this field was the discovery that these apparently different mathematical approaches are deeply connected.

Conceptual relationships between the mathematical frameworks, rather than a strictly chronological sequence of inventions.

### **12.1 RKHS interpolation — 1950**

Given a reproducing kernel Hilbert space $\mathcal H_K$, consider

$$
\min_{\gamma\in\mathcal H_K^3} \lVert \gamma\rVert _{\mathcal H_K^3}^2
$$

subject to

$$
\gamma(t_i)=p_i.
$$

The optimal interpolant has the representation

$$
\boxed{ \gamma(t)=\sum_{i=0}^nc_iK(t,t_i) }
$$

with vector coefficients $c_i\in\mathbb R^3$.

This follows directly from the optimal interpolation theory in Lecture 2, extended coordinate-wise to $\mathbb R^3$.&#x20;

lecture-2.pdf



**Foundational paper:** Aronszajn (1950), [Theory of Reproducing Kernels](https://doi.org/10.1090/S0002-9947-1950-0051437-7?utm_source=chatgpt.com).

### **12.2 Bayesian spline correspondence — 1970**

Suppose we assume the stochastic motion model

$$
\gamma^{(m)}(t)=\sqrt q\,w(t),
$$

where $w(t)$ is Gaussian white noise.

Assuming Gaussian measurement errors with variance $\sigma^2$, the corresponding posterior mean, with diffuse priors on the initial lower-order derivatives, solves

$$
\boxed{ \min_{\gamma\in H^m} \left[ \sum_i\lVert p_i-\gamma(t_i)\rVert ^2+ \frac{\sigma^2}{q} \int_0^T\lVert \gamma^{(m)}(t)\rVert ^2dt \right]. }
$$

Therefore,

$$
\lambda=\frac{\sigma^2}{q}.
$$

This provides a statistical interpretation of the deterministic regularization parameter.

| Deterministic perspective | Stochastic perspective                                   |
| ------------------------- | -------------------------------------------------------- |
| Smoothness functional     | Gaussian prior's Cameron–Martin energy                   |
| Data fidelity             | Measurement likelihood                                   |
| Regularization parameter  | Noise intensity ratio                                    |
| Smoothing spline          | Posterior mean                                           |
| Kernel                    | Covariance structure in the corresponding GP formulation |
| Optimal interpolation     | Noise-free conditional estimation under suitable priors  |

**Foundational paper:** Kimeldorf & Wahba (1970), [A Correspondence Between Bayesian Estimation on Stochastic Processes and Smoothing by Splines](https://doi.org/10.1214/aoms/1177697089?utm_source=chatgpt.com).&#x20;

[image](https://www.google.com/s2/favicons?domain=https://cir.nii.ac.jp\&sz=32)

cir.nii.ac.jp



### **12.3 Unified motion models**

| Variational regularization         | Stochastic model            | Spline degree |
| ---------------------------------- | --------------------------- | ------------- |
| $\int\lVert \gamma'\rVert ^2dt$      | White noise on velocity     | 1             |
| $\int\lVert \gamma''\rVert ^2dt$     | White noise on acceleration | 3             |
| $\int\lVert \gamma^{(3)}\rVert ^2dt$ | White noise on jerk         | 5             |
| $\int\lVert \gamma^{(4)}\rVert ^2dt$ | White noise on snap         | 7             |

Under appropriate boundary, prior and observation assumptions, these approaches generate equivalent estimators.

An important mathematical distinction is that the resulting posterior mean can be a smooth spline even though typical realizations of the underlying stochastic process possess much lower regularity.

# **Part IV — Comparison and research directions**

## **13. Overall comparison**

| Method                    | Noise handling | Uncertainty    | Locality               | Main application               |
| ------------------------- | -------------- | -------------- | ---------------------- | ------------------------------ |
| Linear                    | No             | No             | Local                  | Basic reconstruction           |
| Polynomial                | No             | No             | Global                 | Small interpolation problems   |
| Hermite                   | No             | No             | Local                  | Known derivatives              |
| Natural cubic spline      | No             | No             | Global                 | Smooth interpolation           |
| Catmull–Rom               | No             | No             | Local                  | Geometric curves               |
| B-splines                 | Optional       | No             | Local basis            | Geometric design               |
| NURBS                     | Optional       | No             | Local basis            | CAD                            |
| Elastic curves            | Optional       | No             | Global                 | Intrinsic geometry             |
| Smoothing splines         | Yes            | Not inherently | Global                 | Noisy trajectories             |
| Robust smoothing          | Yes            | Not inherently | Depends on formulation | Outlier rejection              |
| Minimum jerk/snap         | Optional       | No             | Depends on formulation | Motion generation              |
| Gaussian processes        | Yes            | Yes            | Generally global       | Probabilistic reconstruction   |
| Kalman smoothing          | Yes            | Yes            | Markov structure       | Dynamic estimation             |
| Sparse continuous-time GP | Yes            | Yes            | Markov structure       | Continuous-time reconstruction |

## **14. Research directions**

The classical methods provide a strong theoretical foundation, but several more advanced problems remain active research directions.

| Research direction               | Problem being addressed                                                 |
| -------------------------------- | ----------------------------------------------------------------------- |
| Adaptive regularization          | Motion characteristics change over time                                 |
| Nonstationary Gaussian processes | Fixed covariance kernels fail to capture complex motion                 |
| Learned motion priors            | Manually specified dynamics are insufficient                            |
| Physics-informed interpolation   | Smooth trajectories can violate physical laws                           |
| Manifold-valued interpolation    | Euclidean interpolation fails for rotations and rigid-body motion       |
| Multimodal reconstruction        | Multiple fundamentally different trajectories fit the same observations |
| Robust stochastic estimation     | Gaussian measurement assumptions fail                                   |
| Optimal sampling                 | Determine when and where observations are most informative              |
| Uncertainty quantification       | Determine confidence in reconstruction and derivative estimates         |

## **15. Recommended mathematical study order**

For studying trajectory interpolation from an approximation theory perspective, I would follow this progression:

1. **Classical approximation theory**

   Polynomial interpolation, divided differences, Hermite interpolation, Runge phenomenon.
2. **Functional analysis**

   Sobolev spaces, Hilbert spaces, quotient spaces, reproducing kernels and optimal recovery.
3. **Variational interpolation**

   Natural splines, complete splines, Euler–Lagrange equations, smoothing splines.
4. **Differential geometry**

   Arc-length parametrization, curvature, elastic curves and Riemannian splines.
5. **Stochastic analysis**

   Brownian motion, Gaussian processes, Itô integration and stochastic differential equations.
6. **Statistical estimation**

   Bayesian inference, Kalman filtering, RTS smoothing and uncertainty quantification.
7. **Modern continuous-time trajectory estimation**

   Sparse GP regression, adaptive motion models and manifold-valued stochastic processes.

Your three approximation theory lectures already establish much of the foundation for the first three stages, including the transition from polynomial interpolation to variational splines, RKHS and optimal recovery.

## **16. The most important papers to read**

If you want to focus specifically on the mathematical foundations rather than application-specific algorithms, these seven papers provide a coherent path.

| Year | Authors                | Paper                                                                                                                     | Main contribution                                    |
| ---- | ---------------------- | ------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------- |
| 1950 | Aronszajn              | [Theory of Reproducing Kernels](https://doi.org/10.1090/S0002-9947-1950-0051437-7?utm_source=chatgpt.com)                 | RKHS theory                                          |
| 1957 | Holladay               | [A Smoothest Curve Approximation](https://doi.org/10.1090/S0025-5718-1957-0093894-6?utm_source=chatgpt.com)               | Variational cubic splines                            |
| 1965 | Rauch, Tung & Striebel | [Maximum Likelihood Estimates of Linear Dynamic Systems](https://doi.org/10.2514/3.3166?utm_source=chatgpt.com)           | State-space smoothing                                |
| 1967 | Reinsch                | [Smoothing by Spline Functions](https://doi.org/10.1007/BF02162161?utm_source=chatgpt.com)                                | Regularized approximation                            |
| 1970 | Kimeldorf & Wahba      | [Bayesian Estimation and Smoothing by Splines](https://doi.org/10.1214/aoms/1177697089?utm_source=chatgpt.com)            | Unification of stochastic and variational approaches |
| 1989 | Lee                    | [Choosing Nodes in Parametric Curve Interpolation](https://doi.org/10.1016/0010-4485\(89\)90003-1?utm_source=chatgpt.com) | Geometric parametrization                            |
| 2014 | Barfoot, Tong & Särkkä | [Exactly Sparse Gaussian Process Regression](https://roboticsproceedings.org/rss10/p01.html?utm_source=chatgpt.com)       | Continuous-time stochastic trajectory estimation     |

**Central takeaway:** Geometric curve interpolation is primarily a problem of reconstructing shape, whereas trajectory interpolation is a problem of reconstructing an evolving state from incomplete observations.

The particularly interesting mathematical progression is

$$
\boxed{ \begin{gathered} \text{Polynomial interpolation}\\ \downarrow\\ \text{Variational splines}\\ \downarrow\\ \text{RKHS and regularization}\\ \downarrow\\ \text{Gaussian processes}\\ \downarrow\\ \text{Stochastic differential equations}\\ \downarrow\\ \text{Continuous-time trajectory estimation} \end{gathered} }
$$

This summary is selective rather than an exhaustive historical literature review. It uses your lecture material for the approximation-theoretic foundations and external literature for the historical dates, stochastic extensions and applications. The dates indicate foundational publications or recognized milestones, not necessarily the first-ever use of every mathematical idea.