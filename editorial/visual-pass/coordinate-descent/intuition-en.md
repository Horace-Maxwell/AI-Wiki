<h2 id="intuition">Adjust one knob while holding the others fixed</h2>

Tuning all the weights of a model at once can require solving a large system of equations. Coordinate descent takes a simpler route: turn one knob at a time while holding every other weight fixed. When each one-variable problem is easy to solve, sweeping through the coordinates can make useful progress using very little extra memory.

The knobs still affect one another. As soon as you change $x$, the best setting for $y$ can shift right away. A cyclic sweep uses that brand-new $x$ when updating $y$. If instead you update both $x$ and $y$ from the same old snapshot, the formulas look nearly identical, yet you are running a different algorithm.

In this chapter we solve a coupled quadratic with exact fractions, track how fast its error shrinks after every full sweep, and build a nonsmooth example where being optimal along every single axis still misses the true minimum. Read [partial derivatives](/en/wiki/partial-derivatives/) and [quadratic forms](/en/wiki/quadratic-forms/) first.
