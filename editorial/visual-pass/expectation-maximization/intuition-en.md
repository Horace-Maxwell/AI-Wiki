<h2 id="intuition">Estimate with missing labels, not invented labels</h2>

Each of seven batches comes from one of two known coins: a low-success coin with success probability 1/4, or a high-success coin with probability 3/4. One coin is chosen per batch and tossed twice, producing counts 0, 0, 1, 1, 2, 2, 2 without revealing which coin generated each batch. The unknown parameter π is the chance of picking the high-success coin.

If those labels were known, estimating π would simply mean counting the high-coin batches. EM instead replaces the missing counts with their posterior expectations under the current parameter and refits, never turning uncertain labels into observed facts. Read [likelihood](/en/wiki/likelihood/) and [Bayesian inference](/en/wiki/bayes-theorem/) first.
