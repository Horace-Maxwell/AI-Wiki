# grasping — research fact sheet (batch 016)

Catalogue: `grasping|机器人抓取|Robotic grasping` (robotics volume, `src/data/catalogue.txt` line 793).
Researched 2026-12-03 by a Claude research subagent. Fact cutoff 2026-09-04. Both sources are textbooks (1994, 2017); nothing time-sensitive.

## Scope

**This article answers:** when do a few contacts (robot fingers, fixture pins) hold a rigid object, and how good is a given grasp? It covers: point-contact models (frictionless point contact, point contact with Coulomb friction, soft finger); the friction cone and friction angle; contact wrenches and the grasp map; form closure (immobilising by geometry alone) and force closure (resisting any wrench with friction); positive spanning, the "n + 1 vectors" fact and the minimum contact counts (4 planar, 7 spatial for first-order form closure; 2 frictional contacts planar, 3 spatial for force closure); exceptional objects (disk, sphere); the linear-programming / separating-hyperplane tests; planar antipodal grasps; internal (squeezing) forces; a ball-radius grasp-quality metric and its unit/origin caveats; simple contact-selection strategies; what force closure does *not* guarantee.

**Belongs to neighbours (name, do not cover in depth):**
- `manipulation` (this batch) — everything beyond holding an object: pushing, contact modes R/S/B in motion, quasi-static and dynamic manipulation, pick-and-place pipelines, jamming. Grasping is one kind of manipulation (MR p. 461; p. 494).
- [rigid-transformations](/en/wiki/rigid-transformations/) (published) — twists, wrenches, adjoint maps; reused, not re-derived.
- [robot-kinematics](/en/wiki/robot-kinematics/) (published) — finger kinematics and Jacobians (MLS §5.5 onward; not read here).
- [convexity](/en/wiki/convexity/), [constrained-optimization](/en/wiki/constrained-optimization/) (published) — convex hulls, separating hyperplanes, linear programs.
- `behavior-cloning`, `diffusion-policy`, `vision-language-action` (this batch) — learned grasp selection; one line at most, no claims about their success rates.
- `robot-safety` (this batch) — not discussed.
- Rolling/sliding contact kinematics of fingers (MLS §6) and hand dynamics/control (MLS ch. 6) — out of scope.

## Kind and level

- kind: `concept`
- level: `intermediate`

## Sources actually read

| id | what |
|---|---|
| `modern-robotics-preprint-2017-scoped-016` (existing ID, reused) | K. M. Lynch & F. C. Park, *Modern Robotics: Mechanics, Planning, and Control*, May 3 2017 preprint PDF (hades.mech.northwestern.edu/images/7/7f/MR.pdf, 642 pp.; Cambridge University Press 2017). Text extracted with pdftotext; **printed page = PDF page − 18** in ch. 12. Read: ch. 12 opening and Definition 12.1, pp. 461–463; §12.1.1–12.1.3 pp. 463–469 (first-order contact analysis, eqs. 12.1–12.9, contact labels R/S/B, contact modes, feasible twist cone, form-closure remark); §12.1.7 pp. 478–484 (form closure, Theorem 12.6, exceptional objects, Fig. 12.14 first- vs second-order, LP test eq. 12.14, Example 12.7, grasp metric eq. 12.15 and ball radius, choosing contacts); §12.2.1 pp. 484–487 (Coulomb friction eq. 12.16, µ range, friction cone, polyhedral approximation, wrench cones); §12.2.3 pp. 489–494 (force closure, Fig. 12.22, planar two-contact and spatial three-contact results, Theorem 12.8 and proof, friction repeatability); §12.2.4 p. 494; §12.4 Summary pp. 501–502; §12.5 Notes pp. 503–504. Not read: §12.1.4–12.1.6 (pp. 472–477, collections of bodies, other contacts, planar CoR graphical methods) except the Fig. 12.4 caption on p. 470; §12.2.2 graphical moment labelling read only in passing (pp. 487–489); §12.3 is used by `manipulation`; exercises pp. 504 ff. not worked. |
| `murray-li-sastry-mls-1994-scoped-016` (new) | R. M. Murray, Z. Li & S. S. Sastry, *A Mathematical Introduction to Robotic Manipulation*, CRC Press 1994; free electronic edition from the first author (cds.caltech.edu/~murray/books/MLS/pdf/mls94-complete.pdf, 474 pp., "for personal use only"). Text extracted with pdftotext; printed book page numbers. Read: ch. 5 table of contents; §5.1 "Introduction to Grasping" pp. 211–214; §5.2 "Grasp Statics" pp. 214–222 (contact models eqs. 5.1–5.5, Table 5.1 friction coefficients, Table 5.2 contact types, grasp map eqs. 5.6–5.7, Definition 5.1, Examples 5.1–5.3); §5.3 "Force-Closure" pp. 223–229 (Definition 5.2, Propositions 5.1–5.3, internal forces Definition 5.3, Examples 5.4–5.5, spatial cone approximation); §5.4 "Grasp Planning" pp. 229–234 (Carathéodory and Steinitz theorems, Table 5.3, Theorems 5.6–5.7 antipodal grasps, Fig. 5.13); first paragraph of §5.5 p. 234. Not read: §5.5–§5.8 (finger kinematics, rolling contact), ch. 6, exercises, and the papers it cites (e.g. its refs [66], [82], [97]). |

Tried and **not read**: Ferrari & Canny 1992 (grasp quality; no open copy fetched); Mason 2018 Annual Review "Toward Robotic Manipulation" (annualreviews.org blocked automated access); Mason, *Mechanics of Robotic Manipulation* (book, not open). Do not cite them or attribute specific results to them.

## Key claims

Abbreviations: MR = `modern-robotics-preprint-2017-scoped-016`; MLS = `murray-li-sastry-mls-1994-scoped-016`.

1. Lynch and Park shift focus from the robot to its contacts with objects ("manipulation rather than the manipulator") and list grasping as one example of manipulation, alongside pushing, rolling, throwing, catching and tapping; the chapter assumes manipulator, objects and obstacles are rigid. [MR p. 461]
2. Solving contact problems needs three ingredients: contact kinematics (how rigid bodies can move without penetrating), a contact force model (which forces can pass through a contact), and rigid-body dynamics. [MR p. 461; Summary p. 501]
3. Murray, Li and Sastry name two desirable grasp properties: resisting arbitrary external wrenches (a force-closure grasp) and accommodating arbitrary object motions (a manipulable grasp). [MLS p. 213]
4. Their analysis assumes a rigid object, rigid robot links and accurate models of fingers and object; contact locations are assumed known. [MLS pp. 213–214]
5. A frictionless point contact can only push along the inward surface normal (force f ≥ 0, never pull); it is a useful conservative model when friction is low or unknown, because it does not rely on friction. [MLS pp. 215–216, eq. (5.1)]
6. Coulomb's law: the tangential force magnitude satisfies f_t ≤ µ f_n; the allowed forces form a friction cone whose half-angle is the friction angle α = tan⁻¹ µ. When sliding, f_t = µ f_n and friction opposes the sliding direction. [MR p. 484, eq. (12.16); MLS pp. 216–217, eq. (5.2)]
7. Coulomb friction is an aggregate model of complex microscopic behaviour, reasonable for hard, dry materials; µ depends on the two materials and typically ranges from 0.1 to 1; often a static coefficient µ_s ≥ kinetic µ_k is distinguished. [MR p. 484]
8. MLS's Table 5.1 (from the CRC Handbook) lists e.g. steel on steel 0.58 and rubber on solids 1–4, and notes typical µ < 1, so friction cones are usually narrower than 45°. [MLS p. 217]
9. A soft-finger contact adds a torque about the normal limited by a torsional friction coefficient γ: |f₄| ≤ γ f₃. [MLS p. 217, eq. (5.4); Table 5.2 p. 219]
10. A contact force f at point p acts on the body as a wrench F = ([p]f, f) (moment first, MR's convention); for planar problems F = (m_z, f_x, f_y). [MR p. 485; p. 480] MLS stacks force first: a frictionless contact gives the column (n; p × n). [MLS p. 220, Example 5.1]
11. The grasp map G sends the stacked contact forces f_c (each in its friction cone) to the net object wrench: F_o = G f_c, f_c ∈ FC; a grasp is fully described by G and FC. [MLS pp. 218–220, eqs. (5.6)–(5.7), Definition 5.1]
12. Form closure: a set of stationary constraints prevents all motion of the body (with robot fingers, a form-closure grasp). In first-order analysis it holds iff the contact normal wrenches positively span the wrench space, pos({F_i}) = ℝⁿ (n = 3 planar, n = 6 spatial). [MR pp. 478–479]
13. ℝⁿ can be positively spanned by n + 1 vectors but no fewer; hence at least 4 point contacts are needed for first-order form closure of a planar body and at least 7 for a spatial body (Theorem 12.6). Lynch and Park credit these counts to Reuleaux (planar) and Somoff (spatial). [MR pp. 462–463, 479; Notes p. 503]
14. Some objects can never be form-closed by frictionless contacts: a disk can always spin about its centre; spheres, ellipsoids and other surfaces of revolution are likewise "exceptional". [MR p. 479; MLS p. 230]
15. First-order analysis uses only contact normals. If a body is in first-order form closure it is in form closure under any analysis, but curvature (second-order) effects can immobilise a body that first-order analysis says can move, so fewer contacts may suffice (e.g. Fig. 12.14(f), two fingers). Second-order models are credited to Rimon and Burdick. [MR pp. 464, 479–480; Notes p. 503]
16. Linear-programming test: put the contact wrenches as columns of F. Form closure holds iff rank F = n and there is a k with Fk = 0 and every k_i ≥ 1 (MR's LP (12.14), objective 1ᵀk). In Example 12.7 (four contacts inside a hole) the LP returns k = (2, 1, 2, 1); moving one finger to a corner keeps rank 3 but makes the LP infeasible, and the body can slide. [MR pp. 480–481]
17. Force closure: the composite wrench cone of the frictional contacts is the whole wrench space, so any external wrench can be balanced by contact forces. MLS: force closure iff G(FC) = ℝᵖ. With µ = 0, force closure equals first-order form closure. [MR pp. 489–490; MLS p. 223, Definition 5.2, Proposition 5.1]
18. In the plane a friction cone is exactly the positive span of its two edges, so the same LP on the edge wrenches is an exact planar force-closure test; spatial cones must be approximated by polyhedral cones, making the test approximate. An inscribed approximation underestimates friction and is the safe choice for guaranteeing a grasp; MLS calls the inscribed-cone test sufficient but not necessary. [MR pp. 485, 489; MLS pp. 228–229]
19. In the plane, two frictional contacts can give force closure: if the two contacts "see" each other along a line inside both friction cones, the grasp is in force closure. MLS states it as Theorem 5.6 (planar antipodal grasp: force closure iff the line joining the contacts lies inside both cones), citing ref. [82]; Lynch and Park cite ref. [125] as the first report. [MR p. 490, Fig. 12.22; Notes p. 503; MLS p. 232]
20. Example from Lynch and Park: an equilateral triangle can be force-closure-grasped by two fingers on its edges only if µ ≥ tan 30° ≈ 0.577. [MR p. 490, Fig. 12.22]
21. In space, two frictional point contacts can never give force closure (no moment about the line joining them); three non-collinear frictional contacts can, and Theorem 12.8 reduces the test to planar force closure in the plane of the contacts. MLS's Theorem 5.7: two soft-finger contacts are force closure iff the joining line lies inside both cones. [MR pp. 491–494; MLS p. 233]
22. Force closure only says the contact cones *can* generate any wrench; whether the object actually stays put depends on the internal (squeezing) forces the fingers apply and on what the motors can produce. Lynch and Park note that the Handbook of Robotics additionally requires the hand to control these internal forces. [MR p. 490; Notes p. 503]
23. Internal forces are contact forces with zero net wrench, f_N ∈ N(G) ∩ FC; a grasp is force closure iff G is surjective and a strictly internal force (inside the cones' interiors) exists. [MLS pp. 223–224, Definition 5.3, Proposition 5.2]
24. For frictionless contacts MLS's Proposition 5.3 gives equivalent tests: force closure ⇔ the columns of G positively span ℝᵖ ⇔ their convex hull contains a neighbourhood of the origin ⇔ no nonzero v has v · G_i ≥ 0 for every column; candidate v's can be built as normals to p − 1 independent columns. With friction in the plane, the cone edges can be treated as frictionless "columns". [MLS pp. 225–228, Examples 5.4–5.5]
25. Carathéodory and Steinitz bound the number of frictionless contacts: 4 ≤ k ≤ 6 in the plane, 7 ≤ k ≤ 12 in space; MLS's Table 5.3 lists, as the number needed to grasp *every* object in a class, 3 contacts with friction in the plane and 4 in space, exhibited with an equilateral triangle or regular tetrahedron and µ < tan 19.5°. [MLS pp. 229–231, Theorems 5.4–5.5, Table 5.3]
26. A grasp metric Qual({F_i}) is negative when there is no closure and larger for better grasps. One choice bounds each contact force by f_i,max, forms the set CF = {Σ f_i F_i, f_i ∈ [0, f_i,max]} (eq. 12.15), and takes the radius of the largest origin-centred ball of wrenches inside it. Two caveats: moments and forces have different units (divide moments by a characteristic length r), and moments depend on the chosen origin (pick the geometric centre or centre of mass). [MR pp. 482–483]
27. Choosing contacts: sample candidate contact sets until one gives closure, then move the points by gradient ascent on the quality metric, projected onto the surface. MLS instead enumerates edge pairs of a polygon, plots the antipodal inequalities, and picks a grasp by a quality measure or by "maximally independent regions" of contact (robust to placement error). [MR pp. 483–484; MLS pp. 232–233]
28. Friction coefficients are not repeatable (a coin sliding on a tilted book starts at varying angles), so it is reasonable to prefer finger locations that minimise the friction coefficient needed for force closure. [MR p. 494]
29. For each contact label the number of motion constraints equals the number of wrench freedoms: breaking (B) 0, sliding (S) 1, rolling/sticking (R) 2 in the plane. [MR p. 494]
30. MLS argue that a multifingered hand is not the answer to every manipulation problem: custom end-effectors (e.g. a parallel-jaw gripper) give stable, rigid grasps by design but handle a narrower class of objects. [MLS pp. 211–213]

## Equations (identical in both languages)

Coulomb friction cone (normal along +z) and friction angle:
$$\sqrt{f_x^2+f_y^2}\le\mu f_z,\qquad f_z\ge 0,\qquad \alpha=\tan^{-1}\mu$$
Contact wrench of force f at point p (planar form on the right):
$$\mathcal{F}=\begin{bmatrix}[p]f\\ f\end{bmatrix},\qquad \mathcal{F}=(m_z,f_x,f_y),\quad m_z=p_xf_y-p_yf_x$$
Grasp map and force closure:
$$\mathcal{F}_o=G\,f_c,\quad f_c\in FC,\qquad \text{force closure}\iff G(FC)=\mathbb{R}^p$$
First-order form closure (normals) or planar force closure (cone edges):
$$\operatorname{pos}(\{\mathcal{F}_1,\dots,\mathcal{F}_j\})=\mathbb{R}^n$$
Linear-programming test (with rank F = n):
$$\text{find } k \ \text{minimizing } \mathbf{1}^{\top}k\quad\text{s.t.}\quad Fk=0,\ \ k_i\ge 1$$
Ball-radius quality (MR's CF; the support-function form on the right is our standard convex-geometry rewrite for computation):
$$CF=\Big\{\sum_i f_i\mathcal{F}_i:\ 0\le f_i\le f_{\max}\Big\},\qquad Q=\min_{\|u\|=1}\ \sum_i f_{\max}\max\big(0,\,u^{\top}\mathcal{F}_i\big)$$

Symbols: f_x, f_y, f_z contact force components with z along the inward normal; µ friction coefficient; α friction angle; p contact point; [p] skew matrix of p; m_z planar moment; G grasp map; f_c stacked contact forces; FC product of friction cones; p (dimension) = 3 planar, 6 spatial (MR writes n); pos positive span; F matrix whose columns are contact wrenches; k nonnegative weights; f_max force bound per generator; u unit direction in wrench space; Q quality (N). In the example, moments are divided by r = 0.04 m before stacking, so wrench components are all in N.

Note for the writer: MR orders wrenches moment-first, MLS force-first. Use MR's order (m_z, f_x, f_y) throughout, as the example does, and say so once.

## Worked example (`example.py`, output in `example.stdout.txt`)

Original synthetic planar grasp analysis, numpy only, deterministic (one seeded random check), ~0.2 s, identical output under numpy 1.26.4 and 2.x. Wrenches (m_z / r, f_x, f_y) with r = 0.04 m; each friction-cone-edge force bounded by f_max = 1 N. Three independent tests: (i) MLS-style separating-direction test (rank 3 and no v with all v · w ≥ 0, candidates v = cross products of column pairs); (ii) the antipodal angle test; (iii) the ball-radius quality Q (> 0 iff force closure). Applying MR's per-contact bound to each *edge* force is our modelling choice, not MR's wording.

1. **MR Example 12.7 reproduced:** F = [[0,0,−1,2],[−1,0,1,0],[0,−1,0,1]] has rank 3 and F·(2,1,2,1) = (0,0,0); separation test: form closure True. Moved-finger F: rank 3, form closure False (matches MR).
2. **Two fingers on an 80 mm square, µ = 0.3** (left contact (−0.04, 0), right contact (0.04, y), normals ±x):
   - A centred (y = 0): line angle 0.00°, µ needed 0.000, antipodal True, closure True, Q = 0.4243 N
   - B offset 20 mm: 14.04°, µ needed 0.250, True, True, Q = 0.0667 N
   - C offset 30 mm: 20.56°, µ needed 0.375, False, False, Q = 0.0000 N
   All three tests agree.
3. **Grasp A vs friction:** µ = 0 → rank 1, no closure, Q = 0; µ = 0.1 → Q = 0.1414; 0.3 → 0.4243; 0.5 → 0.7071; 1.0 → 1.4142 (Q = √2·µ here).
4. **Independent check:** minimum support over 200000 seeded random directions = 0.4243 for grasp A, µ = 0.3 (equals Q).
5. **Exceptional disk:** five frictionless contacts on a disk all have zero moment (normals pass through the centre); rank 2, no form closure.
6. **Four frictionless fingers on the square:** two per vertical face → no closure (cannot resist vertical force); one finger per face in an offset "pinwheel" → form closure, Q = 0.8165 N.

Quote these numbers exactly; they are properties of this toy model, not of any real gripper.

## Exercises (with worked answers)

1. **Understanding.** What is the difference between form closure and force closure, and why can an object in force closure still slip out of a hand?
   *Answer:* Form closure immobilises the body by geometry alone: stationary contacts leave no feasible twist except zero; first-order form closure needs the contact normals to positively span the wrench space (MR pp. 478–479). Force closure uses friction: the friction cones together can produce any wrench (MR p. 489). Force closure is a statement about what the cones *could* produce. To hold the object the fingers must actually squeeze with a suitable internal force, and the motors must be able to supply it (MR p. 490; MLS Proposition 5.2 on internal forces). If the squeeze is too weak, or friction is lower than modelled (MR p. 494), the object slips.

2. **Hand calculation.** Grasp B from the example: left contact (−0.04, 0), right contact (0.04, 0.02), inward normals (1, 0) and (−1, 0). (a) Find the angle between the joining line and each normal and the smallest µ for force closure. (b) Is the grasp in force closure for µ = 0.3? For µ = 0.2? (c) For grasp A with µ = 0.3 (r = 0.04 m, f_max = 1 N), write the four edge wrenches and verify Q = 0.4243 N using the direction u = (1, 0, −1)/√2.
   *Answer:* (a) The joining line is (0.08, 0.02); its angle to the normal is atan(0.02/0.08) = 14.04° at both contacts. Antipodal force closure needs 14.04° < α = atan µ, so µ > tan 14.04° = 0.25 (MLS Theorem 5.6). (b) µ = 0.3: atan 0.3 = 16.70° > 14.04°, closure. µ = 0.2: atan 0.2 = 11.31° < 14.04°, no closure. (c) Left contact, tangent t = (0, 1): forces (1, ±0.3), moments m = −0.04·(±0.3) = ∓0.012, divided by r: wrenches (−0.3, 1, 0.3) and (0.3, 1, −0.3). Right contact, tangent (0, −1): forces (−1, ∓0.3), moments 0.04·(∓0.3), wrenches (−0.3, −1, −0.3) and (0.3, −1, 0.3). Dot products with u: (−0.6, 0.6, 0, 0)/√2. Positive parts sum to 0.6/√2 = 0.4243 N, matching the printed Q (this direction is a minimiser).

3. **Boundary / counterexample.** (a) Why can no number of frictionless fingers form-close a disk? (b) Can two fingers with friction hold the same disk in force closure? (c) Why does adding a fourth frictionless finger not always help?
   *Answer:* (a) Every inward normal of a circle passes through the centre, so every contact wrench has zero moment; the wrenches span at most a 2-D subspace and can never positively span ℝ³ (the example prints rank 2; MR p. 479 calls such objects exceptional). (b) Yes, for any µ > 0: two diametrically opposite contacts have the joining line along both normals (angle 0° < atan µ), so they form an antipodal grasp (MLS Theorem 5.6). Friction supplies the moments that normals cannot. (c) Count is necessary, not sufficient: four contacts on two parallel vertical faces cannot resist a vertical force (example part 6), and MR's moved-finger Example 12.7 has rank 3 yet no closure. Placement matters as much as number.

4. **Transfer / method choice.** You design grasps for a parallel-jaw gripper picking boxes whose friction varies between 0.2 and 0.6, and a fixture that must hold a cast part during machining with no reliance on friction. Which analysis and contact strategy fits each?
   *Answer:* Gripper: a planar antipodal test per candidate jaw placement, choosing placements that minimise the friction needed (MR p. 494) — here, a joining line within atan 0.2 = 11.3° of both normals keeps closure across the whole range; then rank surviving candidates by a quality metric with a stated r and origin (MR pp. 482–483), or by contact regions that stay closed under placement error (MLS p. 233). For spatial cones, use an inscribed polyhedral cone so the test is conservative (MR p. 485). Fixture: friction is excluded, so require first-order form closure from normals alone — at least 7 contacts for a spatial part, 4 for a planar one (MR Theorem 12.6), checked by the LP (MR eq. 12.14); avoid exceptional surfaces such as cylinders of revolution where a rotation stays free.

## Chinese terminology

| English | Chinese | note |
|---|---|---|
| robotic grasping / grasp | 机器人抓取 / 抓取 | catalogue |
| manipulation | 机器人操作 / 操作 | catalogue (`manipulation`) |
| gripper / parallel-jaw gripper | 夹爪 / 平行夹爪 | 夹爪 used in robot-kinematics |
| end-effector | 末端执行器 | existing usage |
| multifingered hand | 多指手 | |
| point contact (frictionless / with friction) | 点接触（无摩擦 / 有摩擦） | |
| soft-finger contact | 软指接触 | |
| Coulomb friction | 库仑摩擦 | |
| friction coefficient (static / kinetic) | 摩擦系数（静 / 动） | |
| friction cone / friction angle | 摩擦锥 / 摩擦角 | new |
| polyhedral (pyramid) approximation | 多面体（棱锥）近似 | |
| contact normal | 接触法向 | |
| wrench / twist | 力旋量 / 运动旋量 | as rigid-transformations, robot-dynamics |
| wrench space | 力旋量空间 | |
| grasp map (grasp matrix) | 抓取映射（抓取矩阵） | new |
| form closure / force closure | 形封闭 / 力封闭 | as robotics-overview |
| first-order / second-order analysis | 一阶 / 二阶分析 | |
| positive span / positively span | 正张成 / 正张成全空间 | new; gloss as 非负线性组合 |
| convex hull | 凸包 | as convexity |
| separating hyperplane | 分离超平面 | |
| linear program | 线性规划 | existing usage |
| exceptional object (surface) | 例外物体（例外曲面） | new; explain plainly |
| internal force (squeezing force) | 内力（挤压力） | new |
| antipodal grasp | 对跖抓取 | new; gloss "两点连线落在两个摩擦锥内" |
| grasp quality metric | 抓取质量指标 | |
| characteristic length | 特征长度 | |
| fixture / fixturing | 夹具 / 装夹 | |
| contact label R / S / B | 接触标签 R（滚动/粘滞）/ S（滑动）/ B（分离） | |

## Pitfalls for the writer

- **Form closure vs force closure.** Form closure uses normals only; force closure uses friction. With µ = 0 they coincide (MR p. 490). Do not use them as synonyms. MR notes the Handbook calls force closure "frictional form closure" (p. 503).
- **Force closure ≠ the object stays still.** It means the cones can generate any wrench; holding requires adequate internal forces and actuator capability (MR p. 490). Do not write "force closure guarantees a stable grasp".
- **Contact counts are bounds.** "At least 4 / 7" (first-order form closure) is a necessary count, not sufficient; curvature can immobilise with fewer under second-order analysis (MR pp. 479–480). "Two frictional contacts suffice in the plane" means they *can*; MLS's "3 in the plane" is the number needed to grasp *every* object in a class. Explain both readings; they do not contradict each other.
- **Tests are exact only in the plane.** The planar friction cone is exactly two edges; spatial cones need a polyhedral approximation. An inscribed cone gives a sufficient (conservative) test (MR p. 485; MLS p. 229).
- **Quality numbers depend on choices.** Q changes with the characteristic length r, the origin and the force-bound model (MR p. 483). Our example bounds each cone-edge force by f_max — say this is the example's choice. Do not compare Q values computed under different r.
- **Do not cite Ferrari & Canny, Mason or Nguyen as read.** The antipodal theorem is attributed by MLS to their ref. [82] and by MR (the "see each other" result) to their ref. [125]; we did not open either. Attribute as "MLS state…/Lynch and Park report…".
- **Wrench ordering:** MR moment-first (m_z, f_x, f_y); MLS force-first. Keep one order.
- **The "n + 1" fact** is about positive spanning (MR p. 462); linear spanning needs only n.
- **Typical µ:** MR "typically 0.1 to 1"; MLS's table includes rubber at 1–4. Quote with attribution, not as universal constants.
- **Learned grasping:** neither source covers it; mention only as a pointer to `behavior-cloning` / `diffusion-policy` without performance claims.
- The example's object, forces and r are synthetic; label them so.
