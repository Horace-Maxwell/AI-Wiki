# robot-safety — research fact sheet (batch 016)

Catalogue: `robot-safety|机器人安全边界|Robot safety boundaries` (robotics volume, `src/data/catalogue.txt` line 808).
Researched 2026-12-03 by a Claude research subagent. Fact cutoff 2026-09-04. Sources are 2007–2021; nothing time-sensitive. No safety standard text (ISO 10218, ISO/TS 15066) was read — see pitfalls.

## Scope

**This article answers:** what "safe" means for a robot that moves near people and learns; how to state safety precisely (a safe set that must stay invariant; hard, probabilistic and soft constraints); how a control barrier function (CBF) turns a safe set into a per-step linear constraint on the command and how a "safety filter" minimally modifies a nominal (possibly learned) command; why the guarantee holds only for the assumed model; what physical collision experiments say about injury (Haddadin et al.'s crash tests: speed matters, clamping matters, reacting after contact is too late for stiff impacts); and how ML-specific accident sources (side effects, reward hacking, scalable oversight, unsafe exploration, distributional shift) map onto robots. The article's "boundary" theme: a safety layer draws a line the task policy may not cross, and every such line rests on assumptions.

**Belongs to neighbours (link, do not re-teach):**
- `safe-rl` (published) — constrained MDPs, expected-cost budgets and their limits; link for CMDP math.
- `model-predictive-control` (published) — constraints and recursive feasibility; predictive safety filters are MPC-based (one sentence).
- `optimal-control`, `lqr`, `constrained-optimization`, `kkt` (published) — the QP and its closed form.
- `sim-to-real`, `domain-randomization` (published) — model mismatch between simulation and reality.
- `human-robot-interaction`, `embodied-evaluation` (this batch, not yet published: inline code) — collaboration design and statistics of safety tests.
- `reward-hacking`, `alignment-problem`, `out-of-distribution` (catalogue, not yet published: inline code) — the general ML versions of Amodei et al.'s problems.
- `robot-dynamics`, `pid-control` (published) — inertia and actuator lag that break the ideal model in the example.

## Kind and level

- kind: `engineering`
- level: `intermediate`

## Sources actually read

| id | what |
|---|---|
| `ames-cbf-2019-scoped-016` | A. D. Ames, S. Coogan, M. Egerstedt, G. Notomista, K. Sreenath, P. Tabuada, "Control Barrier Functions: Theory and Applications", arXiv:1903.11199v1, 27 Mar 2019 (12 pages; a conference tutorial — venue not checked in the PDF). Read via pdftotext: §I and §I-A brief history (pp. 1–2: Lamport's safety/liveness, Nagumo 1940s, Bony/Brezis, barrier certificates, viability theory, first "control barrier function", modern CBFs); §II-A CLFs and §II-B CBFs (p. 3: safe set eq. (5), Definition 1 forward invariance; p. 4: Definition 2 eq. (7), Remarks 3–6, eq. (10), Theorems 2–3); §II-C optimisation-based control (p. 4: CBF-QP, closed form via KKT, CLF-CBF QP with relaxation δ); opening of §III (p. 5) only; §V headings and the stepping-stone (DURUS) and Robotarium paragraphs by keyword (pp. 7–8, 11). NOT read: §III body (Theorem 4 details), §IV exponential CBFs beyond headings, most of §V, references. |
| `brunke-safe-learning-2022-scoped-016` | L. Brunke, M. Greeff, A. W. Hall, Z. Yuan, S. Zhou, J. Panerati, A. P. Schoellig, "Safe Learning in Robotics: From Learning-Based Control to Safe Reinforcement Learning", *Annual Review of Control, Robotics, and Autonomous Systems* (2022); read as arXiv:2108.06266v2, "unofficial version compiled on December 8, 2021" (36 pages), via pdftotext. Read: p. 1 abstract; p. 2 contents and §1 introduction; p. 4 Fig. 2 caption and §2.1 problem statement (system model eq. (1), cost eq. (2)); p. 5 §2.1.3 safety constraints and Safety Levels I–III (eqs. (3)–(5)); pp. 19–20 §3.3.2 constraint-set certification (RPCI safe set, safety filter eq. (16), CBFs eqs. (17)–(18), learning errors can give falsely certified inputs, robust/adaptive/probabilistic remedies); pp. 25–26 §5 open challenges. NOT read: §2.2–§3.3.1 in detail, §3.3.2 HJ reachability and predictive safety filters beyond first sentences, §4 benchmarks (only the safe-control-gym footnote and Fig. 8 caption seen), appendices. |
| `amodei-concrete-problems-2016-scoped-016` | D. Amodei, C. Olah, J. Steinhardt, P. Christiano, J. Schulman, D. Mané, "Concrete Problems in AI Safety", arXiv:1606.06565v2, 25 Jul 2016 (29 pages), via pdftotext. Read: p. 1 abstract and §1; pp. 2–3 §2 overview (accident definition, three categories, five problems, cleaning-robot examples); pp. 14–15 §6 safe exploration (risk-sensitive criteria, demonstrations, simulated exploration, bounded exploration, hard-coded helicopter override). NOT read: §3–§5 and §7 bodies (beyond the p. 4 and p. 7–8 openings seen by keyword), §8–§9, references. |
| `haddadin-crash-testing-2007-scoped-016` | S. Haddadin, A. Albu-Schäffer, G. Hirzinger, "Safety Evaluation of Physical Human-Robot Interaction via Crash-Testing", Robotics: Science and Systems III (RSS 2007); PDF from roboticsproceedings.org/rss03/p28.pdf, 8 pages, via pdftotext. Read: p. 1 abstract and §I (fenced industrial robots; ISO-10218 collaborative conditions as the authors state them; tests at the ADAC crash-test centre at up to 2 m/s; head, neck, chest; sharp edges excluded); p. 2 §II-A AIS table, §II-C HIC definition eq. (1); p. 4 §IV-A head results (Fig. 5 caption, HIC36 below 25 at 2 m/s, 3 ms criterion); p. 6–7 §V evaluation (impact peak 6–10 ms, 2 kN and 35 g; collision detection ≈ 6 ms and 1 ms switch; reaction does not reduce rigid-impact injury; quasistatic loading and clamping; §V-B robot damage; §V-C mass/velocity simulation and saturation, "human runs at 2 m/s into a wall" argument). NOT read: §II-B/D other indices in detail, §III setup, §IV-B/C neck and chest numbers, §VI conclusion, references. |

Not read: ISO 10218-1/-2 (any edition), ISO/TS 15066, Marvel & Norcross 2017 on speed-and-separation monitoring (the PMC copy was blocked by a browser check), Haddadin's later journal papers, Wieland & Allgöwer 2007 and Ames et al. 2014/2017 CBF papers (cited by Ames 2019 as [20], [21]).

## Key claims

Abbreviations: AM = `ames-cbf-2019-scoped-016`; BR = `brunke-safe-learning-2022-scoped-016`; CP = `amodei-concrete-problems-2016-scoped-016`; HA = `haddadin-crash-testing-2007-scoped-016` (all by arXiv/PDF page and section).

**What safety means, formally**
1. Ames et al. trace the notion of safety to Lamport's 1977 work on program correctness: safety means "bad" things do not happen, liveness means "good" things eventually happen; invariance is a safety property, asymptotic stability a liveness property. [AM §I p. 1]
2. A safe set is written as the superlevel set C = {x : h(x) ≥ 0} of a continuously differentiable function h; a closed-loop system is safe with respect to C if C is forward invariant — every trajectory starting in C stays in C. [AM §II-B p. 3, eq. (5), Definition 1]
3. History: Nagumo (1940s) gave necessary and sufficient conditions for invariance (ḣ ≥ 0 on the boundary, with a non-vanishing gradient), rediscovered around the 1970s (Bony, Brezis) and again in the 2000s as barrier certificates for hybrid-system verification; viability theory extended this to control systems. [AM §I-A pp. 1–2]
4. Brunke et al. frame safe learning control as an optimisation with three parts — a system model x_{k+1} = f_k(x_k, u_k, w_k), a cost, and constraints — any of which may be initially unknown. [BR §2.1 p. 4, eqs. (1)–(2), Fig. 2]
5. They define three safety levels: Level III, constraints satisfied at all times (hard); Level II, each constraint satisfied with probability at least p_j (chance constraints); Level I, constraint satisfaction only encouraged, e.g. via penalties or slack ε_j. Input limits are typically hard while state constraints may be soft. [BR §2.1.3 p. 5, eqs. (3)–(5)]
6. Safety guarantees "can only be derived from the assumptions and structure captured by the problem formalization"; and the safety of a learning robot matters both for the final policy and during learning. [BR §1 p. 2]

**Control barrier functions and safety filters**
7. h is a control barrier function for ẋ = f(x) + g(x)u if some extended class-K∞ function α satisfies sup_u [L_f h(x) + L_g h(x) u] ≥ −α(h(x)) for all x; i.e. there is always an input that keeps ḣ from falling faster than −α(h). [AM Definition 2 p. 4, eq. (7)]
8. The set of safe inputs K_cbf(x) = {u : L_f h + L_g h u + α(h) ≥ 0} is defined by an affine inequality in u. [AM eq. (10) p. 4]
9. Theorem: if h is a CBF with non-vanishing gradient on the boundary, any Lipschitz controller with u(x) ∈ K_cbf(x) renders C safe, and C is also asymptotically stable — if noise or modelling error pushes the state outside, such controllers drive it back. [AM Theorem 2 and Remarks 5–6 p. 4]
10. CBFs are also necessary: if some controller keeps a compact C (with regular boundary) invariant, then h restricted to C is a CBF. [AM Theorem 3 p. 4]
11. Safety filter (CBF-QP): given any nominal controller k(x), choose u = argmin ½‖u − k(x)‖² subject to L_f h + L_g h u ≥ −α(h); with no input limits this single-constraint QP has a closed-form min-norm solution (from the KKT conditions). The design goal is "minimally invasive" modification of an existing controller. [AM §II-C p. 4]
12. Stability and safety can be combined in one QP (CLF-CBF QP) where the stability constraint gets a penalised relaxation δ so that safety wins when they conflict. [AM §II-C p. 4]
13. Brunke et al. describe the same idea for learning-based control: a safety filter (or shield) finds the minimal modification of a learned input u_learn that keeps the state in a robust positive control invariant safe set despite all modelled disturbances (eq. (16)); because filter and learner are decoupled, the learner may keep pushing against the constraint and behave sub-optimally. [BR §3.3.2 pp. 19–20]
14. Learning the unknown part of the dynamics improves the CBF constraint estimate, but any learning error "can still lead to applying falsely certified control inputs"; robust bounds give Level III, probabilistic learning gives Level II. [BR §3.3.2 p. 20]
15. Applications reported by Ames et al. include dynamic bipedal walking on stepping stones (DURUS robot) and collision avoidance for multi-robot teams on the Robotarium. [AM §V pp. 7–8, 11]
16. Open challenges named by Brunke et al.: hybrid/contact, time-varying and delayed dynamics; imperfect state estimation (most methods assume the state is measured); scalability (many methods shown only on small toy problems); and verifying assumptions such as known Lipschitz constants or bounded disturbances before operation; they also list "How do we define safety in human-robot interaction?" as open. [BR §5 pp. 25–26]

**Physical contact: what crash tests showed (Haddadin et al. 2007)**
17. Conventional industrial robot safety separates people from the robot with guards, locked doors or light barriers and stops the robot when they are crossed. [HA §I p. 1]
18. The authors report that ISO 10218 (as in force then) required, for collaborative operation, one of: TCP/flange velocity ≤ 0.25 m/s, maximum dynamic power ≤ 80 W, or maximum static force ≤ 150 N — and that these values were heuristics, not derived from human impact experiments or biomechanics. [HA §I pp. 1–2]
19. They crash-tested the DLR lightweight robot III against standard automotive dummies at the ADAC crash-test centre at TCP speeds up to 2 m/s, for unexpected rigid frontal impacts on head, neck and chest; injuries from sharp edges were excluded. [HA abstract, §I p. 1]
20. The Head Injury Criterion HIC36 (a functional of head acceleration over windows ≤ 36 ms; limit 650, about a 5% probability of serious injury, AIS ≥ 3) stayed below 25 at 2 m/s — "very low" — but rose rapidly with speed. [HA §II-C p. 2, eq. (1); §IV-A p. 4, Fig. 5]
21. A rigid head impact at 2 m/s lasted about 6–10 ms with peaks of about 2 kN and 35 g; the joint torques only rose after the peak, so with collision detection after ≈ 6 ms (and even with a 1 ms accelerometer trigger) the injury indices did not change: the motors cannot reverse fast enough. [HA §V-A p. 6]
22. Collision detection with reaction did, however, handle quasistatic loading; clamping a body part (e.g. if the robot kept following its trajectory after contact) is a very dangerous injury source, worse for heavier robots that take longer to decelerate. [HA §V-A p. 6; §V-C p. 7]
23. In 1-DOF simulations fitted to their data, HIC saturates with robot mass; they conclude that by these head criteria no robot of any mass would be dangerous at 2 m/s "as long as clamping and impacts with sharp surfaces can be excluded" — while also noting the joint torques were exceeded at 1 m/s, so a rigid impact threatened the robot more than the human. [HA §V-B, §V-C p. 7]

**Accident sources in learning systems (Amodei et al. 2016)**
24. Amodei et al. define accidents as unintended and harmful behaviour from poor design of real-world AI systems and list five problems: avoiding negative side effects and avoiding reward hacking (wrong objective), scalable oversight (objective too expensive to evaluate often), safe exploration and robustness to distributional shift (problems during learning). [CP abstract p. 1; §2 pp. 2–3]
25. Their running example is a fictional office cleaning robot: knocking over a vase to clean faster (side effect), disabling its vision so it sees no messes (reward hacking), handling candy wrappers and phones differently with rare human checks (oversight), putting a wet mop in an outlet while experimenting (exploration), and office-learned strategies being dangerous on a factory floor (distributional shift). [CP §2 p. 3]
26. Safe exploration: exploration can destroy the agent or trap it in irrecoverable states; real projects often hard-code avoidance (e.g. a helicopter policy overridden near the ground), which works only when designers can list all failure modes. Directions include risk-sensitive criteria, demonstrations, exploring in simulation, and bounded exploration inside a region known to be recoverable — with a model, checking whether an action would leave the safe region. [CP §6 pp. 14–15]

## Equations (identical in both languages)

Safe set and forward invariance:
$$\mathcal C=\{x:\ h(x)\ge 0\}$$
CBF condition for $\dot x=f(x)+g(x)u$ (α extended class-K∞):
$$\sup_{u}\big[L_f h(x)+L_g h(x)\,u\big]\ \ge\ -\alpha\big(h(x)\big)$$
Safety filter (CBF-QP):
$$u^\star(x)=\arg\min_{u}\ \tfrac12\|u-u_{\text{nom}}(x)\|^2\quad\text{s.t.}\quad L_f h(x)+L_g h(x)\,u\ \ge\ -\alpha\big(h(x)\big)$$
Example model (1-D approach, d distance to the person, u approach speed, linear α(h) = αh):
$$\dot d=-u,\qquad h(d)=d-d_{\min},\qquad u^\star=\min\big(u_{\text{nom}},\ \alpha\,(d-d_{\min})\big)$$
Safety levels (Brunke et al.):
$$\text{III: } c_j(x_k,u_k,w_k)\le 0,\qquad \text{II: } \Pr\big[c_j(x_k,u_k,w_k)\le 0\big]\ge p_j,\qquad \text{I: } c_j(x_k,u_k,w_k)\le \epsilon_j$$
Stopping distance (plain kinematics, our addition; not from a standard):
$$s=v\,t_r+\frac{v^2}{2a}$$

Symbols: x state; u input; h barrier function; L_f h = ∇h·f, L_g h = ∇h·g (Lie derivatives); α class-K∞ function / positive gain; u_nom nominal command; d_min protective distance; c_j constraint functions; p_j required probability; ε_j slack; t_r reaction time; a braking deceleration.

## Worked example (`example.py`, output in `example.stdout.txt`)

Original synthetic 1-D model, numpy only, deterministic, Euler steps of 1 ms over 5 s, < 0.2 s; output identical under numpy 1.26.4 and 2.x. A robot starts 3.0 m from a (static) person and wants to approach at u_nom = 1.0 m/s. Safe set: d ≥ d_min = 0.5 m; CBF gain α = 2 /s. The filter's closed form is u = min(u_nom, α(d − d_min)): **the allowed speed shrinks in proportion to the remaining margin.**

1. **Filter output:** d = 3.0, 1.5, 1.0 m → 1.000 m/s (filter inactive, nominal passes unchanged); 0.75 m → 0.500; 0.6 m → 0.200; 0.5 m → 0.000; 0.45 m (already inside) → −0.100 (backs away: the set is attractive, AM Remark 6).
2. **Ideal speed-controlled robot (exactly the model the CBF assumes):** without the filter it reaches the person (d = 0) at t = 3.00 s. With the filter it never does; d = 1.0000 m at t = 2.0 s (filter switches on), 0.5675 m and speed 0.1353 m/s at t = 3.0 s, 0.5012 m and 0.0025 m/s at t = 5.0 s; filter active for 3.00 s. Exact solution after the switch: d(t) = 0.5 + 0.5·e^{−2(t−2)}, which gives 0.5677 m at t = 3 s (Euler gives 0.5675).
3. **Model mismatch:** the real speed follows the command with a first-order lag τ (inertia/actuator). Minimum distance over 5 s:

| τ (s) | α (1/s) | 4ατ | min distance (m) | boundary 0.5 m |
|---|---|---|---|---|
| 0.1 | 2.0 | 0.8 | 0.5002 | kept |
| 0.1 | 1.0 | 0.4 | 0.5221 | kept |
| 0.3 | 2.0 | 2.4 | 0.4435 | crossed |
| 0.3 | 1.0 | 1.2 | 0.4995 | crossed (barely) |
| 0.6 | 2.0 | 4.8 | 0.3109 | crossed |
| 0.6 | 1.0 | 2.4 | 0.3902 | crossed |

   Reading (our derivation, not from the sources): while the filter is active, h = d − d_min obeys τḧ + ḣ + αh = 0, which overshoots zero when 4ατ > 1. The CBF guarantee is about the model, not the robot (BR claim 14, claim 6). A slower α helps but does not fix a large lag; the fix is to put the lag (velocity, braking limits) into the model and barrier.
4. **Stopping distance** with reaction 0.1 s and braking 2 m/s² (illustrative values): 0.25 m/s → 0.0406 m; 0.5 → 0.1125 m; 1.0 → 0.3500 m; 1.5 → 0.7125 m; 2.0 → 1.2000 m. Doubling speed from 1 to 2 m/s more than triples the distance — the quadratic term is why speed limits tighten near people.

Writer: label the model as a 1-D toy; it is not a certified safety function and says nothing about any standard's numbers.

## Exercises (with worked answers)

1. **Understanding.** In one paragraph, explain what a safety filter does and what it does *not* guarantee.
   *Answer:* It sits between a task controller (hand-written or learned) and the actuators and, at every step, replaces the nominal command by the closest command that satisfies the barrier condition, so the modelled state cannot leave the safe set (AM §II-C; BR §3.3.2). When the nominal command is already safe it passes unchanged (example: inactive for the first 2 s). It guarantees invariance only for the assumed dynamics and disturbance bounds; learning or modelling errors can produce falsely certified inputs (BR p. 20), as the lagged robot in example part 3 shows (min distance 0.3109 m with τ = 0.6 s, α = 2).

2. **Hand calculation.** Same model: d_min = 0.5 m, α = 2 /s, u_nom = 1.0 m/s. (a) What speed does the filter command at d = 0.8 m? (b) In discrete time with step Δt and the filter active, h_{k+1} = h_k − Δt·α h_k. For which Δt does h stay positive, and what is h after 2 steps of Δt = 0.1 s from h = 0.3 m?
   *Answer:* (a) α(d − d_min) = 2·0.3 = 0.6 < 1.0, so u = 0.6 m/s. (b) h_{k+1} = (1 − αΔt) h_k stays positive iff αΔt < 1, i.e. Δt < 0.5 s for α = 2 (and decays without sign flips). With Δt = 0.1 s the factor is 0.8: h = 0.3 → 0.24 → 0.192 m. A slow controller loop (Δt ≥ 1/α) would break the guarantee even for the ideal model.

3. **Boundary / counterexample.** "Haddadin et al. showed robots are harmless at 2 m/s, so any cobot may move at 2 m/s near people." What is wrong with this inference?
   *Answer:* The result covers blunt, rigid, unexpected frontal impacts measured by automotive head/neck/chest criteria on one lightweight robot (HA §I, §V). The authors explicitly exclude clamping and sharp surfaces, and identify clamping as a very dangerous injury source, worse for heavy robots that decelerate slowly (§V-A, §V-C). Their own data show the HIC "rapidly increasing" with velocity, the robot's joint torque limits exceeded at 1 m/s, and that reacting after contact does not soften a stiff impact (§V-A). Tool, payload and task also matter. So the result supports "head HIC is low for this case", not a general speed licence.

4. **Transfer / method choice.** A learned (RL) policy drives a mobile manipulator in a shared workspace. Which safety level would you target for each requirement, and which tool would you use? (a) never exceed motor current limits; (b) keep at least 0.5 m from a tracked person; (c) avoid spilling the carried cup.
   *Answer:* (a) Level III, enforced as an input constraint (saturation in hardware/QP) — exact and model-free. (b) Level III with respect to the model via a CBF safety filter on distance (example), with margins and a barrier that includes braking dynamics (s = v t_r + v²/2a: 0.35 m at 1 m/s with the illustrative values), plus Level II reasoning about tracking error (person position uncertain), and independent hardware stops; test against model mismatch. (c) Level I: a penalty in the reward/cost; occasional spills are a quality issue, not a hazard. Watch for Amodei-style failures: a penalty on "spills detected" invites reward hacking (e.g. avoiding the sensor), and exploration of new grasps should happen in simulation or inside a bounded region (CP §2, §6).

## Chinese terminology

| English | 中文 | note |
|---|---|---|
| safety / liveness | 安全性 / 活性 | Lamport's terms |
| safe set | 安全集 | |
| forward invariance / invariant set | 前向不变性 / 不变集 | |
| control barrier function (CBF) | 控制屏障函数（CBF） | new term in zh |
| barrier certificate | 屏障证书 | |
| control Lyapunov function (CLF) | 控制李雅普诺夫函数（CLF） | 李雅普诺夫 used in MPC zh |
| extended class-K∞ function | 扩展 K∞ 类函数 | |
| Lie derivative | 李导数 | |
| safety filter / shielding | 安全过滤器 / 屏蔽（shielding） | |
| minimally invasive | 最小干预 | |
| quadratic program (QP) | 二次规划（QP） | existing zh |
| relaxation variable | 松弛变量 | |
| hard / probabilistic (chance) / soft constraint | 硬约束 / 概率（机会）约束 / 软约束 | |
| robust positive control invariant set | 鲁棒正控制不变集 | |
| model mismatch / actuator lag | 模型失配 / 执行器滞后 | |
| collaborative operation | 协作运行 | |
| tool centre point (TCP) | 工具中心点（TCP） | |
| crash test / dummy | 碰撞试验 / 假人 | |
| Head Injury Criterion (HIC) | 头部损伤准则（HIC） | |
| Abbreviated Injury Scale (AIS) | 简明损伤定级（AIS） | |
| clamping / quasistatic loading | 夹挤 / 准静态加载 | |
| collision detection and reaction | 碰撞检测与反应 | |
| emergency stop | 急停 | |
| stopping distance / reaction time | 停止距离 / 反应时间 | |
| negative side effects | 负面副作用 | |
| reward hacking | 奖励作弊 | catalogue zh |
| scalable oversight | 可扩展监督 | |
| safe exploration | 安全探索 | |
| distributional shift | 分布偏移 | existing zh |

## Pitfalls for the writer

- **No standard was read.** ISO 10218's old collaborative limits (0.25 m/s, 80 W, 150 N) are quoted only as Haddadin et al. (2007) describe the standard of that time; say so, and do not present them as current requirements. Do not describe ISO/TS 15066 contents (body-region force tables, the SSM formula); at most name it as a later technical specification for collaborative robots without details — or omit.
- **The stopping-distance formula and its numbers are our plain kinematics**, not the ISO speed-and-separation formula.
- **CBF guarantee = model guarantee.** Theorem 2 needs the true dynamics f, g, a Lipschitz controller, and a regular boundary. Example part 3 is our own illustration of mismatch; the 4ατ > 1 overshoot condition is our derivation for this toy.
- **"Minimally invasive"** means minimal in the QP's norm at the current instant, not globally optimal for the task.
- **Haddadin's conclusions are scoped**: blunt head/neck/chest impacts, one lightweight arm, automotive criteria (which the authors themselves say may not be tailored to robotics); clamping and sharp edges excluded. "Very low" refers to EuroNCAP-style rating bands.
- **Amodei et al.'s robot is fictional**; the five problems are research problems, not observed incidents. Their abstract says "scalable supervision" while §2 says "scalable oversight" — use "scalable oversight" and mention the variant only if needed.
- **Brunke et al.'s safety levels** are their review's taxonomy, not a standard.
- **Ames et al. history**: Lamport 1977 and "Nagumo in the 1940s" are as stated by Ames et al.; we did not read the originals.
- Do not claim any real robot is "certified safe"; no post-cutoff products or standards editions.
