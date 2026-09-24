<h2 id="intuition">Why should an actor deliberately remain random?</h2>

In a teaching control task, several nearby actions may all score well. A deterministic actor emits one action per state; SAC learns a distribution that trades high action values against the entropy of keeping options. Its critic considers future policy entropy as well as future rewards. Randomness enters the training objective rather than serving only as temporary exploration noise.

Soft Actor-Critic combines off-policy replay, a stochastic actor, reparameterized gradients and soft value backups. Do not merge all algorithm versions into one diagram. The ICML 2018 version has separate V and target-V networks. The later Algorithms and Applications version removes separate V, uses target Q and discusses learned temperature. The pinned Spinning Up implementation follows the later value structure but fixes temperature. [2018 version][sac18] [Later version][sac19] [Pinned implementation][saccode]

We focus on continuous actions with twin Q-functions and no separate V. The program fixes temperature. Automatic-temperature derivation and numerical checks are separate; the program does not claim to train adaptive temperature or reproduce robotics experiments.

<h2 id="theory">Identify who generates an action and who values it</h2>

Sample $(s,a,r,s',d)$ from replay. Let $d$ denote true termination, $\bar\phi_1,\bar\phi_2$ target-critic parameters, and $\theta$ current actor parameters. Sample a fresh next-state action from the current actor and compute its log density using the same sample:

$$
a'\sim\pi_\theta(\cdot\mid s'),\qquad
y=r+\gamma(1-d)\left[\min_{j=1,2}Q_{\bar\phi_j}(s',a')-\alpha\log\pi_\theta(a'\mid s')\right],\qquad
L_i=\mathbb E_B\left[(Q_{\phi_i}(s,a)-\operatorname{stopgrad}(y))^2\right].
$$

Replay supplies transitions. The next action is neither an old actor action stored in replay nor a TD3 target-actor action with smoothing noise. No target actor is required here: target Q changes slowly, but the current actor generates the action. True termination removes the entire continuation term, including next-step entropy. An external truncation still allows continuation unless the task itself has ended. [Backup without V][sac19] [Actual implementation][saccode]

After updating critics, minimize the actor loss:

$$
L_\pi(\theta)=\mathbb E_{s\sim B,\epsilon\sim\mathcal N(0,I)}\left[\alpha\log\pi_\theta(f_\theta(s,\epsilon)\mid s)-\min_{i=1,2}Q_{\phi_i}(s,f_\theta(s,\epsilon))\right].
$$

The twin-Q minimum also participates in actor learning here, whereas the classic TD3 actor uses Q1 only. Freeze critic weights while preserving action-path derivatives. Where both Q-values coincide, the minimum may be nondifferentiable; the implementation chooses one branch as a subgradient. One sample supplies a stochastic gradient of the fixed-replay surrogate, not a claim of exact optimization of the original return over all states. [Actor objective][sac19]

For actions that can be sampled and differentiated, first draw parameter-independent Gaussian noise and then transform it into bounded actions. Allow a positive scale $c_j$ and center $b_j$ for each coordinate:

$$
u=\mu_\theta(s)+\sigma_\theta(s)\odot\epsilon,\qquad
a=b+c\odot\tanh u,\qquad
\log\pi_\theta(a\mid s)=\log\mathcal N(u;\mu_\theta,\operatorname{diag}\sigma_\theta^2)-\sum_j\log(1-\tanh^2u_j)-\sum_j\log c_j.
$$

Subtracting the log absolute Jacobian determinant accounts for the same probability mass occupying a different width after compression. The transformed distribution is no longer Gaussian. Using the uncorrected Gaussian log density for compressed actions gives the wrong entropy term and actor derivatives. [Change of variables][sac19]

For large $|u|$, floating-point tanh can round to ±1, making direct evaluation of $\log(1-\tanh^2u)$ problematic. Keep the pre-squash value $u$ and use the stable identity:

$$
\log(1-\tanh^2u)=2\left(\log2-u-\operatorname{softplus}(-2u)\right),\qquad
\operatorname{softplus}(v)=\max(v,0)+\log(1+e^{-|v|}).
$$

The program computes actions and log densities from the same $u$, rather than applying inverse tanh to an action rounded to a boundary. Mathematical support is an open interval, though a floating-point output can reach an endpoint. Its finite log density comes from the retained numerical preimage, not a claim of a probability atom at the endpoint. [Stable implementation][saccode]

In one dimension with unit scale, let $\ell=\log\sigma$, $\delta=e^\ell\epsilon$ and $z=\tanh u$. The pathwise derivatives can be derived by hand. Let $q_a$ be the action derivative of the currently smaller critic, holding noise and critic parameters fixed:

$$
\frac{dL_\pi}{d\mu}=2\alpha z-q_a(1-z^2),\qquad
\frac{dL_\pi}{d\ell}=-\alpha+\left[2\alpha z-q_a(1-z^2)\right]\delta.
$$

The $2z$ term comes from the tanh density correction; $-\alpha$ comes from the Gaussian log density's $-\ell$ term. Multiplying by state features then updates mean and log-standard-deviation parameters. The program clips log standard deviation to [−3,1], with zero derivative through the clipped path outside that interval. Central-difference consistency checks avoid nondifferentiable boundary points.

Automatic temperature addresses a different problem: require average entropy to be at least target $\bar H$. Hold the current policy samples fixed, call estimated entropy $\widehat H$, and parameterize the nonnegative Lagrange multiplier as $\alpha=e^\beta$:

$$
\mathbb E[-\log\pi(a\mid s)]\ge\bar H,\qquad
L_\alpha(\beta)=e^\beta(\widehat H-\bar H),\qquad
\frac{\partial L_\alpha}{\partial\beta}=\alpha(\widehat H-\bar H).
$$

Insufficient entropy gives a negative gradient, so descent increases $\beta$ and temperature, increasing entropy's weight in actor learning. The common update based on $-\beta(\log\pi+\bar H)$ has the same sign but lacks the $\alpha$ factor. It is not exactly the same gradient under the same parameterization. The pinned Spinning Up implementation does not perform this automatic adjustment. [Temperature dual objective][sac19] [Fixed-temperature implementation][saccode]

<h2 id="implementation">Separate three evaluation quantities</h2>

The original environment matches the DDPG and TD3 lessons: initial position is uniform on $[-1,1]$, reward is $1-(a-x/2)^2$, next position is $(x+a)/2$, termination occurs after two steps, and discount is 0.9. Each critic uses six quadratic features. Each phase's actor has two linear mean parameters and two linear log-standard-deviation parameters, followed by tanh. Standard deviation can depend on position.

Using only the Python standard library, train for 6000 steps with 200 initial uniform exploration steps, replay capacity 2000, batch size 32 and fixed temperature 0.1. Critic and actor learning rates are 0.04 and 0.02; the target-critic coefficient is 0.01. Subsequent environment actions come directly from the stochastic actor, without additional DDPG-style exploration noise. Update both Q-functions, then the actor, then target Q-functions.

{{PROGRAM}}

Output separates three evaluations: deterministic-action return on a fixed 101-point grid; plain reward over 1000 independently sampled stochastic episodes; and soft return on those same stochastic episodes. Deterministic evaluation applies tanh to the Gaussian mean, which generally is not the mean of the transformed action distribution. Fixed-grid and random-start evaluations use different sampling designs; tiny differences should not become superiority claims.

All seeds 0–7 are retained. Mean deterministic evaluation is approximately 1.899827, mean stochastic reward 1.804782, and mean stochastic soft return 1.786261. Seed 0's mean differential entropy is about −0.081363, so soft return can be below plain reward. The value 1.9 bounds plain reward in this task, not all soft objectives. These results do not show SAC outperforming DDPG or TD3 because training objectives and evaluated policies differ.

Checks cover analytic actor gradients against central differences, an independently integrated density close to 1, action-scale Jacobians, finite calculations at extreme preimages, temperature-update direction, termination masks and actual training for every seed. Update cost grows with batch size and model computation; for these fixed small features it is linear in batch size, with replay space linear in capacity. Neural versions additionally incur network forward/backward and optimizer-state costs.

<h2 id="limitations">State the temperature, coordinates and version</h2>

Action units affect differential entropy. For a positive one-dimensional scaling:

$$
a'=ca+b,\quad c>0,\qquad
\log\pi_{a'}(a')=\log\pi_a(a)-\log c,\qquad
H(a')=H(a)+\log c.
$$

The entropy target must transform consistently. In the pinned Spinning Up code, actions are multiplied by act_limit but log density remains in normalized action coordinates. Our general sampling function explicitly includes the scale term; actual training uses $[-1,1]$. A fixed scale constant does not alter the local actor derivative at a given state, but changes value constants. With variable episode lengths or automatic temperature, coordinate changes cannot be described unconditionally as having no effect. [Code coordinate convention][saccode]

Exact soft policy iteration arguments require their finite-action and exact-update conditions. Neural critics, restricted policy classes, stochastic gradients and alternating steps that have not converged do not automatically inherit a general optimality guarantee. A tanh Gaussian can struggle with complex multimodal action preferences. Twin critics sharing replay are not independent confidence estimators either. [Theory scope][sac18] [Approximation and temperature][sac19]

On PDF 6 of the later v2 paper, Eq. 7 writes Q with two state arguments, while Eq. 9 on the same page uses a state and an action. This article follows Eq. 9 and the fixed implementation. Citations refer to the reviewed scope; downloadable papers and the authors' robot demonstrations are not treated as project-side validation. [Version check][sac19]

<h2 id="exercises">Track densities and update directions</h2>

1. A nonterminal transition has reward 1, discount 0.9, target Q-values 3 and 2, next-action log density −0.5, and temperature 0.2. What is the backup?

<strong>Answer:</strong> Choose 2, then subtract 0.2×(−0.5), giving continuation 2.1. The target is 1+0.9×2.1=2.89. True termination still gives 1.

2. At $u=0$ with unit scale and a standard Gaussian, what is the tanh Jacobian correction? What if actions are scaled to $[-2,2]$?

<strong>Answer:</strong> Tanh has derivative 1 at zero, so its log correction is 0. Scaling by 2 additionally subtracts $\log2$. The Gaussian's own log density at zero must still be computed; zero correction does not mean density 1.

3. Current mean entropy is −0.5, target entropy −0.2 and temperature 0.2. What is the exact log-temperature gradient used in the derivation, and which way does the update move?

<strong>Answer:</strong> The gradient is 0.2×(−0.3)=−0.06. Gradient descent increases log temperature and strengthens the actor's entropy preference. The surrogate omitting the temperature factor gives −0.3: same direction, different step scale.

4. Does higher deterministic test return than stochastic test return show that entropy regularization failed?

<strong>Answer:</strong> No. The soft training objective differs from plain reward, and deterministic evaluation changes the policy. Report stochastic reward, soft return, deterministic return, seeds and sampling designs, then judge against task needs instead of selecting only one score.

<h2 id="research">Identify the algorithm version before comparing code</h2>

The 2018 paper explains explicit V and soft policy iteration; our reading covers PDF 3–5. [2018 methods][sac18] The later v2 reading covers PDF 4–8 and 16, including target Q, temperature objectives and the tanh change of variables. It is not a complete proof or robotics audit. [Later methods][sac19] The pinned Spinning Up commit supports checks of current-policy sampling, twin Q, fixed temperature, stable log densities and action coordinates. No upstream code was executed or copied. [Implementation reading][saccode]
