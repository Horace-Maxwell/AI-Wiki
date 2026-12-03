# behavior-cloning — research fact sheet (batch 016)

Catalogue: `behavior-cloning|行为克隆|Behavior cloning` (robotics volume, `src/data/catalogue.txt` line 800).
Researched 2026-12-03 by a Claude research subagent. Fact cutoff 2026-09-04. Sources are 1988–2018; nothing time-sensitive. These sources say nothing about diffusion policies, action chunking or large robot datasets — leave those to `diffusion-policy`, `robot-datasets`, `vision-language-action` (this batch, inline code).

## Scope

**This article answers:** what behavior cloning (BC) is (supervised learning of a policy from expert state–action pairs); the BC recipe and its design choices (policy representation, surrogate loss, model-free vs model-based); ALVINN as the classic example; why BC is not ordinary supervised learning (the learner's actions change its own input distribution — covariate shift); the Ross–Bagnell analysis: the exact T²ε bound, its assumptions and its tightness; why "zero training error" can still drive off the road; the role of demonstration coverage (recovery examples); multimodal demonstrations and the conditional-mean problem of squared loss; and when BC is a good first choice.

**Belongs to neighbours (link, do not re-teach):**
- [imitation-learning](/en/wiki/imitation-learning/) (published) — the umbrella topic; it already presents BC vs DAgger on a two-lane tabular task with the T²ε and uTε bounds and the six-equation set. This article must go deeper on BC itself (recipe, losses, ALVINN, coverage, multimodality, the bound's assumptions and tightness) and must not repeat that article's lane example or its DAgger material.
- `dagger` (this batch, being written in parallel — inline code) — interactive data collection, the uTε bound, no-regret analysis. Here: one paragraph saying interactive methods exist (Ross & Bagnell's forward training and SMILe, Ross et al.'s DAgger) and a pointer.
- [inverse-rl](/en/wiki/inverse-rl/) (published) — learning a reward instead of a policy; one sentence.
- [supervised-learning](/en/wiki/supervised-learning/), [linear-regression](/en/wiki/linear-regression/), [overfitting](/en/wiki/overfitting/), [generalization](/en/wiki/generalization/), [gaussian-mixtures](/en/wiki/gaussian-mixtures/) (published) — reused, not re-taught. Gaussian mixtures are one fix for multimodality; one sentence.
- [offline-rl](/en/wiki/offline-rl/) (published) — related: learning from fixed logs with rewards.
- `teleoperation`, `robot-datasets`, `diffusion-policy`, `vision-language-action`, `sim-to-real` (this batch, not yet written) — one-line pointers. ALVINN was trained on simulated images, a link to `sim-to-real`.

## Kind and level

- kind: `concept`
- level: `intermediate`

## Sources actually read

| id | what |
|---|---|
| `pomerleau-alvinn-1988-scoped-016` | D. A. Pomerleau, "ALVINN: An Autonomous Land Vehicle in a Neural Network", Advances in Neural Information Processing Systems 1 (NIPS 1988), pp. 305–313. Read in full (NeurIPS proceedings PDF; abstract page checked for the volume). |
| `ross-bagnell-efficient-reductions-2010-scoped-016` | S. Ross, J. A. Bagnell, "Efficient Reductions for Imitation Learning", AISTATS 2010, JMLR W&CP 9: 661–668. Read pp. 661–665 (abstract, §1, §2 notation, §2.1 Theorem 2.1 and tightness remark, §3 forward training with Theorem 3.1 and the u_i/k discussion, start of §4 SMILe). Not read: rest of §4, experiments, supplementary material (which contains the proof of Theorem 2.1 and the tight example — we did not see either). Note: pdftotext drops the ε glyph; formulas were read with that in mind (checked with UTF-8 extraction where the glyph appears as a control character). |
| `ross-dagger-aistats2011-scoped-015h` (existing ID, reused) | S. Ross, G. J. Gordon, J. A. Bagnell, AISTATS 2011, JMLR W&CP 15: 627–635, official PDF. For this topic used p. 627 (abstract, §1 "as many as T²ε mistakes") and p. 628 (§2 notation, surrogate loss ℓ, Theorem 2.1 restated, footnote 1 on Kääriäinen) and p. 629 (Ross & Bagnell's example J = (1 − Tε)J(π*) + T²ε). Full reading for `dagger`: pp. 627–632. |
| `osa-algorithmic-imitation-2018-scoped-016` | T. Osa, J. Pajarinen, G. Neumann, J. A. Bagnell, P. Abbeel, J. Peters, "An Algorithmic Perspective on Imitation Learning", Foundations and Trends in Robotics 7(1–2): 1–179 (2018); read as arXiv:1811.06711v1, printed page numbers (PDF = printed + 7). Read: §1.3 and start of §1.4 (pp. 10–11), Chapter 3 opening and §3.1 (p. 46), Algorithm 1 and §3.2–§3.2.1.2 start (pp. 48–50), end of §3.3 and §3.4–§3.4.3.3 incl. DaD (pp. 54–65). Not read: p. 47 figure, pp. 51–53, Chapters 2, 4, 5. |
| `zhao-sim2real-survey-2020-scoped-016` | Used only for the one-line definition of BC vs IRL in §II-F (p. 3). Full reading recorded in `sim-to-real`. |

Not read: Widrow & Smith 1964; Chambers & Michie 1969; Kääriäinen 2006; Bagnell 2015; Pomerleau's later reports or thesis; Silver et al. 2016 (AlphaGo) — the AlphaGo numbers below are Osa's summary.

## Key claims

Abbreviations: AL = Pomerleau 1988; R10 = Ross & Bagnell 2010; R11 = Ross, Gordon & Bagnell 2011; OS = Osa et al. 2018; Z = Zhao et al.

**Definition and recipe**
1. Behavioral cloning learns a direct mapping from states or contexts to actions or trajectories, without recovering a reward function; inverse reinforcement learning instead estimates the reward that explains the demonstrations. [OS ch. 3 opening p. 46; Z §II-F p. 3]
2. The BC recipe: collect expert demonstrations D, choose a policy representation π_θ, choose an objective L measuring similarity to the demonstrations, optimise L over θ on D. [OS Algorithm 1 and text p. 48]
3. The two central design choices are the surrogate loss (how to measure the difference between demonstrated and produced behaviour) and the regression method (expressive enough but trainable). [OS §3.2 pp. 48–49]
4. The quadratic (ℓ2) loss is the most common choice; minimising it is equivalent to maximising the expected log-likelihood under a Gaussian noise model y = f_θ(x) + ε. Absolute (ℓ1) and weighted quadratic (e.g. Mahalanobis) losses are alternatives. [OS §3.2.1.1–3.2.1.2 pp. 49–50, eqs. (3.3)–(3.12)]
5. Model-free BC learns the policy directly, usually without iterative learning, but is hard to apply to underactuated systems; model-based BC learns or uses a dynamics model, which can handle underactuation but model learning is often hard and iterative. [OS §3.3 end p. 54; Table 3.2 p. 55]
6. Early supervised imitation in action-state space includes Widrow & Smith (1964), Chambers & Michie (1969) and Pomerleau's ALVINN. [OS §3.4.1 p. 55] (Secondary for the first two.)
7. Osa et al. list differences between imitation and ordinary supervised learning: structural properties of the solution (constraints such as joint limits, smoothness, stability, coherent multi-step plans); the interaction between the learner's decisions and its own input distribution; and the high cost of examples — resetting a physical system to retry is costly or infeasible, and expert and learner bodies may differ. [OS §1.3 p. 10]
8. When training (expert demonstrations) and test (learner reproductions) distributions differ, machine learning calls it covariate shift or domain adaptation; demonstrations cannot cover all situations, so the learner meets states the expert never visited. [OS §1.3 p. 11]

**ALVINN (the classic case)**
9. ALVINN is a three-layer back-propagation network for road following. Inputs: a 30 × 32 video "retina" (blue colour band, chosen for road/non-road contrast), an 8 × 32 laser range-finder retina, and one road-intensity feedback unit — 1217 inputs — fully connected to 29 hidden units and 46 output units. [AL pp. 305–306, Fig. 1]
10. 45 outputs encode turn curvature (centre unit = straight ahead); the training target is a "hill" of activation centred on the curvature that would bring the vehicle to the road centre 7 m ahead (nine units 0.10, 0.32, 0.61, 0.89, 1.00, 0.89, 0.61, 0.32, 0.10); at test time the most active unit gives the steering. [AL pp. 306–307]
11. ALVINN was trained on 1200 simulated road snapshots from an artificial road generator (varied orientations, positions, lighting, noise); after 40 epochs it chose a curvature within two units of correct about 90% of the time on novel simulated images, and it drove the NAVLAB at 1/2 m/s along a 400 m wooded path in sunny fall conditions. [AL pp. 307–309]
12. Pomerleau already noted that training "on the fly" on real images needs enough variability, and that the network must be shown not only accurate driving but also how to recover — return to the road centre — once a mistake has been made. [AL p. 311] (Osa et al. quote this passage, OS pp. 55–56.)
13. At road forks ALVINN could output two widely different directions, producing oscillating steering — an early instance of the multimodal-action problem. [AL p. 312]

**Compounding error: the Ross–Bagnell analysis**
14. Imitation learning is usually treated as supervised learning assuming i.i.d. train and test inputs, but the learned policy influences the states it will be tested on; this produces compounding errors and a bound that grows quadratically in the horizon. [R10 abstract p. 661]
15. Setting: deterministic expert π*; horizon T; immediate cost C(s, a) ∈ [0, 1]; 0-1 imitation loss e(s, a) = I(a ≠ π*(s)); d_π^i = state distribution at step i under π; d_π = (1/T) Σ_i d_π^i; T-step cost J(π) = T·E_{s∼d_π}[C_π(s)]. [R10 §2 p. 662; R11 §2 p. 628]
16. BC (the "traditional approach") minimises the 0-1 loss under the expert's state distribution: π̂ = argmin_{π∈Π} E_{s∼d_{π*}}[e_π(s)]. [R10 §2.1 p. 662; R11 eq. (2) p. 628]
17. Theorem 2.1 (Ross & Bagnell 2010): if E_{s∼d_{π*}}[e_{π̂}(s)] ≤ ε, then J(π̂) ≤ J(π*) + T²ε. Ross et al. 2011 restate it for any surrogate loss ℓ that upper-bounds the 0-1 loss and any task cost C bounded in [0, 1]. [R10 Theorem 2.1 p. 662; R11 Theorem 2.1 p. 628]
18. Intuition given by the authors: once π̂ makes a mistake it can reach states the expert never visited and, in the worst case, pay the maximal cost 1 on every remaining step. [R10 p. 662]
19. The bound is tight: one can construct a system, cost and policy with ε 0-1 loss on d_{π*} whose expected T-step cost is (1 − Tε)J(π*) + T²ε. [R10 p. 662; R11 p. 629] Kääriäinen (2006) gave a sequence-prediction example whose expected mistakes are bounded by T²ε and grow as Θ(T²) for small ε. [R11 footnote 1 p. 628]
20. In ordinary supervised learning with i.i.d. test inputs, the expected number of mistakes over T predictions is about Tε — linear; BC loses this because test inputs depend on earlier predictions. [R10 §1 p. 661; R11 §1 p. 627: a classifier with error ε under the expert's distribution "can make as many as T²ε mistakes"]
21. Even in favourable systems where changing one action raises the expert's cost-to-go by at most a constant k (where interactive methods get J ≤ J(π*) + kTε̄), Ross & Bagnell state the traditional approach can still have quadratic regret. [R10 §3 pp. 663–664]
22. Remedies that let the learner influence where expert labels are collected — Ross & Bagnell's forward training and SMILe, and Ross et al.'s DAgger — give bounds linear or near-linear in T on some problem classes; they need an expert who can be queried during training (e.g. a teleoperated robot). [R10 §1 p. 662; R11 §2.2–2.3 p. 629] → `dagger`.
23. Osa et al. describe the same phenomenon as "small errors cascade" and note that collecting demonstrations in all situations is infeasible, so corrections must focus on the relevant states. [OS §3.4.3 pp. 59–60]

**BC in practice**
24. BC is often a first stage: Osa et al. summarise AlphaGo's policy network as initialised by supervised imitation on 30 million positions from the KGS Go server and then improved by self-play reinforcement learning. [OS §3.4.2.1 p. 57] (Osa's summary; we did not read Silver et al.)
25. When the state space is too large to cover (Go has more than 10^170 board configurations, per Osa), supervised imitation must rely on generalisation. [OS p. 57, Fig. 3.2 caption]

## Equations (identical in both languages)

BC as supervised learning under the expert's state distribution (ℓ = surrogate loss):
$$\hat\pi=\arg\min_{\pi\in\Pi}\ \mathbb{E}_{s\sim d_{\pi^*}}\big[\ell(s,\pi)\big]$$

State distribution and T-step cost:
$$d_\pi=\frac1T\sum_{t=1}^{T}d_\pi^{t},\qquad J(\pi)=\sum_{t=1}^{T}\mathbb{E}_{s\sim d_\pi^{t}}\big[C_\pi(s)\big]=T\,\mathbb{E}_{s\sim d_\pi}\big[C_\pi(s)\big]$$

The Ross–Bagnell bound (C ∈ [0, 1], deterministic expert, ε = 0-1 error of π̂ under d_{π*}) and its tight example:
$$\mathbb{E}_{s\sim d_{\pi^*}}\big[\mathbf 1\{\hat\pi(s)\neq\pi^*(s)\}\big]\le\epsilon\ \Longrightarrow\ J(\hat\pi)\le J(\pi^*)+T^2\epsilon,\qquad J_{\text{tight}}=(1-T\epsilon)\,J(\pi^*)+T^2\epsilon$$

Squared loss and the Gaussian likelihood (OS eqs. 3.7–3.9), and the conditional-mean consequence (standard result, not from the sources):
$$\arg\max_\theta\ \mathbb{E}\big[\log p(y\mid x,\theta)\big]=\arg\min_\theta\ \mathbb{E}\big[(y-f_\theta(x))^2\big],\qquad \arg\min_{c}\ \mathbb{E}\big[(a-c)^2\mid s\big]=\mathbb{E}[a\mid s]$$

Writer's sketch of why T² appears (our paraphrase of the authors' intuition, label it as such): the chance that π̂ has already deviated by step t is at most the sum of its per-step error rates up to t, at most Tε; a deviation can cost up to 1 on every later step; summing up to T steps gives at most T·Tε.

## Worked example (`example.py`, output in `example.stdout.txt`)

Original synthetic toy, numpy only, deterministic, ~1.2 s; identical output under numpy 1.26.4 and 2.5.5. Lane keeping with state (y, v): lateral offset y (m) and lateral velocity v (m/step); y_{t+1} = y_t + v_t, v_{t+1} = v_t + u_t + w_t, w ~ N(0, 0.02²). Five steering actions u ∈ {−0.1, −0.05, 0, 0.05, 0.1}. |y| > 1 is a crash: absorbing, cost 1 on that step and every later one, so the per-step cost is in [0, 1] as Theorem 2.1 requires. The state is cut into 20 × 20 cells (0.1 m in y, 0.05 in v). The expert picks the action closest to −(0.3y_c + 0.8v_c) at the cell centre (deterministic, constant per cell). The learner is a lookup table over cells fitted by majority vote; unseen cells default to "straight" (u = 0) — a learner with no information about states it never saw. Starts: y₀ ~ N(0, 0.1²), v₀ = 0. This is the same environment used by the `dagger` example.

1. **BC from 5 expert episodes × 100 steps:** 500 labels, 14 of 400 cells seen, training error 0.0000.
2. **Cost versus horizon** (2000 test episodes per row; J = expected crash-steps; ε_E = BC's 0-1 error on fresh expert rollouts of length T; ε_own = BC's error on the states it visits itself):

| T | J(expert) | J(BC) | J(BC)/T | ε_E | J* + T²ε_E | ε_own(BC) |
|---|---|---|---|---|---|---|
| 25 | 0.000 | 0.526 | 0.0211 | 0.0130 | 8.15 | 0.0696 |
| 50 | 0.000 | 2.745 | 0.0549 | 0.0082 | 20.43 | 0.0578 |
| 100 | 0.000 | 9.209 | 0.0921 | 0.0054 | 54.30 | 0.0419 |
| 200 | 0.000 | 32.706 | 0.1635 | 0.0046 | 182.70 | 0.0353 |
| 400 | 0.000 | 102.710 | 0.2568 | 0.0039 | 621.40 | 0.0297 |

Readings: (i) zero training error, yet BC crashes; the expert never crashes in these runs; (ii) J(BC)/T rises with T — cost grows faster than linearly in the horizon, the compounding the theory describes; (iii) the bound J* + T²ε_E holds in every row but is loose (e.g. 54.30 vs 9.209 at T = 100) — it is a worst-case guarantee; (iv) BC's error on its own states (ε_own) is 5–8 times its error on the expert's states (ε_E) — the distribution shift made visible. ε_E falls with T because long expert runs spend more time near the lane centre, where the table is right.
3. **Coverage, same budget:** 5 expert episodes started across the lane (y₀ ~ U(−0.8, 0.8), v₀ ~ U(−0.2, 0.2)), still 500 labels: 35 cells seen (vs 14). J at T = 100: 6.550 vs 9.209; at T = 400: 84.672 vs 102.710. Recovery data help (ALVINN's point, AL p. 311) but do not remove the problem.
4. **Bimodal demonstrations:** 50 labels +1 (pass left) and 50 labels −1 (pass right) at the same observation; the least-squares constant prediction is 0.00 — straight at the obstacle.

Writer: say plainly this is a synthetic table learner on a toy, not a neural network or a vehicle; the numbers illustrate the mechanism and the bound, not real driving performance.

## Exercises (with worked answers)

1. **Understanding.** In the example BC has training error 0.0000 and still averages 9.209 crash-steps per 100-step episode. Explain without equations.
   *Answer:* Training error is measured on the states in the demonstrations. Five expert runs visit only 14 of 400 cells, the ones near the lane centre. Noise sometimes pushes the learner into a cell it never saw; there it goes straight, its velocity persists, and it drifts further into unseen cells until it crashes. The expert, starting from the same perturbed state, would have corrected. Supervised accuracy on the expert's states (ε_E = 0.0054 at T = 100) says little about accuracy on the learner's own states (ε_own = 0.0419).

2. **Hand calculation.** (a) Using the example's T = 100 row, compute the Ross–Bagnell bound and compare with the measured J. (b) If ε stayed fixed at 0.0054, what would the bound be at T = 200? (c) Demonstrations at one observation are 60% +1 and 40% −1. What does a squared-loss constant predictor output?
   *Answer:* (a) J* + T²ε = 0 + 100² × 0.0054 = 54.0 (the program prints 54.30 using the unrounded ε 0.00543); measured J = 9.209 ≤ 54.3. (b) 200² × 0.0054 = 216 — four times larger for twice the horizon. (c) The conditional mean, 0.6 × 1 + 0.4 × (−1) = 0.2: a weak steer that neither demonstrator chose.

3. **Boundary / counterexample.** A colleague says: "The bound says cost grows as T², so doubling the horizon always quadruples BC's cost." Use the table to correct this.
   *Answer:* The bound is an upper bound, tight only for a worst-case construction (R10 p. 662). Measured J goes 9.209 → 32.706 (×3.55) from T = 100 to 200 and 32.706 → 102.710 (×3.14) from 200 to 400; the ratio falls as more episodes crash and saturate (a crashed episode can pay at most 1 per step, so J can never exceed T). Also ε_E itself changes with T. What the bound guarantees is that the cost cannot exceed J* + T²ε; what it shows is that, unlike i.i.d. supervised learning, nothing better than quadratic can be promised for BC in general.

4. **Transfer / method choice.** Choose BC, BC with more diverse demonstrations, DAgger, or inverse RL / RL, and justify: (a) a simulated expert (a planner) that can label any state cheaply; (b) a fixed log of human driving, no further access to the driver; (c) a task where two equally good strategies exist (pass left/right); (d) a task where the demonstrator's rewards are known and a simulator is available for trial and error.
   *Answer:* (a) DAgger: the expert can label the learner's own states, which attacks the distribution shift directly (R11; → `dagger`). (b) BC is what is possible; widen coverage if you can (perturbed starts help: 9.209 → 6.550 in the example) and evaluate closed-loop, not just on held-out logs; offline RL is an option if rewards exist (→ [offline-rl]). (c) BC with a multimodal policy class (e.g. a mixture or a discretised action distribution) rather than squared-loss regression, which averages to 0.00 in the example; ALVINN oscillated at forks (AL p. 312). (d) Inverse RL or RL, possibly initialised by BC (OS p. 57 on AlphaGo).

## Chinese terminology

| English | Chinese | note |
|---|---|---|
| behavior cloning (BC) | 行为克隆（BC） | catalogue |
| imitation learning | 模仿学习 | |
| demonstration, expert demonstration | 示范，专家示范 | as in imitation-learning |
| expert policy | 专家策略 | as in inverse-rl |
| state distribution | 状态分布 | |
| distribution shift, covariate shift | 分布偏移，协变量偏移 | 协变量偏移 as in batch-normalization |
| compounding errors | 误差累积（复合误差） | 误差累积 as in imitation-learning |
| horizon (task length T) | 任务长度（时域）T | imitation-learning uses 任务长度 |
| 0-1 loss, surrogate loss | 0-1 损失，代理损失 | |
| quadratic (ℓ2) loss, absolute (ℓ1) loss | 平方（ℓ2）损失，绝对值（ℓ1）损失 | |
| conditional mean | 条件均值 | |
| multimodal actions | 多峰动作 | as in imitation-learning |
| recovery behaviour | 恢复行为 | |
| coverage (of demonstrations) | （示范的）覆盖范围 | |
| i.i.d. | 独立同分布 | |
| model-free / model-based BC | 无模型 / 基于模型的行为克隆 | |
| underactuated | 欠驱动 | |
| lookup table | 查找表 | |
| inverse reinforcement learning | 逆强化学习 | as in inverse-rl |
| tight bound | 紧的界 | |

## Pitfalls for the writer

- State the T²ε bound with its conditions: costs in [0, 1], ε is the 0-1 (or an upper-bounding surrogate) error **under the expert's state distribution averaged over T steps**, deterministic expert. It is a worst-case upper bound, tight for a constructed example — not a prediction that every BC policy's cost grows as T².
- The tight example and the proof of Theorem 2.1 are in Ross & Bagnell's supplementary material, which we did not read; cite the main-text statements only.
- Do not attribute the "when driving for itself, the network may occasionally stray..." quotation (quoted in Ross & Bagnell 2010 p. 661) to the NIPS ALVINN paper — it is not in it; Ross & Bagnell cite "Pomerleau 1989", possibly another report. The NIPS paper's related statement is the recovery passage on p. 311.
- ALVINN in the NIPS paper was trained on *simulated* road images, not on recordings of a human driver; Osa et al. (p. 55) describe ALVINN as trained on collected camera–steering pairs and say it "drives off the road quickly" — that is Osa's description, citing Pomerleau [1988]; do not present it as the NIPS paper's result. Safer: "the NIPS 1988 paper reports training on simulated roads and anticipates the need for recovery examples".
- ALVINN's numbers (1217 inputs, 29 hidden, 46 outputs, 1200 snapshots, 40 epochs, ~90% within two units, 1/2 m/s, 400 m) are from the paper; "3002 units" in some text extractions is an OCR error for 30 × 32 = 960.
- The AlphaGo numbers are Osa's summary (secondary).
- The example's expert and learner are deliberately simple (table, default "straight" in unseen cells); a neural network would generalise differently. Do not claim the example measures how often real BC systems crash.
- Don't copy the imitation-learning article's two-lane example or its exercises; this article's example is the (y, v) lane task.
- Keep "ε_own" (error on the learner's own states) distinct from ε_E (error on the expert's states); Theorem 2.1 uses ε_E.
