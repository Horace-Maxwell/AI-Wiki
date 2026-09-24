<h2 id="intuition">Can an action be evaluated before the episode ends?</h2>

Going right in the two-step game costs 0.1 before a possible reward of 1. Immediate reward alone discourages that branch; a complete episode reveals the return but may take a long time in a larger task. Actor–critic uses a critic's estimate of future value to help an actor adjust action probabilities. The actor is a policy and the critic a value function, not two competing agents in the environment.[Original actor–critic analysis][ac]

We retain the game in which left action 0 earns 0.4, right action 1 earns 1, and gamma is 0.9. The actor has three Bernoulli logits and the critic three state values. Read [policy gradients](/en/catalogue/?topic=policy-gradients/) and [temporal-difference learning](/en/wiki/temporal-difference/) first.

<h2 id="theory">When does TD error estimate advantage?</h2>

V is expected return when continuing with the policy; Q additionally fixes the current action. Advantage measures how much better that action is than the state's usual performance. With exact V, the Markov property and a consistent discounted objective give the following identity, where d indicates genuine termination:

$$
A^\pi(s,a)=Q^\pi(s,a)-V^\pi(s),\qquad
\mathbb E[r+\gamma(1-d)V^\pi(s')-V^\pi(s)\mid s,a]=A^\pi(s,a).
$$

The critic actually has an approximation V_w. A transition supplies a TD error, and the critic treats its bootstrap target as fixed in a semi-gradient update:

$$
\delta_t=r_t+\gamma(1-d_t)V_w(s_{t+1})-V_w(s_t),\qquad
w\leftarrow w+\beta\,\delta_t\nabla_wV_w(s_t).
$$

This is not the full residual gradient through both V terms. In our table, only the visited state's value receives beta times delta. Genuine termination removes the next value. An external collection limit on a continuing task keeps next-state bootstrap but separates the transition from the reset trajectory.[TD residuals and advantage][gae]

For a start-discounted objective, replacing complete return minus baseline with TD error gives the episodic actor update:

$$
\theta\leftarrow\theta+\alpha\sum_{t=0}^{T-1}\gamma^t\nabla_\theta\log\pi_\theta(a_t\mid s_t)\delta_t.
$$

The actor treats delta as constant. Critic error and the update's sampling distribution affect this approximate gradient; naming a quantity an advantage does not make it unbiased. Write V_w=V_pi+e. The conditional advantage error becomes:

$$
\mathbb E[\delta_t\mid s,a]-A^\pi(s,a)
=\gamma\,\mathbb E[(1-d)e(s')\mid s,a]-e(s).
$$

The current-state term−e(s) is an action-independent baseline and disappears after multiplying by the score and taking its conditional expectation. Next-state error, however, may depend on the action. An inaccurate critic can therefore bias the actor, but need not always do so. In a one-step terminal task there is no next value: any action-independent V_w is merely a baseline. This refutes the claim that every inaccurate critic necessarily biases the gradient.[Baselines and compatibility conditions][pg]

Under zero logits, this game's true left value is 0.2, right value 0.5 and start value 0.265. If only the right-state estimate is too high by 1, the first actor-gradient component gains an extra:

$$
(V^\pi_0,V^\pi_L,V^\pi_R)=(0.265,0.2,0.5),\qquad
\Delta g_0=\gamma\,p_0(1-p_0)\times1=0.9\times0.25=0.225.
$$

This is a concrete path from action-dependent successors to gradient bias, even without a large network. Separately, a transition with reward 2, current value 0.4 and next value 10 has different errors at two boundaries:

$$
\delta_{\mathrm{terminal}}=2-0.4=1.6,\qquad
\delta_{\mathrm{time\ limit}}=2+0.9\times10-0.4=10.6.
$$

The second expression assumes the task continues and the next observation is the pre-reset successor. Substituting the reset observation creates another error.

<h2 id="implementation">Freeze one episode, then update the two tables separately</h2>

The standard-library program runs 6000 two-step episodes with actor rate 0.08, critic rate 0.15 and seeds 0–7. To make timing inspectable, both tables remain fixed during an episode. The two collected TD errors update their respective tables afterward; the next episode uses the new values. This is not the full two-timescale algorithm from Konda and Tsitsiklis.

{{PROGRAM}}

Across eight seeds, exact expected returns are approximately 0.7951–0.7964, all above the preset 0.7 check threshold; the best deterministic route earns 0.8. The critic still has error: the maximum state error ranges around 0.0138–0.0865. A rarely visited left branch can be inaccurate while the policy almost always goes right. High policy return does not certify every critic prediction.

The table requires constant arithmetic per transition and O(S) parameters for each of actor and critic, with S=3 here. A general d-dimensional policy adds O(d) score accumulation, and a neural critic adds backpropagation. Online, batched and shared-network versions use different update timing that should be documented separately.

<h2 id="limitations">Two learners can hinder each other</h2>

A critic lagging behind a changing policy supplies stale or wrong update weights; a rapidly changing actor shifts the critic's data distribution. A slower actor, more critic updates or a more stable estimator may help. Merely choosing a smaller actor rate does not establish convergence conditions.

The read portion of Konda and Tsitsiklis concerns finite chains, smooth policies, average-cost minimization, particular linear critic features and two timescales. Those conclusions do not automatically cover arbitrary deep networks, constant rates or our episodic game.[Original conditions][ac] REINFORCE avoids bootstrap; [advantage estimation](/en/catalogue/?topic=advantage-estimation/) combines residuals across multiple horizons.

<h2 id="exercises">Trace the entry point of an error</h2>

1. Do actor and critic both minimize squared TD error? <strong>Answer:</strong> No. The critic fits a value target, while the actor uses score times estimated advantage to improve return. Our actor does not backpropagate through delta.
2. With reward 2, V=0.4 and next value 10, what are terminal and time-limit deltas? <strong>Answer:</strong> They are1.6 and 10.6. The latter requires a continuing task and the actual pre-reset next observation.
3. In a one-step terminal task with p=0.8 and reward equal to action, does an incorrect V=0.7 bias the expected logit gradient? <strong>Answer:</strong> No. Delta is a−0.7, and the expected gradient remains p(1−p)=0.16. Conditional advantage values shift, but the score cancels the action-independent baseline.
4. Return approaches 0.8 while left-branch value error remains large. How should evaluation report this? <strong>Answer:</strong> Separate return under the actual visitation distribution, per-state value error and visit counts. If deployment can force entry into the left branch, collect and evaluate that state's data rather than hiding the gap behind overall return.

<h2 id="research">A family name does not specify a theorem's assumptions</h2>

Konda and Tsitsiklis 1999, PDF 1–5, was read for assumptions, critic features and update relations; full conditions and proofs on 6–7 were not audited. Sutton and colleagues 1999, PDF 2–4, supplies policy-gradient and compatible-approximation conditions. GAE v6, PDF 1–5, supports the TD-advantage and discount discussion.[Actor–critic][ac] [Policy gradients][pg] [Advantage estimation][gae]

This article maximizes reward; Konda's original formulation minimizes average cost. Our constant-rate finite-episode results are independent examples, not reproductions of that convergence proof or a control benchmark.
