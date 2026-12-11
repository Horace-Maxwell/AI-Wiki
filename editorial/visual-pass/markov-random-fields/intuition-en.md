<h2 id="intuition">Neighbors can prefer to agree</h2>

Picture three binary labels along a short image strip: A—B—C. A pairwise compatibility table can favor equal neighboring labels without claiming that the left pixel causes the right one, and a separate unary factor can favor A=1. Multiplying those local preferences assigns a weight to each of the eight complete labelings; dividing by the sum of all eight weights produces the normalized joint distribution.

That is a small Markov random field. Here “Markov” refers to conditional dependence on graph neighbors, not necessarily a sequence in time. Read [conditional probability](/en/wiki/conditional-probability/) and [Bayesian networks](/en/wiki/bayesian-networks/) to compare undirected and directed graph languages.
