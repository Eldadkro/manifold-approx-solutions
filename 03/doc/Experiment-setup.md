# Work setup 

I want to both write a code that takes a vector of initial points denoted 
$$
\left\{ P^{[0]}_{i} \right\}_{i=-l}^{l} \subseteq \mathbb{R}^d, \quad d=2
$$
then I want to implement a four point subdivision scheme with the following iteration step:

$$
P^{[k+1]}_{2i} = P^{[k]}_{i}
$$

$$
P^{[k+1]}_{2i+1} = -\omega P^{[k]}_{i-1} + \left(\frac{1}{2} + \omega\right) P^{[k]}_{i} + \left(\frac{1}{2} + \omega\right) P^{[k]}_{i+1} - \omega P^{[k]}_{i+2}
$$

and I want the function to get a set of points (numpy vector) and a tension parameter then use the four point scheme to produce a new set of points.




## Test the function 

1) using data on a line, the scheme should not be dependent on $\omega$ because the correction to the second derivative should be zero no matter what.

2) we will sample points from a cubic interpolant, pick $\omega=\frac{1}{16}$ and see that the points converge to points on the cubic spline

3) pick $\omega = 0$ and do the same like (2) for the linear interpolant 

4) pick control points in random (hexagon nodes for example) and pick $\lvert \omega \rvert \geq \frac{1}{4}$ and see that the scheme doesnt converge, e.g. the distance between the points dont go down as we refine.


## Numerical experiemnt 

We would like to sweep different $\omega$'s such that we will get different polygons (or curved structures), and optionally plot then in a way that make sense, and evaluate what each $\omega$ produce and if it sits in accordance to the theory.


### Important milestones

1) the range where $\omega$ represent a convex addition of interpolants 
$$
0 \leq \omega \leq \frac{1}{16}
$$

2) creates the smoothest cubic interpolant by eliminating the 4-th derivative (Deslauriers–Dubuc 4-point subdivision scheme)

$$
\omega = \frac{1}{16}
$$

3) range where the distance between consecutive points converge 

$$
\lvert \omega  \rvert \leq \frac{1}{4}
$$

4) we exterpolate away from the cubic interpolation 

$$
\omega \leq 0
$$

5) we exterpolate away from cubic solution overshooting the correction of the smoothness, possibly creating "unnesesery" ocalations

6) converging to a solution in $C^1$

$$
0 \leq \omega \leq \frac{1}{8}
$$

