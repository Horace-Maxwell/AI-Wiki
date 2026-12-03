# robotics-overview — fact sheet (research subagent, batch 016)

Catalogue title: 机器人学习问题 / Robot learning problems. Fact cutoff 2026-09-04. Sources accessed 2026-12-03 by downloading the three open PDFs and reading `pdftotext` output of the pages listed in `data.json` → `sourceChecks`.

Source tags: `[mr]` = modern-robotics-preprint-2017-scoped-016 (Lynch & Park, *Modern Robotics*, May 2017 preprint; printed page numbers). `[kroemer]` = kroemer-niekum-konidaris-jmlr2021-scoped-016 (Kroemer, Niekum, Konidaris, "A Review of Robot Learning for Manipulation", JMLR 22, 2021, CC-BY 4.0; journal page numbers). `[kober]` = kober-bagnell-peters-rl-robotics-2013-scoped-016 (Kober, Bagnell, Peters, "Reinforcement Learning in Robotics: A Survey", IJRR 2013, author copy hosted by CMU RI; page numbers of that copy).

## Scope

This is the entry page and map for the robotics cluster. It should answer: what makes a problem a *robot* problem (a physical mechanism with actuators and sensors that must move in the world); the classical stack of mechanics, planning and control and where learning plugs into it; how robot learning is formalised (MDP, POMDP, task family with context); and the recurring difficulties (high dimensionality, costly real-world samples, model error, reward specification, delays, safety). It should **name** the following catalogue topics and send readers there rather than explaining them:

- Geometry and mechanics: `rigid-transformations`, `robot-kinematics`, `inverse-kinematics`, `robot-dynamics`.
- Control: `pid-control`, `optimal-control`, `lqr`, `model-predictive-control`, `trajectory-optimization`, `visual-servoing`.
- Estimation and mapping: `state-estimation`, `kalman-filter`, `extended-kalman-filter`, `particle-filter`, `localization`, `slam`, `occupancy-maps`, `sensor-fusion`.
- Planning: `rrt`, `probabilistic-roadmaps` (and classical AI planning such as `classical-planning`).
- Interaction: `grasping`, `manipulation`, `locomotion`.
- Robot learning: `sim-to-real`, `domain-randomization`, `behavior-cloning`, `dagger`, `diffusion-policy`, `vision-language-action`, `robot-datasets`, `teleoperation`.
- Practice: `embodied-evaluation`, `human-robot-interaction`, `robot-safety`.
- Already written background to link: `reinforcement-learning`, `markov-decision-processes`, `imitation-learning`, `hierarchical-rl`, `model-based-rl`, `safe-rl`, `shakey`, `embodied-cognition-history`, `intelligent-agents`.

Do not explain kinematics formulas, Kalman updates, RRT, PID tuning etc. here; one sentence each at most.

## Kind and level

`concept`; level `beginner`.

## Key claims

1. Modern Robotics treats a robot mechanism as rigid bodies (links) connected by joints, with joint actuation (typically electric motors) making the robot move and exert forces; links can form an open serial chain or closed loops (e.g. a Stewart–Gough platform), and in closed chains only some joints may be actuated. [mr ch. 1 p. 1, Fig. 1.1]
2. Actuators may be electric (DC/AC, stepper, shape-memory alloy) or pneumatic/hydraulic; because motors give low torque at high speed, transmissions (gears, cables, belts, chains) reduce speed and amplify torque, ideally with low backlash. [mr ch. 1 pp. 1–2]
3. Robots sense joint motion with encoders, potentiometers or resolvers (and sometimes tachometers), forces with force–torque sensors, and objects or their own location with cameras, RGB-D cameras, laser range finders and acoustic sensors. [mr ch. 1 p. 2]
4. Lynch and Park state that robotics often includes AI and perception, but the essential feature of any robot is that it moves in the physical world. [mr ch. 1 pp. 2–3]
5. The configuration is the position of every point of the robot; the number of degrees of freedom equals the dimension of the configuration space — 3 for a planar rigid body and 6 for a spatial one; the task space is the space of end-effector positions and orientations, and the workspace is the reachable subset. [mr ch. 1 pp. 3–4 (preview of ch. 2)]
6. Forward kinematics maps joint positions to the end-effector frame and is unique for open chains; inverse kinematics may have multiple solutions or none; the Jacobian relates joint velocities to end-effector twists and loses rank at singularities. [mr ch. 1 pp. 5–6 (preview of chs. 4–6)]
7. Dynamics relates joint forces/torques to motion through second-order ODEs; forward dynamics computes accelerations from torques, inverse dynamics computes torques for desired accelerations (Lagrangian or recursive Newton–Euler formulations). [mr ch. 1 pp. 6–7 (preview of ch. 8)]
8. A trajectory is a path (geometric sequence of configurations) plus a time scaling; motion planning finds collision-free motion respecting joint and actuator limits, and Modern Robotics says no single planner fits all problems (grid, sampling and potential-field methods). [mr ch. 1 pp. 7–8 (preview of chs. 9–10)]
9. Robot control converts a task specification into actuator forces/torques via motion, force, hybrid motion–force or impedance control; a robot cannot independently control motion and force in the same direction. [mr ch. 1 pp. 8–9 (preview of ch. 11)]
10. Because dynamic models need mass and inertia data that may be unavailable and still miss friction, elasticity, backlash and hysteresis, most practical schemes rely on feedback control, often combined with approximate models (computed torque). [mr ch. 1 p. 9]
11. Manipulation requires modelling contact constraints and frictional forces (form and force closure grasps, pushing); wheeled mobile robots add nonholonomic no-slip constraints. [mr ch. 1 pp. 9–10 (preview of chs. 12–13)]
12. Kroemer et al. argue learning will be central to autonomous manipulation because the real world has too much variation for a robot to have accurate models of its environment, objects and skills in advance. [kroemer abstract, §1 pp. 1–2]
13. Robot learning problems can typically be formulated as MDPs (S, A, R, T, γ) with continuous states S ⊆ ℝⁿ and actions A ⊆ ℝᵐ; the goal is a policy maximising expected discounted return. [kroemer §3 p. 6]
14. Kroemer et al. note that a POMDP is a more accurate description of most robot learning problems, but POMDPs are hard to solve in the learning setting, so their use was uncommon. [kroemer §3 footnote 1, p. 6]
15. Because generalisation is central, they model manipulation as a task family: a distribution P(M) over MDPs sharing the robot's action space, each with its own state space, transition and reward; reward Rᵢ = Gᵢ − C splits into a task goal Gᵢ and a family-wide background cost C; state Sᵢ = Sᵣ × Sₑᵢ splits robot and environment state (often factored into objects). [kroemer §3 pp. 6–8]
16. A context vector τᵢ carries task information that does not change during execution (e.g. object colour, shape, a door's mass) and lets policies adapt across the family. [kroemer §3 p. 8]
17. Higher-level skills are commonly modelled as options o = (I_o, β_o, π_o): initiation set, termination condition, option policy. [kroemer §3 p. 7]
18. Manipulation is typically underactuated (objects add state variables but no actuators) and hybrid: dynamics are continuous within modes and switch when contacts are made or broken, so small state changes can change outcomes discontinuously. [kroemer §2.2 p. 4; §3 p. 7]
19. Kroemer et al. sort manipulation learning into five problem types: learning state representations, transition models, motor-skill policies, skill preconditions and effects, and compositional/hierarchical task structure. [kroemer §3 pp. 8–9, Fig. 3]
20. Interactive perception — acting to reveal latent properties (e.g. pulling a door to verify it is locked) — can supply labels for self-supervised learning. [kroemer §2.3 p. 4]
21. Their concluding list of open challenges includes integrating learning into complete control systems, safe learning with guarantees, multimodal sensing, better exploration, transfer across very different task families, and far better sample efficiency without hand-tuned hyper-parameters. [kroemer §9 pp. 44–45]
22. In robot RL the designer supplies a scalar objective instead of the solution; in Kober et al.'s table-tennis example the state includes ball position/velocity and joint positions/velocities, and actions may be motor torques or desired accelerations sent to an inverse-dynamics controller. [kober §1 pp. 2–3]
23. Kober et al. contrast RL with supervised learning (labelled correct predictions) and imitation learning (demonstrations of a good strategy). [kober §1.1 p. 3]
24. Curse of dimensionality: with 10 levels per dimension a state space has 10ⁿ cells; their ball-paddling example has 2 × (7 + 3) = 20 state dimensions (7 joints plus 3-D ball, positions and velocities) and 7-dimensional continuous actions; hierarchical decomposition and options are standard remedies. [kober §3.1 pp. 22–24, Fig. 3]
25. Curse of real-world samples: hardware is expensive and wears out, exploration must be safe, episodes cannot be sped up, resets often need humans, dynamics drift with temperature and wear, and conditions are hard to reproduce, so limiting real interaction time matters more than computation. [kober §3.2 pp. 24–25]
26. Robots are controlled at fixed sampling rates (they give 500 Hz–3 kHz); sensing and actuation delays break the usual Markov assumption, and adding recent actions to the state restores it at the cost of more dimensions. [kober §3.2 p. 25]
27. Curse of under-modelling: small simulator errors accumulate so policies trained in simulation may not transfer; transfer tends to work for self-stabilising tasks and fails more for unstable ones such as pole balancing. [kober §3.3 pp. 25–26]
28. Curse of goal specification: sparse success-only rewards may almost never be observed, so reward shaping adds intermediate terms; learners also exploit rewards in unintended ways (e.g. a ball-paddling reward on height leads to holding the ball on the racket). [kober §3.4 pp. 26–27]

## Equations

MDP and objective (Kroemer §3):
$$\mathcal{M}=(S,A,R,T,\gamma),\qquad \pi^*=\arg\max_\pi\ \mathbb{E}_\pi\Bigl[\sum_{t=0}^{\infty}\gamma^t r_t\Bigr]$$
S ⊆ ℝⁿ states, A ⊆ ℝᵐ actions, R(s, a, s′) reward, T(s′ | s, a) transition distribution, γ ∈ [0, 1] discount.

Task family (Kroemer §3):
$$M_i\sim P(M),\quad M_i=(S_i,A,R_i,T_i,\gamma,\tau_i),\quad S_i=S_r\times S_{e_i},\quad R_i=G_i-C$$

Grid growth (Kober §3.1):
$$|S_{\text{grid}}|=10^{n}$$

(Write the expectation explicitly; Kroemer's text writes the return without an expectation. Present it as "the expected discounted return".)

## Worked example (`example.py`)

Original deterministic toy, labelled synthetic: a 1-D block that must slide from x = 0 to x = 1 within 3 s (dt = 0.01, semi-implicit Euler). "Success" = |x − 1| < 0.02 and |v| < 0.05 at t = 3 s. It illustrates claims 10, 15–16, 25–27 and 24 in miniature; it is not robot learning and no learning algorithm is run.

1. Task family: four tasks (mass, viscous friction) = (0.5, 0), (1, 0), (2, 0), (1, 0.3).
   - **Open-loop bang-bang plan** computed for the designer's model (1 kg, no friction): final x = **+2.000 FAIL, +1.000 ok, +0.500 FAIL, +0.648 FAIL** — perfect only on the task it was designed for.
   - **PD feedback, fixed gains** (F = 6(1 − x) − 5v): **+0.981 ok, +0.992 ok, +1.030 FAIL, +0.986 ok** — robust to mass halving and unmodelled friction, but too slow/overshooting for the 2 kg task within 3 s.
   - **PD with gains scaled by the known mass (context)**: **+0.992 ok** for all three masses, +0.986 ok with friction — using task context makes one policy fit the family.
2. Delay (m = 1, c = 0, controller sees state d steps old): 0, 100, 150 ms → ok (x ≈ 0.991–0.992); **200 ms → x = +1.000, v = −0.070, FAIL** (still oscillating at 3 s); **300 ms → x = +0.188, v = +3.405, FAIL**. Separately checked with a 12-s horizon (not printed by example.py): 200 ms settles (x = 1.000, v = 0.000), 300 ms diverges (x ≈ −9.2) — so 200 ms is slow but stable, 300 ms is unstable. The writer may say "at 200 ms the response misses the 3-s deadline; at 300 ms it diverges".
3. Grid sizes with 10 cells per dimension: 1 → 10; 3 → 1,000; 6 → 1,000,000; 20 → 10²⁰ = 100,000,000,000,000,000,000.

## Exercises

1. **Understanding.** Why do Kroemer et al. model manipulation as a task family rather than a single MDP, and what role does the context vector play? *Answer:* A deployed robot meets many variants (different doors, each vegetable slice); learning one policy per MDP would not generalise. A distribution P(M) over MDPs sharing the action space captures this, and the context τᵢ holds fixed per-task information (mass, shape) that the policy can condition on. In the toy, scaling PD gains by the known mass is a hand-written context-conditioned policy and succeeds on all three masses, while fixed gains fail on 2 kg.
2. **Hand calculation.** A 6-joint arm pushes one rigid object on a table, observed by its planar pose (x, y, yaw). State = joint angles and velocities plus object pose and velocity. How many state dimensions, and how many cells with 10 levels each? Compare with Kober et al.'s 20. *Answer:* 2 × (6 + 3) = 18 dimensions; 10¹⁸ cells. Kober's paddling example is 2 × (7 + 3) = 20 → 10²⁰. Both are far beyond tabular methods, hence function approximation, options and hierarchical decomposition.
3. **Boundary / evidence judgment.** A team shows a video of a policy that succeeds 100% of the time in the lab setup it was tuned on. What does the toy's open-loop result say about this evidence? *Answer:* The open-loop plan hits x = 1.000 exactly on its design task yet fails on the other three tasks (x = 2.000, 0.500, 0.648). Success on one task instance is not evidence across the task family; evaluation needs varied masses/objects/conditions (see `embodied-evaluation`). Likewise the 200 ms delay case "fails" only because of the 3-s deadline — the evaluation horizon and success threshold change the verdict.
4. **Boundary.** Kober et al. say adding recent actions to the state restores the Markov property under delays. Why is this not free? *Answer:* Each extra action adds m dimensions; a 7-joint arm with a 5-step delay adds 35 dimensions, worsening the curse of dimensionality (claim 24, 26). Longer time steps are the alternative but reduce control precision.
5. **Transfer / method choice.** A warehouse arm must pick varied boxed goods from a shelf. Which parts would you take from classical robotics and which would you learn? *Answer:* With a known arm model, forward/inverse kinematics, dynamics-based control and collision-free planning (`robot-kinematics`, `inverse-kinematics`, `robot-dynamics`, `pid-control`, `rrt`) are reliable and need no data. The variation lives in perception and contact: object pose estimation, grasp selection and failure detection are natural places for learning (`grasping`, `behavior-cloning` from `teleoperation` data), with `sim-to-real` and `domain-randomization` if training in simulation, and `robot-safety` limits around any learned component. This matches Kroemer et al.'s open challenge of integrating learning into complete control systems.

## Chinese terminology

| English | Chinese |
|---|---|
| robot learning | 机器人学习 |
| mechanism / link / joint | 机构 / 连杆 / 关节 |
| revolute / prismatic joint | 转动关节 / 移动关节 |
| open chain / closed chain | 开链 / 闭链 |
| actuator | 执行器 |
| transmission / backlash | 传动装置 / 齿隙（回差） |
| encoder | 编码器 |
| force–torque sensor | 力/力矩传感器 |
| RGB-D camera, laser range finder | RGB-D 相机、激光测距仪 |
| configuration / configuration space | 位形 / 位形空间 |
| degrees of freedom (dof) | 自由度 |
| end-effector | 末端执行器 |
| task space / workspace | 任务空间 / 工作空间 |
| forward / inverse kinematics | 正运动学 / 逆运动学 |
| Jacobian, singularity | 雅可比矩阵、奇异位形 |
| forward / inverse dynamics | 正动力学 / 逆动力学 |
| trajectory, path, time scaling | 轨迹、路径、时间缩放 |
| motion planning | 运动规划 |
| motion / force / hybrid / impedance control | 运动控制 / 力控制 / 力位混合控制 / 阻抗控制 |
| computed torque control | 计算力矩控制 |
| feedback / feedforward / open loop | 反馈 / 前馈 / 开环 |
| grasp, form closure, force closure | 抓取、形封闭、力封闭 |
| nonholonomic constraint | 非完整约束 |
| underactuated | 欠驱动 |
| hybrid system, mode | 混合系统、模态 |
| Markov decision process (MDP) | 马尔可夫决策过程 |
| partially observable MDP (POMDP) | 部分可观测马尔可夫决策过程 |
| task family | 任务族 |
| context vector | 上下文向量 |
| background cost | 背景代价 |
| option (initiation set, termination condition) | 选项（启动集、终止条件） |
| interactive perception | 交互式感知 |
| self-supervised learning | 自监督学习 |
| curse of dimensionality | 维数灾难 |
| sample efficiency | 样本效率 |
| reward shaping | 奖励塑形 |
| under-modelling | 建模不足 |
| sensing / actuation delay | 感知延迟 / 执行延迟 |
| sim-to-real transfer | 仿真到现实迁移 |
| imitation learning, behaviour cloning | 模仿学习、行为克隆 |

(Checked against existing zh articles: 马尔可夫决策过程, 部分可观测, 自由度, 维数灾难, 前馈, 闭环, 行为克隆, 模仿学习 already in use. 末端执行器 and 奖励塑形 are new; 奖励设计 appears in prior articles for "reward design" — keep 奖励塑形 for "reward shaping" specifically.)

## Pitfalls for the writer

- The catalogue title is "Robot learning problems" but the ID is robotics-overview: cover both the classical stack (briefly, as a map) and the learning formalisation; do not turn it into a deep-learning-only survey.
- Do not cite ISO 8373 or any formal "definition of robot": the standard page could not be fetched (HTTP 403). Use Lynch & Park's working description (claims 1, 4) and say it is theirs.
- Kroemer et al. (2021) and Kober et al. (2013) predate foundation-model robotics; do not attribute claims about vision–language–action models, diffusion policies or large robot datasets to them. Just name those topic IDs.
- "POMDPs are uncommon" is Kroemer et al.'s 2021 observation about the manipulation-learning literature, not a timeless fact.
- The 500 Hz–3 kHz control rates are Kober et al.'s statement (2013); Modern Robotics says "hundreds to a few thousand Hz" (§11.1, read for pid-control). Do not present either as a standard.
- The toy is a 1-D block with hand-written controllers; no learning happens. Present it as an illustration of variation, model error and delay, not as evidence about robot-learning algorithms.
- The 200 ms delay "FAIL" is a deadline miss, not instability (checked with a 12-s run); 300 ms diverges.
- Kober et al.'s author copy page numbers differ from the IJRR print pagination (not checked); cite sections plus "author copy p." locators.
- Do not invent history (e.g. first industrial robot dates); none of these sources give them. Link `shakey` for history instead.
