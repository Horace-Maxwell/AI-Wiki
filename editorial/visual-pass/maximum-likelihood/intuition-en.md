<h2 id="intuition">Choose a parameter, then ask what that choice means</h2>

Suppose a binary system succeeds three times in four independent trials under a shared Bernoulli success probability. The maximum likelihood estimate is $3/4$: the parameter value that gives this observed sequence its highest likelihood. That number is not a 75% chance that the estimate is right, and four trials do not pin down the true probability.

Keep three separate objects straight. The [likelihood](/en/wiki/likelihood/) is a function of candidate parameters for a fixed dataset. An **estimator** is the rule that turns a dataset into a parameter, so before you sample, its output is random. An **estimate** is the single number you get once the data arrive. A numerical routine that approximately maximizes the likelihood implements that rule only up to its stated tolerance.
