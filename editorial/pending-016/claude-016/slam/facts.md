# slam — research fact sheet (batch 016)

Catalogue: `slam|同时定位与地图构建|Simultaneous localization and mapping` (robotics volume, `src/data/catalogue.txt` line 788).
Researched 2026-12-03 by a Claude research subagent. Fact cutoff 2026-09-04 (sources: 2006, 2010 and 2016 papers; nothing time-sensitive; do not describe any post-2016 system as "current").

## Scope

**This article answers:** what SLAM is (estimating a robot's trajectory/pose and a map of an unknown environment at the same time), why the two problems cannot be separated (correlations through the common pose error), the probabilistic formulation (joint posterior, motion and observation models, prediction/update recursion), the two classical filtering solutions in outline (EKF-SLAM, Rao-Blackwellised particle filter/FastSLAM), the modern formulation as MAP estimation / nonlinear least squares over a factor graph or pose graph (graph-based SLAM, Gauss–Newton, sparsity, gauge freedom, manifolds), front-end vs back-end, loop closure and data association, failure modes (wrong loop closures, perceptual aliasing, local minima, nonlinearity/inconsistency, dynamic worlds), and a short history (1986 ICRA, Smith–Self–Cheeseman, 1995 coining of "SLAM", Lu–Milios 1997, classical age vs algorithmic-analysis age vs "robust-perception age").

**Belongs to neighbours (name by ID, do not cover in depth):**
- `state-estimation` (this batch) — Bayes filter, Markov assumptions, observability; SLAM reuses them.
- `kalman-filter`, `extended-kalman-filter` (this batch) — KF/EKF equations; here only the EKF-SLAM structure (joint state, quadratic cost, inconsistency).
- `particle-filter` (this batch) — importance sampling and resampling; here only the FastSLAM factorisation.
- `localization` (this batch) — pose in a *known* map; SLAM drops the known map.
- `occupancy-maps` (this batch) — dense grid map representation with known poses; SLAM may use it, but log-odds updates belong there.
- `sensor-fusion` (this batch) — combining heterogeneous sensors; visual-inertial odometry is mentioned only as a pointer.
- `factor-graphs`, `map-estimation`, `rigid-transformations`, `structure-from-motion` (published) — factor graph formalism, MAP, SE(2)/SE(3) poses, bundle adjustment.
- `newton-method` (published) — Newton step; Gauss–Newton is the least-squares relative.

## Kind and level

- kind: `concept`
- level: `advanced`

## Sources actually read

| id | what |
|---|---|
| `durrant-whyte-bailey-slam-part1-2006-scoped-016` | H. Durrant-Whyte and T. Bailey, "Simultaneous Localisation and Mapping (SLAM): Part I The Essential Algorithms", IEEE Robotics & Automation Magazine 13(2):99–110, 2006 (bibliographic data as listed in Cadena et al. ref. [69]). Read: the authors' 9-page preprint PDF (TeX build 2006-09-08) hosted at people.eecs.berkeley.edu/~pabbeel/cs287-fa09/readings/Durrant-Whyte_Bailey_SLAM-tutorial-I.pdf, all of pp. 1–8 (abstract, §I introduction, §II history, §III formulation and structure eqs. 1–5, Figs. 1–2, footnote 2, §IV-A EKF-SLAM eqs. 6–11 and the four issues, §IV-B FastSLAM eqs. 12–19, §V implementations, Tables 1–2). Page locators below are preprint pages ("pp."), not journal pages. Not read: p. 9 (rest of §V, references in full). |
| `cadena-past-present-future-slam-2016-scoped-016` | C. Cadena, L. Carlone, H. Carrillo, Y. Latif, D. Scaramuzza, J. Neira, I. Reid, J. J. Leonard, "Past, Present, and Future of Simultaneous Localization and Mapping: Towards the Robust-Perception Age", IEEE Transactions on Robotics 32(6):1309–1332, 2016; arXiv:1606.05830v4 (30 Jan 2017). Read (printed page numbers of the arXiv PDF, = PDF page − 1): abstract p. 1; §I pp. 1–3 (incl. Table I, Fig. 1, "do robots need SLAM", "is SLAM solved", robust-perception age); §II pp. 3–5 (MAP back-end eqs. 1–4, Fig. 3 factor graph, solvers, front-end, Fig. 2); §III opening and brief survey pp. 5–6; §V opening and "spatial-partitioning" paragraph pp. 8–10; §VII pp. 13–14 (theory, local minima, footnote 6 on observability, SDP/duality). Not read: §III open problems in full, §IV, §VI, §VIII, §IX, §X beyond its first paragraph. |
| `grisetti-graph-slam-tutorial-2010-scoped-016` | G. Grisetti, R. Kümmerle, C. Stachniss, W. Burgard, "A Tutorial on Graph-Based SLAM", IEEE Intelligent Transportation Systems Magazine 2(4):31–43, 2010 (bibliographic data per Cadena ref. [97]). Read: the 11-page author preprint hosted at ipb.uni-bonn.de/wp-content/papercite-data/pdf/grisetti10titsmag.pdf, pp. 1–8 (abstract, §I, §II probabilistic formulation incl. Figs. 2–5, §III related work, §IV graph-based SLAM eqs. 2–5, §IV-A Gauss–Newton eqs. 6–16, §IV-B structure eqs. 17–19 and Algorithm 1, §IV-C manifold eqs. 20–27, Algorithm 2 start, §V-A first paragraph). Preprint page locators. Not read: pp. 8–11 (experiments in full, conclusions, references). |

Not read: Smith–Self–Cheeseman, Lu–Milios 1997, Thrun–Burgard–Fox *Probabilistic Robotics*, Bailey & Durrant-Whyte Part II, any SLAM library documentation (GTSAM, g2o, Ceres, iSAM), any post-2017 SLAM system paper.

## Key claims

Abbreviations: DB = `durrant-whyte-bailey-slam-part1-2006-scoped-016`; C = `cadena-past-present-future-slam-2016-scoped-016`; G = `grisetti-graph-slam-tutorial-2010-scoped-016`.

1. SLAM asks whether a mobile robot placed at an unknown location in an unknown environment can incrementally build a consistent map while simultaneously determining its location within that map. [DB p. 1, §I]
2. Cadena et al. define SLAM as simultaneously estimating the state of a robot with on-board sensors and constructing a model (map) of the environment; the state is often just the pose (position and orientation) but may include velocity, sensor biases and calibration parameters. [C p. 1, §I]
3. A map serves two purposes: it supports other tasks (e.g., path planning, visualisation), and it bounds the robot's state error, because without a map dead reckoning drifts while re-visiting known places lets the robot "reset" its error (loop closure). [C p. 1, §I]
4. If loop closures are dropped, SLAM reduces to odometry; Cadena et al. call visual-inertial navigation a reduced SLAM system with place recognition disabled. [C p. 2]
5. Odometry neglecting loop closures sees the world as an "infinite corridor"; loop closure reveals the true topology and shortcuts (Fig. 1). [C p. 2, Fig. 1 p. 3]
6. History per Durrant-Whyte & Bailey: the probabilistic SLAM problem originated at the 1986 IEEE Robotics and Automation Conference in San Francisco; Smith, Self and Cheeseman then showed that landmark estimates are necessarily correlated through the common error in the vehicle location, so a consistent solution needs a joint state of the vehicle pose and every landmark. [DB pp. 1–2, §II]
7. Because researchers then assumed map errors would not converge, they decoupled landmark filters; the conceptual breakthrough was recognising that the joint problem is convergent and that the landmark correlations are the critical, helpful part. The structure, the convergence result and the acronym "SLAM" were first presented in a survey at the 1995 International Symposium on Robotics Research. [DB p. 2, §II]
8. Probabilistic SLAM computes the joint posterior of the current vehicle state and all landmarks, P(x_k, m | Z_{0:k}, U_{0:k}, x_0), from an observation model P(z_k | x_k, m) (observations conditionally independent given map and current state) and a Markov motion model P(x_k | x_{k−1}, u_k), recursively by a time update and a measurement update. [DB p. 3, §III-B eqs. 1–5]
9. Mapping alone is P(m | X_{0:k}, Z_{0:k}, U_{0:k}) with known trajectory; localisation alone is P(x_k | Z_{0:k}, U_{0:k}, m) with known landmarks. [DB p. 3]
10. The joint posterior cannot be factored as P(x_k | z_k) P(m | z_k); such a partition gives inconsistent estimates. Landmark errors are highly correlated because they share the robot-pose error, so relative landmark locations can be known accurately even when absolute locations are uncertain. [DB p. 3, §III-C]
11. The key SLAM insight: landmark correlations increase monotonically as observations accumulate, so relative map knowledge never diverges ("spring network" picture, Fig. 2); footnote 2 says this has been proved only for the linear-Gaussian case. [DB pp. 3–4, footnote 2]
12. EKF-SLAM uses x_k = f(x_{k−1}, u_k) + w_k and z(k) = h(x_k, m) + v_k with additive zero-mean Gaussian noise (covariances Q_k, R_k) and runs the standard EKF on the joint vehicle–landmark state. [DB pp. 4–5, eqs. 6–11]
13. EKF-SLAM issues: the map covariance determinant converges monotonically toward zero while individual landmark variances approach a lower bound set by initial robot uncertainty; computation grows quadratically with the number of landmarks naively; it is fragile to wrong data association, especially at loop closure; and linearisation causes inevitable, sometimes dramatic inconsistency — convergence and consistency are guaranteed only in the linear case. [DB p. 5, §IV-A]
14. FastSLAM (Montemerlo et al.) factors the posterior over the whole trajectory: P(X_{0:k}, m | Z, U, x_0) = P(m | X_{0:k}, Z_{0:k}) P(X_{0:k} | Z, U, x_0); conditioned on the trajectory the landmarks are independent, so each particle carries independent landmark Gaussians (linear cost) instead of one joint covariance (quadratic cost). [DB p. 6, eq. 12, Fig. 4]
15. FastSLAM 1.0 proposes from the motion model; FastSLAM 2.0 includes the current observation in the proposal (locally optimal); both degenerate statistically because resampling depletes the pose history that the marginalised map depends on. [DB p. 7, eqs. 16–19]
16. The current de-facto standard formulation of SLAM is maximum a posteriori estimation, originating with Lu and Milios and followed by Gutmann and Konolige, often expressed with factor graphs. [C p. 4, §II]
17. With measurements z_k = h_k(X_k) + ε_k, independent Gaussian noise with information matrix Ω_k, and a Gaussian prior, MAP becomes a nonlinear least-squares problem: X* = argmin Σ_k ||h_k(X_k) − z_k||²_{Ω_k}; with no prior it reduces to maximum likelihood. [C p. 4, eqs. 1–4]
18. Kalman filtering and MAP estimation return the same estimate in the linear-Gaussian case but not in general; MAP needs no explicit distinction between motion and observation models (both are factors). [C p. 4]
19. Other noise models change the cost: Laplace noise gives an ℓ1 norm; robust losses (Huber, Tukey) are substituted to resist outliers. [C p. 4]
20. The problem is commonly solved by successive linearisation (Gauss–Newton, Levenberg–Marquardt), solving normal equations at each step; the key insight behind modern solvers is that the normal-equation matrix is sparse with structure dictated by the factor-graph topology, enabling fast and incremental solvers. [C p. 5]
21. Names for the same formulation include MAP estimation, factor graph optimisation, graph-SLAM, full smoothing, smoothing and mapping (SAM); pose graph optimisation is the variant whose variables are poses only, each factor constraining a pair of poses. [C p. 5]
22. Cadena et al. state that MAP estimation has been shown to be more accurate and efficient than the original nonlinear-filtering approaches, while EKF-based systems (e.g., MSCKF) can also reach state-of-the-art performance, especially when linearisation points are accurate. [C p. 5]
23. Front-end vs back-end: the front-end abstracts sensor data (feature extraction, short-term and long-term data association/loop closure, initial guesses), the back-end performs inference on the abstracted data and can feed back to loop-closure detection. [C pp. 3, 5, Fig. 2; G p. 3]
24. Grisetti et al. classify SLAM approaches as filtering ("online SLAM": current pose plus map) or smoothing ("full SLAM": full trajectory from all measurements, typically by least squares). [G p. 1, §I]
25. In graph-based SLAM, nodes are poses and edges are spatial constraints (odometry between consecutive poses, or relative transforms from aligning observations); the edge error is e_ij = z_ij − ẑ_ij(x_i, x_j) and the solution minimises F(x) = Σ e_ijᵀ Ω_ij e_ij. [G pp. 3–5, eqs. 2–5, Figs. 6–7]
26. Gauss–Newton linearises e_ij ≈ e_ij + J_ij Δx, accumulates H = Σ J_ijᵀ Ω_ij J_ij and b = Σ J_ijᵀ Ω_ij e_ij, solves H Δx* = −b and updates x ← x + Δx*; H is sparse, with non-zero blocks only between constrained poses (twice the number of constraints plus the number of nodes), so sparse Cholesky applies. [G p. 5, eqs. 6–16]
27. Because each edge error depends only on the relative pose, F is invariant under a rigid transformation of all poses, so the linear system is under-determined; common practice fixes one node, e.g., by adding the identity to its diagonal block. [G p. 6, §IV-B, Algorithm 1]
28. Poses live on a non-Euclidean manifold (SO(2)/SO(3) rotations); Grisetti et al. compute increments in a local Euclidean parameterisation and apply them with a ⊞ operator; in 2-D, angle normalisation suffices. [G pp. 6–7, §IV-C, eqs. 20–27]
29. Data association is usually restricted to the most likely topology and handled by the front-end; Grisetti et al. assume it is given and correct. [G p. 4]
30. Perceptual aliasing (different places giving the same sensor signature) causes wrong data associations; wrong loop closures can severely corrupt the MAP estimate, motivating back-end methods that reason about constraint validity from residuals. [C pp. 5–6, §III]
31. SLAM is nonconvex; iterative solvers guarantee only local convergence and a local minimum usually gives a completely wrong estimate; lack of observability shows up as a rank-deficient linear system (footnote 6); under strong duality pose-graph optimisation can be solved globally via SDP and solutions can be verified. [C pp. 13–14, §VII]
32. Whether SLAM is "solved" depends on robot, environment and performance requirements; 2-D indoor mapping with wheel encoders and a laser scanner at < 10 cm accuracy is described as largely solved, while fast motion, highly dynamic environments and strict performance requirements remain open. Cadena et al. divide history into a classical age (1986–2004), an algorithmic-analysis age (2004–2015), and a proposed robust-perception age. [C pp. 1–3]

## Equations (identical in both languages)

Joint SLAM posterior (filtering form):
$$P(x_k, m \mid Z_{0:k}, U_{0:k}, x_0)$$
Time and measurement update:
$$P(x_k, m \mid Z_{0:k-1}, U_{0:k}, x_0)=\int P(x_k\mid x_{k-1},u_k)\,P(x_{k-1}, m \mid Z_{0:k-1}, U_{0:k-1}, x_0)\,dx_{k-1}$$
$$P(x_k, m \mid Z_{0:k}, U_{0:k}, x_0)=\frac{P(z_k\mid x_k,m)\,P(x_k, m \mid Z_{0:k-1}, U_{0:k}, x_0)}{P(z_k\mid Z_{0:k-1},U_{0:k})}$$
MAP / nonlinear least squares over a factor graph:
$$\mathcal{X}^\star=\arg\min_{\mathcal{X}}\sum_{k=0}^{m}\lVert h_k(\mathcal{X}_k)-z_k\rVert^2_{\Omega_k},\qquad \lVert e\rVert^2_{\Omega}=e^\top\Omega e$$
Pose-graph error and Gauss–Newton step:
$$F(x)=\sum_{\langle i,j\rangle\in\mathcal{C}} e_{ij}^\top\Omega_{ij}e_{ij},\qquad H\,\Delta x^\star=-b,\quad H=\sum J_{ij}^\top\Omega_{ij}J_{ij},\quad b=\sum J_{ij}^\top\Omega_{ij}e_{ij}$$

Symbols: x_k vehicle pose at time k; m map (set of landmarks m_i); u_k control/odometry; z_k observation; Z_{0:k}, U_{0:k} histories; 𝒳 all variables (poses, landmarks, calibration); h_k measurement function of the variable subset 𝒳_k; Ω information matrix (inverse covariance); e_ij error of edge between poses i and j; 𝒞 set of constrained pairs; J_ij Jacobian of e_ij; H approximate Hessian (information matrix of the system); b gradient vector.

## Worked example (`example.py`, output in `example.stdout.txt`)

Original synthetic 2-D pose graph (numpy only; seeded `np.random.default_rng(16)`; ~0.2 s; identical output under numpy 1.26.4 and 2.x). Truth: a robot drives counter-clockwise around a 5 m × 5 m square, 1 m per step, turning 90° at each corner: 20 moves, 21 poses, pose 20 back at pose 0. Odometry = true relative motion + Gaussian noise (σ = 0.05 m per axis, 0.02 rad). Edge information Ω = diag(1/0.05², 1/0.05², 1/0.02²). Gauss–Newton with analytic Jacobians (checked against central differences), first pose anchored by adding I to its diagonal block (Grisetti's Algorithm 1 idea); the linear system is solved by a hand-written Cholesky solve.

1. **Dead reckoning:** end pose (−0.082, 0.3584, −0.0503) instead of (0, 0, 0); end position error 0.3676 m; position RMSE over all poses 0.2529 m; largest error 0.4042 m at pose 15. Jacobian check passes.
2. **Odometry-only graph** (a chain, no loop): optimisation changes nothing (cost already ≈ 0, change < 1e−9): a tree of relative constraints can always be satisfied exactly, so without a loop there is nothing to correct. Without the anchor, H has rank 60 of 63: three gauge directions (x, y, θ of the whole map).
3. **One loop closure** (pose 20 re-observes pose 0, measured relative pose = identity + noise of the same σ): Gauss–Newton cost 58.534 → 1.408 → 1.250 (converged after two steps; further iterations stay at 1.250). Rank without anchor still 60 of 63 (a loop does not remove the gauge freedom). End position error 0.3676 → 0.1088 m; RMSE 0.2529 → 0.2064 m; largest remaining error 0.3537 m at pose 15 (mid-loop, far from the closure). Lesson: one loop closure removes most of the error near the closure and spreads the correction along the loop, but MAP is not ground truth.
4. **False loop closure** (perceptual-aliasing scenario: pose 10, the far corner 7.0711 m away, is claimed to coincide with pose 0, with the same confident Ω): cost starts at 44285.8, *rises* to 95824.5 after the first Gauss–Newton step (an overshoot from a poor linearisation point; motivation for Levenberg–Marquardt-style damping — this is our observation, the sources only name LM), then converges to 6850.8 (vs 1.250); position RMSE becomes 3.7813 m; the largest single-edge cost (817.8) is on the false edge (10, 0) — the residual-based cue that robust back-ends exploit (C §III).

## Exercises (with worked answers)

1. **Understanding.** Why can't a robot first localise and then map (or vice versa) when neither the map nor the pose is known? Use the correlation argument.
   *Answer:* Every landmark estimate inherits the error of the robot pose at the time it was observed, so landmark errors share a common component and are correlated (DB §II–III-C). Treating pose and map separately — P(x|z)P(m|z) — throws these correlations away and yields inconsistent (overconfident) estimates (DB p. 3). Keeping the joint posterior lets a re-observation of one landmark correct the pose and, through correlations, landmarks not currently seen (DB p. 4). Localisation-only and mapping-only formulations each assume the other quantity known (DB p. 3).

2. **Hand calculation (1-D pose graph).** Three poses on a line, x₀ fixed at 0. Odometry: x₁ − x₀ = 1.0, x₂ − x₁ = 1.0, each with variance 0.01 (information 100). A loop-closure-like measurement directly between x₀ and x₂ says x₂ − x₀ = 1.8 with variance 0.01. Find the least-squares x₁, x₂ and the final residuals.
   *Answer:* Minimise 100[(x₁−1)² + (x₂−x₁−1)² + (x₂−1.8)²]. Setting derivatives to zero: ∂/∂x₁: (x₁−1) − (x₂−x₁−1) = 0 → 2x₁ − x₂ = 0. ∂/∂x₂: (x₂−x₁−1) + (x₂−1.8) = 0 → −x₁ + 2x₂ = 2.8. From the first, x₂ = 2x₁; substitute: −x₁ + 4x₁ = 2.8 → x₁ = 0.9333, x₂ = 1.8667. Residuals: x₁ − 1 = −0.0667, x₂ − x₁ − 1 = −0.0667, x₂ − 1.8 = +0.0667. The 0.2 disagreement is spread equally over the three equally weighted constraints (each takes 1/3 of it). This is a linear problem, so one Gauss–Newton step gives the exact answer. (If x₀ were not fixed, adding any constant to all three poses would leave the cost unchanged — the 1-D gauge freedom, G §IV-B.)

3. **Boundary / counterexample.** A teammate says: "The optimiser reached a low cost, so the map is right." Give two counterexamples, one from the example and one from the sources.
   *Answer:* (i) In part 4 of the example, Gauss–Newton converges with a false loop closure; the cost is "minimised" (6850.8) but the map is wrong by 3.78 m RMSE — the cost is only low relative to the wrong constraint set. A large cost or a single dominating edge residual (817.8 on the false edge) is the warning sign; robust back-ends use residuals to reject such constraints (C §III). (ii) SLAM is nonconvex; iterative methods guarantee only local convergence, and a local minimum usually gives a completely wrong map (C §VII). Also (iii) even with correct data, part 3 shows MAP still errs by 0.35 m at pose 15: optimal given the data is not equal to truth.

4. **Transfer / method choice.** Choose and justify: (a) a laser-equipped indoor robot that must build a 2-D map of an office floor offline after a teleoperated run; (b) a robot that must keep thousands of point landmarks with strongly non-Gaussian pose uncertainty early in the run; (c) a drone that only needs short-horizon motion estimates for control and never revisits places.
   *Answer:* (a) Graph-based SLAM / pose-graph optimisation: full smoothing over the whole trajectory with sparse least squares (G §IV; C §II says MAP is more accurate and efficient than filtering), and 2-D laser indoor mapping is described as largely solved (C p. 2). (b) A Rao-Blackwellised particle filter (FastSLAM): particles represent non-Gaussian pose hypotheses and each carries independent landmark Gaussians, avoiding EKF-SLAM's quadratic joint covariance (DB §IV-B), with the caveat of particle degeneracy (DB p. 7). (c) Odometry (e.g., visual-inertial) without loop closure: Cadena et al. note that without loop closures SLAM reduces to odometry and treat VIN as reduced SLAM (C p. 2); full SLAM adds cost without benefit if no place is revisited and no global map is needed. Details: `sensor-fusion`, `particle-filter`.

5. **Gauge freedom (optional).** In the example, the unanchored H has rank 60 for 21 poses. Explain the number and why adding a loop closure does not change it.
   *Answer:* 21 poses × 3 = 63 variables. Every edge error depends only on relative poses, so moving/rotating the whole graph rigidly (x, y, θ: 3 directions) leaves every error unchanged → H has a 3-dimensional null space → rank 60 (G p. 6). A loop closure is also a relative constraint, so it cannot fix the global frame; only an absolute measurement (e.g., GPS, a prior factor) or an explicit anchor can.

## Chinese terminology

| English | Chinese | note |
|---|---|---|
| simultaneous localization and mapping (SLAM) | 同时定位与地图构建（SLAM） | catalogue |
| pose / trajectory | 位姿 / 轨迹 | 位姿 used in 9 zh articles |
| map / landmark | 地图 / 路标 | |
| odometry / dead reckoning | 里程计 / 航位推算 | new |
| loop closure | 回环（回环闭合）；loop-closure detection 回环检测 | new; keep "回环" |
| data association | 数据关联 | new |
| perceptual aliasing | 感知混叠 | new |
| motion model / observation model | 运动模型 / 观测模型 | as state-estimation |
| joint posterior | 联合后验 | |
| time update / measurement update | 时间更新 / 测量更新 | |
| correlation / consistency / inconsistency | 相关性 / 一致性 / 不一致 | |
| EKF-SLAM | EKF-SLAM（扩展卡尔曼滤波SLAM） | |
| Rao-Blackwellised particle filter | 拉奥–布莱克韦尔化粒子滤波 | gloss with English |
| FastSLAM | FastSLAM | keep English |
| front-end / back-end | 前端 / 后端 | |
| maximum a posteriori (MAP) | 最大后验估计（MAP） | as map-estimation |
| factor graph / factor | 因子图 / 因子 | as factor-graphs |
| pose graph / pose graph optimization | 位姿图 / 位姿图优化 | new |
| graph-based SLAM | 基于图的SLAM | |
| full SLAM / online SLAM | 完整SLAM / 在线SLAM | |
| smoothing and mapping (SAM), full smoothing | 平滑与建图（SAM）、完整平滑 | |
| nonlinear least squares | 非线性最小二乘 | |
| information matrix | 信息矩阵 | existing |
| Gauss–Newton / Levenberg–Marquardt | 高斯–牛顿法 / 列文伯格–马夸尔特法 | Levenberg–Marquardt appears in English in inverse-kinematics; give both |
| normal equations | 正规方程 | existing |
| Jacobian | 雅可比矩阵 | |
| sparse Cholesky factorization | 稀疏乔列斯基分解 | |
| gauge freedom | 规范自由度 | as structure-from-motion |
| manifold | 流形 | |
| robust loss (Huber, Tukey) | 鲁棒损失（Huber、Tukey） | |
| local minimum / nonconvex | 局部极小 / 非凸 | |
| semidefinite programming (SDP) | 半定规划（SDP） | |
| bundle adjustment | 束调整 | as structure-from-motion |
| visual-inertial odometry / navigation | 视觉惯性里程计 / 视觉惯性导航 | |

## Pitfalls for the writer

- **"Solved" claims:** DB (2006) says SLAM is solved "at a theoretical and conceptual level" with substantial practical issues remaining (p. 1); C (2016) says the answer depends on robot/environment/requirements. Attribute each; do not say "SLAM is solved".
- **Convergence result is linear-Gaussian only** (DB footnote 2); EKF-SLAM consistency is guaranteed only in the linear case (DB p. 5).
- **"MAP is more accurate than filtering"** is Cadena et al.'s statement with caveats (EKF systems can match it); do not make it absolute.
- **History dates:** 1986 ICRA (San Francisco), 1995 ISRR coining of "SLAM", Lu–Milios 1997 (G p. 1; C p. 4 calls it seminal), classical age 1986–2004, algorithmic-analysis age 2004–2015 — attribute. "CML" (concurrent mapping and localisation) is DB's footnote 1. Do not add Smith–Self–Cheeseman's year (not given in the text read).
- **Locators:** DB and G were read as author preprints; give preprint page numbers, not journal pages 99–110 / 31–43.
- **Example numbers are a toy.** One seed, one square loop; do not generalise "loop closure reduces RMSE by 18%". The cost increase after the first GN step in part 4 is our observation; the sources only mention LM as an alternative solver.
- **Do not teach** EKF equations, particle resampling, scan matching, place recognition, or visual SLAM front-ends in depth; one line each with pointers.
- **No modern system names** beyond those in the sources read (MSCKF, GTSAM, g2o, Ceres, iSAM, SLAM++ are named in C p. 5; do not add ORB-SLAM etc. — not read).
- The example's analytic Jacobian is the standard SE(2) derivation written by us; Grisetti's paper gives the general form (eqs. 17–19) but we did not read a 2-D Jacobian in it.
