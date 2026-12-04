# pr-auc — fact sheet (batch 018)

## Scope

**This article answers:** what a precision–recall (PR) curve is, why it shows problems that a ROC curve hides when positives are rare, how PR points correspond one-to-one to ROC points for a fixed test set, why straight lines between PR points overstate the area and how to interpolate correctly, how average precision (AP, a step sum) differs from trapezoidal area, why the baseline of a PR curve equals the prevalence, how to compare models across test sets with different prevalence, and how to put an interval around an AP estimate.

**Neighbouring topics (catalogue IDs):**
- Published, link: `imbalanced-learning` (already contrasts PR with ROC on a small binned table and computes AP; link, do not repeat), `retrieval-metrics` (AP and MAP over ranked lists, precision@k), `information-retrieval`, `bootstrap`, `cost-sensitive-learning`, `model-evaluation`.
- Batch-018 siblings, inline code only: `roc-auc` (ROC curves, AUC, hull), `precision-recall` (precision, recall, F1 at one threshold), `confusion-matrix`, `calibration-metrics`, `ranking-metrics`.

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `davis-goadrich-pr-roc-2006` (existing row, reused unchanged) | Davis & Goadrich, ICML 2006, university-hosted PDF (ftp.cs.wisc.edu/machine-learning/shavlik-group/davis.icml06.pdf), pdftotext, read in full: abstract, §1–§6, Theorems 3.1–3.2, Corollary 3.1, §4 interpolation with Table 1 and the Fig. 6 example, §5 counterexample. |
| `boyd-aucpr-2013-scoped-018` (new) | Boyd, Eng & Page, "Area Under the Precision-Recall Curve: Point Estimates and Confidence Intervals", ECML PKDD 2013, Part III, LNAI 8190, pp. 451–466. Author-hosted accepted version (pages.cs.wisc.edu/~boyd/aucpr_final.pdf, 16 pages, with a footnote correcting the published area formula), read in full: §1–§5, Eqs. 1–10, Theorem 1, CI formulas, Figs. 4–8 captions and text. Plotted values not read off figures. |
| `saito-rehmsmeier-prc-2015-scoped-018` (shared row, reused unchanged) | PLOS ONE 10(3): e0118432, printable PDF, read in full including Results and Discussion. Used here: PRC baseline P/(P+N) (0.5 balanced, 0.09 at 1:10), one-to-one PRC–ROC relation and non-linear interpolation formula, Tools subsection (ROCR lacks non-linear PRC interpolation; AUCCalculator has it), Results (PRC changes with imbalance while ROC, CROC and cost curves do not; ER− point at 50% recall has 75% vs 25% precision; literature analysis 22 of 33 ROC, 4 of 33 PRC; MiRFinder re-analysis on T2). Table images and S1 File not opened. |
| `fawcett-roc-2006-scoped-018` (shared row, reused unchanged) | Used here: §4.2 and Fig. 5 (two classifiers, 1:1 vs 1:10: ROC identical, PR curves differ substantially, which classifier looks better can change; PR graphs in IR and web retrieval). |
| `sklearn-model-evaluation-1-7-scoped-018` (shared row, reused unchanged) | Used here: §3.4.4.9 opening (precision_recall_curve; AP = Σ(Rn − Rn−1)Pn; random AP equals the fraction of positives; no interpolated variant; linear interpolation in auc is overly optimistic, citing Davis 2006 and Flach 2015), §3.4.4.9.1 example. |
| `sklearn-average-precision-1-7` (existing row, reused unchanged) | average_precision_score API page at /1.7/ (shows 1.7.2): AP definition, "not interpolated", differs from trapezoidal area which "can be too optimistic"; Notes: changed in 0.19 from linear interpolation to recall-weighted precision. |
| `sklearn-ranking-code-1-7-2-scoped-018` (new, shared with roc-auc) | sklearn/metrics/_ranking.py at tag 1.7.2, lines 224–234: AP as the step-function integral −Σ diff(recall)·precision[:-1]. Not executed. |

Not read (not cited): Flach & Kull 2015 (precision–recall–gain); Manning et al. 2008; Everingham et al. 2010 (interpolated AP); Goadrich et al. 2004/2006; Brodersen et al. 2010 (binormal PR). Obsidian notes: none consulted.

## Key claims

1. In PR space recall is on the x axis and precision on the y axis; recall equals TPR, precision = TP/(TP + FP). [davis-goadrich §2]
2. ROC curves can give an overly optimistic view when the class distribution is highly skewed: a large change in the number of false positives can be a small change in the false positive rate, while precision compares false positives with true positives. [davis-goadrich §1]
3. For a fixed number of positives and negatives, there is a one-to-one correspondence between a ROC curve and a PR curve containing the same confusion matrices, provided recall ≠ 0. [davis-goadrich Thm. 3.1]
4. One curve dominates another in ROC space if and only if it dominates in PR space. [davis-goadrich Thm. 3.2]
5. The achievable PR curve, the analogue of the ROC convex hull, is found by building the ROC hull and converting its points; it is not obtained by linear interpolation in PR space. Hull and thresholds should be chosen on tuning data. [davis-goadrich Cor. 3.1, §3]
6. Linear interpolation between PR points is a mistake that overestimates performance, because precision is not linear in recall (FP replaces FN in the denominator). The correct method interpolates counts: from A to B, each extra true positive brings (FP_B − FP_A)/(TP_B − TP_A) false positives, the local skew. [davis-goadrich §4]
7. Table 1: 20 positives, 2000 negatives, A = (TP 5, FP 5), B = (TP 10, FP 30), local skew 5; precisions 0.500, 0.375, 0.318, 0.286, 0.265, 0.250 at recall 0.25 … 0.50, not linear. [davis-goadrich §4, Table 1]
8. Fig. 6: one PR point (0.02, 1) extended to (0, 1) and (1, 0.008) for 433 positives and 56,164 negatives: correct interpolation gives AUC-PR 0.031, a straight line 0.50. [davis-goadrich §4]
9. Optimizing AUC-ROC does not optimize AUC-PR: 0.813 vs 0.875 in ROC became 0.514 vs 0.038 in PR (20 positives, 2000 negatives); PR area is driven by high precision at low recall. [davis-goadrich §5]
10. PRC baseline (random classifier) is y = P/(P + N): 0.5 when balanced, 0.09 at P:N = 1:10; the AUC(PRC) of a random classifier equals P/(P + N). [saito Theoretical Background, "PRC: … baseline moves"]
11. ROC uses linear and PRC non-linear interpolation; ROCR (2015) lacked non-linear PRC interpolation, AUCCalculator provided it. [saito Theoretical Background, Tools]
12. Simulation (1000 positives with 1000 or 10000 negatives): ROC, concentrated ROC and cost curves were unchanged by imbalance; PRC changed. The ER− point at 50% recall had 75% precision balanced and 25% imbalanced. [saito Results, Simulation]
13. Literature analysis: among 33 binary-SVM studies on large imbalanced data, 22 (66.7%) used ROC and 4 (6.0%) used PRC. [saito Results, Literature analysis]
14. Re-analysis of a microRNA tool study: on test set T2 (111 positives, 13,444 negatives) the ROC plot looked reasonable but PRC showed precision near the random baseline for every tool except MiRFinder. [saito Results, Re-analysis]
15. Fawcett's Fig. 5: same two classifiers, negatives increased tenfold; ROC graphs identical, PR graphs differ substantially, and the better classifier can change. [fawcett §4.2]
16. Boyd et al. define Recall(c) = P(Y > c) and Prec(c) = P(D = 1 | Z > c); as the threshold falls, recall rises to 1 and precision falls to π. Whether the top-scored example is positive or negative moves the curve's start to (0, 1) or (0, 0); precision near recall 0 has high variance. [boyd §2]
17. AUCPR θ = ∫ Prec(c) dP(Y ≤ c): an average of precision weighted by the distribution of positive scores; it can be read as the fraction of positives among examples scoring above a threshold drawn at a random positive's score. [boyd §2, Eqs. 1–2]
18. Precision can be written from recall, FPR and π by Bayes' rule; the empirical estimator takes π as given or as n/(n + m). [boyd §2–§3.1]
19. Average precision θ̂_A = (1/n) Σ Prec(Y_i) replaces P(Y ≤ c) with its empirical distribution. [boyd §3.1, Eq. 9]
20. Lower- and upper-trapezoid estimators; the upper trapezoid uses overly optimistic linear interpolation. [boyd §3.1, Eqs. 3–4]
21. Theorem 1: interpolation between (r1, p1) and (r2, p2) that is linear in ROC space gives p′ = r′/(a r′ + b), with a and b depending only on the two points, not on π; the area has a closed form (formula corrected in the author version). [boyd §3.1]
22. In their simulations (π = 0.1 and other settings) most estimators converge; the binormal estimator is biased when misspecified; the convex-hull interpolation overestimates; they recommend lower trapezoid, average precision and interpolated median. [boyd §4.1, §5]
23. Interval methods: binomial θ̂ ± z·sqrt(θ̂(1 − θ̂)/n) with n the number of positives; logit interval via η̂ = log(θ̂/(1 − θ̂)), τ̂ = (nθ̂(1 − θ̂))^(−1/2); stratified bootstrap (keeping π fixed) with percentile bounds; 10-fold cross-validation. [boyd §3.2]
24. In their simulations, bootstrap and cross-validation 95% intervals covered less than 95% at small sizes (bootstrap approaching 0.95 from below as data grow); binomial and logit intervals kept at least 95% coverage. The critical count is the number of positives: 200 examples at π = 0.1 contain only 20. [boyd §4.2]
25. scikit-learn's average_precision_score computes AP = Σ(Rn − Rn−1)Pn without interpolation; with random predictions AP is the fraction of positives; trapezoidal area with linear interpolation can be too optimistic. Since version 0.19 it weights precision by recall increments instead of linear interpolation. [sklearn §3.4.4.9; sklearn-ap API; sklearn-code lines 224–234]

## Equations

- $$\mathrm{Recall}(t)=\frac{\mathrm{TP}(t)}{P},\qquad \mathrm{Precision}(t)=\frac{\mathrm{TP}(t)}{\mathrm{TP}(t)+\mathrm{FP}(t)}$$
- $$\mathrm{Precision}=\frac{\pi\,\mathrm{TPR}}{\pi\,\mathrm{TPR}+(1-\pi)\,\mathrm{FPR}}$$ — π = P/(P+N).
- $$\mathrm{AP}=\sum_{k}(R_k-R_{k-1})\,P_k$$ — sum over thresholds k, R₀ = 0; without ties it equals the mean precision at the ranks of the positives.
- $$\mathrm{FP}(x)=\mathrm{FP}_A+\frac{\mathrm{FP}_B-\mathrm{FP}_A}{\mathrm{TP}_B-\mathrm{TP}_A}\,x,\qquad p(x)=\frac{\mathrm{TP}_A+x}{\mathrm{TP}_A+x+\mathrm{FP}(x)}$$ — 0 ≤ x ≤ TP_B − TP_A.
- $$\hat\theta\pm z\sqrt{\frac{\hat\theta(1-\hat\theta)}{P}},\qquad \hat\eta\pm z\hat\tau\ \text{ with }\ \hat\eta=\log\frac{\hat\theta}{1-\hat\theta},\ \hat\tau=\frac{1}{\sqrt{P\hat\theta(1-\hat\theta)}}$$ — logit bounds mapped back with the logistic function.

## Worked example (example.py, numbers printed)

1. Hand set: positives 0.95, 0.80, 0.60, 0.30; negatives 0.85, 0.70, 0.65, 0.50, 0.40, 0.35, 0.20, 0.10 (prevalence 0.333). Precision at each positive: 1.000, 0.667, 0.500, 0.400. AP step sum 0.6417 = mean precision at positives 0.6417; linear trapezoid (starting at (0, first precision)) 0.6000.
2. Davis–Goadrich Table 1 reproduced: precisions 0.500, 0.375, 0.318, 0.286, 0.265, 0.250 vs straight line 0.500, 0.450, 0.400, 0.350, 0.300, 0.250; area from recall 0.25 to 0.50: correct 0.0802, straight 0.0938.
3. Fig. 6 case: end point precision 433/56597 = 0.0077; correct area 0.029, straight line 0.514 (paper: 0.031 and 0.50; our continuous computation differs in the third digit).
4. 100 positives N(1.5,1), 1900 negatives N(0,1), seed 2013. Raw scores: 1999 PR points, AP 0.3110, correct interpolation 0.3067, linear trapezoid 0.3066, ROC-AUC 0.8604. Scores rounded to 0.5: 14 PR points, AP 0.2610, correct interpolation 0.2892, linear 0.3003, ROC-AUC 0.8535.
5. Quantile scores, 400 positives; negatives 39600 (1%) or every 99th (400, 50%). A: positives N(1.31,1): ROC-AUC 0.823 / 0.824; AP 0.081 at 1%, 0.824 at 50%. B: positives N(2.24, 2.2): ROC-AUC 0.823 / 0.824; AP 0.449 at 1%, 0.874 at 50%.
6. Random scores, mean AP over 200 shuffles: 0.506, 0.102, 0.010 at prevalence 0.500, 0.100, 0.010. Model A: AP 0.824, 0.409, 0.081; ROC-AUC 0.824, 0.823, 0.823; AP rebuilt at a common 5% prevalence from TPR/FPR: 0.296, 0.272, 0.267.
7. One sample, 100 positives N(1.5,1), 900 negatives: AP 0.507; binomial 0.409–0.605; logit 0.410–0.604; stratified bootstrap percentile (1000) 0.419–0.593.

## Exercises (with answers)

1. (Understanding) Why does a random ranking have AP equal to the prevalence, while its ROC-AUC is 0.5 for any prevalence? — Under random order every threshold selects a random subset, so precision is π everywhere; AP averages precision, giving π. TPR and FPR grow together, giving the diagonal and area 0.5. Toy: 0.506, 0.102, 0.010.
2. (Hand calculation) Ranking from the top: +, −, +, −, −, + (3 positives). AP? And interpolate halfway between A = (TP 2, FP 2) and B = (TP 4, FP 10) with 10 positives. — AP = (1/1 + 2/3 + 3/6)/3 = 0.722. Local skew 4; at TP 3, FP 6: precision 3/9 = 0.333, recall 0.3; the straight line would say (0.5 + 0.286)/2 = 0.393.
3. (Boundary) Two models have ROC-AUC 0.823. Can their PR-AUC differ much? — Yes: at 1% prevalence AP 0.081 vs 0.449 in the toy, because B ranks a few positives far above all negatives, and PR area rewards high precision at low recall (Davis–Goadrich §5).
4. (Evidence judgment) Team 1 reports AP 0.30 on a test set with 25% positives; team 2 reports AP 0.20 with 2% positives. Who has the better model? — Cannot tell from these numbers. Team 1 is barely above its baseline 0.25; team 2 is ten times its baseline 0.02. Compare on the same test distribution, or rebuild precision at a common prevalence from TPR/FPR (toy: 0.824/0.409/0.081 become 0.296/0.272/0.267).
5. (Transfer) You evaluate a rare-disease screen on 60 positives and 6000 negatives and get AP 0.60. Report an interval. — Binomial: 0.60 ± 1.96·sqrt(0.24/60) = 0.60 ± 0.124 → 0.476–0.724; logit is similar and stays inside [0, 1]. Boyd et al. found percentile bootstrap intervals under-covered when positives were few, so the binomial or logit interval is the safer default; report the prevalence (baseline 0.0099) too.

## Chinese terminology

| English | Chinese |
|---|---|
| precision–recall curve | 精确率–召回率曲线（PR 曲线） |
| precision / recall | 精确率 / 召回率 |
| area under the PR curve (AUC-PR, PR-AUC) | PR 曲线下面积（PR-AUC） |
| average precision | 平均精确率（AP） |
| step sum / trapezoidal rule | 阶梯求和 / 梯形法 |
| linear / non-linear interpolation | 线性插值 / 非线性插值 |
| achievable PR curve | 可达 PR 曲线 |
| local skew | 局部偏斜 |
| baseline | 基线 |
| prevalence | 正类比例（流行率） |
| dominate | 支配 |
| class imbalance | 类别不平衡 |
| binomial / logit interval | 二项区间 / logit 区间 |
| coverage | 覆盖率 |
| early retrieval | 早期检出 |

## Pitfalls for the writer

- "PR is more informative under imbalance" is Saito and Rehmsmeier's and Davis–Goadrich's framing; the ROC curve still contains the same points (Thm. 3.1). PR shows them in a way that exposes false positives relative to true positives.
- AP is not the same as the trapezoidal area; neither is "the" PR-AUC. Boyd et al. treat both as estimators of θ.
- Our hand example's AP is above the linear trapezoid; the overstatement of linear interpolation shows when consecutive points are far apart (ties, sparse thresholds), part 4 and parts 2–3.
- Rebuilding precision at a common prevalence assumes the class-conditional score distributions transfer between test sets; this is our illustration built on Boyd's precision formula, not a procedure from a source.
- Boyd's coverage results are from their simulations (binormal, bibeta, offset uniform); do not generalize to all data.
- Do not call "average precision" an alias of this topic: it is owned by `imbalanced-learning` in aliases.json.
