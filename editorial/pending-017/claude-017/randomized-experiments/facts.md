# randomized-experiments — research fact sheet (batch 017)

Catalogue: `randomized-experiments|随机对照实验|Randomized experiments` (causal group, `src/data/catalogue.txt` line 820).
Researched 2026-12-03 by a Claude research-and-writing subagent. Fact cutoff 2026-09-04. Newest source: Hernán & Robins PDF of 19 August 2026. Nothing time-sensitive; no claims about current industry practice beyond what the 2009 Kohavi survey reports.

## Scope

**This article answers:** what makes an experiment randomized, why random assignment yields exchangeability and an unbiased difference in means, the two classic modes of inference (Fisher's randomization test of the sharp null; Neyman's unbiased estimator with its conservative variance), chance imbalance in small trials and what blocking (stratification) and rerandomization do about it, conditional randomization, practical failure modes (noncompliance: intention-to-treat vs as-treated vs per-protocol; interference; limits of external validity), and online controlled experiments (A/B tests: OEC, A/A tests, sample size rule, novelty/primacy effects).

**Belongs to neighbours (link, do not re-teach):**
- `causal-inference` (published) — why randomization works in one equation; the observational vs randomized contrast with 200,000 people. Link, don't repeat.
- `confounding` (published) — randomization removes common causes; one sentence + link.
- `potential-outcomes` (this batch, unpublished → inline code) — notation, SUTVA, ATE/ATT, selection-bias decomposition.
- `permutation-tests` (published) — mechanics of enumeration, two-sided conventions, the (b+1)/(B+1) Monte Carlo rule. Link; here only the experimental logic of Fisher's test.
- `hypothesis-testing`, `p-values`, `confidence-intervals`, `statistical-power`, `multiple-testing` (published) — link for test logic, interpretation, power, multiplicity.
- `sampling-bias` (published) — random sampling vs random assignment.
- `multi-armed-bandits` (published) — adaptive allocation as an alternative to fixed A/B splits; one sentence.
- `instrumental-variables`, `heterogeneous-treatment-effects`, `propensity-scores` (unpublished → inline code).

## Kind and level

- kind: `concept`
- level: `beginner`

## Sources actually read

| id | what |
|---|---|
| `hernan-robins-what-if-2026-scoped-016` | What If (19 Aug 2026 PDF), printed page = PDF − 9. For this topic: Chapter 2 pp. 13–24 in full (§§2.1–2.4, Technical Points 2.1–2.3, Fine Points 2.1–2.2, margins); §3.1–3.3 pp. 27–33 (identifiability conditions, chance imbalance remark p. 30, positivity by design p. 32). Existing ID reused unchanged. |
| `ding-first-course-2023-scoped-017` | Peng Ding, *A First Course in Causal Inference*, arXiv:2305.18793 v2 (3 Oct 2023), printed page = PDF − 26. For this topic: Chapter 3 pp. 25–28 and 35–39 (§3.1 CRE, §3.2 FRT, §3.5 history: Lind, lady tasting tea, Fisherian principles; §3.6.1 other sharp nulls); Chapter 4 pp. 43–47 (§§4.1–4.2, Neyman's theorem and its interpretation); Chapter 5 pp. 59–60 (§5.1) and pp. 70–72 (§5.3.3 SRE vs CRE), p. 75 (§5.5 practical questions); Chapter 6 pp. 81–82 (§6.1.1 rerandomization design); §10.2 pp. 141–142 (randomization balances potential outcomes). |
| `athey-imbens-econometrics-rct-2016-scoped-017` | S. Athey & G. W. Imbens, "The Econometrics of Randomized Experiments", arXiv:1607.00698 v1 (July 2016), 85 pp.; cited by the bracketed page numbers. Read: §1 pp. 1–3 (randomization-based inference, stratification recommendation); §2 pp. 4–7 (randomized vs observational, internal and external validity); §7 opening p. 33 (stratify down to two treated and two control units per stratum; no need for re-randomization); §7.3 pp. 40–41 (re-randomization); §9 opening pp. 46–47 (noncompliance, ITT, LATE, bounds, as-treated, per-protocol); §9.5 pp. 54–55 (as-treated estimand). Not read: §§3–6, 8, 10–11 in detail, §7.1–7.2 power and pairing formulas. |
| `kohavi-controlled-experiments-2009-scoped-017` | R. Kohavi, R. Longbotham, D. Sommerfield & R. M. Henne, "Controlled experiments on the web: survey and practical guide", *Data Mining and Knowledge Discovery* 18: 140–181 (2009), author-hosted PDF. Read: abstract p. 140; §3 pp. 149–150 (A/B test, OEC, causality claim); §3.1 pp. 150–151 (terminology: OEC, experimental unit, A/A test); §3.2 pp. 151–152 (t statistic, sample-size formula 16σ²/Δ²); §3.6 pp. 157–158 (limitations); §6.2.1–6.2.4 pp. 174–175 (A/A tests, ramp-up, minimum sample size, 50% split). Not read: §2 examples, §4 MVT, §5 architecture beyond headings. |

Not read (do not cite as read): Fisher 1935, Neyman 1923, Rubin 1980, Lind 1753, Box et al. 1978, Morgan & Rubin 2012, Bruhn & McKenzie 2007, Freedman 2006, Deaton 2010, Shadish–Cook–Campbell 2002, van Belle 2002, Kohavi et al.'s later book. Mentioned only as reported.

Abbreviations: HR = What If; D = Ding 2023 v2; AI = Athey & Imbens 2016 v1; K = Kohavi et al. 2009 (journal pages).

## Key claims

**What randomization buys**
1. An experiment is randomized when the investigator carries out the action and a random device decides who gets it; a deterministic rule (e.g. by sex) invites the criticism that the groups were not comparable. [HR ch. 2 opening p. 13]
2. Randomization does not remove the missing counterfactuals; it makes them missing by chance, so effect measures can be consistently estimated. [HR §2.1 p. 13]
3. With random assignment the groups are exchangeable: had the other group been treated, the same risks would be seen; formally Y^a ⫫ A, and in an ideal randomized experiment association is causation. [HR §2.1 pp. 14–15]
4. Hernán & Robins' "ideal" randomized experiment also has no loss to follow-up, full adherence, a single version of treatment and double-blind assignment; real trials are discussed later in their book. [HR §2.1 p. 14]
5. Randomization balances the potential outcomes across arms, a stronger guarantee than balancing observed covariates; with it ATE = ATT = ATC = the naive difference. [D §10.2 p. 142]
6. Athey & Imbens (following Cochran) define a randomized experiment as one where the assignment mechanism does not depend on unit characteristics, observed or unobserved, and the researcher controls it; this control eliminates selection bias in treated–control comparisons. [AI §2 p. 4; §2.1 p. 5]
7. Randomized experiments cannot answer every causal question: a single-unit question (one firm's merger) or many macroeconomic questions have no experiment, and some experiments are unethical. [AI §2.1 p. 5] Hernán & Robins add that trials are often unethical, impractical or untimely (their heart-transplant example). [HR §2.4 pp. 23–24]
8. Conditional randomization (different probabilities by a covariate L) gives conditional but not marginal exchangeability; the effect is recovered by stratification, standardization or IP weighting, and positivity holds by design. [HR §2.2 pp. 17–18; §§2.3–2.4 pp. 19–23; §3.3 p. 32]

**Completely randomized experiment and Fisher's test**
9. A completely randomized experiment (CRE) fixes n_1 treated and n_0 controls and makes all C(n, n_1) assignments equally likely; i.i.d. coin flips (a Bernoulli experiment) reduce to a CRE once n_1 is conditioned on. [D §3.1 p. 25]
10. Ding reports Fisher's (1935) two advantages of randomization: it creates comparable groups on average and serves as a "reasoned basis" for inference. [D §3.1 p. 26]
11. Fisher's sharp null H_0f: Y_i(1) = Y_i(0) for every unit (Rubin's term "sharp"); under it every missing outcome equals the observed one, so the distribution of any statistic T(Z, Y) is fixed by the design; the p-value is the share of assignments with T at least as extreme, and it is exact in finite samples. [D §3.2 pp. 26–27]
12. For large n the p-value is approximated with random permutations; in a CRE the FRT is therefore also called a permutation test, though the idea is more general. [D §3.2 p. 28]
13. Ding's historical examples: Lind's 1753 scurvy experiment (12 patients, 6 groups of 2; only the citrus pair recovered) gives p = 1/66 = 0.015 under the sharp null; Fisher's lady-tasting-tea design (8 cups, 4 milk-first) gives p = 1/70 = 0.014 for a perfect score. [D §3.5.1–3.5.2 pp. 35–37]
14. Fisherian principles: randomization, replication (with 6 cups the smallest possible p is 1/20 = 0.05; with one patient per Lind group, 1/6), and blocking. [D §3.5.3 p. 38]
15. Other sharp nulls (a known effect τ_i for every unit) can be tested the same way, and inverting such tests gives confidence sets. [D §3.6.1 p. 38]

**Neyman's repeated-sampling inference**
16. Neyman (1923), as Ding reports, showed that in a CRE the difference in means is unbiased for the finite-population average effect, with variance S²(1)/n_1 + S²(0)/n_0 − S²(τ)/n; the usual estimator Ŝ²(1)/n_1 + Ŝ²(0)/n_0 is conservative, overstating the variance by S²(τ)/n, with equality only for constant effects. Here only the assignment is random; potential outcomes are fixed. [D §4.2 pp. 44–45]
17. S²(τ), the variance of individual effects, cannot be estimated because the two potential outcomes are never seen together; counter-intuitively, more heterogeneous effects give a smaller sampling variance. [D §4.2 p. 46]
18. Differences between the two approaches: the FRT works with any statistic and tests the unit-level sharp null; Neyman's result concerns the difference in means and the average effect. [D §4.2 p. 45]
19. Athey & Imbens recommend randomization-based inference (potential outcomes fixed, assignment random) over the sampling-based view common in econometrics. [AI §1 pp. 1–2]

**Imbalance, blocking, rerandomization**
20. A CRE balances covariates only on average; a given assignment can leave strata very unequal, which makes results hard to interpret. [D §5.1 pp. 59–60] Hernán & Robins note that imbalance "might occur by chance" in a marginally randomized experiment. [HR §3.2 p. 30]
21. Ding gives the covariance of the covariate mean difference under a CRE as (n / (n_1 n_0)) S²_X. [D §6.1.1 p. 81]
22. Stratified (blocked) randomization: Ding opens the chapter with Box et al.'s maxim "Block what you can and randomize what you cannot" and shows that, with large strata, the SRE variance is never larger than the CRE variance and is strictly smaller when the covariate predicts the potential outcomes; with a useless covariate the gain vanishes and finite-sample efficiency can even be lost. [D §5 opening p. 59; §5.3.3 pp. 70–72]
23. Athey & Imbens recommend stratifying as much as possible, down to at least two treated and two control units per stratum, but not to pairs (variances cannot be estimated within pairs); with appropriate stratification there should be no need to re-randomize. [AI §1 pp. 2–3; §7 p. 33]
24. Rerandomization discards assignments whose covariate imbalance (Mahalanobis distance) is too large. [D §6.1.1 pp. 81–82] Athey & Imbens: the rejection rule must be fully specified for exact p-values; ignoring it gives conservative p-values; ruling out bad assignments at the design stage (stratification) is simpler. [AI §7.3 pp. 40–41]

**What goes wrong in practice**
25. Noncompliance: some assigned units do not take the treatment (one-sided) or controls obtain it (two-sided); randomization validates comparisons by assignment, not by treatment received. Valid approaches: intention-to-treat (effect of assignment), instrumental variables for the compliers' effect (LATE), or bounds; as-treated and per-protocol comparisons need much stronger assumptions. [AI §9 pp. 46–47; §9.5 pp. 54–55]
26. Internal validity is "easily solved" in well-executed experiments, but not where interference between units is a concern. [AI §2.2 pp. 5–6]
27. External validity cannot be guaranteed by randomization (e.g. people who consent may differ from those who do not); most such concerns are about effect heterogeneity across settings. [AI §2.3 pp. 6–7]

**Online controlled experiments**
28. In an A/B test users are randomly exposed to Control (A) or Treatment (B); an Overall Evaluation Criterion (OEC) is computed per variant; if designed and run properly, the only consistent difference is the change, so OEC differences establish causality. [K §3 p. 149]
29. The experimental unit is usually the user, randomized by an ID in a cookie so the experience stays consistent. [K §3.1 p. 150]
30. An A/A test gives both groups the same experience; it estimates variability for power calculations and tests the system, which should reject the null about 5% of the time at 95% confidence. Kohavi et al. recommend running A/A tests continuously. [K §3.1 p. 151; §6.2.1 p. 174]
31. Their rule for the minimum sample size per variant at 95% confidence and 80% power (citing van Belle) is n = 16σ²/Δ², with σ² the OEC variance and Δ the change to detect; replace 16 by 21 for 90% power. [K §3.2 p. 152]
32. Limitations they list: the test says which variant wins but not why; it measures effects during a few weeks (long-term goals must be in the OEC); primacy and newness effects; the feature must be built; users may see inconsistent variants; launch events. [K §3.6 pp. 157–158]
33. A 50%/50% split maximizes power; a split with treatment share p needs roughly 1/(4p(1 − p)) times as long, about 25 times for 99%/1%. [K §6.2.4 p. 175]

## Equations (identical in both languages)

Difference in means (the basic estimator):
$$\hat\tau=\frac{1}{n_1}\sum_{i:Z_i=1}Y_i-\frac{1}{n_0}\sum_{i:Z_i=0}Y_i$$
Neyman's variance and its conservative estimate:
$$\operatorname{Var}(\hat\tau)=\frac{S^2(1)}{n_1}+\frac{S^2(0)}{n_0}-\frac{S^2(\tau)}{n},\qquad \hat V=\frac{\hat S^2(1)}{n_1}+\frac{\hat S^2(0)}{n_0}$$
Fisher randomization p-value (two-sided via |T|), over all M = C(n, n_1) assignments z^m:
$$p=\frac{1}{M}\sum_{m=1}^{M}\mathbf{1}\left[\,|T(z^m,Y)|\ge|T(Z,Y)|\,\right]$$
Sample-size rule of thumb (per variant; 95% confidence, 80% power):
$$n=\frac{16\,\sigma^2}{\Delta^2}$$

Symbols: Z_i assignment (1 treated); n_1, n_0 arm sizes, n = n_1 + n_0; Y_i observed outcome; S²(1), S²(0) finite-population variances (divisor n − 1) of the potential outcomes; S²(τ) variance of individual effects; Ŝ² the within-arm sample variances; T a test statistic (here the difference in means); σ² outcome variance; Δ the smallest effect worth detecting. Ding's p-value uses T ≥ observed (one-sided); his footnote 3 mentions |T| as one way to get a two-sided version. Plain readings: (1) average the treated, average the controls, subtract; (2) the true spread of that estimate has a third, unobservable term, so the usual formula errs on the safe side; (3) pretend nothing works, replay every possible coin outcome, and count how often the replayed gap is as large as the real one; (4) to detect a change Δ you need about 16 times the variance over Δ² users in each arm.

## Worked example (`example.py`, output in `example.stdout.txt`)

Original synthetic toy, numpy + stdlib (itertools, math), ~0.3 s; seeds 2017–2019. All data invented.

**Part A — one 20-unit trial with a known science table.** X binary (10 each); Y0 = round(40 + 15X + N(0, 6)); Y1 = Y0 + round(N(5, 4)).
- true finite-population ATE **5.1000**
- one CRE assignment: difference in means **8.0000**, Neyman SE **4.7747**, normal 95% interval **[−1.3584, 17.3584]**
- FRT over all **184756** assignments: two-sided p **0.1158**; normal-approximation p **0.0938**
- over all assignments with the (hidden) science table: mean of estimates **5.1000** (unbiased), sd **4.7702**; Neyman formula sd **4.7702** (exact match); sqrt of E[V̂] **4.7971** (conservative)

**Part B — imbalance and blocking.**
- realized assignment: share with X=1 **0.40** treated vs **0.60** control
- share of all assignments with |gap| ≥ 0.4 (7 or more of the 10 X=1 units in one arm): **0.1789** (exact 33052/184756)
- sd of the gap: n = 20 **0.2294**; n = 2000 **0.0224** (formula from claim 21 with half the units X=1)
- correlation between gap and estimate across assignments **0.6204**
- blocked design (5 of 10 treated in each X level), **63504** assignments: mean **5.1000**, sd **3.8437** vs **4.7702** unblocked

**Part C — an A/B test.** 20,000 users per arm, true conversion 0.100 vs 0.106.
- observed **0.1022** vs **0.1060**, difference **+0.0038**, SE **0.0031**, z **1.261**, p **0.2074**; 95% interval **[−0.0021, +0.0098]**
- 4000 A/A tests: share with |z| > 1.96 = **0.0537**
- 4000 repeats of this A/B test: share significant = **0.4920** (simulated power)
- rule of thumb 16σ²/Δ² per arm: **40000** (σ² = 0.09, Δ = 0.006)

**Part D — one-sided noncompliance.** N = 200,000; offer Z random 50%; 60% "motivated" units take it when offered; Y = 50 + 10·motivated + 5·taken + N(0, 8).
- intention-to-treat **3.0055** (exact 3.0000 = 5 × 0.6)
- as-treated **10.7286** (exact 10.7143 = 65 − 38/0.7)
- per-protocol **9.0114** (exact 9.0000 = 65 − 56)
- share taking it when offered **0.6011**; ITT / share **4.9996** (exact 5.0000; the compliers' effect, see `instrumental-variables`)

Writer: everything is synthetic; Part C's power 0.49 and the 40000 rule describe this toy only. The Part A realized assignment is one draw; the 0.1789 share is the property of the design.

## Exercises (with worked answers)

1. **Understanding.** A colleague says: "Randomization guarantees the two groups are the same, so any difference must be the treatment." Correct the statement in two ways.
   *Answer:* (a) Randomization balances groups on average over possible assignments, not in a given one (D pp. 59–60; HR p. 30). In Part B, 17.89% of all 20-unit assignments put 7 or more of the 10 high-X units in one arm. Chance differences are what the standard error and the randomization test quantify. (b) Even a perfectly balanced trial can be spoiled after randomization: noncompliance, dropout, or interference (AI pp. 5–6, 46–47; HR p. 14 lists what an ideal trial assumes).

2. **Hand calculation.** Four units, two treated. Observed outcomes: treated 7 and 9, controls 3 and 5. (a) Compute the difference in means. (b) Compute the exact two-sided Fisher p-value under the sharp null. (c) Compute the Neyman standard error and the normal-approximation p-value, and explain the gap.
   *Answer:* (a) 8 − 4 = 4. (b) Under the sharp null the outcomes stay 7, 9, 3, 5 whatever the assignment. The C(4,2) = 6 assignments give differences 4, −2, 0, 0, 2, −4 (treated pairs {7,9}, {7,3}, {7,5}, {9,3}, {9,5}, {3,5}). Two of six have |T| ≥ 4, so p = 2/6 = 1/3 (one-sided: 1/6). (c) Ŝ²(1) = Ŝ²(0) = 2, V̂ = 2/2 + 2/2 = 2, SE ≈ 1.414, z ≈ 2.83, normal p ≈ 0.005. The normal approximation is meaningless with four units; with n = 4 no assignment can give a two-sided exact p below 1/3. This is Fisher's replication principle (D p. 38).

3. **Boundary / counterexample.** A trial offers a coaching programme to a random half; only 60% of those offered attend. An analyst compares attendees with everyone else and reports an effect of about 10.7. Using Part D, explain what went wrong and which numbers are defensible.
   *Answer:* Attendance is chosen after randomization, by motivated people who would do better anyway, so the as-treated comparison (10.73) and the per-protocol comparison (9.01) are not protected by randomization (AI pp. 46–47, 54–55). The intention-to-treat difference (3.01) is a valid estimate of the effect of the offer. Under extra assumptions (no effect of the offer except through attendance, no one attends without an offer), dividing by the take-up share gives 5.00, the effect among those who attend when offered (`instrumental-variables`).

4. **Evidence judgment.** Part C's A/B test reports +0.38 percentage points, p = 0.21. The product manager writes "the change has no effect". Assess this.
   *Answer:* A large p means the data are compatible with no effect, not that the effect is zero (`p-values`). The 95% interval [−0.0021, +0.0098] includes the true +0.006. The simulated power of this design is only 0.49. Kohavi et al.'s rule asks for about 40,000 users per arm to detect 0.006 with 80% power (K p. 152; `statistical-power`). Before trusting either verdict, an A/A test checks that the pipeline rejects about 5% of the time (0.0537 here; K pp. 151, 174). Novelty or primacy effects could also make a short test misleading (K p. 158).

5. **Transfer / method choice.** You must evaluate a tutoring app in 40 schools. Prior test scores strongly predict outcomes, and pupils share the app with classmates. Propose a design and analysis.
   *Answer:* Randomize whole schools (or at least classes), not pupils, because within-school sharing is interference (AI p. 5; `potential-outcomes`). Block schools by prior-score band before randomizing, with at least two treated and two control schools per block (AI p. 33). Blocking on a predictive covariate lowers the variance: in Part B it cut the sd from 4.77 to 3.84 (D pp. 70–72). Pre-specify the estimator, the difference in school means within blocks, and a randomization test that permutes only within blocks. Avoid ad hoc re-randomization unless the rule is written down (AI pp. 40–41). Report the intention-to-treat effect if some schools do not adopt the app.

## Chinese terminology

| English | Chinese | note |
|---|---|---|
| randomized (controlled) experiment / trial | 随机对照实验 / 随机对照试验 | catalogue title 随机对照实验 |
| random assignment | 随机分配 | contrast 随机抽样 (random sampling) |
| completely randomized experiment | 完全随机化实验 | |
| Bernoulli randomized experiment | 伯努利随机化实验 | |
| marginal / conditional randomization | 边际随机化 / 条件随机化 | as in `confounding` |
| stratified (blocked) randomization, block | 分层（区组）随机化，区组 | |
| matched pairs | 配对设计 | |
| rerandomization | 重随机化 | |
| Fisher randomization test | Fisher 随机化检验 | permutation-tests owns 随机化检验 as alias; use in prose only |
| sharp null hypothesis | 尖锐零假设 | as in `permutation-tests` |
| randomization distribution | 随机化分布 | |
| difference in means | 均值差 | as in `permutation-tests` |
| Neyman variance / conservative | Neyman 方差 / 保守的 | |
| standard error | 标准误 | |
| finite population / super-population | 有限总体 / 超总体 | |
| covariate imbalance | 协变量不平衡 | |
| noncompliance (one-/two-sided) | 不依从（单侧/双侧） | |
| intention-to-treat | 意向治疗分析（ITT） | |
| as-treated / per-protocol | 按实际接受处理分析 / 符合方案分析 | |
| complier, LATE | 依从者，局部平均处理效应 | |
| internal / external validity | 内部效度 / 外部效度 | |
| interference, cluster randomization | 干扰，整群随机化 | |
| A/B test, A/A test | A/B 测试，A/A 测试 | |
| overall evaluation criterion (OEC) | 总体评价指标（OEC） | |
| experimental unit | 实验单元 | |
| primacy / newness (novelty) effect | 首因效应 / 新奇效应 | |
| power, minimum sample size | 功效，最小样本量 | as in `statistical-power` (统计功效) |
| replication | 重复 | Fisher's principle |

## Pitfalls for the writer

- **Average vs realized balance.** Randomization balances in expectation; do not write that it "guarantees equal groups".
- **Two nulls.** Fisher's sharp null (no effect for anyone) ≠ Neyman's null of zero average effect; a small FRT p-value rejects the sharp null, which is a weaker conclusion about the average than it seems; conversely the FRT is not automatically valid for the average null (permutation-tests makes the same point). Keep them apart.
- **Neyman's variance is about the finite population and assignment randomness**; do not present it as the i.i.d. two-sample formula (Ding's footnote p. 45 contrasts them). The conservative estimator equals the familiar unpooled formula.
- **Historical claims are second-hand:** Fisher 1935, Neyman 1923, Lind 1753, Box et al. 1978 via Ding; Cochran, Shadish–Cook–Campbell, Freedman, Deaton via Athey & Imbens; van Belle via Kohavi. Say "as Ding reports" etc.
- **Kohavi et al. 2009** reflects their 2008 experience at Amazon/Microsoft; do not generalize to "industry today". The 16σ²/Δ² rule is approximate and assumes equal arms, 95%/80%.
- **Stratification gains** need a predictive covariate and large-enough strata (D p. 72); Athey & Imbens' "at least two treated and two control per stratum" is their recommendation, not a theorem.
- **Rerandomization** is fine if the rule is specified and analysed accordingly; the problem is undocumented re-draws (AI pp. 40–41).
- Part D's ITT/take-up = 5 interpretation needs the IV assumptions (exclusion, no defiers/one-sided); keep the detail for `instrumental-variables`.
- The FRT in Part A enumerates all 184,756 assignments exactly; do not call it Monte Carlo.
