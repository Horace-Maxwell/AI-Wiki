# kalman-filter — research fact sheet (batch 016)

Catalogue: `kalman-filter|卡尔曼滤波|Kalman filtering` (robotics volume, `src/data/catalogue.txt` line 784).
Researched 2026-12-03 by a Claude research subagent. Fact cutoff 2026-09-04. All sources are old (1960–2017 editions, a 2004 tech-report revision, a 2024 repository commit); nothing time-sensitive.

## Scope

**This article answers:** what the Kalman filter computes, under which model it is exact, how its five equations arise (Bayesian conditioning of Gaussians, least squares / MAP, gain optimisation, Kalman's orthogonal projections), how it relates to the batch least-squares solution, what its covariance means (consistency, NEES), what the steady-state filter and the Riccati equation are, how wrong Q and R show up, and what Kalman's 1960 paper actually contained.

**Belongs to neighbours (link, do not re-teach):**
- `state-estimation` (this batch, already written) — the probabilistic state-space model, the Bayes filter (Chapman–Kolmogorov prediction + Bayes update), observability matrix and rank test, filtering vs smoothing vocabulary, Wiener/Stratonovich/Jazwinski history. The KF article should open by saying "the Bayes filter of `state-estimation` has a closed form when everything is linear and Gaussian" and **not** repeat the general derivation or the observability rank test (one sentence + link is enough; detectability is new here).
- `extended-kalman-filter` (this batch) — linearisation for nonlinear models; one paragraph pointer only.
- `particle-filter`, `localization`, `slam`, `sensor-fusion` — not covered; one-line pointers.
- `lqr` (this batch) — the Riccati equation on the control side; KF is its dual (Kalman's Theorem 4). Mention duality, link, do not re-derive LQR.
- `gaussian`, `covariance-correlation`, `positive-definite`, `linear-regression`, `map-estimation` (published) — Gaussian conditioning, covariance algebra, least squares; reused, not re-taught.
- `object-tracking` (published) — uses a constant-velocity KF inside SORT/DeepSORT; related.
- RTS smoother: name only (Barfoot shows the KF equals the forward pass of the RTS smoother).
- Square-root/UD forms, information filter details, adaptive filtering, colored noise and state augmentation: name only.

## Kind and level

- kind: `concept`
- level: `intermediate`

## Sources actually read

| id | what |
|---|---|
| `kalman-1960-new-approach-scoped-016` | R. E. Kalman, "A New Approach to Linear Filtering and Prediction Problems", *Transactions of the ASME — Journal of Basic Engineering* 82 (Series D): 35–45, 1960. Read as the 2002 page-faithful retyped transcription by John Lukesh hosted by UNC (fetched via the Internet Archive copy of `cs.unc.edu/~welch/kalman/media/pdf/Kalman1960.pdf`, since the live UNC URL now returns 404). PDF page n = journal page 34 + n (the transcription keeps the original page breaks). Read: PDF pp. 1–2 (journal pp. 35–36: abstract, introduction, highlights (5)–(9), notation); PDF pp. 6–8 (journal pp. 40–42: summary of assumptions, Problem I eqs. (16)–(17), derivation eqs. (18)–(25), Theorem 3 eqs. (21), (23), (26)–(32), remarks (h)–(m), Problem II, Theorem 4, Table 1, remarks (n)–(o)); PDF p. 12 (transcriber's note). Skimmed PDF pp. 3–5 (Theorems 1–2, orthogonal projections, models for random processes). NOT read: PDF pp. 9–11 (examples, appendix, references) beyond keyword hits. |
| `welch-bishop-kalman-intro-scoped-016` | G. Welch & G. Bishop, "An Introduction to the Kalman Filter", UNC-Chapel Hill Dept. of Computer Science TR 95-041, updated 5 April 2004, `cs.unc.edu/techreports/95-041.pdf` (16 pp.). Read in full: pp. 1–7 (§1 discrete KF: model eqs. 1.1–1.4, a priori/a posteriori errors 1.5–1.6, gain 1.7–1.8 and its limits, probabilistic origins, Tables 1-1/1-2 eqs. 1.9–1.13, Fig. 1-2, tuning), pp. 7–11 (§2 EKF — used for the EKF topic), pp. 11–15 (§3 random-constant example), p. 16 references. |
| `sarkka-bayesian-filtering-smoothing-2013-scoped-016` | S. Särkkä, *Bayesian Filtering and Smoothing*, Cambridge University Press 2013 (IMS Textbooks 3); author's personal-use PDF `users.aalto.fi/~ssarkka/pub/cup_book_online_20131111.pdf`, printed page numbers. For this topic read §4.2 proof end and §4.3 (pp. 56–62: model eqs. 4.17–4.18, Theorem 4.2 eqs. 4.19–4.21, proof eqs. 4.22–4.29, square-root remark, Example 4.2 eqs. 4.30–4.31, Example 4.3 eqs. 4.32–4.33 and Fig. 4.5, orthogonal-projection remark) and §4.4 exercises (pp. 62–63). Same file also read for `extended-kalman-filter` (Ch. 5 pp. 64–77, §13.1 pp. 204–205). |
| `barfoot-state-estimation-robotics-scoped-016` | T. D. Barfoot, *State Estimation for Robotics*, Cambridge University Press 2017; author PDF "unofficial version compiled December 10, 2022" `asrl.utias.utoronto.ca/~tdb/bib/barfoot_ser17.pdf`, printed page numbers (printed = PDF − 16). For this topic read: end of §3.2 p. 58; §3.3.1 pp. 59 and 63 (pp. 60–62 skipped: block algebra); §3.3.2 pp. 63–68; §3.3.3 p. 68 (rest of §3.3.3 p. 69 not read); §3.3.4 p. 70 (start on p. 69 not read); §3.3.5–§3.3.6 pp. 70–72; §3.3.7 pp. 72–73; §5.1.1 pp. 152–153. Same file read for the EKF topic (§4.2.3–§4.2.7 opening, pp. 100–107). |
| `labbe-kbfp-scoped-016` | R. R. Labbe, *Kalman and Bayesian Filters in Python*, GitHub repository `rlabbe/Kalman-and-Bayesian-Filters-in-Python`, pinned commit `04b2bea802321086effbd99402fc13c893d11110` (2024-07-15). Text CC BY 4.0, code MIT (README "License" section). Read markdown cells of `08-Designing-Kalman-Filters.ipynb`: cells 53–67 (evaluating filter order; residual plots; "smug" filter, cell 67), cell 78, cells 112–115 (evaluating filter performance, NEES), cells 178 and 188 (nonlinearity, "black art"); and of `11-Extended-Kalman-Filters.ipynb` (EKF topic). No code copied. |

Not read: Kalman & Bucy 1961; Kalman 1960a (observability); Swerling; Maybeck; Grewal & Andrews; Bar-Shalom et al. (the NEES chi-square theory is cited by Labbe to Bar-Shalom; we did not read Bar-Shalom); Simon 2006; any chapter of the books not listed above.

## Key claims

Abbreviations: K60 = `kalman-1960-new-approach-scoped-016` (journal page numbers); WB = `welch-bishop-kalman-intro-scoped-016`; S = `sarkka-bayesian-filtering-smoothing-2013-scoped-016`; B = `barfoot-state-estimation-robotics-scoped-016`; L = `labbe-kbfp-scoped-016`.

**What it is and when it is exact**
1. The Kalman filter is the closed-form solution of the Bayesian filtering equations when the dynamic and measurement models are linear with additive Gaussian noise and the prior is Gaussian: x_k = A_{k−1} x_{k−1} + q_{k−1}, y_k = H_k x_k + r_k, q ~ N(0, Q), r ~ N(0, R), x₀ ~ N(m₀, P₀). [S §4.3 p. 56, eqs. (4.17)–(4.18)]
2. Under this model the predicted distribution, the filtering distribution and the measurement predictive distribution p(y_k | y_{1:k−1}) = N(H_k m_k⁻, S_k) are all exactly Gaussian, so the filter only has to carry a mean and a covariance. [S Theorem 4.2 p. 57, eq. (4.19)]
3. Prediction: m_k⁻ = A m_{k−1}, P_k⁻ = A P_{k−1} Aᵀ + Q. Update: innovation v_k = y_k − H m_k⁻, innovation covariance S_k = H P_k⁻ Hᵀ + R, gain K_k = P_k⁻ Hᵀ S_k⁻¹, m_k = m_k⁻ + K_k v_k, P_k = P_k⁻ − K_k S_k K_kᵀ; started from m₀, P₀. [S Theorem 4.2 p. 57, eqs. (4.20)–(4.21)]
4. Särkkä's proof forms the joint Gaussian of (x_{k−1}, x_k) and then of (x_k, y_k) and applies the Gaussian marginalisation and conditioning lemmas — no approximation enters. [S proof pp. 57–58, eqs. (4.22)–(4.29)] Barfoot likewise calls the linear-Gaussian KF a special case of the Bayes filter that needs no approximations. [B p. 68, footnote 19]
5. Welch & Bishop present the same filter as a predictor–corrector: "time update" equations project state and covariance forward; "measurement update" equations blend in the new measurement; they describe the filter as minimising the mean of the squared error. [WB p. 1 abstract; pp. 4–5, Fig. 1-1, Tables 1-1/1-2, eqs. (1.9)–(1.13)]
6. Gain limits: as R → 0 the gain tends to H⁻¹ (trust the measurement); as the a priori covariance P_k⁻ → 0 the gain tends to 0 (trust the prediction). [WB p. 3]

**Other derivations and the link to least squares**
7. Barfoot shows that the batch linear-Gaussian (weighted least-squares / MAP) solution is a smoother, and that it can be exactly factored into a forward and a backward recursive estimator; the forward one, made recursive, is the Kalman filter. [B §3.3.1 pp. 59, 63; §3.3.2 pp. 63–67]
8. The recursion works because the previous estimate and covariance {x̂_{k−1}, P̂_{k−1}} can stand in for all earlier data; Barfoot notes this uses the Markov property, which is valid for linear-Gaussian estimation. [B p. 64, eq. (3.107) and footnote 17]
9. Barfoot gives an inverse-covariance ("information") form, P̂_k⁻¹ = P̌_k⁻¹ + Cᵀ R⁻¹ C and P̂_k⁻¹ x̂_k = P̌_k⁻¹ x̌_k + Cᵀ R⁻¹ y_k, and the canonical gain form; he states these are identical to the forward pass of the Rauch–Tung–Striebel smoother. [B pp. 66–68, eqs. (3.117), (3.120)]
10. The same gain also results from choosing K to minimise the trace of the posterior error covariance written for an arbitrary gain, (1 − KC) P̌ (1 − KC)ᵀ + K R Kᵀ (the "Joseph form"). [B §3.3.4 p. 70, eqs. (3.131)–(3.135) and footnote 20; WB p. 3 describes the same trace-minimisation route]
11. Kalman's own 1960 derivation did not use Bayes' rule: he treated the optimal estimate as the orthogonal projection onto the linear manifold spanned by the observations. [K60 pp. 35–36 highlight (5); p. 40] Särkkä notes this route avoids explicit Gaussian assumptions (the KF is then the best linear unbiased estimator) but makes the extension to nonlinear models less direct. [S pp. 61–62]

**Properties: unbiasedness, consistency, steady state**
12. Error dynamics: with ě_k = x̌_k − x_k and ê_k = x̂_k − x_k, ê_k = (1 − K_k C) ě_k + K_k n_k; if E[ê₀] = 0 the estimator is unbiased for all k, and if E[ê₀ê₀ᵀ] = P̂₀ then E[ê_kê_kᵀ] = P̂_k for all k — the filter's covariance equals the true error covariance ("consistent"). [B §3.3.6 pp. 71–72, eqs. (3.136)–(3.141)]
13. These expectations are ensemble averages over many hypothetical runs, not time averages; within a single run the error need not be zero or decay to zero. [B p. 72]
14. For a linear system with Gaussian noise Barfoot calls the KF the best linear unbiased estimate and says its covariance sits at the Cramér–Rao lower bound. [B §3.3.5 p. 70; p. 72]
15. The covariance recursion does not depend on the measurements, so it can be run separately from the mean; using a constant steady-state gain for all steps gives the "steady-state Kalman filter". [B §3.3.5 p. 70, items (ii)–(iii)] With constant Q and R, P_k and K_k settle quickly and can be precomputed. [WB p. 6]
16. Time-invariant case: the steady-state prior covariance satisfies a discrete algebraic Riccati equation (DARE); it has a unique positive-semidefinite solution iff R > 0, Q ≥ 0, (A, V) is stabilizable with VᵀV = Q, and (A, C) is detectable (observable except that unobservable modes are stable); then the steady-state error dynamics are stable. Barfoot labels this a proof sketch following Simon (2006). [B §3.3.7 pp. 72–73, eqs. (3.142)–(3.145)]
17. Initial conditions m₀ (x̌₀) and P₀ must be supplied. [B p. 70 item (ii)] Welch & Bishop: choosing P₀ = 0 would make the filter believe its initial guess forever; almost any P₀ ≠ 0 lets it converge in their example. [WB p. 12]

**Tuning, mis-specification and checking**
18. R can usually be measured offline from sensor data; Q is harder because the process is not directly observed, and a crude process model can work if enough uncertainty is "injected" through Q; Q and R are often tuned, sometimes offline with system identification. [WB p. 6]
19. Welch & Bishop's random-constant example (true value −0.37727, 50 measurements with 0.1 V RMS noise, Q = 1e−5, P₀ = 1): with the true R = 0.01 the variance settles to about 0.0002 after 50 iterations; telling the filter R = 1 makes it slower but smoother; R = 0.0001 makes it follow the noisy measurements. [WB pp. 11–15, Figs. 3-1 to 3-4]
20. If the noises are not zero-mean (input or measurement bias), the KF estimate becomes biased and the filter underestimates the true error covariance, i.e. becomes inconsistent. [B §5.1.1 pp. 152–153, eqs. (5.1)–(5.10)]
21. The filter's P reports only the theoretical performance assuming the model is right; a mis-modelled filter can diverge while P keeps shrinking — Labbe calls this a "smug" (overconfident) filter and warns not to trust P alone. [L ch. 08 cells 67 and 78]
22. NEES: in simulation, with known truth, ε = x̃ᵀ P⁻¹ x̃ (x̃ = true − estimated state); for a correctly working filter it is chi-square distributed with n degrees of freedom, so its expected value is n (n = state dimension); Labbe credits the theory to Bar-Shalom. [L ch. 08 cell 112] (Labbe's informal phrasing "should be less than the dimension" is looser than "expected value n"; use "about n".)
23. Real sensors and process models rarely match the assumed linear-Gaussian model; the inexactness makes the filter suboptimal and in the worst case divergent; inflating Q or R masks some model error at the price of optimality. [L ch. 08 cells 112, 188]
24. Numerically, square-root forms of the covariance recursion are preferable to the plain covariance form. [S p. 58]
25. Särkkä's car-tracking example (4-D constant-velocity model, Δt = 1/10, position measurements with σ = 1/2): position RMSE 0.77 using measurements alone vs 0.43 for the Kalman filter. [S Example 4.3, pp. 59–61, Fig. 4.5]

**History (Kalman 1960)**
26. Kalman's paper appeared in *Transactions of the ASME — Journal of Basic Engineering* 82 (Series D), pp. 35–45, 1960; it was presented at the ASME Instruments and Regulators Conference (29 March – 2 April 1959) and received 24 February 1959 (Paper No. 59-IRD-11). [K60 p. 35, footnotes]
27. Kalman motivated it by limitations of existing Wiener-filter methods (impulse-response specification, poor fit to machine computation, new derivations for each generalisation) and modelled random signals as outputs of linear dynamic systems driven by white noise, described by first-order difference equations ("state" and "state transition"). [K60 p. 35, items (1)–(4), (6)]
28. His main result (Theorem 3) is a linear dynamic system whose state is the previous estimate and whose input is the newest measurement, plus recursions for the gain, the error transition matrix and the error covariance P*(t); the covariance obeys a nonlinear difference equation that plays the role of the Wiener–Hopf equation; the filter is in general time-varying and becomes stationary in the limit for constant model matrices — the classical Wiener case. [K60 pp. 40–42, eqs. (21)–(32), remarks (h), (k)]
29. Kalman showed the filtering problem is the dual of the noise-free optimal regulator problem: substituting transposed matrices and reversing time maps one set of recursions onto the other (Theorem 4, Table 1). [K60 abstract p. 35; highlight (8) p. 36; pp. 42, Theorem 4] Kalman says only Theorems 3 and 4 are original. [K60 p. 36]
30. Kalman's remark (m): the optimal filter is a feedback system and the signal entering it after the first summer (the innovation) is white. [K60 p. 42]

## Equations (identical in both languages)

Linear-Gaussian model:
$$x_k=A\,x_{k-1}+q_{k-1},\quad q_{k-1}\sim\mathcal N(0,Q),\qquad y_k=H\,x_k+r_k,\quad r_k\sim\mathcal N(0,R)$$
Prediction:
$$m_k^-=A\,m_{k-1},\qquad P_k^-=A\,P_{k-1}A^\top+Q$$
Update:
$$v_k=y_k-H\,m_k^-,\qquad S_k=H\,P_k^-H^\top+R,\qquad K_k=P_k^-H^\top S_k^{-1}$$
$$m_k=m_k^-+K_k\,v_k,\qquad P_k=P_k^--K_k\,S_k\,K_k^\top$$
Joseph form (valid for any gain K):
$$P_k=(I-K_kH)\,P_k^-\,(I-K_kH)^\top+K_k\,R\,K_k^\top$$
Information form of the update:
$$P_k^{-1}=(P_k^-)^{-1}+H^\top R^{-1}H,\qquad P_k^{-1}m_k=(P_k^-)^{-1}m_k^-+H^\top R^{-1}y_k$$
NEES (n = state dimension; expected value n for a consistent filter):
$$\epsilon_k=(x_k-m_k)^\top P_k^{-1}(x_k-m_k)$$
Constant-velocity model used in the example (Δt = 1, q = spectral density):
$$A=\begin{bmatrix}1&1\\0&1\end{bmatrix},\qquad Q=q\begin{bmatrix}1/3&1/2\\1/2&1\end{bmatrix},\qquad H=\begin{bmatrix}1&0\end{bmatrix}$$

Symbols: x_k state; y_k measurement; A transition matrix; H measurement matrix (Barfoot writes C; Kalman writes Φ and M); Q, R process and measurement noise covariances; m_k⁻, P_k⁻ predicted (a priori) mean and covariance (Barfoot x̌, P̌); m_k, P_k filtered (a posteriori) mean and covariance (Barfoot x̂, P̂); v_k innovation; S_k innovation covariance; K_k Kalman gain. (Notation follows Särkkä; Welch & Bishop write x̂⁻, z, and (I − KH)P⁻ for the covariance update.)

Note for the writer: (I − KH)P⁻ and P⁻ − K S Kᵀ are equal only for the optimal gain; the Joseph form holds for any gain (Barfoot footnote 20 names the Joseph form; the equality statement is standard algebra — if needed, show it via K S Kᵀ = P⁻HᵀKᵀ = K H P⁻ when K = P⁻HᵀS⁻¹).

## Worked example (`example.py`, output in `example.stdout.txt`)

Original synthetic simulation, numpy only, fixed seeds (16 and 2026), ~1.3 s; output identical under numpy 1.26.4 and 2.x. Model: 1-D constant-velocity target, Δt = 1, A and Q as above with q = 0.3, position measured with r = 1, prior m₀ = (0, 1), P₀ = I. The truth is simulated from exactly this model (so the "correct" filter is correctly specified).

1. **First step by hand** (y₁ = 2.0): predicted P = [[2.1, 1.15], [1.15, 1.3]], S = 3.1, K = [0.6774, 0.371], updated mean [1.6774, 1.371], updated P = [[0.6774, 0.371], [0.371, 0.8734]].
2. **Recursive = batch:** for one simulated 20-step record, the KF's final mean [48.535898, 2.406834] equals the final state of the batch weighted-least-squares (MAP) solution over x₀…x₂₀ built in Barfoot's lifted form; mean and covariance agree to 1e−9 (printed `True`). At k = 10 (middle of the record) they differ, because the batch solution is a smoother: filter position 22.3857 vs batch 22.4822 (truth 22.5809); position variance 0.6489 (filter) vs 0.2615 (batch, which also uses later data). Gains at k = 1, 5, 20: [0.6774, 0.371], [0.6531, 0.3244], [0.6488, 0.3246] — the gain settles to a steady state within a few steps.
3. **Consistency (500 Monte Carlo runs × 50 steps, same simulated data for all rows):**

| filter's Q, R | mean NEES (target 2) | share NEES > 5.991 (target 5%) | position RMSE |
|---|---|---|---|
| correct | 2.006 | 5.3% | 0.811 |
| Q × 0.01 | 82.041 | 83.9% | 2.185 |
| Q × 100 | 1.121 | 1.5% | 0.967 |
| R × 0.01 | 111.739 | 92.0% | 0.969 |
| R × 100 | 1.087 | 1.2% | 2.548 |

Reading: the correctly specified filter has mean NEES ≈ n = 2 and ≈ 5% exceedances; making Q or R too small makes the filter overconfident (NEES ≫ 2) — Q × 0.01 also makes it lag (RMSE 2.185); making Q or R too large makes it underconfident (NEES < 2) and less accurate (RMSE 0.967 and 2.548 vs 0.811). The correct model gives the lowest RMSE of the five. 5.991 is the 95% point of χ²₂: for 2 degrees of freedom P(ε > c) = e^{−c/2}, and e^{−5.991/2} = 0.0500.

Writer: label the example as a synthetic simulation from the filter's own model; it says nothing about real sensors.

## Exercises (with worked answers)

1. **Understanding.** The covariance recursion P_k⁻, S_k, K_k, P_k never uses the measured values y_k. What does this let you do, and why does it mean that a small P_k is not evidence that the filter is working?
   *Answer:* Because the recursion depends only on A, H, Q, R and P₀, it can be run ahead of time; the gain sequence (and a steady-state gain) can be precomputed (B p. 70; WB p. 6). For the same reason P_k shrinks identically whether the data agree with the model or not: it is the filter's claim about its error *if the model is right*. A wrong model can drive the actual error up while P keeps shrinking (Labbe's "smug" filter, L cells 67, 78). In the example, Q × 0.01 gives mean NEES 82.041: the actual errors are far bigger than P admits. Only a comparison with truth (NEES, in simulation) or with innovations (on real data) checks consistency.

2. **Hand calculation.** Scalar random constant: A = 1, Q = 0, H = 1, R = 0.01, prior m₀ = 0, P₀ = 1. Measurements y₁ = −0.40, y₂ = −0.35. Run two KF steps, then check against the batch (posterior) answer.
   *Answer:* Step 1: P⁻ = 1, S = 1.01, K = 1/1.01 = 0.990099, m₁ = 0 + 0.990099·(−0.40) = −0.396040, P₁ = 1 − 0.990099²·1.01 = 0.0099010. Step 2: P⁻ = 0.0099010, S = 0.0199010, K = 0.497512, m₂ = −0.396040 + 0.497512·(−0.35 + 0.396040) = −0.396040 + 0.022905 = −0.373134, P₂ = 0.0099010·(1 − 0.497512) = 0.0049751. Batch check: precisions add, 1 + 100 + 100 = 201, so P = 1/201 = 0.0049751; mean = (0·1 + 100·(−0.40) + 100·(−0.35))/201 = −75/201 = −0.373134. Identical — the KF is the batch least-squares/MAP answer computed recursively (B §3.3.1–3.3.2).

3. **Boundary / counterexample.** A colleague tunes a filter until its mean NEES is 1.1 for a 2-D state and says: "Below 2 — even better than consistent." Use the example to rebut this.
   *Answer:* Mean NEES well below n means the filter's covariance is *larger* than its real errors — it is underconfident, not better. In the example Q × 100 gives mean NEES 1.121 but position RMSE 0.967, worse than 0.811 for the correct model; R × 100 gives 1.087 and RMSE 2.548. The underconfident filter weights information wrongly (too little on the model or on the data). The target is mean NEES ≈ n with ≈ 5% beyond the 95% point (5.991 for n = 2), together with low error. Also note NEES needs ground truth, so it is a simulation check (L cell 112).

4. **Transfer / method choice.** For each case say what you would use and why: (a) a linear time-invariant tracker running on a small microcontroller; (b) an offline analysis where you want the best estimate of the state at every past time from the whole log; (c) a linear model where the sensor has an unknown constant offset; (d) a range-and-bearing sensor (nonlinear measurement).
   *Answer:* (a) Steady-state KF: precompute the constant gain from the DARE (exists and is unique under the stabilizability/detectability conditions, B pp. 72–73); in the example the gain is already [0.6488, 0.3246] at k = 20. (b) A smoother (batch least squares or the RTS smoother), not the filter: at k = 10 the batch variance is 0.2615 vs the filter's 0.6489 because it also uses later data (B §3.3.1; example part 2). (c) A plain KF would be biased and overconfident (B §5.1.1); the bias must be modelled (for example estimated as an extra state — Barfoot treats unknown biases in §5.1.2–5.1.3, which we did not read, so give only the idea). (d) The KF no longer applies exactly; use a Gaussian approximation such as the EKF (→ `extended-kalman-filter`) or a sample-based filter (→ `particle-filter`).

5. **Hand calculation (optional).** Verify the example's first step: P₀ = I, q = 0.3, r = 1, y₁ = 2.
   *Answer:* A P₀ Aᵀ = [[2, 1], [1, 1]]; Q = [[0.1, 0.15], [0.15, 0.3]]; P⁻ = [[2.1, 1.15], [1.15, 1.3]]. S = 2.1 + 1 = 3.1. K = [2.1, 1.15]/3.1 = [0.6774, 0.3710]. m⁻ = A(0, 1) = (1, 1); innovation 2 − 1 = 1; m = (1.6774, 1.3710). P = P⁻ − K S Kᵀ: P₁₁ = 2.1 − 2.1²/3.1 = 0.6774, P₁₂ = 1.15 − 2.1·1.15/3.1 = 0.3710, P₂₂ = 1.3 − 1.15²/3.1 = 0.8734. Matches the output.

## Chinese terminology

| English | Chinese | note |
|---|---|---|
| Kalman filter | 卡尔曼滤波（卡尔曼滤波器） | catalogue |
| linear-Gaussian model | 线性高斯模型 | |
| state / state transition matrix | 状态 / 状态转移矩阵 | |
| measurement (observation) matrix | 测量矩阵（观测矩阵） | |
| process noise / measurement noise | 过程噪声 / 测量噪声 | existing usage |
| prediction (time update) / update (measurement update, correction) | 预测（时间更新）/ 更新（测量更新、校正） | as in state-estimation |
| prior (a priori) / posterior (a posteriori) estimate | 先验估计 / 后验估计 | |
| innovation (residual) | 新息（innovation，也称残差） | `object-tracking` zh wrote 创新量; prefer 新息, gloss once |
| innovation covariance | 新息协方差 | |
| Kalman gain | 卡尔曼增益 | |
| Joseph form | 约瑟夫形式 | |
| information form / information filter | 信息形式 / 信息滤波器 | 信息形式 already used in zh |
| batch least squares / weighted least squares | 批量最小二乘 / 加权最小二乘 | |
| smoother / RTS smoother | 平滑器 / RTS平滑器 | as in state-estimation |
| orthogonal projection | 正交投影 | |
| best linear unbiased estimator (BLUE) | 最佳线性无偏估计（BLUE） | |
| Cramér–Rao lower bound | 克拉默–拉奥下界 | |
| unbiased / consistent / overconfident / underconfident | 无偏 / 一致 / 过度自信 / 信心不足（保守） | |
| normalized estimation error squared (NEES) | 归一化估计误差平方（NEES） | |
| chi-square distribution / degrees of freedom | 卡方分布 / 自由度 | 卡方 used in zh |
| steady-state Kalman filter | 稳态卡尔曼滤波器 | |
| discrete algebraic Riccati equation (DARE) | 离散代数黎卡提方程（DARE） | 黎卡提 as in lqr |
| stabilizable / detectable | 可镇定 / 可检测 | |
| duality / regulator problem | 对偶性 / 调节器问题 | |
| divergence | 发散 | existing usage |
| square-root filter | 平方根滤波 | |
| Wiener filter / Wiener–Hopf equation | 维纳滤波器 / 维纳–霍普夫方程 | |
| constant-velocity model | 匀速模型（常速度模型） | |
| root-mean-square error (RMSE) | 均方根误差（RMSE） | |

## Pitfalls for the writer

- **"Optimal"** holds only under the linear-Gaussian model with correct Q, R, P₀. Without Gaussianity it is still the best *linear* unbiased estimator (Särkkä pp. 61–62; Barfoot p. 70), not the best estimator overall. Kalman himself notes nonlinear estimation can beat linear only for non-Gaussian processes (K60 p. 37, skimmed — do not cite unless needed).
- **Kalman 1960's model has no separate additive measurement-noise term:** Problem I is y(t) = M(t) x(t) with noise represented inside the state process (K60 p. 40). Do not claim Kalman's paper wrote "y = Hx + v"; that form is the modern one (Welch & Bishop, Särkkä). Also, the paper's gain formula (25) is for the one-step *predictor* x*(t+1|t), not the filtered estimate.
- **The 1960 file is a retyped transcription** (Lukesh 2002), not a scan; the transcriber flags eq. (32) as probably containing a reversed product (PDF p. 12). Cite with that caveat; do not quote eq. (32) as printed.
- **Do not attribute the Bayesian derivation to Kalman.** Kalman used orthogonal projections; Särkkä notes the KF was soon recognised as Bayesian (state-estimation already covers that history).
- **Kalman–Bucy (continuous time, 1961)** was not read here; at most say "the continuous-time version followed" with a link to `state-estimation`, which cites Särkkä's history paragraph.
- **Stability conditions** (stabilizable/detectable) are Barfoot's *sketch*, with the proof "beyond the scope of this book" — present as stated conditions, not proven here.
- **NEES requires ground truth** → simulation only (Labbe). Expected value n, chi-square with n dof (theory per Bar-Shalom, which we did not read). The 5.991 threshold is our own computation (e^{−c/2} formula for 2 dof); fine to show as a hand check.
- **"P equals the true error covariance"** is true only when the model is right (Barfoot §3.3.6 assumes zero-mean noise and correct initialisation; §5.1.1 shows a bias breaks it).
- **(I − KH)P⁻ vs Joseph form:** the short form needs the optimal gain; don't present it as valid for any K.
- **Welch & Bishop's random-constant numbers** come from figures (approximately 0.0002 V²); quote "about 0.0002".
- **Example numbers** come from a synthetic simulation from the filter's own model; do not present as real-world performance.
- Do not re-teach the Bayes filter or observability rank test — link `state-estimation`.
