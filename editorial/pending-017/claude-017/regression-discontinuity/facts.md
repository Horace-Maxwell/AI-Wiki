# regression-discontinuity — research fact sheet (batch 017)

Catalogue: `regression-discontinuity|断点回归|Regression discontinuity` (causal group, `src/data/catalogue.txt` line 826).
Researched 2026-12-03 by a Claude research-and-writing subagent. Fact cutoff 2026-09-04. Newest source: Hernán & Robins PDF of 19 August 2026. Nothing time-sensitive.

## Scope

**This article answers:** what a regression discontinuity (RD) design is (treatment switched on when a running variable crosses a known cutoff), why it identifies an effect at the cutoff under continuity even though overlap fails completely, the local-randomization reading (imprecise control over the running variable), estimation by local linear regression and why it beats a simple difference in means near the boundary, the bandwidth bias–variance trade-off and sensitivity analysis, validity checks (density of the running variable / manipulation, baseline covariates, placebo cutoffs), the fuzzy design as an instrumental-variable ratio at the cutoff, external validity (effect only at the cutoff), and history (Thistlethwaite & Campbell 1960; Hahn–Todd–van der Klaauw 2001 formalization; Lee 2008 local randomization).

**Belongs to neighbours (link, do not re-teach):**
- `instrumental-variables` (this batch, unpublished → inline code) — compliers, monotonicity, Wald ratio; fuzzy RD reuses them.
- `potential-outcomes`, `randomized-experiments`, `confounding` (published) — notation, randomization, why naive comparisons fail.
- `propensity-scores`, `inverse-probability-weighting` (published) — positivity/overlap; RD is the extreme case where it fails.
- `linear-regression`, `bias-variance` (published) — OLS and the generic trade-off.
- `difference-in-differences` (unpublished → inline code).

## Kind and level

- kind: `concept`
- level: `intermediate`

## Sources actually read

| id | what |
|---|---|
| `hernan-robins-what-if-2026-scoped-016` | What If (19 Aug 2026 PDF), printed = PDF − 9. For this topic: Fine Point 16.3 p. 225 (regression discontinuity design) in full; §16.6 margin p. 223 (RD and DiD also do without conditional exchangeability). Existing ID reused. |
| `ding-first-course-2023-scoped-017` | Ding, arXiv v2, printed = PDF − 26. For this topic: §20.2 pp. 269–276 (all of 20.2.1–20.2.5, Theorem 20.2, eqs. 20.5–20.6, Lee 2008 example, McCrary test); Chapter 24 pp. 329–332 (motivating examples, Theorem 24.1, bias–variance remark, local linear TSLS) and §24.4 pp. 336–337 (continuity vs local randomization perspectives). Existing ID reused. |
| `imbens-lemieux-rd-guide-2007-scoped-017` | G. Imbens & T. Lemieux, "Regression Discontinuity Designs: A Guide to Practice", NBER Working Paper 13039, April 2007 (prepared as the introduction to a Journal of Econometrics special issue). Read in full, bracketed pp. [1]–[30] (§§1–8), not the reference list. |
| `lee-lemieux-rd-economics-2009-scoped-017` | D. S. Lee & T. Lemieux, "Regression Discontinuity Designs in Economics", NBER Working Paper 14723, February 2009 (111 pp.). Read pp. 1–18 (introduction, §2.1–2.2, §3 opening, §3.1, §3.1.1, §3.2.1–3.2.2), §3.4.1 pp. 22–23 (fuzzy RD), §4.3.1 pp. 40–42 (local linear regression and bandwidth), §4.4.1 pp. 50–51 (histogram / McCrary), §4.6 pp. 55–57 (checklist). Not read: §§3.2.3–3.3, 3.4.2–3.5, 4.1–4.2, 4.3.2–4.3.4, 4.4.2–4.5, 5–7. The published journal version was not read. |

Not read (cited only as reported): Thistlethwaite & Campbell 1960, Hahn–Todd–van der Klaauw 2001, Lee 2008, McCrary 2008, Porter 2003, Ludwig & Miller 2005/2007, Fan & Gijbels 1996, Trochim 1984, Lee & Card 2008, Van der Klaauw 2002, Carpenter & Dobkin 2009, Angrist & Lavy 1999, Black 1999, Cattaneo et al. 2015, Cook 2008, Gelman–Imbens (not cited by our sources), Calonico–Cattaneo–Titiunik / rdrobust internals (Ding only shows its output).

Abbreviations: HR = What If; D = Ding; IL = Imbens & Lemieux 2007 (bracketed pages); LL = Lee & Lemieux 2009 (printed pages).

## Key claims

**Design and identification**
1. In an RD design, assignment is determined, fully or partly, by whether an observed covariate (the running, forcing or assignment variable) lies above a fixed threshold. [IL abstract; §2.1 pp. 2–3; D §20.2.2 p. 271]
2. Sharp RD: treatment is a deterministic function of the running variable, W = 1{X ≥ c}; fuzzy RD: the probability of treatment jumps at c by less than one. [IL §2.2 p. 3; §2.3 p. 7]
3. Such designs often arise from administrative rules that allocate resources transparently (examples: a law applying to firms with at least 15 employees, remedial summer school below a test cutoff, age-based discounts, Medicare eligibility by age). [IL §2.1 p. 3]
4. Under a deterministic rule, unconfoundedness holds trivially (no variation in treatment given X) but overlap fails completely: the propensity score is 0 below and 1 above the cutoff, so methods based on overlap do not apply. [D §20.2 p. 269; IL §2.2 pp. 4–5; HR Fine Point 16.3 p. 225]
5. Identification assumption: the conditional mean potential outcomes E[Y(1)|X=x] and E[Y(0)|X=x] are continuous in x (strictly, at c). Then the jump in E[Y|X] at c equals τ_SRD = E[Y(1) − Y(0) | X = c], a local average effect at the cutoff. [IL §2.2 pp. 4–6, Assumption 2.1; D §20.2.2 Theorem 20.2 pp. 271–272; LL §2.2 pp. 8–9]
6. Because no unit at X = c is observed untreated, some extrapolation is unavoidable, but in large samples it is arbitrarily small; the estimand is a difference of two regression functions at a point, so estimators converge at slower nonparametric rates. [IL §2.2 pp. 5–6]
7. HR's illustration: a scarce antiviral given only to patients aged 65 or over; under continuity and comparability of people just either side of 65, a jump in mean outcome at 65 can be attributed to treatment; the effect is for people near the threshold and can differ from the population average if age modifies the effect. [HR Fine Point 16.3 p. 225]
8. Lee & Lemieux: RD designs can be invalid if individuals can precisely manipulate the assignment variable; a discontinuous rule is not by itself sufficient and may even create incentives to sort. [LL §1 p. 2; §3.1 pp. 13–14]
9. Local randomization (Lee 2008, as reported by LL): if individuals have only imprecise control over X — the density of X given their characteristics is continuous at c — then all predetermined characteristics, observed and unobserved, have the same distribution just above and just below c, so treatment near c is "as good as" randomly assigned. [LL §1 pp. 2–3; §3.1.1 pp. 14–16]
10. LL's test-score illustration: if able students can guarantee a pass by checking answers, those just below the cutoff are not a valid comparison for those just above; if nobody can be sure of passing, landing on either side is luck and RD is credible. The key word is "precise", not "manipulate". [LL §3.1 pp. 13–14]
11. Consequences: the discontinuity identifies the effect, and the design is testable like an experiment — baseline covariates should not jump at c. [LL §3.2.1–3.2.2 p. 17]

**Estimation**
12. Estimation is a nonparametric regression at a boundary point; standard kernel (local constant) regression converges more slowly there. With a rectangular kernel the simple estimator is the difference of mean outcomes within h on each side. [IL §4.1 pp. 13–14]
13. That simple difference has bias approximately (h/2)(μ_r′(c) + μ_l′(c)), linear in h rather than of order h² as in interior estimation; since the running variable usually correlates with the outcome, this bias is likely relatively high. [IL §4.1 p. 14]
14. Local linear regression fits separate lines within h on each side (or one pooled regression with an interaction); its bias is of order h². Restricting both sides to a common slope lets treated observations affect the untreated prediction and vice versa. Ding shows the same estimator as the coefficient of Z in Y ~ {1, Z, X − x0, Z(X − x0)}. [IL §4.2 pp. 15–16; D §20.2.3 pp. 272–274]
15. More sophisticated kernels rarely make much difference; IL suggest a rectangular kernel with robustness checks across bandwidths. LL agree: a triangular kernel is optimal at the boundary (Fan & Gijbels), but re-estimating with a smaller bandwidth is a more transparent way to weight nearby points. [IL §4.2 p. 16; LL §4.3.1 pp. 40–41 and footnote 30]
16. Global polynomial fits are more sensitive to observations far from the cutoff; compact-support kernels rule out that sensitivity. [IL §4.1 p. 15] LL: nonparametric estimation is a complement, not a "solution", to functional-form problems; a regression with a very large bandwidth is the same statistic as a "parametric" fit. [LL §1 pp. 4–5]
17. Bandwidth trade-off: a larger bandwidth gives more precise estimates but a linear fit is less accurate over a wider range, biasing the estimate. [LL §4.3.1 p. 41; D §24.2 p. 332] The optimal bandwidth shrinks as N^(−1/5) (HTV), so it halves only when the sample grows 32-fold; undersmoothing (h ∝ N^(−δ), 1/5 < δ < 2/5) removes the asymptotic bias so least-squares standard errors are valid. [LL §4.3.1 p. 42; IL §4.2 p. 17]
18. IL propose cross-validation for the bandwidth (one-sided local linear predictions, optionally restricted to the inner quantiles, e.g. δ = 1/2), in the spirit of Ludwig & Miller. [IL §5 pp. 19–22] Ding prefers reporting estimates over a range of neighbourhoods as a sensitivity analysis and notes that rdrobust implements several choices. [D §20.2.3 p. 274; §24.2 p. 332]
19. Whatever the method, check sensitivity: report results for bandwidths twice/four times and half/a quarter of the chosen one; results that hinge on one bandwidth are less credible. [IL §7.5 p. 28]
20. Standard errors: ordinary robust least-squares standard errors on the observations within h (for fuzzy RD, robust TSLS standard errors). [IL §4.2 p. 16; §6.3 p. 25; §8 pp. 29–30]
21. Covariates rarely change identification; they can reduce small-sample bias when the window is wide and improve precision if correlated with outcomes. [IL §4.3 pp. 17–18]

**Validity checks**
22. Graphical analysis should be integral: binned mean outcomes against the running variable (bins not straddling the cutoff), covariates by bin, and the histogram of the running variable; if the basic plot shows no jump, more sophisticated analyses are unlikely to give credible significant results; jumps elsewhere comparable to the one at c undermine the interpretation. [IL §3 pp. 11–13] LL warn graphs can be constructed to suggest or hide effects. [LL §1 p. 4]
23. Two main concerns: other changes at the same cutoff (e.g. many programmes switch at age 65), and manipulation of the running variable (e.g. retaking a test, an admissions officer scoring just above). [IL §7 pp. 25–26; HR Fine Point 16.3 p. 225 gives the analogous ICU-at-65 and fake-age-documents examples]
24. Covariate test: estimate the "effect" on predetermined covariates; a discontinuity casts doubt on the design. [IL §7.1 p. 26; LL §3.2.2 p. 17; §4.6 item 5 p. 57]
25. Density test (McCrary 2008): a jump in the density of the running variable at c suggests sorting; it is partial — individual jumps up and down could offset — and McCrary notes estimates could remain unbiased despite manipulation, but only under other assumptions. [IL §7.2 p. 27; LL §3.2.2 p. 18; §4.4.1 pp. 50–51; D §20.2.5 p. 276]
26. Placebo cutoffs: test for jumps at points where none should exist, e.g. the median of the running variable on each side, using only that side's data. [IL §7.3 pp. 27–28]
27. Ding: the continuity condition may be violated (e.g. if mortality itself jumped at 21 for other reasons in the drinking-age example) and is hard to check empirically. [D §20.2.5 p. 276]

**Fuzzy RD and interpretation**
28. Fuzzy RD estimand: the jump in E[Y|X] divided by the jump in E[W|X] at c; Hahn, Todd & van der Klaauw (2001) interpreted it via IV: under monotonicity (and excludability) it is the average effect for compliers at X = c. [IL §2.3 pp. 7–8; LL §3.4.1 pp. 22–23; D Theorem 24.1 p. 331; HR Fine Point 16.3 p. 225]
29. With a uniform kernel and the same bandwidth for numerator and denominator, the fuzzy estimate equals TSLS with 1{X ≥ c} as the excluded instrument. [IL §4.4 pp. 18–19]
30. In a fuzzy design, comparing treated and untreated units at X = c (unconfoundedness) is likely wrong: treated units mix compliers and always-takers. [IL §2.4 pp. 9–10]
31. External validity: RD estimates the average effect only for units at X = c (and only for compliers in fuzzy RD); extrapolation needs strong assumptions, though the cutoff effect is relevant for questions about moving the threshold; RD may have relatively high internal validity. [IL §2.5 pp. 10–11; D §24.4 p. 337]
32. Ding presents two perspectives: continuity of conditional expectations (Hahn et al. 2001) and local randomization near the cutoff; both require choosing how local to be, and sensitivity analysis over h is sensible. [D §24.4 pp. 336–337]

**History and examples (second-hand)**
33. Thistlethwaite & Campbell (1960) introduced RD to study effects of merit awards (Certificate of Merit) assigned by a test-score cutoff; their analysis was mainly graphical. [D §20.2.1 pp. 269–270; LL §2.1 p. 6; IL abstract] HR and IL spell the first author "Thistlewaite"; Ding and LL "Thistlethwaite".
34. IL: few economists used RD until the late 1990s; then many studies applied it. [IL abstract; §1 p. 1] LL: Hahn et al. (2001) showed RD needs seemingly mild assumptions; RD inferences are seen as potentially more credible than typical natural-experiment strategies. [LL §1 p. 1]
35. Lee's incumbency example (US House, running variable = previous vote margin): Ding's rdrobust output gives a conventional estimate 0.0637 (CI 0.0422 to 0.0852) and robust bias-corrected 0.0594 (CI 0.0348 to 0.0839); estimates vary with h but the qualitative result holds. [D §20.2.4 pp. 274–275] Carpenter & Dobkin's drinking-age data show a mortality jump at 21, mainly motor-vehicle accidents. [D §20.2.1 p. 271]

## Equations (identical in both languages)

Sharp assignment:
$$D_i=\mathbf{1}\left[X_i\ge c\right]$$
Identification at the cutoff:
$$\tau_{\mathrm{SRD}}=E\left[Y(1)-Y(0)\mid X=c\right]=\lim_{x\downarrow c}E[Y\mid X=x]-\lim_{x\uparrow c}E[Y\mid X=x]$$
Local linear regression (rectangular kernel, bandwidth h):
$$\min_{\alpha,\beta,\tau,\gamma}\sum_{i:\,|X_i-c|\le h}\left(Y_i-\alpha-\beta(X_i-c)-\tau D_i-\gamma(X_i-c)D_i\right)^2$$
Bias of the simple difference in means within h:
$$\operatorname{bias}\approx\frac{h}{2}\left(\mu_r'(c)+\mu_l'(c)\right)$$
Fuzzy RD:
$$\tau_{\mathrm{FRD}}=\frac{\lim_{x\downarrow c}E[Y\mid X=x]-\lim_{x\uparrow c}E[Y\mid X=x]}{\lim_{x\downarrow c}E[D\mid X=x]-\lim_{x\uparrow c}E[D\mid X=x]}$$

Symbols: X running variable; c cutoff; D treatment; Y outcome; h bandwidth; μ_r, μ_l regression functions of Y on X right and left of c (μ′ slopes at c); τ the jump (effect at c). Plain readings: (1) treated exactly when the score reaches the cutoff; (2) the effect at the cutoff is the gap between the outcome curve's right and left limits; (3) fit a line on each side within h and read off the gap at c; (4) averaging within h without slopes is off by about half the bandwidth times the sum of slopes; (5) with partial take-up, divide the outcome jump by the take-up jump.

Note: claim 13's displayed formula is IL's p. 14 expression with a rectangular kernel (they write the right-side slope term with lim_{x↓c} ∂μ/∂x and left similarly, plus O(h²)). Ding writes the sharp design with Z = I(X ≥ x0); we use D and c throughout. In the local linear display we write |X_i − c| ≤ h for brevity; IL use c − h ≤ X_i ≤ c + h.

## Worked example (`example.py`, output in `example.stdout.txt`)

Original synthetic toy (numpy only), seeds 2008 and 2009, ~1 s. Running variable X ~ U(−1, 1), cutoff 0. Hidden ability a ~ N(0,1); baseline covariate w = a + N(0,1); untreated mean m0(x) = 1 + 2x − 3x²; effect τ(x) = 1.5 + 2x − 4x² (1.5 at the cutoff); Y0 = m0(X) + 0.5a + N(0, 0.5²). Robust (sandwich) SEs per side.

**Part A** (one sample, n = 4000):
- naive treated − untreated **3.1490**; average effect among treated **1.1648** (true effect at cutoff 1.5)
- local linear: h = 0.05 → **1.3775** (SE 0.2107, 185 units); 0.1 → **1.4475** (0.1489, 401); 0.2 → **1.4757** (0.1028, 818); 0.4 → **1.6211** (0.0738, 1623); 1.0 → **2.2343** (0.0546, 4000)

**Part B** (1000 samples): bias / sd / RMSE
- h 0.05: +0.0005 / 0.2069 / 0.2069
- h 0.1: +0.0095 / 0.1437 / 0.1440
- h 0.2: +0.0276 / 0.0983 / **0.1021** (smallest RMSE of the grid)
- h 0.4: +0.1088 / 0.0721 / 0.1305
- h 1.0: +0.6676 / 0.0551 / 0.6699
- Hand check: the right-side mean is 2.5 + 4x − 7x², left 1 + 2x − 3x²; a line fitted to kx² on [0, h] (or [−h, 0)) with uniform x has intercept −kh²/6, so the jump is biased by (7 − 3)h²/6 = 2h²/3: 0.0067, 0.0267, 0.1067, 0.6667 for h = 0.1, 0.2, 0.4, 1.0 (our derivation, not from a source).

**Part C** (checks on Part A sample, h = 0.2):
- placebo cutoffs −0.5 → **−0.0248** (SE 0.0999); +0.5 → **−0.0085** (SE 0.0944)
- jump in baseline covariate w **−0.2256** (SE 0.2042)
- counts [−0.1, 0): **199**; [0, 0.1): **202**

**Part D** (manipulation: units in [−0.1, 0) with a > 0 add 0.1 to their score; outcomes follow true score):
- moved **98**; counts **101** vs **300**
- h 0.1: estimate **1.9986** (SE 0.1557), jump in w **+0.9356**; h 0.2: **2.0717** (0.1065), w **+1.2268**; h 0.4: **1.8678** (0.0753), w **+0.6805**

**Part E** (fuzzy, n = 100000, take-up 20% below, 70% above, independent of ability; h = 0.2):
- jump in outcome **0.7509**, jump in take-up **0.5037**, ratio **1.4906** (SE 0.0402; delta method on Y − ratio·D, as in Ding §21.2.2)

Writer: Part A's single-sample estimates move with sampling noise; Part B is the honest comparison. Part D's units move deliberately; real manipulation can be subtler. The covariate jump in Part C (−0.23, about 1.1 SE) is noise.

## Exercises (with worked answers)

1. **Understanding.** In a sharp RD, unconfoundedness holds automatically. Why can't we just use matching or IP weighting?
   *Answer:* Because overlap fails completely: at every value of X the probability of treatment is 0 or 1, so there are no comparable treated and untreated units at the same X (D p. 269; IL pp. 4–5). RD replaces overlap with continuity of the potential-outcome means at the cutoff and compares limits from each side (D Theorem 20.2).

2. **Hand calculation.** In the toy, the treated mean is 2.5 + 4x − 7x² and the untreated mean is 1 + 2x − 3x². (a) What does the simple difference in means within h converge to, using IL's first-order formula? (b) What is the local linear bias, using the fact that a line fitted to kx² on [0, h] with uniform x has intercept −kh²/6? (c) Compare with Part B at h = 0.4.
   *Answer:* (a) True jump 1.5; slopes at 0 are 4 (right) and 2 (left); IL's formula gives bias ≈ (h/2)(4 + 2) = 3h, about 1.2 at h = 0.4 to first order (IL p. 14): the right-side average is pulled up by its positive slope and the left-side average is pulled down by its own. (b) Right intercept error −(−7)h²/6 = 7h²/6; left 3h²/6; jump bias 4h²/6 = 2h²/3, 0.1067 at h = 0.4. (c) Part B finds +0.1088 at h = 0.4, matching (b) within simulation noise; the local linear bias is an order of magnitude below the simple difference's.

3. **Boundary / counterexample.** A scholarship goes to students scoring at least 60. Students who score 58–59 may request a regrade, and motivated students do so more often. What would you expect to see, and is RD still valid?
   *Answer:* Precise sorting around the cutoff (LL pp. 13–14; IL p. 26). Expect a dip in the histogram just below 60 and a bump just above (McCrary test; IL p. 27; LL pp. 50–51), and a jump in predetermined characteristics such as prior grades (IL p. 26; LL p. 17). In Part D, 98 moved units turn counts of 199 and 202 into 101 and 300, the covariate jumps by about +1.2 and the estimate rises from about 1.5 to about 2.07. The design is not credible without further assumptions; a "donut" or other repair needs its own justification.

4. **Evidence judgment.** A paper reports an RD effect of 0.30 (SE 0.08) with bandwidth 5, but 0.05 (SE 0.15) with bandwidth 2.5 and 0.60 (SE 0.05) with bandwidth 10. How credible is the main result?
   *Answer:* Not very. IL recommend reporting estimates for half and twice the chosen bandwidth; results that depend critically on one choice are less credible (IL p. 28). The drift upward with h is the pattern of curvature bias seen in Part B (bias grows from +0.03 at h = 0.2 to +0.67 at h = 1). Ask for binned plots, placebo cutoffs and covariate tests (IL pp. 11–13, 26–28), and prefer the smaller-bandwidth estimate's message: the data near the cutoff do not clearly show an effect.

5. **Transfer / method choice.** A city gives a housing subsidy to families with income below 30,000, but only 40% of eligible families apply, and a few ineligible families get subsidies through another programme. The city wants the effect of receiving the subsidy. What design and estimand?
   *Answer:* A fuzzy RD: eligibility switches at 30,000 but receipt does not jump from 0 to 1 (IL p. 7; D pp. 329–330). Estimate the jump in outcomes and the jump in receipt with local linear regressions on the same bandwidth and take the ratio, which equals TSLS with eligibility as the instrument (IL pp. 18–19). Under monotonicity and exclusion at the cutoff it is the effect for compliers with income near 30,000 (IL p. 8; D Theorem 24.1) — not for all families. Check that other benefits do not also switch at 30,000 (IL p. 25) and that families cannot precisely report incomes just below it (LL pp. 13–14). Part E shows the ratio recovering 1.49 against 1.5 at the cutoff.

## Chinese terminology

| English | Chinese | note |
|---|---|---|
| regression discontinuity (design), RD/RDD | 断点回归（设计） | catalogue title |
| sharp / fuzzy RD | 精确断点回归 / 模糊断点回归 | |
| running (forcing, assignment) variable | 驱动变量（也称运行变量、分配变量） | |
| cutoff, threshold | 切点、阈值 | |
| continuity assumption | 连续性假设 | |
| overlap / positivity | 重叠 / 正值性 | as in `propensity-scores` |
| local randomization | 局部随机化 | |
| imprecise / precise control | 不精确控制 / 精确控制 | |
| manipulation, sorting, bunching | 操纵、自选排序、堆积 | |
| local linear regression | 局部线性回归 | |
| kernel (rectangular, triangular) | 核（矩形核、三角核） | |
| bandwidth | 带宽 | |
| bias–variance trade-off | 偏差–方差权衡 | as in `bias-variance` |
| undersmoothing | 欠平滑 | |
| cross-validation | 交叉验证 | |
| density test (McCrary) | 密度检验（McCrary 检验） | |
| placebo cutoff | 安慰剂切点 | |
| baseline (predetermined) covariate | 基线（预先确定的）协变量 | |
| local average treatment effect at the cutoff | 切点处的局部平均处理效应 | |
| external / internal validity | 外部效度 / 内部效度 | |
| binned scatter / bin | 分箱均值图 / 箱 | |
| robust standard error | 稳健标准误 | |

## Pitfalls for the writer

- **The effect is at the cutoff.** Do not write that RD estimates the ATE; Part A's average effect among the treated (1.16) differs from 1.5.
- **"As good as randomized" needs imprecise control** (LL); the discontinuous rule alone is not enough.
- **Density and covariate tests are partial**: passing them does not prove validity (LL p. 18).
- **Local linear is not assumption-free**: it has its own bias (order h²); LL say nonparametric is a complement, not a solution.
- **Bandwidth rates (N^(−1/5), undersmoothing) are asymptotic thought experiments** and do not pick h in a given sample (LL p. 42).
- **Fuzzy RD needs monotonicity and exclusion at the cutoff** (HTV via IL and LL); its estimand is compliers at c.
- **Historical claims are second-hand** (Thistlethwaite–Campbell, HTV, Lee 2008, McCrary 2008).
- The bias formulas in Exercise 2 (b) are our own derivation; (a) is IL's first-order approximation.
- Imbens & Lemieux is cited as the 2007 NBER working paper; the 2008 journal article was not read. Same for Lee & Lemieux (2009 WP; journal version 2010 not read).
