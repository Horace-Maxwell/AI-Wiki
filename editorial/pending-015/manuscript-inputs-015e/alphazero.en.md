<h2 id="intuition">Keep something learned after search ends</h2>

Continue the game of taking one or two stones, with the last mover winning. Ordinary MCTS can spend many simulations choosing a move, but starting a new tree does not necessarily preserve those calculations as reusable judgment. AlphaZero adds a learning loop: a network advises search, search spends computation checking and revising that advice, and the resulting move distribution and eventual outcome train the network. [Network–search loop][paper]

A later similar position can then receive a better prior for allocating simulations and a better value estimate for leaves. “Better” is the intended learning outcome, not a theorem that each finite search strictly improves the policy. Limited search, network error and changing self-play distributions can cause stagnation or regression.

We implement a complete small loop: known subtraction rules, neural policy and value heads, PUCT, root noise, self-play, replay and gradient updates. It uses NumPy and 259 parameters, not the paper's board-game residual network or match system. The principle and the original experimental scale remain separate.

<h2 id="theory">Rules expand branches; the network predicts</h2>

AlphaZero receives game rules, including legal moves, transitions, termination and scoring, along with input and action encodings. It does not learn chess by being denied how pieces move. Rules let search expand branches accurately. A network receives position $s$ and outputs action prior $p$ and value $v$:

$$
(p,v)=f_\theta(s),\qquad v\approx\mathbb E[z\mid s],\qquad z\in\{-1,0,1\}.
$$

We define $z$ as the terminal outcome for the current player. Value is expected outcome, not generally win probability: with draws, $v=P(\mathrm{win})-P(\mathrm{loss})$. The AlphaZero paper uses expected outcome to distinguish this setting from a binary win/loss description and explicitly discusses supplied rule knowledge. [Outcome target and rule knowledge][paper]

The policy head produces logits $u_a$, normalized over legal actions $\mathcal A(s)$:

$$
p(a\mid s)=\begin{cases}
\dfrac{e^{u_a}}{\sum_{b\in\mathcal A(s)}e^{u_b}},&a\in\mathcal A(s),\\
0,&a\notin\mathcal A(s).
\end{cases}
$$

Masking illegal actions requires renormalization. With one stone left, taking two must have probability zero. Computation first subtracts the largest legal logit to avoid exponentiating large numbers; the program also floors extremely small exponentials. Gradient checks cover the ordinary finite parameter range used here, not every nondifferentiable saturation boundary introduced by clipping.

Search keeps MCTS visits and means but uses policy priors to allocate exploration. Our teaching score is:

$$
a_{\mathrm{sim}}\in\operatorname*{arg\,max}_a
\left[Q(s,a)+c\,p(a\mid s)\frac{\sqrt{N(s)+1}}{1+N(s,a)}\right].
$$

This is a PUCT form, not UCT's $\sqrt{\log N/n}$. A larger prior receives more early attention; a prior is not an observed return. We fix $c=1.5$ and use $N+1$ for root startup. The original paper uses a slowly varying coefficient and its own visit convention. Substituting constants does not constitute a literal reproduction. [Paper PUCT][paper] [Implementation choices][code]

At a new leaf, the network supplies value and outgoing priors instead of requiring a random rollout to termination. True terminal states use outcomes supplied by the rules. In a two-player zero-sum convention, backup must still convert values to each edge decision-maker's perspective: near +1 means good for that player.

Training must also try alternative moves. Our program mixes Dirichlet noise once at the root, where $\eta$ is a random probability vector over legal actions:

$$
p_{\mathrm{root}}'=(1-\varepsilon)p_{\mathrm{root}}+\varepsilon\eta,
\qquad \eta\sim\operatorname{Dirichlet}(\alpha\mathbf1).
$$

Here $\varepsilon=0.25$ and $\alpha=0.3$. This changes search priors, not network weights or environmental rewards. Evaluation removes root noise; fixed randomness may still resolve tied search scores. The paper scales noise parameters with typical legal-move counts. A parameter chosen for one board game is not universally optimal. [Training and evaluation configuration][paper]

Search counts become another distribution:

$$
\pi_\tau(a\mid s)=\frac{N(s,a)^{1/\tau}}{\sum_bN(s,b)^{1/\tau}},\qquad\tau>0.
$$

Temperature $\tau$ controls concentration when sampling from visit counts. It differs from root noise and the PUCT coefficient. Counts 30 and 10 yield 0.75 and 0.25 at temperature 1, or 0.9 and 0.1 at temperature 0.5. The zero-temperature limit concentrates on most-visited actions; code can implement an explicit greedy rule rather than divide by zero. Our training uses temperature 1 throughout, while evaluation selects the most visited move.

After a game, the target for state $s_t$ must belong to its current player. Let $R_i$ be player $i$'s terminal payoff. In a two-player zero-sum game with alternating turns:

$$
z_t=R_{\operatorname{player}(s_t)},\qquad z_{t+1}=-z_t
.
$$

In our subtraction game, the last decision state receives +1 and earlier targets alternate signs. Giving both players' states the winner's same +1 is wrong. Another valid convention predicts the first player's outcome throughout, then converts it into a player-payoff vector. The fixed OpenSpiel code follows that direction. Our current-player convention must not copy only half of its conversion. [Fixed targets and evaluator][code]

A training sample stores state, search distribution and outcome target. The network minimizes:

$$
\ell(\theta)=(v_\theta(s)-z)^2
 -\sum_a\pi(a\mid s)\log p_\theta(a\mid s)
 +\lambda\|\theta\|_2^2.
$$

The search distribution is fixed during this update; gradients do not run through the entire search tree to differentiate visit counts. Replay targets generally come from earlier networks. Training changes later searches, so both targets and data distributions evolve. This approximate loop is not the monotonic-improvement guarantee of exact policy iteration in a finite MDP.

For the data losses, derivatives with respect to legal logits and value are:

$$
\frac{\partial\ell_{\mathrm{policy}}}{\partial u_a}=p_a-\pi_a,
\qquad \frac{\partial\ell_{\mathrm{value}}}{\partial v}=2(v-z),
\qquad \frac{\partial\ell_{\mathrm{value}}}{\partial \xi_v}=2(v-z)(1-v^2).
$$

The last expression includes the chain derivative of $v=\tanh(\xi_v)$; $\xi_v$ is the value head’s scalar preactivation. With predicted probability 0.5 and target 0.75, the first logit's derivative is −0.25, so gradient descent increases it. The shared hidden layer receives both policy and value gradients; parameter regularization separately contributes $2\lambda\theta$.

<h2 id="implementation">Turn a game into training samples</h2>

The program requires Python 3.12 or later and NumPy; we ran Python 3.12.4 with NumPy 1.26.4. The state is a remaining-stone count. A learned 16-dimensional embedding passes through tanh into policy and value heads. Including a placeholder zero-stone embedding gives 259 parameters. Rules handle terminal positions instead of asking the network to guess the winner.

Each seed trains for 60 iterations with four games per iteration, starting uniformly from 1–12 stones. Every move runs 24 simulations; its visit distribution selects the action and supplies the policy target. Completed games receive backward-filled current-player outcomes and enter a replay buffer capped at 2,048 states. Each iteration performs eight updates from batches of 32, with learning rate 0.08 and L2 coefficient $10^{-4}$. Data, search and batch sampling have separate random streams. Evaluation changes neither weights nor training random streams.

{{PROGRAM}}

Full validation retains seeds 0–7; the article program prints seed 0 by default. Before training, direct-policy wrong-state counts across the 12 test states are 4, 4, 5, 5, 4, 4, 4, 4; adding 24 simulations changes them to 2, 2, 2, 0, 2, 2, 2, 1. After training, both raw and searched policies make no wrong choices for all eight seeds. A forced-loss multiple of 3 is not counted as wrong just because it cannot be won: all actions have the same optimal outcome.

Every seed plays 240 games, but real move counts differ: 1,070, 1,041, 1,003, 1,050, 1,038, 1,014, 1,016 and 1,085. Training simulations equal each count times 24; all runs have 480 gradient updates. These results concern a tiny known-rule task, training coverage of these counts and independent modulo-3 evaluation. They establish neither arbitrary-size subtraction play nor the paper's board-game strength.

Analytical gradients for all 259 parameters were checked by finite differences. Legal masks, terminal signs, visit budgets, root noise leaving model weights unchanged, evaluation leaving training state unchanged and all eight seeds were also checked. The program lacks parallel self-play, convolutional residual blocks, batched leaf inference, transposition tables and chess rules. It cannot be compared directly with the paper's hardware or match scores.

With $T$ real moves per game, $B$ simulations per search and at most one new leaf per simulation, neural evaluations grow roughly with $TB$, plus internal tree-selection work. Learning costs depend on update count, batch size and model parameters. Replay turns expensive searches into reusable targets, without making target generation free.

<h2 id="limitations">Self-play can share a mistake</h2>

Having both sides generated by the current system does not ensure that every weakness is found. Policy priors can discourage checking some actions, leaf-value errors can be reused by search, and old replay can differ from new-policy positions. A search distribution is a finite computation's output, not an automatically correct teacher label.

When the paper discusses MCTS averaging potentially canceling some network errors, the authors frame it as speculation. It is not a theorem that averaging is always safer than minimax: errors in the same direction can survive together. [Qualified methodological discussion][paper]

Evaluation needs specified rules, starting positions, opponent versions, thinking budgets and randomness. Training uses root noise and self-play sampling; evaluation removes noise and selects most-visited actions. Combining them into an unexplained win rate obscures the comparison. Fixed OpenSpiel documentation also identifies the project as an illustrative reimplementation, not code used for the original paper's matches. Mature projects can still have documentation that lags their current implementation. [Project scope][code]

<h2 id="exercises">Three different distributions</h2>

1. **Understanding:** The network prior is 0.5, 0.5 and search counts are 30, 10. At temperature 1, what target does the policy head receive? Is it the prior?

   <strong>Answer:</strong> The target is 0.75, 0.25. Visits after search differ from its input prior. The target stays fixed during the gradient update; visit counts are not differentiated.

2. **Calculation:** Win, draw and loss probabilities are 0.4, 0.4 and 0.2. What is expected outcome? Can it be converted into a 0.6 win probability?

   <strong>Answer:</strong> Expected outcome is $0.4-0.2=0.2$, while win probability remains 0.4. The conversion $(v+1)/2$ equals win probability only under a binary win/loss convention without draws.

3. **Boundary:** One stone remains and both logits are zero. You obtain 0.5, 0.5 over both actions, delete the illegal action and do not renormalize. What breaks?

   <strong>Answer:</strong> Remaining probability sums to only 0.5 and is no longer an action distribution. The sole legal move needs probability 1; illegal moves must receive neither policy targets nor sampling probability.

4. **Transfer:** Your network predicts the first player's outcome, but search treats every evaluation as the current player's value and negates each level. How should this be repaired?

   <strong>Answer:</strong> Choose one consistent convention. Keep first-player values and select the correct player's payoff during selection/backup, or convert both targets and predictions to current-player values. Do not omit or duplicate the sign conversion.

<h2 id="research">AlphaZero and AlphaGo Zero differ beyond their names</h2>

We use UCL's accepted 2018 AlphaZero manuscript, reading PDF pages 2, 3 and 16–19 plus first-page identity/abstract, and visually inspecting page 17. The paper discusses expected outcomes with draws, dropping Go rotation/reflection augmentation and search transformations, and continually updating one network rather than the earlier promotion scheme. It still receives rules, legal moves and representation structure. Learning from self-play does not eliminate task interfaces or design choices. We did not reproduce matches or audit every experimental table. [Accepted manuscript][paper]

Implementation comparisons use OpenSpiel commit `48401890ee9857e611678302371378175a8e4c6b`. Reading covers specified self-play-loop sections, all 80 evaluator lines, all 91 subdirectory README lines and the first 87 old documentation lines. Old TF1 documentation is kept separate from current JAX/Flax code; its installation description is not our runtime. Our program is original, without upstream execution or copying. [Fixed implementation][code]

Revisit [MCTS](/en/wiki/mcts/) for simulation allocation and player perspectives. Continue to [MuZero](/en/wiki/muzero/) to ask what model should be learned when search cannot call exact real transition rules.
