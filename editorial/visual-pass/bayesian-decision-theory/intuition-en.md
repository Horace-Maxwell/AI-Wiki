<h2 id="intuition">The most likely state does not choose the action</h2>

A parcel is probably fine, yet you still have to choose whether to ship it, block it, or inspect it. Saying the parcel is probably fine summarizes uncertainty about the hidden state; choosing an action also depends on what each kind of mistake costs.

Take a synthetic two-state example: normal (0) or defective (1), with prior probabilities (9/10, 1/10). A flag triggers with probability 2/5 on a normal parcel and 9/10 on a defective one. After seeing a flag, the posterior is (4/5, 1/5), so normal remains the most likely state—yet that probability alone cannot tell you which action is best without a loss table. Start with [Bayesian inference](/en/wiki/bayes-theorem/) and [expectation and variance](/en/wiki/expectation-variance/).
