# cross-validation — fact sheet (batch 018)

## Scope

**This article answers:** what cross-validation (CV) estimates and how: k-fold, leave-one-out (LOO), repeated k-fold, stratified folds, grouped splits and time-series (forward-chaining) splits; what the CV estimate's bias and variance are, why fold scores are correlated and why the naive standard error is too small (Bengio & Grandvalet); why choosing hyperparameters by the same CV scores makes the winning score optimistic, and how nested CV gives an honest estimate of the whole tuning procedure (Varma & Simon; Cawley & Talbot). A synthetic script shows k-fold vs LOO on repeated regression datasets, plain vs stratified folds, tuned-CV vs nested-CV on pure noise, row-wise vs grouped CV with group leakage, and shuffled CV vs forward chaining on a random walk.

**Neighbouring topics (catalogue IDs):**
- Published, link: `train-test-splits` (roles of the three sets; group holdout with machine IDs; do not repeat its machine example), `overfitting` (selection optimism with exact noise arithmetic; do not re-derive its inequality), `hyperparameter-search` (grid and random search), `model-evaluation`, `bias-variance`, `bootstrap`, `stacking` (out-of-fold predictions), `learning-curves`.
- Unpublished, inline code only: `data-leakage` (later batch-018 topic: leakage through preprocessing and features belongs there), `time-series-forecasting`.

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `varma-simon-cv-bias-2006-scoped-018` (new) | Sudhir Varma, Richard Simon, "Bias in error estimation when using cross-validation for model selection", BMC Bioinformatics 7:91 (published 23 Feb 2006), open access (CC BY 2.0), doi 10.1186/1471-2105-7-91. 8-page PDF read in full as pdftotext: abstract, Background, Shrunken centroids and SVM methods, Results (implementation: 40 samples, 20 per class, 6000 features, null and non-null data; nested CV), Table 1 (cell layout garbled in extraction; only values repeated in text are used), Figs 1–4 captions, Discussion (inherent bias vs parameter selection bias; Eq. 8), Conclusion. |
| `selection-bias-2010` (reuse, unchanged row) | Gavin C. Cawley, Nicola L. C. Talbot, "On Over-fitting in Model Selection and Subsequent Selection Bias in Performance Evaluation", JMLR 11 (2010) 2079–2107. JMLR PDF downloaded 2026-12-04 and read as pdftotext: abstract, §1, §2 incl. §2.1 (k-fold definition, slightly pessimistic bias, closed-form LOO, PRESS), §3, §4 incl. §§4.1–4.4 (bias and variance of a selection criterion, Fig. 3; split-sample variance; RBF vs ARD over-fitting; remedies; Bengio & Grandvalet mention), §5 incl. §§5.1–5.3 (internal vs median vs external protocols; Table 8 text), §6 Conclusions. Table numbers not used except where quoted in text. References not read. |
| `bengio-grandvalet-kfold-variance-2004-scoped-018` (new) | Yoshua Bengio, Yves Grandvalet, "No Unbiased Estimator of the Variance of K-Fold Cross-Validation", JMLR 5 (2004) 1089–1105. JMLR PDF read in full as pdftotext: abstract, §1, §2 (PE vs EPE, hold-out, Eq. 3 CV definition, CV estimates EPE(n−m), ∆CV, jackknife), §3 (Lemma 1, Corollary 2 block covariance structure, Corollary 3 Eq. 7), §4 (Lemmas 4–5, Theorem 6), §5 (eigenanalysis; repeated K-fold splits do not give independent realisations), §6 (Lemma 8), §7 (Experiments 2–3; σ² only 50–70% of variance on Letter), §8 (hold-out, two-fold, LOO), §9. |
| `sklearn-cross-validation-1-7-scoped-018` (new) | scikit-learn developers, "3.1. Cross-validation: evaluating estimator performance", fixed 1.7 docs (page shows version 1.7.2), scikit-learn.org/1.7/modules/cross_validation.html. HTML fetched and converted to text; whole page text read (code outputs skimmed): intro, 3.1.1 (cross_val_score, pipelines, cross_validate, cross_val_predict warning), 3.1.2 (i.i.d. iterators: KFold, RepeatedKFold, LOO caveats, LeavePOut, ShuffleSplit; stratified iterators and the note that stratification can shrink inter-fold spread; PredefinedSplit; grouped iterators GroupKFold, StratifiedGroupKFold, LeaveOneGroupOut, LeavePGroupsOut, GroupShuffleSplit; TimeSeriesSplit), 3.1.3 shuffling, 3.1.4, 3.1.5 permutation test. Figures not viewed. |

Not reused: the older unversioned row `sklearn-cv` (stable URL) — the brief asked for a pinned version, so a new 1.7 row is used.

Notes consulted for orientation only: none from the user's Obsidian vault.

Not read (not cited): Stone 1974 (cited by Cawley & Talbot and Bengio & Grandvalet as the origin of cross-validatory assessment and "double cross"); Kohavi 1995; Arlot & Celisse 2010 survey; Bergmeir & Benítez on time-series CV; Roberts et al. on blocked CV; Nadeau & Bengio 2003; Dietterich 1998.

## Key claims

1. In k-fold CV the data are partitioned into k disjoint folds of roughly equal size; each fold in turn is held out while a model is trained on the other k−1, and the k scores are averaged. [Cawley §2.1; sklearn 3.1 intro, 3.1.2.1.1]
2. Leave-one-out is k-fold with k = n. [sklearn 3.1.2.1.1; Cawley §2.1]
3. Testing on the training data gives the resubstitution estimate, which is falsely low for small n. [Varma Background]
4. CV evaluates a training algorithm, not a fixed model: the average estimates the error of the model you would get by running the algorithm on the full data. [Varma Background]
5. Bengio & Grandvalet: each training set has n−m examples (m = n/K), so the CV average estimates the expected prediction error for training sets of size n−m, EPE(n−m). [Bengio §2.3]
6. The k-fold estimate has a slightly pessimistic bias relative to a model trained on all data; LOO is almost unbiased. [Cawley §2.1, §4.1; Varma Background]
7. scikit-learn notes LOO trains n models instead of k and often has high variance as an estimator of test error; if the learning curve is steep, 5- or 10-fold CV can overestimate error; most authors and empirical evidence favour 5- or 10-fold over LOO. [sklearn 3.1.2.1.3]
8. Repeated k-fold repeats k-fold with different random splits. [sklearn 3.1.2.1.2]
9. Repeating K-fold splits does not provide independent realisations of the errors, so it cannot remove the variance-estimation problem. [Bengio §5]
10. CV errors are correlated: the covariance matrix of per-example errors has only three distinct values — variance σ², within-fold covariance ω (shared training set) and between-fold covariance γ (overlapping training sets; each test fold sits in the other training sets) — and the variance of the CV estimate is σ²/n + (m−1)ω/n + (n−m)γ/n. [Bengio Corollaries 2–3, Eq. 7]
11. There is no universal (valid under all distributions) unbiased estimator of the variance of K-fold CV; this holds for LOO too. [Bengio Theorem 6, §8.3]
12. Naive variance estimators that ignore these correlations can grossly underestimate variance; in their classification experiment σ² explained only 50–70% of the total variance. [Bengio abstract, §7 Experiment 3]
13. For comparing two algorithms, use the same folds for both (matched pairs) and average the differences. [Bengio §2.4 Eq. 4]
14. Stratified k-fold keeps class proportions roughly equal in each fold, avoiding folds without a rare class (which make metrics such as ROC AUC undefined); scikit-learn notes stratification was added as an engineering workaround and can artificially shrink the spread of fold scores. [sklearn 3.1.2.2]
15. Grouped CV keeps all samples of a group (e.g. a patient) in the same fold, so the test fold contains only groups unseen in training; GroupKFold detects over-fitting to group-specific features. [sklearn 3.1.2.4, 3.1.2.4.1]
16. For time series, KFold and ShuffleSplit assume i.i.d. samples and give poor estimates; TimeSeriesSplit trains on the first k folds and tests on fold k+1, so training sets grow as supersets. Shuffling time-ordered data such as news articles inflates validation scores. [sklearn 3.1.2.6, 3.1.3]
17. Preprocessing such as standardization or feature selection should be learned on the training part of each split; a Pipeline does this under CV. [sklearn 3.1.1 "Data transformation with held-out data"]
18. cross_val_predict returns pooled out-of-fold predictions and is not an appropriate measure of generalization error. [sklearn 3.1.1.2]
19. CV is unbiased only if every step of training (feature selection, choice of classifier, parameter tuning) happens inside the CV loop. [Varma Background]
20. On null data (no class difference; 40 samples, 6000 features), the minimum CV error over tuning parameters averaged 37.8% (shrunken centroids, 10-fold) and 41.7% (SVM, LOO) while the true error was 50%; estimated error was below 30% on 18.5% of datasets for shrunken centroids; for SVM the abstract says 38% but Table 1 (read by the checker in the Europe PMC XML) says 22.2%, so that figure is not used; the bias exceeded 20 points on 22.2% and 25.3% of datasets (more than one-fifth). [Varma abstract, Results, Table 1]
21. Nested CV — an inner CV loop for tuning inside an outer loop for estimation — gave almost unbiased estimates: 54.2% vs true 50.0% on null data, and 35.3% vs true 32.0% on non-null data (slight overestimates, because inner models use 39 rather than 40 samples). [Varma Results]
22. Varma & Simon: if all J parameter values have the same true error E and the estimates are median-unbiased, the chance that the minimum estimate is below E is 1 − (1/2)^J, so the bias grows with the number of candidates (the derivation implicitly treats the estimates as independent — our reading). Parameter-selection bias is always optimistic, while the inherent bias of a resampling method can have either sign. [Varma Conclusion, Eq. 8; the paper has no separate Discussion section]
23. Cawley & Talbot: a selection criterion's variance matters at least as much as its bias; a high-variance criterion lets tuning fit sample-specific quirks ("over-fitting in model selection"), with effects comparable to differences between learning algorithms. [Cawley abstract, §4.1]
24. Over-fitting in model selection is worst with small samples and many hyperparameters (e.g. ARD kernels lost to plain RBF on most benchmarks despite lower PRESS). [Cawley §4.3–4.4]
25. Tuning hyperparameters once on all data and then running CV with them fixed ("external" protocol) gave an optimistic bias on all thirteen benchmarks, statistically significant on eleven. [Cawley §5.3]
26. Model selection must be repeated independently inside each resampling trial; Cawley & Talbot name nested cross-validation ("double cross", Stone 1974) as the rigorous, compute-intensive protocol. [Cawley §1, §5, §6]
27. A held-out test set should still be kept for final evaluation even when CV replaces the validation set. [sklearn 3.1 intro]

## Equations

CV estimate (Bengio Eq. 3), K folds T_k of size m = n/K, training set D_{-k} = D without T_k:
$$\widehat{\mathrm{CV}}=\frac{1}{K}\sum_{k=1}^{K}\frac{1}{m}\sum_{i\in T_k}L\big(A(D_{-k}),z_i\big)$$

Variance decomposition (Bengio Eq. 7):
$$\operatorname{Var}\big[\widehat{\mathrm{CV}}\big]=\frac{1}{n}\sigma^2+\frac{m-1}{n}\,\omega+\frac{n-m}{n}\,\gamma$$

Selection bias on ties (Varma Eq. 8 with J candidates, independence assumed):
$$\Pr\Big(\min_{1\le j\le J}e_j<E\Big)=1-\Big(\tfrac{1}{2}\Big)^{J}$$

Expected risk of least squares with Gaussian design (standard result used to check the toy; d features, n′ training rows, noise variance 1):
$$\mathbb{E}[\text{risk}]=1+\frac{d}{n'-d-1}$$

## Worked example (example.py; synthetic, about 3 s)

1. OLS, n = 40, d = 5, noise variance 1, 1000 datasets. True risk of the model fit on all 40 rows: mean 1.145. Theory: 32 rows 1.192, 36 rows 1.167, 39 rows 1.152, 40 rows 1.147. Estimates (mean, sd, correlation with true risk): 5-fold 1.183, 0.315, −0.014; 10-fold 1.158, 0.286, −0.010; LOO 1.143, 0.278, −0.004; 5-fold repeated ×5 1.182, 0.290, −0.008. 10-fold: actual variance 0.0818, mean naive variance 0.0649, ratio 1.26.
2. 50 rows, 5 positives, 5 folds, 10,000 splits: share with a positive-free test fold: plain 0.956, stratified 0.000.
3. Pure noise, 40 rows, 200 features, nearest-centroid on the top-m features with m ∈ {1,2,5,10,20,50,100,200} (feature ranking inside each fold), 200 datasets. True error 0.500. Minimum over the grid of 5-fold CV error: mean 0.408, share below 0.30: 0.100. Nested 5×5: mean 0.504, share below 0.30: 0.020. 1 − 2⁻⁸ = 0.996.
4. 20 groups × 10 rows, group label unrelated to features, 1-NN, 200 datasets: row-wise 5-fold error 0.036, group 5-fold 0.487.
5. Random walk, predict the next value from the previous 5 with 5-NN, 150 series: shuffled 5-fold MSE mean 1.49 (median 1.49); forward chaining (train on 300/350/400/450 rows, test the next 50) mean 7.96 (median 4.00); the true future block (train on 500, test 500–600) mean 14.39 (median 2.29); last-value baseline 1.02 (1.02).

Interpretation: (1) bias shrinks with training size exactly as EPE(n−m) predicts; LOO's mean is closest; repetition trims partition noise (sd 0.315 → 0.290) but not data noise; across datasets the CV estimate is essentially uncorrelated with the realized risk of the particular full-data model here, so it is better read as an estimate of expected risk for this procedure (Bengio's EPE view); the naive fold variance underestimates the real variance (ratio 1.26). (2) Rare classes need stratification. (3) Tuning on the same CV scores reports 0.408 on coin-flip data; nested CV reports 0.504. The 0.996 formula overstates the effect because the 8 estimates share folds and are strongly correlated. (4) Shared groups leak. (5) Shuffled CV makes 5-NN look nearly as good as the last-value baseline (1.49 vs 1.02); time-respecting evaluation shows errors many times larger, because the walk leaves the range seen in training. Forward chaining is closer to the future error than shuffled CV but not equal; errors are heavy-tailed, so means and medians differ.

## Exercises (with answers)

1. (Understanding) What does 5-fold CV on 100 rows estimate? Answer: the expected error of the training procedure on 80-row training sets (EPE(80)), slightly pessimistic for the final model trained on 100 rows.
2. (Hand calculation) n = 100, K = 5 (m = 20), σ² = 1, ω = 0.01, γ = 0.005. Var of CV? Naive estimate σ²/n? Answer: 1/100 + 19×0.01/100 + 80×0.005/100 = 0.01 + 0.0019 + 0.004 = 0.0159; naive 0.01, about 63% of the truth.
3. (Boundary) A team tries 50 hyperparameter settings with 10-fold CV and reports the best score as expected performance. Problem and fix? Answer: selection bias (Varma, Cawley & Talbot); the best of 50 noisy, partly correlated estimates is optimistic. Use nested CV or a fresh test set; report the nested score of the whole procedure.
4. (Evidence judgment) Medical images: 30 patients, 20 images each, row-wise 10-fold CV reports 97% accuracy. Trust it? Answer: no; images from one patient appear in train and test folds, so the model may recognise patients; toy: 0.036 vs 0.487 error. Use group k-fold by patient.
5. (Transfer) Daily sales forecasting with 3 years of data: which CV? Answer: forward chaining (expanding window, TimeSeriesSplit), optionally with a gap; test blocks the length of the deployment horizon; compare with a naive baseline (toy: last value 1.02 vs shuffled-CV 1.49 vs future 14.39).

## Chinese terminology

| English | Chinese |
|---|---|
| cross-validation | 交叉验证 |
| fold | 折 |
| k-fold CV | k 折交叉验证 |
| leave-one-out (LOO) | 留一法（LOO） |
| repeated k-fold | 重复 k 折 |
| stratified k-fold | 分层 k 折 |
| grouped CV / group k-fold | 分组交叉验证 / 分组 k 折 |
| time-series split / forward chaining | 时间序列划分 / 前向链式验证 |
| nested CV | 嵌套交叉验证 |
| inner loop / outer loop | 内层循环 / 外层循环 |
| resubstitution estimate | 再代入估计 |
| expected prediction error (EPE) | 期望预测误差（EPE） |
| within-fold / between-fold covariance | 折内协方差 / 折间协方差 |
| selection bias | 选择偏差 |
| over-fitting in model selection | 模型选择过拟合 |
| hyperparameter | 超参数 |
| pipeline | 流水线 |
| out-of-fold prediction | 折外预测 |
| random walk | 随机游走 |

## Pitfalls for the writer

- Do not say CV is unbiased for the final model; it estimates the procedure at size n−m (Bengio) and is slightly pessimistic (Cawley).
- "LOO has high variance" is scikit-learn's guidance; in our toy LOO's sd was slightly lower than 10-fold. Say the toy disagrees and that variance depends on the learner (Bengio §7: minimum can be at K = n or intermediate).
- Varma's 1 − (1/2)^J assumes independent, median-unbiased estimates; real estimates are correlated.
- Varma's Table 1 extraction is garbled; quote only numbers stated in the abstract and text.
- The OLS risk formula is a standard result, not from the cited sources; the LOO shortcut e_i/(1 − h_ii) is standard least-squares algebra (Cawley §2.1 gives the analogous kernel ridge form).
- Leakage through preprocessing and features belongs to `data-leakage`; give a pointer only.
- All toy numbers are synthetic.
