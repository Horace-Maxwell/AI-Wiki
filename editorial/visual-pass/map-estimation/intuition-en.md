<h2 id="intuition">A peak is one way to summarize uncertainty</h2>

Three successes in four independent Bernoulli trials give an MLE of $3/4$. Now suppose you also put a Beta(2,2) prior on the success probability, which favors middle values over extremes. After seeing the four trials, your posterior is Beta(5,3). Its highest density sits at $2/3$, while its mean is $5/8$. Neither number is simply "better"—they answer different questions.

**Maximum a posteriori estimation** (MAP) picks a posterior mode. For a continuous parameter, that means a peak of a chosen density, not the single point with the largest positive probability, since every individual point can have probability zero. For discrete parameters, MAP instead maximizes posterior probability mass. Review [likelihood](/en/wiki/likelihood/) and [Beta distributions](/en/wiki/beta-dirichlet/) before treating a density peak as a decision.
