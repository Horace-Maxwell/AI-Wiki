<h2 id="intuition">The same route can have different reasons</h2>

Someone takes a longer route through a park every day. Do they like shade, dislike crowds, or simply not know the shortcut? The route supplies behavioral evidence, not a reward function. <strong>Inverse reinforcement learning</strong> (IRL) models the environment and decision maker, then seeks rewards that explain observed behavior. Planning or reinforcement learning can produce a policy from an inferred reward.

Ordinary RL takes rewards as given and asks how to act. IRL takes behavior as given and asks which rewards are compatible with it. Behavior cloning can imitate actions directly without inferring rewards. The extra reward model in IRL may support reusing preferences, but it adds assumptions about dynamics, features and decisions. [The problem and its ambiguities][ng]

Our explicitly fictional example has a two-step route graph. Each segment has shade score, crowding score and step count as features. The four route totals are (0,0,2), (0,1,2), (1,1,2) and (2,0,2). A demonstrator prefers shade and avoids crowds but chooses stochastically. The program learns the first two weights from 128 demonstrations, then encounters a map with one segment's features changed.

Before asking whether the recovered reward is exactly correct, notice that every route has two steps. Adding the same reward constant at each step adds the same total score to all four routes, leaving their probabilities unchanged. No amount of data from these equal-length routes can identify that constant.

<h2 id="theory">Behavior constrains rewards without specifying them uniquely</h2>

Start with an idealized setting: finite states, known transitions, a completely observed deterministic expert policy, state-only rewards and discount strictly between zero and one. Let Pπ be the policy's transition matrix and Pa the matrix for any alternative action. Optimality requires the expert action to be no worse than deviating once and following the expert thereafter. The Bellman equation gives: [Equation 4 for finite MDPs][ng]

$$
V^\pi=(I-\gamma P_\pi)^{-1}R,
\qquad (P_\pi-P_a)(I-\gamma P_\pi)^{-1}R\succeq0
\quad \text{for every }a,\quad 0<\gamma<1.
$$

The actions have the same immediate state reward, which cancels; the positive discount also divides out. These are linear inequalities in R. Zero rewards satisfy them for every policy, and constant rewards create ambiguity too. Finite demonstrations, stochastic experts, action-dependent rewards or unknown transitions require changes to this formulation. Our main program instead models stochastic choice over finite deterministic routes; it does not solve this linear program.

A <strong>maximum-entropy route model</strong> matches expected demonstration features while adding as little further preference as possible. Let F sum features along a route. The constraints require probabilities to sum to one and expected features to match specified values. Differentiating entropy with Lagrange multipliers gives log probability equal to a linear feature score plus a constant. Normalization yields: [The deterministic-path model][maxent]

$$
F(\tau)=\sum_{t=0}^{H-1}f(s_t,a_t),\quad
p_\theta(\tau)=\frac{\exp(\theta^\top F(\tau))}{Z(\theta)},\quad
Z(\theta)=\sum_{\tau\in\mathcal T}\exp(\theta^\top F(\tau)).
$$

The initial state is fixed, the candidate set contains all legal finite deterministic paths, and temperature is fixed at one. This is not scoring demonstrations and normalizing only over observed routes: legal unobserved routes also belong in Z. A finite candidate set makes Z finite; our example has no convergence problem involving infinitely many looping paths.

Write the empirical mean feature vector as F with a bar. Maximizing demonstration likelihood is equivalent to minimizing the following objective. The program adds L2 regularization on the first two coordinates; the constant third weight is fixed at zero.

$$
\mathcal L(\theta)=\log Z(\theta)-\theta^\top\bar F+
\frac\lambda2\theta^\top M\theta,
\qquad M=\operatorname{diag}(1,1,0).
$$

Differentiating log Z gives model-expected features. Differentiating again gives their covariance, supplying both the optimization direction and a convexity check:

$$
\nabla\mathcal L=\mathbb E_{p_\theta}[F]-\bar F+\lambda M\theta,
\qquad \nabla^2\mathcal L=\operatorname{Cov}_{p_\theta}(F)+\lambda M\succeq0.
$$

Covariance is positive semidefinite, so negative log-likelihood is convex and log-likelihood is concave. Page 3 of the author's corrected copy uses “convex” after defining a maximized L; we follow the signs derived above rather than copying that wording. Without regularization, a finite interior optimum matches model and empirical moments. With regularization they differ by λMθ, so exact feature matching is no longer the right claim. [Original gradient and version scope][maxent]

Distinguish two ambiguities. At fixed length, adding a constant leaves probabilities unchanged. If temperature is also unknown, only the ratio between score and temperature determines preferences. If only optimal actions are known, without selection frequencies, positive reward scaling also preserves action rankings.

$$
F_k(\tau)=H\ \forall\tau\Rightarrow p_{\theta+c e_k}(\tau)=p_\theta(\tau),
\qquad
\frac{\exp((c\theta)^\top F/(c\alpha))}{\sum_{\tau'}\exp((c\theta)^\top F(\tau')/(c\alpha))}
=p_{\theta,\alpha}(\tau),\quad c>0.
$$

When temperature is fixed at one, scaling θ alone generally sharpens the distribution rather than preserving all choice probabilities. Regularization or fixing a constant selects a representative; it does not reveal an additional true motive.

Route enumeration is easy to verify, but the number of paths can grow exponentially with the horizon. In a deterministic acyclic graph, work backward from the terminal state to accumulate weights of possible continuations. Let V be their log total and rθ the edge reward; the terminal has no extra action:

$$
V(\mathrm{terminal})=0,\quad
Q(s,a)=r_\theta(s,a)+V(T(s,a)),\quad
V(s)=\log\sum_a\exp Q(s,a),\quad
\pi(a\mid s)=\exp(Q(s,a)-V(s)).
$$

Products of these local action probabilities equal global path probabilities. Applying softmax only to immediate rewards would omit future alternatives. With stochastic dynamics, one must also avoid treating uncontrollable lucky outcomes as selectable behavior. Finite-horizon maximum <strong>causal</strong> entropy control at temperature one uses the expected future soft value:

$$
Q_t(s,a)=r_\theta(s,a)+\mathbb E_{s'\sim P(\cdot\mid s,a)}[V_{t+1}(s')],
\quad V_t(s)=\log\sum_a e^{Q_t(s,a)},\quad V_H=0.
$$

Expected V and log expected exp(V) generally differ. Suppose there is just one action and the environment awards either zero or two with equal probability. The controller cannot change those one-half probabilities. Reweighting outcomes by exponentiated reward would assign the good outcome probability about 0.880797, creating nonexistent control. The 2008 author copy adds an approximation assumption for stochastic paths, and the causal-entropy implementation has separate horizon conventions; they are not interchangeable. [Stochastic-path assumptions][maxent], [fixed causal-entropy implementation][code]

Rewards can also have dynamics-dependent equivalences. Adding a potential difference makes the discounted sum telescope:

$$
r'_t=r_t+\gamma\Phi(s_{t+1})-\Phi(s_t),\qquad
\sum_{t=0}^{H-1}\gamma^t r'_t=
\sum_{t=0}^{H-1}\gamma^t r_t-\Phi(s_0)+\gamma^H\Phi(s_H).
$$

With a fixed start and zero terminal potential, every policy return shifts by the same amount, preserving rankings. The terminal condition matters; variable-length tasks and unequal terminal potentials need a fresh analysis. This is an independently checked arithmetic counterexample here; the main fit still uses fixed, undiscounted two-step routes.

<h2 id="implementation">Learn four routes, then change one edge</h2>

The program uses only the Python standard library. Demonstrator weights (0.7,−0.5,0) are used for data generation and evaluation only; the fitting function cannot access them. Training uses 128 demonstrations. Another 512, generated from an independent random stream, are held out solely for evaluation. Training fixes 800 gradient steps, learning rate 0.15 and L2 coefficient 0.01, without using held-out results to select a budget or seed.

{{PROGRAM}}

The program enumerates four paths for the partition function and separately checks route probabilities with backward recursion. Each gradient calculation rescans N demonstrations and M candidate paths: K steps with d-dimensional features cost O(K(N+M)d). It does not optimize this by caching empirical moments. `soft_plan` also calls complete path enumeration to validate its input, so the whole function cannot claim linear graph-traversal cost. Its backward recursion reuses subproblems; a large-graph implementation should validate without enumerating paths.

At seed 0, demonstration counts are 13, 6, 20 and 89. Learned weights are approximately 0.97495 and −0.54558, rather than the generating values 0.7 and −0.5. Estimated route probabilities are about 0.09858, 0.05713, 0.15145 and 0.69284; root action probabilities are about 0.15571 and 0.84429. Finite data and L2 regularization both affect the fit.

Now change the final edge on route 01 from features (0,1,1) to (3,1,1), leaving other edges unchanged. The four true route scores become 0, 1.6, 0.2 and 1.4, so the optimal route changes from 11 to 01. Feature meanings and true reward weights stay fixed; only known map features change. Those are explicit assumptions of this transfer test.

| Seed | Shade weight | Crowding weight | Exact old-map KL | New-map choice | True regret |
|---|---:|---:|---:|---|---:|
| 0 | 0.97495 | −0.54558 | 0.02713 | 01 | 0.0 |
| 1 | 0.69902 | −0.75802 | 0.00618 | 11 | 0.2 |
| 2 | 0.71817 | −0.49724 | 0.00011 | 01 | 0.0 |
| 3 | 0.78629 | −0.67945 | 0.00829 | 01 | 0.0 |
| 4 | 0.57619 | −0.29846 | 0.01428 | 01 | 0.0 |
| 5 | 0.58390 | −0.65259 | 0.00390 | 11 | 0.2 |
| 6 | 0.82363 | −0.28815 | 0.00469 | 01 | 0.0 |
| 7 | 0.54421 | −0.64699 | 0.00674 | 11 | 0.2 |

The KL direction is from the true demonstrator distribution to the learned distribution. It is exactly available only because we know the generating mechanism. All eight runs beat the uniform log4 baseline on held-out negative log-likelihood, but seeds 1, 5 and 7 choose incorrectly on the new graph. Route 01's advantage over 11 depends on the sum of the two weights, so a small change can reverse the ranking. A good fit to old behavior is not reliable transfer decision-making.

<h2 id="limitations">The inferred preferences depend on assumptions</h2>

Identifiability, sample size and model error are separate issues. The constant third coordinate remains unidentified even with unlimited data from this task. The first two coordinates affect choice distributions but remain sensitive to finite sampling. If shade and crowding omit something the expert values, exact optimization can still fit the wrong explanation.

Reward inference also depends on assumptions about the expert's information and rationality. An unknown map, habits, mistakes or different goals can produce similar behavior. Treating every action as optimal under a stable reward may just fit the wrong decision model. Our stochastic exponential-family demonstrator is a testable teaching assumption, not a universal psychological law.

Rewards equivalent in one environment may cease to be equivalent in another. If task preferences change, reusing old weights is unsupported. Changing feature units changes weight values and regularization effects. Behavioral fit, reward ambiguity and observed transfer are more informative than merely reporting that a reward was learned.

This program does not reproduce the Ng/Russell linear program, the paper's road-navigation system or a complete causal-entropy library. Stochastic dynamics appear only in an uncontrollable-outcome counterexample, not a trained stochastic IRL experiment. Demonstrator identities and synthetic true rewards must not be smuggled into fitting.

<h2 id="exercises">What is identified, and what is still missing?</h2>

1. Every route has length two. If each step reward increases by seven, what happens to MaxEnt path probabilities? Does fixing the constant weight to zero identify its true value?

   <strong>Answer:</strong> Every total score increases by fourteen. Numerators and the partition function are multiplied by exp14, leaving probabilities unchanged. Zero fixes a representative rather than identifying the true constant. Unequal route lengths invalidate this particular argument.

2. For one coordinate, the empirical feature mean is 1.2, the model mean is 0.9, θ=0.5 and λ=0.1. What is the regularized NLL gradient, and the weight after a step of size 0.2?

   <strong>Answer:</strong> The gradient is 0.9−1.2+0.1×0.5=−0.25. Gradient descent gives 0.5−0.2×(−0.25)=0.55, increasing preference for routes with that feature. Regularized optima do not generally have zero moment mismatch.

3. There is one action, with a fair random reward of zero or two. Why is the approximately 0.880797 good-outcome probability obtained by exponentiated-reward reweighting not executable?

   <strong>Answer:</strong> There is no alternative action, so the environment fixes that probability at one-half. Global reweighting changes uncontrollable outcomes as if the decision maker could select them. Causal control must preserve the transition probabilities.

4. Routes 01 and 11 on the changed map have features (3,1,2) and (2,0,2). Which does weight vector (0.69902,−0.75802,0) select, and what is lost under true weights (0.7,−0.5,0)?

   <strong>Answer:</strong> The estimated advantage is the shade-plus-crowding weight, −0.059, so it selects 11. The true advantage is 0.7−0.5=0.2, giving regret 0.2. This is finite-data error near a decision boundary, not an effect of the unidentified third-coordinate constant.

<h2 id="research">Follow constraints, probabilities and control separately</h2>

The Ng/Russell finite-MDP characterization shows how behavior constrains rewards and why zero reward is a degenerate solution. [Author archive][ng] The MaxEnt model shows how feature constraints yield path probabilities, why the partition function matters and why gradients compare moments. [Author-corrected copy][maxent] The [author's landing page](https://www.cs.cmu.edu/~bziebart/publications/maximum-entropy-inverse-reinforcement-learning.html) identifies AAAI2008 and an algorithm correction. A 2010 PDF copyright line should not replace the conference year or be treated as a verified correction date.

When comparing implementations, follow causal entropy's soft Bellman recursion and occupancy calculation, stating terminal, final-action and discount conventions explicitly. [Fixed implementation][code] More elaborate methods can change features, reward parameterization and fitting, but still need to say what is controllable, what data identify and what is selected only by modeling assumptions.
