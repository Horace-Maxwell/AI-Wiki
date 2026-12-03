# robot-kinematics — research fact sheet (batch 016)

Catalogue: `robot-kinematics|机器人运动学|Robot kinematics` (robotics volume, `src/data/catalogue.txt` line 776).
Researched 2026-12-03 by a Claude research subagent. Fact cutoff 2026-09-04 (sources are 1964 and 2017; nothing time-sensitive).

## Scope

**This article answers:** given the joint values of a serial (open-chain) robot arm, where is its end-effector and how is it oriented — and how do we write that map so that it is systematic and checkable? It covers: the forward-kinematics map T(θ) from joint space to SE(3); planar 2R/3R arms by trigonometry; chaining link-frame transforms T01 T12 …; the Denavit–Hartenberg (D–H) parameters (frame rules, the four parameters, special cases, conventions, the 1964 matrix method); the product-of-exponentials (PoE) formula in space and body form; how PoE and D–H relate; their trade-offs (minimal parameters vs. no link frames, conditioning near parallel axes); the fact that different joint vectors can give the same end-effector pose (pointer only).

**Belongs to neighbours (link, do not re-teach):**
- `rigid-transformations` (same batch) — SO(3), SE(3), homogeneous transforms, Rodrigues' formula, screw axes and the matrix exponential e^{[S]θ}. This article *uses* them.
- `inverse-kinematics` (separate topic, other agent) — solving T(θ) = T_desired, multiple solutions, Newton–Raphson IK. Here only a one-line pointer and the elbow-up/elbow-down example to motivate it.
- `robot-dynamics` (separate topic) — masses, torques; not covered.
- `jacobian` (published) — velocity kinematics / manipulator Jacobian is the derivative of this map; pointer only (Lynch & Park Ch. 5 not read).
- `robotics-overview` (catalogue, not yet written) — broader context.
- Closed chains / parallel mechanisms (Lynch & Park Ch. 7) not covered except that Hartenberg & Denavit's matrix method was framed for closed loops (A1A2A3A4 = I).

## Kind and level

- kind: `concept`
- level: `intermediate`

## Sources actually read

| id | what |
|---|---|
| `modern-robotics-preprint-2017-scoped-016` | Lynch & Park, *Modern Robotics*, preprint dated May 3, 2017 (hades.mech.northwestern.edu/images/7/7f/MR.pdf), text extraction, printed pages: Ch. 4 opening pp. 137–140; §4.1 and §4.1.1 pp. 140–142; §4.1.2 Examples 4.1 and start of 4.2 pp. 143–144; §4.1.3 pp. 148–150 (to start of Example 4.6); §4.3 Summary pp. 158–159; §4.4 Software p. 159; §4.5 Notes and References p. 160; Appendix C pp. 585–596; bibliography entries [20], [34], [132]. |
| `hartenberg-denavit-kinematic-synthesis-1964-scoped-016` | R. S. Hartenberg & J. Denavit, *Kinematic Synthesis of Linkages* (McGraw-Hill, 1964), Cornell eCommons / KMODDL scan with text layer (hdl.handle.net/1813/58640). Read: Preface and table of contents (front-matter file 013_001); Chapter 12 §12-1 pp. 343–344 and §12-3 "An Outline of the Matrix Method of Analysis" pp. 347–355 (file 013_013). |

Not read: Denavit & Hartenberg 1955 (J. Applied Mechanics 23:215–221) — known only from Lynch & Park's reference [34] and their remark that D&H showed four is the minimum; Brockett's PoE paper (Lynch & Park ref. [20]); Park 1994 (ref. [132]); Craig and Siciliano textbooks (not freely accessible); Lynch & Park §4.1.2 Examples 4.3–4.5, §4.2 URDF body text, Ch. 5–6.

## Key claims

1. Forward kinematics is the computation of the end-effector frame's position and orientation from the joint coordinates θ; for an open chain with fixed frame {s} and end-effector frame {b} it is the map T(θ) giving {b} in {s}. [lynch-park Ch. 4 opening p. 137; §4.3 p. 158]
2. For a planar 3R chain with link lengths L1, L2, L3: x = L1 cos θ1 + L2 cos(θ1+θ2) + L3 cos(θ1+θ2+θ3), y = analogous with sin, φ = θ1+θ2+θ3; if only (x, y) matters the task space is the plane and Eq. 4.3 is dropped. [lynch-park Eqs. 4.1–4.3, p. 137]
3. A more systematic method attaches a frame to each link and multiplies homogeneous transforms, T04 = T01 T12 T23 T34, where each T_{i−1,i} depends only on θi and the last one is constant. [lynch-park Eq. 4.4–4.5, pp. 137–138]
4. Alternatively, define the home configuration M of the end-effector at θ = 0 and treat each revolute joint as a zero-pitch screw axis; the planar 3R forward kinematics becomes T04 = e^{[S1]θ1} e^{[S2]θ2} e^{[S3]θ3} M, which needs no link frames — only {0} and M. [lynch-park Eqs. 4.6–4.11, pp. 138–140]
5. For a revolute joint the screw axis in the base frame is S = (ω, v) with ω the unit axis direction and v = −ω × q for any point q on the axis; for a prismatic joint ω = 0 and v is the unit direction of translation. [lynch-park §4.1.1, p. 142]
6. Space form of the PoE: T(θ) = e^{[S1]θ1} ⋯ e^{[Sn]θn} M; it needs M, the screw axes S1…Sn expressed in the base frame at the home position, and the joint values. [lynch-park Eq. 4.14, p. 142]
7. The derivation views each joint as applying a screw motion to all links outboard of it: start with the most distal joint moving M, then work inward. [lynch-park §4.1.1, pp. 141–142, Fig. 4.2]
8. Body form: T(θ) = M e^{[B1]θ1} ⋯ e^{[Bn]θn} with Bi = [Ad_{M^{-1}}] Si, the joint screw axes expressed in the end-effector frame at the home position; obtained from the identity e^{M^{-1}PM} = M^{-1} e^{P} M. [lynch-park Eq. 4.16, pp. 148–149]
9. In the space form a proximal joint's space-frame screw axis is unaffected by distal joint motion; in the body form a distal joint's body-frame screw axis is unaffected by proximal motion — which is why axes need only be found at the zero position. [lynch-park §4.1.3, p. 150]
10. Lynch & Park's 3R spatial chain example lists ω1 = (0,0,1), ω2 = (0,−1,0), ω3 = (1,0,0) with q2 = (L1,0,0), q3 = (0,0,−L2) and M = [[0,0,1,L1],[0,1,0,0],[−1,0,0,−L2],[0,0,0,1]]. [lynch-park Example 4.1, pp. 143–144]
11. D–H uses the minimum number of parameters: 3n numbers for an n-joint robot's structure plus n joint values; PoE uses 6n numbers for the screw axes plus n joint values (plus M), and Lynch & Park prefer PoE. [lynch-park Ch. 4 opening, p. 140]
12. D–H frame rules: ẑi lies along joint axis i; the origin of {i−1} is where the common perpendicular of axes i−1 and i meets axis i−1; x̂ points along that perpendicular from axis i−1 toward axis i; ŷ completes a right-handed frame. [lynch-park App. C.1, pp. 585–586, Fig. C.1]
13. The four D–H parameters (Lynch & Park's convention): link length a_{i−1} (length of the common perpendicular; not necessarily the physical link length), link twist α_{i−1} (angle from ẑ_{i−1} to ẑi about x̂_{i−1}), link offset d_i (along ẑi), joint angle φi (from x̂_{i−1} to x̂i about ẑi). For an all-revolute chain only φi vary; for a prismatic joint d_i is the variable. [lynch-park App. C.1, pp. 587–588]
14. Special cases: intersecting adjacent axes → a = 0, x̂ normal to the plane of the two axes (sign choice free); parallel axes → a one-parameter family of common perpendiculars, choose one giving many zero parameters. [lynch-park App. C.1, p. 587]
15. Not every pair of frames can be related by D–H parameters (e.g., a pure translation along ŷ), because only rotations and translations along x̂ and ẑ are allowed; the four-parameter count comes from the frame rules, and Denavit and Hartenberg showed four is the minimum. [lynch-park App. C.2, pp. 589–590, Fig. C.3]
16. Lynch & Park's link transform is T_{i−1,i} = Rot(x̂, α_{i−1}) Trans(x̂, a_{i−1}) Trans(ẑ, d_i) Rot(ẑ, φ_i); the forward kinematics is the product of these. [lynch-park App. C.3, pp. 590–591]
17. Conventions differ: some authors align the joint axis with x̂ instead of ẑ, so the link frames must be specified together with the parameter values. [lynch-park App. C.2 p. 590; §4.5 p. 160; C.6 p. 595]
18. In Lynch & Park's D–H table for the 3R spatial chain, the parameters are (α, a, d, φ) = (0, 0, 0, θ1), (90°, L1, 0, θ2 − 90°), (−90°, L2, 0, θ3) — note the joint-angle offset of −90° that D–H frames can force. [lynch-park Example C.1, p. 591]
19. PoE can be derived from D–H: writing T_{i−1,i} = M_i e^{[A_i]θ_i} and repeatedly applying M e^{P} M^{-1} = e^{MPM^{-1}} gives e^{[S1]θ1}⋯e^{[Sn]θn} M with [Si] = (M1⋯M_{i−1})[Ai](M1⋯M_{i−1})^{-1} and M = M1⋯Mn. [lynch-park App. C.5, pp. 593–595, Eqs. C.10–C.13]
20. D–H parameters can be ill-conditioned: when adjacent axes are nearly parallel, the common normal can change wildly with small changes in axis orientation, which makes measuring and identifying D–H parameters of real (imperfect) robots hard. [lynch-park App. C.6, p. 595]
21. PoE advantages listed by Lynch & Park: base and end-effector frames can be chosen arbitrarily, no link frames, revolute and prismatic joints handled uniformly, parameters have a direct screw interpretation, and Jacobian columns are the configuration-dependent joint screws; they conclude there is little reason to use D–H for open chains. (This is the authors' stated preference.) [lynch-park App. C.6, pp. 595–596; §4.5 p. 160]
22. Lynch & Park attribute D–H to Denavit & Hartenberg (ASME J. Applied Mechanics 23:215–221, 1955) and the PoE formula to Brockett (paper at the International Symposium on the Mathematical Theory of Networks and Systems, Beer Sheva, 1983 in their bibliography); they state most of the kinematics literature uses D–H. [lynch-park §4.5 p. 160; bibliography [20], [34]]
23. In 1964 Hartenberg and Denavit described a mechanism as a sequence of connections (pairs), each described by four parameters, written as a symbolic equation and then replaced term by term by matrices for algebraic analysis. [hartenberg-denavit §12-3, p. 347]
24. They treat the revolute and prismatic pairs as limiting cases of the screw pair — zero lead and infinite lead respectively — among the six lower pairs (revolute, prismatic, screw, cylindric, spheric, planar). [hartenberg-denavit §12-3, p. 348]
25. Successive pair axes are related through their unique common perpendicular; x axes are chosen along the common perpendiculars and the parameters a, α, θ, s define the relative position of successive link coordinate systems. [hartenberg-denavit §12-3, pp. 348–349, Fig. 12-3]
26. Their change of coordinates between adjacent link systems is a 4×4 matrix (Eq. 12-9) whose first row is (1, 0, 0, 0) and whose first column carries (a cos θ, a sin θ, s) — the homogeneous coordinate sits in the first position — and whose rotation block equals Rot(z, θ)Rot(x, α). [hartenberg-denavit Eq. 12-9, p. 353]
27. For a closed chain the product of the successive matrices around the loop must equal the identity (A1A2A3A4 = I), from which displacement equations follow purely algebraically; they work the Hooke joint as an example. [hartenberg-denavit Eqs. 12-10 to 12-16, pp. 353–355]
28. Their preface describes Chapter 12 as summarising the authors' previous work on analysing spatial mechanisms by matrix algebra. [hartenberg-denavit Preface, front matter]
29. Different joint vectors can produce the same end-effector position (e.g., elbow-up/elbow-down of a 2R arm); finding them is inverse kinematics. [our computation in example.py §3; IK itself is the `inverse-kinematics` topic — no source claim needed beyond the definition in claim 1]

## Equations (identical in both languages)

Planar 3R:
$$x=L_1\cos\theta_1+L_2\cos(\theta_1+\theta_2)+L_3\cos(\theta_1+\theta_2+\theta_3)$$
$$y=L_1\sin\theta_1+L_2\sin(\theta_1+\theta_2)+L_3\sin(\theta_1+\theta_2+\theta_3),\qquad \phi=\theta_1+\theta_2+\theta_3$$
Chain of link transforms:
$$T_{0,n}(\theta)=T_{01}(\theta_1)\,T_{12}(\theta_2)\cdots T_{n-1,n}(\theta_n)$$
Revolute joint screw axis:
$$\mathcal{S}_i=\begin{bmatrix}\omega_i\\ v_i\end{bmatrix},\qquad v_i=-\omega_i\times q_i$$
PoE, space and body forms:
$$T(\theta)=e^{[\mathcal{S}_1]\theta_1}\cdots e^{[\mathcal{S}_n]\theta_n}M=M\,e^{[\mathcal{B}_1]\theta_1}\cdots e^{[\mathcal{B}_n]\theta_n},\qquad \mathcal{B}_i=[\mathrm{Ad}_{M^{-1}}]\mathcal{S}_i$$
Exponential of a unit revolute screw (from rigid-transformations; Lynch & Park Prop. 3.25):
$$e^{[\mathcal{S}]\theta}=\begin{bmatrix}e^{[\omega]\theta} & \big(I\theta+(1-\cos\theta)[\omega]+(\theta-\sin\theta)[\omega]^2\big)v\\ 0 & 1\end{bmatrix}$$
D–H link transform (Lynch & Park convention):
$$T_{i-1,i}=\mathrm{Rot}(\hat x,\alpha_{i-1})\,\mathrm{Trans}(\hat x,a_{i-1})\,\mathrm{Trans}(\hat z,d_i)\,\mathrm{Rot}(\hat z,\phi_i)$$

Symbols: θ joint vector; T(θ) end-effector configuration in the base frame; M end-effector configuration at θ = 0; S_i screw axis of joint i in the base frame (ω unit axis, v linear part, q point on the axis); B_i same axis in the end-effector frame at home; Ad_X the 6×6 adjoint of X ∈ SE(3), Ad = [[R, 0],[[p]R, R]]; α, a, d, φ D–H twist, length, offset, joint angle.

## Worked example (`example.py`, output in `example.stdout.txt`)

Deterministic (one fixed-seed RNG, seed 16), numpy only, verified identical output under numpy 1.26.4 and 2.x, CPython 3.12, ~0.1 s. Original code; formulas follow Lynch & Park.

1. **Planar 3R**, L = (1.0, 0.8, 0.5), θ = (30°, 45°, −60°): trigonometry gives x = 1.5560, y = 1.4022, φ = 15.0°. Space screws S1 = (0,0,1, 0,0,0), S2 = (0,0,1, 0,−1.00,0), S3 = (0,0,1, 0,−1.80,0); body screws B1 = (0,0,1, 0,2.30,0), B2 = (0,0,1, 0,1.30,0), B3 = (0,0,1, 0,0.50,0). T(θ) rotation block [[0.9659, −0.2588],[0.2588, 0.9659]] (15°), position (1.5560, 1.4022, 0). Link-frame product = PoE space ok; PoE body = PoE space ok; trig = T position ok.
2. **Order matters:** multiplying the exponentials in reverse order gives tip (2.6557, 1.5469) instead of (1.5560, 1.4022).
3. **Same position, two joint vectors** (2R, L = 1.0, 0.8): (30°, 45°) and (69.7298°, −45°) both reach (1.0731, 1.2727). Reachable radius range [0.2, 1.8]. (Pointer to `inverse-kinematics`.)
4. **Spatial 3R (Lynch & Park Example 4.1 / C.1)** with L1 = 1.0, L2 = 0.8: the D–H chain (table of Example C.1) at θ = 0 equals M (ok); PoE vs D–H agree on 1000 random joint vectors (max entry difference below 1e-12: ok). Using v3 = (0, +L2, 0) instead of (0, −L2, 0) gives a max entry difference of 0.9024 at (20°, 30°, 40°). Parameter counts for n = 3: D–H structure 9, PoE screws 18 plus M.
5. **Conditioning:** axis 1 = z-axis; axis 2 through (1,0,0). Exactly parallel: a = 1.0000, common-normal foot undefined (any height). Tilt axis 2 by 1e-3 toward x: the axes now intersect, a = 0.0000 and the normal's foot jumps to z = −1000.0. Tilt by 1e-3 toward y: a = 1.0000, foot at z = 0.0. In both tilts the PoE screw axis changes by only 0.0010 (max entry).

## Exercises (with worked answers)

1. **Understanding.** Why does the space-form PoE need screw axes only at the home position, even though the axes physically move when the arm moves?
   *Answer:* In e^{[S1]θ1}⋯e^{[Sn]θn}M the rightmost factors act first: joint n moves M, then joint n−1 moves the result, and so on. When joint i acts, the joints *proximal* to it (1…i−1) have not moved yet in this ordering, so axis i is still where it was at home, expressed in the fixed frame (Lynch & Park §4.1.3, p. 150). The body form reverses the reasoning with axes in the end-effector frame.

2. **Hand calculation.** Planar 2R arm, L1 = 1, L2 = 0.8. (a) Find (x, y) at θ = (30°, 45°). (b) Write S2 for joint 2 (axis along ẑ through (L1, 0, 0)). (c) Check that e^{[S2]θ2} leaves the point (1, 0, 0) fixed.
   *Answer:* (a) x = cos 30° + 0.8 cos 75° = 0.8660 + 0.8·0.2588 = 1.0731; y = sin 30° + 0.8 sin 75° = 0.5 + 0.8·0.9659 = 1.2727 (matches the program). (b) ω = (0,0,1), q = (1,0,0): ω × q = (0·0 − 1·0, 1·1 − 0·0, 0) = (0, 1, 0), so v = (0, −1, 0) and S2 = (0,0,1, 0,−1,0) (the program's −1.00 for L1 = 1). (c) The point lies on the axis; a zero-pitch screw rotates about its axis, so points on it do not move. Algebraically, the new point is e^{[ω]θ}(1,0,0) + G(θ)v. For ω = ẑ, e^{[ω]θ}(1,0,0) = (cos θ, sin θ, 0), and G(θ)v = (Iθ + (1−cos θ)[ẑ] + (θ − sin θ)[ẑ]²)(0,−1,0) = (0,−θ,0) + (1−cos θ)(1,0,0) + (θ − sin θ)(0,1,0) = (1 − cos θ, −sin θ, 0); sum = (1, 0, 0). ✓

3. **Boundary / counterexample.** An engineer measures a real arm whose joint-2 and joint-3 axes are nominally parallel, fits D–H parameters, and finds d jumped from 0 to about −1000 mm between two calibration runs while a stayed near the link length or dropped to 0. Is the robot broken?
   *Answer:* Probably not. Near-parallel axes make the common normal ill-defined: a tiny tilt can make the axes intersect far away (a → 0, foot → large |d|) or remain skew with the foot near the origin (program §5: tilt 1e-3 gives z = −1000 or 0). Lynch & Park App. C.6 name exactly this ill-conditioning. The physical axes barely changed — the PoE screw axis moved only 1e-3. Use a parametrization that is continuous in the axis (PoE), or a D–H variant designed for parallel axes (not covered by our sources).

4. **Transfer / method choice.** You must (i) model a new 6-joint arm from a CAD file for simulation, (ii) read an old paper's table of a, α, d, θ for a PUMA-like arm, (iii) calibrate a robot from measurements. Which representation for each and what to watch?
   *Answer:* (i) PoE: pick any base frame and home pose M, read each joint's axis direction and a point from CAD, compute S_i; no link frames needed (Lynch & Park §4.1). URDF stores joints and links in parent–child form (§4.3 summary) and also avoids D–H. (ii) D–H table: first find out which convention the paper uses (joint axis along ẑ vs x̂; Rot(x)…Rot(z) as in Lynch & Park vs Rot(z)…Rot(x) as in Hartenberg & Denavit's 1964 Eq. 12-9); the table is meaningless without the frame drawing (C.2, C.6). Convert to PoE via C.5 if needed. (iii) Avoid plain D–H near parallel axes (C.6 ill-conditioning); a continuous parametrization such as screw axes is better behaved.

5. **Check (optional).** Show that the two orderings Rot(x̂, α)Trans(x̂, a)Trans(ẑ, d)Rot(ẑ, φ) and Trans(x̂, a)Rot(x̂, α)Rot(ẑ, φ)Trans(ẑ, d) give the same matrix.
   *Answer:* A rotation about an axis commutes with a translation along the same axis; Lynch & Park note both swaps (C.3, p. 591).

## Chinese terminology

| English | Chinese | note |
|---|---|---|
| robot kinematics | 机器人运动学 | catalogue |
| forward kinematics | 正向运动学（正运动学） | use 正向运动学 first, 正运动学 as alias |
| inverse kinematics | 逆运动学 | catalogue |
| open chain / serial chain | 开链 / 串联链 | |
| closed chain | 闭链 | |
| joint, revolute joint, prismatic joint | 关节、转动关节、移动关节 | |
| joint variable / joint space | 关节变量 / 关节空间 | |
| link | 连杆 | |
| end-effector | 末端执行器 | |
| task space / workspace | 任务空间 / 工作空间 | |
| home (zero) configuration | 零位构型（初始位形） | prefer 零位构型 |
| product of exponentials (PoE) | 指数积公式（PoE） | |
| space form / body form | 空间形式 / 物体形式 | |
| screw axis | 螺旋轴 | consistent with rigid-transformations |
| adjoint representation | 伴随表示 | |
| Denavit–Hartenberg parameters | D–H 参数（德纳维–哈滕伯格参数） | |
| link length / link twist / link offset / joint angle | 连杆长度 / 连杆扭角 / 连杆偏距 / 关节角 | |
| common perpendicular (common normal) | 公垂线 | |
| lower pair | 低副 | |
| screw pair, lead | 螺旋副、导程 | |
| ill-conditioned | 病态 | existing zh usage in conditioning |
| calibration / identification | 标定 / 辨识 | |
| URDF | URDF（统一机器人描述格式） | |

## Pitfalls for the writer

- **Sign typo in the source's table:** Lynch & Park Example 4.1's tabular summary lists v3 = (0, L2, 0), but the text computes v3 = −ω3 × q3 = (0, −L2, 0); with (0, −L2, 0) PoE matches the Example C.1 D–H table at 1000 random configurations and (0, +L2, 0) does not (example.py §4). Use (0, −L2, 0). Mention gently if at all ("the formula v = −ω × q gives …"); don't make the article about errata.
- **"D–H" is not one convention.** Lynch & Park use Rot(x̂, α_{i−1})Trans(x̂, a_{i−1})Trans(ẑ, d_i)Rot(ẑ, φ_i); Hartenberg & Denavit 1964 Eq. 12-9 corresponds to Rot(z, θ)Trans(z, s)Trans(x, a)Rot(x, α) with the homogeneous coordinate first. The labels "standard/classic" vs "modified/Craig" are widely used but are NOT in the sources we read — avoid them or mark them as common usage without citing.
- **Do not cite the 1955 paper as read.** Attribute its venue/date via Lynch & Park ref. [34]. Brockett's PoE paper date: Lynch & Park's bibliography says 1983 (Beer Sheva symposium); other sources sometimes give 1984 for the proceedings — use "Lynch & Park cite Brockett (1983)".
- **Parameter counting:** D–H "3n structural + n joint" vs PoE "6n screw numbers + n joint" — Lynch & Park's p. 140 count does not mention M; we add "plus M". Also App. C.1 says "4n D–H parameters" including the joint variables. Keep these consistent.
- **The PoE preference is the authors' opinion**, strongly stated (C.6: little reason to use D–H). Present it as Lynch & Park's view; D–H remains widespread (they themselves say most literature uses it).
- **The ill-conditioning demo** (example §5) is our own construction illustrating C.6's statement; numbers like −1000 are from our toy geometry.
- **Multiple IK solutions** (example §3) are only a motivation; don't derive IK formulas beyond what the code shows — that topic belongs to `inverse-kinematics`.
- **Hartenberg & Denavit's matrix in 12-9 is a change of coordinates from system 2 to system 1** (it maps coordinates in the later frame to the earlier one) — same meaning as T_{i−1,i} acting on points expressed in {i}.
- Velocity kinematics / Jacobian: Lynch & Park Ch. 5 was not read; the only Jacobian-related statement allowed is C.6's remark that Jacobian columns are the configuration-dependent joint screws.
- OCR of the 1964 scan is imperfect (Greek letters garbled); the matrix entries above were reconstructed from the OCR and cross-checked against the Hooke-joint matrices on p. 354 (a = s = 0). Quote structure, not exact typography.
