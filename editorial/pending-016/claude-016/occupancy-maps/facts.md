# occupancy-maps — research fact sheet (batch 016)

Catalogue: `occupancy-maps|占据栅格地图|Occupancy grid maps` (robotics volume, `src/data/catalogue.txt` line 789).
Researched 2026-12-03 by a Claude research subagent. Fact cutoff 2026-09-04 (sources: 1990, 2003, 2010, 2016; nothing time-sensitive).

## Scope

**This article answers:** what an occupancy grid is (a tessellation of space into cells, each holding the probability that it is occupied), how it is estimated from range sensors with known poses (per-cell binary Bayes filter, independence assumption, inverse sensor model, log-odds additive update, prior term), how cell probabilities are turned into decisions (occupied/free/unknown, unknown ≠ 0.5 "half occupied"), what grids are used for (planning, obstacle avoidance, multi-sensor integration, localisation), and their limits (cell independence conflicts, correlated repeated readings, static-world assumption and dynamic objects, unseen interiors, resolution/memory, need for known poses). Short history: Elfes and the Dolphin sonar system (heuristic "certainty grids" → occupancy grids), Thrun's forward-model critique.

**Belongs to neighbours (name by ID, do not cover in depth):**
- `state-estimation` (this batch) — Bayes filter; the per-cell update is a static binary Bayes filter.
- `slam` (this batch) — mapping when poses are unknown; here poses are assumed known.
- `localization` (this batch) — using a map to estimate pose; grids are one map type.
- `sensor-fusion` (this batch) — general multi-sensor fusion; here only the grid-level "independent opinion pool".
- `bayes-theorem`, `logistic-regression` (published) — Bayes' rule; log-odds/logit transform.
- `a-star` (published) — grid search planners operate on occupancy grids (Elfes used A*).
- `gaussian-splatting`, `nerf` — other 3-D scene representations; not covered.

## Kind and level

- kind: `concept`
- level: `intermediate`

## Sources actually read

| id | what |
|---|---|
| `elfes-occupancy-grids-uai-1990-scoped-016` | A. Elfes, "Occupancy Grids: A Stochastic Spatial Representation for Active Robot Perception", Proceedings of the Sixth Conference on Uncertainty in Artificial Intelligence (UAI 1990), pp. 136–146; open copy arXiv:1304.1098 (posted 2013). Read: proceedings pages 136–143 (abstract, §1, §2.1–2.6 incl. eqs. 1–10, 13, Figs. 1–3, §3.1–3.2, §4.1–4.4 opening). Not read: pp. 144–146 (rest of §4, §5 onwards, references). Note: this is not Elfes's 1989 IEEE *Computer* article (no open copy used) nor his 1987 journal paper. |
| `thrun-occupancy-forward-models-2003-scoped-016` | S. Thrun, "Learning Occupancy Grids With Forward Sensor Models" (author PDF linked from his CMU page, cs.cmu.edu/~thrun/papers/thrun.occ-journal.pdf; the PDF has no venue line; a search listing gives Autonomous Robots 15:111–127, 2003, not verified from the PDF). Read: pp. 1–9 (abstract, §1 introduction, Figs. 1–2, §2 standard occupancy grid mapping with inverse models eqs. 1–17 and Table 1, §3 opening and §3.1 forward model description) and pp. 20–22 (Figs. 4–6 and accompanying experimental text). Preprint page numbers. Not read: pp. 10–19 (EM derivation), pp. 23–28. |
| `cadena-past-present-future-slam-2016-scoped-016` | (shared with `slam`) Cadena et al. 2016, arXiv v4; for this topic only §V pp. 8–10: 2-D paradigms (landmark vs occupancy grid), IEEE RAS 2-D map standard mention, spatial-partitioning representations (voxels, octrees), occupancy grids as probabilistic spatial-partitioning, 2.5-D elevation maps. |
| `grisetti-graph-slam-tutorial-2010-scoped-016` | (shared with `slam`) Grisetti et al. preprint p. 2 (dense representations such as occupancy grids usually used with range sensors) and Fig. 2(c) caption p. 3 (grey = unobserved, white = traversable, black = occupied). |

Not read: Elfes 1987 / 1989 *Computer*; Moravec & Elfes 1985; Thrun–Burgard–Fox *Probabilistic Robotics* ch. 9 (no open copy used); OctoMap papers; the IEEE 1873 map standard itself.

## Key claims

Abbreviations: E = `elfes-occupancy-grids-uai-1990-scoped-016`; T = `thrun-occupancy-forward-models-2003-scoped-016`; C = `cadena-past-present-future-slam-2016-scoped-016`; G = `grisetti-graph-slam-tutorial-2010-scoped-016`.

1. An occupancy grid is a multi-dimensional (typically 2-D or 3-D) tessellation of space into cells, each storing a probabilistic estimate of its state; formally a discrete-state (binary) random field over a spatial lattice. [E p. 137, §2.1]
2. Each cell's state is a binary random variable, occupied or empty, with P(occ) + P(emp) = 1. [E p. 137, §2.2]
3. Elfes motivates grids against the "Geometric Paradigm" (extracting lines/surfaces with prior models and heuristics), which he says yields sparse, brittle models and handles sensor uncertainty poorly. [E p. 136, §1]
4. Exact estimation over all world configurations is intractable (2^{m²} alternatives for an m × m map), so cells are estimated as independent random variables — a Markov random field of order 0; Elfes notes higher-order MRFs are needed for tasks like precise shape recovery. [E p. 138]
5. Elfes uses non-informative (maximum-entropy) priors: P(occ) = P(emp) = 1/2. [E p. 138, eq. 5]
6. For an ideal range sensor, the resulting occupancy profile is 0 for cells before the measured range, 1 at the measured cell, and 1/2 (unknown, unobserved) beyond. [E p. 138, eq. 6, Fig. 1]
7. With a Gaussian range-noise sensor, repeated updates make the cell profile converge toward the ideal-sensor profile (Fig. 2, sensor at x = 0, r = 2.0, grid initialised to 0.5). [E p. 139, Fig. 2]
8. The grid is updated incrementally with the sequential form of Bayes' theorem: the current cell estimate serves as the prior for the next reading; sensor-model terms can be tabulated offline for fast updating. [E p. 140, §2.3, eq. 10]
9. Readings from different (independent) sensors can update the same grid with the same kind of formula; combining separately built grids reduces to the "Independent Opinion Pool". Elfes and Matthies integrated a sonar array and a scanline stereo module this way. [E p. 140, §2.4; p. 142, §3.2]
10. Decisions use the MAP rule: occupied if P(occ) > P(emp), empty if smaller, unknown if equal; an UNKNOWN band can be defined instead of a single threshold, and many tasks (e.g., path planning with a risk cost) can use the probabilities directly. [E pp. 140–141, §2.6, eq. 13]
11. Occupancy grids were first developed for sonar mapping; an earlier heuristic approach called Certainty Grids led to the framework, tested in the Dolphin system for sonar-based mapping and navigation. [E p. 141, §3.1]
12. Elfes's Dolphin system did path planning and obstacle avoidance with potential functions and A* search directly on the grid, minimising a cost combining cell occupancy risk and path length. [E p. 142, §4.1, eq. 14]
13. Occupancy grids enable localisation, path planning, collision avoidance and people finding; they have been built with sonar, laser range finders and stereo vision, mostly in 2-D, some volumetric 3-D. Thrun calls them arguably the most successful environment representation in mobile robotics to date (as of his paper). [T pp. 1–2, §1]
14. Standard occupancy mapping estimates p(m_{x,y} | z_1..z_T) separately for each cell, with poses assumed known. [T pp. 4–5, eqs. 1–2]
15. For computational reasons the log-odds l = log[p/(1 − p)] is computed instead of p; it can take any real value. [T p. 5, eq. 3]
16. Two assumptions are used: the static world assumption p(z_t | z_{1:t−1}, m) = p(z_t | m), and the much stronger per-cell assumption p(z_t | z_{1:t−1}, m_{x,y}) = p(z_t | m_{x,y}); Thrun calls the latter incorrect even in static worlds because a sensor cone sweeps over many cells. [T p. 5, eqs. 6–7]
17. Applying Bayes' rule to p(z_t | m_{x,y}) and dividing the occupied and free versions cancels hard-to-compute terms, giving the recursive log-odds update l_t = log[p(m | z_t)/(1 − p(m | z_t))] − log[p(m)/(1 − p(m))] + l_{t−1}, initialised at the prior log-odds. [T p. 6, eqs. 8–15]
18. Only two probabilities are needed: the prior p(m_{x,y}), commonly set between 0.2 and 0.5 depending on expected obstacle density, and the inverse sensor model p(m_{x,y} | z), which maps a measurement back to its causes. [T pp. 7–8, eq. 17, Table 1]
19. The inverse model ignores neighbouring cells; Thrun argues this independence causes conflicts even with noise-free data (e.g., an open door seen by wide sonar cones gets closed in the map), and that this affects any cell-independent update rule, multiplicative or additive. [T pp. 2–3, 8; Figs. 1–2]
20. Thrun's alternative uses forward models p(z | m) and expectation maximisation to find a maximum-likelihood map in the full high-dimensional space; in his simulated corridor, the conventional algorithm missed an open door seen once or three times, while his method recovered it; with 16 readings the conventional map also showed the door. [T pp. 4, 8, 20–21, Fig. 4]
21. In 2-D, landmark-based maps and occupancy grid maps are the two predominant paradigms; occupancy grids can be viewed as probabilistic variants of spatial-partitioning (voxel/octree) representations, and 2.5-D elevation maps are used in 3-D environments without hanging obstacles. [C pp. 8–10, §V]
22. Dense representations such as occupancy grids are usually used with range sensors; in a typical rendered grid, grey cells are unobserved, white traversable and black occupied. [G pp. 2–3, Fig. 2(c)]
23. Building a global grid from multiple robot positions requires registering the views, i.e., knowing (or estimating) the relative transformations between data-gathering positions; Elfes handled position uncertainty with covariance-based motion estimates and grid-to-grid correlation matching. [E pp. 141, 143, §§3.1, 4.2–4.4]

## Equations (identical in both languages)

Log-odds and its inverse:
$$l=\log\frac{p}{1-p},\qquad p=1-\frac{1}{1+e^{l}}$$
Recursive per-cell update (inverse sensor model, prior p₀ = p(m_{x,y})):
$$l_t=l_{t-1}+\log\frac{p(m_{x,y}\mid z_t)}{1-p(m_{x,y}\mid z_t)}-\log\frac{p_0}{1-p_0},\qquad l_0=\log\frac{p_0}{1-p_0}$$
Equivalent sequential Bayes update in probability form (two-state cell):
$$P(\mathrm{occ}\mid r_{1:t})=\frac{p(r_t\mid \mathrm{occ})\,P(\mathrm{occ}\mid r_{1:t-1})}{\sum_{s\in\{\mathrm{occ},\mathrm{emp}\}}p(r_t\mid s)\,P(s\mid r_{1:t-1})}$$
Elfes's ideal-sensor profile for a reading r:
$$P(\mathrm{occ}\mid r)=\begin{cases}0 & x<r\\ 1 & x\in\text{cell of } r\\ 1/2 & x>r\end{cases}$$

Symbols: m_{x,y} occupancy of cell (x, y); z_t measurement (with known pose) at time t; r range reading; l_t log-odds after t readings; p₀ prior occupancy probability; p(m | z) inverse sensor model; p(r | s) forward sensor likelihood for cell state s.

Note for the writer: Thrun's PDF prints the inverse as p = 1 − [e^l]^{−1} (eq. 4) and the initialisation with "p(1 − m)" (eq. 15); these are typographical slips — use the correct forms above (check: l = 0 must give p = 1/2).

## Worked example (`example.py`, output in `example.stdout.txt`)

Original synthetic log-odds grid mapper with known poses (numpy only; seeded `default_rng(16)`; ~0.2 s; identical output under numpy 1.26.4 and 2.x). Inverse model: p(occ | endpoint cell) = 0.7, p(occ | cell the beam passes through) = 0.3; increments ±0.8473; prior 0.5 so the prior term is zero; no update beyond the endpoint.

1. **One cell, readings hit, hit, miss, hit:** log-odds +0.8473, +1.6946, +0.8473, +1.6946 → p = 0.7000, 0.8448, 0.7000, 0.8448; the probability-form Bayes update gives identical values.
2. **2-D map:** 40 × 40 cells of 0.25 m (10 m × 10 m room with boundary walls, a 2 m × 2 m box and a short wall segment); 236 truly occupied, 1364 truly free cells. 8 known poses × 72 beams (5° apart), max range 8 m, range noise σ = 0.05 m. Thresholds: occupied p > 0.65, free p < 0.35, else unknown. Result: 179 occupied, 1310 free, 111 unknown. Truly occupied → occupied 150, free 5, unknown 81. Truly free → occupied 29, free 1305, unknown 30. Accuracy on classified cells 0.9772. All 36 interior cells of the box are unknown (no beam reaches them). Row 20 through the box shows 0.00 … 0.03, then 0.93 at the box face, then 0.50 inside.
3. **Independence assumption, stationary robot:** 1, 5, 20, 50 identical hits → log-odds 0.85, 4.24, 16.95, 42.36; p = 0.7000, 0.9857, 1.0000, 1.0000; 1 − p = 3.0e−01, 1.4e−02, 4.4e−08, 4.0e−19. Repeated readings with a shared (systematic) error are counted as independent evidence → absurd confidence.
4. **Dynamic object** (cell occupied for 10 scans, then empty): without clamping p = 1.000 at k = 10, 0.986 at k = 15, 0.500 at k = 20 (looks "unknown" although now empty), 0.000 at k = 30. With log-odds clamped to ±2.0 (our design choice, not from the sources read): 0.881 at k = 10, then 0.119 from k = 15 on — the map forgets stale evidence quickly at the price of never becoming very confident.

## Exercises (with worked answers)

1. **Understanding.** Why is a cell with p = 0.5 not "half occupied", and why should a planner treat unknown cells differently from free ones?
   *Answer:* With a 0.5 prior, p = 0.5 usually means no net evidence: the cell was never observed (Elfes's ideal-sensor profile assigns 1/2 to cells beyond the reading, E p. 138) or the evidence cancelled. Elfes's decision rule labels P(occ) = P(emp) as UNKNOWN and suggests an unknown band (E pp. 140–141). In the example, the box interior stays at 0.50 because no beam ever reaches it, and the dynamic cell also returns to exactly 0.500 at k = 20. A planner that treats 0.5 as free could drive into unseen obstacles; one that treats it as occupied may find no path — the choice is a risk decision, not a measurement.

2. **Hand calculation.** Inverse model p(occ | hit) = 0.7, p(occ | pass-through) = 0.4, prior p₀ = 0.3. A cell receives: pass-through, hit, hit. Compute the log-odds and final probability.
   *Answer:* Prior log-odds l₀ = log(0.3/0.7) = −0.8473. Each reading adds log[p(m|z)/(1 − p(m|z))] − l₀. Pass-through: log(0.4/0.6) = −0.4055, plus 0.8473 → +0.4418. Hit: log(0.7/0.3) = 0.8473, plus 0.8473 → +1.6946 each. Total l₃ = −0.8473 + 0.4418 + 1.6946 + 1.6946 = 2.9837. p = 1 − 1/(1 + e^{2.9837}) = 1 − 1/(1 + 19.76) = 0.9518. Note that because the prior is below 0.5, subtracting l₀ makes even a "pass-through" with p(m|z) = 0.4 count as weak evidence *for* occupancy (0.4 > 0.3): the inverse model must be calibrated relative to the prior (T eq. 14).

3. **Boundary / counterexample.** A robot parked in front of a glass wall takes 50 scans; every beam passes through the glass and hits the far wall. The map shows the glass cells free with p ≈ 0. Name two assumptions that are violated and what the example shows about the confidence.
   *Answer:* (i) The per-cell conditional independence assumption (T eq. 7) and the implied independence of successive readings: 50 scans from the same pose share the same systematic error (transparent surface), yet each adds the same log-odds; the example's stationary-robot case shows 50 identical updates drive 1 − p to 4.0e−19. (ii) The sensor model itself is wrong for glass (the inverse model assumes a beam passing through a cell means the cell is free). Many readings of one wrong model do not average out. Also relevant: the static-world assumption (T eq. 6) fails for moving objects (example part 4).

4. **Transfer / method choice.** Choose a representation: (a) a warehouse robot with a 2-D lidar that must plan collision-free paths on a flat floor; (b) a camera-only robot that needs to recognise a few distinctive places to re-localise; (c) a drone flying between trees and under branches.
   *Answer:* (a) A 2-D occupancy grid: dense free/occupied/unknown information suited to range sensors and grid planners such as A* (G p. 2; E §4.1; C §V). (b) A landmark (feature-based) map: sparse distinctive features with descriptors, the other predominant 2-D paradigm (C §V); a grid stores no appearance. (c) A 3-D volumetric representation (voxel grid or octree, occupancy grids being probabilistic spatial-partitioning maps, C p. 10); a 2.5-D elevation map fails because of hanging obstacles (C p. 10). Pose estimation for all of them belongs to `localization` / `slam`.

## Chinese terminology

| English | Chinese | note |
|---|---|---|
| occupancy grid map | 占据栅格地图 | catalogue |
| occupancy grid / cell | 占据栅格 / 栅格单元（格子） | |
| occupied / free (empty) / unknown | 占据 / 空闲 / 未知 | |
| tessellation | 镶嵌划分（剖分） | |
| random field / Markov random field | 随机场 / 马尔可夫随机场 | |
| log-odds | 对数几率 | existing (llm-calibration) |
| inverse sensor model / forward sensor model | 逆传感器模型 / 正向传感器模型 | new |
| static world assumption | 静态世界假设 | |
| conditional independence | 条件独立 | |
| prior / posterior | 先验 / 后验 | |
| maximum-entropy (non-informative) prior | 最大熵（无信息）先验 | |
| range sensor / sonar / laser range finder / stereo | 测距传感器 / 声呐 / 激光测距仪 / 立体视觉 | |
| beam / endpoint | 波束（射线） / 终点 | |
| independent opinion pool | 独立意见池 | new, gloss English |
| expectation maximization | 期望最大化（EM） | |
| clamping | 截断（钳位） | example only |
| voxel / octree / elevation map | 体素 / 八叉树 / 高程图（2.5维） | |
| landmark (feature-based) map | 路标（特征）地图 | |
| path planning / obstacle avoidance | 路径规划 / 避障 | |
| registration | 配准 | |

## Pitfalls for the writer

- **Poses are known** in standard occupancy grid mapping (T p. 4); mapping with unknown poses is `slam`.
- **Log-odds is not in Elfes 1990** — Elfes uses the probability-form sequential Bayes update (eq. 10); the log-odds form is from Thrun (eqs. 3, 14). Attribute.
- **Thrun's typos** (eq. 4, eq. 15): do not copy them; use p = 1 − 1/(1 + e^l).
- **Prior 0.2–0.5** is Thrun's "commonly set" statement, not a rule; Elfes uses 1/2.
- **Clamping** is our example's design choice; the sources read do not discuss it. Present it as an engineering option shown by the toy, not as a cited standard.
- **Elfes 1989 IEEE *Computer*** article was not read; cite the UAI 1990 paper. Do not attribute the 1989 article's content.
- **"Most successful representation"** is Thrun's 2003 opinion; attribute and date it.
- **Example numbers** come from one synthetic room and one seed (accuracy 0.9772 etc.) — not a sensor benchmark.
- Elfes's "Sensor View / Robot View / Global Map" hierarchy can be mentioned, but do not invent details of the Dolphin system beyond what is listed.
