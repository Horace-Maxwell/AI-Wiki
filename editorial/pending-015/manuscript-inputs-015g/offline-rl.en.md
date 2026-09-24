<h2 id="intuition">The log shows what happened, not every available choice</h2>

Our original teaching task has two decisions. At the entrance, action 0 exits with 0.4 points; action 1 continues with no immediate reward. At the second decision, action 0 earns 1 point and action 1 earns −2, then the episode ends. With discount 0.9, continuing and choosing action 0 is worth 0.9. Merely copying the most frequent entrance action can instead earn 0.4.

Suppose an old policy usually exited, and seldom tried the second action at the second decision. Its log can contain enough pieces to assemble the better route. It may also leave a tempting action completely unmeasured. A large predicted Q-value for that action is not an observation of success.

Offline reinforcement learning learns from an already collected dataset without adding environment interactions during training. “Offline” does not mean that the computer lacks an internet connection. Ordinary off-policy learning can reuse old transitions while continuing to collect new ones; a fixed offline dataset cannot correct a mistaken prediction by trying the proposed action. [Problem definition and distribution shift][tutorial]

<h2 id="theory">A Bellman target can ask about an action absent from the data</h2>

Let $\mathcal D$ contain logged transitions and let $\mu$ denote the behavior that produced them. The desired policy still optimizes expected return in the actual environment:

$$
\mathcal D=\{(s_i,a_i,r_i,s'_i,d_i)\}_{i=1}^N,\qquad
J(\pi)=\mathbb E_{\tau\sim\pi}\left[\sum_{t=0}^{H-1}\gamma^t r_t\right].
$$

Here $d_i$ marks true termination, not an arbitrary time limit. A policy that improves on the log need not reproduce its action frequencies. But it also induces different state and action distributions. We assume the recorded state is sufficient for this finite Markov task and that the environment law stays fixed; those assumptions are not established just by counting rows.

Fitted Q iteration constructs targets using the previous Q-function, then fits those targets on recorded state–action pairs. For a greedy backup:

$$
y_i^{(k)}=r_i+\gamma(1-d_i)\max_b Q_k(s'_i,b),\qquad
Q_{k+1}\approx\operatorname*{arg\,min}_Q
\frac1{2N}\sum_i\big(Q(s_i,a_i)-y_i^{(k)}\big)^2.
$$

The approximation sign allows incomplete numerical optimization. The loss only constrains logged actions, whereas the maximum queries every candidate action at a logged successor state. An unsupported large value can therefore enter the target for an earlier, frequently observed transition. In our zero-coverage experiment, initialization at 2 survives for the unseen second-stage action and makes the wrong route look attractive. This is more specific than saying that the network “overfits.” [Unseen-action backup problem][tutorial]

One response constrains the policy to supported actions. Another changes value fitting. The discrete CQL(H) objective adds a contrast between a soft maximum over actions and the Q-values of dataset actions:

$$
\mathcal L_{\mathrm{CQL}}(Q)=
\frac1{2N}\sum_i(Q(s_i,a_i)-y_i)^2
+\frac\alpha N\sum_i\left[
\log\sum_b e^{Q(s_i,b)}-Q(s_i,a_i)
\right],\qquad\alpha\ge0.
$$

This expression uses a finite discrete action set and a stated temperature of one. Continuous actions need a different treatment of the action integral; the referenced code samples actions and corrects densities. Its Atari implementation adds the discrete regularizer to QR-DQN, while our experiment uses a scalar table. [CQL Equation 4][cql] [Fixed implementations][code]

Let $\widehat d(s)=n_s/N$, $\widehat\mu(a\mid s)=n_{sa}/n_s$, and $\bar y_{sa}$ be the mean fixed target at an observed pair. Differentiating the tabular objective gives:

$$
\frac{\partial\mathcal L}{\partial Q(s,a)}=
\widehat d(s)\left[
\widehat\mu(a\mid s)(Q(s,a)-\bar y_{sa})
+\alpha\left(\operatorname{softmax}(Q(s,\cdot))_a-\widehat\mu(a\mid s)\right)
\right].
$$

Use this formula only for $n_s>0$; at $n_{sa}=0$, omit the data-residual term rather than computing an undefined mean. For an unseen action with a large softmax share, the regularizer produces a positive gradient, so gradient descent lowers its value. Data actions can be pushed upward relative to other actions. The regularizer is not a calibrated uncertainty interval.

For any scalar $c$, the regularizer at a state is unchanged when all of that state's action values move together:

$$
\mathcal R_s(Q)=\log\sum_a e^{Q(s,a)}-\sum_a\widehat\mu(a\mid s)Q(s,a),
\qquad \mathcal R_s(Q+c\mathbf1)=\mathcal R_s(Q).
$$

The Bellman loss supplies a value anchor. With an entirely unobserved action, repeated penalization can keep lowering that cell without fitting any observed reward there; a finite number of updates is not a posterior estimate of its true reward.

<strong>Read “lower bound” with its conditions.</strong> The CQL paper distinguishes a pointwise result for one objective from a tighter policy-average result for another. Its analysis depends on the target distribution, coverage, estimation error and regularization conditions. A finite max-backup optimization followed by a greedy recommendation does not inherit a universal lower-bound certificate. The default run below even has a predicted maximum near 0.61343 for the alpha-1 controller whose real return is 0.4. That is a warning against applying a different theorem to this implementation, not a refutation of the paper. [CQL, Section 3.1][cql]

A simpler comparison restricts both backups and final recommendations to observed actions:

$$
\mathcal A_{\mathcal D}(s)=\{a:n_{sa}>0\},\qquad
 y_i=r_i+\gamma(1-d_i)\max_{b\in\mathcal A_{\mathcal D}(s'_i)}Q(s'_i,b),
\qquad \pi(s)\in\operatorname*{arg\,max}_{a\in\mathcal A_{\mathcal D}(s)}Q(s,a).
$$

The program raises an error if a required nonterminal successor has no supported action. A single observation is enough to enter this simple support set; it is not enough for statistical confidence in a noisy problem. Restrictions can also exclude a genuinely excellent action that was never logged.

<h2 id="implementation">Freeze the data before fitting any policy</h2>

The behavior continues from the entrance with probability 0.3. At the second decision, the probability of choosing action 1 is a parameter `rare`. Each experiment collects 64 complete episodes and then freezes them. We compare three scalar-table fits with alpha 0, 0.1 and 1; a supported-action fit; and a behavior-cloning baseline that chooses each state's most frequent action.

For each alpha, 24 outer rounds recompute targets. Each round runs 80 full-batch gradient steps at learning rate 0.2 with the targets held fixed. Both nonterminal Q rows start at 2; the terminal row is zero. This is 1,920 gradient steps, each reading all $N$ transitions, plus $24N$ target calculations. The reported target count does not include all gradient work. The supported method uses four target-and-average rounds; cloning only counts actions. Fitting collects no new real transitions.

For $S$ states, $A$ actions, $K$ outer rounds and $L$ inner steps, the tabular full-batch work is on the order of $KL(N+SA)$ with $O(N+SA)$ storage. These are teaching-operation counts, not wall-clock claims about large neural implementations. `real_value` uses the known simulator only for independent evaluation after fitting.

The following Python/NumPy program runs end to end. The source implementation is original; no upstream training code is executed.

{{PROGRAM}}

All eight seeds are retained for each of three coverage settings. Returns below are exact values of the resulting deterministic policies in the teaching environment, not estimates made by their Q-tables.

| Probability of the rare action | Seeds | Ordinary fit, alpha 0 | CQL alpha 0.1 | CQL alpha 1 | Supported fit | Cloning |
|---|---|---|---|---|---|---|
| 0 | 0–7 | All −1.8 | All 0.9 | All 0.4 | All 0.9 | All 0.4 |
| 0.05 | 0–7 | Six 0.9; seeds 4 and 6: −1.8 | All 0.9 | All 0.4 | All 0.9 | All 0.4 |
| 0.5 | 0–7 | All 0.9 | All 0.9 | All 0.4 | All 0.9 | All 0.4 |

At probability 0.05, the eight rare-action counts are 1, 1, 1, 1, 0, 2, 0 and 2. In default seed 0 there are 82 real transitions, with counts 46/18 at the entrance and 17/1 at the second decision. The ordinary fit already succeeds because it saw the harmful action. The alpha-1 penalty instead selects the frequent exit and forgoes the supported 0.9 route. More conservatism is not automatically more useful.

The zero-coverage failure can be interpreted without any optimizer. Construct a second environment identical on every logged pair but change the unobserved reward from −2 to +2. The same behavior produces exactly the same data in both worlds. Their optimal returns are 0.9 and 1.8. No method can identify which world it is in from this log alone; a preference for the supported route is an explicit conservative choice.

<h2 id="limitations">Coverage is not the same as a large file</h2>

The example uses deterministic rewards, exact state identities and a short known graph. It has no hidden state, learned representation or dataset contamination. In a large problem, noisy rewards, incomplete state information and distribution shift can invalidate conclusions that looked clear from this table.

Offline RL is not synonymous with cloning, but improving on cloning requires evidence that supports useful deviations. Dataset size alone does not show that evidence. A held-out Bellman loss can remain small while a policy exploits values at actions absent from both training and validation. Reward scaling also changes the balance between the squared fit term and a fixed conservative coefficient.

Finally, selecting alpha by repeatedly checking the true simulator return uses information that a strictly offline practitioner may not possess. Here the fixed coefficients are an openly reported teaching comparison. Actual policy selection needs an explicit validation protocol and [off-policy evaluation](/en/wiki/off-policy-evaluation/), with that estimator's own support and uncertainty limits. The fixed CQL repository also notes dataset-version changes and parameter differences; its old README scores are not current benchmark guarantees. [Versioned implementation notes][code]

<h2 id="exercises">What would the missing row tell you?</h2>

1. All recorded samples at a state use action 0 with terminal reward 1. Both Q-values start at zero. For alpha 1, what are the two gradients and the result of one gradient step with learning rate 0.2?

   <strong>Answer:</strong> The data residual contributes −1 to action 0 and zero to action 1. The softmax term contributes −0.5 and +0.5, yielding gradients −1.5 and +0.5. The updated values are 0.3 and −0.1. Lowering the unseen value does not reveal its true reward.

2. Why can the supported fit earn 0.9 when behavior cloning earns 0.4 in this task?

   <strong>Answer:</strong> Cloning chooses the frequent entrance exit. The log also contains transitions that continue and then choose the rewarding second-stage action. Supported backups can connect those observed pieces into the 0.9 route without copying their original frequencies.

3. A zero-coverage log is consistent with an unobserved reward of either −2 or +2. What experiment-free argument rules out a guarantee of choosing the true optimum in both worlds?

   <strong>Answer:</strong> An algorithm receives identical data in the two worlds, so that data cannot determine which unobserved outcome holds. Their best routes differ. The uncertainty cannot be removed by more gradient steps on the same log; new evidence or an additional assumption is needed.

4. The alpha-1 default run predicts about 0.61343 but its greedy controller earns 0.4. Does this disprove CQL's theorem? How should you account for its training cost?

   <strong>Answer:</strong> No. This finite max-backup/CQL(H)/greedy implementation is not the fixed-policy estimator under all conditions of the cited bound. Its fit uses 1,920 full-batch gradient steps and $24N$ target entries for that alpha, with zero new real interactions. The other coefficients and baselines add their own computation; evaluation is separate.

<h2 id="research">Separate the dataset, the optimizer and the claim</h2>

The selected tutorial explains why reusing data and forbidding new collection are different settings. CQL gives a family of conservative objectives rather than a single unconditional promise. The fixed source code distinguishes the discrete QR-DQN and continuous SAC-based variants. [Tutorial][tutorial] [CQL paper][cql] [Fixed code][code]

Compare [Q-learning](/en/wiki/q-learning/) and [experience replay](/en/wiki/experience-replay/) for the online learning context, and [world models](/en/wiki/world-models/) for another way to use learned predictions. Neither a conservative value fit nor a realistic model makes unsupported actions identifiable from a fixed log.
