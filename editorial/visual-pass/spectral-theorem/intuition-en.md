<h2 id="intuition">A coupled calculation can become independent scaling</h2>

Suppose a two-variable system is governed by $A=\begin{bmatrix}2&1\\1&2\end{bmatrix}$. In the standard coordinates $(x_1,x_2)$, both outputs mix both inputs: the first is $2x_1+x_2$ and the second is $x_1+2x_2$.

Now switch to the two perpendicular unit directions $q_1=(1,1)/\sqrt{2}$ and $q_2=(-1,1)/\sqrt{2}$. Along those axes, the exact same map simply multiplies the first coordinate by $3$ and leaves the second multiplied by $1$. The mixing was never built into the map itself; it came from viewing it in a frame not aligned with the eigenvectors.

For any real symmetric matrix, the **spectral theorem** guarantees such a frame always exists: a complete orthonormal basis of eigenvectors with real eigenvalues, where changing back and forth between frames only requires a transpose ([MML, Theorem 4.15 and Section 4.4](https://mml-book.github.io/book/mml-book.pdf#page=117)). This is stronger than saying that some eigenvectors exist.
