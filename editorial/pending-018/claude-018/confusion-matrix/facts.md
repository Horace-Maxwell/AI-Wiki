# confusion-matrix — fact sheet (batch 018)

## Scope

**This article answers:** what a confusion matrix is (the 2×2 table of true positives, false positives, false negatives and true negatives, and its n×n multiclass form), which rates are read from it (accuracy, sensitivity/true positive rate, specificity, false positive rate, positive and negative predictive value, balanced accuracy), why the base rate (prevalence) changes accuracy and PPV/NPV even when sensitivity and specificity are fixed, why accuracy misleads under class imbalance (the always-negative classifier), how to read a multiclass matrix with row and column normalization, how costs turn the matrix into a decision (expected cost and a cost-based threshold), and what the Matthews correlation coefficient (MCC) adds.

**Neighbouring topics (catalogue IDs):**
- Published, link: `model-evaluation` (splits, test sets, the decision a score supports), `imbalanced-learning` (already computes a 2×2 table, balanced accuracy and the prevalence formula for precision on a 5% minority; do not repeat its connector example, link it), `bayes-theorem` (same 1% / 90% / 5% screening arithmetic as a posterior; link, do not re-derive Bayes), `cost-sensitive-learning` (full treatment of expected-cost decisions; we only show the matrix-to-cost step), `logistic-regression` (where scores come from), `uncertainty-calibration` (whether scores are probabilities), `cross-validation`, `multi-label-learning`, `text-classification`.
- Batch-018 siblings, inline code only: `precision-recall` (precision, recall, F1, F-beta, averaging — this article only defines PPV = precision and points there), `roc-auc` (curves of TPR against FPR and AUC; we do not cover curves), `pr-auc`, `calibration-metrics`, `slice-evaluation` (confusion matrices per subgroup), `inter-annotator-agreement` (Cohen's kappa).

## Kind and level

`concept`, level `beginner`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `fawcett-roc-2006-scoped-018` (new) | Tom Fawcett, "An introduction to ROC analysis", Pattern Recognition Letters 27 (2006) 861–874, doi:10.1016/j.patrec.2005.10.010. Read from a course-hosted PDF copy (people.inf.elte.hu/kiss/11dwhdm/roc.pdf), 14 journal pages, pdftotext plus page 862 rendered as an image to read Fig. 1. Read: abstract, §1, §2 incl. Fig. 1 and its equations, §3 and §3.1, §4 opening, §4.1, §4.2 (class skew, Fig. 5 text), §6 (iso-performance lines, Eq. 1, ROCCH), §9.1 (multi-class, n×n matrix). Skimmed only: §4.3–§5, §7–§8, §9.2–§12 (AUC, averaging, interpolation). |
| `chicco-jurman-mcc-2020-scoped-018` (new) | Davide Chicco, Giuseppe Jurman, "The advantages of the Matthews correlation coefficient (MCC) over F1 score and accuracy in binary classification evaluation", BMC Genomics 21:6 (2020), doi:10.1186/s12864-019-6413-7, open access (CC BY 4.0). Read the PMC full text (PMC6941312) in full: abstract, Background, Methods (notation, Tables 1–2, Eqs. 1–4, relationships, Table 3, Fig. 1 caption), Results and discussion (use cases A1–C2, Table 4, colon-cancer genomics scenario, Table 5 text), Conclusions. Figures viewed only through captions. |
| `saito-rehmsmeier-prc-2015-scoped-018` (new) | Takaya Saito, Marc Rehmsmeier, "The Precision-Recall Plot Is More Informative than the ROC Plot When Evaluating Binary Classifiers on Imbalanced Datasets", PLOS ONE 10(3): e0118432 (2015), open access. Read the journal HTML: abstract, Introduction, Theoretical Background (all subsections incl. the Fig. 1C/Table 2 example and the PRC baseline), Material and Methods. Not read: Results and Discussion, Conclusion; Tables 1–2 seen only through the text (images not opened). Used here only for the prevalence point. |
| `sklearn-model-evaluation-1-7-scoped-018` (new) | scikit-learn developers, "3.4. Metrics and scoring: quantifying the quality of predictions", scikit-learn user guide at the fixed /1.7/ path (page shows 1.7.2). HTML converted to text. Read §3.4.4 opening, §3.4.4.1 (binary to multiclass; macro, weighted, micro, samples), §3.4.4.2 accuracy, §3.4.4.4 balanced accuracy, §3.4.4.5 kappa (opening), §3.4.4.6 confusion matrix, §3.4.4.7 classification report, §3.4.4.9 precision/recall/F (incl. 9.1 binary, 9.2 multiclass table and notes), §3.4.4.13 MCC (binary and multiclass), §3.4.4.14 opening, §3.4.4.19 opening (likelihood ratios), §3.4.8 dummy estimators. Not read: §3.4.1–3.4.3, ROC/DET/Brier/log-loss sections, regression, ranking and clustering metrics. Code outputs skimmed. |

Not read (not cited): Sokolova & Lapalme 2009 (the author's server returned a bot-check page that we did not try to pass; no other open copy was opened); Matthews 1975; Baldi et al. 2000; Powers 2011; Provost & Fawcett 1997/2001; Elkan 2001. Obsidian notes: none consulted.

## Key claims

1. For a two-class problem every instance gets one of four outcomes: a positive classified positive is a true positive, positive classified negative a false negative, negative classified negative a true negative, negative classified positive a false positive. [fawcett §2]
2. Tabulating these outcomes for a test set gives a two-by-two confusion matrix, also called a contingency table; it is the basis of many common metrics. [fawcett §2]
3. The major diagonal holds the correct decisions; the off-diagonal cells are the errors, the "confusion" between classes. [fawcett §2]
4. Fawcett's Fig. 1 puts the true class in columns and the predicted class in rows; Chicco & Jurman's Table 1 and scikit-learn put the actual class in rows. Conventions differ, and scikit-learn warns that other references may use a different axis convention. [fawcett Fig. 1; chicco Table 1; sklearn §3.4.4.6]
5. True positive rate (hit rate, recall, sensitivity) = TP/P; false positive rate (false alarm rate) = FP/N; specificity = TN/(FP+TN) = 1 − FPR; positive predictive value = precision = TP/(TP+FP); accuracy = (TP+TN)/(P+N). [fawcett §2, Fig. 1]
6. Negative predictive value = TN/(TN+FN); false discovery rate = FP/(FP+TP). Chicco & Jurman call these "classwise" rates because each uses only two cells of the matrix, and do not consider such measures fully informative. [chicco Methods, Table 2]
7. The class distribution is the ratio of the positive column to the negative column (in Fawcett's layout). Any metric using values from both columns is sensitive to class skew; accuracy, precision, lift and F score are examples. TPR and FPR are each within one column and do not depend on class distribution. [fawcett §4.2]
8. Class skews of 1:10 and 1:100 are common in real domains and skews up to 1:10^6 have been observed; prevalence can change over time (epidemics, monthly fraud rates) without the underlying concept changing. [fawcett §4.2]
9. Accuracy fails on unbalanced data: the trivial majority classifier gets accuracy equal to the share of the largest class (the "no-information error rate" in Chicco & Jurman's wording). [chicco Methods, Accuracy]
10. Saito & Rehmsmeier's toy example: with 10/10 and 5/15 class splits and the same per-class behaviour, accuracy is 0.6 in both, while precision is 0.6 on the balanced and 0.33 on the imbalanced data; only precision, MCC and the F-beta scores changed. [saito Theoretical Background, "PRC: Precision is an intuitive measure…"]
11. Balanced accuracy is the macro-average of per-class recall; in the binary case it is the mean of sensitivity and specificity; on balanced data it equals accuracy; if accuracy is above chance only by exploiting imbalance, balanced accuracy drops to 1/n_classes. [sklearn §3.4.4.4]
12. scikit-learn's `confusion_matrix` puts true classes in rows; entry (i, j) counts samples in class i predicted as j. Its `normalize` option divides by column sums ('pred'), row sums ('true') or the total ('all'). [sklearn §3.4.4.6]
13. With n classes the matrix is n×n, with n correct cells on the diagonal and n² − n possible errors. [fawcett §9.1]
14. Multiclass metrics can be built by treating each class as a one-versus-rest binary problem and averaging; scikit-learn's classification report shows per-class precision, recall, F1 and support plus macro and weighted averages. [sklearn §3.4.4.1, §3.4.4.7]
15. Operating conditions — class distribution and error costs — define iso-performance lines in ROC space with slope m = c(Y,n)p(n) / (c(N,p)p(p)); for example, negatives outnumbering positives 10:1 at equal costs gives m = 10. Which classifier is best depends on these conditions. [fawcett §6, Eq. 1]
16. MCC = (TP·TN − FP·FN)/√((TP+FP)(TP+FN)(TN+FP)(TN+FN)); it ranges from −1 (perfect misclassification) to +1 (perfect classification), with 0 the expected value for coin tossing. [chicco Eq. 2; sklearn §3.4.4.13]
17. MCC is a contingency-matrix form of the Pearson correlation between actual and predicted labels and a special case of the phi coefficient. [chicco Background, Methods]
18. Chicco & Jurman trace MCC to Matthews (1975), re-proposed for machine learning by Baldi and colleagues in 2000. [chicco Background]
19. MCC is high only if the classifier gets most positives and most negatives right; it is invariant to swapping which class is called positive, while F1 changes under swapping and ignores TN. [chicco Background, Methods, Conclusions]
20. MCC is undefined when a whole row or column of the matrix is zero (e.g. the trivial majority classifier); Chicco & Jurman propose setting it to 0 in those cases by a limit argument. [chicco Methods, Eq. 3]
21. Use case A1 (91 positives, 9 negatives; TP 90, FN 1, TN 0, FP 9): accuracy 0.90, F1 0.95, MCC −0.03. [chicco Use cases, Table 4]
22. In the colon-cancer scenario, ranking five classifiers by MCC, F1 or accuracy gives different winners (gradient boosting by MCC, k-NN by F1 and accuracy). [chicco Genomics scenario]
23. scikit-learn's multiclass MCC uses the confusion matrix C: with t_k true counts, p_k predicted counts, c correct and s total, MCC = (c·s − Σ p_k t_k)/√((s² − Σ p_k²)(s² − Σ t_k²)); with more than two classes the minimum lies between −1 and 0, the maximum is +1. [sklearn §3.4.4.13]
24. Positive and negative likelihood ratios are invariant to class prevalence and can be carried from a study population to a low-prevalence target population. [sklearn §3.4.4.19]
25. Comparing against dummy strategies (most frequent, prior, stratified, uniform, constant) is a simple sanity check; the docs name F1 with a minority positive class as a major motivation. [sklearn §3.4.8]

## Equations

Counts and rates (same symbols in both languages):

$$\text{TPR}=\frac{TP}{TP+FN},\qquad \text{TNR}=\frac{TN}{TN+FP},\qquad \text{FPR}=\frac{FP}{FP+TN}=1-\text{TNR}$$

$$\text{PPV}=\frac{TP}{TP+FP},\qquad \text{NPV}=\frac{TN}{TN+FN},\qquad \text{accuracy}=\frac{TP+TN}{TP+FP+FN+TN}$$

Prevalence π, sensitivity s, specificity c (derived by us from the definitions; equivalent to Bayes' rule):

$$\text{accuracy}=\pi s+(1-\pi)c,\qquad \text{PPV}=\frac{\pi s}{\pi s+(1-\pi)(1-c)}$$

Expected cost with c_FN and c_FP per error, and the threshold on a calibrated probability p (our derivation: flag when p·c_FN ≥ (1 − p)·c_FP):

$$\text{cost}=c_{FN}\,FN+c_{FP}\,FP,\qquad \text{flag if } p\ge\frac{c_{FP}}{c_{FP}+c_{FN}}$$

MCC (binary):

$$\text{MCC}=\frac{TP\cdot TN-FP\cdot FN}{\sqrt{(TP+FP)(TP+FN)(TN+FP)(TN+FN)}}$$

## Worked example (example.py, seed 2018, numpy only, < 1 s)

1. Screening population: 20000 people, exactly 200 positives (prevalence 0.01). Positive scores ~ N(2.5, 1), negative ~ N(0, 1).
   - Always "negative": TP 0, FN 200, FP 0, TN 19800; accuracy 0.9900, sensitivity 0.000, specificity 1.0000, PPV undefined, NPV 0.9900, balanced accuracy 0.500, MCC undefined.
   - Threshold score ≥ 1.645: TP 151, FN 49, FP 988, TN 18812; accuracy 0.9482, sensitivity 0.755, specificity 0.9501, FPR 0.0499, PPV 0.133, NPV 0.9974, balanced accuracy 0.853, MCC 0.303; of 1139 positive calls, 988 are false alarms. Its accuracy is below the always-negative rule.
2. Sensitivity 0.90 and specificity 0.95 fixed: prevalence 0.5 → accuracy 0.9250, PPV 0.947, NPV 0.90476; 0.1 → 0.9450, 0.667, 0.98844; 0.01 → 0.9495, 0.154, 0.99894; 0.001 → 0.9499, 0.018, 0.99989.
3. Costs c_FN = 200, c_FP = 1, flag when P(positive | score) ≥ 0.0050 (the exact posterior is known because the data are synthetic): always negative cost 40000 (accuracy 0.9900); always positive 19800 (0.0100); score ≥ 1.645: TP 151 FP 988 FN 49, cost 10788 (0.9482); cost rule: TP 187 FP 3259 FN 13, cost 5859, accuracy 0.8364. The cost rule equals score threshold 0.969. Lowest cost comes with lower accuracy.
4. Three classes (billing 600, technical 300, account 100), rows true, columns predicted: [[530, 46, 24], [42, 226, 32], [28, 19, 53]]. Row-normalized diagonal (recall) 0.883, 0.753, 0.530; column-normalized diagonal (precision) 0.883, 0.777, 0.486. Account rows predicted billing: 0.280 of true account cases, but 0.047 of billing predictions. Accuracy 0.809, multiclass MCC 0.648.
5. Chicco & Jurman's A1 matrix: accuracy 0.900, F1 0.947, MCC −0.032; labels swapped: accuracy 0.900, F1 0.000, MCC −0.032; the part-1 screening rule: accuracy 0.948, F1 0.226, MCC 0.303.

## Exercises (with answers)

1. (Understanding) Why does the always-negative rule score 0.99 accuracy at 1% prevalence, and which numbers expose it? — Accuracy counts every person equally and 99% are negative. Sensitivity 0, balanced accuracy 0.5 and an undefined PPV and MCC reveal it finds no one.
2. (Hand calculation) TP 40, FN 10, FP 60, TN 890. — Accuracy 930/1000 = 0.93; sensitivity 40/50 = 0.80; specificity 890/950 ≈ 0.937; PPV 40/100 = 0.40; NPV 890/900 ≈ 0.989; MCC = (40·890 − 60·10)/√(100·50·950·900) = 35000/√4275000000 ≈ 0.535.
3. (Boundary) At prevalence 0.001 with sensitivity 0.90, PPV is 0.018 at specificity 0.95. What specificity is needed for PPV near 0.5? — PPV = 0.0009/(0.0009 + 0.999(1 − c)); at c = 0.999 this is 0.0009/0.001899 ≈ 0.474. Rare conditions need very high specificity, not just high sensitivity.
4. (Counterexample) Give a matrix where F1 looks good but MCC says the classifier is useless. — Chicco & Jurman's A1: TP 90, FN 1, TN 0, FP 9: F1 0.947, accuracy 0.900, MCC −0.032. Swapping labels sends F1 to 0 while MCC stays −0.032.
5. (Transfer) A missed case costs 200, a false alarm 1. Where should a calibrated probability be thresholded? If a miss costs 10? — p* = 1/201 ≈ 0.005; p* = 1/11 ≈ 0.091. The threshold depends on costs, and needs calibrated probabilities.
6. (Method choice) A support team asks "of tickets we route to billing, how many belong there?" and the product manager asks "of true account problems, how many reach the account team?". Which normalization answers which? — Column normalization (precision of the billing column: 530/600 = 0.883) for the first; row normalization (recall of the account row: 0.530) for the second.

## Chinese terminology

| English | Chinese |
|---|---|
| confusion matrix | 混淆矩阵 |
| contingency table | 列联表 |
| true positive / false positive / false negative / true negative | 真阳性 / 假阳性 / 假阴性 / 真阴性 |
| positive / negative class | 正类 / 负类 |
| sensitivity, true positive rate, recall | 灵敏度、真阳性率、召回率 |
| specificity, true negative rate | 特异度、真阴性率 |
| false positive rate | 假阳性率 |
| positive predictive value (precision) | 阳性预测值（精确率） |
| negative predictive value | 阴性预测值 |
| accuracy | 准确率 |
| balanced accuracy | 平衡准确率 |
| prevalence, base rate | 患病率（一般场合：正类比例）、基础率 |
| class imbalance | 类别不平衡 |
| row / column normalization | 行归一化 / 列归一化 |
| expected cost | 期望代价 |
| Matthews correlation coefficient | 马修斯相关系数（MCC） |
| phi coefficient | φ 系数 |
| likelihood ratio | 似然比 |
| threshold | 阈值 |

## Pitfalls for the writer

- Do not say MCC is "always" best; Chicco & Jurman recommend it, and note it can be undefined or fluctuate in extreme cases.
- The prevalence formulas assume sensitivity and specificity stay fixed when prevalence changes; that is an assumption.
- The cost threshold needs calibrated probabilities; our posterior is exact only because the data are synthetic.
- Use case A1: the paper's prose says "1 healthy individual out of 9" was recognized while its matrix has TN = 0; quote the matrix only.
- Fawcett's Fig. 1 layout (true class in columns) differs from scikit-learn's (true class in rows); state the convention.
- Do not cover ROC curves or AUC; point to `roc-auc`.
