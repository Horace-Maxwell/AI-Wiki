<h 2 id="intuition">Acceptable on average is not incident-free every time</h 2>

A controller handles most tasks well but occasionally produces a large loss. Its average reward can look good while it fails a requirement that every trajectory remain within limits. “Safe” must be specified through costs, events, probabilities and time horizons before an algorithm can know what to preserve.

<strong>Safe reinforcement learning</strong> studies learning and decisions subject to performance or risk requirements. One approach changes the objective, such as constraining expected cost or emphasizing worst outcomes. Another changes exploration, for example through external knowledge or execution restrictions. An acceptable final policy and a training process that never takes risks need separate evidence. [Safety objectives and exploration][survey]

Our events are explicitly fictional numeric events: each occurrence costs ten, with no real robot or person at risk. In a two-step task, the optimal mixture meets expected cost 0.5 yet still has a five-percent incident probability. We calculate it exactly and retain learning results that meet empirical budgets but violate true ones.

<h 2 id="theory">Specify what the constraint actually constrains</h 2>

A constrained Markov decision process (CMDP) adds costs and budgets to rewards. Below we use finite horizon H; appropriate discount assumptions also permit an infinite horizon. Fix units and signs rather than mixing higher-is-better rewards with lower-is-better costs. [CMDP definition][cpo]

$$
\max_\pi J_R(\pi),\qquad
J_R(\pi)=\mathbb E_\pi\!\left[\sum_{t=0}^{H-1}\gamma^t r_t\right],\quad
J_{C_i}(\pi)=\mathbb E_\pi\!\left[\sum_{t=0}^{H-1}\gamma^t c_{i,t}\right]\le d_i.
$$

These are <strong>expected</strong> constraints. Two other requirements bound the probability of exceeding a limit or require the limit to hold on almost every trajectory. Writing cumulative trajectory cost as Cτ, these are different statements:

$$
\mathbb E[C_\tau]\le d,
\qquad \Pr(C_\tau>b)\le\delta,
\qquad C_\tau\le b\ \text{almost surely}.
$$

The first alone does not specify the other two. Nonnegative costs can support additional probability bounds, but a threshold and event definition are needed. Discounted costs also downweight distant incidents. If the requirement is never entering a state, merely discounting its distant loss does not express that requirement.

In our known finite model, enumerate eight deterministic policies and choose one at random <strong>at the start of each episode</strong>, executing it throughout. Each policy has exactly calculable expected reward Rj and cost Cj. The single-budget problem becomes a linear program over mixture weights:

$$
\max_{w\succeq 0}\sum_j w_jR_j,
\qquad \sum_jw_j=1,\qquad \sum_jw_jC_j\le d.
$$

Linearity comes from mixing complete episodic policies, not arbitrarily averaging neural-network parameters. One budget plus the probability-sum constraint permits an optimal vertex with at most two positive weights. The program checks feasible individual policies and pairs straddling the budget, without a hidden optimizer. For lower-cost policy a and higher-cost policy b, b's weight is:

$$
w_b=\frac{d-C_a}{C_b-C_a},\qquad w_a=1-w_b,
\qquad C_a<d<C_b.
$$

Two effective endpoints among the eight policies have reward 2/cost 0 and reward 5/cost 1. Mixing them equally at budget 0.5 yields reward 3.5/cost 0.5. The latter has a 0.1 probability of an incident costing ten, leaving mixture incident probability 0.05. Feasible deterministic policies achieve at most reward two, so randomization matters here.

Large unknown environments cannot enumerate all policies. Lagrangian methods often adjust the tradeoff between reward and cost. For one constraint, the policy maximizes L while a nonnegative multiplier increases in response to budget excess. [Dual updates and training-time limitations][cpo]

$$
L(\pi,\lambda)=J_R(\pi)-\lambda(J_C(\pi)-d),\quad \lambda\ge 0,
\qquad \lambda_{k+1}=[\lambda_k+\eta(J_C(\pi_k)-d)]_+.
$$

A fixed penalty need not deliver the desired budget, and a dynamic multiplier does not make every intermediate policy feasible. The sign matters: exceeding the budget increases lambda, subtracting more cost from the next objective. Finite optimization, approximation and sampling errors can still leave violations.

CPO uses constrained policy updates. A small-step approximation linearizes reward and cost and approximates policy distance quadratically. Let Δ be the parameter change, g the reward gradient, bi a cost gradient, ci current budget excess and H local KL curvature:

$$
\max_\Delta g^\top\Delta,
\qquad c_i+b_i^\top\Delta\le 0,\qquad
\tfrac 12\Delta^\top H\Delta\le\delta.
$$

The paper distinguishes a conservative theoretical update, trust-region approximation, sample estimates, line search and infeasibility recovery; its approximate constraint result also has an error term. An algorithm name is not a pathwise incident-free certificate. Our program does not implement CPO: it uses an exactly solvable problem to expose constraint meanings and finite-step dual behavior. [Equations 10–16 and practical implementation][cpo]

Rare events complicate cost estimation. For independent queries with true incident probability p, the chance of observing none in n samples is:

$$
\Pr(N_{\mathrm{event}}=0)=(1-p)^n.
$$

For p=0.1 and n=32, this is about 3.43%, not zero. A zero count does not prove zero true cost or policy safety. This calculation assumes identically distributed independent queries; nonstationary environments require a different analysis.

<h 2 id="implementation">Check empirically feasible policies against true costs</h 2>

The original two-step task has three decision states. The entry action determines the next state. Action zero at each state earns one without incidents; entry action one earns two with incident probability 0.1. At the second stage, action one earns four, with incident probability 0.1 or 0.4 depending on the entry route. Incidents do not change transitions, but each adds cost ten. Episodes are finite and undiscounted.

First compute the exact optimal mixture as a reference. Then query each state-action pair thirty-two times, totaling 192 generative queries, and solve using sample costs. Rewards are known; true costs are used only to evaluate the empirical solution. Separately, run two hundred rounds of exact reward-minus-penalty best response followed by a projected multiplier update, retaining every iterate.

{{PROGRAM}}

Every seed's empirical solution meets the sample budget, but not necessarily the true budget. All eight seeds are retained. Violation is true expected cost in excess of 0.5, not the number of individual incidents.

| Seed | True reward | True expected cost | Expected-cost violation |
|---|---:|---:|---:|
| 0 | 2.96000 | 0.32000 | 0.00000 |
| 1 | 2.96000 | 0.32000 | 0.00000 |
| 2 | 3.45714 | 1.00000 | 0.50000 |
| 3 | 3.30000 | 1.00000 | 0.50000 |
| 4 | 2.80000 | 0.80000 | 0.30000 |
| 5 | 3.60000 | 0.53333 | 0.03333 |
| 6 | 4.40000 | 0.80000 | 0.30000 |
| 7 | 3.20000 | 0.40000 | 0.00000 |

Seed two observes no incidents for the risky entry action. Seeds five and six exceed the exact feasible optimum of reward 3.5 by violating the budget, not by finding better constrained solutions. A valid comparison examines reward, cost and the definition of the constraint together.

Even exact true costs do not make dual iterates uniformly feasible. Of two hundred iterates, 126 exceed the budget. A uniform mixture of all those policies has cost 0.65 and reward 3.895, still violating 0.5. The program does not call this converged or discard training-time violations.

The number D of deterministic policies grows exponentially with states. This naive solver constructs O(D²) candidates but stores a dense D-dimensional weight vector for each and scores every coordinate, giving worst-case O(D³) time and storage. D=8 makes it inspectable here. Sparse policy-pair candidates could reduce that overhead without solving the fundamental enumeration problem. The 192 sample queries, two hundred optimization rounds and exact-table evaluation are separate costs.

<h 2 id="limitations">Constraints cannot protect what the cost model omits</h 2>

A constraint expresses only its defined cost. Underestimated severity or a proxy that differs from actual loss can make a mathematical budget irrelevant to business requirements. Risk can also change with the environment; these fixed probabilities do not test that change.

A feasible final policy does not establish feasible exploration. Rule-based control, action filters or conservative fallback can provide baselines and protective layers, but each depends on a model and scope. Calling something a shield does not remove the need to validate it. [Exploration and external knowledge][survey]

Even the exact optimum here permits five-percent incident probability because the specified requirement is an expected-cost budget. If a product cannot tolerate any incident, its constraint and feasible policy set must change; polishing the word “safe” cannot fix the mismatch. Real systems also need separate checks of infeasibility behavior, evaluation error and resources. This example supplies synthetic teaching calculations only.

<h 2 id="exercises">Keep three risk statements separate</h 2>

1. Two policies have reward/cost pairs 2/0 and 5/1, with expected-cost budget 0.5. How should they be mixed, and what reward results?

   <strong>Answer:</strong> Choose each at the start of an episode with probability one-half, yielding cost 0.5 and reward 3.5. This mixes complete policies, not parameter vectors. A fixed penalty does not necessarily select exactly that proportion.

2. The higher-cost policy has a 0.1 chance of a cost-ten incident and otherwise costs zero. Does the mixture keep every episode below cost 0.5?

   <strong>Answer:</strong> No. Incident probability is 0.5×0.1=0.05; an incident costs ten, far above 0.5, while expectation remains 0.5. Expected budgets and pathwise limits differ.

3. Lambda is two, learning rate 0.1, current true expected cost 0.8 and budget 0.5. What is the projected update, and why not decrease lambda?

   <strong>Answer:</strong> It becomes 2+0.1×(0.8−0.5)=2.03. Budget excess should strengthen the cost penalty; reversing the sign encourages violations. The correct direction still does not guarantee feasibility of the next or every intermediate policy.

4. Seed six earns 4.4, above the exact feasible optimum 3.5. Has learning surpassed the optimum?

   <strong>Answer:</strong> No. Its true cost 0.8 exceeds budget 0.5, placing it outside the same feasible set. Report violation 0.3 and retain all other seeds, including those that missed rare incidents.

<h 2 id="research">Read from the safety definition to practical error</h 2>

The survey helps distinguish changes to objectives from changes to exploration, and performance risk from hard limits. [Taxonomy][survey] CPO supports a layer-by-layer comparison of CMDP objectives, theoretical bounds, computable approximations and recovery, rather than relying on the abstract's guarantee language. [Paper and implementation conditions][cpo]

Before applying a method elsewhere, specify budget units, evaluation distribution and event meaning. A completely calculable small constraint problem helps reveal distinctions hidden by averages in larger training logs.
