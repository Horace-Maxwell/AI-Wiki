# difference-in-differences — research fact sheet (batch 017)

Catalogue: `difference-in-differences|双重差分|Difference-in-differences` (causal group, `src/data/catalogue.txt` line 825).
Researched 2026-12-03 by a Claude research-and-writing subagent. Fact cutoff 2026-09-04. Newest source: Hernán & Robins PDF of 19 August 2026. Nothing time-sensitive; no claims about current practice beyond what Roth et al. (Jan 2023) report.

## Scope

**This article answers:** what difference-in-differences (DiD) estimates (the average effect on the treated, ATT), the two-group two-period identification argument from parallel trends plus no anticipation, why the 2x2 DiD equals a two-way fixed effects (TWFE) regression coefficient, the classic minimum-wage study as the textbook example, event-study plots and pre-trend checks with their limits (low power, pre-test bias), sensitivity to the outcome scale, covariates, clustering of standard errors, and the staggered-adoption problem (already-treated units used as controls; negative weights) with the clean-comparison remedy.

**Belongs to neighbours (link, do not re-teach):**
- `potential-outcomes` (published) — notation, ATT, SUTVA. Link.
- `confounding` (published) — what unmeasured confounding is; DiD tolerates confounding that is constant over time. One sentence + link.
- `randomized-experiments` (published) — the benchmark DiD imitates; design-based inference. Link.
- `propensity-scores`, `inverse-probability-weighting` (published) — used by covariate-adjusted DiD estimators; one sentence + link.
- `causal-inference`, `backdoor-adjustment` (published) — overview and the adjustment route DiD replaces.
- `doubly-robust-estimation`, `heterogeneous-treatment-effects` (published during this batch → link); `instrumental-variables`, `regression-discontinuity` (this batch, unpublished → inline code).
- `linear-regression`, `hypothesis-testing`, `statistical-power`, `confidence-intervals` (published) — link for regression, test logic, power.

## Kind and level

- kind: `concept`
- level: `intermediate`

## Sources actually read

| id | what |
|---|---|
| `roth-santanna-did-2023-scoped-017` | J. Roth, P. H. C. Sant'Anna, A. Bilinski, J. Poe, "What's Trending in Difference-in-Differences? A Synthesis of the Recent Econometrics Literature", arXiv:2201.01194 v3 (9 Jan 2023; paper dated 11 Jan 2023), 58 pp. Read: abstract and §1 pp. 1–4; §2 pp. 5–9 in full; §3.1–3.2 pp. 9–15; §3.3 opening pp. 15–17 (Callaway–Sant'Anna ATT(g,t), eq. 8); §3.5 pp. 20–22; §4.1 p. 22; §4.2 opening p. 23; §4.3–4.4 pp. 28–32; §4.5 opening pp. 32–34 (Rambachan–Roth M̄); §4.6 pp. 35–36; §5.1 opening p. 37; §7 and Table 1 pp. 46–47. Not read: rest of §3.3–3.4, §4.2 estimators, §4.5 bracketing, §5 details, §6. |
| `goodman-bacon-timing-2018-scoped-017` | A. Goodman-Bacon, "Difference-in-Differences with Variation in Treatment Timing", NBER Working Paper 25018 (September 2018). Read: abstract; Introduction pp. 1–5; §I pp. 5–9 (Figure-2 2x2 definitions, Theorem 1, weights, K² 2x2s, treatment-variance intuition); §II pp. 10–15 (2x2 = ATT + trend bias; VWATT, VWCT, ΔATT; interpretation i). Not read: §II.ii onwards, §§III–VI, appendix; the 2021 *Journal of Econometrics* version was NOT read. |
| `card-krueger-minimum-wage-1993-scoped-017` | D. Card & A. B. Krueger, "Minimum Wages and Employment: A Case Study of the Fast Food Industry in New Jersey and Pennsylvania", NBER Working Paper 4509 (October 1993). Read: abstract; Introduction pp. 2–4; §I pp. 4–5; §II pp. 5–10 (sample design, response rates); §III "Differences-in-Differences" pp. 11–13 and regression-adjusted opening pp. 13–15; Table 3 (PDF p. 49). The 1994 *American Economic Review* version was NOT read. |
| `hernan-robins-what-if-2026-scoped-016` | Existing ID reused unchanged. For this topic: Technical Point 7.3 "Difference-in-differences and negative outcome controls", p. 106 (by running head). |

Not read (mentioned only as reported): Snow 1855; Callaway & Sant'Anna 2021; Sun & Abraham 2021; de Chaisemartin & D'Haultfœuille 2020; Borusyak, Jaravel & Spiess; Rambachan & Roth; Roth 2022; Kahn-Lang & Lang 2020; Bertrand, Duflo & Mullainathan 2004; Angrist & Pischke 2009; Stevenson & Wolfers 2006; Card 1990; Meyer 1995; Abadie 2005; Sofer et al. 2016.

Abbreviations: R = Roth et al. 2023 (v3); GB = Goodman-Bacon 2018 WP; CK = Card & Krueger 1993 WP; HR = What If.

## Key claims

**Setup and identification**
1. The canonical setting: two periods, a treated population treated between them and a comparison population untreated in both; the key assumption is parallel trends, plus no anticipation; together they identify the ATT. [R §1 p. 2; §2.1 p. 5]
2. Target: ATT in period 2, τ₂ = E[Y₂(1) − Y₂(0) | D = 1]; Y₂(0) is never observed for the treated. [R §2.2 p. 6; §2.3 p. 6]
3. Parallel trends: E[Y₂(0) − Y₁(0) | D = 1] = E[Y₂(0) − Y₁(0) | D = 0]. It holds if Y_it(0) = α_i + φ_t + ε_it with ε mean-independent of D; it allows selection on levels (α_i) but requires the selection bias to be the same in both periods. [R §2.3 p. 6]
4. No anticipation: the treatment has no effect before it starts (Y_i1(0) = Y_i1(1) for treated units); otherwise the treated group's change includes anticipation effects. [R §2.3 p. 7]
5. Under these, τ₂ = E[Y₂ − Y₁ | D = 1] − E[Y₂ − Y₁ | D = 0]: the counterfactual for the treated is its own pre-period mean plus the control group's change. [R §2.3 p. 7]
6. Estimation: replace expectations with sample means; the same number is the OLS coefficient on the post × treated term in a TWFE regression with unit and period fixed effects; with N i.i.d. units (or many clusters of both kinds) and clustered standard errors, inference is asymptotically valid. [R §2.4 pp. 8–9]
7. Hernán & Robins present DiD as a use of a negative outcome control: the pre-treatment outcome C cannot be affected by treatment, so E[C|A=1] − E[C|A=0] measures confounding; under additive equi-confounding the effect in the treated is the treated–untreated difference in Y minus that difference in C. It needs outcome measures on the same scale and additive equi-confounding; Sofer et al. give more general methods. [HR Technical Point 7.3 p. 106]
8. Goodman-Bacon calls DD the most common and oldest quasi-experimental design, dating it to Snow's 1855 cholera analysis (as he reports); a 2x2 DD estimate equals the interaction coefficient in a group × post regression and, under common trends, identifies the ATT. [GB p. 1]

**Classic example**
9. On 1 April 1992 New Jersey's minimum wage rose from $4.25 to $5.05; Card and Krueger surveyed 410 fast-food restaurants in New Jersey and eastern Pennsylvania (where it stayed $4.25) before (Feb–Mar 1992) and after (Nov–Dec 1992). [CK abstract; pp. 2–3, 6–7]
10. Table 3: FTE employment per store, Pennsylvania 23.33 → 21.17 (change −2.16), New Jersey 20.44 → 21.03 (change +0.59); the difference in differences is 2.76 FTE (about 13%), t-statistic 2.03 (SE 1.36). (21.17 is read from the table where OCR is unclear; it equals 23.33 − 2.16.) [CK pp. 11–12; Table 3]
11. Card and Krueger used high-wage New Jersey stores, which the law should not affect, as a check on the Pennsylvania control: their change (−2.16, balanced sample) was close to Pennsylvania's (−2.28). [CK p. 12]
12. Employment fell at unaffected stores, which they attribute to the worsening regional economy; the increase took effect during a recession. [CK pp. 3, 13]

**Threats to parallel trends**
13. Reasons parallel trends may fail: time-varying confounders (e.g. different macro shocks), and dependence on functional form — parallel trends in levels generally rules out parallel trends in logs (Roth & Sant'Anna 2022, as reported); it holds for all monotone transformations essentially only under (near) random assignment. [R §4.1 p. 22]
14. Conditioning on pre-treatment covariates (conditional parallel trends) plus an overlap condition can make the assumption more credible. [R §4.2 p. 23] Roth et al. recommend doubly-robust estimators as a natural default when conditioning, regression adjustment under weak overlap. [R §4.6 p. 35]
15. Common practice is to test for pre-trends with leads in an event-study regression; with a common start date the lead coefficient equals a DiD between pre-periods. [R §4.3 pp. 28–29]
16. Problems with pre-trend tests: parallel pre-trends need not imply parallel post-trends (Kahn-Lang & Lang's height example); tests often have low power; conditioning on passing the test induces pre-test bias; and they give no guidance when a pre-trend is found. With a linear violation and no effect, |β₋₁| = |β₁|, so a violation detected half the time also yields a spurious "effect" half the time — 10 times the nominal 5%. [R §4.4 pp. 30–31]
17. Roth (2022), as reported, found in simulations calibrated to published papers that linear violations detected only 50% of the time often produce biases as large as the estimated effect. [R §4.4 p. 31]
18. Sensitivity analysis (Rambachan & Roth): bound the post-period violation by M̄ times the largest pre-period violation and report the "breakdown" M̄. [R §4.5 pp. 32–33; §4.6 p. 36]
19. Few treated clusters make standard cluster-robust inference unreliable; a rule of thumb is to cluster at the level at which treatment is assigned. [R §5.1 p. 37; Table 1 p. 47]

**Staggered adoption**
20. In applications units are often treated at different times; Goodman-Bacon reports that half of 93 DD papers in five journals in 2014/2015 had timing variation. [GB p. 1, fn. 4] R uses Medicaid expansion as the running example. [R §3 p. 9]
21. The static TWFE coefficient with staggered timing is a weighted average of all possible 2x2 DiDs; weights depend on group sizes and on the variance of the treatment dummy, highest for groups treated mid-panel. [GB pp. 2, 7–9 Theorem 1] With K timing groups and a never-treated group there are K² distinct 2x2s. [GB p. 8]
22. Some 2x2s use already-treated units as controls; when effects change over time, those changes are subtracted (ΔATT term), which can bias the estimate away from the sign of the true effect; this is not a failure of the DiD design but of the single-coefficient specification. [GB pp. 3, 12]
23. Roth et al.: TWFE makes "forbidden comparisons" between already-treated units; with heterogeneous effects, weights can be negative and the coefficient can have the wrong sign even if all effects are positive; long-run effects often get negative weight. With homogeneous effects TWFE recovers the effect. [R §1 p. 2; §3.2 pp. 12–14; §3.5 p. 20]
24. The dynamic (event-study) TWFE specification has similar problems when effects differ across adoption cohorts; leads can be non-zero even under parallel trends (Sun & Abraham, as reported). [R §3.2 pp. 14–15; §4.3 p. 30]
25. Remedy: estimate group-time effects ATT(g,t) by comparing cohort g's change from g−1 to t with that of not-yet-treated (or never-treated) units, then aggregate with chosen weights (Callaway & Sant'Anna). [R §3.3 pp. 16–17] Roth et al. recommend such heterogeneity-robust estimators unless effects are confidently homogeneous; in their experience these estimators usually give similar answers. [R §3.5 pp. 20–21; Table 1 p. 47]

## Equations (identical in both languages)

ATT: $$\tau=\mathbb{E}\left[Y_{i2}(1)-Y_{i2}(0)\mid D_i=1\right]$$
Parallel trends: $$\mathbb{E}\left[Y_{i2}(0)-Y_{i1}(0)\mid D_i=1\right]=\mathbb{E}\left[Y_{i2}(0)-Y_{i1}(0)\mid D_i=0\right]$$
Identification: $$\tau=\mathbb{E}\left[Y_{i2}-Y_{i1}\mid D_i=1\right]-\mathbb{E}\left[Y_{i2}-Y_{i1}\mid D_i=0\right]$$
TWFE: $$Y_{it}=\alpha_i+\phi_t+\beta D_{it}+\varepsilon_{it}$$

Symbols: i unit, t period (1 before, 2 after); D_i = 1 for the treated group; Y_it(1), Y_it(0) potential outcomes with and without treatment; α_i unit effect; φ_t period effect; D_it = 1 if unit i is treated in period t.

## Worked example (`example.py`, output in `example.stdout.txt`)

Original synthetic toy, numpy only, ~0.4 s, seeds 2017–2020. All data invented.

**A — 2x2, 400 units per group, treated start 2 higher, common trend 1.5, true ATT 2.0.**
- parallel: means treated 12.065 → 15.492, control 10.034 → 11.623; post-period difference 3.869; treated before–after 3.427; DiD 1.838 (SE 0.103); TWFE slope 1.838 (identical).
- violated (treated trend +0.8): post difference 4.805; before–after 4.311; DiD 2.774 (SE 0.103) ≈ 2 + 0.8.

**B — event study, 300 per group, periods −4…+2, reference −1, effect 2 from period 0.**
- parallel: −4:+0.12 −3:+0.08 −2:−0.18 −1:0 | 0:+1.96 +1:+2.07 +2:+2.06
- diverging 0.3/period: −4:−0.73 −3:−0.44 −2:−0.20 | 0:+2.42 +1:+2.76 +2:+3.02 (truth plus 0.3·period)

**C — pre-test power, linear differential trend 0.55/period, no effect, 50 per group, 4000 repeats.**
- pre-trend test rejects 0.4925; spurious "effect" significant 0.4933; among runs passing the pre-test 0.6601; mean "effect" 0.551 overall, 0.664 among passing runs (pre-test bias: the pre and post DiDs share period −1, negatively correlated).

**D — staggered adoption, no noise, 10 periods: 50 units adopt at t=2, 50 at t=7, 10 never; effect 1, 2, 3, … after adoption.**
- true average effect over treated unit-periods 4.231; smallest effect 1.0; static TWFE −0.127 (wrong sign).
- decomposition: early vs never +5.000 (w 0.057); late vs never +2.500 (w 0.152); early vs late-not-yet +3.000 (w 0.158); late vs early-already-treated −2.000 (w 0.633); weights sum 1.000; weighted sum −0.127 (= TWFE exactly).
- group-time ATTs against not-yet-treated, size-weighted: 4.231 (truth 4.231).

Hand checks: late-vs-early 2x2 = (late's mean effect t=7–10: 2.5) − (early's effect change from mid t=2–6 mean 3 to t=7–10 mean 7.5: 4.5) = −2.0. Early vs never = mean of 1…9 = 5. Late vs never = mean of 1…4 = 2.5. Early vs late = early's mean effect in t=2–6 (3) − 0 = 3. True average: early contributes 9 cells (1…9, sum 45) ×50, late 4 cells (1…4, sum 10) ×50; (45+10)/13 = 4.231.

## Exercises (with worked answers)

1. **Understanding.** Why does DiD tolerate a treated group that starts at a higher level, but not one that was already growing faster?
   *Answer:* Parallel trends allows selection on levels (α_i) but not on trends: the unit effect cancels in each group's change, a group-specific trend does not (R p. 6). Part A: the 2-point head start does not bias DiD (1.838, within sampling error of 2); an extra trend of 0.8 gives 2.774.
2. **Hand calculation.** Card & Krueger Table 3: PA 23.33 → 21.17, NJ 20.44 → 21.03. Compute the DiD and state what it identifies under which assumption.
   *Answer:* (21.03 − 20.44) − (21.17 − 23.33) = 0.59 + 2.16 = 2.75 FTE (paper reports 2.76 from unrounded means, t = 2.03). Under parallel trends (NJ stores' employment would have changed like PA stores') and no anticipation, it is the average effect of the higher minimum on NJ stores. Their high-wage NJ check (−2.16 vs −2.28) supports but does not prove the PA control (CK p. 12).
3. **Boundary / counterexample.** An event study shows no significant pre-trends. Is parallel trends established? Use Part C.
   *Answer:* No. Pre-trend tests often lack power; in Part C a linear violation is caught only 49% of the time, yet the "effect" is significant 49% of the time with no true effect, and 66% among runs that pass the pre-test, with a larger average estimate (0.664 vs 0.551) — pre-test bias (R pp. 30–31). Also parallel pre-trends need not continue (height example). Report power, sensitivity (M̄), and context.
4. **Evidence judgment / staggered.** A paper estimates a static TWFE with states adopting a policy in different years and reports a small negative effect, while event-time plots look positive. What might be going on?
   *Answer:* With effects that grow over time, the TWFE coefficient mixes clean 2x2s with comparisons that use already-treated states as controls; their growing effects are subtracted (GB pp. 3, 12; R pp. 12–14). Part D: every effect ≥ 1 but TWFE = −0.127 because 63.3% of the weight sits on the late-vs-already-treated comparison (−2.0). Use group-time ATTs with not-yet-treated controls (4.231 = truth).
5. **Transfer / method choice.** A retailer rolls out a new checkout in 30 of 200 stores in the same week and wants its effect on weekly sales. Design the analysis.
   *Answer:* Common timing → 2x2 or event-study TWFE is interpretable (R Table 1). Check pre-period event-study coefficients for several weeks, but assess power and report a sensitivity analysis. Think about scale (sales vs log sales). Condition on store covariates if trends plausibly differ by region (doubly-robust DiD). Cluster SEs by store (treatment assigned by store). If the 30 stores were chosen for expected success, parallel trends is doubtful; prefer randomizing the rollout (`randomized-experiments`).

## Chinese terminology

| English | Chinese | note |
|---|---|---|
| difference-in-differences (DiD) | 双重差分（DiD） | catalogue title |
| parallel trends assumption | 平行趋势假设 | |
| no anticipation | 无预期效应（无预期） | |
| treated group / comparison (control) group | 处理组 / 对照组 | |
| average treatment effect on the treated (ATT) | 处理组平均处理效应（ATT） | as in potential-outcomes |
| two-way fixed effects (TWFE) | 双向固定效应（TWFE） | |
| unit / period fixed effect | 个体固定效应 / 时期固定效应 | |
| event study | 事件研究 | |
| pre-trend, pre-test | 事前趋势，预检验 | |
| pre-test bias | 预检验偏差 | |
| staggered adoption | 交错采纳（交错实施） | |
| already-treated / not-yet-treated / never-treated | 已处理 / 尚未处理 / 从未处理 | |
| forbidden comparison | 禁止比较 | |
| negative weights | 负权重 | |
| group-time average treatment effect | 组别-时期平均处理效应 ATT(g,t) | |
| negative outcome control | 阴性对照结果 | |
| additive equi-confounding | 加性等量混杂 | |
| full-time equivalent (FTE) | 全职当量 | |
| clustered standard errors | 聚类标准误 | |
| sensitivity analysis, breakdown value | 敏感性分析，临界值 | |
| overlap | 重叠性 | |
| functional form | 函数形式 | |

## Pitfalls for the writer

- DiD identifies the effect **on the treated** under parallel trends; it is not the population ATE.
- Parallel trends is about **untreated potential outcomes**; it cannot be tested after treatment. Pre-trend checks are indirect.
- Card & Krueger: cite the 1993 NBER WP numbers; do not describe the later debate or the AER version (not read). Their conclusion "challenges the prediction" — do not say they proved minimum wages raise employment.
- Snow 1855, Callaway–Sant'Anna, Sun–Abraham, Rambachan–Roth, Roth 2022, Kahn-Lang & Lang: second-hand via R or GB. Goodman-Bacon is the 2018 WP, not the 2021 journal article.
- Negative weights arise in TWFE with staggered timing **and heterogeneous (time-varying) effects**; with a constant effect TWFE is fine.
- Part D has no sampling noise by design; it isolates the estimand problem. The 63.3% weight is specific to this toy (10 periods, adoption at 2 and 7).
- Part A's DiD 1.838 vs truth 2.0 is sampling error (≈1.6 SE); don't call it bias.
