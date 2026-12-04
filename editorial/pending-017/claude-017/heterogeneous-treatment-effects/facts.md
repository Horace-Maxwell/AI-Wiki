# heterogeneous-treatment-effects — research fact sheet (batch 017)

Catalogue: `heterogeneous-treatment-effects|异质性处理效应|Heterogeneous treatment effects` (causal group, `src/data/catalogue.txt` line 829).
Researched 2026-12-03 by a Claude subagent that also writes the article. Fact cutoff 2026-09-04. Sources 2015–2026; nothing time-sensitive.

## Scope

**This article answers:** what it means for a treatment effect to vary across people (individual effects vs averages); effect modification and its dependence on the effect scale (additive vs multiplicative; qualitative modification); the conditional average treatment effect (CATE) τ(x) and how it is identified under unconfoundedness; why CATE cannot be learned by ordinary supervised learning (no unit's effect is observed); simple regression with interactions; meta-learners (S-, T-, X-learner) and when each helps; trees and forests built for effects (causal trees, honesty, causal forests) and what their guarantees are; the danger of searching many subgroups (multiple testing, selection-inflated estimates) and the remedies (pre-analysis plans, multiple-testing corrections, sample splitting / honest estimation); why we care (targeting, transport to other populations); limits.

**Belongs to neighbours (refer, do not re-teach):**
- `potential-outcomes`, `randomized-experiments`, `propensity-scores`, `inverse-probability-weighting` (batch 017, unpublished) — inline code only.
- `doubly-robust-estimation` (this pair) — inline code only.
- Published: `causal-inference` (exchangeability, positivity), `confounding`, `multiple-testing` (family-wise error, Bonferroni, FDR), `decision-trees`, `random-forests`, `overfitting`, `cross-validation`, `linear-regression`, `polynomial-regression`, `stacking` (owns the alias "meta-learner" in the ensemble sense; do not use it as an alias here).

## Kind and level

- kind: `concept`
- level: `advanced`.

## Sources actually read

| id | what |
|---|---|
| `hernan-robins-what-if-2026-scoped-016` | Existing repo row, reused unchanged. For this topic read Chapter 4 opening and §4.1 pp. 47–48 (Table 4.1, effect modifier definition, additive vs multiplicative, qualitative modification, second-study example), §4.3 pp. 51–53 (why care: population mix, transportability, Technical Point 4.1 skimmed, identifying who benefits, additive scale for public-health decisions). Also §13.4 p. 181 (effect modification by sex via standardization within subsets). |
| `ding-first-course-2023-scoped-017` | Row copied identically from the `potential-outcomes` sibling. For this topic: §2.2 p. 19 (individual effect τi can be heterogeneous), §2.2.1 p. 18 (subgroup effects, τ = π1τ1 + π0τ0, no Yule–Simpson paradox for causal effects), §10.1 p. 143 (τ(X) called CATE; equals E(Y|Z=1,X) − E(Y|Z=0,X) under ignorability), §10.4.2 pp. 147–149 (additive linear model ⇒ homogeneous effect; interacted model ⇒ τ(X) = βz + βzxᵀX; τ̂(X) = μ̂1(X) − μ̂0(X); Hill 2011, Wager & Athey 2018, Künzel et al. 2019 pointers; model searching as p-hacking, Leamer 1978), Problem 11.6 p. 167 (subgroup effect by IPW). |
| `athey-imbens-recursive-partitioning-2015-scoped-017` (new) | Athey & Imbens, "Recursive Partitioning for Heterogeneous Causal Effects", arXiv 1504.01132v3 (30 Dec 2015 draft); the arXiv abstract page links DOI 10.1073/pnas.1510489113 (PNAS 2016), which was not read. Cited by bracketed page numbers. Read: abstract and introduction pp. [1]–[3]; §1 pp. [3]–[4] (setup, unconfoundedness, CATE definition); §2 pp. [4]–[8] (honest vs adaptive targets, CART implementation, honest splitting); §3 pp. [9]–[11] (causal tree criteria); §4.1–4.2 pp. [11]–[12] (CT, TOT); §6 pp. [14]–[15] (simulation design and findings); §7–9 pp. [15]–[17] (observational studies, literature, conclusion); Table 1 p. [19]. Not read: §4.3–5 in detail, online appendix beyond its first lines. |
| `athey-imbens-econometrics-rct-2016-scoped-017` | Row copied identically from the `randomized-experiments` sibling. For this topic read §10 opening p. [56] (τ(x) and external validity), §10.1 p. [57] (prespecified subgroups; 100 irrelevant covariates ⇒ about five |t| > 2; pre-analysis plans; List, Shaikh & Xu 2016), §10.2 pp. [57]–[58] (test of constant τ(x), Crump et al. 2008; one-by-one tests; Bonferroni conservative with correlated tests), §10.3 pp. [58]–[60] (three approaches: parametric interactions, nonparametric τ(x), partitions; partitions useful for simple decision rules; a single partition does not find all heterogeneity). |
| `wager-athey-causal-forests-2017-scoped-017` (new) | Wager & Athey, "Estimation and Inference of Heterogeneous Treatment Effects using Random Forests", arXiv 1510.04342v4 (10 Jul 2017); published in JASA 113: 1228–1242 (2018) per Ding's bibliography p. 462, not read. PDF page = printed page. Read: abstract p. 1; §1 pp. 1–3 (fear of subgroup search, pre-registration; classical methods break down with many covariates; contributions); §2.1 p. 5 (τ(x), unconfoundedness, eq. (3) IPW identity); §2.2 footnote 2 p. 6 (difference from Athey & Imbens); §2.3 pp. 6–7 (Lipschitz, overlap (6), asymptotic normality (7), infinitesimal jackknife (8)); §2.4 pp. 8–9 (honesty, double-sample trees, propensity trees, Remark 1, Procedure 1); §5 opening and §5.2 first paragraph pp. 19–21 (k-NN baseline; MSE 0.02 vs order of magnitude worse; nominal coverage up to d = 10). Not read: proofs, §3–4, §5.1 details, appendices. |
| `kunzel-metalearners-2019-scoped-017` (new) | Künzel, Sekhon, Bickel & Yu, "Meta-learners for Estimating Heterogeneous Treatment Effects using Machine Learning", arXiv 1706.03461v6 (24 Apr 2019); arXiv abstract page links DOI 10.1073/pnas.1804597116; Ding's bibliography p. 452 lists PNAS 116: 4156–4165 (2019); published version not read. Read pp. 1–7: abstract, introduction, framework (ITE vs CATE, EMSE decomposition, Conditions 1–2), meta-algorithms (T-, S-, X-learner definitions, weight g), intuition example (Figure 1 text), simulation summary and practitioner advice, start of the convergence-rate section (Theorem 1, Conjecture 1). Not read: pp. 8 onward (applications, SI). |

Not read: Hill 2011; Crump et al. 2008; List, Shaikh & Xu 2016; Assmann et al. 2000; Cook et al. 2004; Nie & Wager; Kennedy's DR-learner; Imai & Ratkovic; any software docs (grf, EconML, causalml). Mention only as cited.

## Key claims

Abbreviations: HR, D as in `doubly-robust-estimation`; AI16 = `athey-imbens-recursive-partitioning-2015-scoped-017`; AIR = `athey-imbens-econometrics-rct-2016-scoped-017`; WA = `wager-athey-causal-forests-2017-scoped-017`; K = `kunzel-metalearners-2019-scoped-017`.

**What heterogeneity is**
1. The individual causal effect τi = Yi(1) − Yi(0) can differ across units. [D §2.2 p. 19]
2. HR: there is no such thing as "the" causal effect of a treatment; it depends on the characteristics of the population studied. [HR ch. 4 opening p. 47; §4.3 p. 51]
3. In HR's Table 4.1 (20 people) the average effect is null overall, but the causal risk difference is 0.2 in women and −0.2 in men; half of the population is each sex, so the two cancel. [HR §4.1 pp. 47–48]
4. Effect modifier: V modifies the effect of A on Y when the average causal effect varies across levels of V; only variables not affected by treatment count. [HR p. 48]
5. Effect modification depends on the measure: additive (risk difference) vs multiplicative (risk ratio); with risks 0.8 → 0.9 and 0.1 → 0.2 the difference is 0.1 in both strata but the ratios differ (≈1.1 vs 2). Qualitative modification (opposite directions) implies modification on both scales. [HR p. 48]
6. Reasons to care: the average effect in a population depends on its mix of effect modifiers, so effects may not transport; and modification helps identify who benefits most; HR say the additive scale is the appropriate one for that. [HR §4.3 pp. 51–53]
7. With a binary subgroup variable, τ = π1τ1 + π0τ0 for causal effects, so if both subgroup effects are positive the overall effect is positive: Yule–Simpson reversal cannot happen to causal effects. [D §2.2.1 p. 18]

**CATE and identification**
8. CATE: τ(x) = E[Y(1) − Y(0) | X = x]. [AI16 §1.3 p. [4]; WA eq. (1) p. 5; K p. 3; D p. 143]
9. Under ignorability τ(X) = E(Y|Z=1,X) − E(Y|Z=0,X) (Ding writes Z for treatment). [D §10.1 p. 143] Identification of CATE also needs overlap: propensity bounded away from 0 and 1. [K Condition 2 p. 3; WA eq. (6) p. 7]
10. We cannot train ML directly on Y(1) − Y(0), since only one potential outcome is observed per unit; this is also why standard cross-validation, which needs ground truth, must be modified. [WA §2.1 p. 5; §1.1 p. 3; AI16 pp. [2]–[3]]
11. The individual effect Di is not identifiable without strong assumptions; K note that the estimator minimizing MSE for the CATE also minimizes it for the ITE, because the extra term E[(Di − τ(xi))²] cannot be influenced. [K p. 3, eq. (2)]
12. If e(x) is known, E[Y(W/e(x) − (1−W)/(1−e(x))) | X = x] = τ(x), so a weighted outcome is an unbiased target for τ(x). [WA eq. (3) p. 5]
13. Given τ(x) and a known covariate distribution in a new population, one can estimate that population's average effect (one route to external validity). [AIR §10 p. [56]]

**Regression and meta-learners**
14. An additive linear model E(Y|Z,X) = β0 + βzZ + βxᵀX implies a homogeneous effect βz; adding interactions gives τ(X) = βz + βzxᵀX; more generally, τ̂(X) = μ̂1(X) − μ̂0(X) from two predictors. [D §10.4.2 pp. 147–148]
15. Ding warns that searching over many outcome models and reporting the favourable one is a major source of p-hacking in causal inference. [D p. 149]
16. Meta-algorithms (meta-learners) decompose CATE estimation into ordinary regression problems that any "base learner" (e.g. random forests, BART, neural networks) can solve. [K abstract p. 1; p. 3]
17. T-learner: fit μ0 on controls and μ1 on treated, τ̂T = μ̂1 − μ̂0. S-learner: fit one model μ(x, w) with the treatment as an ordinary feature, τ̂S = μ̂(x,1) − μ̂(x,0). [K pp. 2–4, eqs (3)–(4)]
18. X-learner: (1) fit μ̂0, μ̂1; (2) impute effects D̃1 = Y1 − μ̂0(X1) for the treated and D̃0 = μ̂1(X0) − Y0 for controls, regress each on X to get τ̂1, τ̂0; (3) combine τ̂ = g τ̂0 + (1 − g) τ̂1 with g ∈ [0,1]; the authors found g = ê a good choice. [K p. 4, eqs (5)–(9), Remark 1]
19. The X-learner is designed for unbalanced designs (one group much larger) and for CATEs simpler than the response functions; Figure 1 intuition: with ten treated units a simple model for μ1 minus a complex μ0 gives a needlessly complex CATE. [K abstract p. 1; pp. 2, 4–5]
20. Simulation summary: no meta-learner is uniformly best; the S-learner can ignore the treatment and is good when the CATE is mostly 0 but can be biased toward 0; the T-learner does well when the CATE is complex with no shared structure; the X-learner does well with structure in the CATE or unbalanced groups; their rule of thumb is X-learner with BART for small data and RF for big. [K abstract p. 1; p. 6]
21. In their example with random forests, the S-learner's first split was on the treatment indicator in 97.5% of trees. [K p. 5]
22. Theorem 1: for their smoothness classes the T-learner's rate is O(m^{−aμ} + n^{−aμ}); the faster X-learner rate is stated as Conjecture 1. [K p. 7]

**Trees and forests for effects**
23. Athey & Imbens propose causal trees: recursive partitioning that optimizes fit of treatment effects, with honest estimation — one sample builds the partition, another estimates the effect in each leaf. [AI16 abstract p. [1]; §2 p. [4]]
24. Adaptive (same-data) estimation is biased because spurious extreme values tend to be grouped in the same leaf, making leaf means too extreme; honesty removes this at the cost of sample size. [AI16 §2.1 p. [5]; §2.3 p. [6]]
25. Their honest splitting criterion rewards heterogeneity and penalizes leaf variance; a split can even help when it only affects mean outcomes, by reducing variance. [AI16 §3.2 pp. [10]–[11]]
26. In their simulation (three designs, 90% intervals), honest methods attain coverage 0.89–0.92 while adaptive methods have 0.74–0.89; honesty costs some MSE. [AI16 §6 p. [15]; Table 1 p. [19]]
27. Partitions suit settings where people apply simple rules (e.g. physicians' guidelines); the method lets researchers find subgroups not in a pre-analysis plan and report valid confidence intervals. [AI16 pp. [2], [16]–[17]] In observational studies, leaf estimates can be adjusted by propensity weighting. [AI16 §7 pp. [15]–[16]]
28. Wager & Athey's causal forest averages many honest causal trees grown on subsamples; under unconfoundedness, overlap and Lipschitz conditional means, it is pointwise consistent and asymptotically Gaussian and centred, with variance estimated by the infinitesimal jackknife. [WA abstract p. 1; §2.3 pp. 6–7]
29. Honesty (WA): each training example's response is used either to place splits or to estimate the leaf effect, not both; achieved by double-sample trees or propensity trees. [WA §2.4 p. 8; Procedure 1 p. 9]
30. In their first simulation, causal forests kept MSE about 0.02 as dimension grew from 2 to 30, while 10-NN and 100-NN matching did an order of magnitude worse; their intervals reached nominal coverage up to d = 10. [WA §5.2 p. 21]

**Searching for subgroups**
31. A concern is that researchers search for subgroups with large effects and report only extreme ones; clinical trial protocols therefore specify subgroups in advance and economics uses pre-analysis plans, which can make unexpected heterogeneity hard to discover. [WA p. 2]
32. With a hundred independent binary covariates unrelated to the effect, about five would show |t| > 2 for a difference in effects; remedies: pre-analysis plans or multiple-testing corrections (List, Shaikh & Xu 2016). [AIR §10.1 p. [57]]
33. Bonferroni-type corrections can be conservative when tests are correlated. [AIR §10.2 p. [58]]
34. A single data-driven partition will not find all heterogeneity and does not say which covariates matter. [AIR §10.3 p. [59]]

## Equations (identical in both languages)

Notation: covariates X (the DR article uses L for confounders), treatment A, counterfactuals Y^{a=1}, Y^{a=0}, propensity e(x).

1. CATE:
$$\tau(x)=E\big[Y^{a=1}-Y^{a=0}\mid X=x\big]$$
Reading: the average effect among people whose features equal x.

2. Identification under exchangeability given X and positivity:
$$\tau(x)=E[Y\mid A=1,X=x]-E[Y\mid A=0,X=x]$$

3. T- and S-learners:
$$\hat\tau_{T}(x)=\hat\mu_1(x)-\hat\mu_0(x),\qquad \hat\tau_{S}(x)=\hat\mu(x,1)-\hat\mu(x,0)$$

4. X-learner:
$$\tilde D_i^{1}=Y_i^{1}-\hat\mu_0(X_i^{1}),\qquad \tilde D_i^{0}=\hat\mu_1(X_i^{0})-Y_i^{0},\qquad \hat\tau(x)=g(x)\,\hat\tau_0(x)+\big(1-g(x)\big)\,\hat\tau_1(x)$$

5. Chance of at least one false "discovery" among m independent tests at level α:
$$1-(1-\alpha)^{m},\qquad 1-0.95^{20}\approx0.64$$
(Standard probability; the multiple-testing article covers it. Only use with the independence caveat.)

## Worked example (`example.py`, output in `example.stdout.txt`)

Original synthetic data, numpy only, seeds 2019 (Part A) and 2016 (Part B); ~1.3 s single-threaded (the script sets OPENBLAS_NUM_THREADS=1 before importing numpy); output identical under numpy 1.26.4 and 2.x.

**Part A (meta-learners).** One covariate x ~ U(0,1); randomized treatment with p = 0.1 (about 200 treated of n = 2000); μ0(x) = 2 sin(2πx) + 1[x > 0.5]; τ(x) = 0.5 + 2x; Y = μ0 + Aτ + N(0,1). 200 data sets. Learners: S = one least-squares model with features (degree-5 polynomial in x, A), no interaction, so its CATE is constant; T = degree-5 polynomial fits per arm, difference; X = first stage as T, second stage linear regression of imputed effects on x, g = p = 0.1 (known randomization probability). Error measured on a 300-point grid, overall and by thirds of x.

Output: true mean CATE by third 0.833, 1.500, 2.167.

| learner | rmse all | low | mid | high | bias low | bias high |
|---|---|---|---|---|---|---|
| S | 0.585 | 0.703 | 0.215 | 0.698 | 0.669 | −0.664 |
| T | 0.191 | 0.201 | 0.158 | 0.210 | 0.015 | 0.019 |
| X | 0.113 | 0.126 | 0.090 | 0.119 | 0.007 | 0.011 |

Readings: the additive S-learner returns one number and so overstates the effect for low x by 0.669 and understates it for high x by 0.664 — the heterogeneity is averaged away (the average subgroup is fine, rmse 0.215). T captures the shape but is noisy because μ1 is fitted from about 200 points. X uses the many controls to impute effects for the treated and a simple model for τ, cutting rmse from 0.191 to 0.113. Caveat: X was told the CATE is linear (second stage linear); this is the "structural knowledge" Künzel et al. describe, and it would hurt if wrong.

**Part B (subgroup search).** Randomized experiment, n = 1000, p = 0.5, 20 independent binary covariates unrelated to anything, Y = 0.2A + N(0,1): the true effect is 0.2 for everyone. 500 data sets. For each covariate j, a z statistic compares the effect when Xj = 1 with when Xj = 0 (difference of differences in means, Welch-type variance). Naive: search all 20 on all data. Honest: choose the covariate with the largest |z| on half A (500 units), retest only that one on half B.

Output: naive share with some |z| > 1.96 = 0.670; mean of the largest of the 40 subgroup effect estimates = 0.339 (truth 0.2). Honest: share significant on half B = 0.066; mean effect of the chosen (higher-effect) subgroup on half B = 0.206.

Readings: 1 − 0.95^20 ≈ 0.64 for independent tests; observed 0.670 (Monte Carlo SE ≈ √(0.67·0.33/500) ≈ 0.021, so consistent). The biggest subgroup estimate overstates the effect by about 0.14 (0.339 vs 0.2) because it was selected for being big. Holding out half the data restores the 5% error rate (0.066; MC SE ≈ 0.010) and an unbiased subgroup estimate (0.206), at the price of half the sample for the test. This is the logic of honest estimation (AI16) in its simplest form, not their algorithm.

## Exercises (with worked answers)

1. **Understanding.** Why can't we estimate τ(x) by fitting a regression of "individual effect" on x? What do the T- and X-learners do instead?
   *Answer:* Each unit shows only Y(1) or Y(0), so the individual effect is never observed and there is no label to fit (WA p. 5; K p. 3). T fits each arm's outcome separately and subtracts; X uses one arm's fitted outcome model to impute an effect for each unit of the other arm, then regresses these imputed effects on x (K p. 4).

2. **Hand calculation.** (a) HR's second example: risks under no treatment / treatment are 0.8 / 0.9 when V = 1 and 0.1 / 0.2 when V = 0. Is there additive effect modification? Multiplicative? (b) Half the population has V = 1. What is the average risk difference? (c) If you test 20 independent covariates at the 5% level when none modifies the effect, what is the chance of at least one "significant" result?
   *Answer:* (a) Risk differences 0.1 and 0.1: no additive modification; ratios 0.9/0.8 = 1.125 and 0.2/0.1 = 2: multiplicative modification (HR p. 48). (b) 0.5 × 0.1 + 0.5 × 0.1 = 0.1 (D p. 18 identity). (c) 1 − 0.95^20 = 0.642; the example's Part B gives 0.670 with 500 repetitions.

3. **Boundary / counterexample.** A colleague fits Y ~ A + flexible(x) with no interaction, finds the coefficient of A is 1.5 with a narrow interval, and concludes "the effect is about 1.5 for everyone". What is wrong?
   *Answer:* An additive model forces a constant effect (D p. 147); it cannot reveal heterogeneity. In Part A the additive S-learner overstates the effect for low x by 0.669 and understates it for high x by 0.664, while its rmse in the middle third is small (0.215). The coefficient can be a reasonable summary of the average while being wrong for most subgroups.

4. **Evidence judgment.** A paper reports that a training programme works only for people over 50 (p = 0.01). The analysis examined 30 baseline variables, and the age split was chosen after looking. How much weight does the finding carry and what would make it credible?
   *Answer:* Little on its own: with many looks a small p-value is expected by chance (AIR p. [57]: ~5 of 100 irrelevant covariates show |t| > 2), and the selected estimate is inflated (Part B: 0.339 vs true 0.2). Credible versions: prespecified in a pre-analysis plan; corrected for multiple testing; or found on one part of the data and confirmed on held-out data or a new study (honest estimation, AI16; Part B: 0.066 rejection, 0.206 estimate).

5. **Transfer / method choice.** (a) An online platform has 2 million untreated users and 20,000 treated, with many features; it wants per-user effect estimates to target an offer. (b) A hospital wants a short rule for which patients should get a drug, with confidence intervals for each group. Which approaches fit?
   *Answer:* (a) Strongly unbalanced, large data: an X-learner with a flexible base learner (K: designed for unbalanced groups; rule of thumb RF for big data), or a causal forest if pointwise intervals are needed (WA). Check overlap and, if not randomized, unconfoundedness. (b) A causal tree with honest estimation gives a few interpretable leaves with valid intervals (AI16 pp. [2], [15]); AIR p. [59] notes partitions suit people applying simple rules, but a single partition will not find all heterogeneity.

## Chinese terminology

| English | Chinese | note |
|---|---|---|
| heterogeneous treatment effects | 异质性处理效应 | catalogue |
| treatment effect heterogeneity | 处理效应异质性 | |
| individual (treatment) effect | 个体（处理）效应 | |
| conditional average treatment effect (CATE) | 条件平均处理效应（CATE） | |
| average treatment effect (ATE) | 平均处理效应（ATE） | |
| effect modification / effect modifier | 效应修饰 / 效应修饰变量 | |
| additive / multiplicative scale | 加法尺度 / 乘法尺度 | |
| risk difference / risk ratio | 风险差 / 风险比 | |
| qualitative effect modification | 定性效应修饰 | |
| transportability | 可迁移性 | |
| unconfoundedness / ignorability | 无混杂性 / 可忽略性 | |
| overlap / positivity | 重叠 / 正值性 | |
| meta-learner (in this sense) | 元学习器（此处指 CATE 元算法） | stacking owns 元学习器 as alias; don't add it |
| base learner | 基学习器 | |
| S-/T-/X-learner | S-学习器 / T-学习器 / X-学习器 | |
| imputed treatment effect | 填补的处理效应 | |
| causal tree / causal forest | 因果树 / 因果森林 | |
| honest estimation / honesty | 诚实估计 / 诚实性 | |
| adaptive estimation | 自适应估计 | |
| recursive partitioning | 递归划分 | |
| double-sample tree | 双样本树 | |
| infinitesimal jackknife | 无穷小刀切法 | |
| pre-analysis plan | 预分析计划 | |
| subgroup analysis | 亚组分析 | |
| multiple testing | 多重检验 | published |
| p-hacking | p 值操纵（p-hacking） | |
| coverage (of confidence intervals) | 覆盖率 | |

## Pitfalls for the writer

- **CATE ≠ individual effect.** τ(x) averages over everyone with features x; individuals with the same x can still differ (K p. 3).
- **Scale dependence.** "Effect modification" must name the scale (HR p. 48). The example uses the additive scale (differences in means).
- **Meta-learner conclusions are conditional.** K say none is uniformly best; our Part A result depends on giving the X-learner a correctly simple second stage and on the 10% treated share. Do not generalize.
- **The S-learner's failure here is about the additive base learner.** With trees or interactions, S-learners can model heterogeneity (K p. 6). Say "an additive S-learner".
- **Causal forest guarantees** are asymptotic and need honesty, subsampling rates, overlap and Lipschitz conditions; WA report coverage decaying past d = 10 in one setup.
- **Honest ≠ free.** Sample splitting costs precision (AI16 Table 1 ratios; Part B uses half the data for the test).
- **Observational data**: all of this needs unconfoundedness and overlap; AI16's main text assumes complete randomization and adds propensity weighting in §7.
- **Multiple-testing arithmetic** assumes independent tests; with correlated covariates the inflation is smaller (AIR p. [58]).
- Publication venues: AI16 PNAS via DOI on the arXiv page; WA JASA and K PNAS via Ding's bibliography. None of the journal versions was read; cite the arXiv versions.
- Do not mention software packages (grf etc.) beyond WA's footnote if at all.
