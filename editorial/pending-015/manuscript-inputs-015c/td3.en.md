<h2 id="intuition">Why two critics still cannot certify a value</h2>

Consider a fictional control task with true action value 1. Two critics predict 1.1 and 1.2; their minimum still overestimates. If they predict 0.7 and 1.2 instead, the minimum underestimates. TD3's twin critics do not form a certified confidence interval. They supply a more conservative training target to reduce opportunities for the actor to chase false peaks.

TD3 modifies DDPG in three places: use the smaller target-critic value in backups, perturb target actions with small noise, and update the actor and target networks less frequently than the critics. These changes address value estimates, local action smoothing and update timing. Adding a second Q-network alone does not implement the full algorithm. [Original paper][td3]

The paper appeared at ICML 2018. Its reported results belong to the authors' experimental conditions. Here we compare against DDPG on the same two-step teaching task, without calling the local experiment a paper reproduction. [Publication and methods][td3]

<h2 id="theory">Follow one transition through the three changes</h2>

Sample $(s,a,r,s',d)$ from replay, where $d$ marks true termination. Evaluate the target actor at the next state and apply two distinct clips: one limits the noise, the other enforces action bounds. For multidimensional actions, clipping is componentwise:

$$
\epsilon\sim\mathcal N(0,\sigma^2I),\qquad
\widetilde a'=\operatorname{clip}\!\left(\mu_{\bar\theta}(s')+\operatorname{clip}(\epsilon,-c,c),a_{\min},a_{\max}\right).
$$

For a target action of 0.95, raw noise 0.8, noise cap 0.2 and action upper bound 1, the intermediate result is 0.95+0.2=1.15, then 1 after action clipping. Clipping only noise still permits invalid actions; clipping only the final action can permit excessive local perturbations. This noise computes a backup, rather than an exploratory environment action. The two noise scales can differ. [Smoothing and implementation][td3] [Both clips][td3code]

Both target critics evaluate the same next state and the same perturbed action. Their minimum supplies one shared target for fitting the two online critics:

$$
y=r+\gamma(1-d)\min_{j\in\{1,2\}}Q_{\bar\phi_j}(s',\widetilde a'),\qquad
L_i=\frac1{|B|}\sum_{B}\left(Q_{\phi_i}(s,a)-\operatorname{stopgrad}(y)\right)^2,\quad i=1,2.
$$

Do not backpropagate through the target. A truly terminal transition leaves only reward. The networks have separate parameters but share data and targets, which does not make them independent. A minimum cannot exceed either input; this establishes conservatism relative to those inputs, not a lower bound on true Q. [Correlated errors and underestimation][td3]

The classic TD3 actor maximizes the first online critic, without taking a minimum:

$$
F(\theta)=\frac1{|B|}\sum_{s\in B}Q_{\phi_1}(s,\mu_\theta(s)),\qquad
\theta\leftarrow\theta+\eta_\pi\nabla_\theta F.
$$

This is a concrete difference from SAC's actor formula. Hold critic parameters fixed during the actor step while retaining action derivatives. The actor uses the critic after its current update. [Actor update][td3code]

Let $k$ count completed critic minibatch updates and let $d_{\rm delay}$ be a positive integer. Update both critics every time, but update the actor and all target copies only when the clock triggers:

$$
k\leftarrow k+1,\qquad
k\bmod d_{\rm delay}=0\ \Longrightarrow\
\left\{\begin{aligned}
\theta&\leftarrow\theta+\eta_\pi\nabla_\theta F,\\
\bar\theta&\leftarrow(1-\tau)\bar\theta+\tau\theta,\\
\bar\phi_i&\leftarrow(1-\tau)\bar\phi_i+\tau\phi_i\quad(i=1,2).
\end{aligned}\right.
$$

Our first trigger is critic update $d_{\rm delay}$, with the counter retained across collection blocks. The pinned upstream implementation instead uses a local counter starting at zero in each update loop. Its default configuration is compatible with regular spacing, but arbitrary block lengths need not match a persistent clock. State which clock an implementation uses. [Pinned implementation][td3code]

Why might smoothing help? Consider one critic away from action bounds, with small, unclipped, zero-mean noise. A second-order Taylor approximation gives:

$$
\mathbb E_\epsilon[Q(s,a+\epsilon)]\approx Q(s,a)+\frac{\sigma^2}{2}\frac{\partial^2Q(s,a)}{\partial a^2}.
$$

At a sharp peak the second derivative is negative, so the neighborhood average falls below the peak. Actual TD3 includes clipping, boundaries, finite sampling and a twin-Q minimum; this local approximation is not its exact backup. It explains a smoothing mechanism rather than proving improvement in every environment. [Target smoothing][td3]

<h2 id="implementation">Put all three changes into a training loop</h2>

Reuse the original two-step environment from the DDPG article. Starting $x$ is uniform on $[-1,1]$, reward is $1-(a-x/2)^2$, the next position is $(x+a)/2$, and the second step terminates. Each phase has a tanh linear actor and two critics with six quadratic features each. These are small teaching models, not a deep-network benchmark.

Defaults are 6000 environment steps, 200 initial uniform exploration steps, replay capacity 2000, batch size 32 and discount 0.9. Exploration noise has standard deviation 0.3; target smoothing uses standard deviation 0.1, noise cap 0.2 and action bounds $[-1,1]$. Critic and actor learning rates are 0.04 and 0.02, target coefficient 0.01, and delay 2. Initialization, exploration, replay and target smoothing use separate seeded random streams.

{{PROGRAM}}

5800 critic minibatch updates produce 2900 actor updates. Each actor trigger also soft-updates the target actor and both target critics. Checks cover unchanged targets before the first trigger, the first target interpolation coefficient, both action clips, true termination precedence, and analytic action gradients against finite differences. Replay samples uniformly with replacement; this is not a claim that observations are independent.

Across seeds 0–7, TD3's fixed-grid evaluation without exploration averages 1.899931, with an approximate range of 1.899908–1.899942. DDPG averages 1.899931 on the same task. Both approach the analytic bound of 1.9; this experiment does not show a meaningful TD3 return advantage. Delay reduces actor updates but adds a second trained critic, so actor counts alone cannot establish half the total runtime. For fixed model sizes, update cost remains linear in batch size. Another critic adds model and gradient computation; replay capacity need not double.

<h2 id="limitations">Correlated errors, underestimation and a changed target</h2>

Take two zero-mean errors, each equally likely to be ±0.2. With independence, their four possible pairs have mean minimum −0.1. With identical errors, the mean minimum is zero:

$$
\mathbb E[\min(\epsilon_1,\epsilon_2)]=-0.1\quad\text{(independent)},\qquad
\mathbb E[\min(\epsilon,\epsilon)]=0\quad\text{(identical)}.
$$

Network count alone therefore does not determine the bias reduction, and underestimation is not a free benefit. The paper discusses correlation from shared replay. Its finite-setting argument is not presented here as a theorem for arbitrary neural networks. [Error discussion][td3]

Target noise also changes the subsequent action distribution evaluated by a backup. Clipping at boundaries makes perturbations asymmetric; excessive smoothing can erase a genuinely useful narrow action region. Slower actor updates can delay adaptation. DDPG's coverage problems, erroneous critic action derivatives and off-policy approximation remain.

The algorithm box on PDF page 6 uses $s$ for the target action, while Eqs. 14/15 on that page use $s'$. The condition is abbreviated as “if t mod d,” and Eq. 13 omits the discount. We use the next state, divisibility test and discount consistently with the Bellman relation, Eqs. 14/15 and pinned implementation, rather than copying the inconsistent notation. [Original page][td3] [Code comparison][td3code]

<h2 id="exercises">Predict an update</h2>

1. Target action is 0.95, noise is −0.8, the noise cap is 0.2 and actions lie in $[-1,1]$. What is the final target action?

<strong>Answer:</strong> Clip noise to −0.2, giving action 0.75, which needs no further clipping. The noise cap and action bounds constrain different quantities.

2. Reward is 1, discount is 0.9, the transition is nonterminal and target Q-values are 3 and 2. What backup is used?

<strong>Answer:</strong> The smaller Q is 2, so the backup is 2.8. Both online critics fit this same target. True termination would instead give target 1.

3. After seven critic updates with delay 3, how many actor updates should this example perform? What if the counter resets after every two critic updates?

<strong>Answer:</strong> Updates 3 and 6 trigger, for two actor updates. A counter starting at 1 and resetting every two updates never reaches 3; one restarting at 0 and triggering there updates too frequently. Define a persistent update clock explicitly.

4. If both critics predict 10, is true Q at least 10? How should equal TD3 and DDPG teaching scores be reported?

<strong>Answer:</strong> No; both critics can share an overestimation error. Report comparable conditions, seed ranges and computational differences. The algorithm's reputation does not turn equal scores into a demonstrated improvement.

<h2 id="research">Separate mechanism, implementation and results</h2>

Pages 4–6 of the original paper connect correlated errors, delay and target smoothing. This article reads the method sections without claiming a complete benchmark or supplementary-proof audit. [Original methods][td3] The pinned Spinning Up commit supplies both clips, the Q1 actor and actual update timing. Comparing it with pseudocode exposes operational conventions; upstream code was neither executed nor copied. [Pinned code][td3code]
