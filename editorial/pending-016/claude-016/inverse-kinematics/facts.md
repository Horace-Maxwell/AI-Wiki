# inverse-kinematics — fact sheet (research subagent, batch 016)

Catalogue: `inverse-kinematics|逆运动学|Inverse kinematics` (robotics block, after `robot-kinematics`, before `robot-dynamics`).

## Scope

The question this article answers: **given where we want the end effector to be, how do we find joint values that put it there, and what goes wrong when the answer is not unique, does not exist, or sits near a singularity?**

Covered here:
- Problem statement (find θ with T(θ) = X), why it differs from forward kinematics: zero, one, several or infinitely many solutions; workspace boundary; kinematic redundancy.
- Analytic (closed-form) IK: the planar 2R arm in full (law of cosines + atan2, elbow-up/elbow-down), and a qualitative sketch of the PUMA-type 6R decoupling (wrist center → inverse position, then wrist Euler angles), with the "up to 16 solutions for a general 6R" fact.
- Numerical IK: Newton–Raphson with the Jacobian; pseudoinverse (minimum-norm / least-squares); the SE(3) version with the body twist from a matrix logarithm (state, don't derive); basins of attraction and the initial guess.
- Singularities as rank loss of the Jacobian and why the pseudoinverse blows up near them; Jacobian transpose; damped least squares (DLS, Levenberg–Marquardt) and its SVD interpretation; error clamping; unreachable targets.
- Redundancy: null-space projection for secondary goals; inverse velocity kinematics θ̇ = J†V and the mass-weighted pseudoinverse (brief).

Belongs to neighbours (link, do not repeat):
- `rigid-transformations` (batch 016, another agent): SO(3)/SE(3), homogeneous transforms, exponential coordinates, matrix logarithm. Only *use* "T ∈ SE(3)" and "matrix log" by name.
- `robot-kinematics` (batch 016, another agent): forward kinematics (product of exponentials / DH), how the manipulator Jacobian is derived, space vs body Jacobian. Here we only *use* the 2R forward kinematics and Jacobian formulas (stated once, no derivation).
- `jacobian` (written): what a Jacobian is. `pseudoinverse` (written): Moore–Penrose definition, four conditions, SVD construction — do not re-derive; only use the two properties (minimum-norm, least-squares). `svd` (written), `conditioning` (written): condition number.
- `newton-method` (written): Newton's method in general; here only its root-finding use for IK. `ridge-regression` (written): the same λ² penalty in a regression setting — point to it as the analogue of DLS, don't repeat.
- `robot-dynamics` (batch 016, this agent): mass matrix; only mentioned as the weight in the mass-weighted pseudoinverse.
- `trajectory-optimization`, `manipulation`, `visual-servoing` (not yet written): joint limits, collision avoidance, task-priority control — mention only as "beyond scope".

## Kind and level

- kind: `concept`
- level: `intermediate` (same as `jacobian`, `pseudoinverse`, `newton-method`)

## Key claims

Source IDs: `modern-robotics-preprint-2017-scoped-016` (Lynch & Park, *Modern Robotics*, May 3, 2017 preprint PDF; page numbers are the book's printed page numbers shown in the PDF), `buss-ik-dls-2009-scoped-016` (Buss, "Introduction to Inverse Kinematics with Jacobian Transpose, Pseudoinverse and Damped Least Squares methods", document dated October 7, 2009; page numbers are the printed page numbers 1–19).

1. The inverse kinematics problem for an n-joint open chain with forward kinematics T(θ) is: given a desired end-effector configuration X ∈ SE(3), find θ with T(θ) = X. [modern-robotics-preprint-2017-scoped-016 Ch. 6 intro, p. 219]
2. For a planar 2R arm with L1 > L2, the reachable set (workspace) of tip positions is an annulus with inner radius L1 − L2 and outer radius L1 + L2; a target has zero, one or two solutions depending on whether it lies outside, on the boundary of, or inside the annulus. [modern-robotics p. 219]
3. The two interior solutions differ in the sign of the elbow angle and are called "lefty"/"righty" or "elbow-up"/"elbow-down". [modern-robotics p. 219; Fig. 6.1]
4. atan2(y, x) returns angles in (−π, π] (four-quadrant arctangent), unlike tan⁻¹(y/x), which only covers (−π/2, π/2). [modern-robotics p. 219]
5. Closed-form 2R solution: β = cos⁻¹((L1² + L2² − x² − y²)/(2L1L2)) with β ∈ [0, π], α = cos⁻¹((x² + y² + L1² − L2²)/(2L1√(x² + y²))), γ = atan2(y, x); righty θ1 = γ − α, θ2 = π − β; lefty θ1 = γ + α, θ2 = β − π. [modern-robotics pp. 220–221]
6. Unlike forward kinematics, where joint values give a unique end-effector pose, inverse kinematics may have several solutions; a planar 3-link chain has infinitely many solutions for interior points, i.e. it is kinematically redundant. [modern-robotics p. 221]
7. For a spatial open chain with a target inside the workspace, n = 6 typically gives a finite number of solutions while n > 6 gives infinitely many; outside the workspace there are none. [modern-robotics §6.5 p. 235; also p. 221]
8. The most general 6R open chain has up to 16 inverse kinematics solutions (Lee and Liang, 1988; Raghavan and Roth, 1990). [modern-robotics §6.7 p. 236; bibliography refs 87, 143]
9. For PUMA-type 6R arms (orthogonal intersecting wrist axes), IK decouples into an inverse-position problem for the wrist center (θ1, θ2, θ3; reduces to a planar two-link problem) and an inverse-orientation problem (θ4, θ5, θ6), which are ZYX Euler angles of a known rotation. [modern-robotics §6.1.1 pp. 221–225]
10. A PUMA-type arm with a shoulder offset generally has four inverse-position solutions (lefty/righty × elbow-up/elbow-down); for the zero-offset arm, when the wrist center lies on the base z-axis (px = py = 0) there are infinitely many θ1 (a singular configuration). [modern-robotics pp. 223–224, Figs. 6.4–6.5]
11. Numerical IK is used when no analytic solution exists, and also to refine analytic solutions for real arms whose axes do not exactly intersect or are not exactly orthogonal, using the analytic answer as initial guess. [modern-robotics §6.2 p. 226]
12. Newton–Raphson IK linearizes x_d = f(θ) around θ⁰ to J(θ⁰)Δθ = x_d − f(θ⁰) and, for square invertible J, sets Δθ = J⁻¹(x_d − f(θ⁰)), repeating until the error is small. [modern-robotics §6.2.2 pp. 227–228, Eqs. 6.3–6.5]
13. With multiple solutions, the iteration tends to converge to the one "closest" to the initial guess (each has a basin of attraction); if the guess is in no basin, it may not converge. [modern-robotics p. 229, Fig. 6.7 caption p. 228]
14. Replacing J⁻¹ by the Moore–Penrose pseudoinverse J† gives Δθ = J†e: if Jy = z is solvable, y* = J†z is the exact solution of minimum two-norm (infinitely many exact solutions when J is "fat", n > m); otherwise y* minimizes ‖Jy − z‖ (tall J or a singularity). For full rank, J† = Jᵀ(JJᵀ)⁻¹ (fat, right inverse) or (JᵀJ)⁻¹Jᵀ (tall, left inverse). [modern-robotics p. 229, Eq. 6.6 p. 230]
15. For a target pose T_sd ∈ SE(3), the error vector is replaced by the body twist V_b with [V_b] = log(T_sb⁻¹(θⁱ)T_sd), and the update is θⁱ⁺¹ = θⁱ + J_b†(θⁱ)V_b, stopping when ‖ω_b‖ ≤ ε_ω and ‖v_b‖ ≤ ε_v. [modern-robotics pp. 230–231]
16. In Example 6.1 (2R, links 1 m, goal θ_d = (30°, 90°), tip (0.366, 1.366) m, with orientation), starting from (0°, 30°) with tolerances 0.001 rad and 10⁻⁴ m, the body-twist Newton–Raphson method converges in three iterations: (34.23°, 79.18°), (29.98°, 90.22°), (30.00°, 90.00°). [modern-robotics Example 6.1, pp. 231–232, Fig. 6.8]
17. In practice the initial guess is kept close by starting from a known home configuration, changing the target slowly relative to the IK rate, and using the previous timestep's solution as the next initial guess. [modern-robotics p. 231]
18. A kinematic singularity is a posture where the Jacobian loses maximal rank, so the end effector cannot move instantaneously in some direction; for the 2R arm this happens at θ2 = 0° or 180°, and the manipulability ellipse collapses to a line segment. [modern-robotics Ch. 5 intro pp. 172–174; §5.3 p. 191]
19. Whether a posture is singular does not depend on using the space or body Jacobian, nor on the choice of fixed frame or end-effector frame. [modern-robotics §5.3 pp. 192–193]
20. IK may have no solution or no unique best solution, and even in well-behaved cases there may be no closed form, which motivates iterative Jacobian-based methods. [buss-ik-dls-2009-scoped-016 §2 pp. 3–4]
21. For a rotational joint j with position p_j and unit axis v_j, the Jacobian entry for end effector i is ∂s_i/∂θ_j = v_j × (s_i − p_j); for a translational joint along v_j it is v_j; zero if the joint does not affect that end effector. [buss §2 p. 5]
22. Jacobian transpose method: Δθ = αJᵀe; since ⟨JJᵀe, e⟩ = ‖Jᵀe‖² ≥ 0, a small enough α reduces the error; a reasonable α is ⟨e, JJᵀe⟩/⟨JJᵀe, JJᵀe⟩. Buss credits its use for IK to Balestrino et al. (1984) and Wolovich and Elliot (1984). [buss §3 p. 7; refs 5, 46]
23. Near (but not exactly at) a singularity the pseudoinverse method produces very large joint changes for small target motions; exactly at a singularity it does not try to move in the impossible direction; because of roundoff, true singularities are rarely hit and must be detected by near-zero tests. [buss §4 p. 8]
24. Null-space method: Δθ = J†e + (I − J†J)φ still minimizes ‖JΔθ − e‖ for any φ, because I − J†J projects onto the null space of J; Liégeois (1977) used it to avoid joint limits; φ can pursue secondary goals (rest posture, manipulability, obstacle avoidance). [buss §4 pp. 8–9; ref 28]
25. Damped least squares chooses Δθ minimizing ‖JΔθ − e‖² + λ²‖Δθ‖², giving Δθ = (JᵀJ + λ²I)⁻¹Jᵀe = Jᵀ(JJᵀ + λ²I)⁻¹e (the second form inverts only an m × m matrix); it is also called the Levenberg–Marquardt method, first used for IK by Wampler (1986) and by Nakamura and Hanafusa (1986). [buss §5 pp. 9–10; refs 41, 34]
26. The damping constant must be large enough for well-behaved steps near singularities, but too large a value makes convergence slow; many schemes choose λ dynamically from the configuration. [buss §5 p. 10]
27. In SVD form J = Σσ_i u_i v_iᵀ, the pseudoinverse uses gains 1/σ_i, while DLS uses σ_i/(σ_i² + λ²); for σ_i ≫ λ they agree, and as σ_i → 0 the DLS gain → 0 instead of blowing up. [buss §6 pp. 11–12, Eqs. 13–14]
28. Unreachable targets matter in practice (a barely reachable target needs full extension and behaves almost like an unreachable one); pseudoinverse and Jacobian transpose methods can oscillate badly there, while (selectively) damped least squares can still perform well. [buss §1 p. 2]
29. Clamping each error component to a maximum length D_max (Buss reports about half a typical link length working well) reduces oscillation for out-of-reach targets and allows a smaller damping constant. [buss §2 pp. 6–7]
30. In Buss's tests on multi-end-effector "Y" shapes, the Jacobian transpose was fast but poor, the pure pseudoinverse worked very poorly when targets were out of reach, and DLS worked substantially better; minimizing average error with λ left a lot of shaking, so λ had to be raised at the cost of tracking accuracy. Buss recommends clamping the maximum joint-angle change per update. [buss §8 pp. 13–14]
31. Buss's treatment ignores joint limits and self-collisions ("pure" IK). [buss §1 p. 3]
32. Inverse velocity kinematics θ̇ = J†(θ)V_d avoids solving position IK each step, but velocity errors accumulate, so position feedback is needed; for redundant arms J† gives the minimum-norm θ̇, and the kinetic-energy-minimizing alternative is the mass-weighted pseudoinverse M⁻¹Jᵀ(JM⁻¹Jᵀ)⁻¹. [modern-robotics §6.3 pp. 232–234]
33. For redundant robots, numerical IK may turn a closed end-effector loop (T_sd(0) = T_sd(t_f)) into a joint motion that does not return to its start. [modern-robotics §6.4 p. 234]

## Equations

Use these display equations identically in both languages.

Problem and 2R forward kinematics (L1, L2 link lengths; θ1, θ2 joint angles; (x, y) tip):
$$T(\theta) = X, \qquad \begin{bmatrix} x \\ y \end{bmatrix} = \begin{bmatrix} L_1\cos\theta_1 + L_2\cos(\theta_1+\theta_2) \\ L_1\sin\theta_1 + L_2\sin(\theta_1+\theta_2) \end{bmatrix}$$

2R closed form (β ∈ [0, π]):
$$\beta = \cos^{-1}\frac{L_1^2+L_2^2-x^2-y^2}{2L_1L_2},\quad \alpha = \cos^{-1}\frac{x^2+y^2+L_1^2-L_2^2}{2L_1\sqrt{x^2+y^2}},\quad \gamma = \operatorname{atan2}(y,x)$$
$$(\theta_1,\theta_2)_{\text{righty}} = (\gamma-\alpha,\ \pi-\beta),\qquad (\theta_1,\theta_2)_{\text{lefty}} = (\gamma+\alpha,\ \beta-\pi)$$

Newton–Raphson step (e error, J Jacobian, J† pseudoinverse):
$$J(\theta^i)\,\Delta\theta = x_d - f(\theta^i), \qquad \theta^{i+1} = \theta^i + J^{\dagger}(\theta^i)\,\bigl(x_d - f(\theta^i)\bigr)$$

Damped least squares (λ > 0 damping constant):
$$\Delta\theta = \arg\min_{\Delta\theta}\ \lVert J\Delta\theta - e\rVert^2 + \lambda^2\lVert\Delta\theta\rVert^2 = J^{\mathsf T}\bigl(JJ^{\mathsf T}+\lambda^2 I\bigr)^{-1} e$$

SVD gains (σ_i singular values, u_i, v_i singular vectors):
$$J^{\dagger} = \sum_{i=1}^{r}\frac{1}{\sigma_i}\,v_i u_i^{\mathsf T}, \qquad J^{\mathsf T}\bigl(JJ^{\mathsf T}+\lambda^2 I\bigr)^{-1} = \sum_{i=1}^{r}\frac{\sigma_i}{\sigma_i^2+\lambda^2}\,v_i u_i^{\mathsf T}$$

Null-space form (φ arbitrary secondary-goal vector):
$$\Delta\theta = J^{\dagger}e + \bigl(I - J^{\dagger}J\bigr)\varphi$$

## Worked example (`example.py`)

Original deterministic numpy code (no randomness at all), planar arms with unit links. It prints:

1. **Analytic 2R IK** (L1 = L2 = 1). Target (0.366, 1.366): 2 solutions, (29.9995°, 90.0025°) and (120.002°, −90.0025°), FK error 2.2e-16 and 5.0e-16 (the 0.0005° offsets come from the rounded target coordinates; MR's Example 6.1 uses the same target). Target (2.0, 0.0) on the outer boundary: 1 solution (0°, 0°). Target (2.5, 0.5): 0 solutions.
2. **Position-only Newton–Raphson from (0°, 30°)** to the same target: first iterates (0, 30) → (−99.2432, 301.1334) → (59.1251, −52.9643) → (137.4919, −148.7059), errors 1.73, 3.09, 1.21, 0.893. Pure pseudoinverse (λ = 0) reaches |e| < 1e-8 in **8 iterations but at the lefty solution (120.002°, −90.0025°)**; DLS λ = 0.1 needs 10 iterations and λ = 0.5 needs 20, both ending at the righty solution (29.9995°, 90.0025°). Point for prose: our position-only version differs from MR's Example 6.1 (which includes orientation and converges to (30°, 90°) in 3 iterations); the first full Newton step here is huge, overshoots, and lands in the other basin — a concrete basin-of-attraction illustration. Joint angles are not wrapped (301° appears).
3. **One step near the straight-arm singularity**, θ = (0, 0.05 rad): singular values 2.2354 and 0.0224, condition number 100.0. Requesting a 0.01 move along the weak direction u₂: pseudoinverse |Δθ| = 0.4473 rad, actual tip move 0.0299 and miss 0.0399 (linearization broken); DLS λ = 0.1: |Δθ| = 0.0213 rad, actual move 0.0004, miss 0.0096 (it largely declines the request). Per-direction gains: pinv [0.4473, 44.7266]; DLS [0.4465, 2.1294].
4. **Unreachable target (2.5, 0.5)** from (0.3, 0.5 rad), 200 iterations; best possible error |x| − 2 = 0.5495. λ = 0: final error 2.6165, largest |Δθ| in last 50 steps 91.8 (wild oscillation). λ = 0.1: 0.5960, 2.81. λ = 0.3: 0.5843, 0.819 (still oscillating). λ = 0.5: 0.5495, 1.57e-16 (settled at the straight arm pointing at the target). λ = 1.0: 0.5495, 3.09e-17.
5. **Redundant 3R arm** (links 1, 1, 1), target (1.5, 1.0), pure pseudoinverse Newton: from (0.1, 0.5, 0.5) → 5 iterations, θ = (−0.5461, 1.1152, 1.1999) rad, error 4.2e-15; from (1.5, −1.0, −0.5) → 4 iterations, θ = (1.8773, −1.4031, −0.8967), error 6.0e-14 — two different exact solutions. Null-space projector check: |J(I − J†J)φ| = 8.7e-17, rank(I − J†J) = 1.

Toy choices not from sources: the λ values, the start points, the 0.01 step size, the 200-iteration budget, the 1e-8 tolerance. The finding "λ = 0.3 still oscillates, λ = 0.5 settles" is specific to this arm and start; do not generalize to a rule for choosing λ.

## Exercises (with full answers)

1. **Understanding.** Why does the pseudoinverse step in example part 3 move the joints by 0.4473 rad for a 0.01 request, and why does the tip then miss by more than the request itself?
   *Answer.* The request lies along the singular direction u₂ with σ₂ = 0.0224, so the pseudoinverse gain is 1/σ₂ ≈ 44.7 and |Δθ| ≈ 44.7 × 0.01 = 0.447 rad. The linear model J Δθ is only valid for small Δθ; a 0.45 rad elbow motion changes the geometry so much that the actual tip displacement (0.0299) is in a different direction and the miss (0.0399) exceeds the requested 0.01. DLS caps the gain at σ/(σ² + λ²) ≈ 2.13, accepting a large miss (0.0096) instead of a violent motion.

2. **Hand calculation.** Planar 2R with L1 = L2 = 1, target (1, 1). Find both solutions and check one. Then compute the DLS gain for σ = 0.0224, λ = 0.1.
   *Answer.* x² + y² = 2. cos β = (1 + 1 − 2)/2 = 0 → β = 90°. cos α = (2 + 1 − 1)/(2·1·√2) = 1/√2 → α = 45°. γ = atan2(1, 1) = 45°. Righty: (γ − α, π − β) = (0°, 90°); lefty: (γ + α, β − π) = (90°, −90°). Check righty: x = cos 0 + cos 90° = 1, y = sin 0 + sin 90° = 1. Check lefty: x = cos 90° + cos 0 = 1, y = sin 90° + sin 0 = 1. DLS gain = 0.0224/(0.0224² + 0.01) = 0.0224/0.0105018 ≈ 2.13 (the program prints 2.1294 using the unrounded σ).

3. **Boundary / counterexample.** A colleague says "DLS is always better than the pseudoinverse." Give two counterexamples from the program, and say what an exact singularity does to the pure pseudoinverse.
   *Answer.* (a) On the reachable target, DLS with λ = 0.5 needs 20 iterations versus 8 for λ = 0 (damping slows convergence when σ is not small; Buss notes too large a λ slows convergence). (b) In part 3, DLS barely moves the tip (0.0004 for a 0.01 request): it is stable because it refuses part of the task. And λ = 0.1 or 0.3 still oscillated on the unreachable target, so damping alone is not a guarantee; the value matters. At an exact singularity the pseudoinverse sets the gain of the zero singular value to 0, so it does not try to move in the impossible direction (Buss §4); the trouble is *near* the singularity, where 1/σ is huge.

4. **Transfer / method choice.** Pick a method for each: (a) a six-axis industrial arm with intersecting orthogonal wrist axes, which must choose among discrete postures; (b) an animated character with many joints whose hand targets often move out of reach; (c) a seven-joint arm that must reach a pose while staying away from joint limits.
   *Answer.* (a) Analytic IK (wrist-center decoupling) enumerates the discrete solutions (e.g. four inverse-position solutions with a shoulder offset), then a few Newton–Raphson iterations can refine them for manufacturing deviations (MR §6.1–6.2). (b) Damped least squares with error clamping (Buss's DLS with ClampMag) and a cap on per-update joint change, because pseudoinverse and Jacobian-transpose methods oscillate with unreachable targets. (c) Redundant: pseudoinverse (or DLS) for the task plus a null-space term (I − J†J)φ whose φ pushes away from joint limits (Liégeois) — while noting that a closed task loop need not give a closed joint loop (MR §6.4).

## Chinese terminology

| English | 中文 |
|---|---|
| inverse kinematics (IK) | 逆运动学 |
| forward kinematics | 正运动学 |
| end effector | 末端执行器 |
| joint angle / joint variable | 关节角 / 关节变量 |
| revolute / prismatic joint | 转动关节 / 移动关节 |
| workspace | 工作空间 |
| annulus | 圆环 |
| elbow-up / elbow-down | 肘部向上 / 肘部向下 |
| lefty / righty solution | 左手解 / 右手解 |
| kinematic redundancy / redundant | 运动学冗余 / 冗余 |
| closed-form (analytic) solution | 解析解（闭式解） |
| numerical inverse kinematics | 数值逆运动学 |
| law of cosines | 余弦定理 |
| two-argument arctangent atan2 | 双参数反正切 atan2（四象限反正切） |
| wrist center | 腕心 |
| Euler angles (ZYX) | 欧拉角（ZYX） |
| Newton–Raphson method | 牛顿–拉弗森法 |
| initial guess | 初值 |
| basin of attraction | 吸引域 |
| Jacobian | 雅可比矩阵 |
| space / body Jacobian | 空间雅可比 / 物体雅可比 |
| body twist | 物体系运动旋量（body twist） |
| matrix logarithm | 矩阵对数 |
| Moore–Penrose pseudoinverse | Moore–Penrose 伪逆 |
| minimum-norm solution | 最小范数解 |
| least squares | 最小二乘 |
| right / left inverse | 右逆 / 左逆 |
| kinematic singularity | 运动学奇异位形（奇异点） |
| singular value / SVD | 奇异值 / 奇异值分解 |
| condition number | 条件数 |
| manipulability ellipsoid | 可操作度椭球 |
| Jacobian transpose method | 雅可比转置法 |
| damped least squares (DLS) | 阻尼最小二乘（DLS） |
| damping constant | 阻尼常数 |
| Levenberg–Marquardt method | Levenberg–Marquardt 方法 |
| null space / null-space projection | 零空间 / 零空间投影 |
| secondary objective | 次要目标 |
| joint limit | 关节限位 |
| error clamping | 误差限幅 |
| unreachable target | 不可达目标 |
| inverse velocity kinematics | 逆速度运动学 |
| mass-weighted pseudoinverse | 质量加权伪逆 |

## Pitfalls for the writer

- MR's text says "if x² + y² lies outside [L1 − L2, L1 + L2] then no solution exists"; the radius √(x² + y²) is what should be compared with that interval (p. 219 states the annulus radii). Write the condition with the radius.
- Do not say "a 6R arm has 16 solutions"; say *up to* 16 for the most general 6R; PUMA-type with offset: four inverse-position solutions (MR does not count wrist flips; don't add "eight").
- Do not attribute the program's iterates to MR Example 6.1. MR's example includes orientation (body twist) and converges to (30°, 90°) in 3 iterations; ours is position-only and lands on the lefty solution after 8. Quote MR's numbers only as MR's.
- DLS is not "always better": it slows convergence when well-conditioned, and with too small λ it still oscillates on unreachable targets (our λ = 0.1, 0.3). No universal λ; Buss says it must be chosen carefully and many dynamic schemes exist.
- The pseudoinverse is well behaved *exactly* at a singularity (zero gain for σ = 0); it is the *neighbourhood* that is dangerous (Buss §4). Don't write "the pseudoinverse fails at singularities" without this nuance.
- Buss's document is dated 2009 and says it was originally written as an introduction to a Buss–Kim paper (ref 7, 2004 manuscript); do not call the report itself a 2004 publication.
- Buss's experiments are on graphics multibodies (Y and double-Y shapes, Pentium-era timings); don't present them as industrial-robot benchmarks, and don't quote the microsecond timings as current performance.
- Selectively damped least squares (SDLS) is only named in Buss's report (its content moved to Buss and Kim); we did not read that paper — mention by name only.
- Joint limits, collision avoidance and task priorities are outside what we verified beyond the null-space mention.
- Learning-based IK (neural networks) is only listed in Buss's introduction as a method family; we read no such paper. Don't make claims about it.

## Correction by the main session (2026-12-03): canonical output is numpy 1.26.4
CI runs article code with numpy==1.26.4 (`requirements-examples.txt`). Under 1.26.4 the undamped and lambda=0.1 rows differ from the first run (numpy 2.5.5, kept as `example.stdout.numpy2.txt`): lambda=0.0 final error 4.3385 / largest |dtheta| 197 (was 2.6165 / 91.8), lambda=0.1 final error 0.5953 (was 0.5960). The lambda=0 run is chaotic, so its exact values depend on the floating-point build: the article must not quote them as meaningful numbers — say only that the undamped iteration keeps jumping and its error stays large. `example.stdout.txt` now holds the 1.26.4 output; every number in prose must come from it.
