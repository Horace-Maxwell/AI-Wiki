# evolutionary-computation — fact sheet (batch 020)

Research by a Claude subagent on 2026-12-05. Prose is to be written by Gemini (Neon) from this file only; an independent Claude agent checks it afterwards. Every fact below carries a locator into a source that was actually fetched and read. Page numbers are the journal's printed page numbers unless marked "PDF p.".

## Scope

**This article answers:** what evolutionary computation (EC) is: a family of search and optimisation methods that keep a *population* of candidate solutions, create new candidates by *variation* (mutation, recombination) and keep better ones by *selection*; the general loop (Bäck, Hammel & Schwefel's Algorithm 1); the three historical "canonical" dialects (genetic algorithms, evolution strategies, evolutionary programming) plus genetic programming as a GA branch, only as the 1997 survey states them; the design choices that distinguish variants (representation, variation, selection; (μ+λ) vs (μ,λ)); when EC is a reasonable tool (black-box, non-differentiable, multimodal, simulation-based, multi-objective — NSGA-II as the worked multi-objective case); and what the no-free-lunch (NFL) theorems of Wolpert & Macready (1997) do and do not say.

**Neighbouring topics (catalogue IDs):**
- Published, link these: `local-search` (neighbourhoods, budgets), `hill-climbing` (single-state improvement — the example's baseline), `simulated-annealing` (the other nature-inspired black-box method Wolpert & Macready name), `beam-search` (Poole & Mackworth present GAs as an extension of stochastic beam search — do not cite Poole here, it is a GA-article source), `gradient-descent` (contrast: uses derivatives), `hyperparameter-search`, `bayesian-optimization` (another black-box optimiser for expensive functions), `neural-architecture-search`, `population-based-training`, `constrained-optimization` (Bäck et al. list constraints as a practical difficulty), `game-theory` (Pareto optimality is defined there in another setting).
- Batch-020 siblings, write as inline code only (not yet published): `genetic-algorithms` (owns bit strings, selection schemes, crossover, the schema theorem, OneMax/trap — mention GA only at overview level here), `evolution-strategies` (owns self-adaptive step sizes, CMA-ES etc.; here only the one-paragraph description and (μ+λ)/(μ,λ) notation), `genetic-programming` (owns tree representations), `neuroevolution`, `swarm-intelligence`, `particle-swarm`, `ant-colony`. Optional mention (Bäck et al. §V link EC to fuzzy systems): `fuzzy-logic`.

## Kind and level

`concept`, level `intermediate`.

## Proposed titles and descriptions

- en title: "Evolutionary computation"
- zh title: "进化计算"
- en description: "Population-based search that varies candidate solutions and keeps the better ones: the general loop, its main dialects, when it is worth using, and what the no-free-lunch theorems imply."
- zh description: "以种群为单位、通过变异与重组产生新候选并按适应度选择的搜索方法：通用循环、主要流派、适用场合，以及无免费午餐定理的真正含义。"

## Sources (all read 2026-12-05)

| ID | What | URL (use for reference links) |
|---|---|---|
| `back-hammel-schwefel-ec-1997-scoped-020` | Bäck, Hammel, Schwefel, "Evolutionary computation: comments on the history and current state", IEEE TEC 1(1):3–17, April 1997 (DOI 10.1109/4235.585888) | https://sci2s.ugr.es/sites/default/files/files/Teaching/OtherPostGraduateCourses/Metaheuristicas/01%20-%20EC-History-IEEETEC-1-1-1997.pdf |
| `wolpert-macready-nfl-1997-scoped-020` | Wolpert & Macready, "No Free Lunch Theorems for Optimization", IEEE TEC 1(1):67–82, April 1997 (DOI 10.1109/4235.585893) | https://www.cs.ubc.ca/~hutter/earg/papers07/00585893.pdf |
| `deb-nsga2-2002-scoped-020` | Deb, Pratap, Agarwal, Meyarivan, "A fast and elitist multiobjective genetic algorithm: NSGA-II", IEEE TEC 6(2):182–197, April 2002 (DOI 10.1109/4235.996017) | https://www.cse.unr.edu/~sushil/class/gas/papers/nsga2.pdf |
| `whitley-ga-tutorial-1994-scoped-020` | Whitley, "A Genetic Algorithm Tutorial" — author manuscript (PDF title "draft.dvi") hosted on an Imperial College course page; journal version Statistics and Computing 4(2), June 1994 (DOI 10.1007/BF00175354, per Crossref). Shared with `genetic-algorithms`. | https://ibug.doc.ic.ac.uk/media/uploads/documents/courses/GeneticAlgorithm-tutorial.pdf |

Bibliographic fields (volume, issue, pages, month) were confirmed against Crossref metadata; the PDFs' own headers agree for the three IEEE papers.

## Key claims

### What EC is and where it came from

1. Bäck et al. say the origins of EC go back to the late 1950s, but the field stayed little known for almost three decades, partly for lack of powerful computers and partly because of methodological shortcomings of the early approaches. [back-hammel-schwefel-ec-1997-scoped-020 p. 3, §I]
2. They name the work of Holland, Rechenberg, Schwefel and Fogel as what slowly changed this picture during the 1970s. [back-hammel-schwefel-ec-1997-scoped-020 p. 3, §I]
3. Most implementations, they write, descend from three related but independently developed approaches: genetic algorithms, evolutionary programming and evolution strategies. [back-hammel-schwefel-ec-1997-scoped-020 p. 3, §I]
4. Per the survey: genetic algorithms were introduced by Holland as a general model of adaptive processes, though their largest use is optimisation; evolutionary programming was introduced by Fogel as an attempt to create artificial intelligence by evolving finite state machines that predict events; evolution strategies (Rechenberg, Schwefel) were designed for difficult discrete and continuous, mainly experimental, parameter optimisation. [back-hammel-schwefel-ec-1997-scoped-020 pp. 3–4, §I]
5. Researchers in the separate EC communities, the authors note, stayed largely isolated from each other until meetings in the early 1990s; international conferences on the techniques began in 1985. [back-hammel-schwefel-ec-1997-scoped-020 p. 4, §I]
6. Whitley's tutorial independently describes evolutionary programming as based on the 1966 book by L. Fogel, Owens and Walsh, whose "organisms" were finite state machines mutated to make offspring, and evolution strategies as based on Rechenberg (1973) and Schwefel (1975, 1981). [whitley-ga-tutorial-1994-scoped-020 §8, PDF p. 29]
7. Bäck et al. describe evolutionary algorithms as mimicking natural evolution, which they summarise (with "strong simplifications", their wording) as the interplay between creating new genetic information and evaluating and selecting it. [back-hammel-schwefel-ec-1997-scoped-020 pp. 4–5, §III]
8. Their general evolutionary algorithm (Algorithm 1): initialise a population P(0) and evaluate it; then repeat — create offspring P′(t) by variation (recombination and/or mutation), evaluate them, select the next population P(t+1) from P′(t) ∪ Q, where Q is a set that may be considered for selection (for example the parents P(t), or empty). [back-hammel-schwefel-ec-1997-scoped-020 p. 5, §III, Algorithm 1]
9. In that formulation, choosing the offspring number and Q appropriately covers steady-state schemes and generational schemes; a surplus of offspring over parents is, they note, the normal case in nature. [back-hammel-schwefel-ec-1997-scoped-020 p. 5, §III]

### What distinguishes the variants

10. Bäck et al. say the main differences between EC variants lie in the representation of individuals, the design of the variation operators (mutation and/or recombination), and the selection/reproduction mechanism. [back-hammel-schwefel-ec-1997-scoped-020 p. 5, §IV]
11. Representation: canonical GAs use fixed-length binary strings (often needing encoding/decoding functions for continuous problems), while evolution strategies and evolutionary programming represent continuous problems directly as real-valued vectors. [back-hammel-schwefel-ec-1997-scoped-020 p. 6, §IV-A]
12. The authors say the progressing integration of the approaches makes the labels "genetic algorithm", "evolution strategy" and "evolutionary programming" sometimes even misleading. [back-hammel-schwefel-ec-1997-scoped-020 p. 6, end of §IV-A]
13. Mutation: in GAs it was introduced as a "background operator" of small importance that flips bits with small probability; in evolution strategies it adds normally distributed noise with mean zero to each real variable, with the step size itself adapted (self-adaptation, introduced by Schwefel). [back-hammel-schwefel-ec-1997-scoped-020 pp. 6–7, §IV-B and §IV-C]
14. Recombination: canonical GAs emphasise recombination (one-point crossover, applied with some probability); the authors state that no generally useful recipe for choosing a recombination operator can be given and that its theoretical analysis is still largely open (as of 1997). [back-hammel-schwefel-ec-1997-scoped-020 p. 8, §IV-D]
15. Selection: GAs typically select probabilistically (fitness-proportional, rank-based, or tournament selection, where a larger tournament raises selective pressure); evolution strategies select deterministically. [back-hammel-schwefel-ec-1997-scoped-020 pp. 8–9, §IV-E]
16. In a (μ,λ)-ES, μ parents create λ offspring and the best μ offspring replace the parents, so the best individual can get worse from one generation to the next (not elitist), which may help leave a local optimum's region of attraction; a (μ+λ)-ES selects from parents and offspring together, so progress is monotonic. [back-hammel-schwefel-ec-1997-scoped-020 p. 9, §IV-E]
17. Whitley describes the same two schemes and notes that in (μ+λ) "parents survive until they are replaced by better solutions". [whitley-ga-tutorial-1994-scoped-020 §8, PDF p. 29]
18. Bäck et al. list genetic programming (evolutionary search over tree structures interpreted as programs, dominantly LISP S-expressions), classifier systems and order-based GAs as branches of genetic algorithms that grew into their own research directions. [back-hammel-schwefel-ec-1997-scoped-020 p. 10, §IV-F]
19. Because individuals can be evaluated independently, EAs port easily to parallel hardware; selection over the whole population becomes the bottleneck, which motivated migration (island) and diffusion (cellular) models with local selection. [back-hammel-schwefel-ec-1997-scoped-020 p. 9, end of §IV-E]

### When EC is used

20. Bäck et al. list features that make optimisation hard: multimodality (several local optima), constraints, high dimensionality, strong nonlinearities, non-differentiability, and noisy or time-varying objectives; real objectives may also be given only by a simulation, not in closed form. [back-hammel-schwefel-ec-1997-scoped-020 p. 4, §II]
21. They contrast this with the traditional approach of building a simplified formal model solvable by mathematical programming, whose computed solutions may then not solve the original problem; they argue (their opinion) that EAs should be treated as a general concept to tailor to the problem rather than as off-the-peg algorithms. [back-hammel-schwefel-ec-1997-scoped-020 p. 4, §II]
22. Whitley describes GAs as a "weak method" that makes relatively few assumptions about the problem, often used as a global search method that does not use gradient information, so non-differentiable functions and functions with multiple local optima are candidate applications; if a good specialised method exists for a problem, a GA may not be the best tool. [whitley-ga-tutorial-1994-scoped-020 §1.2, PDF pp. 3–4]
23. Bäck et al.'s 1997 summary of the field: application-oriented work dominates, while the theoretical foundations are "to some extent still weak"; they quote the phrase "We know that they work, but we do not know why." [back-hammel-schwefel-ec-1997-scoped-020 p. 10, §VI]

### Multi-objective EC: NSGA-II

24. Deb et al. note that multiple objectives give rise to a set of Pareto-optimal solutions rather than one optimum, and that classical methods usually convert the problem to a single objective and find one Pareto-optimal solution per run. [deb-nsga2-2002-scoped-020 p. 182, §I]
25. They state that the main reason for multi-objective EAs is their ability to find multiple Pareto-optimal solutions in one simulation run, because they work with a population. [deb-nsga2-2002-scoped-020 pp. 182–183, §I]
26. NSGA-II addresses three criticisms of the earlier NSGA: O(MN³) nondominated sorting (M objectives, population N), lack of elitism, and the need for a user-set sharing parameter. [deb-nsga2-2002-scoped-020 p. 182, abstract and §I]
27. Its mechanisms: a fast nondominated sort in O(MN²) time; a crowding distance (the average side length of the cuboid formed by a solution's nearest neighbours in objective space, with boundary solutions given infinite distance) that replaces the sharing parameter; and elitism by merging parents and offspring (size 2N), filling the next population front by front and breaking the last front by crowding distance. [deb-nsga2-2002-scoped-020 pp. 183–186, §III-A to §III-C; overall O(MN²) stated on p. 186]
28. In their simulations NSGA-II, "in most problems", found a better spread and convergence near the true Pareto-optimal front than PAES and SPEA; the authors say they chose a "reasonable" parameter set without tuning it. [deb-nsga2-2002-scoped-020 p. 182 abstract; p. 186 §IV opening]

### The no-free-lunch theorems

29. Setting: Wolpert & Macready restrict attention to a finite search space X and a finite set of cost values Y; a problem is a function f: X → Y, and the set of all problems has |Y|^|X| members. [wolpert-macready-nfl-1997-scoped-020 p. 68, §II]
30. Algorithms are compared only by the number of *distinct* function evaluations m; a sample d_m is the time-ordered list of m distinct visited points with their costs, and performance is any function of the cost values d_m^y (for example the lowest cost found); wall-clock time is outside the results. [wolpert-macready-nfl-1997-scoped-020 pp. 68–69, §II]
31. Their definition of an algorithm (a map from the points seen so far to a new, unvisited point) includes common black-box methods such as simulated annealing and evolutionary algorithms, but not branch and bound, which uses the cost structure of partial solutions. [wolpert-macready-nfl-1997-scoped-020 p. 69, §II]
32. Theorem 1: for any pair of algorithms a₁ and a₂, the sum over all f of P(d_m^y | f, m, a₁) equals the same sum for a₂; as a corollary, the average over all f of any performance measure is independent of the algorithm. [wolpert-macready-nfl-1997-scoped-020 p. 69, §III, Theorem 1; proof in Appendix A, not read]
33. The authors' reading: what an algorithm gains on one class of problems is offset by its performance on the remaining problems; in particular, if it beats random search on some class it must do worse than random search on the rest. [wolpert-macready-nfl-1997-scoped-020 pp. 69–70, §III and §III-A]
34. They conclude that comparisons of one algorithm with one parameter setting on a few sample problems are of limited use beyond those problems. [wolpert-macready-nfl-1997-scoped-020 p. 70, §III-A]
35. Uniform averaging is not the whole story: they show NFL also holds for some nonuniform priors (for example priors that factor over points, or sums over permutations of rank-ordered costs), and that the mere existence of structure in a problem class does not justify picking an algorithm — the structure must be known and reflected in the algorithm. [wolpert-macready-nfl-1997-scoped-020 pp. 70–71, §III-A]
36. They also state that NFL results extend to stochastic (non-revisiting) algorithms. [wolpert-macready-nfl-1997-scoped-020 p. 71, §III-B]
37. A time-dependent analogue (Theorem 2) holds for cost functions that change by bijections between iterations, averaged over all such dynamics; they show that with time dependence there can still be a priori distinctions between algorithms for some quantities. [wolpert-macready-nfl-1997-scoped-020 p. 70, §III, Theorem 2]
38. In their introduction they say the paper's Section IV explains how NFL is consistent with the accepted fact that many algorithms that ignore knowledge of the cost function work well in practice: average performance depends on how "aligned" the algorithm is with the distribution over problems. [wolpert-macready-nfl-1997-scoped-020 pp. 67–68, §I; §IV opening p. 71 read, rest of §IV not read]

## Equations

Use these display equations (identical in en and zh):

$$
\sum_{f} P\left(d_m^{y} \mid f, m, a_1\right) = \sum_{f} P\left(d_m^{y} \mid f, m, a_2\right)
$$

Symbols: f ranges over all |Y|^|X| functions from the finite search space X to the finite cost set Y; m is the number of distinct points evaluated; d_m^y is the ordered list of the m cost values seen; a₁, a₂ are any two (non-revisiting) search algorithms. Plain reading: summed over every possible problem, every algorithm sees each possible sequence of cost values equally often.

$$
f(\mathbf{x}) = 10n + \sum_{i=1}^{n}\left(x_i^{2} - 10\cos(2\pi x_i)\right), \quad x_i \in [-5.12, 5.12]
$$

This is the Rastrigin test function used in the example (n = 10, global minimum 0 at the origin). It is a standard multimodal benchmark; **no read source in this sheet defines it**, so present it as "the function the example uses", not as a cited fact.

Optional, notation only (from claim 16): write (μ+λ) and (μ,λ) in math: $(\mu+\lambda)$, $(\mu,\lambda)$.

## Worked example (example.py → example.stdout.txt)

Synthetic, original, numpy only, deterministic (seeds 1000–1019 for Part 1). Runs in about 1 s.

**Part 1 — same budget, three searchers, Rastrigin in 10 dimensions (minimise; best possible 0), 20 seeds:**
- Random search: 5000 uniform samples.
- Hill climber: one current point; propose a Gaussian step (σ = 0.3, clipped to the box), keep it only if strictly better; 5000 evaluations. (Strictly this is a (1+1) improvement-only scheme — say so; it differs from the EA by having no population and no recombination.)
- (10+40) EA: μ = 10 parents, λ = 40 offspring per generation, uniform (discrete) recombination of two random parents, the same Gaussian mutation σ = 0.3, survivors = best 10 of parents ∪ offspring. Uses 4970 evaluations (10 + 124 × 40), slightly fewer than 5000.

Printed numbers to quote:
- random search: mean best 76.42, sd 6.64, min 65.56, max 86.55
- hill climber: mean best 77.96, sd 24.29, min 37.65, max 128.08
- (10+40) EA: mean best 36.76, sd 6.05, min 24.66, max 47.28
- EA evaluations actually used: 4970
- seeds where EA beat hill climber: 20 of 20

Reading: on this function, with these settings, the EA's mean best is about half the others'. The hill climber's spread is very wide (37.65 to 128.08): its result depends on which basin it starts in. Random search is consistent but poor. **Disclose in the article:** σ = 0.3, μ = 10, λ = 40 and the budget were set once and not tuned; the step size suits the EA and the hill climber equally; a different σ, budget or function could change the ranking (this is exactly what NFL warns about).

**Part 2 — exact NFL count:** X = {0, 1, 2, 3}, Y = {0, 1, 2}, so 3⁴ = 81 cost functions. Two deterministic, non-revisiting algorithms each evaluate m = 2 distinct points; performance = the best (largest) value seen (maximisation here). "Fixed sweep" evaluates x = 0 then x = 1. "Adaptive" evaluates x = 3, then x = 2 if the first value is at least 1, otherwise x = 0.
- number of cost functions: 81
- both algorithms: best-after-2 histogram over all functions {0: 9, 1: 27, 2: 45} — identical, as Theorem 1 says.
- restricted to the 15 nondecreasing functions (f(0) ≤ f(1) ≤ f(2) ≤ f(3)): fixed sweep mean best 0.800, adaptive 1.600; on the other 66 functions: fixed sweep 1.591, adaptive 1.409.

Reading: averaged over all 81 functions the two are tied exactly; the adaptive algorithm wins on the "structured" class only because its design matches that structure, and it pays for that on the rest. Hand check: two distinct points under all functions behave like two independent uniform values on {0,1,2}; P(max = 0) = 1/9 → 9 functions, P(max ≤ 1) = 4/9 → 36, so 27 have max 1 and 45 have max 2.

## Exercises (≥4, with full answers)

1. **Understanding.** In Bäck et al.'s Algorithm 1, what changes between a (μ,λ) and a (μ+λ) evolution strategy, and what is the trade-off they describe?
   *Answer:* Only the set selection draws from. (μ,λ): survivors come from the λ offspring only (Q empty), so the best can get worse, which may help escape a local optimum's attraction region. (μ+λ): survivors come from parents ∪ offspring (Q = P(t)), so the best never gets worse (monotonic, elitist) but good old parents can dominate. [back-hammel-schwefel-ec-1997-scoped-020 p. 9]

2. **Hand calculation.** For X = {0,1,2,3} and Y = {0,1,2}: (a) how many cost functions exist? (b) Any non-revisiting algorithm evaluates 2 distinct points; over all functions, how many give a best value of 2?
   *Answer:* (a) |Y|^|X| = 3⁴ = 81. (b) The two seen values range over all 9 pairs equally often (each pair occurs 81/9 = 9 times); pairs with max 2 are 9 − 4 = 5 of the 9, so 5 × 9 = 45. This matches the printed histogram for both algorithms.

3. **Boundary / counterexample.** A colleague says: "NFL proves evolutionary algorithms are no better than random search, so the 36.76 vs 76.42 result in Part 1 must be a bug." What is wrong?
   *Answer:* NFL averages over all functions on a finite space (uniform prior, or certain other priors), counting distinct evaluations. Rastrigin is one specific, highly structured function (smooth, regularly spaced basins), and the EA's local Gaussian moves and selection exploit that structure. NFL then implies the same EA must do worse than random search on other functions — it says nothing against one result on one function. Also, the authors warn that results on a few problems do not generalise; Part 1 is one function, one setting.

4. **Transfer / method choice.** You must tune 6 continuous design parameters of a product whose quality comes from a 20-minute simulation, with two objectives (cost and strength) and no gradients. Would you use EC, and which kind?
   *Answer:* The problem matches the conditions where Bäck et al. say EAs are useful (simulation-defined, non-differentiable objective; no closed form) and has two objectives, where a population can return several Pareto-optimal trade-offs in one run (Deb et al.). An NSGA-II-style method is a reasonable candidate. Caveats: at 20 minutes per evaluation, a budget of a few thousand evaluations already takes days (Whitley gives the similar example of 10,000 one-hour evaluations taking over a year), so a sample-efficient method such as `bayesian-optimization` (published article) may be preferable for small budgets; NFL says no method is guaranteed better without knowledge of the problem.

5. **(Optional) Evidence judgement.** The hill climber's best run (37.65) is close to the EA's mean. Does that mean the hill climber is "as good"?
   *Answer:* No. Its mean is 77.96 and its sd 24.29 vs the EA's 6.05; one lucky start is not typical behaviour. Report mean, spread and range over seeds, as the example does.

## Chinese terminology

| English | Chinese |
|---|---|
| evolutionary computation | 进化计算 |
| evolutionary algorithm (EA) | 进化算法 |
| population | 种群 |
| individual | 个体 |
| candidate solution | 候选解 |
| fitness / fitness function | 适应度 / 适应度函数 |
| objective (cost) function | 目标函数（代价函数） |
| variation | 变异操作（统称变化算子；可写“变异与重组”） |
| mutation | 变异 |
| recombination / crossover | 重组 / 交叉 |
| selection | 选择 |
| selective pressure | 选择压力 |
| offspring / parents | 后代 / 父代 |
| generation | 代 |
| elitism / elitist | 精英保留 / 精英策略 |
| genetic algorithm | 遗传算法 |
| evolution strategy | 进化策略 |
| evolutionary programming | 进化规划 |
| genetic programming | 遗传编程 |
| finite state machine | 有限状态机 |
| self-adaptation (step size) | 自适应（步长） |
| steady-state / generational | 稳态 / 世代式 |
| island (migration) model | 岛屿（迁移）模型 |
| black-box optimisation | 黑箱优化 |
| multimodal | 多峰 |
| non-differentiable | 不可微 |
| local optimum | 局部最优 |
| multi-objective optimisation | 多目标优化 |
| Pareto-optimal / Pareto front | 帕累托最优 / 帕累托前沿 |
| nondominated sorting | 非支配排序 |
| crowding distance | 拥挤距离 |
| no-free-lunch theorem | 无免费午餐定理 |
| random search | 随机搜索 |
| hill climbing | 爬山法 |
| evaluation budget | 评估预算 |

## Outline of the six sections

1. **intuition** — Plain 2–3 sentence summary: keep many candidate answers, make new ones by small random changes and by mixing, keep the better ones, repeat. It needs only a way to score candidates, not a formula or gradient. Then the loop in words (claim 8), the nature analogy hedged as a simplification (claim 7), and one sentence of history (claims 1–3). Link `local-search`, `hill-climbing`, `gradient-descent`.
2. **theory** — Algorithm 1 with P(t), P′(t), Q; the three design axes (claim 10); the dialects table in prose (claims 4, 6, 11, 13–16, 18); (μ+λ) vs (μ,λ); labels are blurring (claim 12). Then the NFL setting and Theorem 1 with the display equation and plain reading (claims 29–36), and what NFL does not say (claim 38, Part 2 of example). Name `genetic-algorithms`, `evolution-strategies`, `genetic-programming` as inline code.
3. **implementation** — The example: Part 1 numbers and reading; disclose untuned settings and the 4970 evaluations; Part 2 exact count and the nondecreasing-function split. Note that the hill climber is a (1+1) improvement-only scheme.
4. **limitations** — Few guarantees and weak theory as of the 1997 survey (claims 14, 23); NFL (claims 33–35); many settings to tune; evaluation cost (Whitley's one-hour example); a specialised method may beat a general EA (claim 22); toy results are not benchmarks. Parallel-evaluation advantage and selection bottleneck (claim 19).
5. **exercises** — the four (or five) above.
6. **research** — Multi-objective EC and NSGA-II (claims 24–28); parallel/island models (claim 19); links to `bayesian-optimization`, `hyperparameter-search`, `neural-architecture-search`, `population-based-training`, `simulated-annealing`; siblings `neuroevolution`, `swarm-intelligence`, `particle-swarm`, `ant-colony` as inline code. Do not claim modern status or results not in the sources.

## Pitfalls for the writer

- Do not say NFL proves "all algorithms are equally good" in practice. It is an average over all functions on a finite space (with uniform or certain other priors), counting distinct evaluations, ignoring run time. It does not rank algorithms on any one problem.
- Do not say NFL applies to branch and bound; the paper explicitly excludes it (claim 31).
- History: only what claims 1–6 say. Do not add dates for Holland's book, Rechenberg's thesis, Koza, etc. beyond those given (Fogel, Owens & Walsh 1966; Rechenberg 1973; Schwefel 1975/1981 are in Whitley §8; Holland 1975 appears in the GA sheet).
- "Mimics natural evolution" is the authors' simplified analogy; do not present EC as a model of biology.
- The survey is from 1997; phrase its judgements ("theory still weak", "no general recipe for recombination") as the 1997 authors' view, not the current state.
- NSGA-II claims: "in most problems", against PAES and SPEA, with untuned parameters. Do not generalise.
- Rastrigin and the example settings come from no read source; label them as the example's choices. The example shows one function and one setting; do not call it a benchmark.
- The "hill climber" in the example is itself a (1+1) improvement-only scheme; do not imply hill climbing and EC are unrelated families.
- The EA used 4970, not 5000, evaluations; say "about the same budget" or give both numbers.
- Write (μ+λ) and (μ,λ) in math or as plain text consistently; no curly braces in prose.

## Checker corrections (2026-12-10)

- Claim 23: the §VI summary ("to some extent still weak" and the quoted phrase) is on printed p. 11, not p. 10. The passage on EAs optimising fuzzy-system rule bases and membership functions (end of §V) is also on p. 11.
- Claim 22 and exercise 4: the "10,000 one-hour evaluations take over a year" example is in Whitley §1.1 (PDF p. 3), not §1.2; §1.2 (pp. 3–4) holds the weak-method and specialised-method remarks.
- Exercise 1: the remark that good old parents can dominate in (μ+λ) is not in Bäck et al. p. 9 and was dropped from the article; the trade-off the source states is (μ,λ) accepting temporary deterioration (may help leave a local optimum's region of attraction) versus (μ+λ) guaranteeing monotonic progress.
- Claim 9: Bäck et al. give λ = 1 with Q = P(t) as the steady-state case (one offspring per step), not "a few individuals at a time".
