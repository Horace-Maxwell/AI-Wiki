<h2 id="intuition">Fit a trend, then inspect what it missed</h2>

Consider three invented jobs of sizes 1, 2, and 3 units that took 2, 2, and 5 minutes. Always predicting the mean duration of 3 minutes leaves a total squared error of 6. Ordinary least squares fits the line $\widehat y = 1.5x$, cutting training squared error to 1.5 with predictions 1.5, 3, and 4.5 minutes and residuals 0.5, −1, and 0.5.

The line tracks the upward trend without passing through every point. Its slope summarizes a fitted association in these three observations; it is not automatically the causal effect of changing job size. At size 4 the line predicts 6 minutes, and whether that extrapolation holds requires evidence outside the training points.

Linear regression predicts a numerical target from a weighted sum of features, usually with an intercept. “Linear” refers to the parameters: $b + w_1 x + w_2 x^2$ is still linear regression in $(b, w_1, w_2)$ even though its curve bends in $x$, as long as the feature map is fixed before solving [D2L, Section 3.1.1](https://d2l.ai/chapter_linear-regression/linear-regression.html) · [MML, nonlinear features in Section 9.2.1](https://mml-book.github.io/book/mml-book.pdf#page=301).

<RegressionFigure locale="en" kind="line" />
