# fairness-tradeoffs — fact sheet (batch 019)

## Scope

**This article answers:** why the formal group fairness criteria conflict: the impossibility results of Kleinberg, Mullainathan & Raghavan (calibration within groups vs balance for the positive and negative classes) and Chouldechova (predictive parity vs equal false positive and false negative rates), and the textbook propositions that relate independence, separation and sufficiency; the two conditions under which the conflicts vanish (equal base rates, perfect prediction); the COMPAS debate exactly as the read sources describe it (ProPublica's 2016 methodology page; Chouldechova's analysis of the ProPublica data; Kleinberg et al.'s framing); the accuracy (or profit) cost of meeting a criterion by group-specific thresholds (Hardt et al.'s post-processing; their FICO case study); and the point, attributed to the sources, that choosing a criterion is a value judgement.

**Neighbouring topics (catalogue IDs):**
- Published, link: `confusion-matrix`, `precision-recall`, `roc-auc`, `calibration-metrics`, `slice-evaluation`, `credit-modeling` (Kozodoi et al.'s profit cost of fairness in credit), `public-sector-ai` (Allegheny tool: FPR imbalance and base rates), `learning-analytics`, `human-ai-teaming`, `cost-sensitive-learning`, `counterfactuals`.
- Batch-019 siblings, inline code only: `fairness-definitions` (the criteria themselves — this article assumes them and recaps briefly), `algorithmic-discrimination` (legal doctrine: not here), `dataset-bias` (biased labels such as rearrest), `responsible-ai`, `ai-risk-management`.

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `kleinberg-inherent-tradeoffs-2016-scoped-019` (new) | Kleinberg, Mullainathan & Raghavan, "Inherent Trade-Offs in the Fair Determination of Risk Scores", arXiv:1609.05807v2 (17 Nov 2016; 23 pp.; arXiv comment: to appear in ITCS 2017). pdftotext. Read: abstract, §1 (example domains incl. COMPAS paragraph, goals), §1.1 (model, conditions A–C, why they are fairness notions, COMPAS mapping), §1.2 (perfect prediction and equal base rates, Theorems 1.1 and 1.2, authors' intent, special cases, data-generating processes), §1.3 related work, §2 informal proof overview and notation, the first part of the formal proof, §4 opening (loss, trade-off with the identity assignment), §5 conclusion (disease-carrier example, open questions). Not read: the rest of the formal proof in §2, §3 (approximate theorem proof), §4.1 onward (incl. the NP-completeness proof). |
| `chouldechova-disparate-impact-2017-scoped-019` (new) | Chouldechova, "Fair prediction with disparate impact: A study of bias in recidivism prediction instruments", arXiv:1703.00056v1 (28 Feb 2017; "Last revised: February 2017"; 17 pp.; arXiv comment: a short conference version was arXiv:1610.07524). pdftotext. Read the whole paper: abstract, §1 (incl. §1.1, §1.2 data), §2 (Defs 1–4, §2.2 related work, §2.3 Fig. 1 caption, Table 1, Eq. 2.6), §3 (MinMax policy, Prop 3.1, Corollaries 3.1–3.2, §3.1 conditioning on covariates, §3.2 Prop 3.2, §3.3 empirical results, Figs 2–4 captions), §4 revisiting predictive parity (strategies i–iii, Fig. 5), §5 discussion, §6 conclusion opening, Appendix A proofs, Appendix B opening. Figure bar values not read (only captions and text). |
| `propublica-compas-method-2016-scoped-019` (new) | Larson, Mattu, Kirchner & Angwin, "How We Analyzed the COMPAS Recidivism Algorithm", ProPublica, 23 May 2016 (page metadata: dateModified 2026-04-02). HTML fetched with curl and read in full as text: summary findings, previous work, how the data were acquired, how recidivism was defined, analysis (logistic models, Cox models, concordance, gender, race interaction), the contingency tables for general and violent recidivism. The linked GitHub notebook and the main "Machine Bias" story were not read. |
| `hardt-equal-opportunity-2016-scoped-019` (new; shared with fairness-definitions) | Hardt, Price & Srebro, arXiv:1610.02413v1, whole paper read (see fairness-definitions). Used here: §1, §3 (relation to Kleinberg et al.), §4.2 (equalized-odds ROC = pointwise minimum of group curves; randomized thresholds; equal opportunity deterministic), §5, §7 FICO case study, §8. |
| `barocas-fairmlbook-classification-scoped-019` (new; shared) | Book chapter 3, whole text read (see fairness-definitions). Used here: Relationships between criteria (Props 2–5), Why equalize error rates?, How to satisfy a criterion (post-processing), credit scoring case study, chapter notes on history (Darlington 1971; Chouldechova; Kleinberg et al.; ProPublica; Northpointe). |
| `barocas-fairmlbook-relative-scoped-019` (new; shared) | Book chapter 4; read "Connecting statistical and moral notions of fairness" through the Summary (see fairness-definitions). Used here: criteria cannot certify fairness; error rate parity's normative underpinnings and asymmetry of errors; what to do about error rate disparity (data collection, group thresholds as a hard normative question, Figs 2–4); Summary (impossibility results reveal moral dilemmas; Table 2). |

## Key claims

1. Kleinberg et al. define three conditions for risk assignments: (A) calibration within groups; (B) balance for the negative class (equal average score for negatives across groups); (C) balance for the positive class (equal average score for positives). They describe (B) and (C) as generalizations of equal false positive and false negative rates. [kleinberg §1, §1.1]
2. Theorem 1.1: if a risk assignment satisfies (A), (B) and (C), the instance must allow perfect prediction (every feature vector has p = 0 or 1) or have equal base rates; both special cases are shown to permit all three. [kleinberg §1.2]
3. Theorem 1.2: approximate versions also force approximately perfect prediction or approximately equal base rates. [kleinberg §1.2]
4. The result applies however the scores are computed, by an algorithm or by human decision makers; the authors say they do not recommend how conflicts should be handled, and that outside narrow cases any risk assignment can be criticized on grounds of bias. [kleinberg §1.2]
5. Proof idea: calibration makes the total score in group t equal the number of positives; with x and y the average scores of negatives and positives (equal across groups by balance), (N − μt)x + μt·y = μt for each group; with unequal base rates the two lines meet only at x = 0, y = 1 (perfect prediction). [kleinberg §2 informal overview]
6. Kleinberg et al. note that a binary classifier is a special case with two bins, so the results hold for binary classification too. [kleinberg §1.2 Special cases]
7. Kleinberg et al.'s conclusion example: if more women than men carry a disease, any carrier test must have skewed estimates for one gender, or higher average risk for healthy people in one gender, or for carriers in one gender; "not a fact about medicine" but about risk estimates with different base rates. [kleinberg §5]
8. With equal base rates, the only loss-minimizing assignment (each feature vector its own bin) may violate (B) and (C), so fair assignments cost accuracy unless it happens to be fair. [kleinberg §4]
9. Kleinberg et al. describe the COMPAS debate: Angwin et al. argued the tool was biased because errors were asymmetric; subsequent analyses raised methodological objections and observed the estimates were equally well calibrated for African-American and white defendants; in their terms the critique focused on violations of (B) and (C), the counter-arguments on (A). [kleinberg §1, §1.1]
10. ProPublica's methodology page (Larson, Mattu, Kirchner, Angwin; 23 May 2016) obtained COMPAS scores for all 18,610 people scored in Broward County, Florida, in 2013 and 2014 through a public records request, and kept 11,757 assessed at the pretrial stage. Scores ran 1–10: 1–4 "Low", 5–7 "Medium", 8–10 "High". [propublica §How We Acquired the Data]
11. ProPublica defined recidivism for most of its analysis as a new arrest within two years, based on Northpointe's practitioner guide. [propublica §How We Defined Recidivism]
12. In its contingency tables (scores other than "Low" counted as higher risk; people with at least two years of follow-up), ProPublica reports for Black defendants: survived/low 990, survived/high 805, recidivated/low 532, recidivated/high 1369, FP rate 44.85, FN rate 27.99, PPV 0.63; for white defendants: 1139, 349, 461, 505, FP rate 23.45, FN rate 47.72, PPV 0.59. [propublica §Analysis]
13. ProPublica summarized: Black defendants who did not recidivate were nearly twice as likely to be misclassified as higher risk (45% vs 23%); white defendants who re-offended were mislabelled low risk almost twice as often (48% vs 28%); Black defendants who scored higher did recidivate slightly more often (63% vs 59%). [propublica summary and §Analysis]
14. ProPublica also reported overall accuracy of 61% for recidivism and 20% for violent recidivism, a Cox-model concordance of 63.6%, and a logistic model in which Black defendants were 45% more likely to get a higher score after controlling for prior crimes, future recidivism, age and gender. [propublica summary and §Analysis]
15. Chouldechova uses the Broward County data released by ProPublica, restricted to African-American and Caucasian defendants with ProPublica's pre-processing: n = 6150 (3696 and 2454). Recidivism rates in the data: 51% (Black) and 39% (white). [chouldechova §1.2, §2.3]
16. (Arithmetic observation, ours.) ProPublica's general-recidivism tables sum to 990+805+532+1369 = 3696 and 1139+349+461+505 = 2454, the same group sizes Chouldechova reports, and give recidivism rates 1901/3696 = 0.514 and 966/2454 = 0.394.
17. Chouldechova defines calibration (equal P(Y=1|S=s) across groups), predictive parity (equal PPV above a threshold), error rate balance (equal FPR and FNR) and statistical parity, and notes statistical parity is hard to motivate for recidivism and suited to contexts like employment or admissions. [chouldechova §2.1]
18. Chouldechova: Flores et al. argued calibration is the right check and showed COMPAS satisfies it; Northpointe argued for predictive parity and showed COMPAS satisfies it; her Fig. 1 shows COMPAS approximately calibrated, satisfying predictive parity for high-risk cutoffs of 4 or more, and failing error rate balance across cutoffs. [chouldechova §1, §2.1, §2.3]
19. Identity (Eq. 2.6): FPR = p/(1−p) · (1−PPV)/PPV · (1−FNR); so with equal PPV and different prevalence p, FPR and FNR cannot both be equal. [chouldechova §2.3]
20. Chouldechova's thesis: the error-rate differences ProPublica cited are a direct consequence of applying an instrument that satisfies predictive parity to groups with different recidivism prevalence. [chouldechova §1]
21. ProPublica used high-risk cutoff 4; some critics argued for 7; imbalance persists there too; she notes evidence that false negatives are often costed higher (relative costs 2.6 to upwards of 15). [chouldechova §2.3]
22. Under a hypothetical "MinMax" penalty policy, the expected penalty gap among non-recidivists is (t_max − t_min)(FPR_b − FPR_w), and among recidivists (t_max − t_min)(FNR_w − FNR_b). [chouldechova §3, Cor. 3.1–3.2]
22b. With predictive parity and unequal prevalence, she says it "will generally be the case" that the higher-prevalence group has the higher FPR and lower FNR (so the article says "typically", not "must"). [chouldechova §3]
23. FPR differences persisted across prior-record subgroups and after covariate adjustment (Appendix B). [chouldechova §3.1]
24. To match FPRs while holding PPV fixed, group b's FNR would have to rise to about 0.7; she lists three options (unequal FNR, unequal FPR, or unequal PPV) and suggests the third, possibly via different cutoffs per group, "may be" preferred "at least in some cases". [chouldechova §4]
25. Chouldechova: "fairness itself ... is a social and ethical concept, not a statistical one"; a key limitation is that the observed outcome is rearrest, not reoffense (FBI clearance rates 46% violent, 19.4% property), so group differences in being caught could mislead. [chouldechova §1, §5]
26. She also notes literature that data-driven risk tools tend to be more accurate than professional judgement and argues against abandoning the data-driven approach "on the basis of negative headlines", calling instead for tools demonstrably free of biases that lead to disparate impact. [chouldechova §5]
27. The book proves: if A and Y are dependent, sufficiency and independence cannot both hold (Prop. 2); for binary Y with R informative, independence and separation cannot both hold (Prop. 3); with all events of positive probability, separation and sufficiency cannot both hold (Prop. 4), so optimal scores generally violate separation; for a binary classifier with nonzero FPR, separation and sufficiency cannot both hold (Prop. 5, via PPV_a = TPR·p_a / (TPR·p_a + FPR·(1−p_a))). [fairmlbook-classification §Relationships between criteria]
28. The book traces such incompatibilities back to Darlington (1971), and says ProPublica implicitly adopted equal FPR while Northpointe emphasized calibration by group; Chouldechova and Kleinberg et al. showed variants of the separation–sufficiency trade-off. [fairmlbook-classification chapter notes]
29. Hardt et al.: an equalized-odds predictor derived from a score lives in the intersection of the groups' ROC regions; its best ROC curve is the pointwise minimum of the group curves, so performance is set by the worst group; interior points need randomized thresholds; equal opportunity needs only one deterministic threshold per group. [hardt §4.2]
30. Hardt et al.'s FICO study (301,536 TransUnion TransRisk scores from 2003; default = 90+ days late on any account within 18–24 months; four race groups) assumed a false positive is 82/18 as costly as a false negative; at that setting, as a fraction of maximum profit: race-blind single threshold 99.3%, equal opportunity 92.8%, equalized odds 80.2%, demographic parity 69.8%. [hardt §7]
31. Hardt et al. argue equal opportunity shifts the cost of poor classification from the classified group to the decision maker, who can invest in better classification; equalized odds gives a stronger incentive; post-processing should be applied only when better features and data are no longer an option. [hardt §1, §7, §8]
32. The book's re-analysis of credit data (174,047 samples) reports, without giving numbers, that a single threshold achieved higher profit than separation, which beat independence; under max profit the Asian group's TPR was twice the Black group's; under independence the Black group's FPR was more than three times the Asian group's. [fairmlbook-classification §Case study: Credit scoring]
33. The book's chapter 4: error rate parity is the hardest criterion to connect to a moral notion; errors are morally asymmetric (unjust denial versus leniency); using a more lenient threshold for one group violates the "narrow view" of equality of opportunity, and whether it is justified "is a difficult normative question that lacks a uniform answer"; if large error-rate disparities cannot be mitigated, the use of predictive decision making itself may be problematic. [fairmlbook-relative §Normative underpinnings of error rate parity; §What to do about error rate disparity]
34. The book's chapter 4 summary: the impossibility results are not an artifact of statistics but "simply reveal moral dilemmas"; it maps calibration to a narrow view, error rate parity to a middle view, and demographic parity to a broad view of equality of opportunity. [fairmlbook-relative §Summary, Table 2]
35. Statistical criteria cannot certify fairness, e.g. they are invariant to how many people from each group apply. [fairmlbook-relative §Connecting statistical and moral notions]

## Equations (identical in both languages)

```
\mathrm{FPR}=\frac{p}{1-p}\cdot\frac{1-\mathrm{PPV}}{\mathrm{PPV}}\cdot\left(1-\mathrm{FNR}\right)
(1-p_g)\,\bar s_{g,0}+p_g\,\bar s_{g,1}=p_g
\mathrm{acc}_g=1-\big[p_g\,(1-\mathrm{TPR}_g)+(1-p_g)\,\mathrm{FPR}_g\big]
\Delta=(t_{\max}-t_{\min})\,(\mathrm{FPR}_b-\mathrm{FPR}_w)
```

Symbols: p (p_g) base rate (prevalence) in a group; PPV, FNR, FPR, TPR as usual; s̄_{g,0}, s̄_{g,1} average score of negatives and positives in group g (Kleinberg's x and y; our notation); Δ expected penalty gap among non-recidivists under Chouldechova's MinMax policy.

## Worked example (example.py, seed 1703, numpy only, about 1 s)

Two synthetic groups of 100,000; true chance p ~ Beta(3,7) (a) and Beta(5,5) (b); Y ~ Bernoulli(p); score = p (calibrated by construction). Output quoted:

- Threshold 0.5: a base rate 0.297, PPV 0.572, FNR 0.829, FPR 0.054 (identity 0.054); b base rate 0.502, PPV 0.623, FNR 0.380, FPR 0.378 (identity 0.378).
- If b had a's PPV and FNR, its FPR would have to be 0.129 (a: 0.054).
- Balance: a mean score negatives 0.272, positives 0.363; (1−base)x + base·v = 0.299 vs base 0.297; b 0.455, 0.545; 0.500 vs 0.502 (differences = sampling noise, because calibration holds in expectation).
- Accuracy (equal-size groups): one threshold 0.5: 0.6682 (a TPR 0.171 FPR 0.054; b TPR 0.620 FPR 0.378). Equal opportunity: 0.6495 (TPR 0.378 both; FPR 0.165 / 0.177; thresholds a 0.401, b 0.594). Equalized odds (randomized): 0.6454 (TPR 0.341, FPR 0.152 both; group a keeps its threshold rule with probability 0.921, otherwise a coin accepting with probability 0.152). Demographic parity: 0.6444 (a TPR 0.404 FPR 0.181; b TPR 0.341 FPR 0.152; thresholds 0.391 / 0.609; selection 0.248 / 0.247).
- Accuracy lost vs one threshold: 0.0187, 0.0228, 0.0238.
- Because the score is calibrated, 0.5 is each group's accuracy-maximizing threshold, so "one threshold" is also the unconstrained optimum here. Thresholds are searched on a 0.001 grid, so equalities hold to about three decimals.

Change after the first run (disclose): a print of the demographic-parity selection rates was added after seeing the results, to show they are equal up to the grid; nothing else in the design changed.

## Exercises (with answers)

1. (Understanding) Name the two conditions under which calibration within groups and balance for both classes can all hold. Answer: equal base rates or perfect prediction (Kleinberg Thm 1.1); otherwise any score violates at least one.
2. (Hand calculation, evidence) Use ProPublica's table for Black defendants (990, 805, 532, 1369) to compute prevalence, PPV, FNR, and check Eq. 2.6 gives the reported FPR. Answer: p = 1901/3696 = 0.514; PPV = 1369/2174 = 0.630; FNR = 532/1901 = 0.280; FPR = (0.514/0.486)(0.370/0.630)(0.720) ≈ 0.448, matching 805/1795 = 0.448 (reported 44.85%). White: p = 0.394, PPV 0.591, FNR 0.477, FPR ≈ 0.235 (reported 23.45%).
3. (Boundary) Does the impossibility mean a fair score cannot exist? Answer: no; it means calibration and balance (or PPV and both error rates) cannot all hold when base rates differ and prediction is imperfect; one can satisfy some; which to give up is a value judgement (Kleinberg et al. decline to recommend; the book calls it a moral dilemma). Also equal base rates make it possible.
4. (Hand calculation) Two equal-size groups with base rates 0.3 and 0.5. Classifier has TPR 0.6 and FPR 0.2 in both groups (equalized odds). PPV per group? Answer: a: 0.18/(0.18+0.14) = 0.5625; b: 0.30/(0.30+0.10) = 0.75. Predictive parity fails, as Prop. 5 predicts.
5. (Transfer) A lender must pick between equal opportunity and demographic parity under post-processing; what to weigh? Answer: in Hardt's FICO study equal opportunity kept 92.8% of max profit vs 69.8% for demographic parity; in the toy losses 0.0187 vs 0.0238 accuracy; but criteria encode different views of equality of opportunity (book ch. 4); group thresholds use group membership explicitly (objection noted by the book); and legal constraints exist (not covered). Investing in better data can shrink the cost (Hardt §8).

## Chinese terminology

As in fairness-definitions, plus:

| English | Chinese |
|---|---|
| impossibility result | 不可能性结果 |
| trade-off | 权衡 |
| balance for the positive / negative class | 正类平衡 / 负类平衡 |
| calibration within groups | 组内校准 |
| perfect prediction | 完美预测 |
| prevalence / base rate | 患病率（流行率）/ 基础率 |
| false negative rate | 假阴性率 |
| recidivism prediction instrument | 再犯预测工具 |
| error rate balance | 错误率均衡 |
| disparate impact (Chouldechova's sense) | 差别影响 |
| post-processing, group-specific thresholds | 后处理，分组阈值 |
| randomized threshold | 随机化阈值 |
| value judgement | 价值判断 |
| contingency table | 列联表 |
| concordance | 一致性指数 |

## Pitfalls for the writer

- COMPAS: report only what the read sources state, attributed and dated; do not say COMPAS "is biased" or "is fair"; the question is contested and depends on the criterion.
- ProPublica's counts and Chouldechova's counts coincide in group sizes (our arithmetic); her filtering is described as "the same data pre-processing and filtering as reported in the ProPublica analysis".
- Chouldechova's recommendation (strategy iii) is hedged: "may be", "at least in some cases".
- Hardt's profit numbers are for one data set, one cost ratio, and post-processing of a fixed score.
- No legal conclusions (disparate impact as a legal doctrine is for `algorithmic-discrimination`).
- The toy's ordering (single > EO > EOdds > DP) matches Hardt's FICO ordering but is one synthetic case.
- Kleinberg's balance conditions are about average scores, not thresholded error rates; Chouldechova's are thresholded.

## Checker corrections (independent AI check, 2026-12-04)

- Claim 31: Hardt et al. attribute the incentive effect to their framework as a whole (abstract; §1.1 says it shifts the burden of uncertainty from the protected class to the decision maker; §8 discusses equalized odds), not to equal opportunity specifically. The article now says "their framework shifts the cost of poor classification from disadvantaged groups to the decision maker", cited to §1.1 and §8.
- The draft's explanation that the toy's losses are small "because the groups are equal in size and the score is perfectly calibrated" rested on no printed run and was replaced by a plain statement that the loss sizes belong to this toy.
- Venues confirmed: Kleinberg et al.'s arXiv comment says ITCS 2017; Hardt et al. is listed in the NeurIPS 2016 proceedings index.
