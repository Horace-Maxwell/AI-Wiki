<h2 id="intuition">A tiny input change can be a large answer change</h2>

Consider two equations: $x_1 = b_1$ and $10^{-6}x_2 = b_2$. When $b = (1, 0)$, the solution is $(1, 0)$. Nudge only the second input from `0` to $10^{-6}$, and the solution jumps to $(1, 1)$. The input shifted by one part in a million relative to its norm, yet the answer shifted by 100 percent relative to its original norm.

This does not mean the solver has a bug—even exact arithmetic produces that jump. A condition number measures how strongly a problem can amplify perturbations, once you specify what counts as the input, which norm measures size, and whether errors are relative or absolute. [Higham, What Is a Condition Number?](https://nhigham.com/2020/03/19/what-is-a-condition-number/)
