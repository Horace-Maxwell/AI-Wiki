# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: english-spacing.spec.ts >> English whitespace preserves policy-gradients reading, code and formula payloads
- Location: tests/e2e/english-spacing.spec.ts:10:3

# Error details

```
Error: expect(received).toContain(expected) // indexOf

Expected substring: "The outer gamma^t preserves the reward's time position in the start-state objective. Omitting it generally changes the expected update. Some implementations combine discounted advantages with uniform time sampling and an undiscounted update form; that approximation needs an explicit explanation rather than the claim that the exact derivation is unchanged. "
Received string:    "Four routes are enough to check a policy gradient
Consider a two-step game. The first action chooses a left or right branch; choosing right immediately costs 0.1. On the left, the second action earns 0.4 for action 0 and zero for action 1. On the right, action 1 earns 1 and action 0 earns zero. Discount the second reward by 0.9. Always choosing right and then 1 earns 0.8; always choosing left and then 0 earns 0.36. An initial policy need not know which route pays.
A value method estimates action values before using them to choose actions. A policy-gradient method adjusts the parameters of the action distribution directly. Increasing the probability of successful actions sounds reasonable, but assigning credit across decisions and differentiating a probability require a precise rule. Policy-gradient derivation
We use three Bernoulli logits: one at the start and one on each branch. There are only four possible trajectories, so enumeration, an analytic score estimator and finite differences can all check the same result. Start with Markov decision processes and the chain rule.
Four trajectories check the score gradient against finite differences; changing gamma changes the start-state objective.
Environment factors disappear from a derivative, not from the problem
Let tau be a trajectory of length T, rho the initial-state distribution, P the transition law and pi a differentiable stochastic policy. Assume the initial distribution, environment and reward mechanism do not directly depend on policy parameters and that policy support is fixed. Finite states and horizon make exchanging sums and derivatives valid here. The objective discounts rewards r_t from the start:
pθ(τ)=ρ(s0)∏t=0T−1πθ(at∣st)P(st+1∣st,at),Jγ(θ)=Eτ∼pθ ⁣[∑t=0T−1γtrt].p_\\theta(\\tau)=\\rho(s_0)\\prod_{t=0}^{T-1}\\pi_\\theta(a_t\\mid s_t)P(s_{t+1}\\mid s_t,a_t),\\qquad J_\\gamma(\\theta)=\\mathbb E_{\\tau\\sim p_\\theta}\\!\\left[\\sum_{t=0}^{T-1}\\gamma^t r_t\\right].pθ​(τ)=ρ(s0​)t=0∏T−1​πθ​(at​∣st​)P(st+1​∣st​,at​),Jγ​(θ)=Eτ∼pθ​​[t=0∑T−1​γtrt​].
Random rewards can also be included in the trajectory probability; their parameter-independent factors contribute no log derivative. Write the derivative of a probability as that probability times its log derivative, then expand the log of the product:
∇Jγ=E ⁣[Rγ(τ)∑t=0T−1∇log⁡πθ(at∣st)],Rγ=∑tγtrt.\\nabla J_\\gamma=\\mathbb E\\!\\left[R_\\gamma(\\tau)\\sum_{t=0}^{T-1}\\nabla\\log\\pi_\\theta(a_t\\mid s_t)\\right],\\qquad R_\\gamma=\\sum_t\\gamma^t r_t.∇Jγ​=E[Rγ​(τ)t=0∑T−1​∇logπθ​(at​∣st​)],Rγ​=t∑​γtrt​.
The environment still determines trajectory frequencies and rewards. This estimator simply avoids differentiating a transition model. An action cannot change rewards already realized. Conditional on the preceding history, its score has mean zero, so multiplying that score by a past reward contributes zero in expectation. Removing those terms gives reward-to-go:
Gt=∑k=tT−1γk−trk,∇Jγ=E ⁣[∑t=0T−1γt∇log⁡πθ(at∣st)Gt].G_t=\\sum_{k=t}^{T-1}\\gamma^{k-t}r_k,\\qquad
\\nabla J_\\gamma=\\mathbb E\\!\\left[\\sum_{t=0}^{T-1}\\gamma^t\\nabla\\log\\pi_\\theta(a_t\\mid s_t)G_t\\right].Gt​=k=t∑T−1​γk−trk​,∇Jγ​=E[t=0∑T−1​γt∇logπθ​(at​∣st​)Gt​].
The outer gamma^t preserves the reward’s time position in the start-state objective. Omitting it generally changes the expected update. Some implementations combine discounted advantages with uniform time sampling and an undiscounted update form; that approximation needs an explicit explanation rather than the claim that the exact derivation is unchanged. Discount conventions in practice
A baseline b_t may be subtracted if, conditional on state and time, it does not depend on the current sampled action. A baseline fitted on earlier data is held constant in the current differentiation:
∑aπθ(a∣s)∇log⁡πθ(a∣s)bt(s)=bt(s)∇∑aπθ(a∣s)=0.\\sum_a\\pi_\\theta(a\\mid s)\\nabla\\log\\pi_\\theta(a\\mid s)b_t(s)
=b_t(s)\\nabla\\sum_a\\pi_\\theta(a\\mid s)=0.a∑​πθ​(a∣s)∇logπθ​(a∣s)bt​(s)=bt​(s)∇a∑​πθ​(a∣s)=0.
Replacing G_t by G_t−b_t therefore preserves the expectation. It does not permit subtracting each action’s own observed return, which would erase the signal. The policy-gradient theorem also rewrites the trajectory sum using occupancy and action value. For an infinite horizon with gamma below 1 and bounded rewards, define the unnormalized discounted occupancy d_gamma:
dγπ(s)=∑t=0∞γtPr⁡π(st=s),∇Jγ=∑sdγπ(s)∑a∇πθ(a∣s)Qπ(s,a).d_\\gamma^\\pi(s)=\\sum_{t=0}^{\\infty}\\gamma^t\\Pr_\\pi(s_t=s),\\qquad
\\nabla J_\\gamma=\\sum_s d_\\gamma^\\pi(s)\\sum_a\\nabla\\pi_\\theta(a\\mid s)Q^\\pi(s,a).dγπ​(s)=t=0∑∞​γtπPr​(st​=s),∇Jγ​=s∑​dγπ​(s)a∑​∇πθ​(a∣s)Qπ(s,a).
Sampling from the normalized distribution(1−gamma)d_gamma requires the corresponding 1/(1−gamma) factor. Occupancy does depend on the policy; the derivation absorbs that dependence through the value recursion rather than adding a separate occupancy derivative to this expression. A finite horizon requires time-indexed Q or remaining time as part of the state. The theorem and occupancy definition
For p=sigmoid(theta), the Bernoulli action log-probability derivative is a−p. With all three parameters zero, each trajectory has probability 1/4. Enumeration gives:
∇θlog⁡πθ(a)=a−p,J0.9(0)=0.265,∇J0.9(0)=(0.0425,−0.045,0.1125).\\nabla_\\theta\\log\\pi_\\theta(a)=a-p,\\qquad
J_{0.9}(0)=0.265,\\qquad
\\nabla J_{0.9}(0)=(0.0425,-0.045,0.1125).∇θ​logπθ​(a)=a−p,J0.9​(0)=0.265,∇J0.9​(0)=(0.0425,−0.045,0.1125).
The negative left-branch component reduces the probability of its unrewarded action 1. The positive start component favors going right, while reflecting that the current right-branch policy earns the final reward only half the time.
Three calculations of one objective
This standard-library Python program enumerates four trajectories, sums score times relative return with the time weight, and independently perturbs each parameter for central finite differences. It uses theta=[0.2,−0.4,0.7]. Output also shows the incorrect omission of the outer discount and the effect of subtracting time baselines. Baselines should preserve the gradient; dropping the discount generally does not.
\"\"\"Exact policy gradients in a finite two-decision MDP; standard library only.\"\"\"
import itertools
import json
import math··
def sigmoid(x):
    if not math.isfinite(x):
        raise ValueError('finite logit required')
    return 1 / (1 + math.exp(-x)) if x >= 0 else math.exp(x) / (1 + math.exp(x))··
def trajectories(theta, gamma=0.9):
    if len(theta) != 3 or not 0 <= gamma <= 1:
        raise ValueError('three logits and gamma in [0,1] required')
    p = [sigmoid(x) for x in theta]
    for a0, a1 in itertools.product((0, 1), repeat=2):
        branch = 1 + a0
        prob = (p[0] if a0 else 1-p[0]) * (p[branch] if a1 else 1-p[branch])
        r0, r1 = -0.1*a0, (float(a1) if a0 else 0.4*(1-a1))
        score0, score1 = [a0-p[0], 0., 0.], [0., 0., 0.]
        score1[branch] = a1-p[branch]
        yield prob, (r0, r1), (score0, score1)··
def evaluate(theta, gamma=0.9, baseline=(0., 0.), outer_discount=True):
    \"\"\"Baselines are fixed by time, independent of sampled actions and theta.\"\"\"
    if len(baseline) != 2 or not all(math.isfinite(x) for x in baseline):
        raise ValueError('two finite time baselines required')
    value, gradient = 0., [0., 0., 0.]
    for prob, (r0, r1), scores in trajectories(theta, gamma):
        value += prob*(r0+gamma*r1)
        for t, ret in enumerate((r0+gamma*r1, r1)):
            weight = gamma**t if outer_discount else 1.
            for j in range(3):
                gradient[j] += prob*weight*scores[t][j]*(ret-baseline[t])
    return value, gradient··
def finite_difference(theta, gamma=0.9, h=1e-5):
    if not math.isfinite(h) or h <= 0:
        raise ValueError('positive finite difference step required')
    result = []
    for j in range(3):
        plus, minus = list(theta), list(theta)
        plus[j] += h
        minus[j] -= h
        result.append((evaluate(plus, gamma)[0]-evaluate(minus, gamma)[0])/(2*h))
    return result··
def main():
    theta = [0.2, -0.4, 0.7]
    value, gradient = evaluate(theta)
    print(json.dumps({'objective': 'E[r0 + 0.9*r1]', 'theta': theta,
                     'value': value, 'score_gradient': gradient,
                     'finite_difference': finite_difference(theta),
                     'missing_outer_discount': evaluate(theta, outer_discount=False)[1],
                     'with_time_baseline': evaluate(theta, baseline=(0.3, 0.7))[1]}, indent=2))··
if __name__ == '__main__':
    main()Copy
Inspect the complete recorded output{
  \"objective\": \"E[r0 + 0.9*r1]\",
  \"theta\": [
    0.2,
    -0.4,
    0.7
  ],
  \"value\": 0.37269289771466074,
  \"score_gradient\": [
    0.07075049290221774,
    -0.038936599024747415,
    0.10971474784054656
  ],
  \"finite_difference\": [
    0.07075049290039548,
    -0.03893659902276525,
    0.1097147478423821
  ],
  \"missing_outer_discount\": [
    0.07075049290221774,
    -0.0432628878052749,
    0.12190527537838508
  ],
  \"with_time_baseline\": [
    0.07075049290221772,
    -0.038936599024747415,
    0.10971474784054656
  ]
}Copy
Enumeration is cheap for T=2 and parameter dimension d=3. In general, A actions over T steps can produce A to the powerT trajectories. Accumulating scores from B sampled trajectories takes O(BTd) scalar work and O(d) accumulator space, in addition to policy computation and trajectory storage. Finite differences evaluate the objective again for each parameter: useful for small checks, unsuitable as a large-model training strategy.
A correct gradient estimate can still be noisy
One sampled trajectory may point toward lower true return; unbiasedness concerns its sampling expectation. Long episodes, rare rewards and nearly deterministic policies complicate estimation or exploration. Baselines, actor–critic methods and advantage estimators change the estimator with their own conditions. A baseline need not reduce variance in every problem; REINFORCE gives a counterexample.
Sutton and colleagues also study compatible function approximation: critic features must match policy scores and satisfy a particular weighted residual-orthogonality condition. Training an arbitrary value network beside the policy does not establish those conditions. Compatibility conditions Policy-dependent environment parameters, changing support or nonintegrable returns require revisiting the derivation.
Check the symbols against the routes·
Why is the left-branch gradient negative? Answer: Action 0 there earns 0.4; action 1 earns zero. Increasing that branch’s logit favors action 1 and reduces return. It is a different parameter from the start-state right-branch choice.
Set gamma to zero. What is the gradient at zero parameters? Answer: (−0.025,0,0). Only the immediate right-branch cost remains, with derivative−0.1 times 0.25. Both second-decision parameters cease to affect the objective.
Subtracting the actual G_t makes every gradient zero. Is that a valid baseline? Answer: Generally no. G_t depends on the current action, violating the baseline condition. The zero-mean score argument for a state baseline does not cover action-dependent returns.
How would you retain a reliable check with 100-step trajectories? Answer: Train by trajectory sampling while retaining a small enumerable environment for finite-difference and analytic comparisons. Tiny differences computed from independent random samples in the long environment may be dominated by sampling noise; control randomness and report estimation error.·
Read the trajectory derivation before the occupancy theorem
Spinning Up makes the log derivative, causal removal of terms and baseline argument accessible; its VPG documentation also explains the implementation’s discount convention. The reading here covers rl_intro3 lines 1–124,277–344,389–461 and VPG documentation 1–100 at commit 038665d. No upstream implementation was executed. Teaching reference
Sutton and colleagues’1999 paper, PDF 2–4, develops average reward, discounted occupancy and compatible approximation. Later full convergence proofs were not audited. These sources support the derivation and conditions; the four-route numerical results come from our independent program, not a reproduction of paper performance. Original paper"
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
      - /url: /zh/wiki/policy-gradients/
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
        - 'heading "Policy gradients: differentiate action probabilities" [level=1] [ref=e99]'
        - paragraph [ref=e100]: 策略梯度
        - paragraph [ref=e101]: Check a gradient with four trajectories and separate time discounts, occupancy and action-independent baselines.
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
          - heading "Four routes are enough to check a policy gradient" [level=2] [ref=e117]
          - paragraph [ref=e118]: Consider a two-step game. The first action chooses a left or right branch; choosing right immediately costs 0.1. On the left, the second action earns 0.4 for action 0 and zero for action 1. On the right, action 1 earns 1 and action 0 earns zero. Discount the second reward by 0.9. Always choosing right and then 1 earns 0.8; always choosing left and then 0 earns 0.36. An initial policy need not know which route pays.
          - paragraph [ref=e119]:
            - text: A value method estimates action values before using them to choose actions. A policy-gradient method adjusts the parameters of the action distribution directly. Increasing the probability of successful actions sounds reasonable, but assigning credit across decisions and differentiating a probability require a precise rule.
            - link "Policy-gradient derivation" [ref=e120] [cursor=pointer]:
              - /url: https://github.com/openai/spinningup/blob/038665d62d569055401d91856abb287263096178/docs/spinningup/rl_intro3.rst
          - paragraph [ref=e121]:
            - text: "We use three Bernoulli logits: one at the start and one on each branch. There are only four possible trajectories, so enumeration, an analytic score estimator and finite differences can all check the same result. Start with"
            - link "Markov decision processes" [ref=e122] [cursor=pointer]:
              - /url: /en/wiki/markov-decision-processes/
            - text: and the
            - link "chain rule" [ref=e123] [cursor=pointer]:
              - /url: /en/wiki/chain-rule/
            - text: .
          - figure "Four trajectories check the score gradient against finite differences; changing gamma changes the start-state objective." [ref=e124]:
            - img "Four trajectories check the score gradient against finite differences; changing gamma changes the start-state objective." [ref=e126]
          - heading "Environment factors disappear from a derivative, not from the problem" [level=2] [ref=e128]
          - paragraph [ref=e129]: "Let tau be a trajectory of length T, rho the initial-state distribution, P the transition law and pi a differentiable stochastic policy. Assume the initial distribution, environment and reward mechanism do not directly depend on policy parameters and that policy support is fixed. Finite states and horizon make exchanging sums and derivatives valid here. The objective discounts rewards r_t from the start:"
          - generic [ref=e131]:
            - math [ref=e133]:
              - generic [ref=e135]:
                - generic [ref=e136]:
                  - generic [ref=e137]: p
                  - generic [ref=e138]: θ
                - generic [ref=e139]: (
                - generic [ref=e140]: τ
                - generic [ref=e141]: )
                - generic [ref=e142]: =
                - generic [ref=e143]: ρ
                - generic [ref=e144]: (
                - generic [ref=e145]:
                  - generic [ref=e146]: s
                  - generic [ref=e147]: "0"
                - generic [ref=e148]: )
                - generic [ref=e149]:
                  - generic [ref=e150]: ∏
                  - generic [ref=e151]:
                    - generic [ref=e152]: t
                    - generic [ref=e153]: =
                    - generic [ref=e154]: "0"
                  - generic [ref=e155]:
                    - generic [ref=e156]: T
                    - generic [ref=e157]: −
                    - generic [ref=e158]: "1"
                - generic [ref=e159]:
                  - generic [ref=e160]: π
                  - generic [ref=e161]: θ
                - generic [ref=e162]: (
                - generic [ref=e163]:
                  - generic [ref=e164]: a
                  - generic [ref=e165]: t
                - generic [ref=e166]: ∣
                - generic [ref=e167]:
                  - generic [ref=e168]: s
                  - generic [ref=e169]: t
                - generic [ref=e170]: )
                - generic [ref=e171]: P
                - generic [ref=e172]: (
                - generic [ref=e173]:
                  - generic [ref=e174]: s
                  - generic [ref=e175]:
                    - generic [ref=e176]: t
                    - generic [ref=e177]: +
                    - generic [ref=e178]: "1"
                - generic [ref=e179]: ∣
                - generic [ref=e180]:
                  - generic [ref=e181]: s
                  - generic [ref=e182]: t
                - generic [ref=e183]: ","
                - generic [ref=e184]:
                  - generic [ref=e185]: a
                  - generic [ref=e186]: t
                - generic [ref=e187]: )
                - generic [ref=e188]: ","
                - generic [ref=e189]:
                  - generic [ref=e190]: J
                  - generic [ref=e191]: γ
                - generic [ref=e192]: (
                - generic [ref=e193]: θ
                - generic [ref=e194]: )
                - generic [ref=e195]: =
                - generic [ref=e196]:
                  - generic [ref=e197]: E
                  - generic [ref=e198]:
                    - generic [ref=e199]: τ
                    - generic [ref=e200]: ∼
                    - generic [ref=e201]:
                      - generic [ref=e202]: p
                      - generic [ref=e203]: θ
                - generic: ⁣
                - generic [ref=e204]:
                  - generic [ref=e205]: "["
                  - generic [ref=e206]:
                    - generic [ref=e207]: ∑
                    - generic [ref=e208]:
                      - generic [ref=e209]: t
                      - generic [ref=e210]: =
                      - generic [ref=e211]: "0"
                    - generic [ref=e212]:
                      - generic [ref=e213]: T
                      - generic [ref=e214]: −
                      - generic [ref=e215]: "1"
                  - generic [ref=e216]:
                    - generic [ref=e217]: γ
                    - generic [ref=e218]: t
                  - generic [ref=e219]:
                    - generic [ref=e220]: r
                    - generic [ref=e221]: t
                  - generic [ref=e222]: "]"
                - generic [ref=e223]: .
            - generic [aria-hidden] [ref=e224]:
              - generic [ref=e225]:
                - generic [ref=e226]:
                  - text: p
                  - generic [ref=e227]: θ
                - text: (τ) =
              - generic [ref=e235]:
                - text: ρ(
                - generic [ref=e236]:
                  - text: s
                  - generic [ref=e237]: "0"
                - text: )
                - generic [ref=e248]:
                  - generic [ref=e249]: t=0
                  - generic [ref=e251]: ∏
                  - generic [ref=e252]: T−1
                - generic [ref=e257]:
                  - text: π
                  - generic [ref=e258]: θ
                - text: (
                - generic [ref=e266]:
                  - text: a
                  - generic [ref=e267]: t
                - text: ∣
              - generic [ref=e275]:
                - generic [ref=e276]:
                  - text: s
                  - generic [ref=e277]: t
                - text: )P(
                - generic [ref=e285]:
                  - text: s
                  - generic [ref=e286]: t+1
                - text: ∣
              - generic [ref=e295]:
                - generic [ref=e296]:
                  - text: s
                  - generic [ref=e297]: t
                - text: ","
                - generic [ref=e305]:
                  - text: a
                  - generic [ref=e306]: t
                - text: ),
                - generic [ref=e314]:
                  - text: J
                  - generic [ref=e315]: γ
                - text: (θ) =
              - generic [ref=e323]:
                - generic [ref=e324]:
                  - text: E
                  - generic [ref=e330]:
                    - text: τ∼
                    - generic [ref=e331]:
                      - text: p
                      - generic [ref=e332]: θ
                - generic [ref=e343]:
                  - generic [ref=e344]: "["
                  - generic [ref=e348]:
                    - generic [ref=e349]: t=0
                    - generic [ref=e351]: ∑
                    - generic [ref=e352]: T−1
                  - generic [ref=e357]:
                    - text: γ
                    - generic [ref=e358]: t
                  - generic [ref=e363]:
                    - text: r
                    - generic [ref=e364]: t
                  - generic [ref=e372]: "]"
                - text: .
          - paragraph [ref=e373]: "Random rewards can also be included in the trajectory probability; their parameter-independent factors contribute no log derivative. Write the derivative of a probability as that probability times its log derivative, then expand the log of the product:"
          - generic [ref=e375]:
            - math [ref=e377]:
              - generic [ref=e379]:
                - generic [ref=e380]: ∇
                - generic [ref=e381]:
                  - generic [ref=e382]: J
                  - generic [ref=e383]: γ
                - generic [ref=e384]: =
                - generic [ref=e385]: E
                - generic: ⁣
                - generic [ref=e386]:
                  - generic [ref=e387]: "["
                  - generic [ref=e388]:
                    - generic [ref=e389]: R
                    - generic [ref=e390]: γ
                  - generic [ref=e391]: (
                  - generic [ref=e392]: τ
                  - generic [ref=e393]: )
                  - generic [ref=e394]:
                    - generic [ref=e395]: ∑
                    - generic [ref=e396]:
                      - generic [ref=e397]: t
                      - generic [ref=e398]: =
                      - generic [ref=e399]: "0"
                    - generic [ref=e400]:
                      - generic [ref=e401]: T
                      - generic [ref=e402]: −
                      - generic [ref=e403]: "1"
                  - generic [ref=e404]: ∇
                  - generic [ref=e405]: log
                  - generic: ⁡
                  - generic [ref=e406]:
                    - generic [ref=e407]: π
                    - generic [ref=e408]: θ
                  - generic [ref=e409]: (
                  - generic [ref=e410]:
                    - generic [ref=e411]: a
                    - generic [ref=e412]: t
                  - generic [ref=e413]: ∣
                  - generic [ref=e414]:
                    - generic [ref=e415]: s
                    - generic [ref=e416]: t
                  - generic [ref=e417]: )
                  - generic [ref=e418]: "]"
                - generic [ref=e419]: ","
                - generic [ref=e420]:
                  - generic [ref=e421]: R
                  - generic [ref=e422]: γ
                - generic [ref=e423]: =
                - generic [ref=e424]:
                  - generic [ref=e425]: ∑
                  - generic [ref=e426]: t
                - generic [ref=e427]:
                  - generic [ref=e428]: γ
                  - generic [ref=e429]: t
                - generic [ref=e430]:
                  - generic [ref=e431]: r
                  - generic [ref=e432]: t
                - generic [ref=e433]: .
            - generic [aria-hidden] [ref=e434]:
              - generic [ref=e435]:
                - text: ∇
                - generic [ref=e436]:
                  - text: J
                  - generic [ref=e437]: γ
                - text: =
              - generic [ref=e445]:
                - text: E
                - generic [ref=e446]:
                  - generic [ref=e447]: "["
                  - generic [ref=e448]:
                    - text: R
                    - generic [ref=e449]: γ
                  - text: (τ)
                  - generic [ref=e460]:
                    - generic [ref=e461]: t=0
                    - generic [ref=e463]: ∑
                    - generic [ref=e464]: T−1
                  - text: ∇
                  - generic [ref=e469]: log
                  - generic [ref=e470]:
                    - text: π
                    - generic [ref=e471]: θ
                  - text: (
                  - generic [ref=e479]:
                    - text: a
                    - generic [ref=e480]: t
                  - text: ∣
                  - generic [ref=e488]:
                    - text: s
                    - generic [ref=e489]: t
                  - text: )
                  - generic [ref=e497]: "]"
                - text: ","
                - generic [ref=e498]:
                  - text: R
                  - generic [ref=e499]: γ
                - text: =
              - generic [ref=e507]:
                - generic [ref=e511]:
                  - generic [ref=e512]: t
                  - generic [ref=e513]: ∑
                - generic [ref=e517]:
                  - text: γ
                  - generic [ref=e518]: t
                - generic [ref=e523]:
                  - text: r
                  - generic [ref=e524]: t
                - text: .
          - paragraph [ref=e532]: "The environment still determines trajectory frequencies and rewards. This estimator simply avoids differentiating a transition model. An action cannot change rewards already realized. Conditional on the preceding history, its score has mean zero, so multiplying that score by a past reward contributes zero in expectation. Removing those terms gives reward-to-go:"
          - generic [ref=e534]:
            - math [ref=e536]:
              - generic [ref=e538]:
                - generic [ref=e539]:
                  - generic [ref=e540]: G
                  - generic [ref=e541]: t
                - generic [ref=e542]: =
                - generic [ref=e543]:
                  - generic [ref=e544]: ∑
                  - generic [ref=e545]:
                    - generic [ref=e546]: k
                    - generic [ref=e547]: =
                    - generic [ref=e548]: t
                  - generic [ref=e549]:
                    - generic [ref=e550]: T
                    - generic [ref=e551]: −
                    - generic [ref=e552]: "1"
                - generic [ref=e553]:
                  - generic [ref=e554]: γ
                  - generic [ref=e555]:
                    - generic [ref=e556]: k
                    - generic [ref=e557]: −
                    - generic [ref=e558]: t
                - generic [ref=e559]:
                  - generic [ref=e560]: r
                  - generic [ref=e561]: k
                - generic [ref=e562]: ","
                - generic [ref=e563]: ∇
                - generic [ref=e564]:
                  - generic [ref=e565]: J
                  - generic [ref=e566]: γ
                - generic [ref=e567]: =
                - generic [ref=e568]: E
                - generic: ⁣
                - generic [ref=e569]:
                  - generic [ref=e570]: "["
                  - generic [ref=e571]:
                    - generic [ref=e572]: ∑
                    - generic [ref=e573]:
                      - generic [ref=e574]: t
                      - generic [ref=e575]: =
                      - generic [ref=e576]: "0"
                    - generic [ref=e577]:
                      - generic [ref=e578]: T
                      - generic [ref=e579]: −
                      - generic [ref=e580]: "1"
                  - generic [ref=e581]:
                    - generic [ref=e582]: γ
                    - generic [ref=e583]: t
                  - generic [ref=e584]: ∇
                  - generic [ref=e585]: log
                  - generic: ⁡
                  - generic [ref=e586]:
                    - generic [ref=e587]: π
                    - generic [ref=e588]: θ
                  - generic [ref=e589]: (
                  - generic [ref=e590]:
                    - generic [ref=e591]: a
                    - generic [ref=e592]: t
                  - generic [ref=e593]: ∣
                  - generic [ref=e594]:
                    - generic [ref=e595]: s
                    - generic [ref=e596]: t
                  - generic [ref=e597]: )
                  - generic [ref=e598]:
                    - generic [ref=e599]: G
                    - generic [ref=e600]: t
                  - generic [ref=e601]: "]"
                - generic [ref=e602]: .
            - generic [aria-hidden] [ref=e603]:
              - generic [ref=e604]:
                - generic [ref=e605]:
                  - text: G
                  - generic [ref=e606]: t
                - text: =
              - generic [ref=e614]:
                - generic [ref=e618]:
                  - generic [ref=e619]: k=t
                  - generic [ref=e621]: ∑
                  - generic [ref=e622]: T−1
                - generic [ref=e627]:
                  - text: γ
                  - generic [ref=e628]: k−t
                - generic [ref=e634]:
                  - text: r
                  - generic [ref=e635]: k
                - text: ", ∇"
                - generic [ref=e643]:
                  - text: J
                  - generic [ref=e644]: γ
                - text: =
              - generic [ref=e652]:
                - text: E
                - generic [ref=e653]:
                  - generic [ref=e654]: "["
                  - generic [ref=e658]:
                    - generic [ref=e659]: t=0
                    - generic [ref=e661]: ∑
                    - generic [ref=e662]: T−1
                  - generic [ref=e667]:
                    - text: γ
                    - generic [ref=e668]: t
                  - text: ∇
                  - generic [ref=e673]: log
                  - generic [ref=e674]:
                    - text: π
                    - generic [ref=e675]: θ
                  - text: (
                  - generic [ref=e683]:
                    - text: a
                    - generic [ref=e684]: t
                  - text: ∣
                  - generic [ref=e692]:
                    - text: s
                    - generic [ref=e693]: t
                  - text: )
                  - generic [ref=e701]:
                    - text: G
                    - generic [ref=e702]: t
                  - generic [ref=e710]: "]"
                - text: .
          - paragraph [ref=e711]:
            - text: The outer gamma^t preserves the reward’s time position in the start-state objective. Omitting it generally changes the expected update. Some implementations combine discounted advantages with uniform time sampling and an undiscounted update form; that approximation needs an explicit explanation rather than the claim that the exact derivation is unchanged.
            - link "Discount conventions in practice" [ref=e712] [cursor=pointer]:
              - /url: https://github.com/openai/spinningup/blob/038665d62d569055401d91856abb287263096178/docs/spinningup/rl_intro3.rst
          - paragraph [ref=e713]: "A baseline b_t may be subtracted if, conditional on state and time, it does not depend on the current sampled action. A baseline fitted on earlier data is held constant in the current differentiation:"
          - generic [ref=e715]:
            - math [ref=e717]:
              - generic [ref=e719]:
                - generic [ref=e720]:
                  - generic [ref=e721]: ∑
                  - generic [ref=e722]: a
                - generic [ref=e723]:
                  - generic [ref=e724]: π
                  - generic [ref=e725]: θ
                - generic [ref=e726]: (
                - generic [ref=e727]: a
                - generic [ref=e728]: ∣
                - generic [ref=e729]: s
                - generic [ref=e730]: )
                - generic [ref=e731]: ∇
                - generic [ref=e732]: log
                - generic: ⁡
                - generic [ref=e733]:
                  - generic [ref=e734]: π
                  - generic [ref=e735]: θ
                - generic [ref=e736]: (
                - generic [ref=e737]: a
                - generic [ref=e738]: ∣
                - generic [ref=e739]: s
                - generic [ref=e740]: )
                - generic [ref=e741]:
                  - generic [ref=e742]: b
                  - generic [ref=e743]: t
                - generic [ref=e744]: (
                - generic [ref=e745]: s
                - generic [ref=e746]: )
                - generic [ref=e747]: =
                - generic [ref=e748]:
                  - generic [ref=e749]: b
                  - generic [ref=e750]: t
                - generic [ref=e751]: (
                - generic [ref=e752]: s
                - generic [ref=e753]: )
                - generic [ref=e754]: ∇
                - generic [ref=e755]:
                  - generic [ref=e756]: ∑
                  - generic [ref=e757]: a
                - generic [ref=e758]:
                  - generic [ref=e759]: π
                  - generic [ref=e760]: θ
                - generic [ref=e761]: (
                - generic [ref=e762]: a
                - generic [ref=e763]: ∣
                - generic [ref=e764]: s
                - generic [ref=e765]: )
                - generic [ref=e766]: =
                - generic [ref=e767]: "0."
            - generic [aria-hidden] [ref=e768]:
              - generic [ref=e769]:
                - generic [ref=e773]:
                  - generic [ref=e774]: a
                  - generic [ref=e775]: ∑
                - generic [ref=e779]:
                  - text: π
                  - generic [ref=e780]: θ
                - text: (a ∣
              - generic [ref=e788]:
                - text: s)∇
                - generic [ref=e789]: log
                - generic [ref=e790]:
                  - text: π
                  - generic [ref=e791]: θ
                - text: (a ∣
              - generic [ref=e799]:
                - text: s)
                - generic [ref=e800]:
                  - text: b
                  - generic [ref=e801]: t
                - text: (s) =
              - generic [ref=e809]:
                - generic [ref=e810]:
                  - text: b
                  - generic [ref=e811]: t
                - text: (s)∇
                - generic [ref=e822]:
                  - generic [ref=e823]: a
                  - generic [ref=e824]: ∑
                - generic [ref=e828]:
                  - text: π
                  - generic [ref=e829]: θ
                - text: (a ∣
              - generic [ref=e837]: s) =
              - generic [ref=e838]: "0."
          - paragraph [ref=e839]: "Replacing G_t by G_t−b_t therefore preserves the expectation. It does not permit subtracting each action’s own observed return, which would erase the signal. The policy-gradient theorem also rewrites the trajectory sum using occupancy and action value. For an infinite horizon with gamma below 1 and bounded rewards, define the unnormalized discounted occupancy d_gamma:"
          - generic [ref=e841]:
            - math [ref=e843]:
              - generic [ref=e845]:
                - generic [ref=e846]:
                  - generic [ref=e847]: d
                  - generic [ref=e848]: γ
                  - generic [ref=e849]: π
                - generic [ref=e850]: (
                - generic [ref=e851]: s
                - generic [ref=e852]: )
                - generic [ref=e853]: =
                - generic [ref=e854]:
                  - generic [ref=e855]: ∑
                  - generic [ref=e856]:
                    - generic [ref=e857]: t
                    - generic [ref=e858]: =
                    - generic [ref=e859]: "0"
                  - generic [ref=e860]: ∞
                - generic [ref=e861]:
                  - generic [ref=e862]: γ
                  - generic [ref=e863]: t
                - generic [ref=e864]:
                  - generic [ref=e865]:
                    - generic [ref=e866]: Pr
                    - generic: ⁡
                  - generic [ref=e867]: π
                - generic [ref=e868]: (
                - generic [ref=e869]:
                  - generic [ref=e870]: s
                  - generic [ref=e871]: t
                - generic [ref=e872]: =
                - generic [ref=e873]: s
                - generic [ref=e874]: )
                - generic [ref=e875]: ","
                - generic [ref=e876]: ∇
                - generic [ref=e877]:
                  - generic [ref=e878]: J
                  - generic [ref=e879]: γ
                - generic [ref=e880]: =
                - generic [ref=e881]:
                  - generic [ref=e882]: ∑
                  - generic [ref=e883]: s
                - generic [ref=e884]:
                  - generic [ref=e885]: d
                  - generic [ref=e886]: γ
                  - generic [ref=e887]: π
                - generic [ref=e888]: (
                - generic [ref=e889]: s
                - generic [ref=e890]: )
                - generic [ref=e891]:
                  - generic [ref=e892]: ∑
                  - generic [ref=e893]: a
                - generic [ref=e894]: ∇
                - generic [ref=e895]:
                  - generic [ref=e896]: π
                  - generic [ref=e897]: θ
                - generic [ref=e898]: (
                - generic [ref=e899]: a
                - generic [ref=e900]: ∣
                - generic [ref=e901]: s
                - generic [ref=e902]: )
                - generic [ref=e903]:
                  - generic [ref=e904]: Q
                  - generic [ref=e905]: π
                - generic [ref=e906]: (
                - generic [ref=e907]: s
                - generic [ref=e908]: ","
                - generic [ref=e909]: a
                - generic [ref=e910]: )
                - generic [ref=e911]: .
            - generic [aria-hidden] [ref=e912]:
              - generic [ref=e913]:
                - generic [ref=e914]:
                  - text: d
                  - generic [ref=e918]:
                    - generic [ref=e919]: γ
                    - generic [ref=e920]: π
                - text: (s) =
              - generic [ref=e924]:
                - generic [ref=e928]:
                  - generic [ref=e929]: t=0
                  - generic [ref=e931]: ∑
                  - generic [ref=e932]: ∞
                - generic [ref=e937]:
                  - text: γ
                  - generic [ref=e938]: t
                - generic [ref=e946]:
                  - generic [ref=e947]: π
                  - generic [ref=e948]: Pr
                - text: (
                - generic [ref=e952]:
                  - text: s
                  - generic [ref=e953]: t
                - text: =
              - generic [ref=e961]:
                - text: s), ∇
                - generic [ref=e962]:
                  - text: J
                  - generic [ref=e963]: γ
                - text: =
              - generic [ref=e971]:
                - generic [ref=e975]:
                  - generic [ref=e976]: s
                  - generic [ref=e977]: ∑
                - generic [ref=e981]:
                  - text: d
                  - generic [ref=e985]:
                    - generic [ref=e986]: γ
                    - generic [ref=e987]: π
                - text: (s)
                - generic [ref=e994]:
                  - generic [ref=e995]: a
                  - generic [ref=e996]: ∑
                - text: ∇
                - generic [ref=e1000]:
                  - text: π
                  - generic [ref=e1001]: θ
                - text: (a ∣
              - generic [ref=e1009]:
                - text: s)
                - generic [ref=e1010]:
                  - text: Q
                  - generic [ref=e1011]: π
                - text: (s, a).
          - paragraph [ref=e1016]:
            - text: Sampling from the normalized distribution(1−gamma)d_gamma requires the corresponding 1/(1−gamma) factor. Occupancy does depend on the policy; the derivation absorbs that dependence through the value recursion rather than adding a separate occupancy derivative to this expression. A finite horizon requires time-indexed Q or remaining time as part of the state.
            - link "The theorem and occupancy definition" [ref=e1017] [cursor=pointer]:
              - /url: https://papers.nips.cc/paper/1713-policy-gradient-methods-for-reinforcement-learning-with-function-approximation.pdf
          - paragraph [ref=e1018]: "For p=sigmoid(theta), the Bernoulli action log-probability derivative is a−p. With all three parameters zero, each trajectory has probability 1/4. Enumeration gives:"
          - generic [ref=e1020]:
            - math [ref=e1022]:
              - generic [ref=e1024]:
                - generic [ref=e1025]:
                  - generic [ref=e1026]: ∇
                  - generic [ref=e1027]: θ
                - generic [ref=e1028]: log
                - generic: ⁡
                - generic [ref=e1029]:
                  - generic [ref=e1030]: π
                  - generic [ref=e1031]: θ
                - generic [ref=e1032]: (
                - generic [ref=e1033]: a
                - generic [ref=e1034]: )
                - generic [ref=e1035]: =
                - generic [ref=e1036]: a
                - generic [ref=e1037]: −
                - generic [ref=e1038]: p
                - generic [ref=e1039]: ","
                - generic [ref=e1040]:
                  - generic [ref=e1041]: J
                  - generic [ref=e1042]: "0.9"
                - generic [ref=e1043]: (
                - generic [ref=e1044]: "0"
                - generic [ref=e1045]: )
                - generic [ref=e1046]: =
                - generic [ref=e1047]: "0.265"
                - generic [ref=e1048]: ","
                - generic [ref=e1049]: ∇
                - generic [ref=e1050]:
                  - generic [ref=e1051]: J
                  - generic [ref=e1052]: "0.9"
                - generic [ref=e1053]: (
                - generic [ref=e1054]: "0"
                - generic [ref=e1055]: )
                - generic [ref=e1056]: =
                - generic [ref=e1057]: (
                - generic [ref=e1058]: "0.0425"
                - generic [ref=e1059]: ","
                - generic [ref=e1060]: −
                - generic [ref=e1061]: "0.045"
                - generic [ref=e1062]: ","
                - generic [ref=e1063]: "0.1125"
                - generic [ref=e1064]: )
                - generic [ref=e1065]: .
            - generic [aria-hidden] [ref=e1066]:
              - generic [ref=e1067]:
                - generic [ref=e1068]:
                  - text: ∇
                  - generic [ref=e1069]: θ
                - generic [ref=e1077]: log
                - generic [ref=e1078]:
                  - text: π
                  - generic [ref=e1079]: θ
                - text: (a) =
              - generic [ref=e1087]: a −
              - generic [ref=e1088]:
                - text: p,
                - generic [ref=e1089]:
                  - text: J
                  - generic [ref=e1090]: "0.9"
                - text: (0) =
              - generic [ref=e1099]:
                - text: 0.265, ∇
                - generic [ref=e1100]:
                  - text: J
                  - generic [ref=e1101]: "0.9"
                - text: (0) =
              - generic [ref=e1110]: (0.0425, −0.045, 0.1125).
          - paragraph [ref=e1111]: The negative left-branch component reduces the probability of its unrewarded action 1. The positive start component favors going right, while reflecting that the current right-branch policy earns the final reward only half the time.
          - heading "Three calculations of one objective" [level=2] [ref=e1112]
          - paragraph [ref=e1113]: This standard-library Python program enumerates four trajectories, sums score times relative return with the time weight, and independently perturbs each parameter for central finite differences. It uses theta=[0.2,−0.4,0.7]. Output also shows the incorrect omission of the outer discount and the effect of subtracting time baselines. Baselines should preserve the gradient; dropping the discount generally does not.
          - generic [ref=e1114]:
            - code [ref=e1115]:
              - generic [ref=e1116]: "\"\"\"Exact policy gradients in a finite two-decision MDP; standard library only.\"\"\""
              - generic [ref=e1117]: import itertools
              - generic [ref=e1118]: import json
              - generic [ref=e1119]: import math
              - generic [ref=e1120]: "def sigmoid(x):"
              - generic [ref=e1121]: "if not math.isfinite(x):"
              - generic [ref=e1122]: raise ValueError('finite logit required')
              - generic [ref=e1123]: return 1 / (1 + math.exp(-x)) if x >= 0 else math.exp(x) / (1 + math.exp(x))
              - generic [ref=e1124]: "def trajectories(theta, gamma=0.9):"
              - generic [ref=e1125]: "if len(theta) != 3 or not 0 <= gamma <= 1:"
              - generic [ref=e1126]: raise ValueError('three logits and gamma in [0,1] required')
              - generic [ref=e1127]: p = [sigmoid(x) for x in theta]
              - generic [ref=e1128]: "for a0, a1 in itertools.product((0, 1), repeat=2):"
              - generic [ref=e1129]: branch = 1 + a0
              - generic [ref=e1130]: prob = (p[0] if a0 else 1-p[0]) * (p[branch] if a1 else 1-p[branch])
              - generic [ref=e1131]: r0, r1 = -0.1*a0, (float(a1) if a0 else 0.4*(1-a1))
              - generic [ref=e1132]: score0, score1 = [a0-p[0], 0., 0.], [0., 0., 0.]
              - generic [ref=e1133]: score1[branch] = a1-p[branch]
              - generic [ref=e1134]: yield prob, (r0, r1), (score0, score1)
              - generic [ref=e1135]: "def evaluate(theta, gamma=0.9, baseline=(0., 0.), outer_discount=True):"
              - generic [ref=e1136]: "\"\"\"Baselines are fixed by time, independent of sampled actions and theta.\"\"\""
              - generic [ref=e1137]: "if len(baseline) != 2 or not all(math.isfinite(x) for x in baseline):"
              - generic [ref=e1138]: raise ValueError('two finite time baselines required')
              - generic [ref=e1139]: value, gradient = 0., [0., 0., 0.]
              - generic [ref=e1140]: "for prob, (r0, r1), scores in trajectories(theta, gamma):"
              - generic [ref=e1141]: value += prob*(r0+gamma*r1)
              - generic [ref=e1142]: "for t, ret in enumerate((r0+gamma*r1, r1)):"
              - generic [ref=e1143]: weight = gamma**t if outer_discount else 1.
              - generic [ref=e1144]: "for j in range(3):"
              - generic [ref=e1145]: gradient[j] += prob*weight*scores[t][j]*(ret-baseline[t])
              - generic [ref=e1146]: return value, gradient
              - generic [ref=e1147]: "def finite_difference(theta, gamma=0.9, h=1e-5):"
              - generic [ref=e1148]: "if not math.isfinite(h) or h <= 0:"
              - generic [ref=e1149]: raise ValueError('positive finite difference step required')
              - generic [ref=e1150]: result = []
              - generic [ref=e1151]: "for j in range(3):"
              - generic [ref=e1152]: plus, minus = list(theta), list(theta)
              - generic [ref=e1153]: plus[j] += h
              - generic [ref=e1154]: minus[j] -= h
              - generic [ref=e1155]: result.append((evaluate(plus, gamma)[0]-evaluate(minus, gamma)[0])/(2*h))
              - generic [ref=e1156]: return result
              - generic [ref=e1157]: "def main():"
              - generic [ref=e1158]: theta = [0.2, -0.4, 0.7]
              - generic [ref=e1159]: value, gradient = evaluate(theta)
              - generic [ref=e1160]: "print(json.dumps({'objective': 'E[r0 + 0.9*r1]', 'theta': theta,"
              - generic [ref=e1161]: "'value': value, 'score_gradient': gradient,"
              - generic [ref=e1162]: "'finite_difference': finite_difference(theta),"
              - generic [ref=e1163]: "'missing_outer_discount': evaluate(theta, outer_discount=False)[1],"
              - generic [ref=e1164]: "'with_time_baseline': evaluate(theta, baseline=(0.3, 0.7))[1]}, indent=2))"
              - generic [ref=e1165]: "if __name__ == '__main__':"
              - generic [ref=e1166]: main()
            - button "Copy" [ref=e1167] [cursor=pointer]
          - group [ref=e1168]:
            - generic "Inspect the complete recorded output" [ref=e1169]
          - paragraph [ref=e1170]: "Enumeration is cheap for T=2 and parameter dimension d=3. In general, A actions over T steps can produce A to the powerT trajectories. Accumulating scores from B sampled trajectories takes O(BTd) scalar work and O(d) accumulator space, in addition to policy computation and trajectory storage. Finite differences evaluate the objective again for each parameter: useful for small checks, unsuitable as a large-model training strategy."
          - heading "A correct gradient estimate can still be noisy" [level=2] [ref=e1171]
          - paragraph [ref=e1172]:
            - text: One sampled trajectory may point toward lower true return; unbiasedness concerns its sampling expectation. Long episodes, rare rewards and nearly deterministic policies complicate estimation or exploration. Baselines, actor–critic methods and advantage estimators change the estimator with their own conditions. A baseline need not reduce variance in every problem;
            - link "REINFORCE" [ref=e1173] [cursor=pointer]:
              - /url: /en/catalogue/?topic=reinforce
            - text: gives a counterexample.
          - paragraph [ref=e1174]:
            - text: "Sutton and colleagues also study compatible function approximation: critic features must match policy scores and satisfy a particular weighted residual-orthogonality condition. Training an arbitrary value network beside the policy does not establish those conditions."
            - link "Compatibility conditions" [ref=e1175] [cursor=pointer]:
              - /url: https://papers.nips.cc/paper/1713-policy-gradient-methods-for-reinforcement-learning-with-function-approximation.pdf
            - text: Policy-dependent environment parameters, changing support or nonintegrable returns require revisiting the derivation.
          - heading "Check the symbols against the routes" [level=2] [ref=e1176]
          - list [ref=e1177]:
            - listitem [ref=e1178]:
              - text: Why is the left-branch gradient negative?
              - strong [ref=e1179]: "Answer:"
              - text: Action 0 there earns 0.4; action 1 earns zero. Increasing that branch’s logit favors action 1 and reduces return. It is a different parameter from the start-state right-branch choice.
            - listitem [ref=e1180]:
              - text: Set gamma to zero. What is the gradient at zero parameters?
              - strong [ref=e1181]: "Answer:"
              - text: (−0.025,0,0). Only the immediate right-branch cost remains, with derivative−0.1 times 0.25. Both second-decision parameters cease to affect the objective.
            - listitem [ref=e1182]:
              - text: Subtracting the actual G_t makes every gradient zero. Is that a valid baseline?
              - strong [ref=e1183]: "Answer:"
              - text: Generally no. G_t depends on the current action, violating the baseline condition. The zero-mean score argument for a state baseline does not cover action-dependent returns.
            - listitem [ref=e1184]:
              - text: How would you retain a reliable check with 100-step trajectories?
              - strong [ref=e1185]: "Answer:"
              - text: Train by trajectory sampling while retaining a small enumerable environment for finite-difference and analytic comparisons. Tiny differences computed from independent random samples in the long environment may be dominated by sampling noise; control randomness and report estimation error.
          - heading "Read the trajectory derivation before the occupancy theorem" [level=2] [ref=e1186]
          - paragraph [ref=e1187]:
            - text: Spinning Up makes the log derivative, causal removal of terms and baseline argument accessible; its VPG documentation also explains the implementation’s discount convention. The reading here covers rl_intro3 lines 1–124,277–344,389–461 and VPG documentation 1–100 at commit 038665d. No upstream implementation was executed.
            - link "Teaching reference" [ref=e1188] [cursor=pointer]:
              - /url: https://github.com/openai/spinningup/blob/038665d62d569055401d91856abb287263096178/docs/spinningup/rl_intro3.rst
          - paragraph [ref=e1189]:
            - text: Sutton and colleagues’1999 paper, PDF 2–4, develops average reward, discounted occupancy and compatible approximation. Later full convergence proofs were not audited. These sources support the derivation and conditions; the four-route numerical results come from our independent program, not a reproduction of paper performance.
            - link "Original paper" [ref=e1190] [cursor=pointer]:
              - /url: https://papers.nips.cc/paper/1713-policy-gradient-methods-for-reinforcement-learning-with-function-approximation.pdf
        - region "Knowledge check" [ref=e1193]:
          - heading "Make a prediction, then check" [level=2] [ref=e1194]
          - paragraph [ref=e1195]: For E[r0+0.9r1], what factor multiplies the second-step reward-to-go score?
          - group "Choose one answer" [ref=e1196]:
            - generic [ref=e1198]:
              - radio "0.9, retaining its time weight in the total objective." [ref=e1199]
              - text: 0.9, retaining its time weight in the total objective.
            - generic [ref=e1200]:
              - radio "1, because reward-to-go already contains every time weight." [ref=e1201]
              - text: 1, because reward-to-go already contains every time weight.
            - generic [ref=e1202]:
              - radio "0, because the first step already accounts for all return." [ref=e1203]
              - text: 0, because the first step already accounts for all return.
          - button "Check answer" [disabled] [ref=e1204]
        - generic [ref=e1205]:
          - heading "Learning objectives" [level=2] [ref=e1206]
          - list [ref=e1207]:
            - listitem [ref=e1208]: Derive the score-function gradient from trajectory probabilities with the correct outer discount.
            - listitem [ref=e1209]: Check one objective by enumeration and finite differences, stating when a baseline preserves the expectation.
          - heading "Prerequisites & connections" [level=2] [ref=e1210]
          - list [ref=e1211]:
            - listitem [ref=e1212]:
              - link "Markov decision processes" [ref=e1213] [cursor=pointer]:
                - /url: /en/wiki/markov-decision-processes/
            - listitem [ref=e1214]:
              - link "Expectation and variance" [ref=e1215] [cursor=pointer]:
                - /url: /en/wiki/expectation-variance/
            - listitem [ref=e1216]:
              - link "The chain rule" [ref=e1217] [cursor=pointer]:
                - /url: /en/wiki/chain-rule/
          - link "Explore related knowledge →" [ref=e1218] [cursor=pointer]:
            - /url: /en/graph/?topic=policy-gradients
        - generic [ref=e1219]:
          - heading "References" [level=2] [ref=e1220]
          - list [ref=e1221]:
            - listitem [ref=e1222]:
              - link "Policy Gradient Methods for Reinforcement Learning with Function Approximation — scoped theorem reading" [ref=e1223] [cursor=pointer]:
                - /url: https://papers.nips.cc/paper/1713-policy-gradient-methods-for-reinforcement-learning-with-function-approximation.pdf
              - text: Richard S. Sutton; David McAllester; Satinder Singh; Yishay Mansour · 1999
            - listitem [ref=e1224]:
              - link "Spinning Up — scoped policy-gradient derivation" [ref=e1225] [cursor=pointer]:
                - /url: https://github.com/openai/spinningup/blob/038665d62d569055401d91856abb287263096178/docs/spinningup/rl_intro3.rst
              - text: OpenAI; Joshua Achiam and contributors · 2020
          - paragraph [ref=e1226]: "Version1 · Editorial status: Recorded technical checks completed"
          - group [ref=e1227]:
            - generic "View technical check record (AI)" [ref=e1228]
        - generic [ref=e1229]:
          - paragraph [ref=e1230]: Related topics
          - navigation "Related topics" [ref=e1231]:
            - link "REINFORCE →" [ref=e1232] [cursor=pointer]:
              - /url: /en/wiki/reinforce/
            - link "Actor–critic methods →" [ref=e1233] [cursor=pointer]:
              - /url: /en/wiki/actor-critic/
      - complementary [ref=e1234]:
        - heading "On this page" [level=2] [ref=e1235]
        - link "Intuition" [ref=e1236] [cursor=pointer]:
          - /url: "#intuition"
        - link "Mathematics & method" [ref=e1237] [cursor=pointer]:
          - /url: "#theory"
        - link "Implementation" [ref=e1238] [cursor=pointer]:
          - /url: "#implementation"
        - link "Limitations" [ref=e1239] [cursor=pointer]:
          - /url: "#limitations"
        - link "Exercises" [ref=e1240] [cursor=pointer]:
          - /url: "#exercises"
        - link "Research connections" [ref=e1241] [cursor=pointer]:
          - /url: "#research"
        - link "Prerequisites" [ref=e1242] [cursor=pointer]:
          - /url: "#prerequisites"
        - link "References" [ref=e1243] [cursor=pointer]:
          - /url: "#references"
        - generic [ref=e1244]:
          - paragraph [ref=e1245]: Source material
          - link "Policy Gradient Methods for Reinforcement Learning with Function Approximation — scoped theorem reading ↗" [ref=e1246] [cursor=pointer]:
            - /url: https://papers.nips.cc/paper/1713-policy-gradient-methods-for-reinforcement-learning-with-function-approximation.pdf
    - generic [ref=e1247]:
      - generic [ref=e1248]: Work in progress · 710 readable articles · Edition cutoff 2026-09-04
      - link "View coverage & editorial status →" [ref=e1249] [cursor=pointer]:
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