<h2 id="intuition">Four routes are enough to check a policy gradient</h2>

Consider a two-step game. The first action chooses a left or right branch; choosing right immediately costs 0.1. On the left, the second action earns 0.4 for action 0 and zero for action 1. On the right, action 1 earns 1 and action 0 earns zero. Discount the second reward by 0.9. Always choosing right and then 1 earns 0.8; always choosing left and then 0 earns 0.36. An initial policy need not know which route pays.

A value method estimates action values before using them to choose actions. A policy-gradient method adjusts the parameters of the action distribution directly. Increasing the probability of successful actions sounds reasonable, but assigning credit across decisions and differentiating a probability require a precise rule.[Policy-gradient derivation][intro]

We use three Bernoulli logits: one at the start and one on each branch. There are only four possible trajectories, so enumeration, an analytic score estimator and finite differences can all check the same result. Start with [Markov decision processes](/en/wiki/markov-decision-processes/) and the [chain rule](/en/wiki/chain-rule/).

<h2 id="theory">Environment factors disappear from a derivative, not from the problem</h2>

Let tau be a trajectory of length T, rho the initial-state distribution, P the transition law and pi a differentiable stochastic policy. Assume the initial distribution, environment and reward mechanism do not directly depend on policy parameters and that policy support is fixed. Finite states and horizon make exchanging sums and derivatives valid here. The objective discounts rewards r_t from the start:

$$
p_\theta(\tau)=\rho(s_0)\prod_{t=0}^{T-1}\pi_\theta(a_t\mid s_t)P(s_{t+1}\mid s_t,a_t),\qquad J_\gamma(\theta)=\mathbb E_{\tau\sim p_\theta}\!\left[\sum_{t=0}^{T-1}\gamma^t r_t\right].
$$

Random rewards can also be included in the trajectory probability; their parameter-independent factors contribute no log derivative. Write the derivative of a probability as that probability times its log derivative, then expand the log of the product:

$$
\nabla J_\gamma=\mathbb E\!\left[R_\gamma(\tau)\sum_{t=0}^{T-1}\nabla\log\pi_\theta(a_t\mid s_t)\right],\qquad R_\gamma=\sum_t\gamma^t r_t.
$$

The environment still determines trajectory frequencies and rewards. This estimator simply avoids differentiating a transition model. An action cannot change rewards already realized. Conditional on the preceding history, its score has mean zero, so multiplying that score by a past reward contributes zero in expectation. Removing those terms gives reward-to-go:

$$
G_t=\sum_{k=t}^{T-1}\gamma^{k-t}r_k,\qquad
\nabla J_\gamma=\mathbb E\!\left[\sum_{t=0}^{T-1}\gamma^t\nabla\log\pi_\theta(a_t\mid s_t)G_t\right].
$$

The outer gamma^t preserves the reward's time position in the start-state objective. Omitting it generally changes the expected update. Some implementations combine discounted advantages with uniform time sampling and an undiscounted update form; that approximation needs an explicit explanation rather than the claim that the exact derivation is unchanged.[Discount conventions in practice][intro]

A baseline b_t may be subtracted if, conditional on state and time, it does not depend on the current sampled action. A baseline fitted on earlier data is held constant in the current differentiation:

$$
\sum_a\pi_\theta(a\mid s)\nabla\log\pi_\theta(a\mid s)b_t(s)
=b_t(s)\nabla\sum_a\pi_\theta(a\mid s)=0.
$$

Replacing G_t by G_t−b_t therefore preserves the expectation. It does not permit subtracting each action's own observed return, which would erase the signal. The policy-gradient theorem also rewrites the trajectory sum using occupancy and action value. For an infinite horizon with gamma below 1 and bounded rewards, define the unnormalized discounted occupancy d_gamma:

$$
d_\gamma^\pi(s)=\sum_{t=0}^{\infty}\gamma^t\Pr_\pi(s_t=s),\qquad
\nabla J_\gamma=\sum_s d_\gamma^\pi(s)\sum_a\nabla\pi_\theta(a\mid s)Q^\pi(s,a).
$$

Sampling from the normalized distribution(1−gamma)d_gamma requires the corresponding 1/(1−gamma) factor. Occupancy does depend on the policy; the derivation absorbs that dependence through the value recursion rather than adding a separate occupancy derivative to this expression. A finite horizon requires time-indexed Q or remaining time as part of the state.[The theorem and occupancy definition][pg]

For p=sigmoid(theta), the Bernoulli action log-probability derivative is a−p. With all three parameters zero, each trajectory has probability 1/4. Enumeration gives:

$$
\nabla_\theta\log\pi_\theta(a)=a-p,\qquad
J_{0.9}(0)=0.265,\qquad
\nabla J_{0.9}(0)=(0.0425,-0.045,0.1125).
$$

The negative left-branch component reduces the probability of its unrewarded action 1. The positive start component favors going right, while reflecting that the current right-branch policy earns the final reward only half the time.

<h2 id="implementation">Three calculations of one objective</h2>

This standard-library Python program enumerates four trajectories, sums score times relative return with the time weight, and independently perturbs each parameter for central finite differences. It uses theta=[0.2,−0.4,0.7]. Output also shows the incorrect omission of the outer discount and the effect of subtracting time baselines. Baselines should preserve the gradient; dropping the discount generally does not.

{{PROGRAM}}

Enumeration is cheap for T=2 and parameter dimension d=3. In general, A actions over T steps can produce A to the powerT trajectories. Accumulating scores from B sampled trajectories takes O(BTd) scalar work and O(d) accumulator space, in addition to policy computation and trajectory storage. Finite differences evaluate the objective again for each parameter: useful for small checks, unsuitable as a large-model training strategy.

<h2 id="limitations">A correct gradient estimate can still be noisy</h2>

One sampled trajectory may point toward lower true return; unbiasedness concerns its sampling expectation. Long episodes, rare rewards and nearly deterministic policies complicate estimation or exploration. Baselines, actor–critic methods and advantage estimators change the estimator with their own conditions. A baseline need not reduce variance in every problem; [REINFORCE](/en/catalogue/?topic=reinforce) gives a counterexample.

Sutton and colleagues also study compatible function approximation: critic features must match policy scores and satisfy a particular weighted residual-orthogonality condition. Training an arbitrary value network beside the policy does not establish those conditions.[Compatibility conditions][pg] Policy-dependent environment parameters, changing support or nonintegrable returns require revisiting the derivation.

<h2 id="exercises">Check the symbols against the routes</h2>

1. Why is the left-branch gradient negative? <strong>Answer:</strong> Action 0 there earns 0.4; action 1 earns zero. Increasing that branch's logit favors action 1 and reduces return. It is a different parameter from the start-state right-branch choice.
2. Set gamma to zero. What is the gradient at zero parameters? <strong>Answer:</strong> (−0.025,0,0). Only the immediate right-branch cost remains, with derivative−0.1 times 0.25. Both second-decision parameters cease to affect the objective.
3. Subtracting the actual G_t makes every gradient zero. Is that a valid baseline? <strong>Answer:</strong> Generally no. G_t depends on the current action, violating the baseline condition. The zero-mean score argument for a state baseline does not cover action-dependent returns.
4. How would you retain a reliable check with 100-step trajectories? <strong>Answer:</strong> Train by trajectory sampling while retaining a small enumerable environment for finite-difference and analytic comparisons. Tiny differences computed from independent random samples in the long environment may be dominated by sampling noise; control randomness and report estimation error.

<h2 id="research">Read the trajectory derivation before the occupancy theorem</h2>

Spinning Up makes the log derivative, causal removal of terms and baseline argument accessible; its VPG documentation also explains the implementation's discount convention. The reading here covers rl_intro3 lines 1–124,277–344,389–461 and VPG documentation 1–100 at commit 038665d. No upstream implementation was executed.[Teaching reference][intro]

Sutton and colleagues'1999 paper, PDF 2–4, develops average reward, discounted occupancy and compatible approximation. Later full convergence proofs were not audited. These sources support the derivation and conditions; the four-route numerical results come from our independent program, not a reproduction of paper performance.[Original paper][pg]
