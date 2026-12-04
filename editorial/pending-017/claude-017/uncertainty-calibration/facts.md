# uncertainty-calibration — fact sheet (batch 017)

## Scope

**This article answers:** what it means for predicted probabilities and predictive intervals to be calibrated; how calibration is checked with reliability diagrams and the expected calibration error (ECE), and why ECE depends on bins and sample size; post-hoc recalibration of classifiers (temperature scaling as the one-parameter case of Platt scaling, with histogram binning and isotonic regression as alternatives); calibration of regression models' quantiles and intervals (Kuleshov et al. 2018); proper scoring rules (log score, Brier score, interval score) as the measures that reward honest probabilities, and calibration versus sharpness; and what happens to calibration under dataset shift (Ovadia et al. 2019).

**What it does not repeat:** the published `llm-calibration` article already covers binary answer-correctness calibration for language models, binary temperature fitting by bisection on an inverse temperature, the Brier score and an L1 binned ECE on authored fixtures. This article is about multiclass and regression models and about the evaluation pitfalls; it links to `llm-calibration` for the LLM case and does not re-derive the binary fit.

**Neighbouring topics (catalogue IDs):**
- Published, linkable: `llm-calibration`, `aleatoric-epistemic`, `softmax`, `cross-entropy`, `logistic-regression`, `maximum-likelihood`, `quantile-regression`, `domain-adaptation`, `train-test-splits`, `model-evaluation`, `label-smoothing`, `sampling-temperature` (same word "temperature", different use), `bootstrap`, `confidence-intervals`.
- Published during writing and now linked: `deep-ensembles`, `conformal-prediction`. Unpublished (inline code only): `calibration-metrics` (a later evaluation topic that will treat metrics in their own right); `out-of-distribution`; `ml-monitoring`.

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-03)

| ID | What was read |
|---|---|
| `vision-robust-calibration` (existing row, reused unchanged) | C. Guo, G. Pleiss, Y. Sun, K. Q. Weinberger, "On Calibration of Modern Neural Networks", ICML 2017 (PMLR 70, stated on PDF p. 1); arXiv 1706.04599v2. The row's URL is the arXiv HTML rendering (its `<title>` says "Supplementary Materials for:", but the page contains the full paper). Read in full text through the HTML and, for page locators, the v2 PDF (14 pp., pdftotext): abstract, §1 (pp. 1–2), §2 definitions incl. Eqs. (1)–(6) (p. 2), §3 observations (pp. 3–4, Figs. 2–3 captions), §4.1–4.3 calibration methods incl. Eqs. (7)–(9) (pp. 4–5), §5 results text and Table 1 caption (pp. 5–8), §6 conclusion (p. 8), §S1 metric note (p. 11). Table 1 numbers: only two cells quoted (CIFAR-100 ResNet-110 (SD) uncalibrated 12.67% and temperature-scaled 0.96%, which match Fig. 4's printed ECE labels). Not read: §S2 proof details, §S3 tables, §S4 diagrams. |
| `kuleshov-calibrated-regression-2018-scoped-017` | V. Kuleshov, N. Fenner, S. Ermon, "Accurate Uncertainties for Deep Learning Using Calibrated Regression", ICML 2018 (PMLR 80, stated on PDF p. 1); arXiv 1807.00263v1 (1 Jul 2018), 9 pp., pdftotext. Read pp. 1–6: abstract, §1, §2.1–2.2 (calibrated classification, Eqs. (1)–(2), calibration vs sharpness, recalibration, diagnostics), §3.1–3.5 (Eqs. (3)–(10), Algorithm 1, isotonic regression recommendation, Bayesian models, features for recalibration, calibration plot, calibration error, sharpness), §4.1 setup and §4.2 UCI text, Table 1 caption, Table 2 caption, §4.5 opening. Not read: §4.3–4.4 detail, §5–6, references. Table numbers not used. |
| `gneiting-raftery-scoring-2007-scoped-017` | T. Gneiting, A. E. Raftery, "Strictly Proper Scoring Rules, Prediction, and Estimation", JASA 102(477), 359–378, March 2007 (Review Article; stated on p. 359), author-hosted PDF at the University of Washington, pdftotext. Read: abstract and §1 (pp. 359–360), §2.1 definitions (Eqs. (1)–(2), p. 360), §3 opening, Theorem 2 and Examples 1–3 (Brier, spherical, logarithmic; pp. 362–363), §4.2 CRPS definition (Eq. (20)) and kernel form (Eq. (21)) (pp. 366–367), §6.1–6.2 quantile scores (Eq. (41)) and interval score (Eq. (43)) (pp. 370–371), §8.2 case study text and Table 3 (pp. 373–374), §10 opening (p. 376). Not read: §2.2–2.3, §3.2, §4.1, §4.3–4.4, §5, §6.3–6.4, §7, §9, appendix proofs. |
| `ovadia-dataset-shift-2019-scoped-017` (row shared with sibling `deep-ensembles`, reused unchanged) | Y. Ovadia et al., "Can You Trust Your Model's Uncertainty? Evaluating Predictive Uncertainty Under Dataset Shift", NeurIPS 2019; arXiv 1906.02530v2, pdftotext. Read for this topic: abstract and §1 (pp. 1–2), §3 method list and metric definitions (NLL, Brier with its decomposition, ECE with drawbacks; pp. 3–4), §4.1 MNIST text (p. 5), §4.2 CIFAR-10/ImageNet text (pp. 6–7), §4.4 Criteo text and Fig. 5 caption (pp. 8–9), §5 take-home messages (p. 9). Not read: appendices, numeric tables. |
| `nixon-measuring-calibration-2019-scoped-017` | J. Nixon, M. Dusenberry, G. Jerfel, T. Nguyen, J. Liu, L. Zhang, D. Tran, "Measuring Calibration in Deep Learning", arXiv 1904.01685v2 (7 Aug 2020), 14 pp., pdftotext; the v2 PDF says "Preprint. Under review." Read pp. 1–5: abstract, §1, §2.1–2.3, §3.1–3.4 (problems with ECE: max-probability only, fixed ranges, bias–variance of bin count, cancellation in static bins), §4.1–4.3 (class conditionality, adaptive calibration error, static calibration error). Not read: §4.4 onwards, experiments, appendix. Publication venue not checked. |

Not read (cited only as reported by the sources above): Naeini et al. 2015 (ECE, MCE, BBQ), Platt 1999, Zadrozny & Elkan 2001/2002, Niculescu-Mizil & Caruana 2005, DeGroot & Fienberg 1983, Brier 1950, Good 1952, Hendrycks & Dietterich 2019, Gneiting et al. 2007 (probabilistic calibration), Bröcker 2009, Murphy 1973.

## Key claims

1. Guo et al. define a classifier output as a predicted class Ŷ and a confidence P̂, and perfect calibration as P(Ŷ = Y | P̂ = p) = p for all p in [0, 1] (Eq. (1)); e.g. of 100 predictions at confidence 0.8, about 80 should be correct. [Guo §2, Eq. (1), p. 2]
2. Perfect calibration cannot be achieved in practice, and the probability in Eq. (1) cannot be computed from finitely many samples because P̂ is continuous, so empirical approximations are needed. [Guo §2, p. 2]
3. Reliability diagrams plot accuracy against confidence by grouping predictions into M bins of width 1/M, bin m covering ((m−1)/M, m/M]; a perfectly calibrated model plots the identity; the diagrams do not show how many samples fall in each bin. [Guo §2, p. 2]
4. ECE (attributed to Naeini et al. 2015) is the bin-size-weighted average of |acc(B_m) − conf(B_m)| over M equally spaced bins (Eq. (3)); MCE is the largest bin gap (Eq. (5)). Guo et al. report ECE with M = 15 bins. [Guo §2, Eqs. (3)–(5), p. 2; Table 1 caption, p. 5]
5. NLL is minimized in expectation if and only if the model recovers the true conditional distribution, and can be used to measure calibration indirectly. Guo's Eq. (6) writes it as a sum over samples. [Guo §2, Eq. (6), p. 2; §3, p. 3]
6. Guo et al. observed that modern networks (e.g. a 110-layer ResNet on CIFAR-100) are overconfident while a 5-layer LeNet was well calibrated; greater depth and width, Batch Normalization and less weight decay were associated with worse ECE. They state they cannot claim causality. [Guo §1, Fig. 1, p. 1; §3, Fig. 2, p. 3]
7. Networks can overfit NLL without overfitting the 0/1 loss: on CIFAR-100, test error fell from 29% to 27% in the region where test NLL rose. [Guo §3, Fig. 3, pp. 3–4]
8. All the post-hoc methods they study need a held-out validation set, assumed to come from the same distribution as training and test data; the network's own parameters stay fixed. [Guo §4 opening and §4.1 Platt scaling, p. 4]
9. Binary methods: histogram binning assigns each bin the fraction of positives in it (Eq. (7)); isotonic regression learns a non-decreasing piecewise-constant map; BBQ averages over binning schemes; Platt scaling fits σ(a z + b) on the validation logits by NLL. [Guo §4.1, pp. 4–5]
10. Temperature scaling divides the logit vector by one scalar T > 0 before the softmax (Eq. (9)), fitted by NLL on the validation set; T > 1 softens the probabilities, T → ∞ gives 1/K, T = 1 the original, and since the argmax is unchanged, accuracy is unchanged. [Guo §4.2, Eq. (9), p. 5]
11. In Guo et al.'s experiments temperature scaling beat the other methods on the vision tasks and was comparable on the NLP datasets; vector scaling learned nearly constant entries; they conclude miscalibration is "intrinsically low dimensional". Example: CIFAR-100 ResNet-110 (SD) ECE 12.67% uncalibrated vs 0.96% after temperature scaling (M = 15). [Guo §5, Table 1, Fig. 4, pp. 5–7]
12. Matrix scaling overfit on datasets with hundreds of classes and failed to converge on ImageNet; binning methods tend to change class predictions and so can hurt accuracy; the optimal T can be found in about 10 conjugate-gradient iterations. [Guo §5, pp. 7–8]
13. Guo et al. note that on Reuters their measurements might be affected by the dataset split or the binning scheme. [Guo §5, p. 7]
14. Nixon et al. list ECE problems: it uses only the predicted class's probability; with fixed equal-width bins most predictions crowd into one or two high-confidence bins; the number of bins trades bias against variance; and over- and under-confident predictions in the same bin can cancel, giving near-zero error. [Nixon §3.1–3.4, pp. 3–4]
15. Nixon et al. propose adaptive binning (bins with equal numbers of predictions) and class-wise variants (static calibration error, adaptive calibration error), and report that the ranking of recalibration methods changes with the choice of calibration measure. [Nixon abstract, §4.2–4.3, pp. 1, 5]
16. Ovadia et al. note ECE is not a proper scoring rule: predicting the marginal class frequencies for every input is perfectly calibrated but uninformative; with quantile bins the estimation error is roughly constant across bins, and due to binning ECE does not decrease monotonically as predictions approach the truth. [Ovadia §3, p. 4]
17. Gneiting & Raftery: a scoring rule S(P, x) rewards forecast P when x materializes (positively oriented); it is proper if S(Q, Q) ≥ S(P, Q) for all P, Q, and strictly proper if equality holds only when P = Q, so the forecaster's best strategy is to report their true belief. [G&R §1, p. 359; §2.1, Eq. (1), p. 360]
18. The Brier (quadratic) score and the logarithmic score are strictly proper for categorical forecasts; the log score's associated divergence is the Kullback–Leibler divergence and it can give −∞ when an outcome declared impossible occurs. [G&R §3, Examples 1 and 3, pp. 362–363]
19. Calibration is a joint property of forecasts and outcomes; sharpness is the concentration of the forecasts alone; the stated goal of probabilistic forecasting is to maximize sharpness subject to calibration. [G&R §1, p. 359]
20. The CRPS scores a predictive CDF against the outcome (Eq. (20)) and equals the integral of Brier scores over all thresholds. [G&R §4.2, p. 367]
21. The interval score for a central (1 − α) interval [l, u] is (u − l) + (2/α)(l − x)1{x < l} + (2/α)(x − u)1{x > u} (Eq. (43), negatively oriented); it is proper and rewards narrow intervals while penalizing misses. The pinball (check) loss (Eq. (41)) is proper for a single quantile. [G&R §6.1–6.2, pp. 370–371]
22. In their weather case study the improper linear and probability scores were optimized by nearly deterministic forecasts (inflation factors 0.05 and 0.02), whereas the proper scores favoured inflation factors above 1 (log score 2.41, CRPS 1.62); the log score was the most sensitive to extreme cases. [G&R §8.2, Table 3, pp. 373–374]
23. Kuleshov et al.: a regression forecaster outputs a CDF F_t; it is calibrated if the fraction of y_t ≤ F_t^{-1}(p) tends to p for every p (Eq. (3)); this implies calibrated central intervals (Eq. (5)). [Kuleshov §3.1, Eqs. (3)–(5), p. 3]
24. Calibration alone is not enough: the marginal forecast F(y) = P(Y ≤ y) is calibrated but ignores x; forecasts should also be sharp, measured by the average predictive variance (Eq. (10)). [Kuleshov §2.1, §3.1, §3.5, pp. 2–4]
25. Their Algorithm 1 builds the pairs (F_t(y_t), P̂(F_t(y_t))) on a calibration set, where P̂(p) is the fraction of points with F_t(y_t) ≤ p, and fits a recalibrator R (isotonic regression recommended) so that R ∘ F_t is calibrated; e.g. if only 80 of 100 observations fall below the predicted 95% quantile, the 95% quantile is relabelled as 80%. [Kuleshov §3.2, Algorithm 1, Eq. (6), pp. 3–4]
26. They advise fitting R on a separate calibration set (or K folds) to reduce overfitting, although in their own UCI experiments they fitted it on the training set and report not seeing significant overfitting. [Kuleshov §3.2, p. 4; §4.1, p. 5]
27. With the simplest feature y − µ(x), recalibration yields intervals of the same width everywhere, which are less useful for finding inputs where the model is uncertain; a heteroscedastic (y − µ(x))/σ(x) feature is better. [Kuleshov §3.4, p. 4]
28. Their calibration score is Σ_j w_j (p_j − p̂_j)² over chosen levels p_j (Eq. (9)), with w_j ≡ 1 in their experiments; the diagnostic data should be distinct from calibration and training data. [Kuleshov §3.5, Eqs. (8)–(9), p. 4]
29. Ovadia et al.: temperature scaling calibrated on i.i.d. validation data gave low ECE at small shift but ECE rose significantly as shift increased on CIFAR-10/ImageNet corruptions; on Criteo it had a worse Brier score than the uncalibrated model under shift; better i.i.d. calibration and accuracy did not usually translate into better calibration under shift; uncertainty quality degraded with shift for every method; ensembles did best across most metrics. [Ovadia §4.1, p. 5; §4.2, p. 7; §4.4, p. 9; §5, p. 9]
30. Ovadia et al. describe the Brier score decomposition uncertainty − resolution + reliability, with reliability measuring calibration. [Ovadia §3, p. 4]

## Equations

Symbols: classification with K classes; logit vector **z**_i, label y_i, confidence p̂_i (maximum softmax probability), n samples; bins B_m with acc(B_m) and conf(B_m) the mean correctness and mean confidence in the bin; T temperature; regression forecast CDF F_t, quantile function F_t^{-1}; recalibrator R; interval [l, u] at miscoverage α.

$$\Pr\big(\hat Y=Y\mid \hat P=p\big)=p,\qquad p\in[0,1]$$

$$\mathrm{ECE}=\sum_{m=1}^{M}\frac{|B_m|}{n}\,\big|\operatorname{acc}(B_m)-\operatorname{conf}(B_m)\big|$$

$$T^{\star}=\arg\min_{T>0}\;-\frac{1}{n}\sum_{i=1}^{n}\log\operatorname{softmax}\!\Big(\frac{\mathbf z_i}{T}\Big)_{y_i}$$

$$S(Q,Q)\ge S(P,Q)\quad\text{for all forecasts }P,\,Q$$

$$\mathrm{BS}=\sum_{k=1}^{K}\big(p_k-\mathbb 1[y=k]\big)^2,\qquad \mathrm{LL}=-\log p_y$$

$$\frac{1}{n}\sum_{t=1}^{n}\mathbb 1\big\{y_t\le F_t^{-1}(p)\big\}\;\longrightarrow\;p\qquad\text{for all }p\in[0,1]$$

$$S_\alpha^{\mathrm{int}}(l,u;y)=(u-l)+\frac{2}{\alpha}(l-y)\,\mathbb 1\{y<l\}+\frac{2}{\alpha}(y-u)\,\mathbb 1\{y>u\}$$

Notes: Guo writes NLL as a sum (Eq. (6)); the article uses the mean, which has the same minimizer. The Brier score here sums over classes without dividing by K (as G&R's quadratic score, sign flipped); Ovadia et al. divide by |Y|. Proper scores in G&R are rewards (higher is better); BS and LL above are losses (lower is better).

## Worked example (example.py, numpy only, about 0.3 s single-threaded)

Everything is synthetic. A K = 5 classifier: true logits z ~ N(0, 1.2²) per class, the label is drawn from softmax(z), and the "model" outputs 2.5·(z + 0.3·noise), which ranks classes almost like the truth but is too sharp. The oracle uses softmax(z) itself. Temperature fitted by golden-section search on log T, minimizing mean NLL on 3000 validation examples; evaluation on 20,000 test examples. ECE uses right-closed equal-width bins as in Guo; "equal-mass" uses quantile edges.

Printed numbers to quote:
- Part 1: fitted T = 2.674. Raw: accuracy 0.4951, mean confidence 0.7512, NLL 1.6563, Brier 0.7359, ECE(15) 0.2562. Scaled: accuracy 0.4951, mean confidence 0.4972, NLL 1.2392, Brier 0.6372, ECE(15) 0.0073. Oracle: accuracy 0.5064, mean confidence 0.5066, NLL 1.2150, Brier 0.6256, ECE(15) 0.0051.
- Part 2 (equal-width M = 5/15/50/200; equal-mass M = 15):
  - n = 200: raw 0.2199 0.2235 0.2490 0.3307, eq-mass 0.2199; scaled 0.0433 0.0811 0.1456 0.2461, eq-mass 0.0903; oracle 0.0548 0.0856 0.1592 0.2775, eq-mass 0.1471.
  - n = 20000: raw 0.2561 0.2562 0.2562 0.2567, eq-mass 0.2561; scaled 0.0030 0.0073 0.0163 0.0319, eq-mass 0.0142; oracle 0.0014 0.0051 0.0122 0.0287, eq-mass 0.0082.
  - Cancellation: 500 predictions at 0.95 and 500 at 0.55, each group 75% correct: ECE with 1 bin 0.0000, with 10 bins 0.2000.
- Part 3 (true event probability 0.7; expected Brier / log loss / |q − y|): q = 0.5: 0.250 0.693 0.500; 0.6: 0.220 0.632 0.460; 0.7: 0.210 0.611 0.420; 0.8: 0.220 0.639 0.380; 0.9: 0.250 0.765 0.340; 1.0: 0.300 inf 0.300.
- Part 4 (shift = more noise in the model's view of the true logits; T = 2.674 kept from Part 1 vs T refitted on 3000 labelled shifted examples): noise 0.3: accuracy 0.4909, ECE raw 0.2618, old T 0.0096, refitted 0.0059; 0.6: 0.4578, 0.3086, 0.0593, 0.0117; 0.9: 0.4269, 0.3654, 0.1237, 0.0134; 1.2: 0.3942, 0.4180, 0.1868, 0.0111.
- Part 5 (regression; y = 2x + noise with sd 0.2 + 0.8x, x ~ U(0, 1); model N(2x, 0.35²), right mean but constant and on average too small sd; recalibration fitted on 2000 calibration points, evaluated on 20,000 test points; R = empirical CDF of the PIT values F_t(y_t), so the recalibrated level for nominal p is the p-quantile of the PIT values):
  - Raw: calibration error Σ(p − p̂)² over p = 0.1…0.9 = 0.0456; nominal 50%: coverage 0.3533 (x < 0.3: 0.5484, x > 0.7: 0.2047), width 0.472, interval score 1.617; 80%: 0.5908 (0.8384, 0.3847), 0.897, 2.651; 90%: 0.6905 (0.9184, 0.4903), 1.151, 3.750.
  - Recalibrated: calibration error 0.0013; 50%: 0.4889 (0.7250, 0.3017), width 0.697, score 1.582; 80%: 0.7956 (0.9757, 0.6123), 1.516, 2.353; 90%: 0.8893 (0.9976, 0.7508), 2.057, 2.905.

Readings: temperature scaling cut ECE(15) from 0.2562 to 0.0073 and NLL from 1.6563 to 1.2392 without changing accuracy; the fitted T (2.674) is near the factor 2.5 used to sharpen the logits (not exactly, because of the added noise). Even the oracle has ECE 0.0856 at n = 200 with 15 bins and 0.2775 with 200 bins: ECE of a perfectly calibrated model is positive in finite samples and grows with bins. Raw ECE barely moves with M (0.2561–0.2567 at n = 20000) because every bin is overconfident, so all gaps have the same sign. The 1-bin ECE of the cancellation case is exactly 0. The improper absolute error is minimized by reporting 1.0. Under shift the old T leaves ECE rising to 0.1868; refitting needs labelled shifted data. Recalibration fixes average coverage (0.8893 at 90%) and improves the interval score (3.750 → 2.905) but not coverage by region (0.9976 vs 0.7508), because the model's interval width does not depend on x.

Note on the recalibration: Kuleshov et al. recommend fitting isotonic regression to the pairs (F_t(y_t), P̂(F_t(y_t))). Because P̂ is itself the empirical CDF of the PIT values, those pairs are already monotone, and the example uses that empirical CDF directly (with linear interpolation between order statistics via np.quantile). This is our simplification, stated in the article.

## Exercises (with answers)

1. **Understanding.** A model says "70%" on 1000 test cases and 700 are correct. Is it calibrated? Is it useful? — Answer: It is calibrated at that confidence level, on that population. Usefulness needs sharpness and accuracy: the base-rate forecaster that always says the class frequency is calibrated but ignores the input (Kuleshov §2.1, §3.1; Ovadia §3).
2. **Hand calculation.** (i) Logits (2, 0); compute the top-class probability at T = 1 and T = 2. (ii) Two groups of 500: confidence 0.95 and 0.55, each 75% correct. ECE with one bin and with ten bins? (iii) Expected Brier score for reporting q = 0.8 when the true probability is 0.7. — Answers: (i) 1/(1 + e^{−2}) = 0.8808; 1/(1 + e^{−1}) = 0.7311; same predicted class. (ii) One bin: mean confidence 0.75 = accuracy 0.75, ECE 0. Ten bins: each group has gap 0.20 and weight 0.5, ECE 0.20 (matches the program's 0.0000 and 0.2000). (iii) 0.7·0.2² + 0.3·0.8² = 0.028 + 0.192 = 0.220 (program row q = 0.8). Note: the binary Brier here is the one-class version; the K-class sum doubles it for two classes.
3. **Boundary / counterexample.** After Kuleshov-style recalibration, the 90% intervals cover 88.93% of test points. Does this mean every user's interval is right 90% of the time? — Answer: No. Coverage is 99.76% for x < 0.3 and 75.08% for x > 0.7. Recalibration with a single map R fixes average calibration; if the base model's width does not follow the noise, conditional coverage stays wrong (consistent with Kuleshov §3.4 on equal-width intervals). The fix is a better base model (heteroscedastic σ(x)), not a better R.
4. **Transfer / method choice.** A team fitted T on last year's validation data. Inputs have since drifted, and labels arrive with a one-week delay. What should they do? — Answer: Do not trust the old T: in Ovadia et al. temperature-scaled ECE rose with shift, and in the example it rose from 0.0096 to 0.1868 while a refitted T stayed near 0.01. Use delayed labels to monitor ECE/NLL on recent data and refit T periodically; for large or unforeseen shift, methods that model epistemic uncertainty (ensembles in Ovadia's benchmark) degraded less. Any recalibration needs labelled data from the new distribution.
5. **Evidence judgment.** Paper A reports ECE 1.2% with 15 equal-width bins on 500 test images; paper B reports ECE 0.9% with 10 adaptive bins on 10,000 images. Which model is better calibrated? — Answer: The numbers are not comparable. Bin count, binning scheme and sample size all move ECE (in the example, the oracle's ECE ranged from 0.0014 to 0.2775 across settings). Compare on the same test set with the same estimator, and report a proper score (NLL or Brier) alongside it.
6. **Hand calculation (interval score).** A 90% interval is [1, 3]. Compute the interval score if y = 2 and if y = 4. — Answer: α = 0.1. y = 2: width 2, no penalty, score 2. y = 4: 2 + (2/0.1)(4 − 3) = 22.

## Chinese terminology

| English | 中文 |
|---|---|
| calibration / calibrated | 校准 / 校准良好的 |
| uncertainty calibration | 不确定性校准 |
| confidence (max softmax probability) | 置信度（最大 softmax 概率） |
| overconfident / underconfident | 过度自信 / 自信不足 |
| reliability diagram | 可靠性图 |
| expected calibration error (ECE) | 期望校准误差（ECE） |
| maximum calibration error (MCE) | 最大校准误差（MCE） |
| bin; equal-width / equal-mass (adaptive) bins | 分箱；等宽分箱 / 等量（自适应）分箱 |
| post-hoc recalibration | 事后重新校准 |
| temperature scaling | 温度缩放 |
| Platt scaling | Platt 缩放 |
| histogram binning | 直方图分箱 |
| isotonic regression | 保序回归 |
| validation (calibration) set | 验证集（校准集） |
| negative log-likelihood (NLL) | 负对数似然（NLL） |
| Brier score | Brier 分数 |
| (strictly) proper scoring rule | （严格）适当评分规则 |
| logarithmic score / log loss | 对数评分 / 对数损失 |
| sharpness | 锐度 |
| CRPS | 连续分级概率评分（CRPS） |
| interval score | 区间分数 |
| pinball (check) loss | 弹球损失（检验损失） |
| quantile / quantile function | 分位数 / 分位数函数 |
| predictive interval / coverage | 预测区间 / 覆盖率 |
| probability integral transform (PIT) value | 概率积分变换值（PIT 值） |
| recalibrator | 重新校准映射 |
| dataset shift | 数据集偏移 |
| out-of-distribution | 分布外 |

(温度缩放, 负对数似然, Brier 分数, 适当评分规则, 数据集偏移, 期望校准误差 follow the sibling `deep-ensembles` draft and `llm-calibration`.)

## Pitfalls for the writer

- Guo et al. found associations (depth, width, BatchNorm, weight decay), not causes; they say so.
- "Temperature scaling works best" is Guo's 2017 finding on their benchmarks; Reuters was the exception and they flag possible split/binning effects.
- ECE is not a proper scoring rule; a low ECE does not mean a good model. Do not present ECE as "the" calibration error.
- Equal-mass bins are not a cure: in the example they gave a larger value than equal-width for the scaled model at n = 20000 (0.0142 vs 0.0073). They change the estimator; they do not remove the dependence on settings.
- Kuleshov's guarantee is about calibration "given enough i.i.d. data" and is an average over inputs; do not claim per-input calibration.
- Kuleshov et al. fitted R on the training set in their own experiments; do not say they used a held-out set there.
- The example's shift is a toy (noise added to the model's view of the true logits), not the corruptions of Ovadia et al.
- Ovadia's "ensembles best" is an empirical finding on their benchmarks; MNIST ordering differed (SVI best).
- G&R scores are positively oriented; the article's BS and LL are losses. Say which.
- Do not confuse calibration temperature with sampling temperature in LLM decoding (`sampling-temperature`).
