# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: english-spacing.spec.ts >> English whitespace preserves actor-critic reading, code and formula payloads
- Location: tests/e2e/english-spacing.spec.ts:10:3

# Error details

```
Error: expect(received).toContain(expected) // indexOf

Expected substring: "Going right in the two-step game costs 0.1 before a possible reward of 1. Immediate reward alone discourages that branch; a complete episode reveals the return but may take a long time in a larger task. Actor–critic uses a critic's estimate of future value to help an actor adjust action probabilities. The actor is a policy and the critic a value function, not two competing agents in the environment. "
Received string:    "Can an action be evaluated before the episode ends?
Going right in the two-step game costs 0.1 before a possible reward of 1. Immediate reward alone discourages that branch; a complete episode reveals the return but may take a long time in a larger task. Actor–critic uses a critic’s estimate of future value to help an actor adjust action probabilities. The actor is a policy and the critic a value function, not two competing agents in the environment. Original actor–critic analysis
We retain the game in which left action 0 earns 0.4, right action 1 earns 1, and gamma is 0.9. The actor has three Bernoulli logits and the critic three state values. Read policy gradients and temporal-difference learning first.
Termination and truncation give different TD errors; a high policy return can coexist with inaccurate state values.
When does TD error estimate advantage?
V is expected return when continuing with the policy; Q additionally fixes the current action. Advantage measures how much better that action is than the state’s usual performance. With exact V, the Markov property and a consistent discounted objective give the following identity, where d indicates genuine termination:
Aπ(s,a)=Qπ(s,a)−Vπ(s),E[r+γ(1−d)Vπ(s′)−Vπ(s)∣s,a]=Aπ(s,a).A^\\pi(s,a)=Q^\\pi(s,a)-V^\\pi(s),\\qquad
\\mathbb E[r+\\gamma(1-d)V^\\pi(s')-V^\\pi(s)\\mid s,a]=A^\\pi(s,a).Aπ(s,a)=Qπ(s,a)−Vπ(s),E[r+γ(1−d)Vπ(s′)−Vπ(s)∣s,a]=Aπ(s,a).
The critic actually has an approximation V_w. A transition supplies a TD error, and the critic treats its bootstrap target as fixed in a semi-gradient update:
δt=rt+γ(1−dt)Vw(st+1)−Vw(st),w←w+β δt∇wVw(st).\\delta_t=r_t+\\gamma(1-d_t)V_w(s_{t+1})-V_w(s_t),\\qquad
w\\leftarrow w+\\beta\\,\\delta_t\\nabla_wV_w(s_t).δt​=rt​+γ(1−dt​)Vw​(st+1​)−Vw​(st​),w←w+βδt​∇w​Vw​(st​).
This is not the full residual gradient through both V terms. In our table, only the visited state’s value receives beta times delta. Genuine termination removes the next value. An external collection limit on a continuing task keeps next-state bootstrap but separates the transition from the reset trajectory. TD residuals and advantage
For a start-discounted objective, replacing complete return minus baseline with TD error gives the episodic actor update:
θ←θ+α∑t=0T−1γt∇θlog⁡πθ(at∣st)δt.\\theta\\leftarrow\\theta+\\alpha\\sum_{t=0}^{T-1}\\gamma^t\\nabla_\\theta\\log\\pi_\\theta(a_t\\mid s_t)\\delta_t.θ←θ+αt=0∑T−1​γt∇θ​logπθ​(at​∣st​)δt​.
The actor treats delta as constant. Critic error and the update’s sampling distribution affect this approximate gradient; naming a quantity an advantage does not make it unbiased. Write V_w=V_pi+e. The conditional advantage error becomes:
E[δt∣s,a]−Aπ(s,a)=γ E[(1−d)e(s′)∣s,a]−e(s).\\mathbb E[\\delta_t\\mid s,a]-A^\\pi(s,a)
=\\gamma\\,\\mathbb E[(1-d)e(s')\\mid s,a]-e(s).E[δt​∣s,a]−Aπ(s,a)=γE[(1−d)e(s′)∣s,a]−e(s).
The current-state term−e(s) is an action-independent baseline and disappears after multiplying by the score and taking its conditional expectation. Next-state error, however, may depend on the action. An inaccurate critic can therefore bias the actor, but need not always do so. In a one-step terminal task there is no next value: any action-independent V_w is merely a baseline. This refutes the claim that every inaccurate critic necessarily biases the gradient. Baselines and compatibility conditions
Under zero logits, this game’s true left value is 0.2, right value 0.5 and start value 0.265. If only the right-state estimate is too high by 1, the first actor-gradient component gains an extra:
(V0π,VLπ,VRπ)=(0.265,0.2,0.5),Δg0=γ p0(1−p0)×1=0.9×0.25=0.225.(V^\\pi_0,V^\\pi_L,V^\\pi_R)=(0.265,0.2,0.5),\\qquad
\\Delta g_0=\\gamma\\,p_0(1-p_0)\\times1=0.9\\times0.25=0.225.(V0π​,VLπ​,VRπ​)=(0.265,0.2,0.5),Δg0​=γp0​(1−p0​)×1=0.9×0.25=0.225.
This is a concrete path from action-dependent successors to gradient bias, even without a large network. Separately, a transition with reward 2, current value 0.4 and next value 10 has different errors at two boundaries:
δterminal=2−0.4=1.6,δtime limit=2+0.9×10−0.4=10.6.\\delta_{\\mathrm{terminal}}=2-0.4=1.6,\\qquad
\\delta_{\\mathrm{time\\ limit}}=2+0.9\\times10-0.4=10.6.δterminal​=2−0.4=1.6,δtime limit​=2+0.9×10−0.4=10.6.
The second expression assumes the task continues and the next observation is the pre-reset successor. Substituting the reset observation creates another error.
Freeze one episode, then update the two tables separately
The standard-library program runs 6000 two-step episodes with actor rate 0.08, critic rate 0.15 and seeds 0–7. To make timing inspectable, both tables remain fixed during an episode. The two collected TD errors update their respective tables afterward; the next episode uses the new values. This is not the full two-timescale algorithm from Konda and Tsitsiklis.
\"\"\"Finite episodic tabular actor-critic; not the Konda convergence algorithm.\"\"\"
import json
import math
import random··
def sigmoid(x):
    if not math.isfinite(x):
        raise ValueError('finite logit required')
    return 1/(1+math.exp(-x)) if x >= 0 else math.exp(x)/(1+math.exp(x))··
def td_error(reward, value, next_value, terminated, gamma=0.9):
    if not all(math.isfinite(x) for x in (reward, value, next_value, gamma)) or not 0 <= gamma <= 1:
        raise ValueError('finite values and gamma in [0,1] required')
    return reward + (0. if terminated else gamma*next_value) - value··
def collect(theta, values, rng):
    \"\"\"Freeze both tables throughout the two-step episode.\"\"\"
    p0 = sigmoid(theta[0])
    a0 = int(rng.random() < p0)
    branch = 1+a0
    p1 = sigmoid(theta[branch])
    a1 = int(rng.random() < p1)
    d0 = td_error(-0.1*a0, values[0], values[branch], False)
    d1 = td_error(float(a1) if a0 else 0.4*(1-a1), values[branch], 0., True)
    return [(0, a0-p0, d0), (branch, a1-p1, d1)]··
def train(seed=0, episodes=6000, actor_lr=0.08, critic_lr=0.15):
    if episodes < 0 or not all(math.isfinite(x) and x > 0 for x in (actor_lr, critic_lr)):
        raise ValueError('nonnegative episodes and positive finite rates required')
    theta, values, rng = [0., 0., 0.], [0., 0., 0.], random.Random(seed)
    for _ in range(episodes):
        updates = collect(theta, values, rng)
        for t, (state, score, delta) in enumerate(updates):
            theta[state] += actor_lr*0.9**t*score*delta
            # Semi-gradient TD: target and actor advantage are not differentiated.
            values[state] += critic_lr*delta
    p0, left, right = map(sigmoid, theta)
    value = (1-p0)*0.9*0.4*(1-left)+p0*(-0.1+0.9*right)
    exact_v = [value, 0.4*(1-left), right]
    return {'seed': seed, 'return': value, 'logits': theta, 'critic': values,
            'exact_values': exact_v, 'critic_max_error': max(abs(x-y) for x, y in zip(values, exact_v))}··
def main():
    runs = [train(seed) for seed in range(8)]
    print(json.dumps({'initial_return': 0.265, 'optimal_return': 0.8, 'runs': runs,
                     'failures_below_0_7': [r['seed'] for r in runs if r['return'] < 0.7],
                     'boundary': {'terminal': td_error(2., 0.4, 10., True),
                                  'time_limit': td_error(2., 0.4, 10., False)}}, indent=2))··
if __name__ == '__main__':
    main()Copy
Inspect the complete recorded output{
  \"initial_return\": 0.265,
  \"optimal_return\": 0.8,
  \"runs\": [
    {
      \"seed\": 0,
      \"return\": 0.7957748333104974,
      \"logits\": [
        5.541668832830929,
        -1.4221997535406732,
        5.992210520266784
      ],
      \"critic\": [
        0.7996178967118394,
        0.2524256083848647,
        0.9999528352923803
      ],
      \"exact_values\": [
        0.7957748333104974,
        0.3222732147018956,
        0.9975080893685404
      ],
      \"critic_max_error\": 0.06984760631703091
    },
    {
      \"seed\": 1,
      \"return\": 0.7958536540096947,
      \"logits\": [
        5.498238875825717,
        -1.2102545949922132,
        6.095316284246828
      ],
      \"critic\": [
        0.7999999999999994,
        0.27181858927667985,
        0.9999999999999997
      ],
      \"exact_values\": [
        0.7958536540096947,
        0.30813759743880165,
        0.9977516690689605
      ],
      \"critic_max_error\": 0.0363190081621218
    },
    {
      \"seed\": 2,
      \"return\": 0.7956367964725679,
      \"logits\": [
        5.3547232595684235,
        -1.112514221872784,
        6.167125310285512
      ],
      \"critic\": [
        0.7999798929773196,
        0.38751344264617865,
        0.9999999999999997
      ],
      \"exact_values\": [
        0.7956367964725679,
        0.30103901716988496,
        0.9979071329743205
      ],
      \"critic_max_error\": 0.08647442547629369
    },
    {
      \"seed\": 3,
      \"return\": 0.7950547283023515,
      \"logits\": [
        5.382326732238279,
        -1.343051598246328,
        5.84295524245659
      ],
      \"critic\": [
        0.7999999999999994,
        0.3357553155128457,
        0.9999999999999997
      ],
      \"exact_values\": [
        0.7950547283023515,
        0.3171965310992868,
        0.9971081281969572
      ],
      \"critic_max_error\": 0.018558784413558904
    },
    {
      \"seed\": 4,
      \"return\": 0.7964322731588315,
      \"logits\": [
        5.538220542889688,
        -1.3153153532933317,
        6.361528770340474
      ],
      \"critic\": [
        0.7995929138119986,
        0.27041753222850057,
        0.9999478058035194
      ],
      \"exact_values\": [
        0.7964322731588315,
        0.3153604990071073,
        0.9982762515123061
      ],
      \"critic_max_error\": 0.04494296677860671
    },
    {
      \"seed\": 5,
      \"return\": 0.7960381593310617,
      \"logits\": [
        5.594062954747708,
        -1.3022392856062153,
        6.0805486703230125
      ],
      \"critic\": [
        0.7999999988862421,
        0.3365119873666522,
        0.9999999999999997
      ],
      \"exact_values\": [
        0.7960381593310617,
        0.3144846439678741,
        0.9977182965341587
      ],
      \"critic_max_error\": 0.0220273433987781
    },
    {
      \"seed\": 6,
      \"return\": 0.7961870273051321,
      \"logits\": [
        5.454167201543116,
        -1.3154603894296621,
        6.317611674555731
      ],
      \"critic\": [
        0.799998774610438,
        0.24366902465232637,
        0.9999999999802833
      ],
      \"exact_values\": [
        0.7961870273051321,
        0.315370176847438,
        0.9981990019514955
      ],
      \"critic_max_error\": 0.07170115219511164
    },
    {
      \"seed\": 7,
      \"return\": 0.795829972297071,
      \"logits\": [
        5.560223734622066,
        -1.1923293509091835,
        6.0250476823227785
      ],
      \"critic\": [
        0.7999995546594025,
        0.29301910784274393,
        0.9999999996876661
      ],
      \"exact_values\": [
        0.795829972297071,
        0.3068629631637861,
        0.9975883936091814
      ],
      \"critic_max_error\": 0.013843855321042153
    }
  ],
  \"failures_below_0_7\": [],
  \"boundary\": {
    \"terminal\": 1.6,
    \"time_limit\": 10.6
  }
}Copy
Across eight seeds, exact expected returns are approximately 0.7951–0.7964, all above the preset 0.7 check threshold; the best deterministic route earns 0.8. The critic still has error: the maximum state error ranges around 0.0138–0.0865. A rarely visited left branch can be inaccurate while the policy almost always goes right. High policy return does not certify every critic prediction.
The table requires constant arithmetic per transition and O(S) parameters for each of actor and critic, with S=3 here. A general d-dimensional policy adds O(d) score accumulation, and a neural critic adds backpropagation. Online, batched and shared-network versions use different update timing that should be documented separately.
Two learners can hinder each other
A critic lagging behind a changing policy supplies stale or wrong update weights; a rapidly changing actor shifts the critic’s data distribution. A slower actor, more critic updates or a more stable estimator may help. Merely choosing a smaller actor rate does not establish convergence conditions.
The read portion of Konda and Tsitsiklis concerns finite chains, smooth policies, average-cost minimization, particular linear critic features and two timescales. Those conclusions do not automatically cover arbitrary deep networks, constant rates or our episodic game. Original conditions REINFORCE avoids bootstrap; advantage estimation combines residuals across multiple horizons.
Trace the entry point of an error·
Do actor and critic both minimize squared TD error? Answer: No. The critic fits a value target, while the actor uses score times estimated advantage to improve return. Our actor does not backpropagate through delta.
With reward 2, V=0.4 and next value 10, what are terminal and time-limit deltas? Answer: They are1.6 and 10.6. The latter requires a continuing task and the actual pre-reset next observation.
In a one-step terminal task with p=0.8 and reward equal to action, does an incorrect V=0.7 bias the expected logit gradient? Answer: No. Delta is a−0.7, and the expected gradient remains p(1−p)=0.16. Conditional advantage values shift, but the score cancels the action-independent baseline.
Return approaches 0.8 while left-branch value error remains large. How should evaluation report this? Answer: Separate return under the actual visitation distribution, per-state value error and visit counts. If deployment can force entry into the left branch, collect and evaluate that state’s data rather than hiding the gap behind overall return.·
A family name does not specify a theorem’s assumptions
Konda and Tsitsiklis 1999, PDF 1–5, was read for assumptions, critic features and update relations; full conditions and proofs on 6–7 were not audited. Sutton and colleagues 1999, PDF 2–4, supplies policy-gradient and compatible-approximation conditions. GAE v6, PDF 1–5, supports the TD-advantage and discount discussion. Actor–critic Policy gradients Advantage estimation
This article maximizes reward; Konda’s original formulation minimizes average cost. Our constant-rate finite-episode results are independent examples, not reproductions of that convergence proof or a control benchmark."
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
      - /url: /zh/wiki/actor-critic/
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
        - 'heading "Actor–critic: coordinate policy and value learning" [level=1] [ref=e99]'
        - paragraph [ref=e100]: Actor–Critic
        - paragraph [ref=e101]: Calculate TD errors and train an episodic actor and critic, separating bootstrap bias from state baselines.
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
          - heading "Can an action be evaluated before the episode ends?" [level=2] [ref=e117]
          - paragraph [ref=e118]:
            - text: Going right in the two-step game costs 0.1 before a possible reward of 1. Immediate reward alone discourages that branch; a complete episode reveals the return but may take a long time in a larger task. Actor–critic uses a critic’s estimate of future value to help an actor adjust action probabilities. The actor is a policy and the critic a value function, not two competing agents in the environment.
            - link "Original actor–critic analysis" [ref=e119] [cursor=pointer]:
              - /url: https://papers.neurips.cc/paper_files/paper/1999/file/6449f44a102fde848669bdd9eb6b76fa-Paper.pdf
          - paragraph [ref=e120]:
            - text: We retain the game in which left action 0 earns 0.4, right action 1 earns 1, and gamma is 0.9. The actor has three Bernoulli logits and the critic three state values. Read
            - link "policy gradients" [ref=e121] [cursor=pointer]:
              - /url: /en/catalogue/?topic=policy-gradients/
            - text: and
            - link "temporal-difference learning" [ref=e122] [cursor=pointer]:
              - /url: /en/wiki/temporal-difference/
            - text: first.
          - figure "Termination and truncation give different TD errors; a high policy return can coexist with inaccurate state values." [ref=e123]:
            - img "Termination and truncation give different TD errors; a high policy return can coexist with inaccurate state values." [ref=e125]
          - heading "When does TD error estimate advantage?" [level=2] [ref=e127]
          - paragraph [ref=e128]: "V is expected return when continuing with the policy; Q additionally fixes the current action. Advantage measures how much better that action is than the state’s usual performance. With exact V, the Markov property and a consistent discounted objective give the following identity, where d indicates genuine termination:"
          - generic [ref=e130]:
            - math [ref=e132]:
              - generic [ref=e134]:
                - generic [ref=e135]:
                  - generic [ref=e136]: A
                  - generic [ref=e137]: π
                - generic [ref=e138]: (
                - generic [ref=e139]: s
                - generic [ref=e140]: ","
                - generic [ref=e141]: a
                - generic [ref=e142]: )
                - generic [ref=e143]: =
                - generic [ref=e144]:
                  - generic [ref=e145]: Q
                  - generic [ref=e146]: π
                - generic [ref=e147]: (
                - generic [ref=e148]: s
                - generic [ref=e149]: ","
                - generic [ref=e150]: a
                - generic [ref=e151]: )
                - generic [ref=e152]: −
                - generic [ref=e153]:
                  - generic [ref=e154]: V
                  - generic [ref=e155]: π
                - generic [ref=e156]: (
                - generic [ref=e157]: s
                - generic [ref=e158]: )
                - generic [ref=e159]: ","
                - generic [ref=e160]: E
                - generic [ref=e161]: "["
                - generic [ref=e162]: r
                - generic [ref=e163]: +
                - generic [ref=e164]: γ
                - generic [ref=e165]: (
                - generic [ref=e166]: "1"
                - generic [ref=e167]: −
                - generic [ref=e168]: d
                - generic [ref=e169]: )
                - generic [ref=e170]:
                  - generic [ref=e171]: V
                  - generic [ref=e172]: π
                - generic [ref=e173]: (
                - generic [ref=e174]:
                  - generic [ref=e175]: s
                  - generic [ref=e176]: ′
                - generic [ref=e177]: )
                - generic [ref=e178]: −
                - generic [ref=e179]:
                  - generic [ref=e180]: V
                  - generic [ref=e181]: π
                - generic [ref=e182]: (
                - generic [ref=e183]: s
                - generic [ref=e184]: )
                - generic [ref=e185]: ∣
                - generic [ref=e186]: s
                - generic [ref=e187]: ","
                - generic [ref=e188]: a
                - generic [ref=e189]: "]"
                - generic [ref=e190]: =
                - generic [ref=e191]:
                  - generic [ref=e192]: A
                  - generic [ref=e193]: π
                - generic [ref=e194]: (
                - generic [ref=e195]: s
                - generic [ref=e196]: ","
                - generic [ref=e197]: a
                - generic [ref=e198]: )
                - generic [ref=e199]: .
            - generic [aria-hidden] [ref=e200]:
              - generic [ref=e201]:
                - generic [ref=e202]:
                  - text: A
                  - generic [ref=e203]: π
                - text: (s, a) =
              - generic [ref=e208]:
                - generic [ref=e209]:
                  - text: Q
                  - generic [ref=e210]: π
                - text: (s, a) −
              - generic [ref=e215]:
                - generic [ref=e216]:
                  - text: V
                  - generic [ref=e217]: π
                - text: (s), E[r +
              - generic [ref=e222]: γ(1 −
              - generic [ref=e223]:
                - text: d)
                - generic [ref=e224]:
                  - text: V
                  - generic [ref=e225]: π
                - text: (
                - generic [ref=e230]:
                  - text: s
                  - generic [ref=e231]: ′
                - text: ) −
              - generic [ref=e237]:
                - generic [ref=e238]:
                  - text: V
                  - generic [ref=e239]: π
                - text: (s) ∣
              - generic [ref=e244]: s, a] =
              - generic [ref=e245]:
                - generic [ref=e246]:
                  - text: A
                  - generic [ref=e247]: π
                - text: (s, a).
          - paragraph [ref=e252]: "The critic actually has an approximation V_w. A transition supplies a TD error, and the critic treats its bootstrap target as fixed in a semi-gradient update:"
          - generic [ref=e254]:
            - math [ref=e256]:
              - generic [ref=e258]:
                - generic [ref=e259]:
                  - generic [ref=e260]: δ
                  - generic [ref=e261]: t
                - generic [ref=e262]: =
                - generic [ref=e263]:
                  - generic [ref=e264]: r
                  - generic [ref=e265]: t
                - generic [ref=e266]: +
                - generic [ref=e267]: γ
                - generic [ref=e268]: (
                - generic [ref=e269]: "1"
                - generic [ref=e270]: −
                - generic [ref=e271]:
                  - generic [ref=e272]: d
                  - generic [ref=e273]: t
                - generic [ref=e274]: )
                - generic [ref=e275]:
                  - generic [ref=e276]: V
                  - generic [ref=e277]: w
                - generic [ref=e278]: (
                - generic [ref=e279]:
                  - generic [ref=e280]: s
                  - generic [ref=e281]:
                    - generic [ref=e282]: t
                    - generic [ref=e283]: +
                    - generic [ref=e284]: "1"
                - generic [ref=e285]: )
                - generic [ref=e286]: −
                - generic [ref=e287]:
                  - generic [ref=e288]: V
                  - generic [ref=e289]: w
                - generic [ref=e290]: (
                - generic [ref=e291]:
                  - generic [ref=e292]: s
                  - generic [ref=e293]: t
                - generic [ref=e294]: )
                - generic [ref=e295]: ","
                - generic [ref=e296]: w
                - generic [ref=e297]: ←
                - generic [ref=e298]: w
                - generic [ref=e299]: +
                - generic [ref=e300]: β
                - generic [ref=e301]:
                  - generic [ref=e302]: δ
                  - generic [ref=e303]: t
                - generic [ref=e304]:
                  - generic [ref=e305]: ∇
                  - generic [ref=e306]: w
                - generic [ref=e307]:
                  - generic [ref=e308]: V
                  - generic [ref=e309]: w
                - generic [ref=e310]: (
                - generic [ref=e311]:
                  - generic [ref=e312]: s
                  - generic [ref=e313]: t
                - generic [ref=e314]: )
                - generic [ref=e315]: .
            - generic [aria-hidden] [ref=e316]:
              - generic [ref=e317]:
                - generic [ref=e318]:
                  - text: δ
                  - generic [ref=e319]: t
                - text: =
              - generic [ref=e327]:
                - generic [ref=e328]:
                  - text: r
                  - generic [ref=e329]: t
                - text: +
              - generic [ref=e337]: γ(1 −
              - generic [ref=e338]:
                - generic [ref=e339]:
                  - text: d
                  - generic [ref=e340]: t
                - text: )
                - generic [ref=e348]:
                  - text: V
                  - generic [ref=e349]: w
                - text: (
                - generic [ref=e357]:
                  - text: s
                  - generic [ref=e358]: t+1
                - text: ) −
              - generic [ref=e367]:
                - generic [ref=e368]:
                  - text: V
                  - generic [ref=e369]: w
                - text: (
                - generic [ref=e377]:
                  - text: s
                  - generic [ref=e378]: t
                - text: ), w ←
              - generic [ref=e386]: w +
              - generic [ref=e387]:
                - text: β
                - generic [ref=e388]:
                  - text: δ
                  - generic [ref=e389]: t
                - generic [ref=e397]:
                  - text: ∇
                  - generic [ref=e398]: w
                - generic [ref=e406]:
                  - text: V
                  - generic [ref=e407]: w
                - text: (
                - generic [ref=e415]:
                  - text: s
                  - generic [ref=e416]: t
                - text: ).
          - paragraph [ref=e424]:
            - text: This is not the full residual gradient through both V terms. In our table, only the visited state’s value receives beta times delta. Genuine termination removes the next value. An external collection limit on a continuing task keeps next-state bootstrap but separates the transition from the reset trajectory.
            - link "TD residuals and advantage" [ref=e425] [cursor=pointer]:
              - /url: https://arxiv.org/pdf/1506.02438v6
          - paragraph [ref=e426]: "For a start-discounted objective, replacing complete return minus baseline with TD error gives the episodic actor update:"
          - generic [ref=e428]:
            - math [ref=e430]:
              - generic [ref=e432]:
                - generic [ref=e433]: θ
                - generic [ref=e434]: ←
                - generic [ref=e435]: θ
                - generic [ref=e436]: +
                - generic [ref=e437]: α
                - generic [ref=e438]:
                  - generic [ref=e439]: ∑
                  - generic [ref=e440]:
                    - generic [ref=e441]: t
                    - generic [ref=e442]: =
                    - generic [ref=e443]: "0"
                  - generic [ref=e444]:
                    - generic [ref=e445]: T
                    - generic [ref=e446]: −
                    - generic [ref=e447]: "1"
                - generic [ref=e448]:
                  - generic [ref=e449]: γ
                  - generic [ref=e450]: t
                - generic [ref=e451]:
                  - generic [ref=e452]: ∇
                  - generic [ref=e453]: θ
                - generic [ref=e454]: log
                - generic: ⁡
                - generic [ref=e455]:
                  - generic [ref=e456]: π
                  - generic [ref=e457]: θ
                - generic [ref=e458]: (
                - generic [ref=e459]:
                  - generic [ref=e460]: a
                  - generic [ref=e461]: t
                - generic [ref=e462]: ∣
                - generic [ref=e463]:
                  - generic [ref=e464]: s
                  - generic [ref=e465]: t
                - generic [ref=e466]: )
                - generic [ref=e467]:
                  - generic [ref=e468]: δ
                  - generic [ref=e469]: t
                - generic [ref=e470]: .
            - generic [aria-hidden] [ref=e471]:
              - generic [ref=e472]: θ ←
              - generic [ref=e473]: θ +
              - generic [ref=e474]:
                - text: α
                - generic [ref=e478]:
                  - generic [ref=e479]: t=0
                  - generic [ref=e481]: ∑
                  - generic [ref=e482]: T−1
                - generic [ref=e487]:
                  - text: γ
                  - generic [ref=e488]: t
                - generic [ref=e493]:
                  - text: ∇
                  - generic [ref=e494]: θ
                - generic [ref=e502]: log
                - generic [ref=e503]:
                  - text: π
                  - generic [ref=e504]: θ
                - text: (
                - generic [ref=e512]:
                  - text: a
                  - generic [ref=e513]: t
                - text: ∣
              - generic [ref=e521]:
                - generic [ref=e522]:
                  - text: s
                  - generic [ref=e523]: t
                - text: )
                - generic [ref=e531]:
                  - text: δ
                  - generic [ref=e532]: t
                - text: .
          - paragraph [ref=e540]: "The actor treats delta as constant. Critic error and the update’s sampling distribution affect this approximate gradient; naming a quantity an advantage does not make it unbiased. Write V_w=V_pi+e. The conditional advantage error becomes:"
          - generic [ref=e542]:
            - math [ref=e544]:
              - generic [ref=e546]:
                - generic [ref=e547]: E
                - generic [ref=e548]: "["
                - generic [ref=e549]:
                  - generic [ref=e550]: δ
                  - generic [ref=e551]: t
                - generic [ref=e552]: ∣
                - generic [ref=e553]: s
                - generic [ref=e554]: ","
                - generic [ref=e555]: a
                - generic [ref=e556]: "]"
                - generic [ref=e557]: −
                - generic [ref=e558]:
                  - generic [ref=e559]: A
                  - generic [ref=e560]: π
                - generic [ref=e561]: (
                - generic [ref=e562]: s
                - generic [ref=e563]: ","
                - generic [ref=e564]: a
                - generic [ref=e565]: )
                - generic [ref=e566]: =
                - generic [ref=e567]: γ
                - generic [ref=e568]: E
                - generic [ref=e569]: "["
                - generic [ref=e570]: (
                - generic [ref=e571]: "1"
                - generic [ref=e572]: −
                - generic [ref=e573]: d
                - generic [ref=e574]: )
                - generic [ref=e575]: e
                - generic [ref=e576]: (
                - generic [ref=e577]:
                  - generic [ref=e578]: s
                  - generic [ref=e579]: ′
                - generic [ref=e580]: )
                - generic [ref=e581]: ∣
                - generic [ref=e582]: s
                - generic [ref=e583]: ","
                - generic [ref=e584]: a
                - generic [ref=e585]: "]"
                - generic [ref=e586]: −
                - generic [ref=e587]: e
                - generic [ref=e588]: (
                - generic [ref=e589]: s
                - generic [ref=e590]: )
                - generic [ref=e591]: .
            - generic [aria-hidden] [ref=e592]:
              - generic [ref=e593]:
                - text: E[
                - generic [ref=e594]:
                  - text: δ
                  - generic [ref=e595]: t
                - text: ∣
              - generic [ref=e603]: s, a] −
              - generic [ref=e604]:
                - generic [ref=e605]:
                  - text: A
                  - generic [ref=e606]: π
                - text: (s, a) =
              - generic [ref=e611]: γ E[(1 −
              - generic [ref=e612]:
                - text: d)e(
                - generic [ref=e613]:
                  - text: s
                  - generic [ref=e614]: ′
                - text: ) ∣
              - generic [ref=e620]: s, a] −
              - generic [ref=e621]: e(s).
          - paragraph [ref=e622]:
            - text: "The current-state term−e(s) is an action-independent baseline and disappears after multiplying by the score and taking its conditional expectation. Next-state error, however, may depend on the action. An inaccurate critic can therefore bias the actor, but need not always do so. In a one-step terminal task there is no next value: any action-independent V_w is merely a baseline. This refutes the claim that every inaccurate critic necessarily biases the gradient."
            - link "Baselines and compatibility conditions" [ref=e623] [cursor=pointer]:
              - /url: https://papers.nips.cc/paper/1713-policy-gradient-methods-for-reinforcement-learning-with-function-approximation.pdf
          - paragraph [ref=e624]: "Under zero logits, this game’s true left value is 0.2, right value 0.5 and start value 0.265. If only the right-state estimate is too high by 1, the first actor-gradient component gains an extra:"
          - generic [ref=e626]:
            - math [ref=e628]:
              - generic [ref=e630]:
                - generic [ref=e631]: (
                - generic [ref=e632]:
                  - generic [ref=e633]: V
                  - generic [ref=e634]: "0"
                  - generic [ref=e635]: π
                - generic [ref=e636]: ","
                - generic [ref=e637]:
                  - generic [ref=e638]: V
                  - generic [ref=e639]: L
                  - generic [ref=e640]: π
                - generic [ref=e641]: ","
                - generic [ref=e642]:
                  - generic [ref=e643]: V
                  - generic [ref=e644]: R
                  - generic [ref=e645]: π
                - generic [ref=e646]: )
                - generic [ref=e647]: =
                - generic [ref=e648]: (
                - generic [ref=e649]: "0.265"
                - generic [ref=e650]: ","
                - generic [ref=e651]: "0.2"
                - generic [ref=e652]: ","
                - generic [ref=e653]: "0.5"
                - generic [ref=e654]: )
                - generic [ref=e655]: ","
                - generic [ref=e656]: Δ
                - generic [ref=e657]:
                  - generic [ref=e658]: g
                  - generic [ref=e659]: "0"
                - generic [ref=e660]: =
                - generic [ref=e661]: γ
                - generic [ref=e662]:
                  - generic [ref=e663]: p
                  - generic [ref=e664]: "0"
                - generic [ref=e665]: (
                - generic [ref=e666]: "1"
                - generic [ref=e667]: −
                - generic [ref=e668]:
                  - generic [ref=e669]: p
                  - generic [ref=e670]: "0"
                - generic [ref=e671]: )
                - generic [ref=e672]: ×
                - generic [ref=e673]: "1"
                - generic [ref=e674]: =
                - generic [ref=e675]: "0.9"
                - generic [ref=e676]: ×
                - generic [ref=e677]: "0.25"
                - generic [ref=e678]: =
                - generic [ref=e679]: 0.225.
            - generic [aria-hidden] [ref=e680]:
              - generic [ref=e681]:
                - text: (
                - generic [ref=e682]:
                  - text: V
                  - generic [ref=e686]:
                    - generic [ref=e687]: "0"
                    - generic [ref=e688]: π
                - text: ","
                - generic [ref=e692]:
                  - text: V
                  - generic [ref=e696]:
                    - generic [ref=e697]: L
                    - generic [ref=e698]: π
                - text: ","
                - generic [ref=e702]:
                  - text: V
                  - generic [ref=e706]:
                    - generic [ref=e707]: R
                    - generic [ref=e708]: π
                - text: ) =
              - generic [ref=e712]:
                - text: (0.265, 0.2, 0.5), Δ
                - generic [ref=e713]:
                  - text: g
                  - generic [ref=e714]: "0"
                - text: =
              - generic [ref=e722]:
                - text: γ
                - generic [ref=e723]:
                  - text: p
                  - generic [ref=e724]: "0"
                - text: (1 −
              - generic [ref=e732]:
                - generic [ref=e733]:
                  - text: p
                  - generic [ref=e734]: "0"
                - text: ) ×
              - generic [ref=e742]: 1 =
              - generic [ref=e743]: 0.9 ×
              - generic [ref=e744]: 0.25 =
              - generic [ref=e745]: 0.225.
          - paragraph [ref=e746]: "This is a concrete path from action-dependent successors to gradient bias, even without a large network. Separately, a transition with reward 2, current value 0.4 and next value 10 has different errors at two boundaries:"
          - generic [ref=e748]:
            - math [ref=e750]:
              - generic [ref=e752]:
                - generic [ref=e753]:
                  - generic [ref=e754]: δ
                  - generic [ref=e755]:
                    - generic [ref=e756]: t
                    - generic [ref=e757]: e
                    - generic [ref=e758]: r
                    - generic [ref=e759]: m
                    - generic [ref=e760]: i
                    - generic [ref=e761]: "n"
                    - generic [ref=e762]: a
                    - generic [ref=e763]: l
                - generic [ref=e764]: =
                - generic [ref=e765]: "2"
                - generic [ref=e766]: −
                - generic [ref=e767]: "0.4"
                - generic [ref=e768]: =
                - generic [ref=e769]: "1.6"
                - generic [ref=e770]: ","
                - generic [ref=e771]:
                  - generic [ref=e772]: δ
                  - generic [ref=e773]:
                    - generic [ref=e774]: t
                    - generic [ref=e775]: i
                    - generic [ref=e776]: m
                    - generic [ref=e777]: e
                    - generic [ref=e778]: l
                    - generic [ref=e779]: i
                    - generic [ref=e780]: m
                    - generic [ref=e781]: i
                    - generic [ref=e782]: t
                - generic [ref=e783]: =
                - generic [ref=e784]: "2"
                - generic [ref=e785]: +
                - generic [ref=e786]: "0.9"
                - generic [ref=e787]: ×
                - generic [ref=e788]: "10"
                - generic [ref=e789]: −
                - generic [ref=e790]: "0.4"
                - generic [ref=e791]: =
                - generic [ref=e792]: 10.6.
            - generic [aria-hidden] [ref=e793]:
              - generic [ref=e794]:
                - generic [ref=e795]:
                  - text: δ
                  - generic [ref=e796]: terminal
                - text: =
              - generic [ref=e806]: 2 −
              - generic [ref=e807]: 0.4 =
              - generic [ref=e808]:
                - text: 1.6,
                - generic [ref=e809]:
                  - text: δ
                  - generic [ref=e810]: timelimit
                - text: =
              - generic [ref=e821]: 2 +
              - generic [ref=e822]: 0.9 ×
              - generic [ref=e823]: 10 −
              - generic [ref=e824]: 0.4 =
              - generic [ref=e825]: 10.6.
          - paragraph [ref=e826]: The second expression assumes the task continues and the next observation is the pre-reset successor. Substituting the reset observation creates another error.
          - heading "Freeze one episode, then update the two tables separately" [level=2] [ref=e827]
          - paragraph [ref=e828]: The standard-library program runs 6000 two-step episodes with actor rate 0.08, critic rate 0.15 and seeds 0–7. To make timing inspectable, both tables remain fixed during an episode. The two collected TD errors update their respective tables afterward; the next episode uses the new values. This is not the full two-timescale algorithm from Konda and Tsitsiklis.
          - generic [ref=e829]:
            - code [ref=e830]:
              - generic [ref=e831]: "\"\"\"Finite episodic tabular actor-critic; not the Konda convergence algorithm.\"\"\""
              - generic [ref=e832]: import json
              - generic [ref=e833]: import math
              - generic [ref=e834]: import random
              - generic [ref=e835]: "def sigmoid(x):"
              - generic [ref=e836]: "if not math.isfinite(x):"
              - generic [ref=e837]: raise ValueError('finite logit required')
              - generic [ref=e838]: return 1/(1+math.exp(-x)) if x >= 0 else math.exp(x)/(1+math.exp(x))
              - generic [ref=e839]: "def td_error(reward, value, next_value, terminated, gamma=0.9):"
              - generic [ref=e840]: "if not all(math.isfinite(x) for x in (reward, value, next_value, gamma)) or not 0 <= gamma <= 1:"
              - generic [ref=e841]: raise ValueError('finite values and gamma in [0,1] required')
              - generic [ref=e842]: return reward + (0. if terminated else gamma*next_value) - value
              - generic [ref=e843]: "def collect(theta, values, rng):"
              - generic [ref=e844]: "\"\"\"Freeze both tables throughout the two-step episode.\"\"\""
              - generic [ref=e845]: p0 = sigmoid(theta[0])
              - generic [ref=e846]: a0 = int(rng.random() < p0)
              - generic [ref=e847]: branch = 1+a0
              - generic [ref=e848]: p1 = sigmoid(theta[branch])
              - generic [ref=e849]: a1 = int(rng.random() < p1)
              - generic [ref=e850]: d0 = td_error(-0.1*a0, values[0], values[branch], False)
              - generic [ref=e851]: d1 = td_error(float(a1) if a0 else 0.4*(1-a1), values[branch], 0., True)
              - generic [ref=e852]: return [(0, a0-p0, d0), (branch, a1-p1, d1)]
              - generic [ref=e853]: "def train(seed=0, episodes=6000, actor_lr=0.08, critic_lr=0.15):"
              - generic [ref=e854]: "if episodes < 0 or not all(math.isfinite(x) and x > 0 for x in (actor_lr, critic_lr)):"
              - generic [ref=e855]: raise ValueError('nonnegative episodes and positive finite rates required')
              - generic [ref=e856]: theta, values, rng = [0., 0., 0.], [0., 0., 0.], random.Random(seed)
              - generic [ref=e857]: "for _ in range(episodes):"
              - generic [ref=e858]: updates = collect(theta, values, rng)
              - generic [ref=e859]: "for t, (state, score, delta) in enumerate(updates):"
              - generic [ref=e860]: theta[state] += actor_lr*0.9**t*score*delta
              - generic [ref=e861]: "# Semi-gradient TD: target and actor advantage are not differentiated."
              - generic [ref=e862]: values[state] += critic_lr*delta
              - generic [ref=e863]: p0, left, right = map(sigmoid, theta)
              - generic [ref=e864]: value = (1-p0)*0.9*0.4*(1-left)+p0*(-0.1+0.9*right)
              - generic [ref=e865]: exact_v = [value, 0.4*(1-left), right]
              - generic [ref=e866]: "return {'seed': seed, 'return': value, 'logits': theta, 'critic': values,"
              - generic [ref=e867]: "'exact_values': exact_v, 'critic_max_error': max(abs(x-y) for x, y in zip(values, exact_v))}"
              - generic [ref=e868]: "def main():"
              - generic [ref=e869]: runs = [train(seed) for seed in range(8)]
              - generic [ref=e870]: "print(json.dumps({'initial_return': 0.265, 'optimal_return': 0.8, 'runs': runs,"
              - generic [ref=e871]: "'failures_below_0_7': [r['seed'] for r in runs if r['return'] < 0.7],"
              - generic [ref=e872]: "'boundary': {'terminal': td_error(2., 0.4, 10., True),"
              - generic [ref=e873]: "'time_limit': td_error(2., 0.4, 10., False)}}, indent=2))"
              - generic [ref=e874]: "if __name__ == '__main__':"
              - generic [ref=e875]: main()
            - button "Copy" [ref=e876] [cursor=pointer]
          - group [ref=e877]:
            - generic "Inspect the complete recorded output" [ref=e878]
          - paragraph [ref=e879]: "Across eight seeds, exact expected returns are approximately 0.7951–0.7964, all above the preset 0.7 check threshold; the best deterministic route earns 0.8. The critic still has error: the maximum state error ranges around 0.0138–0.0865. A rarely visited left branch can be inaccurate while the policy almost always goes right. High policy return does not certify every critic prediction."
          - paragraph [ref=e880]: The table requires constant arithmetic per transition and O(S) parameters for each of actor and critic, with S=3 here. A general d-dimensional policy adds O(d) score accumulation, and a neural critic adds backpropagation. Online, batched and shared-network versions use different update timing that should be documented separately.
          - heading "Two learners can hinder each other" [level=2] [ref=e881]
          - paragraph [ref=e882]: A critic lagging behind a changing policy supplies stale or wrong update weights; a rapidly changing actor shifts the critic’s data distribution. A slower actor, more critic updates or a more stable estimator may help. Merely choosing a smaller actor rate does not establish convergence conditions.
          - paragraph [ref=e883]:
            - text: The read portion of Konda and Tsitsiklis concerns finite chains, smooth policies, average-cost minimization, particular linear critic features and two timescales. Those conclusions do not automatically cover arbitrary deep networks, constant rates or our episodic game.
            - link "Original conditions" [ref=e884] [cursor=pointer]:
              - /url: https://papers.neurips.cc/paper_files/paper/1999/file/6449f44a102fde848669bdd9eb6b76fa-Paper.pdf
            - text: REINFORCE avoids bootstrap;
            - link "advantage estimation" [ref=e885] [cursor=pointer]:
              - /url: /en/catalogue/?topic=advantage-estimation/
            - text: combines residuals across multiple horizons.
          - heading "Trace the entry point of an error" [level=2] [ref=e886]
          - list [ref=e887]:
            - listitem [ref=e888]:
              - text: Do actor and critic both minimize squared TD error?
              - strong [ref=e889]: "Answer:"
              - text: No. The critic fits a value target, while the actor uses score times estimated advantage to improve return. Our actor does not backpropagate through delta.
            - listitem [ref=e890]:
              - text: With reward 2, V=0.4 and next value 10, what are terminal and time-limit deltas?
              - strong [ref=e891]: "Answer:"
              - text: They are1.6 and 10.6. The latter requires a continuing task and the actual pre-reset next observation.
            - listitem [ref=e892]:
              - text: In a one-step terminal task with p=0.8 and reward equal to action, does an incorrect V=0.7 bias the expected logit gradient?
              - strong [ref=e893]: "Answer:"
              - text: No. Delta is a−0.7, and the expected gradient remains p(1−p)=0.16. Conditional advantage values shift, but the score cancels the action-independent baseline.
            - listitem [ref=e894]:
              - text: Return approaches 0.8 while left-branch value error remains large. How should evaluation report this?
              - strong [ref=e895]: "Answer:"
              - text: Separate return under the actual visitation distribution, per-state value error and visit counts. If deployment can force entry into the left branch, collect and evaluate that state’s data rather than hiding the gap behind overall return.
          - heading "A family name does not specify a theorem’s assumptions" [level=2] [ref=e896]
          - paragraph [ref=e897]:
            - text: Konda and Tsitsiklis 1999, PDF 1–5, was read for assumptions, critic features and update relations; full conditions and proofs on 6–7 were not audited. Sutton and colleagues 1999, PDF 2–4, supplies policy-gradient and compatible-approximation conditions. GAE v6, PDF 1–5, supports the TD-advantage and discount discussion.
            - link "Actor–critic" [ref=e898] [cursor=pointer]:
              - /url: https://papers.neurips.cc/paper_files/paper/1999/file/6449f44a102fde848669bdd9eb6b76fa-Paper.pdf
            - link "Policy gradients" [ref=e899] [cursor=pointer]:
              - /url: https://papers.nips.cc/paper/1713-policy-gradient-methods-for-reinforcement-learning-with-function-approximation.pdf
            - link "Advantage estimation" [ref=e900] [cursor=pointer]:
              - /url: https://arxiv.org/pdf/1506.02438v6
          - paragraph [ref=e901]: This article maximizes reward; Konda’s original formulation minimizes average cost. Our constant-rate finite-episode results are independent examples, not reproductions of that convergence proof or a control benchmark.
        - region "Knowledge check" [ref=e904]:
          - heading "Make a prediction, then check" [level=2] [ref=e905]
          - paragraph [ref=e906]: With reward2, V=0.4, next value10 and gamma=0.9, what is terminal TD error?
          - group "Choose one answer" [ref=e907]:
            - generic [ref=e909]:
              - radio "1.6, because termination removes bootstrap." [ref=e910]
              - text: 1.6, because termination removes bootstrap.
            - generic [ref=e911]:
              - radio "10.6, because next value must remain." [ref=e912]
              - text: 10.6, because next value must remain.
            - generic [ref=e913]:
              - radio "2, because the baseline must also disappear." [ref=e914]
              - text: 2, because the baseline must also disappear.
          - button "Check answer" [disabled] [ref=e915]
        - generic [ref=e916]:
          - heading "Learning objectives" [level=2] [ref=e917]
          - list [ref=e918]:
            - listitem [ref=e919]: Explain when TD error estimates advantage in conditional expectation and how approximate next-state values can bias it.
            - listitem [ref=e920]: Implement actor and semi-gradient critic updates separately with correct termination and truncation handling.
          - heading "Prerequisites & connections" [level=2] [ref=e921]
          - list [ref=e922]:
            - listitem [ref=e923]:
              - link "Policy gradients" [ref=e924] [cursor=pointer]:
                - /url: /en/wiki/policy-gradients/
            - listitem [ref=e925]:
              - link "Temporal-difference learning" [ref=e926] [cursor=pointer]:
                - /url: /en/wiki/temporal-difference/
          - link "Explore related knowledge →" [ref=e927] [cursor=pointer]:
            - /url: /en/graph/?topic=actor-critic
        - generic [ref=e928]:
          - heading "References" [level=2] [ref=e929]
          - list [ref=e930]:
            - listitem [ref=e931]:
              - link "Actor-Critic Algorithms — scoped assumptions and recursions" [ref=e932] [cursor=pointer]:
                - /url: https://papers.neurips.cc/paper_files/paper/1999/file/6449f44a102fde848669bdd9eb6b76fa-Paper.pdf
              - text: Vijay R. Konda; John N. Tsitsiklis · 1999
            - listitem [ref=e933]:
              - link "Policy Gradient Methods for Reinforcement Learning with Function Approximation — scoped theorem reading" [ref=e934] [cursor=pointer]:
                - /url: https://papers.nips.cc/paper/1713-policy-gradient-methods-for-reinforcement-learning-with-function-approximation.pdf
              - text: Richard S. Sutton; David McAllester; Satinder Singh; Yishay Mansour · 1999
            - listitem [ref=e935]:
              - link "High-Dimensional Continuous Control Using Generalized Advantage Estimation — arXiv v6" [ref=e936] [cursor=pointer]:
                - /url: https://arxiv.org/pdf/1506.02438v6
              - text: John Schulman; Philipp Moritz; Sergey Levine; Michael I. Jordan; Pieter Abbeel · 2018
          - paragraph [ref=e937]: "Version1 · Editorial status: Recorded technical checks completed"
          - group [ref=e938]:
            - generic "View technical check record (AI)" [ref=e939]
        - generic [ref=e940]:
          - paragraph [ref=e941]: Related topics
          - navigation "Related topics" [ref=e942]:
            - link "Policy gradients →" [ref=e943] [cursor=pointer]:
              - /url: /en/wiki/policy-gradients/
            - link "REINFORCE →" [ref=e944] [cursor=pointer]:
              - /url: /en/wiki/reinforce/
      - complementary [ref=e945]:
        - heading "On this page" [level=2] [ref=e946]
        - link "Intuition" [ref=e947] [cursor=pointer]:
          - /url: "#intuition"
        - link "Mathematics & method" [ref=e948] [cursor=pointer]:
          - /url: "#theory"
        - link "Implementation" [ref=e949] [cursor=pointer]:
          - /url: "#implementation"
        - link "Limitations" [ref=e950] [cursor=pointer]:
          - /url: "#limitations"
        - link "Exercises" [ref=e951] [cursor=pointer]:
          - /url: "#exercises"
        - link "Research connections" [ref=e952] [cursor=pointer]:
          - /url: "#research"
        - link "Prerequisites" [ref=e953] [cursor=pointer]:
          - /url: "#prerequisites"
        - link "References" [ref=e954] [cursor=pointer]:
          - /url: "#references"
        - generic [ref=e955]:
          - paragraph [ref=e956]: Source material
          - link "Actor-Critic Algorithms — scoped assumptions and recursions ↗" [ref=e957] [cursor=pointer]:
            - /url: https://papers.neurips.cc/paper_files/paper/1999/file/6449f44a102fde848669bdd9eb6b76fa-Paper.pdf
    - generic [ref=e958]:
      - generic [ref=e959]: Work in progress · 710 readable articles · Edition cutoff 2026-09-04
      - link "View coverage & editorial status →" [ref=e960] [cursor=pointer]:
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