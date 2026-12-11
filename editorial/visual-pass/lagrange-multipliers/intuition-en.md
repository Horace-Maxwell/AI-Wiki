<h2 id="intuition">The best unconstrained move may leave the allowed line</h2>

Suppose two calibrated scores start at $3$ and $1$, and you need to adjust them so their sum equals $2$ while staying as close as possible to the originals. Leaving both unchanged breaks the sum rule. Fixing only one score satisfies the sum, but can create a larger squared change than splitting the shift between both.

The best compromise is $(2, 0)$: each score drops by $1$. Here the usual loss gradient is not zero—it points straight across the allowed line, so sliding along the line gives no first-order gain. A **Lagrange multiplier** records the constraint force that balances that gradient.

In this example coordinates can be any real numbers, with no nonnegativity rule. Requiring nonnegative scores for every total would turn this into an inequality problem. Read [partial derivatives](/en/wiki/partial-derivatives/) and [orthogonal projection](/en/wiki/orthogonal-projection/) first.
