# robot-dynamics — fact sheet (research subagent, batch 016)

Catalogue: `robot-dynamics|机器人动力学|Robot dynamics` (robotics block, after `inverse-kinematics`, before `pid-control`).

## Scope

The question this article answers: **how are the joint torques of an open-chain robot related to its motion, how do we derive that relation (Lagrange vs. Newton–Euler), and how do we compute and simulate it reliably?**

Covered here:
- The joint-space equation of motion τ = M(θ)θ̈ + c(θ, θ̇) + g(θ) (+ friction, + Jᵀ F_tip): meaning of each term; forward vs. inverse dynamics.
- Lagrangian derivation: generalized coordinates/forces, L = K − P, Euler–Lagrange equations; the planar 2R arm with point masses fully worked; Christoffel symbols; Coriolis matrix and the skew-symmetry (passivity) property; what the mass matrix means (mass ellipsoid, end-effector mass Λ).
- Newton–Euler view: per-mass f = ma and moments for the 2R arm; the recursive Newton–Euler algorithm (RNEA) — forward pass for velocities/accelerations, backward pass for forces, τ_i = projection on the joint axis, gravity as a fictitious base acceleration. Only state the recursion; spatial-vector algebra is not derived.
- Forward dynamics: building M from n inverse-dynamics calls, solving Mθ̈ = b, numerical integration (Euler vs RK4), energy as a sanity check and its limits.
- Brief practical notes: friction models, gearing (G² rotor inertia), constrained dynamics with Lagrange multipliers (named only), task-space dynamics (named).

Belongs to neighbours (link, do not repeat):
- `rigid-transformations` (batch 016, other agent): rotations, twists, adjoints. Do not derive Ad/ad operators.
- `robot-kinematics` (batch 016, other agent): forward kinematics and the Jacobian. Here only use J for τ = Jᵀ F and for Λ.
- `inverse-kinematics` (batch 016, this agent): the mass-weighted pseudoinverse is mentioned there; don't repeat.
- `jacobian` (written), `lagrange-multipliers` (written; note: the *method of Lagrange multipliers* is not the *Lagrangian of mechanics* — say so; multipliers only appear in constrained dynamics), `positive-definite` (written), `neural-odes` (written; numerical ODE integration in an ML setting), `numerical-stability` (written).
- `pid-control`, `optimal-control`, `trajectory-optimization`, `model-predictive-control` (not yet written): using the model for control. `model-based-rl` and `world-models` (written): learned dynamics models — mention only as contrast (physics model vs learned model), no claims.
- `sim-to-real` (not written): simulation mismatch.

## Kind and level

- kind: `concept`
- level: `intermediate`

## Key claims

Source IDs: `modern-robotics-preprint-2017-scoped-016` (Lynch & Park, *Modern Robotics*, May 3, 2017 preprint PDF; printed page numbers), `featherstone-sva-slides-2008-scoped-016` (Featherstone, "A Short Course on Spatial Vector Algebra" slides, 2008), `featherstone-sva-notes-2008-scoped-016` (Featherstone, "Notes to Accompany the Slides for Spatial Vector Algebra", 2008).

1. Robot dynamics studies motion together with the forces and torques that cause it; the equations of motion are second-order ODEs τ = M(θ)θ̈ + h(θ, θ̇), with M(θ) ∈ ℝⁿˣⁿ symmetric positive definite and h lumping centripetal, Coriolis, gravity and friction terms. [modern-robotics-preprint-2017-scoped-016 Ch. 8 intro p. 271, Eq. 8.1]
2. Even for "simple" open chains (joint axes orthogonal or parallel), M(θ) and h(θ, θ̇) can be extraordinarily complex. [modern-robotics p. 271]
3. Forward dynamics computes θ̈ = M⁻¹(θ)(τ − h(θ, θ̇)) from the state and torques; inverse dynamics computes τ from the state and a desired acceleration. [modern-robotics p. 271, Eq. 8.2]
4. The two standard derivations are Newton–Euler (rigid-body Newton and Euler equations) and Lagrangian (from kinetic and potential energy); the Lagrangian route is elegant and effective for about three or fewer degrees of freedom but becomes cumbersome beyond, whereas Newton–Euler leads to efficient recursive algorithms for inverse and forward dynamics. [modern-robotics pp. 271–272]
5. The two formulations give, and must give, identical equations of motion. [modern-robotics §8.1.4 pp. 281–282]
6. Lagrangian method: choose independent generalized coordinates q; generalized forces f are dual to q̇ (fᵀq̇ is power); define L(q, q̇) = K(q, q̇) − P(q); then f = d/dt(∂L/∂q̇) − ∂L/∂q. [modern-robotics §8.1.1 p. 272, Eq. 8.3]
7. For a particle on a vertical line with upward force f, the Lagrangian ½mẋ² − mgx gives f = mẍ + mg, the same as Newton's law f − mg = mẍ. [modern-robotics p. 273, Eqs. 8.4–8.6]
8. For a planar 2R arm with point masses m1, m2 at the link ends and gravity along −y, the kinetic energies are K1 = ½m1L1²θ̇1² and K2 = ½m2[(L1² + 2L1L2cosθ2 + L2²)θ̇1² + 2(L2² + L1L2cosθ2)θ̇1θ̇2 + L2²θ̇2²], and the potentials P1 = m1gL1sinθ1, P2 = m2g(L1sinθ1 + L2sin(θ1 + θ2)). [modern-robotics p. 274]
9. The resulting dynamics are τ = M(θ)θ̈ + c(θ, θ̇) + g(θ) with the M, c, g given in the Equations section below. [modern-robotics p. 275, Eqs. 8.9–8.10]
10. Serial chains with revolute joints have equations of motion that are linear in θ̈, quadratic in θ̇ and trigonometric in θ. [modern-robotics p. 275]
11. The Mθ̈ + c terms can also be obtained by writing f_i = m_i a_i for each point mass and taking moments: joint 1 must carry both masses (r11 × f1 + r12 × f2), joint 2 only m2 (r22 × f2). [modern-robotics pp. 275–276]
12. Terms in θ̇i² are centripetal, terms in θ̇iθ̇j (i ≠ j) are Coriolis; θ̈ = 0 does not mean the masses have zero acceleration. At θ = (0, π/2) the Coriolis acceleration of m2 passes through joint 2 (no torque there) but requires a negative torque at joint 1, because m2 moves closer to joint 1 (the spinning-skater effect). [modern-robotics pp. 276–277, Fig. 8.2]
13. For rigid-link robots the kinetic energy can always be written K = ½θ̇ᵀM(θ)θ̇. [modern-robotics §8.1.2 p. 277, Eq. 8.14]
14. In general τ_i = Σ_j m_ij θ̈_j + Σ_j Σ_k Γ_ijk θ̇_j θ̇_k + ∂P/∂θ_i, where the Christoffel symbols of the first kind Γ_ijk = ½(∂m_ij/∂θ_k + ∂m_ik/∂θ_j − ∂m_jk/∂θ_i) are built from derivatives of M; so the Coriolis and centripetal terms are determined by the mass matrix. [modern-robotics p. 278, Eqs. 8.16–8.17]
15. With the Coriolis matrix c_ij = Σ_k Γ_ijk θ̇_k (so c = C(θ, θ̇)θ̇), the matrix Ṁ − 2C is skew-symmetric (Proposition 8.1, the passivity property), which is used to prove stability of some robot control laws. [modern-robotics pp. 278–279, Eq. 8.19]
16. Positive definiteness of M generalizes m > 0 (nonzero velocity ⇒ positive kinetic energy). A mass matrix gives different effective mass in different directions, so θ̈ is generally not parallel to τ even at rest; for L1 = L2 = m1 = m2 = 1, M(0°, 90°) = [[3, 1], [1, 1]] and M(0°, 150°) ≈ [[1.27, 0.13], [0.13, 1]]. [modern-robotics §8.1.3 pp. 279–280, Fig. 8.3]
17. The end-effector mass matrix is Λ(θ) = J⁻ᵀ(θ)M(θ)J⁻¹(θ) (from equal kinetic energy in both coordinates, J invertible); for the same arm at (0°, 90°), Λ = diag(1, 2). These ellipsoid interpretations hold only at zero velocity. [modern-robotics pp. 281–282, Eq. 8.21, Fig. 8.4]
18. MR's Newton–Euler inverse dynamics is a forward iteration (link twists and accelerations from base to tip) followed by a backward iteration (link wrenches from tip to base); the joint torque is τ_i = F_iᵀA_i, the component of the transmitted wrench along the joint's screw axis — the other five components are supplied by the joint structure. [modern-robotics §8.3 pp. 291–294, Eqs. 8.48–8.54]
19. Gravity is handled by setting the base acceleration to the opposite of gravity, V̇0 = (0, −g). [modern-robotics p. 294]
20. Featherstone's slides state the recursive Newton–Euler algorithm (RNEA) in four lines: link velocity v_i = v_{i−1} + s_i q̇_i, acceleration a_i = a_{i−1} + ṡ_i q̇_i + s_i q̈_i, force f_i = f_{i+1} + I_i a_i + v_i ×* I_i v_i, torque τ_i = s_iᵀ f_i (v_0 = 0, a_0 = 0, f_{n+1} = f_ee). [featherstone-sva-slides-2008-scoped-016 slides 53–55]
21. Featherstone's notes give the complete version with coordinate transforms between link frames and set a_0 = −a_g to simulate gravity; this is simpler and more efficient than computing each link's gravitational force, but then a_i is not the true link acceleration. [featherstone-sva-notes-2008-scoped-016 note on slide 55, p. 4]
22. Spatial vectors are 6D: motion vectors live in M⁶ and force vectors in F⁶; there is a scalar product between a motion and a force vector, but neither space has an inner product of its own. [featherstone-sva-slides slides 2–3; featherstone-sva-notes note on slide 3, p. 1]
23. The mass matrix can be written M(θ) = Σ_i J_ibᵀ(θ) G_i J_ib(θ) from the link spatial inertias G_i and link body Jacobians; with an end-effector wrench the dynamics become τ = M(θ)θ̈ + c(θ, θ̇) + g(θ) + Jᵀ(θ)F_tip. [modern-robotics §8.4 pp. 294–298, Eqs. 8.57, 8.77]
24. Forward dynamics can reuse inverse dynamics: h(θ, θ̇) is inverse dynamics with θ̈ = 0 and F_tip = 0, and M(θ) is built column by column from n calls with g = 0, θ̇ = 0, θ̈ = unit vector e_i; then any efficient solver of Mθ̈ = b is used. [modern-robotics §8.5 p. 298]
25. Simulation turns the second-order dynamics into first-order form (q1 = θ, q2 = θ̇) and integrates; first-order Euler converges as the number of steps N → ∞, and higher-order schemes such as fourth-order Runge–Kutta can be more accurate with fewer computations. [modern-robotics pp. 298–300]
26. Featherstone first formulated a recursive inverse dynamics algorithm in spatial-vector (twist/wrench) notation; more efficient extensions use articulated-body inertias (Featherstone 1983; book *Rigid Body Dynamics Algorithms*, 2008). MR's Lie-group version was first described by Park, Bobrow and Ploen (1995) and allows analytic derivatives useful for motion optimization. The task-space (operational space) formulation is due to Khatib (1987). [modern-robotics §8.12 pp. 320–321; bibliography refs 46, 47, 74, 133]
27. Lagrangian and Newton–Euler dynamics do not include joint friction; models often combine a static (Coulomb-type) term, which requires nonzero torque to start motion, with a viscous term growing with velocity; other effects (Stribeck, load, temperature, rest time) exist, and gearhead friction often grows with gear ratio. [modern-robotics §8.9.4 p. 314, Fig. 8.13]
28. An ideal gearhead of ratio G multiplies motor torque by G and divides speed by G, and the rotor inertia appears at the output as G²I_rotor. [modern-robotics §8.10 summary p. 318]
29. Under k Pfaffian velocity constraints A(θ)θ̇ = 0 (e.g. contact), the dynamics gain a term Aᵀ(θ)λ with Lagrange multipliers λ, which can be eliminated by projection matrices. [modern-robotics §8.10 summary p. 318]

## Equations

Use identically in both languages.

Equation of motion (θ joint vector, τ joint torques/forces, M mass matrix, c Coriolis/centripetal, g gravity, J Jacobian, F_tip end-effector wrench):
$$\tau = M(\theta)\ddot\theta + c(\theta,\dot\theta) + g(\theta) + J^{\mathsf T}(\theta)F_{\text{tip}}$$

Forward dynamics:
$$\ddot\theta = M(\theta)^{-1}\bigl(\tau - c(\theta,\dot\theta) - g(\theta)\bigr)$$

Euler–Lagrange (K kinetic, P potential energy):
$$\mathcal L(\theta,\dot\theta) = \tfrac12\,\dot\theta^{\mathsf T} M(\theta)\,\dot\theta - \mathcal P(\theta), \qquad \tau_i = \frac{d}{dt}\frac{\partial \mathcal L}{\partial \dot\theta_i} - \frac{\partial \mathcal L}{\partial \theta_i}$$

2R arm with point masses (c_2 = cos θ2, s_2 = sin θ2, c_1 = cos θ1, c_{12} = cos(θ1 + θ2)):
$$M(\theta) = \begin{bmatrix} m_1L_1^2 + m_2(L_1^2 + 2L_1L_2c_2 + L_2^2) & m_2(L_1L_2c_2 + L_2^2) \\ m_2(L_1L_2c_2 + L_2^2) & m_2L_2^2 \end{bmatrix}$$
$$c(\theta,\dot\theta) = \begin{bmatrix} -m_2L_1L_2s_2\,(2\dot\theta_1\dot\theta_2 + \dot\theta_2^2) \\ m_2L_1L_2\,\dot\theta_1^2\,s_2 \end{bmatrix}, \qquad g(\theta) = \begin{bmatrix} (m_1+m_2)L_1 g\,c_1 + m_2 g L_2\,c_{12} \\ m_2 g L_2\,c_{12} \end{bmatrix}$$

Christoffel symbols and Coriolis matrix:
$$\Gamma_{ijk} = \frac12\left(\frac{\partial m_{ij}}{\partial \theta_k} + \frac{\partial m_{ik}}{\partial \theta_j} - \frac{\partial m_{jk}}{\partial \theta_i}\right), \qquad C_{ij} = \sum_k \Gamma_{ijk}\,\dot\theta_k, \qquad \bigl(\dot M - 2C\bigr)^{\mathsf T} = -\bigl(\dot M - 2C\bigr)$$

RNEA (Featherstone's slide form; s_i joint axis, v_i, a_i link velocity/acceleration, f_i force from link i−1 to i, I_i link inertia, ×* spatial force cross product):
$$v_i = v_{i-1} + s_i\dot q_i,\quad a_i = a_{i-1} + \dot s_i\dot q_i + s_i\ddot q_i,\quad f_i = f_{i+1} + I_i a_i + v_i \times^{*} I_i v_i,\quad \tau_i = s_i^{\mathsf T} f_i$$

Explicit Euler step (δt timestep):
$$\theta[k+1] = \theta[k] + \delta t\,\dot\theta[k], \qquad \dot\theta[k+1] = \dot\theta[k] + \delta t\,\ddot\theta[k]$$

## Worked example (`example.py`)

Original deterministic numpy code (one seeded RNG, `default_rng(0)`), MR's planar 2R arm with point masses, L1 = L2 = m1 = m2 = 1, g = 9.81. Prints:

1. **Mass matrix:** M(0, 90°) = [3, 1; 1, 1] and M(0, 150°) = [1.2679, 0.134; 0.134, 1] — matching MR Fig. 8.3's [3 1; 1 1] and [1.27 0.13; 0.13 1]. Eigenvalues of M(0, 90°): 0.5858 and 3.4142 (= 2 ∓ √2).
2. **Three derivations agree on 1000 random states** (q ∈ [−π, π]², θ̇ ∈ [−3, 3]², θ̈ ∈ [−5, 5]²): closed form (MR Eq. 8.9) vs. a point-mass Newton derivation (f = m(a − g), moments r × f): max difference 1.4e-14 N·m; closed form vs. Christoffel symbols computed by central finite differences of M plus ∂P/∂θ: 7.0e-09 N·m (finite-difference error, h = 1e-6).
3. **Static gravity torque** at (0, 90°): [19.62, 0] N·m, equal to inverse dynamics with θ̇ = θ̈ = 0. Mass matrix rebuilt column by column from inverse-dynamics calls (MR §8.5 recipe; here gravity is cancelled by subtracting the θ̈ = 0 call, which is equivalent to setting g = 0 because θ̇ = 0): max difference from closed form 1.8e-15.
4. **Skew symmetry:** at q = (0.7, −0.4), θ̇ = (1.3, −2.1): |Cθ̇ − c| = 3.9e-16; Ṁ − 2C = [0, −0.1947; 0.1947, 0], |S + Sᵀ| = 2.2e-16.
5. **Energy conservation, τ = 0**, start (0.5, 0) rad at rest, 5 s, E0 = 14.1095 J. Max |E(t) − E0|: dt = 0.01 → explicit Euler 1.1e+01 J, semi-implicit Euler 5.2e+00 J, RK4 1.7e-05 J; dt = 0.001 → 7.7e-01 J, 6.3e-01 J, 1.8e-09 J. (Explicit Euler error shrinks about 14× for 10× smaller dt; RK4 about 10⁴×.)
6. **What the energy test catches:** with a bug that doubles the Coriolis vector, RK4 energy drift is 1.21e+00 J (detected). With gravity's sign flipped consistently in both the dynamics and the energy function, drift is 2.23e-11 J (passes, although the model is physically wrong). Hand-check values: c at q = (0, 90°), θ̇ = (1, 0) is [−0, 1] (prints "-0."), and the gravity torque at q = (0, 0) is [29.43, 9.81].

Toy choices not from sources: the random state ranges, start state, time horizon, step sizes, and the use of point masses at link ends (that modelling choice *is* MR's). "Semi-implicit Euler" here updates θ̇ first then θ in joint coordinates; do not claim it is symplectic or energy-preserving for this system — the output shows it drifts.

## Exercises (with full answers)

1. **Understanding.** The arm is at θ = (0, 90°), both joints rotate with positive speeds θ̇1, θ̇2 > 0, and neither accelerates (θ̈ = 0); joint 2's motion brings m2 closer to joint 1. Why does joint 1 still need a torque from the Coriolis effect, and of which sign?
   *Answer.* m2's motion has a Coriolis acceleration component (−2L2θ̇1θ̇2 in y at this posture) that passes through joint 2 but not joint 1. As m2 comes closer to joint 1, the inertia about joint 1 drops; to keep θ̇1 constant the angular momentum must drop, so joint 1 must apply a negative torque (MR pp. 276–277). θ̈ = 0 does not mean zero force: the c(θ, θ̇) term is nonzero.

2. **Hand calculation.** L1 = L2 = m1 = m2 = 1, g = 9.81. (a) Compute M at θ = (0, 90°). (b) Gravity torques at θ = (0, 90°) and at θ = (0, 0). (c) c at θ = (0, 90°), θ̇ = (1, 0).
   *Answer.* (a) c2 = cos 90° = 0: m11 = 1 + (1 + 0 + 1) = 3, m12 = 0 + 1 = 1, m22 = 1 → [[3, 1], [1, 1]] (MR Fig. 8.3; program part 1). (b) At (0, 90°): c1 = 1, c12 = cos 90° = 0 → g = [(2)(1)(9.81)(1) + 0, 0] = [19.62, 0]. At (0, 0): c1 = c12 = 1 → [2·9.81 + 9.81, 9.81] = [29.43, 9.81]. The outstretched horizontal arm needs the most torque at the shoulder. (c) s2 = 1: c1 = −1·1·1·1·(0 + 0) = 0, c2 = 1·1·1·1²·1 = 1 → [0, 1] N·m: centripetal effect of joint 1's spin on m2 seen at joint 2. All match the program output.

3. **Boundary / counterexample.** A colleague validates a new dynamics implementation by simulating τ = 0 and checking that energy is conserved. Using the program's numbers, explain (i) why a failed check is not automatically a model bug, and (ii) why a passed check does not prove the model correct.
   *Answer.* (i) With the correct model, explicit Euler at dt = 0.01 drifts by 11 J out of 14.1 J; the drift comes from the integrator, not the model. Use a higher-order integrator with small steps first (RK4 at dt = 0.001 drifts only 1.8e-9 J). (ii) Energy conservation is necessary but not sufficient: a model with gravity's sign flipped consistently in both equations and energy conserves its own (wrong) energy to 2.2e-11 J. The test did catch a doubled Coriolis vector (1.21 J drift), because that breaks the structure (Ṁ − 2C skew symmetry) that energy conservation relies on. Complement it with an independent derivation (part 2), known values (MR's mass matrices), and static checks (gravity torque).

4. **Transfer / method choice.** Which formulation or algorithm would you use for: (a) deriving by hand the equations of a 2-DOF arm for a homework or for insight; (b) computing feedforward torques at every control cycle for a 7-joint arm; (c) simulating a robot's motion given commanded torques?
   *Answer.* (a) Lagrangian: L = K − P and the Euler–Lagrange equations are elegant for ≤ 3 DOF (MR pp. 271–272). (b) Recursive Newton–Euler: one forward and one backward pass over the links computes τ directly without differentiating energy expressions (MR §8.3; Featherstone slides 53–55). (c) Forward dynamics: get h by one inverse-dynamics call with θ̈ = 0, M by n calls with unit θ̈ (or M = Σ JᵀGJ), solve Mθ̈ = τ − h, and integrate with a higher-order scheme (MR §8.5). Featherstone's articulated-body algorithm is the specialised alternative for forward dynamics (named only here; we did not read its derivation).

## Chinese terminology

| English | 中文 |
|---|---|
| robot dynamics | 机器人动力学 |
| equations of motion | 运动方程 |
| forward dynamics / inverse dynamics | 正动力学 / 逆动力学 |
| open chain / serial chain | 开链 / 串联链 |
| joint torque / joint force | 关节力矩 / 关节力 |
| mass matrix (inertia matrix) | 质量矩阵（惯性矩阵） |
| symmetric positive definite | 对称正定 |
| Coriolis term / Coriolis matrix | 科里奥利项 / 科里奥利矩阵 |
| centripetal term | 向心项 |
| gravity term | 重力项 |
| generalized coordinates / generalized forces | 广义坐标 / 广义力 |
| Lagrangian (function) | 拉格朗日量 |
| Euler–Lagrange equations | 欧拉–拉格朗日方程 |
| kinetic energy / potential energy | 动能 / 势能 |
| Christoffel symbols of the first kind | 第一类克里斯托费尔符号 |
| skew-symmetric | 反对称 |
| passivity property | 无源性（性质） |
| effective mass / mass ellipsoid | 有效质量 / 质量椭球 |
| end-effector mass matrix | 末端质量矩阵 |
| Newton–Euler formulation | 牛顿–欧拉法 |
| recursive Newton–Euler algorithm (RNEA) | 递推牛顿–欧拉算法（RNEA） |
| forward pass / backward pass | 前向递推 / 反向递推 |
| spatial vector / spatial inertia | 空间向量 / 空间惯量 |
| twist / wrench | 运动旋量 / 力旋量 |
| screw axis | 螺旋轴 |
| articulated-body algorithm | 铰接体算法 |
| composite-rigid-body algorithm | 复合刚体算法 |
| point mass | 质点 |
| explicit Euler / semi-implicit Euler | 显式欧拉法 / 半隐式欧拉法 |
| fourth-order Runge–Kutta (RK4) | 四阶龙格–库塔法（RK4） |
| time step | 时间步长 |
| energy conservation / energy drift | 能量守恒 / 能量漂移 |
| gravity compensation | 重力补偿 |
| viscous friction / Coulomb friction | 黏性摩擦 / 库仑摩擦 |
| Stribeck effect | Stribeck 效应 |
| gear ratio / reflected inertia | 减速比 / 折算惯量 |
| Pfaffian constraint | Pfaffian 约束 |
| Lagrange multiplier | 拉格朗日乘子 |
| task-space (operational space) dynamics | 任务空间（操作空间）动力学 |

## Pitfalls for the writer

- Don't confuse the *Lagrangian of mechanics* (L = K − P) with the *method of Lagrange multipliers* (written topic `lagrange-multipliers`); multipliers appear here only in constrained dynamics.
- MR says Lagrangian is effective for "three or fewer" DOF and cumbersome beyond — a qualitative judgement, not a hard limit. Don't add complexity orders (O(n), O(n³), O(n⁴)) — none of the material read states them.
- "Linear in θ̈, quadratic in θ̇, trigonometric in θ" is stated for serial chains with revolute joints; prismatic joints give polynomial (not trigonometric) dependence — don't overgeneralize, and don't say "always trigonometric".
- c(θ, θ̇) (a vector) vs C(θ, θ̇) (a matrix with c = Cθ̇): C is not unique in general; the skew-symmetry holds for the Christoffel-based C of Eq. 8.19. Write it that way.
- The ellipsoid pictures (mass/torque ellipsoids, Λ) hold only at zero velocity (MR p. 281).
- MR's RNEA uses twists/wrenches and Ad/ad operators in link frames; Featherstone's slides use spatial vectors with ×*. They are the same algorithm in different notation; don't mix symbols within one equation. Use the slide form as the display equation (simpler) and say MR states the same two-pass structure.
- Gravity-as-base-acceleration: the a_i computed are then not true accelerations (Featherstone note on slide 55).
- Energy conservation: necessary but not sufficient; integrator drift is not a model bug (program parts 5–6). Do not claim the semi-implicit Euler used here is symplectic.
- Friction, gearing and flexibility are only summarized; the 2R example has none of them. Real arms need identified parameters; we read no system-identification source.
- Do not cite the 2008 Featherstone book or the 1983 paper as read; their years come from MR's bibliography.

## Correction by the main session (2026-12-03): canonical output is numpy 1.26.4
CI runs article code with numpy==1.26.4. Under 1.26.4 the agreement residuals are 1.8e-14 N m (point-mass Newton) and 6.3e-09 N m (Christoffel from M), instead of 1.4e-14 and 7.0e-09 from the first numpy 2.5.5 run (kept as `example.stdout.numpy2.txt`). Quote the 1.26.4 values from `example.stdout.txt`, or better, describe them as agreement to about 1e-14 and 1e-8.
