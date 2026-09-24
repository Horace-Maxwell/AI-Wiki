<h2 id="intuition">Predicting the next action is not the same as finishing a route</h2>

Show a novice some driving recordings and ask which way to steer in each frame: that is supervised learning. Once the novice drives, the previous steering decision changes the next frame. The recordings may show a car centered in its lane while the novice is already crossing the line. High accuracy on those recordings does not explain how to recover.

<strong>Imitation learning</strong> learns decisions from demonstrated behavior. Behavior cloning (BC) directly maps observations to actions. Interactive imitation also lets the learner visit states and asks an expert for additional labels. Inverse reinforcement learning instead infers a reward that explains behavior, then plans a policy. Imitation does not require numeric rewards on every demonstration, nor does it imply that the demonstrator is optimal.

The crucial question is <strong>whose route produced the training states</strong>. BC mainly sees states reached by the expert; deployment requires actions at states reached by the learner. DAgger adds the latter to the training data, addressing this distribution shift. [Distributions and dataset aggregation][dagger]

Our original teaching task isolates that causal chain. There are two lanes and sixteen steps; lane 0 is desirable. Action 0 preserves the lane, and action 1 flips it. An additional actuator flip occurs independently with probability 0.1 each step. The demonstrator stays in lane 0 and corrects from lane 1. The learner uses a table indexed by time and lane, with no images or neural network.

Start with two expert episodes, giving 32 labels. Memorizing every observed action does not imply seeing every recovery state. At seed 0, BC makes zero training errors but is expected to spend 6.05629 steps off lane; the expert spends 1.6. We will calculate the difference rather than leaving “compounding error” unexplained.

<h2 id="theory">Separate demonstration error from closed-loop cost</h2>

Let demonstrations pair states with expert actions. A stochastic policy can minimize negative log-likelihood. Continuous actions may use regression losses, but squared error learns a conditional mean, which need not be a valid choice between several feasible actions. Steering left or right around an obstacle can be safe while their average, going straight, is not. Check whether actions are multimodal before choosing a model and loss. [The implemented BC objective][code]

$$
\mathcal L_{\mathrm{BC}}(\theta)=-\frac1N\sum_{i=1}^{N}\log\pi_\theta(a_i^*\mid s_i).
$$

Our program has deterministic labels and minimizes empirical zero-one error by tabular majority vote. Ties and unseen states choose action 0. This is the same direct imitation approach, but not a neural cross-entropy training run.

Let T be the task horizon and let the time-indexed state distribution describe where a policy is at step t. Its time average and the action error under the expert distribution are defined below. A time-dependent task can include time in the state.

$$
d_\pi=\frac1T\sum_{t=1}^{T}d_\pi^t,
\qquad \epsilon_E=\mathbb E_{s\sim d_{\pi^*}}[\mathbf1\{\pi(s)\ne\pi^*(s)\}].
$$

This is a population-distribution error, not the error fraction on a finite training set. With per-step task costs between zero and one, a deviation can affect every remaining step. Bounding the chance of an earlier first deviation by a union bound of the order of (t−1)ε and summing costs gives a quadratic scale. The guarantee used in the paper is: [Conditions on the error bound][dagger]

$$
J(\pi)\le J(\pi^*)+T^2\epsilon_E.
$$

This can be a loose upper bound; it does not mean every task has quadratic growth. Recoverable states have much smaller consequences. To see the missing condition, let u bound the additional cost of deviating from the expert for one action at a learner-visited state and following the expert thereafter. Let εL be action error under the learner's own state distribution. Replacing the policy one step at a time telescopes the intermediate costs:

$$
J(\pi)-J(\pi^*)=\sum_{t=1}^{T}\mathbb E_{s\sim d_\pi^t}
[Q_{T-t+1}^{\pi^*}(s,\pi(s))-Q_{T-t+1}^{\pi^*}(s,\pi^*(s))]
\le uT\epsilon_L.
$$

Here Q measures <strong>cost</strong>, not reward; u can grow with T. DAgger does not remove irreversibility or establish that u is small.

In each round, DAgger collects trajectories under a mixed policy, requests expert labels at visited states, and trains on old and new pairs together. The mixture controls whose action is executed. Even when the learner's action is executed, the training label remains the expert's answer for that state.

$$
\pi_i^{\mathrm{mix}}=\beta_i\pi^*+(1-\beta_i)\hat\pi_i,
\quad D\leftarrow D\cup\{(s,\pi^*(s)):s\text{ visited under }\pi_i^{\mathrm{mix}}\},
\quad \hat\pi_{i+1}\in\arg\min_{\pi}\sum_{(s,a^*)\in D}\ell(\pi(s),a^*).
$$

The union means <strong>aggregation with repeated samples retained</strong>, not deduplication. The paper connects this procedure to no-regret online learning, with conditions on losses, mixture decay and sampling. Its results identify a good candidate in the sequence; its algorithm also recommends validation selection. This does not say that any classifier trained for six rounds has a good final policy. Our experiment returns the final iterate without selecting it using evaluation results. [Algorithm 3.1 and guarantee scope][dagger]

In our task, a correct intended action makes the next lane undesirable with probability p; an incorrect intention makes that probability 1−p. Therefore we obtain an exact identity:

$$
J(\pi^*)=Tp,\qquad
J(\pi)=Tp+(1-2p)T\epsilon_L.
$$

Substituting T=16, p=0.1 and εL=0.348148 gives 6.05629. The demonstrator is optimal under this example's condition p below 0.5. If the actuator is more likely to flip than to obey, the control problem changes.

<h2 id="implementation">With equal label budgets, which states get visited?</h2>

The program uses only the Python standard library. After two initial expert episodes, it compares two expansion schemes. DAgger collects four mixed episodes per round, with β equal to 1, 1/2, 1/4, 1/8, 1/16 and 1/32. Expert augmentation instead collects four additional pure-expert episodes per round. The arms use corresponding actuator-noise streams and independent mixture randomness. Each fit uses all accumulated labels. Exact probability propagation evaluates policies without additional sampled environment episodes.

{{PROGRAM}}

Each arm finishes with 416 labels and 416 transitions, including 32 shared initial labels. Together they generate 800 transitions and expert queries. Each arm's repeated fitting scans 32+96+160+224+288+352+416=1568 sample rows. Decreasing β does not automatically save labeling: every step still queries the expert. One tabular fit takes O(N+T), with O(N) dataset storage and an O(T) table. Exact evaluation takes O(T) by exploiting this known two-lane model; it says nothing about the evaluation cost of real driving.

All eight seeds are retained below. The metric is expected off-lane steps out of sixteen, so lower is better. These are complete probability calculations for learned policies, not noisy averages over a few test episodes.

| Seed | Initial BC | Final DAgger | Equal-budget expert augmentation | Expert |
|---|---:|---:|---:|---:|
| 0 | 6.05629 | 1.68 | 1.92 | 1.60 |
| 1 | 2.74240 | 1.60 | 1.60 | 1.60 |
| 2 | 3.43954 | 1.60 | 1.68 | 1.60 |
| 3 | 3.67258 | 1.68 | 1.68 | 1.60 |
| 4 | 3.83501 | 1.60 | 1.60 | 1.60 |
| 5 | 3.59885 | 1.60 | 1.60 | 1.60 |
| 6 | 3.31776 | 1.60 | 1.60 | 1.60 |
| 7 | 2.67840 | 1.60 | 1.60 | 1.60 |

DAgger misses the expert cost twice; adding pure-expert demonstrations often achieves the same result. The table supports inspecting the collection distribution, not claiming DAgger wins every equal-budget task. The experiment returns all trajectories; the CLI omits those long traces and initial counts to keep its summary readable.

<h2 id="limitations">Can the expert label a recovery state?</h2>

DAgger requires interaction and additional labels. Real experts may not know how to recover from dangerous learner-created states, and response latency can misalign a label with its state. With only offline logs, one cannot pretend that an expert remains callable. Actions with consequences also require controlled data collection; these two lanes are numeric states only.

If the expert sees information unavailable to the learner, the same learner observation can require different actions. More data cannot repair missing information. Inconsistent demonstrations, multiple demonstrator styles and multimodal actions can also defeat direct regression. Inspect observations and label meaning before merely increasing model size.

Our labels are noiseless and fully representable by a table. The example does not validate visual encoders, continuous control or a complex model's no-regret property, and it does not reproduce the paper's game results. The fixed reference implementation has entropy/L2 terms, batching and trajectory wrappers; this program does not claim to reproduce them line by line. [Reference implementation scope][code]

<h2 id="exercises">Predict first, then check</h2>

1. DAgger visits lane 1. The learner suggests staying with action 0, the expert suggests correcting with action 1, and the mixture chooses to execute 0. Which label should be stored?

   <strong>Answer:</strong> Store expert action 1, paired with lane 1 before the action. Execution changes future states; it should not turn an incorrect action into the supervised target. The next state's expert action must not be attached to the current state either.

2. With T=16 and p=0.1, a policy has action error 0.1 under its own state distribution. How many off-lane steps are expected? Does zero training error contradict this?

   <strong>Answer:</strong> The cost is 1.6+0.8×16×0.1=2.88 steps. There is no contradiction: the finite training set can omit recovery states reached under deployment.

3. If β is zero in every round, can you claim there are zero expert queries?

   <strong>Answer:</strong> No. β controls the chance of executing the expert action, not the labeling frequency. This program still asks for a label at every visited state. Selective querying is a separate algorithm change requiring its own accounting of missing labels and cost.

4. Each arm uses 416 labels and shares the first 32. How many environment transitions are needed in total, and how should you avoid selecting the best seed?

   <strong>Answer:</strong> The total is 416+416−32=800. Fix all eight seeds in advance and retain every result, including seeds 0 and 3 where DAgger misses 1.6. Selecting iterates by validation requires a separate selection set and final evaluation; this table cannot simultaneously be tuning evidence and the final test.

<h2 id="research">From action prediction to data collection</h2>

BC turns demonstrations into a supervised problem and provides an inspectable first baseline. DAgger changes collection: what will the learner encounter? IRL changes the modeled quantity: which rewards can explain these choices? They are not a ladder of necessarily stronger replacements.

When reading DAgger, first distinguish dπ, expert labels and executed actions, then examine u and candidate selection in the cost guarantees. [Original paper][dagger] In the reference code, follow how the collector forwards actions, saves expert labels and passes accumulated data to the BC trainer; algorithm names alone do not establish those details. [Fixed implementation][code]
