<h2 id="intuition">A route is only as useful as its map</h2>

Consider a teaching delivery robot. It can take a slow route or try a faster passage that sometimes sends it back to its current position. Direct value learning repeatedly tries actions and adjusts choices from returns. Model-based reinforcement learning also asks: where might this action lead, how likely is each result, and what reward will it produce? Those predictions allow route calculations before the robot moves.

Here a model means a predictor of environmental outcomes, not any machine-learning model. A neural network that outputs actions is a policy; one that outputs action values is a value function. Neither automatically becomes an environment model by using a neural network. An environment model can be a transition-probability table or a program that samples a next state and reward. [Distribution and sample models][book]

Separate two jobs: learning a model that approximates the environment, and using it to seek a high-return policy. With exact rules already supplied, the second job is planning without first learning the rules. With estimated rules, even exact planning can solve the wrong problem exactly. We calculate that distinction with finite tables here; the Dyna article puts learning and planning into one online loop.

<h2 id="theory">Separate three kinds of error</h2>

Use a Markov decision process with finite states and actions. Write the state as $s$, the action as $a$ and the next state as $s'$. Rewards are bounded and the discount satisfies $0\le\gamma<1$. For an expected discounted-return objective, define:

$$
P(s'\mid s,a)=\Pr(S_{t+1}=s'\mid S_t=s,A_t=a),\qquad
r(s,a)=\mathbb E[R_{t+1}\mid S_t=s,A_t=a].
$$

For this expectation objective, the transition distribution and conditional mean reward suffice for Bellman backups. Generating complete random-return trajectories, studying risk or retaining reward–next-state dependence requires the corresponding joint distribution; a reward mean cannot answer every question. A distribution model permits summation over next states, whereas a sample model generates one possible outcome. Their computational costs and estimator variances differ. [What a model supplies][book]

Suppose $N(s,a)>0$ real transitions have been collected, with $N(s,a,s')$ reaching $s'$. An empirical model is:

$$
\widehat P(s'\mid s,a)=\frac{N(s,a,s')}{N(s,a)},\qquad
\widehat r(s,a)=\frac{1}{N(s,a)}\sum_{i:(s_i,a_i)=(s,a)}r_i.
$$

A zero denominator means unknown, not “this action has zero reward and zero risk.” The program deliberately queries every nonterminal state–action pair, rather than silently filling uncovered actions. Access that samples a specified state and action is called a generative query. A real robot generally collects data along its own trajectory and cannot jump freely to any state.

Given the empirical model, value iteration uses the following operator. A terminal state is represented as a zero-reward absorbing state, so its value is zero:

$$
(\widehat T V)(s)=\max_a\left[\widehat r(s,a)+\gamma\sum_{s'}\widehat P(s'\mid s,a)V(s')\right].
$$

Each iteration scores all actions and takes the maximum. A probability-weighted average cannot expand the maximum absolute difference between two inputs, nor can the maximum operation. The operator therefore shrinks that distance by at least a factor $\gamma$ and has a unique fixed point $\widehat V^*$. Let the residual $\rho=\|\widehat T V-V\|_\infty$ measure how far the table lies from its own backup. The triangle inequality gives:

$$
\|V-\widehat V^*\|_\infty\le\rho+\gamma\|V-\widehat V^*\|_\infty,
\qquad \|V-\widehat V^*\|_\infty\le\frac{\rho}{1-\gamma}.
$$

This controls <strong>numerical solution error for the empirical model</strong>. It does not establish that the model is correct or that the real policy is optimal. The program divides the residual by $1-\gamma$ to bound value error; two nearly identical iterates are not treated as validation against reality.

What about model error itself? Fix the same policy $\pi$ and use superscripts for rewards and transition matrices averaged over its actions. Subtract the two Bellman equations, keeping the value difference in a model-transition term on the right:

$$
\widehat V^\pi-V^\pi=(\widehat r^\pi-r^\pi)
 +\gamma(\widehat P^\pi-P^\pi)V^\pi
 +\gamma\widehat P^\pi(\widehat V^\pi-V^\pi).
$$

Suppose reward means differ by at most $\varepsilon_r$, transition distributions at every state–action pair have L1 distance at most $\varepsilon_P$, and absolute real rewards are bounded by $R_{\max}$. A geometric series gives $\|V^\pi\|_\infty\le R_{\max}/(1-\gamma)$. Taking maximum norms term by term and moving the final term to the left yields this article's independently derived finite-model bound:

$$
\|\widehat V^\pi-V^\pi\|_\infty
\le\frac{\varepsilon_r}{1-\gamma}
 +\frac{\gamma\varepsilon_P R_{\max}}{(1-\gamma)^2}.
$$

This uses L1 distance; a total-variation formulation needs a corresponding change of constants. It compares the same policy in two models and should not simply be renamed the learned policy's optimality gap. A finite validation set's average prediction loss also does not automatically supply these uniform bounds over all state–action pairs.

A tractable counterexample gives one point per step. The real system survives with probability 0.99; the model predicts permanent survival. Rewards are zero after exit. With discount 0.99 and the current reward delivered before the survival outcome:

$$
V=\frac{1}{1-0.99\times0.99}=\frac{10000}{199}\approx50.2513,
\qquad\widehat V=\frac{1}{1-0.99}=100.
$$

Transition L1 error is only 0.02, yet the value gap is approximately 49.7487. The generic bound above is 198: it covers the gap but is loose. This illustrates repeated use of an error when discount is near 1, not a claim that every one-step error grows at this worst-case rate.

<h2 id="implementation">Score the policy in its model and in reality</h2>

The following original three-state, two-action example needs only Python 3.12 or later and the standard library. State 2 is terminal. In state 0, action 0 pays 0.05 and reaches state 1 with probability 0.15, otherwise staying put; action 1 costs 0.02 but reaches state 1 with probability 0.9. In state 1, action 0 pays 0.7 and stays with probability 0.2; action 1 pays 1 and terminates. Each reward in this example is deterministic; only the next state is random.

The discount is 0.9. The exact optimal policy selects action 1 in both nonterminal states. State 1 has value 1; state 0 satisfies $V_0=-0.02+0.9(0.1V_0+0.9)$, giving $V_0=79/91\approx0.868132$. This calculation is independent of value iteration and can check the program.

Learning queries each of four nonterminal state–action pairs $N$ times, totaling $4N$ real queries. Planning receives only the empirical model. After policy selection, a two-variable linear solve in the real environment computes its actual value. That real-model evaluation is a teaching diagnostic; a deployed system would generally need separate real evaluation. Feeding these rules into training would invalidate a claim that the real dynamics were unavailable.

{{PROGRAM}}

All results for seeds 0–7 are retained. Four seeds select a wrong policy at $N=2$, two at $N=10$, and all eight select this task's optimal policy at $N=100$. Mean absolute differences between predicted start value and that policy's real value are approximately 0.180929, 0.060703 and 0.004156. Tiny negative regret entries in the complete output come from numerical stopping error, around $10^{-12}$; they do not mean a policy beat the real optimum.

These results use 8, 40 and 400 generative queries, not that many complete episodes. More samples did not produce monotonic improvement for every seed, and success on eight seeds is not a universal sample-size guarantee. Planning iterations are recorded separately because fewer real samples need not mean less computation time.

For a general dense table with $S$ states and $A$ actions per state, storing transitions costs $O(S^2A)$ space. One full expectation-backup sweep costs $O(S^2A)$ operations, or $O(KS^2A)$ for $K$ sweeps. Sparse transitions can visit only nonzero entries. This program's sampler scans up to $S$ outcomes; with $N$ samples per pair, sampling computation is $O(NS^2A)$ while real query count remains $NSA$. Those are different units.

<h2 id="limitations">A model can mistake its blind spots for opportunities</h2>

Consider a second, two-action counterexample. Real rewards are 0.5 and 0, but the data contain only action 0. A model correctly predicts its 0.5 reward while assigning an optimistic prediction of 1 to unseen action 1. Observed mean squared error is zero, yet planning chooses the action whose real reward is zero. That optimistic value is an explicit assumption here, not a data-supported estimate. Policy optimization seeks the places the model rates highest, which can lie far from the data.

MBPO studies model error and policy-distribution change, using short model branches from real replay states to limit long prediction chains. The task horizon can be long while model branches stay short. Restarting prediction from a recorded real state does not require terminating the task early. The method uses probabilistic model ensembles and SAC learning from generated experience; our table program does not implement MBPO. [Model use and short branches][mbpo]

Agreement among ensemble members is not proof of reliable prediction: they may share a bias. The paper's conditional return bounds depend on particular error quantities and assumptions. An ordinary validation loss cannot simply replace those quantities to promise improvement from neural model training. [Theoretical and practical conditions][mbpo]

Model scope matters too. If observations are not Markov states, prediction may need history or latent state. When the environment changes, old data may describe passages that no longer exist. Before choosing a method, compare a value-learning baseline using only real data. Ask whether the model covers the regions the policy will visit and whether saved interactions justify fitting and planning costs.

<h2 id="exercises">Predict before checking the answer</h2>

1. **Understanding:** The empirical-model residual is $10^{-5}$ and discount is 0.9. What error bound follows? Does it establish the same accuracy in reality?

   <strong>Answer:</strong> Optimal-value error for that empirical model is at most $10^{-4}$. This controls numerical solution error only. An incorrect model can still give incorrect real values or a suboptimal real policy.

2. **Calculation:** Change the survival example's discount to 0.5, keeping everything else fixed. What are the real and model values?

   <strong>Answer:</strong> Real value is $1/(1-0.5\times0.99)=200/101\approx1.980198$ and model value is 2, a gap of $2/101\approx0.019802$. Giving the future less weight makes the same transition bias much less consequential in this example.

3. **Counterexample:** Why does the two-action example select wrongly despite zero observed error? Can additional simulation supply the missing information?

   <strong>Answer:</strong> Error is measured only on the observed action, leaving the optimistic unseen-action prediction untested. More simulation reuses that assumption. Real coverage, justified constraints or evaluation of unknown regions is needed; repeated generation is not a new observation.

4. **Transfer:** A table task queries each pair 10 times before selecting a policy. Your online robot cannot start from arbitrary states. Can you directly claim it needs only 40 real actions?

   <strong>Answer:</strong> No. Forty counts samples for four state–action pairs under a generative-query interface. Online access also costs state-reaching actions, exploration and possible resets, with uneven coverage. Redesign and evaluate under a real-trajectory budget.

<h2 id="research">From planning models to learned models</h2>

Sutton and Barto's second-edition working draft distinguishes distribution models, sample models and planning through model-generated experience. The version actually read here is the copyright 2014/2015 draft, physical PDF pages 209–220, not the final 2018 edition. Reading scope and version are retained together. [Textbook working draft][book]

Janner and colleagues' MBPO paper (NeurIPS 2019) advances the question of how long a model should be used. This article draws on conference PDF pages 2–6 and the identity/abstract portion of page 1, with pages 4 and 6 visually inspected. It does not claim a full appendix-proof audit or control-benchmark replication. The finite table, error derivation and counterexamples above are original teaching calculations. [MBPO paper][mbpo]

Continue to [Dyna](/en/wiki/dyna/) for a real transition serving both model and value learning. [World models](/en/catalogue/?q=world-models) and [MuZero](/en/catalogue/?q=muzero) extend the questions about prediction targets, representations and planning interfaces.
