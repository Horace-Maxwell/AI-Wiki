# frontdoor-adjustment — research fact sheet (batch 016)

Catalogue: `frontdoor-adjustment|前门调整|Frontdoor adjustment` (causal group, `src/data/catalogue.txt` line 817).
Researched 2026-12-03 by a Claude research subagent. Fact cutoff 2026-09-04. Main source is Pearl 1995 (Biometrika, with discussions); others 2009–2026; nothing time-sensitive.

## Scope

**This article answers:** what to do when an unmeasured confounder makes back-door adjustment impossible but a measured mediator carries the whole effect; Pearl's front-door criterion (three conditions) and formula; why it works (two back-door adjustments chained: X→Z is unconfounded, Z→Y is deconfounded by X); a derivation sketch with do-calculus; the linear special case (product of two regression slopes); the classic smoking–tar–cancer illustration **as a textbook example only**; the criticisms raised in the 1995 discussion (Imbens & Rubin; Cox & Wermuth) and Pearl's reply; positivity; and how violations bias the result.

**Belongs to neighbours (link, do not re-teach):**
- `backdoor-adjustment` (this batch) — the back-door criterion and formula; the front-door derivation reuses it twice. One-sentence recap with link.
- `confounding` (this batch) — unmeasured confounding, sensitivity analysis.
- `structural-causal-models`, `causal-graphs` (this batch) — do(·), DAGs, d-separation.
- `do-calculus` (catalogue, unwritten) — the three rules in general, completeness (Shpitser–Pearl, Huang–Valtorta). Here: only enough of the rules to sketch the front-door proof; name completeness with ECI's citation and link.
- `instrumental-variables` (catalogue, unwritten) — another route around unmeasured confounding; contrast in one paragraph.
- `counterfactuals`, mediation (direct/indirect effects) — not covered; pointer only.

## Kind and level

- kind: `concept`
- level: `intermediate`

## Sources actually read

| id | what |
|---|---|
| `pearl-causal-diagrams-1995-scoped-016` | J. Pearl, "Causal diagrams for empirical research", *Biometrika* 82(4): 669–710 (1995), with discussions and rejoinder; read as UCLA R-218-B (scan with text layer), journal pages. For this topic read pp. 669–671 (summary, introduction, roadmap), §3.2 pp. 675–676 (Fig. 3, eqs (7)–(9), Theorem 2, smoking–tar–genotype illustration), §4.1–4.4 pp. 676–679 (do-calculus Theorem 3, Rules 1–3, Corollary 1, Tasks 1–3 deriving eq. (21) = eq. (9)), §5.2 (vi) pp. 682–683, §5.3 (i) p. 683; discussions by Cox & Wermuth pp. 688–689 and Imbens & Rubin p. 695; Pearl's rejoinder p. 708. |
| `hernan-robins-what-if-2026-scoped-016` | Hernán & Robins, *What If*, online PDF of 19 August 2026. For this topic read §7.6 p. 104 (front door among methods needing other unverifiable assumptions) and Technical Point 7.4 p. 107 (front-door formula and SWIG proof). |
| `peters-janzing-scholkopf-eci-2017-scoped-016` | Peters, Janzing & Schölkopf, *Elements of Causal Inference* (MIT Press 2017, open access). For this topic read §6.7 pp. 118–120 (do-calculus rules, Theorem 6.45 completeness statements, Example 6.46 front-door adjustment eq. (6.23)) and Problem 6.65 (proof hint; §6.12 p. 134). |
| `pearl-causal-overview-2009` | Pearl, *Statistics Surveys* 3 (2009), R-350. For this topic read §3.3.2–3.3.3 pp. 116–117 (Eq. 26, W3 as a "mediating instrumental variable", Tian–Pearl Theorem 2, linear product estimand). Existing repo row. |
| `cinelli-forney-pearl-good-bad-controls-2022-scoped-016` | Cinelli, Forney & Pearl, R-493. For this topic read p. 13 ("Beyond adjustment": do-calculus, front-door exploits post-treatment variables). |

Not read (do not cite): Pearl 2009 *Causality* (UCLA chapter PDF has broken encoding); Pearl 1993; Pearl & Mackenzie 2018; Glynn & Kashin's front-door applications; Shpitser & Pearl 2006, Huang & Valtorta 2006, Tian 2002 (completeness, via ECI); Freedman's discussion in the same Biometrika issue (only located, not read for this topic); any real smoking/tar data.

## Key claims

Abbreviations: P95 = `pearl-causal-diagrams-1995-scoped-016` (journal pages); HR = `hernan-robins-what-if-2026-scoped-016`; ECI = `peters-janzing-scholkopf-eci-2017-scoped-016`; P09 = `pearl-causal-overview-2009`; CFP = `cinelli-forney-pearl-good-bad-controls-2022-scoped-016`.

**Setting and criterion**
1. The front-door criterion applies when no observed covariates satisfy the back-door conditions; in Pearl's Fig. 3 (X → Z → Y with an unobserved U affecting X and Y), Z satisfies no back-door condition yet measuring it permits consistent estimation of P(y | do(x)). [P95 §3.2 p. 675]
2. Theorem 2 (front-door criterion): if a set Z (i) intercepts all directed paths from X to Y, (ii) has no back-door path from X to Z, and (iii) has every back-door path from Z to Y blocked by X, then the effect of X on Y is identifiable and P(y | do(x)) = Σ_z P(z | x) Σ_{x′} P(y | x′, z) P(x′). [P95 Theorem 2 and eq. (9), p. 676]
3. Pearl derived (9) from the factorization P(x, y, z, u) = P(u) P(x | u) P(z | x) P(y | z, u) by eliminating u. [P95 eqs (7)–(9), p. 676]
4. ECI state the same formula for the graph U → X, U → Y, X → Z → Y, provided p(x, z) > 0: no valid adjustment set exists, yet do-calculus gives eq. (6.23). Observing the "channel" Z that carries the signal from X to Y reveals causal information. [ECI Example 6.46 p. 120]
5. HR describe the setting as a variable M that fully mediates the effect of A on Y and shares no unmeasured causes with A or Y; Pearl calls it front-door adjustment because it uses a path through a descendant of A, in contrast to a back-door path. [HR Technical Point 7.4 p. 107]
6. Pearl's roadmap: the front-door criterion "involves covariates that are affected by the treatment", opening new opportunities for causal inference. [P95 p. 671] It contradicts the textbook warning never to adjust for concomitants affected by treatment, but the adjustment needed is nonstandard (two or more stages). [P95 §5.2 (vi), pp. 682–683]
7. CFP: in cases such as the front door, do-calculus allows exploiting post-treatment variables for identification, beyond simple covariate adjustment. [CFP p. 13]

**Why it works (derivation)**
8. Pearl's symbolic derivation (Tasks 1–3): (1) P(z | do(x)) = P(z | x), because X and Z have no open back-door path; (2) P(y | do(z)) = Σ_x P(y | x, z) P(x), a back-door adjustment for Z → Y using X; (3) P(y | do(x)) = Σ_z P(y | do(z)) P(z | do(x)), combining the two; the result equals eq. (9). Each step is licensed by one of the three do-calculus rules checked on modified graphs. [P95 §4.4 pp. 678–679, eqs (13)–(21)]
9. The three rules (insertion/deletion of observations; action/observation exchange; insertion/deletion of actions), each with a d-separation condition in a modified graph. [P95 Theorem 3, p. 677; ECI §6.7 p. 119]
10. Completeness (stated by ECI, citing Huang & Valtorta 2006 and Shpitser & Pearl 2006): every identifiable intervention distribution can be derived by repeated application of the three rules; in 1995 Pearl had left this an open question. [ECI Theorem 6.45 p. 119; P95 p. 678]
11. HR's proof uses SWIGs: P(M^a = m) = P(M = m | A = a) because A–M is unconfounded, and P(Y^m = 1) = Σ_{a′} P(Y = 1 | M = m, A = a′) P(A = a′) by conditional exchangeability given A; their proof needs well-defined counterfactuals Y^m under interventions on M (they give alternative proofs in Technical Points 21.11–21.12, which we did not read). [HR Technical Point 7.4 p. 107]
12. P09's two-stage example: with W3 the only observed covariate in his Fig. 4, P(y | do(x)) = Σ_{w3} P(w3 | do(x)) P(y | do(w3)); W3 acts as a "mediating instrumental variable". [P09 §3.3.2 eq. (26), p. 116]
13. Linear case: under Gaussian zero-mean disturbances and additive relations, the estimand (26) becomes the product of two regression coefficients — of W3 on X, and of Y on W3 controlling for X — times x. [P09 §3.3.3 p. 117]
14. Tian & Pearl (2002), as quoted by Pearl: the key to identification is blocking paths between X and its immediate successors on the way to Y; a sufficient condition is that every path between X and any of its children traces at least one arrow emanating from a measured variable. [P09 Theorem 2, p. 116] (Tian & Pearl not read.)

**The smoking–tar–cancer illustration and the 1995 debate**
15. Pearl's illustration: X smoking, Y lung cancer, Z amount of tar deposited in the lungs, U an unobserved carcinogenic genotype that, "according to some", also induces craving for nicotine; then (9) would let one quantify the effect of smoking from nonexperimental data, assuming smoking has no direct effect on cancer except through tar. [P95 p. 676] It is a hypothetical illustration; Pearl reports no data.
16. Imbens & Rubin (discussion) called the claim misleading: other provisions are hidden in the missing X–Z link — e.g. smokers may live in cities and get tar from pollution, or be exposed to second-hand smoke — so tar's role as outcome may be confounded with its role as cause. [P95 discussion, p. 695]
17. Cox & Wermuth (discussion): the front-door criterion requires an observed z through which alone x affects y, and an unobserved u affecting x and y with no direct effect on z; "situations where this could be assumed with any confidence seem likely to be exceptional". [P95 discussion, pp. 688–689]
18. Pearl's rejoinder: the no-confounding of tar and smoking is not hidden but shown by the missing dashed arc between X and Z; he apologised that his terse summary suggested the missing X → Y link was the only provision, out of six encoded in the graph. [P95 rejoinder, p. 708]
19. HR: front-door, like instrumental variables, difference-in-differences and proximal inference, avoids conditional exchangeability but relies on alternative assumptions that are also unverifiable; the choice depends on which assumptions are more credible. [HR §7.6 p. 104]

**Limits**
20. A back-door path that cannot be blocked by observed non-descendants of X is necessary but not sufficient for non-identifiability — the front-door graph is the counterexample. [P95 §5.3 (i), p. 683]
21. A sufficient condition for non-identifiability is a confounding path between X and any of its children on a path to Y (e.g. U → Z in addition to U → X). [P95 §5.3 (ii), p. 683]
22. The formula needs p(x, z) > 0 (every treatment level must occur with every mediator level). [ECI p. 120]

## Equations (identical in both languages)

Front-door formula:
$$P(y\mid do(x))=\sum_{z}P(z\mid x)\sum_{x'}P(y\mid x',z)\,P(x')$$
The two pieces (each a back-door result):
$$P(z\mid do(x))=P(z\mid x),\qquad P(y\mid do(z))=\sum_{x'}P(y\mid x',z)\,P(x')$$
Chaining them through the full mediator:
$$P(y\mid do(x))=\sum_{z}P(y\mid do(z))\,P(z\mid do(x))$$
Linear special case (all relations linear; $a$ = slope of $Z$ on $X$, $b$ = slope of $Y$ on $Z$ controlling for $X$):
$$\frac{\partial}{\partial x}E[Y\mid do(x)]=a\,b$$

Symbols: X treatment; Z (HR: M) the mediator set; Y outcome; U unobserved common cause of X and Y; x′ a dummy index running over treatment levels. Use Z in equations (Pearl/ECI) and say HR call it M.

Plain readings: (1) First see how treatment shifts the mediator; then see how the mediator shifts the outcome, averaging over the population's treatment mix; multiply and sum. (2) Treatment→mediator is unconfounded, so seeing equals doing; mediator→outcome is confounded only through treatment, so adjust for treatment. (3) Because the mediator carries the whole effect, the effect of X is the effect of Z weighted by how X moves Z. (4) In linear models the effect is the product of two slopes.

## Worked example (`example.py`, output in `example.stdout.txt`)

Original synthetic models, numpy + itertools, seed 1995, ~0.2 s; output identical under numpy 1.26.4 and 2.x.

**Part A — conditions hold.** U hidden, P(U=1) = 0.5; P(X=1|U) = 0.2 + 0.6U; P(M=1|X) = 0.1 + 0.7X; P(Y=1|M,U) = 0.1 + 0.5M + 0.3U.
- exact: true effect **+0.3500** | naive **+0.5300** | front-door **+0.3500** | "adjust for M" (back-door-style, invalid) **+0.1800**
- pieces (exact): P(X=1) = 0.5000; P(M=1|X=0) = 0.1000; P(M=1|X=1) = 0.8000; P(Y=1|M=0,X=0) = 0.1600, P(Y=1|M=0,X=1) = 0.3400, averaged over P(x′) = **0.2500**; P(Y=1|M=1,X=0) = 0.6600, P(Y=1|M=1,X=1) = 0.8400, averaged = **0.7500**
- P(Y=1|do(X=1)) = **0.6500** by front door and by direct intervention; P(Y=1|do(X=0)) = **0.3000** both ways.
- finite sample n = 200 000 (U discarded): naive **+0.5311**, front-door **+0.3506**.
Reading: the naive contrast overstates the effect by 0.18 because U pushes up both X and Y; no observed set blocks the back-door path; the formula, using only X, M, Y, recovers 0.35.

**Part B — what breaks it (exact).**
- hidden U also affects M (P(M=1|X,U) = 0.1 + 0.7X + 0.15U; violates condition (ii)): true **+0.3500**, naive +0.5750, front-door **+0.4588**, adjust-for-M +0.1162.
- X also affects Y directly (+0.15X; violates condition (i)): true **+0.5000**, naive +0.6800, front-door **+0.3500**, adjust-for-M +0.3300.
Reading: with a confounded mediator the formula overstates (0.4588 vs 0.35); with a direct path it misses the direct part (0.35 vs 0.50). Imbens & Rubin's tar-from-pollution worry is the first kind.

**Part C — linear version.** U ~ N(0,1); X := U + e; M := 0.8X + e; Y := 1.5M + 1.0U + e. True effect 1.2.
- slope of Y on X (naive) **1.7040** (exact 1.7000)
- a = **0.8011** (exact 0.8), b = **1.5008** (exact 1.5), a·b = **1.2024** (exact 1.2)

## Exercises (with worked answers)

1. **Understanding.** State the three front-door conditions for a mediator Z, and say in one sentence what each one buys in the derivation.
   *Answer:* (i) Z intercepts every directed path X → … → Y: the whole effect flows through Z, so the effect of X is the effect of Z weighted by how X shifts Z. (ii) No back-door path from X to Z: P(z | do(x)) = P(z | x). (iii) Every back-door path from Z to Y is blocked by X: P(y | do(z)) = Σ_{x′} P(y | x′, z) P(x′), a back-door adjustment (P95 Theorem 2 p. 676, derivation pp. 678–679).

2. **Hand calculation.** Using Part A's printed pieces — P(X=1) = 0.5; P(M=1|X=0) = 0.1, P(M=1|X=1) = 0.8; P(Y=1|M=0,X=0) = 0.16, P(Y=1|M=0,X=1) = 0.34, P(Y=1|M=1,X=0) = 0.66, P(Y=1|M=1,X=1) = 0.84 — compute P(Y=1|do(X=1)), P(Y=1|do(X=0)) and the effect.
   *Answer:* Inner sums: m=0: 0.5·0.16 + 0.5·0.34 = 0.25; m=1: 0.5·0.66 + 0.5·0.84 = 0.75. do(X=1): 0.2·0.25 + 0.8·0.75 = 0.65. do(X=0): 0.9·0.25 + 0.1·0.75 = 0.30. Effect 0.35 — equal to the truth from the model (0.5 × (0.8 − 0.1) = 0.35), while the naive contrast is 0.53. Check against the model: P(Y=1|M=0,X=1) = 0.1 + 0.3·P(U=1|X=1) = 0.1 + 0.3·0.8 = 0.34.

3. **Boundary / counterexample.** Someone uses the front-door formula with "tar deposits" but you suspect city air pollution raises both smoking rates and tar. Which condition fails, and what does Part B suggest about the direction of the error?
   *Answer:* Condition (ii): a back-door path X ← (pollution/city) → Z opens between treatment and mediator (Imbens & Rubin's objection, P95 p. 695). In Part B the analogous violation (U → M) makes the formula give 0.4588 against a true 0.35 — biased, here upward; the sign depends on the model, so no general direction can be claimed. A direct X → Y path (condition (i) fails) instead gives 0.35 against a true 0.50.

4. **Evidence judgment.** Cox & Wermuth wrote that front-door situations "seem likely to be exceptional". Pearl replied that the graph displays every needed assumption. How should an article present the smoking–tar–cancer example in light of this exchange?
   *Answer:* As a hypothetical teaching illustration from Pearl (1995, p. 676), not an empirical result: no data were analysed, and the needed assumptions (no direct smoking → cancer path, no confounding of tar with smoking, genotype not affecting tar) are strong and were disputed (P95 pp. 688–689, 695). Pearl's reply (p. 708) is that a graph makes these provisions explicit (missing arrows and dashed arcs), so they can be argued over; it does not show they hold. HR (p. 104) put the front door with IV and DiD as methods resting on unverifiable alternative assumptions.

5. **Transfer / method choice.** A web company cannot randomise a feature and suspects user motivation confounds feature use and retention. It logs whether users open a specific screen that the feature always leads to. (a) When could front-door adjustment be used? (b) How would you estimate it if relations are roughly linear? (c) What alternative would you consider if users can reach retention-relevant actions without the screen?
   *Answer:* (a) If the screen visit carries the whole effect of the feature on retention (condition i), motivation does not influence screen visits except through feature use (ii), and nothing else confounds screen visits and retention once feature use is accounted for (iii); every feature level must occur with every screen level (p(x, z) > 0, ECI p. 120). (b) Regress screen on feature (a), regress retention on screen and feature (b), effect ≈ a·b (P09 p. 117; Part C: 0.8011 × 1.5008 = 1.2024 vs naive 1.7040). (c) Then condition (i) fails (direct paths), and front door would miss the direct part (Part B: 0.35 vs 0.50); consider an instrument such as a randomised encouragement (`instrumental-variables`), a back-door set if motivation can be measured (`backdoor-adjustment`), or a sensitivity analysis (`confounding`).

## Chinese terminology

| English | Chinese | note |
|---|---|---|
| front-door criterion | 前门准则 | |
| front-door adjustment / formula | 前门调整 / 前门公式 | catalogue 前门调整 |
| back-door criterion / adjustment | 后门准则 / 后门调整 | |
| mediator | 中介变量 | as in `causal-graphs` |
| intercept (all directed paths) | 截断（所有有向路径） | |
| unobserved (latent) confounder | 未观测（潜在）混杂因素 | |
| do-calculus | do 演算 | catalogue `do-calculus` = Do 演算 |
| insertion/deletion of observations; action/observation exchange; insertion/deletion of actions | 观测的插入/删除；行动与观测的互换；行动的插入/删除 | |
| completeness (of do-calculus) | （do 演算的）完备性 | |
| identifiable | 可识别 | |
| single-world intervention graph | 单世界干预图（SWIG） | |
| mediating instrumental variable | 中介型工具变量 | P09's term |
| concomitant variable | 伴随变量 | |
| positivity | 正值性 | |
| tar deposits | 焦油沉积 | |
| genotype | 基因型 | |
| discussion / rejoinder (of a paper) | 讨论 / 作者答复 | |
| product of coefficients | 系数乘积 | |

## Pitfalls for the writer

- **Smoking–tar–cancer is a hypothetical illustration**, not evidence about smoking. Pearl reports no data; the U → craving premise is attributed by Pearl to "some" (the genotype hypothesis). Never write that the front-door analysis "showed" smoking causes cancer, and do not invent numbers for it. Our example's numbers are generic X, M, Y.
- **All three conditions are needed**; the missing direct arrow X → Y is only one of them (Pearl's rejoinder concedes his summary over-emphasised it). Part B shows two failure modes.
- **"Adjust for M" is not the front-door formula.** Simply adding the mediator to a regression gives +0.18 in Part A (wrong); the front-door formula averages over P(x′) in the inner sum.
- **Do-calculus completeness** is stated by ECI citing others; Pearl 1995 had it as an open question (p. 678). Don't attribute completeness to the 1995 paper.
- **HR's proof** needs well-defined counterfactuals Y^m under interventions on M; they mention alternative proofs we did not read.
- **The 1995 discussion**: Imbens & Rubin (p. 695) and Cox & Wermuth (pp. 688–689) are discussants; Pearl's reply on p. 708. Quote at most a short phrase (Cox & Wermuth's "exceptional" sentence is 14 words — fine as the article's single quote if wanted).
- **Linear product a·b** assumes linear, additive relations (P09 p. 117 states Gaussian zero-mean disturbances and additive interactions for the W3 example). b must be the slope of Y on Z *controlling for X*; the plain slope of Y on Z would be confounded via X ← U → Y.
- **Positivity** (p(x, z) > 0) — if treatment fully determines the mediator, the inner conditional P(y | x′, z) is undefined for some cells.
- Front-door is distinct from instrumental variables: the IV affects treatment, the front-door variable is affected by treatment. P09 calls W3 a "mediating instrumental variable" — explain that the name mixes the two ideas if used.
- All example numbers are synthetic.
