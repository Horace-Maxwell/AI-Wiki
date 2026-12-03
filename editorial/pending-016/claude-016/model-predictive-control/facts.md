# model-predictive-control — fact sheet (research subagent, batch 016)

Fact cutoff 2026-09-04. Sources accessed 2026-12-03. The two sources were downloaded and read as extracted text (`pdftotext -layout` for the book; tag-stripped HTML for the notes). Exact pages and sections read are in `data.json` → `sourceChecks`.

Source tags:
- `[rmd]` = rawlings-mayne-diehl-mpc-2e-scoped-016 — Rawlings, Mayne & Diehl, *Model Predictive Control: Theory, Computation, and Design*, 2nd ed., the authors' free PDF of the fifth printing (Sept 2024; 2nd ed. first printed Oct 2017). Page numbers are the **printed book page numbers** (PDF page = printed page + 50).
- `[ted]` = tedrake-underactuated-trajopt-2024-scoped-016 — Russ Tedrake, *Underactuated Robotics*, chapter "Trajectory Optimization", `book/trajopt.html` at GitHub commit `1e1402ff50ca9de7bebaf6849a59114085393d2b` (2024-11-11; the page says "© Russ Tedrake, 2024"). The live page fetched the same day had identical text. Locators are section headings inside that chapter.

## Scope

**Model predictive control (MPC)**, also called receding-horizon control: at every sampling instant, solve a finite-horizon optimal control problem from the current (measured or estimated) state using a dynamic model, apply only the first input, then repeat at the next instant. This article covers: the finite-horizon problem P_N(x) (stage cost, terminal cost, state/input constraints, terminal set); the receding-horizon law κ_N(x) as an implicit feedback law; linear MPC as a quadratic program (condensed vs sparse formulations); why finite-horizon optimisation can destabilise and how terminal cost/terminal set give recursive feasibility and Lyapunov stability; the linear constrained recipe (LQR terminal cost + invariant terminal set); omitting the terminal constraint, soft constraints; nonlinear MPC and nonconvexity; real-time computation (warm start, shift, real-time iteration); a short, second-hand history.

Neighbours (link, do not re-derive):
- `optimal-control` (batch 016, other agent) — general optimal control, Pontryagin, HJB, dynamic programming in continuous time.
- `lqr` (batch 016, other agent) — Riccati recursion, infinite-horizon LQR and the DARE. MPC uses the DARE solution as terminal cost; only state the result here.
- `trajectory-optimization` (this batch, same agent) — transcription methods (shooting, multiple shooting, collocation) used to solve the MPC problem numerically; MPC = trajectory optimization re-solved in a loop.
- `constrained-optimization`, `kkt`, `convexity`, `newton-method` (written) — QP/NLP optimality conditions and solvers.
- `recursion-dynamic-programming`, `bellman-equations` (written) — DP; MPC as an online way to evaluate the DP law at one state.
- `pid-control`, `robot-dynamics` (batch 016) — PID as the model-free contrast; robot models used inside MPC.
- `state-estimation`, `kalman-filter` (catalogue) — MPC needs the current state; estimation error makes the problem uncertain.
- `model-based-rl`, `safe-rl` (written) — learned-model planning and constraint handling in RL; mention only.

## Kind and level

`engineering`; level `advanced` (needs LQR, QP/KKT and Lyapunov ideas).

## Key claims

1. The basic concept of MPC is to use a dynamic model to forecast system behaviour and optimise the forecast to choose the current control move; MPC has its roots in optimal control, and because the optimal move depends on the initial state, a second ingredient is estimating that state from past measurements. [rmd §1.2 p. 1]
2. MPC obtains the control action by solving online, at each sampling instant, a finite-horizon optimal control problem whose initial state is the current plant state, and applies only the first control of the optimal sequence; the procedure is repeated at the next sampling instant for the successor state. [rmd §2.1 p. 89; §2.2 p. 99]
3. Tedrake states the recipe in four steps — measure the state, optimise a trajectory from it, execute the first action, let the system evolve one step and repeat — and calls re-solving an N-step problem at every step "receding-horizon" MPC because the horizon keeps moving forward in time. [ted "Model-Predictive Control", "Receding-horizon MPC"]
4. The constraints (e.g., valve saturations) are the main feature that distinguishes MPC from standard linear quadratic (LQ) control. [rmd §1.3.1 p. 11]
5. With quadratic cost, large Q relative to R drives the state to the origin quickly at the expense of large control action, large R slows the response; choosing Q and R is not obvious and MPC inherits this tuning difficulty of LQ control. [rmd §1.3.1 p. 12]
6. For x⁺ = f(x, u), the MPC problem P_N(x) minimises V_N(x, u) = Σ_{k=0}^{N−1} ℓ(x(k), u(k)) + V_f(x(N)) over the input sequence u, subject to (x(k), u(k)) ∈ Z and the terminal constraint x(N) ∈ X_f; it is a parametric optimisation problem in the parameter x, and X_N, the set of states for which a feasible u exists, is its domain. [rmd §2.2 eqs. (2.1)–(2.8), pp. 93–97]
7. A rate constraint |u(k) − u(k−1)| ≤ c can be written as an ordinary constraint by adding a state z with z⁺ = u. [rmd §2.2 p. 94]
8. MPC implicitly implements the feedback law κ_N(x) := u⁰(0; x) but computes it only at the current state; determining κ_N(·) for all states is usually intractable when constraints or nonlinearities are present and the state dimension is large, so MPC is best regarded as a practical way to implement the dynamic-programming solution. [rmd §2.1 pp. 89–90; §2.2 p. 99; §2.3 p. 107]
9. If the system is linear, the cost quadratic and the constraint set polyhedral, P_N(x) is a quadratic program (QP); with an ellipsoidal terminal set it stays convex but is no longer a QP. [rmd Example 2.5 p. 100 with footnote 2; §2.5.4 pp. 136–137]
10. In Example 2.5 (x⁺ = x + u, ℓ = (x² + u²)/2, V_f = x²/2, |u| ≤ 1, N = 2), the condensed cost has Hessian H = [[3, 1], [1, 2]] and linear term [2, 1]x, and the resulting MPC law is κ_N(x) = −sat(3x/5): piecewise affine, with a piecewise quadratic value function. [rmd Examples 2.5–2.6, pp. 99–104]
11. The MPC problem can keep the states as decision variables (with the dynamics as equality constraints) or eliminate them by forward simulation; for linear MPC this mainly changes sparsity: the eliminated ("condensed") problem has fewer variables but denser matrices, condensing is typically preferable for small N and a sparse solver on the full problem for large N. [rmd §2.2 p. 96; §8.1.3 pp. 490–491]
12. Optimality does not ensure stability: in RMD's example (A = [[4/3, −2/3], [1, 0]], B = [1, 0]ᵀ, Q = CᵀC + 0.001I, R = 0.001), using the first gain of the N = 5 finite-horizon LQ problem as a fixed feedback gives closed-loop eigenvalues {1.307, 0.001} (unstable), N = 7 gives {0.989, 0.001}, and the infinite-horizon gain gives {0.664, 0.001}. [rmd §1.3.4 pp. 21–22]
13. The standard way to prove MPC stability is to use the optimal value function V_N⁰ as a Lyapunov function, which needs the descent property V_N⁰(f(x, κ_N(x))) ≤ V_N⁰(x) − ℓ(x, κ_N(x)); this does not usually hold for a finite horizon unless the terminal ingredients V_f, X_f and ℓ are chosen appropriately. [rmd §2.4.1 pp. 113–114; §2.4.2 eq. (2.17), p. 117]
14. RMD's basic stability assumption (Assumption 2.14) requires that for every x ∈ X_f some admissible u keeps f(x, u) ∈ X_f and satisfies V_f(f(x, u)) − V_f(x) ≤ −ℓ(x, u), together with K∞ lower/upper bounds on ℓ and V_f; i.e., X_f is control invariant and V_f is a local control Lyapunov function on it. [rmd §2.4.2 p. 114; §2.11 p. 168]
15. Under the standing assumptions plus Assumptions 2.14 and 2.17 (weak controllability), the origin is asymptotically stable for x⁺ = f(x, κ_N(x)) with region of attraction X_N (Theorem 2.19); with quadratic bounds the stability is exponential (Theorem 2.21). [rmd §2.4.2 p. 119; §2.4.3 p. 120]
16. If X_f is control invariant, X_N is positive invariant under the MPC law, so if P_N(x(0)) is solvable then P_N is solvable at every later state — recursive feasibility; additive disturbances, model error or state-estimation error can destroy this property. [rmd §2.3 p. 112; §2.5 p. 131]
17. The proof of the descent property builds a feasible candidate for the next problem by shifting the previous optimal sequence one step and appending a terminal-set input. [rmd §2.4.2 pp. 116–117]
18. Tedrake describes the simplest mechanism for recursive feasibility when stabilising a fixed point (x*, u*): a final-value constraint x[N] = x*, because the shifted previous solution padded with (x*, u*) is feasible at the next step; with zero-cost equilibrium at the end, the optimal cost is then non-increasing and serves as a Lyapunov function. [ted "Recursive feasibility", "MPC and Lyapunov functions"]
19. For linear systems with input and state constraints, a standard choice is V_f(x) = ½xᵀPx with P from the discrete algebraic Riccati equation (the unconstrained infinite-horizon LQR value) and X_f the maximal invariant constraint-admissible set for x⁺ = (A + BK)x; then the origin is exponentially stable in X_N and P_N(x) is a QP if X and U are polyhedral. [rmd §2.5.4 pp. 136–137]
20. For unconstrained linear-quadratic problems with V_f equal to the infinite-horizon value, the MPC law equals the LQR gain for every horizon length. [rmd §2.5.1 pp. 132–133]
21. For stable A with only input constraints, V_f = ½xᵀPx with AᵀPA + Q = P (zero-input cost) works without any terminal constraint and gives global exponential stability. [rmd §2.5.3 p. 135]
22. The terminal constraint can be dropped by replacing V_f with βV_f for sufficiently large β, provided the initial state lies in a suitable subset; avoiding a terminal (state) constraint is attractive because control-only constraints are easier to solve. [rmd §2.6 pp. 144–145]
23. If an unforeseen event makes the state infeasible, the optimal control problem cannot be solved and the controller fails; RMD recommends soft state constraints where design aims allow, or switching to soft constraints until the hard ones can again be met. [rmd §2.5 pp. 131–132]
24. RMD's stability results are nominal: they assume no uncertainty, that the next state is exactly as predicted and that the global optimum is computed; with uncertainty the state may leave the region where the problem is solvable, and robust MPC techniques are needed. [rmd §2.1 pp. 90–91]
25. Continuity: for linear dynamics with polyhedral constraints the value function is continuous (Theorem 2.7); RMD's Example 2.8 shows a nonlinear system with a terminal equality constraint whose MPC law and value function are discontinuous. [rmd §2.2 pp. 104–106]
26. In MPC practice the line between convex and nonconvex problems usually coincides with the line between linear and nonlinear models; nonlinear MPC is nearly always nonconvex and can have several local minima (Example 8.1 with f(x, u) = x + u − 2u², N = 1). [rmd §8.1.2 pp. 487–490]
27. RMD argues it is not a good idea to insist that the MPC problem be solved exactly: computation causes feedback delay, and errors smaller than modelling errors barely change closed-loop performance; the choice of algorithm is a trade-off between accuracy and computation time. [rmd §8.1 pp. 485–486]
28. Online algorithms exploit the sequence of related problems: warm starting (reuse the previous solution), shift initialisation (move it one step forward), splitting computation into a preparation and a short feedback phase, and iterating while the problem changes with one iteration per sampling time (real-time iteration). [rmd §8.9.1 pp. 568–571]
29. With a terminal equality constraint x_N = 0, a large state dimension n, small input dimension m and a horizon with Nm < n, the equality constraints outnumber the variables, so LICQ cannot hold. [rmd §8.8 p. 567]
30. The feasible set X_N is the domain of attraction for many of these controllers but usually cannot be computed except for small linear-polyhedral problems; in practice it is estimated by simulation. [rmd §2.10 p. 166]
31. History as summarised by RMD (second-hand; originals not read): Propoi (1963) proposed a form of MPC using linear programming; Lee and Markus (1967) described re-solving open-loop control from the measured state; Richalet et al. (1978) triggered a surge of interest in process control, followed by papers such as Cutler and Ramaker (1980); MPC became widely used in process industries for problems with hard constraints; stability was not resolved in this early literature; Keerthi and Gilbert (1988) showed a terminal equality constraint stabilises constrained nonlinear discrete-time systems; Chen and Allgöwer (1998) used terminal cost and terminal set for nonlinear continuous-time systems; Mayne et al. (2000) distilled the conditions as "stability axioms". [rmd §2.11 pp. 166–169]
32. Tedrake describes linear MPC as so well understood that it is considered the de facto generalisation of LQR for linear systems with linear constraints, and notes that the MPC policy has no closed form — it is represented only implicitly by the optimisation (explicit MPC studies representing it). [ted "Model-Predictive Control", "MPC and Lyapunov functions"]

## Equations

Finite-horizon problem solved at state x (RMD (2.3)–(2.7)):
$$\mathbb{P}_N(x):\quad V_N^0(x)=\min_{\mathbf u}\ \sum_{k=0}^{N-1}\ell\bigl(x(k),u(k)\bigr)+V_f\bigl(x(N)\bigr)\quad\text{s.t.}\ x(0)=x,\ x(k+1)=f\bigl(x(k),u(k)\bigr),\ \bigl(x(k),u(k)\bigr)\in\mathbb Z,\ x(N)\in\mathbb X_f$$
x state, u input, N horizon, ℓ stage cost, V_f terminal cost, Z state–input constraint set, X_f terminal set.

Receding-horizon law:
$$\kappa_N(x)=u^0(0;x),\qquad x^+=f\bigl(x,\kappa_N(x)\bigr)$$

Quadratic stage cost used in the linear case:
$$\ell(x,u)=\tfrac12\left(x^\top Qx+u^\top Ru\right),\qquad V_f(x)=\tfrac12 x^\top Px$$

Condensed prediction (Tedrake, direct shooting) — states as linear functions of the inputs:
$$x[n]=A^n x[0]+\sum_{k=0}^{n-1}A^{\,n-1-k}Bu[k]$$

Terminal ingredient condition (RMD Assumption 2.14(a)):
$$\forall x\in\mathbb X_f\ \exists u:\ (x,u)\in\mathbb Z,\quad f(x,u)\in\mathbb X_f,\quad V_f\bigl(f(x,u)\bigr)-V_f(x)\le-\ell(x,u)$$

Descent of the value function (RMD (2.17)):
$$V_N^0\bigl(f(x,\kappa_N(x))\bigr)\le V_N^0(x)-\ell\bigl(x,\kappa_N(x)\bigr)$$

DARE / LQR terminal cost (RMD (1.18); derived in `lqr`):
$$P=Q+A^\top PA-A^\top PB\,(B^\top PB+R)^{-1}B^\top PA,\qquad K=-(B^\top PB+R)^{-1}B^\top PA$$

## Worked example (`example.py`)

Original deterministic numpy program (synthetic toy problems; not an industrial benchmark). Runtime ≈0.5 s; output identical under numpy 1.26.4 (pinned) and numpy 2.x.

**Part 1 — finite horizon without terminal ingredients can destabilise.** Reproduces RMD §1.3.4: iterate the Riccati recursion N−1 times from P = Q, take K(0), report |eig(A + BK(0))|:
- N = 5: **1.307**, 0.001 (unstable); N = 7: **0.989**, 0.001; N = 200 (≈ infinite horizon): **0.664**, 0.001. Matches the book's {1.307, 0.001}, {0.989, 0.001}, {0.664, 0.001}.

**Part 2 — RMD Example 2.5 by projected gradient.** Box-constrained QP min ½uᵀHu + (2x, x)·u, |u_i| ≤ 1, H = [[3, 1], [1, 2]], solved with projected gradient (step 1/λ_max, 2000 iterations). First input equals −sat(3x/5) at every tested x:
- x = 0.5 → u = (−0.3000, −0.1000), V = 0.2000; x = 1 → (−0.6000, −0.2000), V = **0.8000**; x = 5/3 → (−1, −0.3333), V = 2.2222; x = 2.25 → (−1, **−0.6250**), V = **4.2031**; x = 3 → (−1, −1), V = 8.0000; x = 10 → (−1, −1), V = **123.5000**.
- Note: RMD p. 100 prints V_N⁰(10) = 124; direct evaluation of the book's own cost at u = (−1, −1) gives ½(100 + 81 + 64 + 1 + 1) = 123.5, so the book's figure is rounded or a slip. Quote 123.5 and, if mentioned, say the book prints 124.

**Part 3 — receding-horizon MPC of a constrained double integrator vs LQR.** Synthetic plant: dt = 0.1 s, A = [[1, 0.1], [0, 1]], B = [0.005, 0.1]ᵀ, start (position 4, velocity 0), goal origin, 80 steps (8 s). Q = diag(1, 0.1), R = 0.1. Constraints |u| ≤ 1 and |velocity| ≤ 1. LQR gain from the DARE: K = [**−2.7623, −2.5075**]. MPC: horizon N = 30 (3 s), terminal cost ½xᵀPx with the DARE P, **no terminal constraint set**, condensed QP with 30 inputs and 60 inequality rows, solved by a hand-written ADMM loop (300 iterations per step, fixed ρ = 1, warm-started by shifting the previous solution). Results (closed-loop cost Σ xᵀQx + Ru² over 80 steps; settle = first time after which |position| < 0.05; violation = max excess over either bound):

| controller | max abs u | max abs velocity | min position | cost | settle | violation |
|---|---|---|---|---|---|---|
| unconstrained LQR | 11.049 | 3.116 | −0.101 | 145.24 | 3.6 s | 1.0e+01 |
| LQR clipped to abs(u) ≤ 1 | 1.000 | 2.051 | −0.534 | 265.72 | 6.0 s | 1.1e+00 |
| MPC | 1.000 | 1.000 | −0.032 | 303.54 | 4.9 s | 5.3e-09 |

Interpretation: unconstrained LQR needs inputs 11× the bound; clipping the LQR input respects |u| ≤ 1 but cannot see the velocity limit (reaches 2.051) and overshoots to −0.534; MPC respects both limits (violation 5.3e-9 is solver tolerance), overshoots only to −0.032 and settles in 4.9 s vs 6.0 s. MPC's accumulated cost is **higher** than clipped LQR's (303.54 vs 265.72) because it obeys the velocity limit and therefore moves more slowly — costs of controllers satisfying different constraint sets are not comparable. Checked: 3000 ADMM iterations per step give the same printed numbers.

## Exercises

1. **Understanding.** If MPC computes an optimal input sequence for the next N steps, why does it apply only the first input and re-solve? *Answer:* Re-solving from the newly measured state closes the loop. In the deterministic nominal case with exact model, RMD notes the open-loop optimum and the DP feedback coincide, so re-solving changes nothing; but with disturbances, model error or estimation error, future states differ from the prediction, and re-optimising from the actual state is what provides feedback (claims 2, 8, 24). The horizon also recedes, so constraints far ahead come into view each step.
2. **Hand calculation (RMD Example 2.5).** For x⁺ = x + u, N = 2, ℓ = (x² + u²)/2, V_f = x²/2, |u| ≤ 1, the condensed cost is (3/2)x² + x(2u₀ + u₁) + ½uᵀHu with H = [[3, 1], [1, 2]]. (a) Find u⁰ and V at x = 1. (b) At x = 2.25. *Answer:* (a) Unconstrained minimiser a(x) = −H⁻¹[2, 1]ᵀx = −(1/5)[3, 1]ᵀx = (−0.6, −0.2), inside the box, so u⁰ = (−0.6, −0.2); V = 1.5 + (−1.2 − 0.2) + ½(3·0.36 + 2·0.12 + 2·0.04) = 1.5 − 1.4 + 0.7 = 0.8. (b) a(2.25) = (−1.35, −0.45) leaves the box; on the face u₀ = −1, stationarity in u₁ gives −1 + 2u₁ + x = 0 ⇒ u₁ = 0.5 − 0.5x = −0.625, and the multiplier λ = −2.5 + 1.5x = 0.875 > 0 confirms optimality; V = 4.2031. First input −1 = −sat(3·2.25/5). Matches example Part 2.
3. **Boundary / counterexample.** "A finite-horizon optimal controller is automatically stabilising, as long as the horizon is reasonably long." *Answer:* False. RMD's example gives an unstable closed loop at N = 5 (|eig| 1.307) and a stable one at N = 7 (0.989) — stability depends on the horizon and terminal ingredients, not on optimality (claim 12, Part 1). Guarantees come from a terminal cost/terminal set satisfying Assumption 2.14 (claims 14–15) or from the "sufficiently long horizon" literature. A second boundary: a terminal equality constraint x(N) = 0 with Nm < n makes the problem violate LICQ (and is infeasible from most states) (claim 29), e.g. a double integrator (n = 2, m = 1) cannot generally be driven to the origin in N = 1 step.
4. **Evidence judgment.** A report says "MPC performed worse than saturated LQR: cost 303.54 vs 265.72." *Answer:* The two controllers do not satisfy the same constraints: clipped LQR reaches velocity 2.051, violating the |v| ≤ 1 limit that MPC enforces (max 1.000). A fair comparison is among controllers that meet all constraints; one should also report overshoot (−0.534 vs −0.032) and settling (6.0 s vs 4.9 s). One synthetic plant and one initial state support no general ranking.
5. **Transfer / method choice.** A robot joint has torque and velocity limits and a good linear model near its operating point; computation allows a small QP every 1 ms. Choose between LQR with clipping, linear MPC and nonlinear MPC. *Answer:* LQR + clipping handles only input limits and ignores state limits (claim 4, Part 3). Linear MPC encodes both as a QP (claim 9) and fits a 1 ms budget if the problem is small, warm-started and possibly solved inexactly (claims 27–28); use soft state constraints to avoid infeasibility (claim 23), and choose terminal cost/set or a long horizon for stability (claims 19, 22). Nonlinear MPC is needed only if the linear model is poor over the operating range; it is nonconvex with local minima (claim 26) and costs more per step.

## Chinese terminology

| English | Chinese |
|---|---|
| model predictive control (MPC) | 模型预测控制（MPC） |
| receding-horizon control | 滚动时域控制 |
| prediction horizon / horizon length N | 预测时域 / 时域长度 N |
| finite / infinite horizon | 有限时域 / 无限时域 |
| stage cost | 阶段代价 |
| terminal cost | 终端代价 |
| terminal constraint / terminal set | 终端约束 / 终端集 |
| terminal equality constraint | 终端等式约束 |
| state constraint / input constraint | 状态约束 / 输入约束 |
| hard / soft constraint | 硬约束 / 软约束 |
| rate constraint | 变化率约束 |
| feasible set | 可行集 |
| recursive feasibility | 递归可行性 |
| control invariant set / positive invariant set | 控制不变集 / 正不变集 |
| maximal (invariant) constraint-admissible set | 最大（不变）约束容许集 |
| control Lyapunov function (CLF) | 控制李雅普诺夫函数（CLF） |
| Lyapunov function | 李雅普诺夫函数 |
| value function | 价值函数 |
| asymptotic / exponential stability | 渐近稳定 / 指数稳定 |
| region of attraction | 吸引域 |
| nominal stability | 标称稳定性 |
| robust MPC | 鲁棒 MPC |
| quadratic program (QP) | 二次规划（QP） |
| nonlinear program (NLP) | 非线性规划（NLP） |
| condensing / condensed problem | 压缩（消元）/ 压缩问题 |
| sparse formulation | 稀疏形式 |
| implicit control law | 隐式控制律 |
| explicit MPC | 显式 MPC |
| piecewise affine | 分段仿射 |
| saturation | 饱和 |
| Riccati equation / DARE | 黎卡提方程 / 离散代数黎卡提方程（DARE） |
| linear quadratic regulator (LQR) | 线性二次调节器（LQR） |
| projected gradient | 投影梯度 |
| ADMM (alternating direction method of multipliers) | 交替方向乘子法（ADMM） |
| warm start | 热启动 |
| shift initialisation | 平移初始化 |
| real-time iteration | 实时迭代 |
| move blocking | 输入分块（move blocking） |
| double integrator | 双积分器 |
| process control | 过程控制 |
| LICQ (linear independence constraint qualification) | 线性无关约束规范（LICQ） |

(Checked prior zh usage: 模型预测控制, 二次规划, 投影梯度, 热启动, 可行集, 价值函数 already occur; 滚动时域 occurs once in another sense. 黎卡提方程, 终端代价, 终端约束, 双积分器 follow the `optimal-control` fact sheet's table in this batch. 李雅普诺夫, 递归可行性 are new.)

## Pitfalls for the writer

- Do not say MPC "guarantees stability" in general. Guarantees in RMD are **nominal** and need the terminal ingredients (Assumption 2.14) or other conditions; Part 3's controller uses a DARE terminal cost but **no terminal set**, so it is not covered by Theorem 2.19 as stated — present it as a demonstration, not a certified design.
- Do not claim MPC beats LQR on cost. In Part 3, MPC's cost is higher than clipped LQR's because the constraint sets differ; the point is constraint satisfaction.
- RMD p. 100 prints V_N⁰(10) = 124; the exact value from its own formula is 123.5 (example prints 123.5000).
- History claims (Propoi 1963, Lee & Markus 1967, Richalet 1978, Cutler & Ramaker 1980, Keerthi & Gilbert 1988, Chen & Allgöwer 1998, Mayne et al. 2000) are second-hand from RMD §2.11; say "as summarised by Rawlings, Mayne and Diehl". Do not give company names (e.g., DMC/IDCOM as products) — not read.
- "Thousands of applications" is RMD's phrase; do not turn it into a market statistic.
- The 1-ms robot example in exercise 5 is hypothetical; neither source gives a robot MPC timing.
- Tedrake's notes are a living web text; cite the fixed commit, and attribute "de facto generalisation of LQR" to Tedrake, not as a consensus fact.
- MPC needs the current state; when it is estimated, results of the deterministic chapter do not directly apply (claim 24). Do not imply the example models estimation.
- Do not re-derive the Riccati recursion or Pontryagin conditions (belong to `lqr`/`optimal-control`).
- ADMM in the example is our own implementation choice; neither source prescribes ADMM. The projected-gradient solver in Part 2 is likewise our choice.
