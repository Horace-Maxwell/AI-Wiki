<h2 id="intuition">Find directions that keep their line</h2>

Think of stretching a rubber sheet painted with arrows from the center. Most arrows swing to a new angle, while a few special directions only stretch or shrink along their original line. For the matrix $A=\begin{bmatrix}2&1\\1&2\end{bmatrix}$, the vector $(1,1)$ stretches to $(3,3)$ and $(1,-1)$ stays at $(1,-1)$. Their scale factors, 3 and 1, are **eigenvalues**, and the nonzero vectors along those lines are **eigenvectors**.

Finding these invariant directions splits a transformation into separate modes. When you apply the matrix repeatedly, one direction may grow rapidly, another decay, and another flip sign at every step. Eigenvalues describe that growth or decay along eigenvectors. For a general nonsymmetric matrix, they do not automatically give the maximum stretch across all directions—singular values answer that different question. [MML, Section 4.2](https://mml-book.github.io/book/mml-book.pdf#page=111)
