# demand-forecasting — fact sheet (batch 019)

## Scope

**This article answers:** how forecasting changes when the series is product or service demand and the forecast feeds a decision (how much to stock, order or staff). Four problems: (1) intermittent demand, with many zero periods, and Croston's method; (2) hierarchical and grouped demand (product × location) and coherent forecasts via bottom-up, top-down and reconciliation (OLS, WLS, MinT); (3) observed sales are not demand: stock-outs censor sales, and promotions, prices and events shift demand; (4) turning a forecast distribution into an order quantity (newsvendor critical fractile = a quantile). The M5 retail competition shows these at scale.

**Neighbouring topics (catalogue IDs):**
- Published, link: `regression-metrics` (MAE vs RMSE optimal forecasts, MASE, pinball loss), `quantile-regression` (the quantile behind the newsvendor order), `cost-sensitive-learning`, `bayesian-decision-theory`, `survival-analysis` (censoring, by analogy), `gradient-boosting`, `lightgbm`, `cross-validation`, `data-leakage`, `concept-drift`, `uncertainty-calibration`, `exponential-poisson` (Poisson counts).
- Batch-019 siblings, inline code only: `time-series-forecasting` (general methods: benchmarks, ETS, ARIMA, backtests — do not repeat), `supply-chain-ai` (inventory and network decisions beyond one item), `tabular-prediction`.

## Kind and level

`engineering`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `hyndman-fpp3-2021-scoped-019` (new, shared with time-series-forecasting) | Hyndman & Athanasopoulos, *Forecasting: Principles and Practice*, 3rd ed. Pre-cutoff Internet Archive snapshots read in full for this topic: §11.1 Hierarchical and grouped time series (2026-05-31), §11.2 Single level approaches (2026-01-23), §11.3 Forecast reconciliation (2026-03-08), §13.2 Time series of counts (2026-01-23), §13.4 Forecast combinations (2026-08-27); §5.8 and §5.9 as for the sibling. The live site (updated 10 Nov 2026, after the cutoff) chapter 11 and 13 pages were also read and agree. Not read: §11.4–11.6 (forecasting Australian tourism, prison population, reconciled distributional forecasts). |
| `makridakis-m5-accuracy-2022-scoped-019` (new, shared) | Makridakis, Spiliotis & Assimakopoulos, M5 accuracy competition, IJF 38(4) 2022; authors' preprint of 6 Oct 2020 read in full (§§1–6, Tables 1–6). Publisher refused automated access. |
| `wickramasuriya-mint-2019-scoped-019` (new) | Wickramasuriya, Athanasopoulos & Hyndman, "Optimal forecast reconciliation for hierarchical and grouped time series through trace minimization", JASA 114(526), 804–819 (2019). Read the Monash working paper 22/17 (text dated 23 Jan 2018) from robjhyndman.com/papers/mint.pdf: abstract, §1, §§2.1–2.4, §3 opening and §3.1 set-up, §4 (tourism application prose), §5. Not read: §§3.2–3.5, appendices, table entries. Note: the paper uses m for the total number of series and n for bottom series, the reverse of FPP3; the article uses FPP3's convention (n total, m bottom). |
| `wang-freshretailnet-2025-scoped-019` (new) | Wang et al., "FreshRetailNet-50K: A Stockout-Annotated Censored Demand Dataset…", arXiv:2505.16319v5 (18 June 2026; v1 May 2025; preprint under review). Main text read: abstract, §§1–7. Not read: appendices. v6 (20 Nov 2026) post-dates the cutoff and was not used. |
| `gneiting-point-forecasts-2011-scoped-018` (reuse, row unchanged) | Gneiting, "Making and Evaluating Point Forecasts", arXiv:0912.0902v2. Re-read for this topic: §3.3 opening, Eq. (24) (asymmetric piecewise linear scoring function S_α(x,y) = (1(x ≥ y) − α)(x − y)), its strict consistency for the α-quantile, Theorem 3.3, and the sentence that the α-quantile is the Bayes rule under (24) (pp. 21–22). |

Not read (not cited): Croston 1972; Syntetos & Boylan 2001 and 2005 (repository copies refused or had no full text; Croston's bias is cited only as FPP3 states it); Hyndman et al. 2011; Athanasopoulos et al. 2009; any newsvendor textbook (the newsvendor mapping below is our derivation from Gneiting's Eq. 24); the M5 uncertainty paper; FreshRetailNet appendices.

Notes consulted for orientation only: none from the user's Obsidian vault.

## Key claims

1. Most forecasting methods assume a continuous sample space; with small counts (0, 1, 2, …) methods for non-negative integers are needed. [fpp3 §13.2]
2. Croston's method (Croston 1972) splits an intermittent series into the non-zero demand sizes q_i and the inter-arrival times a_i, applies simple exponential smoothing to each, and forecasts q̂/â per period. [fpp3 §13.2]
3. Croston's method has no underlying stochastic model, so there are no algebraic prediction intervals, and its forecasts are known to be biased (Syntetos & Boylan 2001, as cited). Croston himself used α = 0.1 for both series. [fpp3 §13.2]
4. M5 was the first M competition with intermittent series (sporadic demand with many zeros), typical of store- and product-level retail sales. [M5 §1]
5. Because absolute errors are optimised by the median, they reward forecasts near zero on intermittent series; M5 therefore used a squared-error measure (RMSSE) to target mean sales. [M5 §3.4]
6. In M5, seasonal naive beat Croston by 37.8% at the top level but Croston beat seasonal naive by 13.0%, 20.2% and 27.0% at the three lowest (product-level) aggregation levels; SES was on average 1.3% less accurate than Croston. [M5 §5.1, Table 4]
7. Hierarchical time series nest (total → states → regions); grouped time series can be disaggregated by crossed attributes in more than one order (e.g., by product and by location). [fpp3 §11.1]
8. Coherent forecasts add up across the structure. Bottom-up forecasts the bottom level and sums; it loses no information to aggregation but bottom-level data can be noisy. [fpp3 §11.2]
9. Top-down forecasts the total and splits it with proportions (historical average proportions, proportions of averages, or forecast proportions); it is simple and reliable for aggregates and useful for low counts, but loses information about individual series (e.g., differing seasonal patterns) and historical proportions tend to be less accurate than bottom-up at lower levels. [fpp3 §11.2]
10. Top-down methods do not give unbiased coherent forecasts even when the base forecasts are unbiased. [fpp3 §11.2–11.3]
11. All linear coherent approaches can be written ỹ = S G ŷ, where ŷ are base forecasts of all series, G maps them to the bottom level, and the summing matrix S adds them up. [fpp3 §11.3; MinT §2.1 Eq. 2]
12. Coherent forecasts stay unbiased if S G S = S. [fpp3 §11.3; MinT §2.1]
13. MinT chooses G to minimise the trace (sum of error variances) of the coherent forecast errors subject to S G S = S, giving G = (S′W_h⁻¹S)⁻¹S′W_h⁻¹, where W_h is the covariance of base forecast errors. [MinT §2.3 Theorem 1; fpp3 §11.3]
14. Special cases: W = kI gives OLS reconciliation; W = k·diag(Ŵ_1) is WLS with variance scaling; W = k·diag(S1) is structural scaling (useful when residuals are unavailable); sample covariance (MinT-sample) or a shrinkage estimator (MinT-shrink) when series are many relative to time points. [fpp3 §11.3; MinT §2.4]
15. MinT reconciled forecasts are at least as good as the incoherent base forecasts in a W_h⁻¹-weighted squared-error sense. [MinT §2.3]
16. On 555 Australian tourism series, MinT-shrink improved on base forecasts at all levels and bottom-up was the least accurate, losing especially at aggregate levels; fewer than 50% of bottom-level models included seasonality. [MinT §4]
17. M5 data: 42,840 series at 12 aggregation levels built from 3,049 products × 10 stores × 3 states (product, department, category; store, state); forecasts submitted only for the 30,490 bottom series and summed, so coherent by construction. [M5 §3.2–3.3, Table 1]
18. In M5, many teams tried well-known reconciliation methods but failed, probably because of the data size, the complex hierarchy, non-negativity and computational cost; different methods were best at different levels ("horses for courses"). [M5 §4.1, §5.1]
19. M5 explanatory variables included prices, SNAP days (a promotion-like indicator) and special events; exponential smoothing with promotions and events (ESX) was 5.7% better on average than without (ES td), and ARIMAX 13% better than ARIMA td; all winners used external information and price features mattered. [M5 §3.2, §4.3 Finding 7, Table 4]
20. M5 scored point accuracy only, not Walmart's costs; translating accuracy into inventory savings depends on holding costs, replenishment policy, backlog and lost-sales assumptions that were not available. [M5 §5.2]
21. Stock-outs censor sales: recorded sales stop at the available stock, so models trained on sales underestimate demand, which can perpetuate further stock-outs. [Fresh abstract, §1]
22. Public retail datasets such as M5 do not distinguish true zero demand from zero sales caused by stock-outs. [Fresh §2.1, Table 1]
23. In FreshRetailNet-50K (898 stores, 18 Chinese cities, March–June 2024, hourly), stock-out rates rise from below 2% after the 6 a.m. restock to 26% by 8 p.m., and deeper discounts go with more stock-outs: censoring is not random. [Fresh §3.1, §3.3]
24. Reconstructing latent demand during stock-outs and then forecasting improved accuracy by 2.73% and reduced systematic underestimation from 7.37% to near zero in that paper's two-stage experiment; it reports promotions with median sales uplift of 1.43×. [Fresh abstract, §3.2]
25. The asymmetric piecewise linear loss S_α(x,y) = (1(x ≥ y) − α)(x − y) is strictly consistent for the α-quantile; the α-quantile is the Bayes rule (optimal point forecast) under it. [Gneiting §3.3, Eq. 24]
26. (Derivation, ours) With overage cost c_o per unsold unit and underage cost c_u per unit of unmet demand, the cost equals (c_u + c_o)·S_α with α = c_u/(c_u + c_o); hence the cost-minimising order is the α-quantile of the demand distribution (the newsvendor critical fractile).

## Equations

Croston's method (demand size q, inter-arrival time a):
$$\hat q_{i+1}=(1-\alpha)\,\hat q_i+\alpha\,q_i,\qquad \hat a_{i+1}=(1-\alpha)\,\hat a_i+\alpha\,a_i,\qquad \hat y_{T+h\mid T}=\frac{\hat q}{\hat a}$$

Linear reconciliation and MinT:
$$\tilde{\mathbf y}_h=\mathbf S\mathbf G\hat{\mathbf y}_h,\qquad \mathbf G=(\mathbf S^\top\mathbf W_h^{-1}\mathbf S)^{-1}\mathbf S^\top\mathbf W_h^{-1}$$

Censored likelihood (our formulation; stock s_t, observed sales y_t, Poisson pmf p):
$$L(\mu)=\prod_{t:\,y_t<s_t}p(y_t;\mu)\prod_{t:\,y_t=s_t}\Pr(D\ge s_t;\mu)$$

Newsvendor cost and order (our derivation from Gneiting Eq. 24):
$$c_o\,(q-D)^+ + c_u\,(D-q)^+=(c_u+c_o)\,S_\alpha(q,D),\qquad q^*=F^{-1}\!\left(\frac{c_u}{c_u+c_o}\right)$$

## Worked example (example.py; synthetic, seed 42, < 1 s)

1. Intermittent demand: each day a sale occurs with probability 0.25, size 1 + Poisson(3); true mean 1.00/day. 400 replications, 200 training days, 28 test days, α = 0.1. Share of zero days (one series) 0.80. Mean final forecast: SES 1.021, Croston 1.047; sd of forecast across replications: SES 0.470, Croston 0.239; test MSE: SES 3.920, Croston 3.774. Test MAE of always-0 0.997 vs always-1 (the true mean) 1.493.
2. Hierarchy Total = A + B, A = AA + AB, B = BA + BB; quarterly, 64 quarters; bottom series = random-walk level + seasonal cosine (A's children and B's children in opposite phase) + noise sd 6. Base forecasts: seasonal SES per series (α by grid). 21 origins (40–60), horizons 1–4. Mean |Total − sum of bottom base forecasts| = 1.69. RMSE (Total, A, B, bottom average): base 12.84 / 9.45 / 9.73 / 6.92; bottom-up 13.06 / 9.11 / 9.69 / 6.92; top-down (average historical proportions) 12.84 / 16.63 / 16.68 / 10.53; OLS 12.84 / 9.34 / 9.65 / 6.95; WLS structural 12.87 / 9.26 / 9.65 / 6.93; MinT (sample covariance of in-sample one-step residuals) 13.05 / 9.18 / 9.36 / 6.92.
3. Censoring: demand Poisson(30), stock 30/day, 365 days. Mean true demand 29.85, mean sales 27.77, stock-out days 0.53; mean sales on days without a stock-out 25.27; censored-Poisson maximum-likelihood estimate 29.96.
4. Newsvendor: price 4, cost 1, no salvage → c_u = 3, c_o = 1, fractile 0.75; demand Poisson(30). Order the mean 30: expected cost 8.716, fill rate 0.927. 0.75-quantile of true demand q = 34: cost 7.100, fill 0.974. 0.75-quantile using the raw sales mean q = 31: cost 7.910, fill 0.942. Using the censored fit q = 34: cost 7.100, fill 0.974. Cost-minimising q by search: 34.

Interpretation: Croston is slightly biased upward here but steadier, with slightly lower MSE; MAE would prefer forecasting zero, a useless order. Reconciliation changes little in this small hierarchy; top-down with fixed historical proportions is much worse at the middle and bottom because A and B have opposite seasons that cancel in the total. Averaging sales understates demand by about 2 units/day; dropping stock-out days makes it worse (selection bias); a censored likelihood recovers it. Ordering the mean loses money when underage costs three times overage; the censored forecast leads to the right order, the raw one to an order 3 units short. All numbers come from one seed, not tuned.

## Exercises (with answers)

1. (Understanding) Why can't a store simply forecast "average sales"? Answer: sales are capped by stock, so averages of censored sales underestimate demand (toy: 27.77 vs 29.85); averaging only non-stock-out days is worse (25.27), because those are low-demand days. Stock status must be recorded and modelled (FreshRetailNet).
2. (Hand calculation) (a) Croston with α = 0.1, q̂ = 4, â = 4; the next demand is 6 units after a gap of 2 periods. New forecast? q̂ = 0.1·6 + 0.9·4 = 4.2; â = 0.1·2 + 0.9·4 = 3.8; forecast 4.2/3.8 ≈ 1.105 per period. (b) Price 10, cost 6, salvage 2: c_u = 4, c_o = 4, fractile 0.5 → order the median. (c) Demand ~ Normal(100, 20²), c_u = 3, c_o = 1: q* = 100 + 0.674·20 ≈ 113.5.
3. (Boundary) A forecaster minimises MAE on daily product sales that are zero 80% of the time. What happens? The MAE-optimal point is the median, 0; in the toy always-0 has MAE 0.997 vs 1.493 for the true mean. An order of zero is useless; M5 used squared errors for this reason. For ordering, forecast the needed quantile instead.
4. (Evidence judgment) A vendor claims "reconciliation always improves forecasts". Answer: MinT is guaranteed at least as good as base forecasts only in a weighted squared-error sense with the true W; with estimated W it can lose at some levels (toy: MinT-sample Total RMSE 13.05 vs base 12.84, but better at B 9.36 vs 9.73). The MinT tourism study found consistent gains with shrinkage; M5 teams struggled to apply reconciliation at scale.
5. (Transfer) A bakery with 30 products and 5 shops: plan. Answer: record stock-outs and promotions; use bottom-up or reconciled forecasts across product × shop; forecast distributions (quantiles), not just means; set each order at the c_u/(c_u+c_o) quantile; for slow items consider Croston-type or count models; evaluate with backtests and cost, not only accuracy.

## Chinese terminology

| English | Chinese |
|---|---|
| demand forecasting | 需求预测 |
| intermittent demand | 间歇性需求 |
| demand size / inter-arrival time | 需求量 / 需求间隔 |
| Croston's method | Croston 方法 |
| hierarchical / grouped time series | 层级时间序列 / 分组时间序列 |
| coherent forecasts | 一致的预测（可加总一致） |
| bottom-up / top-down / middle-out | 自下而上 / 自上而下 / 由中间向外 |
| base forecast | 基础预测 |
| summing matrix | 求和矩阵 |
| forecast reconciliation | 预测调和 |
| minimum trace (MinT) | 最小迹（MinT） |
| structural scaling | 结构缩放 |
| censored demand / stock-out | 截尾需求 / 缺货 |
| latent demand | 潜在需求 |
| promotion | 促销 |
| newsvendor problem | 报童问题 |
| critical fractile | 临界分位（临界比） |
| underage / overage cost | 缺货成本 / 过剩成本 |
| fill rate | 满足率 |
| order quantity | 订货量 |

## Pitfalls for the writer

- Do not repeat the general method material; link `time-series-forecasting` as inline code (unpublished sibling).
- Croston's bias is cited via FPP3 only; Syntetos & Boylan were not read. The toy's upward bias is small and from one setting.
- The newsvendor mapping is our derivation from Gneiting's Eq. (24); Gneiting does not mention newsvendors.
- The censored likelihood formula is our formulation; FreshRetailNet uses learned imputation models, not this likelihood.
- FreshRetailNet is one company's data and a preprint under review; its 2.73% and 7.37% figures are from its own experiment.
- M5 numbers are from the 2020 preprint; M5 measured accuracy, not cost.
- MinT notation: the paper swaps m and n relative to FPP3. Use FPP3's.
- The hierarchy toy does not show reconciliation winning everywhere; report it honestly.

## Checker corrections (independent AI check, 2026-12-04)

- Claim 18: the M5 statement that many teams tried well-known reconciliation methods and failed is in §5.3 (Directions for future research) of the preprint, not §5.1. The "horses for courses" point is in §4.1 and §5.3.
- Claim 19: the 5.7% average gain of ESX over ES td is from §5.1 with Table 4; §4.3 Finding 7 rounds it to 6%.
- Worked example, hierarchy: MinT (sample) at the total (13.05) is second worst, not worst; bottom-up (13.06) is worst there. OLS (12.84, 9.34, 9.65) and structural WLS (12.87, 9.26, 9.65) stay close to the base forecasts rather than "in between".
- FPP3 §5.9 defines the quantile score with a factor 2 relative to Gneiting's Eq. (24); the article now says the textbook's pinball loss is the same loss times 2.
- The M5 preprint PDF (45 pages) does contain Appendices A-B after the references; they were not read.
- Two FPP3 snapshots (§2.3 and §5.2, used by the sibling article) are dated 4 September 2026 itself; the shared source note now says "on or before 4 September 2026".
