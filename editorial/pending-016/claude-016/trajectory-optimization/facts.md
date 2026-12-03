# trajectory-optimization — fact sheet (research subagent, batch 016)

Fact cutoff 2026-09-04. Sources accessed 2026-12-03 and read as extracted text (`pdftotext` for the PDFs; tag-stripped HTML for the notes). Exact pages/sections read are in `data.json` → `sourceChecks`.

Source tags:
- `[kel]` = kelly-trajectory-optimization-2017-scoped-016 — Matthew Kelly, "An Introduction to Trajectory Optimization: How to Do Your Own Direct Collocation", author-hosted PDF (44 pages, PDF created 2017-01-04; the file name and the task brief identify it as the SIAM Review 2017 tutorial, but the journal version itself was not read). Page numbers = the PDF's printed page numbers.
- `[ted]` = tedrake-underactuated-trajopt-2024-scoped-016 — Russ Tedrake, *Underactuated Robotics*, chapter "Trajectory Optimization", `book/trajopt.html` at GitHub commit `1e1402ff50ca9de7bebaf6849a59114085393d2b` (2024-11-11). Locators are section headings.
- `[rmd]` = rawlings-mayne-diehl-mpc-2e-scoped-016 — Rawlings, Mayne & Diehl, *Model Predictive Control*, 2nd ed., 5th printing PDF; Chapter 8 "Numerical Optimal Control" (co-author Diehl). Printed page numbers.

## Scope

**Trajectory optimization**: computing an open-loop state and control trajectory, over a finite time interval from a given initial condition, that minimises a cost subject to dynamics, path, boundary and bound constraints. This article covers: problem statement (Bolza/Lagrange/Mayer forms, constraint types); direct vs indirect methods; direct transcription for linear discrete-time systems (convex QP/LP); direct single shooting, direct multiple shooting, direct collocation (trapezoidal, Hermite–Simpson), pseudospectral/orthogonal collocation as an extension; sparsity and conditioning trade-offs; gradients by the adjoint (reverse-mode) method; iLQR/DDP as a structured shooting method; practical issues (initial guesses, local minima, mesh refinement and error checks, consistent/smooth functions, non-smooth/bang-bang solutions); and the need for feedback (trajectory stabilisation, MPC).

Neighbours (link, do not re-derive):
- `optimal-control` (batch 016, other agent) — Pontryagin's principle, HJB, the continuous-time necessary conditions. Here only say indirect methods use them.
- `lqr` (batch 016, other agent) — time-varying LQR used to stabilise an optimised trajectory and inside iLQR.
- `model-predictive-control` (this batch, same agent) — re-solving trajectory optimization in a receding-horizon loop; stability/recursive feasibility live there.
- `constrained-optimization`, `kkt`, `newton-method`, `convexity` (written) — NLP/QP solution; SQP and interior point named only.
- `differential-equations` (written) — ODEs, numerical integration basics.
- `backpropagation`, `automatic-differentiation` (written) — the adjoint equation is reverse-mode AD.
- `recursion-dynamic-programming`, `value-iteration` (written) — policy-based alternative suffering the curse of dimensionality.
- `robot-dynamics` (batch 016) — the dynamics f(x, u) for robots; `rrt`, `probabilistic-roadmaps` (catalogue) — sampling-based planning, a different (global, geometric) approach; mention only. `locomotion` (catalogue) — legged gaits, multi-phase/through-contact; mention only.

## Kind and level

`engineering`; level `advanced`.

## Key claims

1. Trajectory optimization refers to methods for finding the best trajectory — state (e.g., position and velocity) and control (e.g., thrust) as functions of time — typically by choosing the controls as functions of time. [kel §1 p. 1]
2. A general single-phase problem has a boundary (Mayer) term plus an integral (Lagrange) term — Bolza form — and is subject to system dynamics ẋ = f(t, x, u), path constraints h ≤ 0, boundary constraints, state and control bounds, and bounds on initial/final time and state. [kel §1.4 eqs. (1.1)–(1.9), pp. 2–3]
3. Tedrake contrasts trajectory optimization with solving for a feedback controller on the whole state space: it seeks an optimal solution valid only from a single initial condition, represented as a trajectory x(t), u(t) over a finite interval. [ted chapter intro]
4. Mesh-based dynamic programming scales badly beyond about four or five state dimensions, whereas a trajectory needs a finite parameterisation in time only, so the number of parameters grows linearly with state dimension rather than exponentially. [ted chapter intro; "Problem Formulation"]
5. Kelly contrasts the two: dynamic programming gives an optimal policy for every state and (in basic forms) the global optimum but scales exponentially with dimension; trajectory optimization returns an open-loop solution that must be combined with a stabilising controller and may fail to converge or find only a local optimum. [kel §9.2 p. 27]
6. RMD groups numerical methods for continuous-time optimal control into three families: HJB-based (practical only for small state dimensions, say fewer than five, or unconstrained LQ problems), indirect methods ("first optimise, then discretise", leading to a boundary-value problem) and direct methods ("first discretise, then optimise"), the latter most widely used in MPC. [rmd §8.1.4 p. 493]
7. Kelly: indirect methods tend to be more accurate with more reliable error estimates, but have smaller regions of convergence, require initialising adjoint variables and deriving optimality conditions analytically; a common strategy is to solve with a direct method first and use it to initialise an indirect method. [kel §9.4 p. 28; §9.11 pp. 29–30]
8. A direct method discretises the trajectory optimization problem itself, typically into a nonlinear program (NLP); the conversion is called transcription; if all constraints are linear and the objective linear or quadratic the result is an LP or QP, much easier to solve. [kel §1.5–1.6 pp. 3–4]
9. For a linear discrete-time system, direct transcription keeps both x[·] and u[·] as decision variables with the dynamics as linear equality constraints; with linear inequalities and a linear/quadratic objective the problem is a convex LP or QP that can be solved to global optimality at large scale, and is now commonly solved online in high-rate feedback. [ted "Direct Transcription"]
10. Direct shooting removes x[·] by forward simulation, x[n] = Aⁿx[0] + Σ A^{n−1−k}Bu[k]; for linear systems with linear/quadratic objectives it remains convex with fewer decision variables and constraints. [ted "Direct Shooting"]
11. Tedrake gives three reasons to still prefer direct transcription: numerical conditioning (shooting involves Aⁿ for large n — "the tail wagging the dog", which he says reflects a real property of the problem, not only the formulation), easier state constraints, and parallel constraint evaluation; transcription also yields a banded sparsity pattern, the same structure exploited by Riccati equations. [ted "Computational Considerations"]
12. Direct single shooting parameterises the control (often piecewise constant on N intervals), obtains states by numerical simulation, and optimises over the control parameters (and possibly the initial value s₀) only; it is a fully sequential approach and its NLP is usually dense. [rmd §8.5.1 pp. 532–534]
13. Direct multiple shooting keeps the interval-boundary states s_i as decision variables with continuity constraints s_{i+1} = x̃_i(t_{i+1}; s_i, q_i); it has (N + 1)n + Nm variables versus n + Nm for single shooting but is equivalent; integrations decouple and can run in parallel, state guesses can initialise the solver, and Newton-type contraction is often faster for nonlinear and unstable systems. [rmd §8.5.2 pp. 534–537]
14. RMD's rule of thumb: the sequential (single-shooting) approach is preferable when the solver cannot exploit sparsity and the system is stable; the simultaneous approach is preferable for unstable nonlinear systems, problems with state constraints, and systems needing implicit simulation. [rmd §8.1.3 p. 492]
15. Kelly notes that shooting yields small, dense NLPs, struggles with path constraints (intermediate states are not variables) and has highly nonlinear variable–constraint relations; multiple shooting is much more robust than single shooting. [kel §9.5–9.6 pp. 28–29]
16. Trapezoidal collocation represents the state and control by their values at collocation (knot) points and enforces the dynamics through x_{k+1} − x_k = ½h_k(f_k + f_{k+1}); integrals use the trapezoid rule and constraints are imposed at the collocation points; the control is then interpolated as a linear spline and the state as a quadratic spline. [kel §2.3 eqs. (2.5)–(2.8), pp. 5–6; §3.1–3.4 eqs. (3.1)–(3.10), pp. 6–8]
17. Hermite–Simpson collocation uses Simpson quadrature, x_{k+1} − x_k = (h_k/6)(f_k + 4f_{k+½} + f_{k+1}), with the midpoint state x_{k+½} = ½(x_k + x_{k+1}) + (h_k/8)(f_k − f_{k+1}); it is higher-order accurate than trapezoidal collocation, its state is a cubic Hermite spline (continuous first derivative), and it can be written in "compressed" or "separated" form. [kel §4.1–4.4 eqs. (4.3)–(4.4), pp. 8–10]
18. Tedrake describes direct collocation (citing Hargraves & Paris 1987) with a first-order polynomial control and cubic state spline whose only decision variables are the knot values; the dynamics are imposed at the segment midpoints, giving third-order-accurate integration with effectively two dynamics evaluations per segment. [ted "Direct Collocation"]
19. RMD describes direct collocation as an implicit Runge–Kutta method of collocation type imposed as equality constraints, typically with small stage order (two or three) and large N (e.g., 100 or 1000), giving a large but sparse NLP that is very efficient when sparsity is exploited; pseudospectral methods use one interval with a high-order polynomial, gaining accuracy for smooth trajectories but losing sparsity. [rmd §8.5.3 pp. 538–542]
20. Orthogonal collocation places collocation points at roots of orthogonal polynomials (Chebyshev or Legendre) and can achieve spectral (exponential) convergence in polynomial order for sufficiently smooth functions; Kelly notes it uses barycentric interpolation. [kel §9.7 p. 29]
21. Collocation constraints act as implicit Runge–Kutta integration; mesh refinement re-solves on finer meshes or higher-order segments where the error is large (hp-adaptive meshing). [kel §5.2 pp. 11–12]
22. A practical error check evaluates the dynamics residual ε(t) = ẋ(t) − f(t, x(t), u(t)) along the interpolated solution; it is zero at collocation points and nonzero between them, and its per-segment integral guides re-meshing. [kel §5.3 pp. 12–13]
23. NLP solvers need an initial guess and return only locally optimal solutions; simple initialisations (e.g., a straight line in state space between start and goal) often work, and harder problems can be solved through a sequence of simplified problems used as warm starts. [kel §5.1 p. 11]
24. Tedrake notes that a solver report of "infeasible" cannot be distinguished from being stuck in a local minimum, that shooting accepts an initial guess only for u(·) whereas transcription/collocation also accept a guess for x(·), and that for Acrobot and cart-pole swing-up a straight-line state guess was enough — and necessary. [ted "Getting good solutions... in practice."]
25. Solvers such as SNOPT, IPOPT and FMINCON expect "consistent" (smooth, deterministic, branch-free) functions; abs, min, max, variable-step integrators, iterative root finding with variable iteration counts and linear table interpolation break this; remedies are slack variables, smoothing, fixed-step integrators and fixed iteration counts. [kel §5.5 pp. 13–14]
26. Non-unique optima (often with singular arcs) prevent convergence; a small regularisation such as the integral of control squared makes the solution unique. Discontinuous (e.g., bang-bang) optimal controls are hard for polynomial splines; remedies are mesh refinement, smoothing, or multi-phase formulations. [kel §5.4 p. 13; §8 p. 22]
27. For direct shooting without state constraints, the gradient of the cost with respect to all inputs can be computed by one forward simulation and one backward adjoint recursion λ[n−1] = ∂ℓ/∂xᵀ + ∂f/∂xᵀλ[n]; Tedrake notes this is exactly backpropagation, i.e., reverse-mode automatic differentiation. [ted "The special case of direct shooting without state constraints"]
28. Iterative LQR linearises the dynamics and quadratises the cost around the current trajectory, computes a time-varying LQR solution backward and simulates forward, and repeats; it handles only unconstrained problems via the Riccati solution, so constraints are often added as penalties or an augmented Lagrangian; DDP differs by using a second-order model of the dynamics. [ted "Iterative LQR and Differential Dynamic Programming"; kel §9.8 p. 29]
29. An optimised trajectory replayed open loop may diverge from the plan, because optimisation uses coarser integration than simulation and solvers typically satisfy dynamics constraints only to about 10⁻⁶; Tedrake recommends designing a feedback controller to regulate back to the trajectory, e.g., time-varying (finite-horizon) LQR on the linearisation along the trajectory, or MPC. [ted "Local Trajectory Feedback Design", "Finite-horizon LQR", "Model-Predictive Control"]
30. Kelly's method guide: shooting suits accurate dynamics with simple controls (spacecraft with occasional burns), multiple shooting is generally preferred over single shooting, and collocation suits problems where dynamics and control need similar accuracy and the control structure is unknown (robot joint torques); there is no single best method. [kel §9.11 pp. 29–30]
31. Some constraints, such as deciding to go left or right around an obstacle, are fundamentally nonconvex in x; trajectory problems with path constraints are much harder than those without; hybrid systems (walking, staged rockets) use multi-phase or through-contact formulations. [ted "Trajectory optimization for the Double Integrator" box; kel §3.3 p. 7; §9.9–9.10 p. 29]
32. Gradient-free (zero-order) methods such as the cross-entropy method and model-predictive path-integral control are popular for trajectory optimization in model-based reinforcement learning, which Tedrake attributes mainly to trivial parallelisation on GPUs and some robustness to local minima. [ted "Zero-order optimization"]
33. Kelly's block-move example — unit mass, x(0) = 0, ν(0) = 0, x(1) = 1, ν(1) = 0, minimise ∫₀¹u² dt — has the analytic solution x*(t) = 3t² − 2t³, u*(t) = 6 − 12t; its trapezoidal transcription is a QP because the constraints are linear and the objective quadratic. [kel §2.1–2.2 eqs. (2.1)–(2.4), p. 4; §2.5 p. 6]

## Equations

Bolza problem (Kelly (1.1)–(1.3)):
$$\min_{t_0,t_F,x(\cdot),u(\cdot)}\ J\bigl(t_0,t_F,x(t_0),x(t_F)\bigr)+\int_{t_0}^{t_F}w\bigl(\tau,x(\tau),u(\tau)\bigr)\,d\tau\quad\text{s.t.}\ \dot x=f(t,x,u),\ h(t,x,u)\le 0$$
J boundary (Mayer) term, w integrand (Lagrange term), f dynamics, h path constraint.

Direct shooting map for linear discrete dynamics (Tedrake):
$$x[n]=A^n x[0]+\sum_{k=0}^{n-1}A^{\,n-1-k}Bu[k]$$

Multiple-shooting continuity (RMD (8.23c)):
$$s_{i+1}=\tilde x_i\bigl(t_{i+1};s_i,q_i\bigr),\qquad i=0,\dots,N-1$$

Trapezoidal collocation (Kelly (3.1)–(3.2)):
$$x_{k+1}-x_k=\tfrac12 h_k\,(f_k+f_{k+1}),\qquad \int_{t_0}^{t_F}w\,d\tau\approx\sum_{k=0}^{N-1}\tfrac12 h_k\,(w_k+w_{k+1})$$

Hermite–Simpson collocation (Kelly (4.3)–(4.4)):
$$x_{k+1}-x_k=\tfrac16 h_k\,(f_k+4f_{k+\frac12}+f_{k+1}),\qquad x_{k+\frac12}=\tfrac12(x_k+x_{k+1})+\tfrac{h_k}{8}(f_k-f_{k+1})$$

Adjoint (backward) recursion for shooting gradients (Tedrake):
$$\lambda[n-1]=\frac{\partial \ell}{\partial x[n]}^{\!\top}+\frac{\partial f}{\partial x[n]}^{\!\top}\lambda[n],\qquad \frac{\partial J}{\partial u[n]}=\frac{\partial \ell}{\partial u[n]}+\lambda[n]^\top\frac{\partial f}{\partial u[n]}$$

Block-move example and analytic optimum (Kelly (2.1)–(2.4)):
$$\min\int_0^1u^2\,dt\ \ \text{s.t.}\ \dot x=\nu,\ \dot\nu=u,\ x(0)=\nu(0)=\nu(1)=0,\ x(1)=1;\qquad x^*(t)=3t^2-2t^3,\ u^*(t)=6-12t,\ J^*=12$$
(J* = ∫₀¹(6 − 12t)² dt = 36 − 72 + 48 = 12, our arithmetic.)

## Worked example (`example.py`)

Original deterministic numpy program; synthetic toy problems. Runtime ≈0.1 s with one BLAS thread (the script sets `OPENBLAS_NUM_THREADS=1` by default before importing numpy, because on the test host multi-threaded OpenBLAS made these small solves take ~16–30 s). Output identical under numpy 1.26.4 and 2.x. All equality-constrained QPs are solved exactly through their KKT linear systems.

**Part 1 — block move, three transcriptions vs the analytic optimum J* = 12.**
- *Single shooting*: piecewise-constant control on N intervals, exact integration; only u is a variable. Costs: N = 4 → **12.8000**, 8 → 12.1905, 16 → 12.0471, 32 → **12.0117** (these equal 12N²/(N² − 1), our observation; error falls ≈4× per halving of h).
- *Trapezoidal collocation* (x, ν, u at N + 1 knots): costs N = 4 → **15.0588**, 8 → 12.7205, 16 → 12.1814, 32 → **12.0460** (error ≈4× smaller per halving). Max knot error |u_k − u*(t_k)|: 0.76, 0.43, 0.29, 0.17 — converges slowly in the max norm because the end knots lag (for N ≥ 8 the maximum is at t = 0 and t = 1; interior-knot errors are 0.27, 0.079, 0.022 for N = 8, 16, 32, checked separately; N = 4: u = 5.6471, 3.7647, 0, −3.7647, −5.6471 vs 6, 3, 0, −3, −6). Replaying the linear-spline control through the exact dynamics (RK4 aligned to the knots, exact for piecewise-linear u) lands at x(1) = **1.05882**, 1.01449, 1.00372, **1.00095** instead of 1: the collocation trajectory satisfies the dynamics only at collocation points.
- *Hermite–Simpson* (compressed form, extra midpoint control): J = **12.000000** and knot controls equal u* to below 10⁻¹² for every N (even N = 1, checked separately). Reason: the true solution (u linear, x cubic) is represented exactly by HS's quadratic control / cubic state and Simpson's rule — a special property of this problem, not of HS in general.

**Part 2 — conditioning for an unstable plant.** ẍ = 25x + u (open-loop eigenvalues ±5), exact zero-order-hold discretisation, N = 50 intervals over horizon T. Condition numbers of the KKT matrices for the terminal-state-constrained minimum-effort problem:

| T | max entry of shooting map | cond(KKT) shooting | cond(KKT) transcription |
|---|---|---|---|
| 1 s | 1.41e+00 | 1.86e+03 | 8.31e+03 |
| 2 s | 3.99e+02 | 3.79e+05 | 5.50e+03 |
| 3 s | 8.47e+04 | 6.84e+07 | 5.02e+03 |
| 4 s | 1.60e+07 | 1.17e+10 | 5.02e+03 |

Shooting's sensitivity of the final state to early inputs grows like e^{5T} and its KKT condition number with it; transcription's stays near 5×10³. Illustrates claims 11 and 13–14 (unstable systems favour simultaneous methods). At T = 1 s shooting is actually better conditioned — the advantage is not universal.

Hand-checkable small cases (verified with the same functions, not printed): trapezoid N = 2 → u = (8, 0, −8), J = 32; shooting N = 2 → u = (4, −4), J = 16; trapezoid N = 1 → infeasible (singular KKT).

## Exercises

1. **Understanding.** Why is a solution from trajectory optimization "open-loop", and what has to be added before running it on a robot? *Answer:* It is a single time-indexed u(t) (and x(t)) from one initial state (claims 3, 5). Model error, disturbances, coarse integration and solver tolerance (~10⁻⁶) make the real state drift (claim 29; Part 1's replay ends at x(1) = 1.05882 for trapezoid N = 4). Add feedback: time-varying LQR around the trajectory or re-solve in an MPC loop (`lqr`, `model-predictive-control`).
2. **Hand calculation.** Block move with N = 2 (h = 0.5). (a) Trapezoidal collocation: find x₁, ν₁, the controls and the discrete cost. (b) Single shooting with piecewise-constant u. *Answer:* (a) Position constraints: x₁ − 0 = 0.25(0 + ν₁) and 1 − x₁ = 0.25(ν₁ + 0) ⇒ x₁ = 0.5, ν₁ = 2. Velocity constraints: 2 = 0.25(u₀ + u₁), −2 = 0.25(u₁ + u₂) ⇒ u₀ = 8 − u₁, u₂ = −8 − u₁. Cost 0.25(u₀² + u₁²) + 0.25(u₁² + u₂²) = 0.25(128 + 4u₁²) is minimal at u₁ = 0: u = (8, 0, −8), J = 32 (vs analytic 12 and u* = (6, 0, −6)). (b) Final velocity 0.5(u₀ + u₁) = 0 ⇒ u₁ = −u₀; final position 0.375u₀ + 0.125u₁ = 0.25u₀ = 1 ⇒ u₀ = 4; J = 0.5(16 + 16) = 16. Both converge to 12 as N grows (Part 1).
3. **Boundary / counterexample.** (a) Show trapezoidal collocation of the block move is infeasible with N = 1. (b) "Hermite–Simpson hit J = 12 exactly at N = 4, so it has no discretisation error." *Answer:* (a) With one segment, x₁ − x₀ = ½·1·(ν₀ + ν₁) = 0 because both velocities are fixed at 0, but the boundary conditions demand x₁ − x₀ = 1 — contradiction (the example's KKT matrix is singular). (b) Exactness here comes from the optimum being a cubic state with linear control, which HS represents exactly; for general nonlinear dynamics HS has discretisation error and one must check the dynamics residual ε(t) and refine the mesh (claims 21–22).
4. **Evidence judgment.** Someone compares methods by condition number at T = 1 s only and concludes "shooting is better conditioned than transcription". *Answer:* At T = 1 s, shooting 1.86e3 vs transcription 8.31e3 does favour shooting, but for this unstable plant shooting's condition number grows to 1.17e10 at T = 4 s while transcription stays at 5.02e3 (Part 2). The conclusion depends on horizon and stability (claims 11, 14); one toy plant and unscaled KKT matrices are weak evidence for solver behaviour in general.
5. **Transfer / method choice.** Plan a swing-up for an unstable underactuated robot with joint-limit and obstacle constraints, given a decent model. Which transcription, and what else? *Answer:* Prefer a simultaneous method — direct collocation or multiple shooting — because the system is unstable and has state constraints (claims 13–14, 11); supply a straight-line state guess (claim 24); smooth all model functions (claim 25); expect local minima and nonconvex obstacle constraints (claims 23, 31), so try several initialisations; after solving, check the dynamics residual / refine the mesh (claim 22), then stabilise with time-varying LQR or MPC (claim 29). Single shooting would suit a smooth, stable system with simple controls (claim 30).

## Chinese terminology

| English | Chinese |
|---|---|
| trajectory optimization | 轨迹优化 |
| trajectory | 轨迹 |
| optimal control problem (OCP) | 最优控制问题 |
| open-loop / closed-loop solution | 开环解 / 闭环解 |
| policy | 策略 |
| decision variable | 决策变量 |
| objective function | 目标函数 |
| Bolza / Lagrange / Mayer form | 博尔扎型 / 拉格朗日型 / 迈耶型 |
| path constraint | 路径约束 |
| boundary constraint / boundary condition | 边界约束 / 边界条件 |
| feasible / admissible control | 可行 / 容许控制 |
| direct method / indirect method | 直接法 / 间接法 |
| transcription / direct transcription | 转录 / 直接转录法 |
| nonlinear program (NLP) | 非线性规划（NLP） |
| quadratic program (QP) / linear program (LP) | 二次规划（QP）/ 线性规划（LP） |
| direct single shooting | 直接单重打靶法 |
| direct multiple shooting | 直接多重打靶法 |
| sequential / simultaneous approach | 序贯法 / 联立法 |
| condensing | 压缩（消元） |
| collocation / collocation point / knot point | 配点 / 配点（配置点）/ 节点 |
| direct collocation | 直接配点法 |
| trapezoidal collocation | 梯形配点法 |
| Hermite–Simpson collocation | 埃尔米特—辛普森配点法 |
| compressed / separated form | 压缩形式 / 分离形式 |
| orthogonal collocation / pseudospectral method | 正交配点 / 伪谱法 |
| spline (linear / quadratic / cubic Hermite) | 样条（线性 / 二次 / 三次埃尔米特） |
| quadrature (trapezoid rule, Simpson's rule) | 求积（梯形公式、辛普森公式） |
| implicit Runge–Kutta | 隐式龙格—库塔 |
| mesh refinement / hp-adaptive | 网格细化 / hp 自适应 |
| dynamics residual (defect) | 动力学残差（缺陷） |
| initial guess / initialisation | 初始猜测 / 初始化 |
| local minimum / global optimum | 局部极小 / 全局最优 |
| slack variable | 松弛变量 |
| singular arc | 奇异弧 |
| bang-bang control | 砰砰控制（bang-bang 控制） |
| sparsity / banded | 稀疏性 / 带状 |
| condition number | 条件数 |
| adjoint equation | 伴随方程 |
| reverse-mode automatic differentiation | 反向模式自动微分 |
| iterative LQR (iLQR) | 迭代 LQR（iLQR） |
| differential dynamic programming (DDP) | 微分动态规划（DDP） |
| augmented Lagrangian | 增广拉格朗日 |
| sequential quadratic programming (SQP) / interior point | 序列二次规划（SQP）/ 内点法 |
| trajectory stabilisation | 轨迹镇定 |
| multi-phase / through-contact | 多阶段 / 穿越接触（through-contact） |
| cross-entropy method / MPPI | 交叉熵方法 / 模型预测路径积分（MPPI） |
| zero-order hold | 零阶保持 |
| curse of dimensionality | 维数灾难 |

(Checked: 轨迹优化, 二次规划, 配点 (in an unrelated sense), 伴随, 稀疏, 序列二次规划 occur in zh articles; 直接转录法, 双积分器, 砰砰控制, 黎卡提 follow the `optimal-control` table in this batch. 打靶法, 埃尔米特—辛普森, 伪谱法 are new.)

## Pitfalls for the writer

- Do not say collocation is "always better" than shooting: Kelly says there is no best method; Part 2 shows shooting better conditioned at T = 1 s.
- Hermite–Simpson's exactness in Part 1 is special to this polynomial solution; do not generalise.
- The 12N²/(N² − 1) pattern for single shooting is our observation from the printed numbers, not a source claim; present it as such or omit.
- Do not attribute direct collocation's invention: Tedrake *cites* Hargraves & Paris (1987); we did not read that paper. Say "Tedrake's notes cite…".
- Kelly's paper: read as the author's 2017 preprint PDF; do not cite SIAM volume/page numbers (not read).
- Tedrake's "about 10⁻⁶" is the typical default solver tolerance he mentions, not a fixed property.
- Do not present iLQR as handling constraints natively (claim 28). Do not equate DDP and iLQR (Tedrake notes many papers conflate them).
- Condition numbers in Part 2 are of unscaled KKT matrices; real solvers scale and exploit structure. Present as an illustration of the sensitivity trend, not a solver benchmark.
- Pontryagin / adjoint derivations belong to `optimal-control`; here only state the discrete adjoint recursion for gradients.
- The example's `OPENBLAS_NUM_THREADS` line is a runtime convenience, not part of the method; mention only if needed.
