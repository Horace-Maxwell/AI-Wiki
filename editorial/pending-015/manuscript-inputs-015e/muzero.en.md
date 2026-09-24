<h2 id="intuition">Must planning first draw the next image?</h2>

Consider an original two-step game. First choose a route, then a finishing action. The two best complete routes give discounted returns 0.9 and 0.82. To choose between them, a model might retain what rewards remain and which actions deserve attention, without reconstructing a complete image.

MuZero brings this idea to model-based reinforcement learning: encode real observations internally, predict how actions change that representation, then predict rewards, values and policies. Search uses this learned model. The original paper requires neither latent states equal to real states nor a pixel-reconstruction loss. That does not prove model accuracy or mean arbitrary compression preserves good decisions. [Prediction and planning objectives][paper]

The key interface difference from AlphaZero is internal expansion. AlphaZero calls known rules for exact successor positions; MuZero uses learned dynamics. The real environment still supplies training experience and actual rewards. Its board-game pseudocode also receives current legal actions at the root. Avoiding a true dynamics simulator inside search does not eliminate all task interfaces. [AlphaZero rules][az] [Root and internal interfaces][code]

<h2 id="theory">Three functions and two time coordinates</h2>

Let $t$ index real time and $k$ count imagined steps from the current root. Real observations are $o_t$, real rewards are $u_t$ and latent states are $s_t^k$. Real action $a_{t+1}$ leads to the next observation and reward $u_{t+1}$. The three learned functions are:

$$
s_t^0=h_\theta(o_{\le t}),\qquad
(r_t^k,s_t^k)=g_\theta(s_t^{k-1},a_{t+k}),\qquad
(p_t^k,v_t^k)=f_\theta(s_t^k).
$$

Here $h$ is representation, $g$ is dynamics and $f$ is prediction. Reward $r_t^k$ predicts the just-completed $k$th action's reward, whereas $v_t^k$ predicts return after it. The same immediate reward must not be counted twice. Policy $p_t^k$ supplies priors for the next action. Real observations may require history; our discrete teaching observation is already Markov, so $h$ reads only the current observation. [Functions and indices][paper]

We consistently define an edge's $Q$ as the <strong>mean full return including that edge's immediate reward</strong>. For a simulation reaching depth $L$ with leaf value $v_t^L$, backup is:

$$
G^L=v_t^L,\qquad G^{k-1}=r_t^k+\gamma G^k,\qquad
Q(s^{k-1},a^k)\leftarrow\frac{N(s^{k-1},a^k)Q(s^{k-1},a^k)+G^{k-1}}{N(s^{k-1},a^k)+1}.
$$

The edge count then increases by one. With rewards 2 and 3, discount 0.9 and leaf value 4, root return is $2+0.9\times3+0.9^2\times4=7.94$. Storing the second node's continuation value 6.6 as the first edge's full return loses a reward and a discount.

Another implementation can store node continuation and incoming-edge reward separately, combining them during selection. MuZero v2's ancillary pseudocode has these fields. We choose full edge returns so each statistic has one interpretation. Reading paper edge notation beside code node fields requires tracking indices, not replacing quantities merely because both are called value. Our program is single-agent and does not apply two-player zero-sum sign alternation. [Pseudocode selection and backup][code]

Training value targets come from real trajectories. Long tasks can use $n$ real rewards followed by a future search-root value $\nu$:

$$
z_t=\sum_{i=1}^{n}\gamma^{i-1}u_{t+i}+\gamma^n\nu_{t+n}.
$$

Imagined model rewards are not substituted as real labels. Genuine termination leaves no future continuation. Our two-step example uses complete real-episode Monte Carlo returns without that future bootstrap term. Policy targets are search visit distributions $\pi$ at corresponding real positions, and reward targets are observed $u$. [Multistep targets][paper]

Training selects a real observation from replay and feeds subsequent actually executed actions through $K$ recurrent steps. Our program explicitly uses the following normalization, with $m_{t+k}$ indicating whether policy supervision is required:

$$
\ell=\frac{1}{K+1}\sum_{k=0}^{K}\left[(v_t^k-z_{t+k})^2-m_{t+k}\pi_{t+k}^{\mathsf T}\log p_t^k\right]
+\frac{1}{K}\sum_{k=1}^{K}(r_t^k-u_{t+k})^2+\lambda\|\theta\|_2^2.
$$

Index each term carefully. The root has policy/value supervision but no newly executed imagined action, so our program does not separately fit its previous reward. The first reward prediction belongs to the first unrolled action. For interface simplicity, the original v2 pseudocode also predicts the known most recent reward during initial inference; our interface differs. The paper also uses task-dependent scalar losses and training details. This equation is our explicit teaching choice, not a single loss shared by every MuZero version. [Joint training][paper] [Target construction and simplification][code]

Search compares values and priors. Our program normalizes full edge returns before adding a prior exploration term:

$$
\overline Q=\begin{cases}(Q-q_{\min})/(q_{\max}-q_{\min}),&q_{\max}>q_{\min},\\0,&q_{\max}=q_{\min},\end{cases}
\qquad S(a)=\overline Q(s,a)+c\,p(a\mid s)\frac{\sqrt{N(s)+1}}{1+N(s,a)}.
$$

The range starts at zero and expands to include observed edge means. We fix $c=1.5$ and reset statistics for each root search. This normalizes the complete $r+\gamma V$. The v2 pseudocode instead writes $r+\gamma\operatorname{normalize}(V)$, which is not algebraically interchangeable. For range 0–10, $r=2,V=4,\gamma=0.9$, the two calculations give 0.56 and 2.36. We specify our teaching convention without claiming an independently established paper erratum. [Search statistics and normalization][paper] [Actual v2 expression][code]

Representation and dynamics must receive future prediction errors, rather than only fitting current heads. In our program, reward is also predicted from the current unrolled latent state. Write local head losses as $\ell^k$ and the state component of dynamics as $g_s$. Backpropagation includes:

$$
\frac{\partial\ell}{\partial s^k}
=\frac{\partial\ell^k}{\partial s^k}
+\left(\frac{\partial g_s(s^k,a^{k+1})}{\partial s^k}\right)^{\mathsf T}
\frac{\partial\ell}{\partial s^{k+1}},\qquad 0\le k<K.
$$

Future errors travel through the unroll into root representation: this is joint training. Original pseudocode also uses `scale_gradient` to adjust backward magnitudes while retaining forward values. It does not simply multiply the forward hidden state by 0.5. Our program uses ordinary full BPTT, explicit loss averaging and gradient-norm clipping, not every engineering technique in the paper. [Backward-scaling interface][code]

<h2 id="implementation">Learn a model instead of secretly calling the rules</h2>

The program requires Python 3.12 or later and NumPy; our run used Python 3.12.4 and NumPy 1.26.4. Observations are labeled 0, 1, 2 and 3, the last being genuinely terminal. In state 0, action 0 pays zero and goes to 1; action 1 pays 0.1 and goes to 2. State 1's two actions pay 1 and −1; state 2's pay −1 and 0.8, all terminating. With discount 0.9, the four complete action sequences return 0.9, −0.9, −0.8 and 0.82.

Function $h$ learns an eight-dimensional observation embedding. Function $g$ selects a learned affine transform by action, applies tanh to obtain a next latent state, then predicts reward. Function $f$ outputs a two-action softmax and linear value. All 220 parameters receive multistep training. There is no true-successor reconstruction loss or requirement that $g(h(o),a)$ equal the next real observation's embedding.

Training starts with 32 random-action episodes and continues for 100 model-search episodes. Warm-up policy labels are uniform behavior distributions; subsequent labels come from search. This is an explicit teaching warm-up choice. Each episode has two real actions; each searched training move uses 16 simulations with depth capped at 3. Each episode performs eight batch-eight updates with unroll length 3, learning rate 0.05, L2 coefficient $10^{-4}$ and gradient-norm cap 5. Data, planning and batch random streams are separate; evaluation uses another fixed seed.

After an episode, absorbing targets can fill short training sequences, but cannot erase the final real reward. If genuine termination occurs at observation $o_T$:

$$
z_{T+j}=0\quad(j\ge0),\qquad
u_{T+j}=0\quad(j\ge1),\qquad
m_{T+j}=0\quad(j\ge0).
$$

The arriving reward $u_T$ still needs prediction. Later rewards and future values are zero, and policy supervision is skipped. Absorbing padding does not count as new real interaction. Internal latent search does not call a true termination test; it relies on absorbing training and limited depth, and can still predict an incorrect terminal continuation.

{{PROGRAM}}

Tests replace the real `environment` function with one that raises an error, yet `search` still executes, verifying use of $g$ for internal expansion. Real environment calls in the program collect actual experience or provide independent diagnostics. After acting, a fresh real observation is encoded by $h$ for the next root; the previous tree's imagined state is not passed off as an observed future.

Seeds 0–7 are retained. Each uses 264 real actions, 3,200 training simulations and 1,056 gradient updates. Final real returns are 0.9, 0.82, 0.9, 0.9, 0.9, 0.9, 0.9 and 0.9. The program prints seed 0 by default; changing the entry call to `train(1)` reproduces the suboptimal seed.

For seed 1, the best real route returns 0.9 and the alternative 0.82. The model's two-step predictions are approximately 0.745893 and 0.887080, reversing their ranking. Sixteen root simulations split visits 1 versus 15 and choose the worse route. Every nonterminal state–action pair has at least ten real observations in each run, but nonempty coverage does not guarantee accurate fitting. Finite search does not automatically repair model bias either.

An earlier shared-dynamics-plus-action-bias model had 156 parameters. Its full parameter gradients passed finite differences, yet learning was inadequate; larger training budgets retained erroneous branches. The current action-conditioned matrices give 220 parameters, all checked with maximum finite-difference error approximately $2.80\times10^{-10}$. Earlier code, failed seeds and long-budget results were retained rather than deleted for a better curve. The change still does not make every seed optimal and does not reproduce Atari or board-game MuZero results.

One simulation adds at most one latent node, calling $g$ and $f$ once for that expansion; existing paths use cached predictions. This program also caps path depth. Beyond root inference, $B$ simulations add at most $B$ model expansions, while tree selection still has depth and branching costs. Training time and stored activations grow with unroll length. Simulations, real interactions and gradient updates are separate budgets.

<h2 id="limitations">Dropping pixels must not drop relevant distinctions</h2>

Suppose two observations are forced into the same latent state while one action produces deterministic rewards +1 and −1 respectively. A reward head restricted to one prediction $y$ has best equally weighted squared error:

$$
\min_y\frac{(y-1)^2+(y+1)^2}{2}=1,\qquad y^*=0.
$$

Irrelevant background detail may be discarded, but distinctions needed for rewards or future decisions cannot be merged arbitrarily. Omitting reconstruction is an objective choice, not proof that a representation is sufficient. Fitting finite real trajectories also does not guarantee accuracy for every sequence explored by search.

Original v2 dynamics are deterministic. Stochastic environments, hidden information and unstable long predictions need further treatment; this example does not implement every later stochastic MuZero variant. A latent model can assign fictitious high rewards outside its data, and search may pursue them, exploiting the model as in other model-based methods. [Original model scope][paper]

Value normalization rescales search scores; it is neither a confidence interval nor a model-uncertainty estimate. Our single model has no ensemble or certified error bound. A falling loss, correct gradients and separation from the true-rule interface answer different questions. Together they still do not guarantee an optimal real policy.

<h2 id="exercises">Track which step owns the reward</h2>

1. **Understanding:** A root comes from a real observation. Must expanding its next internal search step call the real environment for a successor observation?

   <strong>Answer:</strong> No. Function $g$ maps the current latent state and candidate action to a next latent state and predicted reward, then $f$ supplies policy and value. The real environment supplies observations after actual actions; model predictions can still be wrong.

2. **Calculation:** Two predicted edge rewards are 2 and 3, leaf value is 4 and discount is 0.9. What is full root return? What is omitted by using 6.6 as the first edge's full return?

   <strong>Answer:</strong> Root return is $2+0.9(3+0.9\times4)=7.94$. The 6.6 is continuation after the first step. Using it directly omits the first reward 2 and one factor of 0.9 on continuation.

3. **Boundary:** The last real action earns 1 and terminates, but an unroll needs two more steps. May the arriving reward be changed to zero and a uniform terminal policy label invented?

   <strong>Answer:</strong> Do not erase the last real reward. Terminal future value and later padded rewards are zero; our program skips policy supervision at and beyond termination. A uniform policy was not observed at that actionless terminal state.

4. **Transfer:** Two observations give +1 and −1 for the same action but share one forced latent representation. Can more search make a deterministic reward head predict both correctly?

   <strong>Answer:</strong> No. The common optimum under equally weighted squared loss is zero, with error 1. Retain relevant information, change representation or model uncertainty appropriately. Repeated search through contradictory predictions cannot restore a discarded distinction.

<h2 id="research">Version both equations and ancillary code</h2>

We read MuZero arXiv v2 (2020-02-21; first submission 2019-11-19), PDF pages 2–4 and 12–13 plus first-page identity, visually inspecting page 12. The Nature page was inaccessible, so the cached preprint is not labeled as verified final publisher bytes. This scope supports the h/g/f, joint-unroll and search-interface discussion, not a complete appendix audit or benchmark replication. [Versioned paper][paper]

Ancillary `pseudocode.py` is also pinned to v2. Reading covered specified sections on targets, search, backup and training. Environment, player and scalar-loss interfaces contain placeholders; this is not a complete executable training library. Public access was not taken as permission for unrestricted copying. We did not execute or copy it; the numerical program is original teaching code. [Ancillary pseudocode][code]

The [AlphaZero](/en/wiki/alphazero/) accepted manuscript provides the known-rule comparison, not independent replication of MuZero experiments. [Rule comparison][az] Continue to [model-based RL](/en/wiki/model-based-rl/) and [world models](/en/catalogue/?q=world-models) to compare prediction objectives, real-data coverage and planning error.
