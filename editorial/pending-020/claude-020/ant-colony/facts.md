# ant-colony — fact sheet (batch 020)

Research by a Claude subagent on 2026-12-06. Prose is to be written by Gemini (Neon) from this file only; an independent Claude agent checks it afterwards. Every fact below carries a locator into a source that was fetched and read. Use only these facts and keep every hedge.

## Scope

**This article answers:** what ant colony optimisation (ACO) is: artificial ants build solutions step by step on a graph, choosing moves with probabilities that combine pheromone (learned from earlier good solutions) and a greedy heuristic (e.g. 1/distance); pheromone is then evaporated and reinforced. It covers the Ant System (AS) of Dorigo, Maniezzo & Colorni (1996) on the travelling salesman problem (TSP), its parameters α, β, ρ and stagnation; the Ant Colony System (ACS) of Dorigo & Gambardella (1997); MAX–MIN Ant System and the ACO metaheuristic as Dorigo, Birattari & Stützle (2006) describe them; the double-bridge experiment only as the 2006 paper describes it; and what the papers claim and do not claim about performance and theory.

**Not here (neighbours):**
- Batch-020 siblings, write as inline code only: `swarm-intelligence` (the overview: stigmergy, termite building, boids, swarm robotics; do not re-explain stigmergy beyond one sentence), `particle-swarm` (continuous sibling), `evolutionary-computation` (EC overview, no-free-lunch), `genetic-algorithms`.
- Published, link these: [Local search](/en/wiki/local-search/) (2-opt-style improvement; ACO is usually combined with it), [Simulated annealing](/en/wiki/simulated-annealing/) and [Hill climbing](/en/wiki/hill-climbing/) (baselines the papers compare against or relate to), [Q-learning](/en/wiki/q-learning/) (ACS's Ant-Q local update was "loosely inspired" by it), [Supply-chain optimization](/en/wiki/supply-chain-ai/) (zh 供应链优化; routing problems in practice).

## Kind, level, titles

- kind `concept`, level `intermediate`.
- en title: "Ant colony optimization"
- zh title: "蚁群优化"
- en description: "How artificial ants build tours with pheromone and a distance heuristic, why pheromone must evaporate, and how Ant System and its successors behave on the travelling salesman problem, with a 20-city toy."
- zh description: "人工蚂蚁如何依据信息素与距离启发式构造巡回路线、信息素为什么必须挥发，以及蚂蚁系统及其后继算法在旅行商问题上的表现，附20城玩具实验。"

## Sources (read 2026-12-06)

| ID | Work | URL for reference links |
|---|---|---|
| `dorigo-maniezzo-colorni-ant-system-1996-scoped-020` | Dorigo, Maniezzo & Colorni, "Ant System: Optimization by a Colony of Cooperating Agents", IEEE Trans. SMC Part B 26(1):29–41, Feb 1996 — publisher scan on a University of Granada course page | https://sci2s.ugr.es/sites/default/files/files/Teaching/GraduatesCourses/Metaheuristicas/Bibliography/Ant_System_Dorigo_IEEE_SMC_1996.pdf |
| `dorigo-gambardella-acs-1997-scoped-020` | Dorigo & Gambardella, "Ant Colony System: A Cooperative Learning Approach to the Traveling Salesman Problem", IEEE Trans. Evolutionary Computation 1(1):53–66, Apr 1997 — publisher copy on a Central South University faculty page | https://faculty.csu.edu.cn/_resources/group1/M00/00/64/wKiylmHsBXyARBY7AAUIrZ-tJPM870.pdf |
| `dorigo-birattari-stutzle-aco-2006-scoped-020` | Dorigo, Birattari & Stützle, "Ant Colony Optimization: Artificial Ants as a Computational Intelligence Technique", IEEE Computational Intelligence Magazine 1(4):28–39, Nov 2006 — publisher copy on a Princeton course archive | https://www.cs.princeton.edu/courses/archive/fall24/cos597C/bib2/Ant_colony_optimization.pdf |

Page numbers are journal/magazine pages.

**Not read (never cite; mention only "as Dorigo et al. report"):** Deneubourg et al. and Goss et al. (double-bridge originals), Grassé, Stützle & Hoos (MMAS original), Gutjahr's convergence papers, Dorigo & Stützle 2004 book, Bonabeau–Dorigo–Theraulaz 1999 book, Dorigo–Bonabeau–Theraulaz 2000 "Ant algorithms and stigmergy" (that row belongs to `swarm-intelligence`; not reused here because this researcher did not read it).

## Notation warning (important)

The three papers use different symbols:
- 1996 AS paper: τ_ij(t+n) = ρ·τ_ij(t) + Δτ_ij, where **ρ is trail persistence** and 1 − ρ the evaporation (best ρ = 0.5).
- 1997 ACS paper writes the AS rule with the pheromone **exponent fixed at 1** and **α as the decay** parameter; ACS uses ρ for the local update.
- 2006 paper: τ_ij ← (1 − ρ)·τ_ij + Σ Δτ^k_ij, **ρ is the evaporation rate**; α, β are exponents; ACS local update uses φ.
The article should use the **2006 notation** throughout (Equations below) and say once that the 1996 paper calls 1 − ρ the evaporation. Since 0.5 = 1 − 0.5, "ρ = 0.5" is the same setting in both conventions. Do not copy the 1997 notation.

## Key claims

### Biological inspiration and the double bridge (via the 2006 paper only)
1. Dorigo, Birattari & Stützle describe stigmergy (Grassé's term) as indirect, non-symbolic communication through the environment whose information is local; many ant species deposit pheromone on the ground and tend to follow paths with more pheromone. [dorigo-birattari-stutzle-aco-2006-scoped-020 p. 29, §I]
2. In Deneubourg et al.'s double-bridge experiment (as reported), a nest of Argentine ants was linked to food by two bridges of equal length; after random fluctuations one bridge gained more pheromone and the colony converged to it; over repetitions each bridge was chosen in about 50% of cases. [dorigo-birattari-stutzle-aco-2006-scoped-020 p. 29, §I, Fig. 1(a), footnote 1]
3. In Goss et al.'s variant (as reported) one bridge was much longer; ants that happened to take the short bridge reached the nest first, so it received pheromone earlier and attracted more ants. Their model gives the probability of choosing bridge 1 as Eq. (1) below, with k ≈ 20 and h ≈ 2 fitted by Monte Carlo simulation. [dorigo-birattari-stutzle-aco-2006-scoped-020 p. 29, §I, Eq. 1, Fig. 1(b)]
4. The 1996 paper illustrates the same idea with an obstacle example: with 30 ants arriving per time unit and a path twice as long on one side, the trail after one step is 30 on the short side vs 15 on the long side, so on average 20 vs 10 new ants choose them. [dorigo-maniezzo-colorni-ant-system-1996-scoped-020 p. 30, §I, Figs. 1–2]
5. The AS authors stress they model ants as an optimisation tool, not as biology: their artificial ants have memory, are not completely blind, and live in discrete time. [dorigo-maniezzo-colorni-ant-system-1996-scoped-020 p. 30, §I]

### Ant System on the TSP (1996)
6. The TSP asks for a minimal-length closed tour visiting each town once; AS uses m ants, each building a tour; a tabu list stops an ant from revisiting towns until its tour is complete. [dorigo-maniezzo-colorni-ant-system-1996-scoped-020 p. 31, §II]
7. Each ant at town i chooses the next town j with the probability in Eq. (2) below: proportional to [τ_ij]^α·[η_ij]^β over unvisited towns, where η_ij = 1/d_ij is the "visibility". The authors describe it as a trade-off between a greedy constructive heuristic (close towns) and an autocatalytic process (heavily used edges). [dorigo-maniezzo-colorni-ant-system-1996-scoped-020 p. 31, §II, Eq. 4]
8. After all ants complete a tour, every ant k deposits Q/L_k on each edge of its tour (L_k = its tour length), and old trail is multiplied by the persistence ρ; ρ must be below 1 to avoid unlimited accumulation of trail, and trails start at a small positive constant. [dorigo-maniezzo-colorni-ant-system-1996-scoped-020 p. 31, §II, Eqs. 1–3]
9. Setting α = 0 removes the trail and gives a stochastic greedy algorithm with multiple starting points. [dorigo-maniezzo-colorni-ant-system-1996-scoped-020 p. 31, §III]
10. "Stagnation" is when all ants make the same tour, meaning the algorithm has stopped searching for alternatives. [dorigo-maniezzo-colorni-ant-system-1996-scoped-020 p. 31, §III]
11. The ant-cycle version (deposit Q/L_k after full tours, using global information) beat the ant-density and ant-quantity versions (deposit after each step). Best settings on the 30-city Oliver30 problem were α = 1, β = 5, ρ = 0.5 (persistence), average 424.250 and best 423.741 over ten trials; m was set equal to the number of cities. [dorigo-maniezzo-colorni-ant-system-1996-scoped-020 pp. 32–33, §IV, Table I]
12. They explain the best ρ = 0.5 by the need to "forget" part of past experience to exploit new global information. [dorigo-maniezzo-colorni-ant-system-1996-scoped-020 p. 33, §IV]
13. In their α–β study, high α led quickly to stagnation without very good solutions; too little weight on trail gave bad solutions without stagnation; a central region (e.g. α = 1 with β = 1, 2 or 5) found the best known Oliver30 tour. [dorigo-maniezzo-colorni-ant-system-1996-scoped-020 p. 34, §IV, Fig. 8]
14. With communicating ants the best number of ants was about the number of cities (m ≈ n) on grid problems; ants that communicate through trail searched more effectively than the same number without communication ("synergy"). [dorigo-maniezzo-colorni-ant-system-1996-scoped-020 pp. 35–36, §V-A; p. 40 §IX]
15. An "elitist" variant adds extra trail e·Q/L* to the best tour found so far; there was an optimal range for e, with too many elitist ants forcing search around early suboptimal tours. [dorigo-maniezzo-colorni-ant-system-1996-scoped-020 p. 36, §V-C, Fig. 14]
16. On Oliver30 with integer distances, ten runs of one hour each on an 80386 PC: AS best 420, average 420.4; tabu search 420, 420.6; simulated annealing 422, 459.8. AS beat the 2-opt heuristic and was comparable in efficacy to Lin–Kernighan, but needed much longer computation than special-purpose heuristics; the authors say their Oliver30 result is not competitive with special-purpose algorithms. [dorigo-maniezzo-colorni-ant-system-1996-scoped-020 pp. 34, 37, §IV footnote 4, §VI, Table IV]
17. Complexity of ant-cycle is O(NC·n³) for NC cycles when m ≈ n. [dorigo-maniezzo-colorni-ant-system-1996-scoped-020 p. 32, §III]

### Ant Colony System (1997)
18. Dorigo & Gambardella say AS found good or optimal solutions for small TSPs (up to 30 cities) but was too slow for larger ones; ACS changes three things: a state transition rule that balances exploration and exploitation, a global update applied only to the best tour, and a local pheromone update while ants build tours. [dorigo-gambardella-acs-1997-scoped-020 p. 55, §§II–III]
19. ACS's pseudo-random-proportional rule: with probability q0 the ant takes the best edge by τ·η^β (exploitation), otherwise it samples from the AS probabilities (biased exploration). [dorigo-gambardella-acs-1997-scoped-020 pp. 55–56, §III-A, Eq. 3]
20. Only the globally best ant deposits pheromone (Δτ = 1/L_gb on its edges); an iteration-best variant performed almost the same. [dorigo-gambardella-acs-1997-scoped-020 p. 56, §III-B, Eq. 4]
21. The local update lowers pheromone on each edge an ant uses, making it less attractive to later ants in the same iteration so they do not all search a narrow neighbourhood of the previous best tour; ants never converged to a common path. [dorigo-gambardella-acs-1997-scoped-020 pp. 56–57, §III-C and §IV-A]
22. One tested form of the local update ("Ant-Q") was loosely inspired by Q-learning; it and the simpler τ0 form performed similarly, and ACS uses the simpler one. [dorigo-gambardella-acs-1997-scoped-020 p. 56, §III-C]
23. Default ACS parameters: β = 2, q0 = 0.9, decay 0.1 for both updates, τ0 = (n·L_nn)^−1 with L_nn the nearest-neighbour tour length, m = 10 ants. [dorigo-gambardella-acs-1997-scoped-020 p. 56, §III-D]
24. Removing either the heuristic (β = 0) or the pheromone worsened performance on Oliver30. [dorigo-gambardella-acs-1997-scoped-020 p. 59, §IV-D, Fig. 9]
25. On five random 50-city problems ACS "almost always" gave the best average compared with simulated annealing, elastic net and self-organising map results from the literature; on three geometric instances (Eil50, Eil75, KroA100) it was best "in nearly every case" against a GA, evolutionary programming and SA, at roughly equal numbers of tours. [dorigo-gambardella-acs-1997-scoped-020 pp. 59–60, §V-A]
26. The authors add that ad-hoc TSP heuristics generally "greatly outperform" general-purpose algorithms such as evolutionary computation and simulated annealing on the TSP, which is why they add local search (ACS-3-opt). [dorigo-gambardella-acs-1997-scoped-020 p. 60, §VI]

### ACO as a metaheuristic (2006)
27. Dorigo et al. (2006) define a metaheuristic as a general-purpose algorithmic framework applicable to different problems with few modifications; ACO's loop is ConstructAntSolutions, an optional ApplyLocalSearch, and UpdatePheromones, and state-of-the-art ACO algorithms usually include local search. [dorigo-birattari-stutzle-aco-2006-scoped-020 pp. 30–31, §II-B, Algorithm 1]
28. The pheromone update usually decreases all values by evaporation and increases those of chosen good solutions. [dorigo-birattari-stutzle-aco-2006-scoped-020 p. 31, §II-B]
29. MAX–MIN Ant System (Stützle & Hoos, as reported) lets only the best ant update and bounds pheromone between τmin and τmax, which are typically tuned empirically. [dorigo-birattari-stutzle-aco-2006-scoped-020 p. 32, §II-C, Eqs. 6–8]
30. Their Table 1 lists Ant System (1991), Elitist AS (1992), Ant-Q (1995), ACS (1996), MMAS (1996), Rank-based AS (1997) and others — years are their stated first-proposal years, which precede the journal papers cited here. [dorigo-birattari-stutzle-aco-2006-scoped-020 p. 29, Table 1]
31. Theory (as they summarise it): convergence proofs exist (Gutjahr for GBAS; also for ACS and MMAS), but these results do not predict how quickly optimal solutions are found. [dorigo-birattari-stutzle-aco-2006-scoped-020 p. 33, §III]
32. They report ACO tested on probably more than one hundred NP-hard problems, with results "very close" to the best algorithms on many and state of the art on some (they name sequential ordering, open-shop scheduling, some vehicle routing variants, classification and protein–ligand docking), plus ant-based routing for telecommunication networks such as AntNet. [dorigo-birattari-stutzle-aco-2006-scoped-020 pp. 34–35, §IV]

## Equations (identical in en and zh)

$$
p_1 = \frac{(m_1 + k)^h}{(m_1 + k)^h + (m_2 + k)^h}
$$

m1, m2 = ants that have used bridges 1 and 2 so far; k, h fitted to data (k ≈ 20, h ≈ 2). Plain reading: the more ants have used a bridge, the likelier the next ant picks it — positive feedback. [2006 Eq. 1]

$$
p_{ij}^{k} = \frac{\tau_{ij}^{\alpha}\,\eta_{ij}^{\beta}}{\sum_{l \in \mathcal{N}_i^k} \tau_{il}^{\alpha}\,\eta_{il}^{\beta}} \quad \text{if } j \in \mathcal{N}_i^k, \qquad \eta_{ij} = \frac{1}{d_{ij}}
$$

N_i^k = towns ant k has not yet visited; probability 0 otherwise. Plain reading: an ant prefers nearby towns and well-trodden edges; α and β set how much each matters. [1996 Eq. 4; 2006 Eqs. 4–5; the 2006 paper writes the sum over feasible components]

$$
\tau_{ij} \leftarrow (1 - \rho)\,\tau_{ij} + \sum_{k=1}^{m} \Delta\tau_{ij}^{k}, \qquad \Delta\tau_{ij}^{k} = \begin{cases} Q / L_k & \text{if ant } k \text{ used edge } (i,j) \\ 0 & \text{otherwise} \end{cases}
$$

ρ = evaporation rate (2006 convention), L_k = length of ant k's tour, Q a constant. Plain reading: every edge loses a fraction ρ of its pheromone, then each ant adds more to the edges of its tour, more for shorter tours. [2006 Eqs. 2–3; the 1996 Eq. 1 is the same with ρ in place of 1 − ρ]

Optional (ACS, if the writer has room; 2006 notation): local update τ_ij ← (1 − φ)·τ_ij + φ·τ0 after each step, applied to the edge just used [2006 Eq. 9]. If included, display it identically in both languages.

## Worked example (example.py → example.stdout.txt)

Synthetic, original, numpy only, deterministic; about 3 s. **Disclose:** one random Euclidean TSP instance, 20 cities uniform in the unit square (seed 2020); exact optimum by Held–Karp dynamic programming; baselines: 2,000 random tours (seed 1) and nearest neighbour from each of the 20 starts. Ant System as in the 1996 paper (ant-cycle: all ants deposit Q/L_k after full tours; Q = 1; initial pheromone 0.001; m = n = 20 ants, each starting from a different city) written in the 2006 evaporation convention. Ten seeds (0–9) per setting, 100 cycles (2,000 tours). **Provenance to disclose:** an earlier, interrupted research run drafted this example with no record of how its settings were chosen (e.g. why the evaporation sweep uses β = 2); this run made the code faster without changing any printed number and added the "last mean" column after seeing the first output.

Numbers to quote:
- Optimum 3.8070. Random tours: mean 10.0453, best of 2,000 7.0183 (+84.4%). Nearest neighbour: mean over starts 4.3777 (+15.0%), best 4.0523 (+6.4%).
- AS (α 1, β 5, evaporation 0.5) best-so-far, mean over 10 seeds: after 1 cycle (20 tours) 4.1802 (+9.8%), 0/10 at optimum; after 5 cycles (100 tours) 3.8367 (+0.8%), 7/10; after 10 cycles (200 tours) 3.8070, 10/10; unchanged at 25, 50, 100 cycles.
- α/β table (evaporation 0.5; best after 100 cycles, gap, runs at optimum, first optimal cycle median/max, distinct tours in last cycle, mean tour length in last cycle):
  - α 1, β 5: 3.8070, +0.0%, 10/10, 4.0 / 10, 18.0, 4.3070
  - α 0 (no pheromone): 3.8565, +1.3%, 5/10, 16.0 / 79, 20.0, 4.9794
  - α 5: 3.9210, +3.0%, 3/10, 2.0 / 3, 5.4, 4.1908
  - β 0 (no distance): 6.7467, +77.2%, 0/10, –, 20.0, 9.7026
- Evaporation sweep (α 1, β 2): evaporation 0 → 3.8070, 10/10, first 14.5 / 26, distinct 19.1, last mean 4.5424; 0.02 → 10/10, 12.0 / 26, 19.0, 4.4916; 0.5 → 10/10, 11.0 / 17, 17.4, 4.3978; 0.9 → 10/10, 13.5 / 70, 17.6, 4.4008; 0.99 → 3.8145 (+0.2%), 9/10, 9.0 / 44, 17.0, 4.4038.

Reading (hedged): AS beats both baselines on this instance and reaches the exact optimum in every seed within 200 tours, because 20 cities is tiny (the 1996 paper used 30 cities and 5,000 cycles). α = 0 behaves like multi-start stochastic greedy (claim 9): every ant builds a different tour (20.0 distinct) and only 5/10 runs hit the optimum. α = 5 locks in early (median first hit at cycle 2, but only 3/10 runs; 5.4 distinct tours) — the stagnation pattern of claims 10 and 13. β = 0 ignores distance and stays near random-tour quality. **Evaporation barely changes the best tour on this small instance** (all settings 10/10 except 0.99 with 9/10); its visible effects are small: with no evaporation the last-cycle tours are longer on average (4.5424 vs 4.3978 at 0.5) and more varied. Do not present the toy as evidence about evaporation in general; the 1996 paper's need for ρ < 1 (claim 8) is about unlimited accumulation over long runs.

## Exercises (with answers)

1. **Understanding.** What two kinds of information does an ant combine when choosing the next city, and what happens if you switch off each one?
   *Answer:* Pheromone τ (learned from earlier tours) and visibility η = 1/d (greedy distance heuristic), weighted by α and β (claim 7). With α = 0 it becomes a multi-start stochastic greedy method (claim 9; example: 5/10 runs at optimum, 20 distinct tours). With β = 0 it ignores distance; in the example the best tour is 6.7467 (+77.2%), close to random-tour quality, and in ACS removing the heuristic also hurt (claim 24).

2. **Hand calculation.** An ant at city i may go to a, b or c with τ = 1, 2, 1 and distances 1, 2, 0.5. Use α = 1, β = 2. Then update one edge: τ = 1, evaporation ρ = 0.5, Q = 1, and two ants with tours of length 4 and 5 used it.
   *Answer:* η = 1, 0.5, 2; η² = 1, 0.25, 4; τ·η² = 1, 0.5, 4; sum 5.5. Probabilities: a 1/5.5 ≈ 0.182, b 0.5/5.5 ≈ 0.091, c 4/5.5 ≈ 0.727. Update: (1 − 0.5)·1 + 1/4 + 1/5 = 0.5 + 0.25 + 0.2 = 0.95. (In the 1996 notation the same update uses persistence ρ = 0.5.)

3. **Boundary / counterexample.** In the example, evaporation 0 still finds the optimum in 10/10 runs. Does that show evaporation is unnecessary?
   *Answer:* No. The instance is tiny (20 cities, 100 cycles) and β = 2 lets the distance heuristic do much of the work. The 1996 paper requires ρ < 1 (persistence) to avoid unlimited trail accumulation and explains its best setting by the need to forget early experience (claims 8, 12); the 2006 description of ACO always includes evaporation (claim 28). Even here the no-evaporation runs reach the optimum later (median cycle 14.5 vs 11.0) and their last-cycle tours are longer on average (4.5424 vs 4.3978). A null result on one easy instance is weak evidence.

4. **Transfer / method choice.** You need good delivery routes for 500 stops every night, and you have a working 2-opt local search. Should you use plain Ant System?
   *Answer:* Not plain AS. Dorigo & Gambardella say AS was practical only up to about 30 cities and too slow beyond (claim 18); ACS adds a greedier transition rule, best-tour-only updates and candidate lists (claims 18–20, 25); Dorigo et al. (2006) say the best ACO algorithms usually include local search (claim 27); and tailored TSP heuristics generally outperform general-purpose methods (claims 16, 26). A reasonable plan is ACS or MMAS combined with your local search ([local search](/en/wiki/local-search/)), compared at equal time against the local search with random or nearest-neighbour starts and against [simulated annealing](/en/wiki/simulated-annealing/). For continuous parameters instead of routes, `particle-swarm` is the sibling method.

5. **(Optional) Evidence judgment.** The 1996 paper reports AS average 420.4 vs simulated annealing 459.8 on Oliver30. What limits this comparison?
   *Answer:* One 30-city instance, ten runs, one hour on a 1990s PC, the authors' own SA implementation (cooling α = 0.99) — and the authors themselves say AS needs much longer than special-purpose heuristics and is not competitive with them (claim 16).

## Chinese terminology

| English | Chinese |
|---|---|
| ant colony optimisation (ACO) | 蚁群优化 |
| ant algorithm | 蚂蚁算法 |
| Ant System (AS) | 蚂蚁系统 |
| ant-cycle / ant-density / ant-quantity | 蚁周模型 / 蚁密模型 / 蚁量模型 |
| Ant Colony System (ACS) | 蚁群系统 |
| MAX–MIN Ant System (MMAS) | 最大–最小蚂蚁系统 |
| elitist strategy / elitist ants | 精英策略 / 精英蚂蚁 |
| pheromone / trail | 信息素 / 信息素路径 |
| evaporation / evaporation rate | 挥发 / 挥发率 |
| trail persistence | 信息素保留系数 |
| deposit | 沉积 |
| visibility / heuristic information | 能见度 / 启发式信息 |
| transition probability | 转移概率 |
| random-proportional rule / pseudo-random-proportional rule | 随机比例规则 / 伪随机比例规则 |
| tabu list | 禁忌表 |
| stagnation | 停滞 |
| positive feedback / autocatalytic | 正反馈 / 自催化 |
| stigmergy | 共识主动性（经由环境的间接通信） |
| double-bridge experiment | 双桥实验 |
| travelling salesman problem (TSP) | 旅行商问题 |
| asymmetric TSP | 非对称旅行商问题 |
| tour | 巡回路线 |
| nearest-neighbour heuristic | 最近邻启发式 |
| Held–Karp dynamic programming | Held–Karp 动态规划 |
| candidate list | 候选列表 |
| local search / 2-opt / 3-opt / Lin–Kernighan | 局部搜索 / 2-opt / 3-opt / Lin–Kernighan |
| metaheuristic | 元启发式 |
| construction graph | 构造图 |
| NP-hard | NP 难 |
| global-best / iteration-best | 全局最优 / 迭代最优 |
| convergence proof | 收敛性证明 |

(共识主动性, 信息素, 挥发, 双桥实验, 蚂蚁系统, 旅行商问题, 元启发式 match the `swarm-intelligence` sheet.)

## Outline of the six sections

1. **intuition** — Plain 2–3 sentence summary: ACO sends many simple "ants" to build complete solutions (e.g. TSP tours) step by step; each step favours short edges and edges that earlier good tours used; pheromone fades over time so old choices can be forgotten. Then the double bridge in two sentences (claims 2–3) and the 1996 obstacle example numbers (claim 4). One sentence on stigmergy pointing to `swarm-intelligence`.
2. **theory** — Eq. (1) double bridge + plain reading; AS: TSP, tabu list, Eq. (2) transition rule, Eq. (3) update, notation warning about ρ (claims 6–10); parameters and stagnation (11–13); synergy and elitism (14–15); ACS changes (18–23); MMAS and the metaheuristic loop (27–30).
3. **implementation** — example setup and disclosures, numbers above, the hedged reading (especially the evaporation null result).
4. **limitations** — AS slow and not competitive with special-purpose TSP heuristics (16, 18, 26); stagnation with too much pheromone weight (10, 13); parameters tuned empirically (11, 29); theory proves convergence but not speed (31); comparisons in the papers are on small instances and literature numbers (16, 25); toy limits.
5. **exercises** — the four (or five) above.
6. **research** — variants list (30); ACO + local search as the usual state of the art (27); applications as the 2006 authors list them (32) — present as their account, dated 2006; link [Q-learning](/en/wiki/q-learning/) (Ant-Q, claim 22), [supply chains](/en/wiki/supply-chain-ai/) for routing. Name `particle-swarm`, `genetic-algorithms`, `evolutionary-computation` as inline code.

## Pitfalls for the writer

- **ρ notation:** use the 2006 evaporation convention; mention once that the 1996 paper's ρ is persistence. Never write the 1997 notation (α as decay).
- The double-bridge facts come only from the 2006 paper's summary; Deneubourg et al. and Goss et al. were not read. Do not add dates, species details or numbers beyond claims 2–3.
- "Ant System 1991" is the 2006 table's first-proposal year; the journal paper read is 1996. Say "proposed in the early 1990s (journal paper 1996)".
- Performance claims are the authors' own on small instances (Oliver30, 50-city sets, up to KroA100; ACS with candidate lists up to about 1,500 cities). Do not say ACO is "state of the art for the TSP"; both 1996 and 1997 papers say tailored heuristics are better.
- Industrial uses (AntOptima, EuroBios etc.) are as the 2006 authors describe them; if mentioned at all, attribute and date them, and do not claim current use.
- Convergence proofs do not give speed (claim 31).
- The example's evaporation sweep shows almost no effect; do not spin it into a claim that evaporation matters or does not matter in general. Disclose that the "last mean" column was added after the first output and that the example's earlier settings have unknown provenance.
- Use "USD" if any money appears (none expected).

## Checker corrections (independent check, 2026-12-10)

- Exercise 3 answer above says the 2006 description of ACO "always" includes evaporation. The 2006 paper (p. 31, §II-B) says the pheromone update is "usually" achieved by evaporation plus reinforcement. The article now says "usually".
- Claim 31: besides saying that the convergence results do not predict speed, the 2006 paper (p. 33, §III) adds that Gutjahr had only recently presented an analytical framework for predicting the speed of convergence of specific ACO algorithms. The article mentions this.
- Claim 8 and the example reading: the 1996 paper (p. 32, §IV) states the persistence range 0 ≤ ρ < 1, so evaporation 0 in the example lies outside the range the 1996 paper allows. The 1996 paper does not say "over long runs"; the article now says only "to avoid unlimited accumulation of trail".
- Claim 16: footnote 4 of the 1996 paper (p. 34) says the Oliver30 result is not competitive with results of special-purpose algorithms; it is not a general statement that tailored heuristics are better. The general statement comes from the 1997 paper (p. 60, §VI) and, more weakly, the 1996 introduction ("for some applications" AS can be outperformed by more specialised algorithms, p. 29).
- Claim 25: the geometric-instance comparison in the 1997 paper (Table III) is on best results, not averages; only the random 50-city comparison (Table II) is on averages. The 1997 paper itself calls these "relatively simple problems" (p. 60, §VI).
- Claim 32: the "very close" / state-of-the-art statement is the authors' overall reading of the applications in their Table 2 (p. 35), stated separately from the count of "probably more than one hundred" problems (p. 34).
- Example: the "distinct" column normalises rotations but not direction, so a tour and its reverse count as two distinct tours. The article discloses this.
