<h2 id="intuition">Two possible explanations for one warning</h2>

A toy monitoring system has two binary conditions A and B, plus a warning C. Before observing anything, A and B are modeled as independent, and either can make the warning more likely. Once a warning occurs, learning that B is present can reduce how strongly we suspect A, because the warning already has a plausible explanation.

This diagram is A→C←B, a collider or common-effect structure. Its arrows specify the factorization and conditional independences assumed by the probability model, not automatically causal claims about an actual device. Read [conditional probability](/en/wiki/conditional-probability/) and [Bayesian inference](/en/wiki/bayes-theorem/) first.
