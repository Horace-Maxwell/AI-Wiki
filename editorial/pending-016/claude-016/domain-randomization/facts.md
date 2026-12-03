# domain-randomization — research fact sheet (batch 016)

Catalogue: `domain-randomization|领域随机化|Domain randomization` (robotics volume, `src/data/catalogue.txt` line 799).
Researched 2026-12-03 by a Claude research subagent. Fact cutoff 2026-09-04. Sources are 2017–2021; nothing time-sensitive. Do not describe the field after 2021 from these sources.

## Scope

**This article answers:** what domain randomization (DR) is — training on a distribution of simulators instead of one; visual randomization (textures, lighting, camera, distractors, noise) vs dynamics randomization (masses, friction, damping, gains, latency, sensor noise); how the objective changes; how to choose what to randomize and how wide (ablation evidence, the cost of too-wide ranges, the role of policy memory); automatic domain randomization (ADR) as a curriculum that widens the ranges from performance thresholds, and its entropy measure; and what DR does not guarantee.

**Belongs to neighbours (link, do not re-teach):**
- `sim-to-real` (this batch, not yet written — inline code) — the reality gap, system identification, domain adaptation, landmark results overview. Here: two sentences of context and a pointer.
- [domain-adaptation](/en/wiki/domain-adaptation/) (published) — methods that use target data; DR is the "no target data" alternative.
- [visual-data-augmentation](/en/wiki/visual-data-augmentation/) (published) — image augmentation in vision; DR differs in that it varies the scene generator (geometry, lights, camera, physics), not only the pixels of existing images. One sentence + link.
- [curriculum-learning](/en/wiki/curriculum-learning/) (published) — ADR is a curriculum; do not re-teach curricula.
- [lstm](/en/wiki/lstm/) (published) — Peng et al.'s memory policy.
- [vision-robustness](/en/wiki/vision-robustness/), [generalization](/en/wiki/generalization/) (published) — related.
- [robotics-overview](/en/wiki/robotics-overview/), [reinforcement-learning](/en/wiki/reinforcement-learning/) (published) — background.
- `robot-safety`, `embodied-evaluation` (this batch, not yet written) — one-line pointers.

## Kind and level

- kind: `engineering`
- level: `intermediate`

## Sources actually read

Same files and reading as in `sim-to-real` for Tobin, Peng, OpenAI and Zhao (see that fact sheet for full locators); summarised:

| id | what |
|---|---|
| `tobin-domain-randomization-2017-scoped-016` | Tobin et al., arXiv:1703.06907v1, pp. 1–6 read in full (method §III-A/B, experiments §IV, Tables I–II, Figs 4–5, footnotes). References not read. |
| `peng-dynamics-randomization-2018-scoped-016` | Peng et al., arXiv:1710.06537v3, pp. 1–7 read in full (§II-B, §IV-C–F, §V incl. Tables I–III). References not read. |
| `openai-rubiks-adr-2019-scoped-016` | OpenAI 2019, arXiv:1910.07113v1, PDF pp. 1–4, 10–12 (§5 ADR incl. Algorithms 1–2), 20–21 (§8.1.2 Table 3, §8.2 Fig. 16), 22 (end of §8.3), 23 (§8.4.1 Table 6). §5.4 (the list of randomizations) NOT read. |
| `zhao-sim2real-survey-2020-scoped-016` | Zhao et al., arXiv:2009.13303v2, pp. 1–7 read; used here: §III-C (p. 3 end, p. 5), §IV-A (p. 6), §V (p. 6), Fig. 1 caption (p. 1). Table I not used. |

Not read: Sadeghi & Levine 2017 (CAD2RL), Mordatch et al. 2015, Antonova et al. 2017, Rajeswaran et al. (EPOpt), OpenAI 2018 in-hand block paper, Matas et al. 2018, Muratore et al. (Bayesian DR) — known only via citing papers.

## Key claims

Abbreviations: TO = Tobin; PE = Peng; OA = OpenAI 2019; Z = Zhao.

**Definition and objective**
1. Domain randomization trains a model on many randomized variants of the simulator rather than one carefully matched simulator; the hypothesis is that with enough variability in simulation, the model generalises to the real world without additional training — the real world looks like one more variation. [TO abstract p. 1; §I p. 1]
2. In Peng et al.'s words, DR models the discrepancies between source and target domains as variability in the source domain. [PE §II-B p. 2]
3. Zhao et al. divide DR into visual randomization (textures, lighting, camera positions, for perception tasks) and dynamics randomization (physical parameters, for control policies). [Z §III-C p. 5; Fig. 1 caption p. 1]
4. Dynamics randomization objective: introduce parameters μ of the simulator p̂(s′|s,a,μ) and maximise the expected return averaged over a distribution ρ_μ, so the policy must work across many dynamics models. [PE §IV p. 3]

**Visual randomization: Tobin et al. 2017**
5. Tobin et al. randomize for every training sample: number and shape of distractor objects; position and texture of all objects; textures of table, floor, skybox and robot; camera position, orientation and field of view; number of lights; light position, orientation and specular characteristics; type and amount of image noise. [TO §III-A p. 3]
6. Textures are a random RGB value, a gradient between two random colours, or a checker pattern; the detector never sees the target's colour, only its size and shape; rendering uses MuJoCo's non-photorealistic renderer. [TO §III-A p. 3]
7. The camera is placed randomly within a 10 × 5 × 10 cm box around a hand-placed viewpoint, its viewing angle offset by up to 0.1 rad and its field of view scaled by up to 5%; 0–10 distractors are placed on the table. [TO §III-A p. 4]
8. Earlier work by Sadeghi and Levine used about 200 mostly realistic materials; Tobin et al. use only non-realistic, procedurally generated textures, allowing hundreds of thousands of unique texturizations. [TO §II-C p. 3]
9. Result: real-world localisation error about 1.5 cm on average over eight geometric objects (480 real test images), while error on simulated data was 0.3–0.5 cm. [TO §IV-B pp. 4–5, Table I]
10. Ablation (Table II, 20,000 training examples each; errors in cm for object only / with distractors / with occlusions): full method 1.3 / 1.8 / 2.4; no distractors in training 1.5 / 7.2 / 7.4; no camera randomization 2.0 / 2.4 / 2.9; no noise 1.4 / 1.9 / 2.4. Distractors in training are critical for robustness to real distractors; image noise had negligible effect on accuracy (though it helped convergence). [TO §IV-C pp. 5–6, Table II]
11. With 10,000 training examples, performance degraded significantly with fewer than 1,000 unique textures; with pre-trained weights, roughly 5,000 samples already gave relatively accurate real detection, improving up to about 50,000; with enough data, random initialisation transferred nearly as well as ImageNet pre-training. [TO §IV-C p. 5, Figs 4–5]

**Dynamics randomization: Peng et al. 2018**
12. Peng et al. randomize 95 parameters: mass of each link, damping of each joint, puck mass, friction and damping, table height, position-controller gains, the time step between actions (a simple model of latency), and observation noise. [PE §IV-C p. 4]
13. Ranges (Table I): link mass 0.25–4 × default; joint damping 0.2–20 × default; puck mass 0.1–0.4 kg; puck friction 0.1–5; puck damping 0.01–0.2 N·s/m; table height 0.73–0.77 m; controller gains 0.5–2 × default; action-timestep rate λ 125–1000 s⁻¹. Mass, damping, friction and gains are sampled logarithmically, the others uniformly. [PE §V p. 5, Table I]
14. Most parameters are drawn once per episode and held fixed; the action time step and observation noise vary every step: Δt ~ Δt₀ + Exp(λ) with Δt₀ = 0.04 s, and observation noise has standard deviation 5% of each feature's running standard deviation. [PE §IV-C p. 4; §V pp. 5–6]
15. A memoryless policy can only be robust; a policy with memory can infer the current dynamics from its history. Peng et al. use an LSTM and give the critic (used only in training) the true parameters μ ("omniscient critic"). [PE §II-B p. 2; §IV-D, §IV-E p. 4]
16. Real-robot results (Table II): LSTM 0.89 ± 0.06 (28 trials), feedforward with randomization 0.67 ± 0.14 (12), feedforward with an 8-step history 0.70 ± 0.10 (20), feedforward without randomization 0.0 (10). In randomized simulation the LSTM and FF+history were comparable (0.91 vs 0.87) but the LSTM transferred better. [PE §V-A p. 7, Table II]
17. Ablation on the real robot (Table III): all parameters randomized 0.89 ± 0.06 (28 trials); fixed action time step 0.29 ± 0.11 (17); no observation noise 0.25 ± 0.12 (12); fixed link mass 0.64 ± 0.10 (22); fixed puck friction 0.48 ± 0.10 (27). The authors conclude that coping with controller latency and sensor noise is important. [PE §V-B p. 7, Table III]
18. Attaching a packet of chips under the puck (changing its contact dynamics) gave 0.91 ± 0.04, comparable to 0.89 ± 0.06 without it. [PE §V-C p. 7]

**Automatic domain randomization: OpenAI 2019**
19. Manual DR in OpenAI's earlier work required a lot of manual tuning and a tight loop between randomization design in simulation and validation on the robot; ADR automates and gradually expands the randomization ranges. [OA §5 p. 10]
20. Their hypothesis: training on a maximally diverse distribution leads to transfer through emergent meta-learning — a model with memory learns to adjust its behaviour during deployment — because with finite capacity it cannot memorise a special-purpose solution for every environment. [OA §5 p. 10] (A hypothesis they then study in §9, which we did not read.)
21. ADR starts from a distribution concentrated on a single environment (for policy training, calibrated values measured on the robot; for vision, zero randomization) and widens it while model performance stays acceptable; it is independent of the training algorithm because it only generates data. [OA §5.1 pp. 10–11; §5.3 p. 12]
22. Two claimed benefits over manual DR: a curriculum (solve one environment first, add harder ones only after a minimum level of performance) and no manual tuning of ranges. [OA §5.1 p. 11]
23. Algorithm: each environment has parameters λ ∈ ℝ^d; each λ_i ~ U(φ_i^L, φ_i^H). At each step one dimension i is chosen and pinned to its lower or upper bound ("boundary sampling"), the others are sampled; the model's performance is appended to that bound's buffer; once the buffer has m entries its average is compared with thresholds t_L < t_H, and the bound is moved by Δ to widen the range if the average is ≥ t_H or to narrow it if ≤ t_L. With probability p_b a worker runs this evaluation, otherwise it generates training data from P_φ. [OA §5.2 pp. 11–12, Algorithms 1–2] (Algorithm 1 writes the update as φ_i ← φ_i ± Δ applied to φ^L and φ^H separately; the text says "increased"/"decreased". Describe it as widening/narrowing.)
24. Acceptable performance: for policy training, lower and upper bounds on the number of successes in an episode; for vision, the percentage of samples meeting per-output accuracy targets. [OA §5.1 p. 11]
25. ADR entropy, in nats per dimension, measures the width of the randomization distribution: H(P_φ) = −(1/d)∫P_φ(λ) log P_φ(λ) dλ = (1/d) Σ_i log(φ_i^H − φ_i^L) for the factorised uniform case. [OA §5.2 p. 11]
26. Block reorientation (Table 3, real robot N = 10 trials, mean successes): ADR snapshots at entropy −0.881, −0.135, 0.126 npd scored 1.4, 3.2, 13.3; ADR (XL, 0.305 npd) 16.0; ADR (XXL, 0.393 npd) 32.0 ± 6.4. A policy with manual DR (entropy upper bound −0.348 npd) scored 42.5 in simulation but 2.7 on the robot. The authors read this as "increased ADR entropy corresponds to increased sim2sim and sim2real transfer". [OA §8.1.2 p. 20, Table 3]
27. Fixed randomization levels taken from ADR snapshots, trained from scratch for the same wall-clock time, learned more slowly than ADR, and the larger the fixed entropy, the longer training took; the authors hypothesise that too-hard distributions may never be learnable from scratch. [OA §8.2 p. 21, Fig. 16]
28. Rubik's cube (Table 6, N = 10): Manual DR (−0.569 npd, upper bound) 1.8 successes; ADR (−0.084) 3.8; ADR (XL, 0.467) 17.8; ADR (XXL, 0.479) 26.8 (with the Giiker sensor cube). [OA §8.4.1 p. 23, Table 6]

**Limits**
29. Zhao et al.: researchers mostly choose randomizations empirically; it is hard to explain formally how and why DR works, which makes designing simulations and randomization distributions difficult. [Z §V p. 6]
30. Zhao et al. report Matas et al.'s finding that excessive randomization (too many colours per texture) made the real robot's performance significantly worse. [Z §IV-A p. 6] (Secondary; we did not read Matas et al.)
31. Tobin et al. cannot validate on real data during training (no real data), so overfitting to the simulator is only visible at deployment. [TO §IV-B footnote 2 p. 5]

## Equations (identical in both languages)

Randomized objective (Peng et al.):
$$\max_{\pi}\;\mathbb{E}_{\mu\sim\rho_\mu}\,\mathbb{E}_{\tau\sim p(\tau\mid\pi,\mu)}\Big[\sum_{t=0}^{T-1} r(s_t,a_t)\Big]$$

Logarithmic (log-uniform) sampling of a scale parameter, as Peng et al. do for masses, damping, friction and gains:
$$\log\mu\sim\mathcal U(\log\mu_{\min},\,\log\mu_{\max})$$

ADR's factorised distribution and entropy (OpenAI 2019):
$$P_\phi(\lambda)=\prod_{i=1}^{d}\mathcal U\big(\phi_i^{L},\phi_i^{H}\big),\qquad H(P_\phi)=\frac1d\sum_{i=1}^{d}\log\big(\phi_i^{H}-\phi_i^{L}\big)$$

Toy feasibility condition (our derivation): for x_{t+1} = a x_t + b u_{t−1} + w_t with u = −kx and a > 1, stability needs a − 1 < bk < 1; one static gain works for every b in [b_min, b_max] only if
$$\frac{a-1}{b_{\min}}<k<\frac{1}{b_{\max}}\quad\Longleftrightarrow\quad\frac{b_{\max}}{b_{\min}}<\frac{1}{a-1}$$
(with a = 1.2 the ratio must be below 5).

## Worked example (`example.py`, output in `example.stdout.txt`)

Original synthetic toy, numpy only, deterministic, ~2.5 s; identical output under numpy 1.26.4 and 2.5.5. Same plant family as the `sim-to-real` example: x_{t+1} = 1.2 x_t + b u_{t−d} + w_t, w ~ N(0, 0.05²), static gain u = −kx, 60-step episodes, per-step cost min(x² + 0.1u², 25), failure when |x| > 5 (remaining steps cost 25). Randomized: actuator gain b and delay d ∈ {0, 1}. Deployment ("real") plant: b = 1.5, d = 1, never seen by the trainer. Gains searched on a 0.01 grid in [0, 1.5], averaged over training models (40 episodes each). A held-out "test family" of 2000 plants (b log-uniform in [0.25, 4], d ∈ {0, 1}) measures how many plants the gain stabilises. (Numbers differ slightly from the sim-to-real example, e.g. k = 1.09 vs 1.10 for the nominal model, because the episode seeds and counts differ; do not mix the two.)

1. **Width sweep** (b on 5 log-spaced points in [1/w, w]):

| w | delays trained | k | nominal cost (b=1, d=0) | real cost | real failure | stable share of test family |
|---|---|---|---|---|---|---|
| 1.0 | d=0 | 1.09 | 0.0096 | 20.967 | 1.000 | 0.591 |
| 1.0 | d=0,1 | 0.61 | 0.0134 | 0.083 | 0.000 | 0.722 |
| 1.5 | d=0 | 1.01 | 0.0097 | 20.347 | 1.000 | 0.618 |
| 1.5 | d=0,1 | 0.55 | 0.0150 | 0.047 | 0.000 | 0.717 |
| 2.0 | d=0 | 0.88 | 0.0101 | 18.383 | 1.000 | 0.666 |
| 2.0 | d=0,1 | 0.47 | 0.0184 | 0.033 | 0.000 | 0.695 |
| 3.0 | d=0 | 0.69 | 0.0119 | 1.052 | 0.000 | 0.712 |
| 3.0 | d=0,1 | 0.58 | 0.0141 | 0.059 | 0.000 | 0.718 |
| 4.0 | d=0 | 0.55 | 0.0150 | 0.047 | 0.000 | 0.717 |
| 4.0 | d=0,1 | 0.52 | 0.0161 | 0.040 | 0.000 | 0.712 |
| 6.0 | d=0 | 0.36 | 0.0286 | 0.031 | 0.000 | 0.653 |
| 6.0 | d=0,1 | 0.37 | 0.0271 | 0.030 | 0.000 | 0.658 |

Readings: (i) randomizing the *missing* factor (delay) matters most — even w = 1 with d ∈ {0, 1} transfers (cost 0.083) while w = 2 without delay still fails every real episode; (ii) wide b ranges without delay can transfer "by accident" because they force a cautious gain (w = 4, d = 0: k = 0.55, real cost 0.047) — robustness through conservatism, not because the delay was modelled; (iii) w = 3, d = 0 shows that "no failures" is not "stable": k = 0.69 gives bk = 1.035 on the real plant, a pole of modulus √1.035 ≈ 1.017, so the state grows slowly; within 60 steps it never crosses |x| = 5 (failure 0.000) but the cost is 1.052, about 35 times the 0.030 of the best rows; (iv) the price of width: the nominal cost rises from 0.0096 to about 0.027–0.029 at w = 6; (v) the stable share of the wide test family never exceeds 0.722 and falls again at w = 6 — no single static gain can cover b from 0.25 to 4.
2. **Feasibility check** (section 2 of the output): with d = 1, b ∈ [0.5, 2] needs 0.400 < k < 0.500 (feasible); b ∈ [0.25, 4] needs k > 0.800 and k < 0.250 — no single static gain exists. This is why a too-wide range makes a memoryless policy fail somewhere, and why Peng et al. and OpenAI use policies with memory.
3. **ADR-style loop on b** (uniform U(b_L, b_H), starting at b_L = b_H = 1.0; each iteration evaluates 20 episodes with b pinned at a randomly chosen bound and d random; widen that bound by 0.05 if the success rate ≥ 0.9, narrow by 0.05 if ≤ 0.6; success = no failure and per-step cost < 0.06; then retrain the gain on 3 points of the range):

| iteration | range [b_L, b_H] | k | entropy log(b_H − b_L) (nats) |
|---|---|---|---|
| 50 | [0.55, 1.70] | 0.52 | 0.140 |
| 100 | [0.85, 2.25] | 0.38 | 0.336 |
| 150 | [1.15, 2.90] | 0.29 | 0.560 |
| 200 | [1.20, 3.30] | 0.26 | 0.742 |
| 250 | [1.45, 4.15] | 0.21 | 0.993 |
| 300 | [1.65, 4.50] | 0.19 | 1.047 |

Final gain on the real plant: cost 0.070, failure 0.000, and the real b = 1.5 is **not** inside the final range. Reading: the entropy rises steadily, but the range *slides* upward — every widening at the top forces a smaller gain, which then fails at the bottom, so the lower bound retreats. Entropy measures width, not whether the range still covers the deployment plant. With a policy that cannot adapt, the range cannot grow on both sides (the ratio b_H/b_L stays below 5, here 4.50/1.65 ≈ 2.7). This is a property of our toy and our thresholds, not a claim about OpenAI's system (which used memory-based policies and many parameters).

Writer: label everything as a one-parameter synthetic toy with an exactly computable stability answer.

## Exercises (with worked answers)

1. **Understanding.** What is the difference between DR and system identification? Can they be combined?
   *Answer:* System identification tries to make one simulator match the real system by estimating its parameters (TO §I calls it time-consuming and error-prone). DR keeps the simulator imperfect and trains across a distribution of parameters so the policy works for all of them, hoping the real system is one of them (TO §I; PE §II-B). They combine naturally: identification can choose the centre (ADR starts from calibrated values, OA §5.3) and DR covers the remaining uncertainty and unmodelled variation. In the example, a range that includes the delay transfers even when narrow in b.

2. **Hand calculation.** Toy plant with a = 1.2, one-step delay. (a) For b ∈ [0.5, 2.0], which static gains are stable for every b? (b) Repeat for b ∈ [0.25, 4.0]. (c) Compute ADR entropy for a single dimension with range [0.55, 1.70] and for [1.65, 4.50].
   *Answer:* Stability needs 0.2 < bk < 1 for every b. (a) Lower bound from the smallest b: k > 0.2/0.5 = 0.4; upper bound from the largest: k < 1/2 = 0.5 → 0.4 < k < 0.5. (b) k > 0.2/0.25 = 0.8 and k < 1/4 = 0.25: impossible. (c) ln(1.70 − 0.55) = ln 1.15 = 0.140; ln(4.50 − 1.65) = ln 2.85 = 1.047 nats. Larger entropy, but the second range does not contain the real b = 1.5.

3. **Boundary / counterexample.** "Our randomized policy never failed in 60-step tests on the real plant, so it is stable." Use the w = 3, d = 0 row.
   *Answer:* That gain is k = 0.69; on the real plant bk = 1.5 × 0.69 = 1.035 > 1, so the closed-loop poles have modulus √1.035 ≈ 1.017 and the state grows slowly. In 60 steps it does not reach the failure threshold (failure 0.000), but its cost is 1.052, far above the 0.030–0.047 of stable rows; a longer episode would fail. Short test horizons and success counts can hide slow instability; check the margin or test longer.

4. **Transfer / method choice.** You train a vision detector with DR and a grasping policy with dynamics randomization. For each, name the randomization you would test first by ablation, using the published evidence.
   *Answer:* Vision: distractors and texture count — removing distractors raised real error with distractors from 1.8 to 7.2 cm, and fewer than 1,000 textures degraded performance (TO Table II, Fig. 5); camera randomization helped slightly; image noise mattered little. Dynamics: latency (action time step) and observation noise — fixing either dropped real success from 0.89 to 0.29 and 0.25 (PE Table III); also consider a memory-based policy (LSTM 0.89 vs feedforward 0.67, PE Table II). Ablations must be evaluated on the real system, because simulated validation cannot reveal the gap (TO footnote 2).

5. **Evidence judgement (optional).** "OpenAI showed that higher ADR entropy causes better real-world transfer." Is that what Table 3 shows?
   *Answer:* Table 3 shows a monotone association across snapshots of one ADR run (entropy −0.881 → 0.393 npd, real mean successes 1.4 → 32.0, N = 10 real trials each), and the authors say "corresponds to". Snapshots also differ in training time (0.64 to 13.76 days for small/medium/large), so entropy and training time are confounded; it is evidence of association within their setup, not a controlled causal test. The §8.2 fixed-entropy comparison was in sim2sim, not on the robot.

## Chinese terminology

| English | Chinese | note |
|---|---|---|
| domain randomization | 领域随机化 | catalogue |
| visual randomization | 视觉随机化 | |
| dynamics randomization | 动力学随机化 | |
| automatic domain randomization (ADR) | 自动领域随机化（ADR） | |
| randomization range / distribution | 随机化范围 / 分布 | |
| boundary sampling | 边界采样 | |
| performance threshold | 性能阈值 | |
| entropy (nats per dimension) | 熵（每维奈特） | |
| log-uniform sampling | 对数均匀采样 | |
| distractor object | 干扰物 | |
| texture, lighting, field of view | 纹理、光照、视场 | |
| latency (action time step) | 延迟（动作时间步） | |
| observation noise | 观测噪声 | |
| memoryless (feedforward) policy | 无记忆（前馈）策略 | |
| recurrent / memory-based policy | 循环（带记忆的）策略 | |
| omniscient critic | 全知评论家 | |
| ablation | 消融实验 | existing usage |
| curriculum | 课程 | as in curriculum-learning |
| meta-learning | 元学习 | |
| reality gap | 现实差距 | consistent with sim-to-real |
| system identification | 系统辨识 | |
| price of robustness (our phrase) | 鲁棒性的代价 | our wording, not a source term |

## Pitfalls for the writer

- DR does not guarantee transfer and has no general theory in these sources (Z §V). Avoid "the real world is guaranteed to be inside the distribution".
- "Wider is better" is not supported: Matas et al. (via Zhao) found too much colour randomization hurt; OpenAI §8.2 shows wider fixed ranges train more slowly; our toy shows a memoryless policy cannot cover too wide a range. OpenAI's monotone entropy–transfer pattern is for ADR snapshots with memory-based policies.
- ADR's "widen/narrow" direction: Algorithm 1 literally writes φ_i ← φ_i + Δ / − Δ; for the lower bound, widening means moving it down. Describe in words.
- ADR entropy can be negative (ranges narrower than 1 unit in log terms) — npd values like −0.881 are fine; "Manual DR" entropies are upper bounds marked with an asterisk.
- Peng's ablation trials are 12–28 per configuration; quote counts with the rates.
- Tobin's ablation used 20,000 training examples (Table II footnote 4) and Fig. 5 used 10,000 — keep the conditions with the numbers.
- Do not say Tobin et al. randomized physics; they randomized rendering/scene (visual). Peng et al. randomized dynamics. OpenAI randomized both, but we did not read the list (§5.4) — do not enumerate it.
- The example's ADR loop is our simplified single-parameter version with retraining after every update; it is not OpenAI's distributed implementation. Its sliding range is a result of our toy and thresholds.
- Distinguish DR from image data augmentation: augmentation transforms existing images; DR changes the generator's parameters (scene, physics). Both can be combined; Tobin added image noise as one randomized aspect.
