# extended-kalman-filter — research fact sheet (batch 016)

Catalogue: `extended-kalman-filter|扩展卡尔曼滤波|Extended Kalman filtering` (robotics volume, `src/data/catalogue.txt` line 785).
Researched 2026-12-03 by a Claude research subagent. Fact cutoff 2026-09-04. Sources: Särkkä 2013, Barfoot 2017 (2022 compile), Welch & Bishop TR 95-041 (2004 revision), Labbe repository at a 2024 commit. Nothing time-sensitive.

## Scope

**This article answers:** how the Kalman filter is extended to nonlinear dynamic and measurement models by first-order Taylor linearisation about the current estimate; what exactly is approximated (a Gaussian pushed through a nonlinearity); the additive-noise and non-additive-noise forms with their Jacobians; why the EKF has no optimality or convergence guarantee (operating point = estimate, not truth), and how it fails (bias, inconsistency/overconfidence, divergence, multimodality it cannot represent, unobservability); practical hygiene (propagating the mean with the nonlinear f and h, angle wrapping of innovations, Jacobian errors); the iterated EKF (IEKF) and its MAP interpretation; second-order EKF by name; where it sits relative to sigma-point/unscented filters and particle filters; its history (Schmidt, NASA Ames, Apollo).

**Belongs to neighbours (link, do not re-teach):**
- `kalman-filter` (this batch) — the linear KF equations, gain, Joseph form, NEES definition and chi-square reading, steady state; the EKF article should say "same update equations with Jacobians" and link, not re-derive the KF.
- `state-estimation` (this batch) — Bayes filter, why exact filtering is intractable for nonlinear models, observability rank test.
- `particle-filter` — sample-based alternative for multimodal / strongly nonlinear problems; pointer only.
- UKF / sigma-point filters — no separate catalogue topic found; mention by name with Särkkä/Barfoot/Labbe pointers, do not teach the unscented transform.
- `localization`, `slam`, `sensor-fusion` — the EKF is used there (Labbe's landmark-localisation chapter; Barfoot's history), but do not teach EKF-SLAM or map management.
- `jacobian`, `taylor-expansion` (published) — prerequisites; reuse.
- `map-estimation` (published) — IEKF corresponds to a MAP estimate of the correction step.

## Kind and level

- kind: `concept`
- level: `advanced` (topic-guides vocabulary: beginner | intermediate | advanced)

## Sources actually read

| id | what |
|---|---|
| `sarkka-bayesian-filtering-smoothing-2013-scoped-016` | Särkkä, *Bayesian Filtering and Smoothing* (CUP 2013), author PDF, printed pages. For this topic: Ch. 5 opening p. 64; §5.1 pp. 64–69 (eqs. 5.1–5.23, Algorithms 5.1–5.3); §5.2 pp. 69–75 (eqs. 5.24–5.50, Algorithms 5.4–5.6, advantages/disadvantages paragraph p. 72, Example 5.1 pendulum with Fig. 5.1); opening of §5.3 pp. 75–77 (statistical linearisation, skimmed); §13.1 pp. 204–205. |
| `barfoot-state-estimation-robotics-scoped-016` | Barfoot, *State Estimation for Robotics* (CUP 2017; 2022 author compile), printed pages. For this topic: §4.2.2 end and §4.2.3 pp. 100–103 (EKF history with Schmidt margin note, derivation eqs. 4.21–4.32, "no guarantee" paragraph); §4.2.4 end p. 105 (p. 104 not read); §4.2.5 pp. 105–106 (IEKF eqs. 4.38–4.46); §4.2.6 pp. 106–107 (IEKF is MAP, footnote 6, Fig. 4.7); §4.2.7 opening p. 107 (three ways to pass PDFs through nonlinearities, footnote 7). |
| `welch-bishop-kalman-intro-scoped-016` | Welch & Bishop, TR 95-041 (2004 update), §2 "The Extended Kalman Filter" pp. 7–11 (eqs. 2.1–2.18, Jacobians A, W, H, V, "fundamental flaw" paragraph p. 8, Tables 2-1/2-2, Fig. 2-1, observability remark p. 11). (§1 and §3 read for `kalman-filter`.) |
| `labbe-kbfp-scoped-016` | Labbe, *Kalman and Bayesian Filters in Python*, commit `04b2bea802321086effbd99402fc13c893d11110`, CC BY 4.0 text. `11-Extended-Kalman-Filters.ipynb` markdown cells 4–7 (intro, linearising the KF, EKF vs KF equation table, use of f and h for propagation/residual), 8–11 (radar example set-up), 38–59 (robot localisation with range-and-bearing landmarks: measurement model, R, implementation notes, bearing residual wrapping in cell 46, effect of fewer landmarks in cells 53–57, discussion cell 59), 60–64 (UKF vs EKF, x³ example). |

Not read: Jazwinski 1970; Maybeck; McGee & Schmidt 1985; Julier & Uhlmann; Bar-Shalom; Simon 2006; Thrun et al.; Barfoot §4.2.4 detail, §4.2.8–4.2.9, §4.3 onward; Särkkä §5.3–5.5 detail and Ch. 6 onward (except §13.1).

## Key claims

Abbreviations: S = `sarkka-bayesian-filtering-smoothing-2013-scoped-016`; B = `barfoot-state-estimation-robotics-scoped-016`; WB = `welch-bishop-kalman-intro-scoped-016`; L = `labbe-kbfp-scoped-016`.

**Idea and model**
1. When the dynamic or measurement model is nonlinear the Kalman filter is not appropriate, but the filtering distributions can often be approximated by Gaussians; the EKF forms this Gaussian approximation by Taylor-series linearisation. [S Ch. 5 opening p. 64; §5.2 p. 69, eq. (5.25)]
2. Welch & Bishop: a Kalman filter that linearises about the current mean and covariance is called an extended Kalman filter. [WB p. 7] Barfoot: constraining the belief to be Gaussian, assuming Gaussian noise and linearising the motion and observation models to carry out the Bayes-filter integral gives the EKF; the name means the extension of the KF to nonlinear systems. [B p. 100 and footnote 5]
3. Additive-noise model: x_k = f(x_{k−1}) + q_{k−1}, y_k = h(x_k) + r_k with Gaussian q, r; f and h may depend on k. [S §5.2 p. 69, eq. (5.24)] General (non-additive) model: x_k = f(x_{k−1}, q_{k−1}), y_k = h(x_k, r_k). [S p. 71, eq. (5.37); WB p. 7, eqs. (2.1)–(2.2) with a control input u; B p. 101 notes additive noise is a special case of noise inside the nonlinearity]
4. Pushing x ~ N(m, P) through y = g(x): the exact density of y is non-Gaussian for all but linear g; the first-order Taylor approximation g(x) ≈ g(m) + G_x(m) δx gives mean ≈ g(m) and covariance ≈ G_x P G_xᵀ, and cross-covariance P G_xᵀ. [S §5.1 pp. 64–66, eqs. (5.2)–(5.10); Algorithm 5.1 p. 67]
5. EKF (additive noise): predict m_k⁻ = f(m_{k−1}), P_k⁻ = F_x P_{k−1} F_xᵀ + Q with F_x evaluated at m_{k−1}; update v_k = y_k − h(m_k⁻), S_k = H_x P_k⁻ H_xᵀ + R, K_k = P_k⁻ H_xᵀ S_k⁻¹, m_k = m_k⁻ + K_k v_k, P_k = P_k⁻ − K_k S_k K_kᵀ with H_x evaluated at m_k⁻. [S Algorithm 5.4 pp. 69–70, eqs. (5.26)–(5.27)]
6. The derivation repeats the KF derivation but replaces the exact Gaussian joint distributions by Taylor-based Gaussian approximations. [S pp. 70–71, eqs. (5.28)–(5.36)] Welch & Bishop derive the same update by writing a linear error process and a hypothetical second KF for the error, then show that second filter is unnecessary. [WB pp. 8–9, eqs. (2.5)–(2.13)]
7. Non-additive noise adds noise Jacobians: P_k⁻ = F_x P F_xᵀ + F_q Q F_qᵀ and S_k = H_x P⁻ H_xᵀ + H_r R H_rᵀ, all evaluated at the mean with zero noise. [S Algorithm 5.5 pp. 71–72, eqs. (5.38)–(5.43); WB Tables 2-1/2-2 p. 10 with W and V; B eqs. (4.25)–(4.26), (4.32) p. 101, 103]
8. Barfoot's two differences from the linear KF: the nonlinear models themselves propagate the mean, and Jacobians appear inside the effective noise covariances Q′ and R′. [B p. 103]
9. Labbe: the EKF does not change the KF's linear equations; it linearises at the current estimate, but in practice computes x̄ = f(x, u) (e.g. by numerical integration) and the residual z − h(x̄) with the nonlinear functions, because linearised propagation would add error. [L ch. 11 cells 5, 7]

**Limits and failure modes**
10. Welch & Bishop call it a fundamental flaw that the random variables are no longer normal after the nonlinear transformations; the EKF is an ad hoc estimator that only approximates the optimality of Bayes' rule by linearisation. [WB p. 8]
11. There is no guarantee that the EKF will perform adequately for a general nonlinear system; the main problem is that the linearisation point is the estimate's mean, not the true state, which can make the EKF diverge wildly, or (less dramatically, most often) be biased, inconsistent, or both. [B p. 103]
12. Särkkä: advantages — relative simplicity for its performance, linearisation is a familiar engineering tool; disadvantages — fails with considerable nonlinearities, allows only Gaussian noise (so no discrete-valued variables or strongly non-Gaussian models), needs differentiable models, and Jacobians may be impossible to compute or error-prone to program and debug. [S p. 72]
13. If, over all measurements, the mapping from state to measurement is not one-to-one, the filter will quickly diverge; Welch & Bishop say the process is then unobservable. [WB p. 11]
14. Labbe's landmark-localisation demo: with several range-and-bearing landmarks the estimate is good; with only two the estimate diverges after passing them and the covariance grows quickly; with one landmark the result is very bad. [L ch. 11 cells 51–57]
15. Bearing innovations must be wrapped: a measured 1° against a predicted 359° naively gives −358° instead of 2°. [L ch. 11 cell 46]
16. Labbe compares with the UKF: the UKF needs only the f and h functions, not Jacobians, and passes 2n + 1 sigma points rather than linearising at one point; in his x³ example the EKF's transformed mean is markedly inaccurate. [L ch. 11 cells 60–62]
17. Särkkä's Example 5.1: an EKF tracking a simple discretised pendulum (state angle and angular rate, measurement sin(angle) + noise) reached angle RMSE 0.12, much lower than the measurement-noise standard deviation 0.32. [S pp. 74–75, eqs. (5.48)–(5.50), Fig. 5.1]

**Variants**
18. Second-order EKF: keep the Hessian terms of the Taylor expansion, which adds ½ Σ e_i tr(F_xx⁽ⁱ⁾ P) to the predicted mean (and a matching covariance term). [S Algorithm 5.3 p. 68 and Algorithm 5.6 p. 73, eqs. (5.21)–(5.22), (5.44)–(5.47)]
19. Iterated EKF (IEKF): in the correction step, linearise h about an operating point x_op; with x_op = predicted mean this is the EKF; iterating x_op ← latest posterior mean until it stops changing, and computing the covariance once at the end, gives the IEKF. [B §4.2.5 pp. 105–106, eqs. (4.40)–(4.46)]
20. The IEKF mean corresponds to a local maximum of the full posterior, i.e. a MAP estimate — for the correction step at a single timestep; the EKF, not being iterated, can be far from any local maximum, and little can be said about its relation to the full posterior. [B §4.2.6 p. 106 and footnote 6] In Barfoot's exaggerated stereo-camera example the IEKF matches the MAP point while the EKF does not, and neither equals the posterior mean. [B p. 107, Fig. 4.7]
21. Other ways to pass a PDF through a nonlinearity: brute-force Monte Carlo, linearisation (EKF), and the sigma-point / unscented transformation. [B §4.2.7 opening p. 107] Särkkä groups Gaussian filters into Taylor-series EKFs, statistically linearised filters and unscented Kalman filters, and notes the UKF converges to the EKF in a suitable parameter limit. [S p. 64]
22. Welch & Bishop point to Julier et al.'s variant that preserves normal distributions through the nonlinear transformations (the unscented approach) as a response to the EKF's flaw. [WB p. 8]
23. Särkkä's practical advice: among Gaussian approximations, always start with an EKF (and its smoother), which have been used for over half a century; move to sigma-point methods if the EKF does not work; both families can have error estimates inconsistent with actual errors; more complicated filters are not guaranteed to do better; if theoretical exactness is required or Gaussian approximations fail, go to particle methods. [S §13.1 pp. 204–205]

**History**
24. Barfoot: shortly after Kalman's 1960 paper, Stanley F. Schmidt of NASA Ames Research Center and his team adapted the filter for spacecraft navigation: they extended it to nonlinear motion and observation models, linearised about the best current estimate, and reformulated it into separate prediction and correction steps; the EKF was a key tool for estimating spacecraft trajectories on the Apollo program. [B p. 100, citing McGee & Schmidt 1985]
25. The EKF was sometimes called the Schmidt–Kalman filter, a name that fell out of use because of confusion with a later Schmidt contribution for unobservable biases; Schmidt also worked on square-root formulations, and his popularisation inspired Charlotte Striebel's work leading to the RTS smoother. [B pp. 100–101]
26. Barfoot calls the EKF still the mainstay of estimation and data fusion in many circles, often effective for mildly nonlinear, non-Gaussian systems. [B p. 100] Labbe: it remains the most common nonlinear technique and the classic literature uses it. [L ch. 11 cell 4]

## Equations (identical in both languages)

Nonlinear additive-noise model:
$$x_k=f(x_{k-1})+q_{k-1},\quad q_{k-1}\sim\mathcal N(0,Q),\qquad y_k=h(x_k)+r_k,\quad r_k\sim\mathcal N(0,R)$$
Jacobians:
$$F_k=\left.\frac{\partial f}{\partial x}\right|_{x=m_{k-1}},\qquad H_k=\left.\frac{\partial h}{\partial x}\right|_{x=m_k^-}$$
EKF prediction:
$$m_k^-=f(m_{k-1}),\qquad P_k^-=F_k\,P_{k-1}F_k^\top+Q$$
EKF update:
$$v_k=y_k-h(m_k^-),\qquad S_k=H_k\,P_k^-H_k^\top+R,\qquad K_k=P_k^-H_k^\top S_k^{-1}$$
$$m_k=m_k^-+K_k\,v_k,\qquad P_k=P_k^--K_k\,S_k\,K_k^\top$$
First-order transform of a Gaussian (what the EKF assumes):
$$x\sim\mathcal N(m,P),\quad y=g(x)\ \Rightarrow\ \mathbb E[y]\approx g(m),\quad \operatorname{Cov}[y]\approx G\,P\,G^\top,\quad G=\left.\frac{\partial g}{\partial x}\right|_{x=m}$$
IEKF correction (iterate from x_op = m_k^- until x_op stops changing; then compute P once):
$$H_k=\left.\frac{\partial h}{\partial x}\right|_{x_{\mathrm{op}}},\quad K_k=P_k^-H_k^\top\left(H_kP_k^-H_k^\top+R\right)^{-1},\quad x_{\mathrm{op}}\leftarrow m_k^-+K_k\left(y_k-h(x_{\mathrm{op}})-H_k\,(m_k^--x_{\mathrm{op}})\right)$$
Range measurement used in the example (beacon b):
$$h(p)=\lVert p-b\rVert,\qquad \frac{\partial h}{\partial p}=\frac{(p-b)^\top}{\lVert p-b\rVert}$$

Symbols: f, h dynamic and measurement functions; F_k, H_k their Jacobians at the current mean (Barfoot writes F and G; Welch & Bishop A and H, with W and V for noise Jacobians); m, P mean and covariance (⁻ = predicted); v innovation; S innovation covariance; K gain; x_op linearisation (operating) point. The IEKF line is Barfoot's eq. (4.45c)/(4.46) rewritten in Särkkä's notation.

## Worked example (`example.py`, output in `example.stdout.txt`)

Original synthetic simulation, numpy only, fixed seeds (5 and 16), ~1.3 s; output identical under numpy 1.26.4 and 2.x. Three parts, all with range measurements r = ‖p − b‖ + noise.

**1. Linearisation error of one transform** (sensor at origin, prior mean (3, 4) so ‖m‖ = 5, covariance s²I, 400,000 Monte Carlo samples):

| s | linearised mean / std | Monte Carlo mean / std |
|---|---|---|
| 0.1 | 5.0000 / 0.1000 | 5.0011 / 0.1000 |
| 1.0 | 5.0000 / 1.0000 | 5.1020 / 0.9894 |
| 3.0 | 5.0000 / 3.0000 | 5.9964 / 2.6395 |

The first-order approximation ignores curvature: the true mean grows by about s²/10 (second-order term, see exercise 2) and the std is overstated at s = 3. Small prior spread relative to the curvature scale (here the distance 5) → linearisation is fine.

**2. One EKF correction vs the exact posterior** (prior N((3, 4), diag(4, 1)), one range y = 7, R = 0.01):
- H = [0.6, 0.8], S = 2.0900, K = [1.1483, 0.3828].
- EKF mean [5.2967, 4.7656], whose own range is 7.1250 (1.25 measurement standard deviations off the measured 7), covariance [[1.244, −0.9187], [−0.9187, 0.6938]].
- IEKF mean [5.3566, 4.4943] (range 6.9923) after 16 relinearisations.
- Grid posterior (1101 × 1101 grid, spacing 0.01): MAP (5.36, 4.49), mean [5.0397, 4.6168], covariance [[1.1463, −1.013], [−1.013, 1.0354]].
- Reading: the IEKF lands on the MAP point (Barfoot §4.2.6), the EKF lands on neither MAP nor mean, and the true posterior (a curved "banana" along the circle) has a different mean and a larger, differently shaped covariance than either Gaussian claims.

**3. Tracking with two range beacons at (−10, 0) and (10, 0)** (constant-velocity 2-D target, Δt = 1, q = 1e−5, σ_r = 0.1, truth starts from N((−8, 6, 0.4, 0), diag(1, 1, 1e−4, 1e−4)), 500 Monte Carlo runs × 40 steps; target stays at y ≈ 6 above the beacon baseline; state dimension 4, so a consistent filter has mean NEES ≈ 4 and ≈ 5% above 9.488):

| filter start | mean NEES | NEES k = 1 | NEES k = 40 | share > 9.488 | final position error (median) | claimed std (median) |
|---|---|---|---|---|---|---|
| true prior, EKF | 4.16 | 5.84 | 3.99 | 6.0% | 0.054 | 0.067 |
| mean y = 1, P₀ y-variance 16, EKF | 34.59 | 490.24 | 4.04 | 42.6% | 0.054 | 0.067 |
| same start, IEKF (10 iterations) | 3.96 | 3.96 | 3.99 | 4.9% | 0.054 | 0.067 |
| mirror start y = −6 (true P₀), EKF | 82490.76 | 14209.39 | 111129.89 | 100.0% | 11.800 | 0.067 |
| mirror start, IEKF | 82428.81 | 14048.76 | 111140.76 | 100.0% | 11.799 | 0.067 |

Reading: (a) correctly initialised, the EKF is close to consistent (slightly overconfident at the first step, 5.84 vs 4). (b) Started 5 units off with an honest, wide prior, the EKF's first corrections linearise at a poor point and it becomes badly overconfident (NEES 490 at k = 1) before recovering by k = 40; relinearising (IEKF) removes the problem. (c) Two range beacons cannot tell a point from its mirror image across the baseline; started on the wrong side, both EKF and IEKF converge to the mirror track — about 11.8 m wrong while claiming a 0.067 m standard deviation. This is not fixable by better linearisation: a single Gaussian cannot hold the two hypotheses (→ `particle-filter`), and is a case of the non-one-to-one measurement mapping Welch & Bishop warn about (p. 11).

Writer: label everything as a synthetic simulation; the EKF code is original, not Labbe's or Särkkä's.

## Exercises (with worked answers)

1. **Understanding.** The EKF propagates the mean with f(m) and computes the innovation with h(m⁻), but propagates the covariance with Jacobians. Why not use F m and H m⁻ for the mean too, and what is still approximated?
   *Answer:* f(m) and h(m⁻) are exact evaluations of the model at the current estimate, whereas F m and H m⁻ would add linearisation error to the mean (Labbe ch. 11 cell 7; Barfoot p. 103 lists this as a difference from the KF). The covariance has no exact closed form for a nonlinear map, so it is approximated by F P Fᵀ + Q and H P Hᵀ + R (Särkkä §5.1). Still approximated: (i) f(m) ≠ E[f(x)] in general (the mean of a transformed Gaussian is not the transformed mean — example part 1: 5.1020 vs 5.0000 at s = 1); (ii) the Gaussian shape itself (Welch & Bishop's "fundamental flaw", p. 8); (iii) the linearisation point is the estimate, not the truth (Barfoot p. 103).

2. **Hand calculation.** (a) Verify the example's correction step: prior N((3, 4), diag(4, 1)), y = 7, R = 0.01, sensor at the origin. (b) Using the second-order term of Särkkä's quadratic approximation, estimate E[‖x‖] for x ~ N((3, 4), s²I) and compare with the Monte Carlo values 5.1020 (s = 1) and 5.9964 (s = 3).
   *Answer:* (a) ‖m‖ = 5, H = mᵀ/‖m‖ = [0.6, 0.8]. S = 0.6²·4 + 0.8²·1 + 0.01 = 1.44 + 0.64 + 0.01 = 2.09. P Hᵀ = [2.4, 0.8], K = [2.4, 0.8]/2.09 = [1.1483, 0.3828]. Innovation 7 − 5 = 2, so m = (3 + 2.2967, 4 + 0.7656) = (5.2967, 4.7656). P = P⁻ − K S Kᵀ = diag(4, 1) − [2.4, 0.8]ᵀ[2.4, 0.8]/2.09: P₁₁ = 4 − 5.76/2.09 = 1.2440, P₁₂ = −1.92/2.09 = −0.9187, P₂₂ = 1 − 0.64/2.09 = 0.6938. Check: ‖(5.2967, 4.7656)‖ = 7.1250 ≠ 7 — the linear update overshoots the circle. (b) The Hessian of ‖x‖ at m is (I − u uᵀ)/‖m‖ with u = m/‖m‖, so tr(Hessian · s²I)/2 = s²(2 − 1)/(2·5) = s²/10. Second-order mean ≈ 5 + s²/10: 5.1 for s = 1 (Monte Carlo 5.1020, close) and 5.9 for s = 3 (Monte Carlo 5.9964; the second-order term captures most of the shift). The first-order EKF value is 5 in both cases.

3. **Boundary / counterexample.** "If the EKF goes wrong, iterate the update (IEKF) and it will be fixed." Give one case from the example where iteration fixes the problem and one where it cannot, and explain the difference.
   *Answer:* Fixes: start at y = 1 with an honest wide prior — EKF mean NEES 34.59 (490.24 at k = 1, 42.6% above 9.488) becomes 3.96 with 4.9% for the IEKF; the trouble was a poor linearisation point, and relinearising about the improving posterior mean (Barfoot §4.2.5) removes it. Cannot fix: the mirror start. Two range beacons give identical ranges for a point and its reflection across the baseline, so the posterior is bimodal; the IEKF finds a *local* MAP point (Barfoot §4.2.6), which is the wrong mode — final error 11.799 with claimed std 0.067. Any single-Gaussian filter will fail here; it needs either a better prior (information that rules out the mirror), an extra sensor that breaks the symmetry, or a multimodal representation such as a particle filter.

4. **Transfer / method choice.** Choose and justify: (a) a mildly nonlinear vehicle model with Gaussian noise and analytic Jacobians available; (b) a model whose Jacobian is unavailable or very error-prone to derive; (c) a robot that must keep several distinct position hypotheses (symmetric building, ambiguous landmarks); (d) a range-bearing sensor whose bearing passes through ±180°.
   *Answer:* (a) Start with the EKF (Särkkä §13.1; Barfoot p. 100), check consistency with NEES in simulation; try the IEKF if the measurement nonlinearity is strong. (b) A sigma-point/unscented filter, which needs only f and h (Labbe cell 60; Barfoot §4.2.7), or numerically checked Jacobians. (c) A Gaussian filter cannot represent several modes (example part 3); use a particle filter or another multimodal method (Särkkä §13.1, → `particle-filter`). (d) The EKF works but the bearing innovation must be wrapped into (−π, π] (Labbe cell 46); otherwise a near-zero true innovation appears as ±2π and wrecks the update.

## Chinese terminology

| English | Chinese | note |
|---|---|---|
| extended Kalman filter (EKF) | 扩展卡尔曼滤波（EKF） | catalogue |
| iterated extended Kalman filter (IEKF) | 迭代扩展卡尔曼滤波（IEKF） | |
| second-order EKF | 二阶扩展卡尔曼滤波 | |
| unscented Kalman filter / sigma points | 无迹卡尔曼滤波（UKF）/ sigma点 | |
| statistical linearisation | 统计线性化 | |
| linearisation / operating point | 线性化 / 线性化点（工作点） | 线性化 used in zh |
| Jacobian (matrix) | 雅可比矩阵 | catalogue `jacobian` |
| Hessian | Hessian矩阵（海森矩阵） | zh articles mostly keep "Hessian"; one uses 海森矩阵 |
| Taylor series expansion | 泰勒展开 | catalogue |
| first-order / second-order approximation | 一阶近似 / 二阶近似 | |
| additive noise / non-additive noise | 加性噪声 / 非加性噪声 | |
| motion model / measurement model | 运动模型 / 测量模型 | as state-estimation |
| innovation | 新息 | as kalman-filter |
| angle wrapping | 角度回绕（角度归一化） | |
| range / bearing | 距离 / 方位角 | |
| beacon / landmark | 信标 / 路标 | |
| divergence | 发散 | |
| consistency / overconfident | 一致性 / 过度自信 | |
| multimodal / mirror ambiguity | 多峰 / 镜像歧义 | |
| maximum a posteriori (MAP) | 最大后验（MAP） | catalogue `map-estimation` |
| posterior mean / mode | 后验均值 / 众数（峰值） | |
| Monte Carlo | 蒙特卡洛 | |
| particle filter | 粒子滤波 | catalogue |
| observability / unobservable | 可观测性 / 不可观测 | |

## Pitfalls for the writer

- **No optimality or convergence guarantee.** Barfoot p. 103 and Welch & Bishop p. 8 are explicit; do not call the EKF "optimal" or say it "converges" in general. Särkkä's pendulum RMSE 0.12 and our runs are single examples.
- **IEKF = MAP only for the correction step at one timestep** (Barfoot footnote 6), and only a *local* maximum. Do not say the IEKF gives the posterior mean, or the global MAP, or a full-trajectory MAP.
- **Mirror case is about multimodality, not linearisation.** Do not say the IEKF/UKF would fix it; the example shows the IEKF does not.
- **Welch & Bishop's divergence remark** links divergence to a non-one-to-one mapping over all measurements and calls it unobservable — their wording; don't turn it into a formal nonlinear-observability theorem (not in our sources).
- **Labbe's UKF comparison** is his single x³ example and general statement ("often perform better"); do not claim the UKF always beats the EKF. Särkkä says sigma-point methods can also be inconsistent.
- **History:** the Schmidt/NASA Ames/Apollo account and the "Schmidt–Kalman filter" naming are Barfoot's (p. 100, citing McGee & Schmidt 1985, which we did not read) — attribute them. Do not give a year for Schmidt's work.
- **"Extended" = extension to nonlinear systems** (Barfoot footnote 5).
- **Noise inside the nonlinearity:** the general EKF has noise Jacobians (W, V in Welch & Bishop; F_q, H_r in Särkkä; Q′, R′ in Barfoot). Our equations use the additive form; say so.
- **Second-order term** in exercise 2 uses Särkkä's quadratic approximation (Algorithm 5.3); the specific Hessian of the norm is our own calculation — present it as a worked derivation, not a quote.
- **Example numbers** come from synthetic simulations with chosen parameters (q = 1e−5, σ_r = 0.1, beacons at ±10). Do not generalise the 490 NEES figure.
- Do not re-teach the linear KF, the NEES derivation or the Bayes filter — link `kalman-filter` and `state-estimation`.
