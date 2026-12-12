<h2 id="intuition">Visit states in the proportions you want</h2>

Suppose three states have target weights 1, 2, and 4, and we want expectations under the normalized probabilities (1, 2, 4)/7. Direct sampling is trivial in this tiny laboratory, which lets us verify every transition entry of a Markov chain before trusting a random run.

MCMC constructs transitions whose stationary distribution equals the target, then averages along the resulting correlated path. It is not a rule to move only toward higher-probability states: lower-weight states still need their proper share of visits. Read [Markov chains](/en/wiki/markov-chains/) and [Monte Carlo integration](/en/wiki/monte-carlo-integration/) first.
