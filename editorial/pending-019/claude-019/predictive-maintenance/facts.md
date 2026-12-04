# predictive-maintenance — fact sheet (batch 019)

## Scope

**This article answers:** what predictive maintenance is (using sensor data to estimate when equipment will fail, so that maintenance is done just before it is needed); how it differs from corrective (run-to-failure) and time-based (periodic) preventive maintenance; the two common problem framings, remaining-useful-life (RUL) regression and failure-within-a-horizon classification; why run-to-failure data are scarce and what censoring (machines still running at the end of the data) does to naive estimates; the NASA C-MAPSS turbofan benchmark and how it was generated; the asymmetric PHM08 score that punishes late warnings more than early ones; the piecewise-linear (capped) RUL target; and how predictions turn into a maintenance policy whose cost can be compared with simpler policies. A synthetic fleet with noisy sensors shows all of these.

**Neighbouring topics (catalogue IDs):**
- Published, link: `survival-analysis` (censoring, Kaplan–Meier; this article only applies it), `anomaly detection` neighbours `isolation-forest`, `one-class-svm`, `local-outlier-factor` (detecting that something is wrong, the first PdM stage), `imbalanced-learning` and `cost-sensitive-learning` (failures are rare and errors have unequal costs), `precision-recall`, `regression-metrics`, `ridge-regression`, `logistic-regression`, `kalman-filter` and `sensor-fusion` (filtering noisy sensor signals), `concept-drift` and `data-drift` (operating conditions change), `ml-monitoring`, `tabular-prediction`, `application-selection`, `edge-ai`.
- Batch-019 siblings, unpublished, inline code only: `time-series-forecasting`, `demand-forecasting`, `supply-chain-ai`, `industrial-inspection`.

## Kind and level

`engineering`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `saxena-cmapss-damage-2008-scoped-019` (new) | A. Saxena, K. Goebel, D. Simon, N. Eklund, "Damage Propagation Modeling for Aircraft Engine Run-to-Failure Simulation" — the copy on NASA NTRS (citation 20090029214) is titled "Damage Propagation Modeling for Aircraft Engine Prognostics", 9 pp., manuscript received 18 May 2008, written for the PHM'08 data challenge at the first international PHM conference (per its own text). Downloaded PDF, read in full as pdftotext output; page 7–8 rendered as images to read Eq. (9), its parameter values and Fig. 9. Sections I–VIII. |
| `ramasso-saxena-cmapss-review-2014-scoped-019` (new) | E. Ramasso, A. Saxena, "Review and Analysis of Algorithmic Approaches Developed for Prognostics on CMAPSS Dataset", Annual Conference of the PHM Society 2014 (page headers); NASA NTRS copy 20150007677. Read in full as pdftotext output: abstract, §1, §2 (Table 1), §3.1–3.4 (Tables 2–5), §4.1–4.3 (Tables 6–9), §5 guidelines (Fig. 1, steps 1–5), §6 conclusion, nomenclature. Table 10 (publication list) and references not read. |
| `serradilla-dl-pdm-survey-2020-scoped-019` (new) | O. Serradilla, E. Zugasti, U. Zurutuza, "Deep learning models for predictive maintenance: a survey, comparison, challenges and prospect", arXiv:2010.03207v1 (7 Oct 2020; only version), 34 pp. pdftotext. Read: abstract, §1, §2.1, §2.2 (2.2.1–2.2.6), §2.3 opening and list, §4.1–4.2 (incl. Eqs. 1–2 and Table 7 header), §5 (Table 8 and discussion), start of §6. Not read: §3 (catalogue of deep-learning works, §§3.1–3.7), Table 7 values, rest of §6, references. |
| `stanford-305b-survival` (reuse, unchanged row) | Stanford STATS305B course notes "Survival analysis" (Jupyter Book page). HTML fetched 2026-12-04 and read in full: data with right censoring (O, δ, X), estimands (remaining lifetime E(T − a ∣ T ≥ a)), hazard, Nelson–Aalen, models, the Censoring section (mouse-experiment example, right censoring, non-informative censoring likelihood), Nelson–Aalen with censoring, "What happens if we ignore censoring?", Kaplan–Meier product formula, bias when censoring is ignored, log-rank test. |

Not read / not cited: Zhang, Yang & Wang (2019) IEEE Systems Journal survey and Carvalho et al. (2019) Computers & Industrial Engineering review — no open full text found (publisher pages and a repository preview only); Susto et al. (2015) multiple-classifier PdM paper — no authorised open copy confirmed; Heimes (2008) and other PHM08 winning papers; the C-MAPSS user guide (Frederick et al. 2007); Saxena et al. 2008 "Metrics for evaluating performance of prognostic techniques".

Notes consulted for orientation only: none from the user's Obsidian vault.

## Key claims

1. Saxena et al. define prognostics as the estimation of remaining useful component life; RUL is expressed in units of time such as hours or cycles, and end of life is set by measurable operational thresholds chosen from user specifications. [saxena §II]
2. Reliable RUL estimates promise cost savings by avoiding unscheduled maintenance and increasing equipment usage, and let planners prepare logistics before a failure. [saxena §II]
3. Data-driven prognostics faces a lack of run-to-failure data: real data usually show a growing fault but rarely its evolution to failure; collecting it is slow and costly, and owners often keep fleet data private. [saxena §I; ramasso §1]
4. C-MAPSS (Commercial Modular Aero-Propulsion System Simulation) simulates a large commercial turbofan of the 90,000 lb thrust class in MATLAB/Simulink, with about 14 inputs (fuel flow and 13 health-parameter inputs for five rotating components). [saxena §III-A]
5. For the challenge data, only HPC (high-pressure compressor) flow and efficiency were degraded; degradation started from a random initial wear (bounded within about 1%) and grew exponentially until a failure criterion; the participants received 21 sensor-type outputs but not the health index. [saxena Tables 1–2, §IV-D, §V, §VI]
6. The health index was the minimum of several normalised operability margins (stall margins, EGT margin); failure was declared when it reached zero. [saxena abstract, §V-D]
7. Noise entered at several stages: degradation parameters drawn per unit, process noise from a mixture of two Gaussians, and sensor measurement noise; between-flight maintenance was folded into process noise, so efficiency and flow are not locally monotonic. [saxena §V, §V-C]
8. Six flight conditions combining altitude, Mach number and throttle angle were simulated for the challenge data. [saxena §V-D]
9. Training trajectories ran to the failure threshold, while test and validation trajectories were pruned to stop some time before failure; validation results got no score feedback until the competition closed. [saxena §VI]
10. The PHM08 score was deliberately asymmetric: late predictions are penalised more than early ones, and the penalty grows exponentially with the error. [saxena §VII, Fig. 9]
11. In the NTRS copy, Eq. (9) uses e^(−d/a1)−1 for d<0 and e^(d/a2)−1 for d≥0 with d = estimated − true RUL, and prints a1 = 10, a2 = 13; taken literally this would penalise early errors more, which contradicts the paper's own text and Fig. 9 (score ≈150 at +50, ≈45 at −50, matching scale 10 for late and 13 for early). The survey by Serradilla et al. writes the score with 13 for early and 10 for late errors. [saxena Eq. 9, Fig. 9 (rendered page 8); serradilla §4.2 Eq. 2]
12. Saxena et al. note the score could be improved: weight accuracy more when true RUL is short, and add a consistency measure because a fleet total can hide units predicted badly. [saxena §VII, Fig. 10]
13. Five C-MAPSS datasets exist: #1–#4 differ by number of fault modes (1 or 2) and operating conditions (1 or 6) and come with test ground truth; the PHM08 challenge sets #5T and #5V have hidden ground truth (scores only via NASA). Train/test units: #1 100/100, #2 260/259, #3 100/100, #4 249/248, #5T 218/218, #5V 218/435. [ramasso §2.1, Table 1]
14. Ramasso & Saxena found over 70 publications using C-MAPSS, of which 40 were unique algorithm papers; dataset #1 was used most (22/40) and #5T next (14/40); only 11 used the full training/testing split; the PHM08 score was used by 10/40. [ramasso §3, §3.1, Table 3, Table 5]
15. They found many inconsistent comparisons across these datasets and metrics, so not all reported comparisons are valid. [ramasso §1, §2.2, §6]
16. Approaches fall into three categories: direct mappings from sensor features to RUL (mostly neural networks), mappings via a 1-D health index then to RUL, and similarity-based matching against a library of run-to-failure trajectories. [ramasso §4.1–4.3]
17. Several papers used C-MAPSS for classification (diagnosis, degradation stages, anomaly detection as one-class classification) rather than RUL prediction. [ramasso §3.2]
18. EN 13306 (as summarised by Serradilla et al.) distinguishes improvement, preventive (periodical or predictive) and corrective maintenance; the survey states most companies rely on periodical and corrective strategies. [serradilla §1]
19. The survey describes PdM as stages: anomaly detection, diagnosis, prognosis and mitigation, preceded by preprocessing and feature engineering. [serradilla §2.2]
20. Failure data are rare because machines are designed and controlled to avoid failures; industrial data are mostly unlabelled and mostly normal operation. [serradilla §2.1, §5]
21. Prognosis methods: similarity-based, statistical (including survival models), time-series, and learning methods split into classification and regression. [serradilla §2.2.5]
22. Because C-MAPSS training data give no RUL label for the healthy phase, many works use a piecewise target: constant at R_max in the early period, then decreasing linearly; R_max near 130 is common. [serradilla §4.2]
23. Common C-MAPSS metrics are RMSE and the PHM08 score. [serradilla §4.2]
24. Most reviewed deep-learning PdM works were built and tested in research settings on prepared benchmark data rather than transferred to companies; deep models need much data and are hard to explain. [serradilla §5]
25. Right censoring: for some units only a lower bound on the event time is known (the event lies in [O, ∞)); observations are (O_i, δ_i, X_i). [stanford-305b Censoring]
26. Standard likelihood-based inference assumes censoring is non-informative. [stanford-305b Likelihood under censoring]
27. The Kaplan–Meier estimator is Ŝ(t) = ∏(1 − d_j/n_j) over event times up to t, where n_j counts units still at risk; ignoring censoring biases the estimate. [stanford-305b Kaplan–Meier; "Bias when we ignore censoring"]

## Equations

Capped (piecewise-linear) RUL target (form from serradilla §4.2; our symbols):
$$y_t=\min\big(T-t,\;R_{\max}\big)$$
T: failure cycle of the unit; t: current cycle; R_max: cap (we use 125; the survey reports values near 130 as common).

PHM08 score (serradilla Eq. 2; saxena Eq. 9 with the early/late scales as in its text and Fig. 9):
$$S=\sum_{i=1}^{n}s(d_i),\qquad s(d)=\begin{cases}e^{-d/13}-1, & d<0\\ e^{d/10}-1, & d\ge 0\end{cases}$$
d_i = predicted RUL − true RUL for unit i; n units.

Kaplan–Meier (stanford-305b):
$$\hat S(t)=\prod_{t_j\le t}\Big(1-\frac{d_j}{n_j}\Big)$$
t_j: observed failure times; d_j: failures at t_j; n_j: units still running just before t_j.

Cost rate of a maintenance policy (ours, renewal-style accounting):
$$\text{cost rate}=\frac{\sum_i c_i}{\sum_i \tau_i}$$
c_i = C_plan if unit i was maintained before failure, C_fail otherwise; τ_i = cycles unit i operated.

## Worked example (example.py; synthetic, seed 19, < 1 s)

World: each unit's wear starts at w0 ~ U(0, 0.05) and grows exponentially, w(t) = w0 + 0.05(e^{rt} − 1) with r ~ U(0.010, 0.022), plus small jitter; failure when wear reaches 1. Four sensors read wear with gains (1.0, 0.6, −0.8, 0) times a per-unit factor U(0.85, 1.15) plus Gaussian noise (sd 0.15/0.12/0.15/0.15); sensor 4 carries no signal. Features: 10-cycle window means, their squares, slope of sensor 1. Models: ridge regression on raw RUL ("linear target"), ridge on capped RUL (cap 125), logistic regression for RUL ≤ 30.

Printed numbers:
- Training fleet 100 units, life 138–296 cycles, mean 199.8.
- PHM08 per unit: −10 → 1.16, +10 → 1.72, −30 → 9.05, +30 → 19.09.
- 100 test units cut at a random cycle in [0.5T, T): true RUL 1 to 140.
  - linear target: RMSE 20.7 (all), 20.5 (true RUL ≤ 125), PHM08 1869, 59 late predictions.
  - capped target: RMSE 17.1, 16.3, PHM08 504, 66 late predictions.
- Failure within 30 cycles (28 positives among 100 test snapshots): logistic p ≥ 0.5 flags 25, TP 25, precision 1.00, recall 0.89; capped regressor RUL ≤ 30 flags 21, TP 21, precision 1.00, recall 0.75.
- Censoring: 300 new units watched 200 cycles: 175 failed, 125 running. True mean 197.0, true median 188; failed-only mean 165.6; censored-as-failures mean 180.0; Kaplan–Meier median 189.
- Policies on test fleet (C_fail 10, C_plan 1), cost per 1000 cycles: run to failure 50.12 (100 failures, 0 unused life); fixed interval every 138 cycles (chosen on training fleet) 7.25 (0 failures, 61.5 unused cycles per unit); act when predicted RUL ≤ 16 (threshold chosen on a separate validation fleet) 5.39 (0 failures, 13.8 unused cycles per unit).

Interpretation: capping the target removes the impossible task of predicting long RULs from a healthy-looking machine and lowers RMSE and especially the PHM08 score, though it produces more (small) late predictions. The classifier trained directly for the 30-cycle question has higher recall than thresholding the regressor. Ignoring censoring understates life (165.6 or 180.0 vs 197.0), while Kaplan–Meier gets the median (189 vs 188). A predictive threshold policy keeps the zero failures of a conservative fixed interval while wasting far less life. Costs, noise levels and the fleet are invented; the noise levels were raised once from a first draft so the toy was not trivially clean (seed unchanged). The fixed interval equals the shortest training life (138), so zero failures on test is partly luck of this fleet.

## Exercises (with answers)

1. (Understanding) Why do many C-MAPSS models cap the RUL target at about 125–130? Answer: early in life the sensors show almost no degradation, so a healthy unit with 250 cycles left looks the same as one with 150; a linear target asks the model for information that is not in the data. Capping says "far from failure" instead (serradilla §4.2). In the toy, RMSE fell from 20.7 to 17.1 and the PHM08 score from 1869 to 504.
2. (Hand calculation) Three engines have prediction errors d = −20, 0, +15 cycles. PHM08 score? Answer: e^{20/13} − 1 = 3.657; 0; e^{1.5} − 1 = 3.482; total ≈ 7.14. Also: an early error of 13 cycles and a late error of 10 cycles both score e − 1 ≈ 1.72.
3. (Boundary/censoring) Six pumps: failures at 50, 80, 120 cycles; three still running at 100, 150, 150 when data end. Naive mean of failures? Kaplan–Meier median? Answer: naive mean 83.3. KM: at 50, 6 at risk → 5/6 = 0.833; at 80, 5 at risk → 0.833 × 4/5 = 0.667; at 120, at risk are the units with time ≥ 120 (120, 150, 150) → 0.667 × 2/3 = 0.444. Median = 120. Counting the running pumps as failures, or dropping them, both understate life.
4. (Hand calculation, policy cost) Four units would fail at 100, 140, 160, 200 cycles. Failure costs 10, planned work 1. Cost per 1000 cycles for run-to-failure and for a fixed 120-cycle interval? Answer: run to failure 40/600 → 66.7. Fixed 120: unit 1 fails at 100 (10, 100 cycles), three planned at 120 (3, 360 cycles) → 13/460 → 28.3.
5. (Transfer/method choice) A maintenance crew must be booked 30 cycles ahead, and only 40 run-to-failure histories exist. Regression or classification? Answer: the decision is "will it fail within 30 cycles?", so a classifier (or a survival model) trained for that horizon targets it directly; in the toy it had recall 0.89 vs 0.75 for a thresholded regressor. With few histories, prefer simple models and similarity- or health-index-based methods (ramasso §4), use the censored units through survival methods, and judge the choice by policy cost, not RMSE alone.

## Chinese terminology

| English | Chinese |
|---|---|
| predictive maintenance (PdM) | 预测性维护 |
| corrective maintenance / run to failure | 事后维修（纠正性维护）/ 运行至失效 |
| preventive maintenance, time-based / periodic | 预防性维护，定期维护 |
| condition-based maintenance, condition monitoring | 基于状态的维护，状态监测 |
| remaining useful life (RUL) | 剩余使用寿命（RUL） |
| prognostics | 寿命预测（预后） |
| prognostics and health management (PHM) | 故障预测与健康管理（PHM） |
| health index | 健康指数 |
| run-to-failure data | 运行至失效数据 |
| failure threshold | 失效阈值 |
| piecewise-linear (capped) target | 分段线性（截顶）目标 |
| asymmetric scoring function | 非对称评分函数 |
| early / late prediction | 提前预测 / 滞后预测 |
| right censoring | 右删失 |
| Kaplan–Meier estimator | Kaplan–Meier 估计 |
| at risk | 处于风险中（风险集） |
| operating condition | 运行工况 |
| warning horizon | 预警时间窗 |
| cost rate | 单位运行成本（成本率） |
| fleet | 机群 / 设备群 |
| turbofan engine | 涡扇发动机 |
| high-pressure compressor (HPC) | 高压压气机（HPC） |

## Pitfalls for the writer

- C-MAPSS is a simulation; do not present it as real engine data. Toy results are not industrial performance.
- The Eq. (9) parameter values printed in the NTRS copy conflict with the paper's own text and figure; say so plainly and state which convention we use.
- The survey's claims about OEE >90%, ROI up to 1000% and 60% cost reduction are secondary citations inside the survey; do not use them.
- "Most companies rely on periodical and corrective maintenance" is the survey's statement, not a measured statistic.
- R_max "near 130" is the survey's description of common practice; our 125 is our choice.
- Our cost numbers, noise and thresholds are invented; the fixed-interval result (0 failures) is partly due to this fleet.
- The Zhang et al. and Carvalho et al. surveys were not read; do not cite them.

## Checker corrections (2026-12-04)

- Claim 11 is right, stated more exactly: Eq. (9) puts a1 in the early-error branch (d < 0) and a2 in the late-error branch (d ≥ 0), and the paper prints a1 = 10, a2 = 13. The text and Fig. 9 fit 13 for early and 10 for late errors.
- "Operating conditions mask the fault signal" is stated by Ramasso & Saxena 2014 §2.1 (item 3); Saxena et al. 2008 §V-D only says the margins change with operating conditions.
- The published title "Damage propagation modeling for aircraft engine run-to-failure simulation" (PHM 2008, Denver, pp. 1–9) is confirmed by the Ramasso & Saxena 2014 reference list.
- Worked example: the fixed-interval policy counts a service in the failure cycle itself as on time. With that convention the best interval on the training fleet is 138, equal to the shortest training life.
