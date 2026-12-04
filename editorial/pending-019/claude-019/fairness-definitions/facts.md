# fairness-definitions — fact sheet (batch 019)

## Scope

**This article answers:** what the main formal fairness criteria for a classifier or risk score say, in plain words and in symbols: independence (demographic or statistical parity), separation (equalized odds, and its relaxation equal opportunity), sufficiency (calibration within groups, and predictive parity at a threshold), individual fairness (similar people treated similarly), and counterfactual fairness in outline. It also covers why "ignoring the protected attribute" does not work, how the criteria are checked from data, and what each criterion leaves out. A synthetic two-group example checks every criterion on one score.

**Neighbouring topics (catalogue IDs):**
- Published, link: `confusion-matrix`, `precision-recall`, `roc-auc`, `calibration-metrics` (the building blocks: TPR, FPR, PPV, calibration), `slice-evaluation` (per-group metrics), `credit-modeling` (Kozodoi et al.'s three criteria in credit), `learning-analytics` (Kizilcec & Lee's three criteria in education), `public-sector-ai` (calibration and FPR by race in the Allegheny tool), `human-ai-teaming` (fairness does not compose), `counterfactuals`, `structural-causal-models`, `causal-inference`, `sampling-bias`, `logistic-regression`.
- Batch-019 siblings, inline code only: `fairness-tradeoffs` (why the criteria conflict: impossibility results, COMPAS, accuracy costs — this article states conflicts only briefly and points there), `dataset-bias`, `representation-harms`, `algorithmic-discrimination` (legal concepts such as disparate impact: not here), `responsible-ai`, `ai-risk-management`.

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `barocas-fairmlbook-classification-scoped-019` (new) | Barocas, Hardt & Narayanan, *Fairness and Machine Learning: Limitations and Opportunities* (MIT Press 2023; free online, CC BY-NC-ND 4.0), chapter 3 "Classification", chapter PDF from fairmlbook.org (35 pp., PDF created 13 Dec 2023), pdftotext. Read the whole chapter text: modeling populations, formalizing classification, optimal classification, risk scores, ROC curves, supervised learning, groups in the population, no fairness through unawareness, statistical non-discrimination criteria (Table 3), independence and its limitations, separation (why equalize error rates, visualizing separation, conditional acceptance rates), sufficiency (calibration and sufficiency, Fact 2, Proposition 1, calibration by group from unconstrained learning, Fig. 9), how to satisfy a criterion, relationships between criteria (Props 2–5), credit scoring case study, inherent limitations of observational criteria, chapter notes (bibliographic history). Figures only via captions; reference list spot-checked. |
| `barocas-fairmlbook-relative-scoped-019` (new) | Same book, chapter 4 "Relative notions of fairness", chapter PDF (31 pp., created 13 Dec 2023), pdftotext. Read: section headings throughout, and in full "Connecting statistical and moral notions of fairness" (demographic parity, calibration, the similarity criterion, randomization/thresholding/fairness incl. Fig. 1 caption, normative underpinnings of error rate parity, error rate parity and the middle view, what to do about error rate disparity incl. Figs. 2–4 captions, alternatives for the middle view) and the Summary with Table 2. Not read in full: the earlier sections on systematic relative disadvantage, intentionality and the three views of equality of opportunity (only headings and Table 1 lines seen). |
| `hardt-equal-opportunity-2016-scoped-019` (new) | Hardt, Price & Srebro, "Equality of Opportunity in Supervised Learning", arXiv:1610.02413v1 (7 Oct 2016; title page dated 11 Oct 2016; 22 pp.); NeurIPS 2016 per the book's reference list (not checked against the proceedings). pdftotext; read the whole paper: abstract, §1 (incl. demographic parity critique, fairness through unawareness), §2 (Defs 2.1–2.3), §3 related work, §4 (derived predictors, Lemmas 4.2–4.3, Prop 4.4, §4.2 scores and ROC curves, randomized thresholds), §5 Bayes optimality and near optimality (Thm 5.6), §6 oblivious identifiability (two scenarios, Defs 6.2–6.4), §7 FICO case study, §8 conclusions. Figures via captions. |
| `dwork-fairness-awareness-2012-scoped-019` (new) | Dwork, Hardt, Pitassi, Reingold & Zemel, "Fairness Through Awareness", arXiv:1104.3913v2 (29 Nov 2011; 24 pp.); published at ITCS 2012 pp. 214–226 per the reference lists of the Hardt and Kleinberg papers. pdftotext. Read: abstract, §1 (incl. §1.1 key elements, §1.2 the metric, §1.3 related work), §2 opening and §2.1 (Def 2.1 Lipschitz mapping, fairness LP, D_tv and D_inf, post-processing), §2.2 ad network example opening, §3 opening, §3.1 (three examples), §3.2 opening (Def 3.2, Lemma 3.1), §6 opening and §6.1–6.2 opening. Not read: §2.3, the proofs in §3.2, §4 fair affirmative action, §5, §6.3, appendices. |
| `kusner-counterfactual-2017-scoped-019` (new) | Kusner, Loftus, Russell & Silva, "Counterfactual Fairness", arXiv:1703.06856v3 (8 Mar 2018; NIPS 2017 per the first page; 18 pp. incl. supplement). pdftotext. Read: abstract, §1, §2 (Defs 1–4, causal models and counterfactuals: abduction, action, prediction), §3 (Def 5, §3.1 red car and high-crime scenarios, §3.2 Lemma 1, ancestral closure, historical bias, incompatibility discussion), §4 (algorithm, §4.2 three levels, §4.3), §5 law school illustration incl. Table 1, §6 conclusion. Not read: supplementary material. |

## Key claims

1. Statistical non-discrimination criteria are properties of the joint distribution of the sensitive attribute A, the target Y, and the classifier Ŷ or score R; so whether one holds can be decided from that joint distribution alone. [fairmlbook-classification §Statistical non-discrimination criteria]
2. The book simplifies dozens of proposed criteria into three families that equalize, across groups, either the acceptance rate, the error rates, or the outcome frequency given a score value; written for scores they are independence R⊥A, separation R⊥A|Y and sufficiency Y⊥A|R (Table 3). [fairmlbook-classification §Statistical non-discrimination criteria]
3. For a binary classifier, independence means equal acceptance rates in all groups and is also called demographic parity, statistical parity, group fairness or disparate impact; relaxations allow a difference up to ε or a ratio of at least 1−ε, and some have argued that ε = 0.2 relates to the "80 percent rule" in disparate impact discussions. [fairmlbook-classification §Independence] (Hardt §3 attributes the ratio formalization to Feldman et al.)
4. A score that satisfies independence keeps it under any single threshold, but group-specific thresholds may not preserve it. [fairmlbook-classification §Independence]
5. Independence can be satisfied in harmful ways: a company could hire diligently selected applicants in one group and carelessly selected ones in the other at the same rate, creating a poor track record for the second group; the book also notes independence is popular partly because it is technically convenient. [fairmlbook-classification §Limitations of independence]
6. Dwork et al. gave three examples where statistical parity holds but the outcome is unfair to individuals: reduced utility (selecting the wrong subset), a self-fulfilling prophecy (choosing unqualified members to justify future discrimination), and subset targeting. [dwork §3.1]
7. Hardt et al. argue demographic parity is flawed on two counts: it permits accepting qualified applicants in one group and unqualified ones in the other as long as rates match, and when the target is correlated with A it rules out the perfect predictor Ŷ = Y. [hardt §1]
8. "Fairness through unawareness" (dropping A) is ineffective because other features can redundantly encode A; the book adds that several weakly predictive features can together predict group membership with high accuracy, and that removing A can even be harmful (e.g. some medication depends legitimately on race). [hardt §1; fairmlbook-classification §No fairness through unawareness; kusner Def 1]
9. Equalized odds (Hardt Def 2.1): Ŷ and A are independent conditional on Y; for binary variables, equal true positive rates and equal false positive rates across groups; Ŷ = Y always satisfies it. [hardt §2]
10. Equal opportunity (Hardt Def 2.2) relaxes this to equal true positive rates for the "advantaged" outcome Y = 1 only (e.g. people who would repay get loans at equal rates). [hardt §2.1]
11. A score satisfies equalized odds if R⊥A|Y, and then every threshold of it does; otherwise group-specific, possibly randomized thresholds can produce an equalized-odds classifier, while equal opportunity needs no randomization. [hardt §2.2, §4.2]
12. Separation is equivalent to error rate parity; when the positive class is the undesirable outcome (e.g. default), the meaning of false positives and false negatives inverts, a frequent source of confusion. [fairmlbook-classification §Separation]
13. The book records critiques of separation: an optimal predictor need not have equal error rates when base rates differ; the target variable may itself reflect inequality. Its response: separation asks who bears the cost of misclassification and can create incentives to improve data and models. [fairmlbook-classification §Why equalize error rates?]
14. Sufficiency (Y⊥A|R): for binary Y, P(Y=1|R=r,A=a) is the same for all groups at every score value; for a binary predictor it is parity of positive and negative predictive values. [fairmlbook-classification §Sufficiency]
15. A score is calibrated if P(Y=1|R=r) = r, and calibrated by group if this holds within every group; calibration by group implies sufficiency (Fact 2), and a sufficient score can be relabelled to be calibrated by group (Prop. 1). Calibration describes the set of people with a score, not an individual's outcome. [fairmlbook-classification §Calibration and sufficiency]
16. The Bayes optimal score E[Y|X=x] is calibrated for any group (Fact 3); in the book's demonstration a random forest trained on ACS income data (California, Texas, Florida) was close to calibrated for three racial groups and for two sexes; so sufficiency often comes roughly "for free" and imposing it may not change practice much. Group calibration generally fails if group membership cannot be detected. [fairmlbook-classification §Calibration by group as a consequence of unconstrained learning]
17. Chapter 4 calls calibration a sanity check: a model that always outputs the population mean is perfectly calibrated, as is one accurate for one group and predicting the mean for another. [fairmlbook-relative §Calibration]
18. Predictive parity is the threshold version of sufficiency: equal positive predictive value P(Y=1|Ŷ=1) across groups; calibrated scores can fail it at a threshold because score distributions differ by group. (Chouldechova's Definition 2; see `fairness-tradeoffs`.) The book notes that thresholding a calibrated multi-valued score can give different positive predictive values per group, and that calibration is typically lost when a multi-valued score is made binary. [fairmlbook-classification §Comparison of different criteria]
19. Three ways to impose a criterion: pre-processing the features, constraints during training, and post-processing a trained score (e.g. group thresholds); post-processing works on any black box, and for a Bayes optimal score post-processing to separation is optimal among separated classifiers, but it uses group membership explicitly, which draws objection. [fairmlbook-classification §How to satisfy a non-discrimination criterion; hardt §5]
20. Hardt et al. call their criteria "oblivious" (depending only on the joint distribution of Ŷ or R, A, Y) and show two scenarios with different intuitive fairness readings that no oblivious test can tell apart. [hardt §2.3, §6]
21. Hardt et al. write that satisfying their notion should not be taken as proof of fairness, nor a violation as proof of unfairness; it is a way to discover concerns needing domain-specific investigation; reliable target variables are required. [hardt §8]
22. The book: observational criteria hide the mechanisms that created a disparity (a decision maker's spite versus inequality in society). [fairmlbook-classification §Inherent limitations of observational criteria]
23. Individual fairness (Dwork et al.): a task-specific similarity metric d between individuals and a randomized classifier M mapping individuals to distributions over outcomes must satisfy the Lipschitz condition D(Mx, My) ≤ d(x, y), with D the total variation distance or a relative ℓ∞ distance. [dwork §1.1, Def 2.1]
24. Dwork et al. pose fair classification as minimizing the vendor's expected loss subject to the Lipschitz constraint, solvable by a linear program; a constant mapping is always Lipschitz, and post-processing preserves the property. [dwork §2, §2.1]
25. Dwork et al. assume the metric is public and open to discussion, perhaps imposed by a regulator or proposed by a civil rights organization, and call justifying the metric one of the most challenging aspects. [dwork §1, §1.2, §6.1]
26. The Lipschitz condition implies statistical parity between two groups if and only if the Earthmover distance between them is small. [dwork §1.1, §3.2]
27. With a hard threshold, two very similar candidates can fall on opposite sides; the book notes that only randomized classifiers can satisfy the similarity criterion. [fairmlbook-relative §Randomization, thresholding, and fairness, Fig. 1 caption]
28. Counterfactual fairness (Kusner Def 5): given a causal model (U, V, F), a predictor is counterfactually fair if, for any context X = x, A = a, the distribution of the prediction is the same when A is set to a and to any other value a′ (counterfactuals computed by abduction, action, prediction). It is an individual-level definition. [kusner §2.2, §3]
29. Lemma 1: a predictor that is a function only of non-descendants of A in the causal graph is counterfactually fair; the paper gives three levels of increasingly strong assumptions (observable non-descendants; latent variables; a fully deterministic additive-error model whose residuals feed the predictor). [kusner §3.2, §4.2]
30. In the "red car" scenario, regressing Y on X alone satisfies fairness through unawareness but is not counterfactually fair, so omitting A may introduce unfairness; in a linear model regressing on A and X is equivalent to regressing on U. [kusner §3.1]
31. Kusner et al. stress that causal models need strong assumptions and that counterfactual assumptions are generally unfalsifiable, so models should be treated as provisional. [kusner §4.2]
32. On the law school data (21,790 students, 163 schools), test RMSE was 0.873 (Full, uses race and sex), 0.894 (Unaware), 0.929 (Fair K, Level 2) and 0.918 (Fair Add, Level 3). [kusner §5, Table 1]
33. Similar criteria were known in the 1960s–70s in educational testing and psychometrics (Cleary; Darlington; Thorndike; Einhorn and Bass), and were rediscovered in machine learning. [fairmlbook-classification chapter notes]
34. Chapter 4 concludes that none of the statistical criteria are strongly anchored in normative foundations, while rejecting the opposite view that they have no normative content. [fairmlbook-relative §Connecting statistical and moral notions; Summary]

## Equations (identical in both languages)

```
P(\hat Y=1\mid A=a)=P(\hat Y=1\mid A=b)
P(\hat Y=1\mid Y=y,\,A=a)=P(\hat Y=1\mid Y=y,\,A=b),\qquad y\in\{0,1\}
P(Y=1\mid R=r,\,A=a)=r\qquad\text{for every score value } r \text{ and group } a
D\big(M(x),M(x')\big)\le d(x,x')
P\big(\hat Y_{A\leftarrow a}(U)=y\mid X=x,A=a\big)=P\big(\hat Y_{A\leftarrow a'}(U)=y\mid X=x,A=a\big)
```

Symbols: A group (sensitive attribute); Y true outcome; Ŷ decision; R score; M randomized classifier; D distance between outcome distributions; d task-specific distance between people; U background (latent) variables.

## Worked example (example.py, seed 2016, numpy only, < 1 s)

Two synthetic groups of 50,000. Each person's true chance p ~ Beta(2,4) in group a and Beta(3,3) in group b; outcome Y ~ Bernoulli(p); score = p (calibrated by group by construction). Output quoted:

- base rates 0.337 (a), 0.501 (b).
- One threshold 0.5: a selection 0.189, TPR 0.347, FPR 0.109, PPV 0.619; b selection 0.500, TPR 0.654, FPR 0.345, PPV 0.656; gaps selection 0.311, TPR 0.307, FPR 0.236, PPV 0.037.
- Calibration bins (0.2 wide): 0.125/0.143, 0.300/0.317, 0.490/0.497, 0.680/0.690, 0.873/0.865 (n in bins printed). Small gaps arise because the score mix inside a wide bin differs by group.
- Demographic-parity thresholds (a 0.5, b 0.680): both select 0.189; b TPR 0.293, FPR 0.084, PPV 0.778; gaps TPR 0.054, FPR 0.024, PPV 0.159.
- Individual fairness: 1876 people in group b within 0.01 of the threshold (1,758,750 pairs), metric d = 5 × score gap: hard threshold violates D_tv ≤ d for share 0.500 of pairs; randomized rule accept with probability clip((s−0.4)/0.2): share 0.000, largest D_tv/d 1.000.
- Counterfactual: assumed model U ~ N(0,1), X = U + 1.0·A, Y depends on U only; estimated shift 1.010; "unaware" rule X > 0.5 + shift/2: share of decisions that flip when A is flipped 0.345, accuracy 0.807; residual rule (X − shift·A > 0.5): flips 0.000, accuracy 0.867; selection rates by A: unaware 0.155 vs 0.502, residual 0.306 vs 0.303.

Design change after first run (disclose): the individual-fairness check first compared only neighbouring pairs in sorted order, which found just one violating pair and said little; it was changed to all pairs within 0.01 of the threshold.

## Exercises (with answers)

1. (Understanding) A score is calibrated within each group. Does it satisfy demographic parity? Answer: Not in general. Calibration is sufficiency; if base rates differ, the book's Prop. 2 says sufficiency and independence cannot both hold. In the toy, selection rates are 0.189 and 0.500.
2. (Hand calculation) Group a: 1000 people, 300 positives; classifier accepts 200, of whom 150 positive. Group b: 1000 people, 500 positives; accepts 400, 300 positive. Selection rate, TPR, FPR, PPV per group; which criteria hold? Answer: a: sel 0.20, TPR 150/300 = 0.50, FPR 50/700 ≈ 0.071, PPV 0.75. b: sel 0.40, TPR 300/500 = 0.60, FPR 100/500 = 0.20, PPV 0.75. Predictive parity holds; demographic parity, equal opportunity and equalized odds fail.
3. (Boundary) A lender drops the race column and claims fairness. Answer: fairness through unawareness; other features can encode race (redundant encodings), so outcomes can still differ; Kusner's red car shows dropping A can even make a counterfactually fair regression unfair. Toy: unaware rule flips 0.345 of decisions when A is flipped.
4. (Boundary) Why can't a hard threshold be individually fair under a metric that calls two applicants with scores 0.499 and 0.501 nearly identical? Answer: their outcome distributions differ by D_tv = 1 while d is tiny; only randomized (or graded) decisions can satisfy the Lipschitz condition; toy share 0.500 vs 0.000.
5. (Transfer / method choice) A hospital screening tool where missing a sick patient is the costly error, vs a lender. Which criterion to report? Answer: there is no neutral choice; report all group rates; for screening, equal TPR (equal opportunity for the sick) is a natural focus; check calibration by group so a score means the same thing; the choice is a value judgement and conflicts with others when base rates differ (see `fairness-tradeoffs`).

## Chinese terminology

| English | Chinese |
|---|---|
| fairness criterion | 公平性标准 |
| sensitive / protected attribute | 敏感属性 / 受保护属性 |
| group fairness | 群体公平 |
| independence | 独立性 |
| demographic parity / statistical parity | 人口统计均等 / 统计均等 |
| selection (acceptance) rate | 选中率（接受率） |
| separation | 分离性 |
| equalized odds | 均等化几率 |
| equal opportunity | 机会均等 |
| error rate parity | 错误率均等 |
| sufficiency | 充分性 |
| calibration within groups / by group | 组内校准 / 按组校准 |
| predictive parity | 预测均等 |
| positive predictive value (PPV) | 阳性预测值（PPV） |
| true / false positive rate | 真阳性率 / 假阳性率 |
| base rate | 基础率 |
| individual fairness | 个体公平 |
| similarity metric | 相似度度量 |
| Lipschitz condition | 利普希茨条件 |
| total variation distance | 总变差距离 |
| counterfactual fairness | 反事实公平 |
| fairness through unawareness | 无意识公平（忽略敏感属性） |
| redundant encoding | 冗余编码 |
| post-processing | 后处理 |
| oblivious criterion / observational criterion | 不看内部的标准 / 观测性标准 |
| background (latent) variable | 背景（潜在）变量 |
| abduction, action, prediction | 溯因、干预、预测 |

## Pitfalls for the writer

- Do not say any criterion "is" fairness; each is one formalization; the sources call them tools to surface problems (Hardt §8; book ch. 3, ch. 4).
- "80 percent rule": only "some have argued" it relates; no legal conclusions.
- Hardt et al. say equal opportunity typically allows higher utility than equalized odds "as we shall see"; do not generalize the FICO numbers (they belong in `fairness-tradeoffs`).
- Calibration by group was shown in the book's ACS demonstration, not proven in general here; the book says it holds under certain technical conditions (ref. Liu et al.), and fails if group membership cannot be detected.
- Kusner's three levels and Lemma 1 rest on a causal model that is an assumption.
- The toy's calibration bins differ slightly (wide bins); the score is calibrated by construction up to sampling noise.
- Dwork et al. was posted in 2011 (v2 Nov 2011) and published at ITCS 2012.

## Checker corrections (independent AI check, 2026-12-04)

- The book's "does no good" remark (Why equalize error rates?) is about satisfying separation with respect to an inadequate target variable; the book adds that the concern applies to supervised learning at large. The article now attributes it that way instead of to "a criterion" in general.
- Venues confirmed: Hardt et al. appears in the NeurIPS 2016 proceedings index; Dwork et al. is ITCS 2012, pp. 214–226 per the Crossref record (DOI 10.1145/2090236.2090255); Kusner et al. appears in the NIPS 2017 proceedings index.
