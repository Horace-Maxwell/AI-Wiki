# interpretable-models — research fact sheet (batch 017)

Catalogue: `interpretable-models|可解释模型|Interpretable models` (`src/data/catalogue.txt` line 830, interpretability group).
Researched 2026-12-03 by a Claude research-and-writing subagent. Fact cutoff 2026-09-04. Sources 2012–2025 (book repo HEAD dated 2026-07-07); nothing after the cutoff.

## Scope

**This article answers:** what "interpretable" means and why the word is slippery (Lipton's transparency vs post-hoc split; Doshi-Velez & Kim's definition, the "incompleteness" argument and the three evaluation levels); the main families of intrinsically interpretable models (sparse linear and logistic models and integer scoring systems; decision trees, rule lists and decision sets; generalized additive models); how sparsity and model size are traded against training error (Rudin's eq. (1)); the accuracy–interpretability debate (Rudin 2019: often no real trade-off on structured data with meaningful features, Rashomon-set argument; Lou et al. 2012: GAMs sit between linear models and full-complexity models, closer to the latter, but cannot capture interactions); and the limits (interpretable ≠ causal, coefficients fragile to feature choice, greedy trees unstable, hard optimisation, Rashomon effect).

**Belongs to neighbours (link or inline code, do not re-teach):**
- `linear-regression`, `logistic-regression`, `lasso`, `regularization`, `decision-trees`, `cart`, `random-forests`, `gradient-boosting`, `generalized-linear-models`, `knn` (published) — mechanics of fitting.
- `feature-importance` (sibling, this batch) — global importance scores (coefficients, impurity importance, model-agnostic families).
- `permutation-importance`, `partial-dependence`, `lime`, `shap`, `integrated-gradients`, `saliency-maps` (batch 017, unpublished) — post-hoc explanation methods; inline code only.
- `correlation-causation` (published) — why model coefficients are not causal effects.

## Kind and level
- kind: `concept`
- level: `intermediate`

## Sources actually read

| id | what |
|---|---|
| `rudin-stop-explaining-2019-scoped-017` | C. Rudin, "Stop Explaining Black Box Machine Learning Models for High Stakes Decisions and Use Interpretable Models Instead", arXiv:1811.10154v3 (22 Sep 2019), 20 pp. Read the whole main text pp. 1–15 (abstract, §1, §2 (i)–(v), §3 (i)–(iii), §4, §5 Challenges 1–3, discussion, Rashomon-set argument, §6 conclusion) and appendices A–D pp. 19–20. Reference list skimmed only. The journal version (Nature Machine Intelligence 1:206–215, May 2019, per the arXiv record) was NOT read; cite the arXiv page numbers. |
| `lipton-mythos-interpretability-2016-scoped-017` | Z. C. Lipton, "The Mythos of Model Interpretability", arXiv:1606.03490v3 (6 Mar 2017; presented at the 2016 ICML Workshop on Human Interpretability, WHI 2016), 9 pp. Read all of §§1–5 (pp. 1–5). Cited by section. Any later expanded version was NOT read (a 2018 expanded version is commonly cited but was not opened or verified here). |
| `doshi-velez-kim-rigorous-2017-scoped-017` | F. Doshi-Velez & B. Kim, "Towards A Rigorous Science of Interpretable Machine Learning", arXiv:1702.08608v2 (2 Mar 2017), 13 pp. Read pp. 1–9 (intro, Fig. 1, §1 definition, §2 incompleteness, §3.1–3.3 evaluation taxonomy, §4.1–4.3 open problems including global vs local and cognitive chunks). NOT read: rest of §4.3 after "Uncertainty and stochasticity", §5 recommendations, references. |
| `lou-caruana-gehrke-gam-2012-scoped-017` | Y. Lou, R. Caruana & J. Gehrke, "Intelligible Models for Classification and Regression", KDD 2012 (Beijing), author PDF from cs.cornell.edu, 9 pp. Read abstract, §1 (eq. (1), Examples 1–2, Tables 1–2), §2 (shape functions; least squares, gradient boosting, backfitting), start of §3, the summary of results in §4 (points on full-complexity models, 2–4 leaves, bagging inside boosting) and §5 discussion paragraph on interactions. NOT read in detail: §3 dataset details, §4 per-dataset tables, §5.1 bias–variance analysis, §6 related work. |
| `molnar-iml-3rd-2025-scoped-017` | C. Molnar, *Interpretable Machine Learning: A Guide for Making Black Box Models Explainable*, 3rd ed. (2025), web version at christophm.github.io/interpretable-ml-book, read 2026-12-03; book repository HEAD commit 8f470c8 dated 2026-07-07 (before the cutoff). For this topic read ch. 2 "Interpretability" (definitions, why/when needed, human-friendly explanations), ch. 4 "Methods Overview" (by design vs post hoc, scope of interpretability, Rashomon, "the lines are blurred"), ch. 6 "Linear Regression" sections on feature importance, weight/effect plots and sparse models (Lasso), ch. 8 "GLM, GAM and more" (assumptions, interactions, GAM section), ch. 9 "Decision Tree" (whole), ch. 10 "Decision Rules" (intro, lists vs sets, OneR). Not read: ch. 7, 11, other chapters. Web chapters have no page numbers; cited by chapter and section heading. |

Not read (do not cite as read): CORELS paper (Angelino et al.), RiskSLIM (Ustun & Rudin), ProtoPNet (Chen et al.), Caruana et al. 2015 (GA2M / pneumonia), Hastie & Tibshirani GAM book, Breiman CART 1984, Holte 1993, Miller 2019, Biran & Cotton 2017, Kim et al. 2016, Semenova et al. on Rashomon sets, the DARPA XAI announcement, the ProPublica COMPAS analysis.

## Key claims

Abbreviations: R = Rudin (arXiv v3 page); L = Lipton (section); DK = Doshi-Velez & Kim (section/page); LCG = Lou, Caruana & Gehrke (section/table); M = Molnar 3rd ed. (chapter).

**What "interpretable" means**
1. DK define interpretability in ML as the ability to explain or to present in understandable terms to a human, and say a formal definition of explanation remains elusive. [DK §1 p. 2]
2. DK argue the need for interpretability comes from incompleteness in the problem formalization (e.g. safety, ethics, mismatched objectives), which they distinguish from uncertainty that can be quantified; systems with no significant consequences or well-validated tasks (ad servers, postal code sorting, aircraft collision avoidance) may not need it. [DK §2 p. 3]
3. DK propose three evaluation levels: application-grounded (real humans, real tasks), human-grounded (real humans, simplified tasks such as forward simulation, counterfactual simulation, binary forced choice), functionally-grounded (no humans, a formal proxy such as sparsity). [DK Fig. 1 p. 2; §§3.1–3.3 pp. 4–6]
4. DK: functionally-grounded evaluation is most appropriate once a model class or regularizer has already been validated, e.g. by human-grounded experiments. [DK §3.3 p. 5]
5. DK distinguish global interpretability (patterns in general) from local (reasons for one decision), and call the basic units of an explanation "cognitive chunks". [DK §4.2 p. 7; §4.3 p. 8]
6. L: papers give diverse and sometimes non-overlapping motivations — trust, causality, transferability, informativeness, fair and ethical decision-making — so interpretability "is not a monolithic concept". [L §1, §§2.1–2.5]
7. L: the demand for interpretability arises when the formal objective (test-set performance) does not match real-world costs. [L §2 intro]
8. L sorts properties into transparency (how does the model work?) and post-hoc interpretability (what else can it tell me?). Transparency has three levels: simulatability (whole model), decomposability (each part), algorithmic transparency (training algorithm). [L §3, §3.1]
9. L: simulatability means a person can take inputs and parameters and step through every calculation in reasonable time; it matches the claim that sparse lasso models are more interpretable than dense ones. For trees, total size can grow much faster than the root-to-leaf path. [L §3.1.1]
10. L: neither linear models, rule-based systems nor decision trees are intrinsically interpretable; high-dimensional linear models, unwieldy rule lists and deep trees can be less transparent than compact neural networks. [L §3.1.1]
11. L: decomposability needs individually meaningful inputs; linear weights can be fragile to feature selection and preprocessing (his example: the sign of the flu–vaccination association can depend on which age and health indicators are included). [L §3.1.2]
12. L: claims about interpretability must fix a definition; post-hoc interpretations can mislead. [L §4.2, §4.4] Linear models are not strictly more interpretable than deep nets. [L §4.1]
13. M quotes two working definitions (Biran & Cotton 2017; Kim, Khanna & Koyejo 2016): the degree to which a human can understand the cause of a decision, and a user being able to correctly and efficiently predict the method's results. [M ch. 2] (Secondary; attribute "as quoted by Molnar".)
14. R: interpretability is domain-specific with no all-purpose definition; usually an interpretable model is constrained in form (sparsity, monotonicity, additivity, causality, physical constraints); for structured data sparsity is often a useful measure. [R §1 p. 1]
15. R: a black box is either too complicated for a human to comprehend or proprietary (or both). [R §2 p. 2; App. A p. 19]

**Model families**
16. M: interpretability by design means the algorithm restricts its search to interpretable models (linear and logistic regression, GLM/GAM extensions, decision trees, decision rules, RuleFit); post-hoc methods are applied after training and are model-agnostic or model-specific. [M ch. 4]
17. M: scope levels — entirely interpretable (only very sparse linear models or very short trees, if at all), parts interpretable (individual coefficients or rules), predictions interpretable (e.g. the path that led to a tree's prediction). [M ch. 4]
18. Tree prediction: $\hat f(x)=\sum_m c_m \mathbf 1[x\in R_m]$; CART chooses cut-offs minimizing variance (regression) or Gini index (classification); a path reads as conditions joined by AND; a binary tree of depth d has at most 2^d leaves; trees are unstable (small data changes can change the whole tree) and approximate linear relations by step functions. [M ch. 9]
19. Rules: a decision list applies the first matching rule; a decision set is unordered; a default rule makes a list exhaustive; OneR picks one feature and can overfit features with many levels. [M ch. 10]
20. R's eq. (1): minimize training misclassification rate plus λ·size(f) over a family of logical models; λ = 0.01 means one would give up 1% training accuracy to remove one term. [R Challenge 1 p. 10]
21. R: greedy induction (CART, C4.5) is not designed to be optimally sparse; it might use 200 conditions where 5 would give the same accuracy. [R p. 10]
22. R: CORELS solves a special case of (1) for rule lists; the three-rule list in Fig. 3 uses only age, priors and sex and has similar true/false positive/negative rates to the proprietary COMPAS tool (130+ factors) on Broward County, Florida data. [R §3(i) p. 6, Fig. 3, Table 1; p. 10]
23. R: a scoring system is a sparse linear model with integer coefficients (point scores); RiskSLIM solves logistic loss plus λ·(number of nonzero coefficients) with integer coefficients in −10…10; rounding logistic regression coefficients tends not to give accurate models. [R Challenge 2 pp. 11–12]
24. LCG: a GAM has the form g(y) = f1(x1)+…+fn(xn) with link g and "shape functions" fi; it allows arbitrary single-feature shapes but excludes interactions, so each fi can be plotted and read on its own. [LCG §1 eq. (1)]
25. M: GAMs replace βj xj by flexible fj(xj), usually splines; linear effects are a special case. [M ch. 8 "GAMs"] M also notes boosted depth-1 trees give something like a GAM. [M ch. 4 "The lines are blurred"]
26. R Challenge 3: for images, sparsity in pixels makes no sense; prototype networks ("this looks like that") base the class score on similarity to learned prototype parts, so the explanation is the computation. [R pp. 12–13]

**The accuracy–interpretability debate**
27. R: for structured data with meaningful features there is often no significant performance difference between complex classifiers (deep nets, boosted trees, random forests) and simple ones (logistic regression, decision lists) after preprocessing; calling a necessary trade-off a "myth". [R §2(i) p. 2; App. B p. 19]
28. R: the DARPA XAI trade-off figure was not generated from data; in her New York City power-grid project, algorithms on a static dataset differed by at most 1%, and gains came from interpreting and reprocessing data. [R pp. 2–3]
29. R: explanations of black boxes cannot be perfectly faithful (a perfectly faithful one would equal the model); an explanation agreeing 90% with the model is wrong 10% of the time. [R §2(ii) p. 3]
30. R's Rashomon-set argument: data often admit many near-optimal models; a large set probably contains an interpretable one. [R p. 14]
31. R: interpretable models can be costly — constrained problems (e.g. sparsity) are computationally hard in the worst case and need domain expertise. [R §3(ii) p. 8]
32. R proposes, for high-stakes decisions, not deploying a black box when an interpretable model with the same performance exists, or at least requiring organizations to report interpretable baselines. [R §4 p. 9]
33. LCG Table 2 (losses normalized to penalized spline GAMs = 1.00; lower is better): linear/logistic 1.68 regression, 1.22 classification; best GAM (BST-bagTRX) 0.95 and 0.94; random forest 0.88 and 0.80. Best GAMs are much closer to full-complexity models than to linear ones. [LCG §1 Table 2]
34. LCG: full-complexity models such as random forests remain more accurate than any GAM because they model interactions; where interactions matter, models without interaction terms must be less accurate. [LCG §4; §5]
35. L warns that insisting on transparency could clash with improving outcomes; giving up predictive power should be justified. [L §4.3]
36. M: interpretable models give insight into the model; reading them as insight into the data needs the model structure to reflect the world; several equally good models with different interpretations (Rashomon effect) make the choice unclear. [M ch. 4]

## Equations (identical in both languages)

1. $$\min_{f\in\mathcal F}\ \frac{1}{n}\sum_{i=1}^{n}\mathbf{1}\big[f(x_i)\neq y_i\big]+\lambda\,\mathrm{size}(f)$$
   Reading: training error rate plus a price λ per term or leaf (Rudin eq. (1)).
2. $$\min_{w,b}\ \frac{1}{n}\sum_{i=1}^{n}\Big[\log\big(1+e^{z_i}\big)-y_i z_i\Big]+\lambda\sum_{j=1}^{p}|w_j|,\qquad z_i=w^\top x_i+b$$
   Reading: logistic loss with 0/1 labels plus an L1 penalty that sets many weights to exactly 0 (the example's sparse model).
3. $$\hat f(x)=\sum_{m=1}^{M}c_m\,\mathbf{1}\big[x\in R_m\big]$$
   Reading: a tree predicts the constant $c_m$ of the leaf region $R_m$ that contains x (Molnar ch. 9).
4. $$g\big(\mathbb{E}[y\mid x]\big)=\beta_0+f_1(x_1)+f_2(x_2)+\cdots+f_p(x_p)$$
   Reading: GAM — each feature contributes through its own curve; no products of features (Lou et al. eq. (1)).

## Worked example (`example.py`, output in `example.stdout.txt`)

Original synthetic data, numpy only, seed 2019, about 1 s. Accuracy comparisons are on one draw each.

**Part 1 (sparse truth):** 20 standard-normal features, true logit 1.5 x1 − 1.0 x2 + 0.8 x3; train 400, test 5000.
- dense logistic (λ = 0): 20 nonzero weights, test accuracy **0.749**.
- L1 logistic (λ = 0.05, ISTA): **4** nonzero weights (x1 +0.84, x2 −0.42, x3 +0.30, x11 +0.10), accuracy **0.765**.
- 25-nearest-neighbour classifier (black-box stand-in): **0.700**. True model (Bayes rule): **0.777**.
- Reading: the sparse model is as accurate as the dense one here (slightly better), close to the best possible; it kept one noise feature (x11) and shrank the true weights toward 0 (0.84 vs 1.5), so its weights are not the true effects.

**Part 2 (rule-shaped truth):** y = 1 iff x1 > 0.5 and x2 > 0, 10% labels flipped; 5 features; train 1000, test 5000.
- learned depth-2 tree rules: IF x1 ≤ 0.42 AND x5 ≤ 0.89 → 0.08; IF x1 ≤ 0.42 AND x5 > 0.89 → 0.17; IF x1 > 0.42 AND x2 ≤ −0.00 → 0.13; IF x1 > 0.42 AND x2 > −0.00 → 0.84.
- tree: 4 leaves, test accuracy **0.885**; logistic regression without interaction terms **0.817**; 25-NN **0.828**. (Bayes accuracy for 10% flips is 0.90.)
- Reading: the tree recovers the rule (thresholds 0.42 and about 0) and is the most accurate; the greedy algorithm also spent one split on noise x5, which does not change any prediction (both leaves below 0.5).

**Part 3 (additive truth):** y = 2 sin(1.5 x1) + x2² + 0.5 x3 + N(0, 0.5²), x ~ U(−2, 2), 5 features (x4, x5 noise); train 1000, test 2000; additive model by backfitting with 16 equal bins per feature (piecewise-constant shape functions, 20 sweeps).
- test R²: linear regression **0.417**, additive model **0.912**, 25-NN regression **0.742**.
- fitted shape of x2 at bins centred −1.875, −0.125, 1.875: **+2.03, −1.29, +2.24** (true x2² minus its mean 4/3: +2.18, −1.32, +2.18).
- range of the noise shapes x4, x5: **0.25, 0.30**.
- with an added interaction 1.5 x1 x2: linear **0.220**, additive **0.414**, 25-NN **0.770**.
- Reading: when the truth is additive, the GAM beats both the linear model and the black-box stand-in, and its shape for x2 recovers the parabola; once an interaction is added, the additive model loses most of its edge and the flexible model wins (Lou et al.'s limitation). Noise shapes are not exactly flat (ranges 0.25–0.30): a reader must not over-read small wiggles.

## Exercises (with worked answers)

1. **Understanding.** Lipton lists three kinds of transparency. Classify: (a) a 3-leaf tree a clerk can follow by hand; (b) a 300-feature linear model whose features are anonymous hashes; (c) a convex logistic regression that always converges to the same solution.
   *Answer:* (a) simulatable (and decomposable if the features are meaningful); (b) neither simulatable (too big) nor decomposable (inputs not meaningful), though algorithmically transparent if fitted by least squares; (c) algorithmic transparency (L §3.1.3: unique solution, known error surface). So "linear" alone does not guarantee interpretability (L §4.1).
2. **Hand calculation.** Using eq. (1) with λ = 0.01: model A is a rule list with 3 rules and training error 0.320; model B has 8 rules and error 0.300; model C has 1 rule and error 0.345. Which minimises the objective? What λ would make A and B tie?
   *Answer:* A: 0.320 + 0.03 = 0.350; B: 0.300 + 0.08 = 0.380; C: 0.345 + 0.01 = 0.355. A wins. A and B tie when 0.320 + 3λ = 0.300 + 8λ, i.e. λ = 0.004: B's 5 extra rules buy 2 points of error, 0.4 point each.
3. **Boundary / counterexample.** "GAMs are always as good as black boxes, so always use a GAM." Refute with the example.
   *Answer:* In Part 3 with an interaction 1.5 x1 x2 the additive model's test R² falls to 0.414 while 25-NN reaches 0.770; LCG (§4) state that models without interaction terms must be less accurate where interactions matter. Rudin's claim is that an equally accurate interpretable model *often* exists for structured data with meaningful features, not always, and finding it may need a richer interpretable class (e.g. selected pairwise interactions, LCG §5) or a rule-based model.
4. **Evidence judgment.** In Part 1 the sparse model gives x1 a weight of +0.84. A colleague reports "increasing x1 by one unit raises the log-odds by 0.84". Is that right?
   *Answer:* As a description of the fitted model, yes. As a statement about the world, no: the L1 penalty shrinks weights (the truth is 1.5), the model kept a noise feature x11, and Lipton's decomposability caveat says weights depend on which other features are included (L §3.1.2). An interpretable model describes what the model computes; causal claims need causal assumptions (see `correlation-causation`).
5. **Transfer / method choice.** A hospital wants a bedside risk score that nurses compute by hand from about five yes/no findings. Which interpretable family, and how would you check it is interpretable enough?
   *Answer:* A scoring system (sparse linear model with small integer points, R Challenge 2) or a short rule list; both are simulatable. Fit with an explicit sparsity price (eq. (1) or the RiskSLIM-style objective) rather than rounding a logistic regression (R says rounding tends to lose accuracy). Compare held-out accuracy with a flexible baseline. Check interpretability with a human-grounded test, e.g. nurses forward-simulating the score on cases (DK §3.2), and in the end an application-grounded test.

## Chinese terminology

| English | Chinese | note |
|---|---|---|
| interpretable model | 可解释模型 | catalogue |
| interpretability / explainability | 可解释性 / 可说明性 | say 可解释性; mention "explainable ML" as 事后解释方法 |
| intrinsically interpretable / interpretable by design | 内在可解释 / 按设计可解释 | |
| black box | 黑箱 | used in agent-planning, finite-differences |
| post-hoc explanation | 事后解释 | |
| transparency / simulatability / decomposability / algorithmic transparency | 透明性 / 可模拟性 / 可分解性 / 算法透明性 | |
| sparse linear model / sparsity | 稀疏线性模型 / 稀疏性 | |
| L1 penalty / lasso | L1 惩罚 / Lasso | as in lasso |
| scoring system / point score | 评分系统 / 分值 | |
| decision tree / leaf / depth | 决策树 / 叶节点 / 深度 | as in decision-trees |
| rule list / decision list / decision set / default rule | 规则列表 / 决策列表 / 决策集 / 默认规则 | |
| generalized additive model (GAM) / shape function / link function | 广义加性模型（GAM） / 形状函数 / 连接函数 | |
| backfitting | 回代拟合（backfitting） | |
| interaction | 交互作用 | |
| Rashomon set / effect | 罗生门集合 / 罗生门效应 | |
| application-/human-/functionally-grounded evaluation | 基于应用的 / 基于人的 / 基于功能的评估 | |
| forward simulation | 前向模拟 | |
| cognitive chunk | 认知块 | |
| high-stakes decision | 高风险决策 | |
| nearest neighbour | 最近邻 | as in knn |

## Pitfalls for the writer

- Rudin says the trade-off is *often* absent for structured data with meaningful features; she does not say interpretable models always match black boxes, and she grants that computer vision is harder. Keep "often" and the data condition.
- The CORELS/COMPAS comparison is Rudin's report (similar error rates on Broward County data); we did not read the CORELS paper or the data. Do not give accuracy numbers.
- Lipton's arXiv v3 (2017) was read; cite as "Lipton (arXiv 2016, v3 2017)". The brief's "Lipton 2018" presumably refers to a later expanded version, which was not opened; the article does not mention it.
- Rudin was read as arXiv v3; do not cite journal page numbers.
- The two Molnar-quoted definitions are second-hand.
- LCG Table 2 numbers are normalized average losses (lower is better), relative to P-LS/P-IRLS, over their datasets; not accuracies.
- Interpretable ≠ causal ≠ correct: interpretable models show what the model computes. Exercise 4.
- Example: one random draw per part; small accuracy gaps (0.749 vs 0.765) are not meaningful; the 25-NN classifier is a stand-in for a flexible model, not a deep network; the GAM is a crude binned backfitting fit, not the LCG methods.
- The tree printed "x2 ≤ −0.00": the threshold is a tiny negative number rounded; say "about 0".
