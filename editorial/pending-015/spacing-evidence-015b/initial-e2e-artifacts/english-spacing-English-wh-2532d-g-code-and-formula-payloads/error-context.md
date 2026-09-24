# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: english-spacing.spec.ts >> English whitespace preserves reinforce reading, code and formula payloads
- Location: tests/e2e/english-spacing.spec.ts:10:3

# Error details

```
Error: expect(received).toContain(expected) // indexOf

Expected substring: ", going right costs 0.1 before action 1 earns 1; on the left, action 0 earns 0.4. Discount the final reward by 0.9. One successful right-branch episode returns 0.8, but abruptly making both sampled actions certain is not a reliable update. REINFORCE multiplies return by each action's log-probability gradient and averages such samples to estimate an update direction. "
Received string:    "An episode ended. Which actions should become more likely?
In the two-step game from policy gradients, going right costs 0.1 before action 1 earns 1; on the left, action 0 earns 0.4. Discount the final reward by 0.9. One successful right-branch episode returns 0.8, but abruptly making both sampled actions certain is not a reliable update. REINFORCE multiplies return by each action’s log-probability gradient and averages such samples to estimate an update direction. Original REINFORCE
It can wait for a complete episode without learning a next-state value. The cost is that later randomness affects many earlier action gradients. As with Monte Carlo value estimation, episodes must actually end, or the treatment of truncation must be explicit.
At p=0.8 the value baseline increases this one-step gradient variance; separate two-step runs retain every seed.
Return sets the weight; the score tells a probability how to move
Let J_gamma discount return from the start. Collect B independent episodes under one frozen policy. Let z_t be the action log-probability gradient, G_t the return discounted relative to time t, and b_t a baseline independent of the current action. The update is:
Gt=∑k=tT−1γk−trk,zt=∇θlog⁡πθ(at∣st),θ←θ+αB∑i=1B∑tγtzit(Git−bit).G_t=\\sum_{k=t}^{T-1}\\gamma^{k-t}r_k,\\qquad z_t=\\nabla_\\theta\\log\\pi_\\theta(a_t\\mid s_t),\\qquad
\\theta\\leftarrow\\theta+\\frac{\\alpha}{B}\\sum_{i=1}^{B}\\sum_t\\gamma^t z_{it}(G_{it}-b_{it}).Gt​=k=t∑T−1​γk−trk​,zt​=∇θ​logπθ​(at​∣st​),θ←θ+Bα​i=1∑B​t∑​γtzit​(Git​−bit​).
Reward-to-go removes past rewards the current action cannot influence while preserving the expectation. The outer gamma^t belongs to the start-discounted objective. This program averages across episodes after summing within each episode; separately dividing by each episode’s length could change the relative weights of different-length episodes. Discounted objective Reward-to-go
Given the current state, time and frozen learning history, an action-independent baseline satisfies:
Ea[ztbt∣st]=bt∑a∇θπθ(a∣st)=0,E[zt(Gt−bt)]=E[ztGt].\\mathbb E_a[z_t b_t\\mid s_t]=b_t\\sum_a\\nabla_\\theta\\pi_\\theta(a\\mid s_t)=0,\\qquad
\\mathbb E[z_t(G_t-b_t)]=\\mathbb E[z_tG_t].Ea​[zt​bt​∣st​]=bt​a∑​∇θ​πθ​(a∣st​)=0,E[zt​(Gt​−bt​)]=E[zt​Gt​].
Fitting a baseline on the current batch before forming that batch’s actor gradient can make it depend on the sampled actions. The identity does not automatically cover that dependence. Cross-fitting, separate baseline data or an explicit dependence analysis are possible remedies. Here the old baseline remains fixed throughout sampling; only after the actor update does the batch fit the baseline for the next batch.
State value is an interpretable baseline but need not minimize variance. At one fixed state, the mean of vector gradient z(G−b) does not depend on b. Minimizing the trace of its covariance therefore amounts to minimizing its second moment. Differentiating with respect to a scalar baseline gives:
b∗=E[∥z∥2G]E[∥z∥2],E[∥z∥2]>0.b^*=\\frac{\\mathbb E[\\lVert z\\rVert^2G]}{\\mathbb E[\\lVert z\\rVert^2]},\\qquad \\mathbb E[\\lVert z\\rVert^2]>0.b∗=E[∥z∥2]E[∥z∥2G]​,E[∥z∥2]>0.
This minimizes the covariance trace for this one state contribution, not all cross-time covariances in a general trajectory gradient or every coordinate separately. Only under additional conditions can the squared-score weight be dropped to give ordinary expected return.
Consider a one-step Bernoulli policy with action 1 probability p=0.8, reward equal to action a and a logit parameter. Its score is a−p. Exact results for zero baseline, value baseline 0.8 and optimal baseline 0.2 are:
E[z(G−b)]=0.16,b00.80.2Var⁡[z(G−b)]4/62536/6250.\\mathbb E[z(G-b)]=0.16,\\qquad
\\begin{array}{c|ccc}b&0&0.8&0.2\\\\\\operatorname{Var}[z(G-b)]&4/625&36/625&0\\end{array}.E[z(G−b)]=0.16,bVar[z(G−b)]​04/625​0.836/625​0.20​.
At b=0.2, action 0 yields(−0.8)(−0.2)=0.16 and action 1 yields 0.2 times 0.8=0.16. Both outcomes agree. The value baseline has nine times the zero-baseline variance here. This is a local arithmetic counterexample, not advice to discard value baselines in general training.
For the two-step game, let p0 be the probability of going right and pL,pR the action 1 probabilities on each branch. The true expectation supplies a training-independent evaluation:
J0.9=(1−p0) 0.9 0.4(1−pL)+p0(−0.1+0.9pR),J0.9(0,0,0)=0.265.J_{0.9}=(1-p_0)\\,0.9\\,0.4(1-p_L)+p_0(-0.1+0.9p_R),\\qquad J_{0.9}(0,0,0)=0.265.J0.9​=(1−p0​)0.90.4(1−pL​)+p0​(−0.1+0.9pR​),J0.9​(0,0,0)=0.265.
The three zeros in the last expression are logits, not probabilities: each probability is 0.5. The optimal deterministic route returns 0.8.
Collect a batch before updating either table
The standard-library program uses 16 episodes per batch,400 updates and actor learning rate 0.4. A learned state baseline moves toward its batch-average return with rate 0.2; unvisited states keep their values. Zero-baseline and learned-baseline variants each run seeds 0–7. Policy and baseline stay frozen within a batch, and output retains every seed’s exact expected return.
\"\"\"Episodic REINFORCE with a baseline frozen before each sampled batch.\"\"\"
import json
import math
import random··
def sigmoid(x):
    if not math.isfinite(x):
        raise ValueError('finite logit required')
    return 1/(1+math.exp(-x)) if x >= 0 else math.exp(x)/(1+math.exp(x))··
def expected_return(theta, gamma=0.9):
    p0, left, right = map(sigmoid, theta)
    return (1-p0)*gamma*0.4*(1-left)+p0*(-0.1+gamma*right)··
def sample_episode(theta, rng):
    p = list(map(sigmoid, theta))
    a0 = int(rng.random() < p[0])
    branch = 1+a0
    a1 = int(rng.random() < p[branch])
    return [(0, a0, -0.1*a0), (branch, a1, float(a1) if a0 else 0.4*(1-a1))]··
def episode_gradient(theta, episode, baseline, gamma=0.9):
    \"\"\"Old policy and baseline are fixed for the complete episode.\"\"\"
    g, returns, ret = [0., 0., 0.], [], 0.
    for _, _, reward in reversed(episode):
        ret = reward+gamma*ret
        returns.append(ret)
    returns.reverse()
    for t, ((state, action, _), ret) in enumerate(zip(episode, returns)):
        g[state] += gamma**t*(action-sigmoid(theta[state]))*(ret-baseline[state])
    return g, returns··
def train(seed=0, iterations=400, batch_size=16, lr=0.4, use_baseline=True):
    if iterations < 0 or batch_size < 1 or not math.isfinite(lr) or lr <= 0:
        raise ValueError('nonnegative iterations, positive batch size and learning rate required')
    rng, theta, baseline = random.Random(seed), [0., 0., 0.], [0., 0., 0.]
    for _ in range(iterations):
        gradients, targets = [0., 0., 0.], [[], [], []]
        # Nothing updates until the entire on-policy batch has been collected.
        for _ in range(batch_size):
            episode = sample_episode(theta, rng)
            grad, returns = episode_gradient(theta, episode, baseline)
            gradients = [x+y for x, y in zip(gradients, grad)]
            for (state, _, _), ret in zip(episode, returns):
                targets[state].append(ret)
        theta = [x+lr*g/batch_size for x, g in zip(theta, gradients)]
        if use_baseline:
            for state, samples in enumerate(targets):
                if samples:
                    baseline[state] += 0.2*(sum(samples)/len(samples)-baseline[state])
    return {'seed': seed, 'return': expected_return(theta), 'logits': theta}··
def bernoulli_gradient_moments(p, baseline):
    if not 0 < p < 1 or not math.isfinite(baseline):
        raise ValueError('p in (0,1) and finite baseline required')
    terms = [(1-p, (-p)*(-baseline)), (p, (1-p)*(1-baseline))]
    mean = sum(weight*g for weight, g in terms)
    return {'mean': mean, 'variance': sum(weight*(g-mean)**2 for weight, g in terms)}··
def main():
    runs = {name: [train(seed, use_baseline=use) for seed in range(8)]
            for name, use in [('zero_baseline', False), ('learned_baseline', True)]}
    print(json.dumps({'initial_return': expected_return([0., 0., 0.]),
                     'optimal_return': 0.8, 'runs': runs,
                     'failures_below_0_7': {name: [r['seed'] for r in rows if r['return'] < 0.7]
                                          for name, rows in runs.items()},
                     'p_0_8_moments': {str(b): bernoulli_gradient_moments(0.8, b)
                                      for b in (0., 0.8, 0.2)}}, indent=2))··
if __name__ == '__main__':
    main()Copy
Inspect the complete recorded output{
  \"initial_return\": 0.265,
  \"optimal_return\": 0.8,
  \"runs\": {
    \"zero_baseline\": [
      {
        \"seed\": 0,
        \"return\": 0.7854301037046606,
        \"logits\": [
          4.259959677058475,
          -1.1229066206961638,
          4.80450499732589
        ]
      },
      {
        \"seed\": 1,
        \"return\": 0.7853456727039227,
        \"logits\": [
          4.245423213452434,
          -1.1138746931080217,
          4.808546657304588
        ]
      },
      {
        \"seed\": 2,
        \"return\": 0.7855351503258651,
        \"logits\": [
          4.267012670321997,
          -1.0474776135237511,
          4.822220566790887
        ]
      },
      {
        \"seed\": 3,
        \"return\": 0.7856210916863787,
        \"logits\": [
          4.2872818359617835,
          -1.0776073994613355,
          4.810037205708471
        ]
      },
      {
        \"seed\": 4,
        \"return\": 0.7850140766295528,
        \"logits\": [
          4.1965503871303875,
          -1.0912752939320158,
          4.816252091417712
        ]
      },
      {
        \"seed\": 5,
        \"return\": 0.7853920896497786,
        \"logits\": [
          4.242732110755607,
          -1.1204044921936993,
          4.816978351474286
        ]
      },
      {
        \"seed\": 6,
        \"return\": 0.7855722323132484,
        \"logits\": [
          4.285137782844394,
          -0.9726319924301566,
          4.819344555779045
        ]
      },
      {
        \"seed\": 7,
        \"return\": 0.7857910413349127,
        \"logits\": [
          4.315598913020313,
          -0.916789303751068,
          4.8276620496702085
        ]
      }
    ],
    \"learned_baseline\": [
      {
        \"seed\": 0,
        \"return\": 0.7852777777718062,
        \"logits\": [
          4.266291925667588,
          -1.117144646234485,
          4.777990751123101
        ]
      },
      {
        \"seed\": 1,
        \"return\": 0.7858233228722652,
        \"logits\": [
          4.284002459221973,
          -1.034318355625502,
          4.848094942432917
        ]
      },
      {
        \"seed\": 2,
        \"return\": 0.7855394179507232,
        \"logits\": [
          4.25048552643619,
          -1.0235472053412273,
          4.843393263597488
        ]
      },
      {
        \"seed\": 3,
        \"return\": 0.7856745355298493,
        \"logits\": [
          4.238484361075901,
          -1.1035589131750387,
          4.8647294902510625
        ]
      },
      {
        \"seed\": 4,
        \"return\": 0.7856179785611188,
        \"logits\": [
          4.36465302083818,
          -1.0753649230080067,
          4.73907953581004
        ]
      },
      {
        \"seed\": 5,
        \"return\": 0.7863301508456916,
        \"logits\": [
          4.3688771813842,
          -1.0854825846094596,
          4.831681521464777
        ]
      },
      {
        \"seed\": 6,
        \"return\": 0.7848818059185237,
        \"logits\": [
          4.261119248604663,
          -1.0207612113051507,
          4.742227720208462
        ]
      },
      {
        \"seed\": 7,
        \"return\": 0.7862500424060973,
        \"logits\": [
          4.343950288926442,
          -0.9871058862860478,
          4.85648802994492
        ]
      }
    ]
  },
  \"failures_below_0_7\": {
    \"zero_baseline\": [],
    \"learned_baseline\": []
  },
  \"p_0_8_moments\": {
    \"0.0\": {
      \"mean\": 0.15999999999999998,
      \"variance\": 0.006399999999999996
    },
    \"0.8\": {
      \"mean\": 0.15999999999999998,
      \"variance\": 0.05760000000000002
    },
    \"0.2\": {
      \"mean\": 0.15999999999999998,
      \"variance\": 6.162975822039153e-34
    }
  }
}Copy
All eight seeds in both groups exceed the preset 0.7 check threshold, ending around 0.785–0.786. This is not evidence that baseline learning improved training performance. As policies diverge, the same seed does not ensure identical episode data in both groups. The separate one-step variance calculation uses exact enumeration and is easier to interpret.
B episodes of length T with d parameters require O(BTd) gradient-accumulation work. Returns can be computed backward in O(T) per trajectory. This implementation retains the current trajectory and per-state return targets, the latter occupying up to O(BT) space. Neural policies add forward and backward computation costs.
The cost of waiting for an episode
REINFORCE does not bootstrap, so under this finite-episode sampling setup it does not introduce critic next-value error. Long episodes increase waiting time and gradient variability. A continuing task cannot simply wait for a complete return. Artificially truncating and treating later rewards as zero changes the objective; adding a terminal value introduces bootstrap error.
A single update can lower true return, especially with a large step. Williams’s expected-gradient statements and baseline conditions do not promise improvement at every step or seed; generalized REINFORCE step-size factors also have dependence restrictions. Original conditions For more frequent updates consider actor–critic. Repeatedly optimizing the same batch also requires explaining the old-policy distribution and probability ratios.
Give a plausible baseline a counterexample·
Why form the actor gradient before updating the baseline? Answer: The baseline then depends only on earlier data, not the current batch’s action conditional on state and history. Fitting and reusing the same batch does not automatically preserve the zero-mean proof.
For p=0.8 and b=0, what gradients can occur? Answer: Action 0 gives zero with probability 0.2; action 1 gives 0.2 with probability 0.8. Their mean is 0.16 and variance is 0.2 times 0.16 squared plus 0.8 times 0.04 squared, or 4/625.
With varying episode lengths, is averaging inside each episode before averaging episodes still the original gradient estimator? Answer: Generally not. It adds a1/T weight and downweights longer episodes. Here gradients are summed within an episode before averaging episodes.
How would you adapt to a deployment task without a natural endpoint? Answer: First specify a finite-horizon, discounted or average-reward objective, then choose fragment bootstrapping or an appropriate continuing-task algorithm. Record truncation separately from termination and check endpoint-value error; a loop limit alone is not task termination.·
Check the original conditions and the modern episodic form separately
Williams’s 1992 paper gives REINFORCE gradient rules. The reading here covers PDF 4–7, including conditional baseline independence and the Bernoulli-logistic score, but not all delayed-reward chapters or appendices. Publisher metadata identifies May 1992, Machine Learning 8:229–256. The publisher PDF failed to download, so the original-paper mirror was used. Original paper
The pinned Spinning Up derivation supports the finite-episode and causal reward-to-go explanations; Sutton and colleagues’1999 PDF 2–4 covers the discounted start-state objective and occupancy. Teaching derivation Policy-gradient theorem The game, training settings and variance example are original teaching experiments, not benchmark replications."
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
      - /url: /zh/wiki/reinforce/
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
        - 'heading "REINFORCE: adjust action probabilities from complete episodes" [level=1] [ref=e99]'
        - paragraph [ref=e100]: REINFORCE
        - paragraph [ref=e101]: Run sampled training in a two-step environment and inspect reward-to-go, baselines and gradient variance.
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
          - heading "An episode ended. Which actions should become more likely?" [level=2] [ref=e117]
          - paragraph [ref=e118]:
            - text: In the two-step game from
            - link "policy gradients" [ref=e119] [cursor=pointer]:
              - /url: /en/catalogue/?topic=policy-gradients/
            - text: ", going right costs 0.1 before action 1 earns 1; on the left, action 0 earns 0.4. Discount the final reward by 0.9. One successful right-branch episode returns 0.8, but abruptly making both sampled actions certain is not a reliable update. REINFORCE multiplies return by each action’s log-probability gradient and averages such samples to estimate an update direction."
            - link "Original REINFORCE" [ref=e120] [cursor=pointer]:
              - /url: https://doi.org/10.1007/BF00992696
          - paragraph [ref=e121]:
            - text: It can wait for a complete episode without learning a next-state value. The cost is that later randomness affects many earlier action gradients. As with
            - link "Monte Carlo value estimation" [ref=e122] [cursor=pointer]:
              - /url: /en/wiki/monte-carlo-rl/
            - text: ", episodes must actually end, or the treatment of truncation must be explicit."
          - figure "At p=0.8 the value baseline increases this one-step gradient variance; separate two-step runs retain every seed." [ref=e123]:
            - img "At p=0.8 the value baseline increases this one-step gradient variance; separate two-step runs retain every seed." [ref=e125]
          - heading "Return sets the weight; the score tells a probability how to move" [level=2] [ref=e127]
          - paragraph [ref=e128]: "Let J_gamma discount return from the start. Collect B independent episodes under one frozen policy. Let z_t be the action log-probability gradient, G_t the return discounted relative to time t, and b_t a baseline independent of the current action. The update is:"
          - generic [ref=e130]:
            - math [ref=e132]:
              - generic [ref=e134]:
                - generic [ref=e135]:
                  - generic [ref=e136]: G
                  - generic [ref=e137]: t
                - generic [ref=e138]: =
                - generic [ref=e139]:
                  - generic [ref=e140]: ∑
                  - generic [ref=e141]:
                    - generic [ref=e142]: k
                    - generic [ref=e143]: =
                    - generic [ref=e144]: t
                  - generic [ref=e145]:
                    - generic [ref=e146]: T
                    - generic [ref=e147]: −
                    - generic [ref=e148]: "1"
                - generic [ref=e149]:
                  - generic [ref=e150]: γ
                  - generic [ref=e151]:
                    - generic [ref=e152]: k
                    - generic [ref=e153]: −
                    - generic [ref=e154]: t
                - generic [ref=e155]:
                  - generic [ref=e156]: r
                  - generic [ref=e157]: k
                - generic [ref=e158]: ","
                - generic [ref=e159]:
                  - generic [ref=e160]: z
                  - generic [ref=e161]: t
                - generic [ref=e162]: =
                - generic [ref=e163]:
                  - generic [ref=e164]: ∇
                  - generic [ref=e165]: θ
                - generic [ref=e166]: log
                - generic: ⁡
                - generic [ref=e167]:
                  - generic [ref=e168]: π
                  - generic [ref=e169]: θ
                - generic [ref=e170]: (
                - generic [ref=e171]:
                  - generic [ref=e172]: a
                  - generic [ref=e173]: t
                - generic [ref=e174]: ∣
                - generic [ref=e175]:
                  - generic [ref=e176]: s
                  - generic [ref=e177]: t
                - generic [ref=e178]: )
                - generic [ref=e179]: ","
                - generic [ref=e180]: θ
                - generic [ref=e181]: ←
                - generic [ref=e182]: θ
                - generic [ref=e183]: +
                - generic [ref=e184]:
                  - generic [ref=e185]: α
                  - generic [ref=e186]: B
                - generic [ref=e187]:
                  - generic [ref=e188]: ∑
                  - generic [ref=e189]:
                    - generic [ref=e190]: i
                    - generic [ref=e191]: =
                    - generic [ref=e192]: "1"
                  - generic [ref=e193]: B
                - generic [ref=e194]:
                  - generic [ref=e195]: ∑
                  - generic [ref=e196]: t
                - generic [ref=e197]:
                  - generic [ref=e198]: γ
                  - generic [ref=e199]: t
                - generic [ref=e200]:
                  - generic [ref=e201]: z
                  - generic [ref=e202]:
                    - generic [ref=e203]: i
                    - generic [ref=e204]: t
                - generic [ref=e205]: (
                - generic [ref=e206]:
                  - generic [ref=e207]: G
                  - generic [ref=e208]:
                    - generic [ref=e209]: i
                    - generic [ref=e210]: t
                - generic [ref=e211]: −
                - generic [ref=e212]:
                  - generic [ref=e213]: b
                  - generic [ref=e214]:
                    - generic [ref=e215]: i
                    - generic [ref=e216]: t
                - generic [ref=e217]: )
                - generic [ref=e218]: .
            - generic [aria-hidden] [ref=e219]:
              - generic [ref=e220]:
                - generic [ref=e221]:
                  - text: G
                  - generic [ref=e222]: t
                - text: =
              - generic [ref=e230]:
                - generic [ref=e234]:
                  - generic [ref=e235]: k=t
                  - generic [ref=e237]: ∑
                  - generic [ref=e238]: T−1
                - generic [ref=e243]:
                  - text: γ
                  - generic [ref=e244]: k−t
                - generic [ref=e250]:
                  - text: r
                  - generic [ref=e251]: k
                - text: ","
                - generic [ref=e259]:
                  - text: z
                  - generic [ref=e260]: t
                - text: =
              - generic [ref=e268]:
                - generic [ref=e269]:
                  - text: ∇
                  - generic [ref=e270]: θ
                - generic [ref=e278]: log
                - generic [ref=e279]:
                  - text: π
                  - generic [ref=e280]: θ
                - text: (
                - generic [ref=e288]:
                  - text: a
                  - generic [ref=e289]: t
                - text: ∣
              - generic [ref=e297]:
                - generic [ref=e298]:
                  - text: s
                  - generic [ref=e299]: t
                - text: ), θ ←
              - generic [ref=e307]: θ +
              - generic [ref=e308]:
                - generic [ref=e313]:
                  - generic [ref=e314]: B
                  - generic [ref=e316]: α
                - generic [ref=e323]:
                  - generic [ref=e324]: i=1
                  - generic [ref=e326]: ∑
                  - generic [ref=e327]: B
                - generic [ref=e335]:
                  - generic [ref=e336]: t
                  - generic [ref=e337]: ∑
                - generic [ref=e341]:
                  - text: γ
                  - generic [ref=e342]: t
                - generic [ref=e347]:
                  - text: z
                  - generic [ref=e348]: it
                - text: (
                - generic [ref=e357]:
                  - text: G
                  - generic [ref=e358]: it
                - text: −
              - generic [ref=e367]:
                - generic [ref=e368]:
                  - text: b
                  - generic [ref=e369]: it
                - text: ).
          - paragraph [ref=e378]:
            - text: Reward-to-go removes past rewards the current action cannot influence while preserving the expectation. The outer gamma^t belongs to the start-discounted objective. This program averages across episodes after summing within each episode; separately dividing by each episode’s length could change the relative weights of different-length episodes.
            - link "Discounted objective" [ref=e379] [cursor=pointer]:
              - /url: https://papers.nips.cc/paper/1713-policy-gradient-methods-for-reinforcement-learning-with-function-approximation.pdf
            - link "Reward-to-go" [ref=e380] [cursor=pointer]:
              - /url: https://github.com/openai/spinningup/blob/038665d62d569055401d91856abb287263096178/docs/spinningup/rl_intro3.rst
          - paragraph [ref=e381]: "Given the current state, time and frozen learning history, an action-independent baseline satisfies:"
          - generic [ref=e383]:
            - math [ref=e385]:
              - generic [ref=e387]:
                - generic [ref=e388]:
                  - generic [ref=e389]: E
                  - generic [ref=e390]: a
                - generic [ref=e391]: "["
                - generic [ref=e392]:
                  - generic [ref=e393]: z
                  - generic [ref=e394]: t
                - generic [ref=e395]:
                  - generic [ref=e396]: b
                  - generic [ref=e397]: t
                - generic [ref=e398]: ∣
                - generic [ref=e399]:
                  - generic [ref=e400]: s
                  - generic [ref=e401]: t
                - generic [ref=e402]: "]"
                - generic [ref=e403]: =
                - generic [ref=e404]:
                  - generic [ref=e405]: b
                  - generic [ref=e406]: t
                - generic [ref=e407]:
                  - generic [ref=e408]: ∑
                  - generic [ref=e409]: a
                - generic [ref=e410]:
                  - generic [ref=e411]: ∇
                  - generic [ref=e412]: θ
                - generic [ref=e413]:
                  - generic [ref=e414]: π
                  - generic [ref=e415]: θ
                - generic [ref=e416]: (
                - generic [ref=e417]: a
                - generic [ref=e418]: ∣
                - generic [ref=e419]:
                  - generic [ref=e420]: s
                  - generic [ref=e421]: t
                - generic [ref=e422]: )
                - generic [ref=e423]: =
                - generic [ref=e424]: "0"
                - generic [ref=e425]: ","
                - generic [ref=e426]: E
                - generic [ref=e427]: "["
                - generic [ref=e428]:
                  - generic [ref=e429]: z
                  - generic [ref=e430]: t
                - generic [ref=e431]: (
                - generic [ref=e432]:
                  - generic [ref=e433]: G
                  - generic [ref=e434]: t
                - generic [ref=e435]: −
                - generic [ref=e436]:
                  - generic [ref=e437]: b
                  - generic [ref=e438]: t
                - generic [ref=e439]: )
                - generic [ref=e440]: "]"
                - generic [ref=e441]: =
                - generic [ref=e442]: E
                - generic [ref=e443]: "["
                - generic [ref=e444]:
                  - generic [ref=e445]: z
                  - generic [ref=e446]: t
                - generic [ref=e447]:
                  - generic [ref=e448]: G
                  - generic [ref=e449]: t
                - generic [ref=e450]: "]"
                - generic [ref=e451]: .
            - generic [aria-hidden] [ref=e452]:
              - generic [ref=e453]:
                - generic [ref=e454]:
                  - text: E
                  - generic [ref=e455]: a
                - text: "["
                - generic [ref=e463]:
                  - text: z
                  - generic [ref=e464]: t
                - generic [ref=e472]:
                  - text: b
                  - generic [ref=e473]: t
                - text: ∣
              - generic [ref=e481]:
                - generic [ref=e482]:
                  - text: s
                  - generic [ref=e483]: t
                - text: "] ="
              - generic [ref=e491]:
                - generic [ref=e492]:
                  - text: b
                  - generic [ref=e493]: t
                - generic [ref=e504]:
                  - generic [ref=e505]: a
                  - generic [ref=e506]: ∑
                - generic [ref=e510]:
                  - text: ∇
                  - generic [ref=e511]: θ
                - generic [ref=e519]:
                  - text: π
                  - generic [ref=e520]: θ
                - text: (a ∣
              - generic [ref=e528]:
                - generic [ref=e529]:
                  - text: s
                  - generic [ref=e530]: t
                - text: ) =
              - generic [ref=e538]:
                - text: 0, E[
                - generic [ref=e539]:
                  - text: z
                  - generic [ref=e540]: t
                - text: (
                - generic [ref=e548]:
                  - text: G
                  - generic [ref=e549]: t
                - text: −
              - generic [ref=e557]:
                - generic [ref=e558]:
                  - text: b
                  - generic [ref=e559]: t
                - text: )] =
              - generic [ref=e567]:
                - text: E[
                - generic [ref=e568]:
                  - text: z
                  - generic [ref=e569]: t
                - generic [ref=e577]:
                  - text: G
                  - generic [ref=e578]: t
                - text: "]."
          - paragraph [ref=e586]: Fitting a baseline on the current batch before forming that batch’s actor gradient can make it depend on the sampled actions. The identity does not automatically cover that dependence. Cross-fitting, separate baseline data or an explicit dependence analysis are possible remedies. Here the old baseline remains fixed throughout sampling; only after the actor update does the batch fit the baseline for the next batch.
          - paragraph [ref=e587]: "State value is an interpretable baseline but need not minimize variance. At one fixed state, the mean of vector gradient z(G−b) does not depend on b. Minimizing the trace of its covariance therefore amounts to minimizing its second moment. Differentiating with respect to a scalar baseline gives:"
          - generic [ref=e589]:
            - math [ref=e591]:
              - generic [ref=e593]:
                - generic [ref=e594]:
                  - generic [ref=e595]: b
                  - generic [ref=e596]: ∗
                - generic [ref=e597]: =
                - generic [ref=e598]:
                  - generic [ref=e599]:
                    - generic [ref=e600]: E
                    - generic [ref=e601]: "["
                    - generic [ref=e602]: ∥
                    - generic [ref=e603]: z
                    - generic [ref=e604]:
                      - generic [ref=e605]: ∥
                      - generic [ref=e606]: "2"
                    - generic [ref=e607]: G
                    - generic [ref=e608]: "]"
                  - generic [ref=e609]:
                    - generic [ref=e610]: E
                    - generic [ref=e611]: "["
                    - generic [ref=e612]: ∥
                    - generic [ref=e613]: z
                    - generic [ref=e614]:
                      - generic [ref=e615]: ∥
                      - generic [ref=e616]: "2"
                    - generic [ref=e617]: "]"
                - generic [ref=e618]: ","
                - generic [ref=e619]: E
                - generic [ref=e620]: "["
                - generic [ref=e621]: ∥
                - generic [ref=e622]: z
                - generic [ref=e623]:
                  - generic [ref=e624]: ∥
                  - generic [ref=e625]: "2"
                - generic [ref=e626]: "]"
                - generic [ref=e627]: ">"
                - generic [ref=e628]: "0."
            - generic [aria-hidden] [ref=e629]:
              - generic [ref=e630]:
                - generic [ref=e631]:
                  - text: b
                  - generic [ref=e632]: ∗
                - text: =
              - generic [ref=e637]:
                - generic [ref=e642]:
                  - generic [ref=e643]:
                    - text: E[∥z
                    - generic [ref=e644]:
                      - text: ∥
                      - generic [ref=e645]: "2"
                    - text: "]"
                  - generic [ref=e651]:
                    - text: E[∥z
                    - generic [ref=e652]:
                      - text: ∥
                      - generic [ref=e653]: "2"
                    - text: G]
                - text: ", E[∥z"
                - generic [ref=e661]:
                  - text: ∥
                  - generic [ref=e662]: "2"
                - text: "] >"
              - generic [ref=e667]: "0."
          - paragraph [ref=e668]: This minimizes the covariance trace for this one state contribution, not all cross-time covariances in a general trajectory gradient or every coordinate separately. Only under additional conditions can the squared-score weight be dropped to give ordinary expected return.
          - paragraph [ref=e669]: "Consider a one-step Bernoulli policy with action 1 probability p=0.8, reward equal to action a and a logit parameter. Its score is a−p. Exact results for zero baseline, value baseline 0.8 and optimal baseline 0.2 are:"
          - generic [ref=e671]:
            - math [ref=e673]:
              - generic [ref=e675]:
                - generic [ref=e676]: E
                - generic [ref=e677]: "["
                - generic [ref=e678]: z
                - generic [ref=e679]: (
                - generic [ref=e680]: G
                - generic [ref=e681]: −
                - generic [ref=e682]: b
                - generic [ref=e683]: )
                - generic [ref=e684]: "]"
                - generic [ref=e685]: =
                - generic [ref=e686]: "0.16"
                - generic [ref=e687]: ","
                - generic [ref=e688]:
                  - generic [ref=e689]:
                    - generic [ref=e690]: b
                    - generic [ref=e693]: "0"
                    - generic [ref=e696]: "0.8"
                    - generic [ref=e699]: "0.2"
                  - generic [ref=e702]:
                    - generic [ref=e705]:
                      - generic [ref=e706]: Var
                      - generic: ⁡
                      - generic [ref=e707]: "["
                      - generic [ref=e708]: z
                      - generic [ref=e709]: (
                      - generic [ref=e710]: G
                      - generic [ref=e711]: −
                      - generic [ref=e712]: b
                      - generic [ref=e713]: )
                      - generic [ref=e714]: "]"
                    - generic [ref=e717]:
                      - generic [ref=e718]: "4"
                      - generic [ref=e719]: /
                      - generic [ref=e720]: "625"
                    - generic [ref=e723]:
                      - generic [ref=e724]: "36"
                      - generic [ref=e725]: /
                      - generic [ref=e726]: "625"
                    - generic [ref=e727]: "0"
                - generic [ref=e730]: .
            - generic [aria-hidden] [ref=e731]:
              - generic [ref=e732]: E[z(G −
              - generic [ref=e733]: b)] =
              - generic [ref=e734]:
                - text: 0.16,
                - generic [ref=e736]:
                  - generic [ref=e740]:
                    - generic [ref=e741]: b
                    - generic [ref=e742]:
                      - generic [ref=e743]: Var
                      - text: "[z(G − b)]"
                  - generic [ref=e751]:
                    - generic [ref=e752]: "0"
                    - generic [ref=e753]: 4/625
                  - generic [ref=e760]:
                    - generic [ref=e761]: "0.8"
                    - generic [ref=e762]: 36/625
                  - generic [ref=e769]:
                    - generic [ref=e770]: "0.2"
                    - generic [ref=e771]: "0"
                - text: .
          - paragraph [ref=e775]: At b=0.2, action 0 yields(−0.8)(−0.2)=0.16 and action 1 yields 0.2 times 0.8=0.16. Both outcomes agree. The value baseline has nine times the zero-baseline variance here. This is a local arithmetic counterexample, not advice to discard value baselines in general training.
          - paragraph [ref=e776]: "For the two-step game, let p0 be the probability of going right and pL,pR the action 1 probabilities on each branch. The true expectation supplies a training-independent evaluation:"
          - generic [ref=e778]:
            - math [ref=e780]:
              - generic [ref=e782]:
                - generic [ref=e783]:
                  - generic [ref=e784]: J
                  - generic [ref=e785]: "0.9"
                - generic [ref=e786]: =
                - generic [ref=e787]: (
                - generic [ref=e788]: "1"
                - generic [ref=e789]: −
                - generic [ref=e790]:
                  - generic [ref=e791]: p
                  - generic [ref=e792]: "0"
                - generic [ref=e793]: )
                - generic [ref=e794]: "0.9"
                - generic [ref=e795]: "0.4"
                - generic [ref=e796]: (
                - generic [ref=e797]: "1"
                - generic [ref=e798]: −
                - generic [ref=e799]:
                  - generic [ref=e800]: p
                  - generic [ref=e801]: L
                - generic [ref=e802]: )
                - generic [ref=e803]: +
                - generic [ref=e804]:
                  - generic [ref=e805]: p
                  - generic [ref=e806]: "0"
                - generic [ref=e807]: (
                - generic [ref=e808]: −
                - generic [ref=e809]: "0.1"
                - generic [ref=e810]: +
                - generic [ref=e811]: "0.9"
                - generic [ref=e812]:
                  - generic [ref=e813]: p
                  - generic [ref=e814]: R
                - generic [ref=e815]: )
                - generic [ref=e816]: ","
                - generic [ref=e817]:
                  - generic [ref=e818]: J
                  - generic [ref=e819]: "0.9"
                - generic [ref=e820]: (
                - generic [ref=e821]: "0"
                - generic [ref=e822]: ","
                - generic [ref=e823]: "0"
                - generic [ref=e824]: ","
                - generic [ref=e825]: "0"
                - generic [ref=e826]: )
                - generic [ref=e827]: =
                - generic [ref=e828]: 0.265.
            - generic [aria-hidden] [ref=e829]:
              - generic [ref=e830]:
                - generic [ref=e831]:
                  - text: J
                  - generic [ref=e832]: "0.9"
                - text: =
              - generic [ref=e841]: (1 −
              - generic [ref=e842]:
                - generic [ref=e843]:
                  - text: p
                  - generic [ref=e844]: "0"
                - text: ) 0.9 0.4(1 −
              - generic [ref=e852]:
                - generic [ref=e853]:
                  - text: p
                  - generic [ref=e854]: L
                - text: ) +
              - generic [ref=e862]:
                - generic [ref=e863]:
                  - text: p
                  - generic [ref=e864]: "0"
                - text: (−0.1 +
              - generic [ref=e872]:
                - text: "0.9"
                - generic [ref=e873]:
                  - text: p
                  - generic [ref=e874]: R
                - text: ),
                - generic [ref=e882]:
                  - text: J
                  - generic [ref=e883]: "0.9"
                - text: (0, 0, 0) =
              - generic [ref=e892]: 0.265.
          - paragraph [ref=e893]: "The three zeros in the last expression are logits, not probabilities: each probability is 0.5. The optimal deterministic route returns 0.8."
          - heading "Collect a batch before updating either table" [level=2] [ref=e894]
          - paragraph [ref=e895]: The standard-library program uses 16 episodes per batch,400 updates and actor learning rate 0.4. A learned state baseline moves toward its batch-average return with rate 0.2; unvisited states keep their values. Zero-baseline and learned-baseline variants each run seeds 0–7. Policy and baseline stay frozen within a batch, and output retains every seed’s exact expected return.
          - generic [ref=e896]:
            - code [ref=e897]:
              - generic [ref=e898]: "\"\"\"Episodic REINFORCE with a baseline frozen before each sampled batch.\"\"\""
              - generic [ref=e899]: import json
              - generic [ref=e900]: import math
              - generic [ref=e901]: import random
              - generic [ref=e902]: "def sigmoid(x):"
              - generic [ref=e903]: "if not math.isfinite(x):"
              - generic [ref=e904]: raise ValueError('finite logit required')
              - generic [ref=e905]: return 1/(1+math.exp(-x)) if x >= 0 else math.exp(x)/(1+math.exp(x))
              - generic [ref=e906]: "def expected_return(theta, gamma=0.9):"
              - generic [ref=e907]: p0, left, right = map(sigmoid, theta)
              - generic [ref=e908]: return (1-p0)*gamma*0.4*(1-left)+p0*(-0.1+gamma*right)
              - generic [ref=e909]: "def sample_episode(theta, rng):"
              - generic [ref=e910]: p = list(map(sigmoid, theta))
              - generic [ref=e911]: a0 = int(rng.random() < p[0])
              - generic [ref=e912]: branch = 1+a0
              - generic [ref=e913]: a1 = int(rng.random() < p[branch])
              - generic [ref=e914]: return [(0, a0, -0.1*a0), (branch, a1, float(a1) if a0 else 0.4*(1-a1))]
              - generic [ref=e915]: "def episode_gradient(theta, episode, baseline, gamma=0.9):"
              - generic [ref=e916]: "\"\"\"Old policy and baseline are fixed for the complete episode.\"\"\""
              - generic [ref=e917]: g, returns, ret = [0., 0., 0.], [], 0.
              - generic [ref=e918]: "for _, _, reward in reversed(episode):"
              - generic [ref=e919]: ret = reward+gamma*ret
              - generic [ref=e920]: returns.append(ret)
              - generic [ref=e921]: returns.reverse()
              - generic [ref=e922]: "for t, ((state, action, _), ret) in enumerate(zip(episode, returns)):"
              - generic [ref=e923]: g[state] += gamma**t*(action-sigmoid(theta[state]))*(ret-baseline[state])
              - generic [ref=e924]: return g, returns
              - generic [ref=e925]: "def train(seed=0, iterations=400, batch_size=16, lr=0.4, use_baseline=True):"
              - generic [ref=e926]: "if iterations < 0 or batch_size < 1 or not math.isfinite(lr) or lr <= 0:"
              - generic [ref=e927]: raise ValueError('nonnegative iterations, positive batch size and learning rate required')
              - generic [ref=e928]: rng, theta, baseline = random.Random(seed), [0., 0., 0.], [0., 0., 0.]
              - generic [ref=e929]: "for _ in range(iterations):"
              - generic [ref=e930]: gradients, targets = [0., 0., 0.], [[], [], []]
              - generic [ref=e931]: "# Nothing updates until the entire on-policy batch has been collected."
              - generic [ref=e932]: "for _ in range(batch_size):"
              - generic [ref=e933]: episode = sample_episode(theta, rng)
              - generic [ref=e934]: grad, returns = episode_gradient(theta, episode, baseline)
              - generic [ref=e935]: gradients = [x+y for x, y in zip(gradients, grad)]
              - generic [ref=e936]: "for (state, _, _), ret in zip(episode, returns):"
              - generic [ref=e937]: targets[state].append(ret)
              - generic [ref=e938]: theta = [x+lr*g/batch_size for x, g in zip(theta, gradients)]
              - generic [ref=e939]: "if use_baseline:"
              - generic [ref=e940]: "for state, samples in enumerate(targets):"
              - generic [ref=e941]: "if samples:"
              - generic [ref=e942]: baseline[state] += 0.2*(sum(samples)/len(samples)-baseline[state])
              - generic [ref=e943]: "return {'seed': seed, 'return': expected_return(theta), 'logits': theta}"
              - generic [ref=e944]: "def bernoulli_gradient_moments(p, baseline):"
              - generic [ref=e945]: "if not 0 < p < 1 or not math.isfinite(baseline):"
              - generic [ref=e946]: raise ValueError('p in (0,1) and finite baseline required')
              - generic [ref=e947]: terms = [(1-p, (-p)*(-baseline)), (p, (1-p)*(1-baseline))]
              - generic [ref=e948]: mean = sum(weight*g for weight, g in terms)
              - generic [ref=e949]: "return {'mean': mean, 'variance': sum(weight*(g-mean)**2 for weight, g in terms)}"
              - generic [ref=e950]: "def main():"
              - generic [ref=e951]: "runs = {name: [train(seed, use_baseline=use) for seed in range(8)]"
              - generic [ref=e952]: "for name, use in [('zero_baseline', False), ('learned_baseline', True)]}"
              - generic [ref=e953]: "print(json.dumps({'initial_return': expected_return([0., 0., 0.]),"
              - generic [ref=e954]: "'optimal_return': 0.8, 'runs': runs,"
              - generic [ref=e955]: "'failures_below_0_7': {name: [r['seed'] for r in rows if r['return'] < 0.7]"
              - generic [ref=e956]: "for name, rows in runs.items()},"
              - generic [ref=e957]: "'p_0_8_moments': {str(b): bernoulli_gradient_moments(0.8, b)"
              - generic [ref=e958]: "for b in (0., 0.8, 0.2)}}, indent=2))"
              - generic [ref=e959]: "if __name__ == '__main__':"
              - generic [ref=e960]: main()
            - button "Copy" [ref=e961] [cursor=pointer]
          - group [ref=e962]:
            - generic "Inspect the complete recorded output" [ref=e963]
          - paragraph [ref=e964]: All eight seeds in both groups exceed the preset 0.7 check threshold, ending around 0.785–0.786. This is not evidence that baseline learning improved training performance. As policies diverge, the same seed does not ensure identical episode data in both groups. The separate one-step variance calculation uses exact enumeration and is easier to interpret.
          - paragraph [ref=e965]: B episodes of length T with d parameters require O(BTd) gradient-accumulation work. Returns can be computed backward in O(T) per trajectory. This implementation retains the current trajectory and per-state return targets, the latter occupying up to O(BT) space. Neural policies add forward and backward computation costs.
          - heading "The cost of waiting for an episode" [level=2] [ref=e966]
          - paragraph [ref=e967]: REINFORCE does not bootstrap, so under this finite-episode sampling setup it does not introduce critic next-value error. Long episodes increase waiting time and gradient variability. A continuing task cannot simply wait for a complete return. Artificially truncating and treating later rewards as zero changes the objective; adding a terminal value introduces bootstrap error.
          - paragraph [ref=e968]:
            - text: A single update can lower true return, especially with a large step. Williams’s expected-gradient statements and baseline conditions do not promise improvement at every step or seed; generalized REINFORCE step-size factors also have dependence restrictions.
            - link "Original conditions" [ref=e969] [cursor=pointer]:
              - /url: https://doi.org/10.1007/BF00992696
            - text: For more frequent updates consider
            - link "actor–critic" [ref=e970] [cursor=pointer]:
              - /url: /en/catalogue/?topic=actor-critic/
            - text: . Repeatedly optimizing the same batch also requires explaining the old-policy distribution and probability ratios.
          - heading "Give a plausible baseline a counterexample" [level=2] [ref=e971]
          - list [ref=e972]:
            - listitem [ref=e973]:
              - text: Why form the actor gradient before updating the baseline?
              - strong [ref=e974]: "Answer:"
              - text: The baseline then depends only on earlier data, not the current batch’s action conditional on state and history. Fitting and reusing the same batch does not automatically preserve the zero-mean proof.
            - listitem [ref=e975]:
              - text: For p=0.8 and b=0, what gradients can occur?
              - strong [ref=e976]: "Answer:"
              - text: Action 0 gives zero with probability 0.2; action 1 gives 0.2 with probability 0.8. Their mean is 0.16 and variance is 0.2 times 0.16 squared plus 0.8 times 0.04 squared, or 4/625.
            - listitem [ref=e977]:
              - text: With varying episode lengths, is averaging inside each episode before averaging episodes still the original gradient estimator?
              - strong [ref=e978]: "Answer:"
              - text: Generally not. It adds a1/T weight and downweights longer episodes. Here gradients are summed within an episode before averaging episodes.
            - listitem [ref=e979]:
              - text: How would you adapt to a deployment task without a natural endpoint?
              - strong [ref=e980]: "Answer:"
              - text: First specify a finite-horizon, discounted or average-reward objective, then choose fragment bootstrapping or an appropriate continuing-task algorithm. Record truncation separately from termination and check endpoint-value error; a loop limit alone is not task termination.
          - heading "Check the original conditions and the modern episodic form separately" [level=2] [ref=e981]
          - paragraph [ref=e982]:
            - text: Williams’s 1992 paper gives REINFORCE gradient rules. The reading here covers PDF 4–7, including conditional baseline independence and the Bernoulli-logistic score, but not all delayed-reward chapters or appendices. Publisher metadata identifies May 1992, Machine Learning 8:229–256. The publisher PDF failed to download, so the original-paper mirror was used.
            - link "Original paper" [ref=e983] [cursor=pointer]:
              - /url: https://doi.org/10.1007/BF00992696
          - paragraph [ref=e984]:
            - text: The pinned Spinning Up derivation supports the finite-episode and causal reward-to-go explanations; Sutton and colleagues’1999 PDF 2–4 covers the discounted start-state objective and occupancy.
            - link "Teaching derivation" [ref=e985] [cursor=pointer]:
              - /url: https://github.com/openai/spinningup/blob/038665d62d569055401d91856abb287263096178/docs/spinningup/rl_intro3.rst
            - link "Policy-gradient theorem" [ref=e986] [cursor=pointer]:
              - /url: https://papers.nips.cc/paper/1713-policy-gradient-methods-for-reinforcement-learning-with-function-approximation.pdf
            - text: The game, training settings and variance example are original teaching experiments, not benchmark replications.
        - region "Knowledge check" [ref=e989]:
          - heading "Make a prediction, then check" [level=2] [ref=e990]
          - paragraph [ref=e991]: With p=0.8 and reward equal to the action, which scalar baseline gives zero logit-gradient variance?
          - group "Choose one answer" [ref=e992]:
            - generic [ref=e994]:
              - radio "0.2, because both actions produce gradient0.16." [ref=e995]
              - text: 0.2, because both actions produce gradient0.16.
            - generic [ref=e996]:
              - radio "0.8, because state value is always optimal." [ref=e997]
              - text: 0.8, because state value is always optimal.
            - generic [ref=e998]:
              - radio "0, because every baseline increases variance." [ref=e999]
              - text: 0, because every baseline increases variance.
          - button "Check answer" [disabled] [ref=e1000]
        - generic [ref=e1001]:
          - heading "Learning objectives" [level=2] [ref=e1002]
          - list [ref=e1003]:
            - listitem [ref=e1004]: Implement episodic batch updates with frozen policies and baselines, avoiding current-sample baseline leakage.
            - listitem [ref=e1005]: Calculate Bernoulli gradient variance and explain why the value baseline is not universally optimal.
          - heading "Prerequisites & connections" [level=2] [ref=e1006]
          - list [ref=e1007]:
            - listitem [ref=e1008]:
              - link "Policy gradients" [ref=e1009] [cursor=pointer]:
                - /url: /en/wiki/policy-gradients/
            - listitem [ref=e1010]:
              - link "Monte Carlo reinforcement learning" [ref=e1011] [cursor=pointer]:
                - /url: /en/wiki/monte-carlo-rl/
          - link "Explore related knowledge →" [ref=e1012] [cursor=pointer]:
            - /url: /en/graph/?topic=reinforce
        - generic [ref=e1013]:
          - heading "References" [level=2] [ref=e1014]
          - list [ref=e1015]:
            - listitem [ref=e1016]:
              - link "Simple Statistical Gradient-Following Algorithms for Connectionist Reinforcement Learning — scoped original-paper reading" [ref=e1017] [cursor=pointer]:
                - /url: https://doi.org/10.1007/BF00992696
              - text: Ronald J. Williams · 1992
            - listitem [ref=e1018]:
              - link "Policy Gradient Methods for Reinforcement Learning with Function Approximation — scoped theorem reading" [ref=e1019] [cursor=pointer]:
                - /url: https://papers.nips.cc/paper/1713-policy-gradient-methods-for-reinforcement-learning-with-function-approximation.pdf
              - text: Richard S. Sutton; David McAllester; Satinder Singh; Yishay Mansour · 1999
            - listitem [ref=e1020]:
              - link "Spinning Up — scoped policy-gradient derivation" [ref=e1021] [cursor=pointer]:
                - /url: https://github.com/openai/spinningup/blob/038665d62d569055401d91856abb287263096178/docs/spinningup/rl_intro3.rst
              - text: OpenAI; Joshua Achiam and contributors · 2020
          - paragraph [ref=e1022]: "Version1 · Editorial status: Recorded technical checks completed"
          - group [ref=e1023]:
            - generic "View technical check record (AI)" [ref=e1024]
        - generic [ref=e1025]:
          - paragraph [ref=e1026]: Related topics
          - navigation "Related topics" [ref=e1027]:
            - link "Policy gradients →" [ref=e1028] [cursor=pointer]:
              - /url: /en/wiki/policy-gradients/
            - link "Actor–critic methods →" [ref=e1029] [cursor=pointer]:
              - /url: /en/wiki/actor-critic/
      - complementary [ref=e1030]:
        - heading "On this page" [level=2] [ref=e1031]
        - link "Intuition" [ref=e1032] [cursor=pointer]:
          - /url: "#intuition"
        - link "Mathematics & method" [ref=e1033] [cursor=pointer]:
          - /url: "#theory"
        - link "Implementation" [ref=e1034] [cursor=pointer]:
          - /url: "#implementation"
        - link "Limitations" [ref=e1035] [cursor=pointer]:
          - /url: "#limitations"
        - link "Exercises" [ref=e1036] [cursor=pointer]:
          - /url: "#exercises"
        - link "Research connections" [ref=e1037] [cursor=pointer]:
          - /url: "#research"
        - link "Prerequisites" [ref=e1038] [cursor=pointer]:
          - /url: "#prerequisites"
        - link "References" [ref=e1039] [cursor=pointer]:
          - /url: "#references"
        - generic [ref=e1040]:
          - paragraph [ref=e1041]: Source material
          - link "Simple Statistical Gradient-Following Algorithms for Connectionist Reinforcement Learning — scoped original-paper reading ↗" [ref=e1042] [cursor=pointer]:
            - /url: https://doi.org/10.1007/BF00992696
    - generic [ref=e1043]:
      - generic [ref=e1044]: Work in progress · 710 readable articles · Edition cutoff 2026-09-04
      - link "View coverage & editorial status →" [ref=e1045] [cursor=pointer]:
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