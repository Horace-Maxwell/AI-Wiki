<h2 id="intuition">Predict a curve and how uncertain it is</h2>

Suppose a sensor gives two readings: y = 1 at x = 0, and y = −1 at x = 1. A straight line connects those two points, yet it says little about what other curves could also explain noisy measurements. A Gaussian process starts with a prior distribution over functions and conditions that distribution on the observed data, returning both a mean prediction and a measure of uncertainty at every test input.

Here “Gaussian” refers to the joint distribution of any finite collection of function values, not to a bell-shaped curve. A covariance kernel specifies which inputs should have related values. Read [Gaussian distributions](/en/wiki/gaussian/) and [linear systems](/en/wiki/linear-systems/) first.
