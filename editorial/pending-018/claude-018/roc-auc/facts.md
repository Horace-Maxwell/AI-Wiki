# roc-auc — fact sheet (batch 018)

## Scope

**This article answers:** what a ROC curve is (true positive rate against false positive rate as a score threshold sweeps), how to draw it from scores with correct tie handling, what the area under it (AUC) means (the probability that a random positive outranks a random negative, the Mann–Whitney U / Wilcoxon statistic), the convex hull and iso-cost lines for choosing an operating point, why ROC and AUC do not change with class prevalence or a monotone transform of the scores, what AUC ignores (calibration and the operating point), partial AUC, and standard errors and intervals (Hanley–McNeil formula and a stratified bootstrap).

**Neighbouring topics (catalogue IDs):**
- Published, link: `imbalanced-learning` (already computes ROC AUC with half credit for ties and AP on a small binned table; do not repeat its example), `cost-sensitive-learning` (expected-cost decisions in depth), `uncertainty-calibration` (whether scores are probabilities), `logistic-regression` (where scores come from), `bootstrap` (resampling intervals), `hypothesis-testing` (rank tests in general), `model-evaluation`, `cross-validation`, `bayesian-decision-theory`.
- Batch-018 siblings, inline code only: `confusion-matrix` (TPR, FPR, the 2×2 table), `precision-recall` (precision, recall, F1), `pr-auc` (precision–recall curves and average precision), `calibration-metrics`, `ranking-metrics`.

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `fawcett-roc-2006-scoped-018` (shared row, reused unchanged) | Pattern Recognition Letters 27 (2006) 861–874, course-hosted PDF (people.inf.elte.hu/kiss/11dwhdm/roc.pdf), pdftotext. For this topic the whole paper was read: §1–§11 incl. Algorithms 1–4, Figs. 2–10 captions and text, Eq. (1), §7 (AUC), §8 (averaging), §9 (multi-class), §10 (interpolating classifiers). Figures were not viewed as images. |
| `hanley-mcneil-auc-1982-scoped-018` (new) | J. A. Hanley, B. J. McNeil, "The meaning and use of the area under a receiver operating characteristic (ROC) curve", Radiology 143 (1982) 29–36, doi:10.1148/radiology.143.1.7063747. Read from a scanned copy hosted at math.ucdavis.edu/~saito/data/roc/hanley-mcneil-auc.pdf (8 pages, OCR text layer, partly jumbled). Read: abstract, Methods (indices, meaning of the area, 2AFC vs rating), §II–III (three-way equivalence area = P(correct ranking) = Wilcoxon W), §IV (W and SE(W), Formula 1, Q1, Q2, Tables I–II: 109 CT images, W = 0.893, SE 3.2% vs 2.96%), §V (Equation 2: Q1 = θ/(2−θ), Q2 = 2θ²/(1+θ); planning example θ = 0.85, 40 and 60 per group; skewed sampling distribution near 1), §VI (Table III sample sizes, Eq. 3; skimmed), Discussion. Table III digits not checked. |
| `davis-goadrich-pr-roc-2006` (existing row, reused unchanged) | ICML 2006 paper, university-hosted PDF, read in full. Used here: §3 (hull must be built on tuning data, not test data), §4 (AUC-ROC by trapezoids is equivalent to the Wilcoxon–Mann–Whitney statistic), §5 counterexample (AUC-ROC 0.813 vs 0.875, AUC-PR 0.514 vs 0.038). |
| `saito-rehmsmeier-prc-2015-scoped-018` (shared row, reused unchanged) | PLOS ONE 10(3): e0118432, printable PDF from journals.plos.org, read in full including Results and Discussion (Table images not opened; Table E is in S1 File, not read). Used here: ROC baseline and AUC 0.5/1.0; Results "Simulation: ROC plots" (balanced 1000/1000 vs imbalanced 1000/10000; the ER− point 160 FP / 500 TP vs 1600 FP / 500 TP; ER− and ER+ both AUC 0.8 though ER+ is better in early retrieval; crossing curves). |
| `sklearn-model-evaluation-1-7-scoped-018` (shared row, reused unchanged) | scikit-learn 1.7 user guide §3.4 (page shows 1.7.2), HTML to text. Read for this topic: §3.4.4 opening list, §3.4.4.15 ROC (incl. 15.1 binary, 15.2 multi-class OvO/OvR formulas and the max_fpr remark, 15.3 multi-label), §3.4.4.16 DET (skimmed). |
| `sklearn-ranking-code-1-7-2-scoped-018` (new) | scikit-learn 1.7.2 source file sklearn/metrics/_ranking.py at the fixed tag (raw.githubusercontent.com/scikit-learn/scikit-learn/1.7.2/...). Read lines 421–451 (`_binary_roc_auc_score`: partial AUC with a linearly interpolated point at max_fpr and the McClish standardization 0.5·(1 + (pAUC − min)/(max − min)), min = max_fpr²/2, max = max_fpr) and lines 224–234 (uninterpolated AP step integral). Also read the roc_auc_score API page at /1.7/ (max_fpr is "standardized partial AUC", citing McClish 1989; Gini = 2·AUC − 1). Not executed. |

Not read (not cited): McClish 1989 (cited by scikit-learn; not opened); DeLong, DeLong & Clarke-Pearson 1988; Bamber 1975; Green & Swets 1966; Hand & Till 2001; Provost & Fawcett 2001; Bradley 1997. Obsidian notes: none consulted.

## Key claims

1. A ROC graph plots the true positive rate on the y axis and the false positive rate on the x axis; it shows the trade-off between benefits (true positives) and costs (false positives). [fawcett §3]
2. TPR (hit rate, recall) = positives correctly classified / total positives; FPR (false alarm rate) = negatives incorrectly classified / total negatives. [fawcett §2]
3. (0, 0) means never predicting positive, (1, 1) always predicting positive, (0, 1) perfect classification; a point to the northwest of another is better. [fawcett §3]
4. The diagonal y = x is random guessing: guessing positive a fraction q of the time gives the point (q, q). A classifier below the diagonal can be negated (decisions reversed) to land above it. [fawcett §3.1]
5. A scoring classifier with a threshold gives one ROC point per threshold; a curve from a finite test set is a step function. Fawcett's Fig. 3 uses 20 instances, 10 positive and 10 negative. [fawcett §4]
6. Efficient construction: sort by decreasing score and scan once, updating TP and FP; O(n log n) overall. [fawcett §5, Alg. 1]
7. Ties: emitting a point only after all equally scored instances have been processed gives the diagonal of the rectangle between the optimistic and pessimistic orderings, i.e. their average. A tie block with n positives and m negatives spans a rectangle of nm/(PN) and, if not averaged, can change the area by up to nm/(2PN). [fawcett §5, Fig. 6]
8. ROC measures the ability to produce good relative scores; scores need not be calibrated. Fawcett's Fig. 4: threshold 0.5 gives 80% accuracy on scores whose ROC curve is perfect. [fawcett §4.1]
9. Scores from different model classes should not be compared at a common threshold. [fawcett §4.1]
10. ROC curves do not change when the proportion of positives to negatives changes, because TPR and FPR are each computed within one true class (column); accuracy, precision, lift and F score mix both columns and change. [fawcett §4.2]
11. Class skews of 1:10 and 1:100 are common, skews up to 1:10⁶ have been observed, and prevalence can change over time (epidemics, monthly fraud rates). [fawcett §4.2]
12. Iso-performance lines: two ROC points have equal expected cost if the slope between them is m = c(Y,n)p(n) / (c(N,p)p(p)), where c(Y,n) is the cost of a false positive and c(N,p) of a false negative. Lines further northwest are better. [fawcett §6, Eq. 1]
13. A classifier is potentially optimal if and only if it lies on the ROC convex hull (ROCCH). With negatives outnumbering positives 10:1 and equal costs, m = 10; with balanced classes and a false negative ten times as costly, m = 1/10. When conditions change, the hull stays and only the relevant part changes. [fawcett §6]
14. Choosing hull points is constructing a new classifier, so the hull and thresholds should be chosen on tuning data and then applied to the test data. [davis-goadrich §3]
15. AUC lies between 0 and 1; random guessing gives 0.5, so a realistic classifier should not score below 0.5. [fawcett §7]
16. AUC equals the probability that the classifier ranks a randomly chosen positive above a randomly chosen negative, equivalent to the Wilcoxon rank test. [fawcett §7; hanley abstract, §II–III]
17. The Gini coefficient is twice the area between the diagonal and the ROC curve; Gini + 1 = 2·AUC. [fawcett §7; sklearn API Notes]
18. A higher-AUC classifier can be worse than a lower-AUC one in a region of ROC space (Fig. 8a: B better except at FPR > 0.6). [fawcett §7]
19. AUC can be computed by summing trapezoids during the same scan (Alg. 2); trapezoids average the effect of ties. [fawcett §7]
20. Hanley and McNeil show that the area under an empirical ROC curve from rating data, computed with the trapezoidal rule, equals the Wilcoxon statistic W, in which each (abnormal, normal) pair scores 1, 1/2 for a tie, or 0. The probability interpretation needs no assumption about the shape of the score distributions. [hanley §II–IV]
21. Their worked example: 109 CT images (58 normal, 51 abnormal) rated on a five-point scale; W = 0.893 equals the trapezoidal area; SE 3.2%, against 2.96% from a parametric maximum-likelihood fit; the smooth binormal area was 0.911. [hanley Tables I–II, §IV]
22. Formula 1: SE(W) = sqrt([θ(1−θ) + (nA−1)(Q1−θ²) + (nN−1)(Q2−θ²)] / (nA·nN)), where Q1 is the probability that two random abnormal cases are both ranked above one random normal case and Q2 that one abnormal case is ranked above two normal cases. [hanley §IV]
23. Equation 2 approximates Q1 = θ/(2−θ) and Q2 = 2θ²/(1+θ) (negative exponential model); the SE depends almost only on θ, and this model gives slightly conservative SEs. Planning example: θ = 0.85, Q1 = 0.7391, Q2 = 0.7811; 40 cases per group give SE 4.37%, 60 give 3.56%. One must quadruple the sample to halve the SE; SEs are smallest near θ = 1. [hanley §V]
24. Near θ = 1 the sampling distribution of the area is skewed, and an asymmetric interval is preferable to ±1.96 SE. [hanley §V]
25. The area conveys the intrinsic ability to discriminate, with sensitivity and specificity weighted equally; the real mix of diseased and healthy patients and the costs of the two errors are separate decision factors. [hanley Discussion]
26. Comparing classifiers by eye on one test set is misleading without a measure of variance; merging test sets gives a curve but no variance. Vertical averaging uses binomial confidence intervals on TPR at fixed FPR. [fawcett §8, §8.1]
27. scikit-learn's roc_auc_score with max_fpr returns the standardized partial AUC over [0, max_fpr] (McClish correction). The code adds a linearly interpolated point at max_fpr, computes the trapezoidal area A, and returns 0.5·(1 + (A − max_fpr²/2)/(max_fpr − max_fpr²/2)), so a non-discriminating curve maps to 0.5 and a perfect one to 1. [sklearn §3.4.4.15.2; sklearn-code lines 421–451]
28. In Saito and Rehmsmeier's simulation (1000 positives with 1000 or 10000 negatives), ROC curves and AUCs were unchanged by the imbalance. One ER− point meant 160 FP for 500 TP in the balanced set and 1600 FP for 500 TP in the imbalanced set. [saito Results, Simulation: ROC plots]
29. In the same simulation ER− and ER+ both had AUC 0.8 although ER+ was clearly better in the early-retrieval (low FPR) area; AUC can also be unfair when curves cross. [saito Results, Simulation: ROC plots]
30. AUC-ROC from trapezoids equals the Wilcoxon–Mann–Whitney statistic; optimizing AUC-ROC does not guarantee optimizing AUC-PR: in a 20-positive, 2000-negative counterexample, AUC-ROC was 0.813 vs 0.875 while AUC-PR was 0.514 vs 0.038. [davis-goadrich §4–§5]
31. History: ROC graphs come from signal detection theory (hit rate vs false alarm rate), spread to medical decision making, and Spackman (1989) was among the first to use them in machine learning. [fawcett §1]
32. Multi-class: one-vs-rest ROC curves are sensitive to class distribution; Provost–Domingos weight per-class AUC by prevalence; Hand and Till's pairwise measure is insensitive to class distribution. scikit-learn offers OvR and OvO averages. [fawcett §9.1–9.2; sklearn §3.4.4.15.2]

## Equations

- $$\mathrm{TPR}(t)=\frac{\mathrm{TP}(t)}{P},\qquad \mathrm{FPR}(t)=\frac{\mathrm{FP}(t)}{N}$$ — counts at threshold t; P and N are the numbers of positives and negatives.
- $$\mathrm{AUC}=\frac{1}{PN}\sum_{i=1}^{P}\sum_{j=1}^{N}\Big(\mathbf 1[s_i^+>s_j^-]+\tfrac12\,\mathbf 1[s_i^+=s_j^-]\Big)=\frac{U}{PN},\qquad U=R_+-\frac{P(P+1)}{2}$$ — s⁺ and s⁻ are scores of positives and negatives; R₊ is the sum of the (mid)ranks of the positives among all scores, ranked from low to high.
- $$C=\pi\,c_{\mathrm{FN}}\,(1-\mathrm{TPR})+(1-\pi)\,c_{\mathrm{FP}}\,\mathrm{FPR},\qquad m=\frac{c_{\mathrm{FP}}\,(1-\pi)}{c_{\mathrm{FN}}\,\pi}$$ — expected cost per case; π is prevalence; lines of constant C have slope m.
- $$\mathrm{SE}(\hat\theta)=\sqrt{\frac{\hat\theta(1-\hat\theta)+(P-1)(Q_1-\hat\theta^2)+(N-1)(Q_2-\hat\theta^2)}{PN}},\qquad Q_1=\frac{\hat\theta}{2-\hat\theta},\quad Q_2=\frac{2\hat\theta^2}{1+\hat\theta}$$
- $$\mathrm{pAUC}_{\mathrm{std}}=\frac12\left(1+\frac{A_f-f^2/2}{f-f^2/2}\right)$$ — A_f is the raw area for FPR from 0 to f.

## Worked example (example.py, numbers printed)

1. Hand set, positives 0.9, 0.8, 0.6, 0.55, 0.3; negatives 0.7, 0.6, 0.4, 0.35, 0.2. ROC points (FPR, TPR): (0,0), (0,0.2), (0,0.4), (0.2,0.4), (0.4,0.6) [tie at 0.6], (0.4,0.8), (0.6,0.8), (0.8,0.8), (0.8,1.0), (1,1). Trapezoid AUC 0.700 = pairwise 0.700 (17.5 of 25 pairs). Breaking the tie for the positive 0.720, against it 0.680 (±0.02 = 1·1/(2·25)).
2. 200 positives N(1.2,1), 2000 negatives N(0,1), seed 61: trapezoid AUC 0.7996; U = 319823; U/(200·2000) = 0.7996; population binormal value Φ(1.2/√2) = 0.8019.
3. p = 1/(1+exp(−(4s−9))): AUC 0.7996 on both; mean p 0.032 vs positive share 0.091 (badly calibrated, AUC unchanged). Copying every negative k = 1, 5, 50 times: prevalence 0.0909, 0.0196, 0.0020; AUC 0.7996 each; at threshold s ≥ 1.5, TPR 0.370 and FPR 0.067 each; precision 0.357, 0.100, 0.011.
4. ROC has 2201 points, hull 21 vertices. Negatives 10:1 with equal costs: m = 10, threshold 2.185, FPR 0.014, TPR 0.165, cost 0.0886, on hull. Balanced, a miss costs 10×: m = 0.10, threshold −1.464, FPR 0.925, TPR 1.000, cost 0.4625, on hull.
5. 4000 quantile scores per class, negatives N(0,1). A: positives N(1.31,1): AUC 0.823, raw pAUC(FPR ≤ 0.1) 0.0343, standardized 0.654, TPR at FPR 0.1 0.512. B: positives N(2.24, 2.2): AUC 0.823, pAUC 0.0586, standardized 0.782, TPR at FPR 0.1 0.668.
6. Hanley check: θ = 0.85 → SE 0.0437 (40+40), 0.0356 (60+60), matching the paper's 4.37% and 3.56%. Sample of 50 positives and 500 negatives: AUC 0.807; Hanley shortcut interval 0.733–0.882 (SE 0.0380); same formula with Q1 = 0.7014, Q2 = 0.6939 estimated from the data: 0.747–0.868 (SE 0.0307); stratified bootstrap (2000 resamples): 0.744–0.861 (SD 0.0305).

## Exercises (with answers)

1. (Understanding) Every negative in a test set is copied 50 times. Why does AUC stay the same while precision at a fixed threshold collapses? — TPR and FPR are each computed within one class, so copying negatives changes neither; precision divides TP by TP + FP, and FP grows 50-fold. Toy: AUC 0.7996, precision 0.357 → 0.011.
2. (Hand calculation) Positives 0.8, 0.6, 0.4; negatives 0.6, 0.3. AUC? Then Hanley SE for θ = 0.9 with 50+50 cases. — Pairs: 0.8 wins 2; 0.6 ties 0.6 (½) and beats 0.3 (1); 0.4 beats 0.3 (1); total 4.5/6 = 0.75. Q1 = 0.9/1.1 = 0.8182, Q2 = 1.62/1.9 = 0.8526; SE = sqrt((0.09 + 49·0.0082 + 49·0.0426)/2500) = 0.0321.
3. (Boundary) Models A and B both have AUC 0.823; the application can tolerate at most 10% false positives. Which do you deploy, and what does the tie in AUC hide? — B: at FPR 0.1 its TPR is 0.668 vs 0.512 (standardized pAUC 0.782 vs 0.654). AUC averages over all FPRs, including regions the application never uses; curves cross.
4. (Transfer) Fraud prevalence 1 in 500, a missed fraud costs 100 reviews. Which ROC slope selects the operating point, and how would you pick it? — m = c_FP(1−π)/(c_FN π) = 499/100 ≈ 4.99. Build the hull on validation data, pick the vertex where the hull's slope passes 4.99 (equivalently minimize expected cost), and confirm on a separate test set.
5. (Evidence judgment) Paper X reports AUC 0.91, paper Y 0.93, each on about 60 positives and 60 negatives, no intervals. Is Y better? — Not shown. With θ ≈ 0.9 and 60+60 cases, Hanley's formula gives SE near 0.03, so a 0.02 gap is within noise; intervals and (on the same cases) a paired comparison would be needed. Also, AUC says nothing about the operating point either team would use.

## Chinese terminology

| English | Chinese |
|---|---|
| ROC curve (receiver operating characteristic) | ROC 曲线（受试者工作特征曲线） |
| area under the curve (AUC) | 曲线下面积（AUC） |
| true positive rate / false positive rate | 真阳性率 / 假阳性率 |
| threshold | 阈值 |
| operating point | 工作点 |
| convex hull | 凸包 |
| iso-performance (iso-cost) line | 等性能线（等代价线） |
| prevalence, class skew | 正类比例、类别偏斜 |
| monotone transform | 单调变换 |
| calibration | 校准 |
| partial AUC | 部分 AUC |
| Mann–Whitney U / Wilcoxon statistic | Mann–Whitney U 统计量 / Wilcoxon 统计量 |
| tie | 并列（同分） |
| standard error | 标准误 |
| confidence interval | 置信区间 |
| stratified bootstrap | 分层 Bootstrap |
| Gini coefficient | 基尼系数 |
| early retrieval | 早期检出（低假阳性率区域） |

## Pitfalls for the writer

- AUC is a ranking probability, not an accuracy and not a probability of being correct at any threshold.
- "Insensitive to prevalence" assumes the class-conditional score distributions stay the same; it does not mean performance in deployment is unaffected (precision is).
- Hanley's Q1/Q2 shortcut is a model-based approximation; the paper calls it slightly conservative. Our toy shows it wider than the data-based version; do not generalize beyond the toy.
- The bootstrap interval is our own construction; we did not read a source evaluating bootstrap intervals for ROC AUC (Boyd et al. evaluate them only for PR-AUC). Fawcett §8 mentions bootstrap test sets only as a source of variance.
- Do not cite DeLong or McClish as read; scikit-learn cites McClish for the standardization; the formula is from the 1.7.2 code.
- Saito's AUC 0.8 for ER−/ER+ is from their supplementary Table E as described in the main text; we did not open S1 File.
