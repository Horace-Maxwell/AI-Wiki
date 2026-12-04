# data-drift — fact sheet (batch 018)

## Scope

**This article answers:** what data drift is (a change in the input distribution P(x) between the data a model was built on and the data it now sees), how to test for it with two-sample tests (Kolmogorov–Smirnov for one numeric feature, chi-square for categories, MMD for several features jointly, a domain classifier), what the population stability index (PSI) is and why its rule-of-thumb cut-offs need care, why testing many features needs a multiple-testing correction, and when drift does or does not hurt accuracy. A toy example measures power against sample size and shift size, the false-alarm rate across 50 features with and without correction, a joint change MMD sees but per-feature tests miss, PSI under no shift, and two drifts with opposite consequences for accuracy.

**Neighbouring topics (catalogue IDs):**
- Published, link: `domain-adaptation` (covariate shift as an adaptation assumption, importance weighting — link, do not re-teach), `hypothesis-testing`, `p-values`, `statistical-power`, `multiple-testing` (Bonferroni, Holm, BH in depth), `permutation-tests`, `kl-divergence`, `kernel-trick`, `ml-lifecycle`, `data-pipelines` (schema and skew checks).
- Batch-018 siblings / later, inline code: `ml-monitoring` (what to watch and how to alert; this article is the statistics of one layer), `concept-drift` (P(y|x) change and label shift), `out-of-distribution` (single-example novelty), `ml-observability`.

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `rabanser-failing-loudly-2019-scoped-018` (new) | S. Rabanser, S. Günnemann, Z. C. Lipton, "Failing Loudly: An Empirical Study of Methods for Detecting Dataset Shift", NeurIPS 2019 (per PDF p. 2 footer), arXiv:1810.11953v4 (28 Oct 2019), pdftotext, cited by section. Read the main paper in full: abstract, §1, §2, §3 (3.1 dimensionality reduction, 3.2 statistical hypothesis testing incl. Eqs. 2–5, 3.3, 3.4), §4 experiments setup, §5 discussion incl. Tables 1–2 (values read from extracted text) and the captions of Figs. 2–4, §6 conclusions. Not read: references in detail, the supplementary appendix (full p-value curves and per-shift results). |
| `gretton-kernel-two-sample-2012-scoped-018` (new) | A. Gretton, K. M. Borgwardt, M. J. Rasch, B. Schölkopf, A. Smola, "A Kernel Two-Sample Test", JMLR 13 (2012) 723–773, PDF from jmlr.org, pdftotext, cited by journal page. Read: abstract and §1 (pp. 723–725); §2.1–2.2 incl. Definition 2, Lemma 4, Theorem 5, Lemma 6 (unbiased estimator) (pp. 725–729); §3.1–3.2 hypothesis testing and the negative result (Example 1) (pp. 730–731); the bootstrap remark on p. 737; the opening of §8 on kernel width and the median heuristic (pp. 747–748). Not read: §§4–7 proofs and bounds in detail, the rest of §8, appendices. Note: p. 731 states the power definition incorrectly (describes it as the probability of wrongly accepting); do not cite that sentence. |
| `dupisanie-population-stability-2023-scoped-018` (new) | J. du Pisanie, C. J. Budde, J. S. Allison, I. J. H. Visagie, "A critical review of existing and new population stability testing procedures in credit risk scoring", arXiv:2303.01227v1 (2 Mar 2023), 20-page preprint, pdftotext. Read pp. 1–9: abstract, §1, §2 (2.1–2.4), §3.1 (hypothesis and parametric-bootstrap critical values), §3.2 (PSI, Eq. 2, Lewis's bands, Yurdakul & Naranjo as reported), §3.3–3.4, §3.5 (KS and the large-sample problem, gender example), opening of §3.6. Not read: rest of §3.6, §3.7 overlap statistic, §4 numerical examples, §5, references. |
| `shankar-operationalizing-ml-2022-scoped-018` (shared with ml-monitoring) | arXiv:2209.09125v1; used here only §5.1.2 (hard/soft/drift errors; KL divergence between historical and live features; many-columns false alarms; natural vs unnatural drift; refit summarising functions). |

Primary sources NOT read (cite only as reported, or not at all): Lewis (1994) "The Art and Science of Credit Scoring" (origin of the PSI bands, as reported by du Pisanie et al.); Siddiqi's scorecard book; Yurdakul & Naranjo (2020, J. Risk Model Validation) and Yurdakul's 2018 dissertation (download blocked by a bot check; not bypassed) — their results only as reported by du Pisanie et al.; Shimodaira (2000) and Quiñonero-Candela et al. (2009) on covariate shift — not read, not cited; Lipton et al. 2018 BBSD — only as described by Rabanser; Benjamini–Hochberg 1995 — covered by the published `multiple-testing` article.

## Key claims

1. ML systems depend on assumptions about their inputs (such as i.i.d. data) and tend to fail silently; Rabanser et al. study how to make them "fail loudly" by detecting dataset shift. [Rabanser abstract, §1]
2. Shift detection is framed as a two-sample test: with labelled source data from p and unlabelled target data from q, test H0: p(x) = q(x′) against HA: p(x) ≠ q(x′). [Rabanser §3]
3. Covariate shift is the special case q(x, y) = q(x) p(y|x): the input distribution changes, the conditional of labels given inputs does not; label shift is q(x, y) = q(y) p(x|y). [Rabanser §2] (Detailed treatment: `domain-adaptation` article; label shift belongs to `concept-drift`.)
4. Their pipeline: reduce dimension (none, PCA, sparse random projection, autoencoders, the softmax outputs of the deployed label classifier "BBSDs", its hard predictions "BBSDh", or a domain classifier), then run two-sample tests. [Rabanser §3.1, Fig. 1]
5. Dimension reduction can hide shifts: one can construct cases where inputs shift but the reduced representation does not, so the approach is empirical and not a defence against adversarial shifts. [Rabanser §3.1]
6. Kolmogorov–Smirnov: the statistic is the largest absolute difference between the two empirical CDFs; under H0 it follows the Kolmogorov distribution. With K univariate tests, they combine p-values with Bonferroni: reject if the minimum p-value is below α/K, which is conservative but needs no assumption about dependence among tests. [Rabanser §3.2, Eq. 4]
7. For categorical outputs (hard predictions) they use Pearson's chi-square test of homogeneity on a 2 × C table, with C − 1 degrees of freedom. [Rabanser §3.2, Eq. 5]
8. For multivariate representations they use the maximum mean discrepancy with an unbiased estimate, a Gaussian kernel with bandwidth set to the median distance between points in the pooled sample, and a permutation test for the p-value. [Rabanser §3.2, Eqs. 2–3]
9. A domain classifier is trained on half the data to tell source from target; its accuracy on the other half is tested against chance (0.5) with a binomial test. [Rabanser §3.2 "Binomial Testing", §3.1]
10. Experiments: MNIST and CIFAR-10 with simulated shifts (adversarial, class knock-out, Gaussian noise, image rotations/translations/zoom, combinations), affected fractions 10%, 50%, 100%, target sample sizes from 10 to 10000, α = 0.05, five random splits. [Rabanser §4]
11. Findings: BBSDs (softmax outputs of the label classifier) was the best dimension reduction overall; aggregated univariate tests with Bonferroni performed comparably to multivariate MMD tests; the domain classifier did poorly with ≤ 100 samples but caught up with more. [Rabanser §5 "Univariate VS Multivariate", "Dimensionality Reduction Methods", Table 1a]
12. Large shifts were detectable better than chance with about 20 samples (BBSDs); small shifts needed orders of magnitude more; a 10% affected fraction was hard to detect, 50% and 100% were detectable with about 50 samples. [Rabanser §5 "Shift Strength", Table 2]
13. Not every detected shift hurts: on COIL-100, splitting images by rotation angle was detected as a shift but did not harm classifier accuracy; the original MNIST train/test split showed a statistically detectable but harmless shift (sixes drawn differently; KS p = 2.7 × 10⁻¹⁰ against a Bonferroni threshold of 6.3 × 10⁻⁵). [Rabanser §5 "Individual Examples", "Original Splits"]
14. Without assumptions, shift can degrade performance arbitrarily, yet in practice many shifts are benign; they propose labelling the samples the domain classifier finds most target-like and checking accuracy on those to judge malignancy. [Rabanser §3.4]
15. Gretton et al. define MMD as the largest difference in expectations over functions in a class F; with F the unit ball of a reproducing-kernel Hilbert space, the squared MMD equals the squared distance between the two mean embeddings. [Gretton Def. 2, Lemma 4, pp. 725–727]
16. With a universal (or characteristic) kernel such as the Gaussian, MMD = 0 if and only if p = q; a degree-two polynomial kernel cannot distinguish distributions with the same mean and variance but different kurtosis. [Gretton Theorem 5 and preceding text, p. 727–728]
17. Squared MMD can be written with kernel evaluations, E k(x,x′) − 2E k(x,y) + E k(y,y′), and estimated without bias by averaging over pairs within each sample (excluding i = j) and across samples; cost is quadratic in sample size. [Gretton Lemma 6, pp. 728–729; §1 p. 724]
18. No two-sample test can guarantee detection at a fixed sample size without assumptions about how p and q differ (their Example 1). [Gretton §3.2, p. 731]
19. The median-distance kernel width is a heuristic; the paper reports it had little effect on the asymptotic null distribution in their experiments. [Gretton §8 opening, p. 748]
20. du Pisanie et al.: banks test "population stability" — whether the distribution of attributes now matches that at scorecard development — because default outcomes are known only after the outcome period (e.g. 12 months). [du Pisanie §1]
21. PSI is defined on k groups as Ψ = Σ (P_j − q_j) log(P_j / q_j), with q the development proportions and P the review proportions; it is the most widely used population stability measure. [du Pisanie §3.2, Eq. 2]
22. The common bands, attributed to Lewis: PSI < 0.1 no substantial change; 0.1–0.25 small change; ≥ 0.25 substantial change. [du Pisanie §3.2] (Lewis not read.)
23. Critiques reported: the bands ignore sample size and the number of groups; the PSI's null critical value falls as sample size grows and rises with the number of groups; Yurdakul & Naranjo show a rescaled PSI is asymptotically chi-square (as reported); PSI becomes infinite when a group is empty in one sample. [du Pisanie §3.2]
24. Critical values for any such measure can be approximated by simulating multinomial samples under H0 (a parametric bootstrap). [du Pisanie §3.1]
25. With very large samples, classical tests reject for tiny changes: in their example, 50% vs 50.5% male in two samples of 100000 gave a KS p-value of 0.15%, a change most practitioners would not call instability. [du Pisanie §3.5]
26. Population stability measures cannot tell a real population change from an unstable measurement of an attribute, and they say nothing by themselves about the effect on predictions. [du Pisanie §1 bullet list]
27. Practitioners track distance metrics (e.g. KL divergence) between historical and live features to catch soft and drift errors; with many columns, the chance that at least one violates constraints is high. Slow natural drift was less worrying to interviewees than sudden "unnatural" drift from broken data; any function that summarises data (bucket boundaries, vocabularies) needs refitting as data drift. [Shankar §5.1.2]

## Equations

KS statistic (Rabanser Eq. 4):
$$D=\sup_z\lvert F_p(z)-F_q(z)\rvert$$
$F_p,F_q$: empirical CDFs of reference and current samples.

Unbiased squared MMD (Gretton Lemma 6; Rabanser Eq. 3), Gaussian kernel:
$$\widehat{\mathrm{MMD}}^2=\frac{1}{m(m-1)}\sum_{i\ne j}k(x_i,x_j)+\frac{1}{n(n-1)}\sum_{i\ne j}k(y_i,y_j)-\frac{2}{mn}\sum_{i,j}k(x_i,y_j)$$
$k(a,b)=\exp(-\lVert a-b\rVert^2/\sigma^2)$ in our code, σ² = median squared pairwise distance in the pooled sample (a variant of the median heuristic; Rabanser writes the kernel with σ = median distance).

PSI (du Pisanie Eq. 2):
$$\mathrm{PSI}=\sum_{j=1}^{k}(P_j-q_j)\ln\frac{P_j}{q_j}$$

Null size of PSI (our derivation via (P−q)ln(P/q) ≈ (P−q)²/q for small differences, E(P_j−q_j)² ≈ q_j(1−q_j)(1/n+1/m)):
$$\mathbb E[\mathrm{PSI}]\approx(k-1)\left(\frac1n+\frac1m\right)$$
n: current sample size; m: reference sample size; k: bins. For k = 10, m = 5000: n = 100 → 0.092, n = 1000 → 0.0108, n = 100000 → 0.0019 (toy measured 0.087, 0.010, 0.002). Also exact identity: PSI = KL(P‖q) + KL(q‖P) (our algebra).

Multiple testing (standard; our calculation): with K independent null features at level α,
$$\Pr(\text{at least one false alarm})=1-(1-\alpha)^K$$
K = 50, α = 0.05: 0.923; expected false alarms 2.5. Bonferroni: test each at α/K = 0.001.

## Worked example (example.py; synthetic, seed 2019)

KS p-values use the asymptotic Kolmogorov series with effective size nm/(n+m) (no small-sample correction); chi-square tail via the regularized gamma series; MMD p-value from 100 permutations.

1. KS power at α = 0.05, 300 trials, equal sample sizes, normal mean shift (in sd):
   - shift 0.0: 0.05, 0.03, 0.04, 0.04 (n = 50, 200, 1000, 5000) — false-alarm rate at or below 5%.
   - 0.1: 0.08, 0.10, 0.45, 0.99. 0.2: 0.12, 0.33, 0.98, 1.00. 0.5: 0.54, 0.99, 1.00, 1.00.
   - shift 0.02 sd with n = 200000: KS = 0.0106, p = 3.8e-10.
2. Chi-square, 4 categories, (0.40, 0.30, 0.20, 0.10) → (0.36, 0.30, 0.22, 0.12): power 0.13 / 0.45 / 0.99 at n = 200 / 1000 / 5000; false-alarm rates 0.05 / 0.06 / 0.04.
3. Correlation 0 → 0.6 with N(0,1) marginals, n = 200, 100 trials: per-feature KS + Bonferroni 0.04, MMD 0.96; no change (ρ = 0): 0.03 and 0.03.
4. PSI, 10 decile bins from 5000 reference points, 100 draws: no shift n = 100 mean 0.087 (95th pct 0.159); n = 1000 0.010 (0.017); n = 100000 0.002 (0.002). With n = 100000: shift 0.10 sd → 0.017, 0.25 → 0.076, 0.50 → 0.270.
5. 50 features, n = 500, KS each, 200 checks:
   - no drift: no correction — any alarm 0.89, 2.35 false alarms per check; Bonferroni 0.07, 0.08; BH 0.07, 0.09.
   - 5 features drifted by 0.2 sd: no correction — any alarm 1.00, 3.93 of 5 found, 2.15 false; Bonferroni 0.83, 1.41 found, 0.04 false; BH 0.85, 1.93 found, 0.12 false.
6. Label depends only on x1 (y ≈ 1 when 0 < x1 < 1.5); linear logistic model fitted on 20000 reference points:
   - reference: KS(x1) 0.016, KS(x2) 0.013, accuracy 0.814.
   - x2 shifted 2.0 sd: KS(x2) 0.685, accuracy 0.821.
   - x1 shifted 0.5 sd: KS(x1) 0.197, accuracy 0.731.

Interpretation for the writer: power depends on both shift size and sample size (0.1 sd needs thousands; 0.5 sd needs ~200); huge samples flag trivial shifts; per-feature tests miss joint changes MMD sees; PSI under no shift is large for small samples (0.087 at n = 100 is close to the 0.1 band) and tiny for large ones, so a fixed 0.1 cut-off means different things; uncorrected tests over 50 features alarm on ~9 in 10 clean checks; Bonferroni/BH bring this near 5% (0.07 observed with 200 checks, sampling se ≈ 0.018) at the price of missing many real 0.2 sd drifts (1.41 or 1.93 of 5 found); BH finds more than Bonferroni. Strong drift in an irrelevant feature leaves accuracy unchanged (0.814 → 0.821, within noise), while a moderate drift in the relevant feature into a region where the linear model is wrong costs 8 points (0.814 → 0.731).

## Exercises (with answers)

1. (Understanding) What does a significant KS test on one feature tell you, and what not? Answer: that the feature's distribution in the current window likely differs from the reference. Not how big or important the change is (with huge n tiny changes are significant), not whether accuracy fell, not whether P(y|x) changed.
2. (Hand calculation) Reference proportions (0.5, 0.3, 0.2), current (0.4, 0.3, 0.3). PSI? Answer: (0.4−0.5)ln(0.8) + 0 + (0.3−0.2)ln(1.5) = (−0.1)(−0.2231) + 0.1(0.4055) = 0.0223 + 0.0405 = 0.0628 → below 0.1, "no substantial change" under the bands; but whether it is beyond noise depends on n: with m = n = 1000 and k = 3, E[PSI | no shift] ≈ 2(0.001+0.001) = 0.004, so 0.063 is far above noise.
3. (Hand calculation) 50 features, α = 0.05, no drift, independent tests: chance of at least one alarm, and the Bonferroni level. Answer: 1 − 0.95^50 = 0.923; α/50 = 0.001. Toy: 0.89 observed (KS p-values are slightly conservative).
4. (Boundary/counterexample) Give a drift that every per-feature test misses but that a joint test catches. Answer: change the correlation between two features while keeping each marginal fixed (toy: ρ 0 → 0.6, per-feature KS 0.04, MMD 0.96).
5. (Transfer/method choice) A credit model has 300 features, monthly windows of 200000 applications, and default labels after 12 months. Which drift checks? Answer: per-feature tests will flag almost everything at this n; use effect-size style measures (PSI with sample-size-aware thresholds, KS statistic itself rather than its p-value) prioritised by feature importance, plus drift on the model's score distribution (BBSD idea), a multiple-testing correction or false-discovery control when alerting, and periodic labelled checks; treat alarms as prompts to investigate, not automatic retraining.

## Chinese terminology

| English | Chinese |
|---|---|
| data drift | 数据漂移 |
| dataset shift / distribution shift | 数据集偏移 / 分布偏移 |
| covariate shift | 协变量偏移 |
| label shift | 标签偏移 |
| concept drift | 概念漂移 |
| two-sample test | 双样本检验 |
| Kolmogorov–Smirnov test | Kolmogorov–Smirnov 检验（KS 检验） |
| empirical CDF | 经验累积分布函数 |
| chi-square test of homogeneity | 卡方齐性检验 |
| maximum mean discrepancy | 最大均值差异（MMD） |
| kernel, Gaussian kernel, bandwidth | 核、高斯核、带宽 |
| median heuristic | 中位数启发式 |
| mean embedding | 均值嵌入 |
| permutation test | 置换检验 |
| domain classifier | 域分类器 |
| dimensionality reduction | 降维 |
| population stability index | 群体稳定性指数（PSI） |
| rule of thumb | 经验法则 |
| statistical power | 统计功效 |
| false alarm | 误报 |
| significance level | 显著性水平 |
| multiple testing | 多重检验 |
| family-wise error rate | 族错误率 |
| false discovery rate | 错误发现率 |
| Bonferroni correction | Bonferroni 校正 |
| Benjamini–Hochberg (BH) | Benjamini–Hochberg（BH）程序 |
| benign / harmful (malignant) shift | 良性 / 有害偏移 |
| effect size | 效应量 |

## Pitfalls for the writer

- Rabanser's results are on image data (MNIST, CIFAR-10) with simulated shifts; do not generalise percentages to tabular monitoring.
- The PSI bands come from Lewis via du Pisanie; Lewis was not read. Yurdakul & Naranjo results are as reported only.
- The null-PSI approximation and the PSI = symmetric KL identity are ours.
- Gretton's tests in §§4–5 (bounds, bootstrap) were not read in detail; our example uses permutations as Rabanser does.
- Our MMD kernel uses σ² = median squared distance, a variant; say "median heuristic" loosely, not "exactly as in the paper".
- Bonferroni observed 0.07 > 0.05 is within noise of 200 checks; do not say Bonferroni failed.
- Accuracy change in example 6 comes from model misspecification (linear model, nonlinear truth), not from covariate shift per se; covariate shift with a correct model does not change the Bayes rule (see domain-adaptation).
- Concept drift (P(y|x) change) is a separate topic; do not teach it.
