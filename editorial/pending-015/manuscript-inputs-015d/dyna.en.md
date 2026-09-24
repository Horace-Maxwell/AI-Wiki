<h2 id="intuition">After reaching the goal, must the robot walk back again?</h2>

In an original teaching maze, reaching the goal gives one point and every other action gives zero reward. When the robot finally encounters the goal, the adjacent action value can rise immediately, but the start is still ten steps away. If an edge is updated only when physically traversed, reward information must wait for later visits to propagate toward the start.

Dyna sends one real experience to two learning processes: it updates value directly and updates an environment model. The model then generates additional experience for value backups, even without the robot revisiting those places. This adds computation but no new real observations. [Combining learning and planning][book]

This article implements deterministic tabular Dyna-Q. Dyna is an architecture combining learning and planning; Dyna-Q is a particular version using Q-learning to update action values. Neither is synonymous with all model-based reinforcement learning. We also explain changing environments and Dyna-Q+, but the program does not implement full Dyna-Q+ or replicate the textbook's maze curves. [Algorithm and changing environments][book]

<h2 id="theory">One value table receives two kinds of experience</h2>

Write a real transition as $(s,a,r,s',d)$, where $d$ indicates genuine termination. Let $Q$ be the action-value table, $0<\alpha\le1$ the step size and $0\le\gamma<1$ the discount. Real and model experiences use the same update:

$$
Q(s,a)\leftarrow Q(s,a)+\alpha\left[y-Q(s,a)\right].
$$

The target $y$ distinguishes terminal and nonterminal transitions. The terminal reward is already included in $r$; the goal value is not read again:

$$
y=\begin{cases}r,&d=1,\\r+\gamma\max_b Q(s',b),&d=0.\end{cases}
$$

An external episode-length cap is not genuine environmental termination. The program resets after 200 steps to continue sampling, but that transition still bootstraps from its actual nonterminal next state. Resetting is not a reason to truncate its target to the current reward alone.

In a deterministic environment, a minimal model stores the latest result for each tried state–action pair:

$$
\operatorname{Model}(s,a)\leftarrow(r,s',d).
$$

A real step therefore performs three operations: a real Q update, replacement of that pair's model record, and $n$ model backups. A simulated step selects a stored pair, retrieves its outcome and computes a fresh target using the current Q table. The stored outcome may stay unchanged while its next-state value changes, allowing repeated backups to propagate new value. [Dyna-Q loop][book] [Fixed implementation comparison][code]

This exposes the last-observation model's limit. In a stochastic environment, the same action can produce multiple outcomes; retaining only the latest loses frequency information. An empirical distribution or sample model can replace it, but changes the model estimator. In a deterministic table, simulating a recorded transition can have the same update form as replaying it. The general Dyna architecture also permits learned models that generalize, so it cannot simply be equated with all experience replay.

<strong>Which pair is sampled is an explicit convention.</strong> Our program samples uniformly from observed states $\mathcal S_o$, then uniformly from that state's tried actions $\mathcal A_o(s)$. Thus:

$$
\Pr(s,a)=\frac{1}{|\mathcal S_o|}\frac{1}{|\mathcal A_o(s)|}.
$$

If two states have two stored actions and one stored action respectively, the three pair probabilities are $1/4,1/4,1/2$, not $1/3$ each. The working-draft algorithm box uses hierarchical sampling, while nearby prose also describes uniform sampling over all previously observed pairs. The fixed GitHub implementation uses the former. We explicitly choose it rather than treating these distributions as identical. [Working draft physical pages 215 and 220][book] [Model-sampling code][code]

First calculate a three-edge chain: states 0, 1, 2 lead to terminal 3, with rewards 0, 0, 1, initially zero Q, $\alpha=1$ and $\gamma=0.9$. Updating in real forward order changes only the final edge to 1. Now deliberately perform model backups in reverse order, edge 1 then edge 0:

$$
(Q_0,Q_1,Q_2):(0,0,0)\xrightarrow{\text{3 real backups}}(0,0,1)
\xrightarrow{\text{2 reverse model backups}}(0.81,0.9,1).
$$

This is a specified-order propagation calculation, not a claim that random Dyna completes it in every two planning steps. Sampling other edges changes the propagation route and required count. Q-learning convergence results require appropriate coverage, step sizes and other conditions; they do not provide unconditional guarantees for fixed step sizes, finite budgets or incorrect models. [Conditions for exact-model planning][book]

<h2 id="implementation">Fix real interactions, then increase computation</h2>

Our maze is five cells wide and four high. The upper-left start is $(0,0)$, the upper-right goal is $(4,0)$, and $(2,0)$, $(2,1)$, $(2,2)$ are walls. Actions are right, down, left and up, in that order. Hitting a wall or boundary leaves the agent in place. Reaching the goal requires going around the bottom, for a shortest route of 10 steps, independently checked by breadth-first search.

Each training run uses exactly 3,000 real actions, exploration rate 0.2, step size 0.5 and discount 0.95. We compare 0, 5, 20 planning steps per real step on seeds 0–7. Exploration and planning use separate random streams, so an extra model sample does not directly consume a later action's random draw. Value learning still changes action choices, so real trajectories need not remain identical after reward discovery.

Progress is recorded every 500 real steps. Evaluation uses a greedy policy with deterministic tie-breaking. A repeated state means failure because that fixed policy in a deterministic environment will keep cycling. Evaluation queries the environment only for diagnostics: it changes neither Q nor the model and is separate from the 3,000 training actions. Full output retains each seed's planning count, completions, truncations and final route.

{{PROGRAM}}

| Planning steps per real step | 0 | 5 | 20 |
|---|---:|---:|---:|
| Real training actions | 3,000 | 3,000 | 3,000 |
| Model backups | 0 | 15,000 | 60,000 |
| Completed episodes across eight seeds | 181, 82, 193, 158, 166, 175, 202, 166 | 228, 190, 218, 216, 222, 217, 231, 207 | 235, 194, 219, 218, 226, 213, 235, 210 |
| Final greedy route length | All 10 | All 10 | All 10 |

Planning completes more episodes in this fixed-budget task, but 20 steps do not beat 5 for every seed. Seed 5 completes 217 and 213 episodes respectively. Completed episodes measure training behavior; final greedy length is a separate evaluation. They should not be compressed into one “algorithm score.” We did not measure fair wall-clock performance, and 60,000 model backups are not free actions.

Real steps to the first goal are identical across the three settings: 86, 447, 63, 331, 143, 297, 96, 265. The program explains why: initial Q and all non-goal rewards are zero. Before the first reward, neither real nor model backups changes those zeros, and independent random streams preserve identical action draws. Planning uses discovered information effectively but does not help discover the first reward in this task.

Suppose the model stores $M$ pairs over $S_o$ states, with $A$ actions per state. The value table and model take $O(S_oA+M)$ space. An ideal indexed sampler needs $O(A)$ for a backup's maximum operation. For clarity, this teaching program converts dictionary keys into tuples on each planning step, adding $O(S_o+A)$ allocation and traversal cost. With $B$ real steps, this implementation therefore takes $O(BA+Bn(S_o+A))$ time. It should not be advertised as constant-time sampling independent of model size; larger models can maintain indexed arrays.

<h2 id="limitations">The wall opens, but the old model still collides</h2>

Suppose wall cell $(2,0)$ becomes a passage. The old model says moving right from $(1,0)$ stays in place; ordinary model backups keep retrieving that old result. A new real attempt must correct the record. Tests execute this environmental change and check the record before and after replacement, but do not train complete changing-maze curves. This is not an adaptation-speed experiment.

Dyna-Q+ adds a planning reward to actions that have not been tried in reality for a long time. The working draft uses:

$$
r_{\mathrm{planning}}=r+\kappa\sqrt{\tau},\qquad\kappa\ge0,
$$

Here $\tau$ is time since the pair's last <strong>real</strong> trial, not its simulated sampling count, and the bonus is not an environmental payout. The draft also permits untried actions in observed states to participate in planning, initially modeling them as zero-reward self-loops. Adding a bonus only to existing records is not the full Dyna-Q+ mechanism discussed here. [Changing tasks and footnote][book] [Real-feed clock and model initialization][code]

This exploration reward expresses a preference to recheck an action, not evidence that a new passage exists. It can encourage real visits that correct the model; an excessive parameter can spend many actions inspecting unhelpful places. Stochastic transitions, model-generalization errors and environmental change also call for model updates, limits on stale experience and independent evaluation, rather than only more planning.

<h2 id="exercises">Which information can be reused?</h2>

1. **Understanding:** Training uses 3,000 real actions and 5 planning steps after each action. Count direct Q updates, model Q updates and new real observations.

   <strong>Answer:</strong> There are 3,000 direct updates, 15,000 model updates and 3,000 new real transitions. Model updates reuse records rather than add real information. Total Q updates are 18,000.

2. **Calculation:** The three-edge chain has reached $(0,0,1)$. If edge 0 is backed up before edge 1, does it immediately reach $(0.81,0.9,1)$?

   <strong>Answer:</strong> No. The first backup sees edge 1 still valued at zero, so edge 0 stays zero. Only the second backup changes edge 1 to 0.9, giving $(0,0.9,1)$. Another edge 0 backup is needed for 0.81. Planning order matters under a finite budget.

3. **Boundary:** A bug sets goal Q to 99. The current transition genuinely terminates with reward 1. What should the target be? What if the reset merely comes from an external time cap?

   <strong>Answer:</strong> Genuine termination gives target 1 without reading goal Q. If only an external reset occurs while the underlying task continues, retain the bootstrap from the transition's actual next state. The reset start must not replace that next state.

4. **Transfer:** One state has two tried actions and another has one. How does hierarchical uniform sampling differ from uniform sampling over all three records, and what does this affect?

   <strong>Answer:</strong> Hierarchical probabilities are $1/4,1/4,1/2$; record-uniform probabilities are each $1/3$. The former gives more planning to the second state's only action, changing update allocation under a finite computation budget. Saying only “random sampling” omits a consequential implementation choice.

<h2 id="research">Read the model, sampling and clock interfaces</h2>

This article uses physical PDF pages 209–220 of Sutton and Barto's copyright 2014/2015 second-edition working draft, with the algorithm box on page 215 visually inspected. It supports the discussion of distribution/sample models, Dyna-Q, changing environments and Dyna-Q+. The file is not labeled as the final 2018 edition. The 1990 original paper's full text was unavailable in this research, so no priority claim is added from an unread source. [Working draft][book]

The reference project is Shangtong Zhang's textbook implementation at fixed commit `96bc203617a70eba6b7784a8f876aaf218b2c914` (2024-04-16). Reading covered `maze.py` lines 139–244 and 286–334, project identity and the MIT license, focusing on the last-observation model, hierarchical sampling and real-time counting. This is not an official textbook-author implementation. We neither ran nor copied upstream code, nor replicated its complete plots. [Fixed-version code][code]

Return to [model-based RL](/en/wiki/model-based-rl/) to separate model and solution errors. Compare [experience replay](/en/wiki/experience-replay/) by asking where data come from, then explore [Monte Carlo tree search](/en/catalogue/?q=mcts) for allocating planning near a current decision.
