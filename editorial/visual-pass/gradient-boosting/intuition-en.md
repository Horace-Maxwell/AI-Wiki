<h2 id="intuition">Learn the correction that the current model still needs</h2>

Suppose a regression dataset has `(0, 0)`, `(1, 1)`, `(2, 3)` and `(3, 4)`. Starting with a constant prediction equal to the mean, two, is a reasonable baseline, yet its errors follow a clear pattern: predictions are too high on the left and too low on the right. A small tree can capture that correction.

Fitting a stump to the residuals −2, −1, +1 and +2 splits at 1.5 and predicts corrections of −1.5 on the left and +1.5 on the right. Adding half of that correction shifts the predictions to 1.25, 1.25, 2.75 and 2.75. The next tree fits the new residuals rather than refitting the original targets or replacing the existing model.

Gradient boosting generalizes this pattern by seeking a direction that reduces a chosen loss. For squared error, ordinary residuals supply that direction; other losses yield different training targets, often called pseudo-residuals. The fitted model is an initial function plus successive corrections. Familiarity with [gradient descent](/en/wiki/gradient-descent/), [decision trees](/en/wiki/decision-trees/) and [empirical risk](/en/wiki/empirical-risk/) helps connect the pieces.
