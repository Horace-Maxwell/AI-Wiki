# product-experimentation — fact sheet (batch 019)

## Scope

**This article answers:** how to run online experiments (A/B tests) on AI product features so the result can be trusted. It covers choosing what to measure (one overall evaluation criterion plus metrics that must not get worse), making tests more sensitive with pre-experiment data (CUPED), novelty and learning effects, interference between users and why the randomization unit matters, sample ratio mismatch (SRM) checks, why offline metrics often fail to predict online results, and the peeking problem.

**Neighbouring topics (catalogue IDs), all published, link them and do not repeat:**
- `randomized-experiments`: why randomization works, Fisher and Neyman, A/A tests, the van Belle sample-size rule, the 50/50 split, interference in general, novelty and primacy listed as limits. Here we only use them.
- `hypothesis-testing`, `statistical-power`, `effect-sizes`, `multiple-testing`: the statistics.
- `canary-shadow`: canary sizing, the peeking problem with Johari et al., always-valid p-values and the mSPRT, already with a simulation. Here peeking gets one short section and a daily-look A/A simulation; the remedy is linked, not re-derived.
- `deployment-strategies`: ramp-up, OEC as decision rule for rollouts, hashing for assignment, before/after risks.
- `multi-armed-bandits`: adaptive allocation.
- `ai-search-products`: interleaving for ranking.
- `heterogeneous-treatment-effects`: segment effects.
- Batch-019 siblings, unpublished, inline code only: `roi-measurement`, `application-failure-analysis`.

## Kind and level

`engineering`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `kohavi-controlled-experiments-2009-scoped-017` (reused row, identical) | Author-hosted PDF (ai.stanford.edu/~ronnyk), journal pagination (DMKD 18:140–181). Read for this topic: §3 opening (pp. 149–150), §3.1 terminology incl. OEC, experimental unit, A/A test (pp. 150–151), §3.2 incl. formula (2) and §§3.2.1–3.2.4 (pp. 151–154), §3.3 (pp. 154–155), §3.4 opening (p. 155), §3.5 (pp. 156–157), §3.6 limitations 1–7 (pp. 157–158), §6 lessons 6.1.1–6.3.4 (pp. 173–177), §7 summary (pp. 177–178), Appendix A (pp. 178–179). Not read for this topic: §§1–2, §4 (MVT), §5 (architecture). |
| `deng-cuped-2013-scoped-019` (new) | A. Deng, Y. Xu, R. Kohavi, T. Walker, "Improving the Sensitivity of Online Controlled Experiments by Utilizing Pre-Experiment Data", WSDM 2013 (header "To appear in WSDM 2013", ACM copyright line WSDM'13 Rome). Camera-ready PDF on Kohavi's Stanford page (10 pp.); its text matches the copy on exp-platform.com except the ACM price line. Read in full as pdftotext: abstract, §§1–6, appendices A–B. Figures only through captions and text. |
| `fabijan-srm-2019-scoped-019` (new) | A. Fabijan, J. Gupchup, S. Gupta, J. Omhover, W. Qin, L. Vermeer, P. Dmitriev, "Diagnosing Sample Ratio Mismatch in Online Controlled Experiments: A Taxonomy and Rules of Thumb for Practitioners", KDD 2019. Authors' version on exp-platform.com (9 pp.; header says the definitive version is in KDD'19). Read in full as pdftotext: abstract, §§1–7. Figures 2–6 only through captions and text (taxonomy figure contents not read). The ACM DL copy refused the plain request (HTTP 403) and was not used. |
| `johari-always-valid-2015-scoped-018` (reused row, identical) | arXiv:1512.04922v1. Re-read for this topic: abstract, §1, §2 (fixed horizon, continuous monitoring), §3 (Definition 1, Proposition 1), §4 opening and mSPRT definition, §5 opening, Appendix C. |
| `gilotte-offline-ab-2018-scoped-019` (new) | A. Gilotte, C. Calauzènes, T. Nedelec, A. Abraham, S. Dollé, "Offline A/B testing for Recommender Systems", WSDM 2018, arXiv:1801.07030v1 (22 Jan 2018). Read: abstract, §1, §2, §3, §4.1 opening (control variates, doubly robust), §6 (dataset of 39 online A/B tests, estimators, correlation, false negatives, Table 3), §7 conclusion. Not read: §4.2 onward to §5 (capped importance sampling details, the proposed estimators' derivations), Lemma A.1 details. |

Not read: the Science version of anything; Kohavi, Tang and Xu's book; Kohavi et al. 2012 "Five puzzling outcomes" and 2014 "Seven rules of thumb" (cited by Fabijan and Deng, not opened); any vendor documentation. Obsidian notes: none consulted.

## Key claims

1. In the simplest controlled experiment (an A/B test), users are randomly exposed to Control (A) or Treatment (B); if designed and run properly, the change is the only consistent difference, so differences in the outcome measure are caused by it. [kohavi §3, pp. 149–150]
2. The Overall Evaluation Criterion (OEC) is a quantitative measure of the experiment's objective. Kohavi et al. recommend a single metric, possibly a weighted combination of objectives, because it forces trade-offs to be made once and aligns the organization; a good OEC should include factors that predict long-term goals (lifetime value, repeat visits) rather than short-term ones like clicks. [kohavi §3.1, p. 150]
3. The OEC should be agreed before the experiment; deciding afterwards raises the risk of chance findings (familywise type I error). [kohavi §3.2.4, p. 154; §6.3.1, p. 176]
4. If time is not part of the OEC, check that a losing feature is not losing because it is slower; experiments at Microsoft Live Search slowed by one second cut queries per user by 1% and ad clicks per user by 1.5% (Kohavi's own report, cited in the survey). [kohavi §6.1.2, p. 173]
5. A statistically significant win can still be unjustified if the feature's maintenance cost outweighs the small OEC gain; a non-significant result may be an underpowered negative one, so "it does not hurt" is weak ground for launch. [kohavi §6.3.2–6.3.3, p. 176]
6. Minimum sample size per variant for 95% confidence and 80% power: n = 16σ²/Δ² (quoted from van Belle). Lower-variance OECs or analysing only affected users shrink n. [kohavi §3.2, p. 152; §§3.2.1–3.2.3, pp. 153–154]
7. Experimental unit: usually the user, randomized by user ID so each person sees a consistent experience; when one user's treatment affects another's outcome (eBay auction incentive), randomize items instead of users. Price tests are also randomized by item to avoid customers seeing different prices. [kohavi §3.1, p. 150; Appendix A, pp. 178–179]
8. Primacy and newness: experienced users may at first be less efficient with changed navigation (favouring Control); a new feature may attract curious clicks (favouring Treatment). Both imply some experiments must run for several weeks; computing the OEC on new users only avoids both. [kohavi §3.6 item 3, p. 158]
9. Experiments measure the period they run, typically a few weeks; long-term goals should be built into the OEC. Run tests for at least a week or two and in multiples of a week (day-of-week effects). [kohavi §3.6 item 2, p. 157; §6.2.5, p. 175]
10. Run continuous A/A tests and check that users are split as planned and results are non-significant 95% of the time. [kohavi §6.2.1, p. 174]
11. CUPED (Controlled-experiment Using Pre-Experiment Data) adjusts each metric using the same users' pre-experiment data; the adjusted difference stays unbiased and has smaller variance. [deng abstract; §1; §2.1]
12. Control-variate form: with θ = cov(Y, X)/var(X), the adjusted difference has variance var(Δ)(1 − ρ²), where ρ is the correlation between the metric and the covariate; θ must be the same for both groups (estimated from the pooled data). With categorical covariates the method equals post-stratification. [deng §3.2.1–3.2.2; §3.3; Appendix A]
13. Unbiasedness needs a covariate unaffected by the treatment: pre-experiment data guarantee it, as does information fixed at first exposure (e.g. entry day). In a Bing experiment, using an in-experiment covariate (distinct queries per user) gave estimates whose intervals were almost always below zero, opposite to the known positive effect. [deng §4.3; §5.3]
14. The same metric from the pre-period is usually the best covariate; at Bing, pre-period queries per user gave more than 45% variance reduction versus about 9–10% for entry day alone; a 2-week pre-period gave about 50% for many durations; revenue per user gained less than 5% because of low pre/post correlation. Users without pre-period data are handled with an indicator covariate. [deng §4.1–4.2; §5.2.1–5.2.3]
15. In a Bing slowdown experiment (250 ms delay), CUPED made the CTR effect significant from day 1, while the unadjusted test barely crossed 0.05 after two weeks; three live experiments showed 45%, 52% and 49% variance reduction, i.e. similar power with about half the users or half the time. [deng §5.1; §6]
16. Sensitivity scales with the square of the effect: detecting a 0.5% change needs 100 times the users needed for 5%. Low triggering rates (few users see the feature) shrink effective sample size. [deng §1]
17. A sample ratio mismatch (SRM) is a significant difference between the configured and observed share of users in each variant; it can be detected with a chi-square test. A 50.2/49.8 split (821,588 vs 815,482) has a chance probability below 1 in 500,000 under 50/50. [fabijan §2.3.1]
18. In an MSN carousel experiment (12 to 16 cards), treatment looked worse; the SRM came from the most engaged treatment users being classified as bots and removed; after fixing, the change was positive. [fabijan §1; §5.3]
19. SRMs cause selection bias that invalidates causal inference; analysts called them among the most severe data quality issues. About 6% of experiments at Microsoft in the studied year had an SRM; diagnosis can take minutes to months. [fabijan §4.1–4.3]
20. Fabijan et al. group SRM causes by experiment stage (assignment, execution, log processing, analysis, interference), count 25 distinct causes, and give ten rules of thumb (examine scorecards, segments, time, performance and engagement metrics, frequency across experiments, A/A tests, severity, downstream stages, pipelines). [fabijan §5; §5.6; §6]
21. Execution examples: a Skype audio experiment where the treatment was an ML model setting buffering had 30% fewer sessions logged because of a variant-ID bug; slower treatments lose telemetry from users who leave; faster ones recover more users. Filtering by post-treatment data (bot rules) creates SRMs; Booking.com fixes user attributes at first exposure. [fabijan §5.2; §5.3]
22. P-values are valid only if the experimenter does not stop based on repeatedly checking them; stopping the first time p ≤ α has a Type I error of 100% in the limit, and over 30% within 10,000 observations of normal data in their simulation. [johari §1; §2; Appendix C]
23. Always-valid p-values keep Type I error control at any data-dependent stopping time; the mSPRT gives such p-values and was deployed in a commercial A/B platform in January 2015. [johari §3 Definition 1; §4; §5]
24. Offline evaluation with rank metrics such as NDCG, MAP or Precision@K rests on heavy assumptions (independence between products; clicks translated into a supervised task). [gilotte §1]
25. On 39 online A/B tests of a commercial recommender, the correlation between offline-estimated and online uplift ranged from −0.15 (capped importance sampling) to 0.49 (their best estimator); the false-negative rate fell from 0.64 to 0.16. Online tests take weeks and need production-quality prototypes, which is why offline estimates are attractive. [gilotte §1; §6.3–6.4, Table 3]
26. Gilotte et al. note that the choice of randomization unit (users, displays, servers) reflects the independence (isolation) assumption behind the test. [gilotte §1; §3]

## Equations

$$\hat\Delta_{\text{cv}}=(\bar Y_t-\theta\bar X_t)-(\bar Y_c-\theta\bar X_c),\qquad \theta=\frac{\operatorname{cov}(Y,X)}{\operatorname{var}(X)}$$
Y = metric during the experiment, X = the same users' pre-experiment value, t/c = treatment/control means.

$$\operatorname{var}(\hat\Delta_{\text{cv}})=\operatorname{var}(\hat\Delta)\,(1-\rho^2)$$
ρ = correlation between Y and X.

$$n=\frac{16\,\sigma^2}{\Delta^2}$$
n users per variant, σ² metric variance, Δ smallest effect worth detecting (95% confidence, 80% power).

$$\chi^2=\frac{(N_t-E_t)^2}{E_t}+\frac{(N_c-E_c)^2}{E_c}$$
N observed users, E expected users under the configured split; compare with a chi-square distribution with 1 degree of freedom.

## Worked example (example.py, seed 1901, numpy only)

Part A (40,000 synthetic users, 2% true lift on drafts finished): control mean 5.151; plain difference +0.067, SE 0.0464, CI [−0.024, +0.158], p 0.1494; θ 0.748, corr 0.675, 1 − ρ² 0.545; CUPED +0.096, SE 0.0342, CI [+0.029, +0.163], p 0.004904; variance ratio 0.545; n for 80% power: plain 32,406, CUPED 17,652; in-experiment covariate (drafts started) −0.005 SE 0.0140; guardrail 2.31% vs 2.02%, z 2.03.
Part B (novelty, true effect 0.10 + 0.40·0.5^(w−1)): week estimates +0.530, +0.289, +0.173, +0.141, +0.162, +0.061, +0.151, +0.119 (SE 0.042); new users pooled +0.099 (SE 0.047); true week-1 effect is 5.0 times the long-run one.
Part C (400 markets × 20 sellers, fixed demand, 30% attractiveness boost, 2% demand growth when all treated): true global effect +1.00; seller-level randomization +13.49 (SE 0.37); market-level +1.09 (SE 0.17).
Part D (4,000 A/A tests, 14 daily looks, 1,000 users per arm per day): peeking 21.6% false positives (first 7 days 16.6%); one look on day 14: 4.4%.
Part E: published example chi2 22.77, p 1.82e-06 (about 1 in 548,910); toy SRM 48,959 vs 50,064, chi2 12.3, p 4.5e-04, apparent lift +0.092 (z 3.45) with true effect 0.

Design changes after seeing results (disclose in article): a first version of Part B printed weekly new-user estimates that were too noisy (2,000 per arm) and was changed to one pooled new-user estimate; Part C first printed a simulated global effect and now prints the exact design value; Part D's first version had a variance bug (one draw per day instead of a day mean) and was fixed. The seed was not changed.

## Exercises (with answers)

1. Understanding: why must the CUPED covariate come from before the experiment? Answer: the adjustment subtracts θ times the covariate difference; if the treatment moved the covariate, part of the real effect is subtracted. Deng et al.'s Bing example turned a known positive effect negative; our drafts-started covariate gives −0.005 instead of about +0.10.
2. Hand calculation: σ² = 30, Δ = 0.2: n = 16·30/0.04 = 12,000 per arm. With ρ = 0.6, variance becomes 30·0.64 = 19.2 and n = 7,680.
3. Hand calculation / evidence: 50,600 vs 49,400 users under 50/50. E = 50,000; chi² = 600²/50,000·2 = 14.4; p ≈ 1.5e-4 (erfc(√7.2)). Investigate before reading any metric.
4. Boundary: an AI reply-suggestion feature in a two-sided messaging app: randomizing senders lets treated senders' messages reach control receivers; the control is contaminated. Randomize by conversation cluster, region or time; accept larger SE.
5. Transfer: offline accuracy improves by 2 points, but the model is 300 ms slower. Kohavi's slowdown results and Gilotte's weak offline–online correlation say: run an online test with latency in the OEC or as a guardrail.

## Chinese terminology

online controlled experiment 在线对照实验; A/B test A/B 测试; overall evaluation criterion (OEC) 总体评价指标（OEC）; guardrail metric 护栏指标; variance reduction 方差缩减; pre-experiment data 实验前数据; control variates 控制变量法（control variates）; post-stratification 事后分层; covariate 协变量; novelty / newness effect 新奇效应; primacy effect 首因效应; interference 干扰; spillover 溢出; randomization unit 随机化单位; cluster randomization 整群随机化; sample ratio mismatch (SRM) 样本比例失衡（SRM）; telemetry 遥测数据; triggered analysis 触发分析; peeking 偷看; always-valid p-value 始终有效的 p 值; offline evaluation 离线评估; A/A test A/A 测试; false-positive rate 误报率.

## Pitfalls for the writer

- Microsoft's 6% SRM rate is for experiments "within the last year" of that study, Microsoft only.
- Deng's ~50% is Bing's metrics; revenue per user got under 5%. Do not promise 50%.
- Johari's ">30%" is for normal data checked after every observation up to 10,000; our 21.6% is 14 daily looks. Different settings.
- Gilotte's correlations are for off-policy estimators on one company's recommender; they do not cover all offline metrics. Their statement about NDCG-type metrics is a claim about assumptions, not a measured correlation.
- "Guardrail metric" is a common industry term; none of the read sources defines it. Present it as our wording for "metrics that must not get worse", motivated by Kohavi's speed lesson.
- Kohavi 2009 records practice as of 2008.

## Checker corrections (independent AI check, 2026-12-04)

- Worked example, Part B: the last printed line used to say the week-1 estimate overstates the long-run effect by a factor of 5.0, but the code computes the true week-1 effect (0.500) over 0.100. The label now reads "true week-1 effect is 5.0 times the long-run effect 0.100"; the number is unchanged. The week-1 estimate itself is 0.530.
- Claim 25: Gilotte et al. report each correlation with a wide bootstrap interval (Table 3: −0.15 ± 0.35 for CIS, 0.49 ± 0.13 for PointNCIS); the article now mentions this and that the offline estimates come from off-policy estimators.
- Pitfall on "guardrail metric": none of the read sources uses the term; the nearest related practice is Fabijan et al.'s performance and data quality metrics used to diagnose SRMs (§4.4, §5.2). The article says so.
- Claim 14 (missing pre-period data): Deng et al. §4 name retention metrics and experiments on new users as cases with no pre-experiment data; the article's limitation now follows that wording.
