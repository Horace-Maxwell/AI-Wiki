# locomotion — research fact sheet (batch 016)

Catalogue: `locomotion|机器人运动控制|Robot locomotion` (robotics volume, `src/data/catalogue.txt` line 795).
Researched 2026-12-03 by a Claude research subagent. Fact cutoff 2026-09-04. Sources: Tedrake's *Underactuated Robotics* course notes, chapters 4 and 5, pinned to GitHub commit 1e1402f (2024-11-11; the last commit touching these chapters before the cutoff); Pratt, Carff, Drakunov & Goswami, Humanoids 2006.

## Scope

**This article answers:** why walking and running robots are hard to control, and which simple models engineers use to reason about balance and gait. It covers: legged robots as underactuated systems that act through intermittent, push-only, friction-limited contact (hybrid dynamics); gaits as limit cycles and their stability through Poincaré (return) maps; passive dynamic walking and the rimless wheel (return map, fixed points, slope); the compass gait and SLIP running model (brief); Raibert's hoppers (history, brief); for humanoids on flat ground: centre of pressure (CoP), zero-moment point (ZMP), the ZMP/linear-inverted-pendulum equation, friction and CoP limits on centre-of-mass (CoM) acceleration; the ZMP planning pipeline (footsteps → CoM → joints) and its costs; centroidal dynamics (exact, pointer level); capture points and push recovery (when and where to step) using the linear inverted pendulum (LIP) and its orbital energy.

**Belongs to neighbours (name, do not cover in depth):**
- [robot-dynamics](/en/wiki/robot-dynamics/) (published) — equations of motion, mass matrix; reused.
- [differential-equations](/en/wiki/differential-equations/), [eigenvalues](/en/wiki/eigenvalues/) (published) — ODE solutions, eigenvalue stability tests.
- [lqr](/en/wiki/lqr/), [model-predictive-control](/en/wiki/model-predictive-control/), [optimal-control](/en/wiki/optimal-control/), [trajectory-optimization](/en/wiki/trajectory-optimization/) (published) — the controllers and planners used on top of the simple models (Drake's ZMP planner, whole-body QP control). Pointers only.
- `sim-to-real`, `domain-randomization` (batch) — learned locomotion controllers; one sentence, no performance claims.
- `manipulation` (batch) — the other contact-rich problem; Tedrake treats contact as central to both.
- Wheeled mobile robots (nonholonomic kinematics) — out of scope; the catalogue has no separate topic, mention in one line at most.
- ZMP preview control (Kajita et al. 2003), Raibert's book, whole-body control, footstep planning by mixed-integer optimisation — name only; not read (Tedrake's sections on the last two are "coming soon").

## Kind and level

- kind: `concept`
- level: `intermediate`

## Sources actually read

| id | what |
|---|---|
| `tedrake-underactuated-simple-legs-2024-scoped-016` (new) | R. Tedrake, *Underactuated Robotics*, Ch. 4 "Simple Models of Walking and Running" (© 2024 working notes), HTML source `book/simple_legs.html` at GitHub commit 1e1402f (2024-11-11), tags stripped; no page numbers, located by section heading. Read: chapter opening; "Limit Cycles" (Van der Pol example skimmed); "Poincaré Maps" (definition, fixed point ↔ periodic orbit, eigenvalue/slope test, staircase method); "Simple Models of Walking" (Collins–Ruina walker, McMahon, McGeer); "The Rimless Wheel" (assumptions, stance dynamics, foot collision, forward simulation, Poincaré map, fixed points and stability, standing still); "The Compass Gait" (model, collision procedure, limit cycle, narrow basin); "The Kneed Walker" (first paragraphs); "Simple Models of Running" (Raibert, Koditschek–Buehler, Full); "The Spring-Loaded Inverted Pendulum (SLIP)" (model and stance/flight dynamics); "SLIP extensions"; "Hopping robots from the MIT Leg Laboratory" headings. Not read: SLIP apex-map and control subsections in detail, compass-gait equations of motion terms, juggling, exercises, notebooks, cited papers. |
| `tedrake-underactuated-humanoids-2024-scoped-016` (new) | Same notes, Ch. 5 "Highly-articulated Legged Robots", `book/humanoids.html` at commit 1e1402f, tags stripped. Read: chapter opening; "A thought experiment" (spacecraft with thrusters); "Robots with (massless) legs"; "Center of pressure (CoP) and Zero-moment point (ZMP)" incl. "The special case of flat terrain", the ZMP derivation aside and the ZMP definition box; "A note about impact dynamics"; "ZMP-based planning" and "Planning trajectories for the center of mass" (text only); "From a CoM plan to a whole-body plan" / "Centroidal dynamics" (spatial momentum, multibody generalisation, centroidal momentum matrix); headings of "Whole-Body Control", "Footstep planning and push recovery", "Beyond ZMP planning" (all "coming soon" with references). Not read: LittleDog example, exercises, notebooks, cited papers (Goswami99, Tedrake15, Koolen12, Orin13, etc.). |
| `pratt-capture-point-humanoids-2006-scoped-016` (new) | J. Pratt, J. Carff, S. Drakunov, A. Goswami, "Capture Point: A Step toward Humanoid Push Recovery", accepted for IEEE-RAS Humanoids 2006 (Genoa, Dec. 2–4); 8-page author PDF at ambarish.com/paper/Pratt_Goswami_Humanoids2006.pdf (PDF created 2006-10-16), pdftotext, PDF page numbers. Read: pp. 1–4 (abstract, §I introduction, §II background, §III when/where to step, §IV Definitions 1–4, §V-A–C equations (1)–(10) incl. LIP eq. (7), orbital energy (8), eigenvectors (9), capture point (10), start of §V-D); §VII simulation results pp. 6–7; §VIII discussion pp. 7–8. Skimmed only: §V-D–F flywheel capture-region derivation and §VI phase portraits pp. 4–6 (equations (11)–(41) not checked). Not read: the cited Kajita–Tanie LIP papers and ref. [14]. |

Tried and **not read**: Kajita et al. 2003 (ZMP preview control, IEEE, no open copy fetched); Raibert, *Legged Robots That Balance* (book). Do not attribute specific results to them except as reported by the sources above.

## Key claims

Abbreviations: T4 = `tedrake-underactuated-simple-legs-2024-scoped-016`; T5 = `tedrake-underactuated-humanoids-2024-scoped-016`; P = `pratt-capture-point-humanoids-2006-scoped-016`.

1. Tedrake calls practical legged locomotion one of robotics' fundamental problems; he attributes much recent progress to hardware (a legged robot must carry its sensors, actuators and power), and says the control systems on these robots are still more heuristic than one might think, need far higher bandwidth and lower latency than human motor control, and still perform worse in challenging environments. [T4, opening]
2. Walking control is underactuated: if a robot cannot pull on the ground, no actuator can accelerate its CoM toward the ground faster than gravity. [T4, opening] On flat ground, push-only normal forces give z̈ ≥ −g. [T5, "The special case of flat terrain"]
3. Contact adds a discrete, combinatorial element: contact forces are nonzero only while bodies touch, so the controller must decide when and where to make contact. Tedrake argues smoothing the contact model does not remove that decision. [T4, opening and footnote]
4. Push recovery is hard because bipedal walking dynamics are high-dimensional, nonlinear and hybrid, and a humanoid is underactuated with friction-limited unilateral contacts with the ground. [P p. 1]
5. For walking, the natural notion of stability is the stability of a periodic cycle (a limit cycle), not of a fixed point. [T4, opening; "Stability of standing still"]
6. A Poincaré (return) map sends the state at one crossing of a surface of section to the state at the next crossing. A fixed point of the map corresponds to a periodic orbit, and the orbit is locally exponentially stable if the map's eigenvalues (excluding the trivial one along the orbit) have magnitude below one; for a 1-D map, the slope at the fixed point must have magnitude below one. The map is often found numerically. [T4, "Poincaré Maps"]
7. Passive dynamic walkers show that gait can emerge from mechanics: the Collins–Ruina 3D walker has no motors or controller, walks down a gentle ramp powered by gravity, and its gait is a stable limit cycle. McMahon proposed an early "ballistic walking" model; McGeer built "passive-dynamic walkers" about a decade later and introduced the rimless wheel as their conceptual model. [T4, "Simple Models of Walking", "The Rimless Wheel"]
8. Rimless wheel assumptions: rigid legs with a point mass at the hip; inelastic, impulsive collisions (angular momentum about the impact point conserved); a non-slipping pin stance foot; instantaneous transfer of support. [T4, "The Rimless Wheel"]
9. In stance the rimless wheel is an inverted pendulum, θ̈ = (g/l) sin θ; it takes a step only if the post-impact speed exceeds ω₁ = √(2(g/l)(1 − cos(γ − α))); each collision multiplies the speed by cos 2α. [T4, "Stance Dynamics", "Foot Collision"]
10. Its step-to-step return map is θ̇⁺ₙ₊₁ = cos 2α · √((θ̇⁺ₙ)² + 4(g/l) sin α sin γ); the fixed points are standing (0) and rolling, ω*_roll = cot 2α · √(4(g/l) sin α sin γ). Simulation shows convergence to rolling from a wide range of initial conditions, otherwise the wheel stops. [T4, "Forward simulation", "Poincaré Map", "Fixed Points and Stability"]
11. Bifurcation in slope γ: for small γ only standing is a fixed point (collision losses are not repaid by gravity); larger γ gives a stable rolling solution where gravity exactly repays collision losses; for γ > α standing becomes unstable because the CoM can no longer lie over the support polygon. [T4, "Fixed Points and Stability"]
12. The compass gait adds a hip joint and a swinging leg with point masses. Its passive limit cycle is far more sensitive to initial conditions than the rimless wheel, and the basin of attraction is a narrow band around the steady trajectory, which makes it hard to realise physically. [T4, "The Compass Gait"]
13. Running history per Tedrake: Marc Raibert's Leg Laboratory (first at CMU, then MIT) built dynamic hopping machines in the early 1980s, so impressive running (hopping) robots appeared before impressive walking robots; the 2D hopper used a three-part controller that decouples hopping height, body attitude and forward speed. [T4, "Simple Models of Running", "Hopping robots from the MIT Leg Laboratory"]
14. The spring-loaded inverted pendulum (SLIP) is a point mass on a massless springy leg (rest length l₀, stiffness k) with separate flight and stance dynamics; touchdown loses no energy, unlike the rimless wheel. Koditschek, Buehler and Full found such models describe running animals from cockroaches to horses; Tedrake reports a dimensionless leg stiffness close to 10 across animals from 0.001 kg to 135 kg. [T4, "Simple Models of Running", "The Spring-Loaded Inverted Pendulum (SLIP)", "SLIP extensions"]
15. For highly articulated robots (humanoids, quadrupeds), simple models dominate estimation, planning and control; they pay off once the robot has enough degrees of freedom to move its feet roughly independently of its body. [T5, opening]
16. Tedrake's analogy: a walking robot with massless legs is a single rigid body with movable "thrusters" (feet) that can push only when touching the ground, within a friction cone, and only at reachable places — constraints that make planning non-convex and partly discrete, while the body's own dynamics stay simple. [T5, "A thought experiment", "Robots with (massless) legs"]
17. On flat ground with Coulomb friction, |ẍ| ≤ µ(z̈ + g); at constant CoM height, |ẍ| ≤ µg. [T5, "The special case of flat terrain"]
18. The centre of pressure is the normal-force-weighted average of contact points; it must lie in the convex hull of the ground contacts. Moment balance gives (mz̈ + mg)(x_cp − x) = (z_cp − z)mẍ − Iθ̈; with z̈ = θ̈ = 0 this becomes the "ZMP equation" ẍ = g(x − x_cp)/(z − z_cp), so the CoP and the CoM acceleration determine each other, and the relation is affine when the CoM height is constant. [T5, "The special case of flat terrain"]
19. A zero-moment point is a point about which the total external spatial force has zero moment; on flat terrain, "the ZMP" is the unique such point on the ground, and it equals the CoP. Tedrake notes the ZMP is surrounded by confusion because people define it in slightly different ways. [T5, "An aside: Zero-moment point derivation", ZMP definition]
20. Many humanoids keep the CoM at constant vertical velocity and minimise angular momentum about it; then a swing foot landing roughly below the CoM dissipates no energy even with a stiff leg — the usual justification for ignoring impacts in humanoid CoM reasoning. [T5, "A note about impact dynamics"]
21. A common pipeline plans footsteps first, then the CoM motion, then joint motions; it began with ZMP walkers such as Honda's ASIMO. The decomposition makes footstep plans conservative and kinematic, and CoM planning cannot account for joint position or effort limits, but it greatly simplifies planning. [T5, "ZMP-based planning"]
22. Tedrake's group used a ZMP planner (in Drake as ZmpPlanner) in the DARPA Robotics Challenge; it returns a nominal CoM trajectory and a feedback policy on CoM position and velocity. [T5, "Planning trajectories for the center of mass"]
23. Centroidal dynamics are exact, not an approximation: the rate of change of the whole robot's spatial momentum about its CoM, A(q)q̈ + Ȧ(q, q̇)q̇, equals the sum of external spatial forces; A(q) is the centroidal momentum matrix. The simplification comes from not yet imposing limb and actuator constraints. [T5, "Centroidal dynamics", "Generalization to multibody"]
24. People recovering from pushes shift the CoP within the foot, generate angular momentum (lunging, "windmilling" the arms), or take a step, roughly in that order as the push grows. [P p. 1]
25. A Capture Point is a ground point where the robot can step (or place its CoP) to come to a complete stop — reach a state of zero kinetic energy that can be held; the Capture Region is the set of all Capture Points. [P p. 1; Definitions 1–4, p. 3]
26. When and where to step: if a Capture Point lies in the base of support (convex hull of the foot contacts) the robot can stop without stepping; otherwise it must step so that its base of support reaches the Capture Region; if the whole region is outside the swing foot's reach it cannot stop in one step. [P §III p. 2]
27. In the linear inverted pendulum model (credited by Pratt et al. to Kajita and Tanie), the body is a point mass kept at constant height z₀ on a massless, variable-length leg, giving ẍ = (g/z₀)x with x measured from the foot. [P pp. 1–3, eq. (7)]
28. The LIP has a conserved "orbital energy" E = ½ẋ² − (g/2z₀)x²: E > 0 carries the CoM over the foot, E < 0 makes it stop and reverse, E = 0 brings it to rest over the foot. The E = 0 lines ẋ = ±x√(g/z₀) are the stable and unstable eigenvectors of a saddle. [P p. 3, eqs. (8)–(9)]
29. Stepping so that the new foot is ẋ√(z₀/g) ahead of the CoM puts the state on the stable eigenvector (zero orbital energy); for the LIP this Capture Point is unique and closed-form, eq. (10). Adding a flywheel (angular momentum) enlarges it into a Capture Region. [P pp. 1, 4, eq. (10)]
30. Pratt et al.'s equations are exact for their simplified model; how well they work on a real 3-D humanoid with distributed mass and varying height "needs to be determined". They argue errors about the size of a foot can be absorbed by moving the CoP, or cost an extra step or two. In their 4-DOF planar simulation the robot stopped with orbital energy near zero (to three decimal places). [P §VII–VIII pp. 6–8]

## Equations (identical in both languages)

ZMP / CoP relation and the constant-height case (Tedrake):
$$(m\ddot z+mg)(x_{cp}-x)=(z_{cp}-z)\,m\ddot x-I\ddot\theta,\qquad \ddot x=g\,\frac{x-x_{cp}}{z-z_{cp}}$$
Linear inverted pendulum with CoP p, natural frequency ω (example's notation; Pratt's eq. (7) is the case p = 0):
$$\ddot x=\omega^{2}(x-p),\qquad \omega=\sqrt{g/z_0}$$
Orbital energy (Pratt eq. (8), x measured from the CoP):
$$E=\tfrac12\dot x^{2}-\frac{g}{2z_0}(x-p)^{2}$$
Capture point (Pratt eq. (10) written as a ground position):
$$\xi=x+\dot x\sqrt{z_0/g}=x+\frac{\dot x}{\omega},\qquad \dot\xi=\omega(\xi-p)$$
Rimless-wheel return map and rolling fixed point (Tedrake):
$$\dot\theta^{+}_{n+1}=\cos 2\alpha\,\sqrt{(\dot\theta^{+}_{n})^{2}+4\frac{g}{l}\sin\alpha\sin\gamma},\qquad \omega^{*}_{roll}=\cot 2\alpha\,\sqrt{4\frac{g}{l}\sin\alpha\sin\gamma}$$
Friction limit on flat ground (Tedrake):
$$|\ddot x|\le\mu(\ddot z+g)$$

Symbols: x, z CoM horizontal position and height; x_cp, z_cp centre of pressure (= ZMP on flat ground); m mass; I, θ body inertia and pitch angle; g gravity; z₀ constant CoM height; p CoP position; ω LIP natural frequency (1/s); E orbital energy; ξ capture point; ẋ CoM velocity; θ̇⁺ₙ rimless-wheel angular speed just after the n-th impact; α half the angle between spokes; γ slope angle; l leg length; µ friction coefficient.

Notes for the writer: ξ̇ = ω(ξ − p) follows directly from the LIP equation (our derivation, not printed in the sources). It says the capture point moves away from the CoP exponentially; this is the reason "step to the capture point" works. In the literature ξ is also called the "instantaneous capture point" or "divergent component of motion" — our sources do not use those terms, so do not introduce them as sourced.

## Worked example (`example.py`, output in `example.stdout.txt`)

Original synthetic calculations, numpy only, no randomness, ~0.1 s, identical output under numpy 1.26.4 and 2.x. Exact closed-form LIP solution x(t) = p + (x₀ − p)cosh ωt + (ẋ₀/ω) sinh ωt. Made-up robot: z₀ = 0.80 m, g = 9.81 m/s², foot from heel −0.05 m to toe +0.15 m relative to the ankle.

1. **LIP constants:** ω = 3.5018 1/s; time constant 1/ω = 0.2856 s; the capture-point offset from the CoP doubles every ln 2/ω = 0.1979 s.
2. **Small push** (CoM over ankle, ẋ₀ = 0.3 m/s): capture point 0.0857 m, inside the foot → no step needed. Holding the CoP at the capture point: after 2 s, x = 0.0856 m, v = 0.00027 m/s (comes to rest); orbital energy about that CoP is zero.
3. **Large push** (ẋ₀ = 0.7 m/s): capture point 0.1999 m, beyond the toe (0.15 m) → must step. With the CoP pushed to the toe during a 0.30 s swing: at the step x = 0.1601 m, v = 0.4641 m/s, capture point 0.2927 m (moved +0.0928 m; matches (ξ₀ − toe)e^{ωT} + toe = 0.2927). Stepping so the new CoP is at 0.2927 m: orbital energy zero; 2 s later x = 0.2925 m, v = 0.00042 m/s. Stepping 3 cm short: 1 s later x = 0.7567 m, v = 1.7550 m/s (still diverging).
4. **CoP limits on acceleration** (CoM at x = 0): CoP at toe → ẍ = −1.8394 m/s²; at heel → +0.6131 m/s². Friction limit with µ = 0.6: 5.8860 m/s², not binding here.
5. **Rimless wheel** (Tedrake's parameters m = 1, l = 1, g = 9.8, α = π/8, γ = 0.08): ω₁ = 0.9749 rad/s; rolling fixed point 1.0949 rad/s (P(ω*) = ω* to 1e-12); slope at the fixed point 0.5000 = cos²2α, so deviations roughly halve each step. Iterates: from 1.0 → 1.0485, 1.0720, 1.0835, 1.0892, 1.0921, 1.0935, 1.0942, 1.0945; from 2.0 → 1.6123, 1.3781, 1.2446, 1.1721, 1.1342, 1.1147, 1.1049, 1.0999; from 3.0 → 2.2582, 1.7746, 1.4744, 1.2986, 1.2011, 1.1492, 1.1224, 1.1087. A start of 0.9 rad/s < ω₁ cannot vault over the stance leg (other map branches not simulated).

The slope cos²2α is our derivation: at the fixed point √(ω*² + K) = ω*/cos 2α, so dP/dω = cos 2α · ω*/(ω*/cos 2α) = cos²2α. It is not printed in Tedrake.

## Exercises (with worked answers)

1. **Understanding.** Why is a walking robot called underactuated even if every joint has a strong motor, and why is a steady gait analysed as a limit cycle rather than a fixed point?
   *Answer:* The ground can only push, so ground forces cannot pull the CoM down faster than gravity (z̈ ≥ −g), and horizontal force is limited by friction, |ẍ| ≤ µ(z̈ + g) (T4 opening; T5 flat terrain). The body's position is never directly commanded; it moves only through contact forces, which exist only when a foot touches (P p. 1 calls the contacts unilateral and friction-limited). A walking gait repeats but never stands still, so the relevant object is a periodic orbit; its stability is checked as the stability of a fixed point of the step-to-step Poincaré map (T4).

2. **Hand calculation.** Robot with z₀ = 0.80 m, g = 9.81 m/s², foot from −0.05 m to +0.15 m about the ankle, CoM over the ankle. (a) Compute ω and the capture point for ẋ = 0.3 m/s and ẋ = 0.7 m/s; must the robot step? (b) For the rimless wheel with α = π/8, γ = 0.08, l = 1, g = 9.8, compute ω*_roll and the slope of the return map there.
   *Answer:* (a) ω = √(9.81/0.80) = √12.2625 = 3.5018 1/s. ξ = ẋ/ω: 0.3/3.5018 = 0.0857 m (inside the foot, no step); 0.7/3.5018 = 0.1999 m (beyond the toe at 0.15 m, step needed) (P §III, eq. (10)). (b) 4(g/l) sin α sin γ = 39.2 × 0.38268 × 0.07991 = 1.1988; √ = 1.0949; cot(π/4) = 1, so ω*_roll = 1.0949 rad/s (T4). Slope = cos²(π/4) = 0.5 < 1, so the rolling gait is locally stable and deviations halve each step. Matches the printed 1.0949 and 0.5000.

3. **Boundary / counterexample.** A colleague says: "The ZMP is inside the foot, so the robot is stable." Give two reasons this is not enough, using the sources and the example.
   *Answer:* (i) The CoP always lies inside the convex hull of the contacts by definition (T5), so "ZMP inside the foot" only says the contact model is consistent; it does not say the CoM motion will stay recoverable. In the example the CoP sits at the toe, inside the foot, during the large push, yet the capture point keeps moving outward (0.1999 → 0.2927 m in 0.30 s) and the robot must step. (ii) The ZMP equation assumes z̈ = θ̈ = 0 (or small changes in vertical and angular momentum) and flat terrain (T5); with large angular momentum, as in Pratt's flywheel lunges, or on uneven ground, the simple relation no longer holds. Tedrake also puts "stability" in quotes for the ZMP metric and warns that definitions of the ZMP differ.

4. **Transfer / method choice.** Which model would you reach for in each case: (a) deciding where a humanoid should step after an unexpected shove; (b) explaining why a toy walker settles into a steady gait down a ramp; (c) designing a running gait for a one-legged hopper; (d) planning a humanoid's CoM motion across known footholds on flat ground?
   *Answer:* (a) LIP capture point: step near ξ = x + ẋ/ω, ideally within a foot length so CoP modulation absorbs the error (P §III, §VIII). (b) Passive-dynamic models — rimless wheel or compass gait — analysed through a Poincaré return map; a fixed point with slope magnitude below 1 explains convergence (T4). (c) SLIP, with apex-to-apex analysis; Raibert's hopper controller decoupled height, attitude and speed (T4). (d) ZMP planning: footsteps first, then a CoM trajectory keeping the ZMP inside the support polygon, then whole-body joint motions, accepting conservative plans (T5). Pointers: `model-predictive-control`, `trajectory-optimization`.

## Chinese terminology

| English | Chinese | note |
|---|---|---|
| robot locomotion | 机器人运动控制 | catalogue |
| legged robot / biped / quadruped / humanoid | 足式机器人 / 双足机器人 / 四足机器人 / 人形机器人 | new |
| gait / walking / running / hopping | 步态 / 行走 / 奔跑 / 跳跃 | |
| underactuated | 欠驱动 | existing usage |
| unilateral contact | 单边接触 | |
| hybrid system / impact | 混合系统 / 冲击（碰撞） | existing usage |
| limit cycle | 极限环 | new |
| Poincaré map (return map) / surface of section | 庞加莱映射（回归映射）/ 截面 | new |
| fixed point / basin of attraction | 不动点 / 吸引域 | |
| passive dynamic walker | 被动动力学行走器 | new |
| rimless wheel | 无缘轮 | new; gloss "只有辐条、没有轮缘的轮子" |
| compass gait | 圆规步态模型 | new |
| spring-loaded inverted pendulum (SLIP) | 弹簧负载倒立摆（SLIP） | new |
| centre of mass (CoM) | 质心 | existing usage |
| centre of pressure (CoP) | 压力中心 | new |
| zero-moment point (ZMP) | 零力矩点（ZMP） | new |
| support polygon / base of support | 支撑多边形 / 支撑区域 | |
| linear inverted pendulum (LIP) | 线性倒立摆（LIP） | new |
| orbital energy | 轨道能量 | new |
| capture point / capture region | 捕获点 / 捕获区域 | new |
| push recovery | 抗推恢复 | new |
| footstep planning | 落脚点规划 | |
| centroidal dynamics / centroidal momentum matrix | 质心动力学 / 质心动量矩阵 | new |
| spatial momentum | 空间动量 | |
| whole-body control | 全身控制 | |
| friction cone | 摩擦锥 | as grasping |
| natural frequency / time constant | 固有频率 / 时间常数 | |

## Pitfalls for the writer

- **The ZMP being inside the support polygon is not a stability guarantee.** The CoP is inside the convex hull by definition; ZMP planning uses it as a constraint on CoM motion (T5). Tedrake himself writes the ZMP "Stability" metric with quotes. Do not say "ZMP inside foot = robot will not fall".
- **ZMP = CoP only on flat terrain** and the simple ZMP equation needs z̈ ≈ 0 and θ̈ ≈ 0 (T5).
- **Capture point is model-specific.** It is unique and closed-form for the LIP; real robots need approximations (P §VIII). Say "for the LIP model".
- **Sign/position convention:** Pratt's x is measured from the stance foot; the example writes ξ = x + ẋ/ω in ground coordinates. Keep one convention per paragraph.
- **The rimless-wheel slope cos²2α and ξ̇ = ω(ξ − p)** are our derivations; present them as such.
- **Learned locomotion:** neither source covers RL controllers; mention only as a pointer to `sim-to-real` / `domain-randomization` without results.
- **Hardware/company claims:** Tedrake mentions Boston Dynamics' hardware progress and Honda's ASIMO as the ZMP-walker origin; do not add product details, dates or other companies.
- **Kajita preview control, Raibert's book and mixed-integer footstep planning were not read**; do not describe their methods. Pratt et al. credit the LIP model to Kajita and Tanie — attribute through Pratt.
- **Tedrake's notes are 2024 working notes**; some sections ("Whole-Body Control", footstep planning) are "coming soon" — do not cite content from them.
- **The dimensionless stiffness "close to 10"** is Tedrake's report of Koditschek et al.; attribute it.
- **The example's robot, foot size, push speeds and swing time are synthetic**; results are properties of the LIP model, not of a real humanoid.
- "Locomotion" in the catalogue is general; the sources and article focus on legged locomotion. Say so in the scope sentence.
