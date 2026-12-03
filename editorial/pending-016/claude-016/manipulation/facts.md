# manipulation — research fact sheet (batch 016)

Catalogue: `manipulation|机器人操作|Robotic manipulation` (robotics volume, `src/data/catalogue.txt` line 794).
Researched 2026-12-03 by a Claude research subagent. Fact cutoff 2026-09-04. Sources: Lynch & Park 2017 textbook; Tedrake's MIT course notes pinned to a GitHub commit of 2026-05-02 (before the cutoff); Kroemer et al. JMLR 2021.

## Scope

**This article answers:** what "manipulation" means beyond holding an object, and how a robot reasons about moving objects through contact. It covers: the definition and breadth of manipulation (grasp-and-carry, pushing, pivoting, throwing, dynamic grasps, assembly); the three modelling ingredients (contact kinematics, contact forces with Coulomb friction, rigid-body dynamics); contact labels R/S/B and contact modes; the case-analysis method and its ambiguous/inconsistent outcomes; quasi-static vs dynamic manipulation (meter-stick trick, dynamic grasp); jamming and wedging in peg insertion; the basic pick-and-place pipeline as frame transforms, pregrasp poses and keyframe timing; why manipulation couples perception, planning and control; why it is underactuated and hybrid; open-world variability, simulation and the role of learning (pointer level).

**Belongs to neighbours (name, do not cover in depth):**
- `grasping` (this batch) — form closure, force closure, friction-cone tests, grasp quality. Here: one paragraph and a pointer.
- [rigid-transformations](/en/wiki/rigid-transformations/), [robot-kinematics](/en/wiki/robot-kinematics/), [inverse-kinematics](/en/wiki/inverse-kinematics/) (published) — poses, transforms, Jacobians used by pick-and-place; reused, not re-derived.
- [robot-dynamics](/en/wiki/robot-dynamics/) (published) — rigid-body dynamics in eq. (12.31).
- [trajectory-optimization](/en/wiki/trajectory-optimization/), `rrt`, `probabilistic-roadmaps` (batch) — collision-free motion between keyframes; pointer only.
- `visual-servoing` (batch) — closing the loop on camera measurements; pointer.
- `behavior-cloning`, `diffusion-policy`, `vision-language-action`, `teleoperation`, `robot-datasets`, `sim-to-real` (batch) — learned manipulation; one or two sentences, no performance claims.
- [robotics-overview](/en/wiki/robotics-overview/) (published) — already summarises Kroemer et al.'s MDP framing; do not repeat it at length.
- Complementarity-based contact simulation — name only (MR p. 503).

## Kind and level

- kind: `concept`
- level: `intermediate`

## Sources actually read

| id | what |
|---|---|
| `modern-robotics-preprint-2017-scoped-016` (existing ID, reused) | Lynch & Park, *Modern Robotics*, May 3 2017 preprint PDF (printed page = PDF page − 18 in ch. 12), pdftotext. Read: ch. 12 opening pp. 461–462; §12.1.1–12.1.3 pp. 463–469 (first-order contact analysis, eqs. 12.1–12.9, Example 12.2, R/S/B labels, multiple contacts, contact modes); §12.2.1 p. 484 (Coulomb friction, µ range); §12.2.3 p. 490 (force-closure caveat); §12.3 "Manipulation" pp. 494–501 in full (eq. 12.31 dynamics, case-analysis steps, ambiguity/inconsistency, quasistatic eq. 12.32, Examples 12.9 dynamic grasp, 12.10 meter stick, 12.11 arch, 12.12 peg insertion, jamming/wedging); Summary pp. 501–502; Notes pp. 503–504. Not read: §12.1.4–12.1.6 pp. 470–477 (except Fig. 12.4 caption), exercises. |
| `tedrake-manipulation-ch1-ch3-cdb8c90-scoped-016` (new) | R. Tedrake, *Robotic Manipulation: Perception, Planning, and Control* (MIT course notes, © 2020–2024), HTML sources `book/intro.html` (Ch. 1 Introduction) and `book/pick.html` (Ch. 3 Basic Pick and Place) at GitHub commit cdb8c90 (2026-05-02, latest repo commit before the fact cutoff), read with tags stripped; no page numbers, located by section heading. Read in Ch. 1: opening (dishwasher example), "Manipulation is more than pick-and-place", "Open-world manipulation", "Simulation", "These notes are interactive", "Model-based design and analysis" (skimmed), "Organization of these notes" (first paragraph). Read in Ch. 3: chapter opening, "Pick and place via spatial transforms", "Spatial Algebra" (first rules only), "Defining the grasp and pre-grasp poses" (skimmed), "A pick and place trajectory", "Putting it all together". Not read: monogram notation details, rotation representations, forward/differential kinematics sections of Ch. 3, exercises, notebooks, Ch. 2 and Ch. 4 onward, and the cited Mason 2018 review. |
| `kroemer-niekum-konidaris-jmlr2021-scoped-016` (existing ID, reused) | O. Kroemer, S. Niekum & G. Konidaris, "A Review of Robot Learning for Manipulation: Challenges, Representations, and Algorithms", JMLR 22 (2021) 1–82, CC-BY 4.0; jmlr.org PDF, pdftotext, journal page numbers. Read for this topic: abstract and §1 pp. 1–2; §2.2–§2.6 pp. 4–6 (underactuation, nonholonomic constraints and modes; interactive perception; hierarchical decomposition and task families; object-centric generalisation; novel concepts). Not read for this topic: §2.1 (layout garbled), §3–§9. |

Tried and **not read**: Mason, "Toward Robotic Manipulation" (Annual Review of Control, Robotics, and Autonomous Systems 2018) — annualreviews.org blocked automated access. Tedrake's notes cite it for a definition of manipulation; do not paraphrase Mason.

## Key claims

Abbreviations: MR = `modern-robotics-preprint-2017-scoped-016`; T = `tedrake-manipulation-ch1-ch3-cdb8c90-scoped-016` (T1 = Ch. 1, T3 = Ch. 3); K = `kroemer-niekum-konidaris-jmlr2021-scoped-016`.

1. Lynch and Park move the focus from the robot to its contacts with objects — manipulation rather than the manipulator; examples include grasping, pushing, rolling, throwing, catching and tapping. Their chapter assumes rigid manipulators, objects and obstacles. [MR p. 461]
2. Manipulation "includes almost anything" where manipulators impose motions or forces to move or restrain objects: carrying glasses on a tray, pivoting a refrigerator on one foot, pushing a sofa, throwing and catching, vibratory part feeders. [MR p. 495]
3. Going beyond grasp-and-carry lets a robot handle several parts at once, parts too large to grasp or too heavy to lift, and send parts beyond its workspace by throwing. [MR p. 495]
4. Planning such tasks needs contact kinematics, a contact force model (Coulomb friction) and rigid-body dynamics; the actual motion must satisfy all three at once. [MR pp. 461, 495; Summary p. 501]
5. Two touching bodies stay in contact only if the relative normal velocity is zero; MR's first-order impenetrability constraint is Fᵀ(V_A − V_B) ≥ 0, where F is the unit normal wrench and V_A, V_B are the bodies' twists. [MR pp. 463–465, eqs. (12.3)–(12.5)]
6. Each contact gets a label: R (rolling, which includes sticking — no relative motion at the contact), S (sliding), B (breaking free). A system's contact mode is the concatenation of its labels; with three labels per contact, n contacts give up to 3ⁿ modes, some of them kinematically infeasible. [MR pp. 466, 469; Summary p. 501] (pdftotext renders the superscript as "3n"; the count of combinations is 3ⁿ.)
7. Coulomb friction: tangential force ≤ µ × normal force; when sliding, equality holds and friction opposes the motion; µ typically 0.1–1, and static µ_s ≥ kinetic µ_k. [MR p. 484]
8. MR's solution method is a case analysis: enumerate the contact modes reachable from the current state, and for each check whether some contact wrench consistent with that mode and Coulomb's law, plus an acceleration consistent with its kinematics, satisfies the body's dynamics (eq. 12.31). [MR p. 495]
9. The case analysis can give more than one consistent solution (ambiguous problems) or none (inconsistent problems); Lynch and Park call this the price of assuming perfectly rigid bodies and Coulomb friction, while noting that many problems still yield a unique mode. [MR pp. 495–496]
10. Quasi-static manipulation assumes velocities and accelerations small enough that inertial forces can be ignored, so contact and external wrenches are always in balance (eq. 12.32). [MR p. 496]
11. Dynamic grasp (Example 12.9): a planar block rests on two fingers, the lower with µ = 1 and the upper frictionless. Stationary fingers cannot hold it (the gravity-balancing wrench lies outside the contact cone, mode RR infeasible), but if both fingers accelerate left the block can ride along: mode RR is consistent for finger accelerations −5g ≤ a_x ≤ −g. Inertial forces press the block against the fingers. [MR pp. 496–498]
12. When planning with a dynamic grasp one should also make sure no contact mode other than the desired one (RR) is feasible. Lynch and Park credit the dynamic-grasp notion to their ref. [110]. [MR p. 496; Notes p. 503]
13. Meter-stick trick (Example 12.10): a stick rests on two fingers at the 10 cm and 60 cm marks; the right finger slides slowly toward the fixed left one. Quasi-statically only mode SlR balances gravity: the finger carrying more weight sticks, the other slides, so the centre of mass travels with the right finger until it is midway, then both slide (SlSr) and the centre stays centred. The stick never falls. [MR pp. 498–499, Fig. 12.26]
14. The meter-stick result relies on the quasi-static assumption — moving the right finger quickly can make the stick fall — and because µ_s > µ_k a real stick switches rapidly between SlR and RSr near the centre instead of staying in SlSr. [MR pp. 498–499]
15. Stability of an assembly such as a stone arch can be posed as a linear feasibility problem: find nonnegative friction-cone-edge coefficients satisfying wrench balance for every stone (Example 12.11: 16 coefficients, 9 equations), solvable by linear programming. [MR pp. 499–500]
16. In force-controlled peg insertion, some commanded wrenches can be balanced by the two contact forces so the peg jams; others cannot, and insertion proceeds; if the two friction cones "see" each other's base the peg is in force closure, called wedged. [MR pp. 500–501, Fig. 12.28]
17. An important class of contact simulators, not covered by MR, solves linear or nonlinear complementarity problems encoding "breaking → no force; sticking → force inside the cone; sliding → force on the cone edge". [MR pp. 503–504]
18. Lynch and Park date the formal friction law to Coulomb in 1781 and list among its surprising consequences ambiguity, inconsistency, and that infinite friction does not necessarily prevent slipping at an active contact. [MR p. 503]
19. Tedrake opens with household tasks — loading a dishwasher, chopping vegetables, folding laundry — that feel mundane to people yet remain at the forefront of robotics research. [T1, opening]
20. In his dishwasher example, a good placement strategy deliberately contacts a slat and lets the plate rotate into place, achieving a kinematically accurate result without accurate kinematic knowledge of the plate. [T1, opening]
21. Tedrake argues that, more than mapping, navigation or legged locomotion, interesting manipulation problems need tight interaction between perception (geometric and semantic), planning (from motion constraints to logical task steps) and control through making and breaking contact, including sticking-to-sliding transitions. [T1, opening]
22. Pick-and-place between bins has been done in factories for decades with carefully curated parts; recent systems use deep learning for perception and handle much more diverse objects, especially when placement need not be accurate, often without accurate knowledge of shape, pose, mass or friction. [T1, "Manipulation is more than pick-and-place"]
23. Manipulation research of the 1980s and 1990s focused strongly on "manipulation as grasping"; Tedrake stresses that current goals are broader (e.g. buttoning a shirt, spreading peanut butter). [T1, same section]
24. "Open-world" refers to the world's unbounded variability (one will never have seen every kitchen); Tedrake notes the term was popularised first for video games. [T1, "Open-world manipulation"]
25. Contact mechanics and camera simulation used to make manipulation hard to study in simulation; Tedrake reports that game-engine rendering is now widely considered good enough to test, and even train, perception systems in simulation. [T1, "Simulation"]
26. Basic pick-and-place as transforms: perception gives the object pose ᵂXᴼ; the goal is to make it equal a desired pose ᵂXᴼᵈ. Assume the object does not move in the world while the gripper is open and does not move relative to the gripper while closed. Then move the gripper to a grasp pose measured from the object, close, move gripper and object to the goal, open and retract. A pregrasp pose above the object avoids collisions on approach and is reused to retract. [T3, "Pick and place via spatial transforms"]
27. Tedrake's example plans gripper keyframes (initial, prepick, pick, postpick, clearance, preplace, place, postplace), times long moves in proportion to distance (k = 10 s/m, i.e. 10 cm/s), uses fixed 2 s for pregrasp↔grasp moves and 2 s holds while the fingers open or close, interpolates positions linearly (first-order hold) and rotations by slerp, and differentiates the pose trajectory into spatial-velocity commands for a pseudo-inverse controller. [T3, "A pick and place trajectory", "Putting it all together"]
28. Kroemer et al. argue that learning will be central to autonomous manipulation because the real world contains too much variation for a robot to have accurate models of its environment, objects and skills in advance. [K abstract, p. 1]
29. Manipulation tasks are almost always underactuated: objects add state variables but no actuators, so the robot must first reach a state from which it can change the object (e.g. make contact, then push). [K §2.2 p. 4]
30. Manipulation can be modelled as a hybrid system: continuous dynamics within discrete modes that often correspond to making or breaking contact. Modes make tasks discontinuous — small state changes can change the outcome — so robots should monitor skill execution for unexpected mode transitions. [K §2.2 p. 4]
31. Interactive perception: some object properties (material, kinematic constraints) can only be determined reliably by acting and observing (e.g. pulling a door to verify it is locked); this provides a basis for self-supervised learning. [K §2.3 p. 4]
32. Manipulation tasks are hierarchical (clean house → wash dishes → grasp plate), which supports reusable skills and "task families" of similar subtasks; generalising across objects often relies on object-centric representations. [K §2.4–2.5 pp. 4–5]

## Equations (identical in both languages)

Impenetrability (first-order) at a contact, F the unit normal wrench:
$$\mathcal{F}^{\top}(\mathcal{V}_A-\mathcal{V}_B)\ge 0,\qquad \mathcal{F}=\begin{bmatrix}[p_A]\hat n\\ \hat n\end{bmatrix}$$
Rigid-body dynamics with contact wrenches (MR eq. 12.31) and its quasi-static form (eq. 12.32):
$$\mathcal{F}_{ext}+\sum_i k_i\mathcal{F}_i=\mathcal{G}\dot{\mathcal{V}}-[\mathrm{ad}_{\mathcal{V}}]^{\top}\mathcal{G}\mathcal{V},\qquad k_i\ge 0,\ \mathcal{F}_i\in WC_i$$
$$\mathcal{F}_{ext}+\sum_i k_i\mathcal{F}_i=0$$
Pick-and-place by composing transforms (object rigidly held while the gripper is closed):
$${}^{W}X^{G_{grasp}}={}^{W}X^{O}\,{}^{O}X^{G_{grasp}},\qquad {}^{W}X^{O}(t)={}^{W}X^{G}(t)\,{}^{G}X^{O}$$
Meter-stick normal forces (our statics for the example; fingers at x_L, x_R, centre of mass at c):
$$N_L=mg\,\frac{x_R-c}{x_R-x_L},\qquad N_R=mg\,\frac{c-x_L}{x_R-x_L}$$

Symbols: V_A, V_B twists of bodies A and B; F contact wrench, p_A contact point, n̂ unit normal into A; F_ext external (e.g. gravity) wrench; k_i ≥ 0 coefficients of the friction-cone edge wrenches F_i; WC_i wrench cone of contact i; G spatial inertia; [ad_V] Lie bracket matrix (from robot-dynamics); ᴬXᴮ pose of frame B in frame A (Tedrake's notation); W world, O object, G gripper; m mass, g gravity; N_L, N_R normal forces.

## Worked example (`example.py`, output in `example.stdout.txt`)

Original synthetic calculations, numpy only, deterministic, ~0.1 s, identical output under numpy 1.26.4 and 2.x.

1. **Pick and place by composing transforms** (top-down yaw plus height, modelled on T3; all poses invented). Gripper start (0, 0.40, 0.40) yaw 0; object (0.50, 0.10, 0.02) yaw 30°; desired (0.20, −0.30, 0.02) yaw −60°; grasp pose 0.05 m above the object frame, rotated 90°; pregrasp 0.15 m above the grasp. Keyframes (t, gripper pose):
   - initial 0.00 s (0.000, 0.400, 0.400) yaw 0
   - prepick 6.10 s (0.500, 0.100, 0.220) yaw 120 — 10 s/m × 0.610 m
   - pick 8.10 s (0.500, 0.100, 0.070) yaw 120
   - gripper closed at 10.10 s; postpick 12.10 s (0.500, 0.100, 0.220)
   - preplace 17.10 s (0.200, −0.300, 0.220) yaw 30 — 10 s/m × 0.500 m
   - place 19.10 s (0.200, −0.300, 0.070) yaw 30; gripper opened at 21.10 s; postplace 23.10 s
   - Object after release: (0.200, −0.300, 0.020) yaw −60, equal to the goal to 1e-12.
   - If the real object was 1 cm and 3° off from the perceived pose, the open-loop plan leaves it at (0.200, −0.310, 0.020) yaw −57: the perception error passes straight to the placement.
2. **Meter stick, quasi-static, equal µ at both fingers** (our re-creation of MR Example 12.10; the stick slides on the finger with the smaller normal force — derived from horizontal force balance with equal µ). Left finger 0.10 m fixed, right finger from 0.60 m inward in 1 mm steps, COM starts at 0.50 m:
   - moved 0.000: N_L = 0.200 mg, N_R = 0.800 mg
   - moved 0.100: xR = 0.500, COM 0.400, N_L 0.250, N_R 0.750, mode SlR (left slides)
   - moved 0.200: xR = 0.400, COM 0.300, 0.333 / 0.667, SlR
   - moved 0.299: COM 0.201, 0.498 / 0.502, SlR
   - moved 0.300: xR = 0.300, COM 0.200 (midpoint), 0.500 / 0.500, SlSr
   - moved 0.400: COM 0.150; moved 0.490: xR 0.110, COM 0.105; SlSr
   - COM stayed between the fingers at every step: True.
3. **Dynamic grasp, MR Example 12.9** (m = 1 kg, g = 9.81 m/s²; wrenches (m_z, f_x, f_y); F1 = (−4, −1, 1)/√2, F2 = (−2, 1, 1)/√2, F3 = (1, −1, 0)). Solving k1F1 + k2F2 + k3F3 + (0, 0, −mg) = (0, m a_x, 0):
   - a_x = 0: k = (−3.468, 17.342, 14.715) → RR inconsistent (fingers at rest cannot hold it)
   - −0.5g: (−1.734, 15.608, 17.168) → inconsistent
   - −1g: (0, 13.873, 19.62) → consistent (boundary)
   - −2g: (3.468, 10.405, 24.525) → consistent
   - −3g: (6.937, 6.937, 29.43) → consistent
   - −5g: (13.873, 0, 39.24) → consistent (boundary)
   - −6g: (17.342, −3.468, 44.145) → inconsistent
   - MR's closed form k1 = −(a_x + g)m/(2√2), k2 = (a_x + 5g)m/(2√2), k3 = −(a_x − 3g)m/2 matches the linear solve. Feasible range −5g ≤ a_x ≤ −g, as in MR.

## Exercises (with worked answers)

1. **Understanding.** Why does MR solve contact problems by enumerating contact modes rather than by solving one set of equations, and what does it mean that a problem can be "ambiguous" or "inconsistent"?
   *Answer:* Each mode (R, S or B at each contact) brings different constraints: a sticking contact fixes relative motion and allows any force inside the cone; a sliding contact allows motion along one direction and forces only on the cone edge; a breaking contact allows no force. Which equations hold depends on which mode occurs, so MR checks each mode for a consistent wrench and acceleration (p. 495). With rigid bodies and Coulomb friction, more than one mode can be consistent (ambiguous) or none (inconsistent) (pp. 495–496). Kroemer et al. describe the same structure as a hybrid system with mode switches at contact changes (§2.2).

2. **Hand calculation.** (a) In the meter-stick setup (fingers at 0.10 m and 0.60 m, COM at 0.50 m), compute both normal forces as fractions of mg and say which finger slides first. (b) Find where the COM is when the stick switches to sliding on both fingers. (c) In MR Example 12.9 with m = 1 kg and g = 9.81 m/s², compute k1, k2, k3 for a_x = −2g and decide whether RR is consistent.
   *Answer:* (a) N_L = (0.60 − 0.50)/(0.60 − 0.10) = 0.2 mg; N_R = (0.50 − 0.10)/0.50 = 0.8 mg. The right finger can supply more friction (µN_R > µN_L), so it sticks and the left finger slides (mode SlR, MR p. 498). (b) While the stick rides the right finger, after the finger moves s the COM is at 0.50 − s and the midpoint is (0.10 + 0.60 − s)/2. Equal: 0.50 − s = 0.35 − s/2, so s = 0.30; the COM is at 0.20 m, midway between 0.10 and 0.30 (printed: moved 0.300, COM 0.200). (c) k1 = −(−2g + g)/(2√2) = g/(2√2) = 3.468; k2 = (−2g + 5g)/(2√2) = 3g/(2√2) = 10.405; k3 = −(−2g − 3g)/2 = 2.5g = 24.525. All nonnegative, so RR is consistent (MR p. 498).

3. **Boundary / counterexample.** Give three ways the example's conclusions fail outside their assumptions.
   *Answer:* (i) The meter-stick result needs slow motion: moving the finger fast requires a large stick acceleration that friction at the right finger cannot provide, and the stick can fall (MR p. 498). (ii) With µ_s > µ_k a real stick chatters between SlR and RSr near the centre instead of staying in SlSr (MR p. 499). (iii) The pick-and-place plan is open loop: it assumes the perceived object pose is exact and that the object does not slip in the closed gripper (T3). In the example a 1 cm, 3° perception error leaves the object at (0.200, −0.310) with yaw −57° instead of (0.200, −0.300) with yaw −60°. If the object slipped, ᴳXᴼ would not be constant and the composition rule itself would fail.

4. **Transfer / method choice.** Choose an approach for each task: (a) moving a box too large to grasp across a table; (b) sorting varied household items from a bin when placement can be rough; (c) inserting a tight peg into a hole; (d) a robot that must tell whether a cabinet door is locked.
   *Answer:* (a) Non-prehensile manipulation such as quasi-static pushing, planned with the contact-mode and friction analysis of MR §12.3 (pushing a sofa is MR's own example, p. 495). (b) Pick-and-place with learned perception; Tedrake notes such systems handle diverse objects when placement accuracy is not critical, often without accurate shape, mass or friction models (T1). Pointers: `behavior-cloning`, `diffusion-policy`. (c) Force-controlled insertion with commanded wrenches chosen to avoid jamming; check whether the contacts could balance the commanded wrench (MR Example 12.12). (d) Interactive perception: pull on the door and observe the result, because some properties are only reliably known through action (Kroemer et al. §2.3).

## Chinese terminology

| English | Chinese | note |
|---|---|---|
| robotic manipulation | 机器人操作 | catalogue |
| manipulator | 机械臂（操作臂） | |
| grasping / grasp-and-carry | 抓取 / 抓取搬运 | |
| non-prehensile manipulation (pushing, pivoting) | 非抓取式操作（推动、绕支点转动） | "non-prehensile" not used by our sources; gloss if used |
| pick and place | 拾取与放置（抓放） | |
| pregrasp pose / grasp pose | 预抓取位姿 / 抓取位姿 | |
| keyframe | 关键帧 | |
| first-order hold / slerp | 一阶保持（线性插值）/ 球面线性插值（slerp） | |
| contact kinematics | 接触运动学 | |
| impenetrability constraint | 不可穿透约束 | |
| contact label R / S / B | 接触标签 R（滚动/粘滞）、S（滑动）、B（分离） | |
| contact mode | 接触模式 | new |
| Coulomb friction / friction cone | 库仑摩擦 / 摩擦锥 | as grasping |
| static / kinetic friction coefficient | 静摩擦系数 / 动摩擦系数 | |
| wrench / twist / wrench cone | 力旋量 / 运动旋量 / 力旋量锥 | as rigid-transformations |
| quasi-static | 准静态 | new |
| dynamic grasp | 动态抓取 | new |
| ambiguous / inconsistent problem | 多解问题（歧义）/ 无解问题（不相容） | |
| jamming / wedging | 卡阻 / 楔紧 | new |
| complementarity problem | 互补问题 | |
| underactuated | 欠驱动 | existing usage |
| hybrid system / mode | 混合系统 / 模态 | existing usage |
| interactive perception | 交互式感知 | as robotics-overview |
| open-world | 开放世界 | |
| task family | 任务族 | as robotics-overview |
| object-centric | 以物体为中心 | |
| centre of mass | 质心 | existing usage |
| normal force | 法向力 | |

## Pitfalls for the writer

- **"Quasi-static" ≠ "static".** Things move, but slowly enough that inertia is ignored and forces balance at every instant (MR p. 496).
- **R means rolling *or* sticking.** MR's R label includes no relative motion at all (p. 466). Do not translate R as "rolling" alone.
- **3ⁿ modes** is the count of label combinations; many are infeasible (MR p. 469). The PDF text shows "3n" because the superscript was lost.
- **Ambiguity/inconsistency** comes from the rigid-body + Coulomb idealisation, not from real physics having no answer (MR pp. 495–496). Keep that framing.
- **Meter-stick numbers** in our example assume equal µ at both fingers and come from our statics; MR's text gives the qualitative result (SlR, then SlSr at the midpoint, never falls). Attribute the qualitative story to MR and the numbers to the example.
- **Dynamic grasp range** −5g ≤ a_x ≤ −g belongs to MR's specific geometry (contacts at (−3, −1) and (1, 1), µ = 1 and 0). Do not generalise it.
- **Tedrake's notes are working course notes** (last commit before the cutoff: 2026-05-02). Say "Tedrake's course notes", not "a textbook"; avoid "recent" claims about pick-and-place systems beyond what the notes say, and do not add commercial examples.
- **Do not cite Mason 2018**; it was not read. Tedrake only points to it.
- **Learning:** Kroemer et al. argue learning will be central; do not claim any learned method "solves" manipulation, and keep VLA/diffusion details to their own topics.
- **Kroemer et al.'s MDP/task-family framing** is already in `robotics-overview`; mention, don't re-teach.
- **Grasp analysis** (form/force closure, quality metrics) belongs to `grasping`; one paragraph and a pointer.
- The pick-and-place poses, timings and errors in the example are synthetic and planar-yaw only; Tedrake's demo is full 3D with Drake. Do not imply the example uses Drake.
