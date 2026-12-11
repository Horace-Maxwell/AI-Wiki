<h2 id="intuition">Positive in every nonzero direction</h2>

Take the symmetric matrix $A=\begin{bmatrix}4&2\\2&3\end{bmatrix}$ and form the quadratic value $x^\top Ax$. Completing the square rewrites it as:

$$
x^\top Ax = 4\left(x_1+\frac{x_2}{2}\right)^2 + 2x_2^2.
$$

Because both terms are squares with positive coefficients, the sum is never negative; and if the second square is zero, then $x_2 = 0$, and then the first square forces $x_1 = 0$ as well. Every nonzero vector therefore makes $x^\top Ax$ strictly positive—not just on the coordinate axes or in one sample direction, but in every direction at once.

A real symmetric matrix with this property is **positive definite** ([MML, Section 3.2.3](https://mml-book.github.io/book/mml-book.pdf#page=80)). It arises when a quadratic penalty must distinguish every nonzero error, when a linear system has a unique solution, and when a nondegenerate Gaussian requires an invertible covariance. These applications use the same matrix property for different purposes.
