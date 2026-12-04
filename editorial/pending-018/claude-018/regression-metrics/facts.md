# regression-metrics — fact sheet (batch 018)

## Scope

**This article answers:** how to score numeric predictions. It defines the mean absolute error (MAE), mean squared error (MSE), root mean squared error (RMSE), the coefficient of determination R² (and why it can be negative out of sample), the mean absolute percentage error (MAPE) and its problems (division by values near zero, unequal treatment of under- and over-forecasts, need for a meaningful zero), the "symmetric" MAPE (sMAPE) and why it is not symmetric, the mean absolute scaled error (MASE) of Hyndman and Koehler (2006) for forecasts, scale dependence, and the central decision-theoretic point of Gneiting (2011): each loss rewards a particular point forecast (squared error the mean, absolute error the median, absolute percentage error a "median of order −1" that favours low forecasts, pinball loss a quantile). A synthetic example prints every number the article quotes.

**Neighbouring topics (catalogue IDs):**
- Published, link: `mean-squared-error` (derives that squared loss targets the conditional mean, MSE gradients and units; do not re-derive), `linear-regression` (least squares fitting), `quantile-regression` (pinball/check loss as a fitting objective; it owns the alias "pinball loss"), `robust-regression` (Huber loss for fitting with outliers), `model-evaluation` (baselines, splits, reporting), `bootstrap` (uncertainty of a metric), `overfitting`, `train-test-splits`, `uncertainty-calibration` (interval scores, regression calibration), `loss-functions`.
- Batch-018 siblings or unpublished, inline code only: `calibration-metrics`, `cross-validation`, `time-series-forecasting`, `demand-forecasting`, `confusion-matrix`, `precision-recall`, `roc-auc`, `pr-auc`, `effect-sizes`.

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `hyndman-koehler-mase-2006-scoped-018` (new) | R. J. Hyndman and A. B. Koehler, "Another look at measures of forecast accuracy", author-hosted preprint at robjhyndman.com/papers/mase.pdf (18 pp., dated 2 November 2005; journal version International Journal of Forecasting 22(4), 679–688, 2006, per Crossref metadata). PDF text extracted with pdftotext and read pp. 1–16 in full: title page, abstract (p. 2), §1 with Tables 1–3 and the discussion of infinite/undefined values (pp. 3–7), §2.1 scale-dependent measures (pp. 7–8), §2.2 percentage errors incl. sMAPE (pp. 8–9), §2.3 relative errors (pp. 9–10), §2.4 relative measures (pp. 10–11), §3 scaled errors and MASE (pp. 12–13), §4 M3 application with Table 4 (pp. 13–15), §5 conclusion (pp. 15–16). Not read: references (pp. 17–18) beyond the first entries; the published journal typeset version (page numbers below are the preprint's). |
| `gneiting-point-forecasts-2011-scoped-018` (new) | T. Gneiting, "Making and Evaluating Point Forecasts", arXiv:0912.0902v2 (7 Mar 2010); published in JASA 106(494), 746–762, 2011 (Crossref metadata). PDF text extracted; read pp. 1–16 (abstract; §1.1 Table 1 scoring functions and Tables 2–3 usage surveys; §1.2 simulation with Table 4; §1.3 discussion with Bayes rule Eq. (3), the β-family Eq. (4), Tables 5–6; definition of consistency; §1.4 plan; §2.1–2.3 including Definition 2.1, Theorems 2.2–2.8 and Eqs. (5)–(12)); p. 18 §3.1 opening and Theorem 3.1 (Savage, Bregman functions); p. 21 §3.3 opening, Eq. (24) asymmetric piecewise linear score and Theorem 3.3; pp. 26–28 §5 Discussion. Not read: §2.4 Osband's principle, §3.2, rest of §3.3 (expectiles), §3.4 CVaR, §4, appendices. Page numbers are the arXiv PDF's. |
| `sklearn-model-evaluation-1-7-scoped-018` (reuse, unchanged row from `confusion-matrix`/`precision-recall`) | scikit-learn 1.7 user guide page "3.4. Metrics and scoring" (page shows 1.7.2), HTML fetched 2026-12-04 and converted to text. For this topic I read: §3.4.1 "Which scoring function should I use?" (predicting vs decision making, strictly consistent scoring functions, the table of functionals and losses with its footnotes, the fictitious 99% quantile example, references); §3.4.6 opening (multioutput); §3.4.6.1 R² (definition, can be negative, constant mean model gets 0, not comparable across datasets, force_finite); §3.4.6.2 MAE; §3.4.6.3 MSE and RMSE; §3.4.6.4 MSLE (penalises under-prediction more); §3.4.6.5 MAPE (epsilon in the denominator; returned as a fraction, not a percentage); §3.4.6.6 median absolute error; §3.4.6.10 pinball loss (α = 0.5 gives half the MAE); §3.4.6.11 D² opening. Not read: §3.4.2–3.4.3, §3.4.6.7–3.4.6.9, §3.4.6.12, classification sections other than those listed in the row. Code outputs skimmed only. |

Notes consulted for orientation only: none from the user's Obsidian vault.

Not read (not cited): Makridakis (1993) on sMAPE; Goodwin & Lawton (1999); Koehler (2001); Armstrong & Collopy (1992); the published IJF typeset paper (paywalled); Hyndman's later textbook; Gneiting & Raftery (2007) §6 (the pinball loss is cited here through Gneiting 2011 Eq. (24) and scikit-learn).

## Key claims

1. Hyndman and Koehler write the forecast error as e_t = Y_t − F_t, the observation minus the forecast. [hk §2 p. 7]
2. MSE = mean(e_t²), RMSE = √MSE, MAE = mean(|e_t|), MdAE = median(|e_t|) are scale-dependent: useful for comparing methods on the same data, not across data sets with different scales. [hk §2.1 pp. 7–8]
3. RMSE is often preferred to MSE because it is on the same scale as the data; RMSE and MSE are more sensitive to outliers than MAE or MdAE. [hk §2.1 p. 8]
4. The percentage error is p_t = 100 e_t / Y_t; MAPE = mean(|p_t|). Percentage errors are scale-independent and so are used to compare across data sets. [hk §2.2 p. 8]
5. Percentage measures are infinite or undefined if any Y_t = 0, and have an extremely skewed distribution when any Y_t is close to zero; with small counts (intermittent demand) they cannot be used. [hk §2.2 p. 8]
6. Percentage errors assume a meaningful zero; they make no sense for temperatures in Fahrenheit or Celsius. [hk §2.2 pp. 8–9]
7. Hyndman and Koehler note that MAPE and MdAPE penalise positive and negative errors differently ("heavier penalty on positive errors than on negative errors"), which motivated the "symmetric" measures sMAPE = mean(200|Y_t − F_t|/(Y_t + F_t)). [hk §2.2 p. 9]
8. sMAPE still divides by a number close to zero when Y_t is near zero (F_t is then likely near zero too), can take negative values, and is not symmetric: for the same Y_t it penalises low forecasts more heavily than high ones. [hk §2.2 p. 9]
9. Relative errors (e_t divided by a benchmark's error) have infinite variance because the benchmark error can be near zero; with normal errors the ratio is Cauchy. [hk §2.3 p. 10]
10. "Percent better" counts how often a method beats the benchmark but says nothing about the size of the improvement. [hk §2.4 p. 11]
11. MASE scales each error by the in-sample MAE of the one-step naive (random-walk) forecast: q_t = e_t / ((1/(n−1)) Σ_{i=2}^{n} |Y_i − Y_{i−1}|), MASE = mean(|q_t|). It is independent of the scale of the data. [hk §3 p. 12]
12. MASE < 1 means the method's errors are on average smaller than the in-sample one-step naive errors; with multi-step forecasts one may scale by multi-step naive errors instead. In the M3 application, scaled errors of multi-step forecasts are typically above one because scaling uses one-step errors. [hk §3 p. 12; §4 p. 13]
13. MASE is infinite or undefined only when all historical observations are equal; the authors prefer it to RMSSE (less sensitive to outliers, easier to interpret) and to MdASE (less variable on small samples). [hk §3 pp. 12–13]
14. Hyndman and Koehler propose MASE as the standard for comparing accuracy across series on different scales; MAE may be preferred when all series share a scale, and MAPE when all data are positive and much greater than zero. [hk §5 pp. 15–16]
15. In their three real examples (an M3 series, Disney returns, lubricant sales), only MASE was finite and defined for all methods. [hk §1 pp. 3–7, Tables 1–3]
16. Gneiting: the squared error is the most popular scoring function in the surveyed 2008 journals, followed by absolute error and absolute percentage error; business surveys report heavy use of APE. [gneiting §1.1 pp. 2–3, Tables 2–3]
17. In Gneiting's simulation, a forecaster who always issued a very low value (the "pessimist") scored best under absolute error and absolute percentage error, although the statistician who predicted the true conditional mean was clearly more skilled. [gneiting §1.2 p. 5, Table 4]
18. If the scoring function S is known in advance, the optimal point forecast is the Bayes rule x̂ = argmin_x E_F S(x, Y): the mean of the predictive distribution for squared error, any median for absolute error. [gneiting §1.3 p. 7, Eq. (3)]
19. The absolute percentage error is a special case (β = −1) of a family whose optimal forecast is a "β-median": the median of a distribution with density proportional to y^β f(y). APE is consistent for med^(−1), which "tends to support severe underforecasts" compared with the mean or median. [gneiting §1.3 p. 7, Eq. (4); §2.3 p. 15; §5 p. 27]
20. A scoring function is consistent for a functional (mean, quantile, …) if the expected score is minimised by reporting that functional; a functional is elicitable if some strictly consistent scoring function exists. [gneiting §2.2 p. 12 Definition 2.1; §2.3 p. 14 Definition 2.5]
21. Scoring functions consistent for the mean are exactly the Bregman functions (Savage); squared error is one of them. [gneiting §3.1 p. 18 Theorem 3.1]
22. The asymmetric piecewise linear score S_α(x, y) = (1(x ≥ y) − α)(x − y) is strictly consistent for the α-quantile and is the basis of quantile regression. [gneiting §3.3 p. 21 Eq. (24)]
23. Using a scoring function that does not match the requested functional can give "grossly misguided inferences"; Gneiting asks that either the scoring function be fixed in advance or the target functional be named and evaluated with a consistent score. Optimising RMSE and APE at once is impossible because they are consistent for different functionals. [gneiting abstract p. 1; §5 pp. 26–28]
24. scikit-learn: R² = 1 − Σ(y_i − ŷ_i)²/Σ(y_i − ȳ)². Best score 1.0; it can be negative because a model can be arbitrarily worse; a constant model predicting the mean of y gets 0; it may not be meaningfully comparable across data sets. [sklearn §3.4.6.1]
25. scikit-learn's MAPE divides by max(ε, |y_i|) to avoid division by zero and returns a fraction, not a percentage (multiply by 100). [sklearn §3.4.6.5]
26. scikit-learn recommends choosing a target functional (mean, median, quantile) and a strictly consistent scoring function for it; its table lists squared error for the mean, absolute error for the median and pinball loss for quantiles, and says R² gives the same ranking as squared error. [sklearn §3.4.1]
27. scikit-learn: the pinball loss with α = 0.5 equals half the MAE. [sklearn §3.4.6.10]

## Equations

(Same in both languages.)

$$\mathrm{MAE}=\frac1n\sum_{i=1}^{n}|y_i-\hat y_i|,\qquad \mathrm{RMSE}=\sqrt{\frac1n\sum_{i=1}^{n}(y_i-\hat y_i)^2}$$
y_i observed value, ŷ_i prediction, n number of cases. MSE is RMSE squared.

$$R^2=1-\frac{\sum_{i=1}^{n}(y_i-\hat y_i)^2}{\sum_{i=1}^{n}(y_i-\bar y)^2}$$
ȳ is the mean of the evaluated y values (the test set's own mean).

$$\mathrm{MAPE}=\frac{100}{n}\sum_{i=1}^{n}\left|\frac{y_i-\hat y_i}{y_i}\right|,\qquad \mathrm{sMAPE}=\frac{100}{n}\sum_{i=1}^{n}\frac{2\,|y_i-\hat y_i|}{y_i+\hat y_i}$$

$$q_t=\frac{y_t-\hat y_t}{\frac{1}{T-1}\sum_{s=2}^{T}|y_s-y_{s-1}|},\qquad \mathrm{MASE}=\frac1h\sum_{t}|q_t|$$
T training observations, h forecast cases; the denominator is the in-sample MAE of the one-step naive forecast. (Hyndman–Koehler use n for the training length; renamed to T to avoid clashing with n above.)

$$\hat x=\arg\min_{x}\;\mathbb E_F\big[S(x,Y)\big]$$
F the forecaster's predictive distribution, S a scoring function.

$$S_\alpha(x,y)=\big(\mathbf 1[x\ge y]-\alpha\big)(x-y)$$
α the quantile level, x the forecast, y the outcome.

## Worked example (example.py; synthetic, seed 1806, < 1 s)

Printed numbers the prose quotes:
- 8 cases y = [12,15,9,20,17,11,14,18], forecast f = [13,14,10,18,18,12,13,16]: MAE 1.250, MSE 1.750, RMSE 1.323, R² 0.857, MAPE 8.67%. Replacing one forecast (case 4: 18 → 8, error 2 → 12): MAE 2.500, MSE 19.250, RMSE 4.387, R² −0.571, MAPE 14.92%. MAE doubles, RMSE more than triples (×3.3).
- Lognormal(0, 0.75) outcomes, 200000 draws: sample mean 1.327, median 1.002; theory mean exp(0.28125)=1.325, median 1, APE-optimal exp(−0.5625)=0.570 (the β = −1 median: for a lognormal(μ,σ), y^(−1) f(y) is lognormal(μ−σ², σ)). Grid search on the first 20000 draws: best constant for SE 1.338, AE 1.012, APE 0.575. On all draws: constant mean → MSE 1.3394 (best), MAE 0.7757, MAPE 100.85%; median → MSE 1.4452, MAE 0.7258 (best), MAPE 72.70%; APE-best 0.570 → MSE 1.9127, MAE 0.8384, MAPE 54.83% (best).
- MAPE near zero: actuals [20,22,19,0.5,21], forecasts [21,21,20,2,20], abs errors [1,1,1,1.5,1]: MAE 1.10, MAPE 63.9%; without the 0.5 day 4.9%.
- Asymmetry: forecast 100, actual 50 → APE 100.0%; forecast 100, actual 150 → 33.3%. sMAPE: actual 100, forecast 50 → 66.7%; forecast 150 → 40.0%.
- R² out of sample: 12 training points y = 2 + 3x + noise; degree 1: train 0.875, test 0.803; degree 10: train 0.991, test −0.566. Predicting the training mean on a test set shifted up by 1.5: R² −2.840.
- MASE: 60-step random walk with drift, 48 train, 12 test; naive forecast MAE 9.921, MASE 5.066; drift forecast MAE 4.442, MASE 2.268; multiplying the series by 1000 multiplies MAE by 1000 (9920.842; 4441.660) and leaves MASE unchanged. Intermittent counts with zeros: MAPE inf, MASE 0.729.
- Pinball on the lognormal draws: constant median 1.002 → pinball(0.5) 0.3629 (half of MAE 0.7258), pinball(0.9) 0.4930; constant 0.9-quantile 2.617 → 0.7782 and 0.2622 (best at 0.9); mean 1.327 → 0.3878 and 0.3878.

Interpretation: one big miss moves RMSE far more than MAE, and in-sample R² can even go negative. On skewed data the "best" constant forecast depends on the loss: mean for squared error, median for absolute error, a much lower value for APE — so MAPE rewards under-forecasting. MAPE explodes on a near-zero actual. Out-of-sample R² compares with the test set's own mean and goes negative for an overfit polynomial or a shifted test set. MASE is unit-free, stays finite with zeros, and values above 1 for multi-step forecasts reflect scaling by one-step naive errors.

## Exercises (with answers)

1. (Understanding) Why can two teams report RMSE 3.2 and RMSE 0.04 for equally good models? Answer: RMSE is scale-dependent (units of y). Compare on the same data or use a scaled measure such as MASE [hk §2.1, §3].
2. (Hand calculation) y = [10, 20, 40], ŷ = [12, 18, 30]. MAE, RMSE, MAPE, R²? Answer: errors 2, 2, 10 → MAE 14/3 ≈ 4.67; MSE (4+4+100)/3 = 36, RMSE 6; MAPE (20+10+25)/3 ≈ 18.33%; ȳ = 23.33, SST = 177.78 + 11.11 + 277.78 = 466.67, SSE = 108, R² = 1 − 108/466.67 ≈ 0.769. MASE: training series 10, 12, 11, 15 has naive in-sample MAE (2+1+4)/3 = 7/3; test errors 3 and −1 give MASE 2/(7/3) ≈ 0.857.
3. (Boundary) A model has R² = −0.3 on a test set. Is that a bug? Answer: not necessarily; R² compares with the test set's own mean, which the model never saw; a model can be worse than that constant (example: overfit degree-10 polynomial −0.566; shifted test set −2.840) [sklearn §3.4.6.1].
4. (Transfer/method choice) A retailer is scored by MAPE on daily sales of many products, some with zero-sale days. What happens and what should they use? Answer: MAPE is infinite on zero days and, where defined, rewards forecasts below the median [hk §2.2; gneiting §5]. Decide which functional is needed (mean for stock value, a quantile for service level), score with a consistent loss (squared error, pinball), and compare across products with MASE [hk §3, §5].
5. (Evidence judgment) A paper reports MAPE for one model and RMSE for another. Answer: not comparable; the losses reward different point forecasts and different scales; evaluate both models on the same data with a loss matched to the target functional [gneiting §5].

## Chinese terminology

| English | Chinese |
|---|---|
| regression metrics | 回归指标 |
| mean absolute error (MAE) | 平均绝对误差（MAE） |
| mean squared error (MSE) | 均方误差（MSE） |
| root mean squared error (RMSE) | 均方根误差（RMSE） |
| coefficient of determination R² | 决定系数 R² |
| mean absolute percentage error (MAPE) | 平均绝对百分比误差（MAPE） |
| symmetric MAPE (sMAPE) | 对称平均绝对百分比误差（sMAPE） |
| mean absolute scaled error (MASE) | 平均绝对标度误差（MASE） |
| naive (random-walk) forecast | 朴素预测（随机游走预测） |
| scale-dependent / scale-free | 依赖尺度 / 与尺度无关 |
| point forecast | 点预测 |
| scoring function | 评分函数 |
| consistent scoring function | 一致的评分函数 |
| functional (statistical) | 泛函（统计量） |
| Bayes rule (optimal point forecast) | 贝叶斯规则（最优点预测） |
| elicitable | 可引出的 |
| pinball loss | 弹球损失（与 quantile-regression 文章一致） |
| quantile | 分位数 |
| outlier | 离群值 |
| intermittent demand | 间歇性需求 |
| out of sample | 样本外 |
| under-forecast / over-forecast | 低估预测 / 高估预测 |

## Pitfalls for the writer

- The "heavier penalty on positive errors" sentence in Hyndman–Koehler is their wording; do not restate a sign convention beyond it. The concrete asymmetry we demonstrate is ours: for a fixed forecast, actuals below the forecast cost more APE than actuals above (bounded at 100% for under-forecasts with positive data vs unbounded for over-forecasts), and Gneiting's result that APE favours low forecasts.
- Gneiting's "severe underforecasts" claim is about the optimal point forecast under APE (β-median of order −1), not about every data set.
- The Hyndman–Koehler PDF read is the November 2005 preprint; cite its section numbers, not journal pages.
- MASE's denominator is the in-sample one-step naive MAE; in seasonal settings variants exist (not covered in the source read; do not describe).
- scikit-learn MAPE returns a fraction; our code multiplies by 100.
- sMAPE has several definitions in the literature; we use Hyndman–Koehler's (denominator Y_t + F_t without absolute values).
- Do not repeat the mean-squared-error article's derivation; link it.
- "R² as share of variance explained" holds for least-squares fits with an intercept on the training data; out of sample it is just 1 − SSE/SST (sklearn's definition).
