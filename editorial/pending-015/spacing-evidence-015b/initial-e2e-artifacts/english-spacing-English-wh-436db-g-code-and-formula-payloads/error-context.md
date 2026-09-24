# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: english-spacing.spec.ts >> English whitespace preserves ppo reading, code and formula payloads
- Location: tests/e2e/english-spacing.spec.ts:10:3

# Error details

```
Error: expect(received).toContain(expected) // indexOf

Expected substring: "An old policy gives an action probability 0.5. With PPO-Clip epsilon=0.2, must the next probability lie between 0.4 and 0.6? No. Clipping occurs inside the optimized surrogate; it does not project the new probability back into an interval. A sufficiently large gradient step can overshoot. With shared parameters, other samples can also keep moving this action's probability. "
Received string:    "Why can probabilities escape a flattened objective?
An old policy gives an action probability 0.5. With PPO-Clip epsilon=0.2, must the next probability lie between 0.4 and 0.6? No. Clipping occurs inside the optimized surrogate; it does not project the new probability back into an interval. A sufficiently large gradient step can overshoot. With shared parameters, other samples can also keep moving this action’s probability. PPO clipping objective
PPO collects data under an old policy and uses that batch for multiple optimization steps. It retains probability ratios while flattening contributions that have already moved too far in a favorable direction. Advantage signs matter: this is not simply replacing every ratio with its clipped value.
Positive and negative advantages flatten opposite sides; one large update still overshoots the clipping interval.
The minimum determines which direction stops earning credit
For an old-policy record, a is the sampled action and s the state. Theta0, its old log probability and advantage A stay fixed during this round of optimization. The ratio is:
rt(θ)=πθ(at∣st)πθ0(at∣st)=exp⁡(log⁡πθ(at∣st)−log⁡πθ0(at∣st)).r_t(\\theta)=\\frac{\\pi_\\theta(a_t\\mid s_t)}{\\pi_{\\theta_0}(a_t\\mid s_t)}
=\\exp\\bigl(\\log\\pi_\\theta(a_t\\mid s_t)-\\log\\pi_{\\theta_0}(a_t\\mid s_t)\\bigr).rt​(θ)=πθ0​​(at​∣st​)πθ​(at​∣st​)​=exp(logπθ​(at​∣st​)−logπθ0​​(at​∣st​)).
Old probability must be positive on the sampled action. Let clip restrict a number to[1−epsilon,1+epsilon]. PPO-Clip maximizes the batch-average surrogate:
Lclip(θ)=1B∑t=1Bmin⁡ ⁣(rt(θ)A^t,clip⁡(rt(θ),1−ϵ,1+ϵ)A^t).L^{\\mathrm{clip}}(\\theta)=\\frac1B\\sum_{t=1}^B\\min\\!\\left(r_t(\\theta)\\widehat A_t,\\operatorname{clip}(r_t(\\theta),1-\\epsilon,1+\\epsilon)\\widehat A_t\\right).Lclip(θ)=B1​t=1∑B​min(rt​(θ)At​,clip(rt​(θ),1−ϵ,1+ϵ)At​).
The minimum makes each contribution no greater than its unclipped rA. This lower-bound relation concerns the unclipped surrogate, not arbitrary true return. Multi-step objectives also require explicit state-sampling, discount and advantage conventions; the program uses a one-step task to keep those approximations out of its loop. Original Eq. 7
Writing one contribution as ell and resolving the sign of A gives:
ℓ(r,A)={Amin⁡(r,1+ϵ),A≥0,Amax⁡(r,1−ϵ),A<0.\\ell(r,A)=\\begin{cases}A\\min(r,1+\\epsilon),&A\\geq0,\\\\A\\max(r,1-\\epsilon),&A<0.\\end{cases}ℓ(r,A)={Amin(r,1+ϵ),Amax(r,1−ϵ),​A≥0,A<0.​
Positive advantage favors higher action probability, so exceeding the upper ratio flattens the contribution; decreasing probability still hurts. Negative advantage favors lower probability, so going below the lower ratio flattens the contribution; increasing that probability remains penalized. For A=−2, ratio 1.3 and epsilon 0.2, the contribution is min(−2.6,−2.4)=−2.6, not−2.4.
Away from a kink, the unflattened branch differentiates through the ratio; the flattened branch contributes zero sample gradient:
∇θℓ={0,A>0, r>1+ϵ or A<0, r<1−ϵ,Ar∇θlog⁡πθ(a∣s),otherwise.\\nabla_\\theta\\ell=\\begin{cases}
0,& A>0,\\ r>1+\\epsilon\\ \\text{or}\\ A<0,\\ r<1-\\epsilon,\\\\
Ar\\nabla_\\theta\\log\\pi_\\theta(a\\mid s),&\\text{otherwise}.
\\end{cases}∇θ​ℓ={0,Ar∇θ​logπθ​(a∣s),​A>0, r>1+ϵ or A<0, r<1−ϵ,otherwise.​
At a kink the function need not be differentiable. The program chooses the slope from the unclipped side and checks finite differences away from kinks. Zero advantage always contributes zero. Entropy bonuses, value losses and shared networks can be added separately; they are not automatically part of this clipping term. The referenced Spinning Up policy loss does not add entropy, although entropy is logged. Implementation check
Take a Bernoulli logit theta with old theta0=0 and a batch containing just action 1 with advantage 1. Its score is 0.5. One step with learning rate 10 gives:
θnew=0+10×0.5=5,rnew=sigmoid⁡(5)0.5≈1.986614>1.2.\\theta_{\\mathrm{new}}=0+10\\times0.5=5,\\qquad
r_{\\mathrm{new}}=\\frac{\\operatorname{sigmoid}(5)}{0.5}\\approx1.986614>1.2.θnew​=0+10×0.5=5,rnew​=0.5sigmoid(5)​≈1.986614>1.2.
The gradient was computed at the old point before entering the flat region. The update does not automatically stop at the boundary. A subsequently zero sample gradient also does not restore the overshot parameters.
KL stopping is an additional check. We can calculate exact old||new KL here; a common sample estimate averages old-data log-probability differences:
DKL(π0∥πθ)=Ea∼π0[log⁡π0(a)−log⁡πθ(a)],D^=1B∑t[log⁡π0(at)−log⁡πθ(at)].D_{\\mathrm{KL}}(\\pi_0\\Vert\\pi_\\theta)=\\mathbb E_{a\\sim\\pi_0}[\\log\\pi_0(a)-\\log\\pi_\\theta(a)],\\qquad
\\widehat D=\\frac1B\\sum_t[\\log\\pi_0(a_t)-\\log\\pi_\\theta(a_t)].DKL​(π0​∥πθ​)=Ea∼π0​​[logπ0​(a)−logπθ​(a)],D=B1​t∑​[logπ0​(at​)−logπθ​(at​)].
True KL is nonnegative, but a finite-sample estimate can be negative. Checking before each gradient step and stopping when over the limit preserves any overshoot from the preceding step. Restoring parameters requires a separate rollback or line search; stopping alone is not a hard guarantee.
Keep one denominator throughout a batch
The standard-library program uses a one-step Bernoulli bandit whose reward equals its action. Each cycle samples 64 records, stores old log probabilities and advantages, and performs at most 10 updates. It runs 30 cycles for seeds 0–7. To isolate policy optimization, the baseline is the known old value p_old rather than a trained critic. There is no advantage normalization, entropy bonus or value loss.
\"\"\"PPO-Clip on a sampled Bernoulli bandit with a fixed old-policy batch.·
Known value p_old supplies the baseline, isolating the policy update mechanics.
Exact KL stopping is a teaching convenience; an overshoot is not rolled back.
\"\"\"
import json
import math
import random··
def sigmoid(x):
    if not math.isfinite(x):
        raise ValueError('finite logit required')
    return 1/(1+math.exp(-x)) if x >= 0 else math.exp(x)/(1+math.exp(x))··
def softplus(x):
    return max(x, 0.)+math.log1p(math.exp(-abs(x)))··
def log_probability(theta, action):
    if action not in (0, 1):
        raise ValueError('binary action required')
    sigmoid(theta)
    return -softplus(-theta) if action else -softplus(theta)··
def clipped_term(ratio, advantage, epsilon=0.2):
    if not math.isfinite(ratio) or ratio < 0 or not math.isfinite(advantage) or not 0 < epsilon < 1:
        raise ValueError('finite nonnegative ratio, finite advantage and epsilon in (0,1) required')
    clipped = max(1-epsilon, min(1+epsilon, ratio))
    return min(ratio*advantage, clipped*advantage)··
def objective_gradient(theta, rows, epsilon=0.2):
    \"\"\"Rows are (action, old log-probability, fixed advantage).·
At the clipping kink this chooses the slope from the unclipped side.
It does not differentiate through the old policy or the advantage.
\"\"\"
    if not rows:
        raise ValueError('nonempty on-policy batch required')
    p, total, grad = sigmoid(theta), 0., 0.
    for action, old_logp, advantage in rows:
        if not math.isfinite(old_logp) or old_logp > 0:
            raise ValueError('finite nonpositive old log-probability required')
        ratio = math.exp(log_probability(theta, action)-old_logp)
        total += clipped_term(ratio, advantage, epsilon)
        flat = (advantage > 0 and ratio > 1+epsilon) or (advantage < 0 and ratio < 1-epsilon)
        if not flat:
            grad += advantage*ratio*(action-p)
    return total/len(rows), grad/len(rows)··
def collect(theta, rng, size=64):
    if size < 1:
        raise ValueError('positive batch size required')
    p = sigmoid(theta)
    return tuple((action, log_probability(theta, action), action-p)
                 for action in (int(rng.random() < p) for _ in range(size)))··
def old_new_kl(old, new):
    p = sigmoid(old)
    sigmoid(new)
    return softplus(new)-softplus(old)-p*(new-old)··
def update(old, rows, epochs=10, lr=1., epsilon=0.2, target_kl=0.02):
    if epochs < 0 or not math.isfinite(lr) or lr <= 0 or not math.isfinite(target_kl) or target_kl <= 0:
        raise ValueError('nonnegative epochs, positive finite learning rate and KL target required')
    if any(abs(log_probability(old, a)-lp) > 1e-12 for a, lp, _ in rows):
        raise ValueError('batch old probabilities do not match the old policy')
    theta, steps = old, 0
    for _ in range(epochs):
        if old_new_kl(old, theta) > target_kl:
            break
        _, grad = objective_gradient(theta, rows, epsilon)
        theta += lr*grad
        steps += 1
    ratios = [math.exp(log_probability(theta, a)-lp) for a, lp, _ in rows]
    return theta, {'steps': steps, 'kl': old_new_kl(old, theta),
                   'min_ratio': min(ratios), 'max_ratio': max(ratios)}··
def train(seed=0, cycles=30):
    if cycles < 0:
        raise ValueError('nonnegative cycles required')
    rng, theta, history = random.Random(seed), 0., []
    for _ in range(cycles):
        old = theta
        rows = collect(old, rng)
        theta, report = update(old, rows)
        history.append(report)
    return {'seed': seed, 'return': sigmoid(theta), 'logit': theta,
            'overshoot_cycles': sum(row['kl'] > 0.02 for row in history),
            'last_batch': history[-1] if history else None}··
def main():
    runs = [train(seed) for seed in range(8)]
    theta, overshoot = update(0., ((1, -math.log(2.), 1.),), lr=10., epochs=10)
    print(json.dumps({'initial_return': 0.5, 'runs': runs,
                     'failures_below_0_9': [r['seed'] for r in runs if r['return'] < 0.9],
                     'one_step_overshoot': dict(overshoot, logit=theta),
                     'sign_cases': {str(a): [clipped_term(r, a) for r in (0.7, 1., 1.3)]
                                    for a in (-2., 0., 2.)}}, indent=2))··
if __name__ == '__main__':
    main()Copy
Inspect the complete recorded output{
  \"initial_return\": 0.5,
  \"runs\": [
    {
      \"seed\": 0,
      \"return\": 0.9964716411358783,
      \"logit\": 5.6433878289522355,
      \"overshoot_cycles\": 3,
      \"last_batch\": {
        \"steps\": 10,
        \"kl\": 2.7258552186271157e-11,
        \"min_ratio\": 1.000000439368481,
        \"max_ratio\": 1.000000439368481
      }
    },
    {
      \"seed\": 1,
      \"return\": 0.9956734693608243,
      \"logit\": 5.438653379039499,
      \"overshoot_cycles\": 3,
      \"last_batch\": {
        \"steps\": 10,
        \"kl\": 4.994611281772254e-05,
        \"min_ratio\": 0.8655111287152788,
        \"max_ratio\": 1.0006756625972426
      }
    },
    {
      \"seed\": 2,
      \"return\": 0.9936943811025546,
      \"logit\": 5.059988571315741,
      \"overshoot_cycles\": 3,
      \"last_batch\": {
        \"steps\": 10,
        \"kl\": 4.960305140808488e-10,
        \"min_ratio\": 1.0000025092051383,
        \"max_ratio\": 1.0000025092051383
      }
    },
    {
      \"seed\": 3,
      \"return\": 0.9957363864207287,
      \"logit\": 5.453365491525722,
      \"overshoot_cycles\": 3,
      \"last_batch\": {
        \"steps\": 10,
        \"kl\": 7.0194525701988e-11,
        \"min_ratio\": 1.0000007753450673,
        \"max_ratio\": 1.0000007753450673
      }
    },
    {
      \"seed\": 4,
      \"return\": 0.995073253087848,
      \"logit\": 5.308137440935634,
      \"overshoot_cycles\": 3,
      \"last_batch\": {
        \"steps\": 10,
        \"kl\": 1.4455078166343213e-10,
        \"min_ratio\": 1.0000011964550048,
        \"max_ratio\": 1.0000011964550048
      }
    },
    {
      \"seed\": 5,
      \"return\": 0.9932530560948812,
      \"logit\": 4.9918958239908475,
      \"overshoot_cycles\": 3,
      \"last_batch\": {
        \"steps\": 10,
        \"kl\": 6.955139691716856e-10,
        \"min_ratio\": 1.0000030741523886,
        \"max_ratio\": 1.0000030741523886
      }
    },
    {
      \"seed\": 6,
      \"return\": 0.996168766307803,
      \"logit\": 5.56072982314422,
      \"overshoot_cycles\": 3,
      \"last_batch\": {
        \"steps\": 10,
        \"kl\": 4.113652365793363e-11,
        \"min_ratio\": 1.000000562530886,
        \"max_ratio\": 1.000000562530886
      }
    },
    {
      \"seed\": 7,
      \"return\": 0.9941583395906533,
      \"logit\": 5.136881416234481,
      \"overshoot_cycles\": 3,
      \"last_batch\": {
        \"steps\": 10,
        \"kl\": 3.3858083909243594e-10,
        \"min_ratio\": 1.0000019948578016,
        \"max_ratio\": 1.0000019948578016
      }
    }
  ],
  \"failures_below_0_9\": [],
  \"one_step_overshoot\": {
    \"steps\": 1,
    \"kl\": 1.8135681679291729,
    \"min_ratio\": 1.9866142981514303,
    \"max_ratio\": 1.9866142981514303,
    \"logit\": 5.0
  },
  \"sign_cases\": {
    \"-2.0\": [
      -1.6,
      -2.0,
      -2.6
    ],
    \"0.0\": [
      0.0,
      0.0,
      0.0
    ],
    \"2.0\": [
      1.4,
      2.0,
      2.4
    ]
  }
}Copy
Normal training uses learning rate 1 and exact-KL stopping threshold 0.02. Checks happen before the next update, without rollback. Eight final expected returns are approximately 0.9933–0.9965, all above the preset 0.9 check threshold. Output retains each seed’s number of overshoot cycles. The separate rate 10 counterexample stops after one update yet keeps theta=5, ratio about 1.9866 and KL about 1.8136.
Only new data collection refreshes the old policy. Recomputing the old denominator every optimization epoch would keep resetting ratios toward 1 while the data still came from the original policy. With one scalar parameter, B samples and K updates cost O(KB) time and O(B) batch space. Multi-parameter networks add forward, backward and optimizer-state costs. Minibatching, epoch counts and KL-estimation choices should be recorded.
Clipping leaves several policy-optimization problems open
Clipping alters part of a sample surrogate’s gradient. It does not guarantee ratio, KL or true-return bounds. Uncovered state-action pairs have no corresponding sample constraint, wrong advantages can label harmful actions as favorable, and shared parameters allow other samples to move an action even when its own contribution is flat.
The true baseline is easy to obtain in this one-step task. Multi-step PPO commonly uses a value network and GAE, requiring separate treatment of critic error, fragment boundaries and training objectives. The PPO paper also proposes adaptive KL penalties, distinct from PPO-Clip. Implementations named PPO need not share the same loss and update procedure. Two variants
Calculate the contribution before judging its gradient·
With advantage 2, ratio 1.3 and epsilon 0.2, what are the contribution and local gradient? Answer: The contribution is 2.4 and the sample gradient is zero away from the kink: its favorable-direction threshold has been exceeded. Other samples can still update shared parameters.
With advantage−2 and ratios 0.7,1,1.3, what are the contributions? Answer: −1.6,−2,−2.6. A favorable decrease below the lower threshold is flattened; increasing the harmful action’s probability remains penalized.
What changes if old log probabilities are replaced after every epoch? Answer: The denominator’s reference moves and ratios keep returning toward 1, although the data came from the original policy. The fixed-batch surrogate and clipping interpretation no longer apply.
Does a negative approximate KL in a training log prove an implementation error? Answer: Not alone. True KL is nonnegative, but a finite old-sample mean of log differences can be negative. Inspect sampling distribution, direction, sample size and frozen old probabilities. When exact summation is available, compare against true KL.·
Check version identity and formula indices
PPO first appeared 2017-07-20. This reading uses arXiv v2 dated 2017-08-28, PDF 1–5, with 3/5 viewed. On PDF 5, the last reward/residual exponents in Eqs. 10/11 are printed as T−t+1. Expanding through indexT−1 gives T−t−1; the bootstrap exponent T−t remains correct. Our GAE example independently checks finite sums against recurrence rather than copying that typo. Later performance tables and benchmarks were not reproduced. Original method
Spinning Up commit 038665d, PPO documentation 1–139 and PyTorch code 1–86,224–289,302–328 support the buffer, frozen-probability and stopping discussion. Its sampled approximate KL differs from our exactly enumerable KL. No upstream code was executed or copied. Implementation reference"
```

# Page snapshot

```yaml
- generic [active] [ref=e1]:
  - link "Skip to content" [ref=e2] [cursor=pointer]:
    - /url: "#main"
  - banner [ref=e3]:
    - link "AI Wiki" [ref=e4] [cursor=pointer]:
      - /url: /en/
    - navigation "Main navigation" [ref=e5]:
      - link "Explore" [ref=e6] [cursor=pointer]:
        - /url: /en/
      - link "History" [ref=e7] [cursor=pointer]:
        - /url: /en/history/
      - link "Paths" [ref=e8] [cursor=pointer]:
        - /url: /en/paths/
      - link "Labs" [ref=e9] [cursor=pointer]:
        - /url: /en/labs/
    - button "Search encyclopedia" [ref=e10] [cursor=pointer]:
      - generic [ref=e14]: Search concepts, algorithms, papers…
      - generic [ref=e15]: ⌘ K
    - link "中文 / EN" [ref=e16] [cursor=pointer]:
      - /url: /zh/wiki/ppo/
      - generic [ref=e17]: 中文
      - generic [ref=e18]: /
      - generic [ref=e19]: EN
  - complementary "Knowledge navigation" [ref=e20]:
    - link "Knowledge directory" [ref=e21] [cursor=pointer]:
      - /url: /en/catalogue/
    - navigation [ref=e26]:
      - link "Getting started" [ref=e28] [cursor=pointer]:
        - /url: /en/catalogue/?volume=computing
      - link "History & ideas" [ref=e33] [cursor=pointer]:
        - /url: /en/catalogue/?volume=history
      - link "Math & computing" [ref=e39] [cursor=pointer]:
        - /url: /en/catalogue/?volume=math
      - link "Symbolic AI" [ref=e45] [cursor=pointer]:
        - /url: /en/catalogue/?volume=symbolic
      - link "Machine learning" [ref=e51] [cursor=pointer]:
        - /url: /en/catalogue/?volume=ml
      - link "Deep learning" [ref=e57] [cursor=pointer]:
        - /url: /en/catalogue/?volume=neural
      - link "Language & multimodal" [ref=e63] [cursor=pointer]:
        - /url: /en/catalogue/?volume=nlp
      - link "Agents & robotics" [ref=e69] [cursor=pointer]:
        - /url: /en/catalogue/?volume=robotics
      - link "Engineering & applications" [ref=e74] [cursor=pointer]:
        - /url: /en/catalogue/?volume=systems
      - link "Safety & society" [ref=e79] [cursor=pointer]:
        - /url: /en/catalogue/?volume=safety
    - generic [ref=e84]:
      - link "My learning" [ref=e85] [cursor=pointer]:
        - /url: /en/learning/
      - link "Sources" [ref=e88] [cursor=pointer]:
        - /url: /en/sources/
      - link "Edition & coverage" [ref=e91] [cursor=pointer]:
        - /url: /en/edition/
  - main [ref=e92]:
    - generic [ref=e93]:
      - article [ref=e94]:
        - generic [ref=e95]:
          - link "Encyclopedia" [ref=e96] [cursor=pointer]:
            - /url: /en/catalogue/
          - generic [ref=e97]: /
          - link "Reinforcement learning & decisions" [ref=e98] [cursor=pointer]:
            - /url: /en/catalogue/?volume=rl
        - 'heading "PPO: clip a surrogate, not the policy itself" [level=1] [ref=e99]'
        - paragraph [ref=e100]: PPO
        - paragraph [ref=e101]: Differentiate clipping branches and inspect frozen old probabilities, advantages and KL stopping with sampled updates.
        - generic [ref=e102]:
          - generic [ref=e104]:
            - button "▱ Prerequisites" [ref=e105] [cursor=pointer]
            - button "Bookmark" [ref=e106] [cursor=pointer]:
              - generic [aria-hidden] [ref=e107]: ☆
              - text: Bookmark
            - button "Mark as read" [ref=e108] [cursor=pointer]:
              - generic [aria-hidden] [ref=e109]: ☐
              - text: Mark as read
          - navigation "Article sections" [ref=e110]:
            - link "Intuition" [ref=e111] [cursor=pointer]:
              - /url: "#intuition"
            - link "Mathematics & method" [ref=e112] [cursor=pointer]:
              - /url: "#theory"
            - link "Implementation" [ref=e113] [cursor=pointer]:
              - /url: "#implementation"
            - link "Exercises" [ref=e114] [cursor=pointer]:
              - /url: "#exercises"
            - link "Research connections" [ref=e115] [cursor=pointer]:
              - /url: "#research"
        - generic [ref=e116]:
          - heading "Why can probabilities escape a flattened objective?" [level=2] [ref=e117]
          - paragraph [ref=e118]:
            - text: An old policy gives an action probability 0.5. With PPO-Clip epsilon=0.2, must the next probability lie between 0.4 and 0.6? No. Clipping occurs inside the optimized surrogate; it does not project the new probability back into an interval. A sufficiently large gradient step can overshoot. With shared parameters, other samples can also keep moving this action’s probability.
            - link "PPO clipping objective" [ref=e119] [cursor=pointer]:
              - /url: https://arxiv.org/pdf/1707.06347v2
          - paragraph [ref=e120]: "PPO collects data under an old policy and uses that batch for multiple optimization steps. It retains probability ratios while flattening contributions that have already moved too far in a favorable direction. Advantage signs matter: this is not simply replacing every ratio with its clipped value."
          - figure "Positive and negative advantages flatten opposite sides; one large update still overshoots the clipping interval." [ref=e121]:
            - img "Positive and negative advantages flatten opposite sides; one large update still overshoots the clipping interval." [ref=e123]
          - heading "The minimum determines which direction stops earning credit" [level=2] [ref=e125]
          - paragraph [ref=e126]: "For an old-policy record, a is the sampled action and s the state. Theta0, its old log probability and advantage A stay fixed during this round of optimization. The ratio is:"
          - generic [ref=e128]:
            - math [ref=e130]:
              - generic [ref=e132]:
                - generic [ref=e133]:
                  - generic [ref=e134]: r
                  - generic [ref=e135]: t
                - generic [ref=e136]: (
                - generic [ref=e137]: θ
                - generic [ref=e138]: )
                - generic [ref=e139]: =
                - generic [ref=e140]:
                  - generic [ref=e141]:
                    - generic [ref=e142]:
                      - generic [ref=e143]: π
                      - generic [ref=e144]: θ
                    - generic [ref=e145]: (
                    - generic [ref=e146]:
                      - generic [ref=e147]: a
                      - generic [ref=e148]: t
                    - generic [ref=e149]: ∣
                    - generic [ref=e150]:
                      - generic [ref=e151]: s
                      - generic [ref=e152]: t
                    - generic [ref=e153]: )
                  - generic [ref=e154]:
                    - generic [ref=e155]:
                      - generic [ref=e156]: π
                      - generic [ref=e157]:
                        - generic [ref=e158]: θ
                        - generic [ref=e159]: "0"
                    - generic [ref=e160]: (
                    - generic [ref=e161]:
                      - generic [ref=e162]: a
                      - generic [ref=e163]: t
                    - generic [ref=e164]: ∣
                    - generic [ref=e165]:
                      - generic [ref=e166]: s
                      - generic [ref=e167]: t
                    - generic [ref=e168]: )
                - generic [ref=e169]: =
                - generic [ref=e170]: exp
                - generic: ⁡
                - generic [ref=e171]: (
                - generic [ref=e172]: log
                - generic: ⁡
                - generic [ref=e173]:
                  - generic [ref=e174]: π
                  - generic [ref=e175]: θ
                - generic [ref=e176]: (
                - generic [ref=e177]:
                  - generic [ref=e178]: a
                  - generic [ref=e179]: t
                - generic [ref=e180]: ∣
                - generic [ref=e181]:
                  - generic [ref=e182]: s
                  - generic [ref=e183]: t
                - generic [ref=e184]: )
                - generic [ref=e185]: −
                - generic [ref=e186]: log
                - generic: ⁡
                - generic [ref=e187]:
                  - generic [ref=e188]: π
                  - generic [ref=e189]:
                    - generic [ref=e190]: θ
                    - generic [ref=e191]: "0"
                - generic [ref=e192]: (
                - generic [ref=e193]:
                  - generic [ref=e194]: a
                  - generic [ref=e195]: t
                - generic [ref=e196]: ∣
                - generic [ref=e197]:
                  - generic [ref=e198]: s
                  - generic [ref=e199]: t
                - generic [ref=e200]: )
                - generic [ref=e201]: )
                - generic [ref=e202]: .
            - generic [aria-hidden] [ref=e203]:
              - generic [ref=e204]:
                - generic [ref=e205]:
                  - text: r
                  - generic [ref=e206]: t
                - text: (θ) =
              - generic [ref=e214]:
                - generic [ref=e219]:
                  - generic [ref=e220]:
                    - generic [ref=e221]:
                      - text: π
                      - generic [ref=e228]:
                        - text: θ
                        - generic [ref=e229]: "0"
                    - text: (
                    - generic [ref=e240]:
                      - text: a
                      - generic [ref=e241]: t
                    - text: ∣
                    - generic [ref=e249]:
                      - text: s
                      - generic [ref=e250]: t
                    - text: )
                  - generic [ref=e259]:
                    - generic [ref=e260]:
                      - text: π
                      - generic [ref=e261]: θ
                    - text: (
                    - generic [ref=e269]:
                      - text: a
                      - generic [ref=e270]: t
                    - text: ∣
                    - generic [ref=e278]:
                      - text: s
                      - generic [ref=e279]: t
                    - text: )
                - text: =
              - generic [ref=e290]:
                - text: exp
                - generic [ref=e291]: (
                - generic [ref=e292]: log
                - generic [ref=e293]:
                  - text: π
                  - generic [ref=e294]: θ
                - text: (
                - generic [ref=e302]:
                  - text: a
                  - generic [ref=e303]: t
                - text: ∣
              - generic [ref=e311]:
                - generic [ref=e312]:
                  - text: s
                  - generic [ref=e313]: t
                - text: ) −
              - generic [ref=e321]:
                - generic [ref=e322]: log
                - generic [ref=e323]:
                  - text: π
                  - generic [ref=e330]:
                    - text: θ
                    - generic [ref=e331]: "0"
                - text: (
                - generic [ref=e342]:
                  - text: a
                  - generic [ref=e343]: t
                - text: ∣
              - generic [ref=e351]:
                - generic [ref=e352]:
                  - text: s
                  - generic [ref=e353]: t
                - text: )
                - generic [ref=e361]: )
                - text: .
          - paragraph [ref=e362]: "Old probability must be positive on the sampled action. Let clip restrict a number to[1−epsilon,1+epsilon]. PPO-Clip maximizes the batch-average surrogate:"
          - generic [ref=e364]:
            - math [ref=e366]:
              - generic [ref=e368]:
                - generic [ref=e369]:
                  - generic [ref=e370]: L
                  - generic [ref=e371]:
                    - generic [ref=e372]: c
                    - generic [ref=e373]: l
                    - generic [ref=e374]: i
                    - generic [ref=e375]: p
                - generic [ref=e376]: (
                - generic [ref=e377]: θ
                - generic [ref=e378]: )
                - generic [ref=e379]: =
                - generic [ref=e380]:
                  - generic [ref=e381]: "1"
                  - generic [ref=e382]: B
                - generic [ref=e383]:
                  - generic [ref=e384]: ∑
                  - generic [ref=e385]:
                    - generic [ref=e386]: t
                    - generic [ref=e387]: =
                    - generic [ref=e388]: "1"
                  - generic [ref=e389]: B
                - generic [ref=e390]: min
                - generic: ⁡
                - generic: ⁣
                - generic [ref=e391]:
                  - generic [ref=e392]: (
                  - generic [ref=e393]:
                    - generic [ref=e394]: r
                    - generic [ref=e395]: t
                  - generic [ref=e396]: (
                  - generic [ref=e397]: θ
                  - generic [ref=e398]: )
                  - generic [ref=e399]:
                    - generic [ref=e400]:
                      - generic [ref=e401]: A
                      - generic [ref=e402]: ^
                    - generic [ref=e403]: t
                  - generic [ref=e404]: ","
                  - generic [ref=e405]: clip
                  - generic: ⁡
                  - generic [ref=e406]: (
                  - generic [ref=e407]:
                    - generic [ref=e408]: r
                    - generic [ref=e409]: t
                  - generic [ref=e410]: (
                  - generic [ref=e411]: θ
                  - generic [ref=e412]: )
                  - generic [ref=e413]: ","
                  - generic [ref=e414]: "1"
                  - generic [ref=e415]: −
                  - generic [ref=e416]: ϵ
                  - generic [ref=e417]: ","
                  - generic [ref=e418]: "1"
                  - generic [ref=e419]: +
                  - generic [ref=e420]: ϵ
                  - generic [ref=e421]: )
                  - generic [ref=e422]:
                    - generic [ref=e423]:
                      - generic [ref=e424]: A
                      - generic [ref=e425]: ^
                    - generic [ref=e426]: t
                  - generic [ref=e427]: )
                - generic [ref=e428]: .
            - generic [aria-hidden] [ref=e429]:
              - generic [ref=e430]:
                - generic [ref=e431]:
                  - text: L
                  - generic [ref=e432]: clip
                - text: (θ) =
              - generic [ref=e439]:
                - generic [ref=e444]:
                  - generic [ref=e445]: B
                  - generic [ref=e447]: "1"
                - generic [ref=e454]:
                  - generic [ref=e455]: t=1
                  - generic [ref=e457]: ∑
                  - generic [ref=e458]: B
                - text: min
                - generic [ref=e462]:
                  - generic [ref=e463]: (
                  - generic [ref=e464]:
                    - text: r
                    - generic [ref=e465]: t
                  - text: (θ)
                  - generic [ref=e473]:
                    - generic [ref=e474]: A
                    - generic [ref=e481]: t
                  - text: ","
                  - generic [ref=e489]: clip
                  - text: (
                  - generic [ref=e490]:
                    - text: r
                    - generic [ref=e491]: t
                  - text: (θ), 1 − ϵ, 1 + ϵ)
                  - generic [ref=e499]:
                    - generic [ref=e500]: A
                    - generic [ref=e507]: t
                  - generic [ref=e515]: )
                - text: .
          - paragraph [ref=e516]:
            - text: The minimum makes each contribution no greater than its unclipped rA. This lower-bound relation concerns the unclipped surrogate, not arbitrary true return. Multi-step objectives also require explicit state-sampling, discount and advantage conventions; the program uses a one-step task to keep those approximations out of its loop.
            - link "Original Eq. 7" [ref=e517] [cursor=pointer]:
              - /url: https://arxiv.org/pdf/1707.06347v2
          - paragraph [ref=e518]: "Writing one contribution as ell and resolving the sign of A gives:"
          - generic [ref=e520]:
            - math [ref=e522]:
              - generic [ref=e524]:
                - generic [ref=e525]: ℓ
                - generic [ref=e526]: (
                - generic [ref=e527]: r
                - generic [ref=e528]: ","
                - generic [ref=e529]: A
                - generic [ref=e530]: )
                - generic [ref=e531]: =
                - generic [ref=e532]:
                  - generic [ref=e533]: "{"
                  - generic [ref=e534]:
                    - generic [ref=e535]:
                      - generic [ref=e538]:
                        - generic [ref=e539]: A
                        - generic [ref=e540]: min
                        - generic: ⁡
                        - generic [ref=e541]: (
                        - generic [ref=e542]: r
                        - generic [ref=e543]: ","
                        - generic [ref=e544]: "1"
                        - generic [ref=e545]: +
                        - generic [ref=e546]: ϵ
                        - generic [ref=e547]: )
                        - generic [ref=e548]: ","
                      - generic [ref=e551]:
                        - generic [ref=e552]: A
                        - generic [ref=e553]: ≥
                        - generic [ref=e554]: "0"
                        - generic [ref=e555]: ","
                    - generic [ref=e556]:
                      - generic [ref=e559]:
                        - generic [ref=e560]: A
                        - generic [ref=e561]: max
                        - generic: ⁡
                        - generic [ref=e562]: (
                        - generic [ref=e563]: r
                        - generic [ref=e564]: ","
                        - generic [ref=e565]: "1"
                        - generic [ref=e566]: −
                        - generic [ref=e567]: ϵ
                        - generic [ref=e568]: )
                        - generic [ref=e569]: ","
                      - generic [ref=e572]:
                        - generic [ref=e573]: A
                        - generic [ref=e574]: <
                        - generic [ref=e575]: "0."
            - generic [aria-hidden] [ref=e576]:
              - generic [ref=e577]: ℓ(r, A) =
              - generic [ref=e579]:
                - generic [ref=e580]: "{"
                - generic [ref=e582]:
                  - generic [ref=e586]:
                    - generic [ref=e587]: A min(r, 1 + ϵ),
                    - generic [ref=e588]: A max(r, 1 − ϵ),
                  - generic [ref=e595]:
                    - generic [ref=e596]: A ≥ 0,
                    - generic [ref=e597]: A < 0.
          - paragraph [ref=e601]: Positive advantage favors higher action probability, so exceeding the upper ratio flattens the contribution; decreasing probability still hurts. Negative advantage favors lower probability, so going below the lower ratio flattens the contribution; increasing that probability remains penalized. For A=−2, ratio 1.3 and epsilon 0.2, the contribution is min(−2.6,−2.4)=−2.6, not−2.4.
          - paragraph [ref=e602]: "Away from a kink, the unflattened branch differentiates through the ratio; the flattened branch contributes zero sample gradient:"
          - generic [ref=e604]:
            - math [ref=e606]:
              - generic [ref=e608]:
                - generic [ref=e609]:
                  - generic [ref=e610]: ∇
                  - generic [ref=e611]: θ
                - generic [ref=e612]: ℓ
                - generic [ref=e613]: =
                - generic [ref=e614]:
                  - generic [ref=e615]: "{"
                  - generic [ref=e616]:
                    - generic [ref=e617]:
                      - generic [ref=e620]:
                        - generic [ref=e621]: "0"
                        - generic [ref=e622]: ","
                      - generic [ref=e625]:
                        - generic [ref=e626]: A
                        - generic [ref=e627]: ">"
                        - generic [ref=e628]: "0"
                        - generic [ref=e629]: ","
                        - generic [ref=e630]: r
                        - generic [ref=e631]: ">"
                        - generic [ref=e632]: "1"
                        - generic [ref=e633]: +
                        - generic [ref=e634]: ϵ
                        - generic [ref=e635]: or
                        - generic [ref=e636]: A
                        - generic [ref=e637]: <
                        - generic [ref=e638]: "0"
                        - generic [ref=e639]: ","
                        - generic [ref=e640]: r
                        - generic [ref=e641]: <
                        - generic [ref=e642]: "1"
                        - generic [ref=e643]: −
                        - generic [ref=e644]: ϵ
                        - generic [ref=e645]: ","
                    - generic [ref=e646]:
                      - generic [ref=e649]:
                        - generic [ref=e650]: A
                        - generic [ref=e651]: r
                        - generic [ref=e652]:
                          - generic [ref=e653]: ∇
                          - generic [ref=e654]: θ
                        - generic [ref=e655]: log
                        - generic: ⁡
                        - generic [ref=e656]:
                          - generic [ref=e657]: π
                          - generic [ref=e658]: θ
                        - generic [ref=e659]: (
                        - generic [ref=e660]: a
                        - generic [ref=e661]: ∣
                        - generic [ref=e662]: s
                        - generic [ref=e663]: )
                        - generic [ref=e664]: ","
                      - generic [ref=e667]:
                        - generic [ref=e668]: otherwise
                        - generic [ref=e669]: .
            - generic [aria-hidden] [ref=e670]:
              - generic [ref=e671]:
                - generic [ref=e672]:
                  - text: ∇
                  - generic [ref=e673]: θ
                - text: ℓ =
              - generic [ref=e682]:
                - generic [ref=e683]: "{"
                - generic [ref=e685]:
                  - generic [ref=e689]:
                    - generic [ref=e690]: 0,
                    - generic [ref=e691]:
                      - text: Ar
                      - generic [ref=e692]:
                        - text: ∇
                        - generic [ref=e693]: θ
                      - generic [ref=e701]: log
                      - generic [ref=e702]:
                        - text: π
                        - generic [ref=e703]: θ
                      - text: (a ∣ s),
                  - generic [ref=e717]:
                    - generic [ref=e718]:
                      - text: A > 0, r > 1 + ϵ
                      - generic [ref=e721]: or
                      - text: A < 0, r < 1 − ϵ,
                    - generic [ref=e724]:
                      - generic [ref=e725]: otherwise
                      - text: .
          - paragraph [ref=e729]:
            - text: At a kink the function need not be differentiable. The program chooses the slope from the unclipped side and checks finite differences away from kinks. Zero advantage always contributes zero. Entropy bonuses, value losses and shared networks can be added separately; they are not automatically part of this clipping term. The referenced Spinning Up policy loss does not add entropy, although entropy is logged.
            - link "Implementation check" [ref=e730] [cursor=pointer]:
              - /url: https://github.com/openai/spinningup/blob/038665d62d569055401d91856abb287263096178/docs/algorithms/ppo.rst
          - paragraph [ref=e731]: "Take a Bernoulli logit theta with old theta0=0 and a batch containing just action 1 with advantage 1. Its score is 0.5. One step with learning rate 10 gives:"
          - generic [ref=e733]:
            - math [ref=e735]:
              - generic [ref=e737]:
                - generic [ref=e738]:
                  - generic [ref=e739]: θ
                  - generic [ref=e740]:
                    - generic [ref=e741]: "n"
                    - generic [ref=e742]: e
                    - generic [ref=e743]: w
                - generic [ref=e744]: =
                - generic [ref=e745]: "0"
                - generic [ref=e746]: +
                - generic [ref=e747]: "10"
                - generic [ref=e748]: ×
                - generic [ref=e749]: "0.5"
                - generic [ref=e750]: =
                - generic [ref=e751]: "5"
                - generic [ref=e752]: ","
                - generic [ref=e753]:
                  - generic [ref=e754]: r
                  - generic [ref=e755]:
                    - generic [ref=e756]: "n"
                    - generic [ref=e757]: e
                    - generic [ref=e758]: w
                - generic [ref=e759]: =
                - generic [ref=e760]:
                  - generic [ref=e761]:
                    - generic [ref=e762]: sigmoid
                    - generic: ⁡
                    - generic [ref=e763]: (
                    - generic [ref=e764]: "5"
                    - generic [ref=e765]: )
                  - generic [ref=e766]: "0.5"
                - generic [ref=e767]: ≈
                - generic [ref=e768]: "1.986614"
                - generic [ref=e769]: ">"
                - generic [ref=e770]: 1.2.
            - generic [aria-hidden] [ref=e771]:
              - generic [ref=e772]:
                - generic [ref=e773]:
                  - text: θ
                  - generic [ref=e774]: new
                - text: =
              - generic [ref=e784]: 0 +
              - generic [ref=e785]: 10 ×
              - generic [ref=e786]: 0.5 =
              - generic [ref=e787]:
                - text: 5,
                - generic [ref=e788]:
                  - text: r
                  - generic [ref=e789]: new
                - text: =
              - generic [ref=e799]:
                - generic [ref=e804]:
                  - generic [ref=e805]: "0.5"
                  - generic [ref=e807]:
                    - generic [ref=e808]: sigmoid
                    - text: (5)
                - text: ≈
              - generic [ref=e812]: 1.986614 >
              - generic [ref=e813]: 1.2.
          - paragraph [ref=e814]: The gradient was computed at the old point before entering the flat region. The update does not automatically stop at the boundary. A subsequently zero sample gradient also does not restore the overshot parameters.
          - paragraph [ref=e815]: "KL stopping is an additional check. We can calculate exact old||new KL here; a common sample estimate averages old-data log-probability differences:"
          - generic [ref=e817]:
            - math [ref=e819]:
              - generic [ref=e821]:
                - generic [ref=e822]:
                  - generic [ref=e823]: D
                  - generic [ref=e824]:
                    - generic [ref=e825]: K
                    - generic [ref=e826]: L
                - generic [ref=e827]: (
                - generic [ref=e828]:
                  - generic [ref=e829]: π
                  - generic [ref=e830]: "0"
                - generic [ref=e831]: ∥
                - generic [ref=e832]:
                  - generic [ref=e833]: π
                  - generic [ref=e834]: θ
                - generic [ref=e835]: )
                - generic [ref=e836]: =
                - generic [ref=e837]:
                  - generic [ref=e838]: E
                  - generic [ref=e839]:
                    - generic [ref=e840]: a
                    - generic [ref=e841]: ∼
                    - generic [ref=e842]:
                      - generic [ref=e843]: π
                      - generic [ref=e844]: "0"
                - generic [ref=e845]: "["
                - generic [ref=e846]: log
                - generic: ⁡
                - generic [ref=e847]:
                  - generic [ref=e848]: π
                  - generic [ref=e849]: "0"
                - generic [ref=e850]: (
                - generic [ref=e851]: a
                - generic [ref=e852]: )
                - generic [ref=e853]: −
                - generic [ref=e854]: log
                - generic: ⁡
                - generic [ref=e855]:
                  - generic [ref=e856]: π
                  - generic [ref=e857]: θ
                - generic [ref=e858]: (
                - generic [ref=e859]: a
                - generic [ref=e860]: )
                - generic [ref=e861]: "]"
                - generic [ref=e862]: ","
                - generic [ref=e863]:
                  - generic [ref=e864]: D
                  - generic [ref=e865]: ^
                - generic [ref=e866]: =
                - generic [ref=e867]:
                  - generic [ref=e868]: "1"
                  - generic [ref=e869]: B
                - generic [ref=e870]:
                  - generic [ref=e871]: ∑
                  - generic [ref=e872]: t
                - generic [ref=e873]: "["
                - generic [ref=e874]: log
                - generic: ⁡
                - generic [ref=e875]:
                  - generic [ref=e876]: π
                  - generic [ref=e877]: "0"
                - generic [ref=e878]: (
                - generic [ref=e879]:
                  - generic [ref=e880]: a
                  - generic [ref=e881]: t
                - generic [ref=e882]: )
                - generic [ref=e883]: −
                - generic [ref=e884]: log
                - generic: ⁡
                - generic [ref=e885]:
                  - generic [ref=e886]: π
                  - generic [ref=e887]: θ
                - generic [ref=e888]: (
                - generic [ref=e889]:
                  - generic [ref=e890]: a
                  - generic [ref=e891]: t
                - generic [ref=e892]: )
                - generic [ref=e893]: "]"
                - generic [ref=e894]: .
            - generic [aria-hidden] [ref=e895]:
              - generic [ref=e896]:
                - generic [ref=e897]:
                  - text: D
                  - generic [ref=e898]: KL
                - text: (
                - generic [ref=e908]:
                  - text: π
                  - generic [ref=e909]: "0"
                - text: ∥
                - generic [ref=e917]:
                  - text: π
                  - generic [ref=e918]: θ
                - text: ) =
              - generic [ref=e926]:
                - generic [ref=e927]:
                  - text: E
                  - generic [ref=e933]:
                    - text: a∼
                    - generic [ref=e934]:
                      - text: π
                      - generic [ref=e935]: "0"
                - text: "["
                - generic [ref=e946]: log
                - generic [ref=e947]:
                  - text: π
                  - generic [ref=e948]: "0"
                - text: (a) −
              - generic [ref=e956]:
                - generic [ref=e957]: log
                - generic [ref=e958]:
                  - text: π
                  - generic [ref=e959]: θ
                - text: (a)],
                - generic [ref=e967]: D
                - text: =
              - generic [ref=e974]:
                - generic [ref=e979]:
                  - generic [ref=e980]: B
                  - generic [ref=e982]: "1"
                - generic [ref=e989]:
                  - generic [ref=e990]: t
                  - generic [ref=e991]: ∑
                - text: "["
                - generic [ref=e995]: log
                - generic [ref=e996]:
                  - text: π
                  - generic [ref=e997]: "0"
                - text: (
                - generic [ref=e1005]:
                  - text: a
                  - generic [ref=e1006]: t
                - text: ) −
              - generic [ref=e1014]:
                - generic [ref=e1015]: log
                - generic [ref=e1016]:
                  - text: π
                  - generic [ref=e1017]: θ
                - text: (
                - generic [ref=e1025]:
                  - text: a
                  - generic [ref=e1026]: t
                - text: )].
          - paragraph [ref=e1034]: True KL is nonnegative, but a finite-sample estimate can be negative. Checking before each gradient step and stopping when over the limit preserves any overshoot from the preceding step. Restoring parameters requires a separate rollback or line search; stopping alone is not a hard guarantee.
          - heading "Keep one denominator throughout a batch" [level=2] [ref=e1035]
          - paragraph [ref=e1036]: The standard-library program uses a one-step Bernoulli bandit whose reward equals its action. Each cycle samples 64 records, stores old log probabilities and advantages, and performs at most 10 updates. It runs 30 cycles for seeds 0–7. To isolate policy optimization, the baseline is the known old value p_old rather than a trained critic. There is no advantage normalization, entropy bonus or value loss.
          - generic [ref=e1037]:
            - code [ref=e1038]:
              - generic [ref=e1039]: "\"\"\"PPO-Clip on a sampled Bernoulli bandit with a fixed old-policy batch."
              - generic [ref=e1040]: Known value p_old supplies the baseline, isolating the policy update mechanics.
              - generic [ref=e1041]: Exact KL stopping is a teaching convenience; an overshoot is not rolled back.
              - generic [ref=e1042]: "\"\"\""
              - generic [ref=e1043]: import json
              - generic [ref=e1044]: import math
              - generic [ref=e1045]: import random
              - generic [ref=e1046]: "def sigmoid(x):"
              - generic [ref=e1047]: "if not math.isfinite(x):"
              - generic [ref=e1048]: raise ValueError('finite logit required')
              - generic [ref=e1049]: return 1/(1+math.exp(-x)) if x >= 0 else math.exp(x)/(1+math.exp(x))
              - generic [ref=e1050]: "def softplus(x):"
              - generic [ref=e1051]: return max(x, 0.)+math.log1p(math.exp(-abs(x)))
              - generic [ref=e1052]: "def log_probability(theta, action):"
              - generic [ref=e1053]: "if action not in (0, 1):"
              - generic [ref=e1054]: raise ValueError('binary action required')
              - generic [ref=e1055]: sigmoid(theta)
              - generic [ref=e1056]: return -softplus(-theta) if action else -softplus(theta)
              - generic [ref=e1057]: "def clipped_term(ratio, advantage, epsilon=0.2):"
              - generic [ref=e1058]: "if not math.isfinite(ratio) or ratio < 0 or not math.isfinite(advantage) or not 0 < epsilon < 1:"
              - generic [ref=e1059]: raise ValueError('finite nonnegative ratio, finite advantage and epsilon in (0,1) required')
              - generic [ref=e1060]: clipped = max(1-epsilon, min(1+epsilon, ratio))
              - generic [ref=e1061]: return min(ratio*advantage, clipped*advantage)
              - generic [ref=e1062]: "def objective_gradient(theta, rows, epsilon=0.2):"
              - generic [ref=e1063]: "\"\"\"Rows are (action, old log-probability, fixed advantage)."
              - generic [ref=e1064]: At the clipping kink this chooses the slope from the unclipped side.
              - generic [ref=e1065]: It does not differentiate through the old policy or the advantage.
              - generic [ref=e1066]: "\"\"\""
              - generic [ref=e1067]: "if not rows:"
              - generic [ref=e1068]: raise ValueError('nonempty on-policy batch required')
              - generic [ref=e1069]: p, total, grad = sigmoid(theta), 0., 0.
              - generic [ref=e1070]: "for action, old_logp, advantage in rows:"
              - generic [ref=e1071]: "if not math.isfinite(old_logp) or old_logp > 0:"
              - generic [ref=e1072]: raise ValueError('finite nonpositive old log-probability required')
              - generic [ref=e1073]: ratio = math.exp(log_probability(theta, action)-old_logp)
              - generic [ref=e1074]: total += clipped_term(ratio, advantage, epsilon)
              - generic [ref=e1075]: flat = (advantage > 0 and ratio > 1+epsilon) or (advantage < 0 and ratio < 1-epsilon)
              - generic [ref=e1076]: "if not flat:"
              - generic [ref=e1077]: grad += advantage*ratio*(action-p)
              - generic [ref=e1078]: return total/len(rows), grad/len(rows)
              - generic [ref=e1079]: "def collect(theta, rng, size=64):"
              - generic [ref=e1080]: "if size < 1:"
              - generic [ref=e1081]: raise ValueError('positive batch size required')
              - generic [ref=e1082]: p = sigmoid(theta)
              - generic [ref=e1083]: return tuple((action, log_probability(theta, action), action-p)
              - generic [ref=e1084]: for action in (int(rng.random() < p) for _ in range(size)))
              - generic [ref=e1085]: "def old_new_kl(old, new):"
              - generic [ref=e1086]: p = sigmoid(old)
              - generic [ref=e1087]: sigmoid(new)
              - generic [ref=e1088]: return softplus(new)-softplus(old)-p*(new-old)
              - generic [ref=e1089]: "def update(old, rows, epochs=10, lr=1., epsilon=0.2, target_kl=0.02):"
              - generic [ref=e1090]: "if epochs < 0 or not math.isfinite(lr) or lr <= 0 or not math.isfinite(target_kl) or target_kl <= 0:"
              - generic [ref=e1091]: raise ValueError('nonnegative epochs, positive finite learning rate and KL target required')
              - generic [ref=e1092]: "if any(abs(log_probability(old, a)-lp) > 1e-12 for a, lp, _ in rows):"
              - generic [ref=e1093]: raise ValueError('batch old probabilities do not match the old policy')
              - generic [ref=e1094]: theta, steps = old, 0
              - generic [ref=e1095]: "for _ in range(epochs):"
              - generic [ref=e1096]: "if old_new_kl(old, theta) > target_kl:"
              - generic [ref=e1097]: break
              - generic [ref=e1098]: _, grad = objective_gradient(theta, rows, epsilon)
              - generic [ref=e1099]: theta += lr*grad
              - generic [ref=e1100]: steps += 1
              - generic [ref=e1101]: ratios = [math.exp(log_probability(theta, a)-lp) for a, lp, _ in rows]
              - generic [ref=e1102]: "return theta, {'steps': steps, 'kl': old_new_kl(old, theta),"
              - generic [ref=e1103]: "'min_ratio': min(ratios), 'max_ratio': max(ratios)}"
              - generic [ref=e1104]: "def train(seed=0, cycles=30):"
              - generic [ref=e1105]: "if cycles < 0:"
              - generic [ref=e1106]: raise ValueError('nonnegative cycles required')
              - generic [ref=e1107]: rng, theta, history = random.Random(seed), 0., []
              - generic [ref=e1108]: "for _ in range(cycles):"
              - generic [ref=e1109]: old = theta
              - generic [ref=e1110]: rows = collect(old, rng)
              - generic [ref=e1111]: theta, report = update(old, rows)
              - generic [ref=e1112]: history.append(report)
              - generic [ref=e1113]: "return {'seed': seed, 'return': sigmoid(theta), 'logit': theta,"
              - generic [ref=e1114]: "'overshoot_cycles': sum(row['kl'] > 0.02 for row in history),"
              - generic [ref=e1115]: "'last_batch': history[-1] if history else None}"
              - generic [ref=e1116]: "def main():"
              - generic [ref=e1117]: runs = [train(seed) for seed in range(8)]
              - generic [ref=e1118]: theta, overshoot = update(0., ((1, -math.log(2.), 1.),), lr=10., epochs=10)
              - generic [ref=e1119]: "print(json.dumps({'initial_return': 0.5, 'runs': runs,"
              - generic [ref=e1120]: "'failures_below_0_9': [r['seed'] for r in runs if r['return'] < 0.9],"
              - generic [ref=e1121]: "'one_step_overshoot': dict(overshoot, logit=theta),"
              - generic [ref=e1122]: "'sign_cases': {str(a): [clipped_term(r, a) for r in (0.7, 1., 1.3)]"
              - generic [ref=e1123]: "for a in (-2., 0., 2.)}}, indent=2))"
              - generic [ref=e1124]: "if __name__ == '__main__':"
              - generic [ref=e1125]: main()
            - button "Copy" [ref=e1126] [cursor=pointer]
          - group [ref=e1127]:
            - generic "Inspect the complete recorded output" [ref=e1128]
          - paragraph [ref=e1129]: Normal training uses learning rate 1 and exact-KL stopping threshold 0.02. Checks happen before the next update, without rollback. Eight final expected returns are approximately 0.9933–0.9965, all above the preset 0.9 check threshold. Output retains each seed’s number of overshoot cycles. The separate rate 10 counterexample stops after one update yet keeps theta=5, ratio about 1.9866 and KL about 1.8136.
          - paragraph [ref=e1130]: Only new data collection refreshes the old policy. Recomputing the old denominator every optimization epoch would keep resetting ratios toward 1 while the data still came from the original policy. With one scalar parameter, B samples and K updates cost O(KB) time and O(B) batch space. Multi-parameter networks add forward, backward and optimizer-state costs. Minibatching, epoch counts and KL-estimation choices should be recorded.
          - heading "Clipping leaves several policy-optimization problems open" [level=2] [ref=e1131]
          - paragraph [ref=e1132]: Clipping alters part of a sample surrogate’s gradient. It does not guarantee ratio, KL or true-return bounds. Uncovered state-action pairs have no corresponding sample constraint, wrong advantages can label harmful actions as favorable, and shared parameters allow other samples to move an action even when its own contribution is flat.
          - paragraph [ref=e1133]:
            - text: The true baseline is easy to obtain in this one-step task. Multi-step PPO commonly uses a value network and
            - link "GAE" [ref=e1134] [cursor=pointer]:
              - /url: /en/catalogue/?topic=advantage-estimation/
            - text: ", requiring separate treatment of critic error, fragment boundaries and training objectives. The PPO paper also proposes adaptive KL penalties, distinct from PPO-Clip. Implementations named PPO need not share the same loss and update procedure."
            - link "Two variants" [ref=e1135] [cursor=pointer]:
              - /url: https://arxiv.org/pdf/1707.06347v2
          - heading "Calculate the contribution before judging its gradient" [level=2] [ref=e1136]
          - list [ref=e1137]:
            - listitem [ref=e1138]:
              - text: With advantage 2, ratio 1.3 and epsilon 0.2, what are the contribution and local gradient?
              - strong [ref=e1139]: "Answer:"
              - text: "The contribution is 2.4 and the sample gradient is zero away from the kink: its favorable-direction threshold has been exceeded. Other samples can still update shared parameters."
            - listitem [ref=e1140]:
              - text: With advantage−2 and ratios 0.7,1,1.3, what are the contributions?
              - strong [ref=e1141]: "Answer:"
              - text: −1.6,−2,−2.6. A favorable decrease below the lower threshold is flattened; increasing the harmful action’s probability remains penalized.
            - listitem [ref=e1142]:
              - text: What changes if old log probabilities are replaced after every epoch?
              - strong [ref=e1143]: "Answer:"
              - text: The denominator’s reference moves and ratios keep returning toward 1, although the data came from the original policy. The fixed-batch surrogate and clipping interpretation no longer apply.
            - listitem [ref=e1144]:
              - text: Does a negative approximate KL in a training log prove an implementation error?
              - strong [ref=e1145]: "Answer:"
              - text: Not alone. True KL is nonnegative, but a finite old-sample mean of log differences can be negative. Inspect sampling distribution, direction, sample size and frozen old probabilities. When exact summation is available, compare against true KL.
          - heading "Check version identity and formula indices" [level=2] [ref=e1146]
          - paragraph [ref=e1147]:
            - text: PPO first appeared 2017-07-20. This reading uses arXiv v2 dated 2017-08-28, PDF 1–5, with 3/5 viewed. On PDF 5, the last reward/residual exponents in Eqs. 10/11 are printed as T−t+1. Expanding through indexT−1 gives T−t−1; the bootstrap exponent T−t remains correct. Our GAE example independently checks finite sums against recurrence rather than copying that typo. Later performance tables and benchmarks were not reproduced.
            - link "Original method" [ref=e1148] [cursor=pointer]:
              - /url: https://arxiv.org/pdf/1707.06347v2
          - paragraph [ref=e1149]:
            - text: Spinning Up commit 038665d, PPO documentation 1–139 and PyTorch code 1–86,224–289,302–328 support the buffer, frozen-probability and stopping discussion. Its sampled approximate KL differs from our exactly enumerable KL. No upstream code was executed or copied.
            - link "Implementation reference" [ref=e1150] [cursor=pointer]:
              - /url: https://github.com/openai/spinningup/blob/038665d62d569055401d91856abb287263096178/docs/algorithms/ppo.rst
        - region "Knowledge check" [ref=e1153]:
          - heading "Make a prediction, then check" [level=2] [ref=e1154]
          - paragraph [ref=e1155]: With epsilon=0.2, advantage=-2 and ratio=1.3, what is the clipped contribution?
          - group "Choose one answer" [ref=e1156]:
            - generic [ref=e1158]:
              - radio "-2.6, because min retains the harmful-direction penalty." [ref=e1159]
              - text: "-2.6, because min retains the harmful-direction penalty."
            - generic [ref=e1160]:
              - radio "-2.4, because every ratio becomes1.2." [ref=e1161]
              - text: "-2.4, because every ratio becomes1.2."
            - generic [ref=e1162]:
              - radio "0, because every out-of-range gradient is zero." [ref=e1163]
              - text: 0, because every out-of-range gradient is zero.
          - button "Check answer" [disabled] [ref=e1164]
        - generic [ref=e1165]:
          - heading "Learning objectives" [level=2] [ref=e1166]
          - list [ref=e1167]:
            - listitem [ref=e1168]: Compute the clipped surrogate and gradient for either advantage sign, separating favorable and harmful directions.
            - listitem [ref=e1169]: Freeze old probabilities and advantages within a batch and explain why stopping does not undo an earlier overshoot.
          - heading "Prerequisites & connections" [level=2] [ref=e1170]
          - list [ref=e1171]:
            - listitem [ref=e1172]:
              - link "Policy gradients" [ref=e1173] [cursor=pointer]:
                - /url: /en/wiki/policy-gradients/
            - listitem [ref=e1174]:
              - link "Advantage estimation" [ref=e1175] [cursor=pointer]:
                - /url: /en/wiki/advantage-estimation/
          - link "Explore related knowledge →" [ref=e1176] [cursor=pointer]:
            - /url: /en/graph/?topic=ppo
        - generic [ref=e1177]:
          - heading "References" [level=2] [ref=e1178]
          - list [ref=e1179]:
            - listitem [ref=e1180]:
              - link "Proximal Policy Optimization Algorithms — arXiv v2 methods" [ref=e1181] [cursor=pointer]:
                - /url: https://arxiv.org/pdf/1707.06347v2
              - text: John Schulman; Filip Wolski; Prafulla Dhariwal; Alec Radford; Oleg Klimov · 2017
            - listitem [ref=e1182]:
              - link "Spinning Up — scoped PPO documentation and PyTorch buffer/update" [ref=e1183] [cursor=pointer]:
                - /url: https://github.com/openai/spinningup/blob/038665d62d569055401d91856abb287263096178/docs/algorithms/ppo.rst
              - text: OpenAI; Joshua Achiam and contributors · 2020
          - paragraph [ref=e1184]: "Version1 · Editorial status: Recorded technical checks completed"
          - group [ref=e1185]:
            - generic "View technical check record (AI)" [ref=e1186]
        - generic [ref=e1187]:
          - paragraph [ref=e1188]: Related topics
          - navigation "Related topics" [ref=e1189]:
            - link "Advantage estimation →" [ref=e1190] [cursor=pointer]:
              - /url: /en/wiki/advantage-estimation/
            - link "Trust region policy optimization →" [ref=e1191] [cursor=pointer]:
              - /url: /en/wiki/trpo/
      - complementary [ref=e1192]:
        - heading "On this page" [level=2] [ref=e1193]
        - link "Intuition" [ref=e1194] [cursor=pointer]:
          - /url: "#intuition"
        - link "Mathematics & method" [ref=e1195] [cursor=pointer]:
          - /url: "#theory"
        - link "Implementation" [ref=e1196] [cursor=pointer]:
          - /url: "#implementation"
        - link "Limitations" [ref=e1197] [cursor=pointer]:
          - /url: "#limitations"
        - link "Exercises" [ref=e1198] [cursor=pointer]:
          - /url: "#exercises"
        - link "Research connections" [ref=e1199] [cursor=pointer]:
          - /url: "#research"
        - link "Prerequisites" [ref=e1200] [cursor=pointer]:
          - /url: "#prerequisites"
        - link "References" [ref=e1201] [cursor=pointer]:
          - /url: "#references"
        - generic [ref=e1202]:
          - paragraph [ref=e1203]: Source material
          - link "Proximal Policy Optimization Algorithms — arXiv v2 methods ↗" [ref=e1204] [cursor=pointer]:
            - /url: https://arxiv.org/pdf/1707.06347v2
    - generic [ref=e1205]:
      - generic [ref=e1206]: Work in progress · 710 readable articles · Edition cutoff 2026-09-04
      - link "View coverage & editorial status →" [ref=e1207] [cursor=pointer]:
        - /url: /en/edition/
```

# Test source

```ts
  1  | import { test, expect } from '@playwright/test';
  2  | import { readFileSync } from 'node:fs';
  3  | 
  4  | const audit = JSON.parse(readFileSync('editorial/pending-015/spacing-evidence-015b/ast-audit.json', 'utf8')) as {
  5  |   changes: { path: string; before: string; after: string }[];
  6  | };
  7  | const topics = [...new Set(audit.changes.map(row => row.path.split('/').at(-1)!.replace('.mdx', '')))];
  8  | 
  9  | for (const slug of topics) {
  10 |   test(`English whitespace preserves ${slug} reading, code and formula payloads`, async ({ page }) => {
  11 |     const errors: string[] = [];
  12 |     page.on('pageerror', e => errors.push(e.message));
  13 |     page.on('console', m => { if (['error', 'warning'].includes(m.type())) errors.push(m.text()); });
  14 |     const response = await page.goto(`/en/wiki/${slug}/`);
  15 |     expect(response?.status()).toBe(200);
  16 |     await expect(page.locator('h1')).not.toHaveText('');
  17 |     expect(await page.title()).toContain(await page.locator('h1').innerText());
  18 |     await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
  19 |     const prose = await page.locator('.article-prose').textContent();
  20 |     for (const change of audit.changes.filter(row => row.path.endsWith(`/${slug}.mdx`))) {
> 21 |       expect(prose).toContain(change.after);
     |                     ^ Error: expect(received).toContain(expected) // indexOf
  22 |     }
  23 |     const source = readFileSync(`src/content/articles/en/${slug}.mdx`, 'utf8');
  24 |     const programs = [...source.matchAll(/```python\n([\s\S]*?)\n```/g)].map(m => m[1]);
  25 |     const renderedPrograms = await page.locator('.article-prose pre[data-language="python"] code').allTextContents();
  26 |     expect(renderedPrograms.map(p => p.trimEnd())).toEqual(programs.map(p => p.trimEnd()));
  27 |     const annotations = await page.locator('.article-prose annotation[encoding="application/x-tex"]').allTextContents();
  28 |     for (const tex of annotations) expect(source).toContain(tex.trim());
  29 |     for (const width of [390, 1536]) {
  30 |       await page.setViewportSize({ width, height: 1050 });
  31 |       expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  32 |       if (['policy-gradients', 'trpo'].includes(slug)) {
  33 |         await page.screenshot({ path: `/tmp/aiwiki-015b-spacing-${slug}-${width}.png` });
  34 |       }
  35 |     }
  36 |     await page.locator('[data-language-switch]').click();
  37 |     await expect(page).toHaveURL(new RegExp(`/zh/wiki/${slug}/$`));
  38 |     await expect(page.locator('h1')).not.toHaveText('');
  39 |     await page.locator('[data-language-switch]').click();
  40 |     await expect(page).toHaveURL(new RegExp(`/en/wiki/${slug}/$`));
  41 |     await page.locator('.article-tabs a[href="#theory"]').focus();
  42 |     await page.keyboard.press('Enter');
  43 |     await expect(page).toHaveURL(new RegExp(`/en/wiki/${slug}/#theory$`));
  44 |     expect(errors).toEqual([]);
  45 |   });
  46 | }
  47 | 
```