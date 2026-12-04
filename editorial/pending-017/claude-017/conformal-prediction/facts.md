# conformal-prediction — fact sheet (batch 017)

## Scope

**This article answers:** what conformal prediction gives (prediction sets or intervals that contain the true label with probability at least 1 − α, averaged over calibration and test data, for any model and any data distribution, provided calibration and test points are exchangeable); split (inductive) conformal prediction step by step: a score function, calibration on held-out data, the quantile with the (n + 1) correction, the set {y : s(x, y) ≤ q̂}; the finite-sample bounds 1 − α ≤ coverage ≤ 1 − α + 1/(n + 1); why it works (rank of the test score is uniform); the distribution of coverage given one calibration set (Beta); regression with absolute residuals (constant width), locally weighted scores, conformalized quantile regression (CQR); classification with the 1 − softmax score and adaptive prediction sets (APS); marginal versus conditional coverage and why conditional coverage is impossible in general; what breaks under distribution shift and the weighted fix for known covariate shift; full conformal briefly; history (Vovk, Gammerman, Saunders, Vapnik 1996–1999; split conformal 2002; Lei, Wasserman et al.).

**Neighbouring topics (catalogue IDs):**
- `uncertainty-calibration` (later in batch, unpublished) — calibration of probabilities (ECE, reliability, temperature scaling). Conformal gives set coverage, not calibrated probabilities. Inline code. `llm-calibration` is published and can be linked.
- `deep-ensembles` (this pair) and `aleatoric-epistemic` (sibling) — model-based uncertainty; an ensemble spread or a predicted σ can be the heuristic that conformal turns into a valid interval. Inline code.
- Published and linkable: `quantile-regression` (pinball loss), `confidence-intervals` (a prediction interval is about a new y, not a parameter), `hypothesis-testing`, `permutation-tests` (full conformal as a permutation test, A&B §6), `train-test-splits`, `bootstrap`, `random-forests`, `softmax`, `expectation-variance`, `domain-adaptation`, `vision-robustness`.
- Unpublished catalogue IDs mentioned as inline code: `cross-validation`, `out-of-distribution`, `calibration-metrics`.

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-03)

| ID | What was read |
|---|---|
| `angelopoulos-bates-gentle-2021-scoped-017` | A. N. Angelopoulos & S. Bates, "A Gentle Introduction to Conformal Prediction and Distribution-Free Uncertainty Quantification", arXiv 2107.07511v6 (7 Dec 2022), PDF via pdftotext. Read: abstract and contents (pp. 1–3), §1 incl. Eq. (1), Fig. 2 code, remarks, instructions, Theorem 1, choice of score (pp. 4–6), §2.1 APS (pp. 6–7), §2.2 CQR (pp. 8–9), §2.3 scalar uncertainty incl. the ensemble-variance list (p. 9), §2.4 conformalizing Bayes (p. 11), §3 opening, §3.1 conditional coverage, FSC and SSC metrics (pp. 11–14), §3.2 calibration-set size and the Beta(n + 1 − l, l) distribution (p. 14), §4.5 covariate shift with Theorem 3 (pp. 20–21), §4.6 drift with Theorem 4 (pp. 21–22), §6 full conformal opening and Theorem 5 (p. 27), §7 history (pp. 29–30), Appendix D Theorems D.1–D.2 and proof of the lower bound (pp. 50–51), reference entries [1], [2], [5], [7], [8], [14], [25]. Not read: §3.3 coverage-checking formulas in full, §4.1–4.4, §5 worked examples, Appendices A–C, most of §6–7. |
| `lei-distribution-free-2017-scoped-017` | J. Lei, M. G'Sell, A. Rinaldo, R. J. Tibshirani, L. Wasserman, "Distribution-Free Predictive Inference For Regression", arXiv 1604.04173v2 (8 Mar 2017). Read: abstract and contents (pp. 1–2), §1 introduction and related work (pp. 3–5), §2.1 incl. the sample-quantile lemma, full conformal construction, Algorithm 1, Theorem 2.1 and Remarks 2.1–2.5 (pp. 6–9), §2.2 split conformal, Algorithm 2, Theorem 2.2 (upper bound 1 − α + 2/(n + 2) for an even split), Theorem 2.3 statement and Remark 2.7 opening, §2.3 multiple splits opening (pp. 9–11), §5.2 locally weighted conformal (pp. 30–31). Not read: §3 oracle theory, §4 simulations, §6 LOCO, appendices. The later journal version was not checked. |
| `romano-cqr-2019-scoped-017` | Y. Romano, E. Patterson, E. J. Candès, "Conformalized Quantile Regression", arXiv 1905.03222v1 (8 May 2019); NeurIPS 2019 per A&B ref. [8]. Read pp. 1–8: abstract, §1, §2 quantile regression and pinball loss, §3 split conformal recap (Eqs. (7)–(8), (1 − α)(1 + 1/|I2|) quantile, fixed width), §4 CQR (Fig. 2 lengths 2.91 / 2.86 / 1.99, score Eq. (9), interval Eq. (10), Algorithm 1, Theorem 1 with upper bound and proof, practical notes, Theorem 2 asymmetric version), §5 locally adaptive conformal and its limitations (opening). Not read: §6 experiments and tables, appendices. |

Not read (cite only as reported): Vovk, Gammerman & Shafer (2005) book; Vovk, Gammerman & Saunders (1999); Papadopoulos et al. (2002); Vovk (2012) conditional validity; Lei & Wasserman (2014); Tibshirani, Barber, Candès & Ramdas (2019) covariate shift; Barber et al. (2021) limits of conditional inference; Romano, Sesia & Candès (2020) and Angelopoulos et al. (2020) on APS; Barber et al. (2022) drift ([26] in A&B).

## Key claims

1. Conformal prediction turns any heuristic uncertainty from any pre-trained model into prediction sets C(X_test) with 1 − α ≤ P(Y_test ∈ C(X_test)) ≤ 1 − α + 1/(n + 1), where n is the number of calibration points; this is marginal coverage, averaged over the calibration and test points. [AB §1, Eq. (1), p. 4]
2. The split procedure: choose a score s(x, y) (larger = worse agreement); compute it on n held-out calibration points; take q̂ = the ⌈(n + 1)(1 − α)⌉/n empirical quantile of the scores (the ⌈(n + 1)(1 − α)⌉-th smallest score); output C(x) = {y : s(x, y) ≤ q̂}. [AB §1 instructions, p. 5]
3. Theorem 1 (A&B attribute it to Vovk, Gammerman & Saunders): if calibration and test points are i.i.d., P(Y_test ∈ C(X_test)) ≥ 1 − α; it holds also under the weaker condition of exchangeability. [AB Theorem 1, p. 6; Theorem D.1 remark, p. 50]
4. Proof idea: by exchangeability the test score is equally likely to fall in any of the n + 1 rank positions among the calibration scores, so P(s_test ≤ s_(k)) = k/(n + 1), and with k = ⌈(n + 1)(1 − α)⌉ this is ≥ 1 − α. If k > n (α < 1/(n + 1)), q̂ = ∞ and the set is everything. [AB Appendix D, pp. 50–51; Lei §2.1, p. 6]
5. The upper bound 1 − α + 1/(n + 1) needs continuous (tie-free) scores; random tie-breaking can enforce it. [AB Theorem D.2 and footnote 1, pp. 5, 51; Lei Remark 2.1, p. 8]
6. The guarantee holds for any score and any model, but usefulness (set size, adaptivity) depends on the score: random-noise scores still give valid but useless sets. [AB §1 "Choice of score function", p. 6]
7. Classification example: s = 1 − f̂(x)_y (one minus the softmax of the true class); the set contains all classes with softmax ≥ 1 − q̂. This gives the smallest average set size but tends to undercover hard subgroups and overcover easy ones. [AB §1, p. 4; §2.1, p. 6]
8. APS: sort classes by predicted probability and use as score the total mass of classes up to and including the true one; the set adds classes in order until the cumulative mass reaches q̂; with tie-breaking (randomisation, details in A&B ref. [4]) it satisfies Eq. (1). [AB §2.1, Eq. (3), Fig. 3–4, p. 7]
9. Regression with absolute residuals |y − μ̂(x)| (μ̂ fit on a proper training set) gives intervals μ̂(x) ± q̂ whose width is the same at every x. [Lei §2.2, Algorithm 2, p. 10; CQR §3, Eq. (8), p. 4]
10. Lei et al. Theorem 2.2 (split conformal, even split, i.i.d.): coverage ≥ 1 − α, and ≤ 1 − α + 2/(n + 2) if residuals are continuous (n/2 calibration points). [Lei Theorem 2.2, p. 10]
11. Full conformal refits the model for each trial value y with (X_{n+1}, y) added, ranks the new residual, and inverts the resulting test; it has the same guarantee but is computationally heavy; split conformal fits once at the cost of splitting the data. [Lei §2.1–2.2, pp. 7–9; AB §6 Theorem 5, p. 27]
12. Lei et al. Remark 2.3: the guarantee is marginal; conditional coverage P(Y ∈ C(x) | X = x) ≥ 1 − α for all x is much stronger and cannot be achieved by finite-length intervals without regularity and consistency assumptions (Lei & Wasserman 2014, as reported). [Lei Remark 2.3, p. 9]
13. A&B: conditional coverage is in the most general case impossible to achieve (Vovk 2012, as reported); with groups of 90% and 10% where sets always cover group A and never group B, marginal coverage is 90% with no conditional coverage. [AB §3.1, Eq. (7), p. 13]
14. To check adaptivity A&B suggest feature-stratified coverage (coverage per group of a discrete feature) and size-stratified coverage (coverage per bin of set size). [AB §3.1, pp. 13–14]
15. Coverage given one fixed calibration set is random: it follows Beta(n + 1 − l, l) with l = ⌊(n + 1)α⌋ (Vovk 2012 as reported); with n = 1000 it is typically between 0.88 and 0.92 at α = 0.1, hence A&B's rough guide of about 1000 calibration points. [AB §3.2, p. 14]
16. Any conformity score works if it treats the data exchangeably; e.g. locally weighted residuals |y − μ̂(x)|/ρ̂(x) with ρ̂ an estimate of the conditional mean absolute deviation, to adapt the width to heteroscedasticity. [Lei Remark 2.4, p. 9; §5.2, pp. 30–31]
17. Lei et al.: split and full conformal bands have (roughly) constant width over x; split conformal exactly constant. [Lei §5.2, p. 30]
18. CQR: fit lower and upper conditional quantiles q̂_lo, q̂_hi (α/2 and 1 − α/2) on the proper training set with the pinball loss; calibration score E = max(q̂_lo(x) − y, y − q̂_hi(x)); interval [q̂_lo(x) − Q, q̂_hi(x) + Q] with Q the (1 − α)(1 + 1/|I2|)-th empirical quantile of E. The score is negative inside the band, so Q can shrink an over-wide band. [CQR §4, Eqs. (9)–(10), pp. 4–5]
19. CQR Theorem 1: under exchangeability coverage ≥ 1 − α (and ≤ 1 − α + 1/(|I2| + 1) with distinct scores), even conditionally on the proper training set. [CQR Theorem 1 and proof, pp. 5–6]
20. Plain quantile regression bands adapt to heteroscedasticity but have no finite-sample guarantee; Romano et al. report that neural-network quantile intervals can substantially undercover. [CQR §2, p. 3]
21. In Romano et al.'s simulated heteroscedastic example at 90%, split conformal intervals had fixed length 2.91, locally adaptive ones average 2.86, CQR 1.99. [CQR §4, Fig. 2, p. 4]
22. Romano et al. note limits of locally adaptive conformal: inflated intervals when data are homoscedastic, and training residuals biased downward. [CQR §5, p. 8]
23. Covariate shift (P(X) changes, P(Y|X) fixed) invalidates the guarantee; with a known likelihood ratio w(x) = p_test(x)/p_train(x), weighted conformal prediction reweights calibration scores and the test point's own weight to restore P(Y ∈ C) ≥ 1 − α (Tibshirani et al. 2019, as reported). [AB §4.5, Theorem 3, pp. 20–21]
24. Under drift, discounting older calibration points with weights gives coverage ≥ 1 − α − 2 Σ w̃_i ε_i, where ε_i is the TV distance between point i's distribution and the test distribution (Barber et al., as reported); weights reduce the effective sample size and raise variance. [AB §4.6, Theorem 4, p. 22]
25. History per A&B: conformal prediction was developed by Vovk, Gammerman, Saunders and Vapnik in 1996–1999; split conformal predictors in 2002 with Papadopoulos and Proedrou; the term "conformal predictor" coined by Glenn Shafer in December 2003; popularised in the US by Lei, Wasserman and colleagues. [AB §7, p. 30]
26. A&B: a Gaussian mean–variance model's σ̂(x), an ensemble's variance or MC-dropout variance can serve as u(x) in the score |y − f̂(x)|/u(x), giving intervals f̂(x) ± q̂ u(x). [AB §2.3.1–2.3.2, p. 9]

## Equations

Symbols: n calibration points (X_i, Y_i); s(x, y) score; s_i = s(X_i, Y_i); α miscoverage level; q̂ conformal quantile; C(x) prediction set; μ̂ fitted mean; q̂_lo, q̂_hi fitted quantiles; l = ⌊(n + 1)α⌋.

$$\hat q=s_{(k)},\qquad k=\big\lceil (n+1)(1-\alpha)\big\rceil$$

$$C(x)=\{\,y:\ s(x,y)\le \hat q\,\}$$

$$1-\alpha\ \le\ \mathbb{P}\big(Y_{\text{test}}\in C(X_{\text{test}})\big)\ \le\ 1-\alpha+\frac{1}{n+1}$$

$$s(x,y)=\max\big\{\hat q_{\text{lo}}(x)-y,\ y-\hat q_{\text{hi}}(x)\big\},\qquad C(x)=\big[\hat q_{\text{lo}}(x)-\hat q,\ \hat q_{\text{hi}}(x)+\hat q\big]$$

$$\mathbb{P}\big(Y_{\text{test}}\in C(X_{\text{test}})\mid X_{\text{test}}=x\big)\ \ge\ 1-\alpha\quad\text{for all }x$$

(the last is conditional coverage: not guaranteed.)

## Worked example (example.py, numpy only, under 1 s)

Synthetic: x ~ U(0, 4), y = 2 sin(x) + noise with sd 0.1 + 0.3x (heteroscedastic). A degree-5 polynomial least-squares fit μ̂ and degree-5 linear quantile regressions at 0.05 and 0.95 (pinball loss minimised by iteratively reweighted least squares) on 1000 training points; these stay fixed (the guarantee holds conditionally on the training set, CQR proof).

Printed numbers to quote:
- Part 1 (n = 200, 2000 calibration sets, 500 test points each): mean coverage 0.8002 at α = 0.2 (exact k/(n+1) = 0.8010, upper bound 0.8050); 0.9004 at α = 0.1 (exact 0.9005, upper 0.9050); 0.9500 at α = 0.05 (exact 0.9502, upper 0.9550). Spread over calibration sets at α = 0.1: sd 0.0250; Beta(181, 20) sd 0.0211, plus test-set noise 0.0249. Share of calibration sets with coverage below 0.88: 0.199.
- Part 2 (n = 10, α = 0.1, 20 000 repetitions): corrected rank k = 10 coverage 0.9090 (theory 10/11 = 0.9091); naive rank k = 9 coverage 0.8173 (theory 9/11 = 0.8182). n = 5: k = 6 > 5 → whole real line.
- Part 3 (n = 1000, α = 0.1, 200 000 test points): constant width 0.905 overall, width 2.68; CQR 0.910, mean width 2.37; CQR adjustment q̂ = +0.043. By region [0,1), [1,2), [2,3), [3,4): constant width 1.000, 0.982, 0.885, 0.755; CQR 0.920, 0.909, 0.901, 0.908 with widths 0.87, 1.88, 2.82, 3.91. Plug-in quantile band without conformal step: 0.892.
- Part 4 (test density x/8 on [0, 4]): constant width 0.851 (width 2.68); CQR 0.906 (mean width 3.04); weighted conformal with w(x) = x/2: 0.909 (mean width 3.25).
- Part 5 (4 classes, 30% hard inputs with flat probabilities; model = true probabilities; n = 2000; α = 0.1; 100 000 test points): LAC coverage 0.903, mean size 1.70; easy 0.939 (size 1.36), hard 0.819 (size 2.47). Randomized APS coverage 0.900, mean size 1.88; easy 0.901 (size 1.38), hard 0.898 (size 3.05).

Readings: the (n + 1) rank gives exactly k/(n + 1) average coverage; one calibration set can land below 0.88 about one time in five at n = 200; constant width over-covers low-noise and under-covers high-noise regions while CQR is close to 0.9 everywhere; covariate shift toward noisy inputs drops constant-width coverage to 0.851; weighting by the known ratio restores it; CQR's near-conditional behaviour is why it survived this particular shift, which is not a guarantee. LAC is uneven across difficulty even though the model's probabilities are exactly right; APS evens it out at the cost of larger sets.

## Exercises (with answers)

1. (Understanding) What exactly does "90% coverage" promise? — Over repeated draws of calibration data and a new test point from the same exchangeable process, the set contains the true label at least 90% of the time. It is not a promise for a given x (conditional), nor for one fixed calibration set (that coverage varies, Beta-distributed).
2. (Hand calculation) n = 19 calibration scores, α = 0.1. Which order statistic is q̂, and what is the exact average coverage with continuous scores? And for n = 8? — k = ⌈20 × 0.9⌉ = 18 → the 18th smallest; coverage 18/20 = 0.90. For n = 8: k = ⌈9 × 0.9⌉ = ⌈8.1⌉ = 9 > 8 → q̂ = ∞, set is everything (coverage 1). Need n ≥ 9 for a finite set at α = 0.1.
3. (Boundary/counterexample) A model's 90% split-conformal intervals cover 90.5% overall but only 75.5% for inputs with x in [3, 4]. Is the method broken? — No. The guarantee is marginal; constant-width residual intervals over-cover easy regions (1.000 on [0,1)) and under-cover hard ones. Conditional coverage is impossible in general. Use an adaptive score (CQR, locally weighted residuals) or calibrate per group if the group is known.
4. (Transfer/method choice) You calibrated on a hospital population that is 50% infants, but deployment is 5% infants; outcome given age is believed unchanged. What do you do? — This is covariate shift; plain conformal loses its guarantee. If p_test(x)/p_train(x) is known or well estimated (here by age group: 0.05/0.5 = 0.1 for infants, 0.95/0.5 = 1.9 for adults), use weighted conformal. If P(Y|X) might also change, no reweighting fixes it; recalibrate on new labelled data.
5. (Evidence judgment) Someone reports 0.884 coverage at α = 0.1 from one calibration set of n = 200 and concludes the implementation is wrong. — Not necessarily: with n = 200 the coverage given one calibration set has sd about 0.021 (Beta(181, 20)), and in the example about 20% of calibration sets gave below 0.88. Repeat over many splits; the average should be about 0.9005.

## Chinese terminology

| English | 中文 |
|---|---|
| conformal prediction | 保形预测（catalogue title） |
| split (inductive) conformal prediction | 分割保形预测（归纳保形预测） |
| full conformal prediction | 完全保形预测 |
| calibration set / proper training set | 校准集 / 真训练集 |
| conformity score / nonconformity score | 一致性分数 / 不一致性分数（统称分数） |
| prediction set / prediction interval | 预测集 / 预测区间 |
| coverage / miscoverage level | 覆盖率 / 未覆盖水平 |
| marginal coverage / conditional coverage | 边缘覆盖 / 条件覆盖 |
| exchangeability | 可交换性 |
| order statistic | 次序统计量 |
| distribution-free | 无分布假设 |
| finite-sample guarantee | 有限样本保证 |
| heteroscedastic | 异方差 |
| conformalized quantile regression (CQR) | 保形化分位数回归（CQR） |
| pinball loss | pinball 损失 |
| adaptive prediction sets (APS) | 自适应预测集（APS） |
| locally weighted conformal | 局部加权保形 |
| covariate shift / distribution drift | 协变量偏移 / 分布漂移 |
| likelihood ratio | 似然比 |
| weighted conformal prediction | 加权保形预测 |
| feature-stratified / size-stratified coverage | 按特征分层覆盖率 / 按集合大小分层覆盖率 |
| effective sample size | 有效样本量 |

## Pitfalls for the writer

- Coverage is marginal and averaged over calibration randomness; never say "90% for this input" or "90% for this calibration set".
- Exchangeability, not just i.i.d., is the assumption; but time series and shift break it.
- The guarantee says nothing about set size; useless scores give valid but huge sets.
- The upper bound needs continuous scores (or random tie-breaking).
- "Conditional coverage is impossible" is stated in general/without assumptions (Lei Remark 2.3 adds "finite-length intervals without regularity and consistency assumptions"); don't drop the qualifier.
- CQR's good group coverage in the example is empirical; CQR guarantees only marginal coverage (asymptotic conditional coverage of quantile regression is mentioned by A&B §2.2 under conditions).
- Weighted conformal needs the likelihood ratio known (or estimated, which adds error) and P(Y|X) unchanged.
- APS randomization: our example uses a randomized score (U·p_y); A&B describe tie-breaking with details in their ref. [4], which was not read. Say the randomized form is our implementation choice.
- Coverage is not calibration of probabilities; LAC does not need calibrated softmax but adaptivity depends on it.
- In the example all models are toy polynomial fits on synthetic data.
