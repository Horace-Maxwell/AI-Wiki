<h2 id="intuition">Why can probabilities escape a flattened objective?</h2>

An old policy gives an action probability 0.5. With PPO-Clip epsilon=0.2, must the next probability lie between 0.4 and 0.6? No. Clipping occurs inside the optimized surrogate; it does not project the new probability back into an interval. A sufficiently large gradient step can overshoot. With shared parameters, other samples can also keep moving this action's probability.[PPO clipping objective][ppo]

PPO collects data under an old policy and uses that batch for multiple optimization steps. It retains probability ratios while flattening contributions that have already moved too far in a favorable direction. Advantage signs matter: this is not simply replacing every ratio with its clipped value.

<h2 id="theory">The minimum determines which direction stops earning credit</h2>

For an old-policy record, a is the sampled action and s the state. Theta0, its old log probability and advantage A stay fixed during this round of optimization. The ratio is:

$$
r_t(\theta)=\frac{\pi_\theta(a_t\mid s_t)}{\pi_{\theta_0}(a_t\mid s_t)}
=\exp\bigl(\log\pi_\theta(a_t\mid s_t)-\log\pi_{\theta_0}(a_t\mid s_t)\bigr).
$$

Old probability must be positive on the sampled action. Let clip restrict a number to[1−epsilon,1+epsilon]. PPO-Clip maximizes the batch-average surrogate:

$$
L^{\mathrm{clip}}(\theta)=\frac1B\sum_{t=1}^B\min\!\left(r_t(\theta)\widehat A_t,\operatorname{clip}(r_t(\theta),1-\epsilon,1+\epsilon)\widehat A_t\right).
$$

The minimum makes each contribution no greater than its unclipped rA. This lower-bound relation concerns the unclipped surrogate, not arbitrary true return. Multi-step objectives also require explicit state-sampling, discount and advantage conventions; the program uses a one-step task to keep those approximations out of its loop.[Original Eq. 7][ppo]

Writing one contribution as ell and resolving the sign of A gives:

$$
\ell(r,A)=\begin{cases}A\min(r,1+\epsilon),&A\geq0,\\A\max(r,1-\epsilon),&A<0.\end{cases}
$$

Positive advantage favors higher action probability, so exceeding the upper ratio flattens the contribution; decreasing probability still hurts. Negative advantage favors lower probability, so going below the lower ratio flattens the contribution; increasing that probability remains penalized. For A=−2, ratio 1.3 and epsilon 0.2, the contribution is min(−2.6,−2.4)=−2.6, not−2.4.

Away from a kink, the unflattened branch differentiates through the ratio; the flattened branch contributes zero sample gradient:

$$
\nabla_\theta\ell=\begin{cases}
0,& A>0,\ r>1+\epsilon\ \text{or}\ A<0,\ r<1-\epsilon,\\
Ar\nabla_\theta\log\pi_\theta(a\mid s),&\text{otherwise}.
\end{cases}
$$

At a kink the function need not be differentiable. The program chooses the slope from the unclipped side and checks finite differences away from kinks. Zero advantage always contributes zero. Entropy bonuses, value losses and shared networks can be added separately; they are not automatically part of this clipping term. The referenced Spinning Up policy loss does not add entropy, although entropy is logged.[Implementation check][spinppo]

Take a Bernoulli logit theta with old theta0=0 and a batch containing just action 1 with advantage 1. Its score is 0.5. One step with learning rate 10 gives:

$$
\theta_{\mathrm{new}}=0+10\times0.5=5,\qquad
r_{\mathrm{new}}=\frac{\operatorname{sigmoid}(5)}{0.5}\approx1.986614>1.2.
$$

The gradient was computed at the old point before entering the flat region. The update does not automatically stop at the boundary. A subsequently zero sample gradient also does not restore the overshot parameters.

KL stopping is an additional check. We can calculate exact old||new KL here; a common sample estimate averages old-data log-probability differences:

$$
D_{\mathrm{KL}}(\pi_0\Vert\pi_\theta)=\mathbb E_{a\sim\pi_0}[\log\pi_0(a)-\log\pi_\theta(a)],\qquad
\widehat D=\frac1B\sum_t[\log\pi_0(a_t)-\log\pi_\theta(a_t)].
$$

True KL is nonnegative, but a finite-sample estimate can be negative. Checking before each gradient step and stopping when over the limit preserves any overshoot from the preceding step. Restoring parameters requires a separate rollback or line search; stopping alone is not a hard guarantee.

<h2 id="implementation">Keep one denominator throughout a batch</h2>

The standard-library program uses a one-step Bernoulli bandit whose reward equals its action. Each cycle samples 64 records, stores old log probabilities and advantages, and performs at most 10 updates. It runs 30 cycles for seeds 0–7. To isolate policy optimization, the baseline is the known old value p_old rather than a trained critic. There is no advantage normalization, entropy bonus or value loss.

{{PROGRAM}}

Normal training uses learning rate 1 and exact-KL stopping threshold 0.02. Checks happen before the next update, without rollback. Eight final expected returns are approximately 0.9933–0.9965, all above the preset 0.9 check threshold. Output retains each seed's number of overshoot cycles. The separate rate 10 counterexample stops after one update yet keeps theta=5, ratio about 1.9866 and KL about 1.8136.

Only new data collection refreshes the old policy. Recomputing the old denominator every optimization epoch would keep resetting ratios toward 1 while the data still came from the original policy. With one scalar parameter, B samples and K updates cost O(KB) time and O(B) batch space. Multi-parameter networks add forward, backward and optimizer-state costs. Minibatching, epoch counts and KL-estimation choices should be recorded.

<h2 id="limitations">Clipping leaves several policy-optimization problems open</h2>

Clipping alters part of a sample surrogate's gradient. It does not guarantee ratio, KL or true-return bounds. Uncovered state-action pairs have no corresponding sample constraint, wrong advantages can label harmful actions as favorable, and shared parameters allow other samples to move an action even when its own contribution is flat.

The true baseline is easy to obtain in this one-step task. Multi-step PPO commonly uses a value network and [GAE](/en/catalogue/?topic=advantage-estimation/), requiring separate treatment of critic error, fragment boundaries and training objectives. The PPO paper also proposes adaptive KL penalties, distinct from PPO-Clip. Implementations named PPO need not share the same loss and update procedure.[Two variants][ppo]

<h2 id="exercises">Calculate the contribution before judging its gradient</h2>

1. With advantage 2, ratio 1.3 and epsilon 0.2, what are the contribution and local gradient? <strong>Answer:</strong> The contribution is 2.4 and the sample gradient is zero away from the kink: its favorable-direction threshold has been exceeded. Other samples can still update shared parameters.
2. With advantage−2 and ratios 0.7,1,1.3, what are the contributions? <strong>Answer:</strong> −1.6,−2,−2.6. A favorable decrease below the lower threshold is flattened; increasing the harmful action's probability remains penalized.
3. What changes if old log probabilities are replaced after every epoch? <strong>Answer:</strong> The denominator's reference moves and ratios keep returning toward 1, although the data came from the original policy. The fixed-batch surrogate and clipping interpretation no longer apply.
4. Does a negative approximate KL in a training log prove an implementation error? <strong>Answer:</strong> Not alone. True KL is nonnegative, but a finite old-sample mean of log differences can be negative. Inspect sampling distribution, direction, sample size and frozen old probabilities. When exact summation is available, compare against true KL.

<h2 id="research">Check version identity and formula indices</h2>

PPO first appeared 2017-07-20. This reading uses arXiv v2 dated 2017-08-28, PDF 1–5, with 3/5 viewed. On PDF 5, the last reward/residual exponents in Eqs. 10/11 are printed as T−t+1. Expanding through indexT−1 gives T−t−1; the bootstrap exponent T−t remains correct. Our GAE example independently checks finite sums against recurrence rather than copying that typo. Later performance tables and benchmarks were not reproduced.[Original method][ppo]

Spinning Up commit 038665d, PPO documentation 1–139 and PyTorch code 1–86,224–289,302–328 support the buffer, frozen-probability and stopping discussion. Its sampled approximate KL differs from our exactly enumerable KL. No upstream code was executed or copied.[Implementation reference][spinppo]
