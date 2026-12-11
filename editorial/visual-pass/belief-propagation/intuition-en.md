<h2 id="intuition">A small change in the messages can still leave a wrong answer</h2>

On a three-node chain, passing local messages yields the exact marginals. Close that chain into a triangle and run the very same update rule: the messages in our example settle to within 10⁻¹², yet one reported marginal is still off by about 0.0261. The loop found a stable fixed point for the messages, not an exact solution to the probability problem.

Belief propagation is a family of local message-passing procedures whose guarantees depend on the graph structure and update schedule. Read [factor graphs](/en/wiki/factor-graphs/) for the tree proof and [Markov random fields](/en/wiki/markov-random-fields/) for normalized potentials; this chapter compares pairwise updates on a tree and on a loop.
