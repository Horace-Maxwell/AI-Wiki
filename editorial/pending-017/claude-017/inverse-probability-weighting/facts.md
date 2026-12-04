# inverse-probability-weighting — research fact sheet (batch 017)

Catalogue: `inverse-probability-weighting|逆概率加权|Inverse probability weighting` (causal group, `src/data/catalogue.txt` line 822).
Researched 2026-12-03 by a Claude research-and-writing subagent. Fact cutoff 2026-09-04. Sources 2011–2026 plus Owen's chapter (2009–2018 draft); nothing time-sensitive.

## Scope

**This article answers:** how inverse probability (IP) weighting estimates a causal effect from observational data by weighting each person by 1 / P(received treatment | L), the pseudo-population idea, why it equals standardization (the back-door formula) under positivity, the Horvitz–Thompson and Hajek (self-normalized) estimators, stabilized weights, ATT weights, estimating weights with a logistic model, checking the weights (mean of stabilized weights near 1, range, effective sample size, weighted balance), extreme weights and positivity, and truncation as a bias–variance choice. Variance estimation (robust/bootstrap) is mentioned briefly.

**Belongs to neighbours (link, do not re-teach):**
- `propensity-scores` (this batch, sibling) — the score itself, balancing property, matching/stratification. IPW article uses the score as an input.
- `backdoor-adjustment`, `confounding`, `causal-inference` (published) — which covariates; standardization formula; exchangeability/positivity/consistency.
- `importance-sampling` (published) — the same reweighting idea in Monte Carlo; Owen's ESS and self-normalization. One paragraph of connection.
- `sampling-bias` (published) — Horvitz–Thompson weighting for unequal sampling; it owns the aliases "Horvitz-Thompson" and "逆概率加权", so this topic's aliases must avoid both.
- `collider-bias` (published) — IP weighting for selection bias; mention only.
- `logistic-regression` (published) — fitting the weight model.
- `doubly-robust-estimation`, `potential-outcomes` (batch 017, unpublished) — inline code only.

## Kind and level

- kind: `concept`
- level: `intermediate`

## Sources actually read

| id | what |
|---|---|
| `hernan-robins-what-if-2026-scoped-016` | Hernán & Robins, *What If*, online PDF 19 Aug 2026 (existing repo row reused unchanged; printed page = PDF page − 9). For this topic read §2.4 pp. 20–24 (tree example, pseudo-population, Technical Point 2.2 formal definition and proof), Technical Point 2.3 p. 25 (equivalence of IP weighting and standardization), §3.3 pp. 32–33 (positivity), Chapter 12 opening and §12.1–12.3 pp. 163–169 (NHEFS example, IP weights via logistic model, Technical Point 12.1 Horvitz–Thompson vs Hajek, robust/bootstrap variance, stabilized weights, Fine Point 12.2 checking positivity), §12.4 pp. 169–171 (marginal structural models, continuous treatments, margin on research into more stable weights). NOT read for this topic: §12.5–12.6, Technical Points 12.2–12.3, chapters 13–14, Part III. |
| `austin-propensity-intro-2011-scoped-017` | Austin, *Multivariate Behavioral Research* 46(3): 399–424 (2011), PMC3144483 — full body text read (shared row with `propensity-scores`; cited by section heading). For this topic: "Inverse Probability of Treatment Weighting", "Comparison of the Different Propensity Score Methods", "Balance Diagnostics". |
| `austin-stuart-iptw-2015-scoped-017` | P. C. Austin & E. A. Stuart, "Moving towards best practice when using inverse probability of treatment weighting (IPTW) using the propensity score to estimate causal treatment effects in observational studies", *Statistics in Medicine* 34(28): 3661–3679 (2015), DOI 10.1002/sim.6607, PMC4626409, CC BY-NC-ND 4.0. Read the full body text via Europe PMC full-text XML (no page numbers; cited by section number): §2.1–2.2 (estimands, ATE/ATT/stabilized weights, large weights, truncation at percentiles, variance estimation), §4.1–4.2 (weighted balance diagnostics, positivity diagnostics with stabilized weights), §5.1–5.2 (beta-blocker example: stabilized weights mean 1.002, SD 0.29, range 0.353–4.656 for the simple model), discussion. Formula images not visible; reference list not read. |
| `owen-importance-sampling-ch9` | A. B. Owen, *Monte Carlo theory, methods and examples*, Chapter 9 PDF (existing repo row reused unchanged). For this topic read §9.1 pp. 4–5 (estimate (9.3), Theorem 9.1 unbiasedness and support condition), §9.2 pp. 8–9 (self-normalized estimate (9.6)–(9.7), Theorem 9.2 consistency, stronger support condition), §9.3 p. 11 (effective sample size (9.13)–(9.15), caveat that the threshold is application specific, variance estimate shares the bad weights). |

Not read (cite only "as cited by"): Horvitz & Thompson 1952 (via HR p. 22 margin and Technical Point 12.1); Hájek 1971 (via HR TP 12.1); Rosenbaum 1987 (via A11); Robins, Hernán & Brumback 2000 (stabilized weights, via A11); Cole & Hernán 2008 (truncation, via AS15); Lunceford & Davidian 2004; Joffe et al. 2004; Hernán & Robins 2006a (via HR p. 168 margin); Kish (ESS name — Owen does not attribute it, so do not name Kish).

## Key claims

Abbreviations: HR = `hernan-robins-what-if-2026-scoped-016` (printed pages); A11 = `austin-propensity-intro-2011-scoped-017`; AS15 = `austin-stuart-iptw-2015-scoped-017`; OW = `owen-importance-sampling-ch9`.

**Idea and identification**
1. IP weighting weights each individual by the inverse of the conditional probability of receiving the treatment level she actually received, W = 1 / f(A | L): 1/Pr[A=1|L] for the treated, 1/Pr[A=0|L] for the untreated. [HR §2.4 pp. 22–23, Technical Point 2.2 p. 23; §12.2 p. 165; A11 "Inverse Probability of Treatment Weighting"; AS15 §2.2]
2. HR's tree example: 4 untreated individuals with L = 0 (probability of being untreated 0.5) each get weight 2 and stand for 8; 9 treated with L = 1 (probability 0.75) each get 1.33. [HR pp. 22–23]
3. The weighted data form a pseudo-population about twice the original size (mean nonstabilized weight 2) in which L and A are independent; under conditional exchangeability, association is causation in the pseudo-population. [HR pp. 22, 164–165, 167]
4. The pseudo-population mean E_ps[Y | A = a] equals E[I(A=a) Y / Pr(A=a | L)]; proof in Technical Point 2.2. [HR p. 23]
5. Under positivity, the IP weighted mean equals the standardized mean Σ_l E[Y | A=a, L=l] Pr[L=l]; with conditional exchangeability and consistency both equal E[Y^a]. IP weighting and standardization are mathematically equivalent; IP weighting uses Pr[A | L], standardization uses Pr[L] and E[Y | A, L]. [HR Technical Point 2.3 p. 25; p. 23]
6. These pseudo-population properties hold even if exchangeability fails; exchangeability is what gives them a causal reading. [HR §12.2 pp. 164–165]
7. IP weighted estimators were proposed by Horvitz and Thompson (1952) for surveys with unequal sampling probabilities. [HR p. 22 margin] Rosenbaum (1987) proposed IPTW as model-based direct standardization (as cited). [A11 IPTW section]
8. Positivity: Pr[A = a | L = l] > 0 for all l with Pr[L = l] ≠ 0 in the population of interest, and only for the L needed for exchangeability. Without it, the IP weighted and standardized risks are not well defined. [HR §3.3 pp. 32–33]

**Estimation**
9. With many covariates, Pr[A = 1 | L] cannot be estimated by counting within strata (HR: over 2 million branches for 9 confounders, 1566 people); a logistic model is used. Pr[A = 1 | L] is the propensity score. [HR §12.2 p. 165 and margin]
10. HR's NHEFS example (smoking cessation and weight gain): unadjusted difference 2.5 kg; IP weighted estimate 3.4 kg (conservative 95 % CI 2.4–4.5); nonstabilized weights ranged 1.05–16.7 with mean 2.00. [HR §12.1–12.2 pp. 163–166]
11. Horvitz–Thompson estimator: the sample average of I(A=a)Y / f(A|L); HR's weighted least-squares fit gives instead the Hajek estimator, the ratio of the sample averages of I(A=a)Y/f(A|L) and I(A=a)/f(A|L). The Hajek estimator is preferred in practice: unlike Horvitz–Thompson it is guaranteed to lie in [0, 1] for a binary outcome even with an estimated (possibly misspecified) f(A|L). [HR Technical Point 12.1 p. 166]
12. Without positivity, the Hajek contrast estimates an effect restricted to covariate values where each treatment is possible, so it lacks a causal interpretation for the whole population. [HR Technical Point 12.1 p. 166]
13. Self-normalized estimation (Owen): ratio estimate Σ f w / Σ w, consistent (Theorem 9.2) but needs q > 0 wherever p > 0; the plain estimate (9.3) is unbiased when q > 0 wherever f p ≠ 0 (Theorem 9.1). [OW pp. 5, 8–9]
14. Variance: the weighting must be accounted for — analytic estimator, nonparametric bootstrap, or the robust (sandwich) estimator, which gives conservative intervals. [HR p. 166; AS15 §2.2; A11 IPTW section]

**Stabilized and ATT weights**
15. Any weights p / f(A|L) with 0 < p ≤ 1 give the same estimate; stabilized weights SW = f(A) / f(A|L) use Pr[A=1] for the treated and Pr[A=0] for the untreated; their mean is expected to be 1 (the pseudo-population has the original size). [HR §12.3 pp. 167–168]
16. In NHEFS stabilized weights ranged 0.33–4.30 (mean 1.00) vs 1.05–16.7 nonstabilized; both gave 3.4 kg. Stabilized weights typically give narrower intervals only when the weighted model is not saturated (e.g. continuous or time-varying treatment). [HR pp. 167–168]
17. One should check that estimated stabilized weights have mean 1; deviations indicate model misspecification or (near-)violations of positivity. [HR p. 168 margin; AS15 §4.2] AS15's example: mean 1.002, SD 0.29, range 0.353–4.656 (simple model); 1.001, 0.30, 0.361–3.793 (spline model). [AS15 §5.2.1]
18. ATT weights: treated get 1, untreated get e/(1 − e); the treated sample is the reference population. [AS15 §2.2] HR: the effect in the treated can be estimated with numerator Pr[A=1|L]. [HR p. 167 margin]

**Extreme weights, positivity checks, truncation**
19. Treated units with very low scores, or untreated with scores near 1, get very large weights, which increase the variability of the estimate. [AS15 §2.2; A11 IPTW section]
20. Structural vs random positivity violations: structural zeros (people who cannot be treated) restrict inference to strata where positivity holds; random zeros are smoothed over by the parametric model, which effectively assumes random non-positivity. [HR Fine Point 12.2 p. 169]
21. Truncation: weights above a threshold are set to the threshold, often the 1st and 99th percentiles. [AS15 §2.2, citing Cole & Hernán 2008, not read] It trades bias for variance (our own framing; AS15's text does not quantify the bias).
22. Weighting and covariate adjustment may be more sensitive to a misspecified score model than matching or stratification. [A11 "Comparison of the Different Propensity Score Methods"; AS15 discussion]
23. Balance should be checked in the weighted sample using weighted means/variances and standardized differences; higher moments and interactions, and graphical comparisons, too. [AS15 §4.1; A11 "Balance Diagnostics"] Only about 10 % of reviewed IPTW studies reported examining the weight distribution. [AS15 discussion]
24. Effective sample size: n_e = (Σ w_i)² / Σ w_i², the number of equally weighted observations giving the same variance for a weighted mean of i.i.d. variables; very unequal weights mean effectively few observations; the alarm threshold is application specific; the variance estimate uses the same weights and can mask the problem. [OW §9.3 p. 11]
25. For continuous treatments IP weighting needs a conditional density f(A|L), which is hard to estimate; estimates can be very sensitive to that model. [HR §12.4 pp. 170–171]
26. The weighted outcome model E[Y|A] = θ0 + θ1A fitted in the pseudo-population estimates the parameter of a marginal structural model E[Y^a] = β0 + β1a. [HR §12.4 pp. 169–170]

## Equations (identical in both languages)

1. $$W=\frac{A}{e(L)}+\frac{1-A}{1-e(L)}$$
   Reading: treated units are weighted by one over their probability of treatment, untreated by one over their probability of no treatment.
2. $$E[Y^{a}]=E\left[\frac{I(A=a)\,Y}{P(A=a\mid L)}\right]=\sum_{l}E[Y\mid A=a,L=l]\,P(L=l)$$
   Reading: under exchangeability, positivity and consistency the weighted mean equals the standardized mean.
3. $$\hat\mu_1^{\mathrm{HT}}=\frac{1}{n}\sum_{i=1}^{n}\frac{A_iY_i}{\hat e(L_i)}$$
4. $$\hat\mu_1^{\mathrm{H}}=\frac{\sum_{i=1}^{n}A_iY_i/\hat e(L_i)}{\sum_{i=1}^{n}A_i/\hat e(L_i)}$$
   Reading: Hajek divides by the sum of the weights instead of n.
5. $$SW=\frac{P(A)}{P(A\mid L)}$$
6. $$W^{\mathrm{ATT}}=A+\frac{(1-A)\,e(L)}{1-e(L)}$$
7. $$n_{\mathrm{eff}}=\frac{\left(\sum_{i}w_i\right)^2}{\sum_{i}w_i^2}$$

## Worked example (`example.py`, output in `example.stdout.txt`)

Original synthetic data, numpy only, seed 1952, about 1.8 s with the pinned interpreter. L1 ~ N(0,1), L2 ~ Bernoulli(0.5); logit e = −0.5 + s(1.0 L1 + 0.8 L2); effect τ = 1 + L2 (true ATE 1.5); Y = 5 + 2 L1 + 1.5 L2 + Aτ + N(0,1). Propensity model: logistic regression on (1, L1, L2) fitted by Newton–Raphson — correctly specified.

**Part A (one data set, n = 2000, s = 1):**
- fitted coefficients −0.469, 1.039, 0.726; 979 treated, 1021 untreated; sample mean of τ 1.514; true sample ATT 1.591.
- naive **3.519**; Horvitz–Thompson **1.716**; Hajek **1.648**; Hajek with stabilized weights **1.648** (identical, as HR §12.3 says for a saturated model).
- adding 100 to every Y: Horvitz–Thompson **2.842**, Hajek **1.648** (HT shifts by 100 × (2003.7 − 1981.2)/2000 ≈ 1.125 because the weight sums are not exactly n; our own derivation).
- ATT weights estimate **1.777** vs true 1.591 (one data set; Part B shows it is centred).
- W: min **1.01**, max **12.64**, mean **1.992**; weight sums treated **2003.7**, untreated **1981.2** (each ≈ n = 2000). SW: min **0.51**, max **6.19**, mean **0.996**.
- ESS: treated **715 of 979**, untreated **785 of 1021**.
- SMD unweighted → weighted: L1 **+0.914 → +0.030**, L2 **+0.305 → +0.007**.

**Part B (400 data sets of n = 2000 per setting; true ATE 1.5):**

| setting | median max W | median ESS share (T / U) | median min(e, 1−e) |
|---|---|---|---|
| moderate (s = 1.0) | 18.3 | 0.72 / 0.74 | 0.0219 |
| poor (s = 2.5) | 111.9 | 0.26 / 0.18 | 0.0001 |

| estimator | moderate: mean, bias, sd, RMSE | poor: mean, bias, sd, RMSE |
|---|---|---|
| Horvitz–Thompson | 1.491, −0.009, 0.131, 0.131 | 1.503, +0.003, 1.541, 1.541 |
| Hajek | 1.503, +0.003, 0.091, 0.091 | 1.598, +0.098, 0.550, 0.559 |
| Hajek, W truncated at 1st/99th pct | 1.652, +0.152, 0.073, 0.168 | 2.379, +0.879, 0.131, 0.888 |
| Hajek, W truncated at 5th/95th pct | 1.931, +0.431, 0.070, 0.437 | 3.020, +1.520, 0.108, 1.524 |

ATT weighting, error vs each data set's true ATT: moderate mean −0.008, sd 0.116; poor mean +0.119, sd 0.535.

Readings: Hajek beats HT on spread (0.091 vs 0.131; 0.550 vs 1.541). Poor overlap multiplies Hajek's sd by about 6 and cuts ESS to about a fifth to a quarter. Truncation lowers the sd in both settings but adds more bias than it removes variance here, so RMSE gets worse (0.091 → 0.168 → 0.437; 0.559 → 0.888 → 1.524). This is one design with strong confounding through L1 (outcome coefficient 2); with weaker confounding or noisier outcomes the trade-off can come out differently — the example does not show that case. Monte Carlo standard error of a bias is sd/√400: 0.005 (Hajek, moderate), 0.028 (Hajek, poor) — so Hajek's +0.098 under poor overlap is a real finite-sample bias (about 3.6 standard errors), HT's +0.003 is not distinguishable from 0 (SE 0.077). Truncation is applied to the pooled weights at the given percentiles; it is an analyst's choice, not a rule from the sources.

## Exercises (with worked answers)

1. **Understanding.** Why does an untreated person get weight 1/(1 − e(L)) and not 1/e(L)? What does the pseudo-population look like?
   *Answer:* The weight is one over the probability of the treatment actually received (HR p. 23): for an untreated person that is P(A=0 | L) = 1 − e(L). Each person stands for themselves plus similar people who received the other treatment; the pseudo-population has every covariate pattern represented in both arms in proportion to P(L), about twice the size (mean W ≈ 2; in Part A 1.992, sums 2003.7 and 1981.2 ≈ n).

2. **Hand calculation.** Stratum L = 0: 40 people, 10 treated; L = 1: 60 people, 45 treated. Mean outcomes: L = 0 treated 4, untreated 2; L = 1 treated 8, untreated 5. Compute IP weights, the IP-weighted means and effect, the standardized effect, the naive difference, the stabilized weights and their sum, and the treated-arm ESS.
   *Answer:* e(0) = 0.25, e(1) = 0.75. Weights: L0 treated 4, untreated 1/0.75 = 4/3; L1 treated 4/3, untreated 4. Pseudo-treated: 10·4 = 40 at 4 and 45·4/3 = 60 at 8 → mean (160 + 480)/100 = 6.4. Pseudo-untreated: 30·4/3 = 40 at 2 and 15·4 = 60 at 5 → (80 + 300)/100 = 3.8. Effect 2.6. Standardization: 0.4·(4−2) + 0.6·(8−5) = 2.6 (same, HR TP 2.3). Naive: treated (40 + 360)/55 = 7.273; untreated (60 + 75)/45 = 3.0; 4.273. P(A=1) = 0.55: SW = 2.2 (L0 treated), 0.733 (L1 treated), 0.6 (L0 untreated), 1.8 (L1 untreated); sum 22 + 33 + 18 + 27 = 100 = n. Treated ESS: (40 + 60)² / (10·16 + 45·16/9) = 10000/240 ≈ 41.7 of 55.

3. **Boundary / counterexample.** In one stratum every person is treated (e = 1). What happens to IPW, and why does truncating the weights not fix it?
   *Answer:* Untreated weight 1/(1 − e) is undefined and no untreated person from that stratum exists to stand in; positivity fails (HR §3.3). The Hajek contrast then estimates the effect only over covariate values where both treatments occur (HR TP 12.1); a parametric model may smooth over random zeros, which assumes random, not structural, non-positivity (Fine Point 12.2). Truncation changes weights of people who exist; it cannot create information about people who do not, and it adds bias (Part B: +0.879 under poor overlap with 1/99 truncation).

4. **Evidence judgment.** A study reports stabilized weights with mean 1.00, max 4.3, and weighted SMDs < 0.05. Another reports nonstabilized weights up to 900 and an ESS of 6 % of the control group. Which estimate do you trust more, and what can neither diagnostic show?
   *Answer:* The first passes the checks HR (p. 168) and AS15 (§4.2) recommend; the second has near-violations of positivity, and its estimate leans on a few people (Owen §9.3; Part B poor overlap: ESS share 0.18 and sd 0.550 vs 0.091). Neither diagnostic shows that the measured L are enough for exchangeability, nor that the score model is correct beyond the balance checked.

5. **Transfer / method choice.** Poor overlap, as in Part B (s = 2.5). Options: plain Hajek, truncated weights, ATT weights, restrict the population. Which would you report?
   *Answer:* Plain Hajek has RMSE 0.559 with a finite-sample bias of +0.098; truncation at 1/99 pct gives 0.888 because of +0.879 bias. If the question can be the effect in the treated, ATT weights avoid the 1/e weights of treated people with tiny scores but still have sd 0.535 here. HR (p. 205, in the propensity-score chapter) prefer restricting on real covariates and stating the population; report weight diagnostics (max weight, ESS, SW mean) with any estimate. Combining weights with an outcome model (`doubly-robust-estimation`) is a further option, not covered here.

## Chinese terminology

| English | Chinese | note |
|---|---|---|
| inverse probability weighting (IP weighting, IPW) | 逆概率加权（IP 加权，IPW） | catalogue name; alias owned by sampling-bias |
| inverse probability of treatment weighting (IPTW) | 处理逆概率加权（IPTW） | |
| IP weight | 逆概率权重 | |
| pseudo-population | 伪总体 | |
| nonstabilized / stabilized weights | 非稳定化权重 / 稳定化权重 | |
| Horvitz–Thompson estimator | 霍维茨–汤普森估计量 | sampling-bias uses Horvitz-Thompson in Latin; give both |
| Hajek estimator | Hajek 估计量（自归一化） | |
| self-normalized | 自归一化 | as in importance-sampling |
| standardization | 标准化 | as in backdoor-adjustment |
| effective sample size | 有效样本量 | as in importance-sampling |
| truncation (of weights) | （权重）截断 | sampling-bias uses 截断权重 |
| positivity; structural / random violation | 正值性；结构性 / 随机性违背 | |
| marginal structural model | 边际结构模型 | |
| robust (sandwich) variance | 稳健（三明治）方差 | |
| bootstrap | 自助法 | |
| root mean squared error | 均方根误差 | |
| Monte Carlo | 蒙特卡洛 | |

## Pitfalls for the writer

- "Unbiased" for HT holds with known e; with estimated e both estimators are consistent under a correct model, not exactly unbiased. Part B's HT near-zero bias is an empirical result.
- Hajek ≡ stabilized-weight estimate here because the weighted model for a binary treatment is saturated (HR p. 168). Do not claim stabilized weights always change the point estimate or always narrow intervals.
- Truncation: AS15 describe it and cite Cole & Hernán; the bias–variance framing and the numbers are ours. Do not say truncation is recommended or that it always helps or always hurts.
- The +100 shift result is our own derivation from the estimator definitions; HR's stated reason for preferring Hajek is the [0,1] range for binary outcomes.
- ESS formula is Owen's (9.13); do not attribute it to Kish (not in the read text).
- IPW needs the same assumptions as standardization: exchangeability, positivity, consistency, plus a correct weight model. Weighted balance checks only measured covariates.
- The HR NHEFS numbers are real-data results quoted from the book; our numbers are synthetic.
- Owen's chapter is a draft "do not distribute" PDF hosted by the author; cite, do not quote at length.
