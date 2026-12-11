<h2 id="intuition">Different bases for input and output</h2>

A $3\times2$ matrix takes $2$ inputs and produces $3$ outputs, so an ordinary eigenvector equation $Av=\lambda v$ cannot even be written because input and output live in different spaces.

**Singular value decomposition (SVD)** resolves this by choosing one set of perpendicular input directions and a matching set of perpendicular output directions, connected by nonnegative stretches. Geometrically, it turns the input unit circle into an ellipse in a plane, a line segment, or a point in output space. The singular values measure its principal stretches; the left singular vectors place the result in the output space.

This applies to every real rectangular matrix, including rank-deficient ones ([MML, Sections 4.5–4.5.1](https://mml-book.github.io/book/mml-book.pdf#page=125)).
