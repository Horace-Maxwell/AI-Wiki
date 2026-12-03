# embodied-evaluation — research fact sheet (batch 016)

Catalogue: `embodied-evaluation|具身系统评测|Embodied system evaluation` (robotics volume, `src/data/catalogue.txt` line 806).
Researched 2026-12-03 by a Claude research subagent. Fact cutoff 2026-09-04. All sources are 2018–2024; nothing after the cutoff is used.

## Scope

**This article answers:** what it means to evaluate a robot or embodied agent (a policy acting in a closed loop in a physical or simulated world), why one binary "success rate" is not enough, how navigation research standardised its metrics (success with an explicit stop action, geodesic distance, SPL), how simulators such as Habitat made large-scale evaluation possible and what that changed, how one checks whether a cheap proxy (simulation, offline validation loss) ranks policies like the real test (Pearson r and MMRV, from SIMPLER), and what a careful physical-robot evaluation protocol looks like (pre-registered success criteria, controlled initial conditions, blind interleaved A/B trials, counts not just percentages, interval or Bayesian estimates, failure-mode reporting).

**Belongs to neighbours (link, do not re-teach):**
- `rl-evaluation` (published) — seeds, learning curves, aggregate scores with intervals for RL benchmarks; reuse its framing, do not repeat its bootstrap/IQM material.
- `confidence-intervals`, `statistical-power`, `bootstrap`, `hypothesis-testing`, `multiple-testing` (published) — the statistics; the Wilson interval derivation lives in `confidence-intervals`.
- `agent-evaluation` (published) — evaluation of LLM/software agents; one-line contrast only.
- `sim-to-real`, `domain-randomization` (published) — training in simulation and transferring; this article is about the *opposite* direction too (evaluating real-trained policies in simulation, SIMPLER).
- `behavior-cloning`, `dagger` (published) — closed-loop vs offline error; cite the "validation MSE is a poor proxy" result here, link there.
- `vision-language-action`, `robot-datasets`, `diffusion-policy` (this batch, published since 2026-12-03 — link normally) — the generalist policies SIMPLER evaluates and the data they come from.
- `robot-safety`, `human-robot-interaction` (this batch) — safety metrics and human-subject studies; pointers only.
- `ai-benchmarks-history` (published) — the "common task framework" idea; one sentence.

## Kind and level

- kind: `engineering`
- level: `intermediate`

## Sources actually read

| id | what |
|---|---|
| `anderson-nav-eval-2018-scoped-016` | P. Anderson, A. Chang, D. S. Chaplot, A. Dosovitskiy, S. Gupta, V. Koltun, J. Kosecka, J. Malik, R. Mottaghi, M. Savva, A. R. Zamir, "On Evaluation of Embodied Navigation Agents", arXiv:1807.06757v1, 18 July 2018 (authors listed alphabetically; a working-group report). PDF of v1 (7 pages), read via pdftotext. Read pp. 1–5 in full: abstract, §1 introduction, §2 goal specification (PointGoal/ObjectGoal/AreaGoal, sensor disclosure), §3 generalization and exploration regimes, §4 evaluation measures (Recommendations 1–3, SPL eq. (1), worked SPL examples, auxiliary measures), §5 testbeds (Recommendations 4–6, "Simulations are doomed to succeed" quote attributed to their ref. [5]), §6 standard scenarios (SUNCG, Matterport3D, AI2-THOR, start of Gibson). NOT read: rest of p. 5 (Gibson splits) beyond the first lines, pp. 6–7 (references). |
| `savva-habitat-2019-scoped-016` | M. Savva, A. Kadian, O. Maksymets, Y. Zhao, E. Wijmans, B. Jain, J. Straub, J. Liu, V. Koltun, J. Malik, D. Parikh, D. Batra, "Habitat: A Platform for Embodied AI Research", arXiv:1904.01201v2, 25 Nov 2019 (ICCV 2019 paper; venue not checked in the PDF). PDF read via pdftotext. Read: p. 1 abstract and introduction; p. 2 contributions; p. 3 (simulator speed comparison paragraph); p. 4 Table 1 caption and speed paragraph; pp. 5–6 §4 PointGoal benchmark (agent embodiment, 500-action cap, success definition, SPL, episode generation with GDSP 1–30 m and rejection of near-straight episodes, baselines incl. RL (PPO) reward with s = 10 and λ = −0.01, SLAM baseline); p. 7 §5 results text (learning vs SLAM, test-set differences, seed standard errors); p. 8 Fig. 4 and Fig. 5 captions. NOT read: Table 2 cell-by-cell (pdftotext scrambled it; only numbers stated in prose are used), §3 architecture details, supplement, pp. 9–17. |
| `li-simpler-2024-scoped-016` | X. Li, K. Hsu, J. Gu, K. Pertsch, O. Mees, H. R. Walke, C. Fu, I. Lunawat, I. Sieh, S. Kirmani, S. Levine, J. Wu, C. Finn, H. Su, Q. Vuong, T. Xiao, "Evaluating Real-World Robot Manipulation Policies in Simulation" (SIMPLER), arXiv:2405.05941v1, 9 May 2024. PDF read via pdftotext; Table I additionally checked against the arXiv HTML rendering of v1. Read: p. 1 Fig. 1 caption, abstract, §I; p. 2 Fig. 2 caption and §I continued (digital-twin argument); p. 4 §III-A goal, §III-B metrics (Pearson r drawbacks, Spearman drawback, RankViolation eq. (1), MMRV eq. (2)), Fig. 3 caption; p. 5 §IV opening; p. 7 §V questions, §V-A setup (policies, 3 seeds for Octo, 4 arm colours), Fig. 6 (per-task MMRV/r); p. 8 Fig. 7, Table I and §V-B text, start of §V-C. NOT read: §IV-A/B details (system identification, green-screening, texture baking) beyond the intro sentences, §V-C–§V-F results, appendices (per-task trial counts). |
| `kress-gazit-eval-practices-2024-scoped-016` | H. Kress-Gazit, K. Hashimoto, N. Kuppuswamy, P. Shah, P. Horgan, G. Richardson, S. Feng, B. Burchfiel, "Robot Learning as an Empirical Science: Best Practices for Policy Evaluation", arXiv:2409.09491v1, 14 Sep 2024. The PDF exceeded the fetch size limit, so the arXiv HTML rendering of v1 was read through WebFetch (a summarising fetch; specific sentences were then requested verbatim). Read: section structure (§1–§6), §2.1 success criteria, §2.2 initial conditions, §2.3 process (designer writes criteria but does not evaluate; blind interleaved A/B in one session), §3 metric families (rubrics, STL specifications and robustness, SPARC smoothness) at summary level, §4.1 parameters to report, §4.2 statistical analysis incl. Example 6 (15/18 vs 11/17, ≈ 0.11 probability that B is better), §4.3 failure modes, §5 call to release rollout data, Appendix 6.3 Fig. 7 caption (5/1 vs 6/3 and 150/30 vs 110/60). NOT read directly: the PDF; STL formulas; the Bayesian calculator they cite ([47]); Table 1 itself. Treat details below the section level as "as reported by the fetch". |

Not read: Batra et al. 2020 "ObjectNav revisited"; the Habitat Challenge pages; Agarwal et al. 2021 (cited by Kress-Gazit for interval estimates — that material belongs to `rl-evaluation`); Gibson/MINOS papers; the SIMPLER appendix.

## Key claims

Abbreviations: AN = `anderson-nav-eval-2018-scoped-016` (arXiv v1 PDF pages); HB = `savva-habitat-2019-scoped-016` (arXiv v2 PDF pages); SI = `li-simpler-2024-scoped-016` (arXiv v1 PDF pages); KG = `kress-gazit-eval-practices-2024-scoped-016` (HTML sections).

**Why embodied evaluation is its own problem**
1. Anderson et al. (a working group of 13 researchers) wrote their 2018 report because navigation work had produced "sometimes incompatible task definitions and evaluation protocols"; they argue common task definitions helped computer vision and hope for the same in navigation. [AN p. 1 abstract, §1]
2. They distinguish three goal types: PointGoal (go to a coordinate), ObjectGoal (go to an object of a category, e.g. 'refrigerator') and AreaGoal (go to an area such as 'kitchen'), which can also be specified by images or language. [AN §2 p. 2]
3. They ask papers to state the agent's sensory inputs explicitly, for example whether perfect odometry or GPS is assumed. [AN §2 p. 2]
4. They ask that the agent's prior exposure to the test environment be quantified and reported, and name three regimes: no prior exploration, pre-recorded prior exploration, and time-limited exploration by the agent (which yields a performance profile over exploration budgets). [AN §3 p. 2]
5. Real-world training and testing is slow, cannot be parallelised, can be dangerous, is resource-intensive, makes corner cases hard to recreate and is hard to reproduce across labs — Habitat's stated motivation for simulation. [HB §1 p. 1]
6. SIMPLER's authors add that the evaluation burden grows with a generalist policy's breadth: faithful estimates need many tasks and scenarios, and real evaluation is "expensive and slow" and "difficult to reproduce". [SI Fig. 1 and §I p. 1]

**Success and SPL (navigation)**
7. Recommendation 1: the agent must have a dedicated stop action ('DONE'); the episode is judged at the moment it is issued, not at a favourable earlier moment. Without it an agent that merely stumbles near the goal would count as successful. [AN §4 p. 3]
8. Recommendation 2: proximity should be measured with geodesic (shortest-path) distance, not Euclidean distance, because a goal behind a wall is not "close". [AN §4 p. 3]
9. Default success threshold: distance below τ = 2 × the agent's body width for PointGoal/ObjectGoal; for AreaGoal the agent's centre of mass must be inside the area. In their SUNCG and Matterport3D scenarios the body width is 0.2 m, so τ = 0.4 m. [AN §4 p. 3; §6 p. 5]
10. SPL (Success weighted by normalized inverse Path Length) averages, over N test episodes, S_i · ℓ_i / max(p_i, ℓ_i), where S_i is binary success, ℓ_i the shortest-path distance from start to goal and p_i the length of the path actually taken (eq. (1)). [AN §4 p. 3]
11. Worked values from the paper: 50% success with optimal paths gives SPL 0.5; 100% success with paths twice as long also gives 0.5; 50% success with p_i = 2ℓ_i gives 0.25. [AN §4 p. 3]
12. They call SPL "rather stringent", expect 0.5 to be good performance in unseen complex environments, suggest calibrating with human subjects, and recommend SPL as the primary measure (Recommendation 3) while also reporting auxiliary measures: success vs normalised inverse distance, final distance to goal, SPL swept over τ, the distribution of ℓ_i / max(p_i, ℓ_i), infractions such as collisions, and actuation time/energy. [AN §4 pp. 3–4]
13. On simulators they quote the robotics adage "Simulations are doomed to succeed" (attributed to their ref. [5]) and accept the scepticism, yet value simulation for reproducible community-wide experiments; they recommend continuous state spaces, SI units, and open-source software to deploy simulation-trained agents on physical robots (Recommendations 4–6). [AN §5 p. 4]

**Habitat: scale changes conclusions**
14. Habitat-Sim renders Matterport3D scenes at several thousand frames per second single-threaded and over 10,000 fps multi-process on one GPU; the authors put earlier simulators at tens to a few hundred fps, i.e. 2–3 orders of magnitude slower. [HB abstract p. 1; p. 4]
15. Habitat's PointGoal benchmark: cylindrical agent 0.2 m in diameter and 1.5 m tall; up to 500 actions; success iff the agent issues stop within 0.2 m (geodesic) of the goal; performance measured by SPL. [HB §4 pp. 5–6] (Note: 0.2 m is one body width, not the 2× default of AN — thresholds differ between benchmarks.)
16. Episode design matters: they keep the shortest-path distance between 1 and 30 m and reject most near-straight-line episodes (geodesic/Euclidean ratio in [1, 1.1]), cutting such episodes from 37% to 10% on Gibson; without this filtering "all metrics appear inflated". [HB §4 p. 6]
17. With an order of magnitude more experience than earlier studies, a depth-sensing RL (PPO) agent matched the classic SLAM baseline (constant SPL 0.59 on Gibson, 0.42 on Matterport3D validation) at about 10M (Gibson) or 30M (Matterport3D) frames and kept improving; stopping at 5M frames, as earlier work did, would have suggested SLAM dominates. [HB §5 p. 7, Fig. 3]
18. On the test sets the depth agent beat RGBD by 0.09–0.16 SPL, SLAM by 0.15–0.28 and RGB by 0.13–0.33; with 5 seeds the differences were about ten times the seed standard deviation (e.g. Gibson: Depth ±0.015, RGB ±0.055). The authors stress they compare representative instances and make no claim of intrinsic superiority of learning or SLAM. [HB §5 p. 7]
19. In cross-dataset tests (train on one of Matterport3D/Gibson, test on the other) only agents with depth generalised across datasets. [HB abstract p. 1; Fig. 5 p. 8]

**Is a cheap proxy faithful? (SIMPLER)**
20. SIMPLER evaluates policies trained on real data inside purpose-built simulated environments for two common real setups (Google Robot tasks from the RT series and WidowX/BridgeData V2), without building full digital twins; the aim is a simulator "merely realistic enough" that sim and real performance correlate. [SI §I p. 2; Fig. 2]
21. Pearson r measures only linear agreement and ignores the spread of values, so it can swing on small real differences that are within evaluation noise; Spearman rank correlation ignores how far apart mis-ranked policies are. [SI §III-B p. 4]
22. Their Mean Maximum Rank Violation: RankViolation(i, j) = |R_i − R_j| · 1[(R_S,i < R_S,j) ≠ (R_i < R_j)], and MMRV = (1/N) Σ_i max_j RankViolation(i, j), with R real and R_S simulated success; range [0, 1], lower is better. [SI eqs. (1)–(2) p. 4; Fig. 3 caption]
23. Over about 1500 paired evaluation episodes, SIMPLER "Visual Matching" correlated strongly with real results; e.g. Pick Coke Can MMRV 0.031, r 0.976; Move Near MMRV 0.111, r 0.855; BridgeData V2 averaged MMRV 0.014, r 0.890. [SI Fig. 1 caption p. 1; Fig. 6 p. 7; Fig. 7 p. 8]
24. Ranking six Google Robot checkpoints by offline validation action MSE gave average MMRV 0.375 and Pearson r 0.308, versus 0.056 and 0.924 for SIMPLER-VisMatch: "validation MSE is not a good proxy" for real performance in imitation learning. [SI Table I and §V-B p. 8]
25. Octo's diffusion head is stochastic, so its simulated success was averaged over three seeds; Google Robot results were also averaged over four arm/gripper colour variants. [SI §V-A p. 7]

**Protocol for physical evaluation (Kress-Gazit et al.)**
26. Success must have a clear, detailed and unambiguous definition, fixed in advance; the behaviour designer should write the criteria but should not be the evaluator. [KG §2.1, §2.3]
27. Initial conditions (object placement, lighting, camera) should be controlled, documented and matched across compared policies (e.g. with image overlays). [KG §2.2]
28. Compare policies by A/B testing: interleave rollouts of the policies within one session, blind to the evaluator, with the same evaluators throughout. [KG §2.3]
29. Report the success criteria, timing, initial conditions (in or out of distribution) and the number of evaluations per condition, not just percentages. [KG §4.1]
30. Point estimates alone can mislead; use interval estimates, bounds or Bayesian analysis. In their Example 6 (policy A 15/18 = 83.3%, policy B 11/17 = 64.7%) a Bayesian A/B analysis with uniform priors gives about 0.11 probability that B is actually better; with far more trials at similar rates (Fig. 7: 150/30 vs 110/60) the conclusion that A is better becomes clear. [KG §4.2 Example 6; Appendix 6.3 Fig. 7] (The "150/30" notation appears to mean successes/failures; check against the example's 5/1 vs 6/3 ≈ 83% vs 67%.)
31. They recommend metrics beyond binary success — task rubrics, Signal Temporal Logic specifications and robustness, smoothness (SPARC) — plus failure-mode descriptions with frequencies, and they "strongly advocate" releasing evaluation rollout data. [KG §3, §4.3, §5]

## Equations (identical in both languages)

SPL over N episodes:
$$\mathrm{SPL}=\frac{1}{N}\sum_{i=1}^{N} S_i\,\frac{\ell_i}{\max(p_i,\ell_i)}$$
Success rate and its Wilson 95% interval (z = 1.96, k successes in n trials, \hat p = k/n):
$$\hat p\pm\text{(Wilson)}:\quad \frac{\hat p+\frac{z^2}{2n}\pm z\sqrt{\frac{\hat p(1-\hat p)}{n}+\frac{z^2}{4n^2}}}{1+\frac{z^2}{n}}$$
(Writer: render as one clean display, e.g. `\frac{\hat p+\frac{z^2}{2n}}{1+\frac{z^2}{n}}\pm\frac{z}{1+\frac{z^2}{n}}\sqrt{\frac{\hat p(1-\hat p)}{n}+\frac{z^2}{4n^2}}`; link `confidence-intervals` for the derivation.)
Rank violation and MMRV (R real, R_S proxy success of policy i):
$$\mathrm{RV}(i,j)=|R_i-R_j|\cdot\mathbb 1\big[(R_{S,i}<R_{S,j})\neq(R_i<R_j)\big],\qquad \mathrm{MMRV}=\frac1N\sum_{i=1}^N\max_{j}\mathrm{RV}(i,j)$$
Bayesian A/B with uniform priors (s successes, f failures):
$$p_A\sim\mathrm{Beta}(1+s_A,1+f_A),\quad p_B\sim\mathrm{Beta}(1+s_B,1+f_B),\qquad \Pr(p_B>p_A)$$

Symbols: S_i ∈ {0,1} success with explicit stop; ℓ_i geodesic shortest-path length; p_i path length taken; N number of episodes; R_i, R_S,i real and proxy (simulated) success of policy i.

## Worked example (`example.py`, output in `example.stdout.txt`)

Original synthetic numbers, numpy only, seed 16, ~0.2 s; output identical under numpy 1.26.4 and 2.x. No simulator or robot is involved; episodes are random draws.

1. **SPL by hand** reproduces Anderson et al.'s three cases: 0.5, 0.5, 0.25; one successful episode with ℓ = 8 m, p = 10 m scores 0.8.
2. **Success rate vs SPL disagree** (200 synthetic episodes each, ℓ uniform 1–30 m): agent A "careful, wanders": success 148/200 = 0.740 (Wilson 95% [0.675, 0.796]), SPL 0.409 (bootstrap 95% [0.368, 0.445]); agent B "direct, gives up": success 136/200 = 0.680 ([0.612, 0.741]), SPL 0.623 ([0.560, 0.682]). A wins on success, B wins clearly on SPL; the success intervals overlap, the SPL intervals do not.
3. **Few trials make rankings unreliable** (exact binomial, true success X = 0.70, Y = 0.60): probability the worse policy Y is observed strictly better / probability of a tie:

| trials per policy | P(Y looks better) | P(tie) |
|---|---|---|
| 10 | 0.2386 | 0.1660 |
| 20 | 0.2018 | 0.1056 |
| 50 | 0.1231 | 0.0481 |
| 100 | 0.0590 | 0.0196 |
| 200 | 0.0155 | 0.0046 |
| 400 | 0.0013 | 0.0004 |

   With 10 trials each, a 10-point real gap is reversed almost one time in four and tied one time in six.
4. **Bayesian A/B check:** with uniform priors, P(B better than A) = 0.113 for 15/18 vs 11/17 — matching the ≈ 0.11 reported by Kress-Gazit et al.; for 150 successes/30 failures vs 110/60 it is 3.27e-05.
5. **Proxy fidelity, toy numbers:** real success [0.20, 0.45, 0.50, 0.80]. Proxy 1 swaps the two close policies (0.45 vs 0.50): MMRV 0.0250, Pearson r 0.986. Proxy 2 swaps distant policies (0.20 vs 0.45/0.50): MMRV 0.2125, Pearson r 0.746. Both commit rank errors; MMRV says how costly they are.

Writer: label everything as synthetic; these are not results about any real robot or benchmark.

## Exercises (with worked answers)

1. **Understanding.** Why does Anderson et al.'s protocol require an explicit stop action and geodesic distance? Give one way each omission would inflate a score.
   *Answer:* Without a stop action an episode can be declared a success as soon as the agent passes near the goal, so an agent that wanders through the goal region by luck scores as if it knew it had arrived (AN Recommendation 1). Euclidean distance can call an agent "within 0.4 m" of a goal on the other side of a wall, which it cannot reach (Recommendation 2). Both reward behaviour the task did not ask for.

2. **Hand calculation.** Four episodes: (ℓ, p, S) = (5, 5, 1), (10, 20, 1), (8, 6, 0), (4, 4, 1) in metres. Compute success rate and SPL. Then compute the Wilson 95% interval for 3/4.
   *Answer:* Success rate 3/4 = 0.75. SPL terms: 1·5/5 = 1; 1·10/20 = 0.5; 0 (failure, regardless of path); 1·4/4 = 1. SPL = (1 + 0.5 + 0 + 1)/4 = 0.625. Wilson: z²/n = 3.8416/4 = 0.9604; denominator 1.9604; centre (0.75 + 0.4802)/1.9604 = 0.6275; half-width 1.96·√(0.1875/4 + 3.8416/64)/1.9604 = 1.96·√(0.046875 + 0.060025)/1.9604 = 1.96·0.32696/1.9604 = 0.3269. Interval ≈ [0.30, 0.95]. Four episodes say almost nothing about the true success probability.

3. **Boundary / counterexample.** A team reports "our sim-based evaluation has Pearson r = 0.98 with real-world success, so it ranks policies correctly." Use the example to show why this does not follow, and what else to report.
   *Answer:* Pearson r measures linear fit, not ranking. In example part 5, proxy 1 has r = 0.986 yet still mis-ranks two policies (harmlessly: their real rates differ by 0.05, MMRV 0.025). Conversely a proxy with r = 0.746 commits costly swaps (MMRV 0.2125). SIMPLER therefore reports both Pearson r and MMRV (SI §III-B). Also, with few real trials, the "real" success rates themselves are noisy (part 3), so a small rank violation may be noise in the reference, not the proxy.

4. **Transfer / method choice.** You must decide whether a new manipulation policy beats the current one on a real arm, with a budget of about 40 real trials. Design the evaluation.
   *Answer:* Fix written success criteria before testing, written by the designer but judged by someone else (KG §2.1, §2.3). Fix and document a set of initial conditions and use the same ones for both policies (KG §2.2). Run 20 trials each, interleaved and blind to the evaluator, in one session (KG §2.3). Report counts (e.g. 15/20 vs 11/20), intervals (Wilson) or a Bayesian P(new better) — with 15/18 vs 11/17 that probability for the *old* policy is still ≈ 0.11, so 40 trials may not settle a 15–20 point gap (example part 4; part 3 shows ~20–24% reversal risk at 10–20 trials for a 10-point gap). Report failure modes with frequencies. If a cheap simulator exists, use it to screen many candidates first, but check its fidelity with MMRV/Pearson on policies with known real results before trusting its rankings (SI).

## Chinese terminology

| English | 中文 | note |
|---|---|---|
| embodied agent / embodied AI | 具身智能体 / 具身人工智能 | `embodied-cognition-history` uses 具身 |
| closed-loop evaluation | 闭环评测 | as in behavior-cloning |
| episode / trial | 回合 / 试验（试次） | 回合 widely used in zh |
| success rate | 成功率 | |
| stop action ('DONE') | 停止动作（DONE） | |
| geodesic distance / shortest-path distance | 测地距离 / 最短路径距离 | |
| PointGoal / ObjectGoal / AreaGoal | 点目标 / 物体目标 / 区域目标导航（保留英文名） | |
| SPL (Success weighted by Path Length) | 路径长度加权成功率（SPL） | |
| success threshold τ | 成功阈值 τ | |
| body width | 机体宽度 | |
| prior exposure / exploration budget | 事先接触 / 探索预算 | |
| digital twin | 数字孪生 | |
| real-to-sim evaluation | 真实到仿真评测（real-to-sim） | opposite of 仿真到现实 |
| proxy metric | 代理指标 | |
| Pearson correlation / Spearman rank correlation | 皮尔逊相关系数 / 斯皮尔曼秩相关 | 皮尔逊 used once in zh |
| rank violation / MMRV | 排序违背 / 平均最大排序违背（MMRV） | |
| validation MSE | 验证集均方误差 | |
| initial conditions | 初始条件 | |
| A/B testing, blind, interleaved | A/B 测试、盲评、交错执行 | |
| Wilson interval | Wilson 区间 | as in confidence-intervals (keeps English name) |
| bootstrap interval | Bootstrap 区间 | bootstrap article keeps English |
| Bayesian A/B analysis, uniform prior | 贝叶斯 A/B 分析、均匀先验 | |
| failure mode | 失败模式 | |
| Signal Temporal Logic (STL) | 信号时序逻辑（STL） | |
| generalist policy | 通用策略 | |

## Pitfalls for the writer

- **SPL thresholds differ:** Anderson's default is 2× body width (0.4 m in their SUNCG/MP3D scenarios); Habitat 2019 uses 0.2 m. SPL values from different benchmarks are not comparable.
- **SPL ≠ efficiency alone:** failures score 0 whatever the path; a successful path shorter than ℓ_i is capped at 1 by the max. Do not call SPL "path efficiency".
- **"Simulations are doomed to succeed"** is a quote that Anderson et al. attribute to their reference [5]; we did not read [5]. Say "a robotics saying quoted by Anderson et al.".
- **Habitat's learning-vs-SLAM result** concerns one SLAM implementation and one RL setup on PointGoal with GPS+compass; the authors explicitly disclaim intrinsic superiority. Do not generalise to "learning beats SLAM".
- **Habitat Table 2 numbers** were not read cell by cell; quote only the ranges and SLAM values stated in the prose (claims 17–18).
- **SIMPLER numbers** are per task and depend on the evaluation variant (Visual Matching vs Variant Aggregation); "about 1500 episodes" is from the Fig. 1 caption. Per-task trial counts were not read.
- **Kress-Gazit et al.** was read only via the HTML rendering through a summarising fetch with requested verbatim sentences; the "150/30 vs 110/60" reading as successes/failures is our interpretation. Our own computation reproduces their ≈ 0.11 for Example 6, which supports the reading for that example.
- **Kress-Gazit et al. do not name Wilson or Clopper–Pearson;** the Wilson interval in the example is our choice (link `confidence-intervals`).
- Example part 3 is exact binomial arithmetic for a hypothetical pair of policies, not a claim about any real robot.
- Fact cutoff: do not describe benchmarks or leaderboards after 2026-09-04; this article uses nothing newer than 2024.
