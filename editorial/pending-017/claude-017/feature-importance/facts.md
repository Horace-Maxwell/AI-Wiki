# feature-importance — research fact sheet (batch 017)

Catalogue: `feature-importance|特征重要性|Feature importance` (`src/data/catalogue.txt` line 831, interpretability group).
Researched 2026-12-03 by a Claude research-and-writing subagent. Fact cutoff 2026-09-04. Sources 2001–2025 (book repo HEAD 2026-07-07; scikit-learn guide rendered as 1.7.2); nothing after the cutoff.

## Scope

**This article answers:** what a global feature-importance score is (one number per feature summarising how much a model, or a learner, relies on it overall) and why "importance" is not one quantity; the model-specific notions — coefficients and |t| statistics in linear models (scale and correlation caveats), impurity-based importance in trees and forests (definition, normalisation, the training-data and high-cardinality bias documented by Strobl et al. 2007 and the scikit-learn guide, the multiple-testing mechanism) — and the model-agnostic families in outline (performance-based: permute-and-predict vs drop-and-refit; attribution-based summaries such as mean |SHAP|), with the questions each answers (model vs learner, marginal vs conditional); correlated features splitting or hiding importance; and what importance does not mean (not causal, not intrinsic, model-dependent).

**Belongs to neighbours (link or inline code, do not re-teach):**
- `random-forests`, `decision-trees`, `cart` (published) — how impurity and splits work; the random-forests article already computes forest MDI and briefly contrasts permutation importance. Here: the cross-model overview and the bias, not forest mechanics.
- `linear-regression`, `logistic-regression`, `lasso`, `regularization` (published) — coefficient estimation.
- `permutation-importance` (batch 017, unpublished) — the permutation algorithm, repeats, held-out use, conditional permutation. Here: one paragraph and a pointer.
- `shap`, `lime`, `partial-dependence`, `integrated-gradients`, `saliency-maps` (batch 017, unpublished) — inline code only.
- `interpretable-models` (sibling) — models readable by design.
- `correlation-causation`, `covariance-correlation` (published).

## Kind and level
- kind: `concept`
- level: `intermediate`

## Sources actually read

| id | what |
|---|---|
| `strobl-rf-importance-bias-2007-scoped-017` | C. Strobl, A.-L. Boulesteix, A. Zeileis & T. Hothorn, "Bias in random forest variable importance measures: Illustrations, sources and a solution", *BMC Bioinformatics* 8:25 (2007), DOI 10.1186/1471-2105-8-25, open access PDF (21 pp., "Page x of 21"). Read pp. 1–8 (abstract, background, methods: the three importance measures, simulation design Tables 1–2, null-case and power-case results), pp. 14–15 ("Sources of variable importance bias", "Variable selection bias in the individual classification trees" incl. cut-point counting), pp. 18–19 (Conclusion). NOT read: pp. 9–13 and 16–17 except figure captions (application to C-to-U RNA editing data, bootstrap-effects section details), references, supplement. |
| `breiman-random-forests-january-2001` | (existing repo row, reused unchanged) L. Breiman, "Random Forests", author manuscript dated January 2001, 33 pp. For this topic read §10 "Exploring the Random Forest Mechanism", manuscript pp. 19–21 (out-of-bag "noising" importance, percent increase in misclassification, diabetes and votes examples, dependent-variables remark). Other sections not read for this topic. Note: this manuscript describes the permutation-style measure, not impurity (Gini) importance. |
| `sklearn-randomized-tree-ensembles-1-7` | (existing repo row, reused unchanged) scikit-learn 1.7 user guide "Ensembles", page rendered as 1.7.2. For this topic read §1.11.2.5 "Feature importance evaluation" (MDI definition, warning on training statistics and high cardinality, `feature_importances_` positive and summing to 1). |
| `sklearn-permutation-importance-1-7` | (existing repo row, reused unchanged) scikit-learn 1.7 user guide §5.2 "Permutation feature importance". For this topic read the §5.2 introduction and warning (model-specific, held-out evaluation), §5.2.2 "Relation to impurity-based importance in trees", §5.2.3 "Misleading values on strongly correlated features". The §5.2.1 algorithm outline was not used. |
| `molnar-iml-3rd-2025-scoped-017` | (new row shared with `interpretable-models`, identical) C. Molnar, *Interpretable Machine Learning*, 3rd ed. (2025), web version read 2026-12-03 (repo HEAD 8f470c8, 2026-07-07). For this topic read ch. 4 "Methods Overview" (model-specific vs model-agnostic, global methods split into feature effects and feature importance, SIPA), ch. 6 "Linear Regression" sections "Feature Importance" (|t|), "Weight plot" (scale warning), and the correlated-features assumption, ch. 9 "Decision Tree" section "Feature importance" and its Gini-bias warning, ch. 24 "Leave One Feature Out (LOFO) Importance" (definition, duplicated-temperature example, conditional interpretation, LOFO vs PFI opening). Not read: ch. 23 (PFI) in full, ch. 18 (SHAP). |

Not read (cite only as reported): Strobl et al. 2008 (conditional importance; cited by Molnar), Louppe 2014 thesis (cited by scikit-learn), Breiman et al. 1984 CART book, Hothorn et al. conditional inference trees, Lundberg & Lee SHAP papers, Fisher, Rudin & Dominici (model reliance).

## Key claims

Abbreviations: S = Strobl et al. 2007 (page "of 21"); B = Breiman manuscript (page); SKE = scikit-learn ensemble guide §1.11.2.5; SKP = scikit-learn permutation guide §5.2.x; M = Molnar 3rd ed. (chapter).

**What importance is**
1. M: global model-agnostic methods split into feature effects (PDP, ALE, …: how inputs relate to outputs) and feature importance (PFI, LOFO, SHAP importance, …: ranking features), "where importance is defined differently by each of the methods". [M ch. 4]
2. M: model-specific post-hoc methods include Gini importance for random forests and odds ratios for logistic regression; model-agnostic methods only change inputs and watch outputs (sample, intervene, predict, aggregate). [M ch. 4]
3. SKP: permutation importance does not reflect the intrinsic predictive value of a feature, but how important it is for a particular model; a feature unimportant for a bad model could be very important for a good one. [SKP §5.2 warning]
4. B: a forest is "impenetrable" to simple interpretation; his out-of-bag noising measure is offered as a start. [B §10 p. 19, p. 21]

**Linear models**
5. M: in linear regression the importance of a feature can be measured by the absolute t-statistic, the estimated weight divided by its standard error; it grows with the weight and shrinks with the uncertainty of the estimate. [M ch. 6 "Feature Importance"]
6. M: weights depend on the features' scales (e.g. metres vs centimetres) and should not be compared across differently scaled features; standardizing makes them more comparable. [M ch. 6 "Weight plot", "Effect plot"]
7. M: strongly correlated features make the weights hard to estimate, because it becomes indeterminable to which feature to attribute the effect. [M ch. 6 assumptions]

**Trees and forests: impurity-based importance**
8. M: in a tree, a feature's importance is the total reduction in variance or Gini index (vs the parent) over all splits that use it, scaled so all importances sum to 100. [M ch. 9 "Feature importance"]
9. SKE: features near the top of a tree affect a larger fraction of samples; scikit-learn combines the fraction of samples reaching a node with the impurity decrease; averaged over randomized trees this is the mean decrease in impurity (MDI); `feature_importances_` values are positive and sum to 1. [SKE §1.11.2.5]
10. S: Gini importance is the (weighted) mean over trees of the improvement in the Gini-gain split criterion produced by each variable; the simplest measure is the selection frequency (how often a variable is used). [S p. 3]
11. SKE/SKP: impurity-based importances have two flaws: they are computed from training statistics, so they can rank highly features that do not help on held-out data when the model overfits; and they favour high-cardinality features (many unique values, typically numerical) over binary or few-category features. [SKE §1.11.2.5 warning; SKP §5.2.2]
12. M warns that Gini importance favours numerical and many-category features (citing Strobl et al. 2008) and recommends permutation importance instead. [M ch. 9]
13. S simulation design: n = 120; X1 ~ N(0,1), X2…X5 categorical with 2, 4, 10, 20 equally likely categories; null case: y ~ B(0.5) independent of all; power case: y depends on X2 with relevance 0.05–0.2. [S Tables 1–2, p. 4]
14. S null case: with R's randomForest, selection frequencies and especially Gini importance prefer variables with more categories and the continuous variable; Gini importance is the most strongly biased. [S pp. 4–6, Figs. 1–2]
15. S power case (relevance 0.2): mean Gini importance still prefers many-category and continuous variables and "completely fails" to identify X2. [S p. 7]
16. S mechanism 1: CART evaluates every cut point of every variable and picks the best; variables with more cut points are more likely to reach a good criterion value by chance, as in multiple testing; a binary variable offers 1 cut point, a 4-category nominal variable 7, and the count grows exponentially with the number of unordered categories. [S pp. 14–15] Mechanism 2: effects of bootstrap sampling with replacement. [S abstract; p. 14]
17. S: permutation importance has near-zero mean for uninformative variables, but its spread grows with the number of categories, so in a single run a noise variable can outrank the informative one; repeat with several seeds. [S pp. 5, 7, 14]
18. S's remedy: conditional inference trees (R `cforest`) with subsampling without replacement (subsample size 0.632 n). [S abstract; p. 4; Conclusion p. 19]
19. S: if all predictors are continuous, or all have the same number of categories, these findings do not affect variable selection. [S Conclusion p. 18]

**Model-agnostic families (outline only)**
20. B (Jan 2001 manuscript): for each tree, permute variable m in the out-of-bag data, run it down the tree, and report the percent increase in out-of-bag misclassification. [B §10 p. 19]
21. SKP: permutation importance is model-agnostic, can use any score, and is best computed on held-out data; features important on training but not held-out data may signal overfitting. [SKP §5.2]
22. M: LOFO (leave one feature out) retrains the model without the feature and compares test performance; it is conditional on the remaining features, so it interprets the learner rather than one fitted model; it can be negative. [M ch. 24]
23. M: in LOFO, a perfect copy of temperature makes both temperature columns nearly unimportant, though the model clearly relies on temperature. [M ch. 24]
24. SKP: when two features are correlated and one is permuted, the model can still use the other, so both get lower permutation importance; one remedy is to cluster correlated features and keep one per cluster. [SKP §5.2.3]
25. B: two identical informative variables are picked about equally often; once one is in the model, adding the other does not lower the error. In his diabetes data, variable 8 looked important but added little once variable 2 was in. [B pp. 20–21]
26. M lists SHAP importance among importance methods. [M ch. 4] (Detail belongs to `shap`.)

## Equations (identical in both languages)

1. $$\Delta i(t)=i(t)-\frac{n_{t_L}}{n_t}\,i(t_L)-\frac{n_{t_R}}{n_t}\,i(t_R)$$
   Reading: impurity decrease of a split at node t with $n_t$ samples into children $t_L$, $t_R$.
2. $$\mathrm{MDI}_j=\frac{1}{T}\sum_{k=1}^{T}\ \sum_{t\in\mathcal{T}_k,\ v(t)=j}\frac{n_t}{n}\,\Delta i(t)$$
   Reading: average over T trees of the sample-weighted impurity decreases at nodes t whose split variable v(t) is feature j; usually then normalised to sum to 1.
3. $$i_{\mathrm{Gini}}(t)=2p_t(1-p_t)=2\,\mathrm{Var}_t(y)$$
   Reading: for 0/1 labels with share $p_t$ of ones, Gini impurity is twice the within-node variance, so Gini-based and variance-based splits and normalised importances coincide (the example uses variance).
4. $$|t_j|=\frac{|\hat\beta_j|}{\widehat{\mathrm{SE}}(\hat\beta_j)}$$
   Reading: coefficient size relative to its estimated standard error (Molnar ch. 6).
5. $$I_j=L\big(\text{predictions without the information in }x_j\big)-L\big(\text{original predictions}\big)$$
   Reading: the common template of performance-based importance; methods differ in how "without" is done (permute vs refit) and on which data L is measured.

## Worked example (`example.py`, output in `example.stdout.txt`)

Original synthetic data, numpy only, seed 17, about 1 s. Own CART-style trees with variance impurity (equivalent to Gini for 0/1 labels), minimum leaf size 5 unless stated; forests use bootstrap samples and a random subset of features at each split. The design mirrors the idea of Strobl et al.'s study with its own numbers.

**Part 1 (null case):** n = 120, four features independent of y ~ Bernoulli(0.5): continuous, 20 levels, 4 levels, 2 levels; 200 data sets, one fully grown tree each. Mean normalised impurity share: **0.554, 0.275, 0.116, 0.056**. (If unbiased: 0.25 each.)

**Part 2 (weak binary signal):** n = 300; signal x_b ∈ {0,1} with P(y=1) = 0.7 vs 0.3; noise: continuous, 20 levels, binary.
- forest (100 trees, 2 of 4 features per split, min leaf 5): **0.312, 0.399, 0.242, 0.048** — the continuous noise feature ranks first.
- same with min leaf 40: **0.702, 0.139, 0.137, 0.023** — shallower trees, less room for chance splits.
- linear probability model (OLS on 0/1 y) with standardized features: coefficients **0.194, −0.007, −0.045, 0.011**; |t| **7.252, 0.267, 1.679, 0.407** — the signal clearly first.

**Part 3 (correlated features):** n = 500; y = x1 + 0.5 x2 + N(0, 0.5²); x1 copy = x1 + N(0, 0.1²); correlation **0.996**.
- without copy: OLS coefficients **0.961, 0.481**, |t| **45.150, 22.144**; forest share (1 feature per split) **0.746, 0.254**.
- with copy: OLS coefficients **1.107, 0.481, −0.146**, |t| **4.871, 22.137, 0.642**; forest share **0.415, 0.188, 0.397**.
- bootstrap (200) SD of OLS coefficients with copy: **0.225, 0.023, 0.223**; SD of the sum x1 + copy: **0.022**.
- Reading: the information in x1 is split between two columns. OLS keeps the sum (1.107 − 0.146 = 0.961) stable but each part is unstable, and |t| of x1 collapses from 45.15 to 4.87 while the copy looks insignificant (0.64). The forest splits x1's share roughly in half (0.415 + 0.397 = 0.812, vs 0.746 alone; x2's share drops to 0.188 partly because with one feature tried per split x2 is offered only a third of the time).

## Exercises (with worked answers)

1. **Understanding.** In Part 1 no feature is related to y, yet the continuous feature gets 55% of the impurity importance. Why?
   *Answer:* A split is chosen as the best over all cut points. With 120 distinct values the continuous feature offers more than 100 allowed cut points at the root (119 minus those excluded by the minimum leaf size of 5); the binary feature offers 1. More candidates mean a larger best-by-chance impurity decrease (Strobl's multiple-testing argument, S pp. 14–15). Impurity importance sums these training-data decreases, so noise with many cut points accumulates credit: 0.554 vs 0.056.
2. **Hand calculation.** A node holds 100 of 400 training samples, 50 positives. A split on feature A sends 40 samples (30 positive) left and 60 (20 positive) right. Compute the Gini decrease and the node's contribution n_t/n·Δi. If all other splits in the tree add 0.0625 in total (all on feature B), what is A's normalised importance?
   *Answer:* Parent: 2·0.5·0.5 = 0.5. Left p = 0.75: 2·0.75·0.25 = 0.375. Right p = 1/3: 2·(1/3)(2/3) = 0.4444. Weighted children: 0.4·0.375 + 0.6·0.4444 = 0.15 + 0.2667 = 0.4167. Δi = 0.0833. Contribution: (100/400)·0.0833 = 0.0208. Share: 0.0208 / (0.0208 + 0.0625) = 0.25.
3. **Boundary / counterexample.** "x1's coefficient has |t| = 4.87 and its near copy only 0.64, so the copy is irrelevant and x1 matters much less than x2 (|t| 22.1)." Refute.
   *Answer:* Without the copy x1 has |t| = 45.15, twice x2's. The two columns are correlated 0.996, so the model cannot tell them apart: each coefficient has bootstrap SD about 0.22, while their sum has SD 0.022. Importance is shared, not absent (M ch. 6; SKP §5.2.3). Group the correlated pair, or report the importance of the pair.
4. **Evidence judgment.** A report shows random-forest Gini importances: "customer ID number" (unique per row) is the top feature, ahead of a binary "has a contract" flag. What do you conclude and what would you check?
   *Answer:* Probably an artefact: an ID has the highest cardinality, and impurity importance favours high-cardinality features and is computed on training data (SKE, SKP §5.2.2; S). Part 2 shows the pattern: continuous noise 0.399 above the real binary signal 0.312. Check held-out performance-based importance (`permutation-importance`) with repeats, a model with larger leaves (Part 2: signal 0.702), and drop the ID or test it with LOFO. A coefficient view (|t| 7.25 vs ≤ 1.68 in Part 2) can also help when a linear model is adequate.
5. **Transfer / method choice.** Which importance notion fits each question? (a) "Can we stop paying for sensor 7 and retrain without it?" (b) "What does our deployed model rely on?" (c) "Which inputs of our fitted linear risk model carry the most weight?"
   *Answer:* (a) Drop-and-refit (LOFO): it measures what the learner loses when the feature is removed, conditional on the others (M ch. 24); check correlated sensors jointly. (b) Performance-based importance of the fixed model on held-out data, e.g. permutation importance with repeats (SKP §5.2), not training impurity. (c) Standardized coefficients and |t| (M ch. 6), with a caution that correlated inputs split and destabilise them (Part 3).

## Chinese terminology

| English | Chinese | note |
|---|---|---|
| feature importance (global) | （全局）特征重要性 | catalogue |
| variable importance | 变量重要性 | |
| impurity-based importance / mean decrease in impurity (MDI) | 基于不纯度的重要性 / 平均不纯度减少量（MDI） | random-forests uses 不纯度减少量 |
| Gini importance / Gini impurity | 基尼重要性 / 基尼不纯度 | |
| permutation importance | 置换重要性 | as in random-forests |
| leave one feature out (LOFO) / drop-column | 留一特征（LOFO） / 删列重训 | |
| selection frequency | 选中频率 | |
| cardinality / high-cardinality | 基数 / 高基数 | random-forests uses 高基数 |
| cut point | 切分点 | |
| multiple testing | 多重检验 | |
| model-specific / model-agnostic | 模型特定 / 模型无关 | |
| coefficient / standardized coefficient | 系数 / 标准化系数 | |
| t-statistic / standard error | t 统计量 / 标准误 | |
| linear probability model | 线性概率模型 | |
| held-out data / training data | 留出数据 / 训练数据 | |
| bootstrap / subsampling without replacement | 自助抽样（bootstrap） / 无放回子抽样 | |
| correlated features | 相关特征 | |
| conditional / marginal | 条件的 / 边际的 | |
| out-of-bag | 袋外 | as in bagging aliases |

## Pitfalls for the writer

- The random-forests article already computes MDI on a forest; link it and do not re-derive forest mechanics.
- Breiman's January 2001 manuscript describes the permutation-style ("noising") measure, not Gini importance; do not attribute impurity importance to that manuscript.
- Strobl's results are for R's randomForest (CART trees) vs cforest in their design; quote the qualitative findings; do not invent numbers from figures (only design numbers: n = 120, categories 2/4/10/20, relevance 0.05–0.2, 1000 runs, 0.632 n).
- "Unbiased" for permutation importance in Strobl refers to the mean in their null case; its variance still depends on cardinality. Details belong to `permutation-importance`.
- The Strobl et al. 2008 conditional-importance paper is cited only via Molnar.
- Importance is model- and data-dependent and not causal; a low score can mean redundancy, not irrelevance.
- Example: one data set per part except Part 1 (200 sets); the forest is a simplified own implementation (variance impurity, minimum leaf 5, no out-of-bag step); the linear probability model is used only for its |t| ranking, not as a good classifier.
