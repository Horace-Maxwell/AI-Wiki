# collider-bias — research fact sheet (batch 016)

Catalogue: `collider-bias|碰撞变量偏差|Collider bias` (causal group, `src/data/catalogue.txt` line 815).
Researched 2026-12-03 by a Claude research subagent. Fact cutoff 2026-09-04. Sources range from 1995 to an online book PDF dated 19 August 2026; nothing time-sensitive.

## Scope

**This article answers:** what collider bias is (conditioning on a common effect — or on a descendant of one — opens a path between its causes), how it shows up as selection bias (restricting the data to a selected group), Berkson's paradox, loss to follow-up and other forms in randomised trials, M-bias and the "butterfly" case where a variable is both confounder and collider, adjusting for a consequence of the outcome (case-control bias), what determines the sign and size, when conditioning on a collider is harmless, and how the bias can sometimes be repaired (IP weighting for selection; not by stratification when the selection variables are themselves affected by treatment).

**Belongs to neighbours (link, do not re-teach):**
- `causal-graphs` (this batch) — the collider rule as part of d-separation, illustrated with partial correlations; Berkson named there. Here: one sentence restating "a collider blocks a path unless it or a descendant is conditioned on", then move to consequences in studies.
- `correlation-causation` (this batch) — the two-coin example and one paragraph on the third source of association; do not repeat their two-coin demo at length.
- `confounding` (this batch) — common-cause bias; HR reserve "confounding" for common causes and "selection bias" for conditioning on common effects. Link.
- `backdoor-adjustment` (this batch) — the full criterion and adjustment sets; here only "a collider or its descendant must not be in the adjustment set unless the path it opens is blocked by another variable".
- `sampling-bias` (published) — sampling designs and inverse-probability estimates; link for the survey-sampling view of selection.
- `bayesian-networks` (published) — explaining away (A→C←B) in probabilistic terms; link.
- `inverse-probability-weighting` (catalogue, unwritten) — pointer.

## Kind and level

- kind: `concept`
- level: `beginner`

## Sources actually read

| id | what |
|---|---|
| `hernan-robins-what-if-2026-scoped-016` | Hernán & Robins, *Causal Inference: What If*, online PDF of 19 August 2026 (printed page = PDF − 9). For this topic read Chapter 7 pp. 95–98 (Fig. 7.4 M-structure, Fig. 7.5, definitions) and p. 104; Chapter 8 pp. 109–123 (§§8.1–8.6, Fine Points 8.1–8.2, Technical Points 8.1–8.2; pp. 118–120 IP weighting and the stratification counterexample). |
| `pearl-causal-overview-2009` | Pearl, *Statistics Surveys* 3 (2009), R-350. For this topic read §3.1 p. 106 (Definition 1 d-separation; Berkson's paradox; two-coin example), §3.3.1 pp. 114–115, §3.3.3 p. 117, footnote 20 p. 130. |
| `peters-janzing-scholkopf-eci-2017-scoped-016` | Peters, Janzing & Schölkopf, *Elements of Causal Inference* (MIT Press 2017, open access). For this topic read §6.5 Remark 6.29 and Example 6.30 (pp. 104–105) and the remark on adjustment sets on p. 113. |
| `cinelli-forney-pearl-good-bad-controls-2022-scoped-016` | Cinelli, Forney & Pearl, "A Crash Course in Good and Bad Controls", R-493 (March 2022). For this topic read pp. 3 (colliders, descendants), 5–6 (Model 7 M-bias and its variation), 9–14 (Models 14–18, applied cases, multiple controls, concluding remarks), 22–28 (appendix: path rules, virtual colliders and Model 18, linear formulas for Models 7, 7-variation, 10). |

Not read (do not cite): Berkson 1946 (described only as reported by Pearl 2009, ECI and HR); Greenland 2003 (collider-stratification bias; cited via HR); Greenland, Pearl & Robins 1999 (scan without text layer; not OCR'd); Hernán, Hernández-Díaz & Robins 2004 (cited via HR); Elwert & Winship 2014, Hernández-Díaz et al. 2006, Schneider 2020, Griffith et al. 2020 (cited via CFP); Ellenberg 2014 (cited via ECI).

## Key claims

Abbreviations: HR = `hernan-robins-what-if-2026-scoped-016` (printed pages); P09 = `pearl-causal-overview-2009`; ECI = `peters-janzing-scholkopf-eci-2017-scoped-016`; CFP = `cinelli-forney-pearl-good-bad-controls-2022-scoped-016`.

**The mechanism**
1. A collider on a path is a node where two arrowheads meet (A → C ← B); a path containing a collider is blocked unless the collider or one of its descendants is in the conditioning set. [P09 Definition 1, p. 106; CFP p. 3]
2. Pearl links this rule to Berkson's paradox (Berkson 1946): observing a common consequence of two independent causes makes them dependent; e.g. two independent coins become dependent once we learn that at least one shows tails. [P09 p. 106]
3. Conditioning on a descendant of a collider "partially" opens the path, just as conditioning on a descendant of a confounder or mediator partially blocks it. [CFP p. 3 and pp. 22–23]
4. ECI's Example 6.30 (taken from Ellenberg 2014, "Why are handsome men such jerks?") is an instance of Berkson's paradox: in their toy SCM, handsomeness and friendliness are independent, being in a relationship depends on both, and among men not in a relationship the two traits become dependent. [ECI Example 6.30, pp. 104–105]
5. ECI Remark 6.29: a dependence between two variables may arise from implicit conditioning on a third variable (selection bias) even when neither causes the other and they share no common cause. [ECI p. 104]
6. The direction depends on how the causes combine: for an "or" mechanism (either cause suffices) the two causes become negatively associated among those with the effect; for an "and" mechanism (both needed) positively; a standard DAG does not distinguish these. [HR Fine Point 8.2 p. 123]
7. Size: a large selection bias generally needs strong associations between the collider and both treatment and outcome; Greenland (2003) studied the magnitude of "collider-stratification bias" under the null. [HR Fine Point 8.2 p. 123]

**Selection bias as collider bias**
8. HR define selection bias as bias from conditioning on a common effect of two variables, one of which is the treatment or a cause of it and the other the outcome or a cause of it (following Hernán, Hernández-Díaz & Robins 2004). [HR §8.1 p. 111, text and margin]
9. Unlike confounding, selection bias does not need a common cause of treatment and outcome and can occur in randomised experiments as well as observational studies. [HR ch. 8 opening p. 109]
10. HR's Fig. 8.1: restricting a study to fetuses that survived to birth conditions on C (death), a common effect of treatment and outcome; the path A → C ← Y opens and the risk ratio among survivors differs from the causal one. Conditioning on a descendant of C (parental grief, Fig. 8.2) does the same. [HR §8.1 pp. 109–110]
11. These structures produce bias even when treatment has no effect ("selection bias under the null"), and therefore also when it has one. [HR §8.1 p. 110]
12. Loss to follow-up: if treatment side effects and a hidden risk factor both drive dropout, analysing only those who stay conditions on the collider and creates an A–Y association under the null; intuitively, a treated person who did not drop out is less likely to carry the other cause of dropout. [HR §8.1 pp. 110–111, Fig. 8.3]
13. Other forms with the same structure: informative censoring, missing-data/nonresponse bias, healthy worker bias (restricting to people still at work), self-selection/volunteer bias, selection affected by pre-study treatment, and inappropriate control selection in case-control studies; some biases described by Berkson (1946) fit too. [HR §8.2 pp. 111–112, Fine Point 8.1 p. 112]
14. Randomisation protects against confounding but not against selection that happens after randomisation; selection before random assignment (only volunteers enrolled) does not bias the trial's internal comparison. [HR §8.2 p. 113]
15. Terminology differs across fields: statisticians and econometricians often say "selection bias" for both structures (selection into the analysis and selection into treatment); social scientists call unmeasured confounding "selection on unobservables". CFP likewise note some economists use "selection bias" for confounding. [HR §8.3 p. 113 and margin; CFP p. 9 footnote 3]
16. HR's numerical illustration (wasabi trial, 60 people): the risk ratio is 1 in everyone but (4/9)/(11/22) = 0.89 among the uncensored. [HR §8.4 pp. 115–116] (Their numbers; do not reuse as our own example.)
17. The hazard ratio has built-in selection bias: the hazard at time 2 conditions on surviving time 1, a common effect of treatment and a frailty U, so hazards can cross even in a randomised trial. [HR Technical Point 8.1 p. 114]

**Adjustment as conditioning: M-bias, butterfly, outcome descendants**
18. M-bias: in A ← U2 → L ← U1 → Y with U1, U2 unmeasured, L is pre-treatment and associated with both A and Y, yet there is no confounding; adjusting for L opens the path through the collider and biases the estimate. The name (Greenland 2003) comes from the M shape. [HR §7.3 pp. 95–97, margin p. 97; CFP Model 7 p. 5]
19. CFP: textbooks often call any pre-treatment variable a good control; M-bias shows this is wrong. In the linear version, β_yx.z = λ_xy − λ_u1x λ_u1z λ_u2z λ_u2y / (1 − (λ_u1x λ_u1z)²) while the unadjusted coefficient is unbiased. [CFP p. 5; p. 27]
20. If the middle variable also causes treatment ("butterfly", HR Fig. 7.5; CFP's Model 7 variation with Z → Y), adjusting for it closes one back-door path and opens another: neither choice is unbiased, and which is worse depends on parameters; HR call the bias intractable unless another variable on the paths is measured. [HR p. 97; CFP p. 6 and p. 27]
21. Adjusting for a descendant of the outcome (Model 18, "case-control bias") biases the effect estimate even with no arrow from treatment to that variable, because the outcome itself is a collider on X → Y ← U_Y; exception: if the true effect is zero, the test of "no effect" remains valid. [CFP pp. 10–11, p. 24]
22. Post-treatment variables are not all bad controls: conditioning on a child of treatment that opens no path (CFP Models 14–15) is neutral for bias, though it can hurt precision. [CFP p. 9]
23. Applied cases CFP interpret as collider bias: the birth-weight paradox (stratifying on low birth weight), homophily bias in social networks, and the "antebellum puzzle" from military and prison height records; they also list COVID-19 risk-factor studies and the "obesity paradox". [CFP pp. 11–12] (These are CFP's interpretations "plausible reason / possible explanation", not settled findings.)
24. A good set of controls blocks all noncausal paths, leaves mediating paths untouched, and opens no new spurious paths (e.g. through colliders). [CFP p. 12]
25. Pearl warns that adding a covariate (e.g. a collider such as Z3 in his Fig. 4) may increase bias in propensity-score analyses, contrary to advice to adjust for every pre-treatment variable. [P09 §3.3.3 p. 117; footnote 20 p. 130]
26. ECI: making the adjustment set as large as possible is not always a good idea, as Berkson's paradox shows. [ECI p. 113]

**Repair and exceptions**
27. Selection bias can sometimes be corrected by IP weighting: each selected person gets weight 1/Pr[C=0 | L, A], so they also stand for similar people who were not selected; this needs exchangeability for C given A and L (A and L block back-door paths between C and Y), positivity for remaining uncensored, and consistency. [HR §8.5 pp. 117–120]
28. Stratifying on L can fail where IP weighting works: if L is affected by treatment (Fig. 8.4), conditioning on L blocks C's back-door path but opens A → L ← U → Y. [HR §8.5 p. 120]
29. Conditioning on a collider always induces an association between its causes in at least one stratum, but there are special structures (independent mechanisms, a multiplicative survival model) where the causes stay independent within one level of the collider, so collider stratification is not always a source of bias. [HR §8.6 pp. 121–122, Technical Point 8.2]

## Equations (identical in both languages)

Collider rule (for a path through C between A and B, with all other nodes on the path unconditioned):
$$A\perp\!\!\!\perp B\quad\text{but in general}\quad A\not\perp\!\!\!\perp B\mid C\qquad\text{for } A\rightarrow C\leftarrow B$$
Selection bias as a mismatch (HR's notation; C = 0 means selected):
$$\frac{\Pr[Y=1\mid A=1,C=0]}{\Pr[Y=1\mid A=0,C=0]}\neq\frac{\Pr[Y^{a=1}=1]}{\Pr[Y^{a=0}=1]}$$
Inverse-probability-of-selection weight:
$$W^{C}=\frac{1}{\Pr[C=0\mid L,A]}$$
Within-selection correlation for the Berkson part of the example ($T_1,T_2$ i.i.d. $\mathcal N(0,1)$, $S=T_1+T_2$, select $S>1$, $v=\operatorname{Var}(S\mid S>1)$):
$$\operatorname{corr}(T_1,T_2\mid S>1)=\frac{v-2}{v+2}$$
M-bias in the linear example ($Z=U_1+U_2+e$, $A=U_1+e$, $Y=A+U_2+e$):
$$\beta_{YA}=1,\qquad \beta_{YA\cdot Z}=\frac{\sigma_{Z}^{2}\sigma_{AY}-\sigma_{AZ}\sigma_{YZ}}{\sigma_{A}^{2}\sigma_{Z}^{2}-\sigma_{AZ}^{2}}=\frac{3\cdot 2-1\cdot 2}{2\cdot 3-1}=0.8$$

Plain readings: (1) two causes that are unrelated become related once you look only at cases with the same effect. (2) Within the selected group the observed risk ratio no longer measures the causal one. (3) Each selected person counts for everyone like them who was not selected. (4) For this selection rule, independent traits end up with correlation about −0.62. (5) Adjusting for the M-shaped pre-treatment variable moves a correct coefficient of 1 down to 0.8.

Derivation of (4), for the writer and checker: $D=T_1-T_2$ is independent of $S$ with variance 2; $T_1=(S+D)/2$, $T_2=(S-D)/2$, so within the selection $\operatorname{Cov}=(v-2)/4$ and $\operatorname{Var}=(v+2)/4$. For $S\sim\mathcal N(0,2)$ truncated below at 1, with $c=1/\sqrt2$ and $\lambda=\varphi(c)/(1-\Phi(c))$, $v=2(1+c\lambda-\lambda^2)$. This is our own derivation (standard truncated-normal algebra), not from a source.

## Worked example (`example.py`, output in `example.stdout.txt`)

Original synthetic simulation, numpy + math only, seed 1946, N = 400 000 per part, ~0.3 s; output identical under numpy 1.26.4 and 2.x.

**Part A — Berkson-type selection.** T1, T2 ~ N(0,1) independent; selected if T1 + T2 > 1.
- share selected **0.2403** (exact 0.2398)
- corr in everyone **+0.0024** (exact 0)
- corr among selected **−0.6150** (exact −0.6169); slope of T2 on T1 among selected −0.6148 (exact −0.6169)
- corr in a thin slice T1 + T2 ≈ 1: **−0.9991** (limit −1)
Reading: an admission rule that rewards either trait makes the traits look like substitutes among those admitted ("or"-type mechanism → negative association, HR Fine Point 8.2).

**Part B — randomised trial, null effect, informative dropout.** A ~ Bern(0.5) randomised; hidden U ~ Bern(0.5); P(Y=1) = 0.2 + 0.5U (no effect of A); P(stay) = 0.9 − 0.4A − 0.4U; Y seen only for stayers.
- difference in everyone (not observable) **−0.0019** (exact 0)
- difference among stayers **−0.0954** (exact −0.0952)
- P(U=1 | stay): A=0 **0.3565** (exact 0.3571 = 0.5/1.4), A=1 **0.1681** (exact 0.1667 = 0.1/0.6)
- within strata of U (if U were measured): U=0 −0.0009, U=1 −0.0003 (exact 0)
Reading: the trial was randomised, yet among completers treatment "looks protective" by about 9.5 points, because treated completers are healthier (they survived side effects without the other dropout cause). This is HR's Fig. 8.3 structure with our own numbers.

**Part C — M-bias and butterfly (linear, noises N(0,1)).** M: Z := U1 + U2 + e; A := U1 + e; Y := 1.0A + U2 + e. True effect 1.
- Y on A **1.0029** (exact 1.0000); Y on A, Z **0.8034** (exact 0.8000)
- Butterfly (add Z → A, Z → Y): A := U1 + 0.5Z + e; Y := 1.0A + U2 + 0.5Z + e. Y on A **1.4662** (exact 1.4667); Y on A, Z **0.8006** (exact 0.8000); Y on A, Z, U1 **1.0002** (exact 1.0000; U1 unmeasured in practice).
Reading: in M, not adjusting is right and adjusting hurts. In the butterfly, not adjusting leaves confounding (+0.47) and adjusting creates collider bias (−0.20); only an extra variable on the U1 branch fixes it (HR p. 97).

**Part D — adjusting for a consequence of the outcome.** A ~ N(0,1); Y := 1.0A + e; D := Y + e.
- Y on A **1.0010** (exact 1); Y on A, D **0.5005** (exact 0.5)
- with no effect (Y := e): Y on A, D **+0.0012** (exact 0) — the null test survives (CFP p. 11).

Exact values: Part A from the truncated-normal formula above; Part B by Bayes' rule; Part C from the model covariance matrix (printed by the code via a solver); Part D: given A and D, E[Y] = (A + D)/2.

## Exercises (with worked answers)

1. **Understanding.** A dating app shows only profiles that are "attractive or funny enough" (a score that adds the two). Users notice that the funniest profiles they see tend to be less attractive. Explain with a graph why this pattern says nothing about people in general.
   *Answer:* Attractiveness → shown ← humour: being shown is a collider. In the whole population the traits can be independent; conditioning on "shown" opens the path and, because either trait can earn a place (an "or"-type rule), the traits become negatively associated among the shown (HR Fine Point 8.2; P09 p. 106; ECI Example 6.30). Part A shows the size for a sum-threshold rule: correlation 0 overall, −0.615 among the selected.

2. **Hand calculation.** Use Part B: P(U=1) = 0.5, P(Y=1) = 0.2 + 0.5U, P(stay | A, U) = 0.9 − 0.4A − 0.4U. Compute E[Y | A, stay] for A = 0, 1 and their difference.
   *Answer:* A=0: stay prob 0.9 (U=0), 0.5 (U=1) → P(U=1 | A=0, stay) = 0.5·0.5/(0.5·0.9 + 0.5·0.5) = 0.25/0.70 = 0.3571; E[Y] = 0.2 + 0.5·0.3571 = 0.3786. A=1: stay prob 0.5, 0.1 → P(U=1 | A=1, stay) = 0.05/0.30 = 0.1667; E[Y] = 0.2 + 0.0833 = 0.2833. Difference −0.0952, although the true effect is 0. The simulation prints −0.0954.

3. **Boundary / counterexample.** "Never condition on anything measured after treatment" and "always condition on everything measured before treatment." Give one counterexample to each from this article.
   *Answer:* (a) Before treatment but harmful: the M-structure; Z is pre-treatment, yet adjusting moves the coefficient from 1.0 to 0.8 (Part C; HR Fig. 7.4; CFP Model 7). (b) After treatment but harmless: a child of treatment that opens no path (CFP Models 14–15) is neutral for bias; and a descendant of the outcome, though it biases the estimate when there is an effect (Part D: 0.5 instead of 1), still gives a valid test of the null (Part D null row +0.0012; CFP p. 11). What matters is the graph, not the time order (cf. HR Fine Point 7.4).

4. **Evidence judgment.** A study of hospital patients finds that among people admitted, disease X and disease Y are negatively associated, and concludes X protects against Y. What must you know before believing it?
   *Answer:* Whether admission depends on both diseases. If either disease raises the chance of admission, admission is a collider and the negative association can be produced by selection alone — the structure Pearl and HR associate with Berkson (P09 p. 106; HR Fine Point 8.1 p. 112). You would need population data (no selection), or a model of admission given both diseases to reweight (IP weighting needs the selection probabilities and exchangeability for selection, HR pp. 117–120). The sign and size depend on how the diseases combine to cause admission (HR p. 123).

5. **Transfer / method choice.** A randomised trial loses 30% of participants, and dropout depends on side effects of treatment and on baseline symptoms L that also predict the outcome. (a) What bias threatens the completers-only analysis? (b) Can you fix it by stratifying on L? (c) What would you do instead?
   *Answer:* (a) Selection bias from conditioning on the collider "stayed" (A → C ← L ← U → Y; HR Fig. 8.3); randomisation does not protect against post-randomisation selection (HR p. 113). (b) If L is measured at baseline and not affected by A, stratifying on L blocks C's back-door path and gives L-specific effects (HR p. 120). If L is affected by treatment (symptoms after starting the drug, Fig. 8.4), stratifying opens A → L ← U → Y and fails. (c) IP weighting by 1/Pr[C=0 | A, L], assuming A and L block every back-door path between dropout and outcome and every stratum has a positive chance of staying (HR pp. 117–120); report it as relying on those untestable conditions.

## Chinese terminology

| English | Chinese | note |
|---|---|---|
| collider | 碰撞变量（合流点） | catalogue `collider-bias` = 碰撞变量偏差; `bayesian-networks` zh writes 合流, give once in parentheses |
| collider bias / collider-stratification bias | 碰撞变量偏差 / 碰撞变量分层偏差 | |
| common effect | 共同结果 | as in `correlation-causation` |
| conditioning on | 以……为条件（对……取条件） | |
| descendant | 后代 | as in `causal-graphs` |
| selection bias | 选择偏差 | prior zh usage (`sampling-bias`) |
| selection under the null | 零效应下的选择偏差 | |
| Berkson's paradox (Berkson's bias) | 伯克森悖论（伯克森偏差） | as in `causal-graphs` |
| explaining away | 解释消除 | as in `bayesian-networks` zh |
| loss to follow-up / censoring / informative censoring | 失访 / 删失 / 信息性删失 | |
| nonresponse / missing data | 无应答 / 缺失数据 | |
| healthy worker bias | 健康工人偏差 | |
| self-selection (volunteer) bias | 自我选择（志愿者）偏差 | |
| case-control study | 病例对照研究 | |
| M-bias | M 偏差 | |
| butterfly bias | 蝴蝶偏差 | name used informally; see pitfalls |
| bad control / good control / neutral control | 坏控制变量 / 好控制变量 / 中性控制变量 | |
| post-treatment variable / pre-treatment variable | 处理后变量 / 处理前变量 | |
| inverse probability (of selection) weighting | 逆概率（选择）加权 | |
| hazard ratio / frailty | 风险率比（危险比）/ 脆弱因子 | |
| truncated normal | 截断正态分布 | |
| homophily | 同质性（同类相聚） | |

## Pitfalls for the writer

- **Terminology:** HR's "selection bias" = conditioning on a common effect; economists' "selection bias" often means confounding (HR p. 113; CFP p. 9 fn. 3). Define the term once and say other fields use it differently.
- **Berkson 1946 was not read.** Describe Berkson's paradox only as Pearl (P09 p. 106), ECI (p. 104) and HR (Fine Point 8.1) describe it. Do not attribute the hospital-admission story or any numbers to Berkson's paper. Our exercise 4 is a generic hospital scenario, framed as hypothetical.
- **Sign is not always negative.** "Or" mechanisms give negative association, "and" mechanisms positive (HR p. 123). Our Part A threshold-on-a-sum rule gives a negative one; do not generalise the sign.
- **Not every collider conditioning biases** (HR §8.6 selection without bias; CFP Models 14–15); and adjusting for a descendant of Y still yields a valid null test (CFP p. 11).
- **"Butterfly bias"**: HR call Fig. 7.5's bias intractable and CFP call their variant "damned if you do, damned if you don't"; neither source we read uses the word "butterfly". If used, say it is an informal name, or avoid it.
- **Applied cases (birth weight, obesity paradox, antebellum puzzle, homophily)** are CFP's suggested explanations ("plausible reason", "possible explanation"), not established conclusions. Present them as illustrations of the structure.
- **HR's wasabi numbers (0.89) and folic-acid / HIV stories** are theirs; cite if mentioned; do not repackage them as the article's own example.
- **IP weighting** fixes selection bias only under exchangeability for selection, positivity for being selected, and consistency (HR pp. 119–120). Do not present it as automatic.
- **Overlap with neighbours:** `causal-graphs` states the collider rule and simulates partial correlations; `correlation-causation` uses the two-coin example. Keep both to one sentence plus link here.
- The truncated-normal formula and its value −0.6169 are our own derivation.
- All numbers are synthetic and say nothing about real hospitals, apps or trials.
