# neuroevolution — fact sheet (batch 020)

Research by a Claude subagent on 2026-12-05. Prose is to be written by Gemini (Neon) from this file only; an independent Claude agent checks it afterwards. Every fact below carries a locator into a source that was actually fetched and read. Use only these facts; keep every hedge.

## Scope

**This article answers:** what neuroevolution (NE) is — using evolutionary algorithms to find the weights, the topology, or both, of neural networks, scored by how well the network performs a task; why it was used for reinforcement-learning-style control tasks (search over behaviours, not value functions); the competing-conventions problem; NEAT (Stanley & Miikkulainen 2002) — historical markings (innovation numbers), speciation with explicit fitness sharing, and growth from minimal structure (solutions "complexify" as they improve) — with its experiments reported exactly; deep neuroevolution (Such et al. 2017/2018) — a very simple GA evolving the 4M+ weights of a DQN-sized network on Atari, compared with DQN, A3C, ES and random search at stated compute; and novelty search (Lehman & Stanley 2011) briefly, as an answer to deceptive objectives.

**Not here (neighbours):**
- Published, link these: `neural-architecture-search` (NE is one way to search architectures; Such et al. name architecture search as a non-differentiable domain where GAs could help — do not describe NAS methods here), `reinforcement-learning`, `policy-gradients` (Such et al. group policy gradients with DQN and ES as gradient-based), `dqn`, `multilayer-perceptron` (the XOR network in the example), `perceptron` (no hidden unit, cannot solve XOR), `backpropagation` (the usual gradient-based alternative), `hyperparameter-search`, `population-based-training`, `exploration-exploitation` (novelty search is an exploration idea), `locomotion` (Humanoid result), `hill-climbing` and `local-search` (the "dense local search" reading of the GA results).
- Batch-020 siblings, write as inline code only: `evolutionary-computation` (owns the general EC loop — do NOT re-explain it), `genetic-algorithms` (owns selection schemes, crossover basics), `evolution-strategies` (owns ES; here only Such et al.'s description of OpenAI-style ES as approximately gradient-following), `genetic-programming`, `swarm-intelligence`, `particle-swarm`, `open-ended-learning` (novelty search is relevant there; name it only).

## Kind and level

`concept`, level `intermediate`.

## Proposed titles and descriptions

- en title: "Neuroevolution"
- zh title: "神经进化"
- en description: "Evolving the weights and structure of neural networks with evolutionary algorithms: the competing-conventions problem, NEAT's historical markings and speciation, deep neuroevolution on Atari, and novelty search."
- zh description: "用进化算法搜索神经网络的权重与结构：竞争约定问题、NEAT 的历史标记与物种形成、在 Atari 上的深度神经进化，以及新颖性搜索。"

## Sources (all read 2026-12-05)

| ID | Work | URL for reference links |
|---|---|---|
| `stanley-miikkulainen-neat-2002-scoped-020` | Stanley & Miikkulainen, "Evolving Neural Networks through Augmenting Topologies", Evolutionary Computation 10(2):99–127, 2002 (MIT Press PDF posted on the authors' UT Austin lab site) | https://nn.cs.utexas.edu/downloads/papers/stanley.ec02.pdf |
| `such-deep-neuroevolution-2017-scoped-020` | Such, Madhavan, Conti, Lehman, Stanley, Clune, "Deep Neuroevolution: Genetic Algorithms are a Competitive Alternative for Training Deep Neural Networks for Reinforcement Learning", arXiv:1712.06567 v3 (20 Apr 2018; first posted Dec 2017) | https://arxiv.org/abs/1712.06567v3 |
| `lehman-stanley-novelty-2011-scoped-020` | Lehman & Stanley, "Abandoning Objectives: Evolution through the Search for Novelty Alone", Evolutionary Computation 19(2):189–223, 2011 — authors' manuscript (39 pp., own pagination), copy on a Swarthmore College course page | https://www.cs.swarthmore.edu/~meeden/cs81/f17/papers/lehman_ecj11.pdf |

Page numbers: NEAT = journal pages; Such = PDF pages of arXiv v3; Lehman & Stanley = manuscript pages (not the journal pagination).

Not read (do not cite or describe beyond what the read papers say about them): Stanley, Clune, Lehman & Miikkulainen 2019 "Designing neural networks through neuroevolution" (Nature Machine Intelligence; no open copy found); HyperNEAT (Stanley et al. 2009) — only Such et al.'s one-sentence description is available; Salimans et al. 2017 ES paper — only as Such et al. describe it; Gomez & Miikkulainen ESP, Gruau's cellular encoding — only as NEAT describes them.

## Key claims

### What neuroevolution is and why it was used
1. NEAT's authors define neuroevolution as the artificial evolution of neural networks using genetic algorithms, and say it searches the space of behaviours for a network that performs well at a task, as an alternative to methods that estimate the utility (value) of actions in states. [stanley-miikkulainen-neat-2002-scoped-020 p. 99, §1]
2. They give reasons NE suits reinforcement learning problems: past studies found it faster than some RL methods (Adaptive Heuristic Critic, Q-learning) on single pole balancing and robot arm control; because it searches for a behaviour rather than a value function it is effective with continuous, high-dimensional state; recurrent connections give memory for non-Markovian tasks. (The comparisons are earlier studies they cite, not their own experiments.) [stanley-miikkulainen-neat-2002-scoped-020 p. 99, §1]
3. In traditional (fixed-topology) NE, a topology — usually one fully connected hidden layer — is chosen before the run, and evolution searches only the connection weights. [stanley-miikkulainen-neat-2002-scoped-020 p. 100, §1]
4. Systems that evolve topology and weights together are called TWEANNs (Topology and Weight Evolving Artificial Neural Networks). Encodings are direct (the genome lists every node and connection) or indirect (the genome holds construction rules; more compact). [stanley-miikkulainen-neat-2002-scoped-020 p. 101, §2 and §2.1]
5. The open question NEAT addresses: can evolving topology along with weights beat evolving weights on a fixed topology? Earlier evidence was mixed — a fixed-topology method, ESP, solved the hardest pole-balancing task 5 times faster than Gruau et al.'s structure-evolving cellular encoding by restarting with a random number of hidden neurons when stuck. [stanley-miikkulainen-neat-2002-scoped-020 p. 100, §1]

### The competing conventions problem
6. Competing conventions (also called the permutations problem): one solution can be encoded in several ways; when parents encode the same solution differently, crossover tends to produce damaged offspring. With n hidden units there are n! functionally equivalent orderings — e.g. 3 hidden units give 3! = 6; crossing [A, B, C] with [C, B, A] can give [C, B, C], losing a third of the information. [stanley-miikkulainen-neat-2002-scoped-020 p. 103, §2.2]
7. For TWEANNs the problem is worse, because similar solutions can use different topologies or genomes of different sizes. [stanley-miikkulainen-neat-2002-scoped-020 p. 103, §2.2]
8. Adding structure usually lowers fitness at first (a new node adds a nonlinearity; a new connection's weight is not yet tuned), so new structure tends to be eliminated before it can be optimised; NEAT's authors argue innovation must be protected. [stanley-miikkulainen-neat-2002-scoped-020 p. 104, §2.3]

### NEAT's mechanisms
9. Genome: a list of connection genes; each records in-node, out-node, weight, an enable bit, and an innovation number. Weight mutation perturbs connections; two structural mutations add genes: add connection (a new gene with a random weight between two unconnected nodes) and add node (an existing connection is split: the old one is disabled, the new connection into the new node gets weight 1, the one out of it gets the old weight — chosen to minimise the initial effect). [stanley-miikkulainen-neat-2002-scoped-020 pp. 107–108, §3.1 and Fig. 3]
10. Historical markings: whenever a structural mutation creates a gene, a global innovation number is incremented and assigned to it; offspring inherit numbers unchanged, so genes with the same number share an origin. Identical mutations arising in the same generation get the same number, so the numbers do not explode. [stanley-miikkulainen-neat-2002-scoped-020 p. 108, §3.2]
11. Crossover lines up genes by innovation number: matching genes are inherited at random from either parent; genes that do not match are disjoint (inside the other parent's range of numbers) or excess (outside it), and are inherited from the fitter parent. The authors say this avoids expensive topological analysis. [stanley-miikkulainen-neat-2002-scoped-020 pp. 108–109, §3.2]
12. Compatibility distance (Eq. 1): δ = c1·E/N + c2·D/N + c3·W̄, where E and D are the numbers of excess and disjoint genes, W̄ is the average weight difference of matching genes (including disabled ones), and N is the number of genes in the larger genome (N may be set to 1 if both genomes have fewer than 20 genes). [stanley-miikkulainen-neat-2002-scoped-020 p. 110, §3.3]
13. Speciation: an ordered list of species is kept; each genome joins the first species whose representative (a random member from the previous generation) is within threshold δt; otherwise it founds a new species. [stanley-miikkulainen-neat-2002-scoped-020 p. 110, §3.3]
14. Explicit fitness sharing (Eq. 2): each organism's adjusted fitness is its fitness divided by the number of organisms in its species; species get offspring in proportion to their summed adjusted fitness, so no single species is likely to take over. The lowest performers in each species are removed before reproduction. [stanley-miikkulainen-neat-2002-scoped-020 p. 110, §3.3]
15. Minimal start: NEAT starts from a uniform population with no hidden nodes (inputs wired directly to outputs) and adds structure only through mutations that survive selection, so it searches lower-dimensional weight spaces than methods that start from random or full topologies. [stanley-miikkulainen-neat-2002-scoped-020 p. 111, §3.4]
16. Settings (same for all experiments except the hardest task, DPNV): population 150; c1 = 1.0, c2 = 1.0, c3 = 0.4; δt = 3.0. For DPNV: population 1,000, c3 = 3.0, δt = 4.0. The authors say the settings were not tuned per problem and that performance is robust to moderate changes. [stanley-miikkulainen-neat-2002-scoped-020 pp. 111–112, §4.1]

### NEAT's experiments (report exactly)
17. XOR: starting from networks with no hidden units, over 100 runs NEAT found an XOR solution in 32 generations on average (4,755 networks evaluated, sd 2,553), with 2.35 hidden nodes on average; it never failed in 100 runs, and the worst run took 13,459 evaluations. The authors note XOR needs a hidden unit because it is not linearly separable. [stanley-miikkulainen-neat-2002-scoped-020 p. 112, §4.2]
18. Double pole balancing with velocities (Table 1, evaluations to solve): evolutionary programming 307,200; conventional NE 80,000; SANE 12,600; ESP 3,800; NEAT 3,600 (NEAT averaged over 120 runs, others over 50 runs from the literature). The NEAT–ESP difference is not statistically significant; NEAT's solutions used 0–4 hidden nodes versus 10 in the fixed-topology systems. [stanley-miikkulainen-neat-2002-scoped-020 pp. 114–115, §4.3.2, Table 1]
19. Double pole balancing without velocities (non-Markovian, Table 2; averages over 20 simulations): cellular encoding 840,000 evaluations, ESP 169,466, NEAT 33,184 — about 25 times fewer than CE and 5 times fewer than ESP. Generalisation scores (out of 625 start states: 300, 289, 286) were not significantly different. [stanley-miikkulainen-neat-2002-scoped-020 p. 116, §4.3.3, Table 2]
20. The authors attribute much of the gap to ESP needing 4.06 restarts per solution on average while NEAT needed none; with restarts factored out, they say, the two perform at similar rates. [stanley-miikkulainen-neat-2002-scoped-020 p. 116, §4.3.3]
21. Ablations on double pole balancing with velocities (Table 3; mean evaluations among successful runs, failure = no solution in 1,000 generations): no-growth (fixed 10-hidden topology) 30,239, 80% failures; nonspeciated 25,600, 25%; initial-random-topology 23,033, 5%; nonmating 5,557, 0%; full NEAT 3,600, 0%. Every ablation was significantly worse (p ≤ 0.001). Historical markings were not ablated because every other component depends on them. [stanley-miikkulainen-neat-2002-scoped-020 pp. 117–119, §5 and Table 3]
22. The authors' reading: the components depend on each other — without speciation, structural innovations do not survive; without a minimal start, speciation cannot find low-dimensional spaces. They say NEAT performs both the optimising and a "complexifying" function of evolution — solutions grow more complex as they get better — and present this as strengthening the analogy with natural evolution (their framing; the abstract says evolution can "optimize and complexify" solutions at once). [stanley-miikkulainen-neat-2002-scoped-020 pp. 119, 122, §5.7 and §6]

### Deep neuroevolution (Such et al.)
23. Such et al. note that ES as used by Salimans et al. (2017) approximates a gradient (similar to finite differences), so they test whether a truly gradient-free method, a simple GA, works at deep-network scale. [such-deep-neuroevolution-2017-scoped-020 PDF p. 1 abstract and §1; p. 2 §2]
24. Their GA: population of N parameter vectors; truncation selection keeps the top T as parents; each of N−1 children is a uniformly chosen parent plus Gaussian noise σε; the N-th is an unmodified copy of the best (elitism); no crossover. To pick the elite under noisy evaluation, the top 10 are re-evaluated on 30 extra episodes (counted as training frames). [such-deep-neuroevolution-2017-scoped-020 PDF pp. 2–3, §3.1]
25. They store each individual as an initialisation seed plus the list of mutation seeds, from which the weights can be rebuilt; because the list grows with generations rather than with network size, a 4M+ parameter network fits in thousands of bytes (about 10,000-fold; 8,000–50,000-fold for all final Atari networks). They state it only works for GA-evolved networks, not as general compression. [such-deep-neuroevolution-2017-scoped-020 PDF p. 3, §3.1, Eq. 1]
26. Atari setup: 13 games; the larger DQN architecture (3 convolutional layers, a 512-unit hidden layer, over 4M parameters); 1 billion frames per GA run (matching Salimans et al.); population 1,000; 5 independent runs per game, final score = median of runs, each run's score from 200 evaluations of its best elite. DQN results come from the literature at 200M frames. [such-deep-neuroevolution-2017-scoped-020 PDF pp. 4–5, §4 and §4.1]
27. Compute (Table 1): DQN 200M frames, about 7–10 days; ES 1B frames, about 1 hour; A3C 1B frames, about 4 days; random search and GA 1B frames, about 1 hour (distributed, 720 CPU cores) or 4 hours (one desktop with 4 GPUs and 48 CPU cores). The authors say wall-clock times are approximate. [such-deep-neuroevolution-2017-scoped-020 PDF p. 2 §1; PDF p. 6 Table 1 and caption]
28. Results at 1B frames: DQN, ES and the GA each scored best on 3 of 13 games and A3C on 4; head-to-head, the GA beat each of DQN, A3C and ES on 6 of 13 games. The authors call the comparisons preliminary because sample sizes are too small to test per-game significance; their takeaway is that the families perform roughly similarly, each doing well on different games. [such-deep-neuroevolution-2017-scoped-020 PDF p. 5, §4.1; PDF p. 6 Table 1 caption]
29. Run six times longer (6B frames), the GA's score improved in all 13 games and it beat A3C, ES and DQN on 7, 8 and 7 games head-to-head; most runs had still not converged. [such-deep-neuroevolution-2017-scoped-020 PDF p. 5, §4.1]
30. Random search (many policies drawn from the GA's initialisation function, about the same frames and compute): the GA beat it on every game, significantly on 9 of 13 (Wilcoxon rank-sum, p < 0.05). But random search beat DQN on 3 games, ES on 3 and A3C on 6. Example (Table 1): on Frostbite, DQN 797, ES 370, A3C 191, random search 1,164, GA 4,536. [such-deep-neuroevolution-2017-scoped-020 PDF p. 5, §4.1; PDF p. 6 Table 1]
31. The authors' hypotheses (not established): high-quality policies may lie densely near the initialisation region, gradients may not point to them, or local optima, saddle points or noisy gradient estimates may hinder gradient methods; alternatively GAs and ES may benefit from temporally consistent exploration because all actions in an episode come from one fixed parameter vector. [such-deep-neuroevolution-2017-scoped-020 PDF pp. 5–7, §4.1 and §5]
32. Humanoid locomotion (MuJoCo Humanoid-v1, about 167k parameters): the GA eventually passed the "solved" level of about 6,000 after about 1,500 generations, whereas ES needed about 100 generations; the authors say the GA took about 15 times longer to do slightly worse than ES and that why is unclear. [such-deep-neuroevolution-2017-scoped-020 PDF p. 7, §4.3; SI §7.5, PDF pp. 12–13]
33. Image Hard Maze (a deceptive maze seen as 84×84 pixels, 4M+ parameter network): the reward-only GA got stuck in a trap; the GA optimising novelty (GA-NS) found the goal; ES, DQN and A2C also failed. [such-deep-neuroevolution-2017-scoped-020 PDF pp. 6–7, §4.2 and Fig. 1]
34. Their stated limits: a deliberately simple GA without the many known enhancements; the GA's advantage depends on the domain and understanding when is open. [such-deep-neuroevolution-2017-scoped-020 PDF p. 7, §5; SI §7.5, PDF p. 13]

### Novelty search (brief)
35. Lehman & Stanley argue that objective (fitness) functions can be deceptive — they can lead search to dead ends — and propose novelty search, which ignores the objective and rewards behaviour that differs from what has been seen before. They say it is not a panacea. [lehman-stanley-novelty-2011-scoped-020 manuscript p. 1 abstract; p. 4]
36. Novelty of a behaviour x is its sparseness ρ(x), the mean distance to its k nearest neighbours in behaviour space, among the current population and an archive of past individuals that were novel enough (above a threshold ρmin) when they appeared. The behaviour descriptor and distance must be designed for the domain; in the maze task the behaviour is the robot's ending position. [lehman-stanley-novelty-2011-scoped-020 manuscript pp. 12–13 Eq. 1; p. 15]
37. With NEAT as the underlying algorithm and identical settings, on the medium maze novelty search averaged 18,274 evaluations versus 56,334 for fitness-based NEAT (40 runs each); on the hard maze fitness-based NEAT succeeded in 3 of 40 runs, random selection in 4 of 40, and novelty search in 39 of 40 (35,109 evaluations on average when successful). [lehman-stanley-novelty-2011-scoped-020 manuscript pp. 16–17, §6]
38. Biped walking over 50 runs: novelty search controllers travelled 4.04 m on average (sd 2.57) versus 2.88 m (sd 1.04) for fitness-based search. [lehman-stanley-novelty-2011-scoped-020 manuscript p. 26, §8]
39. Limits they report: in an unenclosed maze, where behaviours can vary pointlessly, novelty search solved it 5 of 100 times versus 2 of 100 for fitness-based NEAT (not significantly different); and novelty search has no pressure to optimise once a solution is found, so they suggest refining its results with the objective or combining novelty and fitness. [lehman-stanley-novelty-2011-scoped-020 manuscript p. 19, §6.3; p. 28]

## Equations

Use these display equations (identical in en and zh):

$$
\delta = \frac{c_1 E}{N} + \frac{c_2 D}{N} + c_3 \bar{W}
$$

Symbols: E = number of excess genes, D = number of disjoint genes, W̄ = mean absolute weight difference of matching genes, N = number of genes in the larger genome (may be 1 for small genomes), c1, c2, c3 = importance weights (NEAT used 1.0, 1.0, 0.4). Plain reading: two networks are "far apart" when they share little history (many unmatched genes) or when their shared connections have very different weights. Note: NEAT's text says "average weight differences"; the example uses absolute differences — present W̄ as the mean absolute difference and say this is how the example computes it.

$$
f_i' = \frac{f_i}{\sum_{j=1}^{n} \operatorname{sh}\left(\delta(i,j)\right)}
$$

Symbols: f_i = raw fitness of organism i; sh(δ) = 1 if δ < δt else 0; n = population size. Plain reading: each network's score is divided by the size of its species, so a big species cannot crowd out new small ones.

$$
\rho(x) = \frac{1}{k} \sum_{i=1}^{k} \operatorname{dist}(x, \mu_i)
$$

Symbols: μ_i = the i-th nearest neighbour of behaviour x among the population and archive; dist = a domain-specific behaviour distance; k fixed. Plain reading: a behaviour is novel when it is far from the behaviours already seen. (The manuscript prints the sum index from i = 0; use 1..k as written here, which is the same k terms.)

## Worked example (example.py → example.stdout.txt)

Synthetic, original, numpy only, deterministic; runs in about 1–2 s.

**Part 1 — fixed topology, weights only (XOR).** Network 2-2-1: tanh hidden units, sigmoid output, 9 weights. "Solved" means every one of the four outputs is within 0.4 of its 0/1 target. Budget 2,000 network evaluations per run, 100 seeds (0–99).
- random search (sd 1): draws weights from N(0, 1) — the same distribution the GA starts from. Printed: `solved 0/100`, no run solved.
- random search (sd 4): draws from N(0, 4²). Printed: `solved 43/100`, mean evaluations when solved 871.0, median 825.
- simple GA (in the spirit of Such et al.'s GA, not their code): population 50, truncation selection of the top 10, Gaussian mutation σ = 0.5, one elite, no crossover; fitness = −MSE. Printed: `solved 82/100`, mean evaluations when solved 576.8, median 492.

**Disclose in the article:** the sd 4 random-search row was added after the sd 1 row solved nothing, to give random search a fairer chance; the GA settings (50, 10, 0.5) and the 0.4 margin were set once and not tuned. The comparison is one toy problem, not a benchmark; it echoes, but does not reproduce, Such et al.'s GA-versus-random-search comparison.

**Part 2 — why structure matters.** A network with no hidden unit (2 weights + bias, threshold at 0), 2,000 random weight draws (N(0, 3²), seed 7): best = `3 of 4` patterns correct. This illustrates NEAT's remark that XOR needs a hidden unit (claim 17); the true reason is that XOR is not linearly separable, the random draws only illustrate it.

**Part 3 — NEAT compatibility distance by hand.** Two made-up genomes (innovation number: weight):
- g1 = {1: 0.5, 2: −1.0, 3: 0.8, 4: 1.2, 5: −0.3, 8: 0.7}
- g2 = {1: 0.1, 2: −1.0, 3: 0.2, 4: 1.0, 6: 0.9, 7: −0.4, 9: 0.6, 10: 0.2}
Printed: matching [1, 2, 3, 4], disjoint [5, 6, 7, 8], excess [9, 10]; W = 0.300; delta = 6.120 with c1 = 1.0, c2 = 1.0, c3 = 0.4, N = 1; "same species if delta < 3.0: False". Hand check: |0.5−0.1| = 0.4, 0, 0.6, 0.2 → mean 0.3; δ = 2 + 4 + 0.4 × 0.3 = 6.12. The cut-off between disjoint and excess is the smaller of the two genomes' largest innovation numbers (8). N = 1 is allowed by NEAT for genomes under 20 genes (claim 12).

The example does NOT implement NEAT (no speciation, crossover or structural mutation is run); call Part 3 "NEAT's distance formula applied to two hand-made genomes".

## Exercises (≥4, with full answers)

1. **Understanding.** Why does NEAT need innovation numbers to do crossover between networks of different shapes?
   *Answer:* Without them, genes in the same position of two genomes may encode different connections and the same connection may sit in different positions (competing conventions, claims 6–7), so crossover damages offspring. Innovation numbers record each gene's historical origin; genes with the same number descend from the same mutation and represent the same connection, so NEAT can line them up (matching), and treat the rest as disjoint or excess without analysing topology (claims 10–11).

2. **Hand calculation.** Using Part 3's genomes, recompute δ if c3 were 3.0 (NEAT's DPNV setting) and say whether they would be in the same species at δt = 4.0.
   *Answer:* δ = 1×2 + 1×4 + 3.0×0.3 = 6.9 > 4.0, so different species. Even with weight differences weighted heavily, the 6 unmatched genes dominate here.

3. **Boundary / evidence judgement.** A reader concludes from Such et al. that "GAs beat gradient-based deep RL." What does the paper actually support?
   *Answer:* At 1B frames the GA was best on 3 of 13 Atari games (like DQN and ES; A3C 4) and beat each rival head-to-head on 6 of 13; the authors call the comparisons preliminary and conclude the families perform roughly similarly, each winning on different games (claim 28). The GA was much slower than ES on Humanoid (claim 32). DQN numbers were at 200M frames, others at 1B (claim 26), so data efficiency favours DQN. And random search alone beat DQN, ES or A3C on several games (claim 30), which says as much about those games as about GAs.

4. **Transfer / method choice.** You need a controller for a robot maze where reward is distance to the goal but walls create dead ends. Fitness-based evolution keeps getting stuck. What does the literature here suggest, and what is the risk?
   *Answer:* The reward is deceptive; novelty search, which rewards reaching new ending positions instead of getting closer, solved Lehman & Stanley's hard maze in 39 of 40 runs where fitness-based NEAT managed 3 of 40 (claim 37), and GA-NS solved Such et al.'s pixel version (claim 33). Risks: the behaviour descriptor must be chosen so that novelty is meaningful — in an unenclosed maze novelty search did little better than fitness (5 vs 2 of 100, claim 39) — and novelty search does not optimise once a solution exists, so refine with the objective afterwards.

5. **(Optional) Reading the toy.** In Part 1, random search with sd 1 solved 0 of 100 runs but sd 4 solved 43. What does this say about comparing optimisers?
   *Answer:* Random search's success depends heavily on the sampling distribution: the solved region needs large weights (outputs within 0.4 of 0/1 through a sigmoid). A comparison is only fair if each method's settings are stated, and the sd 4 row was chosen after seeing the sd 1 result. The GA starting from sd 1 still solved 82 of 100 because selection plus mutation moved it outward step by step.

## Chinese terminology

| English | Chinese |
|---|---|
| neuroevolution (NE) | 神经进化 |
| evolutionary algorithm | 进化算法 |
| genetic algorithm (GA) | 遗传算法 |
| fitness / fitness function | 适应度 / 适应度函数 |
| population / individual / generation | 种群 / 个体 / 代 |
| mutation / crossover | 变异 / 交叉 |
| truncation selection | 截断选择 |
| elitism | 精英保留 |
| topology (network structure) | 拓扑（网络结构） |
| fixed-topology neuroevolution | 固定拓扑神经进化 |
| TWEANN | 拓扑与权重同时进化的神经网络（TWEANN） |
| direct / indirect encoding | 直接编码 / 间接编码 |
| competing conventions problem (permutations problem) | 竞争约定问题（置换问题） |
| NEAT (NeuroEvolution of Augmenting Topologies) | NEAT（增强拓扑的神经进化） |
| historical marking / innovation number | 历史标记 / 创新编号 |
| connection gene / node gene | 连接基因 / 节点基因 |
| enable bit | 启用位 |
| matching / disjoint / excess genes | 匹配基因 / 不相交基因 / 多余基因 |
| compatibility distance / threshold | 兼容性距离 / 兼容性阈值 |
| speciation / species / niche | 物种形成 / 物种 / 生态位 |
| explicit fitness sharing | 显式适应度共享 |
| complexifying (growing more complex) | 复杂化 |
| minimal structure | 最小结构 |
| ablation | 消融实验 |
| double pole balancing (with / without velocities) | 双杆平衡（有 / 无速度信息） |
| Markovian / non-Markovian | 马尔可夫 / 非马尔可夫 |
| generalisation test | 泛化测试 |
| deep neuroevolution | 深度神经进化 |
| random search | 随机搜索 |
| evolution strategies (ES) | 进化策略 |
| finite-difference gradient approximation | 有限差分梯度近似 |
| wall-clock time | 墙钟时间 |
| frames (game frames) | 帧（游戏帧） |
| seed-based compact encoding | 基于随机种子的紧凑编码 |
| novelty search | 新颖性搜索 |
| deception / deceptive objective | 欺骗性 / 欺骗性目标 |
| behaviour characterisation / descriptor | 行为刻画 / 行为描述 |
| sparseness | 稀疏度 |
| archive | 存档 |
| XOR | 异或（XOR） |
| hidden unit | 隐藏单元 |
| linearly separable | 线性可分 |

## Outline of the six sections

1. **intuition** — Plain 2–3 sentence summary: instead of computing gradients, keep a population of networks, score each by how well it performs, keep and mutate the best; evolution can also change the network's shape. Then one paragraph on why (claims 1–2: behaviour search, no value function, recurrent memory; hedged as the NEAT authors' reasons citing earlier studies). Link `reinforcement-learning`, `backpropagation`, `multilayer-perceptron`; name `evolutionary-computation`, `genetic-algorithms` as inline code (do not re-explain the EC loop).
2. **theory** — Fixed topology vs TWEANNs, direct/indirect encoding (claims 3–5). Competing conventions (6–7) and protecting innovation (8). NEAT: genome and mutations (9), historical markings and crossover (10–11), δ equation + plain reading (12), speciation and fitness sharing equation + plain reading (13–14), minimal start (15). Then deep neuroevolution's GA (23–25) and novelty search with ρ equation (35–36).
3. **implementation** — The example: Part 1 numbers with the disclosure (sd 4 row added after seeing sd 1; settings untuned; toy not benchmark); Part 2 (3 of 4, XOR not linearly separable — link `perceptron`); Part 3 δ = 6.12 by hand. State plainly that the program does not implement NEAT.
4. **limitations** — Report NEAT's numbers with their caveats (18–21: NEAT–ESP not significant on DPV; restarts explain much of the DPNV gap; ablation averages exclude failures). Such et al.'s caveats (26–28 preliminary comparisons, mixed frame budgets; 32 Humanoid ~15× slower than ES; 34). Novelty search limits (39). Evaluation cost: every individual needs full episodes (1B frames per Atari run). Toy ≠ benchmark.
5. **exercises** — the four (or five) above.
6. **research** — Seed-list encoding (25); random search as a baseline and the hypotheses about why it works (30–31); GA-NS on pixels (33); Such et al. mention indirect encodings such as HyperNEAT and architecture search as promising directions (say only that they name them; HyperNEAT was not read). Link `neural-architecture-search`, `population-based-training`, `hyperparameter-search`, `exploration-exploitation`, `locomotion`, `policy-gradients`, `dqn`; name `evolution-strategies`, `open-ended-learning`, `swarm-intelligence`, `particle-swarm` as inline code.

## Pitfalls for the writer

- NEAT's definition of NE says "using genetic algorithms"; other evolutionary algorithms (ES) are also used — Such et al. compare with ES. Do not claim NE is only GAs; attribute the definition.
- NEAT vs ESP on double pole balancing with velocities: 3,600 vs 3,800, **not significant**. The 25× and 5× figures are for the no-velocity task (DPNV) only, and the authors themselves attribute much of the 5× to ESP's restarts.
- Table 1 baselines (EP, conventional NE, SANE, ESP) are published results from other papers (50 runs each); NEAT ran 120. Do not present them as NEAT's own reruns.
- Ablation averages exclude failed runs; give failure rates alongside.
- Do not write "NEAT is optimal" or "the best neuroevolution method"; report 2002 results as of 2002.
- Such et al.: "competitive", "roughly similar", "preliminary". Do not say GAs beat DQN/A3C/ES overall. DQN figures are from 200M frames (from Hessel et al. 2017), A3C and ES from Salimans et al. (2017); A3C partly on human starts. Wall-clock times are approximate and hardware differs.
- "4M+ parameters" and "largest network evolved with a traditional/simple GA" are the authors' own claims as of their paper; attribute them.
- The ~10,000-fold compression applies only to GA-evolved networks stored as seed lists.
- Novelty search: "in the maze navigation and biped walking tasks in this paper". It is not a general replacement for objectives; the authors say it is not a panacea.
- Lehman & Stanley page numbers are from the authors' manuscript, not the journal.
- Do not describe HyperNEAT, the 2019 Nature Machine Intelligence review, or Salimans et al.'s ES method beyond what is stated here.
- Example: the GA is "in the spirit of" Such et al.'s simple GA, not a reproduction; Part 3 is a formula applied by hand, not NEAT. Disclose that the sd 4 random-search row was added after seeing results.

## Checker corrections (2026-12-10, independent Claude checker)

- Claim 9: a NEAT genome holds node genes as well as a list of connection genes (p. 107, §3.1 and Fig. 2); the connection genes carry the in-node, out-node, weight, enable bit and innovation number.
- Claims 31 and 34 and the research outline: in arXiv v3, §5 runs over PDF pp. 7–8. The gradient and temporally-consistent-exploration hypotheses, the "extremely simple GA" remark, HyperNEAT as a promising direction (for Humanoid locomotion and Atari) and architecture search as a non-differentiable domain are on PDF p. 8, not p. 7. The "extremely simple GA" framing also appears in §3.1 (PDF p. 2).
- Claim 32: it is the GA's median score that passes about 6,000 after about 1,500 generations (SI §7.5, PDF p. 13).
- Claim 36: the maze behaviour definition (ending position, squared Euclidean distance) is on manuscript p. 16, not p. 15.
- Pitfall on Such et al.: the A3C human-starts caveat (PDF p. 4, §4.1) and the Hessel et al. / Salimans et al. provenance of the DQN, A3C and ES scores (Table 1 caption, PDF p. 6) are now stated in the article.
