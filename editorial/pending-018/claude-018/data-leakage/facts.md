# data-leakage — fact sheet (batch 018)

## Scope

**This article answers:** what data leakage is (information used in training or evaluation that would not be available, or would not be legitimate, at prediction time), why it makes offline scores too optimistic, and its main forms: target leakage (features that are consequences or proxies of the outcome), train–test contamination, preprocessing and feature selection fitted on all rows (including outside or inside cross-validation folds), duplicates and near-duplicates across splits, group (non-independence) leakage, and temporal leakage. It covers Kaufman et al.'s formulation (legitimacy, no-time-machine rule, leakage in features vs in training examples, learn–predict separation, detection, why fixing is hard) and Kapoor and Narayanan's eight-type taxonomy (L1.1–L1.4, L2, L3.1–L3.3) with their survey and civil-war case study, plus scikit-learn's practical rules (split first, never fit on test data, use pipelines).

**Neighbouring topics (catalogue IDs):**
- Published, link: `train-test-splits` (roles of the three sets, group holdout basics, training-fitted standardization; do not repeat its machine-ID toy), `model-evaluation`, `overfitting`, `data-deduplication` (how to find duplicates; here only their effect on evaluation), `feature-stores` (point-in-time joins), `data-versioning`, `catboost` (ordered target statistics), `stacking` (out-of-fold predictions), `concept-drift`, `sampling-bias`.
- Not published, inline code only: `cross-validation` (written in parallel; the CV procedure itself belongs there — here only leakage inside folds), `benchmark-contamination` (test data inside pretraining corpora of large models), `reproducibility`, `dataset-documentation`, `model-cards`.

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `kaufman-leakage-kdd-2011-scoped-018` (new) | S. Kaufman, S. Rosset, C. Perlich, "Leakage in Data Mining: Formulation, Detection, and Avoidance", KDD '11 (San Diego, 21–24 Aug 2011), pp. 556–563, DOI 10.1145/2020408.2020496. Copy read: 8-page PDF hosted on a UMass Boston course page, pdftotext. Read the whole paper pp. 556–563: abstract, §1, §2 (literature and competition cases: KDD-Cup 2007, 2008, INFORMS 2008/2010, IJCNN 2011, Kohavi's session length and jewelry examples, IBM "Websphere"), §3.1–3.4 (legitimacy, leaking features, no-time-machine requirement, leakage in training examples, design-decision leakage), §4.1–4.2 (legitimacy tags, learn–predict separation, external leakage), §5 detection (EDA, surprising model behaviour or performance, early field testing), §6 (not) fixing leakage, §7 conclusion. The mathematical symbols in Eqs. (1)–(9) were lost in text extraction; only the prose around them was read. NOT read: the extended TKDD 2012 article (Kaufman, Rosset, Perlich, Stitelman, ACM TKDD 6(4), DOI 10.1145/2382577.2382579) — the ACM page returned a bot check/403 and OpenAlex lists no open copy. The article must cite the KDD 2011 paper, not the TKDD version. |
| `kapoor-narayanan-leakage-2023-scoped-018` (new) | S. Kapoor, A. Narayanan, "Leakage and the reproducibility crisis in machine-learning-based science", Patterns 4(9):100804 (published 4 Aug 2023, issue 8 Sep 2023), DOI 10.1016/j.patter.2023.100804, CC BY. Copy read: the publisher PDF from NSF PAR (par.nsf.gov/servlets/purl/10513990), pdftotext. Read pp. 1–9: highlights, bigger picture, summary, introduction, results (survey: 22 papers, 17 fields, 294 papers; why leakage mitigations from competitions and engineering do not transfer; taxonomy L1–L3 with subtypes; other issues; model info sheets with 21 questions and their limitations; civil war case study: 124 → 12 papers, errors in 4, Fig. 3 table text; no significance testing in 9 of 12), discussion D1–D5/R1–R5, conclusions. NOT read: the Fig. 1 matrix (image), supplemental experimental procedures S1–S4 (including the model info sheet template itself), references beyond spot checks. Also opened arXiv v1 (2022) only to note that it gave 329 papers; the article uses the Patterns numbers. |
| `sklearn-common-pitfalls-1-7` (reuse, unchanged row) | scikit-learn 1.7 "Common pitfalls and recommended practices" (page renders 1.7.2), fetched 2026-12-04 and read §11.1 inconsistent preprocessing, §11.2 data leakage, §11.2.1 how to avoid it, §11.2.2 leakage during preprocessing (10,000 random features, SelectKBest k=25, wrong 0.76 vs right 0.5, pipeline, cross_val_score 0.43 ± 0.05); §11.3 randomness read only to its first subsections. |

Notes consulted for orientation only: none from the user's Obsidian vault.

Not read (not cited): Nisbet et al. handbook, Pyle's books, Kohavi et al. KDD-Cup 2000 report (all known only through Kaufman's summary — attribute any example from them to "as summarised by Kaufman et al."); scikit-learn cross-validation guide (owned by `cross-validation`); Roberts et al. on block cross-validation; any work on LLM benchmark contamination.

## Key claims

1. Kaufman et al. describe leakage as introducing information about the target that should not be legitimately available to mine from; the trivial case is using the target itself as an input ("it rains on rainy days"). [kaufman §1]
2. Leakage is usually unintentional, introduced by data collection, aggregation and preparation, and is often subtle and indirect. [kaufman §1]
3. At the very least leakage overestimates performance; it can also lead to a model that a leakage-free model would beat in deployment. [kaufman §1]
4. Kaufman et al. cite Nisbet et al. calling leakage "one of the top ten data mining mistakes" and Pyle calling it anachronism, with "too good to be true" performance as a giveaway. [kaufman §1–2]
5. Classic leaking features (as summarised by Kaufman et al.): an account number assigned only after an account is opened; a session-length field written at the end of a web session (fix: page number so far); the free-shipping and jewelry examples in which removing one leak made "no purchase in any department" predictive; a patient ID that encoded the data source in KDD-Cup 2008. [kaufman §2]
6. In the INFORMS 2010 challenge about 30 groups exceeded 0.9 AUC and the best exceeded 0.99, driven by data from the future and outside stock data; organizers concluded all models were probably tainted. [kaufman §2]
7. Legitimacy depends on the problem; Kaufman et al.'s core rule for prediction is the no-time-machine requirement: a legitimate feature carries only information observable before (or sometimes no later than) the time of the target. [kaufman §3.1–3.2]
8. A stricter version requires features to be observable a sufficient gap before the target, which turns "heavy spender" into "migrator" prediction. [kaufman §3.2]
9. Leakage can also sit in training examples, not features: when targets are not independent (e.g., non-stationarity), training examples from the evaluation period leak (KDD-Cup 2007). Under i.i.d. sampling the two conditions coincide. [kaufman §3.3]
10. Leakage can enter through design decisions — feature design, algorithm choice, hyperparameters — informed by illegitimate knowledge; it may be undetectable even by an evaluator who looks for it. [kaufman §3.4]
11. Avoidance: tag every observation with legitimacy information (for the time case, timestamps) and enforce a learn–predict separation (a time cut). Databases that overwrite records without timestamps are a main source of leakage. [kaufman §4.1]
12. Detection relies on EDA (surprising predictors), surprising behaviour of the fitted model, performance far above expectations, and early in-the-field testing; all need domain knowledge. [kaufman §5]
13. Fixing leakage without the tagged raw data is very hard; removing obvious leaks may make hidden ones worse, and modelling with residual leakage may be preferable to futile removal. [kaufman §6]
14. Kapoor and Narayanan define leakage as a spurious relationship between features and target arising from data collection, sampling or pre-processing, which inflates performance estimates because it is absent from the distribution of interest. [kapoor p. 2]
15. Their survey found 22 papers in 17 fields documenting errors that affect 294 papers; leakage appears in every case; it is a lower bound, not a systematic meta-review. [kapoor pp. 2–3]
16. Taxonomy L1, no clean train–test separation: L1.1 no test set; L1.2 pre-processing on train and test (imputation, over/undersampling before the split); L1.3 feature selection on train and test; L1.4 duplicates. [kapoor p. 4]
17. L2, illegitimate features, e.g. a proxy of the outcome such as antihypertensive drug use for predicting hypertension; legitimacy needs domain knowledge, so no subtypes. [kapoor p. 5]
18. L3, test set not drawn from the distribution of scientific interest: L3.1 temporal leakage (test data earlier than training data); L3.2 non-independence between training and test samples, e.g. the same patients in both, unless the claim concerns the same dependence structure; L3.3 sampling bias (spatial bias, excluded borderline cases). [kapoor p. 5]
19. Model info sheets ask 21 questions supporting three arguments: clean separation, each feature legitimate, test set from the distribution of interest; they cannot be verified without computational reproducibility. [kapoor pp. 5–7]
20. Civil-war case: of 124 papers, 12 shared code and data and used a train–test split; errors were found in 4, exactly those claiming complex models beat logistic regression; corrected, complex models were not substantively better (one AUC gap fell from 0.14 to 0.01). Errors included imputing train and test together (95% of out-of-sample data missing in one case) and proxy variables for the outcome. [kapoor pp. 7–8, Fig. 3]
21. Leakage mitigations from competitions (third party holds the test set) and engineering (limited deployment) often do not transfer to ML-based science, where the researcher holds all data. [kapoor p. 3]
22. scikit-learn: leakage is using information at model-building time that would not be available at prediction time; it gives overly optimistic estimates, e.g. from cross-validation. [sklearn §11.2]
23. scikit-learn rules: split first, before any preprocessing; never call fit or fit_transform on test data; transform both; pipelines apply the right method to the right subset, including in cross-validation and tuning. The risk applies to almost all transformers (StandardScaler, SimpleImputer, PCA). [sklearn §11.2.1–11.2.2]
24. scikit-learn's own demo: random labels and 10,000 random features; selecting 25 features on all data gives accuracy 0.76, selecting on training data gives 0.5. [sklearn §11.2.2]

## Equations

No-time-machine rule (our notation, paraphrasing Kaufman §3.2):
$$\mathcal{L}(y)\subseteq\lbrace x_j : t_{\mathrm{obs}}(x_j)\le t_{\mathrm{pred}}(y)\rbrace$$
$\mathcal{L}(y)$: legitimate features for target $y$; $t_{\mathrm{obs}}$: time the feature value becomes observable; $t_{\mathrm{pred}}$: time the prediction must be made.

Optimism from leakage (our notation):
$$\Delta=\widehat{A}_{\mathrm{offline}}-A_{\mathrm{deploy}}$$
Offline estimated accuracy minus accuracy when only legitimate information exists. Example: 0.906 − 0.561 = 0.345.

## Worked example (example.py; synthetic, seed 2012, < 1 s)

1. Pure-noise labels, 200 rows, 5000 noise features, keep top 25 by |correlation|, nearest-centroid classifier, 20 repeats: select on all rows then split 0.833 (min 0.760, max 0.920); split then select on training rows 0.514 (0.420–0.640); select once then 5-fold CV 0.840 (0.810–0.880); select inside each training fold 0.509 (0.410–0.620). Chance is 0.5.
2. Target leak, 4000 rows (3000 train / 1000 test), 3 real features, a "treated" flag equal to the outcome in 90% of rows, recorded after diagnosis: with leak offline 0.906; with leak at prediction time (flag 0) 0.561; without leak 0.728; test share of outcome 1: 0.503.
3. 1000 rows plus 600 near-duplicate copies (noise sd 0.01), noisy labels, 1-NN, random 1280/320 split: 179 of 320 test rows have a copy in training; overall 0.806; with copy 1.000; without copy 0.560; split by original row (copies together) 0.566.
4. 300 patients × 5 records, label fixed per patient, 1-NN: random record split 0.963; split by patient 0.560.
5. Random-walk level over 1000 steps, 5-NN regression on (time, x): random split MAE 0.453; train on first 800, test on last 200 MAE 1.446; baseline (repeat last training value) 1.350.

## Exercises (worked)

1. Understanding: why does feature selection on all rows leak even though the classifier never trains on test rows? — The selector used test labels to choose features; with 5000 noise features some correlate with labels by chance in the full sample, including the test rows, so the chosen features "fit" the test labels. Example: 0.833 vs 0.514.
2. Hand calculation: 179 test rows with copies are all right (1.000); 141 others score 0.560 (79 correct). Overall (179 + 79)/320 = 258/320 = 0.806. Grouped split 0.566. Optimism ≈ 0.24.
3. Boundary: a hospital wants predictions for future visits of patients already in the system. Is a record-level split leakage? — Kapoor L3.2: non-independence is leakage unless the claim concerns the same dependence structure; then a split that keeps earlier visits in training and later visits in testing per patient matches deployment; it must still respect time. Conversely a time split does not fix a feature computed with future values.
4. Transfer: design an evaluation for 30-day readmission prediction at discharge. — Fix prediction time (discharge); keep only features recorded before it (no post-discharge codes, no billing finalised later); split by patient and by time (train on earlier admissions, test on later); fit imputation, scaling, feature selection and target encoding inside training folds (pipeline); deduplicate repeated records; compare with a simple baseline; treat surprising accuracy as a leak alarm.
5. Evidence judgement: a paper reports AUC 0.99 on stock direction. — Kaufman's INFORMS 2010 case; performance contradicting market efficiency is a giveaway; check timestamps and external data.

## Chinese terminology

data leakage 数据泄漏; target leakage 目标泄漏; leaking feature 泄漏特征; train–test contamination 训练集与测试集污染; legitimacy 合法性; legitimate feature 合法特征; no-time-machine requirement “无时间机器”要求; learn–predict separation 学习—预测分离; legitimacy tag 合法性标签; timestamp 时间戳; preprocessing 预处理; feature selection 特征选择; imputation 插补; oversampling 过采样; pipeline 流水线; cross-validation 交叉验证; fold 折; duplicate / near-duplicate 重复 / 近重复; group leakage 分组泄漏; non-independence 非独立; temporal leakage 时间泄漏; sampling bias 抽样偏差; proxy variable 代理变量; exploratory data analysis 探索性数据分析; model info sheet 模型信息表; nearest centroid 最近质心; nearest neighbour 最近邻; mean absolute error 平均绝对误差; random walk 随机游走; reproducibility 可复现性.

## Pitfalls for the writer

- Cite Kaufman as KDD 2011 (three authors). Do not claim the TKDD 2012 text or Stitelman's contribution was read; mention the journal version only as existing.
- Examples from Nisbet, Pyle, Kohavi and Rosset are known only through Kaufman's summary.
- Kapoor's 294/17/22 numbers are a lower bound from prior reviews, not a prevalence estimate.
- Kapoor's L3 includes sampling bias, which prior work did not call leakage; say it is their framing.
- Kapoor: non-independence is leakage only relative to the claim; keep that hedge.
- Do not explain CV mechanics (owned by `cross-validation`).
- The toy numbers are synthetic; 1-NN and nearest centroid are deliberately simple.
- scikit-learn's demo numbers (0.76, 0.5) come from its page, not from our code.
