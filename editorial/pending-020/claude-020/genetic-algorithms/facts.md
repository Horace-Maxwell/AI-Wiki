# genetic-algorithms — fact sheet (batch 020)

Research by a Claude subagent on 2026-12-05. Prose is to be written by Gemini (Neon) from this file only; an independent Claude agent checks it afterwards. Every fact carries a locator into a source actually fetched and read.

## Scope

**This article answers:** what a Holland-style (canonical) genetic algorithm (GA) is: a population of fixed-length bit strings, an evaluation function, fitness-based selection (fitness-proportional/roulette, remainder stochastic sampling, rank, tournament), recombination by crossover (one-point, two-point, uniform), low-rate bit mutation, generation by generation; how schemata (hyperplanes) and the schema theorem explain GA behaviour, and the theorem's stated limits; why mutation, selection pressure and population size matter for premature convergence and diversity; and two standard bit-string test problems (OneMax and concatenated deceptive traps) showing when crossover helps and when it needs the right variable ordering (linkage).

**Neighbouring topics (catalogue IDs):**
- Published, link these: `local-search` and `hill-climbing` (single-state search; mutation-only GA behaves like a population of hill climbers — Whitley §9), `beam-search` (Poole & Mackworth present GAs as stochastic beam search plus crossover), `simulated-annealing` (Boltzmann-style selection uses a temperature), `neural-architecture-search`, `hyperparameter-search`, `population-based-training`.
- Batch-020 siblings, write as inline code only (not yet published): `evolutionary-computation` (owns the family overview, history of the three dialects, NFL, NSGA-II, (μ+λ)/(μ,λ) — do not repeat; one sentence and the inline mention), `genetic-programming` (tree-shaped programs; the trap/OneMax source is a GP paper but this article uses only its bit-string definitions), `evolution-strategies`, `neuroevolution`.

## Kind and level

`concept`, level `intermediate`.

## Proposed titles and descriptions

- en title: "Genetic algorithms"
- zh title: "遗传算法"
- en description: "Bit-string populations evolved by selection, crossover and mutation: how the canonical GA works, what the schema theorem does and does not explain, and why linkage, diversity and selection pressure decide success."
- zh description: "用选择、交叉和变异演化一群位串：经典遗传算法如何运作，模式定理能解释什么、不能解释什么，以及连锁、多样性和选择压力为何决定成败。"

## Sources (all read 2026-12-05)

| ID | What | URL (use for reference links) |
|---|---|---|
| `whitley-ga-tutorial-1994-scoped-020` | Whitley, "A Genetic Algorithm Tutorial" — author manuscript (PDF title "draft.dvi", 37 pages) hosted on an Imperial College course page; journal version Statistics and Computing 4(2), June 1994 (DOI 10.1007/BF00175354, per Crossref; journal text not compared). Page numbers below are the manuscript's printed page numbers (= PDF page numbers). Shared with `evolutionary-computation`. | https://ibug.doc.ic.ac.uk/media/uploads/documents/courses/GeneticAlgorithm-tutorial.pdf |
| `poole-population-methods-3e-scoped-020` | Poole & Mackworth, *Artificial Intelligence: Foundations of Computational Agents*, 3rd ed., §4.7 "Population-Based Methods" (HTML; page footer says generated 2025-06-28; book copyright 2023; CC BY-NC-ND 4.0) | https://www.cs.ubc.ca/~poole/aibook/3e/html/ArtInt3e.Ch4.S7.html |
| `back-hammel-schwefel-ec-1997-scoped-020` | Bäck, Hammel, Schwefel, "Evolutionary computation: comments on the history and current state", IEEE TEC 1(1):3–17, April 1997. Shared with `evolutionary-computation`. | https://sci2s.ugr.es/sites/default/files/files/Teaching/OtherPostGraduateCourses/Metaheuristicas/01%20-%20EC-History-IEEETEC-1-1-1997.pdf |
| `ondas-pelikan-sastry-gp-2005-scoped-020` | Ondas, Pelikan, Sastry, "Scalability of Genetic Programming and Probabilistic Incremental Program Evolution", arXiv:cs/0502029v1 (7 Feb 2005). Used only for its description of OneMax and concatenated deceptive traps for bit-string GAs (§3 opening and §3.2). | https://arxiv.org/abs/cs/0502029v1 |

## Key claims

### What a GA is

1. Whitley says the term has two meanings: strictly, the model introduced by John Holland (1975) and studied by his students (e.g. De Jong, 1975); broadly, any population-based model that uses selection and recombination to generate new sample points. Most GA theory applies to Holland's model and to what he calls the canonical GA. [whitley §1, p. 1]
2. Only two components of most GAs are problem dependent, per Whitley: the encoding and the evaluation function. [whitley §1.1, p. 2]
3. In the canonical GA each individual is a binary string of length L (a "genotype" or "chromosome"); the initial population is usually random; parameters are typically discretised (e.g. 10 bits per parameter gives 1024 values). [whitley §1.1 p. 2 and §2 p. 4]
4. Whitley distinguishes the evaluation function (performance of one string, independent of others) from the fitness function, which turns performance into reproductive opportunities and is always defined relative to the current population; in the canonical GA fitness is f_i / f̄ (string i's evaluation over the population average). [whitley §2, p. 4]
5. One generation is two stages: selection builds an intermediate population from the current one; then recombination and mutation build the next population. Goldberg (1989) calls this the Simple Genetic Algorithm, as quoted by Whitley. [whitley §2, p. 4 and Fig. 1, p. 5]
6. Poole & Mackworth call each total assignment an individual and the set of them a population, and describe GAs as like stochastic beam search except that each new individual combines a pair of parents via crossover. [poole §4.7, opening paragraphs and "Genetic algorithms further pursue the evolution analogy"]

### Selection

7. Fitness-proportional ("roulette wheel") selection: each individual gets a wheel slice proportional to fitness, and repeated spins fill the intermediate population by stochastic sampling with replacement. [whitley §2, p. 5]
8. Remainder stochastic sampling: a string with f_i/f̄ = 1.36 gets 1 copy plus a 0.36 chance of a second; one with 0.54 gets a 0.54 chance of one copy. Stochastic universal sampling picks all N members with one spin of N equally spaced pointers. [whitley §2, pp. 5–6]
9. Tournament selection (Whitley's binary version): pick two strings at random, place the better in the intermediate population, repeat until full; Goldberg & Deb (1991), as reported by Whitley, show this equals in expectation linear ranking with bias 2.0. [whitley §10.1, pp. 32–33]
10. Poole & Mackworth: tournament selection picks t individuals and keeps the fittest; t sets how greedy selection is. Bäck et al.: proportional selection needs positive fitness and maximisation (hence scaling functions), and increasing the tournament size raises selective pressure. [poole §4.7, after Fig. 4.11; back-hammel-schwefel-ec-1997-scoped-020 p. 8, §IV-E]
11. Whitley notes that as the population improves, fitness variance shrinks and fitness-proportional selection loses pressure; fitness scaling (e.g. subtracting the worst evaluation) or rank-based selection counteracts this. [whitley §4.1, p. 17]

### Variation

12. One-point crossover: choose one random cut point and swap the tails of two parents; crossover is applied to a randomly paired couple with probability p_c. [whitley §2, p. 6; poole §4.7 Fig. 4.11 Crossover procedure]
13. Mutation flips each bit with a low probability p_m, typically below 1 percent; if "mutation" means drawing a random new bit, it changes the bit only half the time — a scaling difference, per Whitley. [whitley §2, p. 6]
14. Bäck et al. report that mutation in GAs was introduced as a background operator of small importance, but that studies (as of 1997) found much larger, decreasing mutation rates often help reliability and speed. [back-hammel-schwefel-ec-1997-scoped-020 p. 6, §IV-B]
15. Uniform crossover takes each bit independently from either parent, so it has no linkage between bits and is unbiased with respect to defining length; its worst-case disruption probability for a schema of order o(H) is 1 − (1/2)^(o(H)−1), e.g. 0.75 for order 3. Whitley says it is generally more disruptive than one-point crossover. [whitley §4.2.1, p. 17]
16. Poole & Mackworth: the effectiveness of one-point crossover depends on the total ordering of variables, which is part of the GA's design; efficiency is "very sensitive" to the variables used and their ordering, and getting this to work "is an art". [poole §4.7, crossover paragraph and paragraph after Example 4.28]

### Schemata and the schema theorem

17. A schema is a string over {0, 1, *}, where * means "don't care"; each schema is a hyperplane of the L-dimensional hypercube of strings. Its order o(H) is the number of fixed bits; e.g. 1** is order 1. [whitley §2.1, p. 7]
18. Every string belongs to 2^L − 1 hyperplanes and there are 3^L − 1 hyperplane partitions overall (the all-* string is not counted). [whitley §2.1, p. 7]
19. Holland's implicit-parallelism argument, as Whitley explains it: evaluating a population samples many hyperplanes at once, and selection with recombination raises or lowers each schema's representation according to the relative fitness of its members. [whitley §2.1, pp. 7–9]
20. The defining length Δ(H) is the distance between the first and last fixed bits (e.g. ****1**0**10** has 12 − 5 = 7); with one-point crossover, Δ(H)/(L − 1) measures how likely the cut falls inside the schema. [whitley §3.1.2, p. 14]
21. Linkage: bits that tend to be inherited together; under one-point crossover linkage is usually equated with physical adjacency, measured by defining length. [whitley §3.1.2, p. 14]
22. Whitley states the schema theorem (Holland 1975) as a lower bound on how a single hyperplane's sampling rate changes from generation t to t + 1. The derivation conservatively assumes every cut inside the defining length destroys the schema and ignores gains created by crossover. [whitley §4, p. 15]
23. Whitley's version with fitness-based choice of both parents and bit-flip mutation is the display equation below. [whitley §4, p. 16]
24. Bäck et al. summarise the theorem's message as favouring short, low-order, above-average schemata ("building blocks") and note that schema theory relies on approximations; they also say it underpins the preference for binary alphabets. [back-hammel-schwefel-ec-1997-scoped-020 p. 6, §IV-A]
25. Limits, per Whitley §6: (a) it is an inequality that drops gains and undercounts losses, so multi-generation predictions are "in many cases useless or misleading"; (b) a hyperplane's observed fitness changes as the population concentrates in sub-partitions, so average-fitness estimates are relevant only for the first generation or two; (c) the bound holds for one generation only and cannot predict a hyperplane over many generations without tracking the others. [whitley §6, p. 22]
26. Exact models (Vose and Liepins) track the whole population as a vector over all 2^L strings; Whitley introduces them as a replacement for the inexact theorem. [whitley §7, pp. 22–28; read for orientation only, details not used]

### Premature convergence, diversity and population size

27. Whitley defines premature convergence: selection drives all bits at some position to one value before a satisfactory solution is found; this is particularly a problem with small populations, and without mutation the lost value cannot return. Mutation is a background operator that keeps diversity. [whitley §4.1, p. 16]
28. Whitley adds that several experimental researchers find search with mutation and no crossover fairly robust, and that little theory covers the interaction of hyperplane sampling and hill climbing. [whitley §4.1, p. 16]
29. Whitley on hill climbing vs hyperplane sampling: small populations (e.g. 20 strings give only 5 samples of each order-2 hyperplane) and very high selective pressure suggest hill climbing dominates. [whitley §9, pp. 31–32]
30. Island models split the population into subpopulations that occasionally exchange strings; too much migration removes local differences, too little may not stop each small subpopulation from converging prematurely. [whitley §10.2, p. 33]

### Test problems: OneMax and deceptive traps

31. Ondas, Pelikan & Sastry describe OneMax and concatenated traps as two common decomposable problems for fixed-length string GAs: in OneMax each bit's contribution is independent of context (the fitness is the number of ones); in concatenated traps, bits within each trap partition interact and cannot be processed well without considering the other bits of that partition. [ondas-pelikan-sastry-gp-2005-scoped-020 §3 opening] (Note for writer: the paper states "contribution of each bit is independent"; "number of ones" is the standard definition used in the example — attribute it to the example.)
32. Their trap: the string is split into fixed groups of k bits, and each group with u ones scores f_k(u) = 1 if u = k, otherwise (1 − δ)(1 − u/(k − 1)); their Fig. 4 shows k = 4, δ = 0.25. [ondas-pelikan-sastry-gp-2005-scoped-020 §3.2, Eq. 3 and Fig. 4]
33. Their explanation: looking at any subset of a trap's bits, it seems better to propagate 0s; deceptive functions punish localised hill climbing and require mixing whole building blocks; if those building blocks are not identified and respected by selectorecombinative GAs, the GAs "almost always converge" to the deceptive local optimum (paraphrase of their wording). [ondas-pelikan-sastry-gp-2005-scoped-020 §3.2]
34. Their abstract states standard GP and PIPE scale polynomially on the easy problem but exponentially on the trap, which they say agrees with lessons from binary-string GAs: standard recombination suffices without interactions, but some problems need linkage learning. [ondas-pelikan-sastry-gp-2005-scoped-020 abstract] (GP result — mention only as context, if at all.)
35. Whitley does not cover deception; he describes it as conflicting hyperplane competitions that can mislead or confound the GA, and points to Goldberg (1987) and Whitley (1991) for an introduction and to Grefenstette (1993) for a criticism. [whitley §11, p. 35] — So deception is contested in the literature; say so neutrally.

## Equations

Use identical displays in en and zh.

Schema theorem (Whitley's form with both parents chosen by fitness and bit-flip mutation):

$$
P(H,t+1) \ge P(H,t)\,\frac{f(H,t)}{\bar f}\left[1 - p_c\,\frac{\Delta(H)}{L-1}\left(1 - P(H,t)\,\frac{f(H,t)}{\bar f}\right)\right](1-p_m)^{o(H)}
$$

Symbols: P(H,t) share of the population in schema H at generation t; f(H,t) average evaluation of its members; f̄ population average; p_c crossover probability; Δ(H) defining length; L string length; p_m bit-flip probability; o(H) order. Plain reading: next generation's share of a schema is at least its current share, scaled up by how much fitter than average it is, and scaled down by the chance that crossover cuts it or mutation flips one of its fixed bits.

Trap function (one block of k bits with u ones):

$$
f_k(u) = \begin{cases} 1, & u = k \\ (1-\delta)\left(1 - \dfrac{u}{k-1}\right), & u < k \end{cases}
$$

Plain reading: all ones is best, but every step away from all zeros lowers the score until the very last bit, so a bit-by-bit climber is pulled towards all zeros.

## Worked example (example.py → example.stdout.txt)

Synthetic, original, numpy only, deterministic. Runs in about 2 s. Common GA: generational, binary tournament selection (with replacement), crossover always applied to each pair (p_c = 1), bit-flip mutation 1/L, no elitism, stop when an optimal string appears or after 100 generations. 20 seeds per row.

**Part 1 — OneMax, L = 40, population 100 (seeds 2000–2019):**
- one-point crossover: solved 20/20, mean generations when solved 26.3
- uniform crossover: solved 20/20, mean generations 18.9
- no crossover (mutation only): solved 4/20, mean generations 79.5 for those 4, mean best 38.35 of 40

Reading: on OneMax, where bits do not interact, recombination speeds the search greatly in this toy; uniform crossover is fastest here.

**Part 2 — concatenated traps, 10 blocks of k = 4, δ = 0.25 (optimum 10 = every block all ones; seeds 4000–4019); "score" = number of blocks all ones in the final best string:**
- pop 100: one-point 0/20 solved, mean score 7.05; uniform 0/20, 0.85; none 0/20, 5.10
- pop 400: one-point 14/20 solved (mean 63.3 generations when solved), mean score 9.55; uniform 0/20, 0.05; none 0/20, 6.55
- pop 400, one-point, **scattered** blocks (block j uses positions j, j+10, j+20, j+30, so each block spans 30 positions): 0/20, mean score 0.25

Reading: (a) with tight linkage (each block's 4 bits adjacent) and enough population, one-point crossover assembles the blocks; (b) uniform crossover breaks blocks apart and the population is pulled to the deceptive all-zeros strings (score near 0); (c) the same one-point GA fails once the same blocks are spread out — the variable ordering matters, as Poole & Mackworth and Whitley's defining-length argument say; (d) population size mattered: 100 was not enough for any variant in this setting.
**Must disclose in the article:** the population-400 rows and the scattered-block row were added after seeing that no variant solved the trap at population 100. The settings were not otherwise tuned.

**Part 3 — selection pressure without mutation, OneMax L = 60, population 40, one-point crossover, p_m = 0, at most 60 generations (seeds 3000–3019):** "share of loci fixed" = fraction of the 60 positions where every individual has the same bit.
- tournament size 2: solved 0/20, share fixed at generation 10 = 0.434, mean final best 52.30
- tournament size 4: solved 0/20, 0.859, 50.70
- tournament size 8: solved 0/20, 0.962, 47.60

Reading: stronger selection fixes positions faster, and with no mutation a position fixed at 0 can never become 1, so the final best is lower — premature convergence in the sense of claim 27. Mutation was switched off on purpose to make fixation permanent; it is a deliberately harsh setting, not a recommended one.

## Exercises (≥4, with full answers)

1. **Understanding.** Why does Whitley say mutation is needed even though the schema theorem treats it only as a source of disruption?
   *Answer:* Selection can drive every string to the same bit at a position before a good solution is found (premature convergence), especially in small populations; crossover only recombines existing bits, so only mutation can bring the lost value back. It also keeps diversity when the fitness landscape changes. Part 3 shows the failure when mutation is off.

2. **Hand calculation.** A schema H has P(H,t) = 0.2 and f(H,t)/f̄ = 1.5, defining length 2 in strings of length L = 11, order 3. With p_c = 0.7 and p_m = 0.01, compute Whitley's lower bound on P(H,t+1).
   *Answer:* 0.2 × 1.5 = 0.3. Disruption term: 0.7 × 2/10 × (1 − 0.2 × 1.5) = 0.14 × 0.7 = 0.098, so the bracket is 0.902. Mutation factor 0.99³ = 0.970299. Bound: 0.3 × 0.902 × 0.970299 ≈ 0.2626. The share is guaranteed (under the theorem's assumptions, for one generation) to rise from 0.2 to at least about 0.263.

3. **Hand calculation (trap).** With k = 4 and δ = 0.25, what does one block score for u = 0, 1, 2, 3, 4 ones? What do the all-zeros string and the optimum score with 10 blocks?
   *Answer:* f(0) = 0.75, f(1) = 0.5, f(2) = 0.25, f(3) = 0, f(4) = 1. All zeros scores 10 × 0.75 = 7.5; the optimum scores 10. A string with three ones in every block scores 0, though it is one bit per block from the optimum — which is why bit-wise improvement leads away from it.

4. **Boundary / counterexample.** "Uniform crossover is the fastest operator on OneMax in the example, so it should be the default." Use Part 2 to argue against this.
   *Answer:* On OneMax bits do not interact, so breaking up bit groups costs nothing. On traps, uniform crossover disrupts each 4-bit block (worst-case disruption 1 − (1/2)³ = 0.875 for an order-4 schema by Whitley's formula), and the example's runs end near the deceptive all-zeros strings (mean 0.05 blocks at population 400). The right operator depends on the problem's structure (and NFL-style reasoning in `evolutionary-computation` says no operator wins everywhere).

5. **Transfer / method choice.** You encode a scheduling problem in 200 bits but do not know which bits interact. The ordering is arbitrary. What does the example suggest about one-point crossover, and what could you do?
   *Answer:* One-point crossover only preserves groups of interacting bits that sit close together; the scattered-block run (0/20, mean 0.25 blocks) shows it can fail completely when related bits are spread out. Options: put bits believed to interact next to each other (Poole & Mackworth call ordering part of the design); use a larger population; rely more on mutation/hill climbing; or use methods that learn linkage, which Ondas et al. say some problems require. Test choices on several seeds and problem instances.

## Chinese terminology

| English | Chinese |
|---|---|
| genetic algorithm (canonical / simple) | 遗传算法（经典 / 简单遗传算法） |
| bit string / binary string | 位串 / 二进制串 |
| chromosome / genotype | 染色体 / 基因型 |
| allele | 等位基因 |
| encoding | 编码 |
| evaluation function | 评估函数 |
| fitness | 适应度 |
| population / individual | 种群 / 个体 |
| generation | 代 |
| intermediate population | 中间种群 |
| selection | 选择 |
| fitness-proportional (roulette-wheel) selection | 适应度比例（轮盘赌）选择 |
| remainder stochastic sampling | 余数随机抽样 |
| stochastic universal sampling | 随机通用抽样 |
| rank-based selection | 基于排名的选择 |
| tournament selection / tournament size | 锦标赛选择 / 锦标赛规模 |
| selective pressure | 选择压力 |
| fitness scaling | 适应度缩放 |
| crossover / one-point / two-point / uniform | 交叉 / 单点 / 两点 / 均匀交叉 |
| mutation (bit-flip) / mutation rate | （位翻转）变异 / 变异率 |
| schema (pl. schemata) | 模式 |
| hyperplane | 超平面 |
| order of a schema | 模式的阶 |
| defining length | 定义长度 |
| schema theorem | 模式定理 |
| building block | 积木块（构造块） |
| implicit parallelism | 隐式并行性 |
| linkage | 连锁 |
| premature convergence | 早熟收敛 |
| diversity | 多样性 |
| locus (pl. loci) | 位点 |
| island model / migration | 岛屿模型 / 迁移 |
| OneMax | OneMax（全一问题） |
| deceptive trap function | 欺骗性陷阱函数 |
| deception | 欺骗性 |
| linkage learning | 连锁学习 |
| hill climbing | 爬山法 |

## Outline of the six sections

1. **intuition** — Plain summary: a GA keeps a population of bit strings, lets fitter strings reproduce more often, mixes pairs by crossover and flips a few bits, and repeats. Short example: OneMax (count the ones). Two meanings of "GA" (claim 1). Name `evolutionary-computation` inline as the family overview. Link `beam-search` (claim 6), `hill-climbing`.
2. **theory** — Encoding and evaluation vs fitness (claims 2–5); selection schemes with the 1.36/0.54 example (claims 7–11); one-point, uniform crossover, mutation (claims 12–16); schemata, order, defining length, linkage (claims 17–21); the schema theorem display with plain reading (claims 22–24); its limits immediately after (claim 25).
3. **implementation** — The example's common settings; Part 1 OneMax; Part 2 traps with the trap display equation, tight vs scattered, population 100 vs 400 (with the disclosure); Part 3 selection pressure without mutation.
4. **limitations** — Schema theorem limits (claim 25); premature convergence and the role of mutation and population size (claims 27–30); sensitivity to encoding and ordering (claim 16); deception as a contested idea (claim 35); toy results only.
5. **exercises** — the five above.
6. **research** — Exact (Vose–Liepins) models (claim 26, one sentence); island models (claim 30); linkage learning (claims 33–34); hybrid GAs with local search (Whitley §8.3, optional, see below); siblings `genetic-programming`, `evolution-strategies`, `neuroevolution` as inline code; link `neural-architecture-search`, `hyperparameter-search`.

Optional extra fact for research section: Whitley reports that hybrids adding local hill climbing to offspring "typically do well" at optimisation despite theoretical objections that they disturb hyperplane sampling. [whitley §8.3, pp. 30–31]

## Pitfalls for the writer

- The schema theorem is a one-generation lower bound under conservative assumptions; never say it "proves GAs find the optimum" or predicts long-run behaviour.
- "Building block hypothesis" is not stated as a theorem in any read source; only use "building blocks" as Bäck et al. use the term (claim 24).
- The 2.0-bias equivalence of binary tournament and linear ranking is Goldberg & Deb's result as reported by Whitley; attribute it that way.
- OneMax "number of ones" and the example's GA settings are the example's choices; the trap formula and k = 4, δ = 0.25 come from Ondas et al. Eq. 3/Fig. 4.
- Ondas et al. is a genetic-programming paper; cite it only for the bit-string problem descriptions and the stated agreement with GA lessons; do not present its GP scaling results as GA results.
- Deception is debated (Grefenstette 1993 criticises it, per Whitley); present it neutrally.
- Disclose that the population-400 and scattered rows were added after the population-100 results; Part 3 turns mutation off on purpose.
- "Mean generations when solved" is averaged only over solved runs (e.g. 4 runs for mutation-only OneMax); do not compare it as if all runs counted.
- Mutation rates in the literature: Whitley says "typically" below 1 percent; Bäck et al. say larger, decreasing rates often help (1997). Present both as their statements.
- Whitley's manuscript is the PDF read, not the journal typeset version; page numbers refer to the manuscript.

## Checker corrections

Added by the independent Claude checker on 2026-12-10, after re-reading the four sources in full text.

- Claim 10 (and the Bäck et al. sourceChecks row): §IV-E Selection, with proportional selection needing positive fitness and scaling and tournament size tuning selective pressure, is on printed p. 9 of the IEEE TEC article (PDF page 7), not p. 8. §IV-A and §IV-B are on p. 6 as stated; §IV-D starts on p. 8.
- Claim 24: Bäck et al. describe the schemata increased by the canonical GA as "well-performing" (not "above-average"), short and low-order, called building blocks. They say the GA preference for binary alphabets is derived from schema theory (present tense, 1997), not a "historical" preference.
- Claim 26: Whitley presents the exact (executable) model as an exact version of the schema theorem, a special case of the Vose and Liepins model; "replacement" is the researcher's word.
- Worked-example reading (b): the example prints only the number of complete all-ones blocks, not how close the final strings are to all zeros. The article therefore says uniform crossover "completes almost no blocks" and cites Ondas et al. §3.2 for the convergence to the deceptive local optimum, rather than stating that the runs ended at all-zeros strings.
- Claim 29: Whitley's wording is hedged: small populations and very high selective pressure "suggest" hill climbing "may" dominate.
- Claim 16: Poole and Mackworth's "is an art" refers to getting the GA to work given its sensitivity to the variables and their ordering, not specifically to designing the ordering.
