# permutation-importance — research fact sheet (batch 017)

Catalogue: `permutation-importance|置换重要性|Permutation importance` (`src/data/catalogue.txt` line 832, interpretability group).
Researched 2026-12-03 by a Claude research-and-writing subagent. Fact cutoff 2026-09-04. Sources 2001–2021 plus the Molnar web book (repo HEAD 8f470c8 of 2026-07-07) and the scikit-learn 1.7 guide; nothing after the cutoff.

## Scope

**This article answers:** what permutation importance is (shuffle one feature, measure how much a fixed model's loss rises); where it came from (Breiman's out-of-bag "noising" measure for random forests, 2001); the model-agnostic version and its name "model reliance" (Fisher, Rudin & Dominici), ratio vs difference, one permutation vs all pairs; why it should usually be computed on held-out data; what it measures (reliance of one fitted model, not the value of a feature in the world, not the effect direction); the correlated-feature problems (importance split between redundant features; unrealistic shuffled rows that force flexible models to extrapolate; Strobl's null-hypothesis view); conditional permutation (Strobl et al. 2008; conditional model reliance in Fisher et al.; conditional variable importance in Hooker et al.) and the alternatives that refit (drop-and-refit / LOCO, permute-and-relearn); and the Rashomon idea that a different well-fitting model can rely on different features (model class reliance).

**Belongs to neighbours (link or inline code):**
- `random-forests` (published) — forests, bagging, out-of-bag samples; its article already shows a one-permutation diagnostic.
- `feature-importance` (sibling, batch 017, unpublished) — overview of importance notions, impurity (Gini) importance and its cardinality bias, coefficient-based importance, LOFO overview. Here: one paragraph pointer; inline code.
- `partial-dependence` (sibling, this pair) — effect curves (PDP/ICE/ALE), which share the permute-and-predict structure. Inline code.
- `shap`, `lime` (batch 017, unpublished) — inline code only.
- `permutation-tests` (published) — permuting the response to get a null distribution; different purpose (Strobl's null-hypothesis framing borrows the idea).
- `knn`, `linear-regression`, `overfitting`, `covariance-correlation`, `correlation-causation` (published) — used as background.

## Kind and level
- kind: `concept`
- level: `intermediate`

## Sources actually read

| id | what |
|---|---|
| `breiman-random-forests-january-2001` | (existing repo row, reused unchanged) L. Breiman, "Random Forests", Berkeley author manuscript dated January 2001 (33 pp.). For this topic read §10 "Exploring the Random Forest Mechanism", manuscript pp. 19–21 (out-of-bag permutation of variable m, plurality OOB vote, percent increase in misclassification, single run with 1,000 trees and no test set, diabetes example with variables 2/8/6 and Figures 4–5, identical-variables remark, votes data example: variable 4 triples error, test error 4.3% with variable 4 alone, "only a beginning"). Also read p. 1 title block. Other sections not read for this topic. |
| `fisher-rudin-dominici-mcr-2019-scoped-017` | A. Fisher, C. Rudin & F. Dominici, "All Models are Wrong, but Many are Useful: Learning a Variable's Importance by Studying an Entire Class of Prediction Models Simultaneously", arXiv:1801.01489v5 (23 Dec 2019), 81 pp.; the PDF names the published copy in JMLR vol. 20 (2019). Read pp. 1–11 (abstract, §1, §2 notation, §2.1 Rashomon sets and MCR with eqs. 2.1–2.4, §3 model reliance eq. 3.1, §3.1 estimators eqs. 3.2–3.6 and the Breiman/U-statistic connection, §3.2 limitations of existing VI methods incl. algorithm reliance, start of §4 eq. 4.1), p. 26–27 (Proposition 15, eq. 7.1, additive-model generalization), pp. 31–33 (§8.2 conditional importance, eq. 8.2, CMR, §8.2.1 weighting and matching estimators). NOT read: §4.1 bounds and proofs, §§5–7 beyond Proposition 15, §8.1, §§9–10 (simulations and COMPAS analysis), appendices. The JMLR typeset version was not read. |
| `strobl-conditional-importance-2008-scoped-017` | C. Strobl, A.-L. Boulesteix, T. Kneib, T. Augustin & A. Zeileis, "Conditional variable importance for random forests", *BMC Bioinformatics* 9:307 (2008), DOI 10.1186/1471-2105-9-307, open access, read as the PMC HTML full text (PMC2491635; no page numbers, cited by section). Read the whole body: Abstract; §1 Background; §2 Methods (§2.1 simulation design and Table 1, §2.2 variable selection, §2.3 permutation importance, §2.4 types of independence with null hypotheses (2) and (4), §2.5 conditional permutation scheme); §3 Results; §4 peptide-binding example; §5 Discussion. Formulas (1), (3), (5) render as images and were not visible. Reference list not read. |
| `hooker-mentch-zhou-pap-2021-scoped-017` | G. Hooker, L. Mentch & S. Zhou, "Unrestricted Permutation forces Extrapolation: Variable Importance Requires at least One More Model, or There Is No Free Variable Importance", arXiv:1905.03151v2 (7 Oct 2021), 22 pp. Read pp. 1–13 (abstract; §1 with the VI, PD and ICE definitions, two effects, pregnancy example, linear-model thesis; §2 simulated example and Theorem 1; §3 simulation results with Figures 1–3; §4 extrapolation explanation with Figures 4–6; §5 alternatives: conditional, dropped, permute-and-relearn, condition-and-relearn importance, Theorems 2–3), pp. 15–18 (§5.1 end, §5.2 bike sharing, §6 partial-dependence alternatives, §7 conclusions). NOT read: §5.1 testing details on p. 14, appendix proofs, references. The journal version (if any) was not read; venue not claimed. |
| `sklearn-permutation-importance-1-7` | (existing repo row, reused unchanged) scikit-learn 1.7 user guide §5.2 "Permutation feature importance" (page shows 1.7.2). For this topic read the introduction (model inspection, model-agnostic, repeats give a variance), the warning (low importance for a bad model; evaluate on held-out data; importance is for a particular model), training vs held-out remark, scoring remark, §5.2.1 algorithm outline (i_j = s − mean of s_kj), §5.2.2 relation to impurity importance, §5.2.3 misleading values with correlated features (both reported lower; cluster and keep one). Code examples skimmed only. |
| `molnar-iml-3rd-2025-scoped-017` | (new row shared with `interpretable-models` and `feature-importance`, copied identically) C. Molnar, *Interpretable Machine Learning*, 3rd ed., web version read 2026-12-03 (repo HEAD 8f470c8, 2026-07-07). For this topic read ch. 23 "Permutation Feature Importance" in full (theory and algorithm, ratio or difference, Fisher et al.'s half-swap and n(n−1) variants, "use unseen data", bike and penguin examples, conditional feature importance and its options, group-wise PFI, strengths, limitations incl. the 8 AM / 9 AM temperature example, software and alternatives). Other chapters not read for this topic. |

Not read (cite only as reported, never as read): Breiman et al. 2001 software manual; Strobl et al. 2007 (bias toward many categories; the sibling `feature-importance` reads it); Gregorutti et al. 2015/2017; Archer & Kimes 2008; Nicodemus et al. 2010; Hooker 2007; Mentch & Hooker 2016; Lei et al. 2018 (LOCO); Candès et al. 2018 (knockoffs); Debeer & Strobl 2020; Molnar et al. 2023; Watson & Wright 2021; Altmann et al. 2010 (PIMP).

## Key claims

Abbreviations: B = Breiman manuscript (page); F = Fisher et al. arXiv v5 (page); S = Strobl et al. 2008 (section); H = Hooker et al. arXiv v2 (page); SK = scikit-learn §5.2.x; M = Molnar ch. 23 (section heading).

**Origin and definition**
1. Breiman's measure: after each tree is grown, the values of variable m in that tree's out-of-bag examples are randomly permuted and run down the tree; the plurality OOB vote with variable m "noised up" is compared with the true labels, and the output is the percent increase in misclassification over the intact OOB error. [B §10 pp. 19–20]
2. Breiman computed these from a single run of a forest with 1,000 trees and no test set, and called the approach "only a beginning". [B pp. 20–21]
3. In the votes data (435 examples, 16 yes/no votes), noising variable 4 roughly triples the error; a forest using only variable 4 had test error 4.3%, about the same as with all variables. [B p. 21]
4. Breiman's remark on dependent variables: if x1 and x2 are identical and informative, each is picked about equally often, so noising either gives the same rise in error, yet once x1 is in the model x2 adds nothing; in the diabetes data variable 6 looks important but adds little once variable 2 is in (error 29.7% with variable 2 alone, 26.4% with 2 and 6 added, 29.4% with 2 and 8, 23.1% with all). [B p. 20]
5. Fisher et al. define model reliance MR(f) = e_switch(f)/e_orig(f): the expected loss of a fixed model f when X1 is replaced by an independent copy, divided by its ordinary expected loss; MR = 2 means the loss doubles, MR = 1 means no reliance. [F §3 pp. 7–8, eq. 3.1]
6. The noise must make X1 uninformative of Y while keeping the marginal distribution of X1. [F §2.1 p. 5]
7. MR < 1 is possible (e.g. the model treats X1 and Y as positively related when they are negatively related) but such models are typically suboptimal. A difference version e_switch − e_orig is also possible. [F §3 p. 8]
8. Estimator: e_orig by the average loss (3.2); e_switch by averaging the loss over all n(n−1) pairs that combine one row's X1 with another row's (Y, X2) (3.3), or by swapping X1 between the two halves of the sample (3.4–3.5); all three are unbiased U-statistics. Breiman's version uses a single random permutation; (3.3) is proportional to the sum over all n! permutations excluding the observed pairings. [F §3.1 pp. 8–9]
9. Fisher et al. permute inputs to the overall model rather than to each tree, so the measure is not limited to trees or ensembles. [F §3.2 p. 10]
10. Molnar's algorithm (after Fisher et al.): error e_orig; for each feature permute it, compute e_perm,j; importance as ratio e_perm/e_orig or difference e_perm − e_orig; sort. For "larger is better" metrics swap the roles. The half-swap is equivalent to a permutation; the n(n−1) version is expensive. [M "Theory"]
11. scikit-learn defines i_j = s − (1/K)Σ_k s_kj from K shuffles of column j; repeating gives a measure of variance; the function's n_repeats sets K. [SK §5.2, §5.2.1]

**What it measures, and on which data**
12. scikit-learn: permutation importance is about how important a feature is for a particular model, not the feature's intrinsic predictive value; a feature unimportant for a bad model can be very important for a good one, so check held-out performance first. [SK §5.2 warning]
13. Importance can be computed on training or held-out data; held-out data shows what contributes to generalization; features important on training but not on held-out data might cause overfitting. [SK §5.2] Molnar: estimate on unseen data; on training data an overfitting model can make irrelevant features look important. [M "Use unseen data for PFI"]
14. Fisher et al. note that, for a sufficiently regularized model class, a uniform bound makes training and evaluating importance on the same data feasible, unlike Breiman's out-of-bag approach; sample splitting is helpful but not strictly necessary, depending on sample size and model complexity. [F §3.1 p. 9]
15. It needs true outcomes; it gives no direction of effect; with interactions, each feature's importance includes the interaction, so importances need not add up to the total drop. [M "Strengths", "Limitations"]
16. Shuffling adds randomness; repeating and averaging stabilizes the estimate at extra cost. [M "Limitations"; SK §5.2]
17. Fisher et al. distinguish model reliance from refitting without X1, which compares two models and measures "algorithm reliance". [F §3.2 p. 10] Molnar: permutation importance needs no retraining; LOFO retrains. [M "Strengths", "Software and alternatives"]

**Correlated features**
18. Adding a correlated feature can split importance: Molnar's example of temperature at 8 AM and 9 AM, each sliding to the middle of the ranking. [M "Limitations"] scikit-learn: when one of two correlated features is permuted the model can still use the other, so both get lower values; one remedy is to cluster correlated features and keep one per cluster. [SK §5.2.3]
19. Shuffling a feature that is correlated with others creates unlikely or impossible rows (Molnar: a 2 m person weighing 30 kg; Hooker et al.: evaluating "pregnant men" as often as pregnant women). [M "Limitations"; H p. 3]
20. Hooker et al. separate two effects: what the permutation target means when features are correlated, and the bias when it is applied to an estimated flexible model that must extrapolate to the shuffled rows. [H pp. 3–4]
21. For least squares linear models, the expected permutation importance is 2 β̂_j² Σ_i (x_ij − x̄_j)², i.e. the squared coefficient times the feature's sum of squares, whatever the correlation. [H Theorem 1 p. 6; also F Proposition 15 p. 26 for MR of linear models]
22. In Hooker et al.'s simulation (10 uniform features, x1 and x2 linked by a Gaussian copula with ρ = 0.9, 2,000 observations), permutation importance applied to random forests and neural networks ranked x1 and x2 above x3–x5 (same coefficient) and often above x9 (larger coefficient); linear models kept the correct order. [H §3 p. 7, Figure 1] They explain this by extrapolation: shuffled points fill the unit square while the data lie along the diagonal, where forests are poor at mimicking the true function. [H §4 pp. 8–10] The precise bias depends on the learner and the dependence. [H §7 p. 17]
23. Strobl et al. find two mechanisms behind random forests' preference for correlated predictors: tree building selects correlated predictors in early splits, and the unconditional permutation scheme adds an advantage. [S Abstract; §2.2; §2.4]
24. Strobl et al.: ordinary permutation corresponds to the null hypothesis that X_j is independent of both Y and the other predictors Z; a positive importance can come from a violation of either part. Permuting X_j only within groups of Z = z corresponds to (X_j ⊥ Y) | Z. When X_j and Z are independent both schemes agree. [S §2.4]
25. Their conditional scheme permutes X_j within a grid built from all cut-points of the conditioning variables in each tree, computes the OOB accuracy drop per tree and averages; conditioning variables can be those with correlation above a threshold (they used r ≥ 0.2) or chosen by tests. [S §2.5; §3] In their simulation (12 normal predictors, X1–X4 correlated at 0.9, coefficients 5, 5, 2, 0, −5, −5, −2, 0, 0, …), marginal importance strongly overstated the correlated predictors; conditional importance brought X1, X2 near X5, X6 and lowered X3, X4, but a smaller overstatement remained. [S §2.1 Table 1; §3; §5] In the peptide-binding data, ranks of "h2y8", "flex8", "pol3" changed from 8, 9, 11 (marginal) to 9, 8, 7 (conditional). [S §4]
26. Fisher et al.'s conditional model reliance replaces e_switch by e_cond, the loss when X1 is switched only between observations with the same X2; CMR measures reliance on the information in X1 that cannot be gleaned from X2, equals MR when X1 ⊥ X2, generally sits closer to 1, and avoids impossible combinations; it can be estimated by weighting or by matching on discrete X2. Example: age and wealth both predicting promotion. [F §8.2 pp. 31–33]
27. Molnar: conditional importance samples from P(X_j | X_−j) instead of P(X_j); it measures the loss from losing the information unique to the feature, and strongly dependent features usually get very low conditional importance even when the model uses them; conditional sampling is hard (options: subgroups, matching/imputation, knockoffs, a forest-specific method). [M "Conditional feature importance"]
28. Hooker et al.'s alternatives — conditional permutation, dropping and refitting (LOCO), permute-and-relearn, condition-and-relearn — all need an extra model; under squared error with f = E(y|x) they share the target E(f(x) − f_−j(x_−j))² (Theorem 2). For linear models they all shrink the importance of correlated features (the "compensation effect"), conditional importance being about 2β_j² Σ var(x_ij | x_−j) (Theorem 3). They recommend condition-and-relearn as the most reliable and say joint importance of a correlated pair is not recoverable from univariate measures. [H §5 pp. 10–13; §7 p. 17]
29. Fisher et al.'s model class reliance is the range [min, max] of MR over a Rashomon set of models whose loss is within ε of a reference model; it describes how much any well-performing model in the class may rely on X1. [F §1 pp. 2–3; §2.1 pp. 4–6, eqs. 2.2, 4.1]

## Equations (identical in both languages)

1. $$\hat e_{\mathrm{orig}}=\frac{1}{n}\sum_{i=1}^{n}L\big(y_i,\hat f(x_i)\big),\qquad \hat e_{\mathrm{perm},j}=\frac{1}{n}\sum_{i=1}^{n}L\big(y_i,\hat f(x_i^{(j\leftarrow \pi)})\big)$$
   Reading: the average loss on the evaluation rows, before and after column j is replaced by a shuffled copy (π is a random permutation of the rows).
2. $$\mathrm{PI}_j=\hat e_{\mathrm{perm},j}-\hat e_{\mathrm{orig}},\qquad \mathrm{MR}_j=\frac{\hat e_{\mathrm{perm},j}}{\hat e_{\mathrm{orig}}}$$
   Reading: importance as a rise in loss (difference) or as a factor (ratio, Fisher et al.'s model reliance).
3. $$\hat e_{\mathrm{switch}}=\frac{1}{n(n-1)}\sum_{i=1}^{n}\sum_{k\neq i}L\big(y_k,\hat f(x_{i,j},x_{k,-j})\big)$$
   Reading: average over every pairing of one row's feature j with another row's other features and label (F eq. 3.3, renamed indices).
4. $$\mathbb{E}_{\pi}\big[\mathrm{PI}_j\big]\approx 2\hat\beta_j^{2}\,\widehat{\mathrm{Var}}(x_j),\qquad \mathbb{E}\big[\mathrm{PI}^{\mathrm{cond}}_j\big]\approx 2\hat\beta_j^{2}\,\widehat{\mathbb{E}}\big[\mathrm{Var}(x_j\mid x_{-j})\big]$$
   Reading: for a linear model with squared error, plain importance is twice the squared slope times the feature's variance; conditional importance uses only the variance left after knowing the other features (H Theorems 1 and 3, divided by n).
5. $$H_0:\ X_j\perp\!\!\!\perp (Y,Z)\qquad\text{versus}\qquad H_0:\ X_j\perp\!\!\!\perp Y\mid Z$$
   Reading: the null hypotheses that plain and conditional permutation respect (S §2.4).

For Gaussian features with correlation ρ, Var(x_j | partner) = 1 − ρ²; with ρ = 0.9 that is 0.19, so 2(1 − ρ²) = 0.380.

## Worked example (`example.py`, output in `example.stdout.txt`)

Original synthetic data, numpy only, seed 2017, about 1 s with the pinned interpreter and BLAS threads pinned to 1 (CI setting); unpinned it is slower on a loaded machine but prints the same output (checked). Models fitted in the script: least squares linear regression and a k-nearest-neighbour regressor (k = 5 or 10). Importance = mean rise in test MSE over 5 shuffles (difference form); conditional version = permute the column only within 20 quantile bins of its correlated partner (a coarse stand-in for sampling from P(x_j | partner)). Features: x1, x2 standard normal with correlation ρ; x3, x4 independent standard normal; noise SD 0.5.

**Part 1 (training vs test; ρ = 0; y = x1 + x2 + x3 + noise; x4 pure noise; n = 1000 each; 5-NN):**
- 5-NN MSE train 0.304, test 0.418.
- importance train / test (sd over 5 shuffles, test): x1 1.795 / 1.863 (0.048); x2 1.797 / 1.687 (0.074); x3 1.931 / 1.738 (0.041); **x4 0.069 / 0.006 (0.006)**. The noise feature looks about 11 times more important on training data, because each training row's own copy is among its neighbours and shuffling x4 pushes it away.

**Part 2 (linear model; ρ = 0.9; y = x1 + x2 + x3 + noise; n = 2000 each):**
- fitted slopes 1.031 0.954 0.997 0.000; test MSE 0.247.
- plain: x1 **2.041** (ratio 9.27), x2 **1.819** (ratio 8.37), x3 **1.978** (ratio 9.01); conditional: x1 **0.424**, x2 **0.420**.
- theory (β = 1, unit variance): plain 2.000, conditional 2(1 − ρ²) = **0.380**. With the fitted slopes: 2·1.031² = 2.126 and 2·0.954² = 1.820 (sample variances of test x1, x2 are not exactly 1); conditional theory with fitted slopes 2.126·0.19 = 0.404 and 1.820·0.19 = 0.346 — the binned conditional values sit a little above this because 20 bins leave some of the correlation inside each bin.
- Correlation does not change plain importance for a linear model (x1, x2 ≈ x3), as Hooker et al.'s Theorem 1 says; conditional importance of the correlated pair is about a fifth.

**Part 3 (ρ = 0.9; x2 not in y: y = x1 + x3 + noise; n = 1000 each):**
- linear (test MSE 0.262): x1 2.043 (cond 0.377), **x2 0.001 (cond 0.000)**, x3 1.807.
- 10-NN (test MSE 0.365): **x1 1.011 (cond 0.230), x2 0.164 (cond −0.005)**, x3 1.472.
- After shuffling x2, **0.353** of rows lie more than 3 conditional SDs off the x1–x2 band (vs 0.002 originally).
- Reading: the k-NN model, asked to predict at off-band rows, averages neighbours that lie on the band, so its predictions borrow from the partner. Plain importance credits 0.164 to x2, which does not enter y, and gives x1 only about half the linear model's value; the conditional version removes x2's credit. The direction of the distortion depends on the learner (Hooker et al.: forests and nets inflated both correlated features in their setting).

## Exercises (with worked answers)

1. **Understanding.** Permutation importance of feature j is 0 on a test set. List three different reasons.
   *Answer:* (a) The fitted model does not use j (e.g. zero coefficient). (b) The model uses j but a correlated partner carries the same information and the model reads it when j is shuffled (sklearn §5.2.3; Part 3's 10-NN reads x2 when x1 is shuffled). (c) The feature matters only for a bad model or noise dominates: importance is about this model and this data (sklearn warning). Also random shuffles: average several repeats.

2. **Hand calculation.** A linear model ŷ = 2x1 + 0.5x2 is evaluated with squared error on standardized test data where corr(x1, x2) = 0.8 and the test MSE is 1. (i) Expected plain importance of x1 and x2 (difference form) and their ratios. (ii) Expected conditional importance of x1.
   *Answer:* (i) 2·2²·1 = 8 for x1, ratio (1 + 8)/1 = 9; 2·0.5²·1 = 0.5 for x2, ratio 1.5. Correlation does not enter. (ii) Var(x1 | x2) = 1 − 0.64 = 0.36, so 8·0.36 = 2.88. (Approximations: residuals uncorrelated with x, large n.)

3. **Boundary / counterexample.** "Our random forest ranks a feature high on permutation importance computed on the training set, so it predicts well." Refute with the example.
   *Answer:* On training data an overfitting model gains from memorized rows; shuffling any feature, even pure noise, can raise training error. Part 1: x4 (pure noise) has importance 0.069 on training data vs 0.006 on test data. Use held-out data (sklearn §5.2; Molnar). Fisher et al. note that in-sample use can be justified only for sufficiently regularized model classes.

4. **Evidence judgment.** Two highly correlated lab values each have small permutation importance in a flexible model. A team proposes to drop both. What would you check?
   *Answer:* Small values can be splitting (sklearn §5.2.3, Molnar's temperatures). Check the joint importance (permute both together, or drop both and refit), conditional importance, and the accuracy of a refitted model without them; Hooker et al. say joint importance of a pair is not recoverable from univariate measures. Also check the data: a model's reliance is not the feature's value for other models (Rashomon / model class reliance).

5. **Transfer / method choice.** You want to know whether a model "uses information in x1 that x2 does not already provide". Plain permutation, conditional permutation, or drop-and-refit?
   *Answer:* Conditional permutation answers it for the fixed model (Fisher et al.'s CMR; Strobl's conditional scheme); drop-and-refit (LOCO) answers it for the learning algorithm, and condition-and-relearn is the most reliable per Hooker et al. Plain permutation answers a different question (reliance on x1 under its marginal distribution) and with correlated features it queries off-data rows. Part 2: plain 2.041 vs conditional 0.424 for x1.

## Chinese terminology

| English | Chinese | note |
|---|---|---|
| permutation importance / permutation feature importance | 置换重要性 / 置换特征重要性 | catalogue |
| shuffle / permute | 打乱 / 置换 | |
| model reliance (MR) | 模型依赖度 | |
| model class reliance (MCR) | 模型类依赖度 | |
| conditional model reliance | 条件模型依赖度 | |
| Rashomon set | 罗生门集合 | |
| out-of-bag (OOB) | 袋外 | as in random-forests |
| held-out / test set / training set | 留出集 / 测试集 / 训练集 | |
| mean squared error | 均方误差 | |
| conditional permutation | 条件置换 | |
| extrapolation | 外推 | |
| null hypothesis | 零假设 | as in permutation-tests |
| k-nearest neighbours | k 近邻 | as in knn |
| drop-and-refit / LOCO | 删除后重训 / LOCO | |
| permute-and-predict | 置换后预测 | |
| interaction | 交互 | |
| correlated features | 相关特征 | |
| quantile bin | 分位数区间 | |

## Pitfalls for the writer

- Breiman's measure is per tree on out-of-bag data, percent increase in misclassification; do not say he used a test set (he explicitly used none).
- Fisher et al.'s MR is a population ratio; the estimator with all pairs is (3.3); Breiman's single permutation is the analogue, not identical.
- Hooker et al.'s Theorem 1 is for a least squares linear model; the "2β²Var" form divides their sum by n and is approximate.
- Do not claim that permutation importance always inflates correlated features: it can inflate (Hooker's forests and nets, Strobl's forests), split/lower (sklearn, Molnar), or both at once (Part 3's k-NN: x1 lower, x2 higher). The learner and the dependence decide.
- Conditional importance answers a different question (unique information); low conditional importance does not mean the model ignores the feature (Molnar).
- Strobl's grid comes from each tree's cut-points; the example's 20 quantile bins are a simpler stand-in, not their method.
- Hooker's venue is not claimed; cite arXiv v2. Fisher et al.: arXiv v5, journal JMLR 20 (2019) as stated on the PDF.
- The example is a toy; numbers are one data set per part.
