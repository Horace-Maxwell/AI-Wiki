<h2 id="intuition">Why learn only one route when two work?</h2>

Suppose two teaching routes give the same return. Under expected-reward maximization, always going left and randomly choosing either route may both be optimal. Maximum entropy reinforcement learning assigns an explicit price to preserving options: rewards should remain high, while the policy need not commit prematurely among similarly good actions.

This is more than adding arbitrary noise to actions. Policy entropy enters the decision objective, so options available in future states can affect current decisions. Applying softmax exploration to ordinary Q-values does not automatically produce the same soft value function. [Soft value framework][soft]

We derive an exact version with finite states, finite actions and discount below 1, then discuss continuous actions. SAC is one approximate implementation direction, not a synonym for the maximum entropy objective. [Policy iteration and approximation][sac18]

<h2 id="theory">How entropy enters the Bellman equation</h2>

Let $\alpha>0$ be temperature and use natural logarithms, measuring entropy in nats. For a finite-action policy, $H(\pi)=-\sum_a\pi(a)\log\pi(a)$, with zero-probability terms defined as zero. This article uses a discounted objective under a starting distribution:

$$
J_\alpha(\pi)=\mathbb E_\pi\!\left[\sum_{t=0}^{\infty}\gamma^t\left(r_t-\alpha\log\pi(a_t\mid s_t)\right)\right],\qquad 0\le\gamma<1.
$$

Averaging negative log probability over actions gives entropy. Temperature converts nats into a scale compatible with reward. This does not establish a universal nonnegative bonus for every sample, particularly when moving from finite actions to continuous densities.

Define $V^\pi$ to include current-state entropy, while $Q^\pi(s,a)$ fixes the current action and accumulates entropy starting at the next state:

$$
Q^\pi(s,a)=r(s,a)+\gamma\mathbb E_{s'\mid s,a}V^\pi(s'),\qquad
V^\pi(s)=\sum_a\pi(a\mid s)\left[Q^\pi(s,a)-\alpha\log\pi(a\mid s)\right].
$$

Changing this convention without changing the backup can omit or double-count current entropy. Here $r(s,a)$ is conditional expected reward; sample-based algorithms substitute observed rewards. The soft Q and SAC papers use corresponding soft Q/V relationships, but an actor trained on replay states should not automatically be described as taking the exact gradient of the start-state objective above. [Soft Q definitions][soft] [SAC definitions][sac18]

Now fix one state's action scores $q$ and choose a distribution $p$ maximizing expected score plus entropy. Introduce a Lagrange multiplier for $\sum_a p_a=1$. Differentiating positive-probability terms gives $q_a-\alpha(\log p_a+1)+\lambda=0$. Rearrange, exponentiate and normalize:

$$
p_a^*=\frac{\exp(q_a/\alpha)}{\sum_b\exp(q_b/\alpha)},\qquad
V_\alpha(q)=\alpha\log\sum_b\exp(q_b/\alpha).
$$

These are the Boltzmann distribution and log-sum-exp. Finite scores and positive temperature give positive probability to every action. To avoid overflow, the program subtracts the largest score before exponentiation and adds it back to the resulting value. This is a numerical rearrangement, not a different distribution.

Why is this globally optimal? Substituting $\log p_a^*=q_a/\alpha-\log Z$ into KL divergence yields an identity useful for checking an answer:

$$
V_\alpha(q)-\left(\sum_a p_aq_a+\alpha H(p)\right)=\alpha D_{\rm KL}(p\Vert p^*)\ge0.
$$

The left side is the gap between any distribution and the optimal soft value. Nonnegative KL establishes optimality; for this finite, positive target distribution equality holds exactly when $p=p^*$. With two zero-valued actions and temperature 0.5, the uniform policy has soft value $0.5\log2\approx0.346574$. Plain reward is still zero.

Let $m=\max q$. The shifted exponential sum lies between 1 and action count $n$, giving:

$$
\max_aq_a\le V_\alpha(q)\le\max_aq_a+\alpha\log n.
$$

As temperature approaches zero, soft value approaches the maximum score. For fixed scores with tied maxima, the Boltzmann limit splits probability equally among those maximizers. Adding the same constant to every score leaves the policy unchanged. Multiplying every reward and temperature by the same positive factor also preserves the corresponding optimal policy; scaling reward alone changes the tradeoff.

Replace $q$ by reward plus expected next-state value to obtain the optimal soft Bellman operator $T_\alpha$. With finite states and actions, bounded rewards and discount below 1, log-sum-exp is 1-Lipschitz in maximum norm. Transition probabilities add an averaging step, so:

$$
(T_\alpha V)(s)=\alpha\log\sum_a\exp\!\left(\frac{r(s,a)+\gamma\mathbb E[V(s')\mid s,a]}{\alpha}\right),\quad
\|T_\alpha V-T_\alpha W\|_\infty\le\gamma\|V-W\|_\infty,\quad
\|V-V_\alpha^*\|_\infty\le\frac{\|T_\alpha V-V\|_\infty}{1-\gamma}.
$$

This explains the unique fixed point and a residual-based stopping criterion for exact iteration. Neural fitting, finite data and incomplete policy updates no longer apply this exact operator. A finite-table result is not a guarantee of deep-training convergence. [Theory and approximation scope][sac18]

<h2 id="implementation">Higher soft value need not mean higher environmental reward</h2>

This original two-state task continues indefinitely. At state 0, stay and earn 0.2 or enter state 1 for reward zero. Either state 1 action earns 0.4 and returns to state 0. Discount is 0.9. Without entropy, staying at state 0 gives value 2 and state 1 has value 2.2. Entering state 1 from state 0 gives only 0.9×2.2=1.98, so the reward-optimal action is to stay.

The program uses this known transition table directly rather than estimating a model. It checks value changes at each iteration, then computes a fresh Bellman residual. An independent two-variable linear policy-evaluation system checks the resulting values. Only the Python standard library is needed.

{{PROGRAM}}

For temperatures 0.01, 0.1, 0.5 and 1, probabilities of staying at state 0 are approximately 0.824838, 0.534803, 0.506911 and 0.503452. Corresponding soft values are about 2.019257, 2.625856, 5.397100 and 8.862671. The increase includes entropy; it does not mean the environment became more generous. All final residuals are below $9\times10^{-12}$. At discount 0.9, the maximum-norm error bound is ten times the residual, apart from additional floating-point rounding error.

Each action here has one next state, so one sweep costs state count times action count. A general dense transition table requires summing over next states, costing $O(|S|^2|A|)$ per sweep and the same order of transition storage. The value table alone uses $O(|S|)$ space. Large unknown environments require learning or approximation rather than exhaustive use of this table.

<h2 id="limitations">Discrete entropy bounds do not transfer directly to continuous actions</h2>

Continuous actions use probability densities and differential entropy. A density can exceed 1 and entropy can be negative; changing action units also changes entropy. Scaling a one-dimensional action by positive $c$ adds $\log c$ to differential entropy, so learned-temperature entropy targets need a coordinate convention. The discrete upper bound $\log n$ does not apply to an infinite action set.

A continuous Boltzmann expression also needs a finite partition integral. A constant Q over the entire real line does not define a uniform probability density. The original soft Q paper specifies integrability and boundedness conditions; approximate sampling adds further error. [Continuous conditions][soft]

Estimating an integral and then taking its logarithm has another trap. A positive estimator taking 1 or 3 with equal probability has mean 2, yet its mean logarithm is $\tfrac12\log3$, less than $\log2$. An unbiased integral estimate does not imply an unbiased log estimate. This is an independent arithmetic counterexample, not a reproduction of the paper's sampler.

Entropy encourages randomness among covered actions but cannot guarantee discovery of rare rewards. High-entropy bad actions can still perform poorly. If action randomness itself is constrained by a task, state that constraint in the task and evaluation instead of merely increasing temperature.

<h2 id="exercises">Predict the probabilities first</h2>

1. Both actions have Q=0. When temperature rises from 0.5 to 1, how do the optimal policy and soft value change?

<strong>Answer:</strong> Each action still receives half the probability. Soft value rises from $0.5\log2$ to $\log2$. The entropy price increases, not the environmental reward.

2. Does adding 100 to every action score change probabilities at fixed temperature? What can go wrong with direct exponentiation?

<strong>Answer:</strong> Probabilities stay unchanged because normalization cancels the common factor; soft value rises by 100. Direct exponentiation can overflow. Subtracting the largest score gives a more stable log-sum-exp calculation.

3. Discount is 0.9 and the exact-operator residual is 0.001. What is the maximum-norm value-error bound?

<strong>Answer:</strong> It is 0.001/(1−0.9)=0.01 under the current finite, exact contraction assumptions. A random minibatch residual does not automatically supply the same deterministic bound.

4. Is a continuous-action density greater than 1 invalid? What happens when action units are enlarged by a factor of 10?

<strong>Answer:</strong> It is valid: integrating density over an interval gives probability. Scaling units by 10 adds $\log10$ to one-dimensional differential entropy. Transform densities and entropy targets consistently instead of importing discrete nonnegative-entropy intuition.

<h2 id="research">From an exact objective to approximate algorithms</h2>

The soft Q paper connects maximum entropy objectives, energy models and soft Bellman equations. This article reads PDF 2–4 without claiming a complete SVGD implementation or experiment audit. [Soft Q source][soft] SAC 2018 connects policy evaluation and improvement while distinguishing exact finite-action theory from continuous function approximation. The reading covers PDF 3–5; our example implements finite-table computation only. [SAC theory scope][sac18]
