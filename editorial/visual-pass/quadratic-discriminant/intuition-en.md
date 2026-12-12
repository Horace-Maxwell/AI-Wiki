<h2 id="intuition">A broad class is close to many points</h2>

Imagine two fictional fabrication processes with the same average pair of measurements. Process A forms a tight cluster around that average, while B forms a much wider cluster. Their centers cannot distinguish them, but their spreads can: a point near the center favors A, while a sufficiently distant point can favor B.

Quadratic discriminant analysis (QDA) gives each class its own Gaussian covariance. That changes two parts of the comparison: distance is measured in a different geometry for each class, and the density must be normalized by that class's volume. Keeping only the distances gives the wide class an unfair advantage: almost everything is close when measured in its large units.

The example below keeps both terms visible. Its training moments and distances are exact rational numbers, while logarithms and posterior probabilities use a fixed decimal precision. It is a complete two-feature classifier, not a benchmark on manufacturing data or a general numerical library. [Official QDA derivation](https://scikit-learn.org/1.7/modules/lda_qda.html#qda).
