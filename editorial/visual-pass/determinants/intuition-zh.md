<h2 id="intuition">线性变换之后，还剩多少面积？</h2>

把一个单位正方形想象成一块弹性方片，用矩阵 $A=\begin{bmatrix}2&1\\0&3\end{bmatrix}$ 拉伸和倾斜它。它的两条边会变成 $(2,0)$ 和 $(1,3)$，围成底为 2、高为 3 的平行四边形，面积是 6。**行列式**把面积缩放倍数和朝向一起记下来：交换这两列，行列式会变号，但面积仍然是 6。

如果两列落在同一条直线上，正方形就会被压扁成一条线，二维面积归零。这直观说明了为什么行列式为零对应矩阵不可逆。不过，行列式为零并不意味着每个输出向量都会变成零。[MML，第 4.1 节](https://mml-book.github.io/book/mml-book.pdf#page=105)

<MatrixGeometryFigure locale="zh" kind="determinant" />
