<h2 id="intuition">Can an action's evaluation use information from several later steps?</h2>

A critic predicts current value 0.2, then reward 1 arrives and next-state value is 0.4. With discount 0.9, this transition exceeds the critic's prediction by 1.16. If several later transitions also have positive errors, should they improve the earlier action's evaluation? Generalized advantage estimation, or GAE, accumulates TD residuals with weights that decay over distance.[GAE paper][gae]

Lambda controls how far along the trajectory the estimator looks; gamma discounts future rewards. Their product appears in a recurrence, but they have different meanings. GAE supplies an advantage estimate for an [actor update](/en/catalogue/?topic=actor-critic/), not a new environment reward function. We first derive it without an intermediate reset, then handle collection boundaries.

<h2 id="theory">From multi-step returns to residual sums</h2>

Let V_t be the critic's fixed value at collected state s_t. For internal nonterminal transitions, define a TD residual. Expanding k successive discounted residuals cancels the intermediate value terms:

$$
\delta_t=r_t+\gamma V_{t+1}-V_t,\qquad
\sum_{l=0}^{k-1}\gamma^l\delta_{t+l}
=\sum_{l=0}^{k-1}\gamma^l r_{t+l}+\gamma^k V_{t+k}-V_t.
$$

The right side is a k-step bootstrap return minus the current baseline. Geometrically weighting different k-step estimates produces GAE. For an infinite continuation under convergence conditions with lambda below 1, exchanging the summations gives each residual this total weight:

$$
(1-\lambda)\sum_{k=l+1}^{\infty}\lambda^{k-1}\gamma^l=(\gamma\lambda)^l,\qquad
\widehat A_t^{\mathrm{GAE}}=\sum_{l=0}^{\infty}(\gamma\lambda)^l\delta_{t+l}.
$$

At lambda=1, use a limit of the residual sum or the telescoping expansion. Substituting zero for 1−lambda in the infinite weighted expression does not make the advantage zero. A finite fragment retains only observed residuals, while its last residual may still bootstrap from the endpoint. Check the infinite derivation separately from a finite rollout buffer.[Residual expansion][gae] [Buffer computation][spinppo]

Actual records require two masks. Let d_t indicate true termination and u_t indicate external truncation followed by reset. The bootstrap mask b_t=1−d_t retains the next value. The continuation mask c_t is true only when neither termination nor truncation occurs:

$$
\delta_t=r_t+\gamma b_tV(s_{t+1})-V(s_t),\qquad
\widehat A_t=\delta_t+\gamma\lambda c_t\widehat A_{t+1},\qquad
\widehat A_T=0.
$$

The last equation means no further observed residuals are available beyond the fragment, not that V(s_T) must be zero. A batch boundary without a task reset also stops this batch's recurrence while retaining the endpoint value in the last residual. If true termination coincides with a time limit, termination wins: both bootstrap and continuation are removed.

For a nonterminal fragment of length T, setting lambda=1 cancels all intermediate values:

$$
\widehat A_t^{\lambda=1}=\sum_{k=t}^{T-1}\gamma^{k-t}r_k+\gamma^{T-t}V(s_T)-V(s_t).
$$

Finite-fragment lambda=1 can therefore retain endpoint-value error. For a complete terminal episode, endpoint value is zero and the estimate becomes Monte Carlo return minus a state baseline. An inaccurate state baseline shifts conditional advantage values without necessarily biasing the score-weighted expected gradient. Action-dependent next-state bootstrap error can introduce bias, as discussed in actor–critic.

Check the indices using rewards[1,2,3], state and endpoint values[0.2,0.4,0.6,0.8], gamma=0.9 and lambda=0.8:

$$
\delta=(1.16,2.14,3.12),\qquad
\widehat A=(4.318208,4.3864,3.12),\qquad
\widehat A_0^{\lambda=1}=5.6132.
$$

For example, A1=2.14+0.72 times 3.12=4.3864, then recurse backward. The last reward has exponent T−t−1, while the bootstrap exponent is T−t. This short example detects an accidental two extra discount factors when transcribing a long expression.

Adding the old state value back to advantage produces a lambda-return target for the critic. An actor using the estimate must retain the time weights appropriate to its objective:

$$
\widehat V_t^{\mathrm{target}}=\widehat A_t+V(s_t),\qquad
\widehat g=\sum_t\gamma^t\nabla\log\pi_\theta(a_t\mid s_t)\widehat A_t.
$$

Targets and advantages stay fixed for this optimization round; gradients do not pass through the old critic that generated them. The GAE paper also treats gamma as a bias/variance parameter for an undiscounted objective. Its g_gamma convention must not be confused with the outer gamma^t of our start-discounted objective.[Objective convention][gae]

<h2 id="implementation">One backward loop with two boundary switches</h2>

The standard-library program receives each transition's current and actual successor values explicitly rather than guessing the successor from the next row of a concatenated buffer. It checks array lengths, finite values and Boolean boundary flags, then computes advantages and value targets backward. Endpoint values may come from a critic; this program computes the estimator without training an actor or critic.

{{PROGRAM}}

The terminal example gives advantage 1.6; the time-limit example gives 10.6. In the concatenated example, a truncated transition has reward 1 and next value 2, followed by a different episode with reward 100. The first advantage remains 2.8: the 100 must not flow backward across the reset. Reverse recurrence takes O(T) time, O(T) output space and O(1) extra accumulator space. Summing all later residuals separately at every position takes O(T squared) work.

<h2 id="limitations">Lambda does not automatically remove bias</h2>

Smaller lambda relies more on short bootstrap estimates, while larger lambda uses longer stretches of realized random rewards. The usual bias/variance trend is useful but is not a strict monotonic theorem for every environment, critic and sample. Exact value is a common sufficient condition; an inexact value may sometimes add only a canceling state-baseline shift.

The paper's gamma-just condition concerns the score-weighted expectation, not unbiased advantage values for every state-action pair. Advantage normalization is a separate operation. Dividing by batch standard deviation changes scale, and subtracting a same-batch mean introduces data dependence; the fixed-baseline proof does not automatically apply. Zero variance needs a guard. Our program omits normalization to preserve hand-checkable values.[Original definition][gae] [Implementation boundaries][spinppo]

<h2 id="exercises">Put the boundary into the equation</h2>

1. What are the example's advantages at lambda=0? <strong>Answer:</strong> [1.16,2.14,3.12], the individual TD residuals. Gamma has not become zero.
2. Why is A0=5.6132 at lambda=1? <strong>Answer:</strong> It is 1+0.9 times 2+0.9 squared times 3+0.9 cubed times 0.8−0.2. The final two terms are endpoint bootstrap and current baseline.
3. Which mask closes when a reset episode immediately follows a truncation? <strong>Answer:</strong> Close residual continuation c but retain bootstrap b if the original task did not truly terminate. The next value must correspond to the pre-reset observation.
4. How can lambda=0.2 and 0.9 be compared without relying on one update? <strong>Answer:</strong> Fix the environment, sampling policy and critic; repeatedly sample to estimate gradient mean and variance. Use a small exactly solvable environment to measure bias separately. Report fragment length and boundary treatment before discussing training returns.

<h2 id="research">The selected version and the actual implementation</h2>

GAE was first posted 2015-06-08 and identifies ICLR 2016. The actual reading here uses arXiv v6 dated 2018-10-20, PDF 1–5, covering residual expansion, gamma-just and estimator conditions. Later result tables and appendices were not audited.[GAE v6][gae]

Spinning Up commit 038665d, PPO documentation 1–139 and specified PyTorch code ranges were read for buffer and optimization boundaries. Its backward discounted-sum idea provides a comparison, while this program explicitly separates termination, truncation and reset. Upstream code was neither executed nor copied, and no control benchmark was reproduced.[Implementation reference][spinppo]
