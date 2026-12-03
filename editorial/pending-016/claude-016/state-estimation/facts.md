# state-estimation — research fact sheet (batch 016)

Catalogue: `state-estimation|状态估计|State estimation` (robotics volume, `src/data/catalogue.txt` line 783).
Researched 2026-12-03 by a Claude research subagent. Fact cutoff 2026-09-04 (sources: Särkkä 2013; Barfoot 2017 book in a 2022 author-compiled version; nothing time-sensitive).

## Scope

**This article answers:** what does it mean to estimate the "state" of a robot or dynamic system from noisy, indirect measurements, and what is the general recursive machinery behind all filters? It is the **umbrella concept**. It covers: definition of state and of estimation; why uncertainty must be tracked; interoceptive vs. exteroceptive sensors (pointer only); the probabilistic state-space model (initial distribution, dynamic/motion model, measurement/observation model); the Markov and conditional-independence assumptions; filtering vs. prediction vs. smoothing distributions; batch vs. recursive estimation and why recursion gives constant cost per step; the Bayes filter (prediction by Chapman–Kolmogorov, update by Bayes' rule, normalisation); why the exact Bayes filter is implementable only in special cases (linear-Gaussian, finite state spaces) and which approximation families exist; observability (linear test via the observability matrix, intuition); estimator quality (bias, mean squared error; MAP vs mean in nonlinear problems); a short history (Gauss, Wiener, Kalman 1960, Stratonovich, Jazwinski's "Bayes filter").

**Belongs to neighbours (name, do not cover in depth):**
- `kalman-filter` — closed-form Bayes filter for linear-Gaussian models; only mention that it exists and is exact there.
- `extended-kalman-filter` — linearisation-based Gaussian approximation; one line.
- `particle-filter` — sample-based approximation; one line.
- `localization` — estimating a robot's pose in a known map (our grid example is a toy localisation, but do not teach Monte Carlo localisation, sensor models for lidar, etc.).
- `slam` — joint estimation of pose and map; one line.
- `sensor-fusion` — combining heterogeneous sensors (e.g., GPS + IMU); one line, citing Barfoot's examples.
- `bayes-theorem`, `conditional-probability`, `markov-chains` (published) — prerequisites; reused, not re-derived.
- `map-estimation`, `maximum-likelihood`, `gaussian` (published) — related.
- `hmm-speech` (published) — the same forward recursion in a discrete hidden Markov model for speech; related, not re-taught.
- `visual-servoing` (this batch) — needs online depth/pose estimates; related.
- Smoothing algorithms (RTS etc.) — mention by name only.

## Kind and level

- kind: `concept`
- level: `intermediate`

## Sources actually read

| id | what |
|---|---|
| `sarkka-bayesian-filtering-smoothing-2013-scoped-016` | S. Särkkä, *Bayesian Filtering and Smoothing* (Cambridge University Press, 2013, IMS Textbooks 3). Author PDF users.aalto.fi/~ssarkka/pub/cup_book_online_20131111.pdf (personal-use copy by the author), text extraction, printed page numbers. Read: table of contents; Preface p. ix (Stratonovich remark); Ch. 1 opening p. 1; §1.2–§1.5 pp. 7–14 (origins; Bayesian formulation eqs. 1.1–1.7; filtering/prediction/smoothing; algorithm families); §3.3 opening p. 31; Ch. 4 opening, §4.1–§4.2 pp. 51–56 (Definition 4.1, Properties 4.1–4.2, Example 4.1, eqs. 4.7–4.16, Theorem 4.1 with proof) and the first paragraph of §4.3 (Kalman model eqs. 4.17–4.18); §13.1 pp. 204–206 (which method to choose). |
| `barfoot-state-estimation-robotics-scoped-016` | T. D. Barfoot, *State Estimation for Robotics* (Cambridge University Press, 2017); author PDF "unofficial version compiled December 10, 2022" at asrl.utias.utoronto.ca/~tdb/bib/barfoot_ser17.pdf, text extraction, printed page numbers. Read: Ch. 1 pp. 1–4 (§1.1 history, timeline sidebar, §1.2 sensors and problem definition, start of §1.3); §3.1.3 end and §3.1.4 "Existence, Uniqueness, and Observability" pp. 46–50 (eqs. 3.34–3.48, Fig. 3.2) and the start of §3.1.5; Ch. 4 opening and §4.1 pp. 91–96 (stereo-camera example, MAP, bias, eqs. 4.6–4.13, Fig. 4.4); §4.2.1–§4.2.2 pp. 96–100 (Markov property, Bayes filter eqs. 4.14–4.20, two reasons it cannot be implemented exactly); first part of §4.2.3 pp. 100–101 (EKF history paragraph, eqs. 4.21–4.26 skimmed). |

Not read: Thrun, Burgard & Fox *Probabilistic Robotics* (no legitimately open copy used); Kalman 1960a/1960b; Jazwinski 1970; Stratonovich; Wiener 1950; any chapter of either book not listed above (in particular Särkkä Ch. 5–12 and Barfoot §3.2–3.4, §3.3.7, §4.2.4 onward).

## Key claims

Abbreviations: S = `sarkka-bayesian-filtering-smoothing-2013-scoped-016`; B = `barfoot-state-estimation-robotics-scoped-016`.

1. The state of a robot is a set of quantities, such as position, orientation and velocity, that, if known, fully describe its motion over time. [B p. 1]
2. Barfoot defines estimation as reconstructing the underlying state of a system from a sequence of measurements together with a prior model of the system. [B p. 4, §1.2]
3. All sensors have limited precision, so every measurement carries uncertainty; when measurements are combined into a state estimate, the uncertainties must be tracked to know how confident the estimate is. [B p. 3, §1.2]
4. Sensors can be grouped as interoceptive (e.g., accelerometer, gyroscope, wheel odometer — roughly velocity/acceleration information) and exteroceptive (e.g., camera, laser rangefinder, GPS — roughly position/orientation information); good estimators usually use both, e.g., GPS with an inertial measurement unit. [B pp. 3–4]
5. Optimal (Bayesian) filtering estimates the state of a time-varying system observed indirectly through noisy measurements; the dynamics are perturbed by process noise, which often represents model uncertainty rather than true randomness. [S p. 1]
6. A probabilistic state-space model consists of an initial distribution p(x₀), a dynamic (transition) model p(x_k | x_{k−1}) and a measurement model p(y_k | x_k). [S §1.3 eq. (1.3) p. 10; Definition 4.1 p. 51]
7. The model is Markovian: given x_{k−1}, x_k is independent of everything earlier, and given x_k, the measurement y_k is independent of earlier states and measurements. [S Properties 4.1–4.2, eqs. (4.2)–(4.4), p. 52]
8. Applying Bayes' rule to the whole trajectory gives the batch posterior p(x_{0:T} | y_{1:T}), but its dimension and cost grow with every new measurement, so it becomes intractable for real-time use. [S §1.3 pp. 9–10, eqs. (1.1)–(1.2); §4.1 pp. 53–54, eq. (4.9)]
9. Filtering computes the marginal p(x_k | y_{1:k}); prediction computes p(x_{k+n} | y_{1:k}); smoothing computes p(x_k | y_{1:T}) with T > k, using later measurements too. [S §1.3 p. 11, eqs. (1.4)–(1.6)]
10. These marginals can be computed recursively with a constant amount of computation per time step, so arbitrarily long time series can be processed. [S §1.3 p. 12; §4.1 p. 54]
11. The recursive idea: at each measurement, the posterior from the previous step serves as the prior for the current step, and this reproduces the answer obtained by applying Bayes' rule to the whole batch. [S §3.3 p. 31]
12. Bayesian filtering equations: start from p(x₀); predict with the Chapman–Kolmogorov equation p(x_k | y_{1:k−1}) = ∫ p(x_k | x_{k−1}) p(x_{k−1} | y_{1:k−1}) dx_{k−1}; update with Bayes' rule p(x_k | y_{1:k}) = p(y_k | x_k) p(x_k | y_{1:k−1}) / Z_k, with Z_k = ∫ p(y_k | x_k) p(x_k | y_{1:k−1}) dx_k; for discrete states the integrals become sums. [S Theorem 4.1 pp. 54–55, eqs. (4.11)–(4.13)]
13. The proof uses exactly the two Markov assumptions: the Markov property removes the measurement history from the transition, and conditional independence removes it from the likelihood. [S proof of Thm 4.1, p. 56, eqs. (4.14)–(4.16)]
14. Barfoot writes the Bayes filter for motion model x_k = f(x_{k−1}, v_k, w_k) and observation model y_k = g(x_k, n_k) (with inputs v_k and noises w_k, n_k) as a predictor–corrector: the prior belief is propagated through f, then corrected with y_k through g; the result is called the belief. [B §4.2.1–4.2.2 pp. 96–99, eqs. (4.14), (4.15), (4.20), Fig. 4.6]
15. The exact Bayes filter can be implemented in practice only in the linear-Gaussian case, for two reasons: a general density is infinite-dimensional, and the prediction integral is too expensive to evaluate exactly. Approximations therefore represent the belief compactly (Gaussian moments, or a finite set of samples) and evaluate the integral approximately (linearisation, or Monte Carlo). [B pp. 99–100]
16. The Bayes filter is predicated on the Markov property; Barfoot warns that approximations to it can affect whether that property still holds. [B pp. 98, 100]
17. Closed-form cases: the Kalman filter for linear-Gaussian models (posterior exactly Gaussian), the Rauch–Tung–Striebel smoother, and grid filters/smoothers for Markov models with finite state spaces. [S §1.4 p. 12]
18. Approximation families include the extended Kalman filter (linearisation), the unscented Kalman filter (unscented transform), particle filters (weighted Monte Carlo samples), Rao–Blackwellised particle filters, grid-based approximations, and others (Gaussian mixtures, variational methods, MCMC). [S §1.4 pp. 13–14]
19. The Kalman filter model is x_k = A_{k−1} x_{k−1} + q_{k−1}, y_k = H_k x_k + r_k with Gaussian noises and Gaussian prior. [S §4.3 p. 56, eqs. (4.17)–(4.18)] (pointer to `kalman-filter`)
20. Unknown model parameters can be added to the state or estimated separately with a prior p(θ). [S §1.5 p. 14, eq. (1.7)]
21. Särkkä's practical advice: for linear problems use the Kalman filter and RTS smoother; for nonlinear Gaussian-noise models start with the EKF; use particle methods when Gaussian approximations fail, keeping in mind their high computational cost, and marginalise analytically where possible ("use Monte Carlo sampling only as a last resort" is his rule of thumb). More complicated filters are not guaranteed to give better results. [S §13.1 pp. 204–205]
22. History (Särkkä): optimal filtering starts from the Wiener filter (1950), a frequency-domain solution for stationary signals; Kalman (1960) gave the recursive discrete-time solution, and the Kalman–Bucy filter contains the Wiener filter as a limiting case; the Kalman filter was soon recognised as a Bayesian filter, while Stratonovich pioneered the probabilistic (Bayesian) approach in Russia. [S §1.2 pp. 7–8; Preface p. ix]
23. History (Barfoot): Gauss used least squares to predict the orbit of Ceres in 1801 (there is debate about Legendre's priority); in 1960 Kalman introduced observability (Kalman 1960a) and the Kalman filter (Kalman 1960b); NASA used Kalman filtering for spacecraft trajectories, and the Apollo 11 lunar module's computer used a Kalman filter to estimate its position above the lunar surface from radar. [B pp. 2–3]
24. Barfoot attributes the derivation of the Bayes filter to Jazwinski (1970); his timeline sidebar lists "Jazwinski coins 'Bayes filter'" for 1970. [B p. 97; timeline sidebar p. 3]
25. In the batch linear-Gaussian problem, the estimate exists and is unique iff HᵀW⁻¹H is invertible; with a good prior on the initial state (P̌₀ > 0) and Q_k > 0 a unique solution always exists; without prior knowledge of the initial state the condition reduces, for a time-invariant system, to rank O = N with O = [C; CA; …; CA^{N−1}] — Kalman's observability test. [B §3.1.4 pp. 46–49, eqs. (3.35)–(3.48)]
26. A system is observable if its initial state can be uniquely inferred from measurements gathered over a finite time; Barfoot notes these existence conditions are sufficient, not necessary. [B p. 49, margin note and text after eq. (3.48)]
27. Barfoot's mass–spring picture: the problem is unobservable when some group of states can be shifted without changing any "spring" (measurement or motion constraint) — e.g., a whole chain of carts with no initial-state knowledge and no absolute measurements. [B pp. 49–50, Fig. 3.2]
28. For linear-Gaussian problems the full Bayesian posterior is Gaussian, so its mean equals its mode and Bayesian and MAP estimation coincide; for nonlinear models this fails. [B p. 46; §4.1 p. 91]
29. In Barfoot's 1-D stereo-camera example (depth from disparity), the MAP estimator is biased: over 1,000,000 simulated trials the mean error was about −33.0 cm and the mean squared error about 4.41 m², even though the true state was drawn from the estimator's own prior. [B pp. 95–96, Fig. 4.4]
30. Two common performance metrics are the mean error (bias) and the mean squared error (bias plus variance); a good estimator needs both to be small, since trivially returning the prior mean is unbiased. [B p. 95, eqs. (4.11)–(4.13)]

## Equations (identical in both languages)

Probabilistic state-space model:
$$x_0\sim p(x_0),\qquad x_k\sim p(x_k\mid x_{k-1}),\qquad y_k\sim p(y_k\mid x_k)$$
Batch posterior (grows with T):
$$p(x_{0:T}\mid y_{1:T})\propto p(x_0)\prod_{k=1}^{T}p(x_k\mid x_{k-1})\,p(y_k\mid x_k)$$
Bayes filter — prediction (Chapman–Kolmogorov) and update:
$$p(x_k\mid y_{1:k-1})=\int p(x_k\mid x_{k-1})\,p(x_{k-1}\mid y_{1:k-1})\,dx_{k-1}$$
$$p(x_k\mid y_{1:k})=\frac{p(y_k\mid x_k)\,p(x_k\mid y_{1:k-1})}{Z_k},\qquad Z_k=\int p(y_k\mid x_k)\,p(x_k\mid y_{1:k-1})\,dx_k$$
Discrete (grid) form used in the example, N cells:
$$\bar b_k(j)=\sum_{i=1}^{N}P(j\mid i)\,b_{k-1}(i),\qquad b_k(j)=\frac{P(y_k\mid j)\,\bar b_k(j)}{\sum_{l}P(y_k\mid l)\,\bar b_k(l)}$$
Linear observability test (time-invariant x_{k+1} = A x_k, y_k = C x_k, state dimension N):
$$\mathcal{O}=\begin{bmatrix}C\\ CA\\ \vdots\\ CA^{N-1}\end{bmatrix},\qquad \operatorname{rank}\mathcal{O}=N$$

Symbols: x_k state at step k; y_k measurement; y_{1:k} all measurements up to k; p(x_k | x_{k−1}) dynamic/motion model; p(y_k | x_k) measurement model; Z_k normalising constant (evidence of y_k); b_k belief (filtering distribution) on the grid, b̄_k predicted belief; P(j | i) probability of moving from cell i to j; A, C system and output matrices; O observability matrix.

## Worked example (`example.py`, output in `example.stdout.txt`)

Original synthetic discrete Bayes (grid) filter, numpy only, deterministic (no random numbers; the measurement sequence is fixed in the code), ~0.1 s, identical output under numpy 1.26.4 and 2.x. A robot moves on a ring corridor of N = 10 cells. Doors at cells 0, 3, 4. Motion model per step: +1 cell with 0.8, stay with 0.1, +2 with 0.1. Sensor: P(z = door | door) = 0.8, P(z = door | wall) = 0.1. Prior uniform. True cells x₀…x₈ = 2, 3, 4, 5, 6, 8, 9, 9, 0; measurements are the true door/wall labels except a deliberate false "door" reading at k = 4.

1. **First step by hand:** prediction leaves the uniform belief uniform; with z = door, normaliser Z = 0.3100, each door cell 0.2581, each wall cell 0.0323.
2. **Filtering run** (k, true cell, z, argmax, P(argmax), P(true), entropy in bits):
   - k=1: 3, z=1, argmax 0, 0.2581, 0.2581, 2.6316 (three doors equally likely)
   - k=2: 4, z=1, argmax 4, 0.5515, 0.5515, 2.1315
   - k=3: 5, z=0, argmax 5, 0.5523, 0.5523, 2.1087
   - k=4: 6, z=1 (false), argmax 3, 0.3485, 0.2646, 2.5967 (estimate jumps to a wrong cell, uncertainty rises)
   - k=5: 8, z=0, argmax 7, 0.3269, 0.1508, 2.7821
   - k=6: 9, z=0, argmax 8, 0.3153, 0.1722, 2.6430
   - k=7: 9, z=0, argmax 9, 0.3467, 0.3467, 2.5411 (back on the true cell)
   - k=8: 0, z=1, argmax 0, 0.7191, 0.7191, 1.6408
3. **Recursive = batch:** the full joint over x₀…x₄ (10⁵ = 100000 trajectories) marginalised to p(x₄ | y₁:₄) matches the recursive belief to < 1e−12. Batch p(x₄ | y₁:₄) = [0.0499, 0.0109, 0.0654, 0.3485, 0.0864, 0.0519, 0.2646, 0.095, 0.0198, 0.0077] (cells 0…9). The batch cost grows as N^{k+1}; the recursion costs a fixed ~N·3 + N operations per step.
4. **Observability:** with a periodic map (doors at 0 and 5 on the 10-cell ring) and the same true trajectory, the belief satisfies p(x) = p(x + 5) exactly at every step (max difference 0.0e+00); after 8 steps p(0) = p(5) = 0.4447 although the true cell is 0. No amount of such data can separate the two hypotheses: a discrete analogue of an unobservable state (our illustration; Barfoot's formal test is the linear rank condition).
5. **Overconfident sensor model:** if the filter assumes P(door | wall) = 0, the k=1 belief puts 1/3 on each door; at the false reading k = 4 every wall cell, including the true cell 6, gets probability exactly 0 (argmax 3 with 0.7232). An overconfident likelihood can eliminate the truth outright; the correct model (part 2) kept P(true) = 0.2646.

## Exercises (with worked answers)

1. **Understanding.** Why does the Bayes filter need both the Markov property of the states and the conditional independence of the measurements? What goes wrong if, say, a sensor's errors are strongly correlated over time?
   *Answer:* In the prediction step the Markov property lets p(x_k | x_{k−1}, y_{1:k−1}) be replaced by p(x_k | x_{k−1}); in the update, conditional independence lets p(y_k | x_k, y_{1:k−1}) be replaced by p(y_k | x_k) (Särkkä proof of Thm 4.1, p. 56). With time-correlated sensor errors the second replacement is false: the filter treats repeated, correlated readings as independent evidence and becomes overconfident. Barfoot (pp. 98, 100) stresses that the Markov assumption is where many limitations of recursive estimation come from. A standard fix — augmenting the state with the correlated error — is a modelling choice not covered by our sources.

2. **Hand calculation.** Same ring as the example (10 cells, doors at 0, 3, 4; P(door | door) = 0.8, P(door | wall) = 0.1), uniform prior. (a) Verify the program's first step for z = door. (b) Compute the posterior if the first reading is z = wall instead.
   *Answer:* (a) Prediction of a uniform belief on a ring with any shift kernel stays uniform (0.1 each). Unnormalised: door 0.8·0.1 = 0.08, wall 0.1·0.1 = 0.01. Z = 3·0.08 + 7·0.01 = 0.31. Posterior: door 0.08/0.31 = 0.2581, wall 0.01/0.31 = 0.0323 (matches the output). (b) Likelihoods: P(wall | door) = 0.2, P(wall | wall) = 0.9. Unnormalised: door 0.02, wall 0.09. Z = 3·0.02 + 7·0.09 = 0.69. Posterior: door 0.02/0.69 = 0.0290, wall 0.09/0.69 = 0.1304. Check: 3·0.0290 + 7·0.1304 ≈ 1.000.

3. **Boundary / counterexample.** A colleague says: "Our filter gives a sharp, confident belief, so the state must be observable and the estimate must be right." Give two counterexamples from this article.
   *Answer:* (i) Confidence does not imply correctness: with an overconfident sensor model (P(door | wall) = 0) the example's belief at k = 4 put 0.7232 on cell 3 and exactly 0 on the true cell 6. (ii) Unobservable directions can hide behind a confident-looking belief: on the periodic map the belief concentrates on two cells (0.4447 each) and never resolves between them. In the linear case observability is a property of the model (rank O = N, Barfoot pp. 48–49), not of how peaked the posterior looks; with an informative prior the batch problem can still have a unique solution even when the measurements alone do not determine the state (Barfoot case (i), p. 47). Also, even a correct nonlinear posterior's MAP point can be biased (Barfoot's stereo example, −33.0 cm).

4. **Transfer / method choice.** Which Bayes-filter realisation would you choose for: (a) a cart with linear dynamics and Gaussian noise measured by a linear range sensor; (b) a robot with mildly nonlinear motion and Gaussian noise; (c) a robot in a building with several identical corridors, where the belief must hold several separated hypotheses; (d) a small finite set of discrete modes (e.g., door/no-door cells)?
   *Answer:* (a) Kalman filter: exact for linear-Gaussian models (Särkkä §1.4, §4.3). (b) Start with an EKF (Särkkä §13.1 advice); move to sigma-point filters if it fails. (c) A Gaussian belief cannot represent several separated modes; use a sample-based particle filter or a grid filter (Särkkä §1.4; Barfoot p. 99 on representing the belief by samples), accepting higher computation. (d) A grid (discrete) Bayes filter is exact and cheap for a finite state space (Särkkä §1.4), as in the example. Details belong to `kalman-filter`, `extended-kalman-filter`, `particle-filter`, `localization`.

5. **Observability by hand (optional).** A 1-D cart has state (position p, velocity v) with p_{k+1} = p_k + v_k, v_{k+1} = v_k. (a) Only velocity is measured, C = [0 1]. Is the state observable? (b) Only position is measured, C = [1 0]?
   *Answer:* A = [[1, 1], [0, 1]]. (a) CA = [0 1]·A = [0, 1]; O = [[0, 1], [0, 1]] has rank 1 < 2: unobservable — shifting the whole trajectory's position changes no measurement (Barfoot's mass–spring picture, p. 49). (b) CA = [1, 1]; O = [[1, 0], [1, 1]] has rank 2: observable — two position readings give the velocity too.

## Chinese terminology

| English | Chinese | note |
|---|---|---|
| state estimation | 状态估计 | catalogue |
| state | 状态 | |
| (probabilistic) state-space model | （概率）状态空间模型 | |
| dynamic model / motion model | 动态模型 / 运动模型 | |
| measurement model / observation model | 测量模型 / 观测模型 | |
| process noise / measurement noise | 过程噪声 / 测量噪声 | existing usage |
| prior / posterior / likelihood | 先验 / 后验 / 似然 | |
| Bayes filter | 贝叶斯滤波器（贝叶斯滤波） | |
| belief | 信念（belief） | as in belief propagation article |
| prediction step / update (correction) step | 预测步 / 更新步（校正步） | existing usage |
| Chapman–Kolmogorov equation | 查普曼–科尔莫戈罗夫方程 | new |
| normalising constant | 归一化常数 | |
| filtering / prediction / smoothing distribution | 滤波分布 / 预测分布 / 平滑分布 | |
| batch estimation / recursive estimation | 批量估计 / 递推估计 | |
| Markov property | 马尔可夫性质 | as in markov-chains |
| conditional independence | 条件独立 | |
| grid filter (histogram filter) | 网格滤波器 | "histogram filter" not in our sources; avoid or gloss |
| Kalman filter / extended Kalman filter / particle filter | 卡尔曼滤波 / 扩展卡尔曼滤波 / 粒子滤波 | catalogue |
| Rauch–Tung–Striebel smoother | 劳赫–董–斯特里贝尔平滑器（RTS平滑器） | prefer "RTS平滑器" |
| observability / observable / unobservable | 可观测性 / 可观测 / 不可观测 | |
| observability matrix | 可观测性矩阵 | |
| interoceptive / exteroceptive sensor | 内感受传感器 / 外感受传感器 | |
| inertial measurement unit (IMU) | 惯性测量单元（IMU） | |
| maximum a posteriori (MAP) | 最大后验估计（MAP） | as map-estimation |
| bias / mean squared error | 偏差 / 均方误差 | |
| entropy (bits) | 熵（比特） | |
| sensor fusion / localization / SLAM | 传感器融合 / 机器人定位 / 同时定位与地图构建 | catalogue |

## Pitfalls for the writer

- **"Optimal"** in "optimal filtering" means statistically optimal under the model (Särkkä p. 1); do not suggest the filter is optimal when the model is wrong (example part 5).
- **The exact Bayes filter is not an algorithm you can run in general.** Barfoot: implementable only in the linear-Gaussian case; Särkkä adds finite state spaces (grid filters) as closed-form. Mention both and attribute correctly (Barfoot's sentence names only the linear-Gaussian case).
- **Observability** in our sources is the *linear* rank test (Barfoot §3.1.4). The periodic-map demo is an illustrative discrete analogue, not a theorem from the sources. Nonlinear observability was not read — do not define it.
- **History:** Barfoot's timeline sidebar is a figure; the years (1913 Markov chains, 1933 Chapman–Kolmogorov, 1949 Wiener filter, 1965 RTS) come from that figure and are aligned to labels in the extracted text — use only the ones also in prose (1801, 1960, Jazwinski 1970) or say "Barfoot's timeline lists…". Note Särkkä gives Wiener (1950) (the book reference date) while Barfoot's timeline shows 1949; avoid stating a single year for the Wiener filter, or attribute each.
- **Apollo 11 claim** is Barfoot's statement; attribute it.
- **"Kalman–Bucy filter contains the Wiener filter as a limiting special case"** is Särkkä's wording — keep "limiting special case".
- **Stratonovich**: Särkkä says he pioneered the Bayesian approach in the 1950s–60s, even before Kalman's 1960 article (Preface p. ix) — keep as Särkkä's account.
- **MAP bias numbers** (−33.0 cm, 4.41 m²) belong to Barfoot's specific stereo example with his parameters; do not generalise.
- **Do not teach** Kalman gain equations, EKF Jacobians, resampling, or SLAM structure — separate topics.
- **Särkkä's PDF is a personal-use copy** made available by the author; cite it, do not copy text.
- **Barfoot PDF version:** "unofficial version compiled December 10, 2022"; its revision history marks the 13 May 2017 version as best matching the published first edition, and later entries are errata fixes and an added appendix. Page numbers follow the 2022 PDF. The first edition was 2017 (Cambridge); a second edition may exist — we did not use it.
- The example's measurement sequence is hand-designed (deterministic), not sampled; say so.
