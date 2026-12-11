<h2 id="intuition">A score that couples two errors</h2>

Suppose two errors $x_1$ and $x_2$ interact through the combined penalty $2(x_1 + x_2)^2 + 2x_2^2$. Expanding gives $2x_1^2 + 4x_1x_2 + 4x_2^2$: the cross term $4x_1x_2$ makes the total cost depend on whether the two errors share a sign or cancel out.

Writing this score in matrix form gives a **quadratic form** $q(x) = x^\top Ax$ ([Convex Optimization, Sections 3.1.3–3.1.4](https://www.seas.ucla.edu/~vandenbe/cvxbook/bv_cvxbook.pdf#page=83)). Every term has degree two, so scaling the input by $c$ scales the score by $c^2$ ($q(cx) = c^2 q(x)$). Adding linear or constant terms turns it into a general quadratic function rather than a pure (homogeneous) quadratic form; separating those terms keeps the gradient and curvature formulas clear.
