<h2 id="intuition">One table calculates both price and weight</h2>

Think of a warehouse packing slip that computes total price and total shipping weight in one pass. Suppose there are three products and two orders. Each row of table $A$ is an order, and each column is a product. A second table, $B$, lists unit prices and unit weights in the same product order. These are invented values:

$$A=\begin{bmatrix}2&1&0\\0&3&1\end{bmatrix},\qquad B=\begin{bmatrix}4&1\\2&3\\5&2\end{bmatrix},\qquad AB=\begin{bmatrix}10&5\\11&11\end{bmatrix}.$$

The first order costs $2\times4+1\times2+0\times5=10$ and weighs $2\times1+1\times3+0\times2=5$. The output keeps the order axis and the measurement axis while summing over the shared product axis. That matching and summing is what “multiply a row by a column and sum” does.

Each output column can have its own unit, but adding price to weight is meaningless. The product order in both tables must match. Compatible dimensions do not guarantee compatible meanings, a distinction that also matters for token, feature, and batch axes in models.
