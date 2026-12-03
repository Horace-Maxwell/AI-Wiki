# lqr — fact sheet (research subagent, batch 016)

Fact cutoff 2026-09-04. Sources accessed 2026-12-03 (PDFs read via `pdftotext`; Tedrake's HTML chapter read as text; the live page was byte-compared with the 2026-05-14 Wayback snapshot and differed only in script tags, so the snapshot is the cited fixed version).

Source tags:
- `[fbs]` = astrom-murray-feedback-systems-2e-scoped-016 (existing ID) — Åström & Murray, *Feedback Systems* 2e, electronic v3.1.5 (2020-07-24). Chapter-page numbers (7-28 etc.).
- `[ur-lqr]` = tedrake-underactuated-lqr-2024-scoped-016 — R. Tedrake, *Underactuated Robotics*, Ch. 8 "Linear Quadratic Regulators" (© 2024 working notes), Wayback snapshot 2026-05-14. Locators = section headings.
- `[obc]` = murray-obc-optimal-control-2023-scoped-016 — R. M. Murray, *Optimization-Based Control* Ch. 3, v2.3d (14 Jan 2023). Chapter pages 3-x.

## Scope

The **linear quadratic regulator (LQR)** is the optimal state-feedback law for linear dynamics with a quadratic cost on state and input. This article covers: the continuous- and discrete-time problem statements; the solution u = −Kx with K from the Riccati equation (differential/difference for finite horizon, algebraic for infinite horizon); the HJB/dynamic-programming derivation with a quadratic cost-to-go xᵀSx; existence/uniqueness conditions (R ≻ 0, stabilizability/reachability, detectability/observability of the state cost); choosing Q and R (diagonal weights, Bryson's rule, the input-weight trade-off); finite-horizon gains converging to the infinite-horizon gain; using LQR to stabilise a nonlinear system near an equilibrium or along a trajectory (time-varying LQR); robustness margins of LQR; links to LQG and MPC; and the limits (no constraints, local validity, needs full state and a model).

Neighbours (link, do not repeat):
- `optimal-control` (batch 016) — general problem, maximum principle, HJB; LQR is its LQ special case. Prerequisite.
- `positive-definite`, `eigenvalues` (written) — S ≻ 0, Q ⪰ 0, closed-loop eigenvalues of A − BK. Prerequisites.
- `recursion-dynamic-programming`, `bellman-equations`, `value-iteration` (written) — the discrete Riccati recursion is value iteration with a quadratic value function [ur-lqr "LQR via Fitted Value Iteration"]; link.
- `pid-control` (batch 016) — model-free alternative; an LQR on an integrator-augmented state gives PI-like action [obc §3.7 "Integral action"]; mention.
- `kalman-filter`, `state-estimation` — dual Riccati equation and LQG; mention only.
- `model-predictive-control` — LQR with input/state constraints is solved online as MPC [ur-lqr "LQR with input and state constraints"]; mention only (other agent).
- `trajectory-optimization` — nominal trajectories that time-varying LQR stabilises; mention only (other agent).
- `robot-dynamics`, `robotics-overview` — the models linearised here (cart-pole, etc.).

## Kind and level

`concept` (with a substantial engineering component); level `advanced`.

## Key claims

1. LQR chooses state-feedback gains by optimising a cost instead of placing eigenvalues; this helps balance performance against the size of inputs. [fbs §7.5 p. 7-28]
2. Continuous-time problem: ẋ = Ax + Bu, minimise J = ∫₀^{t_f} (xᵀQₓx + uᵀQᵤu) dt + x(t_f)ᵀQ_f x(t_f) with Qₓ ⪰ 0, Qᵤ ≻ 0, Q_f ⪰ 0 symmetric. [fbs §7.5 eq. (7.29), p. 7-28] (Tedrake writes Q, R; use Q, R in the article.)
3. The solution is linear feedback u = −Kx with K = R⁻¹BᵀS, where S solves the Riccati differential equation −Ṡ = AᵀS + SA − SBR⁻¹BᵀS + Q, S(t_f) = Q_f, integrated backwards in time; the optimal cost is x(0)ᵀS(0)x(0). [fbs §7.5 eqs. (7.30)–(7.32), p. 7-28]
4. A, B, Q, R and K may be time-varying; the finite-horizon derivation holds unchanged for ẋ = A(t)x + B(t)u (time-varying LQR). [fbs §7.5 p. 7-28; ur-lqr "Time-varying LQR"]
5. With an infinite horizon and constant matrices, S is constant and satisfies the algebraic Riccati equation (ARE) AᵀS + SA − SBR⁻¹BᵀS + Q = 0; if the system is reachable there is a unique positive-definite solution making the closed loop stable, and K is constant. [fbs §7.5 eq. (7.33), pp. 7-28–7-29]
6. Tedrake: the ARE is quadratic in S and has a single positive-definite solution if and only if the system is stabilizable; good numerical methods exist even in high dimension. [ur-lqr "Basic Derivation"]
7. HJB derivation: guessing J*(x) = xᵀSx and minimising the convex quadratic (R ≻ 0) inside the HJB gives u* = −R⁻¹BᵀSx; substituting back and symmetrising gives the ARE. [ur-lqr "Basic Derivation"] OBC derives the same via the maximum principle with λ = P x. [obc §3.5 pp. 3-11–3-13]
8. Interpretation: −Sx is the steepest-descent direction of the cost-to-go; −BᵀSx is its projection onto the directions the inputs can achieve; R⁻¹ re-weights by input costs; S itself encodes long-term dynamics and cost. [ur-lqr "Basic Derivation"]
9. Double integrator with Q = I, R = 1: K = [1, √3], S = [[√3, 1], [1, √3]]. [ur-lqr "LQR for the Double Integrator"; same cost-to-go in ur-dp, not needed]
10. Double integrator with Qₓ = diag(q², 0), Qᵤ = 1: K = [q, √(2q)], closed-loop natural frequency √q and damping ratio 1/√2 ≈ 0.707 for every q. [obc Example 3.4, pp. 3-14–3-15]
11. Existence needs R ≻ 0 (its inverse appears) and, when Q is only semidefinite with Q = HᵀH, (A, H) detectable (implied by observability): otherwise some nonzero initial states produce zero cost. [obc §3.5 p. 3-13; Theorem 3.2 p. 3-14] FBS assumes Q ≻ 0 to guarantee ARE solutions and mentions "observability" conditions on Q. [fbs §7.5 p. 7-29]
12. If Q ≻ 0 and the cost is finite, the state must converge to zero, so the optimal infinite-horizon law is stabilising. [obc §3.5 p. 3-13]
13. Choosing weights: diagonal Q and R, with each element saying how much that squared state or input should contribute; larger weight on states that should stay small, larger input weight to penalise an actuator. [fbs §7.5 p. 7-29; obc §3.6 p. 3-15]
14. Bryson and Ho's method (as reported by Murray): set qᵢ and ρⱼ to the inverse square of the maximum acceptable value of xᵢ or uⱼ, then adjust by trial and error for response time, damping and effort. [obc §3.6 p. 3-15] (Second-hand; Bryson–Ho not read.)
15. With Q = HᵀH, R = ρI, ρ trades ‖z‖² for ρ‖u‖²; FBS's vectored-thrust example shows ρ = 1, 10², 10⁴ and a larger input weight gives a more sluggish response. [obc §3.6 p. 3-15; fbs Example 7.9, Fig. 7.13, p. 7-30]
16. Discrete time: x[n+1] = Ax[n] + Bu[n], stage cost xᵀQx + uᵀRu; with J(x, n) = xᵀS[n]x the gain is K = (R + BᵀSB)⁻¹BᵀSA and the Riccati difference equation S[n−1] = Q + AᵀS[n]A − AᵀS[n]B(R + BᵀS[n]B)⁻¹BᵀS[n]A; the infinite-horizon solution is its positive-definite fixed point (DARE). [ur-lqr "Discrete-time Riccati Equations"] (Tedrake writes S[n] in the gain at step n; with his recursion the gain applied at step n uses the cost-to-go of step n+1 — the example code uses that convention. Writer: index carefully.)
17. FBS's discrete-time example (web server) computes an LQR gain with MATLAB's dlqr, showing LQR is not limited to mechanical systems. [fbs Example 7.10, pp. 7-30–7-32]
18. The finite-horizon Riccati solution converges to the infinite-horizon solution as the horizon grows, for stabilizable systems (the Riccati ODE is stable backwards in time). [ur-lqr "Finite-horizon LQR"]
19. Numerically integrating the Riccati ODE can lose symmetry or positive definiteness on weakly stabilizable systems; a square-root (factored) form S = PPᵀ avoids this. [ur-lqr "Finite-horizon LQR"]
20. LQR stabilises a nonlinear system locally: linearise ẋ = f(x,u) at an equilibrium (x₀, u₀), design K, apply u = u₀ − K(x − x₀). [ur-lqr "Local stabilization of nonlinear systems"] Tedrake says the same derivation stabilises acrobots, cart-poles and quadrotors. [ur-lqr "LQR for Acrobots, Cart-Poles, and Quadrotors"]
21. Time-varying LQR around a nominal trajectory (x₀(t), u₀(t)) gives u = u₀(t) − K(t)(x − x₀(t)); to talk about stability the trajectory can end at a fixed point, initialising the Riccati ODE with the infinite-horizon S. [ur-lqr "Local trajectory stabilization for nonlinear systems"; fbs §8.5 pp. 8-27–8-28]
22. A tracking variant with a quadratic-plus-linear cost-to-go adds backward equations for a linear term; the quadratic part S is the same as for regulation. [ur-lqr "Linear Quadratic Optimal Tracking"]
23. Discounted discrete LQR (popular in RL) uses γ in the Riccati equation and can be solved as a standard DARE with √γ·A and R/γ. [ur-lqr "Discrete-time vs Continuous-time LQR"]
24. The Riccati equation has non-positive-definite solutions too; they give unstable controllers but zero Bellman residual; only the positive-definite one is a stable fixed point of (fitted) value iteration. [ur-lqr "LQR via Fitted Value Iteration"]
25. With input or state inequality constraints there is generally no closed-form policy; one solves for an optimal input sequence from the current state over a finite horizon (a convex problem) at every step — model-predictive control. [ur-lqr "LQR with input and state constraints"]
26. Finite-horizon discrete LQR can also be obtained by (re-parameterised) least squares; solving the Riccati equation is still the preferred method for the basic problem. [ur-lqr "Finite-horizon LQR via least squares"; "LQR as a convex optimization"]
27. For single-input systems Kalman's inequality implies |1 + L(iω)| ≥ 1 for the LQR loop transfer function L(s) = K(sI − A)⁻¹B, hence phase margin greater than 60°. [fbs Exercise 10.9, pp. 10-29–10-30] (Stated as an exercise to prove; assumes exact state feedback. Do not extend to observer-based/LQG loops.)
28. LQG: for a linear Gaussian system with output measurements, the optimal controller applies the LQR gain to the Kalman-filter estimate — the separation principle. [fbs §8.5 "Linear Quadratic Gaussian Control", p. 8-22]
29. History: FBS says Kalman's 1960 paper "Contributions to the theory of optimal control" obtained the state feedback gain by minimising a quadratic loss. [fbs §7.6 p. 7-33] (Second-hand; original not read.)
30. Tedrake calls LQR likely the most important and influential result in optimal control theory to date (author's opinion; attribute it). [ur-lqr chapter introduction]
31. Integral action can be added to state feedback (including LQR) by augmenting the state with the integral of output error, giving u = u_d − K_p(x − x_d) − K_i z. [obc §3.7 "Integral action", pp. 3-18–3-19]

## Equations

Continuous-time cost and law (use Q, R):
$$J=\int_0^{t_f}\bigl(x^{\mathsf T}Qx+u^{\mathsf T}Ru\bigr)\,dt+x(t_f)^{\mathsf T}Q_fx(t_f),\qquad Q\succeq0,\;R\succ0,\;Q_f\succeq0$$
$$u=-K(t)x,\qquad K(t)=R^{-1}B^{\mathsf T}S(t),\qquad -\dot S=A^{\mathsf T}S+SA-SBR^{-1}B^{\mathsf T}S+Q,\quad S(t_f)=Q_f$$

Algebraic Riccati equation and optimal cost:
$$A^{\mathsf T}S+SA-SBR^{-1}B^{\mathsf T}S+Q=0,\qquad J^*(x_0)=x_0^{\mathsf T}Sx_0$$

Discrete time (gain at step n uses S_{n+1}):
$$K_n=\bigl(R+B^{\mathsf T}S_{n+1}B\bigr)^{-1}B^{\mathsf T}S_{n+1}A,\qquad S_n=Q+A^{\mathsf T}S_{n+1}A-A^{\mathsf T}S_{n+1}BK_n,\qquad S_N=Q_f$$

Local stabilisation of a nonlinear system:
$$u=u_0-K(x-x_0),\qquad A=\frac{\partial f}{\partial x}\Big|_{(x_0,u_0)},\quad B=\frac{\partial f}{\partial u}\Big|_{(x_0,u_0)}$$

SISO return-difference inequality:
$$\bigl|1+L(i\omega)\bigr|\ge1,\qquad L(s)=K(sI-A)^{-1}B$$

Symbols: x ∈ ℝⁿ state, u ∈ ℝᵐ input, Q state weight, R input weight, Q_f terminal weight, S cost-to-go matrix, K gain, N horizon steps.

## Worked example (`example.py`)

Original synthetic numpy code, no SciPy (~1.4 s). The CARE is solved via the stable invariant subspace of the Hamiltonian matrix [[A, −BR⁻¹Bᵀ], [−Q, −Aᵀ]] (a standard method, not from the sources read); the DARE by iterating the Riccati recursion 500 steps.

**A. Double integrator, Q = I, R = 1:** K = [1, 1.7321] (= [1, √3]), S = [[1.7321, 1], [1, 1.7321]], ARE residual 1.3e-15, closed-loop eigenvalues −0.866 ± 0.5j. OBC weights Qₓ = diag(q², 0): q = 1 → K = [1, 1.4142], ωₙ = 1, ζ = 0.7071; q = 4 (diag(16,0)) → K = [4, 2.8284], ωₙ = 2, ζ = 0.7071.

**B. Input weight sweep (Q = I), x₀ = (1, 0), forward Euler 1e-3, 20 s:**
| R | K | closed-loop eig | peak |u| | |q| < 0.02 after | state cost | input cost | total (x₀ᵀSx₀) |
|---|---|---|---|---|---|---|---|
| 0.01 | [10, 10.9545] | −1.005, −9.949 | 10.000 | 4.00 s | 1.051 | 0.046 | 1.096 (1.095) |
| 1 | [1, 1.7321] | −0.866 ± 0.5j | 1.000 | 4.34 s | 1.444 | 0.289 | 1.733 (1.732) |
| 100 | [0.1, 0.4583] | −0.229 ± 0.218j | 0.100 | 18.67 s | 3.492 | 1.091 | 4.583 (4.583) |
min over ω ∈ [10⁻³, 10³] of |1 + L(iω)| = 1.0000 in all three (inequality holds; approached at high frequency).
Message: cheaper input → larger gains and peak input, faster; but going from R = 1 to 0.01 barely speeds settling (4.34 → 4.00 s) because one eigenvalue stays near −1 (Q penalises q only with weight 1); R = 100 is much slower (18.67 s). Simulated total cost matches x₀ᵀSx₀ to Euler error.

**C. Discrete time, exact zero-order hold h = 0.1, Q = I, R = 1, S_N = 0 (no terminal cost):** K_∞ = [0.9171, 1.6356], DARE residual 0.0e+00, spectral radius of A − BK_∞ = 0.9171 (numerical coincidence with K_∞[0]: |z|² = det = 1 − hk₂ + h²k₁/2 = 0.8410). First-step gain vs horizon N: N = 1 → [0, 0] (last input has no future cost, so it is zero); N = 2 → [0.005, 0.0995]; 5 → [0.0752, 0.3945]; 10 → [0.3159, 0.8547]; 20 → [0.7471, 1.4324] (max error 0.203); 50 → [0.916, 1.6343] (1.26e-3); 100 → error 2.19e-7. For N = 20 from (1, 0): batch least squares over the whole input sequence gives J = 15.717001 = the cost of the Riccati time-varying policy = x₀ᵀS₀x₀; max input difference 2.8e-16.

**D. Cart-pole linearised about upright** (mc = 1 kg, mp = 0.1 kg, l = 0.5 m, g = 9.81; point-mass pole, frictionless; state (x, φ, ẋ, φ̇), φ = angle from upright; linearisation derived by the research agent: ẍ = (f + m_p g φ)/m_c, φ̈ = ((m_c + m_p)gφ + f)/(m_c l)). Open-loop eigenvalues −4.6456, 0, 0, +4.6456 (unstable). Q = diag(1, 10, 1, 1), R = 1 → K = [−1, 30.615, −2.2453, 6.7231]; closed-loop real parts −5.5636, −4.0555, −0.7909, −0.7909. Nonlinear RK4 simulation (dt = 5e-3, 10 s; success = |φ| < 1e-3 rad and |x| < 0.01 m at the end, failure if |φ| > π/2): with unlimited force, initial angles 0.1…1.1 rad recovered (1.2 fails); with |f| ≤ 10 N, only 0.1…0.7 rad (0.8 fails). Same results with dt = 1e-3. Message: LQR is a local design; actuator limits shrink the region where it works.

## Exercises

1. **Understanding.** Why does LQR give a linear feedback law, and what does S mean? *Answer:* With linear dynamics and quadratic cost the cost-to-go is quadratic, J* = xᵀSx; minimising the HJB's convex quadratic in u gives u = −R⁻¹BᵀSx, linear in x (claim 7). S is the cost-to-go matrix: x₀ᵀSx₀ is the minimum cost from x₀ (example B: 1.732 for R = 1, matched by simulation 1.733).
2. **Hand calculation.** Double integrator, Q = diag(q², 0), R = 1. Write S = [[a, b], [b, c]] and solve the ARE; find K, ωₙ, ζ for q = 4. *Answer:* ARE entries: q² − b² = 0, a − bc = 0, 2b − c² = 0 → b = q, c = √(2q), a = q√(2q). K = BᵀS = [b, c] = [q, √(2q)] = [4, 2.8284]. Closed-loop polynomial s² + √(2q)s + q → ωₙ = √q = 2, ζ = √(2q)/(2√q) = 1/√2 = 0.7071 (example A).
3. **Boundary/counterexample.** Give two cases where "solve the ARE, apply u = −Kx" fails. *Answer:* (i) Not stabilizable: an unstable mode the input cannot affect — e.g. ẋ₁ = x₁, ẋ₂ = u — has no stabilising positive-definite solution (claims 5–6); Tedrake's Segway case fails in full coordinates for this reason. (ii) Q semidefinite with an undetectable unstable mode: ẋ₁ = x₁ + u, ẋ₂ = −x₂ + u with Q = diag(0, 1). Starting from x₂ = 0, u ≡ 0 gives zero cost, so it is "optimal", yet x₁ grows like eᵗ — the cost never sees x₁ (claim 11). (Constructed by the research agent.) Also (iii) on the real nonlinear plant the guarantee is only local: in example D the 10 N force limit loses the pole from 0.8 rad, though the linear design is the same (claims 20, 25).
4. **Evidence judgment.** A colleague cuts R from 1 to 0.01 "to make the response 100× faster". Evaluate with example B. *Answer:* Gains and peak input grow 10× (peak |u| 1 → 10), but the |q| < 0.02 time only moves 4.34 → 4.00 s because the slow eigenvalue stays near −1, set by the state weight. Speed is limited by Q as well as R; and in reality the 10× input would hit actuator limits. One toy plant; check on the real system.
5. **Transfer/method choice.** A finite-horizon task (N = 20 steps) vs continuous hovering: which gain? Example C shows the first-step finite-horizon gain at N = 20 is still 20% off K_∞ ([0.7471, 1.4324] vs [0.9171, 1.6356]) and gains near the end of the horizon drop to 0 when S_N = 0. For hovering indefinitely use the constant K_∞ from the DARE; for a task that ends, use the time-varying K_n (or set S_N = S_∞ to avoid end effects, as Tedrake does for trajectories ending at a fixed point, claim 21). If inputs must respect hard limits, use `model-predictive-control`.

## Chinese terminology

Consistent with `optimal-control` sheet; zh corpus has 正定/半正定, 特征值, 动态规划, 价值函数; no prior 黎卡提/LQR usage.

| English | Chinese |
|---|---|
| linear quadratic regulator (LQR) | 线性二次调节器（LQR） |
| state feedback | 状态反馈 |
| feedback gain (matrix) | 反馈增益（矩阵） |
| state weight / input weight matrix | 状态权重矩阵 / 输入权重矩阵 |
| terminal weight | 终端权重 |
| Riccati differential equation | 黎卡提微分方程 |
| algebraic Riccati equation (ARE) | 代数黎卡提方程 |
| discrete-time algebraic Riccati equation (DARE) | 离散时间代数黎卡提方程 |
| Riccati difference equation / recursion | 黎卡提差分方程 / 递推 |
| cost-to-go | 剩余代价（cost-to-go） |
| finite / infinite horizon | 有限时域 / 无限时域 |
| time-varying LQR | 时变 LQR |
| reachable (controllable) / stabilizable | 可达（能控）/ 可镇定 |
| observable / detectable | 能观 / 可检测 |
| closed-loop eigenvalues | 闭环特征值 |
| spectral radius | 谱半径 |
| zero-order hold | 零阶保持 |
| linearisation, equilibrium | 线性化、平衡点 |
| cart-pole | 小车倒立摆 |
| double integrator | 双积分器 |
| natural frequency / damping ratio | 自然频率 / 阻尼比 |
| return difference / phase margin | 回差 / 相位裕度 |
| loop transfer function | 回路传递函数 |
| separation principle | 分离原理 |
| linear quadratic Gaussian (LQG) | 线性二次高斯（LQG） |
| Hamiltonian matrix | 哈密顿矩阵 |
| region of attraction | 吸引域 |
| actuator saturation | 执行器饱和 |

## Pitfalls for the writer

- Weight notation: FBS uses Qₓ, Qᵤ, Q_f; OBC uses Qₓ, Qᵤ, P₁ and a ½ factor; Tedrake uses Q, R, Q_f. Use Q, R, Q_f consistently and do not mix in the ½.
- FBS's LQG paragraph prints K = SBQᵤ⁻¹ (typo vs K = Qᵤ⁻¹BᵀS); use K = R⁻¹BᵀS.
- Tedrake's discrete gain formula writes S[n]; index the gain with the next step's S (as in the equation above).
- Existence conditions: FBS says reachable ⇒ unique PD stabilising solution; Tedrake says PD solution iff stabilizable; OBC adds detectability for semidefinite Q. Don't collapse into one overstated sentence; say "stabilizable (A,B) and detectable (A, Q^{1/2})" as the usual conditions, citing OBC/Tedrake.
- The 60° phase margin is from an FBS exercise, SISO, exact full-state feedback; it says nothing about LQG robustness. Don't claim gain margins not in the sources.
- "Most important result in optimal control" is Tedrake's opinion; attribute.
- The Hamiltonian-eigenvector CARE solver and the cart-pole linearisation are the agent's own; not from the sources. Example D's region-of-attraction numbers are for this toy model, grid step 0.1 rad, only zero initial velocity.
- Spectral radius 0.9171 equalling K_∞[0] is a coincidence, not a rule.
- Do not cite Kalman 1960 as read; it's via FBS.
