<h2 id="intuition">Curvature can suggest a very large step</h2>

Gradient descent only looks at the slope under your feet. Newton's method also measures how fast that slope is bending, fits a local bowl to the curve, and jumps straight to the bottom of that bowl. On a quadratic bowl, that jump reaches the minimum in one exact step.

That shortcut can misfire when the curve is nearly flat where you stand. Take $f(x) = e^x - x - 1$, whose unique minimum is at $0$. Starting at $x = -4$, the curve bends so slightly that the local bowl puts its bottom $53.6$ units to the right—near $49.6$, where $e^x$ explodes.

Because a local bowl only matches the curve nearby, backtracking shrinks overly bold steps until the loss drops by a sufficient amount. Read [Hessians](/en/wiki/hessian/), [Taylor expansions](/en/wiki/taylor-expansion/), and [gradient descent](/en/wiki/gradient-descent/) first.
