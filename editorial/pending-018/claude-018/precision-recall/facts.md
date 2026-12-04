# precision-recall — fact sheet (batch 018)

## Scope

**This article answers:** what precision and recall are (the share of positive predictions that are correct, and the share of real positives that are found), why they trade off as the decision threshold moves, how F1 and F-beta combine them (van Rijsbergen's effectiveness measure E and F = 1 − E), how β shifts the best threshold, how per-class scores are averaged (macro, micro, weighted) in multiclass problems, and why precision depends on prevalence while recall does not.

**Neighbouring topics (catalogue IDs):**
- Published, link: `retrieval-metrics` (precision@k, recall@k, AP, MAP, nDCG for rankings; do not repeat), `imbalanced-learning` (already shows a prevalence formula for precision on a fixed table; link), `information-retrieval`, `multi-label-learning` (micro and macro averaging for several labels per example), `text-classification` (macro F1 in use), `model-evaluation`, `cost-sensitive-learning`, `logistic-regression`.
- Batch-018 siblings, inline code only: `confusion-matrix` (the 2×2 table, specificity, NPV, MCC; link once it exists — for now inline), `pr-auc` (the precision–recall curve as a whole and its area, average precision; we only show a few threshold points), `roc-auc`, `calibration-metrics`, `ranking-metrics`, `slice-evaluation`.

## Kind and level

`concept`, level `beginner`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `van-rijsbergen-ir-ch7-1979-scoped-018` (new) | C. J. van Rijsbergen, *Information Retrieval*, 2nd ed. (Butterworths, 1979), chapter 7 "Evaluation", author-hosted web edition at www.dcs.gla.ac.uk/Keith/Chapter.7/Ch.7.html. HTML converted to text and read in full; formula images opened for the contingency table, P and R definitions, the precision–generality relation, and E (images P.148, P.149.2, P.174.3, P.175.1). Sections: introduction, relevance, precision and recall and the contingency table, averaging techniques (micro- and macro-evaluation), interpolation, composite measures, the Swets model, expected search length, normalised recall, foundation (measurement theory), the model, explicit measures of effectiveness (E, α = 1/(β²+1)), presentation of experimental results. Cited by section heading. |
| `fawcett-roc-2006-scoped-018` (new; shared with confusion-matrix) | Tom Fawcett, Pattern Recognition Letters 27 (2006) 861–874, read from a course-hosted PDF copy. Used here: §2 and Fig. 1 (precision, recall, F-measure definitions), §4.2 (precision and F score use both columns and change with class skew; Fig. 5: same classifiers, 10× more negatives, ROC unchanged, PR curves differ substantially). |
| `saito-rehmsmeier-prc-2015-scoped-018` (new; shared) | PLOS ONE 10(3): e0118432. Used here: Theoretical Background — Fβ with β commonly 0.5, 1 or 2; the 10/10 vs 5/15 example (accuracy 0.6 in both, precision 0.6 vs 0.33); the PRC baseline P/(P+N). Not read: Results and Discussion, Conclusion. |
| `chicco-jurman-mcc-2020-scoped-018` (new; shared) | BMC Genomics 21:6 (2020), PMC full text read in full. Used here: Background (history of the harmonic mean: Dice and Sørensen 1948, van Rijsbergen in the 1970s, the F1 notation in 1992; micro/macro averaging; F1 changes under class swap and ignores TN), Methods Eq. 4 (F1 = 2TP/(2TP+FP+FN), defined even when TP = 0). |
| `sklearn-model-evaluation-1-7-scoped-018` (new; shared) | scikit-learn 1.7 user guide §3.4 (page shows 1.7.2). Used here: §3.4.4.1 (macro, weighted, micro, samples), §3.4.4.7 classification report, §3.4.4.9 opening and §§9.1–9.2 (precision, recall, Fβ formulas; zero-division behaviour; micro equals accuracy in multiclass when all labels are included; weighted F may fall outside [P, R]; macro F is the mean of per-class F, not the harmonic mean of macro P and macro R), §3.4.8 dummy estimators. Not read: ROC, DET and later sections. |

Not read (not cited): Sokolova & Lapalme 2009 (bot-check page at the author's server; not bypassed); Dice 1945/1948, Sørensen 1948 and the 1992 MUC paper (known only through Chicco & Jurman's background); Opitz & Burst 2019 (known only through the scikit-learn note); Davis & Goadrich 2006 (already cited by `imbalanced-learning`; not re-read). Obsidian notes: none consulted.

## Key claims

1. Van Rijsbergen calls recall and precision the measures of retrieval "effectiveness" and builds them from a 2×2 table of retrieved/not retrieved against relevant/non-relevant documents, which he says is "not really a contingency table at all". [vr "Introduction"/contingency table section]
2. With A the set of relevant documents and B the set retrieved, P = |A∩B|/|B| and R = |A∩B|/|A|. [vr "Explicit measures of effectiveness", image P.175.1]
3. Precision relates to recall, fallout F and generality G = |A|/N (the density of relevant documents) by P = RG/(RG + F(1 − G)). [vr contingency-table section, image P.149.2]
4. Varying a parameter such as rank position or co-ordination level gives a different table for each value, and the set of (R, P) pairs forms the precision–recall graph. [vr contingency-table section]
5. Averaging over requests: micro-evaluation pools the documents across requests before dividing; macro-evaluation averages per-request precision at standard recall values, usually with interpolation. [vr "Averaging techniques"]
6. Van Rijsbergen notes that simple composites such as S = P + R are ad hoc and derives a measure from measurement theory (an additive conjoint structure with decreasing marginal effectiveness). [vr "Composite measures", "Foundation", "Explicit measures"]
7. His effectiveness measure is E = 1 − 1/(α/P + (1 − α)/R); with α = 1/(β² + 1), ∂E/∂R = ∂E/∂P when P/R = β, i.e. a user who attaches β times as much importance to recall as to precision. [vr "Explicit measures of effectiveness", image P.174.3]
8. Special cases: β = 1 gives the normalised symmetric difference |AΔB|/(|A|+|B|) (equal importance); E → 1 − R as β → ∞ and E → 1 − P as β → 0. [vr "Explicit measures of effectiveness"]
9. Van Rijsbergen also warns that the distributions of such single-number measures across queries are far from bell-shaped, so means should be quoted alongside the distribution. [vr "Presentation of experimental results"]
10. Fawcett's Fig. 1 defines precision = TP/(TP+FP), recall = TP/P and F-measure = 2/(1/precision + 1/recall). [fawcett §2, Fig. 1]
11. Precision and F score use values from both columns of the confusion matrix, so they change when the class distribution changes even if the classifier does not; ROC axes do not. [fawcett §4.2]
12. In Fawcett's Fig. 5, the same two classifiers are evaluated with balanced data and with 10× more negatives: the ROC graphs are identical while the precision–recall graphs differ substantially, and which classifier looks better can change. [fawcett §4.2]
13. Saito & Rehmsmeier's example: accuracy 0.6 on both a 10/10 and a 5/15 dataset, precision 0.6 versus 0.33; precision reads directly as the share of correct predictions among positive predictions. [saito Theoretical Background]
14. The PRC baseline (a random classifier) is y = P/(P+N), so it moves with class distribution. [saito "PRC: The PRC plot … baseline moves"] (Mention only as a pointer; curve material belongs to `pr-auc`.)
15. The Fβ score is a weighted harmonic mean of recall and precision, with β commonly 0.5, 1 or 2. [saito Theoretical Background; sklearn §3.4.4.9]
16. scikit-learn: precision is the ability not to label a negative sample positive; recall is the ability to find all positive samples; Fβ = (1+β²)·P·R/(β²P + R), computed as (1+β²)TP/((1+β²)TP + FP + β²FN) to avoid division by zero; it is still undefined with no TP, FP or FN, where the default returns 0 (configurable via `zero_division`). [sklearn §3.4.4.9, §3.4.4.9.1]
17. Chicco & Jurman: F1 = 2TP/(2TP+FP+FN), the harmonic mean of precision and recall; written this way it is defined (and 0) when TP = 0 with FP, FN > 0. F1 ignores TN and changes when the positive and negative labels are swapped. [chicco Methods Eq. 4, Background]
18. Chicco & Jurman's history: the harmonic mean was introduced in ecology by Dice and by Sørensen independently in 1948, rediscovered by van Rijsbergen in the 1970s, and took the F1 notation in 1992. [chicco Background]
19. Averaging in multiclass/multilabel problems: macro is the unweighted mean of per-class scores (gives rare classes equal weight, and can over-emphasise their typically low scores); weighted averages per-class scores by true support; micro sums the per-class numerators and denominators before dividing. [sklearn §3.4.4.1]
20. In single-label multiclass classification with all labels included, micro-averaged precision, recall and F all equal accuracy. [sklearn §3.4.4.9.2]
21. Weighted averaging may produce an F that is not between precision and recall; macro F is the arithmetic mean of per-class F, not the harmonic mean of macro precision and macro recall, and the two are not equivalent. [sklearn §3.4.4.9.2]
22. Micro-averaging may be preferred in multilabel settings, including multiclass classification where a majority class is to be ignored (by excluding that label). [sklearn §3.4.4.1, §3.4.4.9.2]
23. scikit-learn's dummy strategies give a baseline; F1 with a minority positive class is named as a major motivation. [sklearn §3.4.8]

## Equations

$$\text{precision}=\frac{TP}{TP+FP},\qquad \text{recall}=\frac{TP}{TP+FN}$$

$$F_\beta=\frac{(1+\beta^2)\,P\,R}{\beta^2P+R}=\frac{(1+\beta^2)\,TP}{(1+\beta^2)\,TP+FP+\beta^2FN}$$

$$E=1-\frac{1}{\alpha\frac{1}{P}+(1-\alpha)\frac{1}{R}},\qquad \alpha=\frac{1}{\beta^2+1},\qquad F_\beta=1-E$$

Prevalence (generality) G, recall R, false positive rate (fallout) F:

$$P=\frac{R\,G}{R\,G+F\,(1-G)}$$

Averaging over classes k = 1..K with per-class counts and supports n_k:

$$P_{\text{macro}}=\frac{1}{K}\sum_k P_k,\qquad P_{\text{micro}}=\frac{\sum_k TP_k}{\sum_k (TP_k+FP_k)},\qquad P_{\text{weighted}}=\sum_k \frac{n_k}{\sum_j n_j}P_k$$

## Worked example (example.py, seed 1979, numpy only, < 1 s)

1. Synthetic spam filter: 2000 messages, 223 spam (prevalence 0.112); the score is the true spam probability (calibrated by construction). Thresholds 0.1–0.9:
   - 0.1: flagged 607, TP 198, FP 409, FN 25, precision 0.326, recall 0.888, F1 0.477, F0.5 0.373, F2 0.660
   - 0.2: 361, 168, 193, 55, P 0.465, R 0.753, F1 0.575, F0.5 0.504, F2 0.670
   - 0.3: 245, 138, 107, 85, P 0.563, R 0.619, F1 0.590, F0.5 0.574, F2 0.607
   - 0.4: 171, 106, 65, 117, P 0.620, R 0.475, F1 0.538, F0.5 0.584, F2 0.499
   - 0.5: 118, 84, 34, 139, P 0.712, R 0.377, F1 0.493, F0.5 0.604, F2 0.416
   - 0.6: 83, 62, 21, 161, P 0.747, R 0.278
   - 0.7: 60, 49, 11, 174, P 0.817, R 0.220
   - 0.8: 34, 30, 4, 193, P 0.882, R 0.135
   - 0.9: 13, 12, 1, 211, P 0.923, R 0.054, F1 0.102
   - Best on the grid: F0.5 0.604 at 0.5; F1 0.590 at 0.3; F2 0.670 at 0.2.
2. P = 0.80, R = 0.50: arithmetic mean 0.650, F0.5 0.714, F1 0.615, F2 0.541. P = 1.00, R = 0.02: arithmetic mean 0.510, F0.5 0.093, F1 0.039, F2 0.025.
3. Three classes, rows true and columns predicted: ok [880, 15, 5], late [30, 45, 5], lost [12, 4, 4]. Per class: ok support 900, P 0.954, R 0.978, F1 0.966; late 80, P 0.703, R 0.562, F1 0.625; lost 20, P 0.286, R 0.200, F1 0.235. Macro P 0.648, R 0.580, F1 0.609; weighted P 0.921, R 0.929, F1 0.924; micro P = R = F1 = 0.929 = accuracy. Harmonic mean of macro P and macro R: 0.612 (≠ macro F1 0.609).
4. Threshold 0.5: recall 0.377, FPR 0.0191. Holding both fixed, precision at prevalence 0.500 → 0.952; 0.112 → 0.712; 0.010 → 0.166; 0.001 → 0.019. Recall stays 0.377.

## Exercises (with answers)

1. (Understanding) Why does raising the threshold usually raise precision and lower recall? — Fewer items are flagged. The ones kept have higher scores and are more often positive, so precision tends to rise; positives below the new threshold are lost, so recall cannot rise. Recall never increases with the threshold; precision usually rises but is not guaranteed to move monotonically.
2. (Hand calculation) TP 30, FP 10, FN 20. — P = 30/40 = 0.75; R = 30/50 = 0.60; F1 = 60/90 ≈ 0.667; F2 = 150/(150 + 10 + 80) = 0.625; F0.5 = 37.5/(37.5 + 10 + 5) ≈ 0.714.
3. (Boundary) A filter flags one message, correctly, out of 50 spam. — P = 1, R = 0.02, arithmetic mean 0.51, F1 ≈ 0.039. The harmonic mean is dragged down by the smaller value, so flagging almost nothing cannot score well.
4. (Prevalence) Recall 0.8 and FPR 0.02 are fixed. Precision at prevalence 0.5 and 0.01? — 0.4/(0.4 + 0.01) ≈ 0.976; 0.008/(0.008 + 0.0198) ≈ 0.288.
5. (Counterexample) A model gets 0.929 micro F1 on the three-class example. Is it good on every class? — No. Micro F1 equals accuracy here and is dominated by the 900 "ok" items; "lost" has F1 0.235. Macro F1 (0.609) exposes it.
6. (Transfer/method choice) Choose β for: (a) flagging possible missing-person reports for human review; (b) automatically blocking payments. — (a) β = 2 (recall weighs more: a miss is costly and review is cheap). (b) β = 0.5 (precision weighs more: a wrong block hurts a real customer). State the choice before looking at results.

## Chinese terminology

| English | Chinese |
|---|---|
| precision | 精确率 |
| recall | 召回率 |
| F1 score | F1 分数 |
| F-beta score | Fβ 分数 |
| harmonic mean | 调和平均 |
| effectiveness measure | 有效性度量 |
| threshold | 阈值 |
| trade-off | 权衡 |
| macro / micro / weighted average | 宏平均 / 微平均 / 加权平均 |
| support (class count) | 支持数 |
| prevalence, generality | 正类比例（流行率）、普遍度 |
| fallout (false positive rate) | 误检率（假阳性率） |
| true positive / false positive / false negative | 真阳性 / 假阳性 / 假阴性 |
| relevant / retrieved | 相关 / 被检索 |
| classification report | 分类报告 |

## Pitfalls for the writer

- Do not say precision always rises with the threshold; it usually does on average but can dip.
- "Best threshold" in the example is best on a 0.1 grid of one synthetic sample; do not call it optimal.
- Van Rijsbergen did not use the name "F1"; Chicco & Jurman say the F1 notation came in 1992. Keep the history attributed.
- The prevalence formula assumes recall and FPR stay fixed; real shifts can change both.
- Micro averaging equals accuracy only for single-label multiclass with all labels included.
- Do not compute or discuss area under the PR curve; point to `pr-auc`.
