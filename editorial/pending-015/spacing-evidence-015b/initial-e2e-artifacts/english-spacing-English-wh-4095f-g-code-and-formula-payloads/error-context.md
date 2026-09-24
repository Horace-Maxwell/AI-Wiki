# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: english-spacing.spec.ts >> English whitespace preserves advantage-estimation reading, code and formula payloads
- Location: tests/e2e/english-spacing.spec.ts:10:3

# Error details

```
Error: expect(received).toContain(expected) // indexOf

Expected substring: "A critic predicts current value 0.2, then reward 1 arrives and next-state value is 0.4. With discount 0.9, this transition exceeds the critic's prediction by 1.16. If several later transitions also have positive errors, should they improve the earlier action's evaluation? Generalized advantage estimation, or GAE, accumulates TD residuals with weights that decay over distance. "
Received string:    "Can an action’s evaluation use information from several later steps?
A critic predicts current value 0.2, then reward 1 arrives and next-state value is 0.4. With discount 0.9, this transition exceeds the critic’s prediction by 1.16. If several later transitions also have positive errors, should they improve the earlier action’s evaluation? Generalized advantage estimation, or GAE, accumulates TD residuals with weights that decay over distance. GAE paper
Lambda controls how far along the trajectory the estimator looks; gamma discounts future rewards. Their product appears in a recurrence, but they have different meanings. GAE supplies an advantage estimate for an actor update, not a new environment reward function. We first derive it without an intermediate reset, then handle collection boundaries.
Finite GAE retains endpoint bootstrap while cutting traces before a reset episode.
From multi-step returns to residual sums
Let V_t be the critic’s fixed value at collected state s_t. For internal nonterminal transitions, define a TD residual. Expanding k successive discounted residuals cancels the intermediate value terms:
δt=rt+γVt+1−Vt,∑l=0k−1γlδt+l=∑l=0k−1γlrt+l+γkVt+k−Vt.\\delta_t=r_t+\\gamma V_{t+1}-V_t,\\qquad
\\sum_{l=0}^{k-1}\\gamma^l\\delta_{t+l}
=\\sum_{l=0}^{k-1}\\gamma^l r_{t+l}+\\gamma^k V_{t+k}-V_t.δt​=rt​+γVt+1​−Vt​,l=0∑k−1​γlδt+l​=l=0∑k−1​γlrt+l​+γkVt+k​−Vt​.
The right side is a k-step bootstrap return minus the current baseline. Geometrically weighting different k-step estimates produces GAE. For an infinite continuation under convergence conditions with lambda below 1, exchanging the summations gives each residual this total weight:
(1−λ)∑k=l+1∞λk−1γl=(γλ)l,A^tGAE=∑l=0∞(γλ)lδt+l.(1-\\lambda)\\sum_{k=l+1}^{\\infty}\\lambda^{k-1}\\gamma^l=(\\gamma\\lambda)^l,\\qquad
\\widehat A_t^{\\mathrm{GAE}}=\\sum_{l=0}^{\\infty}(\\gamma\\lambda)^l\\delta_{t+l}.(1−λ)k=l+1∑∞​λk−1γl=(γλ)l,AtGAE​=l=0∑∞​(γλ)lδt+l​.
At lambda=1, use a limit of the residual sum or the telescoping expansion. Substituting zero for 1−lambda in the infinite weighted expression does not make the advantage zero. A finite fragment retains only observed residuals, while its last residual may still bootstrap from the endpoint. Check the infinite derivation separately from a finite rollout buffer. Residual expansion Buffer computation
Actual records require two masks. Let d_t indicate true termination and u_t indicate external truncation followed by reset. The bootstrap mask b_t=1−d_t retains the next value. The continuation mask c_t is true only when neither termination nor truncation occurs:
δt=rt+γbtV(st+1)−V(st),A^t=δt+γλctA^t+1,A^T=0.\\delta_t=r_t+\\gamma b_tV(s_{t+1})-V(s_t),\\qquad
\\widehat A_t=\\delta_t+\\gamma\\lambda c_t\\widehat A_{t+1},\\qquad
\\widehat A_T=0.δt​=rt​+γbt​V(st+1​)−V(st​),At​=δt​+γλct​At+1​,AT​=0.
The last equation means no further observed residuals are available beyond the fragment, not that V(s_T) must be zero. A batch boundary without a task reset also stops this batch’s recurrence while retaining the endpoint value in the last residual. If true termination coincides with a time limit, termination wins: both bootstrap and continuation are removed.
For a nonterminal fragment of length T, setting lambda=1 cancels all intermediate values:
A^tλ=1=∑k=tT−1γk−trk+γT−tV(sT)−V(st).\\widehat A_t^{\\lambda=1}=\\sum_{k=t}^{T-1}\\gamma^{k-t}r_k+\\gamma^{T-t}V(s_T)-V(s_t).Atλ=1​=k=t∑T−1​γk−trk​+γT−tV(sT​)−V(st​).
Finite-fragment lambda=1 can therefore retain endpoint-value error. For a complete terminal episode, endpoint value is zero and the estimate becomes Monte Carlo return minus a state baseline. An inaccurate state baseline shifts conditional advantage values without necessarily biasing the score-weighted expected gradient. Action-dependent next-state bootstrap error can introduce bias, as discussed in actor–critic.
Check the indices using rewards [1,2,3], state and endpoint values [0.2,0.4,0.6,0.8], gamma=0.9 and lambda=0.8:
δ=(1.16,2.14,3.12),A^=(4.318208,4.3864,3.12),A^0λ=1=5.6132.\\delta=(1.16,2.14,3.12),\\qquad
\\widehat A=(4.318208,4.3864,3.12),\\qquad
\\widehat A_0^{\\lambda=1}=5.6132.δ=(1.16,2.14,3.12),A=(4.318208,4.3864,3.12),A0λ=1​=5.6132.
For example, A1=2.14+0.72 times 3.12=4.3864, then recurse backward. The last reward has exponent T−t−1, while the bootstrap exponent is T−t. This short example detects an accidental two extra discount factors when transcribing a long expression.
Adding the old state value back to advantage produces a lambda-return target for the critic. An actor using the estimate must retain the time weights appropriate to its objective:
V^ttarget=A^t+V(st),g^=∑tγt∇log⁡πθ(at∣st)A^t.\\widehat V_t^{\\mathrm{target}}=\\widehat A_t+V(s_t),\\qquad
\\widehat g=\\sum_t\\gamma^t\\nabla\\log\\pi_\\theta(a_t\\mid s_t)\\widehat A_t.Vttarget​=At​+V(st​),g​=t∑​γt∇logπθ​(at​∣st​)At​.
Targets and advantages stay fixed for this optimization round; gradients do not pass through the old critic that generated them. The GAE paper also treats gamma as a bias/variance parameter for an undiscounted objective. Its g_gamma convention must not be confused with the outer gamma^t of our start-discounted objective. Objective convention
One backward loop with two boundary switches
The standard-library program receives each transition’s current and actual successor values explicitly rather than guessing the successor from the next row of a concatenated buffer. It checks array lengths, finite values and Boolean boundary flags, then computes advantages and value targets backward. Endpoint values may come from a critic; this program computes the estimator without training an actor or critic.
\"\"\"Finite GAE with separate bootstrap and trace-continuation masks.\"\"\"
import json
import math··
def gae(rewards, values, next_values, terminated, truncated, gamma=0.9, lam=0.8):
    n = len(rewards)
    if not all(len(x) == n for x in (values, next_values, terminated, truncated)):
        raise ValueError('transition arrays must have equal lengths')
    if not 0 <= gamma <= 1 or not 0 <= lam <= 1:
        raise ValueError('gamma and lambda must lie in [0,1]')
    if not all(math.isfinite(x) for seq in (rewards, values, next_values) for x in seq):
        raise ValueError('finite rewards and values required')
    if not all(type(x) is bool for seq in (terminated, truncated) for x in seq):
        raise ValueError('termination flags must be booleans')
    deltas = [r+(0. if end else gamma*nv)-v
              for r, v, nv, end in zip(rewards, values, next_values, terminated)]
    advantages, carry = [0.]*n, 0.
    for t in reversed(range(n)):
        continuation = not (terminated[t] or truncated[t])
        carry = deltas[t] + (gamma*lam*carry if continuation else 0.)
        advantages[t] = carry
    return {'deltas': deltas, 'advantages': advantages,
            'value_targets': [a+v for a, v in zip(advantages, values)]}··
def main():
    args = ([1., 2., 3.], [0.2, 0.4, 0.6], [0.4, 0.6, 0.8], [False]*3, [False, False, True])
    print(json.dumps({'fragment': gae(*args), 'lambda_one': gae(*args, lam=1.),
                     'terminal': gae([2.], [0.4], [10.], [True], [False]),
                     'time_limit': gae([2.], [0.4], [10.], [False], [True]),
                     'reset_boundary': gae([1., 100.], [0., 0.], [2., 0.],
                                           [False, True], [True, False])}, indent=2))··
if __name__ == '__main__':
    main()Copy
Inspect the complete recorded output{
  \"fragment\": {
    \"deltas\": [
      1.1600000000000001,
      2.14,
      3.12
    ],
    \"advantages\": [
      4.318208,
      4.3864,
      3.12
    ],
    \"value_targets\": [
      4.5182080000000004,
      4.7864,
      3.72
    ]
  },
  \"lambda_one\": {
    \"deltas\": [
      1.1600000000000001,
      2.14,
      3.12
    ],
    \"advantages\": [
      5.613200000000001,
      4.948,
      3.12
    ],
    \"value_targets\": [
      5.813200000000001,
      5.348000000000001,
      3.72
    ]
  },
  \"terminal\": {
    \"deltas\": [
      1.6
    ],
    \"advantages\": [
      1.6
    ],
    \"value_targets\": [
      2.0
    ]
  },
  \"time_limit\": {
    \"deltas\": [
      10.6
    ],
    \"advantages\": [
      10.6
    ],
    \"value_targets\": [
      11.0
    ]
  },
  \"reset_boundary\": {
    \"deltas\": [
      2.8,
      100.0
    ],
    \"advantages\": [
      2.8,
      100.0
    ],
    \"value_targets\": [
      2.8,
      100.0
    ]
  }
}Copy
The terminal example gives advantage 1.6; the time-limit example gives 10.6. In the concatenated example, a truncated transition has reward 1 and next value 2, followed by a different episode with reward 100. The first advantage remains 2.8: the 100 must not flow backward across the reset. Reverse recurrence takes O(T) time, O(T) output space and O(1) extra accumulator space. Summing all later residuals separately at every position takes O(T squared) work.
Lambda does not automatically remove bias
Smaller lambda relies more on short bootstrap estimates, while larger lambda uses longer stretches of realized random rewards. The usual bias/variance trend is useful but is not a strict monotonic theorem for every environment, critic and sample. Exact value is a common sufficient condition; an inexact value may sometimes add only a canceling state-baseline shift.
The paper’s gamma-just condition concerns the score-weighted expectation, not unbiased advantage values for every state-action pair. Advantage normalization is a separate operation. Dividing by batch standard deviation changes scale, and subtracting a same-batch mean introduces data dependence; the fixed-baseline proof does not automatically apply. Zero variance needs a guard. Our program omits normalization to preserve hand-checkable values. Original definition Implementation boundaries
Put the boundary into the equation·
What are the example’s advantages at lambda=0? Answer: [1.16,2.14,3.12], the individual TD residuals. Gamma has not become zero.
Why is A0=5.6132 at lambda=1? Answer: It is 1+0.9 times 2+0.9 squared times 3+0.9 cubed times 0.8−0.2. The final two terms are endpoint bootstrap and current baseline.
Which mask closes when a reset episode immediately follows a truncation? Answer: Close residual continuation c but retain bootstrap b if the original task did not truly terminate. The next value must correspond to the pre-reset observation.
How can lambda=0.2 and 0.9 be compared without relying on one update? Answer: Fix the environment, sampling policy and critic; repeatedly sample to estimate gradient mean and variance. Use a small exactly solvable environment to measure bias separately. Report fragment length and boundary treatment before discussing training returns.·
The selected version and the actual implementation
GAE was first posted 2015-06-08 and identifies ICLR 2016. The actual reading here uses arXiv v6 dated 2018-10-20, PDF 1–5, covering residual expansion, gamma-just and estimator conditions. Later result tables and appendices were not audited. GAE v6
Spinning Up commit 038665d, PPO documentation 1–139 and specified PyTorch code ranges were read for buffer and optimization boundaries. Its backward discounted-sum idea provides a comparison, while this program explicitly separates termination, truncation and reset. Upstream code was neither executed nor copied, and no control benchmark was reproduced. Implementation reference"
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
      - /url: /zh/wiki/advantage-estimation/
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
        - 'heading "Advantage estimation: accumulate a sequence of TD errors" [level=1] [ref=e99]'
        - paragraph [ref=e100]: 优势估计
        - paragraph [ref=e101]: Derive finite-fragment GAE, check lambda limits and prevent traces crossing episode resets.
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
          - heading "Can an action’s evaluation use information from several later steps?" [level=2] [ref=e117]
          - paragraph [ref=e118]:
            - text: A critic predicts current value 0.2, then reward 1 arrives and next-state value is 0.4. With discount 0.9, this transition exceeds the critic’s prediction by 1.16. If several later transitions also have positive errors, should they improve the earlier action’s evaluation? Generalized advantage estimation, or GAE, accumulates TD residuals with weights that decay over distance.
            - link "GAE paper" [ref=e119] [cursor=pointer]:
              - /url: https://arxiv.org/pdf/1506.02438v6
          - paragraph [ref=e120]:
            - text: Lambda controls how far along the trajectory the estimator looks; gamma discounts future rewards. Their product appears in a recurrence, but they have different meanings. GAE supplies an advantage estimate for an
            - link "actor update" [ref=e121] [cursor=pointer]:
              - /url: /en/catalogue/?topic=actor-critic/
            - text: ", not a new environment reward function. We first derive it without an intermediate reset, then handle collection boundaries."
          - figure "Finite GAE retains endpoint bootstrap while cutting traces before a reset episode." [ref=e122]:
            - img "Finite GAE retains endpoint bootstrap while cutting traces before a reset episode." [ref=e124]
          - heading "From multi-step returns to residual sums" [level=2] [ref=e126]
          - paragraph [ref=e127]: "Let V_t be the critic’s fixed value at collected state s_t. For internal nonterminal transitions, define a TD residual. Expanding k successive discounted residuals cancels the intermediate value terms:"
          - generic [ref=e129]:
            - math [ref=e131]:
              - generic [ref=e133]:
                - generic [ref=e134]:
                  - generic [ref=e135]: δ
                  - generic [ref=e136]: t
                - generic [ref=e137]: =
                - generic [ref=e138]:
                  - generic [ref=e139]: r
                  - generic [ref=e140]: t
                - generic [ref=e141]: +
                - generic [ref=e142]: γ
                - generic [ref=e143]:
                  - generic [ref=e144]: V
                  - generic [ref=e145]:
                    - generic [ref=e146]: t
                    - generic [ref=e147]: +
                    - generic [ref=e148]: "1"
                - generic [ref=e149]: −
                - generic [ref=e150]:
                  - generic [ref=e151]: V
                  - generic [ref=e152]: t
                - generic [ref=e153]: ","
                - generic [ref=e154]:
                  - generic [ref=e155]: ∑
                  - generic [ref=e156]:
                    - generic [ref=e157]: l
                    - generic [ref=e158]: =
                    - generic [ref=e159]: "0"
                  - generic [ref=e160]:
                    - generic [ref=e161]: k
                    - generic [ref=e162]: −
                    - generic [ref=e163]: "1"
                - generic [ref=e164]:
                  - generic [ref=e165]: γ
                  - generic [ref=e166]: l
                - generic [ref=e167]:
                  - generic [ref=e168]: δ
                  - generic [ref=e169]:
                    - generic [ref=e170]: t
                    - generic [ref=e171]: +
                    - generic [ref=e172]: l
                - generic [ref=e173]: =
                - generic [ref=e174]:
                  - generic [ref=e175]: ∑
                  - generic [ref=e176]:
                    - generic [ref=e177]: l
                    - generic [ref=e178]: =
                    - generic [ref=e179]: "0"
                  - generic [ref=e180]:
                    - generic [ref=e181]: k
                    - generic [ref=e182]: −
                    - generic [ref=e183]: "1"
                - generic [ref=e184]:
                  - generic [ref=e185]: γ
                  - generic [ref=e186]: l
                - generic [ref=e187]:
                  - generic [ref=e188]: r
                  - generic [ref=e189]:
                    - generic [ref=e190]: t
                    - generic [ref=e191]: +
                    - generic [ref=e192]: l
                - generic [ref=e193]: +
                - generic [ref=e194]:
                  - generic [ref=e195]: γ
                  - generic [ref=e196]: k
                - generic [ref=e197]:
                  - generic [ref=e198]: V
                  - generic [ref=e199]:
                    - generic [ref=e200]: t
                    - generic [ref=e201]: +
                    - generic [ref=e202]: k
                - generic [ref=e203]: −
                - generic [ref=e204]:
                  - generic [ref=e205]: V
                  - generic [ref=e206]: t
                - generic [ref=e207]: .
            - generic [aria-hidden] [ref=e208]:
              - generic [ref=e209]:
                - generic [ref=e210]:
                  - text: δ
                  - generic [ref=e211]: t
                - text: =
              - generic [ref=e219]:
                - generic [ref=e220]:
                  - text: r
                  - generic [ref=e221]: t
                - text: +
              - generic [ref=e229]:
                - text: γ
                - generic [ref=e230]:
                  - text: V
                  - generic [ref=e231]: t+1
                - text: −
              - generic [ref=e240]:
                - generic [ref=e241]:
                  - text: V
                  - generic [ref=e242]: t
                - text: ","
                - generic [ref=e253]:
                  - generic [ref=e254]: l=0
                  - generic [ref=e256]: ∑
                  - generic [ref=e257]: k−1
                - generic [ref=e262]:
                  - text: γ
                  - generic [ref=e263]: l
                - generic [ref=e268]:
                  - text: δ
                  - generic [ref=e269]: t+l
                - text: =
              - generic [ref=e278]:
                - generic [ref=e282]:
                  - generic [ref=e283]: l=0
                  - generic [ref=e285]: ∑
                  - generic [ref=e286]: k−1
                - generic [ref=e291]:
                  - text: γ
                  - generic [ref=e292]: l
                - generic [ref=e297]:
                  - text: r
                  - generic [ref=e298]: t+l
                - text: +
              - generic [ref=e307]:
                - generic [ref=e308]:
                  - text: γ
                  - generic [ref=e309]: k
                - generic [ref=e314]:
                  - text: V
                  - generic [ref=e315]: t+k
                - text: −
              - generic [ref=e324]:
                - generic [ref=e325]:
                  - text: V
                  - generic [ref=e326]: t
                - text: .
          - paragraph [ref=e334]: "The right side is a k-step bootstrap return minus the current baseline. Geometrically weighting different k-step estimates produces GAE. For an infinite continuation under convergence conditions with lambda below 1, exchanging the summations gives each residual this total weight:"
          - generic [ref=e336]:
            - math [ref=e338]:
              - generic [ref=e340]:
                - generic [ref=e341]: (
                - generic [ref=e342]: "1"
                - generic [ref=e343]: −
                - generic [ref=e344]: λ
                - generic [ref=e345]: )
                - generic [ref=e346]:
                  - generic [ref=e347]: ∑
                  - generic [ref=e348]:
                    - generic [ref=e349]: k
                    - generic [ref=e350]: =
                    - generic [ref=e351]: l
                    - generic [ref=e352]: +
                    - generic [ref=e353]: "1"
                  - generic [ref=e354]: ∞
                - generic [ref=e355]:
                  - generic [ref=e356]: λ
                  - generic [ref=e357]:
                    - generic [ref=e358]: k
                    - generic [ref=e359]: −
                    - generic [ref=e360]: "1"
                - generic [ref=e361]:
                  - generic [ref=e362]: γ
                  - generic [ref=e363]: l
                - generic [ref=e364]: =
                - generic [ref=e365]: (
                - generic [ref=e366]: γ
                - generic [ref=e367]: λ
                - generic [ref=e368]:
                  - generic [ref=e369]: )
                  - generic [ref=e370]: l
                - generic [ref=e371]: ","
                - generic [ref=e372]:
                  - generic [ref=e373]:
                    - generic [ref=e374]: A
                    - generic [ref=e375]: ^
                  - generic [ref=e376]: t
                  - generic [ref=e377]:
                    - generic [ref=e378]: G
                    - generic [ref=e379]: A
                    - generic [ref=e380]: E
                - generic [ref=e381]: =
                - generic [ref=e382]:
                  - generic [ref=e383]: ∑
                  - generic [ref=e384]:
                    - generic [ref=e385]: l
                    - generic [ref=e386]: =
                    - generic [ref=e387]: "0"
                  - generic [ref=e388]: ∞
                - generic [ref=e389]: (
                - generic [ref=e390]: γ
                - generic [ref=e391]: λ
                - generic [ref=e392]:
                  - generic [ref=e393]: )
                  - generic [ref=e394]: l
                - generic [ref=e395]:
                  - generic [ref=e396]: δ
                  - generic [ref=e397]:
                    - generic [ref=e398]: t
                    - generic [ref=e399]: +
                    - generic [ref=e400]: l
                - generic [ref=e401]: .
            - generic [aria-hidden] [ref=e402]:
              - generic [ref=e403]: (1 −
              - generic [ref=e404]:
                - text: λ)
                - generic [ref=e408]:
                  - generic [ref=e409]: k=l+1
                  - generic [ref=e411]: ∑
                  - generic [ref=e412]: ∞
                - generic [ref=e417]:
                  - text: λ
                  - generic [ref=e418]: k−1
                - generic [ref=e424]:
                  - text: γ
                  - generic [ref=e425]: l
                - text: =
              - generic [ref=e430]:
                - text: (γλ
                - generic [ref=e431]:
                  - text: )
                  - generic [ref=e432]: l
                - text: ","
                - generic [ref=e437]:
                  - generic [ref=e438]: A
                  - generic [ref=e448]:
                    - generic [ref=e449]: t
                    - generic [ref=e450]: GAE
                - text: =
              - generic [ref=e456]:
                - generic [ref=e460]:
                  - generic [ref=e461]: l=0
                  - generic [ref=e463]: ∑
                  - generic [ref=e464]: ∞
                - text: (γλ
                - generic [ref=e469]:
                  - text: )
                  - generic [ref=e470]: l
                - generic [ref=e475]:
                  - text: δ
                  - generic [ref=e476]: t+l
                - text: .
          - paragraph [ref=e485]:
            - text: At lambda=1, use a limit of the residual sum or the telescoping expansion. Substituting zero for 1−lambda in the infinite weighted expression does not make the advantage zero. A finite fragment retains only observed residuals, while its last residual may still bootstrap from the endpoint. Check the infinite derivation separately from a finite rollout buffer.
            - link "Residual expansion" [ref=e486] [cursor=pointer]:
              - /url: https://arxiv.org/pdf/1506.02438v6
            - link "Buffer computation" [ref=e487] [cursor=pointer]:
              - /url: https://github.com/openai/spinningup/blob/038665d62d569055401d91856abb287263096178/docs/algorithms/ppo.rst
          - paragraph [ref=e488]: "Actual records require two masks. Let d_t indicate true termination and u_t indicate external truncation followed by reset. The bootstrap mask b_t=1−d_t retains the next value. The continuation mask c_t is true only when neither termination nor truncation occurs:"
          - generic [ref=e490]:
            - math [ref=e492]:
              - generic [ref=e494]:
                - generic [ref=e495]:
                  - generic [ref=e496]: δ
                  - generic [ref=e497]: t
                - generic [ref=e498]: =
                - generic [ref=e499]:
                  - generic [ref=e500]: r
                  - generic [ref=e501]: t
                - generic [ref=e502]: +
                - generic [ref=e503]: γ
                - generic [ref=e504]:
                  - generic [ref=e505]: b
                  - generic [ref=e506]: t
                - generic [ref=e507]: V
                - generic [ref=e508]: (
                - generic [ref=e509]:
                  - generic [ref=e510]: s
                  - generic [ref=e511]:
                    - generic [ref=e512]: t
                    - generic [ref=e513]: +
                    - generic [ref=e514]: "1"
                - generic [ref=e515]: )
                - generic [ref=e516]: −
                - generic [ref=e517]: V
                - generic [ref=e518]: (
                - generic [ref=e519]:
                  - generic [ref=e520]: s
                  - generic [ref=e521]: t
                - generic [ref=e522]: )
                - generic [ref=e523]: ","
                - generic [ref=e524]:
                  - generic [ref=e525]:
                    - generic [ref=e526]: A
                    - generic [ref=e527]: ^
                  - generic [ref=e528]: t
                - generic [ref=e529]: =
                - generic [ref=e530]:
                  - generic [ref=e531]: δ
                  - generic [ref=e532]: t
                - generic [ref=e533]: +
                - generic [ref=e534]: γ
                - generic [ref=e535]: λ
                - generic [ref=e536]:
                  - generic [ref=e537]: c
                  - generic [ref=e538]: t
                - generic [ref=e539]:
                  - generic [ref=e540]:
                    - generic [ref=e541]: A
                    - generic [ref=e542]: ^
                  - generic [ref=e543]:
                    - generic [ref=e544]: t
                    - generic [ref=e545]: +
                    - generic [ref=e546]: "1"
                - generic [ref=e547]: ","
                - generic [ref=e548]:
                  - generic [ref=e549]:
                    - generic [ref=e550]: A
                    - generic [ref=e551]: ^
                  - generic [ref=e552]: T
                - generic [ref=e553]: =
                - generic [ref=e554]: "0."
            - generic [aria-hidden] [ref=e555]:
              - generic [ref=e556]:
                - generic [ref=e557]:
                  - text: δ
                  - generic [ref=e558]: t
                - text: =
              - generic [ref=e566]:
                - generic [ref=e567]:
                  - text: r
                  - generic [ref=e568]: t
                - text: +
              - generic [ref=e576]:
                - text: γ
                - generic [ref=e577]:
                  - text: b
                  - generic [ref=e578]: t
                - text: V(
                - generic [ref=e586]:
                  - text: s
                  - generic [ref=e587]: t+1
                - text: ) −
              - generic [ref=e596]:
                - text: V(
                - generic [ref=e597]:
                  - text: s
                  - generic [ref=e598]: t
                - text: ),
                - generic [ref=e606]:
                  - generic [ref=e607]: A
                  - generic [ref=e614]: t
                - text: =
              - generic [ref=e622]:
                - generic [ref=e623]:
                  - text: δ
                  - generic [ref=e624]: t
                - text: +
              - generic [ref=e632]:
                - text: γλ
                - generic [ref=e633]:
                  - text: c
                  - generic [ref=e634]: t
                - generic [ref=e642]:
                  - generic [ref=e643]: A
                  - generic [ref=e650]: t+1
                - text: ","
                - generic [ref=e659]:
                  - generic [ref=e660]: A
                  - generic [ref=e667]: T
                - text: =
              - generic [ref=e675]: "0."
          - paragraph [ref=e676]: "The last equation means no further observed residuals are available beyond the fragment, not that V(s_T) must be zero. A batch boundary without a task reset also stops this batch’s recurrence while retaining the endpoint value in the last residual. If true termination coincides with a time limit, termination wins: both bootstrap and continuation are removed."
          - paragraph [ref=e677]: "For a nonterminal fragment of length T, setting lambda=1 cancels all intermediate values:"
          - generic [ref=e679]:
            - math [ref=e681]:
              - generic [ref=e683]:
                - generic [ref=e684]:
                  - generic [ref=e685]:
                    - generic [ref=e686]: A
                    - generic [ref=e687]: ^
                  - generic [ref=e688]: t
                  - generic [ref=e689]:
                    - generic [ref=e690]: λ
                    - generic [ref=e691]: =
                    - generic [ref=e692]: "1"
                - generic [ref=e693]: =
                - generic [ref=e694]:
                  - generic [ref=e695]: ∑
                  - generic [ref=e696]:
                    - generic [ref=e697]: k
                    - generic [ref=e698]: =
                    - generic [ref=e699]: t
                  - generic [ref=e700]:
                    - generic [ref=e701]: T
                    - generic [ref=e702]: −
                    - generic [ref=e703]: "1"
                - generic [ref=e704]:
                  - generic [ref=e705]: γ
                  - generic [ref=e706]:
                    - generic [ref=e707]: k
                    - generic [ref=e708]: −
                    - generic [ref=e709]: t
                - generic [ref=e710]:
                  - generic [ref=e711]: r
                  - generic [ref=e712]: k
                - generic [ref=e713]: +
                - generic [ref=e714]:
                  - generic [ref=e715]: γ
                  - generic [ref=e716]:
                    - generic [ref=e717]: T
                    - generic [ref=e718]: −
                    - generic [ref=e719]: t
                - generic [ref=e720]: V
                - generic [ref=e721]: (
                - generic [ref=e722]:
                  - generic [ref=e723]: s
                  - generic [ref=e724]: T
                - generic [ref=e725]: )
                - generic [ref=e726]: −
                - generic [ref=e727]: V
                - generic [ref=e728]: (
                - generic [ref=e729]:
                  - generic [ref=e730]: s
                  - generic [ref=e731]: t
                - generic [ref=e732]: )
                - generic [ref=e733]: .
            - generic [aria-hidden] [ref=e734]:
              - generic [ref=e735]:
                - generic [ref=e736]:
                  - generic [ref=e737]: A
                  - generic [ref=e747]:
                    - generic [ref=e748]: t
                    - generic [ref=e749]: λ=1
                - text: =
              - generic [ref=e754]:
                - generic [ref=e758]:
                  - generic [ref=e759]: k=t
                  - generic [ref=e761]: ∑
                  - generic [ref=e762]: T−1
                - generic [ref=e767]:
                  - text: γ
                  - generic [ref=e768]: k−t
                - generic [ref=e774]:
                  - text: r
                  - generic [ref=e775]: k
                - text: +
              - generic [ref=e783]:
                - generic [ref=e784]:
                  - text: γ
                  - generic [ref=e785]: T−t
                - text: V(
                - generic [ref=e791]:
                  - text: s
                  - generic [ref=e792]: T
                - text: ) −
              - generic [ref=e800]:
                - text: V(
                - generic [ref=e801]:
                  - text: s
                  - generic [ref=e802]: t
                - text: ).
          - paragraph [ref=e810]: Finite-fragment lambda=1 can therefore retain endpoint-value error. For a complete terminal episode, endpoint value is zero and the estimate becomes Monte Carlo return minus a state baseline. An inaccurate state baseline shifts conditional advantage values without necessarily biasing the score-weighted expected gradient. Action-dependent next-state bootstrap error can introduce bias, as discussed in actor–critic.
          - paragraph [ref=e811]: "Check the indices using rewards [1,2,3], state and endpoint values [0.2,0.4,0.6,0.8], gamma=0.9 and lambda=0.8:"
          - generic [ref=e813]:
            - math [ref=e815]:
              - generic [ref=e817]:
                - generic [ref=e818]: δ
                - generic [ref=e819]: =
                - generic [ref=e820]: (
                - generic [ref=e821]: "1.16"
                - generic [ref=e822]: ","
                - generic [ref=e823]: "2.14"
                - generic [ref=e824]: ","
                - generic [ref=e825]: "3.12"
                - generic [ref=e826]: )
                - generic [ref=e827]: ","
                - generic [ref=e828]:
                  - generic [ref=e829]: A
                  - generic [ref=e830]: ^
                - generic [ref=e831]: =
                - generic [ref=e832]: (
                - generic [ref=e833]: "4.318208"
                - generic [ref=e834]: ","
                - generic [ref=e835]: "4.3864"
                - generic [ref=e836]: ","
                - generic [ref=e837]: "3.12"
                - generic [ref=e838]: )
                - generic [ref=e839]: ","
                - generic [ref=e840]:
                  - generic [ref=e841]:
                    - generic [ref=e842]: A
                    - generic [ref=e843]: ^
                  - generic [ref=e844]: "0"
                  - generic [ref=e845]:
                    - generic [ref=e846]: λ
                    - generic [ref=e847]: =
                    - generic [ref=e848]: "1"
                - generic [ref=e849]: =
                - generic [ref=e850]: 5.6132.
            - generic [aria-hidden] [ref=e851]:
              - generic [ref=e852]: δ =
              - generic [ref=e853]:
                - text: (1.16, 2.14, 3.12),
                - generic [ref=e854]: A
                - text: =
              - generic [ref=e861]:
                - text: (4.318208, 4.3864, 3.12),
                - generic [ref=e862]:
                  - generic [ref=e863]: A
                  - generic [ref=e873]:
                    - generic [ref=e874]: "0"
                    - generic [ref=e875]: λ=1
                - text: =
              - generic [ref=e880]: 5.6132.
          - paragraph [ref=e881]: For example, A1=2.14+0.72 times 3.12=4.3864, then recurse backward. The last reward has exponent T−t−1, while the bootstrap exponent is T−t. This short example detects an accidental two extra discount factors when transcribing a long expression.
          - paragraph [ref=e882]: "Adding the old state value back to advantage produces a lambda-return target for the critic. An actor using the estimate must retain the time weights appropriate to its objective:"
          - generic [ref=e884]:
            - math [ref=e886]:
              - generic [ref=e888]:
                - generic [ref=e889]:
                  - generic [ref=e890]:
                    - generic [ref=e891]: V
                    - generic [ref=e892]: ^
                  - generic [ref=e893]: t
                  - generic [ref=e894]:
                    - generic [ref=e895]: t
                    - generic [ref=e896]: a
                    - generic [ref=e897]: r
                    - generic [ref=e898]: g
                    - generic [ref=e899]: e
                    - generic [ref=e900]: t
                - generic [ref=e901]: =
                - generic [ref=e902]:
                  - generic [ref=e903]:
                    - generic [ref=e904]: A
                    - generic [ref=e905]: ^
                  - generic [ref=e906]: t
                - generic [ref=e907]: +
                - generic [ref=e908]: V
                - generic [ref=e909]: (
                - generic [ref=e910]:
                  - generic [ref=e911]: s
                  - generic [ref=e912]: t
                - generic [ref=e913]: )
                - generic [ref=e914]: ","
                - generic [ref=e915]:
                  - generic [ref=e916]: g
                  - generic [ref=e917]: ^
                - generic [ref=e918]: =
                - generic [ref=e919]:
                  - generic [ref=e920]: ∑
                  - generic [ref=e921]: t
                - generic [ref=e922]:
                  - generic [ref=e923]: γ
                  - generic [ref=e924]: t
                - generic [ref=e925]: ∇
                - generic [ref=e926]: log
                - generic: ⁡
                - generic [ref=e927]:
                  - generic [ref=e928]: π
                  - generic [ref=e929]: θ
                - generic [ref=e930]: (
                - generic [ref=e931]:
                  - generic [ref=e932]: a
                  - generic [ref=e933]: t
                - generic [ref=e934]: ∣
                - generic [ref=e935]:
                  - generic [ref=e936]: s
                  - generic [ref=e937]: t
                - generic [ref=e938]: )
                - generic [ref=e939]:
                  - generic [ref=e940]:
                    - generic [ref=e941]: A
                    - generic [ref=e942]: ^
                  - generic [ref=e943]: t
                - generic [ref=e944]: .
            - generic [aria-hidden] [ref=e945]:
              - generic [ref=e946]:
                - generic [ref=e947]:
                  - generic [ref=e948]: V
                  - generic [ref=e958]:
                    - generic [ref=e959]: t
                    - generic [ref=e960]: target
                - text: =
              - generic [ref=e966]:
                - generic [ref=e967]:
                  - generic [ref=e968]: A
                  - generic [ref=e975]: t
                - text: +
              - generic [ref=e983]:
                - text: V(
                - generic [ref=e984]:
                  - text: s
                  - generic [ref=e985]: t
                - text: ),
                - generic [ref=e993]: g
                - text: =
              - generic [ref=e1003]:
                - generic [ref=e1007]:
                  - generic [ref=e1008]: t
                  - generic [ref=e1009]: ∑
                - generic [ref=e1013]:
                  - text: γ
                  - generic [ref=e1014]: t
                - text: ∇
                - generic [ref=e1019]: log
                - generic [ref=e1020]:
                  - text: π
                  - generic [ref=e1021]: θ
                - text: (
                - generic [ref=e1029]:
                  - text: a
                  - generic [ref=e1030]: t
                - text: ∣
              - generic [ref=e1038]:
                - generic [ref=e1039]:
                  - text: s
                  - generic [ref=e1040]: t
                - text: )
                - generic [ref=e1048]:
                  - generic [ref=e1049]: A
                  - generic [ref=e1056]: t
                - text: .
          - paragraph [ref=e1064]:
            - text: Targets and advantages stay fixed for this optimization round; gradients do not pass through the old critic that generated them. The GAE paper also treats gamma as a bias/variance parameter for an undiscounted objective. Its g_gamma convention must not be confused with the outer gamma^t of our start-discounted objective.
            - link "Objective convention" [ref=e1065] [cursor=pointer]:
              - /url: https://arxiv.org/pdf/1506.02438v6
          - heading "One backward loop with two boundary switches" [level=2] [ref=e1066]
          - paragraph [ref=e1067]: The standard-library program receives each transition’s current and actual successor values explicitly rather than guessing the successor from the next row of a concatenated buffer. It checks array lengths, finite values and Boolean boundary flags, then computes advantages and value targets backward. Endpoint values may come from a critic; this program computes the estimator without training an actor or critic.
          - generic [ref=e1068]:
            - code [ref=e1069]:
              - generic [ref=e1070]: "\"\"\"Finite GAE with separate bootstrap and trace-continuation masks.\"\"\""
              - generic [ref=e1071]: import json
              - generic [ref=e1072]: import math
              - generic [ref=e1073]: "def gae(rewards, values, next_values, terminated, truncated, gamma=0.9, lam=0.8):"
              - generic [ref=e1074]: n = len(rewards)
              - generic [ref=e1075]: "if not all(len(x) == n for x in (values, next_values, terminated, truncated)):"
              - generic [ref=e1076]: raise ValueError('transition arrays must have equal lengths')
              - generic [ref=e1077]: "if not 0 <= gamma <= 1 or not 0 <= lam <= 1:"
              - generic [ref=e1078]: raise ValueError('gamma and lambda must lie in [0,1]')
              - generic [ref=e1079]: "if not all(math.isfinite(x) for seq in (rewards, values, next_values) for x in seq):"
              - generic [ref=e1080]: raise ValueError('finite rewards and values required')
              - generic [ref=e1081]: "if not all(type(x) is bool for seq in (terminated, truncated) for x in seq):"
              - generic [ref=e1082]: raise ValueError('termination flags must be booleans')
              - generic [ref=e1083]: deltas = [r+(0. if end else gamma*nv)-v
              - generic [ref=e1084]: for r, v, nv, end in zip(rewards, values, next_values, terminated)]
              - generic [ref=e1085]: advantages, carry = [0.]*n, 0.
              - generic [ref=e1086]: "for t in reversed(range(n)):"
              - generic [ref=e1087]: continuation = not (terminated[t] or truncated[t])
              - generic [ref=e1088]: carry = deltas[t] + (gamma*lam*carry if continuation else 0.)
              - generic [ref=e1089]: advantages[t] = carry
              - generic [ref=e1090]: "return {'deltas': deltas, 'advantages': advantages,"
              - generic [ref=e1091]: "'value_targets': [a+v for a, v in zip(advantages, values)]}"
              - generic [ref=e1092]: "def main():"
              - generic [ref=e1093]: args = ([1., 2., 3.], [0.2, 0.4, 0.6], [0.4, 0.6, 0.8], [False]*3, [False, False, True])
              - generic [ref=e1094]: "print(json.dumps({'fragment': gae(*args), 'lambda_one': gae(*args, lam=1.),"
              - generic [ref=e1095]: "'terminal': gae([2.], [0.4], [10.], [True], [False]),"
              - generic [ref=e1096]: "'time_limit': gae([2.], [0.4], [10.], [False], [True]),"
              - generic [ref=e1097]: "'reset_boundary': gae([1., 100.], [0., 0.], [2., 0.],"
              - generic [ref=e1098]: "[False, True], [True, False])}, indent=2))"
              - generic [ref=e1099]: "if __name__ == '__main__':"
              - generic [ref=e1100]: main()
            - button "Copy" [ref=e1101] [cursor=pointer]
          - group [ref=e1102]:
            - generic "Inspect the complete recorded output" [ref=e1103]
          - paragraph [ref=e1104]: "The terminal example gives advantage 1.6; the time-limit example gives 10.6. In the concatenated example, a truncated transition has reward 1 and next value 2, followed by a different episode with reward 100. The first advantage remains 2.8: the 100 must not flow backward across the reset. Reverse recurrence takes O(T) time, O(T) output space and O(1) extra accumulator space. Summing all later residuals separately at every position takes O(T squared) work."
          - heading "Lambda does not automatically remove bias" [level=2] [ref=e1105]
          - paragraph [ref=e1106]: Smaller lambda relies more on short bootstrap estimates, while larger lambda uses longer stretches of realized random rewards. The usual bias/variance trend is useful but is not a strict monotonic theorem for every environment, critic and sample. Exact value is a common sufficient condition; an inexact value may sometimes add only a canceling state-baseline shift.
          - paragraph [ref=e1107]:
            - text: The paper’s gamma-just condition concerns the score-weighted expectation, not unbiased advantage values for every state-action pair. Advantage normalization is a separate operation. Dividing by batch standard deviation changes scale, and subtracting a same-batch mean introduces data dependence; the fixed-baseline proof does not automatically apply. Zero variance needs a guard. Our program omits normalization to preserve hand-checkable values.
            - link "Original definition" [ref=e1108] [cursor=pointer]:
              - /url: https://arxiv.org/pdf/1506.02438v6
            - link "Implementation boundaries" [ref=e1109] [cursor=pointer]:
              - /url: https://github.com/openai/spinningup/blob/038665d62d569055401d91856abb287263096178/docs/algorithms/ppo.rst
          - heading "Put the boundary into the equation" [level=2] [ref=e1110]
          - list [ref=e1111]:
            - listitem [ref=e1112]:
              - text: What are the example’s advantages at lambda=0?
              - strong [ref=e1113]: "Answer:"
              - text: "[1.16,2.14,3.12], the individual TD residuals. Gamma has not become zero."
            - listitem [ref=e1114]:
              - text: Why is A0=5.6132 at lambda=1?
              - strong [ref=e1115]: "Answer:"
              - text: It is 1+0.9 times 2+0.9 squared times 3+0.9 cubed times 0.8−0.2. The final two terms are endpoint bootstrap and current baseline.
            - listitem [ref=e1116]:
              - text: Which mask closes when a reset episode immediately follows a truncation?
              - strong [ref=e1117]: "Answer:"
              - text: Close residual continuation c but retain bootstrap b if the original task did not truly terminate. The next value must correspond to the pre-reset observation.
            - listitem [ref=e1118]:
              - text: How can lambda=0.2 and 0.9 be compared without relying on one update?
              - strong [ref=e1119]: "Answer:"
              - text: Fix the environment, sampling policy and critic; repeatedly sample to estimate gradient mean and variance. Use a small exactly solvable environment to measure bias separately. Report fragment length and boundary treatment before discussing training returns.
          - heading "The selected version and the actual implementation" [level=2] [ref=e1120]
          - paragraph [ref=e1121]:
            - text: GAE was first posted 2015-06-08 and identifies ICLR 2016. The actual reading here uses arXiv v6 dated 2018-10-20, PDF 1–5, covering residual expansion, gamma-just and estimator conditions. Later result tables and appendices were not audited.
            - link "GAE v6" [ref=e1122] [cursor=pointer]:
              - /url: https://arxiv.org/pdf/1506.02438v6
          - paragraph [ref=e1123]:
            - text: Spinning Up commit 038665d, PPO documentation 1–139 and specified PyTorch code ranges were read for buffer and optimization boundaries. Its backward discounted-sum idea provides a comparison, while this program explicitly separates termination, truncation and reset. Upstream code was neither executed nor copied, and no control benchmark was reproduced.
            - link "Implementation reference" [ref=e1124] [cursor=pointer]:
              - /url: https://github.com/openai/spinningup/blob/038665d62d569055401d91856abb287263096178/docs/algorithms/ppo.rst
        - region "Knowledge check" [ref=e1127]:
          - heading "Make a prediction, then check" [level=2] [ref=e1128]
          - paragraph [ref=e1129]: At an external time limit with a valuable continuing next state, how should GAE handle the boundary?
          - group "Choose one answer" [ref=e1130]:
            - generic [ref=e1132]:
              - radio "Keep endpoint bootstrap and stop the residual chain before the reset episode." [ref=e1133]
              - text: Keep endpoint bootstrap and stop the residual chain before the reset episode.
            - generic [ref=e1134]:
              - radio "Remove both, treating truncation as task termination." [ref=e1135]
              - text: Remove both, treating truncation as task termination.
            - generic [ref=e1136]:
              - radio "Keep both and recurse into the reset episode." [ref=e1137]
              - text: Keep both and recurse into the reset episode.
          - button "Check answer" [disabled] [ref=e1138]
        - generic [ref=e1139]:
          - heading "Learning objectives" [level=2] [ref=e1140]
          - list [ref=e1141]:
            - listitem [ref=e1142]: Derive weighted TD-residual sums and their reverse recurrence from multi-step bootstrap returns.
            - listitem [ref=e1143]: Distinguish bootstrap and trace-continuation masks, retaining the endpoint value at lambda=1 on a finite fragment.
          - heading "Prerequisites & connections" [level=2] [ref=e1144]
          - list [ref=e1145]:
            - listitem [ref=e1146]:
              - link "Actor–critic methods" [ref=e1147] [cursor=pointer]:
                - /url: /en/wiki/actor-critic/
            - listitem [ref=e1148]:
              - link "Eligibility traces" [ref=e1149] [cursor=pointer]:
                - /url: /en/wiki/eligibility-traces/
          - link "Explore related knowledge →" [ref=e1150] [cursor=pointer]:
            - /url: /en/graph/?topic=advantage-estimation
        - generic [ref=e1151]:
          - heading "References" [level=2] [ref=e1152]
          - list [ref=e1153]:
            - listitem [ref=e1154]:
              - link "High-Dimensional Continuous Control Using Generalized Advantage Estimation — arXiv v6" [ref=e1155] [cursor=pointer]:
                - /url: https://arxiv.org/pdf/1506.02438v6
              - text: John Schulman; Philipp Moritz; Sergey Levine; Michael I. Jordan; Pieter Abbeel · 2018
            - listitem [ref=e1156]:
              - link "Spinning Up — scoped PPO documentation and PyTorch buffer/update" [ref=e1157] [cursor=pointer]:
                - /url: https://github.com/openai/spinningup/blob/038665d62d569055401d91856abb287263096178/docs/algorithms/ppo.rst
              - text: OpenAI; Joshua Achiam and contributors · 2020
          - paragraph [ref=e1158]: "Version1 · Editorial status: Recorded technical checks completed"
          - group [ref=e1159]:
            - generic "View technical check record (AI)" [ref=e1160]
        - generic [ref=e1161]:
          - paragraph [ref=e1162]: Related topics
          - navigation "Related topics" [ref=e1163]:
            - link "REINFORCE →" [ref=e1164] [cursor=pointer]:
              - /url: /en/wiki/reinforce/
            - link "Actor–critic methods →" [ref=e1165] [cursor=pointer]:
              - /url: /en/wiki/actor-critic/
      - complementary [ref=e1166]:
        - heading "On this page" [level=2] [ref=e1167]
        - link "Intuition" [ref=e1168] [cursor=pointer]:
          - /url: "#intuition"
        - link "Mathematics & method" [ref=e1169] [cursor=pointer]:
          - /url: "#theory"
        - link "Implementation" [ref=e1170] [cursor=pointer]:
          - /url: "#implementation"
        - link "Limitations" [ref=e1171] [cursor=pointer]:
          - /url: "#limitations"
        - link "Exercises" [ref=e1172] [cursor=pointer]:
          - /url: "#exercises"
        - link "Research connections" [ref=e1173] [cursor=pointer]:
          - /url: "#research"
        - link "Prerequisites" [ref=e1174] [cursor=pointer]:
          - /url: "#prerequisites"
        - link "References" [ref=e1175] [cursor=pointer]:
          - /url: "#references"
        - generic [ref=e1176]:
          - paragraph [ref=e1177]: Source material
          - link "High-Dimensional Continuous Control Using Generalized Advantage Estimation — arXiv v6 ↗" [ref=e1178] [cursor=pointer]:
            - /url: https://arxiv.org/pdf/1506.02438v6
    - generic [ref=e1179]:
      - generic [ref=e1180]: Work in progress · 710 readable articles · Edition cutoff 2026-09-04
      - link "View coverage & editorial status →" [ref=e1181] [cursor=pointer]:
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