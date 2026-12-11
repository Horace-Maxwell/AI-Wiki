<h2 id="intuition">When inversion cannot answer the question</h2>

Suppose two measurements of an unknown pair $(x_1,x_2)$ suggest $x_1+x_2\approx3$ and $2x_1+2x_2\approx5$. Doubling $3$ gives $6$, not $5$, so no pair satisfies both equations exactly; at the same time, neither equation can separate $x_1$ from $x_2$ because only their sum ever appears. The coefficient matrix $A=\begin{bmatrix}1&1\\2&2\end{bmatrix}$ is singular, so ordinary $A^{-1}$ does not exist.

The **Moore–Penrose pseudoinverse** settles both ambiguities in two steps: first minimize the Euclidean residual $\|Ax-b\|_2$; among all minimizers, choose the one with smallest Euclidean norm ([Deep Learning, Section 2.9](https://www.deeplearningbook.org/contents/linear_algebra.html)). Here that gives $x_1=x_2=1.3$, predictions $(2.6,5.2)$, and squared residual $0.2$. That is a statement about squared-error geometry, not proof that $1.3$ is physically true.
