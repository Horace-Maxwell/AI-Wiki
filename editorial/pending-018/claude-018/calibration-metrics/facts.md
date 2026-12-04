# calibration-metrics — fact sheet (batch 018)

## Scope

**This article answers:** how to measure whether predicted probabilities are calibrated, and how far to trust the measurement. It covers reliability diagrams (as tables), the binned expected calibration error (ECE) and the maximum calibration error (MCE), binning choices (number of bins, equal-width vs equal-mass bins), the small-sample bias of the plug-in ECE (positive even for a perfectly calibrated model) and the cancellation that hides miscalibration inside a bin, the Brier score and its decomposition into reliability, resolution and uncertainty, the log loss, proper scoring rules (why a calibration number alone can be gamed: a constant base-rate forecast has ECE ≈ 0 but no resolution), and top-label vs classwise (marginal) calibration in the multiclass case. It does NOT cover recalibration methods (temperature scaling, Platt scaling, isotonic regression, histogram binning as a method) — those belong to `uncertainty-calibration` and `llm-calibration`.

**Neighbouring topics (catalogue IDs):**
- Published, link: `uncertainty-calibration` (definition of calibration, ECE equation, Nixon's four issues listed briefly, temperature scaling, proper scoring rule definition, Brier and log loss formulas, regression calibration; this article goes deeper on measurement and must not repeat its recalibration content), `llm-calibration` (binary confidence of LLM answers), `cross-entropy` (log loss; owns the alias "log loss"), `deep-ensembles`, `conformal-prediction`, `bootstrap` (confidence intervals for a metric), `model-evaluation`, `mean-squared-error`.
- Batch-018 siblings or unpublished, inline code only: `regression-metrics`, `confusion-matrix`, `precision-recall`, `roc-auc`, `pr-auc`, `cross-validation`, `slice-evaluation`, `evaluation-reporting`.

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `vision-robust-calibration` (reuse, unchanged row: Guo et al., "On Calibration of Modern Neural Networks", arXiv 1706.04599 v2) | I read the v2 PDF (arXiv:1706.04599v2, 3 Aug 2017; same version as the row's HTML URL) as extracted text: abstract and §1 (pp. 1–2), §2 Definitions in full (pp. 2–3: Eq. (1) perfect calibration, reliability diagrams with M bins of width 1/M, right-closed intervals ((m−1)/M, m/M], acc and conf, diagrams do not show bin counts, Eq. (2)–(3) ECE attributed to Naeini et al. 2015, Eq. (4)–(5) MCE, NLL Eq. (6)), §3 the NLL–accuracy disconnect paragraph (p. 4), Table 1 caption (ECE with M = 15 bins), supplementary §S1 (ECE as a Riemann–Stieltjes sum, p. 11). Not read: §4–§6 in detail, other supplementary sections. |
| `nixon-measuring-calibration-2019-scoped-017` (reuse, unchanged row) | arXiv v2 PDF (7 Aug 2020) re-read 2026-12-04, pp. 1–6: abstract, §1, §2.1–2.3, §3.1–3.4, §4.1–4.5 (class conditionality, adaptivity/ACE with equal-count ranges, maximum probability/SCE with its equation, norm, thresholding), §5.1 with Tables 1–2, §5.2 opening. Not read: §5.3 onward, appendix; venue not checked. |
| `kumar-verified-calibration-2019-scoped-018` (new) | A. Kumar, P. Liang, T. Ma, "Verified Uncertainty Calibration", NeurIPS 2019 (per p. 1 footer), arXiv:1909.10155v2 (31 Jan 2020). PDF text extracted, read pp. 1–10: abstract, §1, §2.1 (Definition 2.1 ℓ2 calibration error; ℓ1 version called ECE; 50% dogs / 50% cats constant predictor is calibrated but not useful; MSE = Brier score is squared calibration error plus a sharpness term), §2.2 (Definition 2.3 top-label, Definition 2.4 marginal calibration error), §2.3 (Definition 2.5 equal-width vs uniform-mass binning), §3 (Definition 3.1 binned version, Example 3.2, Proposition 3.3 binning underestimates error, §3.1 experiments: with 15 bins ImageNet error looks ≈ 0.02 but is at least twice as high), §4.1–4.2 skimmed (scaling-binning calibrator), §5 (Definitions 5.1 plug-in and 5.2 debiased estimators, Theorems 5.3–5.4, total bias B/n), §5.1, §6, §7 incl. future-work item 6 (plug-in ℓ1 ECE also biased; Appendix G heuristic). Not read: appendices A–G, Figure 3 details. |
| `gneiting-raftery-scoring-2007-scoped-017` (reuse, unchanged row) | Author-hosted JASA PDF re-read 2026-12-04: §1 (p. 359: maximise sharpness subject to calibration; calibration joint property, sharpness property of forecasts only; scores as positively oriented rewards), §2.3 skill scores (p. 362: climatological forecasts calibrated by construction but often lack sharpness; skill scores generally improper; Murphy 1973 Brier skill score asymptotically proper), §3 Examples 1 (quadratic/Brier score, Brier 1950) and 3 (logarithmic score, unbounded, Good 1952) (p. 363). Not read beyond those for this topic. |
| `brocker-decomposition-2009-scoped-018` (new) | J. Bröcker, "Reliability, sufficiency, and the decomposition of proper scores", arXiv:0806.0813v2 (1 Dec 2008, 12 pp.); published in Quarterly Journal of the Royal Meteorological Society 135(643), 1512–1519, 2009 (Crossref metadata). PDF text extracted; read pp. 1–8: abstract, §1 (reliability defined; the climatological forecast is always reliable but uninformative; the decomposition is well known for the Brier score, citing Murphy & Winkler 1987, Murphy 1996, and DeGroot & Fienberg 1982 for binary proper scores), §2 (reliability condition Eq. (1), scoring function, divergence, entropy, Table 1 incl. Brier entropy p(1−p), Eqs. (6)–(13): expected score = uncertainty − resolution + reliability; resolution term reduces to a variance for the Brier score, called sharpness term in a footnote), §3 sufficiency and Eq. (15), the closing bullets (impossible to say how a score ranks unreliable forecasts). Not read: appendices A–C. |
| `sklearn-model-evaluation-1-7-scoped-018` (reuse, unchanged row) | Same scikit-learn 1.7 page, read for this topic: §3.4.1 table (Brier score and log loss strictly consistent for the mean of class indicators; footnote: Brier score is squared error for classification), §3.4.4.12 log loss (binary and multiclass formulas), §3.4.4.18 Brier score loss (multiclass definition in [0, 2], binary version usually halved to [0, 1], scale_by_half; strictly proper; "a lower Brier score loss does not always mean a better calibration" because of the calibration-loss/refinement-loss decomposition, citing Bella et al. 2012 and Flach & Matsubara 2008). |

Notes consulted for orientation only: none from the user's Obsidian vault.

Not read (not cited): Murphy (1973) "A new vector partition of the probability score" (AMS journal page returned HTTP 403 to automated fetch; no open copy read) — the decomposition is cited through Bröcker 2009, who names it as well known for the Brier score; Murphy & Winkler 1987; DeGroot & Fienberg 1983; Naeini et al. 2015 (ECE/MCE originators, named only as cited by Guo); Brier 1950; Ovadia et al. 2019 (used in `uncertainty-calibration`, not here); scikit-learn calibration.html (downloaded but not read, not cited); Kull et al. 2019 classwise calibration.

## Key claims

1. Guo et al. define perfect calibration as P(Ŷ = Y | P̂ = p) = p for all p; it cannot be computed from finitely many samples because P̂ is continuous, so empirical approximations are needed. [guo §2, Eq. (1), p. 2]
2. A reliability diagram groups predictions into M bins of width 1/M, interval ((m−1)/M, m/M], and plots each bin's accuracy against its average confidence; a calibrated model lies on the diagonal. Reliability diagrams do not show how many samples fall into each bin. [guo §2, p. 2]
3. ECE (attributed to Naeini et al. 2015) is the bin-size-weighted average of |acc(B_m) − conf(B_m)| over M equally spaced bins. [guo §2, Eq. (3), p. 3]
4. MCE (also Naeini et al.) is the largest bin gap, meant for high-risk applications that care about the worst case; for perfectly calibrated classifiers ECE and MCE both equal 0. [guo §2, Eqs. (4)–(5), p. 3]
5. Guo et al. report ECE with M = 15 bins. [guo Table 1 caption]
6. As n grows, ECE with M bins converges to an M-term Riemann–Stieltjes sum approximating the expected calibration gap. [guo §S1, p. 11]
7. Networks can overfit the NLL without overfitting 0/1 loss: on CIFAR-100 test error dropped from 29% to 27% while NLL got worse; accuracy improved "at the expense of well-modeled probabilities". [guo §3, p. 4]
8. In Guo et al.'s implementation, ECE uses equally spaced bins and only the maximum (predicted-class) probability; Naeini et al.'s framing leaves the binning and the multiclass treatment ambiguous. [nixon §2.1, p. 2]
9. Because confident models push most predictions into the top bins, only one or two bins often dominate ECE. [nixon §3.2, p. 4]
10. The number of bins sets a bias–variance trade-off: more bins give finer measurement but each bin's estimate gets noisier. [nixon §3.3, p. 4]
11. Over- and underconfident predictions falling in the same static bin can cancel, giving near-zero error; it can be hard to tell real improvement from cancellation. [nixon §3.4, p. 4]
12. Nixon et al. propose computing error per class and averaging (class conditionality), the Adaptive Calibration Error (ACE) with ranges holding equal numbers of predictions, and the Static Calibration Error (SCE), which bins each class probability separately; with infinite data and bins, SCE is zero if and only if the model is calibrated, unlike ECE. [nixon §4.1–4.3, p. 5]
13. On CIFAR-10, the top-label ECE of histogram binning was about one third of its class-conditional ECE (0.0070 vs 0.0212). [nixon §5.1, Table 1, p. 6]
14. Nixon et al. find the rank ordering of recalibration methods changes drastically with the calibration measure; they recommend class conditioning, adaptive binning and the L2 norm. [nixon abstract, p. 1]
15. Kumar et al. define the ℓ2 calibration error CE(f) = (E|f(X) − E[Y | f(X)]|²)^½ and note the ℓ1 version is known as ECE. [kumar §2.1, Definition 2.1, p. 3]
16. Calibration alone is not sufficient: with 50% dogs and 50% cats, always predicting 0.5 is calibrated but not useful; MSE (the Brier score) is the sum of the squared calibration error and a sharpness term. [kumar §2.1, p. 3]
17. Top-label calibration error looks only at the probability of the top prediction; marginal calibration error checks, for each class k, f(X)_k against P(Y = k | f(X)_k); prior multiclass work mostly measured only top-label calibration. [kumar §2.2, Definitions 2.3–2.4, p. 3]
18. Bins are typically equal width or uniform mass (each bin holds an equal number of values). [kumar §2.3, Definition 2.5, p. 4]
19. For any binning scheme, a model can be constructed whose binned calibration error is 0 while its true calibration error is at least 0.49 (under- and over-estimates cancel within each bin); binning always gives a lower value than the true error (Jensen's inequality), for any ℓp error including ECE. [kumar §3, Example 3.2 and Proposition 3.3, pp. 4–5]
20. In their ImageNet experiment with uniform-mass bins, 15 bins suggested a calibration error of about 0.02 when the error was at least twice as high; measured error rose with more bins. [kumar §3.1, p. 5]
21. The usual plug-in estimate of the (squared) calibration error is biased upward: each bin term has bias about 1/n, accumulating to B/n; a debiased estimator from meteorology subtracts p̂_s ŷ_s(1 − ŷ_s)/(p̂_s n − 1) per bin and needs fewer samples (√B rather than B scaling). The plug-in ℓ1 ECE is also biased. [kumar §5, Definitions 5.1–5.2, pp. 8–9; §7 item 6, p. 10]
22. The Brier score is the quadratic scoring rule proposed by Brier (1950); the logarithmic score dates back at least to Good (1952) and has been criticised for being unbounded; both are strictly proper. [gr §3 Examples 1 and 3, p. 363]
23. Gneiting and Raftery describe the goal as maximising sharpness subject to calibration; calibration is a joint property of forecasts and outcomes, sharpness a property of forecasts only. [gr §1, p. 359]
24. Climatological forecasts are calibrated by construction but often lack sharpness; skill scores of the form (S_fcst − S_ref)/(S_opt − S_ref) are generally improper even when the underlying score is proper. [gr §2.3, p. 362]
25. Bröcker: the expected value of a strictly proper score decomposes as uncertainty − resolution + reliability (Eq. (13)); for the Brier score this is the well-known decomposition; the uncertainty term is the score of the climatological forecast, resolution is a variance of the conditional event probability around the climatology (larger is better), and reliability measures the average violation of reliability. [brocker §1 p. 3; §2 Eqs. (10)–(13), p. 6]
26. The climatological (base-rate) forecast is always reliable but not informative. [brocker §1, p. 2]
27. It is impossible in general to say how a proper score ranks unreliable forecasts; a lack of reliability in one can be outweighed by a lack of resolution in another. [brocker §3, p. 8]
28. scikit-learn's Brier score for K classes lies in [0, 2]; the binary version is usually halved to [0, 1]; a lower Brier score does not always mean better calibration because it also contains a refinement part. [sklearn §3.4.4.18]
29. scikit-learn's log loss is the negative log-likelihood of the true labels under the predicted probabilities, averaged over samples. [sklearn §3.4.4.12]

## Equations

(Same in both languages.)

$$\mathrm{ECE}=\sum_{m=1}^{M}\frac{|B_m|}{n}\,\big|\operatorname{acc}(B_m)-\operatorname{conf}(B_m)\big|,\qquad \mathrm{MCE}=\max_{m}\,\big|\operatorname{acc}(B_m)-\operatorname{conf}(B_m)\big|$$
B_m the predictions in bin m, n all predictions, acc the observed frequency (accuracy, or for a binary positive-class probability the share of positives), conf the mean predicted probability.

$$\mathrm{BS}=\frac1n\sum_{i=1}^{n}(p_i-y_i)^2=\mathrm{REL}-\mathrm{RES}+\mathrm{UNC}$$
Binary Brier score (sklearn's halved/binary form); p_i predicted probability of the positive class, y_i ∈ {0,1}.

$$\mathrm{REL}=\sum_{k}\frac{n_k}{n}\big(f_k-\bar o_k\big)^2,\qquad \mathrm{RES}=\sum_{k}\frac{n_k}{n}\big(\bar o_k-\bar o\big)^2,\qquad \mathrm{UNC}=\bar o\,(1-\bar o)$$
Group cases by distinct forecast value f_k (n_k cases, observed positive rate ō_k); ō the overall rate. The identity is exact when grouping by distinct values (proof: within group k, mean (f_k − y)² = (f_k − ō_k)² + ō_k(1 − ō_k); then Σ (n_k/n) ō_k(1 − ō_k) = ō(1 − ō) − Σ (n_k/n)(ō_k − ō)²). When forecasts within a bin differ, extra within-bin terms appear; this is our derivation, consistent with Bröcker Eq. (13) and Kumar's "squared calibration error plus sharpness".

$$\mathrm{cwECE}=\frac1K\sum_{k=1}^{K}\sum_{m=1}^{M}\frac{|B_{m,k}|}{n}\,\big|\operatorname{freq}_k(B_{m,k})-\operatorname{conf}_k(B_{m,k})\big|$$
Classwise ECE (Nixon's SCE): for each class k, bin the predicted probability of class k, compare with how often class k occurred; average over the K classes.

## Worked example (example.py; synthetic, seed 2018, < 1 s)

Binary world: z ~ N(0, 1.5²), true probability σ(z), labels drawn from it, n = 20000. Models: honest σ(z); overconfident σ(2.5z) (same ranking); constant = the base rate 0.5067 (it predicts "positive" for every case since 0.5067 > 0.5, so its accuracy equals the base rate; UNC = 0.5067 × 0.4933 = 0.249956).
- honest: acc 0.7372, ECE 0.0077, Brier 0.1767, log loss 0.5270.
- overconfident: acc 0.7372, ECE 0.1271, Brier 0.1965, log loss 0.6631.
- constant: acc 0.5067, ECE 0.0000, Brier 0.2500, log loss 0.6931.
- Reliability table (overconfident, 10 equal-width bins): (0.0,0.1] 5463 cases, mean p 0.027, freq 0.163, gap +0.136; (0.1,0.2] 1557, 0.145, 0.326, +0.181; … (0.4,0.5] 842, 0.449, 0.456, +0.007; (0.5,0.6] 824, 0.551, 0.556, +0.005; … (0.8,0.9] 1575, 0.854, 0.698, −0.156; (0.9,1.0] 5612, 0.972, 0.837, −0.136. The two end bins hold 11075 of 20000 predictions.
- Binning (overconfident, all 20000 | honest, first 300): equal-width M=5 ECE 0.1271 MCE 0.1462 | 0.0531, 0.1015; M=10 0.1271, 0.1809 | 0.0655, 0.1397; M=20 0.1284, 0.2019 | 0.0826, 0.3327; equal-mass M=10 0.1278, 0.1997 | 0.0692, 0.1690; equal-mass M=20 0.1278, 0.2000 | 0.0926, 0.2552.
- Bias of the honest model (true calibration error 0), 10 equal-width bins, 500 test sets: n=100 mean ECE 0.1014, 95th percentile 0.1415; n=1000 0.0323, 0.0464; n=10000 0.0101, 0.0145.
- Cancellation: 5000 predictions at 0.41 (true rate 0.71) and 5000 at 0.49 (true rate 0.19): M=10 ECE 0.0034; M=20 ECE 0.3050.
- Brier decomposition (honest and overconfident rounded to steps of 0.05; constant as is): honest BS 0.176899 = REL 0.000233 − RES 0.073290 + UNC 0.249956; overconfident 0.196960 = 0.019640 − 0.072636 + 0.249956; constant 0.249956 = 0 − 0 + 0.249956. Sums match to 6 decimals.
- Three classes, n = 30000: true class probabilities a permutation of (0.6, 0.3, 0.1), model gives (0.6, 0.1, 0.3) in the same permutation (top class and its probability right, the other two swapped). Accuracy 0.6004, top-label ECE 0.0004; classwise ECE per class 0.1330, 0.1366, 0.1334, mean 0.1343.

Interpretation: stretching logits keeps accuracy (0.7372) but ruins calibration (ECE 0.1271, worse Brier and log loss); the Brier decomposition puts the whole difference in REL (0.019640 vs 0.000233) while RES stays almost equal. The constant forecast has ECE 0 and REL 0 but RES 0, so its Brier score equals the uncertainty term — calibration without information. With many predictions the overconfident model's ECE barely moves with the bin scheme (0.1271–0.1284), but MCE does (0.1462–0.2019); on 300 predictions of an honest model, ECE ranges 0.0531–0.0926 depending on bins — all noise, since the true value is 0. Mean ECE of a perfect model falls roughly like 1/√n (0.1014 → 0.0323 → 0.0101). Coarse bins can hide gross miscalibration (0.0034 vs 0.3050). Top-label ECE misses errors in the non-top probabilities that classwise ECE catches.

## Exercises (with answers)

1. (Understanding) A model reports ECE 0.01. Name two reasons this alone does not show it is a good probability model. Answer: a constant base-rate forecast also has ECE ≈ 0 (no resolution) [kumar §2.1; brocker §1]; ECE depends on bins and sample size and only checks the top label [nixon §3–4; kumar §3]. Report a proper score (Brier, log loss) and the reliability table with counts.
2. (Hand calculation) Ten predictions: four at 0.9 of which 3 are correct, six at 0.6 of which 3 are correct (one bin each). ECE and MCE? Answer: gaps |0.75 − 0.9| = 0.15 and |0.5 − 0.6| = 0.10; ECE = 0.4·0.15 + 0.6·0.10 = 0.12; MCE = 0.15.
3. (Hand calculation) Binary forecasts: 0.2 on five cases (one positive), 0.8 on five cases (three positive). Brier score and its decomposition? Answer: ō = 0.4; REL = 0.5·0² + 0.5·(0.8 − 0.6)² = 0.02; RES = 0.5·(0.2 − 0.4)² + 0.5·(0.6 − 0.4)² = 0.04; UNC = 0.24; BS = 0.02 − 0.04 + 0.24 = 0.22. Direct: (0.64 + 4·0.04 + 3·0.04 + 2·0.64)/10 = 2.20/10 = 0.22.
4. (Boundary/counterexample) Can a model with ECE ≈ 0 at 10 bins be badly calibrated? Answer: yes; in the example two groups at 0.41 and 0.49 with true rates 0.71 and 0.19 share one bin and give ECE 0.0034 at 10 bins but 0.3050 at 20 [nixon §3.4; kumar Example 3.2, Proposition 3.3].
5. (Evidence judgment) Model A: ECE 0.06 on 200 test cases; model B: ECE 0.03 on 20000. Which is better calibrated? Answer: cannot tell; a perfectly calibrated model has mean ECE ≈ 0.10 at n = 100 and 0.03 at n = 1000 with 10 bins in the example, so A's value is within noise; compare on the same test set and bins, with bootstrap intervals or a debiased estimator [kumar §5].
6. (Transfer/method choice) A triage model ranks 5 diseases; doctors use the second and third probabilities too. Which measure? Answer: classwise (marginal) calibration error, not top-label ECE; in the example top-label ECE 0.0004 hides classwise ECE 0.1343 [kumar §2.2; nixon §4.1, §4.3].

## Chinese terminology

| English | Chinese |
|---|---|
| calibration metrics | 校准指标 |
| reliability diagram | 可靠性图 |
| reliability table | 可靠性表 |
| expected calibration error (ECE) | 期望校准误差（ECE） |
| maximum calibration error (MCE) | 最大校准误差（MCE） |
| bin, binning | 箱、分箱 |
| equal-width bins / equal-mass (uniform-mass) bins | 等宽分箱 / 等量分箱（每箱样本数相同） |
| plug-in estimator / debiased estimator | 插件估计量 / 去偏估计量 |
| cancellation | 抵消 |
| Brier score | Brier 分数 |
| reliability / resolution / uncertainty (decomposition terms) | 可靠性 / 分辨力 / 不确定性 |
| log loss | 对数损失 |
| proper / strictly proper scoring rule | 适当评分规则 / 严格适当评分规则 |
| sharpness | 锐度 |
| climatological (base-rate) forecast | 气候学预测（基础率预测） |
| top-label calibration | 首位标签校准 |
| classwise (marginal) calibration | 逐类（边际）校准 |
| overconfident / underconfident | 过度自信 / 信心不足 |

## Pitfalls for the writer

- ECE and MCE were introduced by Naeini et al. (2015); we know this only through Guo's attribution — say "attributed by Guo et al.".
- Murphy (1973) was not read; attribute the decomposition to "the classic decomposition of the Brier score (Murphy and others), as presented by Bröcker".
- The exact-sum property holds because we group by distinct forecast values (rounded forecasts). With continuous forecasts binned, the identity needs within-bin terms; do not claim exactness for arbitrary bins.
- The 1/√n behaviour of the honest model's ECE is an observation from our simulation plus the binomial standard error intuition; Kumar et al. prove results for the squared error of binned models (bias B/n), not an exact rate for ℓ1 ECE.
- Kumar's debiased estimator is for binned models (finitely many outputs) and the squared error; say so.
- In the binary example, ECE bins the probability of the positive class (as in Kumar's binary setup and classic weather reliability diagrams), not Guo's top-label confidence; the multiclass section uses top-label confidence for "top-label ECE".
- Brier score scales differ: sklearn binary (halved) in [0,1], multiclass in [0,2]; we use the binary form.
- Do not describe temperature scaling, Platt scaling or isotonic regression beyond a pointer to `uncertainty-calibration`.
- "Proper" is not a property of ECE; we show only that ECE can be gamed by a constant forecast; do not cite Ovadia here (not read for this topic).
