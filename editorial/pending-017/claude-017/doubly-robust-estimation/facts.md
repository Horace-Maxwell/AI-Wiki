# doubly-robust-estimation — research fact sheet (batch 017)

Catalogue: `doubly-robust-estimation|双重稳健估计|Doubly robust estimation` (causal group, `src/data/catalogue.txt` line 823).
Researched 2026-12-03 by a Claude subagent that also writes the article. Fact cutoff 2026-09-04. Sources 2017–2026; nothing time-sensitive.

## Scope

**This article answers:** what a doubly robust (DR) estimator of an average treatment effect is; the two identification formulas it combines (outcome regression / standardization and inverse probability weighting); the augmented IPW (AIPW) formula and its two readings (IPW plus imputed outcomes, or outcome regression plus a weighted residual correction); why it is consistent if either the propensity model or the outcome model is right (the product form of the bias); what "either" means for the ATE (propensity right, or both outcome models right); what happens when both are wrong ("doubly fragile"); the variance side (residualizing reduces IPW variance; extreme weights still matter); the doubly robust plug-in / TMLE variant (one paragraph); and the link to double/debiased machine learning (product-of-errors rate condition, sample splitting and cross-fitting).

**Belongs to neighbours (refer, do not re-teach):**
- `propensity-scores` (batch 017 sibling, unpublished) — what e(L) is, balancing, matching, logistic estimation. Inline code only.
- `inverse-probability-weighting` (batch 017 sibling, unpublished) — HT/Hajek estimators, stabilized weights, truncation, ESS. Inline code only.
- `potential-outcomes` (batch 017, unpublished) — Y^{a=1}, Y^{a=0}, ATE/ATT. Inline code only.
- `heterogeneous-treatment-effects` (this pair) — CATE; inline code only.
- Published: `causal-inference` (exchangeability, positivity, consistency), `confounding`, `backdoor-adjustment` (which covariates; standardization formula), `off-policy-evaluation` (the same DR idea for bandit/RL policies), `logistic-regression`, `linear-regression`, `cross-validation`, `overfitting`.

## Kind and level

- kind: `concept`
- level: `advanced` (needs IPW and outcome regression first; topic-guides vocabulary is beginner/intermediate/advanced).

## Sources actually read

| id | what |
|---|---|
| `ding-first-course-2023-scoped-017` | Ding, *A First Course in Causal Inference*, arXiv 2305.18793v2 (row defined by the `potential-outcomes` sibling; copied identically). Printed page = PDF page − 26. For this topic read Chapter 12 in full, pp. 169–178 (opening identification formulas (12.1)–(12.2); §12.1 population version (12.3)–(12.6), Theorem 12.1 with proof; Definition 12.1 sample version and footnote; alternative forms of τ̂dr; Funk et al. bootstrap remark; §12.2.1–12.2.2 two intuitions; §12.3.1 R function description; §12.3.2 four-case simulation and its tables; §12.3.3 application numbers; §12.4 further discussion (product structure, doubly fragile, Kang & Schafer, double machine learning); homework 12.1–12.6). Also §10.4.2 pp. 147–149 (outcome regression estimator, τ̂reg) for context. |
| `hernan-robins-what-if-2026-scoped-016` | Hernán & Robins, *What If*, online PDF of 19 Aug 2026 (existing repo row, reused unchanged). Printed page = PDF page − 9. For this topic read §13.4 end p. 181 (use both methods; use DR whenever possible); Fine Point 13.2 p. 182 (DR plug-in estimator, Bang & Robins 2005, covariate R); Technical Point 13.2 p. 184 (AIPW estimator of E[Y^{a=1}], bias limit formula, second-order bias); Technical Point 13.3 p. 185 (relation of AIPW and the DR plug-in; TMLE; clever covariate); §18.3 pp. 246–247 (ML for nuisance functions); §18.4 pp. 247–249 incl. Technical Point 18.1 (bias ≪ 1/√n, errors ≪ n^{−1/4}, sample splitting, cross-fitting, M-fold variant). |
| `chernozhukov-dml-2017-scoped-017` (new) | Chernozhukov, Chetverikov, Demirer, Duflo, Hansen, Newey & Robins, "Double/Debiased Machine Learning for Treatment and Structural Parameters", arXiv 1608.00060v6 (12 Dec 2017). PDF page = printed page. Read: summary p. 1; §1.1 pp. 2–8 (partially linear example, regularization bias, orthogonalization, product of estimation errors, role of sample splitting, cross-fitting defined, artificial overfitting example, Neyman orthogonality intro); Definitions 3.1–3.2 and Remark 3.1 pp. 23–24; §5.1 pp. 35–37 (interactive model (5.1)–(5.2), ATE score (5.3) from Robins & Rotnitzky 1995, ATTE score (5.4), Assumption 5.1 with the product-rate condition, Theorem 5.1, efficiency remark). Published version: Econometrics Journal 21: C1–C68 (2018), per Ding's bibliography p. 443; not read. |

Not read (do not cite as read): Robins, Rotnitzky & Zhao 1994; Robins & Rotnitzky 1995; Scharfstein, Rotnitzky & Robins 1999; Bang & Robins 2005; Kang & Schafer 2007; Lunceford & Davidian 2004; Funk et al. 2011; van der Laan & Rubin 2006; Kennedy's tutorials; Hahn 1998. They appear only "as cited by" Ding, Hernán & Robins, or Chernozhukov et al.

## Key claims

Abbreviations: D = `ding-first-course-2023-scoped-017` (printed pages); HR = `hernan-robins-what-if-2026-scoped-016` (printed pages); DML = `chernozhukov-dml-2017-scoped-017` (page numbers of the arXiv PDF).

**Setting and the two building blocks**
1. Under ignorability and overlap 0 < e(X) < 1, the ATE has two identification formulas: outcome regression τ = E[μ1(X)] − E[μ0(X)] with μz(X) = E(Y | Z = z, X), and IPW τ = E[ZY/e(X)] − E[(1−Z)Y/(1−e(X))]. [D ch. 12 opening, p. 169, eqs (12.1)–(12.2)]
2. The outcome regression estimator is consistent if the outcome model is correctly specified; the IPW estimator is consistent if the propensity model is correctly specified. [D p. 169]
3. The doubly robust estimator is consistent if either the propensity score model or the outcome model is correctly specified; Ding credits James Robins as its champion, citing Scharfstein et al. (1999) and Bang & Robins (2005). [D p. 169]
4. Population DR formula for E[Y(1)]: E[Z(Y − μ1(X,β1))/e(X,α) + μ1(X,β1)], equivalently E[ZY/e(X,α) − (Z − e(X,α))/e(X,α) · μ1(X,β1)]. The first form augments outcome regression with inverse-weighted residuals, the second augments IPW with imputed outcomes; hence the name augmented inverse propensity score weighting (AIPW). [D §12.1.1 p. 170, eqs (12.3)–(12.6)]
5. Ding calls the possibly wrong models "working models": μz(X, βz) and e(X, α) indexed by parameters. [D p. 170]

**Double robustness**
6. Theorem 12.1: under ignorability and overlap, if either e(X,α) = e(X) or μ1(X,β1) = μ1(X), the DR formula equals E[Y(1)]; similarly for E[Y(0)]; for τ the condition is: propensity right, or both outcome models right. [D Theorem 12.1, p. 170]
7. Proof: the error equals E[(e(X) − e(X,α))/e(X,α) × (μ1(X) − μ1(X,β1))], a product of the two models' errors, so it is zero if either factor is zero. [D proof p. 171; restated §12.4 p. 177]
8. HR give the same structure for their AIPW estimator: the estimator converges to E[Y^{a=1}] plus E[π(L)(1/π(L) − 1/π*(L))(b(L) − b*(L))], where π*, b* are the probability limits of the fitted models; one need not know which model is correct. [HR Technical Point 13.2, p. 184]
9. HR: "doubly robust estimators give us two chances to get it right" (wording close to HR; quote ≤ 15 words if used). [HR Fine Point 13.2, p. 182]
10. HR: all doubly robust estimators have a bias that depends on the product of the two estimation errors; they call this property second-order bias. [HR TP 13.2 p. 184; §18.4 p. 248 margin]

**Sample version and intuition**
11. Sample DR estimator (Definition 12.1): fit propensity scores, fit outcome means under treatment and control, then average μ̂1(Xi) + Zi(Yi − μ̂1(Xi))/ê(Xi) minus the control analogue. It equals τ̂reg plus weighted residual means, or τ̂ipw minus imputed-outcome corrections. [D Definition 12.1 pp. 171–172]
12. Ding suggests (citing Funk et al. 2011) the nonparametric bootstrap for its variance. [D p. 172]
13. The original motivation came from semiparametric efficiency theory, which Ding says is beyond his book's level. [D §12.2 p. 172]
14. Intuition 1 (variance): IPW ignores the outcome; if covariates predict the outcome, residuals from a working outcome model usually have smaller variance than the outcome itself, even if that model is wrong; applying IPW to the residual gives the DR form. Ding calls using a working model to improve efficiency an old idea from survey sampling. [D §12.2.1 pp. 172–173]
15. Intuition 2 (bias): start from outcome regression; its bias E[μ1(X,β1) − Y(1)] can be estimated by IPW if the propensity model is right; subtracting it gives the same DR formula. [D §12.2.2 p. 173]
16. Ding exercise 12.1: with a discrete covariate and saturated (stratum-mean) models, the stratified, outcome regression, HT, Hajek and DR estimators are numerically identical. [D Problem 12.1 p. 178]
17. Ding exercise 12.3: the bias is bounded by √(E[(e − e(X,α))²/e(X,α)²]) × √(E[(μ1 − μ1(X,β1))²]) (Cauchy–Schwarz). [D Problem 12.3 p. 178]

**Ding's simulation (for context, do not copy)**
18. In Ding's simulation (n = 500, 500 data sets), when the propensity model is wrong the HT and Hajek biases are −0.76 and −0.75 while DR is −0.01; when both are wrong all estimators are biased, HT and DR most (0.11 and 0.16), and Ding says DR "appears to be doubly fragile". [D §12.3.2 pp. 175–176]
19. The product structure that gives double robustness can make errors multiply when both models are wrong; Kang & Schafer (2007) found DR finite-sample performance can be wilder than OR or IPW; DR has nevertheless been standard since Scharfstein et al. (1999). [D §12.4 p. 177]

**Variants and practice**
20. HR recommend: when both IP weighting and the parametric g-formula can be used, use both; whenever possible use doubly robust methods. [HR §13.4 p. 181]
21. Doubly robust plug-in estimator (Bang & Robins 2005, as described by HR): fit an outcome GLM with canonical link that adds a covariate R = W^A if A = 1 and −W^A if A = 0 (W^A the IP weight), then standardize. [HR Fine Point 13.2 p. 182]
22. HR show the DR plug-in is a targeted minimum loss-based estimator (TMLE), with the term {I(A=1) − I(A=0)}/f̂(A|L) called the "clever covariate" (van der Laan & Rubin 2006); a two-clever-covariate version also exists. [HR Technical Point 13.3 p. 185]

**Machine learning, sample splitting, cross-fitting**
23. With high-dimensional covariates parametric models are certain to be misspecified; flexible ML can estimate b(x) and π(x) more accurately, but ML predictions alone do not suffice to adjust for confounding. [HR §18.3 pp. 246–247]
24. Valid Wald intervals need bias much smaller than 1/√n; for DR estimators this holds if both nuisance errors are much smaller than n^{−1/4}, which ML can often achieve when the functions are smooth or sparse; IPW or plug-in bias can be as large as the single error itself. [HR §18.4 pp. 247–248]
25. Sample splitting: fit nuisance models on one half, compute AIPW on the other half; the full-sample AIPW with ML nuisance fits has a correlation that can affect bias, variance and normality unpredictably. Cross-fitting swaps the halves and averages, regaining efficiency; an M-fold version (M > 2) has better finite-sample behaviour. [HR §18.4 p. 248; Technical Point 18.1 p. 249]
26. DML: plugging ML nuisance estimates into a non-orthogonal estimating equation gives "regularization bias" and the estimator fails to be root-N consistent; the remedy combines Neyman-orthogonal scores with cross-fitting. [DML summary p. 1; §1.1 pp. 2–3]
27. DML: with an orthogonal score the bias term depends on the product of the nuisance estimation errors, bounded by √n · n^{−(φm+φg)}, so it can vanish even if both nuisances converge slowly. [DML §1.1 p. 5]
28. DML: cross-fitting = sample splitting with roles swapped and estimates averaged; without splitting, an overfitting nuisance estimator can make the remainder term explode even at a fast convergence rate. [DML §1.1 p. 6]
29. DML: their ATE score (5.3) is the AIPW form g(1,X) − g(0,X) + D(Y − g(1,X))/m(X) − (1−D)(Y − g(0,X))/(1 − m(X)) − θ, based on the influence function of Robins & Rotnitzky (1995); it assumes overlap ε ≤ m0(X) ≤ 1 − ε. [DML §5.1 pp. 35–36]
30. DML Theorem 5.1: if the product of the propensity and outcome-model L2 errors is o(N^{−1/2}) (Assumption 5.1), the cross-fitted estimator is asymptotically normal and reaches the semiparametric efficiency bound of Hahn (1998). [DML Assumption 5.1 and Theorem 5.1, pp. 36–37]
31. DML Remark 3.1: the number of folds K has no asymptotic impact; moderate K such as 4 or 5 worked better than K = 2 in their examples. [DML p. 24]

**Limits**
32. DR does not relax the identification assumptions: ignorability/exchangeability and positivity/overlap are still required. [D Theorem 12.1 p. 170; HR §13.4 p. 181; HR §18.3 p. 246] Which covariates to include still needs subject-matter knowledge. [HR §18.2–18.3 p. 246]
33. Extreme estimated propensities still hurt: in Ding's application the HT estimate was an outlier until scores were truncated at [0.1, 0.9]. [D §12.3.3 pp. 176–177]

## Equations (identical in both languages)

Notation follows the sibling causal articles: treatment A ∈ {0,1}, covariates L, outcome Y, counterfactual Y^{a=1}, propensity e(L) = P(A=1 | L), outcome means μa(L) = E[Y | A=a, L]. Ding writes Z for A and X for L; HR write π(L) and b(L).

1. Two identification formulas:
$$\tau=E\big[\mu_1(L)-\mu_0(L)\big]=E\left[\frac{AY}{e(L)}-\frac{(1-A)Y}{1-e(L)}\right]$$
Reading: average the predicted difference, or reweight the observed outcomes; both equal the ATE when the assumptions hold and the function used is the true one.

2. AIPW for one arm:
$$\hat\mu_1^{\mathrm{DR}}=\frac{1}{n}\sum_{i=1}^{n}\left[\hat\mu_1(L_i)+\frac{A_i\big(Y_i-\hat\mu_1(L_i)\big)}{\hat e(L_i)}\right]$$
Reading: start from the model's prediction for everyone; then add the treated units' prediction errors, each weighted by one over the estimated propensity.

3. AIPW for the ATE:
$$\hat\tau^{\mathrm{DR}}=\frac{1}{n}\sum_{i=1}^{n}\left[\hat\mu_1(L_i)-\hat\mu_0(L_i)+\frac{A_i\big(Y_i-\hat\mu_1(L_i)\big)}{\hat e(L_i)}-\frac{(1-A_i)\big(Y_i-\hat\mu_0(L_i)\big)}{1-\hat e(L_i)}\right]$$

4. Bias as a product (population version with fixed working models ẽ, μ̃1):
$$\tilde\mu_1^{\mathrm{DR}}-E\big[Y^{a=1}\big]=E\left[\frac{e(L)-\tilde e(L)}{\tilde e(L)}\,\big(\mu_1(L)-\tilde\mu_1(L)\big)\right]$$
Reading: the error is the average of (propensity error, scaled) times (outcome-model error); if either is zero everywhere, the product is zero.

## Worked example (`example.py`, output in `example.stdout.txt`)

Original synthetic data, numpy only, seed 2005 (Part 1) and 7 (Part 2); ~1.2 s single-threaded (the script sets OPENBLAS_NUM_THREADS=1 before importing numpy); output identical under numpy 1.26.4 and 2.x.

Data-generating process: L1, L2 ~ N(0,1) independent; S = L1² − 1. True propensity logit e = 0.4 L1 − 0.4 L2 + 0.5 S. Outcome means μ0 = L1 + L2 + 1.5 S, μ1 = μ0 + 2 + 0.5 L1; Y = μA + N(0,1) noise. True ATE = 2 (E[L1] = 0). E[Y(1)] = 2.
"Right" models use features (1, L1, L2, L1²); "wrong" models use (1, L1, L2), i.e. omit the squared term. Propensity: logistic regression by Newton's method (12 steps). Outcome: separate least-squares fits in each arm, predictions for all units. Estimators: OR = mean(μ̂1 − μ̂0); IPW = Hajek (normalized) difference; AIPW = equation 3.

Part 1 (300 data sets, n = 2000 each): mean, bias, sd across data sets, RMSE.

| scenario | estimator | mean | bias | sd | rmse |
|---|---|---|---|---|---|
| both right | OR | 1.995 | −0.005 | 0.050 | 0.050 |
| both right | IPW | 2.050 | 0.050 | 0.168 | 0.175 |
| both right | AIPW | 1.996 | −0.004 | 0.052 | 0.052 |
| outcome wrong | OR | 3.133 | 1.133 | 0.118 | 1.139 |
| outcome wrong | IPW | 2.050 | 0.050 | 0.168 | 0.175 |
| outcome wrong | AIPW | 2.049 | 0.049 | 0.170 | 0.177 |
| propensity wrong | OR | 1.995 | −0.005 | 0.050 | 0.050 |
| propensity wrong | IPW | 3.147 | 1.147 | 0.120 | 1.153 |
| propensity wrong | AIPW | 1.995 | −0.005 | 0.050 | 0.050 |
| both wrong | OR | 3.133 | 1.133 | 0.118 | 1.139 |
| both wrong | IPW | 3.147 | 1.147 | 0.120 | 1.153 |
| both wrong | AIPW | 3.231 | 1.231 | 0.126 | 1.238 |

Part 2 (one data set, n = 100000; AIPW estimate of E[Y(1)] = 2; "product" = sample mean of (e − ê)/ê × (μ1 − μ̂1) using the known true e and μ1):

| scenario | AIPW mean | error | product |
|---|---|---|---|
| both right | 2.000 | −0.000 | 0.000 |
| outcome wrong | 2.001 | 0.001 | 0.005 |
| propensity wrong | 1.999 | −0.001 | 0.001 |
| both wrong | 2.651 | 0.651 | 0.658 |

Readings:
- One wrong model: AIPW tracks whichever model is right. With the wrong propensity, AIPW = 1.995 (bias −0.005) while IPW is 3.147. With the wrong outcome model, AIPW = 2.049 while OR is 3.133.
- AIPW is not free: when it leans on the propensity model it inherits IPW's spread (sd 0.170 vs 0.168) and IPW's small-sample bias (0.049 vs 0.050). That 0.05 is a finite-sample effect of large weights (Hajek is consistent, not unbiased): the Monte Carlo SE of the mean is 0.168/√300 ≈ 0.010, so 0.05 is real at n = 2000, but in Part 2 at n = 100000 the outcome-wrong AIPW error is only 0.001.
- When the outcome model is right, AIPW ≈ OR (sd 0.052 vs 0.050), much tighter than IPW (0.168): the residual correction adds little noise.
- Both wrong: every estimator is badly off and AIPW is the worst (1.231 vs 1.133 and 1.147). This matches Ding's "doubly fragile" warning (one synthetic case, not a law).
- Part 2 checks equation 4: the AIPW error (0.651) matches the product term (0.658) up to sampling noise; it is ≈ 0 when either model is right.

## Exercises (with worked answers)

1. **Understanding.** In words, what does "doubly robust" promise, and for the ATE which models must be right?
   *Answer:* The estimator is consistent if the propensity model is right or the outcome model is right, and you need not know which (D p. 169; HR p. 181). For the ATE, "outcome model right" means both μ1 and μ0 models (D Theorem 12.1 part 3). It promises nothing if both are wrong, and nothing about unmeasured confounding.

2. **Hand calculation.** Four units with (A, Y, ê, μ̂1): (1, 5, 0.5, 4), (1, 3, 0.25, 4), (0, –, 0.5, 2), (0, –, 0.25, 3). Compute the outcome-regression estimate of E[Y^{a=1}] and the AIPW estimate.
   *Answer:* OR: (4 + 4 + 2 + 3)/4 = 13/4 = 3.25. Corrections: unit 1: (5 − 4)/0.5 = +2; unit 2: (3 − 4)/0.25 = −4; controls 0. AIPW = (13 + 2 − 4)/4 = 11/4 = 2.75. The residual correction moves the estimate by (2 − 4)/4 = −0.5.

3. **Boundary / counterexample.** "Doubly robust means at least as good as the better of OR and IPW." Refute with the example and one other reason.
   *Answer:* Both wrong: AIPW bias 1.231 exceeds OR's 1.133 and IPW's 1.147 (Part 1); Ding's simulation shows the same pattern (DR bias 0.16 vs OR −0.08, Hajek −0.07). Also, when only the outcome model is wrong, AIPW inherits IPW's variance (sd 0.170 vs OR's 0.118, which is biased though). And DR cannot fix unmeasured confounding or lack of overlap (D Theorem 12.1 assumptions).

4. **Evidence judgment.** A discrete covariate with five levels; you fit saturated stratum means for the outcome and stratum treatment proportions for the propensity. A colleague computes OR, Hajek IPW and AIPW and gets three different numbers. What went wrong?
   *Answer:* Nothing should differ: with saturated models in a discrete covariate, stratified, OR, HT, Hajek and DR estimators coincide exactly (D Problem 12.1). Different numbers mean the models were not saturated (e.g. a logistic model with a linear term in the level index) or a coding error.

5. **Transfer / method choice.** You have 200 covariates and 50,000 units and want an ATE with a confidence interval, using gradient-boosted trees for the nuisance functions. What do you do and why?
   *Answer:* Use AIPW (the orthogonal ATE score) with cross-fitting: fit e and μa on K − 1 folds, evaluate on the held-out fold, average (DML Definitions 3.1–3.2; HR TP 18.1). The product-of-errors structure means each nuisance can converge slower than 1/√n (≪ n^{−1/4}) and the bias stays negligible; cross-fitting removes the overfitting correlation that full-sample ML fits create (DML p. 6; HR p. 248). Check overlap first; consider K = 5 (DML Remark 3.1).

## Chinese terminology

| English | Chinese | note |
|---|---|---|
| doubly robust estimation / estimator | 双重稳健估计 / 双重稳健估计量 | catalogue 双重稳健估计; OPE zh uses 双重稳健 |
| augmented inverse probability weighting (AIPW) | 增广逆概率加权（AIPW） | |
| inverse probability weighting (IPW) | 逆概率加权（IPW） | sibling IPW zh |
| propensity score | 倾向评分 | catalogue |
| outcome regression | 结果回归 | |
| outcome model / treatment (propensity) model | 结果模型 / 处理模型（倾向评分模型） | |
| working model | 工作模型 | |
| misspecified | 设定错误 | |
| standardization / g-formula | 标准化 / g-公式 | backdoor zh |
| plug-in estimator | 代入估计量 | backdoor zh |
| residual | 残差 | |
| imputed outcome | 填补的结果 | |
| average treatment effect (ATE) | 平均处理效应（ATE） | |
| exchangeability / ignorability | 可交换性 / 可忽略性 | |
| positivity / overlap | 正值性 / 重叠 | |
| consistent (estimator) | 相合 | use 相合 for consistency |
| second-order bias | 二阶偏差 | |
| semiparametric efficiency | 半参数有效性 | |
| nuisance function / parameter | 冗余函数 / 冗余参数 | zh already uses 冗余参数 |
| double/debiased machine learning (DML) | 双重/去偏机器学习（DML） | |
| Neyman orthogonality | 内曼正交性 | |
| sample splitting / cross-fitting | 样本分割 / 交叉拟合 | 交叉拟合 already in zh |
| regularization bias | 正则化偏差 | |
| targeted minimum loss-based estimation (TMLE) | 目标最小损失估计（TMLE） | |
| clever covariate | 巧妙协变量 | HR's term in quotes |
| Hajek estimator | Hajek 估计量 | sibling |
| bootstrap | 自助法 | |

## Pitfalls for the writer

- **"Either model" for the ATE** means propensity right, or both arm-specific outcome models right (D Theorem 12.1 (3)).
- **Consistency, not finite-sample unbiasedness.** Part 1 shows a 0.05 small-sample bias that disappears at n = 100000. Do not call AIPW "unbiased".
- **Both wrong**: say "can be worse than either" with Ding's and our numbers; do not say "always worse".
- **Efficiency claims**: Chernozhukov et al. state their cross-fitted ATE estimator is semiparametrically efficient under Assumption 5.1 (product rate). Do not claim AIPW is efficient in general with wrong models.
- **History**: credit Robins and coauthors only as cited by Ding / HR / DML (Robins et al. 1994; Robins & Rotnitzky 1995; Scharfstein et al. 1999; Bang & Robins 2005). We did not read them; give no dates beyond what those sources print.
- **TMLE**: one sentence, as HR describe it; no claims about TMLE performance.
- **The example's "right" model** is right because we wrote the data-generating process; real data never tell you which model is right.
- **Coordinate with siblings**: do not re-teach HT vs Hajek or stabilized weights; the example's IPW is the Hajek (normalized) version — say so in one clause and point to `inverse-probability-weighting`.
- Our IPW with the right propensity has sd 0.168 because the true scores come close to 1 for large |L1| (a side check, not printed by example.py: about 1.4% of units have e > 0.95, minimum e ≈ 0.09), so a few controls get very large weights. Describe this qualitatively in the article ("a few controls get very large weights"); do not quote the 1.4% figure, and do not attribute the spread to IPW in general.
