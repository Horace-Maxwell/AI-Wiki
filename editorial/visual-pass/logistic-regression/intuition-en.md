<h2 id="intuition">Fit a probability curve, not a line through zeroes and ones</h2>

Suppose you have eight labeled examples with one feature: four at $x = -1$ with labels $0, 0, 0, 1$, and four at $x = 1$ with labels $0, 1, 1, 1$. The observed positive rates are $1/4$ and $3/4$. A logistic model matches both proportions exactly with intercept 0 and slope $\log 3$. Its output is a probability conditional on the feature, not a continuous response that happens to resemble a class label.

The name includes “regression” because it models an outcome through a parameterized function of predictors. Although it is widely used for classification, probability estimation and the final classification rule are different steps. Predicting class 1 whenever the probability exceeds $1/2$ is one decision rule; unequal error costs can call for another threshold.
