# partial-dependence — research fact sheet (batch 017)

Catalogue: `partial-dependence|部分依赖图|Partial dependence plots` (`src/data/catalogue.txt` line 833, interpretability group).
Researched 2026-12-03 by a Claude research-and-writing subagent. Fact cutoff 2026-09-04. Sources 1999–2021 plus the Molnar web book (repo HEAD 8f470c8 of 2026-07-07); nothing after the cutoff.

## Scope

**This article answers:** what a partial dependence plot (PDP) shows (the average prediction when one or two features are set to a value for every row) and where it came from (Friedman's gradient boosting paper, §8.2); when it is a complete description (additive or multiplicative dependence) and why Friedman averaged over the marginal rather than the conditional distribution; individual conditional expectation (ICE) curves, the PDP as their average, centered and derivative ICE, and how ICE reveals interactions a flat PDP hides and marks extrapolation; the correlated-feature problem (the PDP averages predictions at combinations that never occur, so flexible models extrapolate); marginal (M) plots and their omitted-variable problem; accumulated local effects (ALE) — local differences inside the data, accumulated and centered — their estimator, additive recovery, cost, and how to read them; and the limits (model effects, not causal effects in the world; at most two features; rug plots; heterogeneity).

**Belongs to neighbours (link or inline code):**
- `permutation-importance` (sibling, this pair) — importance scores; shares the permute-and-predict structure. Inline code.
- `feature-importance`, `interpretable-models` (batch 017 siblings, unpublished) — inline code. GAMs and their shape functions belong to `interpretable-models`.
- `shap`, `lime` (batch 017, unpublished) — inline code.
- `gradient-boosting` (published) — where Friedman introduced PD plots; boosting mechanics not re-taught.
- `knn`, `linear-regression`, `covariance-correlation`, `correlation-causation`, `random-forests` (published) — background.

## Kind and level
- kind: `concept`
- level: `intermediate`

## Sources actually read

| id | what |
|---|---|
| `friedman-gradient-boosting-1999` | (existing repo row, reused unchanged) J. H. Friedman, "Greedy Function Approximation: A Gradient Boosting Machine", manuscript dated 24 Feb 1999 (34 pp., university-hosted). For this topic read §8 intro and §8.2 "Partial dependence plots", manuscript pp. 24–26 (eqs. (45)–(50), the additive/multiplicative completeness remark, the conditional-expectation alternative (49) and why it is rejected, weighted tree traversal, l ≤ 2, diagnostics including evaluating F̂ at a few randomly chosen complement values), and the discussion paragraph on p. 32 (partial dependence with relative importance; usable with any approximation method). Also skimmed §9 headings (Figures 8, 10 captions). The 2001 Annals version was not read. |
| `goldstein-ice-arxiv-2014-scoped-017` | A. Goldstein, A. Kapelner, J. Bleich & E. Pitkin, "Peeking Inside the Black Box: Visualizing Statistical Learning with Plots of Individual Conditional Expectation", arXiv:1309.6392v2 (20 Mar 2014), 22 pp. Read pp. 1–12 (abstract; §1; §2.1–2.2 PDP definition eqs. (1)–(2) and the flat-PDP example eq. (3) with Figure 1; §3.1 ICE procedure; §3.2 c-ICE eq. (4); §3.3 d-ICE eq. (5); §4.1 additivity; §4.2 interactions and region of interaction; §4.3 extrapolation detection, eq. (7) empty quadrant, Figure 9) and §7 discussion (pp. 18–19). NOT read: §5 real data examples beyond Figure captions, §6 visual test (lineup) details, appendices. The journal version (J. Comput. Graph. Stat. 24(1), 2015, as cited by Apley & Zhu's reference list) was not read. |
| `apley-zhu-ale-arxiv-2019-scoped-017` | D. W. Apley & J. Zhu, "Visualizing the Effects of Predictor Variables in Black Box Supervised Learning Models", arXiv:1612.08468v2 (19 Aug 2019), 44 pp. Read pp. 1–9 (summary; §1 with PD eqs. (1)–(2), Figure 1, M plots eqs. (3)–(4), ALE eq. (5), coplots/CORE/ICE remark; §2 Definition 1 eq. (6), Theorem 1 eq. (7), centering eq. (8), Remark 1 additive recovery, Definition 2 opening; §3 estimator eqs. (15)–(16) with quantile bins and Figure 3 caption), pp. 11–13 (§4 Examples 1 and 2), pp. 16–17 (§5.2 wrong and right interpretation, Figure 11), pp. 19–20 (§5.4 computational advantages), p. 21 (§6 conclusions). NOT read: §2 second-order theorem details, §3 second-order estimator, §4 Example 3, §5.1 bike data, §5.3, §5.5, appendices. The journal version (JRSS B, 2020) was not read and is not cited as read. |
| `hooker-mentch-zhou-pap-2021-scoped-017` | (new row shared with `permutation-importance`, identical) G. Hooker, L. Mentch & S. Zhou, arXiv:1905.03151v2 (7 Oct 2021). For this topic read pp. 1–3 (PD and ICE as permute-and-predict methods, definitions, targets integrating over the marginal), pp. 6–8 (Theorem 1 parts 2–3 for linear models; Figure 3 PD/ICE with ρ = 0.9), pp. 9–11 (§4 extrapolation; Figure 6 ICE plots), pp. 16–18 (§6 partial dependence alternatives; §7 conclusions on PD/ICE). |
| `molnar-iml-3rd-2025-scoped-017` | (shared row, copied identically) C. Molnar, *Interpretable Machine Learning*, 3rd ed., web version read 2026-12-03 (repo HEAD 8f470c8, 2026-07-07). For this topic read ch. 19 "Partial Dependence Plot (PDP)" (definition and Monte Carlo estimate, correlated-features warning, categorical features, PDP-based importance, strengths incl. "causal for the model", limitations incl. two-feature maximum, rug, independence assumption, cancelling heterogeneous effects), ch. 13 "Individual Conditional Expectation (ICE)" (definition, c-ICE formula with anchor a, d-ICE, strengths, limitations), ch. 20 "Accumulated Local Effects (ALE)" (motivation, M-plots, the three summaries, estimation with quantile intervals, interpretation, 2D ALE overview, strengths, limitations: local interpretation, Grömping's interaction-plus-correlation remark, number of intervals, no ICE analogue). |

Not read (cite only as reported): Friedman 2001 Annals version; Hastie, Tibshirani & Friedman 2009; Hooker 2007 (functional ANOVA); Zhao & Hastie 2019 (causal interpretation of PDPs); Greenwell et al. 2018 (PDP importance); Grömping 2020; Herbinger et al. (regional effects); Cook 1995 (CORE plots); Plate et al. 2000; the ICEbox and ALEPlot R packages.

## Key claims

Abbreviations: Fr = Friedman 1999 manuscript (page, eq.); G = Goldstein et al. arXiv v2 (page, §); A = Apley & Zhu arXiv v2 (page, §, eq.); H = Hooker et al. arXiv v2 (page); M13/M19/M20 = Molnar chapters.

**Partial dependence**
1. Friedman: graphical renderings of F̂ are limited to low dimension, so view the partial dependence of F̂ on small subsets z_l of the inputs; such plots seldom give a full picture but give clues, especially when F̂ is dominated by low-order interactions. [Fr §8.2 p. 24–25]
2. Definition: fixing the complement z_\l gives a function of z_l (45); if that dependence is not too strong, the average over the marginal density of the complement, F̄_l(z_l) = E_{z\l}[F̂(x)] (46), is a useful summary. [Fr p. 25, eqs. (45)–(46)]
3. If F̂ is additive (47) or multiplicative (48) in z_l and z_\l, the partial dependence fully describes how F̂ varies with z_l. [Fr p. 25]
4. Friedman contrasts (46) with the conditional expectation E_x[F̂(x) | z_l] (49), which also reflects dependencies induced only by associations between z_l and the complement; it would not recover an additive or multiplicative term unless the joint density factorizes (50). [Fr p. 25]
5. For trees, partial dependence can be computed by a weighted traversal without new data; low-cardinality subsets (l ≤ 2) are most useful. As a diagnostic, F̂ can be evaluated at a few randomly selected complement values from the training data and compared with F̄_l to judge how much the dependence on z_l varies. [Fr pp. 25–26]
6. Estimate from data: average the model's predictions over the n observed complement values, f̂_S(x_S) = (1/n) Σ f̂(x_S, x_C,i); the approximation is twofold (model and empirical average). [G §2.2 p. 3, eqs. (1)–(2); A §1 eqs. (1)–(2); M19]
7. Molnar: in the uncorrelated case the PDP shows how the average prediction changes when feature j is changed; the computation intervenes on a feature, so it is causal for the model but not necessarily for the real world (citing Zhao & Hastie 2019). [M19 "Strengths"]
8. Molnar: at most two features can be shown meaningfully; plots without the feature distribution (rug or histogram) invite over-reading of regions with almost no data; heterogeneous effects can cancel and give a flat PDP. [M19 "Limitations"]
9. For a least squares linear model, PD_j(x) = C_j + β̂_j x and each ICE curve is C_ij + β̂_j x: parallel lines. [H Theorem 1 p. 6]

**ICE**
10. ICE plots show one curve per observation: f̂(x_S, x_C,i) as x_S varies with that observation's x_C fixed; the PDP is the average of the N ICE curves. [G §3.1 p. 5; M13; H p. 2]
11. Goldstein's example Y = 0.2X1 − 5X2 + 10X2·1[X3 ≥ 0] + ε with uniform features: the fitted model's PDP for X2 suggests no relation, while ICE curves rise or fall linearly depending on X3. [G §2.2 pp. 4–5, eq. (3), Figures 1–2]
12. Centered ICE (c-ICE) subtracts each curve's value at an anchor x* (minimum or maximum works best), so curves start at 0 and show cumulative effects relative to the anchor; divergence suggests interactions. [G §3.2 pp. 6–7, eq. (4); M13]
13. Derivative ICE (d-ICE): if f̂ = g(x_S) + h(x_C), all derivative curves coincide; spread signals interactions and their region. [G §3.3 p. 7; §4.2 pp. 10–11; M13 notes it is slow and rather impractical]
14. Additive model ⇒ ICE curves are parallel (same shape, level shifts); interaction ⇒ shapes differ; no influence of x_C ⇒ curves coincide. [G §4.1 pp. 9–10; §7 p. 18]
15. Marking each ICE curve at its observed x_S shows which parts are extrapolations; in an example with an empty quadrant (P(X1 > 0, X2 > 0) = 0) a random forest's ICE curves kept rising in the region with no data. [G §4.3 pp. 11–12, eq. (7), Figure 9]
16. ICE inherits the correlation problem: some points on a curve may be invalid under the joint distribution. [M13 "Limitations"] Hooker et al.: ICE plots reflect the underlying relationship reasonably well where the data are, but can be very different outside. [H p. 9]

**Correlated features and extrapolation**
17. Apley & Zhu: PD plots can be erroneous with strongly correlated predictors because they require extrapolation far outside the multivariate envelope of the training data; flexible nonparametric models cannot be expected to extrapolate reliably, while a correctly specified simple parametric model might. [A Summary p. 1; §1 p. 2, Figure 1]
18. Molnar's illustration: the PDP of height at 200 cm averages over a weight distribution that includes weights below 50 kg. [M19 "Limitations"] scikit-learn-free statement from Hooker et al.: PD has the general target ∫ f(x) p_−j(x_−j) dx_−j; permutation-type tools rely on the marginal and evaluate the model where it must extrapolate. [H p. 3]
19. Hooker et al. say restricting ICE to the data-supported range needs an estimate of the conditional distribution, and averaging only the supported parts of ICE curves could be strongly misleading (attributing x2's effect to x1). [H §6 p. 16]
20. Marginal (M) plots average predictions over the conditional distribution, E[f(X) | X_j = x_j]; they avoid extrapolation but mix in the effects of correlated predictors (omitted-variable bias). [A §1 p. 3, eqs. (3)–(4); M20]

**ALE**
21. ALE main effect (differentiable f, d = 2): integrate, from a lower bound up to x_j, the conditional mean of the partial derivative ∂f/∂x_j given X_j = z, then subtract a constant. Averaging local effects over the conditional distribution avoids extrapolation; averaging differences rather than predictions avoids the M-plot bias. [A §1 pp. 3–4, eq. (5); §2 Theorem 1 eq. (7)]
22. General definition: limit of sums of conditional mean finite differences across a partition (6); centered so the effect has mean zero over the marginal of X_j (8). [A §2 pp. 5–6]
23. Additive recovery: if f is additive, both ALE and PD equal the true component up to a constant; ALE and PD can be interpreted in a similar way otherwise. [A Remark 1 p. 6]
24. Estimator: split the range of x_j into K intervals at empirical quantiles; in each interval average f(z_k, x_i,\j) − f(z_{k−1}, x_i,\j) over the observations in it; accumulate (15); subtract the data-weighted mean (16). [A §3 pp. 7–8]
25. Toy examples: (X1, X2) uniform along x2 = x1 with N(0, 0.05²) noise, Y = X1 + X2²; a 100-leaf tree's PD plots were badly off because they used extrapolated predictions in the empty corners, while ALE was close to the true linear and quadratic effects; M plots mixed the two effects. A neural network over 50 replicates gave the same picture. [A §4 pp. 11–13]
26. Interpretation: ALE does not say how the response changes if x_j moves over its whole range with the others fixed (that would leave the data); it pieces together local effects; the global effect may only hold where predictors jointly fall in the data envelope. [A §5.2 pp. 16–17] Molnar: interpretation across intervals is not permissible with strong correlation; the effect is local. [M20 "Limitations"]
27. Cost: ALE needs 2^|J|·n model evaluations; PD needs K^|J|·n; for K = 50, PD main and second-order effects need 25 and 625 times more evaluations. [A §5.4 p. 19; §6 p. 21]
28. Molnar's ALE limitations: no ICE-like individual curves; the number of intervals trades stability against detail; first-order ALE may differ from linear coefficients when features interact and are correlated (citing Grömping 2020). His opinion: prefer ALE over PDP in most situations, since features are usually correlated somewhat. [M20 "Strengths", "Limitations"]

## Equations (identical in both languages)

1. $$\mathrm{PD}_S(x_S)=\mathbb{E}_{X_C}\big[\hat f(x_S,X_C)\big]=\int \hat f(x_S,x_C)\,p_C(x_C)\,dx_C$$
   Reading: set the features in S to x_S for everyone, keep everything else as it is distributed on its own, average the predictions.
2. $$\widehat{\mathrm{PD}}_S(x_S)=\frac{1}{n}\sum_{i=1}^{n}\hat f\big(x_S,x_{C}^{(i)}\big)$$
   Reading: in practice, overwrite x_S in every data row and average the n predictions.
3. $$\hat f^{(i)}(x_S)=\hat f\big(x_S,x_{C}^{(i)}\big),\qquad \hat f^{(i)}_{\mathrm{cent}}(x_S)=\hat f\big(x_S,x_{C}^{(i)}\big)-\hat f\big(x^{*},x_{C}^{(i)}\big)$$
   Reading: one ICE curve per row; the centered version subtracts that row's prediction at an anchor x*.
4. $$f_{j,M}(x_j)=\mathbb{E}\big[\hat f(X)\mid X_j=x_j\big]$$
   Reading: M plot, average prediction among rows whose x_j is near x_j.
5. $$f_{j,\mathrm{ALE}}(x_j)=\int_{x_{\min,j}}^{x_j}\mathbb{E}\Big[\frac{\partial \hat f(X)}{\partial x_j}\,\Big|\,X_j=z\Big]\,dz-c$$
   Reading: average the local slope among rows near each z, add the slopes up to x_j, subtract c to center.
6. $$\hat g_j(x)=\sum_{k=1}^{k_j(x)}\frac{1}{n_j(k)}\sum_{i:\,x_{i,j}\in N_j(k)}\Big[\hat f\big(z_{k,j},x_{i,\setminus j}\big)-\hat f\big(z_{k-1,j},x_{i,\setminus j}\big)\Big]$$
   Reading: for each interval, move only the rows inside it from the left edge to the right edge, average the change, and add up the intervals to the left of x (A eq. 15).

## Worked example (`example.py`, output in `example.stdout.txt`)

Original synthetic data, numpy only, seed 2017, about 1.2 s with the pinned interpreter and BLAS threads pinned to 1 (CI setting); unpinned output is identical (checked by diff).

**Part 1 (interaction hidden by a flat PDP):** n = 1000, x1, x2, x3 ~ U(−1, 1) independent; y = 4·x1·x2 + x2 + N(0, 0.2²). Model: least squares on [1, x1, x2, x3, x1x2, x1x3, x2x3].
- fitted coefficients 0.000 0.016 0.997 −0.002 3.976 −0.017 0.003.
- PDP of x1 at −1, −0.5, 0, 0.5, 1: **−0.036 −0.014 0.007 0.028 0.049** (nearly flat).
- ICE for the rows with the smallest, nearest-zero and largest x2: x2 = −0.994: 2.950 … −4.937; x2 = 0.000: 0.000 … −0.004; x2 = 0.999: −2.993 … 4.985.
- ICE slopes from −3.951 to 3.989; share positive 0.523; PDP slope **0.043** = mean ICE slope 0.043.
- training MSE 0.039; after shuffling x1 **3.592** — x1 matters a lot although its PDP is flat.
- Hand check: PDP slope = b1 + b12·mean(x2) + b13·mean(x3); ICE slope of row i = b1 + b12·x2_i + b13·x3_i (≈ 4·x2_i).

**Part 2 (correlated inputs):** n = 2000; t ~ U(0, 1); x1 = t + N(0, 0.1²), x2 = t + N(0, 0.1²) (correlation **0.895**); y = 2·x1 + 4·(x2 − 0.5)² + N(0, 0.1²). Model: 10-NN regressor. Curves evaluated at the 11 edges of 10 quantile bins; PDP and truth centered to average zero over the data; ALE centered the same way (linear interpolation within bins — differs from Apley & Zhu's eq. 16 only by a constant); M plot = mean prediction among rows within ±0.05, minus the mean prediction.
- x1 (edges −0.26, 0.19, 0.39, 0.60, 0.81, 1.28 shown): truth −1.513 −0.606 −0.212 0.201 0.619 1.565; PDP −1.015 −0.490 −0.151 0.186 0.478 1.112; M −0.892 −0.572 −0.461 −0.042 0.705 1.616; ALE −1.228 −0.597 −0.207 0.172 0.598 1.329. RMS error, 11 edges: PDP **0.231**, M **0.265**, ALE **0.114**; 9 inner edges: PDP **0.121**, M **0.207**, ALE **0.026**.
- x2 (edges −0.23, 0.19, 0.39, 0.60, 0.80, 1.21): truth 1.749 0.013 −0.328 −0.333 −0.010 1.650; PDP 0.408 −0.107 −0.269 −0.184 0.141 1.210; M 0.005 −0.594 −0.521 −0.147 0.580 2.190; ALE 1.076 0.007 −0.328 −0.301 0.024 1.287. RMS 11 edges: PDP **0.444**, M **0.719**, ALE **0.232**; inner: PDP **0.141**, M **0.512**, ALE **0.025**.
- PDP of x1 at x1 = 0.08 (10% quantile): **0.340** of its 2000 query points are farther than 0.2 from every training point; for the training points themselves the share is **0.000**.
- Reading: the PDP flattens the slope of x1 (about 2.1 from end to end instead of 3.1) and loses most of the left arm of x2's U, because it averages k-NN guesses at empty combinations. The M plot mixes the two effects (x1's M plot curves upward because it picks up x2's U; x2's M plot is tilted by x1's linear effect, 0.005 on the left vs 2.190 on the right). ALE is close inside the data; its remaining error at the two outer edges is the k-NN model's own flattening near the ends of the data, which ALE faithfully reports.

## Exercises (with worked answers)

1. **Understanding.** A PDP for feature A is flat. Give two different explanations and say how to tell them apart.
   *Answer:* (a) The model does not use A; ICE curves are then flat and coincide (or are parallel flat lines), and shuffling A barely changes the loss. (b) A interacts with another feature and the effects cancel on average (Goldstein's example; Part 1: PDP from −0.036 to 0.049, ICE slopes −3.951 to 3.989; shuffling x1 raises MSE from 0.039 to 3.592). Plot ICE curves, or c-ICE, and check permutation importance.

2. **Hand calculation.** A fitted model is f̂(x1, x2) = 1 + 2x1 + 3x1x2. The data contain four rows with x2 = −1, 0, 1, 2. (i) Write the ICE line for each row and the PDP for x1. (ii) What is the PDP slope and the range of ICE slopes?
   *Answer:* ICE_i(x1) = 1 + (2 + 3x2_i)x1: slopes −1, 2, 5, 8 (lines 1 − x1, 1 + 2x1, 1 + 5x1, 1 + 8x1). PDP = 1 + (2 + 3·mean x2)x1 = 1 + 3.5x1, the average of the four lines. PDP slope 3.5; ICE slopes from −1 to 8, so one row even has the opposite sign.

3. **Boundary / counterexample.** "ALE avoids extrapolation, so an ALE curve tells me what happens to the prediction if I change x1 from its minimum to its maximum for one customer." Refute.
   *Answer:* Apley & Zhu §5.2: ALE pieces together local effects computed in different parts of the data; moving one customer's x1 across its whole range with the others fixed would leave the data envelope, where the model is unreliable. Molnar: interpretation across intervals is not permissible with strong correlation. For one customer, the ICE curve (with its observed point marked) is the right object — and it extrapolates.

4. **Evidence judgment.** In Part 2 the PDP of x2 at its lowest edge is 0.408 but the truth is 1.749. Is the model wrong, the PDP wrong, or both?
   *Answer:* Mostly the PDP: at that edge it averages k-NN predictions at points (x1 from the whole range, x2 = −0.23), most of which are far from any training row (34% of the x1-PDP queries at the 10% quantile are more than 0.2 from every training point). ALE built from the same model reaches 1.076 there and matches the truth to 0.025 RMS on the inner edges. The model itself is also flattened near the data's ends (ALE's outer-edge error), so both contribute, the PDP far more.

5. **Transfer / method choice.** Your inputs are age and years of work experience (strongly correlated) in a boosted-tree model; you also suspect the age effect differs between men and women. Which plots do you draw?
   *Answer:* ALE for the main effect of age (avoids averaging over impossible age/experience pairs; cheaper: 2n evaluations vs K·n). For the suspected heterogeneity, ICE or c-ICE curves coloured by sex, with observed points marked and the extrapolated parts treated with caution (Goldstein §4.3; Hooker §6), or separate PDP/ALE by subgroup (Molnar). A rug of the data on every plot.

## Chinese terminology

| English | Chinese | note |
|---|---|---|
| partial dependence plot (PDP) / partial dependence function | 部分依赖图（PDP）/ 部分依赖函数 | catalogue |
| individual conditional expectation (ICE) curve | 个体条件期望（ICE）曲线 | |
| centered ICE (c-ICE) / derivative ICE (d-ICE) | 中心化 ICE（c-ICE）/ 导数 ICE（d-ICE） | |
| accumulated local effects (ALE) | 累积局部效应（ALE） | |
| marginal plot (M plot) | 边际图（M 图） | note: based on the conditional distribution |
| marginal / conditional distribution | 边际分布 / 条件分布 | |
| complement features | 补集特征（其余特征） | |
| extrapolation / data envelope | 外推 / 数据包络 | |
| interaction | 交互作用 | |
| additive / multiplicative | 可加 / 可乘 | |
| anchor point | 锚点 | |
| local effect | 局部效应 | |
| quantile interval / bin | 分位数区间 | |
| rug plot | 地毯图 | |
| k-nearest neighbours | k 近邻 | |
| omitted-variable bias | 遗漏变量偏差 | |

## Pitfalls for the writer

- Friedman's PD averages over the marginal of the complement on the training data; he explicitly rejects the conditional expectation as a summary of the function. Do not say Friedman ignored correlation; say his choice is what makes PDP extrapolate when features are dependent (Apley & Zhu, Hooker et al.).
- The PDP is the average of ICE curves exactly (with the same rows and grid).
- ALE does not avoid the model's own errors; it avoids querying the model far from the data. Its remaining error in Part 2 is at the ends where the k-NN model itself is biased.
- ALE values are centered differences; read them as "relative to the average prediction", not as predictions.
- Apley & Zhu's examples are noiseless/low-noise toys; claims about real data are theirs (bike data not read).
- "Causal for the model, not the world" is Molnar citing Zhao & Hastie (not read).
- The example's ALE centering uses interpolation within bins; Apley & Zhu's eq. (16) uses the upper bin edge; the difference is a constant shift.
- Goldstein et al. cited as arXiv v2 (2014); the journal year 2015 comes from Apley & Zhu's reference list.
