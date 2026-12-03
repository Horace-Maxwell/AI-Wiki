# probabilistic-roadmaps — research fact sheet (batch 016)

Catalogue: `probabilistic-roadmaps|概率路线图|Probabilistic roadmaps` (robotics volume, `src/data/catalogue.txt` line 791).
Researched 2026-12-03 by a Claude research subagent. Fact cutoff 2026-09-04 (all sources are 1996–2011; nothing time-sensitive).

## Scope

**This article answers:** what a probabilistic roadmap (PRM) is, how its two phases work (learning/preprocessing: sample free configurations and connect nearby ones with a local planner; query: link start and goal to the roadmap and run a graph search), why it suits many queries in a fixed environment and high-dimensional configuration spaces, what it guarantees (probabilistic completeness; asymptotic optimality only with the right connection rule, PRM*), and where it fails (narrow passages, changing environments, hard local connections for nonholonomic robots). It covers: the original Kavraki–Švestka–Latombe–Overmars method (construction step, forest vs graph, local planner trade-off, distance function, expansion step with failure-ratio weights, query phase, parameters, experimental claims); LaValle's generic sampling-based roadmap (neighbourhood choices, union-find, why the "probabilistic" part is not essential, ε-goodness, visibility roadmaps, sampling heuristics such as Gaussian and bridge-test sampling); Karaman–Frazzoli's PRM/sPRM/k-nearest/PRM* analysis.

**Belongs to neighbours (name, do not cover in depth):**
- `rrt` (this batch) — single-query, tree-based sampling planner; link to it. LaValle–Kuffner describe PRM as the limiting case of many merged RRTs.
- `uniform-cost-search` (published; Dijkstra) and `a-star` (published) — the graph search used in the query phase.
- `ann-search`, `knn` (published) — nearest-neighbour structures for finding candidate neighbours.
- `robotics-overview`, `robot-kinematics`, `inverse-kinematics` (published) — configuration space, articulated robots.
- `trajectory-optimization` (this batch) — smoothing/refining roadmap paths; one line.
- `occupancy-maps` (this batch) — a map source for collision checks; one line.
- `monte-carlo-integration` (published) — the same "probability a uniform sample hits a small set" reasoning; optional related link.
- `grasping`, `manipulation` (not yet written; inline code only) — multi-query arm motions in work cells.
- Combinatorial roadmaps (visibility graph, Voronoi diagram, silhouette) — mention as predecessors only.

## Kind and level

- kind: `concept`
- level: `intermediate`

## Sources actually read

| id | what |
|---|---|
| `kavraki-prm-1996-scoped-016` | L. E. Kavraki, P. Švestka, J.-C. Latombe, M. H. Overmars, "Probabilistic roadmaps for path planning in high-dimensional configuration spaces," IEEE Trans. Robotics and Automation 12(4):566–580, 1996. Read a 40-page double-spaced manuscript version hosted by the Kavraki lab (kavrakilab.org/publications/kavraki-svestka1996probabilistic-roadmaps-for.pdf), whose first page carries that citation. Type-3 fonts, so **read via OCR** (200 dpi, tesseract). **Locators are manuscript page numbers (1–40), not journal pages.** Read in full: pp. 1–18 (abstract, §1, §2 related work, §3 general method: §3.1.1 construction step, §3.1.2 expansion step, §3.2 query phase, opening of §4); p. 28 (learning vs query collision checks; RPP comparison; free-base robot); pp. 32–34 (§7 conclusion). Skimmed openings only of pp. 19–27, 29–31 (planar-robot specifics, experiment tables). Tables not used. |
| `lavalle-planning-algorithms-ch5-scoped-016` | S. M. LaValle, *Planning Algorithms* (Cambridge University Press, 2006), Ch. 5, author PDF lavalle.pl/planning/ch5.pdf. Read: pp. 185–186 (completeness notions); §5.6 pp. 237–245 in full (§5.6.1 basic method, Fig. 5.25, neighbourhood options, query phase, analysis with ε-goodness eq. (5.41), Fig. 5.27; §5.6.2 visibility roadmap; §5.6.3 heuristics: vertex enhancement, boundary sampling, Gaussian sampling, bridge test, medial axis); end of §5.5.3 p. 237 (PRM as limit of many trees); Further Reading pp. 245–246. Also read for the RRT topic: §5.3.4 opening, §5.5. Not read: §5.1–5.2, §5.3.1–5.3.3, §5.4 (except the bug-trap passage). |
| `karaman-frazzoli-optimal-sampling-2011-scoped-016` | S. Karaman and E. Frazzoli, arXiv:1105.1186v1 (2011), preprint of the IJRR 30(7) article. Read pp. 1–6, 11–17, 28–29 (details in the RRT sheet). PRM-relevant: §1.1 p. 3, §1.3 p. 4, Table 1 p. 5, §3.2 Algorithms 1–2 and variants p. 12, §3.3 PRM* and k-nearest PRM* pp. 13–14, Definition 14 and Theorem 15 p. 17, Theorems 34–35 p. 28. Theorem 29 (non-optimality of PRM, p. 24) seen only as its statement line; the claim is taken from §1.3 p. 4 where it is summarised. Proofs not read. |
| `lavalle-kuffner-rrt-progress-2001-scoped-016` | LaValle & Kuffner, "Rapidly-exploring random trees: Progress and prospects" (2001), read via OCR, PDF pp. 1–9. PRM-relevant: p. 3 (PRM connection problem for differential constraints), p. 9 (PRM as the limiting case of merged RRTs; single- vs multiple-query comparison is not straightforward). |
| `lavalle-rrt-1998-scoped-016` | LaValle 1998 TR 98-11, 4 pages, read in full via OCR. PRM-relevant: p. 1 (PRM local planner may be as hard as a nonlinear controller for nonholonomic systems; PRM may need thousands of connections), p. 3 (PRM needs k-nearest queries and many extra edges). Optional for this article. **Not listed in data.json**; the article should cite only the four data.json sources unless the integrator adds this one. |

Not read: Kavraki & Latombe 1994 and Overmars 1992 predecessors; Kavraki, Kolountzakis & Latombe 1998 (the probabilistic-completeness analysis KF cite); Hsu et al. bridge test paper; Boor et al. Gaussian sampling paper; Bohlin & Kavraki Lazy PRM; Siméon et al. visibility PRM. Describe those only through LaValle's §5.6.3 summaries.

## Key claims

Abbreviations: K = `kavraki-prm-1996-scoped-016` (manuscript pages); PA = `lavalle-planning-algorithms-ch5-scoped-016`; KF = `karaman-frazzoli-optimal-sampling-2011-scoped-016`; LK = `lavalle-kuffner-rrt-progress-2001-scoped-016`; L98 = `lavalle-rrt-1998-scoped-016`.

1. Kavraki, Švestka, Latombe and Overmars (IEEE Trans. Robotics and Automation, 1996) present a motion planner for robots in static workspaces that works in two phases: a learning phase and a query phase. [K p. 1 abstract]
2. In the learning phase a probabilistic roadmap is built and stored as a graph: nodes are collision-free configurations, edges are feasible paths between them computed by a simple, fast local planner. [K p. 1; §3 p. 8]
3. In the query phase the start and goal are connected to two roadmap nodes, the graph is searched for a path between those nodes, and the path is turned into a robot motion by recomputing and concatenating the local paths. [K p. 2; §3.2 pp. 16–17]
4. The method targets robots with many degrees of freedom (say five or more) and holonomic robots in general; a variant with a different local planner was applied to nonholonomic car-like robots. [K pp. 2–3, p. 33]
5. The learning and query phases need not be strictly sequential: if queries fail often, the roadmap can be extended by resuming learning instead of starting over. [K p. 2; p. 17]
6. Earlier roadmap methods (visibility graph, Voronoi diagram, silhouette) compute a roadmap that completely captures free-space connectivity in one shot, but the first two are limited to low-dimensional C-spaces and the silhouette method is too complex to be practical. [K p. 6]
7. The PRM is never guaranteed to represent free-space connectivity fully; the authors say it eventually will if run long enough, "but we don't know how long is enough." [K p. 7]
8. The paper merges work of two teams (Utrecht and Stanford): a single-shot random planner later extended to a learning approach, and an independently introduced preprocessing scheme that built a probabilistic roadmap for many-dof robots; another similar planner was developed independently. [K pp. 7–8]
9. Construction step: repeatedly generate a random free configuration c, add it, and try to connect it with the local planner to candidate neighbours within a distance threshold, in order of increasing distance; candidates already in c's connected component are skipped, so no cycles form and the roadmap is a forest. [K §3.1.1 pp. 9–10]
10. Skipping same-component pairs saves time because an edge on a cycle never makes a query succeed, but it can make query paths unnecessarily long; the authors suggest path smoothing as the remedy. [K pp. 9–10]
11. Random configurations are drawn by sampling each coordinate uniformly over its joint range, then collision-checked; colliding samples are discarded. [K pp. 10–11]
12. Local planner trade-off: a powerful but slow local planner needs fewer nodes, a weak but fast one needs more; the authors' experiments favoured a very fast, deterministic local planner, which also lets local paths be recomputed instead of stored. [K pp. 11–12; p. 8]
13. Their general local planner joins two configurations by a straight segment in C-space, discretised so that no robot point moves more than a constant eps between consecutive checked configurations, each checked with the robot "grown" by eps. [K p. 12]
14. Capping the candidate-neighbour set at maxneighbors (typically about 30) makes each iteration's cost independent of roadmap size, so local-planner calls grow linearly with the number of nodes. [K p. 13]
15. Their distance function measures the largest workspace displacement of any robot point between two configurations, a cheap proxy for how likely the local planner is to fail. [K p. 13, eq. (1)]
16. Expansion step: nodes in "difficult" regions get higher weight (they used each node's local-planner failure ratio), nodes are picked with probability equal to their normalised weight, and a short random-bounce walk from the picked node adds a new node that is then connected to other components; small leftover components are discarded at the end. [K §3.1.2 pp. 13–16] LaValle states the failure-ratio statistic as n_f/(n_t + 1). [PA §5.6.3 p. 243]
17. Kavraki et al. report that splitting learning time 2:1 between construction and expansion gave good results over a large range of problems. [K p. 16]
18. Query connection: try roadmap nodes in increasing distance from s (ignoring those beyond maxdist) until the local planner succeeds, falling back to random-bounce walks; the query fails if s and g cannot be connected to the same component, which is detected quickly when there are few components. [K §3.2 pp. 16–17]
19. Experimental claims (planar articulated robots, 1990s workstation): the customized implementation answered difficult queries for many-dof robots in a fraction of a second after a few dozen seconds of learning; the general implementation took several minutes on the same problems. [K p. 1; §7 p. 33]
20. Learning required 2 to 3 orders of magnitude more collision checks than answering queries in their scene. [K p. 28]
21. Compared with the Randomized Path Planner (RPP), the roadmap answered queries much faster once built, but if learning time is counted, as it should be when planning only once in a workspace, RPP was faster on many problems. [K p. 7; p. 33]
22. Extending the method to environments with moving or added/removed obstacles was left as an open question. [K p. 34]
23. LaValle presents PRM as the main example of multiple-query planning: invest preprocessing to build a roadmap reachable from all of C_free, then answer many (q_I, q_G) queries with a local planner plus discrete graph search, assuming the obstacles stay the same. [PA §5.6 pp. 237–238]
24. LaValle argues the "probabilistic" part is not essential (deterministic dense samples work too) and calls the family sampling-based roadmaps. [PA p. 237; Further Reading p. 246]
25. The same-component test can be done in near-constant time with union-find; implementations wanting alternative routes (different homotopy classes) drop it and cap vertex degree instead. [PA §5.6.1 pp. 239–240]
26. Neighbourhood options: nearest K (typical K = 15; LaValle's default advice), up to K per connected component, all within a radius r (with a cap, typically K = 20), or all vertices (visibility roadmap); candidates are best tried in increasing distance, since short connections are cheaper to check and more likely collision-free. [PA p. 240]
27. If a query fails, one cannot conclude that no solution exists; with known dispersion one can only say no solution exists at the planner's resolution. [PA p. 240]
28. Narrow channels in C_free, created by tight clearances, are hard for sampling-based roadmaps; even a single thin corridor is hard, harder versions arise in higher dimensions. [PA pp. 240–241, Fig. 5.27]
29. ε-goodness: the smallest fraction of C_free visible (connectable by the local planner) from any free configuration; bounds on success probability can be stated in terms of ε and the number of vertices, but they are very conservative and ε cannot be computed efficiently. [PA pp. 241–242, eq. (5.41)]
30. Visibility roadmaps keep only "guards" (which see no other guard) and "connectors" (which see guards from two different components), giving much smaller roadmaps; guard placement depends on sample order. [PA §5.6.2 pp. 242–243]
31. Sampling heuristics for narrow passages: boundary sampling (binary search from colliding samples), Gaussian sampling (keep the free member of a nearby pair when exactly one is free), bridge test (keep the midpoint of a short segment whose endpoints both collide), and medial-axis sampling. [PA §5.6.3 pp. 243–245]
32. Karaman–Frazzoli's PRM (Algorithm 1) attempts connections to vertices within radius r, in increasing distance, skipping vertices in the same component, so the roadmap is a forest; the simplified sPRM (Algorithm 2) also connects within components. [KF pp. 11–12]
33. sPRM is probabilistically complete with failure probability decaying exponentially in the number of samples, for robustly feasible problems (KF Theorem 15, attributed to Kavraki et al. 1998). [KF p. 17; also p. 3]
34. If a problem is not robustly feasible (no path with positive clearance), the success probability of any sampling-based algorithm stays zero unless samples come from a distribution tailored to the problem. [KF p. 17]
35. KF prove that standard PRM is not asymptotically optimal, that sPRM is asymptotically optimal but computationally expensive, and that k-nearest sPRM is not probabilistically complete for k = 1 and not asymptotically optimal for any fixed k. [KF §1.3 p. 4]
36. PRM*: connect every pair within radius r(n) = γ_PRM (log n / n)^{1/d} with γ_PRM > 2(1 + 1/d)^{1/d}(μ(X_free)/ζ_d)^{1/d}; the average number of attempted connections per vertex then grows like log n, and the method is asymptotically optimal (Theorem 34). [KF pp. 13–14; p. 28]
37. k-nearest PRM*: use k(n) = k_PRM log n neighbours with k_PRM > e(1 + 1/d); k_PRM = 2e is valid for every problem instance (Theorem 35). [KF p. 14; p. 28]
38. KF note that the dispersion of n uniform random points is O((log n / n)^{1/d}), the same rate at which PRM* shrinks its radius. [KF p. 14]
39. KF state that the complexity of PRM* is within a constant factor of that of PRM-type planners that are only probabilistically complete. [KF p. 1 abstract]
40. LaValle & Kuffner: PRM performs significant precomputation for multiple queries, RRT planners do not, so direct performance comparisons are not straightforward; and starting a tree at every sample and merging trees reproduces PRM. [LK p. 9] Both RRT papers argue PRM's point-to-point local connections are hard for nonholonomic and kinodynamic systems. [L98 p. 1; LK p. 3]

## Equations (identical in both languages)

Roadmap and query (generic):
$$G=(V,E),\quad V\subset C_{\text{free}},\quad (a,b)\in E\iff \operatorname{LocalPlanner}(a,b)\ \text{succeeds}$$
Reading: nodes are free configurations; an edge means the local planner found a free path between them.

Chance that a uniform free sample lands in a small region B, and chance that none of N do (our example's narrow gap):
$$p=\frac{\mu(B)}{\mu(C_{\text{free}})},\qquad \Pr(\text{no sample in }B)=(1-p)^{N}$$
Reading: a gap with 0.55% of the free area receives no sample with probability (1 − 0.00552)^N. (Elementary probability, our own illustration.)

Exponential decay of failure (sPRM, robustly feasible problem; KF Theorem 15):
$$\Pr(\text{query solved with }n\text{ samples})>1-e^{-a n}\quad\text{for all } n>n_0$$
with constants a > 0, n₀ depending on the problem.

ε-goodness (LaValle eq. 5.41):
$$\epsilon(C_{\text{free}})=\min_{q\in C_{\text{free}}}\frac{\mu(\mathcal{V}(q))}{\mu(C_{\text{free}})}$$
where 𝒱(q) is the set of configurations the local planner can connect to q.

PRM* connection rules (KF arXiv v1):
$$r(n)=\gamma_{\mathrm{PRM}}\left(\frac{\log n}{n}\right)^{1/d},\ \ \gamma_{\mathrm{PRM}}>2\left(1+\frac{1}{d}\right)^{1/d}\left(\frac{\mu(C_{\text{free}})}{\zeta_d}\right)^{1/d};\qquad k(n)=k_{\mathrm{PRM}}\log n,\ \ k_{\mathrm{PRM}}>e\left(1+\frac{1}{d}\right)$$
Reading: shrink the neighbourhood as the roadmap grows, but slowly enough that each node keeps about log n neighbours.

Symbols: C_free free configuration space; μ volume (area); B a region (e.g. the gap); N, n number of roadmap samples; d dimension; ζ_d unit-ball volume (ζ₂ = π); 𝒱(q) visibility set of q.

## Worked example (`example.py`, output in `example.stdout.txt`)

Original synthetic program, numpy only, deterministic (seeded `default_rng`), ~2.7 s; output identical under numpy 1.26.4 and 2.x on the test host. World: point robot in [0,10]²; a wall at x ∈ [4.5, 5.5] with a single gap y ∈ [4.8, 5.2] (two rectangles), plus blocks (1.5,2)-(3,8), (7,1)-(8.5,4), (7,6)-(8.5,9). Exact Liang–Barsky segment–rectangle tests; exact optima from a visibility graph plus Dijkstra. Neighbours: each node tries its k = 10 nearest *earlier* nodes; queries link s and g to their 10 nearest roadmap nodes.

Numbers to quote:
- Free area 72.40; gap area 0.40; probability a uniform free sample lands in the gap 0.00552.
- **[1] One roadmap**, N = 300 uniform free samples (417 draws needed, i.e. 117 rejected as colliding). Forest (skip same component, as Kavraki et al.): 299 edges, 1 component, 521 edge collision checks. Graph (try all k candidates, cycles kept): 2512 edges, 1 component, 2945 edge checks.
- **[2] Queries** (optimum / PRM graph / PRM forest; each query used 20 linking checks):
  - (1,1)→(9,9): 12.5749 / 13.6986 (1.089×) / 26.6858 (2.122×)
  - (0.5,9.5)→(9.5,0.5): 13.8038 / 14.5737 (1.056×) / 35.4101 (2.565×)
  - (1,5)→(3.5,5): 7.5828 / 8.3420 (1.100×) / 10.8356 (1.429×)
  - (6,5)→(9.5,5): 3.5000 / 3.6939 (1.055×) / 5.7658 (1.647×)
  - Build checks / mean query checks = 2945 / 20.
- **[3] Narrow gap**, query (1,1)→(9,9), 40 seeds, uniform sampling, graph variant: N = 100: 23/40 solved, mean components 1.4, expected samples in gap 0.55; N = 200: 29/40, 1.3, 1.10; N = 400: 36/40, 1.1, 2.21; N = 800: 40/40, 1.0, 4.42.
- **[4] Same seeds and N = 200**: uniform 29/40 solved, mean 1.00 nodes inside the gap, 276 collision-checked draws per roadmap; Gaussian sampling (σ = 0.3) 37/40 solved, 4.30 nodes in the gap, 2339 draws per roadmap.
- **[5] PRM* rules for this world** (d = 2): γ*_PRM = 11.7590; k*_PRM = e(1 + 1/d) = 4.0774; minimum radius r(n) = 2.5234, 1.9139, 1.4392, 1.0749 and minimum k(n) = 18.78, 21.60, 24.43, 27.26 for n = 100, 200, 400, 800. (Our runs used fixed k = 10, below these thresholds — fine in practice here but outside the theorem.)
- **[6] Static-world assumption**: adding a box (2.5,0.5)-(4,1.5) after building roadmap [1] puts 65 of 2512 edges and 2 nodes in collision; they must be removed or rechecked before the next query.

Notes for the writer: "draws" are uniform points tried; only free ones become nodes. The graph variant's longer build (2945 vs 521 checks) buys much shorter paths (≈1.05–1.10× vs 1.43–2.57×); the forest's long paths illustrate Kavraki et al.'s remark that skipping cycles can lengthen paths (they recommend smoothing). Mean components in [3] counts all components, not only the two sides of the wall. All numbers are properties of this toy world and these seeds.

## Exercises (with worked answers)

1. **Understanding.** Why does a PRM split work into a learning phase and a query phase, and when does that pay off?
   *Answer:* Building the roadmap is the expensive part (most collision checks), answering a query only links two configurations and runs a graph search (K pp. 1–2; PA pp. 237–238). In example [1]–[2] the cycle-keeping roadmap cost 2945 edge checks, each query 20; Kavraki et al. report learning checks 2–3 orders of magnitude above query checks (K p. 28). This pays off when many queries share one static environment; for a single query, counting learning time, a single-query planner (RPP in their comparison, or an `rrt`) can be faster (K p. 7, p. 33; LK p. 9).

2. **Hand calculation.** (a) Check the optimum 7.5828 for the query (1,5)→(3.5,5) around the block (1.5,2)-(3,8). (b) The gap occupies p = 0.4/72.4 of the free area. Compute the probability that none of N = 100, 200, 400 uniform free samples lands in the gap and compare with the failure rates in [3].
   *Answer:* (a) The straight line is blocked; going over the top: (1,5)→(1.5,8): √(0.5² + 3²) = √9.25 = 3.0414; (1.5,8)→(3,8): 1.5; (3,8)→(3.5,5): 3.0414. Total 7.5828 (going under the bottom corners at y = 2 is the same length by symmetry). (b) p = 0.005525. (1 − p)^100 = 0.575, (1 − p)^200 = 0.330, (1 − p)^400 = 0.109. Observed failure rates: 17/40 = 0.425, 11/40 = 0.275, 4/40 = 0.100. The numbers are close but not equal: a node inside the gap is neither strictly necessary (two nodes lined up on either side can see each other through the gap) nor sufficient (it must also connect to both sides within its 10 nearest neighbours).

3. **Boundary / counterexample.** "Our PRM query failed after 10 000 samples, so the start and goal are in different free-space components." Give two reasons this may be false, and one situation in which no sampling-based planner will ever succeed.
   *Answer:* (i) A PRM is probabilistically complete, not complete: failure may only mean too few samples in a narrow passage (PA p. 240; K p. 7). In [3], 17 of 40 roadmaps with N = 100 failed although a path always exists. (ii) The connection rule matters: a fixed small k can leave the graph disconnected; KF show k-nearest sPRM with k = 1 is not even probabilistically complete (KF p. 4). (iii) If every solution must touch an obstacle (zero clearance, not robustly feasible), the success probability of any sampling-based planner remains zero (KF p. 17).

4. **Transfer / method choice.** Pick a planner: (a) a robot arm in a fixed welding cell that must move between hundreds of taught poses each shift; (b) a car-like robot with dynamics entering a new parking garage once; (c) the welding cell after a fixture is added between two shifts; (d) a 2-D map with one 0.4 m doorway where uniform sampling keeps missing the door.
   *Answer:* (a) PRM: many queries, static cell — the case Kavraki et al. designed for (K p. 3 lists point-to-point welding in car assembly as an example task). (b) A single-query tree planner (`rrt`): no precomputation, and no need to connect two prescribed states exactly, which is hard for nonholonomic systems (L98 p. 1; LK p. 3). (c) Reuse the roadmap but remove or recheck edges and nodes that now collide (example [6]: 65 of 2512 edges); a fresh build is not required (K p. 17 on extending roadmaps; K p. 34 lists dynamic scenes as open). (d) Bias sampling toward narrow regions: Gaussian or bridge-test sampling (PA §5.6.3); in example [4] Gaussian sampling raised success from 29/40 to 37/40 at N = 200 but needed about 8.5× as many collision-checked draws (2339 vs 276).

5. **PRM* (optional).** For the example world (d = 2, free area 72.4), compute the PRM* minimum radius constant and the minimum k at n = 800.
   *Answer:* γ* = 2(1 + 1/2)^{1/2}(72.4/π)^{1/2} = 2 × 1.2247 × 4.8006 = 11.759. k*_PRM = e × 1.5 = 4.0774; k(800) > 4.0774 × ln 800 = 4.0774 × 6.6846 = 27.26, so at least 28 neighbours — more than the k = 10 used in our runs.

## Chinese terminology

| English | Chinese | note |
|---|---|---|
| probabilistic roadmap (PRM) | 概率路线图（PRM） | catalogue |
| sampling-based roadmap | 基于采样的路线图 | LaValle's name |
| learning phase / preprocessing phase | 学习阶段 / 预处理阶段 | |
| query phase | 查询阶段 | |
| construction step / expansion step | 构建步 / 扩张步 | |
| local planner / local path | 局部规划器 / 局部路径 | |
| configuration space (C-space) / free space | 位形空间（C 空间）/ 自由空间 | as robotics-overview zh |
| collision checking | 碰撞检测 | |
| connected component | 连通分量 | |
| forest / cycle | 森林 / 环 | |
| union-find | 并查集 | |
| nearest K / radius neighbourhood | 最近 K 个 / 半径邻域 | |
| graph search (Dijkstra, A*) | 图搜索（Dijkstra、A*） | existing usage |
| single-query / multiple-query | 单查询 / 多查询 | existing usage |
| static workspace | 静态工作空间 | |
| degrees of freedom (dof) | 自由度 | |
| holonomic / nonholonomic | 完整 / 非完整 | |
| narrow passage | 狭窄通道 | |
| ε-goodness | ε-良好性（ε-goodness） | new; keep English |
| visibility roadmap; guard / connector | 可见性路线图；守卫点 / 连接点 | new |
| Gaussian sampling / bridge test / medial axis | 高斯采样 / 桥测试 / 中轴 | |
| random-bounce walk | 随机反弹游走 | new |
| probabilistic completeness | 概率完备性 | existing usage |
| resolution completeness | 分辨率完备性 | |
| asymptotic optimality | 渐近最优性 | existing usage |
| robustly feasible / clearance | 鲁棒可行 / 间隙（净空） | |
| dispersion | 散布度（dispersion） | new; keep English |
| path smoothing / shortcutting | 路径平滑 / 捷径化 | |

## Pitfalls for the writer

- **Page numbers for Kavraki et al.** are manuscript pages (1–40) of the lab-hosted preprint-style PDF, not journal pages 566–580. Say "manuscript" or cite by section (§3.1.1, §3.1.2, §3.2, §7).
- **Who invented PRM:** the 1996 paper merges two teams' earlier work (K pp. 7–8). Do not say PRM was invented in 1996 by one person; say the 1996 paper is the standard reference that combined them. Do not give years for the predecessors (not read).
- **Forest vs graph:** Kavraki et al.'s construction step skips same-component pairs (a forest). Many later implementations keep cycles. Do not present cycles as the original method.
- **Experimental timings** (fraction of a second, a few dozen seconds of learning) are from 1990s workstations and planar articulated robots; attribute and date them.
- **"Probabilistic" is not essential** (LaValle); deterministic samples give resolution completeness. Keep the distinction from probabilistic completeness.
- **Probabilistic completeness vs exponential rate:** the exponential bound (KF Theorem 15) is for the simplified sPRM on robustly feasible problems, attributed to Kavraki et al. 1998 (not read). Do not attribute it to the 1996 paper.
- **PRM* constants** come from arXiv v1 and differ from the RRT* constant; quote them with "in Karaman and Frazzoli's analysis". A fixed k (e.g. 10 or 15) is a practical heuristic outside the theorem.
- **Failure probability (1 − p)^N** is our elementary illustration, not a result from the sources; the observed failure rates differ from it for reasons given in exercise 2.
- **Gaussian sampling helped in our toy run** (37/40 vs 29/40) at a much higher sampling cost; do not generalise. LaValle says such heuristics are often problem-specific (PA p. 243).
- **ε-goodness bounds** exist but LaValle calls them very conservative and not computable; do not present them as practical tuning tools.
- Do not teach RRT internals here; link `rrt`. Use inline code for `grasping` and `manipulation`.
- Every example number is synthetic and seed-dependent; say so.
