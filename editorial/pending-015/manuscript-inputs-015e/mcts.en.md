<h2 id="intuition">Four stones: take one or two?</h2>

Four stones lie on a table. Two players alternate taking one or two, and whoever takes the last stone wins. This is our original teaching game. Taking two looks faster, but leaves the opponent an immediate win by taking two more. Taking one and leaving three instead guarantees that you can finish the game.

We can draw every branch for four stones. With hundreds of choices per move and dozens of moves ahead, exhaustive calculation becomes expensive. Monte Carlo tree search (MCTS) gradually builds a tree from a limited set of simulations. Tried branches retain their results; later simulations pursue promising choices while giving uncertain branches attention. UCT is one way to allocate simulations using upper-confidence-bound ideas, not the only form of MCTS. [UCT paper][uct]

First separate <strong>where the next simulation goes</strong> from <strong>what to play when the budget runs out</strong>. An exploration score may favor checking a branch with a lower mean. The final move need not keep paying to acquire information. Our program allocates simulations with UCT, then recommends the most visited action, breaking visit ties by mean value.

<h2 id="theory">Whose payoff does an average describe?</h2>

We consider finite, alternating-turn, perfect-information, two-player zero-sum games; the main implementation is deterministic subtraction. Wins, draws and losses can generally be encoded as 1, 0 and −1, though this particular game has no draws. Each edge stores total return $W(s,a)$ and visit count $N(s,a)$ from its decision-maker's perspective:

$$
Q(s,a)=\frac{W(s,a)}{N(s,a)},\qquad
N(s,a)\leftarrow N(s,a)+1,\qquad W(s,a)\leftarrow W(s,a)+G.
$$

Here $G$ is the simulation result through the edge, already converted to that player's perspective. $Q$ is a sample average, not a proven minimax value. An unvisited edge cannot be divided by zero. The program first chooses randomly among unexpanded legal actions and scores tried edges only after all actions have been tried.

Let $N(s)$ be the node's visits and $c\ge0$ an exploration coefficient. This article uses a common UCT form:

$$
a_{\mathrm{sim}}\in\operatorname*{arg\,max}_a
\left[Q(s,a)+c\sqrt{\frac{\log N(s)}{N(s,a)}}\right].
$$

The first term tracks observed results. The second decreases as that action is visited and increases as its parent is repeatedly visited. Its scale must match the value range; it is not a win probability. For means 0.6 and 0.3, counts 8 and 2, parent count 10 and $c=1$, scores are approximately 1.13649 and 1.37298. The lower-mean second edge is checked next. A score above 1 does not mean a probability above 100%.

The original UCT paper first explains UCB1 with independent, identically distributed bandit rewards, then specifically addresses drifting returns as lower tree policies change. Its conditional results include reward ranges, horizon scaling and error assumptions. Our example uses terminal values from −1 to 1 and a chosen $c=1.4$; the paper's constants cannot simply certify this finite budget. Neural leaf estimates are not error-free values under the original assumptions either. [Conditions on PDF pages 4–7][uct]

A simulation selects along the tree, adds a node at an unexpanded edge, and then follows random actions to termination from the new node. This final portion is a rollout. During backward updates, the players have opposite preferences. There are no intermediate rewards and discount is 1 in our game, so crossing an action that changes the player gives:

$$
G_{\mathrm{parent}}=-G_{\mathrm{child}}.
$$

At zero stones, the player who would move next has already lost, giving value −1. The parent player just took the final stone, so its backed-up value is +1. A general draw value of zero stays zero under a sign change, but the subtraction program contains no draw states. Intermediate rewards, discounting, more players or general-sum payoffs require more than blindly negating each level.

OpenSpiel stores return from the parent decision-maker's perspective and selects that player's component from a payoff vector during backup. Under our two-player zero-sum assumptions, this can express the same perspective as sign alternation, but the storage conventions must not be mixed. It also distinguishes chance nodes sampled from their actual probabilities from player decision nodes; an algorithm cannot choose the weather by maximization. [Perspectives and chance nodes in fixed code][code]

When the budget is exhausted, our recommendation is:

$$
a_{\mathrm{play}}\in\operatorname*{arg\,max}_a N(s_{\mathrm{root}},a).
$$

Tied counts are resolved by mean value, then the smaller action number. The original UCT text recommends maximum average return at the root; later practice often uses most visits. We choose the latter explicitly, without making it the universal definition of MCTS or retaining an exploration bonus in the final move.

Random rollout and optimal opposition are different. Consider another teaching tree with root branches A and B, after which the opponent chooses a terminal outcome. All payoffs below are from the root player's perspective:

$$
V(A)=\min\{1,-1\}=-1,\qquad V(B)=\min\{0,0\}=0.
$$

Pretending that the opponent helps gives scores 1 and 0 and incorrectly recommends A. A uniformly random opponent gives A mean zero, which still differs from its −1 value against optimal opposition. MCTS must improve internal choices as the tree grows. More rollouts under one fixed random policy do not automatically turn that policy's expectation into a minimax value.

<h2 id="implementation">More simulations do not make every move correct</h2>

The program below needs only Python 3.12 or later and the standard library. Each simulation adds at most one node. Nodes are distinguished by path; different paths reaching the same stone count are not merged. Tree actions, rollout actions and node counts are recorded separately. They are computations under known rules, not real-environment training observations.

The subtraction rules provide an independent evaluation answer through the count modulo 3. At zero stones, the next player has lost. From a nonmultiple of 3, a player can leave a multiple of 3; from a positive multiple, every legal action leaves a nonmultiple to the opponent. Consequently:

$$
V^*(n)=\begin{cases}-1,&n\equiv0\pmod3,\\+1,&\text{otherwise}.\end{cases}
$$

A separate exhaustive recursion checks this pattern, but search cannot call it. Tests replace that oracle with a function that raises an error and confirm that search still completes, preventing an answer from being smuggled into planning.

{{PROGRAM}}

The experiment covers 1–12 stones, three budgets and eight random seeds: 288 searches. Each recommended action is evaluated against optimal opposition. A state that is already a forced loss is not scored as a mistake merely because it cannot be won; all its legal actions are equally optimal.

| Simulations per search | Wrong-state counts across eight seeds, each tested on 12 states |
|---|---|
| 8 | 2, 1, 1, 1, 1, 2, 0, 4 |
| 32 | 1, 1, 1, 1, 1, 0, 1, 1 |
| 128 | 1, 0, 0, 0, 0, 0, 0, 0 |

At 128 simulations, seed 0 still chooses wrongly with 11 stones remaining. More computation improves this aggregate without turning every small search into a proof procedure. Seed 6 gets every state right at budget 8 but makes one mistake at budget 32, directly refuting per-seed monotonic improvement. Retaining seeds makes results reproducible, not universally representative.

In this example, tree plus rollout actions per simulation cannot exceed the initial stone count $n$, since every action removes at least one. That part of $B$ simulations takes $O(Bn)$ time. At most one node is added per simulation, giving $O(B)$ tree space, excluding storage of the full experiment output. General games add legal-action generation, state cloning and leaf evaluation. Neural inference can cost much more than tree statistics; equal simulation counts need not mean equal runtime.

<h2 id="limitations">An unseen danger does not appear in the mean by itself</h2>

A losing move may be exposed only by one narrow opponent response. Finite rollouts can miss it and leave an optimistic mean. Zero priors, insufficient exploration, poor leaf evaluation or a representation missing relevant information can also leave branches inadequately checked. More search does not automatically fix an incorrect environment model.

Repeated positions and cycles need explicit handling. Original UCT definitions include state and depth. In a finite-horizon task, the same position with a different remaining horizon can have a different value. Our game always ends; the program has no transposition table, cycle detector, subtree proof mechanism or parallel virtual loss. OpenSpiel has an additional solver path, which our program does not acquire just by consulting its search interface. [Implementation scope][code]

Neural-guided search is also more than renaming UCT's bonus. [AlphaZero](/en/wiki/alphazero/) uses policy priors and a value network for PUCT and learning targets. [MuZero](/en/wiki/muzero/) additionally replaces internal dynamics with a learned latent model. Priors, value perspective, reward indexing and training need their own checks.

<h2 id="exercises">Exploring a branch or choosing a move?</h2>

1. **Understanding:** UCT selects the second edge in the example with means 0.6 and 0.3 and counts 8 and 2. If search stops now, which edge does our final rule recommend?

   <strong>Answer:</strong> The first, because 8 visits exceed 2. UCT allocates the next simulation; final recommendation uses visit counts. The decisions serve different purposes.

2. **Calculation:** Taking the last stone reaches a zero-stone node valued at −1. Why is the parent edge not recorded as a loss? What happens with a draw value of zero?

   <strong>Answer:</strong> The −1 belongs to the opponent who would move next, so converting to the parent's perspective gives +1. A general zero-sum draw remains zero after negation. This explains the convention without claiming our subtraction game has draws.

3. **Counterexample:** After A, the opponent can choose root-player payoffs +1 or −1; B always gives zero. Uniform rollouts give A mean zero. Does this make A as safe as B?

   <strong>Answer:</strong> No. The average describes a random opponent. An optimal opponent makes A worth −1 while B stays zero. Adversarial evaluation must account for the opponent's choice rather than a fixed uniform response.

4. **Transfer:** You add a per-turn cost and a maximum turn count to a board game. Can you keep “just negate every level” and merge statistics solely by position?

   <strong>Answer:</strong> Not directly. Define whose reward is paid, whether it is discounted, and how true termination differs from an external limit. Different remaining horizons may require separate statistics. Our program implements only a terminating small zero-sum game without intermediate rewards.

<h2 id="research">Separate the paper, the implementation and your experiment</h2>

Kocsis and Szepesvári introduced UCT in *Bandit Based Monte-Carlo Planning* (ECML 2006). We read author-PDF pages 2–7 and first-page identity/abstract, visually inspecting page 5. The discussion of drifting returns, horizon conditions and root recommendation comes from that scope. Many proofs are omitted in the paper; we do not label those omissions independently verified or claim to reproduce the later experiments. [Author paper][uct]

OpenSpiel is pinned to commit `48401890ee9857e611678302371378175a8e4c6b` (2026-08-31), with `mcts.py` lines 87–165 and 313–471 read. The actual UCT/PUCT functions are more precise than nearby brief docstrings, so the comparison follows those functions. Upstream code was neither executed nor copied. Our subtraction program and numerical experiments are original, and all eight seeds are retained; the reference project's maturity does not replace validation of our code. [Fixed implementation][code]
