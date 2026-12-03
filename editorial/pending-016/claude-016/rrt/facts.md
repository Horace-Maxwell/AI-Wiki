# rrt — research fact sheet (batch 016)

Catalogue: `rrt|快速探索随机树|Rapidly-exploring random trees` (robotics volume, `src/data/catalogue.txt` line 790).
Researched 2026-12-03 by a Claude research subagent. Fact cutoff 2026-09-04 (all sources are 1996–2011; nothing time-sensitive).

## Scope

**This article answers:** what a rapidly-exploring random tree is, why it explores quickly, how it is used as a single-query motion planner (goal bias, EXTEND vs CONNECT, bidirectional search), what it guarantees (probabilistic completeness) and does not guarantee (path quality, asymptotic optimality), and how RRT* fixes the optimality gap by choosing parents and rewiring inside a shrinking ball. It covers: the planning problem in configuration/state space with an implicit obstacle region (only a collision checker); the basic algorithm (sample, nearest vertex, steer, collision-check, add); Voronoi bias; the original motivation (nonholonomic and kinodynamic systems, where PRM-style point-to-point connection is hard); the metric problem; goal bias and its danger; CONNECT and bidirectional RRT (RRT-Connect variants); the RDT view in LaValle's book; probabilistic completeness results; Karaman–Frazzoli's non-optimality theorem for RRT and the RRT* algorithm with its radius condition; nearest-neighbour cost (pointer only); path shortcutting (pointer only).

**Belongs to neighbours (name, do not cover in depth):**
- `probabilistic-roadmaps` (this batch) — the multiple-query sampling-based planner; RRT is its single-query counterpart. Link to it; LaValle–Kuffner note that PRM is the limiting case of merging many RRTs.
- `trajectory-optimization` (this batch) — local refinement of a path found by RRT; the RRT papers mention variational post-optimisation.
- `a-star`, `uniform-cost-search`, `bidirectional-search` (published) — grid/graph search; Karaman–Frazzoli contrast resolution-limited optimality of grid A* with RRT*.
- `ann-search`, `knn` (published) — nearest-neighbour data structures (Kd-trees) used inside RRT; one line.
- `robotics-overview`, `robot-kinematics`, `inverse-kinematics` (published) — configuration space and arms; RRT plans in joint space.
- `occupancy-maps` (this batch) — where the collision checker's map can come from; one line.
- `grasping`, `manipulation` (not yet written; use inline code, no links) — RRT is used for arm motions in manipulation tasks.
- Kinodynamic planning in depth, steering functions, shooting methods — mention only.

## Kind and level

- kind: `concept`
- level: `intermediate`

## Sources actually read

| id | what |
|---|---|
| `lavalle-rrt-1998-scoped-016` | S. M. LaValle, "Rapidly-exploring random trees: A new tool for path planning," Technical Report TR 98-11, Computer Science Dept., Iowa State University, Oct. 1998 (report number and date as given in LaValle's *Planning Algorithms* bibliography entry [103]; the PDF's own header did not survive text extraction). Author-hosted PDF lavalle.pl/papers/Lav98c.pdf, 4 pages, **read in full via OCR** (the PDF uses Type-3 fonts that pdftotext cannot decode; I rendered pages at 200 dpi and ran tesseract). Locators are PDF pages 1–4. |
| `lavalle-kuffner-rrt-progress-2001-scoped-016` | S. M. LaValle and J. J. Kuffner, "Rapidly-exploring random trees: Progress and prospects," in B. R. Donald, K. M. Lynch, D. Rus (eds.), *Algorithmic and Computational Robotics: New Directions*, A K Peters, 2001, pp. 293–308 (WAFR 2000). Venue as given in *Planning Algorithms* bibliography [108]; the PDF shows no venue. Author-hosted PDF lavalle.pl/papers/LavKuf01.pdf (19 PDF pages), OCR as above. **Read in full: PDF pp. 1–9** (abstract, §1–§5, start of §6). Skimmed the openings of PDF pp. 10–16 (experiments, conclusions); references only spot-checked. |
| `karaman-frazzoli-optimal-sampling-2011-scoped-016` | S. Karaman and E. Frazzoli, "Sampling-based algorithms for optimal motion planning," arXiv:1105.1186v1 (5 May 2011), the preprint of the *International Journal of Robotics Research* 30(7) article (2011). Read via pdftotext: **pp. 1–6** (abstract, §1 introduction and contributions, Table 1, §2.1 problem formulation), **pp. 11–17** (§3.1 primitives incl. Steer and Near, §3.2 PRM/sPRM/RRT Algorithms 1–3, §3.3 PRM*, RRG, RRT* Algorithms 4–6, §4.1 probabilistic completeness, Definition 14, Theorems 15–16), **pp. 28–29** (Theorem 33 non-optimality of RRT, Theorems 34–39 asymptotic optimality conditions, start of §4.3). Not read: §2.2 random geometric graphs in detail, §4.3 complexity proofs, §5 experiments, appendices (proofs). Page numbers below are the arXiv v1 PDF pages. The journal version was not opened. |
| `lavalle-planning-algorithms-ch5-scoped-016` | S. M. LaValle, *Planning Algorithms*, Cambridge University Press, 2006; Chapter 5 "Sampling-Based Motion Planning," author PDF lavalle.pl/planning/ch5.pdf (printed pp. 185–248). Read: chapter opening pp. 185–186 (completeness notions); §5.3.4 opening pp. 215–216 (checking a path segment, step size Δq); §5.5 pp. 229–237 (RDTs: exploration algorithm Figs. 5.16–5.21, footnote 14, §5.5.2 nearest points incl. Kd-tree mention, §5.5.3 single-tree goal bias, balanced bidirectional Fig. 5.24, more than two trees); §5.6 pp. 237–245 (needed for the PRM topic); Further Reading pp. 245–246; bibliography entries [103], [105]–[108]. Not read: §5.1–5.2 (metrics, sampling theory) beyond headings, §5.3.1–5.3.3, §5.4 except the bug-trap passage. Chapter 14 (differential constraints) not opened. |

Not read: LaValle & Kuffner, "Randomized kinodynamic planning," ICRA 1999 / IJRR 20(5) 2001; Kuffner & LaValle, "RRT-Connect," ICRA 2000 (PDF downloaded, title page and abstract seen only — do **not** cite it); the IJRR version of Karaman–Frazzoli; any experimental benchmark papers.

## Key claims

Abbreviations: L98 = `lavalle-rrt-1998-scoped-016`; LK = `lavalle-kuffner-rrt-progress-2001-scoped-016`; KF = `karaman-frazzoli-optimal-sampling-2011-scoped-016`; PA = `lavalle-planning-algorithms-ch5-scoped-016`.

1. LaValle introduced the RRT in a 1998 technical report as a randomized data structure for path planning, designed specifically to handle nonholonomic constraints (including dynamics) and many degrees of freedom; by then it had been applied to problems of up to twelve degrees of freedom. [L98 p. 1 abstract; PA bibliography [103]]
2. Motivation: a probabilistic roadmap connects pairs of nearby configurations with a local planner, but for nonholonomic and dynamical systems each connection can be as hard as designing a nonlinear controller; an RRT never needs to connect two prescribed states, it only applies inputs that move "slightly toward" a random point. [L98 p. 1; LK p. 3]
3. Planning is a search in a (bounded) metric space X for a continuous path from x_init to a goal state or goal region; the obstacle region is not represented explicitly — one can only test whether a given state lies in it — and every RRT vertex and edge must lie in X_free. [L98 p. 2 §2]
4. Motion is described by a state transition equation ẋ = f(x, u); a new state is obtained by integrating over a time step Δt (Euler, or preferably a higher-order method such as Runge–Kutta). In the holonomic case f(x, u) = u with ‖u‖ ≤ 1, so the tree can move in any direction. [L98 p. 2]
5. The basic construction repeats K times: draw a random state, find its nearest tree vertex under a metric ρ, choose the input that brings that vertex closest to the sample while staying collision-free, integrate to get x_new, and add x_new with an edge (storing the input). [L98 p. 2, GENERATE_RRT; LK p. 4 Fig. 1]
6. LaValle & Kuffner's EXTEND step has three outcomes: Reached (the new vertex reaches the sample), Advanced (a new vertex is added short of it), and Trapped (no collision-free new state). [LK pp. 4–5, Fig. 1]
7. Voronoi bias: a vertex is chosen for extension with probability proportional to the area of its Voronoi region (for uniform sampling), and frontier vertices have the largest regions, so the tree is pulled into unexplored space; a naive random tree or random walk is instead biased toward already-explored places. [L98 p. 3; LK p. 4–5, Fig. 3]
8. LaValle & Kuffner contrast "pulling" the tree toward samples (RRT) with planners that "push" a tree away from existing vertices. [LK p. 4]
9. Probabilistic completeness (holonomic): in a bounded, open, connected (possibly nonconvex) free space, the distance from any point to the nearest RRT vertex goes to zero in probability, so the probability of finding a path to the goal approaches one as the number of vertices grows (LK Lemmas 1–2, Theorem 3). [LK p. 5]
10. The RRT's vertex distribution converges in probability to the sampling distribution (uniform in the usual case; any smooth density allowed) (LK Theorem 4); L98 already argued the vertices become uniformly distributed independent of the root, confirmed by chi-square tests. [LK p. 6; L98 pp. 3–4]
11. For nonholonomic systems LK prove probabilistic completeness only under restrictive conditions: finite input set, constant Δt, inputs chosen at random in EXTEND, vertices at least ε apart, and the goal reachable by some finite input sequence (Theorem 5). [LK p. 6]
12. The convergence rate is open: LaValle (1998) and LaValle–Kuffner (2001) both say bounds on rate and solution quality remain to be established. [L98 pp. 3–4 §5; LK p. 6]
13. Path quality observations, not theorems: in L98's 2-D convex experiments, RRT paths to the root were on average 1.3 to 2.0 times the optimal length; LK report the expected ratio of tree-path distance to Euclidean distance "consistently between 1.3 and 1.7" in a square region. [L98 p. 3; LK p. 7]
14. The metric problem: the ideal metric would be the true cost-to-go (shortest-path length, or optimal trajectory cost in kinodynamic problems), but computing it is as hard as the planning problem itself, so planners must use simple metrics. [L98 p. 3]
15. LK's general formulation has six components: state space, boundary values (x_init, X_goal), collision detector, input set, incremental simulator, and metric. [LK p. 2]
16. Goal bias: replacing pure random sampling by returning the goal with small probability (e.g. 0.05, "RRT-GoalBias") usually converges much faster, but too much bias makes the planner behave like a randomized potential-field planner stuck in a local minimum. [LK p. 7] LaValle's book gives 1/100 as an example probability and the same warning. [PA §5.5.3 p. 235]
17. CONNECT repeats EXTEND toward the same sample until it is reached or trapped; LK found CONNECT best for holonomic problems and EXTEND best for nonholonomic ones, because CONNECT trusts the metric more. [LK pp. 7–8, Fig. 5]
18. Bidirectional search grows one tree from x_init and one from x_goal and tries to grow them into each other; LK found the bidirectional approach much more efficient than a single tree when applicable, with "RRT-ExtCon" (extend one tree, connect the other) most successful for holonomic planning. [LK p. 8, Fig. 6]
19. The drawback of two trees under differential constraints is that the two trajectories must be joined exactly, which needs steering or shooting methods; a single tree reaching a goal region needs no such connection. [LK pp. 8–9]
20. PRM as a limiting case: starting a new tree at every sample and merging trees when they connect simulates the probabilistic roadmap. [LK p. 9; PA §5.5.3 p. 237]
21. RRT planners are single-query (no precomputation over the whole space), PRM is multiple-query, so LK say straightforward performance comparisons are not possible; examples favouring either are easy to build. [LK p. 9] L98 had stated a tentative expectation that RRTs "might be faster" than a basic PRM for holonomic problems while admitting a conclusive comparison is difficult. [L98 p. 3]
22. In LaValle's book, an RRT is the random-sequence case of a rapidly exploring dense tree (RDT); the book's presentation connects each sample to the nearest point of the tree's swath and drops the step-size parameter of the original RRT, while noting the step-size version is easier to implement. [PA §5.5 pp. 229–231, footnote 14]
23. Sampling-based planners are not complete; with random sampling they are probabilistically complete (the probability of finding an existing solution tends to one), and LaValle stresses that the rate of convergence is the most relevant information but usually very hard to establish. [PA pp. 185–186]
24. Edge validation in practice samples the segment at a step Δq; too small wastes collision checks, too large risks jumping through thin obstacles. [PA §5.3.4 p. 216] (Our example uses an exact segment–rectangle test instead.)
25. Karaman–Frazzoli formalise RRT with Steer(x, y) = the point within distance η of x closest to y (Algorithm 3), and state that RRT is probabilistically complete with failure probability decaying exponentially in n (their Theorem 16, attributed to LaValle & Kuffner 2001). [KF pp. 11, 13, 17]
26. Theorem 33 (KF): RRT is not asymptotically optimal — the cost of its best path converges to a random limit that is strictly above the optimum with probability one; KF note this explains why restarting RRT many times helps. [KF p. 28]
27. RRT* keeps RRT's vertex insertion but, for each new vertex, picks the parent that minimises cost-to-come among collision-free vertices within radius r = min{γ_RRT*(log|V|/|V|)^{1/d}, η}, then rewires: a nearby vertex is re-parented to x_new if that lowers its cost. [KF §3.3 pp. 14–16, Algorithm 6]
28. Theorem 38 (KF, arXiv v1): RRT* is asymptotically optimal if γ_RRT* > (2(1 + 1/d))^{1/d} (μ(X_free)/ζ_d)^{1/d}; a k-nearest version is asymptotically optimal if k_RRT* > 2^{d+1} e (1 + 1/d). [KF p. 29]
29. KF prove these results for path planning without differential constraints in a bounded subset of d-dimensional Euclidean space (d ≥ 2), with straight-line connections; differential constraints are deferred to other work. [KF pp. 4–6]
30. KF state that the computational complexity of RRT* is within a constant factor of that of RRT. [KF p. 1 abstract; §1.3 p. 4]
31. For the same sample sequence, RRT and RRT* have the same vertex set (and the RRT tree is a subgraph of the RRG graph); they differ only in edges. [KF pp. 14–15]
32. LaValle's book recommends balancing a bidirectional search (always extend the smaller tree), which matters for "bug trap" problems where one tree has trouble escaping. [PA §5.5.3 p. 236, Fig. 5.24]

## Equations (identical in both languages)

Steering with step size η (Karaman–Frazzoli's Steer):
$$x_{\text{new}}=\operatorname{Steer}(x_{\text{near}},x_{\text{rand}})=\arg\min_{z:\ \lVert z-x_{\text{near}}\rVert\le\eta}\lVert z-x_{\text{rand}}\rVert$$
Reading: move from the nearest vertex straight toward the sample, but at most η.

Voronoi bias (uniform sampling over a bounded space X, holonomic case):
$$\Pr(v\ \text{is extended})=\frac{\mu(\operatorname{Vor}(v))}{\mu(X)}$$
Reading: a vertex is picked as often as its Voronoi cell is large, and the big cells are on the frontier. (LK state the proportionality in words, p. 5; the formula is our transcription.)

Cost-to-come along the tree:
$$\operatorname{Cost}(v)=\operatorname{Cost}(\operatorname{Parent}(v))+\lVert v-\operatorname{Parent}(v)\rVert,\qquad \operatorname{Cost}(x_{\text{init}})=0$$

RRT* connection radius and the asymptotic-optimality condition (KF arXiv v1, Algorithm 6 and Theorem 38):
$$r(|V|)=\min\left\{\gamma_{\mathrm{RRT}^*}\left(\frac{\log|V|}{|V|}\right)^{1/d},\ \eta\right\},\qquad \gamma_{\mathrm{RRT}^*}>\bigl(2(1+1/d)\bigr)^{1/d}\left(\frac{\mu(X_{\text{free}})}{\zeta_d}\right)^{1/d}$$
Reading: the neighbourhood shrinks as the tree grows, but slowly enough that each new vertex still sees about log|V| neighbours.

Symbols: x_rand random sample; x_near nearest tree vertex; x_new new vertex; η maximum step; V vertex set, |V| its size; d dimension of the space; μ(X_free) volume (area) of free space; ζ_d volume of the unit ball in d dimensions (ζ₂ = π); Vor(v) Voronoi cell of vertex v.

## Worked example (`example.py`, output in `example.stdout.txt`)

Original synthetic program, numpy only, deterministic (seeded `default_rng`), ~2.6 s; output identical under numpy 1.26.4 and numpy 2.x on the test host. World: point robot in [0,10]², three closed rectangular walls (2,0)-(3,7), (5,3)-(6,10), (7,0)-(8,6), forming an S-shaped corridor; start (1,1); goal disc of radius 0.5 around (9,1). Collision checking of edges is exact (Liang–Barsky segment–rectangle clipping), not sampled. The exact optimum comes from a visibility graph over rectangle corners plus Dijkstra.

Numbers to quote:
- Free area 80.0. Optimal path length to the goal point 21.8162; to the goal-disc boundary 21.3162 (ratios below are relative to 21.3162).
- **[1] Basic RRT** (η = 0.5, goal bias 0.05, stop at first vertex inside the goal disc). Seed 0: 899 iterations, 542 vertices, path 27.8689, ratio 1.307. Over 20 seeds: all 20 solved; median 1171 iterations (min 711, max 1718); path/optimum ratio mean 1.449, min 1.295, max 1.585.
- **[2] Voronoi bias**, LaValle-1998-style setting (empty [0,100]², step 1, root (50,50), 500 vertices): RRT farthest vertex 48.28 from the root, 37.9% of a 100×100 grid of test points within distance 5 of some vertex; naive random tree (random vertex, random direction): farthest vertex 6.19, 2.8% covered.
- **[3] RRT vs RRT* on the same sample sequence** (seed 1, η = 1.0, γ* = 8.7404, γ = 1.1γ* = 9.6144): at 1000 iterations 451 vertices, no path yet for either; at 2000 iterations 1219 vertices, radius 0.7343, RRT 33.3145 (1.563×), RRT* 23.7576 (1.115×), 1150 rewires so far; at 3000: 2041 vertices, radius 0.5876, RRT 33.3145 (1.563×), RRT* 23.1021 (1.084×), 1777 rewires; at 4000: 2858 vertices, radius 0.5074, RRT 33.3145 (1.563×), RRT* 22.3850 (1.050×), 2422 rewires. RRT's best path is frozen from 2000 to 4000 iterations; RRT*'s keeps improving. Check line: stored RRT* costs equal costs recomputed along parent links (True).
- **[4] Five more seeds (2–6) at 2000 iterations**, best cost / optimum: RRT 1.726, 1.455, 1.459, 1.499, 1.577 (mean 1.543); RRT* 1.070, 1.077, 1.056, 1.065, 1.046 (mean 1.063).

Notes for the writer: "iterations" counts samples drawn; "vertices" counts accepted extensions (samples whose steered point or edge collides are discarded). The printed radius is the one used for the last accepted vertex and is computed from the vertex count *before* that insertion (e.g. 1218 at the 2000-iteration checkpoint). γ = 1.1γ* is our choice. All numbers are properties of this toy world and these seeds, not general performance figures.

## Exercises (with worked answers)

1. **Understanding.** Why does an RRT spread out quickly while a "naive" random tree (pick a random vertex, move in a random direction) stays near the root? Use the example's numbers.
   *Answer:* In an RRT the vertex to extend is the nearest vertex to a uniform sample, so each vertex is chosen with probability proportional to the area of its Voronoi cell; vertices on the frontier have huge cells and are chosen most, which pulls the tree outward (L98 p. 3; LK pp. 4–5). The naive tree picks every vertex equally often, and most vertices are near the root, so it keeps growing where it already is. In the example, after 500 vertices the RRT's farthest vertex is 48.28 from the root and 37.9% of test points are within 5 of the tree; the naive tree reaches only 6.19 and covers 2.8%.

2. **Hand calculation.** (a) In the example world, the shortest path from (1,1) to (9,1) bends around the corners (2,7), (3,7), (5,3), (6,3), (7,6), (8,6). Compute its length and check the program's 21.8162. (b) Compute γ* for RRT* in this world (d = 2, free area 80) and check 8.7404.
   *Answer:* (a) Segments: (1,1)→(2,7): √(1+36) = 6.0828; (2,7)→(3,7): 1; (3,7)→(5,3): √(4+16) = 4.4721; (5,3)→(6,3): 1; (6,3)→(7,6): √(1+9) = 3.1623; (7,6)→(8,6): 1; (8,6)→(9,1): √(1+25) = 5.0990. Sum = 21.8162. Stopping at the goal disc (radius 0.5) saves 0.5 along the last straight segment: 21.3162. (b) γ* = (2(1+1/2))^{1/2}·(80/π)^{1/2} = √3·√25.465 = 1.7321 × 5.0463 = 8.7404.

3. **Boundary / counterexample.** A teammate says: "RRT is probabilistically complete, so if we run it long enough the path will become the shortest one; and if it fails after 10 000 iterations, there is no path." Give two counterexamples.
   *Answer:* (i) Probabilistic completeness concerns finding *a* path, not its length. Karaman–Frazzoli prove RRT is not asymptotically optimal: its best cost converges to a random value above the optimum with probability one (Theorem 33, KF p. 28). In the example RRT's best path stays at 33.3145 (1.563×) from 2000 to 4000 iterations while RRT* improves to 1.050×. (ii) Probabilistic completeness is not completeness: failure after any finite budget does not prove that no path exists (PA pp. 185–186), and in narrow passages the needed number of samples can be very large; a planner that can certify "no path" is a complete (combinatorial) method.

4. **Transfer / method choice.** Choose a planner and justify: (a) a car-like robot with dynamics must reach a goal region once, in a new environment; (b) a 7-joint arm in a fixed work cell must answer thousands of start–goal queries; (c) a point robot on a small 2-D grid map where the provably shortest path at grid resolution is wanted; (d) a mobile robot that should return a first path quickly and keep improving it while time remains.
   *Answer:* (a) A single RRT with EXTEND, sampling in state space and applying inputs through the simulator: it needs no steering between two given states, which is why RRTs were designed (L98 p. 1; LK pp. 3, 8–9). (b) A probabilistic roadmap: precomputation pays off over many queries (LK p. 9; see `probabilistic-roadmaps`). (c) Grid A*: optimal up to grid resolution, and the grid is small in 2-D (KF p. 4 notes this resolution limit and exponential growth with dimension; see `a-star`). (d) RRT* (anytime; asymptotically optimal under KF's radius condition), or RRT followed by local optimisation (`trajectory-optimization`).

5. **Boundary (optional).** Why can too much goal bias hurt?
   *Answer:* With strong bias the tree keeps extending its vertex nearest the goal straight toward it; behind a wall that vertex is repeatedly Trapped, like a potential-field planner in a local minimum (LK p. 7; PA p. 235). Small biases (0.05 in LK, 1/100 in PA) keep most samples exploring.

## Chinese terminology

| English | Chinese | note |
|---|---|---|
| rapidly-exploring random tree (RRT) | 快速探索随机树（RRT） | catalogue |
| rapidly exploring dense tree (RDT) | 快速探索稠密树（RDT） | new |
| motion planning / path planning | 运动规划 / 路径规划 | |
| configuration space (C-space) | 位形空间（C 空间） | as robotics-overview zh ("位形") |
| free space / obstacle region | 自由空间 / 障碍区域 | |
| state space | 状态空间 | |
| degrees of freedom | 自由度 | |
| holonomic / nonholonomic constraint | 完整约束 / 非完整约束 | |
| kinodynamic planning | 运动动力学规划 | new |
| state transition equation | 状态转移方程 | |
| incremental simulator | 增量模拟器 | |
| collision detection / collision checker | 碰撞检测 / 碰撞检测器 | |
| metric | 度量 | |
| nearest neighbour | 最近邻 | existing usage |
| step size | 步长 | |
| steering (Steer) | 转向函数（Steer） | |
| EXTEND / CONNECT | 扩展（EXTEND）/ 连接（CONNECT） | keep the uppercase names |
| Reached / Advanced / Trapped | 已到达 / 已前进 / 受困 | keep English in parentheses |
| goal bias | 目标偏置 | |
| bidirectional RRT | 双向 RRT | |
| Voronoi region / Voronoi bias | Voronoi 区域 / Voronoi 偏置 | keep "Voronoi" untranslated |
| probabilistic completeness | 概率完备性 | existing usage |
| resolution completeness | 分辨率完备性 | |
| asymptotic optimality | 渐近最优性 | existing usage |
| choose parent / rewire | 选择父节点 / 重连（rewire） | |
| cost-to-come | 到达代价 | |
| single-query / multiple-query | 单查询 / 多查询 | existing usage |
| local minimum / potential field | 局部极小 / 势场 | existing usage |
| narrow passage / bug trap | 狭窄通道 / “虫子陷阱”（bug trap） | |
| Kd-tree | k-d 树 | |
| visibility graph | 可见性图 | |

## Pitfalls for the writer

- **Year and venue of the first RRT paper.** It is a 1998 Iowa State technical report (TR 98-11, Oct. 1998, per LaValle's book bibliography). Do not call it a journal or ICRA paper. The 2001 source we read is the WAFR-2000 book chapter "Progress and prospects," **not** the IJRR 2001 "Randomized kinodynamic planning" paper (not read).
- **Probabilistic completeness ≠ completeness ≠ optimality.** Keep the three apart. The nonholonomic completeness theorem (LK Theorem 5) holds only under the restrictive conditions listed in claim 11.
- **Path-length ratios 1.3–2.0 / 1.3–1.7** are LaValle's experimental observations in 2-D convex/square regions, not bounds. Our 1.449 mean is a toy result in our world.
- **RRT* radius condition**: we read arXiv v1. Its Theorem 38 constant is (2(1+1/d))^{1/d}(μ/ζ_d)^{1/d} — different from the PRM*/RRG constant 2(1+1/d)^{1/d}(μ/ζ_d)^{1/d}. Do not mix them, and say "in the 2011 arXiv version" when giving the constant; later literature revisited these constants (not read here, so do not discuss).
- **Asymptotic optimality is a limit statement** (almost-sure convergence as n → ∞); our 1.050× at 4000 iterations is one run, not a convergence proof.
- **KF's results assume no differential constraints**; do not claim RRT* is asymptotically optimal for kinodynamic systems on the strength of KF 2011.
- **The Voronoi formula** is our transcription of LK's sentence (probability proportional to Voronoi area); it needs uniform sampling and the holonomic nearest-vertex rule.
- **"Rapidly-exploring"** (hyphenated) is the papers' spelling; LaValle's book writes "rapidly exploring". Either is fine; be consistent.
- **Do not cite Kuffner & LaValle ICRA 2000 (RRT-Connect)**: not read. Describe RRT-Connect-style variants through LK §5 ("RRT-ExtCon").
- **Edge collision checking**: our example is exact for rectangles; real planners usually sample edges at a step Δq, which can miss thin obstacles (PA p. 216).
- Do not teach PRM internals, kinodynamic steering, or trajectory optimisation here — link/inline-code neighbours.
- Every example number is synthetic and seed-dependent; say so.
