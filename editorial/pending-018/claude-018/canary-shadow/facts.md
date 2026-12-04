# canary-shadow — fact sheet (batch 018)

## Scope

**This article answers:** how canary analysis and shadow deployment work in depth: what a canary is and how it differs from a before/after comparison; choosing the canary fraction and duration (power versus exposure); which metrics to compare and why they must be broken down by canary and control; statistical comparison of canary against baseline, and why repeatedly checking a fixed-horizon test inflates false alarms (peeking), with two remedies (splitting α over planned looks; always-valid sequential tests such as the mSPRT); isolation problems; shadow mode for models (teeing a copy of traffic, comparing predictions without user impact, cost of duplicate inference, logging and slice breakdowns, delayed labels); and the limits of both.

**Neighbouring topics (catalogue IDs):**
- Published, linkable: `model-serving` (introduces canary and shadow briefly, with a 5%/1%/shadow rollout simulation and TF-Serving's teeing; do not repeat), `model-registry`, `ml-lifecycle`, `inference-latency`, `training-pipelines`, `randomized-experiments`, `statistical-power`, `multiple-testing`, `hypothesis-testing`, `p-values`, `multi-armed-bandits`, `feature-stores` (training–serving skew).
- Batch-018 siblings and later topics (inline code only): `deployment-strategies` (the menu: recreate, rolling, blue-green, A/B, interleaving, flags), `model-rollback`, `ml-monitoring`, `data-drift`, `concept-drift`, `ml-testing`, `ml-ci-cd`, `ml-observability`, `slice-evaluation`.
- Not covered: Bayesian canary scoring, specific products (Kayenta, Argo Rollouts, Flagger), group-sequential boundaries such as O'Brien–Fleming (not read).

## Kind and level

`engineering`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `sre-workbook-canarying-scoped-018` (new, shared with `deployment-strategies`) | A. Warner and Š. Davidovič (with A. Hidalgo, B. Beyer, K. Smith, M. Duftler), "Canarying Releases", ch. 16 of *The Site Reliability Workbook* (Google, O'Reilly; page footer © 2018, CC BY-NC-ND 4.0), https://sre.google/workbook/canarying-releases/. HTML fetched and the whole chapter text read incl. footnotes 1–8; figures 16-1 to 16-4 only through captions. Main source. |
| `olston-tf-serving-2017-scoped-017` (existing row, reused unchanged) | For this topic read: §2.1.1 Canary and Rollback (p. 3), §2.1.2 version transition policies (p. 3), §3.1 TFS2 controller honouring canary and rollback requests and canarying of TFS2 binary releases in the Temp instance (p. 5). |
| `johari-always-valid-2015-scoped-018` (new) | R. Johari, L. Pekelis, D. J. Walsh, "Always Valid Inference: Bringing Sequential Analysis to A/B Testing", arXiv:1512.04922v1 [math.ST], 15 Dec 2015, 33 pp., read as pdftotext: abstract, §1, §2 (decision rules, Type I error, fixed-horizon testing, p-values, continuous monitoring), §3 (always-valid p-values, Definition 1, Proposition 1), §4 (mSPRT definition and threshold, first-order optimality, the normal case, comparison with fixed horizon; theorems read as statements only), §5 (application to A/B testing: two streams, CLT approximation, adaptive allocation), §6 (multiple testing: FWER/FDR, Bonferroni and BH commute with always validity, statements), appendix A (numerical results on over 40,000 experiments), appendix B (always-valid confidence intervals), appendix C (Type I error inflation of continuous monitoring). Not read: appendix D–F proofs, Table 1 values, figure values beyond captions and text. Later arXiv versions (retitled) were not read. |
| `kohavi-controlled-experiments-2009-scoped-017` (existing row, reused unchanged) | For this topic read: §3.1 pp. 150–151 (A/A test, confidence level, power); §3.2 pp. 151–152 (t statistic, 16σ²/Δ²); §3.2.2 p. 153 (bug detected in 1/400th of the time); §3.5.1 p. 156 (ramp-up); §6.2.1–6.2.4 pp. 174–175 (continuous A/A tests, auto-abort, minimum sample size, 1/(4p(1−p))). |
| `breck-ml-test-score-2017-scoped-017` (existing row, reused unchanged) | For this topic read: Infra 6 with Fig. 2 (p. 5) and Monitor 7 (p. 7). |

Not read: the Google SRE book chapters (used by `deployment-strategies`, not cited here), Kayenta or Spinnaker docs, O'Brien–Fleming or Lan–DeMets alpha-spending papers, Wald's SPRT book, later Johari et al. versions (KDD 2017 / Operations Research 2022).

## Key claims

1. Canarying is a partial and time-limited deployment of a change in a service plus its evaluation, used to decide whether to proceed; the part with the change is the canary, the rest the control; canarying is effectively an A/B testing process. [workbook §intro]
2. A canary process needs a way to deploy to a subset (the share of load on the canary should be proportional to the canary population), an evaluation that labels the change good or bad, and integration into the release process; it proves its value when it catches bad candidates with high confidence and passes good ones without false positives. [workbook §Requirements of a Canary Process, fn. 2]
3. Traffic can be split by platform version labels, backend weights on a load balancer, proxy configuration or round-robin DNS. [workbook §A Roll Forward Deployment Versus a Simple Canary Deployment]
4. In the workbook's example, a candidate failing 20% of requests on a 5% canary raises the whole service's error rate only to 1%, so whole-service monitoring barely shows it; metrics broken down by version (canary versus control) show it plainly. Monitoring must support fine-grained breakdowns by population. [workbook §A Roll Forward…, §Requirements on Monitoring Data, Figs. 16-3 and 16-4 captions]
5. The canary risks only a small fragment of the error budget, limited by time and canary size; impact is directly proportional to the traffic exposed. The model is deliberately simple (uniform load, worst-case 100% failure, same detection and rollback time); a canary whose share equals the gap between actual availability and the SLO could run nonstop. [workbook §Minimizing Risk…, fn. 3–4]
6. Duration must fit release velocity; running several canaries at once adds mental load and risks signal contamination, so run one at a time. [workbook §Choosing a Canary Population and Duration]
7. A canary must be sizeable and long enough to be representative; higher traffic rates need less time; more homogeneous requests need less volume; performance defects often appear only at peak load, so off-peak canaries can miss them; trivial metrics (success) give a signal quickly, others (queue depth) need longer or a bigger population. The requirements can conflict; history of past canaries helps set parameters. [workbook §Choosing…]
8. Canary metrics should indicate user-perceivable problems; SLIs are a good start; keep the top few (perhaps no more than a dozen); too strict thresholds cause false positives, too loose ones miss bad releases; noisy metrics (e.g. CPU) make canaries flaky, and flaky canaries get disabled or ignored. HTTP 404s can come from users, so exclude 4xx codes and add black-box probes. [workbook §Metrics Should Indicate Problems, fn. 8]
9. Metrics must be attributable to the change: machine outliers, shared failure domains and colocated processes add differences unrelated to the release; prefer per-request process CPU time over whole-machine CPU. [workbook §Metrics Should Be Representative and Attributable]
10. Before/after evaluation (a "canary in time-space") is risky because time is one of the biggest sources of change in metrics. [workbook §Before/After Evaluation Is Risky]
11. Gradual canaries use a small first stage watched with the clearest signals (crashes, failed requests) and larger later stages. [workbook §Use a Gradual Canary]
12. Canary and control usually share infrastructure; a canary response can alter a client's next request that lands on the control; so a "stop" signal does not prove the canary is at fault, and both sides can shift together; absolute measures such as SLOs are needed too. [workbook §Dependencies and Isolation]
13. In noninteractive pipelines the canary must last at least one work unit, and a work unit should stay within canary or control workers throughout. [workbook §Canarying in Noninteractive Systems]
14. Metric aggregation windows must be no longer than the canary: an errors-per-hour metric judged over a 30-minute canary can blame the canary for earlier unrelated errors. [workbook §Requirements on Monitoring Data]
15. Traffic teeing copies traffic to production and to a test deployment; production answers users while the copy's responses are discarded or compared; it is representative but more complex, and in stateful systems copies can interfere (a shared cache inflates hit rates). Synthetic load gives code but not state coverage, and can be dangerous for side-effecting systems such as billing. [workbook §Traffic Teeing, §Artificial Load Generation]
16. TF-Serving's canary: load the newest version beside the serving one, keep sending all traffic to the older version, tee a sample to the newest to compare predictions, then switch; it needs more peak resources but can avoid exposing users to an important class of model bugs; rollback means aspiring a specific older version. TFS2 honours canary and rollback requests and canaries its own binary releases in a Temp instance first. [tfs §2.1.1, §3.1]
17. An A/A test assigns users to two groups with the same experience; at 95% confidence the null should be rejected about 5% of the time; run A/A tests continuously to check splits, data and the 5% rate. [kohavi §3.1 p. 151, §6.2.1 p. 174]
18. Needed sample size per variant ≈ 16σ²/Δ² for 95% confidence and 80% power; because Δ is squared, an egregious bug (OEC down 20% versus a planned 1% effect) shows up in 1/400th of the planned time. [kohavi §3.2 p. 152, §3.2.2 p. 153]
19. Running time relative to 50/50 is about 1/(4p(1−p)); recommend 50% for power once ramp-up is done. [kohavi §6.2.4 p. 175]
20. Classical p-values and confidence intervals assume the experimenter does not continuously monitor and stop on the result; stopping the first time p ≤ α has Type I error of 100% asymptotically, and with 10,000 observations the error exceeds 30% even for a "post-hoc power" stopping rule. Dashboards that plot the p-value over time invite this; their Figure 1 shows an A/A test crossing the 95% threshold. [johari §1, §2 Continuous monitoring, Fig. 1 caption, App. C]
21. An always-valid p-value process satisfies P(p_T ≤ s) ≤ s for every stopping time T, so users may stop whenever they like; nested families of sequential tests give always-valid p-values and vice versa. [johari §3, Definition 1, Proposition 1]
22. The mixture sequential probability ratio test (mSPRT) averages the likelihood ratio over a mixing distribution H of effect sizes and rejects when it reaches 1/α, which controls Type I error at α by standard martingale arguments. [johari §4, footnote 1]
23. For A/B tests with two binary streams, the authors use a Central Limit Theorem approximation to the likelihood ratio; their method was launched in January 2015 on a large commercial A/B testing platform. [johari §5]
24. On over 40,000 platform experiments, the sequential test sometimes ran shorter than a fixed-horizon test planned at the true effect size but could be 2–3 times longer; when the true effect was 30–50% larger than the planned minimum detectable effect, the sequential test was typically much shorter. [johari App. A]
25. Bonferroni and Benjamini–Hochberg corrections can be applied to always-valid p-values (they "commute" with always validity), relevant when one decision depends on several metrics. [johari §6]
26. ML-specific canary risk: a model trained with newer library code may fail to load in an older serving binary; test that the model loads and serves production inputs, and turn new models up gradually with a small traffic fraction. [breck Infra 6, Fig. 2, p. 5]
27. Validation data is always older than live serving data, and correct labels may not be known soon after serving, so prediction quality on served data is hard to measure; options include monitoring prediction bias overall and on slices. [breck Monitor 7, p. 7]

## Equations

$$N=\frac{(z_{1-\alpha}+z_{1-\beta})^{2}}{\Delta^{2}}\left(\frac{\sigma_c^{2}}{f}+\frac{\sigma_b^{2}}{1-f}\right)$$
N: total requests (canary plus baseline) needed for a one-sided fixed-horizon test with false-alarm rate α and power 1−β; f: share of traffic on the canary; Δ: difference in error rate to detect; σ_c² = p_c(1−p_c), σ_b² = p_b(1−p_b): per-request variances for canary and baseline error rates. Standard normal-approximation sample size (consistent with Kohavi's 16σ²/Δ², whose 16 ≈ 2(1.96+0.84)²); our arrangement. Reading: canary requests fN barely change with f when f is small, but minutes needed scale like 1/f. With σ_c = σ_b it reduces to σ²/(f(1−f)), whose minimum is at f = 1/2 (Kohavi's 1/(4p(1−p))).

$$\Lambda_n=\sqrt{\frac{V_n}{V_n+\tau^{2}}}\exp\!\left(\frac{\tau^{2}\hat d_n^{2}}{2V_n\,(V_n+\tau^{2})}\right)$$
Gaussian evaluation of the mSPRT mixture ratio: d̂_n is the observed canary-minus-baseline error-rate difference after n looks, V_n its estimated variance (pooled), τ² the variance of the normal mixing distribution over true differences. Stop and alarm when Λ_n ≥ 1/α (and d̂_n > 0 for a one-sided alarm). Derived by us from johari §4's mixture form under a normal approximation like §5; not copied.

$$z_{\text{look}}=z_{1-\alpha/K}$$
Splitting α equally across K planned looks (Bonferroni); with α = 0.05 and K = 60, z = 3.14. Union bound; johari §6 and the published `multiple-testing` article.

## Worked example (`example.py`)

Synthetic; 600 requests per minute.

Part 1 (analytic, one-sided α = 0.05, power 0.80), baseline 1% errors:
- canary 2%: power at 10/30/60/120 min and minutes to 80%, canary requests, extra errors:
  - 1%: 0.14 0.25 0.38 0.61; 203.0 min; 1218; 12.2
  - 5%: 0.34 0.68 0.91 1.00; 41.5; 1244; 12.4
  - 20%: 0.75 0.99 1.00 1.00; 11.4; 1365; 13.6
  - 50%: 0.94 1.00 1.00 1.00; 6.1; 1824; 18.2
- canary 5%:
  - 1%: 0.41 0.79 0.97 1.00; 30.7; 184; 7.4
  - 5%: 0.94 1.00 …; 6.2; 186; 7.4
  - 20%: 1.6 min; 193; 7.7
  - 50%: 0.7 min; 222; 8.9
Reading: shrinking the canary from 20% to 1% cuts exposure per minute 20× but stretches time to a verdict from 11 minutes to 3.4 hours, while the extra errors needed to reach a verdict hardly change (12–14). A bigger regression needs far fewer requests.

Part 2 (simulated, 4000 runs, 20% canary, 2% baseline errors, look every minute for 60 min):
- fixed horizon (one look at 60): false alarm 5.4%; power 81.9% at 2.5% (stops at 60.0); 100.0% at 4% (60.0)
- peek every minute z > 1.645: 30.0%; 92.5% (15.0 min); 100.0% (2.7)
- α split over 60 looks z > 3.14: 1.6%; 45.1% (31.1); 100.0% (6.7)
- mSPRT Λ ≥ 20 (τ = 0.01): 1.3%; 46.9% (31.2); 100.0% (7.1)
Reading: peeking inflates false alarms six-fold (5% → 30%). Valid sequential rules keep false alarms under 5% and catch a large regression within about 7 minutes, but within the same 60-minute cap they have less power than a single planned look for a small regression.

Part 3 (shadow, 20,000 requests): v2 is a retrained logistic model; for slice B (5% of traffic) v2's new parser multiplies one feature by 10.
- decision disagreement: all 4.02%, healthy slice 2.71%, slice B 28.76%
- mean |score difference|: healthy 0.019, slice B 0.309
- positive rate: v1 44.29%, v2 44.96%
- accuracy on delayed labels (20% labelled): healthy n = 3656, v1 0.722, v2 0.723; slice B n = 194, v1 0.716, v2 0.582
- shadow 100%: cost ×2.00, slice B rows 1005, disagreement 28.8% ± 2.8%
- shadow 10%: cost ×1.10, slice B rows 115, disagreement 33.0% ± 8.6%
Reading: overall disagreement (4%) and positive rate look harmless; the slice breakdown exposes the bug without any labels; delayed labels later confirm v2 is worse on slice B. Sampling 10% of traffic cuts the extra compute from 100% to 10% but leaves the slice estimate three times less precise.

Limits: normal approximations; independent requests; error rates stationary; the mSPRT variance is re-estimated at each look (an approximation); the shadow example assumes the model has no side effects and that both models see identical features apart from the planted bug.

## Exercises (with answers)

1. **Understanding.** Why do canary dashboards need metrics split by canary and control rather than one service-wide graph? — A small canary contributes little to service totals: 20% errors on 5% of traffic raise the total to only 1% (workbook). Split by population, the canary's 20% stands out against the control's baseline.
2. **Hand calculation.** Baseline errors 1%, canary 5%, one-sided α = 0.05 (z = 1.645), power 80% (z = 0.842), canary share f = 0.05, traffic 600/min. How many total requests and minutes? — Δ = 0.04; σ_c² = 0.0475, σ_b² = 0.0099. Bracket = 0.0475/0.05 + 0.0099/0.95 = 0.95 + 0.01042 = 0.9604. (z sum)² = 2.487² = 6.183. N = 6.183 × 0.9604 / 0.0016 = 3,711 requests; 3,711/600 = 6.2 minutes (matches output 6.2). Canary requests 186.
3. **Boundary / counterexample.** A team checks a canary's p-value every minute and stops at the first p < 0.05. They say "our false-alarm rate is 5%". Correct? — No. Each look is another chance to cross by luck. In the example, 60 looks give 30% false alarms; Johari et al. report >30% with 10,000 observations and 100% in the limit. Use one planned look, split α across looks (z > 3.14 for 60), or an always-valid test (mSPRT).
4. **Evidence judgment.** Shadow mode shows 4% overall decision disagreement between v1 and v2, roughly what retraining usually causes. Ship? — Not yet: break disagreement down by slice and client. In the example, the healthy traffic disagrees 2.7% but slice B 28.8%, revealing a parser bug. Disagreement says the models differ, not which is right; wait for delayed labels or run a small canary on the outcome metric.
5. **Transfer / method choice.** A fraud model's labels arrive after 30 days; a bad model costs money directly; inference is cheap. Canary or shadow first? — Shadow first: users (and money) are not exposed, inference is cheap so duplicating it is affordable, and prediction disagreement, score distributions and slice checks are available immediately. Then a small, long canary (or held-out evaluation once labels arrive) because shadowing cannot show downstream effects of acting on v2's decisions.

## Chinese terminology

| English | 中文 |
|---|---|
| canary, canary release | 金丝雀，金丝雀发布 |
| canary analysis / evaluation | 金丝雀分析 / 评估 |
| control (population), baseline | 对照组，基线 |
| canary fraction / duration | 金丝雀比例 / 时长 |
| shadow deployment, shadow mode | 影子部署，影子模式 |
| traffic teeing / mirroring | 流量复制（teeing）/ 镜像 |
| error budget | 错误预算 |
| SLO / SLI | 服务等级目标 / 服务等级指标 |
| false alarm (false positive) | 误报（假阳性） |
| Type I error | 第一类错误 |
| power | 功效 |
| peeking / continuous monitoring | 偷看 / 持续监视 |
| fixed-horizon test | 固定样本量检验 |
| sequential test | 序贯检验 |
| always-valid p-value | 始终有效的 p 值 |
| mixture sequential probability ratio test (mSPRT) | 混合序贯概率比检验（mSPRT） |
| alpha spending | α 分配 |
| minimum detectable effect (MDE) | 最小可检测效应（MDE） |
| prediction disagreement | 预测分歧 |
| slice | 切片 |
| delayed labels | 延迟标签 |
| before/after comparison | 前后对比 |
| attributable metric | 可归因的指标 |

## Pitfalls for the writer

- The workbook avoids deep statistics on purpose; statistical claims come from Kohavi and Johari, and our own formulas are labelled as ours.
- Johari's ">30%" is for N(0,1) data with 10,000 observations and continuous monitoring (App. C); our 30.0% is a different, synthetic setting (60 looks). Do not merge them.
- The mSPRT is valid under its model; our implementation uses a normal approximation with a re-estimated variance, so its 1.3% is empirical, not a theorem.
- Within a fixed cap, sequential tests trade power on small effects for early stopping on large ones; do not claim they are uniformly better (Johari App. A: sometimes 2–3× longer).
- TF-Serving's "canary" is teeing (what this article calls shadow); say so.
- Shadow mode cannot measure user reactions or downstream effects of acting on predictions, and side-effecting calls must be suppressed.
- Disagreement is not error: it does not say which model is right.
- All example numbers are synthetic.
