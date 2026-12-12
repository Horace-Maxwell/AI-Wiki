<h2 id="intuition">A tolerance band changes what counts as an error</h2>

A calibration device produces targets 0, 1 and 4 at input settings 0, 1 and 2. Suppose a deviation of at most half a unit is acceptable for the fitting objective. Squared loss still rewards every tiny improvement, whereas ε-support vector regression assigns zero loss throughout that tolerance band and charges linearly only for the excess.

This is the ε-insensitive tube. It is a training-loss choice, not a confidence interval or a guarantee about future measurements. Soft constraints allow records outside the tube, with C controlling their cost relative to the feature-space weight norm. Smola and Schölkopf's tutorial develops this formulation and its dual. [Author manuscript, sections 1.2–1.4](https://www2.cs.uh.edu/~ceick/ML/SVM-Regression.pdf).

Our program solves a deliberately bounded case: one-dimensional linear ε-SVR on one to six records, using exact rational arithmetic. It analytically minimizes a piecewise quadratic objective and returns a matching dual certificate. There is no parameter grid masquerading as a solver. General kernel SVR, SMO and large-scale optimization are outside this implementation.
