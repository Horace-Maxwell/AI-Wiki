# optimal-control — fact sheet (research subagent, batch 016)

Fact cutoff 2026-09-04. Sources accessed 2026-12-03 (PDFs downloaded and read via `pdftotext`; HTML chapters read as text from Wayback snapshots taken before the cutoff).

Source tags:
- `[obc]` = murray-obc-optimal-control-2023-scoped-016 — R. M. Murray, *Optimization-Based Control*, Chapter 3 "Optimal Control", version v2.3d (14 Jan 2023), Caltech PDF `obc-optimal_14Jan2023.pdf`. Page numbers are chapter pages (3-1 … 3-26).
- `[ur-dp]` = tedrake-underactuated-dp-2024-scoped-016 — R. Tedrake, *Underactuated Robotics*, Ch. 7 "Dynamic Programming" (© 2024 working notes), Wayback snapshot 2026-08-14. HTML has no page numbers; locators are section headings.
- `[fbs]` = astrom-murray-feedback-systems-2e-scoped-016 (existing ID) — Åström & Murray, *Feedback Systems* 2e, electronic v3.1.5. Used here only for the history line (§7.6 p. 7-33, ch. 8 epigraph p. 8-1) and the LQR summary (§7.5 pp. 7-28–7-29).

## Scope

**Optimal control** chooses the input history (or a feedback policy) of a dynamical system to minimise a scalar cost — typically an integral (running) cost plus a terminal cost — subject to the dynamics and possibly input/state/terminal constraints. This article covers: the general problem statement and its common variants (finite vs infinite horizon, terminal constraints, minimum time, linear-quadratic); the two classical routes to solutions — Pontryagin's maximum (minimum) principle as necessary conditions (Hamiltonian, costate, two-point boundary value problem) and dynamic programming / the Hamilton–Jacobi–Bellman (HJB) equation as a sufficiency/verification condition; the costate as the gradient of the cost-to-go; bang-bang solutions of bounded-input minimum-time problems; why input bounds or input costs are needed for well-posedness; and the practical message that general nonlinear problems are solved numerically.

Neighbours (link, do not repeat):
- `lqr` — the linear-quadratic special case (Riccati equations, gain selection, finite vs infinite horizon). Here: only state that LQ problems lead to a Riccati equation and linear feedback; send details there.
- `model-predictive-control` — re-solving a finite-horizon problem online with constraints; mention only.
- `trajectory-optimization` — direct/indirect numerical transcription (shooting, collocation) for nonlinear problems; mention only. Part A of the example uses a trivial direct transcription only to check the PMP answer.
- `recursion-dynamic-programming`, `bellman-equations`, `value-iteration`, `policy-iteration`, `markov-decision-processes`, `reinforcement-learning` (written) — the discrete/stochastic counterparts; Tedrake calls RL the machine-learning name for optimal control [ur-dp]. Link, don't redo.
- `lagrange-multipliers` (written) — the costate plays the role of a Lagrange multiplier for the dynamics constraint.
- `differential-equations` (written) — ODEs, linearisation.
- `pid-control`, `robot-dynamics` (batch 016) — model-free feedback and the robot models optimal control is applied to.
- `kalman-filter`, `state-estimation` — the estimation dual; mention only.

## Kind and level

`concept`; level `advanced` (requires ODEs, multivariable calculus, Lagrange multipliers; topic-guides vocabulary is beginner/intermediate/advanced).

## Key claims

1. The optimal control problem minimises J = ∫₀ᵀ L(x,u) dt + V(x(T)) over input functions u(·), subject to ẋ = f(x,u), x ∈ ℝⁿ, u ∈ Ω ⊂ ℝᵐ; L is the integral (running) cost and V the final (terminal) cost. [obc §3.2 pp. 3-4–3-5]
2. Murray lists standard variants: infinite horizon (T = ∞, V = 0), linear-quadratic (linear dynamics, quadratic cost), terminal constraints ψ(x(T)) = 0, and time-optimal control (L = 1, free T, fixed terminal state). [obc §3.2 p. 3-5]
3. If an infinite-horizon problem has a finite-cost solution, the running cost L(x,u) must tend to zero as t → ∞. [obc §3.2 p. 3-5]
4. The time-optimal problem is usually well-posed only if the inputs are also bounded. [obc §3.2 p. 3-5]; Tedrake makes the same point for the double integrator: without input limits both the minimum-time and quadratic-state-cost formulations would use infinite input; an alternative is to add an input cost uᵀRu. [ur-dp "Optimal Control Formulations for the Double Integrator"]
5. The Hamiltonian is H = L + λᵀf, where the time-varying vector λ(t) is called the costate. [obc §3.2 p. 3-6]
6. Pontryagin's maximum principle (necessary conditions): if (x*, u*) is optimal, there exist λ*(t) and ν* such that ẋ = ∂H/∂λ, −λ̇ = ∂H/∂x, with x(0) given, ψ(x(T)) = 0, λ(T) = ∂V/∂x + νᵀ∂ψ/∂x at T, and u*(t) minimises H(x*(t), u, λ*(t)) over u ∈ Ω for all t. Murray attributes the conditions to Pontryagin et al. [PBGM62] (the 1962 book). [obc §3.2 Theorem 3.1, p. 3-6]
7. The conditions form a two-point boundary value problem: n initial conditions, q terminal constraints and n − q terminal conditions on λ, 2n boundary values in all. [obc §3.2 p. 3-6]
8. The principle allows nonlinear dynamics and a constrained input set Ω (e.g. bounded inputs); if Ω = ℝᵐ and H is differentiable, ∂H/∂u = 0 is necessary. [obc §3.2 p. 3-6]
9. It is still called the *maximum* principle even when minimising cost — Murray calls this an artifact of history. [obc §3.2 p. 3-6]
10. Murray's proof sketch (following Lewis and Syrmos) adjoins the dynamics to the cost with the multiplier λ(t), linearises around the optimum, and integrates by parts to remove ẋ; requiring zero first variation gives the conditions. [obc §3.2 pp. 3-7–3-8]
11. Scalar example ẋ = ax + bu, J = ½∫u² dt + ½c x(t_f)²: the costate is λ(t) = c x(t_f) e^{a(t_f − t)}, u* = −bλ, and x*(t_f) = 2a e^{a(t_f−t₀)} x(t₀) / (2a − b²c(1 − e^{2a(t_f−t₀)})); as c → ∞, x*(t_f) → 0. [obc Example 3.2, pp. 3-8–3-9]
12. For a linear system with |u| ≤ 1 and minimum-time cost, minimising H gives u = −sgn(λᵀB): the input is always on a limit ("bang-bang"); free final time adds the condition H = 0 at T. [obc Example 3.3, pp. 3-9–3-10]
13. For the double integrator q̈ = u, |u| ≤ 1, Tedrake derives (informally) the bang-bang policy — accelerate fully toward the goal, then brake fully along the parabola through the origin — and the minimum time-to-go J(x) = q̇ + 2√(½q̇² + q) in the u = −1 regime and 2√(½q̇² − q) − q̇ in the u = +1 regime; the time-to-go is continuous but not smooth even though the policy is discontinuous. [ur-dp "The minimum time problem for the double integrator"]
14. A quadratic state cost gives an exponential approach to the goal, whereas the minimum-time formulation reaches the goal in finite time. [ur-dp "Optimal Control Formulations…"]
15. Additive (running-cost) objectives often yield recursive solutions; minimum time can be written as additive with ℓ = 0 at the goal and 1 elsewhere. [ur-dp "Additive cost"]
16. The principle of optimality: the remainder of an optimal trajectory, started from any state on it, is itself optimal; this motivates computing the cost-to-go J(x,t) backwards from the final time. [obc §3.7 "Dynamic programming", pp. 3-16–3-17]
17. The HJB equation is −∂J*/∂t = H(x, u*, ∂J*/∂x), J(x,T) = V(x), a PDE for the cost-to-go, with u* minimising the Hamiltonian; the costate can be interpreted as λᵀ = ∂J*/∂x, the sensitivity of the cost-to-go. [obc §3.7 p. 3-18] (Murray states HJB as a necessary condition; Tedrake presents it as a sufficiency condition — see 18. Writer: present HJB primarily as the verification/sufficiency tool and mention that the two sources frame it differently only if needed.)
18. Tedrake's infinite-horizon HJB is 0 = min_u [ℓ(x,u) + (∂J*/∂x) f(x,u)]; his informal sufficiency theorem says that if a continuously differentiable, positive-definite J satisfies it for all x (with ℓ strictly positive definite and technical existence conditions), then J is the optimal cost-to-go and the minimiser is an optimal policy. [ur-dp "The Hamilton-Jacobi-Bellman Equation", "HJB Sufficiency Theorem"]
19. Verification is easy in the sense that it needs no integration — only a derivative condition on a candidate J. Example: ℓ = q² + q̇² + u² for the double integrator, J = √3 q² + 2qq̇ + √3 q̇², π(x) = −q − √3 q̇. [ur-dp "HJB for the Double Integrator"]
20. The minimum-time time-to-go satisfies HJB wherever its gradient exists but has cusps, so it does not meet the theorem's differentiability assumption; Tedrake notes cusps are common in optimal value functions. [ur-dp, same section]
21. For control-affine dynamics f = f₁(x) + f₂(x)u and running cost ℓ₁(x) + uᵀRu with R ≻ 0, the HJB minimiser has closed form u* = −½R⁻¹f₂ᵀ(∂J/∂x)ᵀ; with linear input constraints it is a quadratic program at each x. [ur-dp "Solving for the minimizing control"]
22. Solving HJB in continuous state is hard; for discrete decision problems the principle of optimality gives dynamic programming, stepping backwards from the final cost. [obc §3.7 p. 3-18]
23. For linear dynamics and quadratic cost, the maximum-principle conditions are solved by λ(t) = P(t)x(t), giving the Riccati ODE (solved backwards from P(T) = P₁) and linear feedback u = −Qu⁻¹BᵀP(t)x; this splits the two-point boundary value problem into a final-value problem then a forward simulation. [obc §3.5 pp. 3-11–3-13] (Details belong to `lqr`.)
24. Tedrake: optimal control is general (linear/nonlinear, deterministic/stochastic, continuous/discrete), states goals as a scalar objective plus constraints, and is amenable to numerical solution; he calls reinforcement learning "the machine learning name for optimal control". [ur-dp "Formulating control design as an optimization"]
25. Singular/abnormal extremals exist: Murray's nonholonomic-integrator example has a straight-line minimum-time trajectory satisfying the necessary conditions with one multiplier identically zero. [obc §3.7 "Singular extremals", pp. 3-19–3-20]
26. Kalman's 1960 paper "Contributions to the theory of optimal control" (Boletín de la Sociedad Matemática Mexicana 5:102–119) obtained the state feedback gain by minimising a quadratic loss. [fbs §7.6 p. 7-33 and bibliography] (Second-hand: Kalman's paper itself was not read — no readable copy found.)
27. Murray names Pontryagin et al. (1962) as one of the first and best optimal-control books and Athans–Falb and Bryson–Ho as standard 1960s–70s texts; Liberzon's open notes cover the chapter's topics in depth. [obc §3.8 p. 3-20] (Second-hand pointers; none of these books read.)
28. Murray's sketch of the maximum principle is local (first-variation) and gives necessary, not sufficient, conditions; the optimal solution always satisfies them, but satisfying them does not prove optimality. [obc §3.2 pp. 3-6–3-8; Example 3.3 p. 3-9 "necessary condition"]

## Equations

Problem:
$$\min_{u(\cdot)}\; J=\int_0^T L\bigl(x(t),u(t)\bigr)\,dt+V\bigl(x(T)\bigr)\quad\text{s.t.}\quad \dot x=f(x,u),\; x(0)=x_0,\; u(t)\in\Omega$$

Hamiltonian and maximum principle (unconstrained terminal state):
$$H(x,u,\lambda)=L(x,u)+\lambda^{\mathsf T}f(x,u)$$
$$\dot x=\frac{\partial H}{\partial \lambda}^{\mathsf T},\qquad \dot\lambda=-\frac{\partial H}{\partial x}^{\mathsf T},\qquad \lambda(T)=\frac{\partial V}{\partial x}^{\mathsf T}\bigl(x(T)\bigr),\qquad u^*(t)=\arg\min_{u\in\Omega}H\bigl(x^*(t),u,\lambda^*(t)\bigr)$$

HJB (finite horizon) and costate interpretation:
$$-\frac{\partial J^*}{\partial t}(x,t)=\min_{u\in\Omega}\Bigl[L(x,u)+\frac{\partial J^*}{\partial x}(x,t)\,f(x,u)\Bigr],\qquad J^*(x,T)=V(x),\qquad \lambda^{\mathsf T}=\frac{\partial J^*}{\partial x}$$

Infinite-horizon HJB:
$$0=\min_{u}\Bigl[\ell(x,u)+\frac{\partial J^*}{\partial x}f(x,u)\Bigr]$$

Scalar example (a, b, c > 0, t₀ = 0, t_f = T):
$$x^*(T)=\frac{2a\,e^{aT}x_0}{2a-b^2c\,(1-e^{2aT})},\qquad u^*(t)=-b\,c\,x^*(T)\,e^{a(T-t)}$$

Bang-bang law for bounded-input minimum time:
$$u^*(t)=-\operatorname{sgn}\bigl(\lambda(t)^{\mathsf T}B\bigr)$$

Double-integrator minimum time-to-go (|u| ≤ 1); s = q + ½ q̇|q̇| (switching function, writer's notation — not from source):
$$T^*(q,\dot q)=\begin{cases}\dot q+2\sqrt{\tfrac12\dot q^2+q}, & s>0\ (u=-1)\\[2pt] 2\sqrt{\tfrac12\dot q^2-q}-\dot q, & s<0\ (u=+1)\end{cases}$$

Symbols: x state, u input, λ costate, L/ℓ running cost, V terminal cost, Ω admissible inputs, J* optimal cost-to-go, T horizon.

## Worked example (`example.py`)

Original deterministic numerics (numpy only, synthetic, ~0.6 s). Three parts:

**A. Maximum principle vs direct transcription.** OBC Example 3.2 with a = b = 1, x₀ = 1, T = 1. The PMP closed form is compared with a direct transcription (piecewise-constant input, exact discretisation, N intervals; the discretised problem is solved exactly as least squares).
- c = 1: x(T) = 0.64805, u(0) = −1.7616, J = 0.88080
- c = 10: x(T) = 0.08251, u(0) = −2.2428, J = 1.12141
- c = 100: x(T) = 0.00848, J = 1.15291
- c = 10⁴: x(T) = 0.00009, J = 1.15648 (limit e²/(e²−1) = 1.1565, the minimum energy to reach 0 exactly)
- Direct N = 1000 matches x(T) and J to the printed digits; u(0) differs in the 3rd decimal (−1.7607 vs −1.7616) because the first piecewise-constant input averages the first interval.
- |J_direct − J_PMP| for c = 10: 9.06e-04 (N = 10), 9.06e-06 (N = 100), 9.06e-08 (N = 1000) — error falls as 1/N².

**B. Minimum-time double integrator**, |u| ≤ 1, start (1, 0). Analytic time-to-go 2.0000 s; simulated bang-bang feedback (semi-implicit Euler dt = 1e-4) reaches |x| < 1e-3 at t = 1.999 s with exactly 1 input sign change. Time-to-go from (0, 1): 2.4142 s; from (−2, 1): 2.1623 s. With bound |u| ≤ U the time from (1, 0) is 2/√U: 2.8284 s (U = 0.5), 2.0000 (U = 1), 1.4142 (U = 2) → 0 as U → ∞ (why bounds are needed).

**C. HJB verification**, ℓ = q² + q̇² + u², no bound. Candidate J = √3q² + 2qq̇ + √3q̇²: max |HJB residual| on a 9×9 grid over [−2,2]² = 7.11e-15; the scaled candidate 1.1·J gives 4.08 (fails). J(1,0) = √3 = 1.7321; simulated costs from (1,0) (Euler 1e-4, 30 s): policy u = −q − 1.732q̇ → 1.7322; u = −2q − 2q̇ → 2.2503; u = −0.5q − q̇ → 1.8751 (both worse, as optimality requires).

Prose may say: "PMP and direct transcription agree; the discretisation error shrinks 100× per 10× more intervals"; "bang-bang switched once"; "HJB residual at machine precision for the right J, order one for a wrong one".

## Exercises

1. **Understanding.** Why is the maximum principle called a necessary condition, and what does HJB add? *Answer:* Every optimal (x*, u*) must satisfy the PMP equations (claim 6, 28), but a trajectory satisfying them may be only a local extremum or a singular/abnormal extremal (claim 25). HJB, when a smooth solution exists, verifies optimality globally: a C¹ positive-definite J that satisfies HJB everywhere certifies the minimiser as optimal (claim 18). Example part C shows the check: residual 7e-15 for the true J, 4.08 for 1.1·J.
2. **Hand calculation.** For ẋ = x + u, J = ½∫₀¹u² dt + ½c x(1)², x(0) = 1, compute x*(1) for c = 10 and the limit cost as c → ∞. *Answer:* x*(1) = 2e/(2 − 10(1 − e²)) = 5.43656/(2 + 63.8906) = 5.43656/65.8906 = 0.08251 (matches the example). As c → ∞, c·x(1) → 2e/(e² − 1) and J → ½(c x(1))²(e² − 1)/2 = e²/(e² − 1) = 7.38906/6.38906 = 1.1565 (example: 1.15648 at c = 10⁴).
3. **Boundary/counterexample.** "Minimum-time control of q̈ = u always has a solution." *Answer:* Only with bounded input. With |u| ≤ U the time from (1,0) is 2/√U (2.83, 2.00, 1.41 s for U = 0.5, 1, 2); as U → ∞ it tends to 0 and no minimiser exists (claim 4). Also, the time-to-go has cusps on the switching curve, so it is not C¹ and the stated HJB sufficiency theorem cannot certify it (claim 20).
4. **Hand derivation (bang-bang switches).** Show that for the double integrator minimum-time problem the optimal input switches at most once. *Answer:* A = [[0,1],[0,0]], B = (0,1)ᵀ. λ̇ = −Aᵀλ gives λ̇₁ = 0, λ̇₂ = −λ₁, so λ₁ is constant and λ₂(t) = λ₂(0) − λ₁t is affine. u = −sgn(λᵀB) = −sgn(λ₂), and an affine function changes sign at most once. Example part B: one sign change. (Derived by the writer from OBC Example 3.3; not stated in the sources for this system.)
5. **Transfer/method choice.** A drone must fly to a waypoint with thrust limits and a no-fly zone; another task asks only to hold hover near an equilibrium. Which tools? *Answer:* Hover near an equilibrium with a good linear model and no active constraints: linearise and use LQR (`lqr`), the LQ special case with closed-form feedback (claim 23). Waypoint with constraints and nonlinear dynamics: PMP becomes a hard two-point boundary value problem and HJB is a PDE in many dimensions, so in practice solve numerically — direct trajectory optimisation (`trajectory-optimization`) and, for feedback, re-solve online (`model-predictive-control`). DP/value iteration on a grid only scales to low-dimensional states (`value-iteration`).

## Chinese terminology

Checked: zh corpus uses 动态规划, 贝尔曼, 价值函数/值函数, 正定/半正定, 拉格朗日乘子; robot-dynamics.mdx uses 最优控制. No prior zh use of 哈密顿, 协态, 黎卡提/里卡蒂, 庞特里亚金 — choose below and keep consistent with `lqr`.

| English | Chinese |
|---|---|
| optimal control | 最优控制 |
| cost function / cost functional | 代价函数 / 代价泛函 |
| running (integral) cost | 运行代价（积分代价） |
| terminal (final) cost | 终端代价 |
| finite / infinite horizon | 有限时域 / 无限时域 |
| terminal constraint | 终端约束 |
| time-optimal (minimum-time) control | 时间最优控制（最短时间控制） |
| admissible input set | 容许输入集 |
| Hamiltonian | 哈密顿函数 |
| costate | 协态（协态变量） |
| Pontryagin's maximum (minimum) principle | 庞特里亚金极大值（极小值）原理 |
| necessary / sufficient condition | 必要条件 / 充分条件 |
| two-point boundary value problem | 两点边值问题 |
| bang-bang control | 砰砰控制（bang-bang 控制） |
| switching curve | 切换曲线 |
| principle of optimality | 最优性原理 |
| cost-to-go / optimal cost-to-go | 剩余代价 / 最优剩余代价（cost-to-go） |
| Hamilton–Jacobi–Bellman equation | 哈密顿—雅可比—贝尔曼方程（HJB 方程） |
| dynamic programming | 动态规划 |
| verification (sufficiency) theorem | 验证（充分性）定理 |
| control-affine system | 控制仿射系统 |
| singular / abnormal extremal | 奇异极值曲线 / 反常极值曲线 |
| direct transcription | 直接转录法 |
| double integrator | 双积分器 |
| linear-quadratic (LQ) | 线性二次（LQ） |
| Riccati equation | 黎卡提方程 |
| state feedback | 状态反馈 |
| policy | 策略 |

## Pitfalls for the writer

- Do not say Pontryagin "proved" a sufficient condition; PMP is necessary. Do not claim HJB always has a smooth solution — the minimum-time example has cusps.
- Murray's HJB sentence calls it a necessary condition; Tedrake frames it as sufficiency. Don't present either as the whole truth; the article's verification use follows Tedrake.
- Sign conventions differ between sources (Murray writes the costate ODE with a minus sign; maximum vs minimum principle naming). Use the equations in this sheet consistently.
- History: only "Pontryagin et al., 1962 book" (as cited by Murray), "Kalman 1960 quadratic-loss state feedback" (as cited by FBS), Bellman's *Dynamic Programming* 1957 appears only in FBS's bibliography — avoid giving Bellman dates or priority claims beyond "the principle of optimality/dynamic programming". Do not invent the Soviet/US space-race narrative.
- The switching function s and the "at most one switch" derivation are the writer/research agent's own; label them derived.
- Part A's direct transcription is a toy (the discretised problem is exactly least squares); do not present it as how trajectory optimisation works in general.
- Example costs (1.7322 etc.) include Euler error; the exact optimum is √3 = 1.7321.
- Do not import Tedrake's quote about RL beyond the ≤15-word limit; paraphrase.
