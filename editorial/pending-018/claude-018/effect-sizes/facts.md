# effect-sizes — fact sheet (batch 018)

## Scope

**This article answers:** how to report how big a difference is, not only whether it is statistically significant. It covers raw differences with confidence intervals; the standardized mean difference (Cohen's d family, Hedges' g correction, which standardizer was used); risk differences, odds ratios and relative error reduction for accuracy-type metrics; effect sizes for paired model comparisons on the same test items (the 2×2 agreement table, discordant pairs, McNemar's statistic, the paired interval, the odds of A winning a disagreement); effect sizes across training runs (Bouthillier et al.'s probability of outperforming P(A>B) with γ = 0.75); why p-values are not effect sizes (ASA 2016 principles); Cohen's small/medium/large labels and their caveats.

**Neighbouring topics (catalogue IDs):**
- Published, link: `hypothesis-testing` (p-values, null and alternative — do not re-teach), `statistical-power` (power and sample size — do not re-teach), `confidence-intervals` (Wilson interval, coverage), `bootstrap` (resampling mechanics), `randomized-experiments`, `heterogeneous-treatment-effects` (effect modification, scale dependence), `benchmark-design` (its §power already uses McNemar for item counts — do not repeat power planning), `slice-evaluation`, `multiple-testing`, `random-seeds`, `human-evaluation`.
- Batch-018 siblings, inline code only: `reproducibility` (sources of run-to-run variance, seed reporting), `ablation-studies`, `evaluation-reporting` (what a whole report contains).

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `asa-pvalues` (reuse, existing row, unchanged) | American Statistical Association press release "ASA Releases Statement on Statistical Significance and P-Values", 7 March 2016, 3-page PDF at amstat.org, read in full via pdftotext: lists the six principles verbatim, the alternatives statisticians use (estimation, intervals, Bayesian methods, likelihood ratios, Bayes factors, decision theory, FDR), quotes from R. Wasserstein and J. Utts, and states the full statement was published in *The American Statistician* with more than a dozen discussion papers. **The TAS article itself (Wasserstein & Lazar 2016, doi 10.1080/00031305.2016.1154108) was NOT read**: tandfonline.com returned a bot-check page (HTTP 403) and was not worked around. So the article attributes the six principles to the ASA statement as listed in the release, and does not quote the TAS paragraphs. |
| `lakens-effect-sizes-2013-scoped-018` (new) | D. Lakens, "Calculating and reporting effect sizes to facilitate cumulative science: a practical primer for t-tests and ANOVAs", *Frontiers in Psychology* 4:863 (2013), doi 10.3389/fpsyg.2013.00863, PMC3840331 full text (HTML, read in full as text): abstract, introduction, "Statistical significance and generalizability of effect size estimates", d family vs r family, bias correction, Cohen's d_s (Eqs. 1–4), Hedges' g correction factor (Eq. 4), "Interpreting Cohen's d" (benchmarks 0.2/0.5/0.8 are arbitrary; d = 0.1 suicide example; relate to literature), common language effect size (Eq. 5), d_z, d_rm, d_av (Eqs. 6–10), Table 1, eta squared family (Eqs. 11–16), Table 2 and η² benchmarks 0.01/0.06/0.14, the movie illustrative example (d_s = 1.13, CI [0.16, 2.06], g = 1.08, d_z = 1.50, CL 79% vs 93%), General discussion, Appendix. |
| `dror-hitchhiker-2018-scoped-018` (new) | R. Dror, G. Baumer, S. Shlomov, R. Reichart, "The Hitchhiker's Guide to Testing Statistical Significance in Natural Language Processing", ACL 2018 (long papers), pp. 1383–1392, ACL Anthology P18-1128 PDF, read in full via pdftotext: abstract, §1, §2.1 (δ(X) = M(A,X) − M(B,X), p-value definition, Type I/II), §2.2 Table 1, §3.1–3.3 (parametric vs non-parametric, paired t, sign, McNemar, Wilcoxon, permutation, paired bootstrap, decision tree Fig. 1), §4 survey (Table 2: ACL'17 180 experimental papers, 63 with significance tests, 21 unnamed, 6 of 42 wrong; TACL 33 papers, 15 without tests; multiplicity 3/110 and 4/19; misuse of the word "significant"; Table 3), §5 open issues (dependent observations, cross-validation), §6. |
| `fagerland-mcnemar-2013-scoped-018` (new) | M. W. Fagerland, S. Lydersen, P. Laake, "The McNemar test for binary matched-pairs data: mid-p and asymptotic are better than exact conditional", *BMC Medical Research Methodology* 13:91 (2013), doi 10.1186/1471-2288-13-91, PMC3716987 full text (HTML as text): abstract, background (two examples), Methods (notation, paired 2×2 Table 3, asymptotic McNemar z = (n12 − n21)/√(n12 + n21) Eq. 1, conditioning on discordant pairs with n12 ~ Binomial(n12+n21, 1/2) under H0, continuity correction Eq. 2, exact conditional Eqs. 3–4, mid-p Eqs. 5–6, exact unconditional Eqs. 7–10), evaluation design, results (type I error, power, Table 5 caveat), Discussion, Conclusions. Not read: additional files 1–2. |
| `bouthillier-variance-benchmarks-2021-scoped-018` (reuse, row copied identically from the `reproducibility` / `ablation-studies` drafts) | arXiv:2103.03098v1 PDF via pdftotext; read pp. 1–10: abstract, §1, §2.1–2.2 (sources of variance; Fig. 1–3 text and captions; binomial model of test-set noise), §3 (ideal vs biased estimator, Eqs. 6–8, 1 070 vs 21 hours), §4.1 (average comparison with threshold δ; probability of outperforming P(A>B) Eq. 9; H0: P(A>B) = 0.5; H1: P(A>B) = γ; "With large enough sample size, any arbitrarily small difference can be made statistically significant"; percentile bootstrap CI), §4.2 (γ = 0.75; Fig. 6 error rates ≈10%/≈75% single point, <5%/≈90% average, ≈5%/≈30% P(A>B)), §5 recommendations, §6, §7. Appendices not read. |

Notes consulted for orientation only: none from the user's Obsidian vault.

Not read (not cited): Wasserstein & Lazar 2016 TAS full text (bot check); Cohen 1988 book; Cumming 2012; Hedges & Olkin 1985; Card et al. 2020 (existing row; not re-read for this topic, so not cited); Agresti's categorical data textbook (the matched-pairs conditional odds ratio is presented as our own arithmetic on Fagerland's conditional binomial, see Pitfalls).

## Key claims

1. An effect size presents the magnitude of an effect on a scale readers can interpret; standardized effect sizes let results be compared across studies and used in meta-analysis and power analysis. [lakens Introduction]
2. Lakens distinguishes practical significance (what the result means in practice) from statistical significance (how likely the pattern is if there is no effect). [lakens Introduction]
3. The ASA's 2016 statement lists six principles; principle 5 says a p-value, or statistical significance, does not measure the size of an effect or the importance of a result. [asa-pvalues, principle 5]
4. Principle 2: p-values do not measure the probability that the hypothesis is true or that the data arose by chance alone; principle 3: decisions should not rest only on whether p passes a threshold; principle 4: proper inference needs full reporting and transparency; principle 6: a p-value alone is not a good measure of evidence. [asa-pvalues, principles 2–4, 6]
5. The release says statisticians supplement or replace p-values with estimation-focused methods such as confidence, credibility or prediction intervals, Bayesian methods, likelihood ratios, Bayes factors, decision-theoretic modelling and false discovery rates. [asa-pvalues, paragraph after the principles]
6. Bouthillier et al.: with a large enough sample, any arbitrarily small difference can be made statistically significant; they separate statistically significant (not explained by noise, H0: P(A>B)=0.5) from statistically meaningful (large enough, H1: P(A>B)=γ). [bouthillier §4.1]
7. Effect sizes form two families: the d family (standardized mean differences) and the r family (proportion of variance explained). [lakens "Differences and similarities"]
8. Cohen's d_s for two independent groups divides the mean difference by the pooled standard deviation (Eq. 1); it can be computed from t as d_s = t·√(1/n1 + 1/n2) (Eq. 2). [lakens Eqs. 1–2]
9. Sample d_s overestimates the population effect, especially for small samples (n < 20); Hedges' g_s multiplies d_s by 1 − 3/(4(n1+n2) − 9); the difference is small above about 20 per group but reporting g is preferable and just as easy. [lakens Eq. 4 and following paragraph]
10. Name the standardizer: "Cohen's d" without a subscript is a family; d_s, d_z, d_av, d_rm and Glass's Δ use different denominators and can differ a lot for the same data. [lakens Cohen's d sections, Table 1, General discussion]
11. For paired measurements, d_z divides the mean difference by the SD of the difference scores; with positive correlation it exceeds d_s (movie example: d_z = 1.50 vs d_s = 1.13); Lakens generally recommends d_av or d_rm (g_av) for comparison with between-subject designs, while d_z suits questions that are intrinsically within-subject. [lakens Eqs. 6–10, illustrative example, General discussion]
12. Cohen's labels small (0.2), medium (0.5) and large (0.8) are arbitrary and should not be interpreted rigidly; small effects can matter (d = 0.1 reduction in suicide rates); Cohen meant them for when no related findings exist; better to relate an effect to other effects in the literature and explain practical consequences. [lakens "Interpreting Cohen's d"]
13. Effect size estimates have confidence intervals that are often very large; in Lakens's movie example (n = 10 per group) d_s = 1.13 has 95% CI [0.16, 2.06], meaning the size is hardly known. [lakens Introduction; illustrative example]
14. The common language effect size (probability of superiority) expresses an effect as the probability that a random draw from one group exceeds one from the other; 79% (between) vs 93% (within) in the movie example. [lakens Eq. 5; illustrative example]
15. Lakens recommends always reporting effect sizes, specifying the standardizer, and interpreting effects by comparison with the literature or the common language effect size rather than Cohen's benchmarks. [lakens General discussion]
16. Dror et al. frame a model comparison as δ(X) = M(A,X) − M(B,X), the difference in an evaluation measure M on the same test set X. [dror §2.1 Eq. 1]
17. For paired binary outcomes (correct/incorrect of two classifiers on the same items), McNemar's test uses the 2×2 contingency table and is appropriate for binary classification; Cochran's Q generalizes it. [dror §3.2.2]
18. McNemar's asymptotic test conditions on the discordant pairs: under H0, n12 ~ Binomial(n12 + n21, 1/2); z = (n12 − n21)/√(n12 + n21), approximately standard normal; concordant pairs do not enter. [fagerland Methods, Eq. 1]
19. The asymptotic McNemar test (without continuity correction) performed well in Fagerland et al.'s enumeration (max type I error 5.37% at nominal 5%); the exact conditional and continuity-corrected versions were very conservative and not recommended; the mid-p test is a good alternative. [fagerland Results, Discussion, Conclusions]
20. Dror et al.'s survey: of 180 experimental ACL 2017 long papers, 63 reported significance tests; 21 of those 63 did not name the test and 6 of the 42 that did used a wrong test; in TACL 2017, 15 of 33 experimental papers had no significance test. [dror §4, Table 2]
21. Dror et al. noticed "significant" often used as a synonym for important or substantial and recommend keeping its statistical sense. [dror §4, final note]
22. Most significance tests assume independent test items, which rarely holds in NLP corpora (sentences from the same article or author); the impact is hard to quantify. [dror §5]
23. Bouthillier et al. propose P(A>B), the share of paired runs (data splits, seeds) in which A beats B (Eq. 9), with γ = 0.75 found robust across their five case studies, and a percentile-bootstrap interval for it. [bouthillier §4.1–4.2]
24. In their simulation, comparing single runs gave ≈10% false positives and ≈75% false negatives; averages over k = 50 with a published-improvement threshold gave <5% false positives but ≈90% false negatives; testing P(A>B) gave ≈5% and ≈30%. [bouthillier §4.2, Fig. 6]
25. Benchmark variance from data sampling, initialization and hyperparameter choice is of the same order as published improvements. [bouthillier §2.2, Fig. 3]
26. Lakens's General discussion warns that published effect sizes tend to overestimate true effects because journals mainly accept significant results, and early findings overestimate due to regression to the mean. [lakens General discussion]

## Equations

Raw difference and standardized difference (Lakens Eq. 1 and Eq. 4; same in both languages):
$$\hat\Delta=\bar x_A-\bar x_B,\qquad d_s=\frac{\bar x_A-\bar x_B}{s_p},\qquad s_p=\sqrt{\frac{(n_A-1)s_A^2+(n_B-1)s_B^2}{n_A+n_B-2}}$$
$$g_s=d_s\left(1-\frac{3}{4(n_A+n_B)-9}\right)$$
Accuracy-type metrics (standard definitions; RD is the raw difference of two proportions):
$$\mathrm{RD}=p_A-p_B,\qquad \mathrm{OR}=\frac{p_A/(1-p_A)}{p_B/(1-p_B)}$$
Paired comparison on shared items (Fagerland Eq. 1; the odds is our arithmetic on the conditional binomial):
$$z=\frac{n_{10}-n_{01}}{\sqrt{n_{10}+n_{01}}},\qquad \widehat{\mathrm{OR}}_{\text{disc}}=\frac{n_{10}}{n_{01}}$$
n10: items only A gets right; n01: items only B gets right. Note p_A − p_B = (n10 − n01)/N exactly.
Probability of outperforming (Bouthillier Eq. 9):
$$\widehat P(A>B)=\frac{1}{k}\sum_{i=1}^{k}\mathbf 1\left[R_{A,i}>R_{B,i}\right]$$

## Worked example (example.py; synthetic; seeds fixed; < 1 s)

A. Significance is not size.
- Large study, n = 50 000 per group, true shift 0.03 SD: difference 0.0297, 95% CI [0.0173, 0.0422], z = 4.70, p = 2.6e-06, Cohen's d = 0.030.
- Small study, n = 8 per group, true shift 0.8 SD (seed chosen to show a non-significant draw, the most common outcome at this size): difference 0.848, bootstrap 95% CI [−0.057, 1.701], exact permutation p = 0.100 over 12 870 splits, d_s = 0.881, g_s = 0.833, bootstrap 95% CI for g_s [−0.06, 2.46].
B. Lakens's movie summary statistics (M 8.7/7.7, SD 0.82/0.95, n 10/10): pooled SD 0.8874, d_s = 1.127, correction 0.9577, g_s = 1.079 (Lakens reports 1.13 and 1.08). Ratio g/d: n=5 0.9032, 10 0.9577, 20 0.9801, 50 0.9923, 100 0.9962 per group.
C. Paired accuracy, 2000 shared items: accuracy A 0.8325, B 0.8100, RD 0.0225; table both right 1542, only A 123, only B 78, both wrong 257. Paired bootstrap 95% CI [0.0085, 0.0365] (width 0.0280); unpaired bootstrap [−0.0010, 0.0460] (width 0.0470). McNemar z = 3.17, p = 0.0015. A wins 0.612 of disagreements, Wilson 95% CI [0.543, 0.677]; discordant OR 1.58, 95% CI [1.19, 2.09]. Marginal OR 1.166. Error rates 0.1675 vs 0.1900; relative error reduction 0.118.
D. Ten paired runs: mean difference 0.0074; P(A>B) = 0.70 (A wins 7 of 10); bootstrap 95% CI [0.40, 1.00]; below γ = 0.75 even though the mean favours A.

Interpretation: the large study is "highly significant" but its effect is 0.03 SD; the small study has a large estimated effect but its interval runs from about zero to 1.7. Pairing the classifiers on the same items removes the shared easy/hard variation, so the same 0.0225 difference gets a CI 40% narrower; the discordant pairs carry all the information. Across runs, a positive mean can coexist with A losing 3 of 10 runs.

## Exercises (with answers)

1. (Understanding) A paper reports "p < 0.001" for a new model on a 1 000 000-item test set and calls the improvement large. What is missing? Answer: the size of the difference and its interval. p depends on n; ASA principle 5 says p does not measure effect size. In the toy, d = 0.030 gives p = 2.6e-06 at n = 50 000 per group.
2. (Hand calculation) Two groups of 10: means 8.7 and 7.7, SDs 0.82 and 0.95. Compute d_s and g_s. Answer: s_p = √((9·0.6724 + 9·0.9025)/18) = √0.78745 = 0.8874; d_s = 1/0.8874 = 1.127; J = 1 − 3/(80 − 9) = 1 − 3/71 = 0.9577; g_s = 1.079.
3. (Hand calculation / evidence) Two classifiers on 2000 shared items: only A right on 123, only B right on 78. Compute the accuracy difference, McNemar z and the discordant odds. Answer: (123 − 78)/2000 = 0.0225; z = 45/√201 = 45/14.177 = 3.17; odds 123/78 = 1.58.
4. (Boundary) Someone reports d = 0.9 from a within-subject design using the SD of difference scores and compares it to Cohen's "large" label and to between-group studies. What is wrong? Answer: that is d_z, which grows with the correlation between measures (movie example 1.50 vs 1.13); it is not comparable with d_s, and Cohen's labels are arbitrary anyway. Report which d, and prefer d_av/g_av for cross-design comparison (Lakens).
5. (Transfer / method choice) You compare two LLM pipelines on 300 shared prompts and also have 5 training seeds each. Which effect sizes do you report? Answer: the paired accuracy difference with a paired (item-resampling) interval, the discordant counts (n10, n01) and McNemar's test; across seeds the mean difference with spread and P(A>B) (5 runs gives a very coarse estimate: possible values 0, 0.2, …, 1). Avoid unpaired intervals, which ignore that items are shared; translate into errors avoided per 1000 prompts for practical meaning.

## Chinese terminology

effect size 效应量; statistical significance 统计显著性; practical significance 实际意义; p-value p 值; confidence interval 置信区间; standardized mean difference 标准化均值差; pooled standard deviation 合并标准差; Cohen's d 保留英文; Hedges' g 保留英文; standardizer 标准化分母; bias correction 偏差校正; difference scores 差值; common language effect size 共同语言效应量（优势概率 probability of superiority）; risk difference 风险差; odds 几率（赔率）; odds ratio 比值比; relative error reduction 相对错误率下降; paired comparison 配对比较; discordant pairs 不一致对; concordant pairs 一致对; contingency table 列联表; McNemar's test McNemar 检验; continuity correction 连续性校正; mid-p mid-p; permutation test 置换检验; bootstrap 自助法; percentile bootstrap 百分位自助法; probability of outperforming 胜出概率; meta-analysis 元分析; power analysis 功效分析; Wilson interval Wilson 区间.

## Pitfalls for the writer

- The TAS paper was not read; attribute principles to "the ASA's 2016 statement, as listed in its press release". Do not quote Wasserstein & Lazar's paragraphs.
- Cohen's benchmarks: cite through Lakens, not Cohen 1988.
- Odds ratio and risk difference definitions are standard; no source in this set derives them. The discordant-pair odds n10/n01 is presented as arithmetic on Fagerland's conditional binomial (the share of disagreements won by A, converted to odds), not attributed to a source as "the matched-pairs odds ratio".
- The Wilson interval is from the published `confidence-intervals` article, not from these sources.
- The small-study seed was chosen to show a non-significant draw; say "one illustrative draw".
- Bouthillier's P(A>B) framework applies when you control training (seeds, splits); §6 says it does not apply to fixed models via API. γ = 0.75 is their empirical choice for their five case studies, not a universal rule.
- Do not claim McNemar is the only valid test; Dror lists several and the choice depends on the metric.

## Checker corrections (supersede the notes above)

- The small-study seed was chosen to show a non-significant draw; the "most common outcome" claim was dropped (it rested on an unprinted power run).
- Bouthillier et al. decision rule: significant if the bootstrap interval's lower end is above 0.5; meaningful if the upper end is above gamma. The toy's 0.70 [0.40, 1.00] is not significant and does not rule out a meaningful advantage.
