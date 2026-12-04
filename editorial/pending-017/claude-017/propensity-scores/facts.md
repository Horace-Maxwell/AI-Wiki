# propensity-scores — research fact sheet (batch 017)

Catalogue: `propensity-scores|倾向评分|Propensity scores` (causal group, `src/data/catalogue.txt` line 821).
Researched 2026-12-03 by a Claude research-and-writing subagent. Fact cutoff 2026-09-04. Sources 1983–2026 (online book PDF dated 19 August 2026); nothing time-sensitive.

## Scope

**This article answers:** what the propensity score is (probability of treatment given measured covariates), why a single number can stand in for many covariates (balancing property; Rosenbaum and Rubin's Theorems 1–4), what assumptions make it work (strong ignorability = conditional exchangeability + positivity), how it is estimated (usually logistic regression), the four ways to use it (stratification/subclassification, matching, inverse probability weighting, covariate adjustment), which estimand each targets (stratification with population weights → ATE; matching treated units → ATT or a hard-to-describe matched subset), how to check balance (standardized mean differences, not p-values or the c-statistic), overlap/positivity problems, and the limits (only measured covariates; propensity model is a nuisance model; predicting treatment well is not the goal).

**Belongs to neighbours (link, do not re-teach):**
- `confounding` (published) — what confounding is; this article assumes it.
- `backdoor-adjustment` (published) — which covariates to adjust for; the propensity score is a way to estimate the same adjustment once the set is chosen. Pearl's warning that propensity scores cannot fix a bad set is already there.
- `causal-inference` (published) — potential outcomes notation, exchangeability, positivity, consistency.
- `logistic-regression` (published) — how the model is fitted.
- `inverse-probability-weighting` (this batch, sibling) — the weighting use of the score in depth (Horvitz–Thompson, Hajek, stabilized weights, truncation, ESS). Here: one paragraph and a pointer.
- `potential-outcomes`, `doubly-robust-estimation`, `randomized-experiments` (batch 017, unpublished) — inline code only.

## Kind and level

- kind: `concept`
- level: `intermediate`

## Sources actually read

| id | what |
|---|---|
| `rosenbaum-rubin-propensity-1983-scoped-017` | P. R. Rosenbaum & D. B. Rubin, "The central role of the propensity score in observational studies for causal effects", *Biometrika* 70(1): 41–55 (1983), DOI 10.1093/biomet/70.1.41. Read from a JSTOR scan (16 pp., no text layer) posted on a Carnegie Mellon course page; OCR'd with tesseract and spot-checked against the page images. Read pp. 41–47 (summary, §1 definitions, §2.1 outline, §2.2 Theorems 1–4 and Corollaries 4.1–4.3, §2.3 Theorem 5, Corollary 5.1, logit modelling), p. 49 (§3.1), p. 51 (end of §3.2: sample vs population scores), pp. 52–53 (§3.3 subclassification, coronary-artery example, Table 2 checked against the page image, Theorem 7 statement). NOT read: §2.4 (pp. 47–48 rest), §3.2 matching details pp. 49–51 except where listed, §3.4 (covariance adjustment plot), §4 discussion, pp. 54–55. |
| `austin-propensity-intro-2011-scoped-017` | P. C. Austin, "An introduction to propensity score methods for reducing the effects of confounding in observational studies", *Multivariate Behavioral Research* 46(3): 399–424 (2011), DOI 10.1080/00273171.2011.568786, PMC3144483, open access. Read the full body text (Europe PMC full-text XML; no page numbers there, so cited by section heading); formulas in the original are images and were not visible. Reference list not read. |
| `hernan-robins-what-if-2026-scoped-016` | Hernán & Robins, *What If*, online PDF 19 Aug 2026 (existing repo row, reused unchanged; printed page = PDF page − 9). For this topic read §3.3 p. 32 (positivity), §12.2 pp. 164–165 (margin: Pr[A=1|L] is the propensity score), §15.2 pp. 201–202 with Technical Point 15.1, §15.3 pp. 202–203, §15.4 pp. 204–205, §15.5 pp. 205–207 with Fine Point 15.2. NOT read for this topic: §15.1 (outcome regression) beyond the last paragraph on p. 201, chapters 13–14, 16–18. |

Not read (do not cite as read): Cochran 1968 (five subclasses ≥ 90 % bias removal; cited via RR83 p. 52 and A11); Rosenbaum & Rubin 1984 and 1985 (cited via A11); Brookhart et al. 2006; Austin, Grootendorst & Anderson 2007; Normand et al. 2001; Abadie & Imbens 2006; Imai et al. 2008; Dawid 1979; Cochran & Rubin 1973.

## Key claims

Abbreviations: RR83 = `rosenbaum-rubin-propensity-1983-scoped-017` (journal pages); A11 = `austin-propensity-intro-2011-scoped-017` (section headings); HR = `hernan-robins-what-if-2026-scoped-016` (printed pages).

**Definition and theory**
1. The propensity score is the conditional probability of assignment to treatment given the observed covariates, e(x) = pr(z = 1 | x). [RR83 Summary p. 41; §1.2 eq. (1.2), pp. 42–43; A11 "The Propensity Score and Propensity Score Methods"; HR §15.2 p. 201, written π(L)]
2. A balancing score b(x) is a function of the covariates such that x and treatment are conditionally independent given b(x): within each value of b(x), treated and control units have the same covariate distribution. [RR83 §1.2 p. 42; HR Technical Point 15.1 p. 202]
3. Theorem 1: treatment and the observed covariates are conditionally independent given the propensity score; Cochran & Rubin had proved it for multivariate normal covariates, and it holds for any distribution of x. [RR83 Theorem 1, p. 44] HR states it as A ⊥ L | π(L): the score "balances" the covariates. [HR p. 201]
4. Theorem 2: b(x) is a balancing score iff it is finer than e(x) (e(x) = f(b(x)) for some f); x itself is the finest balancing score and the propensity score the coarsest. [RR83 Theorem 2, p. 44; §2.1 (ii), p. 43]
5. Strong ignorability given v: (r1, r0) ⊥ z | v and 0 < pr(z = 1 | v) < 1 for all v. [RR83 eq. (1.3), p. 43] A11 calls the first part "no unmeasured confounders". In HR's terms these are conditional exchangeability and positivity. [HR p. 202]
6. Theorem 3: if treatment assignment is strongly ignorable given x, it is strongly ignorable given any balancing score, in particular e(x). [RR83 Theorem 3, p. 45] HR: conditional exchangeability given L implies it given π(L); positivity within levels of π(L) holds iff it holds within levels of L. [HR §15.2 p. 202] HR also notes π(L) can be drawn as a node between L and A that blocks all back-door paths. [HR Technical Point 15.1 p. 202]
7. Theorem 4: under strong ignorability, at any value of a balancing score the expected treated-minus-control difference equals the average treatment effect at that value. Corollaries: pair matching (4.1), subclassification with weights equal to the population fraction at each value (4.2), and covariance adjustment when E(r_t | b) is linear (4.3) give unbiased estimates. [RR83 pp. 46–47]
8. In practice e(x) must be estimated; when x takes few values the sample proportion gives exact sample balance (Theorem 5, Corollary 5.1), otherwise modelling is needed, often a logit model. [RR83 §2.3 p. 47; §1.3 p. 43] RR83 report that population and sample propensity scores were about equally effective at removing bias in their matching table. [RR83 p. 51] HR: in the study sample the true score only approximately balances L; an estimated score from a correct model generally balances better; in a randomized trial the estimated score also corrects chance imbalances. [HR p. 201 and p. 202 margins]
9. In an ideal randomized trial with 1:1 allocation the score is 0.5 for everyone; in observational studies it is unknown and must be estimated. [HR p. 201; RR83 §1.3 p. 43]
10. HR consider propensity scores only for dichotomous treatments; methods other than IP weighting, g-estimation and related doubly robust estimators are hard to generalise beyond them. [HR p. 201 margin]

**Using the score**
11. RR83 present three uses: matched sampling, subclassification and covariance adjustment. [RR83 §3.1 p. 49] A11 lists four: matching, stratification, inverse probability of treatment weighting, covariate adjustment. [A11 "The Propensity Score and Propensity Score Methods"]
12. Subclassification on many covariates fails because the number of cells grows as 2^P even with two categories per variable; subclassifying on the score avoids this. [RR83 §3.3 p. 52]
13. RR83's example: coronary bypass surgery vs drug therapy, 74 covariates, logit model with stepwise-selected terms, five equal subclasses at the score quintiles (303 patients each). Citing Cochran (1968), five subclasses remove at least 90 % of the bias for many continuous distributions. Median F statistic for covariate imbalance fell from 10.9 before to 0.2 after subclassification (Table 2). [RR83 p. 52, Table 2 checked on the page image] A11 repeats the 90 % figure and notes more strata help with diminishing returns. [A11 "Stratification on the Propensity Score"]
14. Within coarse strata (e.g. deciles) the score itself can differ between treated and untreated, so exchangeability within strata may fail; IP weighting and regression on the continuous score avoid this. [HR §15.3 p. 203]
15. Stratum effects can be pooled with weights from the whole sample (ATE) or from the treated (ATT). [A11 "Stratification on the Propensity Score"] To get a population effect from an outcome model on the score, standardize over the score distribution. [HR p. 203]
16. Matching on the score usually pairs each treated unit with the nearest untreated unit(s); it estimates the ATT when all treated are kept. [A11 "Propensity Score Matching"; HR §15.4 p. 204, Fine Point 15.2 p. 206] Choices: with or without replacement, greedy or optimal, nearest neighbour or caliper; a caliper of 0.2 of the pooled SD of the logit of the score is a common choice (Rosenbaum & Rubin 1985; Austin 2011b, both cited by A11). The variance should account for the matched design. [A11 "Propensity Score Matching"]
17. Closeness in matching is a bias–variance trade-off: loose calipers leave imbalance, tight calipers drop units and widen intervals. [HR p. 204] Unmatched treated units are excluded, so the estimate refers to a subset defined by score values, which is hard to describe; restriction on real variables (age, years of smoking) is easier to interpret than "people with score below 0.67". [HR pp. 204–205] Matching does not distinguish random from structural non-positivity. [HR p. 204]
18. Positivity on the score scale: Pr[A = a | π(L) = s] > 0 wherever the score value occurs. [HR p. 204 margin] Positivity generally: Pr[A = a | L = l] > 0 for all l in the population of interest. [HR §3.3 p. 32]
19. For IP weighting the weight denominator is π(L) for the treated and 1 − π(L) for the untreated — a function of the score, not the score itself. [HR p. 203 margin]
20. Covariate adjustment regresses the outcome on treatment and the score; it is the only one of A11's four methods that needs an outcome model. [A11 "Covariate Adjustment Using the Propensity Score"]

**Diagnostics and model choice**
21. Balance diagnostics compare covariates between treated and untreated within the matched, stratified or weighted sample; the standardized difference (difference in means in pooled-SD units) is not affected by sample size, and values below 0.1 are often taken as negligible, with no universal threshold. [A11 "Balance Diagnostics"]
22. Significance tests for balance are discouraged (they depend on sample size; balance is a property of the sample); the c-statistic of the propensity model says nothing about whether the model is adequately specified. [A11 "Balance Diagnostics"]
23. The propensity model does not need to predict treatment well; it needs the variables that make treatment exchangeable. Variables strongly related to treatment but not needed for exchangeability add variance (HR's two-hospital example gives near-infinite variance) and colliders or instruments can add bias. [HR §15.5 p. 207] If treatment were perfectly predicted, there would be no overlap. [HR p. 207 margin]
24. A11 summarises simulation work: variables that affect the outcome should be included; variables that affect only treatment raise variance without reducing bias (Brookhart et al. 2006, cited); in practice including all measured baseline covariates is often reasonable; post-treatment variables must not be included. [A11 "Variable Selection for the Propensity Score Model"]
25. Parameters of the propensity model are nuisance parameters with no causal interpretation. [HR §15.5 p. 205]

**Limits**
26. The score balances only measured covariates; unmeasured confounding remains, which randomisation would remove. [HR pp. 201–202; A11 "Discussion"]
27. Propensity methods estimate marginal effects; for odds ratios and hazard ratios these differ from conditional effects even without confounding. [A11 "Conditional Versus Marginal Estimates of Treatment Effect"]
28. A practical advantage claimed by A11: the score model can be built and checked without looking at outcomes (design separated from analysis), and lack of overlap becomes visible. [A11 "Regression Adjustment Versus Propensity Score Methods: Practical Concerns"]

## Equations (identical in both languages)

1. $$e(L)=P(A=1\mid L)$$
   Reading: the score is the chance of being treated for someone with covariates L.
2. $$L\perp\!\!\!\perp A\mid e(L)$$
   Reading: among people with the same score, the covariates have the same distribution in both groups (RR83 Theorem 1).
3. $$\big(Y^{a=1},Y^{a=0}\big)\perp\!\!\!\perp A\mid L\ \text{and}\ 0<e(L)<1\ \Longrightarrow\ \big(Y^{a=1},Y^{a=0}\big)\perp\!\!\!\perp A\mid e(L)$$
   Reading: if adjusting for L is enough, adjusting for e(L) is enough (RR83 Theorem 3).
4. $$\hat\tau=\sum_{s}\frac{n_s}{n}\big(\bar Y_{1s}-\bar Y_{0s}\big)$$
   Reading: subclassification estimate — treated-minus-untreated mean in each score stratum s, weighted by the stratum's share of the sample (RR83 Corollary 4.2).
5. $$d=\frac{\bar x_1-\bar x_0}{\sqrt{(s_1^2+s_0^2)/2}}$$
   Reading: standardized mean difference of a covariate (A11; the example uses population variances with ddof=0).
6. $$\log\frac{e(L)}{1-e(L)}=\beta_0+\beta_1L_1+\beta_2L_2+\beta_3L_3$$
   Reading: the logistic propensity model used in the example.

## Worked example (`example.py`, output in `example.stdout.txt`)

Original synthetic data, numpy only, seed 2017, about 2.5 s wall clock with the pinned interpreter (numpy 1.26.4). Logistic regression fitted by plain Newton–Raphson (30 iterations).

Data: n = 5000; L1 ~ N(0,1), L2 ~ Bernoulli(0.4), L3 ~ N(0,1); true logit e = −1.0 + 0.9 L1 + 0.8 L2 − 0.7 L3; untreated outcome 1.5 L1 + L2 + L3 + N(0,1); individual effect τ = 2 + L1 (so the population ATE is 2 and the ATT is larger because treated units have higher L1).

**Part 1 (good overlap):**
- fitted coefficients −0.988, 0.853, 0.734, −0.713 (true −1.0, 0.9, 0.8, −0.7); 1827 treated, 3173 untreated.
- true sample ATE **2.005**, true sample ATT **2.440**; naive difference **3.069**.
- SMD before → within score quintiles (stratum-size-weighted mean difference divided by the unadjusted pooled SD): L1 **+0.717 → +0.067**, L2 **+0.301 → +0.028**, L3 **−0.568 → −0.057** (about a 90 % reduction each).
- share treated by quintile: 0.10 0.21 0.33 0.47 0.72.
- stratified ATE: 5 strata **2.092**, 10 strata **1.980**, 20 strata **1.959**. With 5 strata the naive bias of 1.064 shrinks to 0.087 (about 92 % removed); 10 and 20 strata are both closer to the truth (finer strata leave less residual bias); one data set only, so the 1.980 vs 1.959 gap cannot be separated from noise.
- greedy 1:1 caliper matching without replacement (caliper 0.2 SD of the fitted logit): **1398 of 1827** treated matched; estimate **2.221** vs true effect in the matched treated **2.219** (the full-treated ATT is 2.440: the 429 unmatched treated have mean fitted score 0.737 and mean L1 +1.158 vs 0.424 and +0.219 for the matched, hence larger effects); SMD after matching L1 +0.022, L2 −0.032, L3 −0.007.
- propensity model omitting L3: 10-strata estimate **1.388**; L3's within-strata SMD stays **−0.666**. (If L3 were unmeasured you would not see this.)

**Part 2 (poor overlap: slopes multiplied by 3, intercept kept):**
- true sample ATE **1.994**, ATT **2.558**; **44.6 %** of units have fitted score < 0.05 or > 0.95; **544** treated have a score above every untreated unit.
- untreated per decile: 499 495 461 425 315 210 121 29 14 0; treated per decile: 1 5 39 75 185 290 379 471 486 500.
- stratified (strata lacking a group dropped, weights renormalised): 5 strata **2.358** (all kept; truth 1.994); 10 strata **2.135**, kept 0.90, truth in kept units **1.850**; 20 strata **2.192**, kept 0.85, truth in kept **1.933**.
- matching: only **726 of 2431** treated matched; estimate **2.091**, true effect in matched treated **2.049**, true ATT **2.558** — the estimate is close to the effect in a subset that is not the treated population.

## Exercises (with worked answers)

1. **Understanding.** Why can one number replace three covariates for adjustment, and what can it not replace?
   *Answer:* Theorem 1 (RR83 p. 44): within a value of e(L), treatment is independent of L, so treated and untreated have the same covariate mix. Theorem 3 (p. 45): if L is enough for exchangeability, e(L) is enough. It cannot replace covariates that were not measured or not put in the model: in Part 1, leaving L3 out keeps L3's SMD at −0.666 and gives 1.388 instead of about 2.0.

2. **Hand calculation.** Covariate L has four values a, b, c, d with P(L) = 0.3, 0.2, 0.25, 0.25 and propensity scores 0.2, 0.2, 0.6, 0.6. (i) Within the score stratum e = 0.2, find P(L = a | A = 1) and P(L = a | A = 0). (ii) Mean outcomes: stratum e = 0.2 — treated 5, untreated 3; stratum e = 0.6 — treated 9, untreated 6. Compute the subclassification estimate and the naive difference.
   *Answer:* (i) P(L=a | A=1, e=0.2) = 0.3·0.2 / (0.5·0.2) = 0.6; P(L=a | A=0, e=0.2) = 0.3·0.8 / (0.5·0.8) = 0.6. Same: balance. (ii) Each stratum holds 50 % of people, so the estimate is 0.5·(5−3) + 0.5·(9−6) = 2.5. Naive: P(A=1) = 0.5·0.2 + 0.5·0.6 = 0.4; P(e=0.6 | A=1) = 0.3/0.4 = 0.75, so treated mean = 0.25·5 + 0.75·9 = 8; P(e=0.6 | A=0) = 0.2/0.6 = 1/3, so untreated mean = (2/3)·3 + (1/3)·6 = 4; naive 4.0. (Assumes strong ignorability given L.)

3. **Boundary / counterexample.** "Our propensity model has a very high c-statistic, so it is a good model." Refute.
   *Answer:* A11 says the c-statistic does not tell whether the model is adequately specified; HR p. 207 notes perfect prediction would leave no overlap. Part 2 shows the danger: stronger prediction left 44.6 % of units with scores below 0.05 or above 0.95, 544 treated with no comparable untreated, and estimates of 2.135–2.358 against truths near 1.85–1.99, while matching kept only 726 of 2431 treated. Variables that predict treatment but not the outcome add variance (HR's hospital example) or amplify bias (instruments).

4. **Evidence judgment.** A paper reports that after matching every covariate has |SMD| < 0.1. Does this show that confounding is removed?
   *Answer:* No. It shows balance on the measured covariates in the matched sample (A11 diagnostics). Unmeasured confounders are not balanced (HR p. 201–202). In Part 1 a model without L3 would still show good balance on L1 and L2, and an analyst who never measured L3 could not see the remaining −0.666 imbalance. Also check which population the matched sample represents.

5. **Transfer / method choice.** You want the effect of a programme on everyone eligible (ATE), and a quarter of participants have scores above every non-participant. Matching, stratification or something else?
   *Answer:* Matching treated units targets the ATT and, with poor overlap, a narrower matched subset (Part 2: 726 of 2431; truth 2.049 vs ATT 2.558). Stratification with population weights targets the ATE but breaks when strata lack one group (10 strata kept 90 %). Under poor overlap no method recovers the ATE for the whole population from data alone; HR (pp. 204–205) suggest restricting on real variables and stating the population the estimate applies to. Weighting (`inverse-probability-weighting`) uses the score directly but suffers from huge weights in the same situation.

## Chinese terminology

| English | Chinese | note |
|---|---|---|
| propensity score | 倾向评分 | catalogue; used in backdoor-adjustment, causal-inference |
| balancing score / balancing property | 平衡得分 / 平衡性质 | |
| strong ignorability / strongly ignorable | 强可忽略性 / 强可忽略 | |
| conditional exchangeability | 条件可交换性 | as in causal-inference, backdoor-adjustment |
| positivity / overlap | 正值性 / 重叠 | 正值性 as in causal-inference |
| subclassification / stratification | 子类划分 / 分层 | 分层 as in backdoor-adjustment |
| quintile / decile | 五分位 / 十分位 | |
| matching / caliper / nearest neighbour | 匹配 / 卡尺 / 最近邻 | |
| with / without replacement | 有放回 / 无放回 | |
| covariate adjustment | 协变量调整 | |
| standardized mean difference | 标准化均值差 | |
| average treatment effect (ATE) | 平均处理效应（ATE） | causal-inference uses 平均因果效应 for E[Y^{a=1}]−E[Y^{a=0}]; say both once |
| average treatment effect in the treated (ATT) | 处理组平均处理效应（ATT） | |
| logistic regression / logit | 逻辑回归 / logit | as in logistic-regression |
| nuisance parameter | 冗余参数 | |
| marginal / conditional effect | 边际效应 / 条件效应 | |
| unmeasured confounding | 未测量混杂 | |

## Pitfalls for the writer

- Theorems 1–4 are about the **true** score and strong ignorability. With an estimated score and coarse strata, balance is approximate (HR p. 203; RR83 p. 53 "may contain some residual bias").
- The 90 % figure is Cochran's (1968), as cited by RR83 and A11, "for many continuous distributions"; not a guarantee. The example's ~92 % is one synthetic data set.
- Matching estimates the ATT only if all treated are matched; with a caliper the target is the matched subset (HR pp. 204–205). In the example, 2.221 is right for its subset (2.219) but not for the ATT (2.440).
- Do not say the score balances unmeasured covariates; do not say a high c-statistic is good.
- The 0.1 SMD threshold is a convention (A11: no universal threshold).
- The 0.2-SD caliper is credited to Rosenbaum & Rubin (1985) and Austin (2011b) as cited by A11 (not read); the 99 % bias figure is from A11's summary and should be attributed as "according to Austin's review".
- RR83 was read via OCR of a scan posted on a course page; quotes must be avoided; Table 2 numbers were checked on the image.
- Strata dropped in Part 2 change the target population; the code renormalises and prints the truth in kept units.
- HR uses π(L); the article uses e(L) (RR83's notation) and should say so once.
- The example is synthetic; nothing about any real study.
