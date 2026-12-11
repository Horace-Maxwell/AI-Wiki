# particle-swarm — fact sheet (batch 020)

Research by a Claude subagent on 2026-12-06. Prose is to be written by Gemini (Neon) from this file only; an independent Claude agent checks it afterwards. Every fact below carries a locator into a source that was fetched and read. Use only these facts and keep every hedge.

## Scope

**This article answers:** what particle swarm optimisation (PSO) is and how it works: the 1995 velocity update with personal best and global best; why speeds "explode" and the three historical fixes (velocity clamp Vmax, inertia weight, constriction coefficient); neighbourhood topologies (gbest vs the lbest ring, and what Poli et al. say about others); what theory exists and what stays open; and how to compare PSO variants fairly (equal evaluations, several seeds, best value and success rate).

**Not here (neighbours):**
- Batch-020 siblings, write as inline code only: `swarm-intelligence` (the overview: boids, stigmergy, swarm robotics; do not re-explain flocking), `ant-colony` (the discrete, pheromone-based sibling), `evolutionary-computation` (owns the EC overview and no-free-lunch), `genetic-algorithms`, `evolution-strategies` (owns CMA-ES and step-size adaptation; mention only as another continuous black-box optimiser).
- Published, link these: [Local search](/en/wiki/local-search/) (`/zh/wiki/local-search/`), [Hill climbing](/en/wiki/hill-climbing/), [Simulated annealing](/en/wiki/simulated-annealing/), [Gradient descent](/en/wiki/gradient-descent/) (PSO needs no gradient), [Hyperparameter search](/en/wiki/hyperparameter-search/) (a common use of black-box optimisers; do not claim specific PSO results there).

## Kind, level, titles

- kind `concept`, level `intermediate`.
- en title: "Particle swarm optimization"
- zh title: "粒子群优化"
- en description: "How a swarm of particles, each pulled toward its own best point and its neighbours' best, searches a continuous space; velocity explosion, inertia weights, constriction and topologies, tested on a toy benchmark."
- zh description: "一群粒子各自被拉向自己找到的最好位置和邻居找到的最好位置，以此搜索连续空间；介绍速度爆炸、惯性权重、收缩系数与邻域拓扑，并用玩具基准做比较。"

## Sources (read 2026-12-06)

| ID | Work | URL for reference links |
|---|---|---|
| `kennedy-eberhart-pso-1995-scoped-020` | Kennedy & Eberhart, "Particle Swarm Optimization", Proceedings of ICNN'95 (IEEE International Conference on Neural Networks), pp. 1942–1948, 1995 — copy on a Tufts course page. **Shared row with `swarm-intelligence`; byte-identical.** | https://www.cs.tufts.edu/comp/150GA/homeworks/hw3/_reading6%201995%20particle%20swarming.pdf |
| `poli-kennedy-blackwell-pso-2007-scoped-020` | Poli, Kennedy & Blackwell, "Particle swarm optimization: An overview", Swarm Intelligence 1:33–57, 2007 — publisher copy on a University of Granada course page | https://sci2s.ugr.es/sites/default/files/files/Teaching/GraduatesCourses/Metaheuristicas/Bibliography/A04%20-%20Particle-swarm-optimization-SI-Vol-1.pdf |

Page numbers are printed proceedings/journal pages.

**Not read (never cite; mention only "as Poli et al. report"):** Shi & Eberhart 1998 (inertia weight), Clerc & Kennedy 2002 IEEE TEC (constriction; only its abstract on particleswarm.info was seen, no full text found), Eberhart & Kennedy 1995 (lbest ring), Kennedy 1999, Kennedy & Mendes 2002, Mendes 2004, Bonyadi & Michalewicz 2017 (no open copy sought successfully), Reynolds 1987 (belongs to `swarm-intelligence`).

## Key claims

### Origin and the 1995 algorithm
1. Kennedy & Eberhart introduced PSO in 1995 as a method for optimising continuous nonlinear functions; they say it was discovered through simulating a simplified social model and has ties both to artificial life (bird flocking, fish schooling) and to evolutionary computation. [kennedy-eberhart-pso-1995-scoped-020 p. 1942, abstract and §1]
2. In their "cornfield" simulation each agent remembered the best position it had found (pbest), and every agent knew the best position found by any member of the group (gbest); velocities were pushed toward both. [kennedy-eberhart-pso-1995-scoped-020 p. 1944, §3.2]
3. Removing nearest-neighbour velocity matching made optimisation slightly faster, and the "flock" became a "swarm"; pbest and gbest were both necessary. They likened pbest to individual memory ("simple nostalgia") and gbest to a group norm. [kennedy-eberhart-pso-1995-scoped-020 p. 1945, §3.3]
4. They report that a relatively high pull toward pbest made isolated individuals wander, a relatively high pull toward gbest made the flock rush prematurely toward local minima, and about equal pulls searched best. [kennedy-eberhart-pso-1995-scoped-020 p. 1945, §3.3]
5. Their "current simplified version" adds, per dimension, 2·rand()·(pbest − present) and 2·rand()·(gbest − present) to the existing velocity; the factor 2 gives the random multiplier a mean of 1 so agents "overfly" the target about half the time. They left open whether 2 is optimal. [kennedy-eberhart-pso-1995-scoped-020 pp. 1945–1946, §3.6]
6. Variants they tried and rejected: steering toward the midpoint of pbest and gbest (converged on that point whether optimal or not), and dropping the existing velocity (momentum), which was "quite ineffective" at finding global optima. [kennedy-eberhart-pso-1995-scoped-020 p. 1946, §3.7]
7. Early results they report: a 2-3-1 XOR network (13 weights) trained to their error criterion in 30.7 iterations on average with 20 agents; the global optimum of Schaffer's f6 found in each run. They call the algorithm extremely simple and say it "seems to be effective" for a wide range of functions. [kennedy-eberhart-pso-1995-scoped-020 pp. 1945, 1947, §3.4, §5, §6]
8. They attribute much of the search behaviour to the momentum term: modifying existing velocities rather than replacing them causes overshooting, that is, exploration. [kennedy-eberhart-pso-1995-scoped-020 p. 1947, §6]
8a. They place PSO conceptually "somewhere between" genetic algorithms and evolutionary programming, and liken the pull toward pbest and gbest to crossover. [kennedy-eberhart-pso-1995-scoped-020 p. 1947, §6]

### The general form, parameters and velocity explosion (Poli et al. 2007)
9. Each particle holds three D-dimensional vectors: current position x_i, its previous best position p_i, and velocity v_i; new points come from adding v_i to x_i. [poli-kennedy-blackwell-pso-2007-scoped-020 p. 34, §2.1]
10. A particle alone has almost no power to solve a problem; each particle is influenced by the best point found in its topological neighbourhood, p_g. The original update is Eq. (1) below, with fresh uniform random vectors in [0, φ1] and [0, φ2] multiplied component-wise; in the original version each velocity component was kept in [−Vmax, +Vmax]. [poli-kennedy-blackwell-pso-2007-scoped-020 pp. 34–35, §2.1, Algorithm 1]
11. Population sizes of 20–50 are "quite common". [poli-kennedy-blackwell-pso-2007-scoped-020 p. 35, §2.2]
12. The values φ1 = φ2 = 2.0, almost ubiquitous in early research, make particle speeds increase without control, which is often harmful; the original remedy was the velocity bound Vmax. [poli-kennedy-blackwell-pso-2007-scoped-020 p. 36, §2.2]
13. Vmax has problems: its best value is problem-specific with no known rule of thumb, and with Vmax the particle's trajectory failed to converge — it chopped off oscillations instead of moving from exploration to fine search. [poli-kennedy-blackwell-pso-2007-scoped-020 p. 36, §2.2]
14. Shi and Eberhart (1998, as Poli et al. report) added an inertia weight ω multiplying the old velocity (Eq. 2). Poli et al. read 1 − ω as a friction coefficient and say researchers found the best performance by starting ω relatively high (e.g. 0.9) and reducing it to a much lower value (e.g. 0.4). [poli-kennedy-blackwell-pso-2007-scoped-020 p. 36, §2.3]
15. Without some restraint, velocities "rapidly increase to unacceptable levels within a few iterations". Clerc's analysis led to constriction coefficients (Eqs. 3–4, as Clerc and Kennedy 2002 present them according to Poli et al.), with φ = φ1 + φ2 > 4. [poli-kennedy-blackwell-pso-2007-scoped-020 p. 37, §2.4]
16. Commonly φ = 4.1 with φ1 = φ2, giving χ ≈ 0.7298, so the old velocity is multiplied by 0.7298 and each attraction term by a random number up to 0.7298 × 2.05 ≈ 1.49618. Constricted particles converge without Vmax; Eberhart and Shi (2000, as reported) recommended Vmax = Xmax (the dynamic range of each variable) as a prudent rule of thumb, which Poli et al. call the canonical PSO "of today" (2007). [poli-kennedy-blackwell-pso-2007-scoped-020 p. 37, §2.4]
17. Constriction is algebraically equivalent to inertia: Clerc's settings correspond to ω = 0.7298 and φ1 = φ2 = 1.49618. [poli-kennedy-blackwell-pso-2007-scoped-020 pp. 37–38, §2.4]

### Topologies
18. The first swarms used neighbourhoods based on proximity in the search space, which were computationally intensive and had undesirable convergence properties, so they were abandoned. [poli-kennedy-blackwell-pso-2007-scoped-020 p. 38, §3]
19. In the gbest topology the best particle of the whole population influences every particle; the lbest topology (introduced by Eberhart and Kennedy 1995, as reported) is a ring where each particle is connected to K = 2 neighbours in the population array. lbest converged more slowly than gbest but was less vulnerable to the attraction of local optima. [poli-kennedy-blackwell-pso-2007-scoped-020 pp. 38–39, §3.1]
20. Kennedy (1999, as reported) found that performance differences between topologies depended on the test function, with nothing conclusively showing one generally better; Kennedy and Mendes (2002, as reported) found a von Neumann grid topology (degree 4) relatively superior. [poli-kennedy-blackwell-pso-2007-scoped-020 p. 39, §3.1]
21. Mendes (2004, as reported) measured best function value (local search ability) and proportion of successful trials (global search ability) and found no evidence of correlation between the two measures. [poli-kennedy-blackwell-pso-2007-scoped-020 pp. 39–40, §3.1]
22. Poli et al. note "some evidence" that highly connected topologies work better on unimodal problems and sparser ones on multimodal problems, and that bigger populations may help in higher dimensions. [poli-kennedy-blackwell-pso-2007-scoped-020 p. 37, footnote 4]

### Theory, applications, open problems
23. As of 2007 no fully comprehensive mathematical model of PSO existed; tractable models assume one particle, often one dimension, no randomness and stagnation (no improvements), so their conclusions are approximate and need empirical checks. [poli-kennedy-blackwell-pso-2007-scoped-020 pp. 46–47, §5 and §5.1]
24. In Clerc and Kennedy's model (as Poli et al. summarise it) a particle under these assumptions is a discrete-time linear system that converges if its eigenvalues have magnitude below 1; this gave parameter relations that guarantee convergence, including the constricted PSO. van den Bergh's analysis suggested particles may converge to a point that is not an optimum, so PSO is not guaranteed to behave as an optimiser. [poli-kennedy-blackwell-pso-2007-scoped-020 p. 47, §5.1]
25. Velocity and direction have no natural extension to TSP tours, permutations or schedules; Poli et al. (2007) say it was too early to say whether PSO can be competitive there. [poli-kennedy-blackwell-pso-2007-scoped-020 p. 41, §4.1]
26. Their analysis of over 1,100 PSO publications in IEEE Xplore found about 700 application papers in 26 categories, led by image and video analysis, electricity networks and load dispatching, and control. [poli-kennedy-blackwell-pso-2007-scoped-020 pp. 50–51, §6]
27. Open problems they list include premature convergence and slow-down near optima, a disputed "origin-seeking bias", and how to set population size, run length, initialisation and topology; theory gives recipes only for χ, ω, φ1 and φ2. [poli-kennedy-blackwell-pso-2007-scoped-020 pp. 51–53, §7.1 and §7.5]

## Equations (identical in en and zh)

$$
\mathbf{v}_i \leftarrow \mathbf{v}_i + \mathbf{U}(0,\phi_1) \otimes (\mathbf{p}_i - \mathbf{x}_i) + \mathbf{U}(0,\phi_2) \otimes (\mathbf{p}_g - \mathbf{x}_i), \qquad \mathbf{x}_i \leftarrow \mathbf{x}_i + \mathbf{v}_i
$$

Symbols: x_i position, v_i velocity, p_i particle i's best position so far, p_g best position in i's neighbourhood, U(0, φ) a vector of fresh uniform random numbers in [0, φ], ⊗ component-wise product. Kennedy & Eberhart's 1995 version is this with φ1 = φ2 = 2 and the neighbourhood = whole swarm (claim 5). Plain reading: keep moving, and get pulled by random amounts toward your own best spot and your neighbours' best spot. [Poli Eq. 1, p. 35]

$$
\mathbf{v}_i \leftarrow \omega\,\mathbf{v}_i + \mathbf{U}(0,\phi_1) \otimes (\mathbf{p}_i - \mathbf{x}_i) + \mathbf{U}(0,\phi_2) \otimes (\mathbf{p}_g - \mathbf{x}_i)
$$

ω = inertia weight. Plain reading: the old velocity is shrunk a little each step, like friction, before the pulls are added. [Poli Eq. 2, p. 36]

$$
\mathbf{v}_i \leftarrow \chi\left(\mathbf{v}_i + \mathbf{U}(0,\phi_1) \otimes (\mathbf{p}_i - \mathbf{x}_i) + \mathbf{U}(0,\phi_2) \otimes (\mathbf{p}_g - \mathbf{x}_i)\right), \qquad \chi = \frac{2}{\phi - 2 + \sqrt{\phi^2 - 4\phi}}, \quad \phi = \phi_1 + \phi_2 > 4
$$

Plain reading: the whole new velocity is multiplied by a factor below 1 that is computed from the pull strengths, so the swarm settles instead of exploding. For φ = 4.1, χ ≈ 0.7298. [Poli Eqs. 3–4, p. 37]

## Worked example (example.py → example.stdout.txt)

Synthetic, original, numpy only, deterministic; about 2 s. **Disclose:** a synthetic benchmark (10-D sphere f = Σx², unimodal; 10-D Rastrigin f = 10D + Σ(x² − 10 cos 2πx), many local minima, both with minimum 0 at the origin), 20 particles, positions and velocities initialised uniformly in [−5.12, 5.12], no position bounds, 300 iterations = 6,020 function evaluations per run (equal for all variants), seeds 0–9, results are means over seeds. Variants as printed: original (φ1 = φ2 = 2, velocity clamp ±5.12, i.e. Vmax = Xmax), inertia (ω falls linearly 0.9 → 0.4, same clamp), constriction (φ = 4.1, χ = 0.7298, no clamp). Topologies: gbest, and a ring where each particle uses the best of itself and its two array neighbours. Success thresholds (sphere f < 1e-6; Rastrigin f < 10) are the example's own choice; f < 10 on 10-D Rastrigin is loose (the optimum is 0). **The example was drafted by an earlier, interrupted research run with no record of how seeds and thresholds were chosen; this run kept its settings, added the legend lines and regenerated the output. Say in the article that the settings may have been chosen after seeing results.**

Numbers to quote (all from example.stdout.txt):
- Header: χ = 0.7298, χ·2.05 = 1.4962; 6,020 evaluations per run, 10 seeds.
- Sphere (mean best / success out of 10): original gbest 8.08 (0/10), original ring 8.78 (0/10); inertia gbest 2.72e-07 (9/10), inertia ring 0.000554 (0/10); constriction gbest 4.28e-12 (10/10), constriction ring 4.49e-07 (9/10).
- Rastrigin (mean best / success): original gbest 67.6 (0/10), ring 70.8 (0/10); inertia gbest 11.3 (3/10), ring 12.1 (2/10); constriction gbest 8.82 (8/10), ring 11.4 (4/10).
- Longer constricted Rastrigin runs: gbest 8.819 (8/10) at 300 iterations, 8.557 (8/10) at 1,200 and 3,000; ring 11.378 (4/10) at 300, 8.436 (7/10) at 1,200, 8.258 (7/10) at 3,000.
- Original update without clamp (sphere, gbest): mean |v| 11.4 after 10 iterations, 1.24e+03 after 50, 8.38e+14 after 300.

Reading (hedged): the unclamped original explodes, as Poli et al. describe (claims 12, 15); clamping alone stops the explosion but leaves the swarm far from the optimum (8.08 on the sphere), matching the remark that Vmax prevents convergence (claim 13); inertia and constriction both damp the swarm, and constriction is best here. In this toy at equal budget, gbest beats the ring on both functions at 300 iterations, and on Rastrigin the ring catches up and edges ahead in mean best value with longer runs (8.258 vs 8.557 at 3,000 iterations) while its success count stays at 7/10 vs 8/10 — consistent with "slower but less attracted to local optima" (claim 19) only loosely, and an example of best value and success rate not telling the same story (claim 21). One small toy, 10 seeds: do not generalise.

## Exercises (with answers)

1. **Understanding.** In Eq. (1), what do the three terms of the velocity update do, and what happens if you delete the first one?
   *Answer:* v_i keeps the particle moving (momentum, causing overshoot/exploration); the p_i term pulls toward the particle's own best; the p_g term pulls toward the neighbourhood's best. Kennedy & Eberhart found the version without the old velocity "quite ineffective" at finding global optima (claims 6, 8).

2. **Hand calculation.** Compute χ for φ = 4.1, then the largest possible multiplier on each attraction term when φ1 = φ2.
   *Answer:* φ² − 4φ = 16.81 − 16.4 = 0.41; √0.41 ≈ 0.6403; denominator 4.1 − 2 + 0.6403 = 2.7403; χ = 2 / 2.7403 ≈ 0.7298. φ1 = φ2 = 2.05, so each term is multiplied by a random number up to 0.7298 × 2.05 ≈ 1.496 (the example prints 1.4962; Poli et al. give 1.49618). Equivalent inertia form: ω = 0.7298 (claims 16–17).

3. **Boundary / counterexample.** In the example the ring scores 0/10 on the sphere with inertia while gbest scores 9/10. Does this show the ring topology is worse?
   *Answer:* No. The sphere has one minimum, so fast information spread (gbest) helps; Poli et al. report only "some evidence" that dense topologies suit unimodal and sparse ones multimodal problems, and Kennedy (1999, as reported) found no topology generally better (claims 20, 22). The ring converges more slowly (claim 19): on Rastrigin with longer runs its mean best improves to 8.258 and passes gbest's 8.557, though its success count is 7/10 vs 8/10. The budget, threshold and function decide the verdict; best value and success rate can disagree (claim 21).

4. **Transfer / method choice.** You must tune five continuous hyperparameters with a budget of about 6,000 noisy evaluations, and separately find the shortest delivery route through 30 stops. Is PSO a sensible choice for each?
   *Answer:* For the continuous problem PSO is a reasonable black-box candidate: it needs no gradient (contrast [gradient descent](/en/wiki/gradient-descent/)), only function values; use a damped variant (constriction or inertia), report results over several seeds at equal budget, and compare with simpler baselines such as [hill climbing](/en/wiki/hill-climbing/) or [simulated annealing](/en/wiki/simulated-annealing/). Noise handling is not covered by the sources read here. For the route (a permutation), Poli et al. say velocity has no natural meaning for tours and it was too early (2007) to judge PSO there (claim 25); a constructive method for discrete problems such as ant colony optimisation (`ant-colony`) or local search with tour moves ([local search](/en/wiki/local-search/)) fits the problem's structure better.

5. **(Optional) Evidence judgment.** A paper reports only the best value found by its new PSO variant on one function. What is missing?
   *Answer:* Equal evaluation budgets against baselines, several seeds with spread, a success rate or other global-search measure (Mendes found best value and success rate uncorrelated, claim 21), and more than one function type (claims 20, 22). Theory gives guarantees only under strong simplifications (claims 23–24).

## Chinese terminology

| English | Chinese |
|---|---|
| particle swarm optimisation (PSO) | 粒子群优化 |
| particle | 粒子 |
| swarm | 粒子群 / 群体 |
| velocity / position | 速度 / 位置 |
| personal best (pbest) | 个体最优（pbest） |
| global best (gbest) | 全局最优（gbest） |
| neighbourhood best | 邻域最优 |
| acceleration coefficient | 加速系数 |
| velocity clamp (Vmax) | 速度上限（Vmax） |
| dynamic range (Xmax) | 取值范围（Xmax） |
| inertia weight | 惯性权重 |
| constriction coefficient | 收缩系数 |
| explosion (of velocities) | （速度）爆炸 |
| topology / social network | 拓扑 / 社会网络 |
| gbest topology / lbest (ring) topology | 全局最优拓扑 / 局部最优（环形）拓扑 |
| von Neumann topology | 冯·诺依曼拓扑 |
| fully informed particle swarm (FIPS) | 完全知情粒子群（FIPS） |
| unimodal / multimodal | 单峰 / 多峰 |
| local optimum / global optimum | 局部最优 / 全局最优解 |
| premature convergence | 早熟收敛 |
| stagnation | 停滞 |
| function evaluation | 函数评估 |
| success rate | 成功率 |
| sphere function / Rastrigin function | 球函数 / Rastrigin 函数 |
| eigenvalue | 特征值 |
| black-box optimisation | 黑箱优化 |
| metaheuristic | 元启发式 |

Note: "全局最优" is used both for gbest and global optimum in Chinese; write "全局最优粒子（gbest）" vs "全局最优解" to keep them apart.

## Outline of the six sections

1. **intuition** — Plain 2–3 sentence summary: PSO moves a set of candidate points ("particles") through a continuous space; each one remembers its best spot and hears about its neighbours' best, and is pulled toward both with random strength while keeping some momentum; it needs only function values. Then the 1995 story in brief (claims 1–3) — one sentence pointing to `swarm-intelligence` for flocking. Link [local search](/en/wiki/local-search/) and [gradient descent](/en/wiki/gradient-descent/) as contrasts.
2. **theory** — Eq. (1) with plain reading; the 1995 choices (claims 4–8); explosion and Vmax (12–13); inertia, Eq. (2) (14); constriction, Eqs. (3)–(4) and equivalence (15–17); topologies (18–22).
3. **implementation** — the example: setup and disclosures (including the unknown provenance of seeds/thresholds), the tables with the numbers above, the reading.
4. **limitations** — no comprehensive theory, simplified models only, possible convergence to non-optima (23–24); parameter and topology choices problem-dependent (20, 22, 27); not natural for permutations (25); toy evidence limits; Kennedy & Eberhart's early results were small informal tests (7).
5. **exercises** — the four (or five) above.
6. **research** — topology studies and the two-measure finding (20–21); application spread as of 2007 (26); open problems (27); relation to `evolution-strategies` and `genetic-algorithms` (claim 8a, as the 1995 authors' own view); [hyperparameter search](/en/wiki/hyperparameter-search/) as a use case (no specific results claimed). Name `ant-colony`, `evolutionary-computation` as inline code.

## Pitfalls for the writer

- Shi & Eberhart 1998 and Clerc & Kennedy 2002 were **not read**. Attribute the inertia weight and constriction details to Poli et al.'s account ("Poli, Kennedy and Blackwell describe…"). Do not add years, venues or numbers beyond those in claims 14–17.
- The 1995 paper has no Vmax, no inertia, no ring topology and no explicit position-update formula; do not say it does. Poli et al. say the original version used Vmax; keep that attributed to them.
- 0.9 → 0.4 are Poli et al.'s "e.g." values, not a universal rule.
- "Canonical PSO of today" means as of 2007.
- Topology claims are hedged in the source ("some evidence", "nothing conclusively"). Never write that ring is better on multimodal problems as a fact; the example does not show it either.
- Kennedy & Eberhart's results (XOR, Schaffer f6, Iris, EEG 92 vs 89 percent) are early, informal tests; if mentioned, say so. Do not claim PSO beats backpropagation or GAs.
- The example's Rastrigin "success" is f < 10, not reaching the optimum 0; say so whenever quoting success counts.
- Avoid "全局最优" ambiguity in zh (see terminology note).

## Checker corrections (independent check, 2026-12-10)

- Claim 4: the source hedges the last point ("approximately equal values ... seem to result in the most effective search", p. 1945, §3.3); the pulls are p-increment and g-increment in the cornfield simulations. Keep "seemed".
- Claim 8: more exactly, Kennedy & Eberhart say much of the swarm's success "seems to lie" in agents hurtling past their target, and that modifying rather than replacing existing velocities causes this overshooting, i.e. exploration (p. 1947, §6).
- Pitfall on early results: the 1995 paper itself says the paradigm was tested with "systematic benchmark tests" (p. 1947, §5); only the generalisation result (EEG, 92 vs 89 percent) is called an informal indication. Describe the results as brief early reports, not as uniformly informal, and do not claim PSO beats backpropagation or GAs.
- Claim 18: Poli et al. say only that Euclidean neighbourhoods were "soon abandoned" (p. 38, §3); they do not say they were replaced by fixed index-based networks in general (dynamic topologies follow in §3.2).
- Mendes's two measures: Poli et al. add that judging topology requires taking into account the interaction mode and the performance measure used (p. 40, §3.1). This is Mendes's lesson as Poli et al. report it, not a "recurring theme" of the review.
