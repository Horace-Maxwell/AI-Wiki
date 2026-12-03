# sensor-fusion — research fact sheet (batch 016)

Catalogue: `sensor-fusion|传感器融合|Sensor fusion` (robotics volume, `src/data/catalogue.txt` line 797).
Researched 2026-12-03 by a Claude research subagent. Fact cutoff 2026-09-04 (sources: 2001 lecture notes and a 2023 arXiv paper; nothing time-sensitive).

## Scope

**This article answers:** what (multi-)sensor data fusion is, how probabilistic fusion works under conditional independence (independent likelihood pool), the centralised multi-sensor Kalman options (group-sensor, sequential, information/inverse-covariance form where contributions add), why fusing *estimates* differs from fusing *measurements* (track-to-track fusion; correlated errors through a common prediction or process model), what goes wrong when correlation is ignored (double counting, overconfidence, divergence; "rumour propagation" in networks), the optimal linear fusion of two estimators with known cross-covariance (Bar-Shalom–Campo form), and conservative fusion with unknown cross-covariance (covariance intersection, CI; its optimality results and its cost). Architectures (centralised, hierarchical, decentralised) briefly.

**Belongs to neighbours (name by ID, do not cover in depth):**
- `state-estimation` (this batch) — Bayes filter, interoceptive vs exteroceptive sensors.
- `kalman-filter`, `extended-kalman-filter` (this batch) — KF/EKF equations; here only their multi-sensor use.
- `particle-filter` (this batch) — non-Gaussian fusion; one line.
- `slam`, `localization`, `occupancy-maps` (this batch) — applications; occupancy grids integrate sonar + stereo (pointer only).
- `object-tracking` (published) — tracking and data association; multi-target data association is not taught here.
- `gaussian`, `covariance-correlation`, `bayes-theorem` (published) — prerequisites.
- `bayesian-decision-theory` (catalogue) — level 3–4 decision making; not covered.

## Kind and level

- kind: `concept`
- level: `intermediate`

## Sources actually read

| id | what |
|---|---|
| `durrant-whyte-multisensor-data-fusion-notes-2001-scoped-016` | H. Durrant-Whyte, *Multi-Sensor Data Fusion*, course notes, Australian Centre for Field Robotics, University of Sydney, Version 1.2, 22 January 2001 (154 pp.; PDF hosted on a university course page, mit.bme.hu). Page numbers = printed page numbers (= PDF page numbers). Read: contents pp. 2–3; §1 and §1.1 pp. 4–6; §2.2.2 pp. 14–17 (data fusion using Bayes, independent likelihood pool, eqs. 16–20, Fig. 1); §3.2 opening pp. 70–71; §3.2.4 pp. 81–83 opening (correlated innovations, eqs. 168–170); §3.2.5 pp. 87–91 (track-to-track fusion, eqs. 187–209, Fig. 22); §3.3 opening p. 91; §4.2.1 pp. 112–113 (information filter definitions, eqs. 229–235); §4.2.3 pp. 118–119 (information filter in multi-sensor estimation, eqs. 260–263); §4.4.2 pp. 131–135 (common/redundant information, eqs. 308–311, footnote 13). |
| `cros-split-covariance-intersection-2023-scoped-016` | C. Cros, P.-O. Amblard, C. Prieur, J.-F. Da Rocha, "Optimality of Split Covariance Intersection Fusion", arXiv:2307.14741v1, 27 July 2023 (math.OC; no venue listed). Read: pp. 1–6 (abstract; §1 introduction; §2 background: optimal linear fusion eqs. 1–3, admissible set eq. 4, conservative bound and problem eq. 5, Fig. 1, CI eqs. 6a–6b and its optimality literature, bounded-correlation set eq. 7) and the reference list entries [5], [6], [8], [14]–[16], [28], [29]. Not read: §2 beyond p. 6, §§3–8 (the SCI optimality proof). |

Not read (cite only through the sources above, as "reported by"): Julier & Uhlmann 1997 ACC paper introducing CI (no open copy found); Bar-Shalom & Campo 1986; Chen, Arambel & Mehra 2002; Reinhardt et al. 2015; Durrant-Whyte & Henderson's Springer Handbook chapter (paywalled); Bar-Shalom's books.

## Key claims

Abbreviations: DW = `durrant-whyte-multisensor-data-fusion-notes-2001-scoped-016`; CR = `cros-split-covariance-intersection-2023-scoped-016`.

1. Durrant-Whyte defines data fusion as combining information from several sources to give a robust and complete description of an environment or process of interest. [DW p. 4, §1]
2. Fusion is often divided into four levels; levels 1–2 concern numerical estimates of track, identity and state (probability theory, Kalman filtering), levels 3–4 extract decisional knowledge (situation awareness); Durrant-Whyte calls this hierarchy arbitrary and inappropriate for many autonomous systems. [DW p. 4]
3. The essential components of a fusion problem are the state of nature x, an observation model linking observations z to x, and a decision rule mapping observations to states. [DW pp. 5–6, §1.1]
4. He names modelling uncertainty in the state and observation processes as the most important problem in data fusion, and estimation as the single most important problem in sensor data fusion. [DW p. 6]
5. Bayes' theorem can fuse several sources directly, but the joint likelihood P(z₁,…,z_n | x) is usually unknown; assuming the sources are conditionally independent given the true state gives P(x | Z) ∝ P(x) ∏ P(z_i | x), the independent likelihood pool. [DW pp. 14–15, eqs. 16–19]
6. Conditional independence is usually reasonable because the state is the main thing the sources share; unconditional independence would make the sources useless for learning about x; exceptions arise when sensing affects the environment. [DW p. 15]
7. Three centralised multi-sensor Kalman approaches: treat all sensors as one sensor with a large observation model (group-sensor; limited to few sensors), incorporate observations sequentially (needs a new prediction and gain for each observation), or derive explicit equations for combining many simultaneous observations — more naturally written in information form. [DW p. 70, §3.2]
8. Simultaneous innovations from different sensors are correlated because they share a common prediction (off-diagonal terms H_i P H_jᵀ); ignoring this and summing individually weighted innovations double counts the prediction and implies far more confidence than warranted; forgetting factors are, in Durrant-Whyte's words, domain-specific hacks. [DW pp. 81–82, §3.2.4, eqs. 168–169]
9. The information filter uses the information state ŷ = P⁻¹x̂ and information matrix Y = P⁻¹; it is mathematically identical to the Kalman filter; an observation contributes i(k) = Hᵀ R⁻¹ z and I(k) = Hᵀ R⁻¹ H. [DW pp. 112–113, eqs. 229–235]
10. In information form, contributions from conditionally independent sensors at the same time simply add, which is algebraically equivalent to the full all-sensor Kalman update; this mirrors summing log-likelihoods in Bayes' theorem. [DW pp. 118–119, eqs. 260–263]
11. Track-to-track fusion combines estimates (tracks) produced by local Kalman filters at sensor sites, as opposed to "scan" fusion of observations; advantages are local availability of tracks and lower communication rate, at the cost of complexity. [DW pp. 87–88, §3.2.5, Fig. 22]
12. A commonly used track fusion rule is the variance-weighted average x̂_T = P_T Σ P_i⁻¹ x̂_i with P_T = (Σ P_i⁻¹)⁻¹. [DW p. 89, eqs. 196–197]
13. But two tracks of the same target are correlated through a common prediction error from the common process model, so a simple weighted sum is not correct in general; the cross-covariance obeys P_ij(k|k−1) = F P_ij(k−1|k−1) Fᵀ + G Q Gᵀ and P_ij(k|k) = (1 − W_i H_i) P_ij(k|k−1) (1 − W_j H_j)ᵀ. [DW pp. 89–90, eqs. 199–201]
14. With the cross-covariance known, the fused track is x̂_T = x̂_i + (P_i − P_ij)(P_i + P_j − P_ij − P_ijᵀ)⁻¹(x̂_j − x̂_i) and P_T = P_i − (P_i − P_ij)(P_i + P_j − P_ij − P_ijᵀ)⁻¹(P_i − P_ij)ᵀ. [DW pp. 90–91, eqs. 204–209]
15. Optimal linear fusion of two estimators was first derived by Bar-Shalom and Campo (1986) and needs the cross-covariance C_AB; it is the minimum in the Loewner order over all unbiased linear fusions; with C_AB = 0 the fused precision is the sum of the precisions (information form of the Kalman filter). [CR pp. 2, 4, eq. 3; ref. [6] p. 22]
16. In distributed or cooperative systems cross-covariances are hard to compute; simply assuming the estimators uncorrelated can underestimate the error, and assuming any particular cross-covariance has the same problem. [CR pp. 1–2]
17. A conservative fusion returns a bound B_F that is at least the true fused covariance for every admissible cross-covariance; without extra information the admissible set contains every C_AB that makes the joint covariance positive semi-definite. [CR p. 4, eqs. 4–5]
18. Covariance intersection (introduced by Julier and Uhlmann, ACC 1997, ref. [14]) sets B⁻¹ = ω C_A⁻¹ + (1 − ω) C_B⁻¹ and B⁻¹x̂ = ω C_A⁻¹x̂_A + (1 − ω) C_B⁻¹x̂_B with ω ∈ [0, 1]: a convex combination of precision matrices; the name comes from the bound's ellipsoid circumscribing the intersection of the two covariance ellipsoids. [CR p. 6, eqs. 6a–6b]
19. CI is conservative over the whole admissible set; ω must be optimised for a chosen cost, and different costs (trace vs determinant) generally give different bounds. [CR p. 6]
20. Cros et al. report that CI gives the optimal bound for fusing two estimators without further assumptions — first shown for the trace cost (Chen et al. 2002) and extended to any increasing cost (Reinhardt et al. 2015). [CR pp. 2, 6]
21. CI is very conservative because it allows fully correlated errors; when errors are known to have an uncorrelated component, split covariance intersection (SCI) gives tighter bounds; Cros et al. prove SCI optimal for two estimators under that assumption. SCI has been applied to SLAM, cooperative localisation and cooperative perception. [CR abstract p. 1; pp. 2–3]
22. In decentralised networks the key step is identifying common information so it is not used twice; redundant information can cause bias, overconfidence and divergence (footnote: "rumour propagation"); in tree-connected networks the common information is what neighbours exchanged previously, but in networks with multiple cycles it cannot be found from one link's history. [DW pp. 131–135, §4.4.2, eqs. 308–311, footnote 13]
23. When models are strongly nonlinear, discontinuous, skewed or multi-modal, the Kalman filter may be the wrong fusion algorithm; Durrant-Whyte advises returning to Bayes' theorem (e.g., likelihood or particle methods). [DW p. 91, §3.3]

## Equations (identical in both languages)

Independent likelihood pool:
$$P(x\mid z_1,\dots,z_n)=\frac{P(x)\prod_{i=1}^{n}P(z_i\mid x)}{P(z_1,\dots,z_n)}$$
Information-form fusion of independent estimates or sensors:
$$P_F^{-1}=P_A^{-1}+P_B^{-1},\qquad \hat x_F=P_F\left(P_A^{-1}\hat x_A+P_B^{-1}\hat x_B\right)$$
Optimal fusion with known cross-covariance $C_{AB}$:
$$\hat x_F=\hat x_A+(C_A-C_{AB})R^{-1}(\hat x_B-\hat x_A),\qquad C_F=C_A-(C_A-C_{AB})R^{-1}(C_A-C_{AB})^\top,\qquad R=C_A+C_B-C_{AB}-C_{AB}^\top$$
Covariance intersection:
$$B^{-1}=\omega C_A^{-1}+(1-\omega)C_B^{-1},\qquad B^{-1}\hat x_F=\omega C_A^{-1}\hat x_A+(1-\omega)C_B^{-1}\hat x_B,\qquad \omega\in[0,1]$$

Symbols: x state; z_i observation of source i; x̂_A, x̂_B two estimates with error covariances C_A (= P_A), C_B (= P_B); C_AB cross-covariance of their errors; R covariance of the difference x̂_B − x̂_A; x̂_F fused estimate, C_F its covariance (= P_F in the independent case); B CI covariance bound; ω CI weight.

Consistency diagnostic used in the example (our addition, a standard identity, not from the two sources): if error e has covariance C and the filter claims P, then E[eᵀ P⁻¹ e] = tr(P⁻¹C), which equals the state dimension n exactly when P = C; the example reports this mean "NEES" (normalised estimation error squared).

## Worked example (`example.py`, output in `example.stdout.txt`)

Original synthetic fusion of two estimates of a 2-D state (numpy only; seeded `default_rng(16)`; 200,000 Monte Carlo samples; ~0.7 s; identical output under numpy 1.26.4 and 2.x). Each estimate's error = a shared component c ~ N(0, 1.5 I) + an independent part: A gets diag(0.5, 3.5), B gets diag(3.5, 0.5). So C_A = diag(2, 5), C_B = diag(5, 2), true C_AB = 1.5 I. The setup is symmetric, so CI's trace-optimal ω is 0.5 and its gains equal the naive gains; only the claimed covariance differs.

1. Covariances printed as above.
2. Claimed vs actual (per axis; traces in brackets):
   - **naive** (assumes C_AB = 0): claimed 1.4286 [2.8571], actual 2.0408 [4.0816] (Monte Carlo trace 4.0790), mean NEES 2.855 (should be 2.0), claimed ≥ actual: False → overconfident.
   - **optimal, C_AB known** (Bar-Shalom–Campo form): claimed = actual 1.9375 [3.8750] (MC 3.8716), mean NEES 1.998, consistent and smallest.
   - **CI, ω = 0.500**: claimed 2.8571 [5.7143], actual 2.0408 [4.0816] (MC 4.0790), mean NEES 1.428, claimed ≥ actual: True → conservative.
3. **CI bound holds for all admissible correlations:** over a 41 × 41 grid of diagonal cross-covariances from −1 to +1 times √(C_A,ii C_B,ii), min eigenvalue of (CI bound − actual) = 0.1378 ≥ 0. For the naive bound over equal-diagonal cross-covariances the minimum is −1.2907 (overconfident for positive correlation).
4. **Price of CI when errors are truly independent** (C_A = diag(0.5, 3.5), C_B = diag(3.5, 0.5), C_AB = 0): optimal trace 0.8750, CI trace 1.7500 (ω = 0.500) — CI's bound is twice as large here.
5. **Double counting / rumour:** two nodes start with the same estimate (variance 1) and repeatedly fuse each other's estimate with no new data. Naive claimed variance 0.5000, 0.2500, 0.1250, 0.0625, 0.0312 after rounds 1–5 while the actual error variance stays 1.0000; CI stays at 1.0000 (fusing an estimate with itself by CI returns the same covariance for any ω).

Hand checks: naive per axis 1/(1/2 + 1/5) = 10/7 = 1.4286; gains 5/7, 2/7; actual (5/7)²·2 + (2/7)²·5 + 2·(5/7)(2/7)·1.5 = 100/49 = 2.0408. Optimal: R = 2 + 5 − 3 = 4, C_F = 2 − 0.5²/4 = 1.9375. CI: 1/(0.5/2 + 0.5/5) = 1/0.35 = 2.8571.

## Exercises (with worked answers)

1. **Understanding.** Durrant-Whyte says observations should be conditionally, not unconditionally, independent. Explain the difference and why only the first is reasonable.
   *Answer:* Unconditional independence P(z₁, …, z_n) = ∏ P(z_i) would mean each observation tells nothing about the others — and hence nothing about the common state x; such sources would be useless for estimating x (DW p. 15). Conditional independence P(z₁, …, z_n | x) = ∏ P(z_i | x) says that once x is fixed, the remaining errors are unrelated, which is plausible when x is the only thing the sensors share. It fails when sensors share other causes (same mounting vibration, same prior, same process model) — exactly the correlated cases in the example.

2. **Hand calculation (scalar).** Two estimates of a distance: x̂_A = 10.0 m with variance 4, x̂_B = 12.0 m with variance 1. (a) Fuse assuming independence. (b) Fuse with known error covariance C_AB = 0.5. (c) What does trace-optimal CI do in this scalar case?
   *Answer:* (a) P_F = 1/(1/4 + 1) = 0.8; x̂_F = 0.8·(10/4 + 12/1) = 0.8·14.5 = 11.6 m. (b) R = 4 + 1 − 2·0.5 = 4; x̂_F = 10 + (4 − 0.5)/4·(12 − 10) = 10 + 1.75 = 11.75 m; C_F = 4 − 3.5²/4 = 4 − 3.0625 = 0.9375 (larger than 0.8: correlation means less new information). (c) B(ω) = 1/(ω/4 + (1 − ω)/1) is minimised at ω = 0, giving B = 1 and x̂_F = 12.0: in one dimension CI just keeps the better estimate — it never claims a variance below the smaller input variance.

3. **Boundary / counterexample.** "Fusing more estimates can never hurt, because the fused variance is always smaller." Give two counterexamples from the example.
   *Answer:* (i) Part 2: with a shared error, naive fusion claims variance 1.4286 per axis, but the actual error variance is 2.0408 (mean NEES 2.855 instead of 2.0) — the claimed reduction is partly fictitious; the correct (optimal) answer 1.9375 is a much smaller improvement over the best single-axis input (2.0). (ii) Part 5: two nodes re-fusing each other's estimate halve the claimed variance every round (0.0312 after five rounds) though no new data arrived and the actual variance stays 1.0 — the decentralised "common information" problem (DW pp. 131–135). Overconfident covariances then make later filters reject correct measurements or weight them too little.

4. **Transfer / method choice.** Pick a fusion rule: (a) one robot feeding wheel odometry and GPS measurements into one filter, noises independent; (b) two vehicles exchanging their own pose estimates over a mesh radio network with loops, no bookkeeping of shared history; (c) two trackers on one platform with a known common process model where the cross-covariance can be propagated; (d) dozens of sensors reporting at the same instant to one computer.
   *Answer:* (a) Centralised (scan) fusion in one Kalman/EKF: each measurement enters through its own observation model; independence is a property of the noises, so the standard update is correct (`kalman-filter`). (b) Covariance intersection (or SCI if an independent component is known): cross-correlations are unknown and loops cause rumour propagation; CI is conservative for any correlation (CR p. 6; DW pp. 134–135). (c) Track-to-track fusion with the propagated cross-covariance (DW eqs. 200–201, 208–209) = the Bar-Shalom–Campo optimal rule (CR eq. 3). (d) Information filter: contributions Hᵀ R⁻¹ z and Hᵀ R⁻¹ H simply add (DW pp. 118–119), avoiding the correlated-innovation problem of summing per-sensor Kalman gains (DW p. 82).

## Chinese terminology

| English | Chinese | note |
|---|---|---|
| sensor fusion / data fusion / multi-sensor data fusion | 传感器融合 / 数据融合 / 多传感器数据融合 | catalogue |
| state of nature / observation model / decision rule | 自然状态 / 观测模型 / 决策规则 | |
| conditional / unconditional independence | 条件独立 / 无条件独立 | |
| independent likelihood pool | 独立似然池 | new, gloss English |
| centralised / hierarchical / decentralised fusion | 集中式 / 分层式 / 分散式融合 | |
| group-sensor / sequential-sensor method | 组合传感器法 / 顺序传感器法 | new |
| innovation | 新息 | standard |
| information filter / information state / information matrix | 信息滤波器 / 信息状态 / 信息矩阵 | 信息矩阵 existing |
| track-to-track fusion / scan fusion | 航迹–航迹融合 / 量测（扫描）融合 | new |
| cross-covariance | 交叉协方差 | existing (4 zh articles) |
| double counting / common information | 重复计入 / 公共信息 | |
| rumour propagation | 谣言传播 | footnote term |
| optimal linear fusion | 最优线性融合 | |
| conservative (consistent) bound | 保守（一致）上界 | |
| covariance intersection (CI) | 协方差交叉（CI） | new; keep "CI" |
| split covariance intersection (SCI) | 分裂协方差交叉（SCI） | new |
| precision matrix | 精度矩阵 | existing |
| Loewner order | 勒夫纳序 | |
| normalised estimation error squared (NEES) | 归一化估计误差平方（NEES） | example only |
| overconfident | 过度自信 | existing |

## Pitfalls for the writer

- **CI's inventors and the 1997 paper were not read**; say "introduced by Julier and Uhlmann (1997), as described by Cros et al." The optimality statements (Chen et al. 2002; Reinhardt et al. 2015) are *reported* by Cros et al.; attribute.
- **Durrant-Whyte notes are lecture notes (2001)**, not the Springer Handbook chapter; cite as course notes, with printed pages.
- **"Optimal" means optimal among linear unbiased fusions with known second moments** (CR p. 4); do not extend to nonlinear estimators.
- **Symmetric example:** CI and naive give the same *estimate* here (ω = 0.5); in asymmetric cases the estimates differ too. Do not claim CI always produces the naive point estimate.
- **CI in 1-D** degenerates to picking the better input (exercise 2c) — a property of the trace/variance cost in one dimension, worth stating carefully.
- **NEES** is our diagnostic, not a claim from the sources.
- **Independence of measurement noises is not the issue in a single centralised filter**; the correlation problem arises when fusing *estimates* that share a prediction, process noise or prior, and among simultaneous innovations if they are combined as if independent (DW p. 82).
- Do not reproduce Durrant-Whyte's 1-4 level model as a universal standard — he himself calls it arbitrary.
- Do not teach multi-target data association (nearest neighbour, PDAF, MHT) — only a pointer to `object-tracking`.
