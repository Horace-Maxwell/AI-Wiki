# potential-outcomes — research fact sheet (batch 017)

Catalogue: `potential-outcomes|潜在结果框架|Potential outcomes` (causal group, `src/data/catalogue.txt` line 819).
Researched 2026-12-03 by a Claude research-and-writing subagent. Fact cutoff 2026-09-04. Newest source: the authors' online PDF of Hernán & Robins dated 19 August 2026 (before the cutoff). Nothing time-sensitive.

## Scope

**This article answers:** what a potential outcome is (one per treatment value per unit), the fundamental problem (only one is ever seen), the "science table" and the missing-data view, consistency and SUTVA (no interference, no hidden versions of treatment) and what breaks when they fail, well-defined interventions ("no causation without manipulation"), the estimands ATE, ATT and ATC and why they differ under heterogeneous effects, the decomposition naive difference = ATT + selection bias, the role of the assignment mechanism, and the identification conditions (exchangeability, positivity), including the weaker one-sided condition that suffices for ATT.

**Belongs to neighbours (link, do not re-teach):**
- `causal-inference` (published) — overview; already defines Y^a, consistency, ACE, exchangeability, the do-operator link, and has a 200,000-person example of observational vs randomized vs standardized estimates and the "share of people affected" demo. Do not repeat that example; link it for the do(·) correspondence and the overview.
- `confounding` (published) — why common causes bias the naive comparison; here the same bias appears as "selection bias" in the decomposition. One sentence + link.
- `backdoor-adjustment` (published) — which covariates to adjust for; here only standardization over one L, for the ATE-vs-ATT contrast.
- `correlation-causation` (published) — Simpson's paradox; here only Ding's remark that it cannot occur for causal effects (one line).
- `randomized-experiments` (this batch, unpublished → inline code) — Fisher/Neyman inference, blocking, A/B tests.
- `counterfactuals` (unpublished) — Pearl's layer-3 unit-level counterfactuals from structural models.
- `heterogeneous-treatment-effects`, `propensity-scores`, `inverse-probability-weighting` (unpublished) — pointers only.

## Kind and level

- kind: `concept`
- level: `beginner` (matches the other causal articles)

## Sources actually read

| id | what |
|---|---|
| `hernan-robins-what-if-2026-scoped-016` | Hernán & Robins, *Causal Inference: What If*, authors' PDF dated 19 Aug 2026; printed page = PDF page − 9 in Part I. Read for this topic: Chapter 1 pp. 3–12 in full (§§1.1–1.5, Fine Points 1.1–1.2, Technical Points 1.1–1.2, margins); Chapter 2 pp. 13–24 (§§2.1–2.4, Technical Points 2.1–2.3, Fine Points 2.1–2.2, margins); Chapter 3 pp. 27–35 (§§3.1–3.4 opening, Fine Points 3.1–3.2, Technical Point 3.1, margins); Fine Point 4.1 (p. 50) and Technical Point 4.1 (p. 52). Existing repo ID, reused unchanged. |
| `ding-first-course-2023-scoped-017` | Peng Ding, *A First Course in Causal Inference*, arXiv:2305.18793 **v2** (3 Oct 2023), read as extracted text; printed page = PDF page − 26. Read: Chapter 2 pp. 15–21 (§§2.1–2.3 and Problems 2.1–2.2); §10.2 pp. 141–142 (ATT, ATC, prima facie effect, selection bias, role of randomization); §13.1 pp. 181–182 (Assumption 13.1, Theorem 13.1). |
| `holland-statistics-causal-1986-scoped-017` | Paul W. Holland, "Statistics and Causal Inference", *JASA* 81(396): 945–960 (1986), read as a JSTOR-downloaded scan hosted on a Columbia course page (text layer extracted with pdftotext; two-column layout garbles word spacing, so passages were read in context). Read: §1–3 pp. 945–947 (units, Rubin's model, Y_t/Y_c notation, unit effect, Fundamental Problem, scientific vs statistical solution, average causal effect T), §4.1–4.4 pp. 948–949 (temporal stability, causal transience, unit homogeneity, independence, constant effect), §6 pp. 953–954 (Neyman/Fisher null hypotheses, Neyman 1935 reference), §7 pp. 954–955 (what can be a cause; attributes), closing summary p. 959 ("no causation without manipulation" motto). Not read: the comments by Glymour, Granger and others and the rejoinder (pp. 960 onward, not in the file). |

Not read (do not cite): Neyman 1923 (Polish original or its English translation), Rubin 1974/1978/1980/2005, Imbens & Rubin 2015 book, Cox 1958, Rosenbaum & Rubin 1983. These are mentioned only as reported by the sources above.

Abbreviations below: HR = What If (printed pages); D = Ding 2023 v2 (printed pages); H = Holland 1986 (journal pages).

## Key claims

**Definitions**
1. For a binary treatment A, Y^{a=1} and Y^{a=0} are the outcomes that would be observed under treatment and under no treatment; A has an individual causal effect on a person if Y^{a=1} ≠ Y^{a=0}. [HR §1.1 pp. 3–4]
2. "Potential outcomes" stresses that either outcome could potentially be observed; "counterfactual outcomes" stresses that they describe situations that may not occur; for each person the one matching the received treatment is factual. [HR §1.1 p. 4]
3. Consistency, Y = Y^A, links the counterfactuals to observed data; for binary A this is Y = A·Y^{a=1} + (1 − A)·Y^{a=0}. [HR §1.1 p. 4; §3.4 p. 33] Ding writes the same identity as Y_i = Z_i Y_i(1) + (1 − Z_i) Y_i(0) = Y_i(0) + Z_i τ_i and notes that τ_i may differ across units. [D §2.3 p. 19]
4. Because only one counterfactual outcome is observed per person, individual causal effects cannot in general be identified; Hernán & Robins frame this as missing data. [HR §1.1 p. 4; §2.1 p. 13]
5. Holland calls this the Fundamental Problem of Causal Inference: it is impossible to observe Y_t(u) and Y_c(u) on the same unit, so it is impossible to observe the effect of t on u. [H §3 p. 947]
6. Holland describes two ways around it: a "scientific solution" that uses homogeneity or invariance assumptions (temporal stability, causal transience, unit homogeneity) and a "statistical solution" that targets the average causal effect T = E(Y_t) − E(Y_c) over a population. [H §3 p. 947; §§4.1–4.2 pp. 948–949]
7. The average causal effect E[Y^{a=1}] − E[Y^{a=0}] always equals the average of individual effects E[Y^{a=1} − Y^{a=0}], because a difference of averages is the average of differences. [HR §1.2 p. 6; D §2.2 p. 18]
8. A null average effect does not imply no individual effects: in What If's 20-person Table 1.1, 12 people are affected (6 harmed, 6 helped). The sharp causal null (Y^{a=1} = Y^{a=0} for everyone) implies the average null, not conversely. [HR §1.2 p. 6]
9. Population effects can be defined for other summaries (variance, median), but the variance of individual effects is not identified even in a randomized trial, because Y^{a=1} and Y^{a=0} are never jointly observed so their covariance is unknown. [HR Technical Point 1.1 p. 6] Ding similarly notes that the difference of medians generally differs from the median of individual effects. [D Problem 2.2 p. 21]
10. Ding: Neyman (1923) first used the notation Y_i(1), Y_i(0); the framework is also called the Neyman model, the Neyman–Rubin model or the Rubin Causal Model. [D §2.1 p. 15; §2.2 pp. 16–17]
11. Ding reports that Rubin (1980) made two hidden assumptions explicit: no interference (a unit's potential outcomes do not depend on other units' treatments) and consistency in the sense of no other versions of the treatment; together they form SUTVA, the stable unit treatment value assumption. [D §2.2 p. 17]
12. Hernán & Robins: with interference, Y^a_i for an individual is not well defined; one must speak of the effect given the others' treatments (e.g. "when Hera does not get a new heart"). Cox (1958) called the assumption "no interaction between units"; it is included in Rubin's SUTVA. [HR Fine Point 1.1 p. 5]
13. Interference is common with contagious agents, educational programs and network experiments (flu shots received by friends, ads seen by friends). [HR Fine Point 1.1 p. 5; D §2.2 p. 17]
14. Hidden versions of treatment break the second part: the type of cigarette for smoking, the type and major of college education for income. [D §2.2 p. 17] "The causal effect of aspirin" is meaningless until the contrast is specified (dose, route, duration). [HR §1.2 pp. 6–7] A trial protocol that fixes pre-operative care, anaesthesia and surgical technique makes "heart transplant" a well-defined intervention. [HR §3.4 pp. 34–35]
15. The motto "no causation without manipulation" is attributed to Rubin and Holland. [H p. 959; D §2.1 p. 15] Holland takes the position that causes are only things that could, in principle, be treatments in experiments; attributes of units (his examples: a student's race or gender, versus schooling received) are not causes in this sense. [H §3 p. 946; §7 pp. 954–955]
16. Ding treats an intervention on body-mass index as ill-defined without further clarification, because diet, exercise and surgery are different versions with different effects; race is hard to manipulate, and a résumé experiment that changes names manipulates perceived race instead. [D §2.1 pp. 15–16]
17. Ding calls the n×2 matrix of potential outcomes, under SUTVA, the Science Table (after Rubin 2005); causal effects are functions of it, and an experiment reveals only half of it. [D §2.2 pp. 17–18]
18. The experimental unit can differ from the physical unit: one person before and after taking aspirin is two units with four potential outcomes, two missing; a before–after comparison needs the untestable assumption that the control outcome is stable over time. [D §2.2.2 pp. 18–19] Hernán & Robins' crossover Fine Point lists the conditions (no carryover, time-constant effect, time-constant control outcome) under which an individual effect is identified. [HR Fine Point 2.1 p. 16]
19. The treatment assignment mechanism (the probability distribution of who is treated) decides whether a comparison of observed means is informative; Ding contrasts a "perfect doctor" who treats those who benefit with a coin-flipping assignment. [D §2.3 pp. 19–20]

**Estimands and selection bias**
20. ATT (average causal effect on the treated units) = E{Y(1) − Y(0) | Z = 1}; ATC is the same for the controls. [D §10.2 p. 141]
21. The naive (prima facie) difference E(Y|Z=1) − E(Y|Z=0) equals ATT plus the selection bias E{Y(0)|Z=1} − E{Y(0)|Z=0}; similarly it equals ATC plus E{Y(1)|Z=1} − E{Y(1)|Z=0}. [D §10.2 pp. 141–142] ("Prima facie" is Holland's phrase, per Ding's footnote.)
22. Under randomization, Z ⫫ {Y(1), Y(0)}, both selection-bias terms are zero and ATE = ATT = ATC = naive difference; randomization balances the potential outcomes, a stronger guarantee than balancing observed covariates. [D §10.2 p. 142]
23. Exchangeability means Y^a ⫫ A for all a; it is different from Y ⫫ A, which fails whenever treatment has an effect. [HR §2.1 pp. 14–15]
24. The average effect in the treated differs from the population average when the distribution of individual effects differs between treated and untreated. [HR Fine Point 4.1 p. 50]
25. Computing the effect in the treated needs only partial exchangeability Y^{a=0} ⫫ A | L; the standardization formula weights strata by Pr[L = l | A = a′]. [HR Technical Point 4.1 p. 52] Ding's version: Z ⫫ Y(0) | X and e(X) < 1 identify E{Y(0)|Z=1} = E{E(Y | Z=0, X) | Z=1}. [D §13.1 p. 181]

**Identification conditions and history**
26. An observational study can be analysed like a conditionally randomized experiment if consistency, conditional exchangeability given measured L, and positivity hold; Hernán & Robins call these conditions "often heroic". [HR §3.1 pp. 27–28] Rosenbaum and Rubin (1983) called exchangeability + positivity "weak ignorability" (strong ignorability with full exchangeability). [HR §3.1 margin p. 28]
27. Positivity: Pr[A = a | L = l] > 0 for every l present in the population; unlike exchangeability it can sometimes be checked in the data. [HR §3.3 pp. 32–33] Exchangeability given L cannot be verified because Y^a is unknown for those who did not receive a. [HR §3.2 margin p. 31]
28. Random error has two sources: sampling variability and, possibly, nondeterministic (stochastic) counterfactuals. [HR §1.4 pp. 8–9]
29. Hernán & Robins' margin: Neyman (1923) applied counterfactual theory to randomized experiments, and Rubin (1974, 1978) extended it to observational studies. [HR §2.1 margin p. 13; §3.1 margin p. 28] Holland (1986) himself cited Neyman (1935) as the earliest explicit statement he had found, and contrasted Neyman's null of zero average effect with Fisher's null of zero effect for every unit. [H §6 pp. 953–954]
30. Ding: with subgroup effects τ_x, τ = π_1 τ_1 + π_0 τ_0, so if every subgroup effect is positive the overall effect is positive; the Yule–Simpson reversal cannot happen to causal effects. [D §2.2.1 p. 18]

## Equations (identical in both languages)

Consistency (the observed outcome is the potential outcome of the treatment actually received):
$$Y = A\,Y^{a=1} + (1-A)\,Y^{a=0}$$
Population estimands:
$$\text{ATE}=E\left[Y^{a=1}-Y^{a=0}\right],\qquad \text{ATT}=E\left[Y^{a=1}-Y^{a=0}\mid A=1\right]$$
Naive difference = effect in the treated + selection bias:
$$E[Y\mid A=1]-E[Y\mid A=0]=\text{ATT}+\left(E[Y^{a=0}\mid A=1]-E[Y^{a=0}\mid A=0]\right)$$
ATT identification with one discrete covariate (needs only Y^{a=0} ⫫ A | L and Pr[A=0 | L=l] > 0 where treated units exist):
$$E[Y^{a=0}\mid A=1]=\sum_{l}E[Y\mid A=0,L=l]\,P(L=l\mid A=1)$$

Symbols: A treatment (1 treated, 0 not); Y observed outcome; Y^{a} potential outcome under A = a (Ding writes Y(1), Y(0) and Z for treatment); L measured pre-treatment covariate; E[·] average over the population; ATE / ATT as defined. Plain readings: (1) whoever is treated shows us Y^{a=1}, everyone else shows Y^{a=0}; (2) ATE averages individual effects over everyone, ATT only over those actually treated; (3) the naive gap is the treated group's real effect plus how different the treated would have been anyway; (4) to learn what the treated would have looked like untreated, average the untreated outcomes stratum by stratum, weighting strata by how common they are among the treated.

## Worked example (`example.py`, output in `example.stdout.txt`)

Original synthetic toy, numpy only, ~0.2 s; seeds 2017 and 2018. Labelled as invented data.

**Part A — an 8-unit science table.** Exam scores without (Y0) and with (Y1) a workshop; A = who chose to attend (units 1, 2, 5, 8, the four lowest Y0 scores).
- table rows (unit Y0 Y1 effect A observed missing): 1 60 70 +10 1 70 Y0; 2 55 75 +20 1 75 Y0; 3 70 72 +2 0 70 Y1; 4 80 78 −2 0 80 Y1; 5 50 74 +24 1 74 Y0; 6 65 69 +4 0 65 Y1; 7 75 75 +0 0 75 Y1; 8 45 61 +16 1 61 Y0
- **ATE = 9.25, ATT = 17.50, ATC = 1.00**; effects > 0: 6, = 0: 1, < 0: 1
- naive difference = 70.00 − 72.50 = **−2.50**; selection bias = 52.50 − 72.50 = **−20.00**; ATT + selection bias = −2.50 (check).
Reading: the workshop helps most of those who took it (by 17.5 points on average), yet attendees score lower than non-attendees, because they started far lower. Every number is hand-checkable.

**Part B — interference.** 50,000 households of 4; Y = base + 2·(own treatment) + 6·(share of the other three housemates treated); base ~ N(50, 10).
- difference in means in a 50% individually randomized trial = **+1.9782** (expected +2.0000)
- mean if everyone treated − mean if no one treated = **+8.0000**
- unit 1 of household 1, treated: Y = **65.76** with 0 housemates treated, **67.76** with 1, **71.76** with 3.
Reading: "unit 1's outcome under treatment" has no single value; the trial estimates the direct effect (2) and misses the spillover part of the treat-everyone policy (8).

**Part C — ATE vs ATT with a measured L.** N = 200,000; P(L=1) = 0.3; Y0 = 50 − 10L + N(0, 5); individual effect = 4 + 8L + N(0, 2); P(A=1|L) = 0.2 or 0.7.
- true sample ATE **6.4092** (exact 6.4000); true sample ATT **8.8109** (exact 8.8000)
- naive difference **+4.2465** (exact +4.1846)
- stratum differences L=0 **4.0275**, L=1 **12.1307**
- standardized with P(L) weights (0.3007 for L=1): **6.4643** (estimates ATE)
- standardized with P(L|A=1) weights (0.6004 for L=1): **8.8928** (estimates ATT)
Exact values: ATE = 0.7·4 + 0.3·12 = 6.4; P(L=1|A=1) = 0.21/0.35 = 0.6, ATT = 0.4·4 + 0.6·12 = 8.8; E[Y0|A=1] = 44, P(L=1|A=0) = 0.09/0.65, E[Y0|A=0] = 48.6154, naive = 44 + 8.8 − 48.6154 = 4.1846.
Reading: both estimands are correctly recovered by standardization; they differ because the treated are mostly the people who benefit more. The naive number matches neither.

## Exercises (with worked answers)

1. **Understanding.** In Part A, why can't any data set tell us unit 1's effect of +10? What would a before–after measurement on unit 1 need to assume?
   *Answer:* Unit 1 attended, so only Y^{a=1} = 70 is observed; Y^{a=0} = 60 is missing (the fundamental problem; H p. 947; HR p. 4). A before–after comparison treats "unit 1 before" and "unit 1 after" as if they were the same unit; it needs the untestable assumption that the no-workshop score would have stayed the same over time (D pp. 18–19), and, as in a crossover, no carryover (HR Fine Point 2.1).

2. **Hand calculation.** Six units: Y0 = (10, 12, 8, 14, 9, 11), Y1 = (15, 13, 14, 14, 10, 17), A = (1, 0, 1, 0, 0, 1). Compute ATE, ATT, ATC, the naive difference and the selection bias, and check the decomposition.
   *Answer:* effects (5, 1, 6, 0, 1, 6). ATE = 19/6 ≈ 3.1667; ATT = (5+6+6)/3 ≈ 5.6667; ATC = (1+0+1)/3 ≈ 0.6667. Observed treated mean = (15+14+17)/3 ≈ 15.3333; observed control mean = (12+14+9)/3 ≈ 11.6667; naive ≈ 3.6667. Selection bias = E[Y0|A=1] − E[Y0|A=0] = 29/3 − 35/3 = −2.0000. Check: 5.6667 − 2.0000 = 3.6667. Here the naive number happens to sit between ATC and ATT but equals neither ATE nor ATT.

3. **Boundary / counterexample.** A school randomizes half of its pupils, individually, to a study app; pupils in the same class share tips with each other. The trial reports +2 points. The head teacher concludes that giving the app to everyone will raise average scores by 2. What is wrong, and what design would answer the head teacher's question?
   *Answer:* Shared tips mean interference: a pupil's outcome depends on classmates' treatment, so SUTVA fails and Y^a_i is not well defined without fixing the others' treatments (HR Fine Point 1.1; D p. 17). The individual-level comparison estimates roughly a direct effect at 50% coverage; the policy "everyone gets it" also includes spillovers, which can be larger or smaller. In Part B the trial gives +1.98 while treat-all vs treat-none is +8.00. Randomizing whole classes (so that coverage is 0% or 100% within a class) targets the policy contrast, at the cost of fewer independent units (cluster randomization, see `randomized-experiments`).

4. **Evidence judgment.** Which of these are well-defined causal questions in the potential-outcomes sense, and how could the vague ones be sharpened? (a) the effect of a 30-minute daily tutoring session for one term on a maths test; (b) the effect of obesity on life span; (c) the effect of an applicant's race on call-backs.
   *Answer:* (a) Well defined: the contrast and the unit are clear. (b) Ill defined: lowering body weight by diet, exercise or surgery are different versions with possibly different effects (D pp. 15–16; HR §3.4). Sharpen to a specific programme, e.g. "a 12-week supervised exercise programme versus none". (c) Race is an attribute, not something an experimenter can assign (H pp. 946, 954–955); one can study a manipulable proxy, such as the perceived race signalled by a name on a résumé, which is the question Bertrand and Mullainathan's experiment answers, as Ding reports (D p. 16). The answer then concerns perceived race, not race itself.

5. **Transfer / method choice.** An app offers an optional "focus mode". Users who switch it on differ from those who don't. Product team A asks: "Is focus mode helping the people who use it now?" Team B asks: "Should we switch it on for everyone?" Which estimand does each team need, and which assumption does each require from observational data with covariates L?
   *Answer:* Team A needs the ATT; team B needs the ATE (or the effect among current non-users, the ATC, if only they would be switched). ATT needs only Y^{a=0} ⫫ A | L plus some untreated users at every L where treated users exist (HR Technical Point 4.1; D Assumption 13.1). ATE needs exchangeability for both potential outcomes and positivity in both directions (HR §3.1). Part C shows the two can differ a lot (6.4 vs 8.8) even when both are correctly identified; a randomized rollout would identify both without these assumptions (`randomized-experiments`).

## Chinese terminology

| English | Chinese | note |
|---|---|---|
| potential outcome | 潜在结果 | as in `causal-inference` |
| counterfactual outcome | 反事实结果 | as in `causal-inference` |
| potential outcomes framework / Rubin causal model | 潜在结果框架 / 鲁宾因果模型 (write "Rubin 因果模型") | catalogue title 潜在结果框架; zh articles keep Neyman, Rubin in Latin letters |
| individual causal effect | 个体因果效应 | |
| average treatment (causal) effect, ATE | 平均处理效应（平均因果效应） | causal-inference uses 平均因果效应 |
| average treatment effect on the treated, ATT | 处理组平均处理效应 | |
| ATC | 对照组平均处理效应 | |
| treatment / control group | 处理组 / 对照组 | |
| fundamental problem of causal inference | 因果推断的根本问题 | |
| science table | 科学表 | Ding/Rubin's "Science Table" |
| consistency | 一致性 | as in `causal-inference` |
| SUTVA | 稳定单元处理值假设（SUTVA） | as in `causal-inference` |
| interference / no interference | 干扰 / 无干扰 | as in `causal-inference` |
| versions of treatment | 处理的不同版本 | |
| well-defined intervention | 定义明确的干预 | |
| exchangeability / partial exchangeability | 可交换性 / 部分可交换性 | |
| positivity | 正值性 | as in `causal-inference` |
| ignorability | 可忽略性 | |
| selection bias | 选择偏差 | as in `sampling-bias`, `collider-bias` |
| assignment mechanism | 分配机制 | |
| sharp (causal) null hypothesis | 尖锐零假设 | as in `permutation-tests` |
| identification / identified | 识别 / 可识别 | |
| standardization | 标准化 | |
| effect heterogeneity | 效应异质性 | |
| experimental unit | 实验单元 | |
| crossover experiment / carryover | 交叉实验 / 残留效应 | |
| spillover | 溢出效应 | |
| cluster randomization | 整群随机化 | |

## Pitfalls for the writer

- **Do not repeat causal-inference.** It already shows Y^a, consistency, ACE, exchangeability, the do(·) link and the "same averages, different share affected" demo. Here: deeper on SUTVA, estimands, decomposition, assignment mechanism; link for the rest.
- **"Consistency" has two meanings** (counterfactual consistency vs consistent estimator; HR margin p. 9; D footnote p. 17). Ding uses "consistency" for "no other versions of treatment"; Hernán & Robins split consistency into defining Y^a precisely and linking it to Y (HR §3.4 p. 33). State which one is meant.
- **SUTVA attributions** are second-hand: Rubin 1980 and Cox 1958 via Ding and Hernán & Robins. Do not claim to have read Rubin.
- **Neyman 1923 vs 1935.** Ding and HR credit Neyman (1923); Holland (1986) cites Neyman (1935) as the earliest explicit statement he found. Both are reported, neither read. Do not state where the 1923 paper was published or when it was translated.
- **"No causation without manipulation"**: Ding attributes the aphorism to "Rubin (1975) and Holland (1986)"; Holland writes that he and Rubin "once made up the motto". Present it as a position ("not everybody agrees", D p. 15), not a law.
- **Selection bias** here is Ding's term for E{Y(0)|Z=1} − E{Y(0)|Z=0}. Hernán & Robins reserve "selection bias" for bias from conditioning on common effects (`collider-bias`) and call this lack of exchangeability / confounding. Say so once to avoid a clash with the published confounding and collider-bias articles.
- **ATT identification** needs only the Y^{a=0} half of exchangeability and positivity of being untreated; do not claim it needs nothing.
- Part B's model (linear spillover in households) and all example numbers are invented; Part B's +1.9782 differs from 2 by sampling noise (SE about 0.045).
- Individual effects are never identified in general (HR p. 4); the variance or distribution of individual effects is not identified even in a perfect trial (HR Technical Point 1.1).
