<h2 id="intuition">Turn the coordinate frame without changing distances</h2>

Picture a sheet of graph paper pinned at the origin. Mark a point at $(3,4)$ and rotate the sheet counterclockwise by a quarter turn. The point moves to $(-4,3)$, yet its distance from the origin is still 5. Turn every point by the same rotation, and all pairwise distances and angles stay intact. An **orthogonal matrix** represents this kind of geometry-preserving linear map, including both rotations and reflections.

This property is useful whenever a computation switches coordinate systems. You can rewrite data in a cleaner **orthonormal basis** (perpendicular unit directions) without stretching some axes more than others. The coordinate numbers change, while the Euclidean geometry stays untouched. Projection is different: dropping a coordinate can discard part of a vector. [MML, Definition 3.8](https://mml-book.github.io/book/mml-book.pdf#page=84)

<MatrixGeometryFigure locale="en" kind="orthogonal" />
