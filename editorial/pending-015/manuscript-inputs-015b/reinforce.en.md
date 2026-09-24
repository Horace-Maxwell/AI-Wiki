<h2 id="intuition">An episode ended. Which actions should become more likely?</h2>

In the two-step game from [policy gradients](/en/catalogue/?topic=policy-gradients/), going right costs 0.1 before action 1 earns 1; on the left, action 0 earns 0.4. Discount the final reward by 0.9. One successful right-branch episode returns 0.8, but abruptly making both sampled actions certain is not a reliable update. REINFORCE multiplies return by each action's log-probability gradient and averages such samples to estimate an update direction.[Original REINFORCE][rf]

It can wait for a complete episode without learning a next-state value. The cost is that later randomness affects many earlier action gradients. As with [Monte Carlo value estimation](/en/wiki/monte-carlo-rl/), episodes must actually end, or the treatment of truncation must be explicit.

<h2 id="theory">Return sets the weight; the score tells a probability how to move</h2>

Let J_gamma discount return from the start. Collect B independent episodes under one frozen policy. Let z_t be the action log-probability gradient, G_t the return discounted relative to time t, and b_t a baseline independent of the current action. The update is:

$$
G_t=\sum_{k=t}^{T-1}\gamma^{k-t}r_k,\qquad z_t=\nabla_\theta\log\pi_\theta(a_t\mid s_t),\qquad
\theta\leftarrow\theta+\frac{\alpha}{B}\sum_{i=1}^{B}\sum_t\gamma^t z_{it}(G_{it}-b_{it}).
$$

Reward-to-go removes past rewards the current action cannot influence while preserving the expectation. The outer gamma^t belongs to the start-discounted objective. This program averages across episodes after summing within each episode; separately dividing by each episode's length could change the relative weights of different-length episodes.[Discounted objective][pg] [Reward-to-go][intro]

Given the current state, time and frozen learning history, an action-independent baseline satisfies:

$$
\mathbb E_a[z_t b_t\mid s_t]=b_t\sum_a\nabla_\theta\pi_\theta(a\mid s_t)=0,\qquad
\mathbb E[z_t(G_t-b_t)]=\mathbb E[z_tG_t].
$$

Fitting a baseline on the current batch before forming that batch's actor gradient can make it depend on the sampled actions. The identity does not automatically cover that dependence. Cross-fitting, separate baseline data or an explicit dependence analysis are possible remedies. Here the old baseline remains fixed throughout sampling; only after the actor update does the batch fit the baseline for the next batch.

State value is an interpretable baseline but need not minimize variance. At one fixed state, the mean of vector gradient z(G−b) does not depend on b. Minimizing the trace of its covariance therefore amounts to minimizing its second moment. Differentiating with respect to a scalar baseline gives:

$$
b^*=\frac{\mathbb E[\lVert z\rVert^2G]}{\mathbb E[\lVert z\rVert^2]},\qquad \mathbb E[\lVert z\rVert^2]>0.
$$

This minimizes the covariance trace for this one state contribution, not all cross-time covariances in a general trajectory gradient or every coordinate separately. Only under additional conditions can the squared-score weight be dropped to give ordinary expected return.

Consider a one-step Bernoulli policy with action 1 probability p=0.8, reward equal to action a and a logit parameter. Its score is a−p. Exact results for zero baseline, value baseline 0.8 and optimal baseline 0.2 are:

$$
\mathbb E[z(G-b)]=0.16,\qquad
\begin{array}{c|ccc}b&0&0.8&0.2\\\operatorname{Var}[z(G-b)]&4/625&36/625&0\end{array}.
$$

At b=0.2, action 0 yields(−0.8)(−0.2)=0.16 and action 1 yields 0.2 times 0.8=0.16. Both outcomes agree. The value baseline has nine times the zero-baseline variance here. This is a local arithmetic counterexample, not advice to discard value baselines in general training.

For the two-step game, let p0 be the probability of going right and pL,pR the action 1 probabilities on each branch. The true expectation supplies a training-independent evaluation:

$$
J_{0.9}=(1-p_0)\,0.9\,0.4(1-p_L)+p_0(-0.1+0.9p_R),\qquad J_{0.9}(0,0,0)=0.265.
$$

The three zeros in the last expression are logits, not probabilities: each probability is 0.5. The optimal deterministic route returns 0.8.

<h2 id="implementation">Collect a batch before updating either table</h2>

The standard-library program uses 16 episodes per batch,400 updates and actor learning rate 0.4. A learned state baseline moves toward its batch-average return with rate 0.2; unvisited states keep their values. Zero-baseline and learned-baseline variants each run seeds 0–7. Policy and baseline stay frozen within a batch, and output retains every seed's exact expected return.

{{PROGRAM}}

All eight seeds in both groups exceed the preset 0.7 check threshold, ending around 0.785–0.786. This is not evidence that baseline learning improved training performance. As policies diverge, the same seed does not ensure identical episode data in both groups. The separate one-step variance calculation uses exact enumeration and is easier to interpret.

B episodes of length T with d parameters require O(BTd) gradient-accumulation work. Returns can be computed backward in O(T) per trajectory. This implementation retains the current trajectory and per-state return targets, the latter occupying up to O(BT) space. Neural policies add forward and backward computation costs.

<h2 id="limitations">The cost of waiting for an episode</h2>

REINFORCE does not bootstrap, so under this finite-episode sampling setup it does not introduce critic next-value error. Long episodes increase waiting time and gradient variability. A continuing task cannot simply wait for a complete return. Artificially truncating and treating later rewards as zero changes the objective; adding a terminal value introduces bootstrap error.

A single update can lower true return, especially with a large step. Williams's expected-gradient statements and baseline conditions do not promise improvement at every step or seed; generalized REINFORCE step-size factors also have dependence restrictions.[Original conditions][rf] For more frequent updates consider [actor–critic](/en/catalogue/?topic=actor-critic/). Repeatedly optimizing the same batch also requires explaining the old-policy distribution and probability ratios.

<h2 id="exercises">Give a plausible baseline a counterexample</h2>

1. Why form the actor gradient before updating the baseline? <strong>Answer:</strong> The baseline then depends only on earlier data, not the current batch's action conditional on state and history. Fitting and reusing the same batch does not automatically preserve the zero-mean proof.
2. For p=0.8 and b=0, what gradients can occur? <strong>Answer:</strong> Action 0 gives zero with probability 0.2; action 1 gives 0.2 with probability 0.8. Their mean is 0.16 and variance is 0.2 times 0.16 squared plus 0.8 times 0.04 squared, or 4/625.
3. With varying episode lengths, is averaging inside each episode before averaging episodes still the original gradient estimator? <strong>Answer:</strong> Generally not. It adds a1/T weight and downweights longer episodes. Here gradients are summed within an episode before averaging episodes.
4. How would you adapt to a deployment task without a natural endpoint? <strong>Answer:</strong> First specify a finite-horizon, discounted or average-reward objective, then choose fragment bootstrapping or an appropriate continuing-task algorithm. Record truncation separately from termination and check endpoint-value error; a loop limit alone is not task termination.

<h2 id="research">Check the original conditions and the modern episodic form separately</h2>

Williams's 1992 paper gives REINFORCE gradient rules. The reading here covers PDF 4–7, including conditional baseline independence and the Bernoulli-logistic score, but not all delayed-reward chapters or appendices. Publisher metadata identifies May 1992, Machine Learning 8:229–256. The publisher PDF failed to download, so the original-paper mirror was used.[Original paper][rf]

The pinned Spinning Up derivation supports the finite-episode and causal reward-to-go explanations; Sutton and colleagues'1999 PDF 2–4 covers the discounted start-state objective and occupancy.[Teaching derivation][intro] [Policy-gradient theorem][pg] The game, training settings and variance example are original teaching experiments, not benchmark replications.
