<h2 id="intuition">One measurement can have two kinds of variation</h2>

A device records signed calibration offsets: −2, −1, 0, 1 and 2. Ordinary PCA sees only one numerical coordinate, yet direction and magnitude can tell different stories: the sign shows which way the calibration drifts, while a squared offset treats both extremes alike. Instead of adding those features by hand and then running PCA, kernel PCA carries out the same feature-space calculation through inner products supplied by a kernel.

It is still PCA, choosing orthogonal directions with high empirical variance. The nonlinearity comes from the feature representation, not from replacing variance with an unspecified measure of “interestingness.” The [original paper by Schölkopf, Smola and Müller](https://alex.smola.org/papers/1998/SchSmoMul98.pdf) derives this kernel eigenproblem and its projection rule.

This chapter follows a new observation all the way through training centering, axis normalization and projection. It also handles two easily confused cases: an eigenvalue of zero, which supplies no positive-variance axis, and two equal positive eigenvalues, which define a subspace without a unique ordered pair of axes.
