<h2 id="intuition">Replace three buttons with a dial</h2>

Suppose a teaching device accepts a control between −1 and 1. DQN can estimate separate values for left, stop and right buttons, but cannot allocate an output to every real number in an interval. Discretizing the control into a thousand settings also becomes expensive as action dimensions multiply. DDPG trains an additional actor that maps a state directly to an action. A critic estimates the action's value, and the actor adjusts the dial using the critic's derivative with respect to that action.

The critic supplies a learned estimate. If it creates a spurious peak, the actor can climb that peak. DDPG turns continuous action search into differentiable optimization; it does not give the critic access to a true value table. [Original paper][ddpg]

DPG provides the deterministic policy-gradient theory. DDPG combines it with neural networks, experience replay and target networks. The DDPG preprint first appeared in 2015 and its paper identifies ICLR 2016; the version read here is the 2019 v6 revision. The revision year is not the algorithm's origin date. [DPG][dpg] [DDPG version][ddpg]

<h2 id="theory">Deterministic actions still visit a distribution of states</h2>

Write the actor as $a=\mu_\theta(s)$ and the critic as $Q_\phi(s,a)$. Their parameters are $\theta$ and $\phi$ respectively; an action is not an actor parameter. With a fixed starting distribution, an environment independent of the parameters, differentiability and regularity conditions permitting interchange of integration and differentiation, define the discounted objective and unnormalized state occupancy:

$$
J(\theta)=\mathbb E_{\mu_\theta}\!\left[\sum_{t\ge0}\gamma^t r_t\right],\qquad
\rho^{\mu_\theta}(s)=\sum_{t\ge0}\gamma^t\Pr(s_t=s),\qquad
\nabla_\theta J=\int\rho^{\mu_\theta}(s)\,\nabla_\theta\mu_\theta(s)\,\nabla_a Q^{\mu_\theta}(s,a)\big|_{a=\mu_\theta(s)}\,ds.
$$

For finite states, replace the integral by a sum. Here the actor Jacobian is arranged as parameter count by action dimension, so multiplying by the action gradient yields a parameter gradient. A deterministic policy removes integration over policy action randomness, **not the state distribution**. The theorem uses the true policy value and corresponding occupancy. A generic neural critic and uniform replay do not automatically satisfy those conditions. [Theorem and off-policy discussion][dpg]

The practical algorithm samples a replay minibatch $B$ containing states, actions, rewards, next states and true termination flags $d$. Bars denote slowly changing target parameters. Compute a fixed backup and fit the online critic:

$$
y_i=r_i+\gamma(1-d_i)Q_{\bar\phi}(s_i',\mu_{\bar\theta}(s_i')),\qquad
L_Q(\phi)=\frac1{|B|}\sum_{i\in B}\big(Q_\phi(s_i,a_i)-\operatorname{stopgrad}(y_i)\big)^2.
$$

Stopping the gradient means this step fits the backup without differentiating through it. A true terminal state has no future return. An external collection timeout can still require bootstrapping, using the final observation before reset. If the task itself has a fixed horizon, include remaining time in the state and terminate at the task endpoint. An old interface that compresses timeout and termination into one Boolean needs careful interpretation. [Implementation and termination conventions][ddpgcode]

After updating the critic, maximize its current score over replay states:

$$
F_B(\theta;\phi)=\frac1{|B|}\sum_{s\in B}Q_\phi(s,\mu_\theta(s)),\qquad
g_B=\nabla_\theta F_B=\frac1{|B|}\sum_{s\in B}\nabla_\theta\mu_\theta(s)\,\nabla_a Q_\phi(s,a)\big|_{a=\mu_\theta(s)}.
$$

With critic parameters held fixed, this is the gradient of that minibatch surrogate. It is generally an approximate update direction for the original start-state return objective. Freeze critic weights during actor learning but retain the derivative from action input to Q output. Detaching the entire output removes the actor's learning signal too. [Actor implementation][ddpgcode]

Finally update both target parameter sets. Here $\tau$ multiplies the online parameters, whereas some implementations use $\rho$ to multiply the old targets:

$$
\bar\phi\leftarrow(1-\tau)\bar\phi+\tau\phi,\qquad
\bar\theta\leftarrow(1-\tau)\bar\theta+\tau\theta,\qquad \rho=1-\tau.
$$

Initialize targets by copying online weights. The order is critic, actor, then targets. Replay reuses a wider set of past observations and targets slow changes in backups; neither gives a general convergence guarantee. The original paper uses OU exploration noise and batch normalization. Those are implementation choices; the pinned Spinning Up implementation uses Gaussian exploration noise. [Original algorithm][ddpg] [Code conventions][ddpgcode]

<h2 id="implementation">Actually train a two-step controller</h2>

This original task lasts two steps. Actions and uniformly sampled starting positions lie in $[-1,1]$. The first action changes the second-step position; the second step truly terminates. State contains phase $h$ and position $x$. Each phase has a two-parameter actor and six quadratic critic features:

$$
r_h=1-(a_h-x_h/2)^2,\quad x_{h+1}=(x_h+a_h)/2,\quad
\mu_h(x)=\tanh(w_hx+b_h),\quad
Q_h(x,a)=c_{h,0}+c_{h,1}x+c_{h,2}a+c_{h,3}x^2+c_{h,4}xa+c_{h,5}a^2.
$$

Choosing $x/2$ at the second step earns 1. Doing the same at the first step reaches the return upper bound $1+0.9=1.9$. The critic's action derivative is $c_2+c_4x+2c_5a$, and the actor derivative contains $1-\tanh^2$. Independent central finite differences check both analytic derivatives.

The program uses only the Python standard library. It collects 6000 steps, beginning with 200 uniform exploration steps. Afterwards it adds Gaussian noise with standard deviation 0.3 to actor actions and clips them. A circular buffer of capacity 2000 samples 32 transitions uniformly with replacement. Critic and actor learning rates are 0.04 and 0.02; the target coefficient is 0.01. Evaluation uses 101 fixed starting positions with exploration disabled. At most one minibatch update follows each environment step, giving 5800 critic and actor updates by default.

{{PROGRAM}}

This trains low-dimensional parameter models so each multiplication can be inspected. It is not deep-network DDPG or a MuJoCo reproduction. With fixed feature dimensions, update time is linear in batch size and replay storage is linear in capacity. Neural versions additionally depend on parameter count and forward/backward computation.

All seeds 0–7 were run and retained. The untrained fixed-grid return is 1.795875; the trained mean is 1.899931, with an approximate range of 1.899904–1.899941. The analytic bound of 1.9 belongs only to this task. Approaching it shows useful learned actions here, not stability on a real robot.

<h2 id="limitations">Small value errors can hide bad derivatives</h2>

The actor needs derivatives, whereas critic training usually penalizes value errors. Let the true value be zero and construct this counterexample:

$$
\widehat Q(a)=0.01\sin(1000a),\qquad
|\widehat Q(a)-Q(a)|\le0.01,\qquad
\widehat Q'(0)=10\ne Q'(0)=0.
$$

Value error is uniformly small, yet the action derivative can be badly wrong. DPG's compatible approximation argument adds conditions on action gradients and feature structure; low value MSE alone does not replace them. [Compatibility conditions][dpg]

Also distinguish reusing past actions to train a critic from correcting state weights. A separate two-state probe in this batch has start-objective gradient (0.63, 0.36), but its local actor direction weighted by behavior occupancy is (0.63, 0.18). The state distribution causes the difference. Off-policy sampling does not automatically remove distribution bias.

High-dimensional actions, insufficient exploration, critic extrapolation and tanh saturation can all hurt learning. TD3 addresses some estimation and update instabilities; SAC instead trains a stochastic actor with an entropy objective. A choice between them still needs evaluation on the intended data, environment, budget and multiple seeds.

<h2 id="exercises">Inspect the updates separately</h2>

1. What must remain differentiable after critic parameters are frozen during actor learning?

<strong>Answer:</strong> The action input must remain differentiable, followed by the actor's parameter Jacobian. Freezing critic weights avoids unnecessary weight gradients; detaching the entire Q output also cuts the actor path.

2. Reward is 1, discount is 0.9 and the target critic gives 2. What is the nonterminal backup? What if the transition truly terminates?

<strong>Answer:</strong> The nonterminal backup is 2.8; the terminal backup is 1. A pure collection timeout belongs to the first case, a real task endpoint to the second. If both flags are true, actual termination takes precedence.

3. A target weight is 0 and its online weight is 10. What does the paper's $\tau=0.01$ produce? What value should an implementation using $\rho$ receive?

<strong>Answer:</strong> The new target is 0.1 and $\rho=0.99$. Mistaking 0.01 for the coefficient on the old target gives 9.9, making the target almost immediately track the online value.

4. Does lower critic validation error guarantee better actor actions?

<strong>Answer:</strong> No. The oscillating counterexample has small value error and a large derivative error. Inspect nearby value geometry, actual policy returns, coverage and multiple seeds as well. Validation value error is one piece of evidence, not an action-quality guarantee.

<h2 id="research">Reading the derivation and implementation</h2>

Start with the distinction between DPG's true policy gradient and off-policy approximation, retaining occupancy and compatibility conditions. [DPG derivation][dpg] Then read DDPG's target networks and Algorithm 1 while separating preprint, conference and revision dates. [DDPG methods][ddpg] The pinned Spinning Up code locates detached targets, actor backpropagation, exploration and Polyak coefficients. No upstream code was executed and no original benchmark was reproduced for this article. [Implementation reading][ddpgcode]
