# instrumental-variables — research fact sheet (batch 017)

Catalogue: `instrumental-variables|工具变量|Instrumental variables` (causal group, `src/data/catalogue.txt` line 824).
Researched 2026-12-03 by a Claude research-and-writing subagent. Fact cutoff 2026-09-04. Newest source: Hernán & Robins PDF of 19 August 2026. Nothing time-sensitive.

## Scope

**This article answers:** what an instrument is (the three instrumental conditions: relevance, exclusion restriction, no shared causes with the outcome), why it can identify an effect despite unmeasured confounding, the Wald ratio and two-stage least squares (and why they coincide for one binary instrument), why the three conditions alone only give bounds, the two kinds of extra condition (homogeneity versus monotonicity), compliance types and the local average treatment effect (LATE, also CACE), weak instruments (wide intervals, bias amplification, finite-sample bias), violations of the exclusion restriction and of monotonicity (with Angrist–Imbens–Rubin's bias formulas), and how to judge a proposed instrument in observational data (draft lottery, quarter of birth, sibling sex, college proximity, Mendelian randomization, physician preference).

**Belongs to neighbours (link, do not re-teach):**
- `randomized-experiments` (published) — noncompliance, ITT vs as-treated vs per-protocol; its Part D already shows ITT / take-up = 5. One sentence + link.
- `confounding` (published) — what unmeasured confounding does; IV listed there as "swapping one assumption for another". Link.
- `potential-outcomes` (published) — notation, SUTVA. Link.
- `backdoor-adjustment` (published), `propensity-scores`, `inverse-probability-weighting` (published) — the adjustment approach IV replaces. Link.
- `linear-regression` (published) — OLS mechanics. Link.
- `causal-graphs` (published) — DAG reading of Z → A → Y with U. Link.
- `regression-discontinuity` (this batch, unpublished → inline code) — fuzzy RD is IV at a cutoff.
- `difference-in-differences` (unpublished → inline code) — another design that drops conditional exchangeability.

## Kind and level

- kind: `concept`
- level: `intermediate`

## Sources actually read

| id | what |
|---|---|
| `hernan-robins-what-if-2026-scoped-016` | What If (19 Aug 2026 PDF). Printed page = PDF − 9 (verified: Chapter 16 opener printed 209 = PDF 218). For this topic: Chapter 16 pp. 209–225 in full, including Technical Points 16.1–16.7, Fine Points 16.1–16.3 and margins. Existing ID reused unchanged. |
| `ding-first-course-2023-scoped-017` | Ding, *A First Course in Causal Inference*, arXiv v2. Printed page = PDF − 26. For this topic: Chapter 21 pp. 281–290 (§§21.1–21.4.2 opening) and §21.6 pp. 294–296; Chapter 23 pp. 315–326 (§§23.1–23.7); Chapter 24 opening p. 329. Existing ID reused unchanged. |
| `angrist-imbens-rubin-iv-1993-scoped-017` | J. D. Angrist, G. W. Imbens & D. B. Rubin, "Identification of Causal Effects Using Instrumental Variables", NBER Technical Paper No. 136, June 1993 (the working-paper version of the 1996 JASA article). Scanned PDF; read via OCR (tesseract) of PDF pp. 1–27 = title, abstract and printed pp. 1–25 (§§1–4 and the opening of §5). Printed page = PDF − 2. The JASA 1996 version (vol. 91, pp. 444–472, as cited by Imbens & Lemieux) was **not** read. |

Not read (cited only as reported): Imbens & Angrist 1994, AIR 1996 (JASA version), Wald 1940, Wright 1928/1934, Reiersøl 1941, Theil 1953, Basmann 1957, Bound–Jaeger–Baker 1995, Hearst–Newman–Hulley 1986, Angrist 1990, Angrist & Krueger 1991, Angrist & Evans 1998, Card 1993/1995, Balke & Pearl 1997, Manski 1990, Robins 1989/1994, Deaton 2010, Swanson & Hernán 2014, Staiger–Stock 1997 (not even cited by our sources for the F rule; HR give F < 10 as "a commonly used rule of thumb" without a citation in the text we read).

Abbreviations: HR = What If; D = Ding 2023 v2; AIR = Angrist, Imbens & Rubin 1993 NBER TP 136 (printed pages).

## Key claims

**The problem and the idea**
1. Adjustment methods (IP weighting, standardization, matching, stratification) need all confounders correctly measured; IV methods rest on a different set of assumptions that do not require measuring them. [HR ch. 16 opening p. 209; §16.1 p. 209]
2. Hernán & Robins' three instrumental conditions: (i) Z is associated with A; (ii) Z does not affect Y except through A; (iii) Z and Y share no causes. (i) is called the relevance condition and (ii) the exclusion restriction. [HR §16.1 p. 209; Technical Point 16.1 p. 210]
3. In a double-blind randomized trial with imperfect adherence, the assignment Z is an instrument for the treatment received A; (ii) could fail if participants are unblinded, for example by side effects. [HR §16.1 p. 209, margin]
4. Ding presents the experimental analogue: an encouragement design in which experimenters can only encourage, so the treatment received D differs from the assignment Z for some units (noncompliance). Reporting the effect of Z on Y is the intention-to-treat (ITT) analysis, justified by randomization but not answering the effect of treatment received. [D §21.1 pp. 281–282]
5. In observational studies a proposed instrument must be close to randomized (independent of the unmeasured confounder), must change the distribution of D, and must affect Y only through D. [D ch. 23 opening p. 315]
6. In the econometric view, a regressor D is endogenous when it is correlated with the error term ε (E(εD) ≠ 0), and then OLS is inconsistent; the linear IV model replaces this with E(εZ) = 0, which involves the unobservable ε and is generally untestable. [D §23.2 p. 318; §23.3 pp. 319–320]

**Estimation**
7. With a binary instrument, and under conditions (i)–(iii) plus a fourth condition, the usual IV estimand is (E[Y|Z=1] − E[Y|Z=0]) / (E[A|Z=1] − E[A|Z=0]); for a continuous instrument it is Cov(Y,Z)/Cov(A,Z). [HR §16.2 pp. 212–213 and margin p. 213]
8. In a trial the numerator is the ITT effect and the denominator measures adherence; the IV estimand inflates the ITT effect, and the inflation grows as adherence falls. [HR §16.2 p. 213]
9. The ratio of sample estimates is the Wald estimator (Wald 1940); two-stage least squares (fit A on Z, then Y on the fitted A) gives a numerically identical estimate. HR's smoking example: 0.1503 / 0.0627 = 2.4 kg, 95% CI −36.5 to 41.3. [HR §16.2 p. 213]
10. For a scalar instrument and treatment, β = cov(Z,Y)/cov(Z,D); with a binary Z this reduces to the Wald ratio, and with binary Z and D it recovers the complier average causal effect — "a key result" of Imbens & Angrist (1994) and AIR (1996), as Ding reports. [D Example 23.7 pp. 320–321]
11. Two-stage least squares (Theil 1953; Basmann 1957, per Ding) handles more instruments than treatments; identification needs at least as many instruments as endogenous regressors. Its standard error must use residuals computed with the actual D, not the fitted D̂, so the second-stage OLS's own robust variance is wrong. [D §23.5 pp. 321–323]
12. With one instrument and one treatment, indirect least squares (ratio of the two reduced-form coefficients) equals TSLS; the ratio form shows TSLS behaves poorly when the first-stage coefficient is near zero. [D §23.6.2 p. 324]
13. Ding's variance recipe for the Wald estimator: form adjusted outcomes A_i = Y_i − τ̂_c D_i, compute the Neyman-type variance of their difference in means, divide by τ̂_D²; the bootstrap is an alternative. [D §21.2.2 p. 285]
14. The Wald estimate is the ITT estimate multiplied by 1/τ̂_D > 1, and (under the null) its standard error grows by the same factor, so IV and ITT intervals agree on whether zero is covered. [D §21.2.2 p. 286]

**Why three conditions are not enough**
15. An instrument alone identifies only bounds on the average causal effect, typically wide and often including zero; under (ii) and marginal exchangeability the "natural bounds" have width Pr[A=1|Z=0] + Pr[A=0|Z=1]. [HR §16.1 p. 212; Technical Point 16.2 p. 212]
16. A fourth condition is needed. The oldest is a constant effect for everyone, which HR call scientifically implausible for most treatments; many early 2SLS analyses assumed it implicitly. Weaker homogeneity versions exist (no additive effect modification by Z, or by U, or zero covariance between effect modification and instrument strength). [HR §16.3 pp. 214–216]
17. Compliance types (principal strata) from the two potential treatments A^{z=1}, A^{z=0}: always-takers (1,1), never-takers (0,0), compliers (1,0), defiers (0,1); they are not identified for individuals. [HR §16.4 p. 217; D §21.2.1 p. 282]
18. Monotonicity means no defiers (A^{z=1} ≥ A^{z=0} for all). Under (i)–(iii) plus monotonicity the usual IV estimand equals the average effect in the compliers (CACE, a local average treatment effect, LATE), not the population average. [HR §16.4 p. 218 and margin p. 219; D §21.2.1 pp. 283–284, Definition 21.1]
19. Mechanism of the proof: the ITT effect is a weighted average over the four strata; it is zero for always- and never-takers (exclusion restriction), defiers are absent, so ITT = complier effect × complier share, and the complier share equals the first stage. [HR §16.4 p. 218; Technical Point 16.7 p. 224; D eqs. 21.1–21.4 pp. 282–284]
20. Monotonicity has a testable implication, pr(D=1|Z=1) ≥ pr(D=1|Z=0), but is much stronger than it; it holds by design under one-sided noncompliance (controls cannot get the treatment), and then the complier effect is the effect in the treated. [D §21.2.1 p. 283; HR §16.4 p. 219]
21. AIR's framework: SUTVA (Assumption 1), exclusion restriction (2), monotonicity (3, credited to Imbens & Angrist 1991), nonzero average effect of Z on D (4); an instrument is defined by Assumptions 2 and 4; Proposition 1: under 1–4 the IV estimand equals the local average treatment effect, for a group that cannot be identified from the data. [AIR pp. 10, 12, 17–19]
22. Without monotonicity the ITT can be zero even when the treatment helps everyone, if switchers-out offset switchers-in; AIR give a numerical example. [AIR pp. 14–17]
23. Criticisms of the complier effect (HR): compliers are unidentified and their share differs between instruments and studies, making the estimand hard to use for decisions; monotonicity is doubtful for multi-criteria instruments such as physician preference; with a surrogate binary instrument for a continuous causal instrument, the estimand is a hard-to-interpret weighted average; the four-strata partition needs deterministic counterfactuals and no interference. HR consider the approach promising in two-arm double-blind trials with all-or-nothing compliance. [HR §16.4 pp. 219–220]

**When it fails**
24. Only condition (i) can be checked in data; (ii) and (iii) cannot be verified, and falsification tests detect only a small subset of violations. [HR §16.1 pp. 210–211 and margin p. 211]
25. Weak instruments cause three problems: very wide confidence intervals; amplification of any bias from violating (ii) or (iii), because the small denominator inflates the numerator (in HR's example by about 15.9 = 1/0.0627); and finite-sample bias even for a valid instrument, which Bound, Jaeger & Baker (1995) documented (per HR). A purely random Z gives an undefined estimand but, in a finite sample, a small non-zero denominator and potentially large bias. [HR §16.5 pp. 220–221]
26. Two definitions of weak: substantively (small true Z–A association) and statistically (first-stage F below about 10); HR's smoking instrument had a 6% risk difference and F = 0.8, and nearby price cutoffs gave estimates 41.3, −40.9, −21.1, −12.8 kg. A strong instrument that slightly violates (ii) or (iii) may be preferable to a weaker, less invalid one. [HR §16.2 p. 214; Fine Point 16.2 p. 221; §16.5 p. 221]
27. Ding: when τ_D is near zero the ratio has finite-sample bias, a non-normal distribution and Wald intervals with poor coverage; τ̂_D can even be exactly zero, so the estimator's variance is infinite. Testing τ_c = 0 is equivalent to testing that the ITT effect is zero, which is robust to weak instruments; Fieller/Anderson–Rubin-type intervals invert tests of Y − bD on Z. [D §21.4 pp. 288–290; §23.6.3 p. 324]
28. AIR's sensitivity results: if Z has a direct effect H on Y (additive), the IV estimand equals the complier effect plus E[H]/E[D(1) − D(0)], so a stronger instrument makes it less sensitive; even with perfect compliance a direct effect contaminates a randomized comparison, which is why blinding and placebos are used. If defiers exist, the bias is λ times the difference between defier and complier effects, with λ = −Pr(defier)/E[D(1) − D(0)], and it is worse for weak instruments. [AIR §4.1 pp. 20–23; §4.2 pp. 23–25]
29. Other failure routes for (ii) and (iii): coarsening a multi-valued treatment into a binary one; confounding of Z and Y; selection bias from excluding units with some treatment values; balance checks on measured covariates can give false security; using many instruments makes violations more likely. [HR §16.5 pp. 221–222]
30. Compared with adjustment, minor violations of IV conditions can cause large biases in either direction, so an IV estimate can be more biased than an unadjusted one; standard IV suits settings with much unmeasured confounding, a binary time-fixed treatment and a strong causal instrument, and its typically wide intervals often limit its added value. [HR §16.6 p. 223]

**History and examples (all second-hand)**
31. AIR report that IV estimation originated in simultaneous-equations research by Wright (1928, 1934) and Reiersøl (1941), who appears to have coined the term. [AIR p. 5]
32. Draft lottery: in 1970–73 lottery numbers 1–365 were randomly assigned to birthdays of men born 1950–53; low numbers were about 15 percentage points more likely to serve and 0.09 points more likely to die of civilian causes in 1974–83, giving an IV figure AIR report as 0.0056. [AIR pp. 5–6] Ding lists the lottery (Hearst et al. 1986; Angrist 1990), quarter of birth (Angrist & Krueger 1991), sibling sex composition (Angrist & Evans 1998), college proximity (Card 1993, which Ding calls possibly a poor example because where families live is not random and may affect wages) and Mendelian randomization. [D §23.1 pp. 316–317] HR's Fine Point 16.1 groups candidate instruments into genetic factors, preference and access. [HR p. 211]
33. HR call the mid-1990s replacement of homogeneity by monotonicity "the salvation of IV methods" at the time; Imbens & Angrist (1994) proved the complier result. [HR §16.4 p. 219; Technical Point 16.7 p. 224]
34. Ding's re-analysis of Card's data: TSLS 0.132 (95% CI 0.026 to 0.237); the Fieller–Anderson–Rubin interval 0.028 to 0.282; similar because the instrument is not weak. [D §23.7 pp. 325–326]

## Equations (identical in both languages)

Wald / usual IV estimand:
$$\tau_{\mathrm{IV}}=\frac{E[Y\mid Z=1]-E[Y\mid Z=0]}{E[D\mid Z=1]-E[D\mid Z=0]}$$
ITT decomposition under exclusion and monotonicity:
$$E[Y\mid Z=1]-E[Y\mid Z=0]=\pi_c\,\tau_c,\qquad \pi_c=E[D\mid Z=1]-E[D\mid Z=0]$$
Complier effect (LATE):
$$\tau_c=E\left[Y(1)-Y(0)\mid D(1)=1,\,D(0)=0\right]$$
Linear-model form:
$$\beta_{\mathrm{IV}}=\frac{\operatorname{Cov}(Z,Y)}{\operatorname{Cov}(Z,D)}$$
Exclusion violation (AIR):
$$\tau_{\mathrm{IV}}=\tau_c+\frac{E[H]}{\pi_c}$$

Symbols: Z instrument (1 = encouraged/assigned); D treatment received (HR write A); Y outcome; D(z), Y(d) potential treatment and outcome; π_c complier share = first stage; τ_c complier average effect; H direct effect of Z on Y. Plain readings: (1) the effect of the instrument on the outcome divided by its effect on the treatment; (2) the instrument moves the outcome only through the compliers, so the ITT equals their share times their effect; (3) the average effect among people whose treatment the instrument actually switches; (4) the same ratio written with covariances; (5) any direct effect of the instrument is divided by the first stage, so a weak instrument magnifies it.

## Worked example (`example.py`, output in `example.stdout.txt`)

Original synthetic toy (numpy only), seed 1601, ~2.5 s. Units have an unmeasured confounder u ~ N(0,1); compliance type is set by the rank of u (top share always-takers, bottom share never-takers, the middle compliers, optionally some defiers); Z ~ Bernoulli(0.5); Y0 = 10 + 3u + N(0,1); effects 2 (compliers), 6 (always-takers), 1 (never-takers), 6 (defiers).

**Part A** (n = 100000; 20% always, 30% never, 50% compliers):
- true ATE **2.5000**, true LATE **2.0000**
- naive treated − untreated (OLS) **7.5940**
- ITT **1.0187**, first stage **0.5018**, Wald **2.0301**; TSLS **2.0301** (difference 9.2e-14)
- delta-method SE **0.0553**, 95% interval **[1.9216, 2.1385]**
- robust SE from the naive second stage **0.0638** vs with actual-D residuals **0.0553** (claim 11)

**Part B** (2000 studies, n = 2000 each):
- strong (50% compliers): median F **677.2**, median estimate **2.009**, IQR **[1.750, 2.274]**, share off by > 5: **0.000**; median naive **7.584**
- weak (4% compliers): median F **3.3**, median **2.230**, IQR **[−2.693, 4.931]**, share off by > 5: **0.326**; median naive **10.628**
- irrelevant (0% compliers): median F **0.5**, median **11.028**, IQR **[7.024, 15.618]**, share off by > 5: **0.835**, undefined (first stage exactly 0) **14**; median naive **10.828**

**Part C** (direct effect 0.2 of Z on Y, n = 400000, same sample with and without the direct effect):
- strong: first stage **0.4998**, Wald valid **2.0004**, with direct effect **2.4006**, shift **0.4001** = 0.2/first stage
- weak (10% compliers): first stage **0.1000**, Wald valid **2.0001**, with direct effect **3.9993**, shift **1.9993**

**Part D** (40% compliers, 10% defiers with effect 6, n = 400000):
- first stage **0.3010**, Wald **0.6869**, complier effect **2.0000**; population value (0.4·2 − 0.1·6)/(0.4 − 0.1) = **0.6667**

Writer: the "median F" uses the first-stage t-statistic squared (single binary instrument). The irrelevant-instrument median landing near the naive comparison is an observation from this toy (it follows from cov(Z,Y)/cov(Z,D) being driven by the same chance correlation with u); HR say only that the bias can be very large. Do not claim the weak-IV median is "biased toward OLS" as a general theorem from our sources; say "in this toy it drifts toward the naive comparison".

## Exercises (with worked answers)

1. **Understanding.** Why does a randomized offer let us estimate the effect of the treatment among compliers but not among always-takers?
   *Answer:* The offer changes nobody's treatment among always- and never-takers, so under the exclusion restriction it changes nothing about their outcomes; their ITT is zero and the data carry no contrast for them (HR p. 218; D pp. 283–284). Only compliers switch treatment with the offer. In Part A the Wald estimate 2.03 matches the compliers' 2.0, not the population's 2.5, which includes always-takers with effect 6.

2. **Hand calculation.** AIR report that men with low draft numbers were about 15 percentage points more likely to serve and about 0.09 percentage points more likely to die of civilian causes. (a) Compute the Wald estimate. (b) Under what assumptions is it the effect of service among compliers? (c) HR's smoking example has first stage 0.0627; by how much would a bias of 0.01 in the numerator be multiplied?
   *Answer:* (a) 0.0009/0.15 = 0.006, about 0.6 percentage points (AIR print 0.0056, presumably from unrounded inputs). (b) Random assignment of numbers, the lottery affecting mortality only through service, no men who would serve only with a high number (monotonicity), and a nonzero first stage (AIR pp. 10–19). (c) By 1/0.0627 ≈ 15.9, so 0.01 becomes about 0.16 (HR p. 221).

3. **Boundary / counterexample.** An encouragement letter randomly sent to half of the patients raises vaccination by 10 percentage points; the letter also contains health advice that directly improves outcomes by 0.2 units. What does the Wald estimate converge to? What changes if the letter raised vaccination by 50 points?
   *Answer:* By AIR's formula the estimand is the complier effect plus 0.2/0.10 = 2.0 (AIR pp. 21–22). Part C shows exactly this shift (1.9993 on the same sample). With a 50-point first stage the shift is 0.2/0.5 = 0.4 (Part C: 0.4001). A strong instrument does not remove the violation but shrinks its damage; randomization alone does not protect the exclusion restriction.

4. **Evidence judgment.** A study uses distance to the nearest specialist clinic as an instrument for surgery; the first-stage F is 4 and the IV estimate is three times the OLS estimate with a 95% interval from −1 to 7. What would you conclude?
   *Answer:* F = 4 is below the conventional threshold of 10 (HR p. 214), so the instrument is statistically weak: the Wald-type interval may have poor coverage and the point estimate can be biased (D p. 288; HR pp. 220–221). In Part B, with median F 3.3, a third of the estimates missed the truth by more than 5. Report a weak-instrument-robust test or interval (testing the reduced form; D pp. 288, 324). Even with a strong first stage, distance could affect outcomes directly or share causes with them (where people live), conditions that cannot be verified from data (HR pp. 210–211; Ding's comment on college proximity, p. 317).

5. **Transfer / method choice.** A hospital wants the average effect of a drug for all patients. Prescribing preference varies between doctors. Should it use physician preference as an instrument?
   *Answer:* Probably only as a secondary analysis. IV with a binary instrument estimates at best the effect among compliers, not the population average, unless a homogeneity condition holds (HR pp. 214–219). Physician preference is a surrogate for an unmeasured continuous preference, so the estimand may be a hard-to-interpret weighted average, and monotonicity is doubtful when doctors weigh several criteria (HR's diabetes / physically active example, p. 219). If the main confounders (severity, comorbidities) are well measured, adjustment methods (`backdoor-adjustment`, `propensity-scores`) target the population average under conditions that degrade more gracefully (HR p. 223). Use IV as a triangulation with different assumptions.

## Chinese terminology

| English | Chinese | note |
|---|---|---|
| instrumental variable, instrument | 工具变量 | catalogue title |
| relevance condition | 相关性条件 | |
| exclusion restriction | 排他性约束 | |
| independence / no shared causes | 工具与结果无共同原因（独立性条件） | |
| unmeasured confounder | 未测量的混杂因素 | as in `confounding` |
| endogenous / exogenous | 内生 / 外生 | |
| Wald estimator | Wald 估计量 | |
| two-stage least squares (2SLS / TSLS) | 两阶段最小二乘（2SLS） | |
| first stage / reduced form | 第一阶段 / 简约式 | |
| indirect least squares | 间接最小二乘 | |
| intention-to-treat (ITT) | 意向治疗效应（ITT） | as in `randomized-experiments` |
| encouragement design | 鼓励设计 | |
| noncompliance (one-/two-sided) | 不依从（单侧/双侧） | |
| compliance types / principal strata | 依从类型 / 主分层 | |
| complier, always-taker, never-taker, defier | 依从者、总是接受者、从不接受者、违抗者 | |
| monotonicity | 单调性 | |
| local average treatment effect (LATE), CACE | 局部平均处理效应（LATE）、依从者平均因果效应（CACE） | |
| homogeneity (effect) | （效应）同质性 | |
| bounds, natural bounds | 界、自然界 | partial identification 部分识别 |
| weak instrument | 弱工具变量 | |
| first-stage F statistic | 第一阶段 F 统计量 | |
| bias amplification | 偏倚放大 | |
| surrogate / causal instrument | 替代工具 / 因果工具 | |
| Mendelian randomization | 孟德尔随机化 | |
| draft lottery | 征兵抽签 | |
| delta method | delta 方法 | |

## Pitfalls for the writer

- **LATE is not the ATE.** Under monotonicity the Wald ratio is the compliers' effect; the population average needs homogeneity (HR §16.3). Part A: 2.03 vs ATE 2.5.
- **Only relevance is testable.** Do not say an instrument was "validated"; exclusion and independence are assumptions (HR pp. 210–211).
- **"F < 10" is a rule of thumb** (HR's phrase "commonly used rule of thumb"), not a theorem; we did not read Staiger–Stock.
- **Weak-IV bias toward OLS:** our sources do not state this as a theorem; Part B's drift is a toy observation.
- **AIR source is the 1993 working paper**, read by OCR; say "the 1993 working paper that became the 1996 JASA article". Draft-lottery numbers are AIR's rounded figures (0.15, 0.0009, 0.0056).
- **Historical attributions are second-hand** (Wright, Reiersøl, Wald, Theil, Basmann, Imbens–Angrist 1994, Bound–Jaeger–Baker).
- **Randomized Z does not guarantee exclusion** (unblinding, direct effects of a letter).
- **Monotonicity under one-sided noncompliance** gives the effect in the treated (HR p. 219); do not generalise to two-sided designs.
- The **TSLS standard error** must use actual-D residuals (D pp. 322–323); Part A shows 0.0638 vs 0.0553.
