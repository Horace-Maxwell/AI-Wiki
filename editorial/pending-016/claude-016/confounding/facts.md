# confounding — research fact sheet (batch 016)

Catalogue: `confounding|混杂因素|Confounding` (causal group, `src/data/catalogue.txt` line 814).
Researched 2026-12-03 by a Claude research subagent. Fact cutoff 2026-09-04. The newest source is the authors' online PDF of Hernán & Robins dated 19 August 2026 (before the cutoff); nothing time-sensitive.

## Scope

**This article answers:** what confounding is (bias from common causes of treatment and outcome, i.e. an open back-door path; equivalently a lack of exchangeability), why it biases a naive comparison regardless of sample size, why randomisation removes it, why it cannot be defined or detected from associations alone, how "confounding" (absolute, given the DAG) differs from "a confounder" (relative to the chosen set), measured vs unmeasured confounders, proxies (surrogate confounders), the direction and size of the bias, and sensitivity analysis for unmeasured confounding (Cornfield conditions, Ding–VanderWeele bounding factor).

**Belongs to neighbours (link, do not re-teach):**
- `causal-inference` (this batch) — the general framework: potential outcomes, average causal effect, exchangeability/positivity/consistency, identification. Use these words with a link; one sentence each at most.
- `correlation-causation` (this batch) — Simpson's paradox, Reichenbach's common-cause principle, the three-mechanisms demo. Mention Simpson only as a pointer.
- `structural-causal-models` (this batch) — structural equations, do(·), truncated factorization. Use do(·) notation with a link.
- `causal-graphs` (this batch) — DAG vocabulary, chains/forks/colliders, d-separation. Use "back-door path" and "block" with a link; do not restate d-separation rules.
- `backdoor-adjustment` (this batch) — the back-door criterion, the adjustment formula, which sets are valid, precision. Here: state that confounding is removed by adjusting for a set that blocks every back-door path and link; show only the one-confounder standardisation in the example.
- `collider-bias` (this batch) — selection bias, M-bias, Berkson. Here: only the point that the traditional associational definition of "confounder" can recommend adjusting for a collider (one paragraph + link).
- `frontdoor-adjustment` (this batch) — one-line pointer as a method for unmeasured confounding.
- `randomized-experiments`, `propensity-scores`, `inverse-probability-weighting`, `instrumental-variables`, `difference-in-differences` (catalogue, unwritten) — pointers only.

## Kind and level

- kind: `concept`
- level: `beginner`

## Sources actually read

| id | what |
|---|---|
| `hernan-robins-what-if-2026-scoped-016` | M. A. Hernán & J. M. Robins, *Causal Inference: What If*, authors' online PDF dated 19 August 2026 (`miguelhernan.org/s/hernanrobins_WhatIf_19aug26.pdf`, 365 pp.). Printed page = PDF page − 9 in Part I. Read in full: Chapter 7 "Confounding", pp. 91–107 (§§7.1–7.6, Technical Points 7.1–7.4, Fine Points 7.1–7.4, margin notes); Chapter 8 pp. 109–117 (§§8.1–8.4, start of §8.5) and pp. 121–123 (§8.6, Fine Point 8.2); pp. 118–120 read for the IP-weighting conditions. Same row as the other 016 causal topics. |
| `pearl-causal-overview-2009` | J. Pearl, "Causal inference in statistics: An overview", *Statistics Surveys* 3: 96–146 (2009), read as UCLA tech report R-350 (journal page numbers in running heads). For this topic read §2.1–2.4 (pp. 99–102, incl. footnote 2), §3.3–3.3.3 (pp. 113–117), §4.2 (pp. 128–130, incl. footnote 20). Existing repo ID; row identical to the other 016 causal topics. |
| `peters-janzing-scholkopf-eci-2017-scoped-016` | J. Peters, D. Janzing & B. Schölkopf, *Elements of Causal Inference: Foundations and Learning Algorithms*, MIT Press 2017, open-access PDF (CC BY-NC-ND 4.0) from MIT Press. For this topic read §6.6 pp. 109–117 (Example 6.37 kidney stones, Definitions 6.38–6.39, Remark 6.40, Proposition 6.41, Example 6.42). |
| `cinelli-forney-pearl-good-bad-controls-2022-scoped-016` | C. Cinelli, A. Forney & J. Pearl, "A Crash Course in Good and Bad Controls", UCLA tech report R-493, revised March 2022 (header: forthcoming, *Sociological Methods and Research*), 30 pp. For this topic read pp. 1–5 (introduction, terminology, Models 1–6), p. 13 (sensitivity analysis), pp. 22–26 (appendix: linear Model 1 example, path rules, criteria, Model 1–5 algebra). |
| `ding-vanderweele-sensitivity-2015-scoped-016` | P. Ding & T. J. VanderWeele, "Sensitivity Analysis Without Assumptions", arXiv:1507.03984 **v1** (14 July 2015), 65 pp. Read pp. 1–13 (abstract, §1 introduction, §2 main result with Result 1, worked example, Table 1, thresholds; §3 relation with Cornfield conditions) and pp. 14–16 (§4 illustration: Hammond–Horn smoking data). Not read: §§5 onward, eAppendix proofs, the published journal version (venue not verified from the file read). |

Not read (do not cite): VanderWeele & Ding 2017 "Introducing the E-value" (paywalled; the name "E-value" therefore does not come from a source we read — see pitfalls); Cornfield et al. 1959; Greenland, Pearl & Robins 1999 (the UCLA R-251 file is an image scan without a text layer; not OCR'd); Rosenbaum's sensitivity books; Cinelli & Hazlett 2020; Pearl's *Causality* (the UCLA chapter PDF has broken font encoding).

## Key claims

Abbreviations: HR = `hernan-robins-what-if-2026-scoped-016` (printed pages); P09 = `pearl-causal-overview-2009` (journal pages); ECI = `peters-janzing-scholkopf-eci-2017-scoped-016` (printed pages); CFP = `cinelli-forney-pearl-good-bad-controls-2022-scoped-016` (report pages); DV = `ding-vanderweele-sensitivity-2015-scoped-016` (arXiv v1 pages).

**Definition and structure**
1. Confounding is the bias due to common causes of treatment and outcome; in a causal DAG it appears as an open back-door path A ← L → Y, a noncausal path that has an arrow pointing into the treatment. [HR §7.1 p. 91, incl. margin definition of back-door path]
2. When a common cause exists, the associational risk ratio Pr[Y=1|A=1]/Pr[Y=1|A=0] no longer equals the causal risk ratio Pr[Y^{a=1}=1]/Pr[Y^{a=0}=1]; "association is not causation" then holds even if the study population is arbitrarily large. [HR ch. 7 opening p. 91; §7.1 p. 91]
3. Hernán & Robins call confounding "just a form of lack of exchangeability between the treated and the untreated". [HR ch. 7 opening p. 91; §7.2 p. 93]
4. Typical named forms with the same structure: healthy worker bias (fitness → firefighting and mortality), confounding by indication/channeling (heart disease → aspirin and stroke), reverse causation when subclinical disease drives the "treatment", population stratification / linkage disequilibrium in genetics, and confounding by co-varying pollutants. [HR §7.1 pp. 91–92]
5. The confounder need not itself be a common cause: in Hernán & Robins' Figs 7.2–7.3 a measured L lies on the back-door path created by an unmeasured common cause U, and conditioning on L blocks it, so L is a confounder. [HR §7.3 pp. 95–96]
6. Peters, Janzing & Schölkopf give a distribution-level definition: the effect of X on Y is confounded if p(y | do(x)) ≠ p(y | x). [ECI Definition 6.39, p. 113] (Note the different flavour from HR's structural definition — see pitfalls.)
7. Early statistical descriptions came from Yule (1903, discrete variables) and Pearson et al. (1899, continuous), who called such associations "fictitious"/"spurious"; Hernán & Robins stress the associations are real, they just cannot be read as treatment effects. [HR §7.1 margin note p. 92]

**Why associational definitions fail**
8. Pearl: confounding is a causal concept, so it cannot be defined from the joint distribution; if it could, confounders could be identified and adjusted for from nonexperimental data alone, contradicting the rule that every causal conclusion rests on an untested causal assumption. [P09 §2.2–2.3 pp. 99–100]
9. Example of the failure: any intermediate variable on the causal path from X to Y is associated with both X and Y, yet it is not a confounder. [P09 §2.3 footnote 2, p. 100]
10. The traditional three-condition definition (associated with treatment; associated with outcome given treatment; not on the causal pathway) agrees with the back-door criterion in Figs 7.1–7.3 but wrongly labels L a confounder in the M-shaped Fig. 7.4, where adjusting for L introduces bias. [HR §7.4 pp. 98–99]
11. Pearl: any irreducible sufficient set, taken as a whole, is associated with X and with Y given X, but individual members need not be; conversely a pre-treatment variable associated with both may have to be excluded. [P09 §3.3.1 p. 115]
12. Defining confounding by a change in the estimate after adjustment has been abandoned, because estimates can change for other reasons (selection bias from adjusting for non-confounders, noncollapsible effect measures). [HR §7.4 p. 100]
13. Given the causal DAG, confounding is an absolute concept but "confounder" is relative: L is needed as a confounder only because U is unmeasured; if U were measured, L would not be needed. [HR §7.4 p. 100]

**Randomisation; measured vs unmeasured**
14. In a marginally randomised experiment treatment is set by a coin (or random number generator) that cannot cause the outcome, so there are no common causes and no open back-door paths; marginal exchangeability is equivalent to no common causes of treatment and outcome. [HR §7.2 p. 94]
15. In a conditionally randomised experiment the treatment probability depends on L by design, so confounding exists but conditioning on L blocks all back-door paths: "no unmeasured confounding". This is what observational studies hope for. [HR §7.2 pp. 94–95]
16. Randomisation protects against confounding but not against selection bias arising after randomisation (loss to follow-up). [HR §8.2 p. 113]
17. Without randomisation, causal inference rests on the uncheckable assumption that the measured L is sufficient (non-descendants of treatment blocking all back-door paths); adjustment methods include g-methods (standardisation, IP weighting, g-estimation) and stratification/matching (propensity scores are a variant). [HR §7.6 pp. 102–103 and margin p. 103]
18. Methods that tolerate unmeasured confounding (difference-in-differences, instrumental variables, proximal inference, the front-door criterion) need other assumptions that are also unverifiable. [HR §7.6 p. 104; Technical Points 7.3–7.4 pp. 106–107]
19. Investigators should generally avoid adjusting for variables affected by treatment or by the outcome. [HR §7.6 p. 104]
20. A proxy (surrogate confounder) L of an unmeasured U is not on the back-door path, but adjusting for it can partially block A ← U → Y under weak conditions; Hernán & Robins typically prefer to adjust for it. [HR Fine Point 7.3 p. 100]
21. Saying "the study may be confounded" is noninformative; a scientific criticism names a specific common cause through which a back-door path may remain open, which the investigator can then adjust for or probe with a sensitivity analysis. [HR §7.6 pp. 104–105]

**Direction, size, sensitivity**
22. The back-door criterion says nothing about the magnitude or direction of confounding; weak paths cause little bias and opposing paths can cancel. [HR §7.2 p. 95]
23. Signed-DAG heuristic: with binary L, A, Y in Fig. 7.1, if L → A and L → Y have the same sign the bias is upward, opposite signs downward; the rule may fail in more complex graphs. A large bias needs strong confounder–treatment and confounder–outcome associations (and, for discrete confounders, depends on prevalence); sensitivity analyses organise educated guesses about unknown confounders. [HR Fine Point 7.1 p. 96]
24. Pearl: sensitivity to causal assumptions does not shrink as the sample grows, unlike sensitivity to statistical priors. [P09 §2.4 p. 101]
25. Cornfield et al.'s early sensitivity analysis (smoking and lung cancer) assumed a single binary confounder, no interaction and only the null hypothesis; Ding & VanderWeele derive a bound needing none of these. [DV §1 pp. 2–3]
26. Ding–VanderWeele Result 1: with RR_EU the maximal risk ratio relating exposure to (categories of) the unmeasured confounder and RR_UD the maximal risk ratio relating the confounder to the outcome, RR_true ≥ RR_obs / [RR_EU·RR_UD/(RR_EU + RR_UD − 1)]; the inequality is sharp. [DV §2 pp. 5–7, eq. (1)]
27. For confounding alone to explain an observed RR away completely when RR_EU = RR_UD, both must be at least RR_obs + √(RR_obs(RR_obs − 1)); more generally the larger of the two must reach this "high threshold". The classical Cornfield conditions (each ≥ RR_obs) are limiting cases. [DV §2 pp. 9–11; §3 pp. 12–13]
28. Historical illustration reported by DV: Hammond and Horn's observed RR of smoking on lung cancer was 10.73 (95% CI 8.02–14.36); to explain the point estimate away with equal strengths, both RR_EU and RR_UD would need to be at least 20.95. [DV §4 pp. 14–16]
29. When a single variable both confounds and is a collider, adjustment can close one path and open another; whether adjusting helps cannot be decided without further assumptions, and sensitivity analysis is the way forward. [CFP p. 6 and p. 13]

## Equations (identical in both languages)

Confounding as a mismatch between seeing and doing (ECI's definition):
$$P(Y=y\mid do(A=a))\neq P(Y=y\mid A=a)$$
Standardisation over a sufficient set L (one confounder, as in the example; the general criterion is in `backdoor-adjustment`):
$$E[Y\mid do(A=a)]=\sum_{l}E[Y\mid A=a,L=l]\,P(L=l)$$
Omitted-variable bias in the linear example ($A=\alpha U+e_A$, $Y=\beta A+\gamma U+e_Y$, all independent, $\operatorname{Var}U=1$):
$$\frac{\operatorname{Cov}(A,Y)}{\operatorname{Var}(A)}=\beta+\gamma\,\frac{\alpha}{\alpha^2+1}$$
Ding–VanderWeele bounding factor and bound:
$$B=\frac{RR_{EU}\,RR_{UD}}{RR_{EU}+RR_{UD}-1},\qquad RR_{\text{true}}\ge\frac{RR_{\text{obs}}}{B}$$
Equal-strength threshold to explain an observed risk ratio away completely:
$$RR_{EU}=RR_{UD}\ge RR_{\text{obs}}+\sqrt{RR_{\text{obs}}\,(RR_{\text{obs}}-1)}$$

Symbols: A treatment (exposure); Y outcome; L measured covariate; U unmeasured common cause; do(A=a) intervention setting A to a; RR_obs observed risk ratio (after adjusting for measured covariates); RR_true causal risk ratio; RR_EU maximal risk ratio between exposure and confounder categories; RR_UD maximal ratio of outcome risks across confounder categories (within exposure levels). DV write E, D, C, U for exposure, outcome, measured and unmeasured confounders; the article should use A, Y, L, U and say so once.

Plain readings for the writer: (1) confounding = the distribution of Y among those who happened to take A differs from what Y would be if we set A. (2) Average the within-stratum outcome over the whole population's mix of L, not over the treated group's mix. (3) The naive slope = true effect + (confounder's effect on Y) × (how much A tracks U). (4) An unmeasured confounder of strengths (RR_EU, RR_UD) can shrink a risk ratio by at most the factor B. (5) Both strengths must exceed this number to make an observed RR vanish.

## Worked example (`example.py`, output in `example.stdout.txt`)

Original synthetic simulation, numpy only, seed 2016, N = 400 000 per part, ~0.3 s; output identical under numpy 1.26.4 and 2.x.

**Part A — measured binary confounder.** L ~ Bern(0.5); P(A=1|L) = 0.2 (L=0) or 0.8 (L=1); P(Y=1|A,L) = 0.2 + 0.1A + 0.4L. True average causal effect +0.1000.
- naive difference E[Y|A=1] − E[Y|A=0] = **+0.3413** (exact +0.3400)
- stratum differences L=0 **+0.1033**, L=1 **+0.0986** (exact +0.1000 each)
- standardised (back-door adjusted) = **+0.1009** (exact +0.1000)
- same outcome rule but A randomised by a coin: difference **+0.1009** (exact +0.1000)
- share with L=1: treated 0.8012 vs untreated 0.1997 observationally; 0.5001 vs 0.5008 when randomised.
Reading: the naive contrast more than triples the effect because the treated are mostly L=1 people, who have higher risk anyway; randomisation balances L.

**Part B — unmeasured confounder and a proxy (linear).** U ~ N(0,1); A := 0.8U + e_A; Y := 1.0A + 1.0U + e_Y; W := U + s·e_W. True effect 1.0000.
- Y on A: **1.4842** (exact 1.4878 = 1 + 0.8/1.64)
- Y on A and U: **0.9988** (exact 1.0000) — impossible in practice if U is unmeasured
- Y on A and W, s = 1.0 (proxy reliability 0.500): **1.3016** (exact 1.3030)
- Y on A and W, s = 0.3 (reliability 0.917): **1.0612** (exact 1.0627)
Reading: adjusting for a proxy removes part of the bias (0.488 → 0.303 → 0.063), more as the proxy gets better, but never all of it (HR Fine Point 7.3).

**Part C — sensitivity analysis.** Null world: U ~ Bern(0.5); P(A=1|U) = 0.25 or 0.75; P(Y=1|U) = 0.10 or 0.40; A has no effect.
- observed RR **1.8621** (exact 1.8571 = 0.325/0.175); true RR = 1
- RR_EU **2.9724** (exact 3.0000); RR_UD **3.9906** (exact 4.0000)
- bounding factor **1.9892** (exact 2.0000) ≥ RR_obs: **True**
- equal-strength threshold for this RR_obs: **3.1292** (exact 3.1188); here max(RR_EU, RR_UD) = 4 exceeds it, as it must.
- hypothetical observed RR = 2.0: strengths (1.5, 1.5) → B 1.1250, RR_true ≥ 1.7778; (2, 2) → 1.3333, ≥ 1.5000; (3, 3) → 1.8000, ≥ 1.1111; (2, 6) → 1.7143, ≥ 1.1667; equal strengths needed to explain it away completely: **3.4142**.
Reading: a confounder strong enough to manufacture an RR of 1.86 out of nothing must have a bounding factor at least 1.86, as Result 1 says. A confounder of strengths (2, 2) can shrink an RR of 2 only to 1.5.

Writer: label everything as a synthetic simulation; the sampling numbers (4 decimals) wobble around the exact values by up to ~0.01; quote the printed values and the exact ones side by side as the output does.

## Exercises (with worked answers)

1. **Understanding.** A hospital database shows that patients given drug A die more often than those not given it. The drug is prescribed mainly to the sickest patients. Explain, in terms of paths, why this comparison may say nothing about the drug's effect, and why collecting ten times more patients will not help.
   *Answer:* Severity is a common cause: it raises the chance of getting A and the risk of death, creating the open back-door path A ← severity → death (confounding by indication, HR p. 92). The association mixes the causal path with this noncausal one. Confounding is structural, not random error, so it persists however large the population (HR p. 91). It is removed by randomisation (no common causes, HR p. 94) or by adjusting for severity if severity (plus anything else on back-door paths) is measured.

2. **Hand calculation.** Use Part A's model: P(L=1) = 0.5, P(A=1|L=0) = 0.2, P(A=1|L=1) = 0.8, P(Y=1|A,L) = 0.2 + 0.1A + 0.4L. Compute the naive difference and the standardised difference.
   *Answer:* P(L=1|A=1) = 0.5·0.8/(0.5·0.8 + 0.5·0.2) = 0.8; P(L=1|A=0) = 0.5·0.2/(0.5·0.2 + 0.5·0.8) = 0.2. E[Y|A=1] = 0.3 + 0.4·0.8 = 0.62; E[Y|A=0] = 0.2 + 0.4·0.2 = 0.28; naive = 0.34. Within each L the difference is 0.1, and standardising: 0.5·0.1 + 0.5·0.1 = 0.10. The bias 0.24 = 0.4 × (0.8 − 0.2): the confounder's effect on Y times the imbalance of L between arms. The simulation prints +0.3413 and +0.1009.

3. **Boundary / counterexample.** A colleague defines a confounder as "any pre-treatment variable associated with both treatment and outcome" and adjusts for all such variables. Give two structures where this rule fails and say what goes wrong.
   *Answer:* (a) Mediator: if the variable lies on A → M → Y, it is associated with both (Pearl's footnote 2, P09 p. 100); adjusting for it blocks part of the effect (and it is not pre-treatment, so the "pre-treatment" clause catches this one). (b) M-structure: A ← U2 → L ← U1 → Y with L pre-treatment and associated with both A and Y; L meets the traditional definition, but there is no confounding and adjusting for L opens the path through the collider and creates bias (HR Fig. 7.4, pp. 95–99; M-bias, see `collider-bias`). Conclusion: whether to adjust depends on causal structure, not on associations (P09 p. 100; HR p. 99).

4. **Evidence judgment / sensitivity.** A study reports an adjusted RR of 2.0 for an exposure. A reviewer says an unmeasured confounder could explain it. Using Ding–VanderWeele, (a) how much could a confounder with RR_EU = RR_UD = 2 reduce it? (b) How strong must equal-strength confounding be to explain it away? (c) What is wrong with the reviewer's original sentence?
   *Answer:* (a) B = 2·2/(2+2−1) = 1.333; RR_true ≥ 2.0/1.333 = 1.5 — still above 1. (b) 2 + √(2·1) = 3.414: both associations must be at least about 3.4 (example prints 3.4142). (c) "Could be confounded" is true of every observational study and therefore noninformative; a scientific criticism names a specific common cause and argues it is strong enough (HR pp. 104–105). The bound needs no assumption about the confounder's type or number (DV pp. 3–4), but choosing plausible RR_EU, RR_UD values is itself a judgment.

5. **Transfer / method choice.** For each case choose a strategy and say which assumption it rests on: (a) a clinic can randomise reminder messages; (b) observational data with age, sex and disease severity measured, and a DAG in which these block every back-door path; (c) an unmeasured confounder, but a variable that fully carries the effect and shares no causes with treatment or outcome; (d) an unmeasured confounder and no extra structure.
   *Answer:* (a) Randomise: no common causes by design (HR p. 94); watch for post-randomisation dropout, which is selection bias, not confounding (HR p. 113; `collider-bias`). (b) Adjust (standardisation, IP weighting, matching) — assumes no unmeasured confounding given the set, uncheckable (HR p. 102; `backdoor-adjustment`). (c) Front-door adjustment (`frontdoor-adjustment`), assuming the mediator conditions hold (HR p. 107). (d) The effect is not identified; report a sensitivity analysis such as the bounding factor (DV) or try a proxy, accepting that a proxy reduces but does not remove bias (Part B: 1.4878 → 1.3030 with a reliability-0.5 proxy).

## Chinese terminology

| English | Chinese | note |
|---|---|---|
| confounding | 混杂 | catalogue title 混杂因素; prior zh usage 混杂 |
| confounder | 混杂因素（混杂变量） | |
| confounding bias | 混杂偏差 | |
| common cause | 共同原因 | as in `correlation-causation` |
| treatment / exposure / outcome | 处理（处置）/ 暴露 / 结果 | as in `causal-inference` |
| back-door path | 后门路径 | catalogue `backdoor-adjustment` = 后门调整 |
| block / open a path | 阻断 / 打开路径 | as in `causal-graphs` |
| exchangeability / conditional exchangeability | 可交换性 / 条件可交换性 | as in `causal-inference` |
| randomisation / marginally / conditionally randomised experiment | 随机化 / 边际随机化实验 / 条件随机化实验 | |
| observational study | 观察性研究 | |
| measured / unmeasured confounding | 已测量混杂 / 未测量混杂 | |
| residual confounding | 残余混杂 | |
| sufficient set (for adjustment) | （调整的）充分集 | |
| standardisation / stratification / matching | 标准化 / 分层 / 匹配 | |
| IP weighting | 逆概率加权 | catalogue `inverse-probability-weighting` |
| propensity score | 倾向评分 | catalogue |
| proxy / surrogate confounder | 代理变量 / 替代混杂因素 | |
| healthy worker bias | 健康工人偏差 | |
| confounding by indication | 适应证混杂 | |
| reverse causation | 反向因果 | as in `correlation-causation` |
| population stratification | 人群分层 | |
| omitted-variable bias | 遗漏变量偏差 | |
| change-in-estimate criterion | 估计值变化准则 | |
| noncollapsibility | 不可压缩性 | |
| sensitivity analysis / bias analysis | 敏感性分析 / 偏差分析 | |
| bounding factor | 界定因子 | |
| Cornfield conditions | 康菲尔德条件 | |
| risk ratio (relative risk) / risk difference | 风险比（相对风险）/ 风险差 | as in `causal-inference` |
| signed causal diagram | 带符号因果图 | |

## Pitfalls for the writer

- **Two definitions.** HR define confounding structurally (common causes; existence is a fact about the world, independent of the analysis). An alternative they discuss is "any bias eliminated by randomisation", which would call the bias from adjusting for a collider "confounding" (HR pp. 97–98). ECI's definition (p(y|do(x)) ≠ p(y|x)) is distribution-level. Present HR's as the main one and note the others exist; do not mix them inside one argument.
- **"Confounder" vs "confounding".** Confounding is absolute given the DAG; whether a variable is "a confounder" depends on what else is adjusted for (HR p. 100). Do not write "X is the confounder" as if it were an intrinsic property.
- **Do not say confounding can be detected from data** (no association test reveals it, P09 p. 100) or that adjusting for "all pre-treatment variables" is safe (HR Fig. 7.4; CFP Model 7; see `collider-bias`).
- **Randomisation removes confounding, not all bias**: selection after randomisation and measurement error remain (HR pp. 105, 113).
- **The E-value.** The formula RR + √(RR(RR−1)) is in DV (2015 arXiv v1) as a threshold; the name "E-value" comes from VanderWeele & Ding 2017, which we did not read. If the writer uses the term, say "later called the E-value" without citing a page, or better avoid the name.
- **DV's RR_UD** is the maximum over exposure levels of the max/min outcome-risk ratio across confounder categories; the example computes it in the unexposed only, which equals the exposed value in its null model (comment in code). The bound applies to risk ratios (DV also treat other scales in parts we did not read — do not claim them).
- **DV's version:** we read arXiv v1 (2015). The paper was later published, but we did not read or verify the journal version; cite as an arXiv preprint.
- **Signed-DAG direction rule** works for the simple binary three-node case and can fail otherwise (HR Fine Point 7.1).
- **Proxy adjustment:** "partially blocks under weak conditions" (HR Fine Point 7.3, for a nondifferentially misclassified binary proxy). Do not generalise to "always reduces bias".
- **History:** Yule 1903 and Pearson et al. 1899 are cited via HR's margin note; we did not read them. Cornfield 1959 and Hammond–Horn are cited via DV; we did not read them.
- Keep the back-door criterion statement and the adjustment-set catalogue for `backdoor-adjustment`; here one sentence plus link.
- The example's numbers are synthetic; they say nothing about any real drug or exposure.
