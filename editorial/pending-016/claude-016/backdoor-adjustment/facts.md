# backdoor-adjustment — research fact sheet (batch 016)

Catalogue: `backdoor-adjustment|后门调整|Backdoor adjustment` (causal group, `src/data/catalogue.txt` line 816).
Researched 2026-12-03 by a Claude research subagent. Fact cutoff 2026-09-04. Sources 1995–2026 (online book PDF dated 19 August 2026); nothing time-sensitive.

## Scope

**This article answers:** what a back-door path is, Pearl's back-door criterion (two conditions), the adjustment formula it licenses and why it equals P(y | do(x)), which sets are valid (several can be; parents of X always are; Shpitser et al.'s adjustment criterion characterises all of them), what not to adjust for (descendants of X such as mediators, colliders and their descendants, descendants of Y), how the criterion relates to conditional exchangeability/ignorability, how the formula is estimated (stratification/standardisation, regression in the linear case, IP weighting, propensity scores as estimators of the same quantity), the choice among valid sets for precision, and the limits (needs the DAG; says nothing about unmeasured variables it assumes away; positivity).

**Belongs to neighbours (link, do not re-teach):**
- `causal-graphs` (this batch) — DAGs, paths, d-separation. Use "block" as defined there with one line of reminder.
- `structural-causal-models` (this batch) — do(·), truncated factorization; their exercise derives Σ_z P(z)P(y|x,z) for a fully observed Markovian model and defers the link to this article. Say: the back-door criterion tells you when this sum is valid even if other variables are unobserved.
- `confounding` (this batch) — what confounding is, randomisation, sensitivity analysis.
- `collider-bias` (this batch) — M-bias, selection bias, Berkson in depth. Here: why condition (ii) must be checked with colliders in mind; one example.
- `frontdoor-adjustment` (this batch) — when no back-door set exists.
- `do-calculus`, `propensity-scores`, `inverse-probability-weighting`, `potential-outcomes` (catalogue, unwritten) — pointers.

## Kind and level

- kind: `concept`
- level: `intermediate`

## Sources actually read

| id | what |
|---|---|
| `pearl-causal-diagrams-1995-scoped-016` | J. Pearl, "Causal diagrams for empirical research", *Biometrika* 82(4): 669–710 (1995) with discussions and rejoinder, read as UCLA R-218-B (scan with text layer; journal pages). For this topic read pp. 669–671 (summary, introduction, roadmap), §3.1 pp. 674–675 (Definition 3 back-door criterion, Definition 4 identifiability, Theorem 1, eq. (6)), §4.4 pp. 678–679 (Task 2: back-door as a special case), §5.2 (vi) pp. 682–683 (adjusting for concomitants affected by treatment), §5.3 (i) p. 683; discussion by Cox & Wermuth pp. 688–689. |
| `pearl-causal-overview-2009` | Pearl, *Statistics Surveys* 3 (2009), R-350. For this topic read §3.2.3–3.3.3 pp. 110–117 (Theorem 1, Corollary 1, Eq. 20, Eq. 23–24, Definition 3, Fig. 4 example, Eq. 25, irreducible sets, propensity-score caution), §4.2 pp. 128–130 (conditional ignorability (39)–(40), footnote 20). Existing repo row. |
| `hernan-robins-what-if-2026-scoped-016` | Hernán & Robins, *What If*, online PDF 19 Aug 2026. For this topic read §7.2–7.3 pp. 93–98 (criterion, Technical Point 7.1, Figs 7.1–7.6), §7.5–7.6 pp. 101–104 (SWIG equivalence, Fine Point 7.4, methods). |
| `peters-janzing-scholkopf-eci-2017-scoped-016` | Peters, Janzing & Schölkopf, *Elements of Causal Inference* (MIT Press 2017, open access). For this topic read §6.6 pp. 109–117 (truncated factorization eqs 6.8–6.9, kidney stones Example 6.37, Definition 6.38, Definition 6.39, Remark 6.40, Proposition 6.41, Example 6.42 and Code Snippet 6.43 description), §6.7 p. 119 (identifiability). |
| `cinelli-forney-pearl-good-bad-controls-2022-scoped-016` | Cinelli, Forney & Pearl, R-493 (March 2022). For this topic read pp. 1–14 (all models, multiple controls, software, beyond adjustment) and appendix pp. 21–28 (Eq. 1, Definitions 1–2, linear vs nonlinear, linear formulas). |

Not read (do not cite): Pearl 1993 (where the name "back-door" first appeared; cited via P09 p. 114 and P95 p. 674); Shpitser, VanderWeele & Robins 2010/2012 (adjustment criterion; cited via CFP and ECI); Perković et al. 2015; Henckel et al. 2019, Rotnitzky & Smucler 2020 (efficiency; via CFP); Rosenbaum & Rubin 1983; Tian, Paz & Pearl 1998; Pearl's *Causality* (UCLA chapter PDF has broken font encoding; not read).

## Key claims

Abbreviations: P95 = `pearl-causal-diagrams-1995-scoped-016` (journal pages); P09 = `pearl-causal-overview-2009`; HR = `hernan-robins-what-if-2026-scoped-016` (printed pages); ECI = `peters-janzing-scholkopf-eci-2017-scoped-016`; CFP = `cinelli-forney-pearl-good-bad-controls-2022-scoped-016`.

**Definition and formula**
1. Back-door criterion (Pearl): a set Z satisfies it relative to an ordered pair (X, Y) in a DAG if (i) no node in Z is a descendant of X and (ii) Z blocks every path between X and Y that contains an arrow into X. [P95 Definition 3, p. 674; P09 Definition 3, p. 114; CFP Definition 1, p. 23]
2. The name echoes condition (ii): only paths that enter X "through the back door" (arrow pointing at X) must be blocked. [P95 p. 674]
3. Theorem 1: if Z satisfies the back-door criterion, the causal effect of X on Y is identifiable and P(y | do(x)) = Σ_z P(y | x, z) P(z). [P95 Theorem 1, eq. (6), p. 675; P09 eq. (25), p. 115]
4. Identifiability means P(y | do(x)) can be computed uniquely from any positive distribution of the observed variables compatible with the graph — i.e. consistently estimated from an arbitrarily large sample. [P95 Definition 4, pp. 674–675]
5. The criterion was named "back-door" in Pearl (1993) and was presented as a graphical replacement for judging conditional ignorability. [P09 p. 114; P95 pp. 671, 674] (Pearl 1993 not read.)
6. Intuition (Pearl): back-door paths carry spurious association, directed paths from X to Y carry causal association; blocking the former makes the remaining association purely causal. [P09 p. 114]
7. With a sufficient set, stratum-specific risk differences equal stratum-specific causal effects, and their average weighted by P(S = s) equals the population causal effect. [P09 pp. 114–115]
8. Truncated factorization implies adjusting for the parents of X always works in a Markovian model: P(y | do(x)) = Σ_t P(y | t, x) P(t), T = parents of X. [P09 eq. (24), p. 113; ECI Proposition 6.41 (i), p. 115]
9. Derivation sketch (ECI): write p_do(x)(y) = Σ_z p_do(x)(y | x, z) p_do(x)(z); Z is valid if both conditionals are invariant under the intervention, which can be read off d-separation statements with an added intervention node; the back-door conditions guarantee this. [ECI pp. 113–115, eqs. (6.15)–(6.17), Remark 6.40]
10. Conditional ignorability, Y_x ⊥ X | Z, yields the same formula (eq. 40); Pearl presents the back-door criterion as the graphical counterpart of this assumption. [P09 §4.2 pp. 128–129] HR: under faithfulness (and their FFRCISTG model), conditional exchangeability given L holds iff L satisfies the back-door criterion; the criterion always implies exchangeability even without faithfulness. [HR §7.2 p. 93, Technical Point 7.1 p. 94]
11. In SWIG terms, Y^a is d-separated from A given L iff L is a non-descendant of A that blocks all back-door paths. [HR §7.5 p. 102]

**Which sets are valid**
12. Several sets can be valid at once: in Pearl's Fig. 4 example {Z1, Z2, Z3}, {Z1, Z3}, {W1, Z3} and {W2, Z3} are sufficient but {Z3} alone is not, because conditioning on the collider Z3 opens X ← W1 ← Z1 → Z3 ← Z2 → W2 → Y. [P09 p. 114]
13. ECI Proposition 6.41: (i) parents of X, (ii) any set meeting the back-door criterion, and (iii) any set that contains no descendant of a node on a directed X→Y path (other than descendants of X off such paths) and blocks all non-directed X–Y paths, are valid adjustment sets; (iii) characterises all valid sets [Shpitser et al. 2010]. [ECI pp. 115–116]
14. CFP's adjustment criterion (Shpitser et al. 2012) generalises the back-door criterion to sets that may contain some descendants of X. [CFP Definition 2, p. 23; p. 4]
15. A variable that is a member of every sufficient set (Pearl's Z3) can be unassociated with both X and Y, and a pre-treatment variable associated with both may have to be excluded. [P09 p. 115]
16. Adding to a valid set Z any Z′ with Z′ ⊥ Y | X, Z keeps it valid (the extra variable sums out). [ECI p. 116]
17. Software (dagitty, pcalg, causaleffect, SAS CAUSALGRAPH) can list valid adjustment sets from a DAG. [CFP p. 12]

**What not to adjust for**
18. Descendants of X are excluded: adjusting for a mediator blocks part of the effect (overcontrol bias); adjusting for a descendant of a mediator partially does so. [CFP Models 11–12, p. 8; P09 p. 114] If the target is the controlled direct effect, adjusting for the mediator can be appropriate, but a mediator–outcome confounder then makes it a collider. [CFP p. 8]
19. HR Fine Point 7.4: a descendant of treatment that blocks all back-door paths still does not remove bias (it blocks the effect itself); what matters is being a descendant, not being later in time — a variable measured after treatment but not caused by it can be a valid adjuster. [HR p. 103]
20. Colliders and their descendants: M-bias (pre-treatment collider) and selection bias; a pre-treatment variable is not automatically a good control. [CFP Model 7, p. 5; HR pp. 95–97; P09 p. 117]
21. Bias amplification: adjusting for a pre-treatment variable that affects only X (an instrument), when an unobserved confounder exists, increases the bias in linear models: β_yx.z = λ_xy + λ_ux λ_uy/(1 − λ_zx²). [CFP Model 10, p. 7; formula p. 28]
22. Descendants of the outcome (case-control bias) bias the estimate. [CFP Model 18, pp. 10–11]
23. Contrary to a common view (Pratt & Schlaifer 1988 etc.), Pearl 1995 shows graphs where concomitants affected by treatment must be measured to learn the total effect, but then the adjustment is nonstandard (two or more stages, e.g. the front-door formula). [P95 §5.2 (vi), pp. 682–683]
24. An unblockable back-door path (one ending in an arrow into X that no observed non-descendant can block) is necessary for non-identifiability but not sufficient (the front-door case is identifiable). [P95 §5.3 (i), p. 683]

**Estimation and precision**
25. The formula is nonparametric; parametric models may be used for estimation when dimensionality is high. Propensity-score methods are efficient estimators of the right-hand side of (25) and cannot reduce bias if S fails the criterion. [P09 §3.3.3 p. 117]
26. If E[Y | X, Z] is linear, the adjusted contrast equals the regression coefficient of X in Y ~ X + Z; if not linear, that coefficient may summarise a different quantity and the full formula E[E[Y | X = x, Z]] should be used. [CFP p. 24; ECI Example 6.42 pp. 116–117]
27. Linear illustration: with Z → X, Z → Y, X → Y, the unadjusted coefficient is λ_xy + λ_zx λ_zy and the Z-adjusted one is λ_xy. [CFP pp. 22, 25–26]
28. Precision among valid sets: parents of Y that do not spoil identification help precision; parents of X not needed for identification hurt it (Henckel et al. 2019; Rotnitzky & Smucler 2020). [CFP Models 8–9, pp. 6–7; p. 12] The criterion also lets one search for a set minimising measurement cost or sampling variability. [P09 p. 115; P95 p. 675]
29. HR: g-methods (standardisation, IP weighting, g-estimation) estimate population effects under conditional exchangeability given L; stratification and matching estimate conditional associations. [HR §7.6 pp. 103–104]

**Limits**
30. The criterion requires the causal DAG including unmeasured common causes; it cannot tell from data whether the DAG is right, and it says nothing about the size or direction of remaining bias. [HR §7.2 p. 95; §7.4 pp. 98, 100; §7.6 p. 104]
31. Cox & Wermuth (discussants) note that the back-door criterion requires no unobserved common cause that is not blocked by observed variables, and that doubt about such assumptions is why epidemiologists distinguish risk factors from causal effects. [P95 discussion pp. 688–689]
32. The formula needs every stratum P(z) > 0 to contain both treated and untreated units (positivity), otherwise P(y | x, z) is undefined. [P95 Definition 4 "any positive distribution", p. 674; HR p. 92 "we assume throughout this chapter that positivity and consistency hold"] (Positivity is defined in `causal-inference`.)

## Equations (identical in both languages)

Back-door adjustment formula:
$$P(y\mid do(x))=\sum_{z}P(y\mid x,z)\,P(z)$$
Average causal effect for a binary treatment:
$$E[Y\mid do(X=1)]-E[Y\mid do(X=0)]=\sum_{z}\big(E[Y\mid X=1,z]-E[Y\mid X=0,z]\big)P(z)$$
Contrast with plain conditioning (weights $P(z\mid x)$ instead of $P(z)$):
$$P(y\mid x)=\sum_{z}P(y\mid x,z)\,P(z\mid x)$$
Linear case (CFP's Model 1, standardized variables):
$$\beta_{yx}=\lambda_{xy}+\lambda_{zx}\lambda_{zy},\qquad \beta_{yx\cdot z}=\lambda_{xy}$$

Plain readings: (1) average the outcome within each stratum of Z, weighting strata by how common they are in the whole population. (2) The effect is the population-weighted average of within-stratum differences. (3) Plain conditioning uses each treatment group's own mix of Z — that mix is where confounding enters. (4) The unadjusted slope adds the back-door path's product of coefficients; adjusting for Z removes it.

## Worked example (`example.py`, output in `example.stdout.txt`)

Original synthetic causal graph, all binary, numpy + itertools, seed 1993, ~0.5 s; output identical under numpy 1.26.4 and 2.x.

Graph: A → X, A → C, B → C, B → Y, C → X, C → Y, Q → X, X → M, M → Y, X → Y, P → Y, Y → D. Mechanisms (linear probabilities): P(A)=P(B)=P(Q)=P(P)=0.5; P(C=1|A,B) = 0.1+0.4A+0.4B; P(X=1|A,C,Q) = 0.1+0.3A+0.3C+0.25Q; P(M=1|X) = 0.2+0.6X; P(Y=1|X,M,B,C,P) = 0.02+0.1X+0.2M+0.15B+0.1C+0.4P; P(D=1|Y) = 0.2+0.6Y. C is both a confounder (C → X, C → Y) and a collider (A → C ← B). Back-door paths include X ← C → Y, X ← A → C → Y, X ← C ← B → Y and X ← A → C ← B → Y.

**Exact part** (enumeration of the joint distribution, no sampling; back-door verdict computed by a d-separation routine on the graph with X's outgoing edges removed):
- P(Y=1|do(X=1)) = **0.6050**, P(Y=1|do(X=0)) = **0.3850**, true effect **+0.2200** (= 0.1 direct + 0.2 × 0.6 via M)
- naive P(Y=1|X=1) − P(Y=1|X=0) = **+0.2802**

| set Z | back-door? | adjusted effect | error |
|---|---|---|---|
| {} | False | +0.2802 | +0.0602 |
| {A} | False | +0.2728 | +0.0528 |
| {B} | False | +0.2578 | +0.0378 |
| {C} | False | +0.2112 | −0.0088 |
| {A,B} | False | +0.2442 | +0.0242 |
| {A,C} | True | +0.2200 | +0.0000 |
| {B,C} | True | +0.2200 | +0.0000 |
| {A,B,C} | True | +0.2200 | +0.0000 |
| {A,C,P} | True | +0.2200 | +0.0000 |
| {A,C,Q} | True | +0.2200 | +0.0000 |
| {A,C,M} | False | +0.1000 | −0.1200 |
| {B,C,D} | False | +0.1444 | −0.0756 |
| {Q} | False | +0.2842 | +0.0642 |
| {P} | False | +0.2802 | +0.0602 |

Parents of X, {A,C,Q}: back-door True.
Readings: every set the criterion accepts gives exactly 0.22; every rejected set is off. {C} alone fails because it closes X ← C → Y but opens the collider path X ← A → C ← B → Y (here the two errors nearly cancel, −0.0088 — luck of these numbers, not a rule). {A,C,M} returns only the direct effect 0.1 (overcontrol). {B,C,D} conditions on a descendant of Y.

**Finite samples** (300 synthetic data sets of n = 4000; plug-in stratified formula):

| set Z | mean estimate | sd across data sets |
|---|---|---|
| {A,C} | +0.2207 | 0.0180 |
| {B,C} | +0.2210 | 0.0169 |
| {A,C,P} | +0.2199 | 0.0168 |
| {A,C,Q} | +0.2216 | 0.0216 |
| {C} | +0.2125 | 0.0170 |

Readings: all valid sets are centred on 0.22; adding Q (a parent of X only) inflates the sd from 0.0180 to 0.0216; adding P (a parent of Y only) lowers it slightly to 0.0168; {B,C} (B a cause of Y) beats {A,C} (A a cause of X). This matches CFP's rule of thumb (pp. 6–7). {C} has smaller sd but is biased (mean 0.2125). The Monte Carlo sd of the means is about 0.001, so differences of ~0.001 in the means are noise.

## Exercises (with worked answers)

1. **Understanding.** State the two conditions of the back-door criterion and give, for each, a variable from the example that violates it.
   *Answer:* (i) No member of Z is a descendant of X: M (mediator) and D (descendant of Y, hence of X) violate it; {A,C,M} gives 0.1000 and {B,C,D} 0.1444 instead of 0.2200. (ii) Z blocks every path into X: {B} leaves X ← C → Y open (0.2578); {C} blocks that path but opens X ← A → C ← B → Y because C is a collider on it, so {C} needs A or B added (P95 p. 674; P09 p. 114 has the same structure with Z1, Z2, Z3).

2. **Hand calculation.** A binary confounder Z with P(Z=1) = 0.3, P(X=1|Z=0) = 0.2, P(X=1|Z=1) = 0.9, and P(Y=1|X,Z): (X=0,Z=0) 0.3, (1,0) 0.5, (0,1) 0.7, (1,1) 0.8. Compute P(Y=1|do(X=x)) for x = 0, 1, the adjusted effect, and the naive difference.
   *Answer:* do(X=1): 0.7·0.5 + 0.3·0.8 = 0.59; do(X=0): 0.7·0.3 + 0.3·0.7 = 0.42; effect 0.17. Naive: P(Z=1|X=1) = 0.27/(0.27+0.14) = 0.6585, P(Z=1|X=0) = 0.03/(0.03+0.56) = 0.0508; P(Y=1|X=1) = 0.5 + 0.3·0.6585 = 0.6976; P(Y=1|X=0) = 0.3 + 0.4·0.0508 = 0.3203; naive 0.3772. The naive contrast weights strata by P(z|x); the adjusted one by P(z).

3. **Boundary / counterexample.** "The more pre-treatment covariates we adjust for, the closer we get to the truth." Refute with two examples from this article or its sources.
   *Answer:* (a) In the example, {A,B} — two genuine pre-treatment causes — gives +0.2442 because X ← C → Y stays open, and {C} gives +0.2112 because it opens the collider path; {A,C} or {B,C} is exact. Which variables, not how many, decides validity. (b) M-bias: adjusting for a pre-treatment collider creates bias (CFP Model 7 p. 5; `collider-bias` Part C: 1.0 → 0.8). (c) Bias amplification: adjusting for a pure cause of X when an unmeasured confounder exists increases bias in linear models (CFP p. 7, formula p. 28). Pearl: propensity scores do not reduce bias if the set fails the criterion (P09 p. 117). Even among valid sets, adding Q only adds variance (sd 0.0180 → 0.0216).

4. **Evidence judgment.** An analyst adjusts for a post-treatment variable L that is measured after X but not caused by X (e.g. a genotype recorded at follow-up). A reviewer objects "never adjust for post-treatment variables". Who is right?
   *Answer:* The analyst can be. The criterion forbids descendants of X, not variables measured later; HR Fine Point 7.4 (p. 103) says what matters is the topology (which variables cause which), not the time sequence. If L is a non-descendant of X that blocks the back-door paths, adjusting for it removes bias. The reviewer's rule is a safe heuristic when the DAG is uncertain (HR p. 104: avoid variables affected by treatment or outcome).

5. **Transfer / method choice.** In the example's graph you can afford to measure only two of A, B, C, Q, P. Which pair do you choose for an unbiased and precise estimate, and why? What changes if C cannot be measured?
   *Answer:* {B,C}: valid (closes all back-door paths) and B, a cause of Y, improves precision; sd 0.0169 vs 0.0180 for {A,C}; avoid pairs with Q (sd 0.0216 with {A,C,Q}). If C is unmeasured, X ← C → Y cannot be blocked by any observed non-descendant of X, so no back-door set exists; the effect might still be identifiable by other routes (e.g. the front-door formula through M if its conditions held — here they do not, because X → Y also has a direct arrow), see `frontdoor-adjustment` and `do-calculus`; otherwise report a sensitivity analysis (`confounding`).

## Chinese terminology

| English | Chinese | note |
|---|---|---|
| back-door path | 后门路径 | |
| back-door criterion | 后门准则 | |
| back-door adjustment / adjustment formula | 后门调整 / 调整公式 | catalogue 后门调整 |
| admissible (sufficient) set; valid adjustment set | 可容许（充分）集；有效调整集 | |
| adjustment criterion | 调整准则 | |
| parent adjustment | 父节点调整 | |
| identifiable / identification | 可识别 / 识别 | as in `causal-inference` |
| conditional ignorability / conditional exchangeability | 条件可忽略性 / 条件可交换性 | |
| single-world intervention graph (SWIG) | 单世界干预图（SWIG） | |
| descendant / non-descendant | 后代 / 非后代 | as in `causal-graphs` |
| mediator / overcontrol bias | 中介变量 / 过度控制偏差 | |
| controlled direct effect | 受控直接效应 | |
| bias amplification | 偏差放大 | |
| instrument (instrumental variable) | 工具变量 | catalogue |
| case-control bias | 病例对照偏差 | |
| good / bad / neutral control | 好 / 坏 / 中性控制变量 | |
| stratification / standardisation | 分层 / 标准化 | |
| g-methods / g-formula | g-方法 / g-公式 | |
| propensity score | 倾向评分 | catalogue |
| positivity | 正值性 | as in `causal-inference` |
| precision / asymptotic variance | 精度 / 渐近方差 | |
| plug-in estimator | 代入估计量 | |
| concomitant variable | 伴随变量 | P95's term |

## Pitfalls for the writer

- **Criterion is sufficient, not necessary.** Back-door sets are one route; the adjustment criterion (Shpitser et al.) is complete for covariate adjustment, and do-calculus/front-door cover cases with no adjustment set (P95 p. 683; ECI p. 116). Do not write "the effect is identifiable iff a back-door set exists".
- **Faithfulness caveat** in HR's "iff" with conditional exchangeability (Technical Point 7.1); the direction criterion ⇒ exchangeability holds without faithfulness.
- **"Post-treatment" ≠ "descendant"** (HR Fine Point 7.4). The criterion is about descendants.
- **Linear regression coefficient = adjusted effect only when E[Y|X,Z] is linear** (CFP p. 24); in the example we use the stratified formula, not a linear model, because the mechanisms are binary.
- **{C}'s small error (−0.0088)** is a coincidence of the chosen numbers; collider bias and residual confounding happen to offset. Do not present it as "collider bias is small".
- **Precision claims** are CFP's rule of thumb citing Henckel et al. 2019 (not read); our sd numbers are one synthetic demonstration (300 replications; Monte Carlo error of an sd ≈ 4%). Differences of 0.0180 vs 0.0168 are modest; 0.0216 is clearly larger.
- **Pearl 1993 and Shpitser et al. not read**: credit the naming to Pearl (1993) and the adjustment criterion to Shpitser et al. only "as cited by" P09/P95/CFP/ECI.
- **Not every common-cause adjustment is needed** if U is measured (relative nature of "confounder", see `confounding`).
- The example's graph structure (a variable that is both confounder and collider, with two parents) is a standard teaching pattern also used in P09's Fig. 4; ours is an original parameterisation with different variables; if the writer mentions P09's sets {Z1,Z3} etc., cite p. 114.
- The example is synthetic; the numbers say nothing about any real study.
