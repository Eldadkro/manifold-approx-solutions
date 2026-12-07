# References

These papers estimate continuous trajectories from discrete measurements using Gaussian process (GP) priors. Unlike an exact curve interpolant, the estimated trajectory need not pass through noisy samples.

1. [Batch Continuous-Time Trajectory Estimation as Exactly Sparse Gaussian Process Regression](p01.pdf) — Timothy D. Barfoot, Chi Hay Tong, and Simo Särkkä. Start here for the linear, time-varying dynamics model: its block-tridiagonal prior precision matrix makes trajectory estimation and interpolation between measurement times efficient.
2. [Batch Nonlinear Continuous-Time Trajectory Estimation as Exactly Sparse Gaussian Process Regression](1412.0630v1.pdf) — Sean Anderson, Timothy D. Barfoot, Chi Hay Tong, and Simo Särkkä (arXiv:1412.0630v1, 2014). Extends the first paper to nonlinear dynamics using iterative linearization.
3. [Incorporating Control Inputs in Continuous-Time Gaussian Process State Estimation for Robotics](2408.01333v3.pdf) — Sven Lilge and Timothy D. Barfoot (arXiv:2408.01333v3, 2025). Shows how known control inputs can inform estimates between sparse measurements, with examples in mobile robot trajectories and continuum robot shapes.
