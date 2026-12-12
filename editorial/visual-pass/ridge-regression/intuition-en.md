<h2 id="intuition">Two identical features should not invent two explanations</h2>

Imagine a tiny dataset of two observations where both features equal −1 on the first row and +1 on the second, and the targets are −2 and +2. A zero-intercept linear model predicts $w_1 x_1 + w_2 x_2$. Any pair with $w_1 + w_2 = 2$ fits both points with zero error—(1, 1), (100, −98), and infinitely many others—so the training data alone cannot choose among them.

Ridge regression breaks the tie by penalizing large squared coefficients. Under the summed-loss convention below with $\lambda = 2$, the unique solution is $(2/3, 2/3)$. It accepts a small training residual in exchange for a small coefficient norm—an explicit modeling and tuning choice, not evidence that either feature caused the target.

The same quadratic penalty stabilizes weakly constrained directions, clarifying how a linear fit can look accurate on training data while having fragile weights. [Hastie, 2020, Section 1](https://par.nsf.gov/servlets/purl/10289963#page=2) develops ridge through both the penalized objective and the diagonally shifted linear system.

<RegressionFigure locale="en" kind="ridge" />
