<h2 id="intuition">Draw the functions as well as the variables</h2>

A product such as u(A)f(A,B)g(B,C) tells us more than “A is connected to B”: it names three distinct functions and specifies which arguments each one reads. A factor graph turns those functions into square factor nodes and connects them to variable nodes, with an edge whenever a variable enters a factor and no variable-to-variable or factor-to-factor edges.

Here the bipartite graph is a tree: u—A—f—B—g—C. A single factor may also touch three or more variables, and that arity still governs computation even when the diagram looks compact. Read [Markov random fields](/en/wiki/markov-random-fields/) and [Bayesian networks](/en/wiki/bayesian-networks/) first.
