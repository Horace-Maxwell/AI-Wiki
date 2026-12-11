<h2 id="intuition">The slope can change as you walk</h2>

A gradient tells you how a scalar score changes right where you stand, but take one step and that slope can shift. On a narrow valley floor, the slope changes sharply across the valley and gently along it. The **Hessian** records how curvature differs by direction.

Consider $f(a,b)=a^2+2ab+3b^2+a^3$. At the origin its gradient is zero: nearby, the quadratic terms form a bowl, while the cubic term $a^3$ gradually alters the curvature along $a$. As a result, the same function can look bowl-shaped in one neighborhood yet bend with negative curvature elsewhere. [MML, Section 5.7](https://mml-book.github.io/book/mml-book.pdf#page=170)
