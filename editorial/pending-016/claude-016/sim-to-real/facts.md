# sim-to-real — research fact sheet (batch 016)

Catalogue: `sim-to-real|仿真到现实迁移|Sim-to-real transfer` (robotics volume, `src/data/catalogue.txt` line 798).
Researched 2026-12-03 by a Claude research subagent. Fact cutoff 2026-09-04. All sources are 1988–2021; nothing time-sensitive. No claim about any product or result after 2021 is supported by these sources, so the article should not describe the state of the field in 2025–2026.

## Scope

**This article answers:** what "sim-to-real transfer" means; why simulators are used at all (data volume, safety); what the reality gap is made of (parameter error, unmodelled effects, sensor/rendering differences, delays); the main families of remedies — making the simulator match (system identification), making the policy robust to mismatch (domain/dynamics randomization, briefly), adapting with target data (domain adaptation, fine-tuning), policies with memory that adapt at run time; why evaluation in simulation is optimistic; and a few landmark results with their exact numbers and caveats.

**Belongs to neighbours (link, do not re-teach):**
- `domain-randomization` (this batch, not yet written — inline code) — the detailed mechanics of visual and dynamics randomization, how to choose ranges, automatic domain randomization (ADR), entropy measure. Here: one paragraph + the Peng objective only.
- [robotics-overview](/en/wiki/robotics-overview/) (published) — the robot-learning problem framing and Kober's four "curses"; it already says under-modelling is the problem sim-to-real addresses. Do not repeat the curses list; cite only §3.3 and the delay paragraph.
- [domain-adaptation](/en/wiki/domain-adaptation/), [transfer-learning](/en/wiki/transfer-learning/) (published) — general source/target adaptation methods; here only the robotics framing.
- [reinforcement-learning](/en/wiki/reinforcement-learning/), [model-based-rl](/en/wiki/model-based-rl/) (published) — RL problem and learned models.
- [pid-control](/en/wiki/pid-control/), [lqr](/en/wiki/lqr/) (published) — feedback gains and closed-loop stability used in the toy example.
- [imitation-learning](/en/wiki/imitation-learning/) (published), `behavior-cloning`, `dagger` (this batch) — mentioned only as one of Zhao et al.'s families (teacher–student distillation is related).
- `robot-safety`, `embodied-evaluation`, `robot-datasets`, `teleoperation` (this batch, not yet written) — one-line pointers.
- [curriculum-learning](/en/wiki/curriculum-learning/), [lstm](/en/wiki/lstm/) (published) — related; ADR is a curriculum and Peng's policy is an LSTM.

## Kind and level

- kind: `concept`
- level: `intermediate`

## Sources actually read

| id | what |
|---|---|
| `zhao-sim2real-survey-2020-scoped-016` | W. Zhao, J. Peña Queralta, T. Westerlund, "Sim-to-Real Transfer in Deep Reinforcement Learning for Robotics: a Survey", arXiv:2009.13303v2 (8 Jul 2021), 8 pp. Read pp. 1–7 in full (abstract, §I introduction, §II background A–F incl. Fig. 2, §III methods A–F incl. Fig. 3, §IV applications, §V challenges, §VI conclusion). Table I (p. 4) only skimmed: its PDF text extraction is scrambled, so no row of it is used. References (pp. 7–8) only looked up for specific numbers. Venue (the arXiv comments list IEEE SSCI 2020) NOT verified from the PDF. |
| `tobin-domain-randomization-2017-scoped-016` | J. Tobin, R. Fong, A. Ray, J. Schneider, W. Zaremba, P. Abbeel, "Domain Randomization for Transferring Deep Neural Networks from Simulation to the Real World", arXiv:1703.06907v1 (20 Mar 2017), 8 pp. Read pp. 1–6 in full (abstract, §I–§V, Tables I–II, Figs 1–6 captions, footnotes 1–5). References pp. 6–8 not read. Published venue (IROS 2017) NOT verified from the PDF. |
| `peng-dynamics-randomization-2018-scoped-016` | X. B. Peng, M. Andrychowicz, W. Zaremba, P. Abbeel, "Sim-to-Real Transfer of Robotic Control with Dynamics Randomization", arXiv:1710.06537v3 (3 Mar 2018), 8 pp. Read pp. 1–7 in full (§I–§VI, Algorithm 1, Tables I–III, Figs 1–7 captions). References p. 8 not read. Venue (ICRA 2018) NOT verified from the PDF. |
| `openai-rubiks-adr-2019-scoped-016` | OpenAI (I. Akkaya, M. Andrychowicz, M. Chociej, M. Litwin, B. McGrew, A. Petron, A. Paino, M. Plappert, G. Powell, R. Ribas, J. Schneider, N. Tezak, J. Tworek, P. Welinder, L. Weng, Q. Yuan, W. Zaremba, L. Zhang), "Solving Rubik's Cube with a Robot Hand", arXiv:1910.07113v1 (16 Oct 2019), 51 pp. Read PDF pp. 1–4 (abstract, Fig. 1–2 captions, §1, §2 tasks incl. Kociemba solver remark on p. 4), pp. 10–12 (§5 ADR intro, §5.1 overview, §5.2 algorithm incl. Algorithm 1–2 and entropy definition, §5.3 distributed implementation), p. 20 (§8.1.2 sim2real, Table 3), p. 21 (end of §8.1.2, §8.2 curriculum, Fig. 16, start of §8.3), p. 22 (end of §8.3 only), p. 23 (§8.4.1 Table 6 and text, start of §8.4.2). NOT read: §3–4 (hardware, simulation), §5.4 randomizations list, §6–7 (policy and vision training), §8.1.1, §8.3 tables, §9 meta-learning analysis, §10–11, appendices. |
| `kober-bagnell-peters-rl-robotics-2013-scoped-016` (existing ID, reused) | J. Kober, J. A. Bagnell, J. Peters, "Reinforcement Learning in Robotics: A Survey", IJRR 2013 author copy (CMU RI). For this topic read PDF pp. 25–26 (printed 25–26): end of §3.2 (sampling rates 500 Hz–3 kHz, sensing/actuation delays, Markov violation) and all of §3.3 "Curse of Under-Modeling and Model Uncertainty". Nothing else re-read for this topic. |
| `pomerleau-alvinn-1988-scoped-016` | D. A. Pomerleau, "ALVINN: An Autonomous Land Vehicle in a Neural Network", Advances in Neural Information Processing Systems 1 (NIPS 1988), pp. 305–313 (NeurIPS proceedings PDF and abstract page). Read in full. Used here only for the historical point that ALVINN was trained on simulated road images; the main use is in `behavior-cloning`. |

Not read: Sadeghi & Levine (CAD2RL), Mordatch et al., Antonova et al., Rajeswaran et al. (EPOpt), Yu et al., Matas et al., OpenAI 2018 in-hand block paper, Muratore et al. — all known only through the citing papers above; report them only as "X et al., as summarised by Y".

## Key claims

Abbreviations: Z = Zhao et al.; TO = Tobin et al.; PE = Peng et al.; OA = OpenAI 2019; KO = Kober et al.; AL = Pomerleau.

**Why simulate, and what the gap is**
1. Simulators provide abundant data and avoid some safety concerns during training, but behaviours learned in simulation are often specific to the simulator and, because of modelling error, may fail on the real counterpart. [PE abstract p. 1; §I p. 1]
2. Deep RL needs many samples (TO: "hundreds of thousands or millions") and random exploration that can be dangerous on hardware — the motivation for training in simulation. [TO §I p. 1; PE §I p. 1]
3. Tobin et al. name the "reality gap": unmodelled physical effects (non-rigidity, gear backlash, wear-and-tear, fluid dynamics) plus low-fidelity simulated sensors such as renderers that do not reproduce real richness and noise. [TO §I p. 1]
4. System identification — tuning simulator parameters to match the physical system — is described by Tobin et al. as time-consuming and error-prone, and even strong identification leaves unmodelled effects. [TO §I p. 1]
5. Zhao et al. add that the same robot's physical parameters can vary with temperature, humidity, positioning or wear over time, and that realistic rendered images are hard to produce. [Z §III-B p. 3]
6. Kober et al.: small under-modelling errors accumulate so the simulated robot can quickly diverge from the real one; a policy trained on an imprecise model usually does not transfer without significant modification. [KO §3.3 p. 25]
7. Kober et al.: transfer often works for self-stabilising tasks (damping absorbs perturbations), while unstable tasks such as pole balancing transfer poorly; approximate models remain useful for testing algorithms, approximate gradients and "mental rehearsal". [KO §3.3 pp. 25–26]
8. Real systems have sensing and actuation delays, so actions take effect only several steps later; most RL algorithms assume instantaneous effects, and adding recent actions to the state restores the Markov property at the cost of dimensionality. [KO §3.2 p. 25]
9. Deep RL policies are prone to exploiting idiosyncrasies of the simulator, producing behaviour infeasible in the real world. [PE §IV p. 3]

**Families of remedies**
10. Zhao et al. group sim-to-real methods into domain randomization, domain adaptation, imitation learning, meta-learning and knowledge distillation, alongside system identification and simulator choice; they report domain randomization as the most widely used. [Z abstract p. 1; §II pp. 2–3, Fig. 2; §III pp. 3–5; §VI p. 7]
11. "Zero-shot" or direct transfer means building a realistic enough simulator, or using enough simulated experience, that the model is applied to the real robot without further training. [Z §III-A p. 3] (Zhao et al. then call system identification and domain randomization "one-shot transfer" in the same paragraph — an inconsistency in the source; the article should use "zero-shot" for "no real-world training".)
12. Domain adaptation assumes plenty of labelled source data, the same task, and little or no target data; in RL terms the source and target MDPs share actions and roughly the transitions, have structurally similar rewards, but can have different state (observation) spaces because of the perceptual gap. [Z §II-C p. 3; §III-D p. 5]
13. Zhao et al. sort domain-adaptation methods into discrepancy-based, adversarial-based and reconstruction-based, all aiming at domain-invariant features. [Z §III-D p. 5]
14. Peng et al. treat sim-to-real as domain adaptation and note that adaptation methods such as progressive networks or learned inverse dynamics still need target-domain (real) data during training; domain randomization instead models the discrepancy as variability in the source domain. [PE §II-A, §II-B pp. 1–2]
15. Domain randomization trains on many randomized simulators instead of one, testing the hypothesis that with enough variability the real world looks like "just another variation". [TO abstract p. 1; §I p. 1] Details belong to `domain-randomization`.
16. Peng et al.'s objective replaces one simulator p̂(s′|s,a) with a family p̂(s′|s,a,μ) and maximises expected return averaged over a distribution ρ_μ of dynamics parameters. [PE §IV p. 3]
17. A policy with memory can infer the dynamics from its recent history: Peng et al. describe an LSTM's internal state as implicit, end-to-end system identification, as opposed to an explicit module that predicts parameters such as mass and friction. [PE §IV-D p. 4]
18. Iterative learning control is a different loop: real-world data improve the dynamics model, which then improves the controller. [TO §II-C p. 3]
19. Zhao et al. list as open problems that domain randomization is mostly studied empirically and is hard to explain formally, and that most domain adaptation assumes the same feature space in both domains; they point to combining methods and to incremental/curriculum and continual learning. [Z §V p. 6]

**Landmark results (exact numbers, with caveats)**
20. Historical precursor: ALVINN (1988 conference volume) trained a road-following network on 1200 simulated road "snapshots" from an artificial road generator and then drove the CMU NAVLAB at 1/2 m/s along a 400 m wooded path in sunny fall conditions. [AL pp. 307–309]
21. Tobin et al.: an object detector trained only on simulated images with non-realistic random textures localised real objects to about 1.5 cm on average; the authors call it, to their knowledge, the first successful transfer of a deep network trained only on simulated RGB images (no real-image pre-training) to the real world for robotic control. [TO abstract p. 1; §IV-B p. 5]
22. Tobin et al. note there is no real data during training, so no validation on real data is possible; the detectors still overfit the simulator (simulated error 0.3–0.5 cm vs ~1.5 cm real). [TO §IV-B p. 5 and footnote 2]
23. Tobin et al.'s detector, used with a motion planner on a Fetch robot, picked the target object in 38 of 40 trials in clutter. [TO §IV-D p. 6]
24. Peng et al. (puck pushing, 7-DOF Fetch arm, 52-D state, 7-D action, 95 randomized parameters, about 100 million simulated samples ≈ 8 hours on 100 cores): an LSTM policy had success 0.91 ± 0.03 in randomized simulation and 0.89 ± 0.06 on the real robot (28 trials); a feedforward policy trained without randomization reached 0.51 ± 0.05 in randomized simulation and 0.0 on the real robot (10 trials). [PE §IV-A–C p. 4; §V p. 6; Table II p. 7]
25. Peng et al. did little calibration; executing the same target trajectory on simulated and real arms produced clearly different joint trajectories (their Fig. 5). [PE §V p. 6]
26. OpenAI re-ran their earlier block-reorientation policy on the current setup and it did much worse (mean successes 4.0 ± 1.7 vs the 18.8 ± 5.4 reported before), which they attribute to changes in both the physical setup and the simulation. [OA §8.1.2 p. 20, Table 3]
27. In the same table, a policy trained with manual domain randomization scored 42.5 ± 0.7 successes in simulation but 2.7 ± 1.1 on the robot; the ADR (XXL) policy scored 46.7 ± 0.5 in simulation and 32.0 ± 6.4 on the robot (N = 500 simulated, N = 10 real trials). [OA Table 3 p. 20]
28. Rubik's cube: the best policy achieved 26.8 ± 4.9 successes (rotations plus flips) over 10 real trials, i.e. 60% of trials completed half of a fair scramble and 20% the full scramble; these runs used the sensor-equipped Giiker cube for face angles — with vision-only face angles the same policy reached 12.8 ± 3.4 successes, 20% half and 0% full. [OA §8.4.1 p. 23, Table 6] The move sequence comes from the Kociemba solver; learning addresses sensing and control, not finding the solution. [OA §2.2 p. 4]

## Equations (identical in both languages)

Peng et al.'s randomized objective (μ = dynamics parameters, ρ_μ their distribution):
$$\max_{\pi}\;\mathbb{E}_{\mu\sim\rho_\mu}\,\mathbb{E}_{\tau\sim p(\tau\mid\pi,\mu)}\Big[\sum_{t=0}^{T-1} r(s_t,a_t)\Big]$$

Toy plant used in the example (our notation; a = drift, b = actuator gain, d = delay in steps, k = feedback gain):
$$x_{t+1}=a\,x_t+b\,u_{t-d}+w_t,\qquad u_t=-k\,x_t,\qquad w_t\sim\mathcal N(0,\sigma^2)$$

Closed-loop stability (standard Schur/Jury conditions, our derivation, not from the sources). Without delay the pole is a − bk; with a one-step delay the characteristic polynomial is z² − a z + bk:
$$d=0:\ |a-bk|<1;\qquad d=1:\ z^2-a\,z+bk=0\ \text{stable}\iff |bk|<1\ \text{and}\ a-1<bk$$
(The general condition for z² + c₁z + c₀ is |c₀| < 1 and |c₁| < 1 + c₀; with c₁ = −a, c₀ = bk and a = 1.2 > 0 this is bk < 1 and bk > a − 1 = 0.2.)

Least-squares system identification (φ_t = regressor vector, θ = unknown parameters):
$$\hat\theta=\arg\min_{\theta}\sum_t\big(x_{t+1}-\varphi_t^{\top}\theta\big)^2,\qquad \varphi_t=(x_t,\;u_{t-d})^{\top},\ \theta=(a,\;b)^{\top}$$

## Worked example (`example.py`, output in `example.stdout.txt`)

Original synthetic toy, numpy only, deterministic (seeds 1, 2, 3), ~1.2 s; identical output under numpy 1.26.4 and 2.5.5. Plant above with a = 1.2 (open-loop unstable), σ = 0.05, x₀ ~ U(−1, 1), 60-step episodes. Per-step cost min(x² + 0.1u², 25); |x| > 5 is a failure and every remaining step costs 25. Gains searched on a 0.01 grid in [0, 2]. "Simulator" = (b = 1.0, d = 0); "real plant" = (b = 1.5, d = 1): a 50% stronger actuator and a one-step delay the simulator does not model.

1. **Tuned on the nominal simulator:** k_nom = 1.10, simulated cost 0.0086. On the real plant: cost 20.962, failure rate 1.000 (every episode fails). Spectral radius 0.100 in simulation vs 1.285 on the real plant (= √(1.5 × 1.10) = √1.65; complex roots).
2. **System identification** from 5 real episodes (u = −0.4x plus uniform ±0.3 excitation, 295 regression rows):
   - wrong structure (no delay, x′ = a x + b u_t): a = 0.782, b = 0.060, residual std 0.3169; gain tuned on this model k = 0.99 → real cost 20.050, failure 1.000, spectral radius 1.219.
   - right structure (x′ = a x + b u_{t−1}): a = 1.201, b = 1.495, residual std 0.0465 (≈ the true noise 0.05); tuned k = 0.39 → real cost 0.029, failure 0.000, spectral radius 0.765.
3. **Randomized simulators** (b on 5 log-spaced points 0.5, 0.707, 1.0, 1.414, 2.0 × d ∈ {0, 1}, equal weights): k_rand = 0.47, mean training cost 0.0534; on the nominal simulator its cost is 0.0172 (twice the 0.0086 of k_nom — the price of robustness); on the real plant cost 0.032, failure 0.000, spectral radius 0.840.
4. **Reference:** stable gain window on the real plant 0.2/1.5 < k < 1/1.5, i.e. (0.1333, 0.6667); the best gain found directly on the real plant is k_real* = 0.38 with cost 0.029.

Reading: (i) a policy that is excellent in its simulator can be unstable on the real system — the simulated score says nothing about the gap; (ii) system identification fixes *parameters* you modelled but cannot fix *structure* you left out — fitting a delay-free model to delayed data gives a nonsense b and an unstable gain, while the delay-aware fit recovers the plant almost exactly; (iii) training across a family of simulators that contains the real plant gives a slightly worse nominal score and a working real policy, close to the real optimum. Writer: say clearly this is a one-parameter toy whose closed-loop behaviour we can compute exactly; it is not evidence about any real robot.

## Exercises (with worked answers)

1. **Understanding.** Why can't a sim-to-real pipeline simply "hold out a validation set" to detect overfitting, as in ordinary supervised learning?
   *Answer:* Validation data come from the training distribution. In sim-to-real the training distribution is the simulator, and the test distribution is the real world; if no real data are used in training, there are none to validate on (Tobin et al. make exactly this point and still observe simulated error 0.3–0.5 cm vs ~1.5 cm real, TO footnote 2). A held-out simulated set can only detect overfitting to particular simulated samples, not to the simulator itself. In the example, k_nom has a simulated cost of 0.0086 and every real episode fails.

2. **Hand calculation.** For the toy with a = 1.2 and a one-step delay, compute the closed-loop pole modulus for b = 1.5 and k = 1.10, and for k = 0.39. Which gains are stable for b = 1.5?
   *Answer:* z² − 1.2z + bk = 0. For k = 1.10: bk = 1.65; discriminant 1.44 − 6.6 < 0, so the roots are complex with |z|² = bk, |z| = √1.65 = 1.285 > 1: unstable. For k = 0.39: bk = 0.585, discriminant 1.44 − 2.34 < 0, |z| = √0.585 = 0.765 < 1: stable. Stable window: 0.2 < bk < 1, i.e. 0.1333 < k < 0.6667 (both match the printed values).

3. **Boundary / counterexample.** A colleague fits x_{t+1} = a x_t + b u_t to real logs, gets a small b, and concludes "the real actuator is weak, so I should raise the gain". Use the example to show what went wrong.
   *Answer:* The model structure omits the one-step delay, so u_t has almost no correlation with x_{t+1} (the effect arrives one step later); least squares assigns it b = 0.060 and absorbs the dynamics into a = 0.782, with a large residual std 0.3169 against the true noise 0.05. The large residual is the warning sign. Raising the gain (the tuned k = 0.99) makes the real loop unstable (spectral radius 1.219, failure 1.000). Refitting with u_{t−1} gives a = 1.201, b = 1.495, residual 0.0465 and a stable gain. System identification is only as good as the model class (KO §3.2 on delays; TO §I on unmodelled effects).

4. **Transfer / method choice.** For each case choose system identification, domain randomization, a memory-based policy, or real-data adaptation, and justify: (a) a known arm whose payload mass changes each time it picks something up; (b) a camera-based detector where real labelled images are expensive but rendering is cheap; (c) a simulator you can calibrate carefully once, with a stable task; (d) you already have a few hundred labelled real images.
   *Answer:* (a) The parameter varies within an episode family, so a policy that must work for all masses: randomize mass in training, and prefer a policy with memory/history that can infer the current dynamics (PE §IV-D; LSTM 0.89 real vs feedforward 0.67, Table II). (b) Visual domain randomization of textures, lighting and camera pose (TO; 1.5 cm real error without real training images). (c) Careful system identification and direct transfer can be enough for self-stabilising tasks (KO §3.3), but keep a check on unmodelled delays (exercise 3). (d) Domain adaptation or fine-tuning with the real data (Z §III-D; PE §II-A notes these methods need target data — here you have it).

5. **Evidence judgement (optional).** "OpenAI's robot hand solved the Rubik's cube 60% of the time." Correct this sentence using Table 6.
   *Answer:* With the Giiker sensor cube supplying face angles, the best policy completed half of a fair scramble (22 successes) in 60% of 10 trials and the full scramble (43 successes) in 20%; with vision-only face angles it was 20% half and 0% full. The solution moves came from the Kociemba solver. Ten trials is a small sample (OA Table 6 p. 23; §2.2 p. 4).

## Chinese terminology

| English | Chinese | note |
|---|---|---|
| sim-to-real transfer | 仿真到现实迁移 | catalogue |
| simulator | 仿真器（模拟器） | robotics-overview uses 模拟器 in prose; either is fine, keep one per article |
| reality gap | 现实差距 | no prior zh usage found; give English on first use |
| system identification | 系统辨识 | as in robot-dynamics |
| under-modelling | 建模不足 | as in robotics-overview |
| unmodelled dynamics | 未建模动力学 | |
| domain randomization | 领域随机化 | catalogue |
| dynamics randomization | 动力学随机化 | |
| domain adaptation | 领域适应 | catalogue (domain-adaptation article also writes 领域自适应) |
| zero-shot (direct) transfer | 零样本迁移（直接迁移） | 零样本 as in clip |
| fine-tuning | 微调 | |
| knowledge (policy) distillation | 知识（策略）蒸馏 | |
| meta-learning | 元学习 | |
| memory-based / recurrent policy | 带记忆的（循环）策略 | |
| actuation delay / latency | 执行延迟 | |
| sensor noise | 传感器噪声 | |
| closed-loop stability, spectral radius | 闭环稳定性，谱半径 | 谱半径 as in lqr |
| feedback gain | 反馈增益 | |
| excitation signal | 激励信号 | |
| residual | 残差 | |
| self-stabilising task | 自稳定任务 | as in robotics-overview |
| iterative learning control | 迭代学习控制 | |
| automatic domain randomization (ADR) | 自动领域随机化（ADR） | |

## Pitfalls for the writer

- Do not say sim-to-real is "solved" or that domain randomization "guarantees" transfer. Zhao et al. say DR is studied empirically and hard to explain formally (§V).
- Tobin's "first" claim is the authors' own, hedged "to our knowledge", and is specifically about deep networks trained only on simulated RGB images for robotic control — not the first sim-to-real result overall (ALVINN trained on simulated roads in 1988; Tobin also cites earlier pre-trained work).
- ALVINN's simulated training is described in the 1988 NIPS paper; Osa et al. (read for `behavior-cloning`) describe ALVINN as trained on recorded camera–steering pairs, citing Pomerleau [1988] — possibly a different report. Attribute "simulated road images" to the NIPS paper only.
- Peng's real-robot numbers come from small trial counts (10–28 per policy); give the counts. "0.0 ± 0.0" for the unrandomized policy is 0 of 10 trials.
- OpenAI's Rubik's result: give Giiker vs vision numbers, 10 trials, solver-produced move sequence. Do not say "60% solve rate" without "half scramble". Table 3 numbers are block reorientation, Table 6 Rubik's cube — do not mix.
- Zhao's "zero-shot" vs "one-shot" wording is inconsistent in the source (claim 11); use "zero-shot" for no real-world training and do not quote "one-shot".
- Zhao's Table I is not usable from our extraction; do not cite rows of it. Matas et al.'s "too much randomization hurts" finding is known only through Zhao §IV-A (secondary).
- The example's stability conditions are our standard derivation, not from a source; the example is a toy with an exactly computable answer.
- The toy's "price of robustness" (nominal cost 0.0172 vs 0.0086) is a property of this toy, not a general constant.
- Venues (IROS 2017, ICRA 2018, IEEE SSCI 2020) are not verified from the PDFs; cite the arXiv versions read.
