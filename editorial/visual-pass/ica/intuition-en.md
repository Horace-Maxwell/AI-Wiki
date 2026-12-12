<h2 id="intuition">Two sensors, two hidden signals</h2>

Two sensors record different mixtures of two underlying processes. Rotating a scatterplot until its axes have zero covariance is a useful first step, yet many rotations preserve zero covariance, so that alone does not tell us which axes match the original processes.

Independent component analysis (ICA) asks for a stronger separation. In its basic linear model, each recovered coordinate should carry no statistical information about the others. This is a modeling assumption about the sources, not a consequence of drawing two clean-looking traces. The original ICA formulation and its scale and order ambiguities are described by [Hyvärinen and Oja](https://www.cs.helsinki.fi/u/ahyvarin/papers/NN00new.pdf).

Our experiment uses eight equally weighted possibilities. The first source takes −1 or 1, and independently the second takes −2, −1, 1 or 2. The sensors report `x1 = 7 + 2*s1 + s2` and `x2 = -4 + s1 + 3*s2`. The algorithm sees only the sensor readings, while we keep the known sources aside to check the result.

This is an exact finite distribution represented by its full Cartesian product, rather than a claim that eight arbitrary measurements are enough for source separation. It lets us separate three questions: did whitening work, did the iteration stop, and did the output actually recover the sources?
