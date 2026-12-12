<h2 id="intuition">A state is a summary of the relevant past</h2>

A small service is either quiet or busy. In a teaching model, a quiet step stays quiet with probability 4/5, and a busy step becomes quiet with probability 3/10. The distribution of the next state depends only on the present state, not on how long the service has already been busy—a modeling assumption worth checking, not a fact conferred by calling the states “Markov.”

If duration matters, a richer state could record elapsed time. A Markov chain need not produce independent successive states; it makes a conditional statement about what information the present state retains. Read [conditional probability](/en/wiki/conditional-probability/) and [matrix multiplication](/en/wiki/matrix-multiplication/) first.
