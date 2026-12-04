# time-series-forecasting — fact sheet (batch 019)

## Scope

**This article answers:** what time-series forecasting is (predicting future values of a series from its own past, and sometimes from other variables); the patterns a forecaster looks for (trend, seasonality, cycles, remainder/noise); the four benchmark methods (mean, naive, seasonal naive, drift) that every new method must beat; exponential smoothing (simple, Holt, Holt-Winters) and the ETS state-space view in outline; ARIMA in outline (stationarity, differencing, AR and MA terms); "global" models fitted across many series ("cross-learning"); probabilistic forecasts (forecast distributions, prediction intervals, quantiles); honest evaluation with training/test splits and rolling-origin backtests (time-series cross-validation); and what the M5 competition (and, as summarised by the M5 paper, M1–M4) found. A synthetic monthly series runs all of this.

**Neighbouring topics (catalogue IDs):**
- Published, link: `regression-metrics` (MAE, RMSE, MAPE, sMAPE, MASE, pinball loss — link, do not re-derive), `quantile-regression`, `cross-validation` (forward chaining), `data-leakage` (temporal leakage), `concept-drift`, `data-drift`, `rnn`, `lstm`, `transformer`, `kalman-filter`, `state-space-models`, `gaussian-processes`, `linear-regression`, `gradient-boosting`, `lightgbm`, `uncertainty-calibration`, `calibration-metrics`, `conformal-prediction`, `bootstrap`.
- `autoregressive-models` is published but is about generative factorisations of joint distributions; mention only as a name clash, if at all.
- Batch-019 siblings, inline code only: `demand-forecasting` (intermittent demand, hierarchies, censoring, newsvendor), `supply-chain-ai`, `weather-forecasting`, `predictive-maintenance`, `tabular-prediction`.

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `hyndman-fpp3-2021-scoped-019` (new) | Rob J Hyndman and George Athanasopoulos, *Forecasting: Principles and Practice*, 3rd edition (OTexts, Melbourne; print edition May 2021), free online at otexts.com/fpp3. The live site says it was last updated 10 November 2026 (after the fact cutoff), so every passage used here was read in an Internet Archive snapshot of the old one-section-per-page edition dated before 2026-09-04, and cross-checked against the live chapter pages (also read). Snapshots read in full (HTML to text): §2.3 Time series patterns (2026-09-04), §3.2 Time series components (2026-02-05), §5.2 Some simple forecasting methods (2026-09-04), §5.5 Distributional forecasts and prediction intervals (2026-05-31), §5.8 Evaluating point forecast accuracy (2026-08-04), §5.9 Evaluating distributional forecast accuracy (2026-06-18), §5.10 Time series cross-validation (2026-06-25), chapter 8 introduction (2026-07-26), §8.1 Simple exponential smoothing (2026-07-26), §8.2 Methods with trend (2026-01-23), §8.3 Methods with seasonality (2026-02-05), §8.5 Innovations state space models (2026-02-20), §8.6 Estimation and model selection (2026-01-23), §8.7 Forecasting with ETS models (2026-01-23), chapter 9 introduction (2026-01-23), §9.1 Stationarity and differencing (2026-02-05), §9.3 Autoregressive models and §9.4 Moving average models (2026-08-13), §9.5 Non-seasonal ARIMA models (2026-03-01), §9.10 ARIMA vs ETS (2026-01-23), §13.2 Time series of counts (2026-01-23), §13.4 Forecast combinations (2026-08-27), §13.7 Very long and very short time series (2026-05-31), and §11.1–11.3 (for the demand sibling). Read on the live site only: §8.4 (taxonomy) and §9.2 (backshift notation), which only support notation. Cited by section number. |
| `makridakis-m5-accuracy-2022-scoped-019` (new) | S. Makridakis, E. Spiliotis, V. Assimakopoulos, "M5 accuracy competition: Results, findings, and conclusions", *International Journal of Forecasting* 38(4), 1346–1364 (2022; volume, pages and DOI 10.1016/j.ijforecast.2021.11.013 per OpenAlex and RePEc). The publisher's site refused automated access (HTTP 403), so I read the authors' preprint "The M5 Accuracy competition: Results, findings and conclusions" (submitted to IJF, dated 6 October 2020, 37 pp. incl. references; copy uploaded by E. Spiliotis to ResearchGate and hosted at statmodeling.stat.columbia.edu). Read in full via pdftotext: abstract, §1–§6 (pp. 2–34), Tables 1–6, figure captions; references skimmed. Appendices A–B are not in that PDF and were not read. Numbers are those of the preprint; the journal version may differ slightly. |

Not read (not cited): the M4 paper (Makridakis, Spiliotis & Assimakopoulos, IJF 36(1), 54–74, 2020): the publisher refused automated access (HTTP 403) and no repository copy was found. Every M4 statement below is attributed to the M5 preprint's own summary of M4. Also not read: the M5 uncertainty paper, Bates & Granger 1969, Croston 1972, Hyndman et al. 2008, Hyndman & Koehler 2006 (the published `regression-metrics` article cites it).

Notes consulted for orientation only: none from the user's Obsidian vault.

## Key claims

1. A trend is a long-term increase or decrease in the data; it need not be linear. [fpp3 §2.3]
2. A seasonal pattern comes from calendar factors such as time of year or day of week and always has a fixed, known period; a series can have more than one seasonal pattern. [fpp3 §2.3]
3. A cycle is a rise and fall that is not of fixed frequency, often tied to economic conditions and usually lasting at least two years; people often confuse cycles with seasonality. [fpp3 §2.3]
4. An additive decomposition writes the series as seasonal + trend-cycle + remainder; a multiplicative one as their product, suited when seasonal swings grow with the level; a log transform turns multiplicative into additive. [fpp3 §3.2]
5. Four simple methods serve as benchmarks: mean (average of history), naive (last value), seasonal naive (last value from the same season), drift (naive plus the average historical change, i.e. a line through first and last observations). A new method that cannot beat them is "not worth considering". [fpp3 §5.2]
6. Naive forecasts are optimal when the data follow a random walk and work well for many economic and financial series. [fpp3 §5.2]
7. A point forecast is usually the mean of a forecast distribution; a prediction interval gives a range expected to contain the future value with a stated probability; for a normal forecast distribution an 80% interval is point ± 1.28 σ̂_h and a 95% interval point ± 1.96 σ̂_h. [fpp3 §5.5]
8. Point forecasts can be of almost no value without accompanying prediction intervals. [fpp3 §5.5]
9. Intervals usually widen with horizon; for the benchmarks the h-step standard deviation is σ̂√(1+1/T) (mean), σ̂√h (naive), σ̂√(k+1) (seasonal naive, k = number of complete seasonal years before T+h), σ̂√(h(1+h/(T−1))) (drift), assuming uncorrelated residuals. [fpp3 §5.5 Table 5.2]
10. When normality is doubtful, intervals can be built by bootstrapping residuals into many simulated future paths and taking percentiles. [fpp3 §5.5]
11. Forecast accuracy must be judged on data not used for fitting; residuals understate true forecast errors; a model that fits the training data well need not forecast well, and over-fitting is as bad as missing a pattern. A test set is typically about 20% of the sample and ideally at least as long as the maximum horizon. [fpp3 §5.8]
12. MAE-optimal forecasts are medians and RMSE-optimal forecasts are means; MASE scales errors by the in-sample MAE of the naive (or seasonal naive) method, so a value below 1 beats the average in-sample one-step benchmark. [fpp3 §5.8] (Details: link `regression-metrics`.)
13. Quantile forecasts are scored with the quantile score (pinball loss); the Winkler score scores an interval by its width plus a penalty for misses; averaging quantile scores over all probabilities gives the CRPS. [fpp3 §5.9]
14. Time-series cross-validation uses a series of test sets, each with a training set made only of earlier observations; accuracy is averaged over them; it is also called "evaluation on a rolling forecasting origin" and can be done for multi-step horizons. [fpp3 §5.10]
15. Forecast error typically grows with horizon (shown for drift on stock prices). [fpp3 §5.10]
16. Exponential smoothing (Brown 1959, Holt 1957, Winters 1960) forecasts with weighted averages of past observations whose weights decay exponentially with age. [fpp3 ch. 8 intro, §8.1]
17. Simple exponential smoothing has a flat forecast equal to the last level; α near 1 tracks recent data; α = 1 gives the naive forecast; parameters are chosen by minimising the in-sample one-step SSE. [fpp3 §8.1]
18. Holt's method adds a trend (slope) equation; damped trends flatten long-run forecasts and are among the most popular methods for automatic forecasting of many series. [fpp3 §8.2]
19. Holt-Winters adds a seasonal equation with period m; the additive form suits roughly constant seasonal swings, the multiplicative form swings proportional to the level. [fpp3 §8.3]
20. The ETS framework labels each innovations state-space model by Error, Trend, Seasonal; the state-space models give the same point forecasts as the methods but also forecast distributions and allow model selection by AICc. [fpp3 §8.5–8.7]
21. A stationary series has statistical properties that do not depend on when it is observed; trends and seasonality break stationarity; differencing stabilises the mean. [fpp3 §9.1]
22. ARIMA(p,d,q) combines d rounds of differencing with p autoregressive lags (a regression on its own past) and q moving-average terms (past forecast errors); "integrated" is the reverse of differencing. [fpp3 §9.3–9.5; §9.5 snapshot]
23. ETS and ARIMA are complementary: ETS describes trend and seasonality, ARIMA describes autocorrelation; linear ETS models are special cases of ARIMA but non-linear ETS models have no ARIMA counterpart, and the classes cannot be compared by AICc, only by cross-validation or a test set. [fpp3 ch. 9 intro, §9.10]
24. Combining forecasts (simple averages) often improves accuracy and a simple average has proven hard to beat. [fpp3 §13.4]
25. M5 asked for 28-day-ahead point forecasts of 42,840 hierarchically organised daily Walmart unit-sales series (3,049 products, 10 stores, 3 US states, 12 aggregation levels), daily data from 2011-01-29 to 2016-06-19 (1,969 days, about 5.4 years), with prices, promotions (SNAP days) and calendar events as explanatory variables; it ran on Kaggle from 3 March to 30 June 2020 and drew 5,507 teams. [M5 §1, §3.1–3.2, §3.6, Table 1]
26. M5 scored with RMSSE (squared errors scaled by the in-sample naive MSE) because many series are intermittent and absolute errors, optimised by the median, would reward forecasts near zero; scores were weighted by recent dollar sales (WRMSSE). [M5 §3.4]
27. Only 415 of 5,507 teams (7.5%) beat the best benchmark (exponential smoothing at product–store level, summed bottom-up); all top-50 teams beat it by more than 14% and the winner by 22.4%. [M5 §3.6, §4.1]
28. Most top methods used LightGBM gradient-boosted trees trained across many series ("cross-learning"); the winner averaged LightGBM models trained per store, store–category and store–department; all top-50 methods used cross-learning; combining, cross-validation over several 28-day windows and explanatory variables mattered. [M5 §4.2, §4.3 Findings 1–3, 6, 7]
29. The gains were largest at aggregate levels (about 40% average improvement at the top level) and small (about 3%) at the product, product–state and product–store levels, where errors also grew with horizon. [M5 §4.1]
30. As summarised by the M5 authors: M1–M3 found simple methods as accurate as sophisticated ones and that combining helps; M4 (2018, 100,000 series) was won by a hybrid of exponential smoothing and recurrent neural networks, with an XGBoost-weighted combination second, both built on statistical series-specific components; M5 was the first M competition where all top methods were "pure" ML and significantly beat all statistical benchmarks. The M5 authors caution that M5 covers one retail application and may not generalise. [M5 §4.3 Finding 1, §5.2, §6]

## Equations

Seasonal naive (m = seasonal period, k = ⌊(h−1)/m⌋):
$$\hat y_{T+h\mid T}=y_{T+h-m(k+1)}$$

Simple exponential smoothing (level ℓ, smoothing parameter α):
$$\ell_t=\alpha y_t+(1-\alpha)\,\ell_{t-1},\qquad \hat y_{T+h\mid T}=\ell_T$$

Additive Holt-Winters (level ℓ, slope b, season s; α, β*, γ):
$$\begin{aligned}\hat y_{t+h\mid t}&=\ell_t+h\,b_t+s_{t+h-m(k+1)}\\ \ell_t&=\alpha\,(y_t-s_{t-m})+(1-\alpha)(\ell_{t-1}+b_{t-1})\\ b_t&=\beta^*(\ell_t-\ell_{t-1})+(1-\beta^*)\,b_{t-1}\\ s_t&=\gamma\,(y_t-\ell_{t-1}-b_{t-1})+(1-\gamma)\,s_{t-m}\end{aligned}$$

ARIMA(p,d,q) on the d-times differenced series y′:
$$y'_t=c+\phi_1y'_{t-1}+\dots+\phi_py'_{t-p}+\theta_1\varepsilon_{t-1}+\dots+\theta_q\varepsilon_{t-q}+\varepsilon_t$$

Normal prediction interval (c = 1.28 for 80%, 1.96 for 95%):
$$\hat y_{T+h\mid T}\pm c\,\hat\sigma_h$$

## Worked example (example.py; synthetic, seeds 2019 and 7, < 1 s)

Series: 144 months = level 100 + slope 0.3/month + two-harmonic seasonal pattern (amplitude 12) + AR(1) noise (φ = 0.5, innovation sd 4). Methods: mean, naive, drift, seasonal naive, SES (α by grid on SSE), additive Holt-Winters (36-point grid on SSE), and a lag-feature linear regression (intercept, time index, lag 1, lag 12; least squares; recursive multi-step forecasts).

- Single split (train 1–132, test 133–144) MAE: mean 20.62, naive 8.35, drift 9.28, seasonal naive 6.11, SES 8.35, Holt-Winters 8.75, lag regression 6.18. Fitted SES α = 1.00 (so SES = naive); Holt-Winters (α, β*, γ) = (0.4, 0.01, 0.1).
- MASE scale = seasonal-naive MAE on months 1–96 = 5.58 (one fixed scale for all origins, a simplification).
- Rolling origin, 13 origins (96, 99, …, 132), h = 1–12: MAE / MASE / h=1 / h=12: mean 19.84/3.56/18.96/19.75; naive 10.65/1.91/5.57/6.97; drift 10.58/1.90/5.55/7.14; seasonal naive 6.35/1.14/4.73/6.97; SES 10.65/1.91/5.57/6.97; Holt-Winters 5.17/0.93/3.46/6.60; lag regression 5.52/0.99/3.14/7.44. Origins won: seasonal naive 3, Holt-Winters 8, lag regression 2.
- 80% interval coverage over the 13 origins: seasonal naive with σ̂√(k+1): all 0.756, h=1–3 0.744, h=10–12 0.769. Holt-Winters with a flat one-step σ̂ for every horizon: all 0.686, h=1–3 0.769, h=10–12 0.667.
- Global vs local (60 synthetic series, 36 training + 12 test months, each divided by its training mean; regression on intercept, lag 1, lag 12): mean MAE local 0.0400, global 0.0349, seasonal naive 0.0356; global better on 44 of 60 series; global coefficients [0.108, 0.46, 0.434].

Interpretation: on one split the seasonal naive wins and Holt-Winters looks worse than naive; over 13 origins Holt-Winters wins 8 and has the lowest MAE. A single test window can mislead. Naive and seasonal naive have identical errors at h = 12 because both then forecast the last observed value. Intervals that ignore horizon growth undercover at long horizons. Pooling short series into one model beats fitting each alone, but only slightly beats seasonal naive here. Seeds were not tuned; all numbers are from one synthetic world.

## Exercises (with answers)

1. (Understanding) Why must every new method be compared with naive and seasonal naive forecasts? Answer: they are cheap and often hard to beat; if a method cannot beat them it is not worth using (fpp3 §5.2). In M5, fewer than half the teams beat naive (48.4%) and 35.8% beat seasonal naive (M5 §3.6).
2. (Hand calculation) (a) Monthly data, T = 132, seasonal naive for h = 14: which observation? k = ⌊13/12⌋ = 1, so y_{132+14−24} = y_122. (b) σ̂ = 5: 80% half-width = 1.28 × 5 × √2 ≈ 9.05. (c) SES with α = 0.3, ℓ_{T−1} = 100, y_T = 110: ℓ_T = 0.3·110 + 0.7·100 = 103; all future forecasts 103. (d) Drift: y_1 = 50, y_T = 80, T = 31, h = 5: slope (80−50)/30 = 1, forecast 85.
3. (Boundary) In the toy, naive and seasonal naive have the same 12-step error (6.97), and SES equals naive. Why? At h = 12 seasonal naive returns y_{T+12−12} = y_T, the naive forecast; the fitted α = 1 makes SES's level equal the last value. Neither means the methods are equivalent at other horizons (h=1 errors 5.57 vs 4.73).
4. (Evidence judgment) A team reports one train/test split where its model beats Holt-Winters. What do you ask? Answer: a rolling-origin backtest over many origins and horizons, a scale-free metric (MASE), benchmarks included, and interval coverage. In the toy, the single split ranks Holt-Winters below naive, but over 13 origins it is best.
5. (Transfer) 5,000 weekly product series with two years of history each. Answer sketch: benchmarks (seasonal naive), one global model (e.g. gradient boosting on lags and calendar features) trained across series, rolling-origin evaluation over several windows of the planning horizon, MASE/RMSSE, quantile forecasts checked for coverage; cite M5 findings (cross-learning, combining, CV) but note M5 is one retail data set.

## Chinese terminology

| English | Chinese |
|---|---|
| time series forecasting | 时间序列预测 |
| trend / seasonality / cycle | 趋势 / 季节性 / 周期 |
| remainder (noise) | 余项（噪声） |
| decomposition | 分解 |
| forecast horizon | 预测步长（预测期） |
| benchmark | 基准方法 |
| mean / naive / seasonal naive / drift | 均值法 / 朴素法 / 季节朴素法 / 漂移法 |
| exponential smoothing (SES) | 指数平滑（简单指数平滑） |
| level / slope (trend) / seasonal component | 水平 / 斜率（趋势） / 季节分量 |
| Holt-Winters | Holt-Winters 方法 |
| damped trend | 阻尼趋势 |
| state-space model, ETS | 状态空间模型，ETS |
| stationarity, differencing | 平稳性，差分 |
| autoregressive (AR), moving average (MA) | 自回归，移动平均 |
| ARIMA | ARIMA（自回归积分移动平均） |
| forecast distribution | 预测分布 |
| prediction interval, coverage | 预测区间，覆盖率 |
| quantile forecast, pinball loss | 分位数预测，弹球损失（分位损失） |
| rolling forecasting origin / backtest | 滚动预测原点 / 回测 |
| time-series cross-validation | 时间序列交叉验证 |
| global model / cross-learning | 全局模型 / 跨序列学习 |
| forecast combination | 预测组合 |
| lag feature | 滞后特征 |

## Pitfalls for the writer

- FPP3's live edition post-dates the cutoff; cite the 3rd edition by section, and do not mention 2026 updates.
- M4 was not read; only the M5 preprint's summary of M4. Say "according to the M5 authors".
- M5 numbers come from the October 2020 preprint, not the typeset journal article.
- M5 is one retail data set; the authors themselves warn against generalising. Do not claim "ML beats statistics" in general.
- The 80% coverage numbers come from 13 overlapping origins on one synthetic series; they are noisy.
- MASE scale in the code is fixed on months 1–96, not recomputed per origin.
- The lag regression is linear; it is a stand-in for "ML on lag features", not a gradient-boosting model.
- Do not re-derive MASE/MAPE/pinball: link `regression-metrics` and `quantile-regression`.

## Checker corrections (independent AI check, 2026-12-04)

- example.py: the Holt-Winters seasonal update used the already-updated slope b_t instead of b_{t-1}, unlike the displayed equation and FPP3 §8.3. The order of the two updates was swapped. Only one printed number changed: the Holt-Winters flat-sd interval coverage over all horizons is 0.673, not 0.686 (h=1-3 0.769 and h=10-12 0.667 are unchanged). All other numbers above stand.
- The seasonal naive interval in the example uses sd times sqrt(k+1) with k = floor((h-1)/12) = 0 for every horizon 1-12, so its width is constant there; it does not widen within the 12-month horizon.
- The M5 preprint PDF (45 pages) does contain Appendices A-B after the references (paper and references on numbered pp. 1-38); they were not read. The source note's "not in that PDF" and "37 pp." were corrected.
- Two FPP3 snapshots (§2.3 and §5.2) are dated 4 September 2026 itself; the source note now says "on or before 4 September 2026".
- M5 §4.1: the roughly 3% gain is at levels 10, 11 and 12 (product, product-state and product-store), not only product and product-store.
