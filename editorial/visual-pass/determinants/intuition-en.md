<h2 id="intuition">How much area survives a linear map?</h2>

Picture a rubber unit square stretched and tilted by the matrix $A=\begin{bmatrix}2&1\\0&3\end{bmatrix}$. Its two edges land at $(2,0)$ and $(1,3)$, forming a parallelogram with base 2 and height 3, so its area is 6. The **determinant** records this area-scaling factor together with orientation: swapping the two columns flips the determinant's sign while leaving the area equal to 6.

When two columns point along the same line, the square squashes flat into a line and loses all two-dimensional area. That gives a geometric reason why a zero determinant goes hand in hand with a matrix being non-invertible. It does not mean that every individual output vector turns into zero. [MML, Section 4.1](https://mml-book.github.io/book/mml-book.pdf#page=105)

<MatrixGeometryFigure locale="en" kind="determinant" />
