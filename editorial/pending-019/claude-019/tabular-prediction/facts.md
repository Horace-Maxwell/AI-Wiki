# tabular-prediction — fact sheet (batch 019)

## Scope

**This article answers:** what tabular prediction is (learning a target from rows of records whose columns are heterogeneous features: numbers, categories, counts, dates); why gradient-boosted decision trees remain strong default baselines; what Grinsztajn et al. found about why (irregular target functions, uninformative features, non-rotation-invariant data); what Shwartz-Ziv and Armon found when re-testing deep tabular models on new datasets; how TabPFN replaces per-dataset training with a pre-trained Transformer doing in-context prediction on small datasets; how to prepare feature types and validate without leakage; and what benchmarks show and do not show. A synthetic from-scratch comparison (logistic regression, small MLP, gradient-boosted stumps) reproduces the qualitative patterns.

**Neighbouring topics (catalogue IDs):**
- Published, link: `gradient-boosting` (the algorithm; do not re-derive), `xgboost`, `lightgbm`, `catboost` (ordered target statistics for categories), `decision-trees`, `random-forests`, `logistic-regression`, `multilayer-perceptron`, `data-leakage`, `cross-validation`, `hyperparameter-search`, `in-context-learning`, `transformer`, `structural-causal-models`, `feature-importance`, `calibration-metrics`, `imbalanced-learning`, `benchmark-design`, `embedding-layers`.
- Batch-019 siblings, unpublished, inline code: `application-selection`, `fraud-detection`, `credit-modeling`, `demand-forecasting`, `time-series-forecasting`.

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `grinsztajn-tabular-trees-2022-scoped-019` (new) | Grinsztajn, Oyallon, Varoquaux, "Why do tree-based models still outperform deep learning on tabular data?", arXiv:2207.08815v1 (18 Jul 2022; page header "Preprint. Under review."). pdftotext; read pp. 1–9 in full (abstract, §§1–6, Fig. 1–6 captions) and appendix A.1 intro, A.2.1, A.2.2 opening, A.4.1–A.4.3. Not read: other appendix sections, figure values (plots not readable as text), dataset list details. |
| `shwartz-ziv-tabular-2021-scoped-019` (new) | Shwartz-Ziv, Armon, "Tabular Data: Deep Learning is Not All You Need", arXiv:2106.03253v2 (23 Nov 2021); later published in Information Fusion 81:84–90 (2022) per the TabPFN reference list (journal version not read). pdftotext; read pp. 1–9 (abstract, §§1–4, Tables 1–3, Fig. 1–2 captions). Not read: appendix B search spaces, references. |
| `hollmann-tabpfn-2023-scoped-019` (new) | Hollmann, Müller, Eggensperger, Hutter, "TabPFN: A Transformer That Solves Small Tabular Classification Problems in a Second", ICLR 2023, arXiv:2207.01848v6 (16 Sep 2023). pdftotext; read pp. 1–11 (abstract, §§1–8, Table 1, Fig. 1–5 captions) and Appendix A (limitations). Not read: Appendix B onward (per-dataset results, ablations, B.3 inductive-bias analyses). |

## Key claims

1. Tabular data are rows (samples) sharing the same columns (features); it is the most common data type in real applications, used in medicine, finance, manufacturing and relational-database applications. [shwartz-ziv §1]
2. Shwartz-Ziv and Armon list challenges for deep networks on tabular data: lack of locality, missing values, mixed feature types (numerical, ordinal, categorical), and no prior knowledge of structure. [shwartz-ziv §1]
3. Grinsztajn et al. built a benchmark of 45 datasets from varied domains with selection criteria: heterogeneous columns, d/n below 1/10, i.i.d. (no time series), real-world, at least 4 features and 3,000 samples, not too easy, not deterministic. [grinsztajn §3.1]
4. "Not too easy" means removing datasets where default logistic (or linear) regression is within 5% (relative) of both a default ResNet and default HistGradientBoosting. [grinsztajn §3.1]
5. To isolate side issues they truncated training sets to 10,000 rows, removed missing data, balanced classes, dropped categorical features with more than 20 values, and removed numerical features with fewer than 10 unique values. [grinsztajn §3.2]
6. They ran about 400 random-search iterations per dataset and model, re-shuffled 15 times, starting from defaults; total about 20,000 compute hours, raw results shared. [grinsztajn §3.3, abstract]
7. Preprocessing: features Gaussianized with a quantile transformer for neural networks; heavy-tailed regression targets log-transformed; one-hot encoding for models without native categorical support. [grinsztajn §3.5]
8. Result: tree-based models (random forest, gradient-boosted trees, XGBoost) beat the deep models (MLP, ResNet, FT-Transformer, SAINT) for every random-search budget on medium-sized data (~10K samples), even before counting their speed. [grinsztajn abstract, §4.2]
9. Categorical variables are not the main weakness of neural networks: the gap narrows on numerical-only data but most of it remains. [grinsztajn §4.2]
10. Finding 1: smoothing the training target with a Gaussian kernel hurts trees markedly but barely affects neural networks, suggesting real targets are irregular and networks are biased toward smooth solutions. [grinsztajn §5.2]
11. Finding 2: removing up to half of features (least important by random-forest importance) barely hurts a gradient-boosted tree; removing uninformative features narrows the MLP/ResNet gap and adding Gaussian noise features widens it. [grinsztajn §5.3]
12. Finding 3: MLPs are rotationally invariant learners; randomly rotating the data reverses the ranking, putting networks above trees; tabular columns carry individual meaning (age, weight) that rotation mixes. [grinsztajn §5.4]
13. Grinsztajn et al. cite Ng (2004): any rotationally invariant procedure has worst-case sample complexity growing at least linearly in the number of irrelevant features. [grinsztajn §5.4]
14. Their stated open questions: other inductive biases, very small or very large datasets, best handling of missing data and high-cardinality categoricals. [grinsztajn §6]
15. Shwartz-Ziv and Armon compared XGBoost with four deep tabular models (TabNet, NODE, DNF-Net, 1D-CNN) on 11 datasets, nine from those models' own papers, with HyperOpt Bayesian search for 1,000 steps per dataset. [shwartz-ziv §2.1, §3.1]
16. Deep models usually did worse on datasets not in their original paper; XGBoost beat the deep models on 8 of 11 datasets. [shwartz-ziv §3.2]
17. Average relative performance deterioration on unseen datasets (Table 3, lower is better): ensemble of deep models with XGBoost 2.32%, simple ensemble 3.15%, XGBoost 3.34%, deep ensemble without XGBoost 6.91%, 1D-CNN 7.56%, TabNet 10.51%, DNF-Net 11.96%, NODE 14.21%. (The prose rounds some differently, e.g. XGBoost 3.4%.) [shwartz-ziv §3.2, Table 3]
18. Their suggested reasons: selection bias in which datasets each paper reported, and unequal hyperparameter tuning. XGBoost also needed far fewer tuning iterations. [shwartz-ziv §3.2]
19. Grinsztajn et al. note that most tabular datasets online are small, making evaluation noisy, and that unequal tuning effort adds to unreplicability. [grinsztajn §1]
20. TabPFN is a Transformer pre-trained once, offline, on synthetic datasets from a prior; at use it takes the training set and test points as one input and predicts the whole test set in one forward pass, with no gradient updates (in-context learning). [hollmann abstract, §2]
21. Training minimises cross-entropy on held-out points of synthetic datasets, which approximates the Bayesian posterior predictive distribution for that prior. [hollmann §2, Eq. 2]
22. The prior mixes structural causal models and Bayesian neural networks with a preference for simple structures. [hollmann §4]
23. Prior-fitting: a 12-layer Transformer, 18,000 batches of 512 synthetic datasets, 20 hours on 8 GPUs. [hollmann §3]
24. Scope: up to 1,000 training samples, 100 purely numerical features without missing values, 10 classes. [hollmann abstract, §1]
25. On 18 such OpenML-CC18 datasets (50/50 splits, 5 repetitions), TabPFN beat tuned boosted trees and matched AutoML systems given an hour; mean ROC AUC (OVO) 0.932 without ensembling and 0.934 with, vs 0.92–0.924 for LightGBM, CatBoost, XGBoost, 0.929 Auto-sklearn 2.0, 0.93 AutoGluon (Table 1). [hollmann §5.2, Table 1]
26. Reported speed-ups: 230× on CPU and 5,700× on GPU, comparing against the strongest baselines at five minutes. [hollmann abstract, §5.2]
27. No method, TabPFN included, is best on every dataset; TabPFN is weaker with categorical features or missing values. [hollmann §5.2]
28. Limits: runtime and memory scale quadratically with the number of training samples; the fitted model cannot exceed 100 features or 10 classes; the prior ignored many uninformative features, so adding them degrades performance; pure inference can be slower than baselines. [hollmann Appendix A]
29. TabPFN's per-dataset scores correlate less with the strong baselines' scores than those baselines do with each other; the authors average TabPFN and AutoGluon and report that this strongly outperforms all other methods (Table 1: mean AUC 0.934, mean accuracy 0.886 vs 0.879 for TabPFN alone). [hollmann §5.2, Table 1]

## Equations

$$F_m(x)=F_{m-1}(x)+\eta\,h_m(x),\qquad h_m(x)=\begin{cases}a_m & x_{j_m}\le t_m\\ b_m & x_{j_m}>t_m\end{cases}$$

Boosting adds one stump at a time: feature $j_m$, threshold $t_m$, leaf values $a_m,b_m$, learning rate $\eta$; $F$ is the log-odds. (Standard; detail in `gradient-boosting`.)

$$a=-\frac{\sum_{i\in L}g_i}{\sum_{i\in L}h_i+\lambda},\qquad g_i=p_i-y_i,\quad h_i=p_i(1-p_i)$$

Newton leaf value on the left side $L$ for logistic loss with L2 penalty $\lambda$ (same for the right leaf). This is what example.py computes.

$$p(y\mid x,D)\propto\int_{\Phi}p(y\mid x,\phi)\,p(D\mid\phi)\,p(\phi)\,d\phi$$

TabPFN's target: the posterior predictive distribution, averaging over data-generating hypotheses $\phi$ weighted by prior and likelihood of the training set $D$. [hollmann Eq. 1]

## Worked example (example.py, numpy, seed 19 per setting, ~3 s with one BLAS thread)

Synthetic binary classification; 2,000 train / 1,000 validation / 4,000 test rows; features standard normal, standardised with training statistics only. "Irregular" target: log-odds 2·f with f = sign(sin 4x1) + (±1 bump on |x2|<0.6) + steps in x3 + 0.5·x4. "Linear" target: f linear in x1..x4. Extra uninformative Gaussian columns (0, 16, 64). Models from scratch: L2 logistic regression (1,500 GD steps); MLP with one hidden layer of 64 ReLU units, Adam, 400 epochs, best epoch by validation loss; gradient-boosted stumps with 32 quantile bins, Newton leaves, learning rate 0.2, up to 600 rounds, number of rounds chosen on validation log loss. Bayes accuracy uses the true probabilities. Each setting draws its own data, so Bayes accuracy differs slightly. Single seed, not tuned or swept.

Output (test accuracy: logreg, mlp, stumps, bayes, rounds):
- irregular, 0 noise cols: 0.672, 0.788, 0.827, 0.857, 467
- irregular, 16 noise cols: 0.668, 0.680, 0.836, 0.859, 462
- irregular, 64 noise cols: 0.662, 0.630, 0.832, 0.867, 504
- irregular, 16 noise, rotated: 0.668, 0.691, 0.653, 0.859, 146
- linear, 16 noise cols: 0.842, 0.831, 0.836, 0.844, 358

Readings: stumps near Bayes on irregular targets and unaffected by noise columns; MLP falls from 0.788 to 0.630 as 64 noise columns are added; rotation leaves logreg and MLP about the same but drops stumps from 0.836 to 0.653; on a linear target all three are within 0.013 of Bayes and logistic regression is best.

## Exercises

1. (Understanding) Why does rotating the features hurt the stumps but not logistic regression? Answer: a stump splits on one original column; after rotation each column mixes all inputs, so axis-aligned steps no longer match the target's structure. Logistic regression with an L2 penalty fitted from zero is unchanged by an orthogonal rotation of standardised inputs (the decision function is just re-expressed), so its accuracy is the same (0.668 both times).
2. (Hand calculation) Left leaf holds four rows with p = 0.5 each, labels 1, 1, 0, 1; λ = 1; learning rate 0.2. Leaf value and added log-odds? Answer: g = −0.5, −0.5, 0.5, −0.5, sum −1.0; h = 0.25 each, sum 1.0; a = 1.0/(1.0+1) = 0.5; contribution 0.2×0.5 = 0.1.
3. (Boundary/counterexample) Someone concludes from the table that boosted trees always win on tabular data. Counterexample? Answer: on the linear target logistic regression (0.842) beats the stumps (0.836); Grinsztajn et al.'s "not too easy" filter removes datasets where linear models are close, and Shwartz-Ziv and Armon found an XGBoost-plus-deep ensemble best; TabPFN beat tuned GBDTs on small numerical datasets. Benchmarks report averages over chosen datasets.
4. (Transfer/method choice) 600 rows, 30 numeric columns, no missing values, binary target; another case: 2 million rows, high-cardinality categories, missing values. What to try first and how to validate? Answer: small case: a regularised linear model and a gradient-boosted tree baseline, and a pre-trained in-context model like TabPFN is within its stated scope (≤1,000 rows, ≤100 numeric features, ≤10 classes); repeated cross-validation since the test set is small. Large case: outside TabPFN's scope (quadratic cost, no native categories); gradient boosting with native categorical handling (e.g. CatBoost's ordered statistics) or target encoding fitted within folds; a time-based split if rows arrive over time; preprocessing fitted on training folds only.

## Chinese terminology

| English | Chinese |
|---|---|
| tabular data | 表格数据 |
| tabular prediction | 表格数据预测 |
| feature / column | 特征 / 列 |
| heterogeneous features | 异构特征 |
| gradient-boosted decision trees | 梯度提升决策树 |
| stump | 树桩 |
| uninformative feature | 无信息特征 |
| rotation invariance | 旋转不变性 |
| inductive bias | 归纳偏置 |
| irregular (non-smooth) target function | 不规则（非光滑）目标函数 |
| quantile transform | 分位数变换 |
| one-hot encoding | 独热编码 |
| high-cardinality categorical | 高基数类别特征 |
| random search | 随机搜索 |
| in-context learning | 上下文学习 |
| prior-data fitted network | 先验数据拟合网络 |
| posterior predictive distribution | 后验预测分布 |
| structural causal model | 结构因果模型 |
| Bayes accuracy | 贝叶斯准确率 |
| validation set | 验证集 |

## Pitfalls for the writer

- Grinsztajn's claims are about medium-sized data (~10K training rows) under their filters (no missing data, ≤20 categories, not-too-easy datasets); do not generalise to all tabular data.
- Grinsztajn v1 is a preprint ("under review"); cite as arXiv 2022, not a venue.
- Shwartz-Ziv numbers: use Table 3 values; note text rounding differences.
- TabPFN numbers are for 18 small numerical datasets; the 230×/5,700× speed-ups compare with baselines at five minutes. Later TabPFN versions exist but were not read: do not describe them.
- The toy is one seed and synthetic; it mimics the qualitative findings, it does not replicate the benchmarks.

## Checker corrections (independent check, 2026-12-04)

- Claim 23 / pitfall on "millions": TabPFN Appendix E.3 states the total directly: 18,000 steps with batch size 512, i.e. 9,216,000 synthetic datasets. The article cites Appendix E.3 for this count.
- Claim 29: the authors' wording is that averaging TabPFN and AutoGluon "strongly outperforms all other methods" (§5.2). In Table 1 this entry ties TabPFN on mean ROC AUC (0.934) and leads on mean accuracy (0.886 vs 0.879), mean cross-entropy (0.711 vs 0.716) and mean ranks. The correlation statement is about per-dataset normalized ROC AUC scores, not errors as such.
- Claim 18: the fewer-iterations result is plotted for one dataset (Shrutime, Fig. 2).
- Bayes accuracy in the toy is the best achievable in expectation; on a finite test set a model could exceed it by chance.
