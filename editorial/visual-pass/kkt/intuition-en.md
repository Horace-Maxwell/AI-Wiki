<h2 id="intuition">At a boundary, a nonzero gradient can be the right answer</h2>

Suppose a calibrated number must stay between $0$ and $1$ while getting as close as possible to a target $a$. When $a = 3$, the best allowed answer is $1$. The loss gradient there is negative: pushing $x$ higher would shrink the loss, yet the upper wall blocks that move. Calling this a failure just because the gradient is not zero would throw away the true optimum.

**KKT conditions** combine four checks: the point stays inside the constraints, inequality multipliers have the right signs, constraint forces balance the loss gradient, and only active constraints can carry nonzero multipliers. Together they capture constrained stationarity, and under convexity they can also certify a global solution.

Start with [Lagrange multipliers](/en/wiki/lagrange-multipliers/) and [convexity](/en/wiki/convexity/). Throughout this chapter we minimize an objective with inequalities written in the “less than or equal to zero” form.
