<h2 id="intuition">A lower loss is no use if the weights are impossible</h2>

Suppose three mixture weights must be nonnegative and add up to $1$, and a calibration model proposes $(0.8, 0.3, -0.2)$. That proposal is not a valid mixture. You can clip the negative entry to zero and renormalize the rest to get feasible weights, but does that actually give the closest feasible weights under squared distance?

No. Euclidean projection produces $(0.75, 0.25, 0)$, whereas clipping and renormalizing produces $(8/11, 3/11, 0)$ with a slightly larger squared-distance loss. “Make it feasible somehow” and “solve the stated constrained problem” are two different jobs.

Constrained optimization starts by stating the variables, the objective, the allowed set, and what counts as an acceptable solution. [Convex Optimization, Chapter 4](https://www.seas.ucla.edu/~vandenbe/cvxbook/bv_cvxbook.pdf) develops this modeling discipline. This chapter uses a continuous convex example with an exact projection; it does not assume every constraint set is so convenient.
