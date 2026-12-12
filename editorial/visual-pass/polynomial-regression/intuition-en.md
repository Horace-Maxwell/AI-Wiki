<h2 id="intuition">A curved prediction can still be a linear model</h2>

A sensor's response can bend as its input grows. A straight line misses that curve, whereas a quadratic can describe it with three coefficients by adding $x^2$ as a feature—using the same linear least-squares machinery rather than a new optimizer.

For one input $x$, a polynomial of degree at most $d$ predicts:

$$\widehat y(x)=\beta_0+\beta_1x+\cdots+\beta_dx^d=\phi_d(x)^\top\beta,\qquad\phi_d(x)=(1,x,\ldots,x^d)^\top.$$

Although the graph bends in $x$ once higher powers enter, the model stays linear in its unknown coefficients $\beta$. Degree 0 is a constant, degree 1 is a line, and degree 2 allows a parabola. The highest coefficient may be zero, so choosing d means “at most d,” not a guarantee of that exact degree. The official scikit-learn 1.7 documentation explains this basis-function interpretation. [§1.1.18](https://scikit-learn.org/1.7/modules/linear_model.html#polynomial-regression-extending-linear-models-with-basis-functions).

The key decision is how much curvature the data support. In the example below, a fourth-degree curve passes through all five noisy training points exactly, yet a quadratic predicts new points better. That result will come from executed numbers rather than a claim that higher degrees always fail.
