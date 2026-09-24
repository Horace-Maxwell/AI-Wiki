<h2 id="intuition">The same position can require opposite actions</h2>

Imagine a cart that should stop at the origin. A sensor reports its position, but not its velocity. Two carts can occupy the same place while moving in opposite directions. A controller that treats the latest reading as the complete state cannot tell which way to brake. This is our original teaching problem, not a robotics benchmark.

A world model predicts consequences of actions from available experience. Its internal state might be a physical vector, a recurrent memory, or a learned latent representation. The useful question is what information survives inside it: can it distinguish histories that imply different rewards or futures? A detailed-looking reconstructed image does not answer that question.

The name also refers to Ha and Schmidhuber's 2018 work. Their visual encoder, recurrent predictor and small controller had distinct roles. The CarRacing experiment trained the controller using the actual environment; the VizDoom experiment trained it inside a generated environment before transfer. The paper acknowledges earlier model-based work. Neither experiment establishes that all world models must reconstruct images or search a tree. [Conference paper, Sections 2–4][wm]

Our program learns a compressed representation, a transition predictor and a reward predictor from synthetic observations. It then optimizes a small controller entirely through imagined rollouts and evaluates that controller in the real teaching simulator. Keeping two latent dimensions succeeds on this exactly representable task; retaining one introduces a measurable prediction and transfer gap.

<h2 id="theory">Inferring a state is different from imagining its future</h2>

Let $o_t$ be an observation, $a_t$ an action and $s_t$ a model state. An observation-conditioned inference distribution can correct its state using evidence that has actually arrived. A predictive distribution must advance without that future evidence:

$$
q_\phi(s_t\mid s_{t-1},a_{t-1},o_t),\qquad
p_\theta(s_t\mid s_{t-1},a_{t-1}),\qquad
p_\theta(o_t\mid s_t),\quad p_\theta(r_t\mid s_t).
$$

These are common latent-model interfaces, not a requirement that every implementation use this exact reward indexing. We use $q$ for inference and $p$ for prediction; the selected Dreamer paper uses the opposite letters. What matters is which arguments each function receives. Feeding held-out future observations into every imagined step would test reconstruction under correction, not autonomous prediction. [Dreamer, Sections 2 and 4][dreamer]

A reconstruction-based model can minimize the following sequence objective. The expectations use the observation-conditioned latent sequence; $\beta$ controls regularization:

$$
\mathcal L_{\mathrm{model}}=
\sum_t\left\{
-\mathbb E_q\big[\log p_\theta(o_t\mid s_t)+\log p_\theta(r_t\mid s_t)\big]
+\beta\,D_{\mathrm{KL}}\!\left(q_\phi(s_t\mid s_{t-1},a_{t-1},o_t)
\,\Vert\,p_\theta(s_t\mid s_{t-1},a_{t-1})\right)
\right\}.
$$

With compatible normalized generative factors and $\beta=1$, this has the negative-ELBO form: observation and reward likelihoods reward useful predictions, while the KL term charges for encoding information that the transition prior did not predict. An arbitrary $\beta$ changes the objective; it is not automatically the same likelihood bound. This training objective alone does not prove that latent states preserve every distinction needed for control. Dreamer also examines other representation objectives. [Dreamer, Section 4][dreamer]

For diagonal Gaussian inference and prediction, the KL can be evaluated coordinate by coordinate. Variances must be strictly positive:

$$
D_{\mathrm{KL}}(q\Vert p)=\frac12\sum_i
\left[
\log\frac{\sigma_{p,i}^2}{\sigma_{q,i}^2}
+\frac{\sigma_{q,i}^2+(\mu_{q,i}-\mu_{p,i})^2}{\sigma_{p,i}^2}-1
\right].
$$

The direction matters. For $q=\mathcal N(1,0.25)$ and $p=\mathcal N(0,1)$, the forward KL is about $0.81815$ and the reverse about $2.80685$. Matching the two distributions would make either direction zero. In the fixed author implementation, the KL direction agrees with inference relative to prediction; its `free_nats` operation floors the averaged KL, not each coordinate separately. [Read code and scope][code]

<strong>Using a model does not specify one control algorithm.</strong> A planner can compare imagined action sequences online; a controller can use the model's memory as features; or a learned policy can be optimized using imagined experience and later act without online search. Dreamer learns an actor and value function from imagined trajectories. Fixing model parameters during actor learning still allows derivatives through the model with respect to actions and states. The selected TF2 code also stops gradients through the features passed into the actor, a detail that should not be confused with unrestricted closed-loop differentiation. [Dreamer, Section 3][dreamer] [Author implementation][code]

One finite-horizon return convention makes the value bootstrap explicit. Let $c_t$ be continuation after receiving $r_t$, so a true terminal transition has $c_t=0$:

$$
G_t^\lambda=r_t+\gamma c_t
\left[(1-\lambda)V(s_{t+1})+\lambda G_{t+1}^\lambda\right],
\qquad G_H^\lambda=V(s_H).
$$

This is a stated teaching convention, with rewards attached to outgoing transitions. A value at an externally imposed cutoff need not vanish. With rewards 1 and 2, next values 3 and 4, continuation 1, $\gamma=0.9$ and $\lambda=0.5$, backward calculation gives $G_1=5.6$ and $G_0=4.87$. At $\lambda=1$, the finite boundary still bootstraps: $G_0=6.04$. The fixed code's comment calls this setting Monte Carlo, but its nonzero bootstrap remains in the actual recurrence. [Return implementation][code]

<h2 id="implementation">Learn a model, then keep reality out of policy training</h2>

The simulator uses position $x_t$, velocity $v_t$, bounded action $a_t\in[-1,1]$ and a fixed 20-step evaluation horizon. Reward is the negative cost of the new position, new velocity and action:

$$
v_{t+1}=0.8v_t+0.2a_t,\qquad x_{t+1}=x_t+v_{t+1},\qquad
r_t=-x_{t+1}^2-0.1v_{t+1}^2-0.01a_t^2.
$$

The learner receives four affine sensor channels per position. Concatenating two successive readings gives eight observed numbers; because $v_t=x_t-x_{t-1}$ here, those readings contain the two-dimensional physical state. One current reading alone does not. `collect` draws independent reset states and one-step actions: its 256 training transitions are generative queries, not a claimed exploration trajectory. Another 128 independent transitions are held out.

PCA is fit using training observations only. For a chosen dimension $d$, its orthonormal basis $B$ yields the encoding and reconstruction:

$$
z_t=(y_t-\bar y)B,\qquad
\widehat y_t=z_tB^\top+\bar y,\qquad B^\top B=I_d.
$$

Here $y_t$ is the eight-channel observation history. This deterministic linear compressor replaces a neural encoder for the experiment; it is not a VAE or an RSSM. Next, least squares fits an affine transition in latent space and a quadratic reward function. Define $\phi(z,a)$ to contain an intercept, every coordinate of $(z,a)$, and each distinct quadratic product:

$$
\widehat z_{t+1}=[z_t,a_t,1]A,\qquad
\widehat r_t=\phi(z_t,a_t)^\top b.
$$

Two retained dimensions make this synthetic process exactly representable up to floating-point error. That favorable property is designed into the teaching problem; it is not evidence that a learned visual model will be exact. With one dimension, the decoder and transition cannot recover all the discarded information.

The controller has only $d+1$ parameters. We optimize its mean imagined return from 16 encoded training starts:

$$
a_t=\tanh(w^\top z_t+b_c),\qquad
J(w,b_c)=\frac1S\sum_{j=1}^S\sum_{t=0}^{H-1}\widehat r_t^{(j)},
\qquad S=16,\ H=20.
$$

Our cross-entropy search samples 48 parameter vectors in each of 12 rounds, retains the best eight, and updates a diagonal Gaussian from them with a standard-deviation floor of 0.05. It also evaluates a zero-action controller before search and retains the best candidate encountered. This is a small derivative-free optimizer, not CMA-ES and not Dreamer's actor–critic update. Training executes $577\times16\times20=184{,}640$ model transitions per dimension. No call to the real environment is permitted inside `imagined_returns` or `optimize`.

For latent width $d$, the reward design has $(d+2)(d+3)/2$ features. Least-squares fitting and the eight-channel SVD are small here. Policy search costs rounds × population × starts × horizon model steps, each using an affine transition and quadratic features; the vectorized rollout stores current states rather than every imagined trajectory. These counts do not measure wall-clock speed against a neural agent.

Run the following complete program with Python and NumPy. The CLI shows summary output; `experiment()` retains all per-episode real and imagined returns for inspection.

{{PROGRAM}}

Each row below is a complete independent seed. Returns are undiscounted sums of negative costs; a less negative number is better. The same 32 held-out initial states are used for both representations and the zero-action baseline within a seed. Values are rounded to five decimal places.

| Seed | 1D real | 2D real | Zero-action real | 1D transfer MAE |
|---|---:|---:|---:|---:|
| 0 | −3.58474 | −0.31112 | −21.49352 | 2.15253 |
| 1 | −6.15890 | −0.49028 | −27.75658 | 1.55631 |
| 2 | −6.18937 | −0.44470 | −26.32942 | 1.43335 |
| 3 | −4.58186 | −0.59243 | −28.14857 | 1.69964 |
| 4 | −5.15951 | −0.32598 | −28.81196 | 1.37806 |
| 5 | −2.74048 | −0.31955 | −20.87005 | 2.14407 |
| 6 | −3.04130 | −0.32316 | −18.29014 | 2.35325 |
| 7 | −3.65189 | −0.32151 | −22.41338 | 1.49146 |

For seed 0, the 1D held-out next-observation RMSE is about 0.34678. Its mean imagined evaluation return is −5.48106 versus −3.58474 in reality; for seed 1, the ordering reverses. Model error is not necessarily optimistic or pessimistic. The 2D transfer MAE is below $10^{-9}$ in all eight runs. Neither controller search nor this comparison proves global policy optimality.

Keep evaluation separate from training cost. Per dimension, the 32 imagined evaluation episodes add 640 model transitions; the learned controller and zero-action baseline each consume 640 real evaluation transitions. The code repeats the baseline for each dimension. These evaluations never update the model or controller. All episodes end at a fixed cutoff; this example has no learned termination head or terminal-state training.

<h2 id="limitations">A convenient simulator can teach the wrong lesson</h2>

The experiment has no stochastic dynamics, images, neural sequence model, posterior sampling or learned continuation. Two observations are sufficient by construction, all models are trained once, and the same deterministic law governs training and testing. To test distribution shift, add a separately declared change to the simulator and rerun evaluation without silently refitting on the test data.

Low reconstruction loss, accurate one-step prediction, sensible multi-step forecasts and useful policies are distinct tests. A representation might preserve large visual variations while dropping a small cue that changes the optimal action. A controller may also select actions that lead away from the model's training distribution. The 2018 paper documents policies exploiting its generated environment; changing sampling temperature helped in that experiment, but did not establish calibrated uncertainty or a universal remedy. [World-model exploitation][wm]

A practical review therefore checks held-out sequences, action coverage, rollout-horizon error, reward and continuation predictions, and real policy performance. Compare against a simple real-world baseline using explicit interaction and computation budgets. A stochastic predictor can express variability without correctly estimating uncertainty about its own parameters; a plausible generated future is not proof that the chosen action will cause it.

<h2 id="exercises">What information would you keep?</h2>

1. Two carts have position zero, velocities $+0.5$ and $-0.5$, and action zero. What is their next position? What is the smallest average squared position error of a predictor that sees only the identical current observation?

   <strong>Answer:</strong> The next positions are $+0.4$ and $-0.4$. Their equal-weight conditional mean is zero, giving minimum MSE $0.16$. The failure comes from missing velocity information, not insufficient optimization. Two histories distinguish the carts.

2. Use the two-reward example with $\lambda=1$. Why is the result 6.04 rather than 2.8? What changes if the second transition really terminates?

   <strong>Answer:</strong> The finite-cutoff value 4 contributes $0.9^2\times4=3.24$, so $1+0.9\times2+3.24=6.04$. True termination sets the second continuation to zero, removing that bootstrap and giving 2.8. An arbitrary imagination cutoff is not automatically a terminal state.

3. A model has accurate image reconstruction on its training set but predicts the wrong rewards for a rare action. Is doubling the latent dimension enough to certify good control?

   <strong>Answer:</strong> No. More capacity may help but does not supply missing action coverage, a suitable training objective, or correct extrapolation. Collect evidence about that action, evaluate reward and rollout errors independently, and test the resulting policy in the actual environment.

4. Someone reports only 256 real samples while comparing this program with another controller. Which costs are missing, and what additional experiment would test whether the 1D model's optimism is systematic?

   <strong>Answer:</strong> There are also 128 held-out queries, 184,640 training model transitions per dimension, and separately counted model and real evaluation rollouts. Keep episode-level imagined-minus-real gaps over all eight seeds and new held-out starts, instead of selecting seed 1. The observed sign already changes across seeds; a universal optimism claim is unsupported.

<h2 id="research">Follow the interfaces, not the word “dream”</h2>

The 2018 conference paper provides one concrete generative-model/controller design; Dreamer's selected 2020 paper connects latent dynamics to differentiable behavior learning. The fixed author TF2 repository is a useful interface comparison, while its README separately links the original TF1 implementation. `v3` in our Dreamer paper URL means the third revision of that paper, not the later algorithm named DreamerV3. [World Models][wm] [Dreamer paper][dreamer] [Versioned code][code]

Read [model-based reinforcement learning](/en/wiki/model-based-rl/) for planning and model-error distinctions, [PCA](/en/wiki/pca/) for what reconstruction compression preserves, and [MuZero](/en/wiki/muzero/) for a different task-oriented latent model used inside search. The comparisons concern objectives and interfaces; our linear experiment reproduces none of those papers' benchmark scores.
