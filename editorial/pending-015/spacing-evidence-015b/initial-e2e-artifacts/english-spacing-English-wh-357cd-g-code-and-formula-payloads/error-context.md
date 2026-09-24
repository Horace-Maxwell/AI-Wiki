# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: english-spacing.spec.ts >> English whitespace preserves trpo reading, code and formula payloads
- Location: tests/e2e/english-spacing.spec.ts:10:3

# Error details

```
Error: expect(received).toContain(expected) // indexOf

Expected substring: "KL is asymmetric. Old||new and new||old share the local Fisher at the old point but need not give the same distant values or backtracking decisions. The pinned Spinning Up documentation uses new||old, its TF1 categorical implementation uses old||new, and its Gaussian implementation uses new||old. This article uses the paper's direction consistently and checks an asymmetric example. "
Received string:    "How far do action probabilities move when parameters move a little?
Adding 0.5 to a logit changes a distribution differently when its original action probability is 0.5 or 0.99. TRPO constrains a change in policy distributions rather than relying only on Euclidean parameter distance. It computes a local candidate direction, then checks the actual KL and surrogate objective before accepting a step. TRPO paper
Our teaching environment has three contexts and one binary action before termination. Context weights are [0.3,0.4,0.3]. The first context rewards action 0; the others reward action 1, with reward 1 for the correct action. A two-parameter policy shares features [1,−1],[1,0.25],[1,1]. This retains distribution constraints, Fisher solving and backtracking while omitting long-trajectory occupancy changes.
Exact contextual updates check measured KL; a rare state and a rejected full step expose two different limits.
A local surrogate, a curvature model and a final check
Let theta0 be the data-collection policy and A0 a frozen advantage estimate under that policy. A new/old probability ratio reweights old-policy action samples, assuming positive old probability on the actions used. Omitting a theta-independent constant, the surrogate is:
rθ(s,a)=πθ(a∣s)πθ0(a∣s),L(θ)=Es∼μ0, a∼πθ0[rθ(s,a)A0(s,a)].r_\\theta(s,a)=\\frac{\\pi_\\theta(a\\mid s)}{\\pi_{\\theta_0}(a\\mid s)},\\qquad
L(\\theta)=\\mathbb E_{s\\sim\\mu_0,\\,a\\sim\\pi_{\\theta_0}}[r_\\theta(s,a)A_0(s,a)].rθ​(s,a)=πθ0​​(a∣s)πθ​(a∣s)​,L(θ)=Es∼μ0​,a∼πθ0​​​[rθ​(s,a)A0​(s,a)].
Mu0 denotes the chosen old-policy state weights. Using normalized discounted occupancy requires consistent positive normalization factors in the full objective. In a multi-step task, the surrogate retains the old state distribution and does not equal new-policy return. Under suitable conditions they agree to first order locally, but can diverge farther from the old policy. Surrogate derivation
We fix the KL direction to old||new. Define mean KL and its Hessian F at the old parameters:
D‾(θ)=Es∼μ0∑aπθ0(a∣s)log⁡πθ0(a∣s)πθ(a∣s),F=∇θ2D‾(θ0).\\overline D(\\theta)=\\mathbb E_{s\\sim\\mu_0}\\sum_a\\pi_{\\theta_0}(a\\mid s)\\log\\frac{\\pi_{\\theta_0}(a\\mid s)}{\\pi_\\theta(a\\mid s)},\\qquad
F=\\nabla_\\theta^2\\overline D(\\theta_0).D(θ)=Es∼μ0​​a∑​πθ0​​(a∣s)logπθ​(a∣s)πθ0​​(a∣s)​,F=∇θ2​D(θ0​).
At the old point, KL and its gradient are zero, and the local quadratic model has Fisher curvature. Let g be the old-point surrogate gradient and Delta a parameter increment. For positive-definite F and nonzero g, the Lagrange conditions for a linear objective under a quadratic constraint give:
max⁡Δg⊤Δs.t.12Δ⊤FΔ≤ε,x=F−1g,Δ∗=2εg⊤x x.\\max_\\Delta g^\\top\\Delta\\quad\\text{s.t.}\\quad\\tfrac12\\Delta^\\top F\\Delta\\leq\\varepsilon,
\\qquad x=F^{-1}g,\\qquad
\\Delta^*=\\sqrt{\\frac{2\\varepsilon}{g^\\top x}}\\,x.Δmax​g⊤Δs.t.21​Δ⊤FΔ≤ε,x=F−1g,Δ∗=g⊤x2ε​​x.
This explains the natural-gradient direction and step scaling, but quadratic KL is only an approximation. F may be singular. The program adds0.01I when computing direction and scale, then checks the actual undamped KL. Damping changes the local metric, so the step is not the exact solution of the undamped problem. Local solving and implementation
There is no need to form a large dense F. For a shared-feature Bernoulli policy, its vector product is a direct sum. Conjugate gradient repeatedly calls this product to solve the linear system:
Fv=∑sμ0(s)p0(s)(1−p0(s))xs(xs⊤v),(F+ηI)x=g.Fv=\\sum_s\\mu_0(s)p_0(s)(1-p_0(s))x_s(x_s^\\top v),\\qquad
(F+\\eta I)x=g.Fv=s∑​μ0​(s)p0​(s)(1−p0​(s))xs​(xs⊤​v),(F+ηI)x=g.
Conjugate gradient starts at x=0 with residual r=g and direction p=r. Each iteration uses alpha=(r·r)/(p·Hp) to update x and r, then forms the next conjugate direction using the new/old squared-residual ratio. A sufficiently small residual stops immediately; nonpositive curvature must not be used as a divisor. H is the damped operator. General implementations can obtain Hessian-vector products through automatic differentiation rather than matrix inversion.
Finally, test fractions 1,1/2,1/4 and so on from the same old-parameter starting point. Both conditions must hold; if all allowed trials fail, retain the original parameters:
θtrial=θ0+αΔ∗,D‾(θtrial)≤ε,L(θtrial)>L(θ0).\\theta_{\\mathrm{trial}}=\\theta_0+\\alpha\\Delta^*,\\qquad
\\overline D(\\theta_{\\mathrm{trial}})\\leq\\varepsilon,\\qquad
L(\\theta_{\\mathrm{trial}})>L(\\theta_0).θtrial​=θ0​+αΔ∗,D(θtrial​)≤ε,L(θtrial​)>L(θ0​).
The paper’s theoretical bound involves maximum statewise changes and exact advantages. Practical sampled mean KL, estimated advantages and local models provide different conditions. Suppose an ordinary state is unchanged while a rare state of weight 0.001 changes Bernoulli probability from 0.5 to 0.99:
Drare=DKL(Bern⁡(0.5)∥Bern⁡(0.99))≈1.614463,D‾=0.001Drare≈0.001614<0.01.D_{\\mathrm{rare}}=D_{\\mathrm{KL}}(\\operatorname{Bern}(0.5)\\Vert\\operatorname{Bern}(0.99))\\approx1.614463,\\qquad
\\overline D=0.001D_{\\mathrm{rare}}\\approx0.001614<0.01.Drare​=DKL​(Bern(0.5)∥Bern(0.99))≈1.614463,D=0.001Drare​≈0.001614<0.01.
A passing average permits a large rare-state change. In real RL, surrogate error, finite data and occupancy changes further affect return; small mean KL is not a per-state or per-update performance guarantee.
Even a two-dimensional solver keeps backtracking and restoration
The standard-library program exactly enumerates three contexts and two actions. It uses old||new KL, damping 0.01, KL limit 0.01 and at most 12 halving trials for each of 12 updates. Advantages and distributions are known exactly here; this is not a complete trajectory-sampled TRPO trainer. Old probabilities and advantages remain fixed within each solve and line search.
\"\"\"Small exact-distribution TRPO update for a shared-feature contextual bandit.·
No trajectory importance correction, neural network, or benchmark claim.
The candidate is accepted only after measuring old||new KL and surrogate gain.
\"\"\"
import json
import math·
FEATURES = ((1., -1.), (1., 0.25), (1., 1.))
WEIGHTS = (0.3, 0.4, 0.3)
REWARDS = ((1., 0.), (0., 1.), (0., 1.))··
def dot(a, b):
    if len(a) != len(b):
        raise ValueError('vector dimensions differ')
    return sum(x*y for x, y in zip(a, b))··
def sigmoid(x):
    if not math.isfinite(x):
        raise ValueError('finite logit required')
    return 1/(1+math.exp(-x)) if x >= 0 else math.exp(x)/(1+math.exp(x))··
def softplus(x):
    return max(x, 0.)+math.log1p(math.exp(-abs(x)))··
def old_new_kl(old_logit, new_logit):
    # KL(Bernoulli(sigmoid(old)) || Bernoulli(sigmoid(new))).
    p = sigmoid(old_logit)
    sigmoid(new_logit)  # Validate finite input.
    return softplus(new_logit)-softplus(old_logit)-p*(new_logit-old_logit)··
def batch(theta):
    rows = []
    for x, w, (r0, r1) in zip(FEATURES, WEIGHTS, REWARDS):
        old_logit = dot(theta, x)
        p = sigmoid(old_logit)
        value = (1-p)*r0+p*r1
        rows.append((x, w, old_logit, r0-value, r1-value))
    return tuple(rows)··
def surrogate(theta, rows):
    return sum(w*((1-sigmoid(dot(theta, x)))*a0+sigmoid(dot(theta, x))*a1)
               for x, w, _, a0, a1 in rows)··
def mean_kl(theta, rows):
    return sum(w*old_new_kl(old, dot(theta, x)) for x, w, old, _, _ in rows)··
def gradient(rows):
    n = len(rows[0][0])
    return [sum(w*sigmoid(old)*(1-sigmoid(old))*(a1-a0)*x[j]
                for x, w, old, a0, a1 in rows) for j in range(n)]··
def fisher_product(vector, rows, damping=0.01):
    if not math.isfinite(damping) or damping < 0:
        raise ValueError('nonnegative finite damping required')
    result = [damping*v for v in vector]
    for x, w, old, _, _ in rows:
        p = sigmoid(old)
        scale = w*p*(1-p)*dot(x, vector)
        result = [r+scale*xi for r, xi in zip(result, x)]
    return result··
def conjugate_gradient(product, b, max_iter=20, tolerance=1e-12):
    if max_iter < 1 or not math.isfinite(tolerance) or tolerance <= 0:
        raise ValueError('positive iteration count and tolerance required')
    if not b or not all(math.isfinite(x) for x in b):
        raise ValueError('nonempty finite right hand side required')
    x, r, p = [0.]*len(b), list(b), list(b)
    rr = dot(r, r)
    if rr <= tolerance**2:
        return x
    for _ in range(max_iter):
        hp = product(p)
        curvature = dot(p, hp)
        if not math.isfinite(curvature) or curvature <= 0:
            raise ValueError('nonpositive or nonfinite search curvature')
        alpha = rr/curvature
        x = [xi+alpha*pi for xi, pi in zip(x, p)]
        r = [ri-alpha*hi for ri, hi in zip(r, hp)]
        new_rr = dot(r, r)
        if new_rr <= tolerance**2:
            return x
        p = [ri+new_rr/rr*pi for ri, pi in zip(r, p)]
        rr = new_rr
    return x··
def trust_step(theta, rows, limit=0.01, damping=0.01, backtracks=12):
    if not math.isfinite(limit) or limit <= 0 or backtracks < 0:
        raise ValueError('positive finite KL limit and nonnegative backtracks required')
    if not rows or any(len(x) != len(theta) or abs(old-dot(theta, x)) > 1e-12
                       for x, _, old, _, _ in rows):
        raise ValueError('rows must describe this old policy')
    g = gradient(rows)
    if dot(g, g) < 1e-24:
        return list(theta), {'accepted': False, 'reason': 'zero_gradient', 'kl': 0., 'gain': 0.}
    product = lambda v: fisher_product(v, rows, damping)
    direction = conjugate_gradient(product, g)
    quadratic = dot(direction, product(direction))
    if not math.isfinite(quadratic) or quadratic <= 0:
        raise ValueError('invalid quadratic model')
    scale = math.sqrt(2*limit/quadratic)
    old_objective = surrogate(theta, rows)
    for index in range(backtracks):
        fraction = 0.5**index
        candidate = [old+fraction*scale*d for old, d in zip(theta, direction)]
        kl = mean_kl(candidate, rows)
        gain = surrogate(candidate, rows)-old_objective
        if math.isfinite(kl) and math.isfinite(gain) and kl <= limit and gain > 0:
            return candidate, {'accepted': True, 'fraction': fraction, 'kl': kl, 'gain': gain}
    return list(theta), {'accepted': False, 'reason': 'line_search_failed', 'kl': 0., 'gain': 0.}··
def expected_return(theta):
    return sum(w*((1-sigmoid(dot(theta, x)))*r0+sigmoid(dot(theta, x))*r1)
               for x, w, (r0, r1) in zip(FEATURES, WEIGHTS, REWARDS))··
def main():
    theta, history = [0., 0.], []
    for _ in range(12):
        theta, info = trust_step(theta, batch(theta))
        history.append(dict(info, value=expected_return(theta), logits=list(theta)))
    rare = old_new_kl(0., math.log(99.))
    print(json.dumps({'initial_return': 0.5, 'history': history,
                     'rare_state': {'mean_kl': 0.001*rare, 'max_kl': rare},
                     'direction': {'old_0_8_new_0_5': old_new_kl(math.log(4.), 0.),
                                   'old_0_5_new_0_8': old_new_kl(0., math.log(4.))}}, indent=2))··
if __name__ == '__main__':
    main()Copy
Inspect the complete recorded output{
  \"initial_return\": 0.5,
  \"history\": [
    {
      \"accepted\": true,
      \"fraction\": 1.0,
      \"kl\": 0.009416551979636756,
      \"gain\": 0.06357512998936987,
      \"value\": 0.5635751299893699,
      \"logits\": [
        0.0897309489111102,
        0.31497394311654997
      ]
    },
    {
      \"accepted\": true,
      \"fraction\": 1.0,
      \"kl\": 0.009219273247272864,
      \"gain\": 0.06145530770845891,
      \"value\": 0.6250304376978288,
      \"logits\": [
        0.18131799820683048,
        0.634103061644611
      ]
    },
    {
      \"accepted\": true,
      \"fraction\": 1.0,
      \"kl\": 0.00900276956590894,
      \"gain\": 0.0583255112185675,
      \"value\": 0.6833559489163963,
      \"logits\": [
        0.27855411072156344,
        0.965757570193035
      ]
    },
    {
      \"accepted\": true,
      \"fraction\": 1.0,
      \"kl\": 0.008763287566087597,
      \"gain\": 0.05442405023281381,
      \"value\": 0.7377799991492101,
      \"logits\": [
        0.38558991227888373,
        1.3188198189763938
      ]
    },
    {
      \"accepted\": true,
      \"fraction\": 1.0,
      \"kl\": 0.00849391901596096,
      \"gain\": 0.04998595820603277,
      \"value\": 0.7877659573552429,
      \"logits\": [
        0.5071768791490894,
        1.7031622142383194
      ]
    },
    {
      \"accepted\": true,
      \"fraction\": 1.0,
      \"kl\": 0.008183323166937543,
      \"gain\": 0.0451834819208034,
      \"value\": 0.8329494392760463,
      \"logits\": [
        0.6487656235970767,
        2.1299546555336564
      ]
    },
    {
      \"accepted\": true,
      \"fraction\": 1.0,
      \"kl\": 0.007812439362546563,
      \"gain\": 0.0400767747323511,
      \"value\": 0.8730262140083973,
      \"logits\": [
        0.8164074787312559,
        2.6116986930219124
      ]
    },
    {
      \"accepted\": true,
      \"fraction\": 1.0,
      \"kl\": 0.00735002057989406,
      \"gain\": 0.03462050897657821,
      \"value\": 0.9076467229849756,
      \"logits\": [
        1.0165397927384996,
        3.1619776128621377
      ]
    },
    {
      \"accepted\": true,
      \"fraction\": 1.0,
      \"kl\": 0.006751411970818527,
      \"gain\": 0.028766566304586606,
      \"value\": 0.9364132892895621,
      \"logits\": [
        1.255917237306447,
        3.795127254585874
      ]
    },
    {
      \"accepted\": true,
      \"fraction\": 1.0,
      \"kl\": 0.005967045755024265,
      \"gain\": 0.022620640947955545,
      \"value\": 0.9590339302375177,
      \"logits\": [
        1.5417239782041754,
        4.525923413961706
      ]
    },
    {
      \"accepted\": true,
      \"fraction\": 1.0,
      \"kl\": 0.0049654229394753766,
      \"gain\": 0.01652839716616252,
      \"value\": 0.9755623274036802,
      \"logits\": [
        1.8807525493874544,
        5.368482148711809
      ]
    },
    {
      \"accepted\": true,
      \"fraction\": 1.0,
      \"kl\": 0.003776325765472546,
      \"gain\": 0.01101676367970683,
      \"value\": 0.986579091083387,
      \"logits\": [
        2.274839517758609,
        6.33283422145156
      ]
    }
  ],
  \"rare_state\": {
    \"mean_kl\": 0.0016144630803608506,
    \"max_kl\": 1.6144630803608506
  },
  \"direction\": {
    \"old_0_8_new_0_5\": 0.19274475702175742,
    \"old_0_5_new_0_8\": 0.2231435513142097
  }
}Copy
Return rises from 0.5 to about 0.986579. All 12 steps pass actual-KL and surrogate-gain checks; the last KL is about 0.003776. Since a one-step contextual task has fixed context weights, its surrogate gain exactly equals true return improvement. That equality cannot be transferred directly to longer tasks with changing state occupancy.
For N contexts and d parameters, one Fisher product costs O(Nd) time and O(d) working space. K conjugate-gradient iterations cost about O(KNd), with J backtracking trials adding O(JNd). An explicit dense F requires O(d squared) storage; this program never builds it. Tests cover zero gradients, zero residuals, nonpositive curvature and retaining parameters after failed backtracking.
Specify both direction and distance
KL is asymmetric. Old||new and new||old share the local Fisher at the old point but need not give the same distant values or backtracking decisions. The pinned Spinning Up documentation uses new||old, its TF1 categorical implementation uses old||new, and its Gaussian implementation uses new||old. This article uses the paper’s direction consistently and checks an asymmetric example. Documentation and implementation
Poor rare-state coverage, advantage error, nearly singular Fisher matrices and distribution shift can weaken practical constraints. Stricter backtracking increases computation and may reject many updates. PPO uses a surrogate convenient for first-order optimization, but clipping does not impose the same hard KL constraint.
Audit a candidate against its acceptance rule·
Does a candidate pass if KL is acceptable but the surrogate falls? Answer: No. Actual KL must stay within the limit and the surrogate must strictly improve. Exhausting the trials returns the old parameters.
Solve[[4,1],[1,3]] times x=[1,2]. Answer: x=[1/11,7/11]. Substitution gives 1 and 2 in the two rows, providing an independent conjugate-gradient check rather than trusting a convergence flag alone.
Why does mean KL 0.001614 not prove all state KL values are below 0.01? Answer: The rare state’s KL is about 1.614, reduced in the mean by weight 0.001. Mean and maximum constraints differ.
What evaluation must be added when extending the program to a multi-step environment? Answer: Collect independent new-policy trajectories to evaluate true return and state coverage rather than only old-state surrogate gain. Specify advantage estimation, sampling error, truncation and KL direction as well.·
Keep the theoretical bound separate from the practical update
The reading covers TRPO PDF 1–6, with 3/4 viewed. Publisher metadata confirms 32nd ICML 2015, PMLR 37:1889–1897. The paper minimizes cost; this article consistently maximizes reward. Later result tables and separately attached proofs were not audited. TRPO
At Spinning Up commit 038665d, TRPO documentation 1–134, selected TF1 trpo.py ranges and all161 core.py lines were read for conjugate gradient, KL direction and backtracking. The PyTorch file is only an unimplemented stub. No upstream code was executed or copied; these results are exact contextual teaching calculations. Implementation reference"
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
      - /url: /zh/wiki/trpo/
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
        - 'heading "TRPO: find an update direction, then check the distribution change" [level=1] [ref=e99]'
        - paragraph [ref=e100]: TRPO
        - paragraph [ref=e101]: Compute a Fisher direction and backtrack, separating measured KL, local quadratic models and maximum-state theory.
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
          - heading "How far do action probabilities move when parameters move a little?" [level=2] [ref=e117]
          - paragraph [ref=e118]:
            - text: Adding 0.5 to a logit changes a distribution differently when its original action probability is 0.5 or 0.99. TRPO constrains a change in policy distributions rather than relying only on Euclidean parameter distance. It computes a local candidate direction, then checks the actual KL and surrogate objective before accepting a step.
            - link "TRPO paper" [ref=e119] [cursor=pointer]:
              - /url: https://proceedings.mlr.press/v37/schulman15.pdf
          - paragraph [ref=e120]: Our teaching environment has three contexts and one binary action before termination. Context weights are [0.3,0.4,0.3]. The first context rewards action 0; the others reward action 1, with reward 1 for the correct action. A two-parameter policy shares features [1,−1],[1,0.25],[1,1]. This retains distribution constraints, Fisher solving and backtracking while omitting long-trajectory occupancy changes.
          - figure "Exact contextual updates check measured KL; a rare state and a rejected full step expose two different limits." [ref=e121]:
            - img "Exact contextual updates check measured KL; a rare state and a rejected full step expose two different limits." [ref=e123]
          - heading "A local surrogate, a curvature model and a final check" [level=2] [ref=e125]
          - paragraph [ref=e126]: "Let theta0 be the data-collection policy and A0 a frozen advantage estimate under that policy. A new/old probability ratio reweights old-policy action samples, assuming positive old probability on the actions used. Omitting a theta-independent constant, the surrogate is:"
          - generic [ref=e128]:
            - math [ref=e130]:
              - generic [ref=e132]:
                - generic [ref=e133]:
                  - generic [ref=e134]: r
                  - generic [ref=e135]: θ
                - generic [ref=e136]: (
                - generic [ref=e137]: s
                - generic [ref=e138]: ","
                - generic [ref=e139]: a
                - generic [ref=e140]: )
                - generic [ref=e141]: =
                - generic [ref=e142]:
                  - generic [ref=e143]:
                    - generic [ref=e144]:
                      - generic [ref=e145]: π
                      - generic [ref=e146]: θ
                    - generic [ref=e147]: (
                    - generic [ref=e148]: a
                    - generic [ref=e149]: ∣
                    - generic [ref=e150]: s
                    - generic [ref=e151]: )
                  - generic [ref=e152]:
                    - generic [ref=e153]:
                      - generic [ref=e154]: π
                      - generic [ref=e155]:
                        - generic [ref=e156]: θ
                        - generic [ref=e157]: "0"
                    - generic [ref=e158]: (
                    - generic [ref=e159]: a
                    - generic [ref=e160]: ∣
                    - generic [ref=e161]: s
                    - generic [ref=e162]: )
                - generic [ref=e163]: ","
                - generic [ref=e164]: L
                - generic [ref=e165]: (
                - generic [ref=e166]: θ
                - generic [ref=e167]: )
                - generic [ref=e168]: =
                - generic [ref=e169]:
                  - generic [ref=e170]: E
                  - generic [ref=e171]:
                    - generic [ref=e172]: s
                    - generic [ref=e173]: ∼
                    - generic [ref=e174]:
                      - generic [ref=e175]: μ
                      - generic [ref=e176]: "0"
                    - generic [ref=e177]: ","
                    - generic [ref=e178]: a
                    - generic [ref=e179]: ∼
                    - generic [ref=e180]:
                      - generic [ref=e181]: π
                      - generic [ref=e182]:
                        - generic [ref=e183]: θ
                        - generic [ref=e184]: "0"
                - generic [ref=e185]: "["
                - generic [ref=e186]:
                  - generic [ref=e187]: r
                  - generic [ref=e188]: θ
                - generic [ref=e189]: (
                - generic [ref=e190]: s
                - generic [ref=e191]: ","
                - generic [ref=e192]: a
                - generic [ref=e193]: )
                - generic [ref=e194]:
                  - generic [ref=e195]: A
                  - generic [ref=e196]: "0"
                - generic [ref=e197]: (
                - generic [ref=e198]: s
                - generic [ref=e199]: ","
                - generic [ref=e200]: a
                - generic [ref=e201]: )
                - generic [ref=e202]: "]"
                - generic [ref=e203]: .
            - generic [aria-hidden] [ref=e204]:
              - generic [ref=e205]:
                - generic [ref=e206]:
                  - text: r
                  - generic [ref=e207]: θ
                - text: (s, a) =
              - generic [ref=e215]:
                - generic [ref=e220]:
                  - generic [ref=e221]:
                    - generic [ref=e222]:
                      - text: π
                      - generic [ref=e229]:
                        - text: θ
                        - generic [ref=e230]: "0"
                    - text: (a ∣ s)
                  - generic [ref=e242]:
                    - generic [ref=e243]:
                      - text: π
                      - generic [ref=e244]: θ
                    - text: (a ∣ s)
                - text: ", L(θ) ="
              - generic [ref=e255]:
                - generic [ref=e256]:
                  - text: E
                  - generic [ref=e262]:
                    - text: s∼
                    - generic [ref=e263]:
                      - text: μ
                      - generic [ref=e264]: "0"
                    - text: ", a∼"
                    - generic [ref=e272]:
                      - text: π
                      - generic [ref=e279]:
                        - text: θ
                        - generic [ref=e280]: "0"
                - text: "["
                - generic [ref=e294]:
                  - text: r
                  - generic [ref=e295]: θ
                - text: (s, a)
                - generic [ref=e303]:
                  - text: A
                  - generic [ref=e304]: "0"
                - text: (s, a)].
          - paragraph [ref=e312]:
            - text: Mu0 denotes the chosen old-policy state weights. Using normalized discounted occupancy requires consistent positive normalization factors in the full objective. In a multi-step task, the surrogate retains the old state distribution and does not equal new-policy return. Under suitable conditions they agree to first order locally, but can diverge farther from the old policy.
            - link "Surrogate derivation" [ref=e313] [cursor=pointer]:
              - /url: https://proceedings.mlr.press/v37/schulman15.pdf
          - paragraph [ref=e314]: "We fix the KL direction to old||new. Define mean KL and its Hessian F at the old parameters:"
          - generic [ref=e316]:
            - math [ref=e318]:
              - generic [ref=e320]:
                - generic [ref=e321]:
                  - generic [ref=e322]: D
                  - generic [ref=e323]: ‾
                - generic [ref=e324]: (
                - generic [ref=e325]: θ
                - generic [ref=e326]: )
                - generic [ref=e327]: =
                - generic [ref=e328]:
                  - generic [ref=e329]: E
                  - generic [ref=e330]:
                    - generic [ref=e331]: s
                    - generic [ref=e332]: ∼
                    - generic [ref=e333]:
                      - generic [ref=e334]: μ
                      - generic [ref=e335]: "0"
                - generic [ref=e336]:
                  - generic [ref=e337]: ∑
                  - generic [ref=e338]: a
                - generic [ref=e339]:
                  - generic [ref=e340]: π
                  - generic [ref=e341]:
                    - generic [ref=e342]: θ
                    - generic [ref=e343]: "0"
                - generic [ref=e344]: (
                - generic [ref=e345]: a
                - generic [ref=e346]: ∣
                - generic [ref=e347]: s
                - generic [ref=e348]: )
                - generic [ref=e349]: log
                - generic: ⁡
                - generic [ref=e350]:
                  - generic [ref=e351]:
                    - generic [ref=e352]:
                      - generic [ref=e353]: π
                      - generic [ref=e354]:
                        - generic [ref=e355]: θ
                        - generic [ref=e356]: "0"
                    - generic [ref=e357]: (
                    - generic [ref=e358]: a
                    - generic [ref=e359]: ∣
                    - generic [ref=e360]: s
                    - generic [ref=e361]: )
                  - generic [ref=e362]:
                    - generic [ref=e363]:
                      - generic [ref=e364]: π
                      - generic [ref=e365]: θ
                    - generic [ref=e366]: (
                    - generic [ref=e367]: a
                    - generic [ref=e368]: ∣
                    - generic [ref=e369]: s
                    - generic [ref=e370]: )
                - generic [ref=e371]: ","
                - generic [ref=e372]: F
                - generic [ref=e373]: =
                - generic [ref=e374]:
                  - generic [ref=e375]: ∇
                  - generic [ref=e376]: θ
                  - generic [ref=e377]: "2"
                - generic [ref=e378]:
                  - generic [ref=e379]: D
                  - generic [ref=e380]: ‾
                - generic [ref=e381]: (
                - generic [ref=e382]:
                  - generic [ref=e383]: θ
                  - generic [ref=e384]: "0"
                - generic [ref=e385]: )
                - generic [ref=e386]: .
            - generic [aria-hidden] [ref=e387]:
              - generic [ref=e388]:
                - generic [ref=e389]: D
                - text: (θ) =
              - generic [ref=e395]:
                - generic [ref=e396]:
                  - text: E
                  - generic [ref=e402]:
                    - text: s∼
                    - generic [ref=e403]:
                      - text: μ
                      - generic [ref=e404]: "0"
                - generic [ref=e418]:
                  - generic [ref=e419]: a
                  - generic [ref=e420]: ∑
                - generic [ref=e424]:
                  - text: π
                  - generic [ref=e431]:
                    - text: θ
                    - generic [ref=e432]: "0"
                - text: (a ∣
              - generic [ref=e443]:
                - text: s)
                - generic [ref=e444]: log
                - generic [ref=e449]:
                  - generic [ref=e450]:
                    - generic [ref=e451]:
                      - text: π
                      - generic [ref=e452]: θ
                    - text: (a ∣ s)
                  - generic [ref=e461]:
                    - generic [ref=e462]:
                      - text: π
                      - generic [ref=e469]:
                        - text: θ
                        - generic [ref=e470]: "0"
                    - text: (a ∣ s)
                - text: ", F ="
              - generic [ref=e484]:
                - generic [ref=e485]:
                  - text: ∇
                  - generic [ref=e489]:
                    - generic [ref=e490]: θ
                    - generic [ref=e491]: "2"
                - generic [ref=e495]: D
                - text: (
                - generic [ref=e501]:
                  - text: θ
                  - generic [ref=e502]: "0"
                - text: ).
          - paragraph [ref=e510]: "At the old point, KL and its gradient are zero, and the local quadratic model has Fisher curvature. Let g be the old-point surrogate gradient and Delta a parameter increment. For positive-definite F and nonzero g, the Lagrange conditions for a linear objective under a quadratic constraint give:"
          - generic [ref=e512]:
            - math [ref=e514]:
              - generic [ref=e516]:
                - generic [ref=e517]:
                  - generic [ref=e518]:
                    - generic [ref=e519]: max
                    - generic: ⁡
                  - generic [ref=e520]: Δ
                - generic [ref=e521]:
                  - generic [ref=e522]: g
                  - generic [ref=e523]: ⊤
                - generic [ref=e524]: Δ
                - generic [ref=e525]: s.t.
                - generic [ref=e527]:
                  - generic [ref=e528]: "1"
                  - generic [ref=e529]: "2"
                - generic [ref=e530]:
                  - generic [ref=e531]: Δ
                  - generic [ref=e532]: ⊤
                - generic [ref=e533]: F
                - generic [ref=e534]: Δ
                - generic [ref=e535]: ≤
                - generic [ref=e536]: ε
                - generic [ref=e537]: ","
                - generic [ref=e538]: x
                - generic [ref=e539]: =
                - generic [ref=e540]:
                  - generic [ref=e541]: F
                  - generic [ref=e542]:
                    - generic [ref=e543]: −
                    - generic [ref=e544]: "1"
                - generic [ref=e545]: g
                - generic [ref=e546]: ","
                - generic [ref=e547]:
                  - generic [ref=e548]: Δ
                  - generic [ref=e549]: ∗
                - generic [ref=e550]: =
                - generic [ref=e552]:
                  - generic [ref=e553]:
                    - generic [ref=e554]: "2"
                    - generic [ref=e555]: ε
                  - generic [ref=e556]:
                    - generic [ref=e557]:
                      - generic [ref=e558]: g
                      - generic [ref=e559]: ⊤
                    - generic [ref=e560]: x
                - generic [ref=e561]: x
                - generic [ref=e562]: .
            - generic [aria-hidden] [ref=e563]:
              - generic [ref=e564]:
                - generic [ref=e568]:
                  - generic [ref=e569]: Δ
                  - generic [ref=e570]: max
                - generic [ref=e574]:
                  - text: g
                  - generic [ref=e575]: ⊤
                - text: Δ
                - generic [ref=e580]: s.t.
                - generic [ref=e585]:
                  - generic [ref=e586]: "2"
                  - generic [ref=e589]: "1"
                - generic [ref=e594]:
                  - text: Δ
                  - generic [ref=e595]: ⊤
                - text: FΔ ≤
              - generic [ref=e600]: ε, x =
              - generic [ref=e601]:
                - generic [ref=e602]:
                  - text: F
                  - generic [ref=e603]: −1
                - text: g,
                - generic [ref=e609]:
                  - text: Δ
                  - generic [ref=e610]: ∗
                - text: =
              - generic [ref=e615]:
                - generic [ref=e625]:
                  - generic [ref=e626]:
                    - generic [ref=e627]:
                      - text: g
                      - generic [ref=e628]: ⊤
                    - text: x
                  - generic [ref=e634]: 2ε
                - text: x.
          - paragraph [ref=e644]:
            - text: This explains the natural-gradient direction and step scaling, but quadratic KL is only an approximation. F may be singular. The program adds0.01I when computing direction and scale, then checks the actual undamped KL. Damping changes the local metric, so the step is not the exact solution of the undamped problem.
            - link "Local solving and implementation" [ref=e645] [cursor=pointer]:
              - /url: https://github.com/openai/spinningup/blob/038665d62d569055401d91856abb287263096178/docs/algorithms/trpo.rst
          - paragraph [ref=e646]: "There is no need to form a large dense F. For a shared-feature Bernoulli policy, its vector product is a direct sum. Conjugate gradient repeatedly calls this product to solve the linear system:"
          - generic [ref=e648]:
            - math [ref=e650]:
              - generic [ref=e652]:
                - generic [ref=e653]: F
                - generic [ref=e654]: v
                - generic [ref=e655]: =
                - generic [ref=e656]:
                  - generic [ref=e657]: ∑
                  - generic [ref=e658]: s
                - generic [ref=e659]:
                  - generic [ref=e660]: μ
                  - generic [ref=e661]: "0"
                - generic [ref=e662]: (
                - generic [ref=e663]: s
                - generic [ref=e664]: )
                - generic [ref=e665]:
                  - generic [ref=e666]: p
                  - generic [ref=e667]: "0"
                - generic [ref=e668]: (
                - generic [ref=e669]: s
                - generic [ref=e670]: )
                - generic [ref=e671]: (
                - generic [ref=e672]: "1"
                - generic [ref=e673]: −
                - generic [ref=e674]:
                  - generic [ref=e675]: p
                  - generic [ref=e676]: "0"
                - generic [ref=e677]: (
                - generic [ref=e678]: s
                - generic [ref=e679]: )
                - generic [ref=e680]: )
                - generic [ref=e681]:
                  - generic [ref=e682]: x
                  - generic [ref=e683]: s
                - generic [ref=e684]: (
                - generic [ref=e685]:
                  - generic [ref=e686]: x
                  - generic [ref=e687]: s
                  - generic [ref=e688]: ⊤
                - generic [ref=e689]: v
                - generic [ref=e690]: )
                - generic [ref=e691]: ","
                - generic [ref=e692]: (
                - generic [ref=e693]: F
                - generic [ref=e694]: +
                - generic [ref=e695]: η
                - generic [ref=e696]: I
                - generic [ref=e697]: )
                - generic [ref=e698]: x
                - generic [ref=e699]: =
                - generic [ref=e700]: g
                - generic [ref=e701]: .
            - generic [aria-hidden] [ref=e702]:
              - generic [ref=e703]: Fv =
              - generic [ref=e704]:
                - generic [ref=e708]:
                  - generic [ref=e709]: s
                  - generic [ref=e710]: ∑
                - generic [ref=e714]:
                  - text: μ
                  - generic [ref=e715]: "0"
                - text: (s)
                - generic [ref=e723]:
                  - text: p
                  - generic [ref=e724]: "0"
                - text: (s)(1 −
              - generic [ref=e732]:
                - generic [ref=e733]:
                  - text: p
                  - generic [ref=e734]: "0"
                - text: (s))
                - generic [ref=e742]:
                  - text: x
                  - generic [ref=e743]: s
                - text: (
                - generic [ref=e751]:
                  - text: x
                  - generic [ref=e755]:
                    - generic [ref=e756]: s
                    - generic [ref=e757]: ⊤
                - text: v), (F +
              - generic [ref=e761]: ηI)x =
              - generic [ref=e762]: g.
          - paragraph [ref=e763]: Conjugate gradient starts at x=0 with residual r=g and direction p=r. Each iteration uses alpha=(r·r)/(p·Hp) to update x and r, then forms the next conjugate direction using the new/old squared-residual ratio. A sufficiently small residual stops immediately; nonpositive curvature must not be used as a divisor. H is the damped operator. General implementations can obtain Hessian-vector products through automatic differentiation rather than matrix inversion.
          - paragraph [ref=e764]: "Finally, test fractions 1,1/2,1/4 and so on from the same old-parameter starting point. Both conditions must hold; if all allowed trials fail, retain the original parameters:"
          - generic [ref=e766]:
            - math [ref=e768]:
              - generic [ref=e770]:
                - generic [ref=e771]:
                  - generic [ref=e772]: θ
                  - generic [ref=e773]:
                    - generic [ref=e774]: t
                    - generic [ref=e775]: r
                    - generic [ref=e776]: i
                    - generic [ref=e777]: a
                    - generic [ref=e778]: l
                - generic [ref=e779]: =
                - generic [ref=e780]:
                  - generic [ref=e781]: θ
                  - generic [ref=e782]: "0"
                - generic [ref=e783]: +
                - generic [ref=e784]: α
                - generic [ref=e785]:
                  - generic [ref=e786]: Δ
                  - generic [ref=e787]: ∗
                - generic [ref=e788]: ","
                - generic [ref=e789]:
                  - generic [ref=e790]: D
                  - generic [ref=e791]: ‾
                - generic [ref=e792]: (
                - generic [ref=e793]:
                  - generic [ref=e794]: θ
                  - generic [ref=e795]:
                    - generic [ref=e796]: t
                    - generic [ref=e797]: r
                    - generic [ref=e798]: i
                    - generic [ref=e799]: a
                    - generic [ref=e800]: l
                - generic [ref=e801]: )
                - generic [ref=e802]: ≤
                - generic [ref=e803]: ε
                - generic [ref=e804]: ","
                - generic [ref=e805]: L
                - generic [ref=e806]: (
                - generic [ref=e807]:
                  - generic [ref=e808]: θ
                  - generic [ref=e809]:
                    - generic [ref=e810]: t
                    - generic [ref=e811]: r
                    - generic [ref=e812]: i
                    - generic [ref=e813]: a
                    - generic [ref=e814]: l
                - generic [ref=e815]: )
                - generic [ref=e816]: ">"
                - generic [ref=e817]: L
                - generic [ref=e818]: (
                - generic [ref=e819]:
                  - generic [ref=e820]: θ
                  - generic [ref=e821]: "0"
                - generic [ref=e822]: )
                - generic [ref=e823]: .
            - generic [aria-hidden] [ref=e824]:
              - generic [ref=e825]:
                - generic [ref=e826]:
                  - text: θ
                  - generic [ref=e827]: trial
                - text: =
              - generic [ref=e837]:
                - generic [ref=e838]:
                  - text: θ
                  - generic [ref=e839]: "0"
                - text: +
              - generic [ref=e847]:
                - text: α
                - generic [ref=e848]:
                  - text: Δ
                  - generic [ref=e849]: ∗
                - text: ","
                - generic [ref=e854]: D
                - text: (
                - generic [ref=e860]:
                  - text: θ
                  - generic [ref=e861]: trial
                - text: ) ≤
              - generic [ref=e871]:
                - text: ε, L(
                - generic [ref=e872]:
                  - text: θ
                  - generic [ref=e873]: trial
                - text: ) >
              - generic [ref=e883]:
                - text: L(
                - generic [ref=e884]:
                  - text: θ
                  - generic [ref=e885]: "0"
                - text: ).
          - paragraph [ref=e893]: "The paper’s theoretical bound involves maximum statewise changes and exact advantages. Practical sampled mean KL, estimated advantages and local models provide different conditions. Suppose an ordinary state is unchanged while a rare state of weight 0.001 changes Bernoulli probability from 0.5 to 0.99:"
          - generic [ref=e895]:
            - math [ref=e897]:
              - generic [ref=e899]:
                - generic [ref=e900]:
                  - generic [ref=e901]: D
                  - generic [ref=e902]:
                    - generic [ref=e903]: r
                    - generic [ref=e904]: a
                    - generic [ref=e905]: r
                    - generic [ref=e906]: e
                - generic [ref=e907]: =
                - generic [ref=e908]:
                  - generic [ref=e909]: D
                  - generic [ref=e910]:
                    - generic [ref=e911]: K
                    - generic [ref=e912]: L
                - generic [ref=e913]: (
                - generic [ref=e914]: Bern
                - generic: ⁡
                - generic [ref=e915]: (
                - generic [ref=e916]: "0.5"
                - generic [ref=e917]: )
                - generic [ref=e918]: ∥
                - generic [ref=e919]: Bern
                - generic: ⁡
                - generic [ref=e920]: (
                - generic [ref=e921]: "0.99"
                - generic [ref=e922]: )
                - generic [ref=e923]: )
                - generic [ref=e924]: ≈
                - generic [ref=e925]: "1.614463"
                - generic [ref=e926]: ","
                - generic [ref=e927]:
                  - generic [ref=e928]: D
                  - generic [ref=e929]: ‾
                - generic [ref=e930]: =
                - generic [ref=e931]: "0.001"
                - generic [ref=e932]:
                  - generic [ref=e933]: D
                  - generic [ref=e934]:
                    - generic [ref=e935]: r
                    - generic [ref=e936]: a
                    - generic [ref=e937]: r
                    - generic [ref=e938]: e
                - generic [ref=e939]: ≈
                - generic [ref=e940]: "0.001614"
                - generic [ref=e941]: <
                - generic [ref=e942]: 0.01.
            - generic [aria-hidden] [ref=e943]:
              - generic [ref=e944]:
                - generic [ref=e945]:
                  - text: D
                  - generic [ref=e946]: rare
                - text: =
              - generic [ref=e956]:
                - generic [ref=e957]:
                  - text: D
                  - generic [ref=e958]: KL
                - text: (
                - generic [ref=e968]: Bern
                - text: (0.5)∥
                - generic [ref=e969]: Bern
                - text: (0.99)) ≈
              - generic [ref=e970]:
                - text: 1.614463,
                - generic [ref=e971]: D
                - text: =
              - generic [ref=e977]:
                - text: "0.001"
                - generic [ref=e978]:
                  - text: D
                  - generic [ref=e979]: rare
                - text: ≈
              - generic [ref=e989]: 0.001614 <
              - generic [ref=e990]: 0.01.
          - paragraph [ref=e991]: A passing average permits a large rare-state change. In real RL, surrogate error, finite data and occupancy changes further affect return; small mean KL is not a per-state or per-update performance guarantee.
          - heading "Even a two-dimensional solver keeps backtracking and restoration" [level=2] [ref=e992]
          - paragraph [ref=e993]: The standard-library program exactly enumerates three contexts and two actions. It uses old||new KL, damping 0.01, KL limit 0.01 and at most 12 halving trials for each of 12 updates. Advantages and distributions are known exactly here; this is not a complete trajectory-sampled TRPO trainer. Old probabilities and advantages remain fixed within each solve and line search.
          - generic [ref=e994]:
            - code [ref=e995]:
              - generic [ref=e996]: "\"\"\"Small exact-distribution TRPO update for a shared-feature contextual bandit."
              - generic [ref=e997]: No trajectory importance correction, neural network, or benchmark claim.
              - generic [ref=e998]: The candidate is accepted only after measuring old||new KL and surrogate gain.
              - generic [ref=e999]: "\"\"\""
              - generic [ref=e1000]: import json
              - generic [ref=e1001]: import math
              - generic [ref=e1002]: FEATURES = ((1., -1.), (1., 0.25), (1., 1.))
              - generic [ref=e1003]: WEIGHTS = (0.3, 0.4, 0.3)
              - generic [ref=e1004]: REWARDS = ((1., 0.), (0., 1.), (0., 1.))
              - generic [ref=e1005]: "def dot(a, b):"
              - generic [ref=e1006]: "if len(a) != len(b):"
              - generic [ref=e1007]: raise ValueError('vector dimensions differ')
              - generic [ref=e1008]: return sum(x*y for x, y in zip(a, b))
              - generic [ref=e1009]: "def sigmoid(x):"
              - generic [ref=e1010]: "if not math.isfinite(x):"
              - generic [ref=e1011]: raise ValueError('finite logit required')
              - generic [ref=e1012]: return 1/(1+math.exp(-x)) if x >= 0 else math.exp(x)/(1+math.exp(x))
              - generic [ref=e1013]: "def softplus(x):"
              - generic [ref=e1014]: return max(x, 0.)+math.log1p(math.exp(-abs(x)))
              - generic [ref=e1015]: "def old_new_kl(old_logit, new_logit):"
              - generic [ref=e1016]: "# KL(Bernoulli(sigmoid(old)) || Bernoulli(sigmoid(new)))."
              - generic [ref=e1017]: p = sigmoid(old_logit)
              - generic [ref=e1018]: "sigmoid(new_logit) # Validate finite input."
              - generic [ref=e1019]: return softplus(new_logit)-softplus(old_logit)-p*(new_logit-old_logit)
              - generic [ref=e1020]: "def batch(theta):"
              - generic [ref=e1021]: rows = []
              - generic [ref=e1022]: "for x, w, (r0, r1) in zip(FEATURES, WEIGHTS, REWARDS):"
              - generic [ref=e1023]: old_logit = dot(theta, x)
              - generic [ref=e1024]: p = sigmoid(old_logit)
              - generic [ref=e1025]: value = (1-p)*r0+p*r1
              - generic [ref=e1026]: rows.append((x, w, old_logit, r0-value, r1-value))
              - generic [ref=e1027]: return tuple(rows)
              - generic [ref=e1028]: "def surrogate(theta, rows):"
              - generic [ref=e1029]: return sum(w*((1-sigmoid(dot(theta, x)))*a0+sigmoid(dot(theta, x))*a1)
              - generic [ref=e1030]: for x, w, _, a0, a1 in rows)
              - generic [ref=e1031]: "def mean_kl(theta, rows):"
              - generic [ref=e1032]: return sum(w*old_new_kl(old, dot(theta, x)) for x, w, old, _, _ in rows)
              - generic [ref=e1033]: "def gradient(rows):"
              - generic [ref=e1034]: n = len(rows[0][0])
              - generic [ref=e1035]: return [sum(w*sigmoid(old)*(1-sigmoid(old))*(a1-a0)*x[j]
              - generic [ref=e1036]: for x, w, old, a0, a1 in rows) for j in range(n)]
              - generic [ref=e1037]: "def fisher_product(vector, rows, damping=0.01):"
              - generic [ref=e1038]: "if not math.isfinite(damping) or damping < 0:"
              - generic [ref=e1039]: raise ValueError('nonnegative finite damping required')
              - generic [ref=e1040]: result = [damping*v for v in vector]
              - generic [ref=e1041]: "for x, w, old, _, _ in rows:"
              - generic [ref=e1042]: p = sigmoid(old)
              - generic [ref=e1043]: scale = w*p*(1-p)*dot(x, vector)
              - generic [ref=e1044]: result = [r+scale*xi for r, xi in zip(result, x)]
              - generic [ref=e1045]: return result
              - generic [ref=e1046]: "def conjugate_gradient(product, b, max_iter=20, tolerance=1e-12):"
              - generic [ref=e1047]: "if max_iter < 1 or not math.isfinite(tolerance) or tolerance <= 0:"
              - generic [ref=e1048]: raise ValueError('positive iteration count and tolerance required')
              - generic [ref=e1049]: "if not b or not all(math.isfinite(x) for x in b):"
              - generic [ref=e1050]: raise ValueError('nonempty finite right hand side required')
              - generic [ref=e1051]: x, r, p = [0.]*len(b), list(b), list(b)
              - generic [ref=e1052]: rr = dot(r, r)
              - generic [ref=e1053]: "if rr <= tolerance**2:"
              - generic [ref=e1054]: return x
              - generic [ref=e1055]: "for _ in range(max_iter):"
              - generic [ref=e1056]: hp = product(p)
              - generic [ref=e1057]: curvature = dot(p, hp)
              - generic [ref=e1058]: "if not math.isfinite(curvature) or curvature <= 0:"
              - generic [ref=e1059]: raise ValueError('nonpositive or nonfinite search curvature')
              - generic [ref=e1060]: alpha = rr/curvature
              - generic [ref=e1061]: x = [xi+alpha*pi for xi, pi in zip(x, p)]
              - generic [ref=e1062]: r = [ri-alpha*hi for ri, hi in zip(r, hp)]
              - generic [ref=e1063]: new_rr = dot(r, r)
              - generic [ref=e1064]: "if new_rr <= tolerance**2:"
              - generic [ref=e1065]: return x
              - generic [ref=e1066]: p = [ri+new_rr/rr*pi for ri, pi in zip(r, p)]
              - generic [ref=e1067]: rr = new_rr
              - generic [ref=e1068]: return x
              - generic [ref=e1069]: "def trust_step(theta, rows, limit=0.01, damping=0.01, backtracks=12):"
              - generic [ref=e1070]: "if not math.isfinite(limit) or limit <= 0 or backtracks < 0:"
              - generic [ref=e1071]: raise ValueError('positive finite KL limit and nonnegative backtracks required')
              - generic [ref=e1072]: if not rows or any(len(x) != len(theta) or abs(old-dot(theta, x)) > 1e-12
              - generic [ref=e1073]: "for x, _, old, _, _ in rows):"
              - generic [ref=e1074]: raise ValueError('rows must describe this old policy')
              - generic [ref=e1075]: g = gradient(rows)
              - generic [ref=e1076]: "if dot(g, g) < 1e-24:"
              - generic [ref=e1077]: "return list(theta), {'accepted': False, 'reason': 'zero_gradient', 'kl': 0., 'gain': 0.}"
              - generic [ref=e1078]: "product = lambda v: fisher_product(v, rows, damping)"
              - generic [ref=e1079]: direction = conjugate_gradient(product, g)
              - generic [ref=e1080]: quadratic = dot(direction, product(direction))
              - generic [ref=e1081]: "if not math.isfinite(quadratic) or quadratic <= 0:"
              - generic [ref=e1082]: raise ValueError('invalid quadratic model')
              - generic [ref=e1083]: scale = math.sqrt(2*limit/quadratic)
              - generic [ref=e1084]: old_objective = surrogate(theta, rows)
              - generic [ref=e1085]: "for index in range(backtracks):"
              - generic [ref=e1086]: fraction = 0.5**index
              - generic [ref=e1087]: candidate = [old+fraction*scale*d for old, d in zip(theta, direction)]
              - generic [ref=e1088]: kl = mean_kl(candidate, rows)
              - generic [ref=e1089]: gain = surrogate(candidate, rows)-old_objective
              - generic [ref=e1090]: "if math.isfinite(kl) and math.isfinite(gain) and kl <= limit and gain > 0:"
              - generic [ref=e1091]: "return candidate, {'accepted': True, 'fraction': fraction, 'kl': kl, 'gain': gain}"
              - generic [ref=e1092]: "return list(theta), {'accepted': False, 'reason': 'line_search_failed', 'kl': 0., 'gain': 0.}"
              - generic [ref=e1093]: "def expected_return(theta):"
              - generic [ref=e1094]: return sum(w*((1-sigmoid(dot(theta, x)))*r0+sigmoid(dot(theta, x))*r1)
              - generic [ref=e1095]: for x, w, (r0, r1) in zip(FEATURES, WEIGHTS, REWARDS))
              - generic [ref=e1096]: "def main():"
              - generic [ref=e1097]: theta, history = [0., 0.], []
              - generic [ref=e1098]: "for _ in range(12):"
              - generic [ref=e1099]: theta, info = trust_step(theta, batch(theta))
              - generic [ref=e1100]: history.append(dict(info, value=expected_return(theta), logits=list(theta)))
              - generic [ref=e1101]: rare = old_new_kl(0., math.log(99.))
              - generic [ref=e1102]: "print(json.dumps({'initial_return': 0.5, 'history': history,"
              - generic [ref=e1103]: "'rare_state': {'mean_kl': 0.001*rare, 'max_kl': rare},"
              - generic [ref=e1104]: "'direction': {'old_0_8_new_0_5': old_new_kl(math.log(4.), 0.),"
              - generic [ref=e1105]: "'old_0_5_new_0_8': old_new_kl(0., math.log(4.))}}, indent=2))"
              - generic [ref=e1106]: "if __name__ == '__main__':"
              - generic [ref=e1107]: main()
            - button "Copy" [ref=e1108] [cursor=pointer]
          - group [ref=e1109]:
            - generic "Inspect the complete recorded output" [ref=e1110]
          - paragraph [ref=e1111]: Return rises from 0.5 to about 0.986579. All 12 steps pass actual-KL and surrogate-gain checks; the last KL is about 0.003776. Since a one-step contextual task has fixed context weights, its surrogate gain exactly equals true return improvement. That equality cannot be transferred directly to longer tasks with changing state occupancy.
          - paragraph [ref=e1112]: For N contexts and d parameters, one Fisher product costs O(Nd) time and O(d) working space. K conjugate-gradient iterations cost about O(KNd), with J backtracking trials adding O(JNd). An explicit dense F requires O(d squared) storage; this program never builds it. Tests cover zero gradients, zero residuals, nonpositive curvature and retaining parameters after failed backtracking.
          - heading "Specify both direction and distance" [level=2] [ref=e1113]
          - paragraph [ref=e1114]:
            - text: KL is asymmetric. Old||new and new||old share the local Fisher at the old point but need not give the same distant values or backtracking decisions. The pinned Spinning Up documentation uses new||old, its TF1 categorical implementation uses old||new, and its Gaussian implementation uses new||old. This article uses the paper’s direction consistently and checks an asymmetric example.
            - link "Documentation and implementation" [ref=e1115] [cursor=pointer]:
              - /url: https://github.com/openai/spinningup/blob/038665d62d569055401d91856abb287263096178/docs/algorithms/trpo.rst
          - paragraph [ref=e1116]: Poor rare-state coverage, advantage error, nearly singular Fisher matrices and distribution shift can weaken practical constraints. Stricter backtracking increases computation and may reject many updates. PPO uses a surrogate convenient for first-order optimization, but clipping does not impose the same hard KL constraint.
          - heading "Audit a candidate against its acceptance rule" [level=2] [ref=e1117]
          - list [ref=e1118]:
            - listitem [ref=e1119]:
              - text: Does a candidate pass if KL is acceptable but the surrogate falls?
              - strong [ref=e1120]: "Answer:"
              - text: No. Actual KL must stay within the limit and the surrogate must strictly improve. Exhausting the trials returns the old parameters.
            - listitem [ref=e1121]:
              - text: Solve[[4,1],[1,3]] times x=[1,2].
              - strong [ref=e1122]: "Answer:"
              - text: x=[1/11,7/11]. Substitution gives 1 and 2 in the two rows, providing an independent conjugate-gradient check rather than trusting a convergence flag alone.
            - listitem [ref=e1123]:
              - text: Why does mean KL 0.001614 not prove all state KL values are below 0.01?
              - strong [ref=e1124]: "Answer:"
              - text: The rare state’s KL is about 1.614, reduced in the mean by weight 0.001. Mean and maximum constraints differ.
            - listitem [ref=e1125]:
              - text: What evaluation must be added when extending the program to a multi-step environment?
              - strong [ref=e1126]: "Answer:"
              - text: Collect independent new-policy trajectories to evaluate true return and state coverage rather than only old-state surrogate gain. Specify advantage estimation, sampling error, truncation and KL direction as well.
          - heading "Keep the theoretical bound separate from the practical update" [level=2] [ref=e1127]
          - paragraph [ref=e1128]:
            - text: The reading covers TRPO PDF 1–6, with 3/4 viewed. Publisher metadata confirms 32nd ICML 2015, PMLR 37:1889–1897. The paper minimizes cost; this article consistently maximizes reward. Later result tables and separately attached proofs were not audited.
            - link "TRPO" [ref=e1129] [cursor=pointer]:
              - /url: https://proceedings.mlr.press/v37/schulman15.pdf
          - paragraph [ref=e1130]:
            - text: At Spinning Up commit 038665d, TRPO documentation 1–134, selected TF1 trpo.py ranges and all161 core.py lines were read for conjugate gradient, KL direction and backtracking. The PyTorch file is only an unimplemented stub. No upstream code was executed or copied; these results are exact contextual teaching calculations.
            - link "Implementation reference" [ref=e1131] [cursor=pointer]:
              - /url: https://github.com/openai/spinningup/blob/038665d62d569055401d91856abb287263096178/docs/algorithms/trpo.rst
        - region "Knowledge check" [ref=e1134]:
          - heading "Make a prediction, then check" [level=2] [ref=e1135]
          - paragraph [ref=e1136]: Does mean KL below0.01 guarantee every state KL is below0.01?
          - group "Choose one answer" [ref=e1137]:
            - generic [ref=e1139]:
              - radio "No; a rare state can have a large change with a small weight." [ref=e1140]
              - text: No; a rare state can have a large change with a small weight.
            - generic [ref=e1141]:
              - radio "Yes, because KL is nonnegative." [ref=e1142]
              - text: Yes, because KL is nonnegative.
            - generic [ref=e1143]:
              - radio "Yes, as long as conjugate gradient is used." [ref=e1144]
              - text: Yes, as long as conjugate gradient is used.
          - button "Check answer" [disabled] [ref=e1145]
        - generic [ref=e1146]:
          - heading "Learning objectives" [level=2] [ref=e1147]
          - list [ref=e1148]:
            - listitem [ref=e1149]: Derive a locally KL-constrained natural-gradient step and solve it with matrix-vector products.
            - listitem [ref=e1150]: Backtrack on measured old||new KL and surrogate improvement, stating the limit of average constraints.
          - heading "Prerequisites & connections" [level=2] [ref=e1151]
          - list [ref=e1152]:
            - listitem [ref=e1153]:
              - link "Policy gradients" [ref=e1154] [cursor=pointer]:
                - /url: /en/wiki/policy-gradients/
            - listitem [ref=e1155]:
              - link "Kullback–Leibler divergence" [ref=e1156] [cursor=pointer]:
                - /url: /en/wiki/kl-divergence/
            - listitem [ref=e1157]:
              - link "Positive definite matrices" [ref=e1158] [cursor=pointer]:
                - /url: /en/wiki/positive-definite/
          - link "Explore related knowledge →" [ref=e1159] [cursor=pointer]:
            - /url: /en/graph/?topic=trpo
        - generic [ref=e1160]:
          - heading "References" [level=2] [ref=e1161]
          - list [ref=e1162]:
            - listitem [ref=e1163]:
              - link "Trust Region Policy Optimization — scoped surrogate and practical update" [ref=e1164] [cursor=pointer]:
                - /url: https://proceedings.mlr.press/v37/schulman15.pdf
              - text: John Schulman; Sergey Levine; Philipp Moritz; Michael Jordan; Pieter Abbeel · 2015
            - listitem [ref=e1165]:
              - link "Spinning Up — scoped TRPO documentation and TF1 implementation" [ref=e1166] [cursor=pointer]:
                - /url: https://github.com/openai/spinningup/blob/038665d62d569055401d91856abb287263096178/docs/algorithms/trpo.rst
              - text: OpenAI; Joshua Achiam and contributors · 2020
          - paragraph [ref=e1167]: "Version1 · Editorial status: Recorded technical checks completed"
          - group [ref=e1168]:
            - generic "View technical check record (AI)" [ref=e1169]
        - generic [ref=e1170]:
          - paragraph [ref=e1171]: Related topics
          - navigation "Related topics" [ref=e1172]:
            - link "Advantage estimation →" [ref=e1173] [cursor=pointer]:
              - /url: /en/wiki/advantage-estimation/
            - link "Proximal policy optimization →" [ref=e1174] [cursor=pointer]:
              - /url: /en/wiki/ppo/
      - complementary [ref=e1175]:
        - heading "On this page" [level=2] [ref=e1176]
        - link "Intuition" [ref=e1177] [cursor=pointer]:
          - /url: "#intuition"
        - link "Mathematics & method" [ref=e1178] [cursor=pointer]:
          - /url: "#theory"
        - link "Implementation" [ref=e1179] [cursor=pointer]:
          - /url: "#implementation"
        - link "Limitations" [ref=e1180] [cursor=pointer]:
          - /url: "#limitations"
        - link "Exercises" [ref=e1181] [cursor=pointer]:
          - /url: "#exercises"
        - link "Research connections" [ref=e1182] [cursor=pointer]:
          - /url: "#research"
        - link "Prerequisites" [ref=e1183] [cursor=pointer]:
          - /url: "#prerequisites"
        - link "References" [ref=e1184] [cursor=pointer]:
          - /url: "#references"
        - generic [ref=e1185]:
          - paragraph [ref=e1186]: Source material
          - link "Trust Region Policy Optimization — scoped surrogate and practical update ↗" [ref=e1187] [cursor=pointer]:
            - /url: https://proceedings.mlr.press/v37/schulman15.pdf
    - generic [ref=e1188]:
      - generic [ref=e1189]: Work in progress · 710 readable articles · Edition cutoff 2026-09-04
      - link "View coverage & editorial status →" [ref=e1190] [cursor=pointer]:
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