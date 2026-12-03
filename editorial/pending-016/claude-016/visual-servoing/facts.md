# visual-servoing — research fact sheet (batch 016)

Catalogue: `visual-servoing|视觉伺服|Visual servoing` (robotics volume, `src/data/catalogue.txt` line 796).
Researched 2026-12-03 by a Claude research subagent. Fact cutoff 2026-09-04 (sources are 1996 and 2006; nothing time-sensitive).

## Scope

**This article answers:** how can camera measurements be put directly inside a robot's feedback loop, so that the robot moves until what the camera sees matches a goal? It covers: the definition and camera configurations (eye-in-hand vs. fixed camera); the error e = s(m, a) − s*; the interaction matrix (feature Jacobian) L_s with ṡ = L_s v_c; the velocity control law v_c = −λ L̂⁺ e; image-based visual servoing (IBVS) with point features — derivation of the point interaction matrix, the depth Z problem, how many points are needed, the three common choices of L̂ (current, desired, mean); the geometric interpretation (camera retreat / advance under rotation about the optical axis); stereo IBVS (rank-3 per point); position-based visual servoing (PBVS) with two choices of pose error; Lyapunov stability conditions, local minima, and robustness trade-offs between IBVS and PBVS; a short history (term from 1979, Sanderson–Weiss 1980 taxonomy, dynamic look-and-move).

**Belongs to neighbours (link, do not re-teach):**
- `image-formation` (published) — pinhole projection, intrinsics, normalized coordinates. Used here, not derived.
- `jacobian`, `pseudoinverse` (published) — the general objects; here only their use.
- `rigid-transformations`, `robot-kinematics`, `inverse-kinematics` (published) — camera velocity screws, mapping a camera velocity to joint velocities through the robot Jacobian (not covered by our sources in detail). A related pair `inverse-kinematics`–`visual-servoing` already exists in `relationships.ts`.
- `pose-estimation` (published) — PBVS needs a pose estimate (the "3-D localization" problem); Chaumette & Hutchinson explicitly leave pose estimation and feature tracking out of scope.
- `stereo-vision` (published) — triangulation and epipolar geometry; only the rank-3 consequence is used here.
- `optical-flow` (published) — feature tracking between frames, not covered.
- `pid-control` (published) — the classical feedback-loop vocabulary (gain, convergence); visual servoing uses a proportional law on an image error.
- `state-estimation` (this batch) — estimating depth/pose online is an estimation problem; pointer only.
- Advanced methods (2½-D / hybrid visual servoing, partitioned IBVS, image moments, target tracking, Part II of the tutorial) — NOT read; mention only as "later work" with no detail.

## Kind and level

- kind: `concept`
- level: `advanced` (needs Jacobians, pseudoinverses, projection geometry and Lyapunov ideas)

## Sources actually read

| id | what |
|---|---|
| `chaumette-hutchinson-vs-part1-2006-scoped-016` | F. Chaumette & S. Hutchinson, "Visual Servo Control, Part I: Basic Approaches", IEEE Robotics & Automation Magazine 13(4):82–90, Dec. 2006. Author-hosted PDF at faculty.cc.gatech.edu/~seth/ResPages/pdfs/ChaHut06.pdf (9 pages, text layer). Read in full, pp. 82–90, including figure captions and the reference list. |
| `hutchinson-hager-corke-vs-tutorial-1996-scoped-016` | S. Hutchinson, G. D. Hager & P. I. Corke, "A Tutorial on Visual Servo Control", IEEE Trans. Robotics and Automation 12(5):651–670, Oct. 1996. Author-hosted scan at faculty.cc.gatech.edu/~seth/ResPages/pdfs/HutHagCor96.pdf (no text layer; read via OCR at 200 dpi). Read pp. 651–656 only: abstract, §I Introduction, §II-A–E (coordinate transformations, rigid-body velocity, projection models, image features, camera configuration), §III Servoing architectures (to the start of p. 656 text on positioning accuracy). NOT read: §IV PBVS, §V IBVS, §VI tracking, §VII, pp. 657–670. |

Not read: Part II (Chaumette & Hutchinson 2007); Espiau, Chaumette & Rives 1992; Malis 2004; Corke & Hutchinson 2001; Chaumette 1998; Weiss/Sanderson originals; Hill & Park 1979; Shirai & Inoue; Corke's book/toolbox; the Springer Handbook chapter. All attributions to these are "as cited by" the two tutorials.

## Key claims

Abbreviations: CH06 = `chaumette-hutchinson-vs-part1-2006-scoped-016`; HHC96 = `hutchinson-hager-corke-vs-tutorial-1996-scoped-016`.

1. Visual servo control is the use of computer-vision data to control the motion of a robot; the camera may be mounted on the robot (eye-in-hand, the tutorial's main case) or fixed in the workspace observing the robot. [CH06 p. 82, Introduction]
2. All vision-based control schemes aim to drive an error e(t) = s(m(t), a) − s* to zero, where m are image measurements (e.g., point coordinates), a are extra parameters (e.g., coarse intrinsics or a 3-D object model), s is a k-vector of visual features and s* their desired values. [CH06 p. 82, eq. (1)]
3. Part I treats a fixed goal and motionless target (s* constant, s changes only through camera motion) and a camera with 6 DOF. [CH06 p. 82]
4. Schemes differ mainly in how s is chosen: IBVS uses features immediately available in the image; PBVS uses 3-D parameters that must be estimated from image measurements. [CH06 p. 82]
5. With camera spatial velocity v_c = (v_c, ω_c), the features obey ṡ = L_s v_c, where L_s ∈ R^{k×6} is the interaction matrix (also called the feature Jacobian); for constant s*, ė = L_e v_c with L_e = L_s. [CH06 p. 82, eqs. (2)–(3)]
6. Imposing an exponential decoupled decrease ė = −λe gives v_c = −λ L_e⁺ e with L_e⁺ the Moore–Penrose pseudoinverse, (L_eᵀL_e)⁻¹L_eᵀ when L_e has full rank 6; since L_e is never known exactly, the implemented law is v_c = −λ L̂_e⁺ e with an approximation L̂_e⁺. [CH06 p. 83, eqs. (4)–(5)]
7. For a point X = (X, Y, Z) in the camera frame, the normalized image coordinates are x = X/Z, y = Y/Z, obtained from pixel coordinates using intrinsics (principal point, focal length, pixel ratio). [CH06 p. 83, eq. (6)]
8. Differentiating the projection and using Ẋ = −v_c − ω_c × X yields the 2×6 point interaction matrix of eq. (11); it contains the depth Z, so any scheme using it must estimate or approximate Z, and the intrinsics enter through x, y. [CH06 p. 83, eqs. (7)–(11)]
9. Controlling 6 DOF needs at least three points (k ≥ 6); with exactly three points there are configurations where L_x is singular and four distinct camera poses with e = 0 that cannot be distinguished, so more than three points are usually used. [CH06 p. 83]
10. Common choices for L̂_e⁺: L_e⁺ with the current depths (requires depth estimates at each iteration); L_{e*}⁺ evaluated at the goal (constant, needs only the desired depths); and (½(L_e + L_{e*}))⁺, credited to Malis (2004). [CH06 pp. 83–84]
11. In the tutorial's simulation of a large displacement (no noise, no modelling error): L_{e*}⁺ converges but behaves poorly for roughly the first 30 iterations; L_e⁺ gives nearly straight image trajectories but worse 3-D behaviour and large initial velocities (high condition number); the mean choice gives smooth image and 3-D trajectories. [CH06 p. 84, Figs. 2–4]
12. For a pure rotation about the optical axis, using L_e⁺ makes image points move on straight lines, which the camera realises by rotating while retreating along the optical axis (coupling between the third and sixth columns of L); at a rotation of π no rotation is induced at all; L_{e*}⁺ instead induces rotation with an unexpected forward motion; the mean choice yields a pure rotation. The effect fades for small errors. [CH06 pp. 84–85, Fig. 5]
13. With a calibrated stereo pair one can stack left and right coordinates of a point; its 4×6 interaction matrix has rank 3 (epipolar constraint: a 3-D point has three independent parameters), two points give rank 5, so at least three points are still needed. [CH06 p. 86, eq. (12)]
14. PBVS defines s from the camera pose relative to a reference frame; estimating that pose from one image needs the intrinsics and a 3-D model of the object (the 3-D localization problem, outside the tutorial's scope). [CH06 p. 86]
15. With s = (ᶜt_o, θu) (object origin in the camera frame and angle-axis of the rotation to the goal), the law makes the rotation follow a geodesic with exponentially decreasing speed and the object origin move on a straight line in the image, but the camera path is not straight. [CH06 p. 87, eqs. (13)–(16), Fig. 7]
16. With s = (ᶜ*t_c, θu), translation and rotation decouple (v_c = −λRᵀ ᶜ*t_c, ω_c = −λθu); with perfect pose estimates the camera moves on a straight line, but image trajectories are worse and points may leave the field of view. [CH06 p. 87, eqs. (17)–(18), Fig. 8]
17. Using the Lyapunov function ℒ = ½‖e‖², global asymptotic stability holds if L_e L̂_e⁺ > 0 (positive definite); with k = 6 and full-rank matrices this holds if the approximations are not too coarse. [CH06 pp. 87–88, eq. (19)]
18. For IBVS with k > 6, L_e L̂_e⁺ ∈ R^{k×k} has rank at most 6, so it has a null space: configurations with e ∈ Ker L̂_e⁺ are local minima, and only local asymptotic stability can be shown, via the condition L̂_e⁺ L_e > 0 on the 6×6 matrix. [CH06 p. 88, eq. (20), Fig. 9]
19. The size of the neighbourhood in which IBVS converges is an open issue, though in practice it is "surprisingly quite large" (wording of the source). [CH06 p. 89]
20. PBVS is globally asymptotically stable only under the strong hypothesis of perfect pose parameters; the true condition involves the unknown real interaction matrix, and small image errors can cause large pose errors (two quite different poses can give almost the same image of four coplanar points). [CH06 p. 89, eq. (21), Fig. 10]
21. Trade-off: in IBVS, depth estimates appear only in L_e; poor estimates can destabilise the loop, but coarse estimates only perturb the trajectory, not the accuracy of the final pose; in PBVS the pose estimate appears in the error itself, so coarse estimates also bias the final pose. [CH06 p. 90, Conclusions]
22. IBVS treats the camera as a 2-D sensor and is "remarkably robust" to calibration errors and image noise, but under large displacements it can reach local minima or cross interaction-matrix singularities and may follow unpredictable Cartesian trajectories; neither scheme is superior in general. [CH06 p. 90]
23. Early work by Shirai and Inoue described using a visual feedback loop to correct robot position; the term "visual servoing" appears to have been introduced by Hill and Park in 1979 to distinguish their approach from look-then-move "blocks world" experiments, previously "visual feedback" was used. [HHC96 p. 651]
24. Combining vision and manipulation open-loop ("looking" then "moving") makes accuracy depend directly on the accuracy of the camera and the end-effector; a visual feedback loop can increase overall accuracy. [HHC96 p. 651]
25. HHC96 attribute the faster growth of the field in the early-to-mid 1990s to personal computing power becoming sufficient to analyse scenes at servo rates, replacing specialised pipelined pixel-processing hardware. [HHC96 p. 651]
26. HHC96 describe three projection models (perspective, scaled orthographic, affine) and use perspective projection throughout; they list many image-feature parameters used for servoing (point coordinates, line parameters, areas, centroids and moments, ellipse parameters). [HHC96 pp. 653–654]
27. Eye-in-hand systems need hand–eye calibration (the camera-to-end-effector pose); fixed cameras need their extrinsic pose; intrinsic calibration is needed in both cases. [HHC96 p. 655, §II-E]
28. Sanderson and Weiss (1980) classified systems by two questions: is the vision system giving set-points to joint-level controllers (dynamic look-and-move) or computing joint inputs directly (direct visual servo)? Is the error defined in 3-D task space or in image features? This gives four categories. [HHC96 p. 655, §III]
29. Nearly all implemented systems used dynamic look-and-move, because vision sampling rates are low relative to arm dynamics, many robots already accept Cartesian velocity or incremental position commands, and it keeps kinematic singularities away from the visual controller. [HHC96 pp. 655–656]
30. With an end-effector-mounted camera that observes only the target, errors in the camera–end-effector kinematic relationship cause positioning errors the system cannot observe; HHC96 say accuracy is not guaranteed unless control points on both the end-effector and the target are observed. [HHC96 p. 656]

## Equations (identical in both languages)

Error and interaction matrix:
$$e(t)=s\big(m(t),a\big)-s^{*},\qquad \dot s=L_s\,v_c,\qquad \dot e=L_e\,v_c$$
Control law:
$$v_c=-\lambda\,\widehat{L_e^{+}}\,e,\qquad L_e^{+}=\big(L_e^{\top}L_e\big)^{-1}L_e^{\top}$$
Projection and point interaction matrix:
$$x=\frac{X}{Z},\quad y=\frac{Y}{Z},\qquad L_x=\begin{bmatrix}-\frac{1}{Z}&0&\frac{x}{Z}&xy&-(1+x^{2})&y\\[2pt]0&-\frac{1}{Z}&\frac{y}{Z}&1+y^{2}&-xy&-x\end{bmatrix}$$
Lyapunov conditions:
$$\mathcal{L}=\tfrac12\lVert e\rVert^{2},\quad \dot{\mathcal{L}}=-\lambda\,e^{\top}L_e\widehat{L_e^{+}}\,e;\qquad \text{global: } L_e\widehat{L_e^{+}}>0,\qquad \text{local (IBVS, }k>6\text{): } \widehat{L_e^{+}}L_e>0$$
Depth-scaling result used in the example (our derivation, exact at the goal when all points share one depth Z*; Ẑ = cZ*):
$$\widehat{L}=L^{*}\,\mathrm{diag}\!\big(\tfrac1c,\tfrac1c,\tfrac1c,1,1,1\big)\;\Rightarrow\;\widehat{L}^{+}L^{*}=\mathrm{diag}(c,c,c,1,1,1)$$

Symbols: s visual features (k-vector); s* desired features; m image measurements; a extra parameters (intrinsics, object model); v_c = (v, ω) camera linear and angular velocity, expressed in the camera frame; L_s, L_e interaction matrix (k×6); λ > 0 gain; ⁺ Moore–Penrose pseudoinverse; hat = approximation used by the controller; X, Y, Z point coordinates in the camera frame; x, y normalized image coordinates; L* interaction matrix at the goal; c depth-estimate scale factor.

## Worked example (`example.py`, output in `example.stdout.txt`)

Original synthetic simulation (numpy only, deterministic, no randomness; ~0.4 s; identical output under numpy 1.26.4 and 2.x). Eye-in-hand camera, four points forming a 0.2 m square in the plane Z_world = 0, goal camera pose 0.5 m in front of the square looking along +z (all goal depths 0.5 m). Velocity v_c in the camera frame, applied for dt = 0.05 s per iteration through the exact SE(3) exponential; λ = 1, 300 iterations. No noise, no robot dynamics, no field-of-view limit, intrinsics known (normalized coordinates).

1. **Interaction matrix of one point** at x = 0.1, y = −0.2, Z = 0.5: rows [−2, 0, 0.2, −0.02, −1.01, −0.2] and [0, −2, −0.4, 1.04, 0.02, −0.1]. Stacked rank at the goal: 4 points → 6; 2 points → 4; 3 points → 6.
2. **Convergence** from a start 0.75 m away, offset (0.08, −0.05), rotated 20° about (1,1,0) and 30° about the optical axis; initial ‖e‖ = 1.0760.
   - L̂ = current L: ‖e‖ at k = 0/20/50/100 = 1.0760 / 0.3842 / 0.08220 / 6.32e−03; 181 iterations to ‖e‖ < 1e−4; max translational speed 0.557 m/s.
   - L̂ = L*: 1.0760 / 0.4998 / 0.12949 / 1.07e−02; 192 iterations; max speed 0.269 m/s.
   - L̂ = mean: 1.0760 / 0.4409 / 0.10378 / 8.20e−03; 186 iterations; max speed 0.238 m/s.
   - All three end with position error 0.0001 mm and rotation error 0.0000°.
   - With current L, ‖e‖(60)/‖e‖(40) = 0.3581, matching the discrete-time factor (1 − λdt)²⁰ = 0.3585 (continuous e^{−λ·dt·20} = 0.3679): the error decays exponentially as designed.
3. **Constant depth guess Ẑ** used for every point (true goal depth 0.5 m):
   - Ẑ = 0.10: ‖e‖ after 300 iterations 2.28e−02, not yet below 1e−4, position error 13.0888 mm (still converging slowly).
   - Ẑ = 0.25: ‖e‖ 2.45e−04, position error 0.1336 mm (slow).
   - Ẑ = 0.50 (correct): 184 iterations; Ẑ = 1.00: 180; Ẑ = 2.50: 181; final position errors ≤ 0.0001 mm.
   - Ẑ = 25.00: diverges, because λ·dt·Ẑ/Z* = 2.50 > 2 (discrete-time instability of the translational mode).
   - Eigenvalues of L̂⁺L* at the goal for Ẑ = c·Z*: c = 0.2 → min 0.2000, max 1.0000; c = 1 → 1, 1; c = 5 → 1, 5; c = 20 → 1, 20; c = −1 → min −1.0000 (condition (20) violated).
   - Reading: at the goal L̂ = L*·diag(1/c, 1/c, 1/c, 1, 1, 1), so L̂⁺L* = diag(c,c,c,1,1,1): underestimating depth slows the translational convergence by factor c; overestimating speeds it up; in continuous time any c > 0 satisfies the local condition, but with a sampled controller λ·dt·c must stay below 2. A wrong sign (c < 0) is unstable. The final pose, when reached, is exact — consistent with CH06's conclusion that coarse depth only perturbs the trajectory (claim 21).
4. **Pure rotation about the optical axis**, starting at the goal position (camera z = −0.5; more negative = farther from the target):
   - 90°: current L → camera z ∈ [−0.7189, −0.5000] (retreats 0.219 m, then returns); L* → z ∈ [−0.5000, −0.3271] (advances 0.173 m); mean → z stays −0.5000 (pure rotation). All end with rotation error 0.0000°.
   - 170°: current L → z down to −7.0670 (retreats about 6.6 m) but converges; L* → the camera drives forward through the target plane (z up to 6.8410, minimum point depth −6.8178 m, i.e. points end up behind the camera — physically meaningless; a real camera would lose the features or collide) and ends 176.8014° from the goal rotation; mean → pure rotation, converges.
   - This reproduces CH06's geometric interpretation (claim 12) in a toy setting.

## Exercises (with worked answers)

1. **Understanding.** IBVS works with 2-D image coordinates and never computes the camera pose. Why does it still need a depth value for each point?
   *Answer:* The interaction matrix maps camera velocity to image velocity. A camera translation moves a near point across the image faster than a far one: the translational columns contain 1/Z (eq. (11), CH06 p. 83). Rotational columns do not depend on Z. So the law v_c = −λL̂⁺e needs some value for Z — the current estimate, the desired depth (L*), or a mix. Coarse values only change the trajectory as long as the stability condition holds (CH06 p. 90).

2. **Hand calculation.** One point, only v_x and v_y are allowed (all other velocities zero). Its current normalized coordinates give e = (0.1, −0.2) and its true depth is Z = 0.5 m, λ = 1 s⁻¹. (a) Using the first two columns of L_x, find the (v_x, v_y) that gives ė = −λe. (b) If the controller uses Ẑ = 0.25 m instead, what velocity does it command, and at what rate does the error actually decay?
   *Answer:* (a) With only v_x, v_y: ẋ = −v_x/Z, ẏ = −v_y/Z. Setting ẋ = −λe_x gives v_x = λZe_x = 0.5·0.1 = 0.05 m/s; v_y = λZe_y = 0.5·(−0.2) = −0.10 m/s. (b) The controller computes v = λẐe = (0.025, −0.05) m/s, half as large. The true error rate is ė = −(Ẑ/Z)λe = −0.5e, so the error decays at rate 0.5 s⁻¹ instead of 1 s⁻¹. This is the c = 0.5 case of the diag(c, c, c, 1, 1, 1) result; the example shows c = 0.2 (Ẑ = 0.1 m) still converging slowly.

3. **Boundary / counterexample.** A student says: "With four points the stacked L is 8×6 and full rank, so IBVS with L̂ = L is globally stable." Why is that wrong?
   *Answer:* The global condition L_e L̂⁺ > 0 is on an 8×8 matrix of rank at most 6, so it can never be positive definite: it has a 2-D null space. If e lies in Ker L̂⁺, the commanded velocity is zero while e ≠ 0 — a local minimum (CH06 p. 88, Fig. 9). Only local asymptotic stability, via L̂⁺L_e > 0 on the 6×6 matrix, can be shown (eq. (20)). Separately, with only three points there are four indistinguishable poses with e = 0 (p. 83). Large rotations about the optical axis are a further practical failure mode (claim 12; example §4 at 170°).

4. **Transfer / method choice.** Choose between IBVS and PBVS (as described in CH06) for: (a) a monocular camera with rough calibration that must centre a part in the image for grasping; (b) a task where the camera must follow a straight Cartesian line to avoid obstacles, with a good 3-D model and accurate calibration; (c) a goal requiring a 160° rotation about the optical axis with point features.
   *Answer:* (a) IBVS: the error is in the image, so calibration errors and coarse depth affect only the path, not the final image alignment (CH06 p. 90). (b) PBVS with s = (ᶜ*t_c, θu): with perfect pose the camera moves straight (p. 87), but final accuracy depends on pose accuracy, and points may leave the field of view — check visibility. (c) Plain IBVS with L̂ = L would make the camera retreat far along the optical axis (example: about 6.6 m at 170°); the mean choice ½(L + L*) or a PBVS rotation (geodesic) behaves better. The advanced remedies (partitioned or hybrid schemes) are in Part II, which was not read.

5. **Discrete-time gain (optional).** The example uses λ = 1 and dt = 0.05 s. At the goal, how large can a constant depth overestimate be before the sampled loop diverges?
   *Answer:* The translational mode is multiplied by 1 − λ·dt·c per step, which must lie in (−1, 1), so c < 2/(λ·dt) = 40, i.e. Ẑ < 20 m when Z* = 0.5 m. The example's Ẑ = 25 m (c = 50, λ·dt·c = 2.5) diverges, Ẑ = 2.5 m (c = 5) converges. The continuous-time analysis in CH06 does not include this sampling effect.

## Chinese terminology

| English | Chinese | note |
|---|---|---|
| visual servoing / visual servo control | 视觉伺服 / 视觉伺服控制 | catalogue |
| image-based visual servoing (IBVS) | 基于图像的视觉伺服（IBVS） | |
| position-based visual servoing (PBVS) | 基于位置的视觉伺服（PBVS） | |
| interaction matrix | 交互矩阵 | new term in repo |
| feature Jacobian / image Jacobian | 特征雅可比（图像雅可比） | 雅可比 as in `jacobian` |
| visual feature | 视觉特征 | |
| eye-in-hand | 眼在手上（手眼相机） | new |
| fixed camera (eye-to-hand) | 固定相机（眼在手外） | "eye-to-hand" not used by sources; only as Chinese gloss |
| camera spatial velocity (velocity screw) | 相机空间速度（速度旋量） | |
| optical axis | 光轴 | as image-formation |
| normalized image coordinates | 归一化图像坐标 | image-formation uses 归一化坐标 |
| intrinsic / extrinsic parameters | 内参 / 外参 | |
| depth | 深度 | |
| Moore–Penrose pseudoinverse | 穆尔–彭罗斯伪逆 | `pseudoinverse` article title 伪逆 |
| gain | 增益 | |
| exponential decrease | 指数衰减 | |
| Lyapunov function | 李雅普诺夫函数 | new |
| global / local asymptotic stability | 全局 / 局部渐近稳定 | |
| positive definite | 正定 | |
| local minimum | 局部极小 | |
| singularity / singular configuration | 奇异 / 奇异构型 | |
| condition number | 条件数 | |
| null space (kernel) | 零空间（核） | |
| geodesic | 测地线 | |
| angle–axis (θu) | 轴角（θu） | |
| epipolar constraint | 对极约束 | stereo-vision uses 极线 |
| triangulation | 三角化 | |
| hand–eye calibration | 手眼标定 | new |
| dynamic look-and-move | 动态"看—动"结构 | |
| direct visual servo | 直接视觉伺服 | |
| field of view | 视场 | |

## Pitfalls for the writer

- **"Surprisingly quite large" convergence region** is the authors' qualitative remark; do not turn it into a guarantee.
- **The 30-iteration remark and the "large initial velocities" for L_e** describe CH06's own simulation (Figs. 2–4) — do not generalise them as laws. Our toy example's numbers (e.g., max speed 0.557 vs 0.269 m/s) are only a mild echo; the example start pose is not CH06's.
- **Retreat under optical-axis rotation**: CH06 attribute it to the choice of point features and the coupling of the third and sixth columns. At exactly π rad, L_e induces no rotation at all (CH06 p. 85, citing Chaumette 1998). Our 170° run is not π.
- **Example §4 at 170° with L***: the simulation has no visibility check, so the camera passes through the target plane. Present this as "the law commands a large forward motion; in reality the features would be lost", not as a physical trajectory.
- **The depth-scaling result diag(c,c,c,1,1,1)** is our derivation, exact only at the goal where all points share the same depth (planar target parallel to the image). Far from the goal, depths differ and the relation is approximate. Do not attribute it to CH06; CH06 only state the general condition (20) and the conclusion about coarse estimates.
- **Discrete-time limit λ·dt·c < 2** is ours (sampled-controller analysis); CH06's analysis is continuous-time.
- **History**: "Hill and Park 1979" and "Sanderson and Weiss 1980" are cited from HHC96; we did not read the originals. HHC96 say the term "appears to have been" introduced by Hill and Park — keep the hedge. Do not give Shirai & Inoue a year (HHC96 p. 651 gives none in the text we read).
- **HHC96 was read via OCR** of a scan; quote sparingly and only structure. Sections IV–VII of HHC96 were not read — do not cite them for IBVS/PBVS details; use CH06.
- **Dynamic look-and-move dominance** ("nearly all implemented systems") is a 1996 statement; phrase it as "in 1996 HHC96 reported…".
- Mapping camera velocity to joint velocities (robot Jacobian) is not covered in detail by either read section — give only a pointer to `inverse-kinematics` / `jacobian`.
- Fig. 9 caption in CH06 refers to panel "(f)" for velocities but the panels are (a)–(e): irrelevant typo; don't cite panel letters.
