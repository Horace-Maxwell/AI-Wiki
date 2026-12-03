# rigid-transformations — research fact sheet (batch 016)

Catalogue: `rigid-transformations|刚体变换|Rigid transformations` (robotics volume, `src/data/catalogue.txt` line 775).
Researched 2026-12-03 by a Claude research subagent. Fact cutoff 2026-09-04 (all sources are 1964–2017; nothing time-sensitive).

## Scope

**This article answers:** how do we represent where a rigid body is and how it is turned, and how do we combine, invert and convert those representations without mistakes? It covers: rigid-body configuration (6 DoF in space, 3 in the plane); rotation matrices and SO(3); homogeneous transformation matrices and SE(3); the three uses of R and T (represent a frame, change reference frame, displace); subscript cancellation; pre- vs post-multiplication (fixed-frame vs body-frame rotation); axis-angle / exponential coordinates, Rodrigues' formula and the matrix logarithm (including the θ = π and θ = 0 special cases); Euler angles, roll–pitch–yaw and gimbal lock; unit quaternions (double cover, conversion, composition); a brief statement of screw motion (Chasles–Mozzi) and exponential coordinates of SE(3) as the bridge to kinematics.

**Belongs to neighbours (link, do not re-teach):**
- `orthogonal-matrices` (published) — Q^T Q = I, length/angle preservation, det = ±1 in general. Here we only add det = +1 and the physical interpretation.
- `matrix-multiplication`, `linear-transformations`, `determinants` (published) — mechanics of products and determinants.
- `differential-equations` (published) — matrix exponential as solution of ẋ = Ax; here we only use the series and its closed form for skew matrices.
- `robot-kinematics` (same batch) — product of exponentials, D–H parameters, forward kinematics of chains. This article stops at a single rigid body's transform and the screw/exponential map; joint chains belong there.
- `inverse-kinematics`, `robot-dynamics` — not covered. Twists/angular velocity and wrenches (Lynch & Park §3.2.2, §3.3.2, §3.4) are only mentioned as "next step" (velocity kinematics lives with `jacobian` / `robot-kinematics`).
- `structure-from-motion`, `stereo-vision`, `image-formation` (published) — camera poses (R, t) use the same SE(3) machinery; link as applications. (`pose-estimation` in this wiki is human keypoint pose, not rigid pose — do not link it as an application.)
- `gaussian-splatting` (published) uses normalized quaternions to build covariance rotations; can be cross-linked.

## Kind and level

- kind: `concept`
- level: `intermediate`

## Sources actually read (exact locators also in data.json sourceChecks)

| id | what |
|---|---|
| `modern-robotics-preprint-2017-scoped-016` | Lynch & Park, *Modern Robotics*, preprint dated May 3, 2017 (PDF at hades.mech.northwestern.edu/images/7/7f/MR.pdf), read via text extraction. Printed pages: §2.1 pp. 14–15; Ch. 3 opening pp. 59–62; §3.2.1 pp. 68–76; §3.2.3 pp. 79–89; §3.3 opening and §3.3.1 pp. 89–93; §3.3.2.2 pp. 102–104; §3.3.3 pp. 104–107 (to start of Example 3.26); Appendix B pp. 575–584. |
| `shoemake-quaternion-curves-1985-scoped-016` | Ken Shoemake, "Animating Rotation with Quaternion Curves", SIGGRAPH '85, Computer Graphics 19(3), starting p. 245 (scanned copy at cs.cmu.edu/~kiranb/animation/p245-shoemake.pdf, OCR text). Read pp. 245–248: abstract, §1, §2.1–2.4, §3.1–3.4. |

Not read: Shoemake §4 onward (spherical Bézier curves, B-splines, experiments, appendix); Hamilton 1843/1844, Euler 1752/1776, Rodrigues 1840, Cayley — only known here through the two sources above. Do not attribute details of those originals beyond what is stated below.

## Key claims

1. A rigid body in 3-D space has six degrees of freedom (three for a reference point, two angles for a second point, one angle for a third); a planar rigid body has three. [lynch-park §2.1, pp. 14–15]
2. Lynch & Park treat every frame as stationary; a "body frame" means the stationary frame instantaneously coincident with the frame attached to the moving body, and all frames are right-handed. [lynch-park Ch. 3 opening, pp. 61–62]
3. The columns of a rotation matrix R are the body-frame unit axes written in the reference frame; unit length and mutual orthogonality give six constraints, compactly R^T R = I, so only three of the nine entries are independent. [lynch-park §3.2.1, pp. 68–69, Eqs. 3.17–3.19]
4. R^T R = I only implies det R = ±1; requiring det R = +1 excludes left-handed frames (reflections) without changing the number of free parameters. [lynch-park §3.2.1, p. 69, Eqs. 3.20–3.21]
5. SO(3) is the set of real 3×3 matrices with R^T R = I and det R = 1 (Definition 3.1); SO(2) is the 2×2 analogue and every element has the form [[cos θ, −sin θ],[sin θ, cos θ]]. [lynch-park §3.2.1, p. 70]
6. SO(3) is a group under matrix multiplication: R^{-1} = R^T (Prop. 3.3), products of rotations are rotations (Prop. 3.4), multiplication is associative but generally not commutative, while planar rotations commute (Prop. 3.5); rotation preserves vector length (Prop. 3.6). [lynch-park §3.2.1.1, pp. 70–71]
7. A rotation matrix has three uses: representing an orientation, changing the reference frame of a vector or frame, and rotating a vector or frame. [lynch-park §3.2.1.2, p. 71]
8. Subscript cancellation: R_ab R_bc = R_ac and R_ab p_b = p_a; also R_de = R_ed^{-1} = R_ed^T. [lynch-park §3.2.1.2, p. 73, Eq. 3.22]
9. Pre-multiplying R_sb by R = Rot(ω̂, θ) rotates the frame about an axis expressed in the fixed frame {s}; post-multiplying rotates about the same numerical axis expressed in the body frame {b}; the results differ unless the frames are aligned. [lynch-park §3.2.1.2, pp. 74–75, Eqs. 3.23–3.24, Fig. 3.9]
10. Exponential coordinates ω̂θ ∈ R³ (unit axis times angle) parametrize a rotation; writing ω̂ and θ separately is the axis-angle representation; ω̂θ can be read as a constant angular velocity integrated for unit time. [lynch-park §3.2.3, pp. 79–80]
11. Rotating a vector at unit rate about ω̂ obeys ṗ = [ω̂]p, a linear ODE whose solution is p(θ) = e^{[ω̂]θ} p(0); using [ω̂]³ = −[ω̂] collapses the exponential series to Rodrigues' formula e^{[ω̂]θ} = I + sin θ [ω̂] + (1 − cos θ)[ω̂]². [lynch-park §3.2.3.2, pp. 82–84, Eqs. 3.49–3.51, Prop. 3.11]
12. Worked example in the source: axis (0, 0.866, 0.5), angle 30° gives exponential coordinates (0, 0.453, 0.262) and the rotation matrix printed in Example 3.12. [lynch-park Example 3.12, p. 84]
13. Matrix logarithm: tr R = 1 + 2 cos θ; for θ not a multiple of π, [ω̂] = (R − R^T)/(2 sin θ). The axis is undefined at R = I (θ = 0); at tr R = −1 (θ = π) separate formulas apply and both ω̂ and −ω̂ are valid. [lynch-park §3.2.3.3, pp. 86–88, Eqs. 3.53–3.61]
14. Restricting θ to [0, π] lets SO(3) be pictured as a solid ball of radius π; interior points are unique, antipodal surface points (θ = π) represent the same rotation. [lynch-park §3.2.3.3, pp. 88–89, Fig. 3.13]
15. Lynch & Park note that singularities like the sin θ division are unavoidable for any three-parameter representation of rotation; Euler and roll–pitch–yaw angles have similar singularities. [lynch-park §3.2.3.3, footnote 5, p. 86]
16. SE(3) is the set of 4×4 matrices T = [[R, p],[0, 1]] with R ∈ SO(3), p ∈ R³ (Definition 3.13); SE(2) is the planar 3×3 analogue (Definition 3.14). [lynch-park §3.3.1, pp. 89–90]
17. T^{-1} = [[R^T, −R^T p],[0, 1]] (Prop. 3.15); products of transforms are transforms (Prop. 3.16); multiplication is associative but generally not commutative (Prop. 3.17). [lynch-park §3.3.1.1, p. 90, Eq. 3.64]
18. Appending a 1 to x (homogeneous coordinates) turns Rx + p into one matrix product; T preserves distances and angles, i.e., maps a triangle to an isometric triangle, which is why SE(3) is identified with rigid-body motions. [lynch-park §3.3.1.1, pp. 90–91, Eq. 3.65, Prop. 3.18]
19. T has the same three uses as R (represent a configuration, change reference frame, displace); T_ab T_bc = T_ac and T_ab v_b = v_a; pre-multiplying T_sb by T = Trans(p)Rot(ω̂, θ) interprets ω̂ and p in {s}, post-multiplying interprets them in {b}. [lynch-park §3.3.1.2, pp. 91–93, Eqs. 3.66–3.67]
20. A screw axis is a point q, a unit direction ŝ and a pitch h (linear/angular speed ratio); Lynch & Park normalise it as S = (ω, v) with either ‖ω‖ = 1 and v = −ω × q + hω, or ω = 0 and ‖v‖ = 1 (pure translation, infinite pitch). [lynch-park §3.3.2.2, pp. 102–104, Definition 3.24]
21. The Chasles–Mozzi theorem: every rigid-body displacement is a displacement along a fixed screw axis; the six exponential coordinates Sθ give the screw axis and the distance travelled; e^{[S]θ} has the closed form of Prop. 3.25 and the matrix logarithm of SE(3) uses the SO(3) logarithm plus v = G^{-1}(θ)p. [lynch-park §3.3.3, pp. 104–106, Eqs. 3.86–3.92]
22. ZYX Euler angles (α, β, γ) are successive body-frame rotations about ẑ, ŷ, x̂: R = Rot(ẑ, α)Rot(ŷ, β)Rot(x̂, γ); the same product read as fixed-frame rotations in reverse order (x̂ by γ, then ŷ by β, then ẑ by α) is the XYZ roll–pitch–yaw description. [lynch-park App. B.1–B.2, pp. 575, 580]
23. For ZYX Euler angles, when β = ±90° there is a one-parameter family of solutions: at β = 90°, any (α′, 90°, γ′) with α′ − γ′ = α − γ gives the same R, because α and γ then turn about the same vertical axis. [lynch-park App. B.1, p. 577, Fig. B.3]
24. Any Rot(axis1, α)Rot(axis2, β)Rot(axis3, γ) with axis1 ⟂ axis2 and axis2 ⟂ axis3 is a valid three-parameter representation (e.g., ZYZ); first and third angles range over 2π, the middle one over an interval of length π. [lynch-park App. B.1.2, p. 579, Eq. B.7]
25. Unit quaternion of R = e^{[ω̂]θ}: q = (cos(θ/2), ω̂ sin(θ/2)) ∈ S³; it can be computed from the entries of R, q and −q give the same R (two antipodal representations per rotation), and quaternion products give the quaternion of the product rotation. [lynch-park App. B.3, pp. 581–582, Eqs. B.9–B.15]
26. Lynch & Park motivate quaternions by the numerical sensitivity of the SO(3) logarithm at small θ (division by sin θ) — at the cost of a fourth variable. [lynch-park App. B.3, p. 581]
27. Cayley–Rodrigues parameters r = ω̂ tan(θ/2) are another local chart; they blow up at θ = π (tr R = −1). [lynch-park App. B.4, pp. 582–583, Eqs. B.16–B.22]
28. Shoemake (1985) argued that quaternions, not independently interpolated Euler angles, are the better representation for in-betweening key-frame rotations; he credits Hamilton with discovering quaternions in October 1843 and Euler with proving that any orientation is reachable by a single rotation from a reference. [shoemake pp. 245–246, §1, §2.1]
29. Shoemake notes that at least a dozen Euler-angle axis conventions are possible, that Euler angles give no reasonable way to combine two rotations, and that interpolating them independently can hit gimbal lock, the loss of one rotational degree of freedom when two of the three axes align; quaternions are free of it. [shoemake p. 247, §2.4, §3.1]
30. Shoemake rotates a vector as q^{-1} v q (vector written as a pure quaternion); any nonzero scalar multiple of a quaternion gives the same rotation once normalised; unit quaternions lie on a 4-D unit sphere and opposite points represent the same rotation. Spherical interpolation along the great arc (Slerp) avoids the speed-up that straight-line interpolation causes; when converting a sequence, choose each quaternion on the side nearest the previous one. [shoemake pp. 247–248, §3.2–3.4]

## Equations (identical in both languages)

Rotation group and transform group:
$$\mathrm{SO}(3)=\{R\in\mathbb{R}^{3\times 3}: R^\top R=I,\ \det R=1\}$$
$$T=\begin{bmatrix}R & p\\ 0 & 1\end{bmatrix}\in\mathrm{SE}(3),\qquad T^{-1}=\begin{bmatrix}R^\top & -R^\top p\\ 0 & 1\end{bmatrix}$$
Action on a point and composition (subscript cancellation):
$$T\begin{bmatrix}x\\ 1\end{bmatrix}=\begin{bmatrix}Rx+p\\ 1\end{bmatrix},\qquad T_{ab}T_{bc}=T_{ac}$$
Skew matrix and Rodrigues' formula:
$$[\omega]=\begin{bmatrix}0&-\omega_3&\omega_2\\ \omega_3&0&-\omega_1\\ -\omega_2&\omega_1&0\end{bmatrix},\qquad e^{[\hat\omega]\theta}=I+\sin\theta\,[\hat\omega]+(1-\cos\theta)[\hat\omega]^2$$
Logarithm (θ ∉ {0, π}):
$$\theta=\arccos\frac{\operatorname{tr}R-1}{2},\qquad [\hat\omega]=\frac{R-R^\top}{2\sin\theta}$$
Unit quaternion:
$$q=\big(\cos\tfrac{\theta}{2},\ \hat\omega\sin\tfrac{\theta}{2}\big),\qquad q\ \text{and}\ -q\ \text{give the same}\ R$$
ZYX Euler angles:
$$R(\alpha,\beta,\gamma)=\mathrm{Rot}(\hat z,\alpha)\,\mathrm{Rot}(\hat y,\beta)\,\mathrm{Rot}(\hat x,\gamma)$$

Symbols: R rotation matrix; p translation (origin of the moving frame in the reference frame); T homogeneous transform; T_ab = configuration of {b} relative to {a}; ω̂ unit rotation axis; θ angle; [ω] 3×3 skew-symmetric matrix with [ω]x = ω × x; q unit quaternion (scalar first, Lynch & Park convention); α, β, γ ZYX Euler angles.

## Worked example (`example.py`, output in `example.stdout.txt`)

Deterministic, numpy only (verified identical under numpy 1.26.4 and 2.x, CPython 3.12), < 0.1 s. Original code; formulas follow Lynch & Park. Checks print "ok" when the error is below 1e-12 (no raw ~1e-16 numbers, which are platform-dependent).

1. **Rodrigues** for axis (0, √3/2, 1/2), angle 30° (Lynch & Park Example 3.12): R rows (0.8660, −0.2500, 0.4330), (0.2500, 0.9665, 0.0580), (−0.4330, 0.0580, 0.8995); R^T R = I ok; det R = 1.000000; logarithm returns axis (0, 0.866, 0.500), 30.000°, exponential coordinates (0, 0.453, 0.262).
2. **Order matters:** Rz(90°)Rx(90°) e_x = (0, 1, 0) but Rx(90°)Rz(90°) e_x = (0, 0, 1).
3. **Homogeneous transforms:** T_ab = (Rz 90°, p = (1,0,0)), T_bc = (Rx 90°, p = (0,2,0)). Point (1,1,1) in {c} is (0, 1, 1) in {a}, same as applying T_bc then T_ab. T_ac T_ac^{-1} = I ok. Origin of T_ab T_bc is (−1, 0, 0); origin of T_bc T_ab is (1, 2, 0) (non-commutativity). Distance between two test points 3.360060 before and after.
4. **Fixed vs body frame:** R_sb = Rx(90°), R = Rz(90°): R R_sb sends {b}'s x-axis to (0,1,0); R_sb R sends it to (0,0,1).
5. **Quaternions:** q = (0.9659, 0, 0.2241, 0.1294), |q| = 1.000000; R(q) = R ok; R(−q) = R ok; R(q·q2) = R R2 ok for a second rotation (axis (1,−2,2), 1.1 rad); 2 arccos q0 = 30.000°.
6. **θ = π:** rotation by 180° about (1,1,0)/√2: log returns axis (0.7071, 0.7071, 0), 180.0°; exp(+ω̂π) = exp(−ω̂π) ok.
7. **Gimbal lock:** R(30°, 90°, 10°) = R(50°, 90°, 30°) ok (α − γ = 20° in both). Rank of the map from Euler-angle rates to angular velocity (numerical, central differences): β = 0° rank 3, singular values (1, 1, 1); β = 60° rank 3, (1.3660, 1.0000, 0.3660); β = 89° rank 3, (1.4142, 1.0000, 0.0123); β = 90° rank 2, (1.4142, 1.0000, 0.0000).

The prose may quote these numbers. The singular-value table is our own computation, not from a source; say so.

## Exercises (with worked answers)

1. **Understanding.** Why is R^T R = I not enough to define a rotation, and what physical object does a matrix with R^T R = I but det R = −1 describe?
   *Answer:* R^T R = I says the columns are orthonormal, which gives det R = ±1. det R = −1 means the columns form a left-handed frame: the map includes a reflection (e.g. diag(1, 1, −1), a mirror in the xy-plane). No continuous physical motion of a rigid body turns a right-handed object into its mirror image, so Lynch & Park add det R = 1 (§3.2.1, p. 69).

2. **Hand calculation.** T_ab has R = Rz(90°) and p = (1, 0, 0); T_bc has R = Rx(90°) and p = (0, 2, 0). (a) Express the point p_c = (1, 1, 1) in {a}. (b) What is the origin of {c} in {a}? (c) Compute T_ab^{-1} applied to (1, 0, 0).
   *Answer:* Rz(90°) maps (x, y, z) → (−y, x, z); Rx(90°) maps (x, y, z) → (x, −z, y). (a) T_bc p_c = Rx(1,1,1) + (0,2,0) = (1, −1, 1) + (0, 2, 0) = (1, 1, 1). Then T_ab: Rz(1,1,1) + (1,0,0) = (−1, 1, 1) + (1, 0, 0) = (0, 1, 1). Matches the program. (b) p_ac = p_ab + R_ab p_bc = (1,0,0) + Rz(0,2,0) = (1,0,0) + (−2,0,0) = (−1, 0, 0). (c) T^{-1}x = R^T(x − p) = R^T(0,0,0) = (0,0,0): the origin of {b} expressed in {b}, as it should be.

3. **Boundary / counterexample.** A student converts ZYX Euler angles back from a matrix and gets (α, β, γ) = (0°, 90°, −20°) for a matrix that was built from (30°, 90°, 10°). Is the conversion wrong? Is interpolating from (0°, 0°, 0°) to each triple the same motion?
   *Answer:* Not wrong: at β = 90° only α − γ is determined (Lynch & Park App. B.1, p. 577); 0 − (−20) = 20 = 30 − 10, so both triples give the same R (the program checks R(30, 90, 10) = R(50, 90, 30)). Lynch & Park's algorithm picks α = 0 in this case. But interpolating the angles independently from (0,0,0) traces different paths through orientation space for the two triples, which is one reason Shoemake (§3.1) recommends interpolating quaternions instead. At β = 90° the rate map loses rank (program: rank 2), so a small orientation change about one direction needs no small Euler-angle change — gimbal lock.

4. **Transfer / method choice.** You store an orientation per animation keyframe and need (i) smooth interpolation, (ii) a compact representation for an optimizer's unconstrained parameters, (iii) a human-readable readout for a pilot display. Pick a representation for each and name its failure mode.
   *Answer (defensible choices):* (i) unit quaternions with Slerp; choose the sign of each successive quaternion closest to the previous (Shoemake §3.4), because q and −q are the same rotation and the wrong sign takes the long way. (ii) exponential coordinates ω̂θ (3 numbers, no constraint) or a normalized quaternion (4 numbers, needs renormalisation); exponential coordinates are singular at θ = π (sign ambiguity) and need care near θ = 0 (division by sin θ, Lynch & Park App. B.3 motivates quaternions by this), and footnote 5 says every 3-parameter chart has some singularity. (iii) roll–pitch–yaw angles, readable but with a singularity at pitch ±90°; never interpolate or compose them directly — convert to matrices or quaternions first.

5. **Hand calculation (optional).** Using tr R = 1 + 2 cos θ, find the rotation angle of R = [[0, −1, 0],[1, 0, 0],[0, 0, 1]] and its axis.
   *Answer:* tr R = 1 ⇒ cos θ = 0 ⇒ θ = 90°. (R − R^T)/(2 sin θ) = [[0, −1, 0],[1, 0, 0],[0, 0, 0]] ⇒ ω̂ = (0, 0, 1). It is Rz(90°).

## Chinese terminology

| English | Chinese | note |
|---|---|---|
| rigid body / rigid transformation | 刚体 / 刚体变换 | catalogue title |
| degrees of freedom | 自由度 | |
| rotation matrix | 旋转矩阵 | existing zh usage |
| special orthogonal group SO(3) | 特殊正交群 SO(3) | |
| special Euclidean group SE(3) | 特殊欧几里得群 SE(3) | |
| homogeneous transformation matrix | 齐次变换矩阵 | |
| homogeneous coordinates | 齐次坐标 | existing zh usage (image-formation) |
| frame / reference frame | 坐标系 / 参考坐标系 | |
| space (fixed) frame / body frame | 空间（固定）坐标系 / 物体坐标系 | |
| right-handed | 右手系 | |
| pose / configuration | 位姿 / 构型 | 位姿 is common in existing zh articles |
| orientation | 姿态 | |
| skew-symmetric matrix | 反对称矩阵 | existing zh usage (quadratic-forms); stereo-vision uses 斜对称矩阵 — prefer 反对称矩阵 and mention 斜对称 once if desired |
| axis-angle | 轴角表示 | |
| exponential coordinates | 指数坐标 | |
| matrix exponential / matrix logarithm | 矩阵指数 / 矩阵对数 | |
| Rodrigues' formula | 罗德里格斯公式 | |
| Euler angles | 欧拉角 | |
| roll–pitch–yaw | 横滚–俯仰–偏航 | |
| gimbal lock | 万向节锁 | |
| unit quaternion | 单位四元数 | existing zh usage 四元数 |
| double cover (q and −q) | 双重覆盖 | |
| spherical linear interpolation (Slerp) | 球面线性插值（Slerp） | |
| Cayley–Rodrigues parameters | 凯莱–罗德里格斯参数 | |
| screw axis / pitch | 螺旋轴 / 节距 | 旋量 appears once in existing zh; for S use 螺旋轴, for twist 旋量（运动旋量） |
| twist | 运动旋量 | only mentioned |
| Chasles–Mozzi theorem | 沙勒–莫齐定理 | |
| subscript cancellation | 下标消去规则 | |
| pre-/post-multiplication | 左乘 / 右乘 | |

## Pitfalls for the writer

- **Rounding in the source example:** Lynch & Park Example 3.12 prints 0.967 and 0.899 for entries whose exact values are 0.96651 and 0.89952; our code prints 0.9665 and 0.8995. Quote our 4-decimal values; do not "correct" the book or claim it is wrong.
- **Quaternion conventions differ:** Lynch & Park write q = (q0, q1, q2, q3) scalar-first and give R(q) in Eq. B.12; Shoemake rotates as q^{-1} v q and prints a matrix that is the transpose of B.12's layout. Do not mix formulas from the two; state that the article uses Lynch & Park's scalar-first form, and that other libraries may be scalar-last or use the opposite rotation sense.
- **Lynch & Park's B.3 says the necessary singularity "occurs at R = I"** for the exponential-coordinate logarithm (small-angle sensitivity). The θ = π case is also special (sign ambiguity, §3.2.3.3). Don't say exponential coordinates are singular only at π, or only at 0.
- **Gimbal lock is a property of the 3-angle chart, not of the physical rotation.** The body can still rotate in every direction; the parametrization loses one direction of angle-rate. Don't say the object "cannot rotate".
- **"Any 3-parameter representation has singularities"** is from Lynch & Park footnote 5 stated without proof; present as their statement, not as a theorem we prove.
- **Pre- vs post-multiplication:** the rule "left = fixed frame, right = body frame" holds for the T_sb convention (configuration of {b} in {s}). With a different convention (e.g. passive/world-to-camera matrices in vision), the reading flips. Say which convention you use.
- **Historical claims:** only say what the sources say — Hamilton October 1843 (via Shoemake), Euler's rotation result cited by Shoemake as 1752, Chasles–Mozzi named by Lynch & Park. Do not add Rodrigues 1840 or other dates unless the article clearly marks them as not from the cited sources (better: omit).
- **Euler-angle singularity location depends on the convention:** ZYX at β = ±90°; ZYZ at β = 0 or π (not covered by an explicit statement in the sources; avoid unless stating it as a check the reader can do).
- The singular values printed in the gimbal-lock table are our own numerical computation of the rate map, not a published result.
- Do not reprint long passages of Lynch & Park; paraphrase. Their text is copyrighted (preprint for personal use).
