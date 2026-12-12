<h2 id="intuition">A different training sample, a different answer</h2>

A regression stump makes a single split. Move a few training records and that split may move with them. Bagging asks whether averaging these different fits is more useful than committing to just one.

Start with a training set of n records. Draw n record indices independently and uniformly with replacement, fit a base learner to that drawn sample, and repeat. A single record can appear several times in a bag or not at all, and repeated records keep their multiplicity during training. When predicting, regression averages the fitted outputs, while classification can take a plurality vote with an explicit tie rule. Averaging class probabilities is a different aggregation rule and can disagree with hard voting: positive-class probabilities 0.51, 0.51 and 0.01 produce two positive votes yet a mean below 0.5.

The name joins “bootstrap” and “aggregating.” Breiman's September 1994 technical report describes both numerical averaging and class voting, linking their usefulness to how much the fitted predictor changes when the training data change. That is a reason to investigate an unstable learner, not a promise that every averaged learner improves. [Breiman, *Bagging Predictors*, Technical Report 421](https://www.stat.berkeley.edu/~breiman/bagging.pdf)

Our original example uses just three records: `(0, 0)`, `(1, 1)` and `(2, 4)`. A stump fitted to all three predicts 1/2, 1/2 and 4 at those feature values. A bag containing only the first record predicts zero everywhere, whereas a bag containing only the last predicts four everywhere. The ensemble has to account for both, including their probabilities.
