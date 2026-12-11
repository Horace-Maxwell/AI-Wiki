# swarm-intelligence — fact sheet (batch 020)

Research by a Claude subagent on 2026-12-05. Prose is to be written by Gemini (Neon) from this file only; an independent Claude agent checks it afterwards. Every fact below carries a locator into a source that was actually fetched and read. Use only these facts; keep every hedge.

## Scope

**This article answers:** what swarm intelligence is — useful collective behaviour arising from many simple agents that follow local rules, with no central controller; the two classic mechanisms, direct local interaction (Reynolds's boids: collision avoidance, velocity matching, flock centering) and indirect interaction through the environment (stigmergy, pheromone trails); how the idea became optimisation methods (particle swarm optimisation and ant algorithms, in outline only); and swarm robotics as Brambilla et al. (2013) describe it, including its 2012/2013 limits.

**Not here (neighbours):**
- Batch-020 siblings, write as inline code only: `particle-swarm` (owns PSO in detail: velocity update variants, parameters, topologies) and `ant-colony` (owns Ant System/ACO in detail: transition rule, pheromone update, TSP results). This article is their overview: one paragraph each, then point to them. Also `evolutionary-computation`, `neuroevolution` (evolutionary robotics tunes neural controllers) — inline code.
- Published, link these: `multi-agent-systems` (general MAS), `cooperative-agents`, `emergent-communication` (learned signalling — a different mechanism from stigmergy), `multi-agent-rl` (Brambilla et al. list multi-robot RL as an automatic design method), `robotics-overview`, `local-search` and `simulated-annealing` (other black-box optimisers), `intelligent-agents`.

## Kind and level

`concept`, level `intermediate`.

## Proposed titles and descriptions

- en title: "Swarm intelligence"
- zh title: "群体智能"
- en description: "How useful group behaviour emerges from many simple agents following local rules: boids, stigmergy and pheromone trails, the optimisers they inspired, and swarm robotics."
- zh description: "许多只遵循局部规则的简单个体如何涌现出有用的群体行为：Boids 鸟群模型、共识主动性与信息素路径、由此产生的优化算法，以及群体机器人。"

## Sources (all read 2026-12-05)

| ID | Work | URL for reference links |
|---|---|---|
| `reynolds-boids-1987-scoped-020` | Reynolds, "Flocks, Herds, and Schools: A Distributed Behavioral Model", Computer Graphics 21(4):25–34 (SIGGRAPH '87), July 1987 — scan of the proceedings pages on a Princeton course archive | https://www.cs.princeton.edu/courses/archive/spr01/cs598b/papers/reynolds87.pdf |
| `kennedy-eberhart-pso-1995-scoped-020` | Kennedy & Eberhart, "Particle Swarm Optimization", Proceedings of ICNN'95 (IEEE International Conference on Neural Networks), pp. 1942–1948, 1995 — copy on a Tufts course page | https://www.cs.tufts.edu/comp/150GA/homeworks/hw3/_reading6%201995%20particle%20swarming.pdf |
| `dorigo-bonabeau-theraulaz-stigmergy-2000-scoped-020` | Dorigo, Bonabeau & Theraulaz, "Ant algorithms and stigmergy", Future Generation Computer Systems 16:851–871, 2000 — copy on a University of Bologna course page | https://lia.disi.unibo.it/Courses/AI/fundamentalsAI2008-09/papers/stigmergy.pdf |
| `brambilla-swarm-robotics-2013-scoped-020` | Brambilla, Ferrante, Birattari & Dorigo, "Swarm robotics: a review from the swarm engineering perspective", Swarm Intelligence 7(1):1–41, 2013 — author-deposited IRIDIA technical report TR/IRIDIA/2012-014 (last revision December 2012) on HAL | https://hal.science/hal-01405919v1/file/IridiaTr2012-014.pdf |

Page numbers: Reynolds and Kennedy & Eberhart = printed proceedings pages; Dorigo et al. = journal pages; Brambilla et al. = manuscript pages of the technical report (not the journal pagination).

Not read (do not cite; mention only as the read sources mention them): Bonabeau, Dorigo & Theraulaz 1999 book *Swarm Intelligence* (cited by Brambilla et al. only); Grassé's 1959 termite paper (only via Dorigo et al.); Rubenstein et al. 2014 Kilobots (no open copy sought successfully; do not mention); Millonas 1994 (only via Kennedy & Eberhart); Reynolds's later web pages (the terms "separation, alignment, cohesion" come from there and common usage — the 1987 paper says collision avoidance, velocity matching, flock centering).

## Key claims

### Boids: collective motion from local rules
1. Reynolds proposed simulating a flock instead of scripting each bird's path: each simulated bird ("boid") is an independent actor that steers by its local perception, simulated physics and a few programmed behaviours; the flock's motion results from the dense interaction of these simple behaviours. [reynolds-boids-1987-scoped-020 p. 25, abstract]
2. He notes the strong impression of centralised control in real flocks, while all evidence suggests flock motion is the aggregate result of individuals acting on local perception. [reynolds-boids-1987-scoped-020 p. 25, Introduction]
3. The three behaviours, in decreasing precedence: (1) collision avoidance — avoid collisions with nearby flockmates; (2) velocity matching — match velocity (heading and speed) with nearby flockmates; (3) flock centering — stay close to nearby flockmates. [reynolds-boids-1987-scoped-020 p. 28, "Simulated Flocks"]
4. Collision avoidance uses relative position and ignores velocity; velocity matching uses only velocity and acts as a predictive form of collision avoidance; flock centering steers toward the centroid of nearby flockmates, so it is strong at the edge of a flock and weak inside. [reynolds-boids-1987-scoped-020 pp. 28–29]
5. Because centering is local, a flock can split around an obstacle; Reynolds says central-force or follow-a-leader models do not allow splits. [reynolds-boids-1987-scoped-020 p. 29]
6. Combining the behaviours by weighted averaging worked "pretty well" in an early version but can cancel opposite urges in emergencies; he therefore used prioritised acceleration allocation, filling a fixed acceleration budget in priority order. [reynolds-boids-1987-scoped-020 p. 29, "Arbitrating Independent Behaviors"]
7. Perception is deliberately local: a neighbourhood with a radius and an exponent. An earlier version gave each boid global information (a central force model) and produced unrealistic behaviour; Reynolds reports that the aggregate motion we recognise as flocking depends on a limited, localised view. [reynolds-boids-1987-scoped-020 pp. 29–30, "Simulated Perception"]
8. Boids released near each other begin to flock: they stay together, keep separation, and the flock becomes "polarized" (aligned headings at similar speed); smaller flocks join, and larger flocks can split at obstacles. [reynolds-boids-1987-scoped-020 p. 30, "Impromptu Flocking"]
9. He says the success and validity of such simulations is difficult to measure objectively; they agree with some criteria and statistical properties reported for natural flocks, and viewers recognise them as flocks. [reynolds-boids-1987-scoped-020 pp. 25–26]
10. A naive implementation costs O(N²) per step because each boid reasons about every other; with 80 boids (6,400 comparisons) on a Symbolics 3600 Lisp Machine it took about 95 seconds per frame, and a 300-frame (10-second) test took about eight hours. He proposed spatial "bins" and incremental nearness testing to approach constant time per boid. [reynolds-boids-1987-scoped-020 pp. 28, 32–33, "Algorithmic Considerations" and "Computing Environment"]

### Stigmergy and pheromone trails
11. Dorigo, Bonabeau & Theraulaz describe stigmergy as a form of indirect communication used by social insects to coordinate, mediated by modifications of the environment; the term was introduced by Grassé from observations of two termite species. [dorigo-bonabeau-theraulaz-stigmergy-2000-scoped-020 pp. 851–852, §1]
12. Their termite example: workers drop pheromone-laden soil pellets at random until a deposit reaches a critical size; deposits then attract more deposits (positive feedback) while pheromone decays (negative feedback), and pillars emerge only if the density of builders is above a critical value. [dorigo-bonabeau-theraulaz-stigmergy-2000-scoped-020 p. 852, §1 and Fig. 1]
13. They list this example's features as signatures of self-organisation: positive feedback, negative feedback, amplification of fluctuations, multiple interactions through the environment, emergence of structure, multistability and bifurcation. [dorigo-bonabeau-theraulaz-stigmergy-2000-scoped-020 pp. 852–853, §1]
14. They define an ant algorithm informally as a multi-agent system inspired by real ant behaviour that exploits stigmergy, implemented through "stigmergic variables" that carry the information agents use to communicate indirectly. [dorigo-bonabeau-theraulaz-stigmergy-2000-scoped-020 pp. 853–854, §1]
15. Double-bridge experiments (Deneubourg et al., Linepithema humile ants): with two equal branches, random fluctuations plus trail reinforcement lead the colony to use mostly one branch; with branches of different length, ants on the short branch return first, so more pheromone accumulates there and the colony comes to prefer it without global knowledge. If the short branch is added 30 minutes after the long one, the colony can stay trapped on the long branch. [dorigo-bonabeau-theraulaz-stigmergy-2000-scoped-020 pp. 854–855, §2.1 and Fig. 4 caption]
16. In Ant System, they write, pheromone evaporation was necessary: early trails are uninformative, so the system must slowly forget them; too few ants cannot overcome evaporation, too many slow each iteration. [dorigo-bonabeau-theraulaz-stigmergy-2000-scoped-020 p. 855, §2.2]
17. Ant System was the first ant algorithm applied to a discrete optimisation problem (the travelling salesman problem); its results were not state of the art on the TSP but compared well with other general-purpose metaheuristics, and it led to the ACO metaheuristic. [dorigo-bonabeau-theraulaz-stigmergy-2000-scoped-020 p. 855, §2.2; p. 856 §2.3]
18. They report ant algorithms applied to combinatorial optimisation, routing in communication networks, multi-robot task allocation, data analysis and graph problems, and say some are among the best approaches for selected problems while others are only proofs of concept. [dorigo-bonabeau-theraulaz-stigmergy-2000-scoped-020 pp. 851, 854, §1]

### Particle swarm optimisation (outline only)
19. Kennedy & Eberhart say PSO was discovered while simulating a simplified social model, starting from bird-flocking simulations, and has ties both to artificial life and to evolutionary computation. [kennedy-eberhart-pso-1995-scoped-020 p. 1942, §1]
20. Each agent remembers the best position it has found (pbest) and knows the best position found by the group (gbest); velocities are pushed toward both. Removing nearest-neighbour velocity matching made optimisation slightly faster, so the flock became a "swarm". [kennedy-eberhart-pso-1995-scoped-020 pp. 1944–1945, §§3.2–3.3]
21. Their simplified 1995 velocity update adds, per dimension, 2·rand()·(pbest − present) and 2·rand()·(gbest − present) to the current velocity; a version without the existing velocity (momentum) was "quite ineffective" at finding global optima. [kennedy-eberhart-pso-1995-scoped-020 pp. 1945–1946, §§3.6–3.7]
22. Early results they report: a 2-3-1 XOR network (13 weights) trained to their error criterion in 30.7 iterations on average with 20 agents; the Schaffer f6 benchmark's global optimum found in each run. [kennedy-eberhart-pso-1995-scoped-020 pp. 1945, 1947, §3.4 and §5]
23. They adopt Millonas's five principles of swarm intelligence (proximity, quality, diverse response, stability, adaptability) and argue PSO satisfies them. [kennedy-eberhart-pso-1995-scoped-020 pp. 1946–1947, §4]

### Swarm robotics
24. Brambilla et al. list the main characteristics of a swarm robotics system: robots are autonomous, situated and able to modify their environment, have only local sensing and communication, lack centralised control and global knowledge, and cooperate on a task. [brambilla-swarm-robotics-2013-scoped-020 manuscript p. 2, §1]
25. They say swarm robotics aims for the robustness (coping with loss of individuals), scalability (performing well across group sizes) and flexibility (coping with different environments and tasks) seen in social animals, which they attribute to redundancy, absence of a leader, local sensing and simple behaviours. [brambilla-swarm-robotics-2013-scoped-020 manuscript p. 2, §1]
26. They state there are still no formal or precise ways to design individual behaviours that produce a desired collective behaviour; designer intuition remains the main ingredient. Design is either behaviour-based (iterative hand design) or automatic (evolutionary robotics, multi-robot reinforcement learning). [brambilla-swarm-robotics-2013-scoped-020 manuscript pp. 4–5, §2.1]
27. In evolutionary robotics for swarms, a population of individual behaviours (typically neural-network parameters) is evaluated by the collective performance of a swarm in which all robots run the same behaviour, then varied by crossover and mutation. [brambilla-swarm-robotics-2013-scoped-020 manuscript pp. 9–10, §2.1.2 "Automatic design methods"]
28. For coordinated motion (flocking) robots usually keep a constant distance and uniform alignment, following Reynolds; they describe Turgut et al. (2008) as one of the first true implementations of Reynolds's flocking on real robots. [brambilla-swarm-robotics-2013-scoped-020 manuscript pp. 26–27, §3.2.2]
29. As of their review (2012 revision), they state that swarm robotics systems had never been used for a real-world application and remained confined to academic research, tested on simplified testbeds such as foraging; they name hardware limitations as one possible reason. [brambilla-swarm-robotics-2013-scoped-020 manuscript pp. 34–35, §4 "Conclusions: limits and future directions"]
30. They define swarm engineering as the systematic application of scientific and technical knowledge to model, specify, design, realise, verify, validate, operate and maintain a swarm system, and say requirements analysis, maintenance and performance measurement had received almost no attention. [brambilla-swarm-robotics-2013-scoped-020 manuscript pp. 2–3, §1.1]

## Equations

Use these display equations (identical in en and zh):

$$
\phi(t) = \left\lVert \frac{1}{N} \sum_{i=1}^{N} \frac{\mathbf{v}_i(t)}{\lVert \mathbf{v}_i(t) \rVert} \right\rVert
$$

Symbols: N agents; v_i(t) = velocity of agent i at step t. φ = 1 when all agents head the same way; for random headings it is small. Plain reading: average the agents' direction arrows and measure how long the result is. **No read source in this sheet defines φ**; present it as "the alignment measure the example uses" (Reynolds only says flocks become "polarized").

$$
v_{id} \leftarrow v_{id} + 2 r_1 \left(p_{id} - x_{id}\right) + 2 r_2 \left(g_{d} - x_{id}\right)
$$

Symbols: x_id, v_id = position and velocity of particle i in dimension d; p_id = its personal best (pbest); g_d = the swarm's best (gbest); r1, r2 = fresh uniform random numbers in [0, 1]. Plain reading: each particle keeps its momentum and is pulled at random strength toward the best place it has seen and the best place anyone has seen. This is the 1995 simplified form (claim 21); later variants belong to `particle-swarm`.

$$
\tau_{ij}(t+1) = (1 - \rho)\,\tau_{ij}(t) + \Delta\tau_{ij}(t)
$$

Symbols: τ_ij = pheromone on edge (i, j); ρ = evaporation rate (0 < ρ ≤ 1); Δτ_ij = pheromone added by ants this step. Plain reading: old trails fade a little each step and newly used edges are reinforced. (This is Dorigo et al. 2000's Eq. 3, p. 855; note that the 1996 Ant System paper uses ρ for persistence instead — leave details to `ant-colony`.)

## Worked example (example.py → example.stdout.txt)

Synthetic, original 2-D boids, numpy only, deterministic (seeds 100–109); runs in about 1 s. 40 agents start in a 6 × 6 square with random headings, move at constant speed 0.1 per step, see only neighbours within radius R = 3 (separation acts within 1), turn at most 0.3 rad per step toward a steering vector, with small heading noise (sd 0.05). Steering = current heading + 1.5 × separation + 1.0 × alignment (mean neighbour heading) + 0.5 × cohesion (toward neighbour centroid). 300 steps; values are means over 10 seeds. Measures: order φ (equation above), spread = mean distance to the group centroid, min gap = smallest pairwise distance, groups = clusters linked by distances below R.

Printed numbers to quote (t = 0 is identical in every case: order 0.163, spread 2.23, min gap 0.122, groups 1.0):
- **all three rules:** t=50 order 0.475; t=100 order 0.813; t=300 order 0.912, spread 6.02, min gap 0.805, groups 1.2.
- **no alignment:** t=300 order 0.145, spread 2.60, min gap 0.332, groups 1.0 (stays a loose, unaligned cluster).
- **no cohesion:** t=300 order 0.701, spread 17.12, min gap 1.054, groups 2.8 (aligned but drifting apart into several groups).
- **no separation:** t=300 order 0.998, spread 0.35, min gap 0.007, groups 1.0 (perfectly aligned but collapsed into a tight clump with near-collisions).

Reading: alignment produces the polarisation (order 0.145 without it vs 0.912 with all rules); cohesion keeps the group together (2.8 groups and spread 17.12 without it); separation keeps spacing (min gap 0.007 without it vs 0.805). Each rule is local; no agent knows the group's state. **Disclose in the article:** weights, radii and noise were set by the author of the example before running and not tuned; the rules are combined by a weighted sum (Reynolds used prioritised allocation, claim 6); this is a 2-D toy with constant speed, not Reynolds's 3-D model; the order measure and the metrics are the example's choices, not from a source. The "groups" measure was added after the first run, to explain why the spread grew; nothing else was changed after seeing results. The "all three rules" spread grows to 6.02 because the group stretches out and occasionally splits (1.2 groups on average).

## Exercises (≥4, with full answers)

1. **Understanding.** Name Reynolds's three flocking behaviours and say which information each uses.
   *Answer:* Collision avoidance (relative positions of nearby flockmates, ignoring velocity); velocity matching (their velocities only — a predictive form of collision avoidance); flock centering (their positions, steering toward their local centroid). All use only nearby flockmates (claims 3–4, 7).

2. **Hand calculation.** Four agents have headings 0°, 0°, 90° and 180°. Compute φ.
   *Answer:* Unit vectors (1,0), (1,0), (0,1), (−1,0). Sum = (1, 1); divide by 4 → (0.25, 0.25); length = 0.25·√2 ≈ 0.354. Compare with the example: random starts give about 0.163 for 40 agents; the full flock reaches 0.912.

3. **Boundary / counterexample.** In the example, removing separation gives the highest order (0.998). Is that the "best flock"?
   *Answer:* No. Order measures only alignment. Without separation the min gap is 0.007 and spread 0.35 — the agents collapse into a clump that would mean collisions for real birds or robots. A single metric can reward a degenerate behaviour; report several (alignment, spacing, cohesion, number of groups). Reynolds himself notes validity is hard to measure objectively (claim 9).

4. **Transfer / method choice.** A warehouse wants 200 cheap robots to spread out and cover a floor, robust to some robots failing. Is a swarm approach justified by the literature here, and what caution applies?
   *Answer:* The goals match what swarm robotics aims for — robustness to losing individuals, scalability, local sensing, no central controller (claims 24–25). But Brambilla et al. report (as of their 2012 review) no real-world deployments, no formal method to derive individual rules from a desired collective behaviour, and little work on requirements, verification and maintenance (claims 26, 29–30). So the review supports trying it only with iterative design and testing (behaviour-based, or automatic design via evolutionary robotics or multi-robot RL, claim 26), not as an off-the-shelf solution; whether a centralised alternative would be better is not something these sources assess.

5. **(Optional) Mechanism choice.** Why do ant algorithms need evaporation, and what does the double-bridge "trap" show?
   *Answer:* Early pheromone reflects mostly random choices, so it must fade to let better solutions take over; without negative feedback, positive feedback locks in early choices (claims 12, 16). The trap — a colony staying on a long branch when the short one appears later (claim 15) — shows how reinforcement without enough forgetting causes premature convergence.

## Chinese terminology

| English | Chinese |
|---|---|
| swarm intelligence | 群体智能 |
| collective behaviour | 集体行为 |
| self-organisation | 自组织 |
| emergence / emergent | 涌现 / 涌现的 |
| local rule / local perception | 局部规则 / 局部感知 |
| centralised control | 集中控制 |
| boid (bird-oid) | Boid（类鸟个体） |
| flock / herd / school | 鸟群 / 兽群 / 鱼群 |
| collision avoidance | 避免碰撞 |
| velocity matching | 速度匹配 |
| flock centering | 向群体中心靠拢 |
| separation / alignment / cohesion (later common names) | 分离 / 对齐 / 聚合 |
| polarisation (aligned headings) | 极化（朝向一致） |
| order parameter (alignment measure) | 序参量（朝向一致度） |
| prioritised acceleration allocation | 按优先级分配加速度 |
| stigmergy | 共识主动性（经由环境的间接通信） |
| pheromone / pheromone trail | 信息素 / 信息素路径 |
| evaporation | 挥发 |
| positive / negative feedback | 正反馈 / 负反馈 |
| autocatalytic | 自催化 |
| double-bridge experiment | 双桥实验 |
| stigmergic variable | 共识主动变量 |
| ant algorithm / ant colony optimisation (ACO) | 蚂蚁算法 / 蚁群优化 |
| Ant System | 蚂蚁系统 |
| travelling salesman problem (TSP) | 旅行商问题 |
| metaheuristic | 元启发式 |
| particle swarm optimisation (PSO) | 粒子群优化 |
| personal best / global best | 个体最优（pbest） / 全局最优（gbest） |
| swarm robotics | 群体机器人 |
| swarm engineering | 群体工程 |
| robustness / scalability / flexibility | 鲁棒性 / 可扩展性 / 灵活性 |
| behaviour-based design / automatic design | 基于行为的设计 / 自动设计 |
| evolutionary robotics | 进化机器人学 |
| foraging | 觅食 |
| coordinated motion | 协同运动 |

## Outline of the six sections

1. **intuition** — Plain 2–3 sentence summary: many simple agents, each reacting only to neighbours or to marks left in the environment, can produce organised group behaviour with no leader; people copy this to animate flocks, solve optimisation problems and coordinate robots. Then boids in words (claims 1–3) and the termite/ant pheromone picture (claims 11–12). Link `multi-agent-systems`, `cooperative-agents`.
2. **theory** — Two mechanisms: direct local interaction (boids details, claims 3–8) and stigmergy (claims 11–15), with self-organisation signatures (13) and the pheromone update equation + plain reading. The optimisers in outline: PSO (19–21, equation + plain reading, point to `particle-swarm`) and ant algorithms (14, 16–17, point to `ant-colony`). Do not go into parameter settings.
3. **implementation** — The example: φ equation + plain reading; the four cases with numbers; disclosures (untuned, weighted sum not Reynolds's prioritised allocation, 2-D constant-speed toy, metrics are the example's choice). Mention O(N²) neighbour computation as in Reynolds (claim 10).
4. **limitations** — Validity hard to measure (9); O(N²) cost (10); evaporation/forgetting needed and premature lock-in (15–16); Ant System not state of the art on TSP (17); no formal design method and no real-world swarm robotics deployments as of the 2012/2013 review (26, 29–30); single metrics can mislead (exercise 3). Toy ≠ evidence about real animals.
5. **exercises** — the four (or five) above.
6. **research** — Swarm robotics and swarm engineering (24–30); evolutionary robotics for swarms (27) — name `neuroevolution`; automatic design via multi-robot RL — link `multi-agent-rl`; real-robot flocking (28); applications of ant algorithms (18). Link `emergent-communication` as a contrast (learned direct signals vs stigmergy), `robotics-overview`. Name `particle-swarm`, `ant-colony`, `evolutionary-computation` as inline code.

## Pitfalls for the writer

- Reynolds's 1987 names are collision avoidance, velocity matching, flock centering. If using "separation, alignment, cohesion", say these are the common later names; do not attribute them to the 1987 paper.
- Reynolds's simulations were for computer animation; he does not claim to have explained real flocks. Say "agree with some criteria" (claim 9), not "proved how birds flock".
- Stigmergy is defined via Dorigo et al. (2000), who attribute the term to Grassé. Do not give Grassé's year or quote beyond what is here (the Grassé paper was not read).
- Do not cite the Bonabeau–Dorigo–Theraulaz 1999 book or the Kilobot paper; neither was read.
- Swarm robotics "never used for a real-world application" is Brambilla et al.'s statement as of their 2012 revision / 2013 publication. Do not present it as current status, and do not claim anything about deployments after that.
- PSO and ACO: outline only, with the 1995 update form and the 2000 evaporation form. Do not add inertia weights, constriction factors, ACS/MMAS etc.; those belong to the siblings and were not read here.
- The 1996 Ant System paper uses ρ as trail persistence, the 2000 paper as evaporation rate; this sheet uses the 2000 convention only.
- Example numbers come from one 2-D toy with untuned weights; do not generalise. The order parameter φ is the example's metric, not from a read source.
- "Swarm intelligence" has no single definition in these sources; describe it through the read characterisations (Brambilla et al.'s list, Millonas's principles via Kennedy & Eberhart) and attribute them.

## Checker corrections (2026-12-10, independent Claude checker)

- Dorigo, Bonabeau & Theraulaz (2000) page locators: Eq. 3, the statement that Ant System could not perform well without evaporation, the number-of-ants trade-off and the "not state of the art on the TSP, but compared well" statement are on journal p. 856, not p. 855 (claims 16–17 and the Equations note). Only the opening of §2.2 (Ant System as the first ant algorithm applied to a discrete optimisation problem, the TSP) is on p. 855. The sentence that unifies its applications and extensions as the ACO metaheuristic runs from p. 856 to p. 857, and §2.3 opens on p. 857.
- Claim 16 wording: the paper says early trail values are "not very informative", not uninformative.
- Claim 15: the equal-branch and unequal-branch descriptions are both on p. 854; the 30-minute trap is in the Fig. 4 caption on p. 855 (an experiment modified from Goss et al.), where the short branch "is not selected" and the colony "remains trapped".
- Added from the checker's reading of §2.2 (p. 856): if ants use pheromone alone and ignore the distance heuristic (beta = 0), Ant System stagnates, with all ants building the same sub-optimal tour.
- Claim 2: Reynolds writes "all evidence indicates" (not "suggests"); claim 9: the simulations "seem to agree well with certain criteria and some statistical properties".
- Claim 10: Reynolds presents bins and incremental collision detection ("nearness testing") as two approaches "currently under investigation", not as finished results.
- Exercise 5 answer: the claim that the double-bridge trap shows "reinforcement without enough forgetting" is an interpretation, not a statement in the source; the article labels it as such.
- Exercise 4 answer: Brambilla et al.'s list of neglected topics (claim 30) is requirements analysis, maintenance and performance measurement; "verification" was not part of it.
- Brambilla et al. (re-read by the checker, manuscript pp. 2–5, 9–10, 26–27, 34–35): claim 25 is attributed per property in the source. Robustness is linked to redundancy and the absence of a leader. Scalability is linked to local sensing and communication. Flexibility is linked to redundancy, simple behaviours and mechanisms such as task allocation. The source also says that groups of social animals "appear to be" robust, scalable and flexible.
- Claim 30: the §1.1 definition reads "model and specify requirements, design, realize, verify, validate, operate and maintain a swarm intelligence system" (p. 2). The neglected topics (requirements analysis, maintenance, performance measurement) are on p. 3.
- Claim 27: in the evolutionary-robotics process, the highest-scoring individual behaviours are selected and then modified by genetic operators such as crossover and mutation (p. 9). In most works the group is homogeneous.
