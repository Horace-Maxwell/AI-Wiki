# teleoperation — research fact sheet (batch 016)

Catalogue: `teleoperation|遥操作与示教|Teleoperation and demonstrations` (robotics volume, `src/data/catalogue.txt` line 805).
Researched 2026-12-03 by a Claude research subagent. Fact cutoff 2026-09-04.

## Scope

**This article answers:** what teleoperation is (a human operator commands a remote "slave"/follower robot through a "master"/leader device over a communication channel) and its classic uses; the five elements of a teleoperation system; unilateral vs bilateral teleoperation (position and force signals both transmitted); the two control goals — stability and transparency — and why they conflict; why communication delay can destabilise a loop and how passivity / wave-variable ideas address it (concept level only); teleoperation as the main way to collect robot demonstrations for imitation learning; the main demonstration interfaces (leader–follower arms with joint-space mapping, VR controllers mapping hand pose to end-effector pose, kinesthetic teaching, motion capture) and what each records (states and controls vs states only); design details that matter for learning (control frequency, which signal to log as the action, idle pauses, operator noise and multimodality, collection protocol and wall-clock cost).

**Belongs to neighbours (link, do not re-teach):**
- [pid-control](/en/wiki/pid-control/) (published) — the low-level controllers that track the forwarded commands; one sentence (ALOHA's follower motors track targets with PID).
- [robot-kinematics](/en/wiki/robot-kinematics/), `inverse-kinematics` (batch, inline code) — task-space mapping needs IK; the singularity remark only.
- [imitation-learning](/en/wiki/imitation-learning/) (published), `behavior-cloning`, `dagger` (this batch, inline code) — what is learned from the demonstrations; DAgger needs an expert who can be queried, e.g. via teleoperation.
- `robot-datasets` (this batch) — DROID/OXE as datasets; here only the collection interface and protocol.
- `diffusion-policy`, `vision-language-action` (this batch) — policies trained on teleoperated data; pointers.
- `human-robot-interaction`, `robot-safety` (catalogue, inline code) — pointers.
- [model-predictive-control](/en/wiki/model-predictive-control/), [optimal-control](/en/wiki/optimal-control/) (published) — not needed beyond a pointer.

## Kind and level

- kind: `engineering`
- level: `intermediate`

## Sources actually read

| id | what |
|---|---|
| `ghavifekr-teleop-review-v1-scoped-016` (new) | A. A. Ghavifekr, A. R. Ghiasi, M. A. Badamchizadeh, "Discrete-time Control of Bilateral Teleoperation Systems: A Review", arXiv:2008.06685 **v1 (15 Aug 2020)**, preprint of Robotica 36(4): 552 (2018), DOI 10.1017/S0263574717000583. PDF via text extraction: abstract and §1 introduction (pp. 1–2: five elements, bilateral coupling, delay destabilises, transparency, passivity, PEB/DFR/4-channel architectures, few discrete-time results), §3 network/hybrid-matrix model incl. ideal transparency F_h = F_e, X_m = X_s and the gain–stability remark, wave variables and scattering matrix, Niemeyer–Slotine reference (p. 4). Not read: §2, §4–§7 (discrete-time passivity conditions, sampling-time effects, conclusions) in detail. |
| `zhao-act-aloha-v1-scoped-016` (new) | T. Z. Zhao, V. Kumar, S. Levine, C. Finn, "Learning Fine-Grained Bimanual Manipulation with Low-Cost Hardware", arXiv:2304.13705 **v1 (23 Apr 2023)** (only version). PDF via text extraction: abstract and Fig. 1 caption (p. 1), §I (pp. 1–2), §III ALOHA hardware: joint-space leader–follower mapping, reasons vs task-space/VR, handle-and-scissor and rubber-band mechanisms, cameras, 50 Hz, < $20k (pp. 2–3); §IV opening (leader joint positions as actions, PID tracking, p. 4), §IV-A chunking and temporal ensemble (pp. 4–5), §IV-B (p. 5); §V-B data collection (p. 8); §V-C results, §VI-A/B ablations, §VI-C user study 50 Hz vs 5 Hz, Fig. 8 caption (pp. 9–10). Not read: §II related work in detail, appendices (price comparison), real-world task descriptions beyond names. |
| `khazatsky-droid-v2-scoped-016` (new) | Khazatsky et al., "DROID", arXiv:2403.12945 **v2 (22 Apr 2025)**. For this topic: §II (teleoperated vs autonomous datasets, p. 2), §III-A hardware incl. Quest 2 controller teleoperation of 6D pose and continuous gripper, 15 Hz (p. 4), §III-B collection protocol (p. 4). Full list in `robot-datasets`. |
| `osa-algorithmic-imitation-2018-scoped-016` (existing batch ID, reused) | T. Osa, J. Pajarinen, G. Neumann, J. A. Bagnell, P. Abbeel, J. Peters, "An Algorithmic Perspective on Imitation Learning", Foundations and Trends in Robotics 7(1–2), arXiv:1811.06711 v1; printed page = PDF page − 7. For this topic: §1.2 list of design questions incl. "how should we record data" (pp. 6–7), §2.4–2.4.3 observability: teleoperation records states and control inputs, kinesthetic teaching often only states, expert/learner observation differences (pp. 29–31), §3.7.1 opening on the correspondence problem (pp. 101–102). Earlier reading for `behavior-cloning` recorded there. |
| `chi-diffusion-policy-v5-scoped-016` (new) | Chi et al., arXiv:2303.04137 **v5**. For this topic: §4.3 "robustness to idle actions" (p. 5), §6.1 real Push-T (idle actions kept, p. 11). Full list in `diffusion-policy`. |

Not read (could not open or not attempted): Niemeyer & Slotine (IJRR 2004) and Niemeyer's 1996 MIT thesis (no accessible copy; the DSpace record forbids redistribution); Hokayem & Spong 2006 survey (paywalled); Anderson & Spong 1989; Ferrell 1965 / Sheridan's move-and-wait studies (scanned NASA reports not text-readable); the 2016 Springer Handbook "Telerobotics" chapter (repository link returned 404); Darvish et al. 2023 humanoid teleoperation survey (PDF exceeded the fetch limit). None of these may be cited.

## Key claims

Abbreviations: GH = Ghavifekr et al.; ACT = Zhao et al.; DR = DROID v2; OS = Osa et al.; DP = Chi et al. v5.

**Definitions and control goals**
1. Teleoperation lets a human operator perform tasks in remote or hazardous environments — handling toxic materials, telesurgery, space exploration, precision work in nuclear reactors. [GH §1 p. 1]
2. A typical teleoperation system has five interconnected elements: master and slave robots, the environment, a human operator and a communication channel; the slave should follow the master's movement. [GH §1 p. 1, Fig. 1]
3. In bilateral teleoperation the master and slave are coupled through a communication network and both position and force signals are transmitted. [GH §1 p. 1]
4. Communication delay can destabilise a teleoperation system; several continuous-time schemes guarantee asymptotic stability despite constant or variable delays. [GH §1 p. 1]
5. Besides stability, the system should be transparent: the operator should feel as if manipulating the remote environment directly (accurate rendering of the environment). Ideal transparency means the operator force equals the environment force and master position equals slave position (F_h = F_e, X_m = X_s). [GH §1 p. 1; §3 p. 4]
6. Ideal transparency is approached with large controller gains, but large gains pose a problem for stability — the stability–transparency trade-off. [GH §3 p. 4]
7. Passivity is a key tool: a feedback interconnection of passive systems is passive and stable, so if the closed-loop teleoperator (master + slave + network) is passive, its interconnection with any passive operator and environment is stable; passivity also limits possible damage to the environment and operator. [GH §1 pp. 1–2]
8. Control architectures are classified by the signals transmitted: position-error-based (PEB), direct force reflection (DFR) and four-channel; the four-channel structure is the most general and has been argued to give better transparency. [GH §1 p. 2]
9. Wave variables combine force and velocity, e.g. on the operator side a₁ = (F_h + R₀V_h)/(2√R₀) and b₁ = (F_h − R₀V_h)/(2√R₀) with characteristic impedance R₀, and a scattering matrix relates incoming and outgoing waves; Niemeyer and Slotine studied this scattering formulation for teleoperation in terms of energy balance. [GH §3 p. 4, Eqs. 6–8]
10. Most results concern continuous-time teleoperation; much fewer address discrete-time (sampled, packet-based) systems, where passivity can be lost with digital implementation, packet loss and delay. [GH abstract; §1 p. 2]

**Teleoperation for demonstrations**
11. Among the design questions for imitation learning is how to record expert demonstrations; motion capture and teleoperated robotic systems are examples, and the choice ties into the embodiment (correspondence) problem. [OS §1.2 pp. 6–7]
12. With teleoperation, both the state and the control inputs are observable (if noisy), so a trajectory is τ = [x₀, u₀, …, x_T, u_T]; in kinesthetic teaching the control inputs are often unobservable and only states are recorded. [OS §2.4.1–2.4.2 p. 29]
13. The expert and learner can observe different things (e.g. a human sees more than the robot's cameras); a demonstration that relies on information the robot cannot sense can be suboptimal for the learner. [OS §2.4.3 pp. 30–31]
14. When expert and learner bodies differ, demonstrated trajectories must be adapted — the correspondence problem; it appears even for matching bodies if a trajectory is executed at a different speed. [OS §3.7.1 p. 101]
15. Robot manipulation datasets are broadly either collected autonomously (scripted or learned behaviour) or by human teleoperation. [DR §II p. 2]

**ALOHA: a leader–follower interface**
16. ALOHA is a low-cost open-source bimanual teleoperation system costing under $20k with off-the-shelf robots and 3D-printed parts: the user backdrives two small WidowX "leader" arms (about $3,300 each) whose joints are mirrored by two ViperX 6-DoF "follower" arms (about $5,600 each). [ACT Fig. 1 caption p. 1; §III pp. 2–3]
17. ALOHA maps joint space directly rather than mapping a VR controller's or camera-tracked hand pose to the end-effector pose: fine manipulation often operates near singularities of the non-redundant 6-DoF arm where off-the-shelf IK fails; joint mapping gives high-bandwidth control within joint limits with less computation and latency; the leader's weight stops the user moving too fast and damps small vibrations. The authors saw better precise-task performance than when holding a VR controller. [ACT §III p. 3]
18. Ergonomic details: a 3D-printed handle-and-scissor mechanism reduces backdriving force and allows continuous gripper control; rubber-band load balancing partly counteracts gravity on the leader, making sessions over 30 minutes possible; four 480 × 640 webcams (two on the follower wrists); teleoperation and recording run at 50 Hz. [ACT §III p. 3]
19. ACT records the leader's joint positions as actions, not the follower's: the force applied is implicitly defined by the difference between them through the follower's low-level PID controller. [ACT §IV p. 4]
20. In a user study on the same hardware, lowering teleoperation frequency from 50 Hz to 5 Hz slowed task completion by 62%. [ACT §VI-C and Fig. 8d p. 10]
21. Collection cost: ALOHA episodes took 8–14 s (400–700 timesteps at 50 Hz); 50 demonstrations per task (100 for one task) are 10–20 minutes of data but 30–60 minutes of wall-clock time because of resets and teleoperator mistakes. [ACT §V-B p. 8]
22. Human teleoperated demonstrations are stochastic and multimodal: all methods in ACT's simulated tasks did worse on human than on scripted demonstrations, and ACT's CVAE objective was crucial for human data (35.3% vs 2% without). [ACT §V-C p. 9; §VI-B p. 10]

**VR teleoperation at scale (DROID)**
23. DROID teleoperates a Franka Panda with a Meta Quest 2 controller, commanding the arm's pose in 6D space and the gripper continuously; actions are recorded at 15 Hz in joint and end-effector space. [DR §III-A p. 4]
24. DROID's shared protocol targets common mistakes such as "camera cannot see robot" and "teleoperator in camera view", prompts randomly sampled tasks per episode, and has collectors mark success; about 16k unsuccessful trajectories are released separately from the 76k successful ones. [DR §III-B p. 4]

**Artefacts in teleoperated data**
25. Idle actions — pauses producing repeated positions or near-zero velocities — are common during teleoperation and sometimes needed (e.g. pouring); single-step policies can overfit to them and get stuck (BC-RNN and IBC in real-world tests) unless the pauses are removed. [DP §4.3 p. 5; §6.1 p. 11]

## Equations (identical in both languages)

The toy delayed operator loop (our model, not from the sources): each 20 ms step the operator moves the leader by a fraction K of the error they see, and sees the follower D steps late:
$$x_{t+1}=x_t+K\,(g-x_{t-D})$$

Its error e_t = x_t − g obeys e_{t+1} = e_t − K e_{t−D}, with characteristic polynomial and stability condition (a standard result for this delay-difference equation; the code verifies it by computing the roots):
$$z^{D+1}-z^{D}+K=0,\qquad \text{stable}\iff 0<K<2\sin\!\Big(\frac{\pi}{2(2D+1)}\Big)$$

Wave variables (GH Eq. 6, symbols as there):
$$a_1=\frac{F_h+R_0V_h}{2\sqrt{R_0}},\qquad b_1=\frac{F_h-R_0V_h}{2\sqrt{R_0}}$$
(Operator-side pair of GH Eq. 6; the environment side is a₂ = (F_e − R₀V_e)/(2√R₀), b₂ = (F_e + R₀V_e)/(2√R₀). Text extraction rendered the signs from a symbol font and lost the radical sign; 2√R₀ is the standard scattering normalisation — checker should confirm visually on PDF p. 4.)

Ideal transparency (GH §3):
$$F_h=F_e,\qquad X_m=X_s$$

Symbols: x_t follower position; g goal; K operator gain per step; D round-trip delay in steps; F force; V velocity; R₀ characteristic impedance; h/e operator/environment side; m/s master/slave.

## Worked example (`example.py`, output in `example.stdout.txt`)

Original synthetic toy, numpy only, deterministic, ~0.3 s; identical under numpy 1.26.4 and 2.x. Unilateral position forwarding: the follower copies the leader instantly; the operator is modelled as a proportional corrector who sees the follower through a delayed camera view (round-trip D steps) at 50 Hz (20 ms steps, ALOHA's rate). Goal x = 1 from rest; 1500 steps (30 s); "settle" = last time |x − 1| > 0.02.

Printed numbers to quote:
1. Stability limits K_max = 2 sin(π / (2(2D+1))): D = 0: 2.0000; D = 5 (100 ms): 0.2846; D = 25 (500 ms): 0.0616.
2. Runs (spectral radius ρ of the error dynamics; ρ < 1 stable):
   - K = 0.20, 0 ms: ρ 0.8000, overshoot 0.000, settles 0.36 s.
   - K = 0.20, 100 ms: ρ 0.9555, overshoot 0.600, settles 1.72 s.
   - K = 0.20, 500 ms: ρ 1.0343, overshoot > 1e3, never settles — **unstable**.
   - K = 0.05, 500 ms: ρ 0.9942, overshoot 0.775, settles 13.12 s (stable but ringing, close to the limit).
   - K = 0.02, 500 ms: ρ 0.9698, overshoot 0.047, settles 2.60 s.
3. Best settling time over K (scan of 200 values in (0, K_max)): 0 ms: K = 0.989, 0.02 s; 100 ms: K = 0.082, 0.36 s; 500 ms: K = 0.018, 1.58 s.

Readings: the same operator gain that is fine without delay oscillates with 100 ms and diverges with 500 ms; staying stable forces a gentler gain and the best achievable settling time grows with delay (0.02 → 0.36 → 1.58 s). Being merely stable is not enough: near the limit (K = 0.05 at 500 ms) the response rings for 13 s. This illustrates why delay matters (GH §1) and why lower teleoperation rates slow operators (ACT §VI-C reports 62% slower at 5 Hz) — but the toy has no force feedback, so it does not model bilateral passivity.

Hand check: D = 5 ⇒ 2 sin(π/22) = 2 × 0.1423 = 0.2846. For D = 0 the loop is x_{t+1} = (1 − K)x_t + Kg, stable for 0 < K < 2, ρ = |1 − K| = 0.8 at K = 0.2.

## Exercises (with worked answers)

1. **Understanding.** Why does ALOHA record the leader's joint positions as the action label rather than the follower's?
   *Answer:* The follower tracks the leader through a PID controller, so the gap between the two encodes how hard the robot pushes; logging the leader keeps that force information (ACT §IV). Logging the follower would record where the arm ended up, not what was commanded, and would lose contact-force intent.

2. **Hand calculation.** (a) For the loop x_{t+1} = x_t + K(g − x_{t−D}) at 50 Hz, what is the largest stable K for a 60 ms round-trip delay? (b) Is K = 0.3 stable? (c) A 12 s ALOHA-style episode at 50 Hz has how many timesteps, and 50 episodes how many minutes of data?
   *Answer:* (a) 60 ms = 3 steps, so K_max = 2 sin(π/14) = 2 × 0.2225 = 0.445. (b) Yes, 0.3 < 0.445 (but with D = 5, i.e. 100 ms, the limit is 0.2846 and 0.3 would be unstable). (c) 600 timesteps; 50 × 12 s = 600 s = 10 minutes (ACT reports 10–20 minutes of data taking 30–60 minutes of wall-clock time, §V-B).

3. **Boundary / counterexample.** "If the teleoperation loop is stable, it is good enough for collecting demonstrations." Give two counterexamples.
   *Answer:* (i) Stability alone allows slow, ringing behaviour: in the toy, K = 0.05 at 500 ms is stable but needs 13.12 s to settle, versus 2.60 s at K = 0.02. (ii) Transparency matters: the stability–transparency trade-off means a very stable, low-gain system can render the environment poorly (GH §1, §3). (iii) Data quality: a stable interface at 5 Hz made operators 62% slower (ACT §VI-C), and pauses produce idle actions that policies overfit to (DP §4.3).

4. **Transfer / method choice.** Choose between a leader–follower arm (joint-space), a VR controller (task-space), kinesthetic teaching and motion capture, and justify: (a) fine bimanual insertion near joint limits; (b) a fleet of identical robots collecting diverse household data in many buildings; (c) teaching a slow trajectory to a lightweight cobot when the action commands are not needed; (d) transferring human whole-body motion to a humanoid.
   *Answer:* (a) Leader–follower: avoids IK failures near singularities, high bandwidth, physical damping (ACT §III). (b) VR controller: portable, cheap, one standard stack replicated many times (DROID used a Quest 2 on 18 replicated setups, DR §III-A). (c) Kinesthetic teaching: simple, but records states only, not control inputs (OS §2.4.2), so a controller must reproduce the motion. (d) Motion capture, with retargeting to solve the correspondence problem (OS §3.7.1).

## Chinese terminology

| English | Chinese | note |
|---|---|---|
| teleoperation | 遥操作 | catalogue |
| demonstration (teaching by demonstration) | 示教 / 示范 | catalogue uses 示教; imitation-learning uses 示范 |
| operator | 操作员 | |
| master / slave | 主端 / 从端 | |
| leader arm / follower arm | 主臂 / 从臂 | |
| bilateral teleoperation | 双边遥操作 | |
| force feedback / force reflection | 力反馈 / 力反射 | |
| transparency | 透明性 | site usage |
| passivity | 无源性 | site usage |
| communication delay, round-trip delay | 通信时延，往返时延 | |
| wave variables, scattering matrix | 波变量，散射矩阵 | |
| characteristic impedance | 特征阻抗 | |
| joint-space / task-space mapping | 关节空间 / 任务空间映射 | |
| singularity | 奇异位形 | |
| backdriving | 反向驱动 | |
| kinesthetic teaching | 动觉示教（拖动示教） | |
| motion capture | 动作捕捉 | |
| correspondence problem | 对应问题 | |
| idle actions | 停顿动作 | |
| control frequency | 控制频率 | |
| spectral radius | 谱半径 | |

## Pitfalls for the writer

- The stability formula is a standard delay-difference-equation result, not from the sources; say so and let the code's root computation back it.
- The toy is unilateral position forwarding with a modelled operator. Do not present it as bilateral force-feedback teleoperation or as evidence about passivity; GH supplies the passivity and transparency concepts only.
- Classic teleoperation-with-delay literature (Ferrell, Sheridan, Anderson & Spong, Niemeyer & Slotine papers) was **not read**; mention Niemeyer & Slotine only as "cited in GH for the scattering formulation", or not at all. Do not invent history dates.
- ALOHA's costs ($20k total, $3,300 leader, $5,600 follower) are 2023 prices from the paper.
- The 62% slowdown is from ACT's user study on ALOHA hardware; do not generalise to all teleoperation systems.
- DROID's 15 Hz and ALOHA's 50 Hz are their recording rates; neither paper states a general minimum rate.
- "示教" in the catalogue title covers demonstrations in general; keep "遥操作" for remote control specifically.
- The GH review focuses on discrete-time control; cite only the introductory and modelling claims listed above.
