# genetic-programming — fact sheet (batch 020)

Research by a Claude subagent on 2026-12-05. Prose is to be written by Gemini (Neon) from this file only; an independent Claude agent checks it afterwards. Every claim below carries its locator. Keep every hedge.

## Scope

**This article answers:** what genetic programming (GP) is (evolving a population of computer programs, usually stored as syntax trees); the Koza-style toolkit (function set and terminal set, closure and sufficiency, full / grow / ramped half-and-half initialisation, tournament selection, subtree crossover with the 90/10 node choice, subtree and point mutation, operator rates); the five preparatory steps; symbolic regression as the classic task (with the Field Guide's x²+x+1 walk-through); bloat (definition, the main explanations, size/depth limits, anti-bloat operators, parsimony pressure, covariant parsimony); and what one large open benchmark (SRBench, 2021) found about modern GP-based symbolic regression.

**Neighbouring topics (catalogue IDs):**
- Published, link them: `scientific-discovery` (already explains symbolic regression and SINDy-style equation discovery; link it and do not repeat its content — it owns the alias "symbolic regression"), `program-synthesis` and `code-generation` (other ways to get programs; one sentence of contrast at most), `interpretable-models` (why short formulas are wanted), `overfitting` and `regularization` (bloat can overfit; parsimony pressure is a penalty), `local-search` / `hill-climbing` (simpler search over candidates), `neural-architecture-search` (another search over structures), `lisp-history` (prefix S-expressions; optional), `regression-metrics` (R², used by SRBench).
- Batch-020 siblings, inline code only (unpublished): `evolutionary-computation` (owns the general evolutionary loop — do NOT re-explain it; one sentence and the name), `genetic-algorithms` (owns fixed-length GA basics, roulette/tournament in general, bit-flip mutation, schema theory), `evolution-strategies`, `neuroevolution`. Also not to explain here: `swarm-intelligence`, `particle-swarm`, `ant-colony`.

## Kind and level

`concept`, level `intermediate`.

## Proposed titles and descriptions

- en title: "Genetic programming: evolving programs as trees"
- zh title: "遗传编程：把程序当作树来进化"
- en description: "Represent programs as syntax trees, evolve them with subtree crossover and mutation, fit formulas by symbolic regression, and keep program bloat in check."
- zh description: "把程序表示为语法树，用子树交叉和变异进化它们，用符号回归拟合公式，并控制程序膨胀。"

## Sources actually read (2026-12-05)

| ID | Reference-link URL | What was read |
|---|---|---|
| `poli-langdon-mcphee-gp-field-guide-2008-scoped-020` (new) | http://www0.cs.ucl.ac.uk/staff/W.Langdon/ftp/papers/poli08_fieldguide.pdf | Riccardo Poli, William B. Langdon, Nicholas F. McPhee (with contributions by John R. Koza), *A Field Guide to Genetic Programming*, March 2008, free PDF (CC BY-NC-ND 2.0 UK; book site http://www.gp-field-guide.org.uk; ISBN 978-1-4092-0073-4). PDF text extracted, 250 pages. Read: title/licence pages, preface, "What's in this book"; Ch. 1 (§1.1–1.4, pp. 1–6, incl. Algorithm 1.1); Ch. 2 in full (§2.1–2.4, pp. 9–17, incl. Algorithm 2.1, Figs. 2.1–2.6); Ch. 3 in full (§3.1–3.5, pp. 19–27, incl. Table 3.1, Algorithm 3.1); Ch. 4 in full (pp. 29–35, incl. Table 4.1); §11.3 Bloat in full (pp. 101–108, incl. Eqs. 11.1–11.2 and Fig. 11.2 caption); §12.1–12.2 in full (pp. 111–116); §12.3 to the pre-2004 examples list (pp. 117–119); §13.9 (p. 139). Not read: Ch. 5–10, §11.1–11.2, rest of Ch. 12–14, appendices, bibliography. Koza (1992) itself was NOT read; everything attributed to Koza here is as the Field Guide or SRBench reports it. |
| `lacava-srbench-2021-scoped-020` (new) | https://arxiv.org/pdf/2107.14351v1 | William La Cava, Patryk Orzechowski, Bogdan Burlacu, Fabrício Olivetti de França, Marco Virgolin, Ying Jin, Michael Kommenda, Jason H. Moore, "Contemporary Symbolic Regression Methods and their Relative Performance", arXiv v1, 29 Jul 2021 (only version on arXiv; the PDF says "Preprint. Under review." — do not state a venue). PDF text: abstract; §1–3; Tables 1–2; §4 (4.1 methods, 4.2 datasets, 4.3 metrics incl. Definition 4.1); §5 results with Figs. 1–3 captions; §6. Not read: appendices A.1–A.7 and Figs. 4–11; figure values were not read off plots (only captions and text). |

## Key claims

### What GP is
1. In GP a population of computer programs is evolved: generation by generation, GP stochastically transforms populations of programs into new, hopefully better ones. Like nature it is a random process and can never guarantee results. [poli-langdon-mcphee-gp-field-guide-2008-scoped-020 §1.1 p. 2]
2. The basic loop (their Algorithm 1.1): randomly create an initial population from the available primitives; repeat — execute each program and find its fitness; select one or two programs with probability based on fitness; create new programs by genetic operations applied with given probabilities — until an acceptable solution is found or another stop condition (for example a maximum number of generations) is met; return the best-so-far individual. [FG §1.1 Algorithm 1.1 p. 3]
3. Crossover creates a child from randomly chosen parts of two selected parents; mutation creates a child by randomly altering a randomly chosen part of one parent. [FG §1.1 p. 2]
4. Programs are usually expressed as syntax trees rather than lines of code. The variables and constants are leaves, called **terminals**; operations are internal nodes, called **functions**; together they form the **primitive set**. Their example: max(x+x, x+3*y), written in Lisp-like prefix notation as (max (+ x x) (+ x (* 3 y))). [FG §2.1 pp. 9–10, Fig. 2.1]
5. When every function has a fixed number of arguments (arity), the brackets are redundant and a tree can be stored as a linear sequence such as `max + x x + x * 3 y`. [FG §2.1 p. 11]
6. Initial random populations, fitness-based selection and the generational loop are shared with other evolutionary algorithms (the Field Guide says "like in other evolutionary algorithms" for random initialisation and "as with most evolutionary algorithms" for fitness-based selection); GP "departs significantly" from them in how crossover and mutation are implemented. [FG §2.2 p. 11; §2.3 p. 14; §2.4 p. 15] (Name `evolutionary-computation` and `genetic-algorithms` here; do not re-explain them.)

### Initialisation, selection, operators
7. Depth of a node = number of edges from the root (root depth 0); depth of a tree = depth of its deepest leaf. **Full** method: pick functions until the maximum depth, then only terminals (all leaves at the same depth). **Grow** method: pick from the whole primitive set until the depth limit, so shapes vary. [FG §2.2 pp. 12–13, Figs. 2.3–2.4]
8. **Ramped half-and-half**, proposed by Koza (1992) (as the Field Guide reports): half the initial population is built with full and half with grow, over a range of depth limits, to get a variety of sizes and shapes. [FG §2.2 p. 13]
9. In their Algorithm 2.1 the grow method picks a terminal with probability |T|/(|T|+|F|) (T terminal set, F function set). They warn that tree sizes from grow are highly sensitive to these set sizes: with many more terminals than functions, grow almost always makes very short trees. [FG §2.2 pp. 13–14, Algorithm 2.1]
10. The most common selection method in GP is tournament selection: a few individuals are chosen at random and the best becomes a parent. It only compares which program is better, not by how much, so it rescales fitness automatically and stops one extraordinary program from swamping the next generation; its randomness still gives average programs some chance. [FG §2.3 pp. 14–15]
11. **Subtree crossover**: pick a crossover point independently in each parent; the child is a copy of the first parent with the subtree at its point replaced by a copy of the subtree at the second parent's point. [FG §2.4 p. 15, Fig. 2.5]
12. Because most nodes in typical trees are leaves, uniform choice of crossover points often just swaps leaves; Koza (1992) suggested choosing functions 90% of the time and leaves 10% (as reported by the Field Guide). [FG §2.4 pp. 15–16]
13. **Subtree mutation** replaces the subtree at a random point with a randomly generated subtree (sometimes done as crossover with a random program, "headless chicken" crossover). **Point mutation** replaces a node's primitive with a random primitive of the same arity, typically considered node by node. [FG §2.4 pp. 16–17, Fig. 2.6]
14. Operators are normally mutually exclusive. Typically the crossover rate is 90% or higher and the mutation rate is in the region of 1%; if the rates sum to p < 100%, **reproduction** (copying a selected individual) fills the remaining 1 − p. [FG §2.4 p. 17]

### Preparatory steps
15. Five preparatory steps: terminal set, function set, fitness measure, run parameters, termination criterion and designation of the result. [FG Ch. 3 p. 19]
16. Terminals can be inputs (e.g. x, y), zero-argument functions, or constants. An **ephemeral random constant** is a terminal that gets a new random value each time it is placed in a tree, and that value then stays fixed for the run. [FG §3.1 p. 20]
17. **Closure** (Koza 1992, as reported) = type consistency (any subtree can go in any argument slot, since crossover can join nodes arbitrarily) + evaluation safety (functions must not crash, e.g. on division by zero). Protected division % typically returns 1 when the divisor is 0. [FG §3.2.1 pp. 21–22]
18. **Sufficiency**: the primitive set must be able to express a solution. The set {+, −, *, /, x, 0, 1, 2} cannot represent exp(x) exactly; with an insufficient set GP can only approximate, which may still be good enough. [FG §3.2.2 p. 23]
19. Fitness evaluation normally means executing every program, typically on many inputs ("fitness cases"), usually with an interpreter that evaluates children before their parent node. [FG §3.3 pp. 24–26, Algorithm 3.1]
20. Parameter folklore (their words, "impossible to make general recommendations"): ramped half-and-half with depth range 2–6 is common; traditionally 90% of children come from subtree crossover; population "should be at least 500" as a rule; generations typically limited to between ten and fifty; because of bloat it is common to impose a size limit, a depth limit or both. [FG §3.4 pp. 26–27]

### Symbolic regression and the worked run
21. **Symbolic regression** finds a function that fits given data points without assuming the structure of that function; ordinary regression fits coefficients of a predefined function. It was one of the earliest GP applications (Koza 1992, as reported). Fitness usually sums absolute or squared errors over the data records. [FG §12.2 pp. 113–116]
22. Chapter 4 run (illustrative): target x² + x + 1 on [−1, +1]; terminals {x, ephemeral constants in [−5, 5]}; functions {+, −, *, %}; fitness = sum of absolute errors at x ∈ {−1.0, −0.9, …, 0.9, 1.0} (21 points); population only 4 (they note real runs use thousands); 50% subtree crossover, 25% reproduction, 25% subtree mutation; stop when error < 0.1. [FG §4.1 pp. 29–31, Table 4.1]
23. The four generation-0 programs x+1, x²+1, 2 and x had errors 7.7, 11.0, 17.98 and 28.7. In generation 1 a crossover of x²+1 with x+1 produced x²+x+1 with error 0. The authors call the run contrived/atypical and say there is in general no guarantee an exact solution is found. [FG §4.2 pp. 31–35]
24. Where GP has done well (their list): relationships among variables unknown or poorly understood; finding the size and shape of the solution is a major part of the problem (if the form is known, fixed-size methods such as genetic algorithms may be more efficient); plenty of data; good simulators to test candidates; approximate solutions acceptable; small improvements valued. [FG §12.1 pp. 111–113]
25. Koza proposed eight criteria for calling an automatically created result "human-competitive" (e.g. patentable, publishable, or winning a regulated competition); the Field Guide lists pre-2004 examples such as evolved quantum algorithms and a sorting network for seven items using 16 steps. [FG §12.3 pp. 117–119] (Optional; keep to one sentence, attributed.)

### Bloat
26. **Bloat**: after some generations the average program size often starts to grow fast without a corresponding gain in fitness; the authors define bloat as program growth without (significant) return in fitness, and say growth that is needed to solve the problem is not bloat. [FG §11.3 p. 101]
27. Practical costs: large programs are expensive to evolve and use, hard to interpret, and may generalise poorly. As of 2008 there was no single universally accepted theory of bloat. [FG §11.3 p. 101]
28. Classic explanations: replication accuracy (bloated code makes offspring more similar to parents); removal bias (inactive code sits in small subtrees low in the tree, so crossovers that cut it keep fitness while inserting bigger subtrees on average); nature of program search spaces (above some size, fitness does not depend on size, and there are many more long programs). [FG §11.3.1 p. 102]
29. Crossover bias theory: on average subtree crossover removes as much material as it inserts, so it does not change mean size by itself, but it pushes the size distribution toward many small programs; very small programs rarely solve the problem, so selection favours above-average sizes and mean size grows. [FG §11.3.1 p. 104]
30. Size evolution equation (Poli & McPhee): for selection plus symmetric subtree crossover, expected mean size next generation equals the selection-weighted mean size — mean size evolves as if only selection acted; bloat requires selection probabilities to differ from size proportions. [FG §11.3.1 p. 103, Eqs. 11.1–11.2]
31. **Size and depth limits** are the first and simplest control. If an over-limit child is replaced by a parent (as in many implementations, e.g. Koza 1992, as reported), the population fills with programs close to the limit (depth limits: bushy trees; size limits: stringy trees). Fixes: give the oversize child fitness 0, or declare the operation failed and retry (same parents with new points, or new parents). Rule of thumb: estimate the smallest possible solution size and add 50–200%. [FG §11.3.2 pp. 104–105]
32. Anti-bloat operators include size-fair crossover and mutation, hoist mutation (new subtree taken from inside the removed one, so the child is smaller) and shrink mutation (subtree replaced by a terminal). [FG §11.3.2 pp. 105–106]
33. **Parsimony pressure** (Koza 1992; Zhang & Mühlenbein, as reported) subtracts a size penalty from fitness, f(x) − c·ℓ(x), with ℓ the program size and c the parsimony coefficient. Too small c: runs still bloat; too large: GP converges to tiny useless programs; good values depend on the problem and settings. The original fitness is still used to recognise solutions. [FG §11.3.2 pp. 106–107, footnote 2]
34. **Covariant parsimony pressure** (Poli & McPhee 2008) recomputes c each generation as Cov(ℓ, f)/Var(ℓ); in their 6-multiplexer plots this kept mean size near the initial value (with small drift). The **Tarpeian** method zeroes the fitness of randomly chosen longer-than-average programs. [FG §11.3.2 pp. 106–108, Fig. 11.2 caption]
35. Controlling bloat also matters for comprehensible models, and a large model may over-fit the training data. [FG §13.9 p. 139]

### Modern evidence: SRBench (2021)
36. SRBench describes symbolic regression as machine learning in which both the parameters and the structure of an analytical model are optimised, often in the hope of an interpretable model. [lacava-srbench-2021-scoped-020 §1 p. 1]
37. It states that Koza introduced SR as an application of GP, and describes "Koza-style" GP as evolving syntax trees of functions over input features and constants. Most SR research so far, they write, came from the GP community. [lacava §2 p. 3]
38. Scope: 14 SR methods and 7 ML methods on 252 regression problems — 122 "black-box" problems from PMLB (no known model form) and 130 ground-truth problems (Feynman physics equations and ODE-Strogatz systems); 10 trials per dataset; 75/25 train/test split; termination 500k evaluations or 48 hours (black-box) and 1M evaluations or 8 hours (ground truth); target noise levels 0, 0.001, 0.01, 0.1; computing budget 1.29M and 436.8K core hours. [lacava §3–4, Table 2 p. 5]
39. Complexity was counted as the number of operators, features and constants; the authors stress that simplicity is only a proxy for interpretability. A "symbolic solution" is a model that, after sympy simplification, differs from the true model by an additive constant or a nonzero scale factor (and does not reduce to a constant); they cannot guarantee every solution is detected. [lacava §2 p. 4; §4.3 p. 8, Definition 4.1]
40. Black-box results: Operon's models were significantly more accurate (test R²) than every other method's; four of the top five methods (Operon, SBP-GP, FEAT, EPLEX) are GP-based; the top SR methods' models (aside from SBP-GP) were 1–3 orders of magnitude smaller than those of the ensemble tree methods. [lacava §5 p. 8]
41. Ground-truth results: with noise-free targets AIFeynman found exact solutions 53% of the time, nearly twice the next method (GP-GOMEA, 27%); at noise levels above 0.01, DSR, gplearn, AFP_FE and AFP recovered exact solutions more often. Operon, best on real-world data, struggled to recover exact solutions despite near-perfect test scores. [lacava §5 p. 10]
42. Their conclusion: on real-world/black-box tasks contemporary GP-based SR (e.g. Operon) beat newer SR methods from other fields and could match or beat gradient-boosted trees with simpler models. Limits they name include no parallelism in the runs and no real-world data with known first-principles models. [lacava §6 p. 10]

## Equations

Use these display equations (same in both languages):

1. Symbolic-regression fitness used in the Field Guide run and in the example (smaller is better):
$$E(p)=\sum_{i=1}^{N}\left|p(x_i)-y_i\right|$$
   p a candidate program, (x_i, y_i) the N data points. Plain reading: add up how far the program's output is from each target value.

2. Grow-method terminal probability (Algorithm 2.1):
$$P(\text{terminal})=\frac{|T|}{|T|+|F|}$$
   T terminal set, F function set. Plain reading: the more terminals you offer, the sooner grow stops a branch.

3. Parsimony pressure (FG writes fitness to maximise; for an error to minimise the penalty is added instead — say so):
$$f_{\text{p}}(x)=f(x)-c\,\ell(x)$$
   ℓ(x) program size (nodes), c parsimony coefficient. Plain reading: bigger programs pay a fee.

4. Covariant parsimony coefficient:
$$c=\frac{\operatorname{Cov}(\ell,f)}{\operatorname{Var}(\ell)}$$
   computed over the current population each generation.

5. Size evolution equation (11.1):
$$\mathbb{E}[\mu(t+1)]=\sum_{\ell}\ell\,p(\ell,t)$$
   μ(t+1) mean program size at generation t+1, p(ℓ,t) probability of selecting a program of size ℓ at generation t. Plain reading: with symmetric subtree crossover, the expected mean size is just the mean size of whatever selection picks.

## Worked example (example.py → example.stdout.txt)

Original synthetic toy written for this article (Python stdlib `random` + numpy only; it is not TinyGP or any library code). Runs in about 3 s single-threaded.

**Setup.** Target f(x) = x⁴ + x³ + x² + x on the 21 points x = −1.0, −0.9, …, 1.0, plus Gaussian noise with sd 0.05 (fixed numpy seed 0). Functions {+, −, *, % (protected division returning 1 when |divisor| ≤ 1e-9)}; terminals {x, ephemeral constant uniform in [−1, 1] rounded to 2 decimals}, each with probability 1/2. Ramped half-and-half over depths 2–6. Tournament size 4. Each child: 90% subtree crossover (function nodes chosen 90% of the time when the tree has any), 5% subtree mutation (random grow subtree of depth 1–3 at a uniformly chosen node), 5% reproduction. The best individual (by raw error) is copied unchanged each generation (elitism of one — the Field Guide's Ch. 4 run was non-elitist; disclose). Population 200, 30 generations. Fitness = sum of absolute errors on the noisy data (Equation 1).

Three settings, same seed (random.Random(1)) for the detailed run:
- **A: no size limit.**
- **B: size limit 25 nodes** applied to offspring: if a child exceeds 25 nodes, the operation is retried with newly selected parents and points (up to 20 tries; if all fail, a tournament winner is copied). This is the Field Guide's "declare the operation failed and try again, with new parents" fix, plus a fallback; disclose. The initial population is not trimmed (mean size 29.3 at generation 0).
- **C: parsimony pressure c = 0.02**: selection uses error + 0.02 × size (the minimisation form of Equation 3); the elite and the reported error use the raw error.

**Disclosure the article must make:** the first version of this example used the target x² + x (as the task brief suggested) with population 300 for 40 generations; random initialisation already contained an exact solution at generation 0, so nothing evolved and no bloat appeared. The target was then changed to the quartic and the population/generations reduced (for run time) after seeing that result. Seeds 1 and 10–14 were fixed before any run and not changed.

**Exact numbers to quote (all in example.stdout.txt):**
- Error of the true formula on the noisy data: **0.688** (the noise floor — a program can only go below it by fitting noise).
- A (seed 1): best error 6.174 → 2.596 → 1.262 → 1.135 at generations 0/10/20/30; mean size 29.3 → 17.0 → 70.9 → **278.1**. Best program has **395 nodes**, max deviation from the true target on 201 test points **0.087** (not exact).
- B (seed 1): best error 6.174 → **0.688** by generation 10 and stays there; mean size 29.3 → 11.8 → 14.5 → **14.8**. Best program 15 nodes, max deviation **0.000** — printed as `(* (* x (+ (% x x) x)) (+ (% x x) (* x x)))`, which is x(1+x)(1+x²) = x + x² + x³ + x⁴ (here (% x x) = 1, including at x = 0 where protected division returns 1).
- C (seed 1): best error 0.688 by generation 10; mean size 29.3 → 18.5 → 37.5 → **33.5**. Best program 17 nodes, max deviation **0.000**: `(+ (* (* x x) (+ x (* x x))) (* x (+ (% x x) x)))` = x³ + x⁴ + x + x².
- Seeds 10–14, generation 30, mean size / best error:
  - A: 354.2/0.546, 174.4/0.794, 103.3/0.717, 157.8/0.688, 63.3/0.688
  - B: 14.3/0.688, 14.8/2.449, 15.2/0.748, 14.1/0.688, 13.1/0.688
  - C: 59.3/0.688, 34.8/1.618, 44.3/0.885, 51.1/0.688, 28.8/0.688

**Readings the prose may make:**
- In A, mean size keeps growing (to hundreds of nodes) while best error improves slowly — bloat in the Field Guide's sense. In every one of the six A runs shown, mean size at generation 30 is far above B's (63.3–354.2 vs 13.1–15.2).
- Seed 10 of A reached error 0.546, *below* the true formula's 0.688: a huge tree fitted the noise. This is a concrete instance of the over-fitting risk the Field Guide mentions (claim 35).
- Limits and penalties are not free: B failed on seed 11 (2.449) and C on seeds 11 and 12 (1.618, 0.885). One toy, six seeds: no general ranking of the three settings should be claimed.
- "0.688" in the seed table means the error matches the true formula's to three decimals; only for seed 1 does the example check exactness on test points.

## Exercises (≥4, with full answers)

1. **Understanding.** Why must every function in a Koza-style function set accept any subtree as any argument, and what does protected division do?
   *Answer:* Subtree crossover can graft any subtree into any argument position, so all functions must be type consistent (same input and output type) and must not fail at run time (evaluation safety); together this is closure [FG §3.2.1]. Protected division returns a default (typically 1) when the divisor is 0 instead of crashing. Side effect noted by the Field Guide: (% x x) gives the constant 1, as seen in the example's best programs.

2. **Hand calculation.** In the Field Guide's run the target is x² + x + 1 on x = −1.0, −0.9, …, 1.0. Show that the program x + 1 has error 7.7.
   *Answer:* The difference is |(x² + x + 1) − (x + 1)| = x². Sum of x² over the 21 points = 2 × (0.01 + 0.04 + … + 0.81 + 1.00) + 0 = 2 × 3.85 = 7.7 (since 1² + 2² + … + 10² = 385, scaled by 0.01). Matches the 7.7 the Field Guide reports [FG §4.2.2 p. 32].

3. **Boundary / counterexample.** A run reports training error 0.546 on data whose true formula scores 0.688. Is that program "better than the truth"?
   *Answer:* No. With noisy targets, the true formula's error (0.688 here) is the floor for a program that captures only the signal; going below it means the program is fitting the noise — over-fitting. In the example this came from a 354-node tree (setting A, seed 10). A held-out check (the example's 201 test points against the noise-free target) or a size penalty is needed to tell; the Field Guide links large models to over-fitting [FG §13.9].

4. **Evidence judgment.** A size limit returns a parent whenever the child is too big. What does the Field Guide say goes wrong, and how does the example's setting B avoid it?
   *Answer:* Parents likely to produce oversize children get copied unchanged more often, so the population fills with programs near the limit (bushy under depth limits, stringy under size limits) [FG §11.3.2 pp. 104–105]. Setting B instead retries the operation with new parents and points (up to 20 times), one of the Field Guide's fixes; only if all tries fail does it copy a tournament winner, a fallback the reader should note.

5. **Transfer / method choice.** You need a formula for 3 known inputs and you already know the answer is a straight line plus a sine term. GP, or something else?
   *Answer:* If the model form is known, fit its coefficients directly (ordinary regression or a fixed-length optimiser). The Field Guide lists "finding the size and shape of the solution is a major part of the problem" as a sign GP fits, and says fixed-size methods may be more efficient when the form is known [FG §12.1]. GP-style symbolic regression earns its cost when the structure is unknown; even then, SRBench shows methods differ a lot by task and noise level [lacava §5].

## Chinese terminology

| English | Chinese |
|---|---|
| genetic programming (GP) | 遗传编程 |
| evolutionary computation | 进化计算 |
| genetic algorithm | 遗传算法 |
| population / individual | 种群 / 个体 |
| fitness / fitness case | 适应度 / 适应度样例 |
| syntax tree / expression tree | 语法树 / 表达式树 |
| prefix notation | 前缀表示 |
| primitive set | 原语集 |
| function set / terminal set | 函数集 / 终端集 |
| terminal (leaf) | 终端（叶节点） |
| arity | 元数（参数个数） |
| ephemeral random constant | 临时随机常数 |
| closure / type consistency / evaluation safety | 封闭性 / 类型一致性 / 求值安全性 |
| sufficiency | 充分性 |
| protected division | 保护除法 |
| full method / grow method | 满树法 / 生长法 |
| ramped half-and-half | 斜坡半满法（ramped half-and-half） |
| tournament selection | 锦标赛选择 |
| subtree crossover | 子树交叉 |
| subtree mutation / point mutation | 子树变异 / 点变异 |
| reproduction (copy) | 复制 |
| operator rate | 算子概率 |
| preparatory steps | 准备步骤 |
| symbolic regression | 符号回归 |
| bloat | 程序膨胀 |
| inactive code | 无效代码（非活跃代码） |
| size limit / depth limit | 规模上限 / 深度上限 |
| parsimony pressure / parsimony coefficient | 简约压力 / 简约系数 |
| covariant parsimony pressure | 协方差简约压力 |
| size-fair crossover | 规模公平交叉 |
| hoist mutation / shrink mutation | 提升变异 / 收缩变异 |
| over-fitting | 过拟合 |
| interpretability | 可解释性 |
| human-competitive | 人类竞争性（结果） |
| ground truth | 真实模型（基准答案） |
| coefficient of determination R² | 决定系数 R² |
| elitism | 精英保留 |

## Outline of the six sections

1. **intuition** — Plain summary: GP breeds computer programs instead of tuning numbers; programs are trees of operations and inputs; children are made by swapping or replacing branches, and better-scoring programs breed more. Example first: the Field Guide's x²+x+1 run (claims 22–23), then the tree picture (claim 4). One sentence placing GP under `evolutionary-computation` (inline code) and contrasting with `genetic-algorithms` (fixed-length strings). Link `program-synthesis` for other ways to obtain programs.
2. **theory** — Primitive set, closure, sufficiency (claims 4, 16–18); initialisation with Equation 2 (claims 7–9); tournament selection (claim 10); subtree crossover with 90/10, mutations, rates (claims 11–14); the five preparatory steps and parameter folklore (claims 15, 19–20). Symbolic regression and Equation 1 (claim 21), linking `scientific-discovery` rather than re-explaining equation discovery. Bloat: definition, explanations, size evolution equation (Equation 5) (claims 26–30).
3. **implementation** — The example: setup, the three settings, the disclosures (target changed after a first run; elitism; retry fallback; protected division detail), then the numbers and readings above.
4. **limitations** — No guarantee (claim 1); bloat costs and theory not unified as of 2008 (claim 27); limit side effects (claim 31); parsimony coefficient hard to set (claim 33); grow-method bias from set sizes (claim 9); over-fitting (claim 35, example seed 10); interpretability is not guaranteed by small size (claim 39); toy results are not benchmarks.
5. **exercises** — the five above.
6. **research** — Bloat control families (claims 31–34); SRBench scope and findings with their caveats (claims 36–42); where GP has done well (claim 24) and human-competitive results (claim 25, optional). Link `interpretable-models`, `regularization`, `neural-architecture-search`, `code-generation`; siblings `evolution-strategies`, `neuroevolution` as inline code.

## Pitfalls for the writer

- Koza (1992) was not read. Always write "Koza (1992), as the Field Guide reports" (or SRBench) — never cite Koza as a read source.
- The Field Guide is from 2008: "no unified theory of bloat" is the 2008 state; do not present it as current.
- Do not call "symbolic regression" an alias of this article (it belongs to `scientific-discovery`); link that article.
- SRBench is an arXiv v1 preprint ("under review"); do not name a venue. Its numbers (53%, 27%, 14/7/252, budgets) are for their protocol only. Do not claim a rank for gplearn beyond what claim 41 says.
- The 90/10 node choice, ramped half-and-half and closure are all "proposed/required by Koza (1992)" per the Field Guide — attribute, do not generalise to "all GP systems".
- The parameter settings in claim 20 are folklore the authors explicitly hedge; keep "commonly", "typically", "as a rule".
- The example's A/B/C comparison is one toy with six seeds; B and C failed on some seeds. Do not say limits or parsimony "always" work, and do not generalise the 0.02 coefficient.
- Disclose in the article text that the target was changed after a first attempt (see Worked example).
- The parsimony formula in the Field Guide subtracts from a fitness to maximise; the example adds a penalty to an error to minimise — same idea, say so.

## Checker corrections (independent check, 2026-12-10)

- Exercise 3 / worked example: 354.2 is the mean population size of setting A with seed 10 at generation 30, not the size of the best program; the example does not print that program's size. The article now says "a run whose population averaged 354.2 nodes".
- Claim 21: the sentence that symbolic regression was one of the earliest GP applications (Koza 1992) is on Field Guide p. 114 (the §12.2 span pp. 113–116 is unchanged).
- Claim 24: §12.1 lists seven properties, introduced as "some or all of" and hedged as what "appears" from researchers' experience; the seventh omitted above is that conventional mathematical analysis does not or cannot give analytic solutions. The list applies to GP and other evolutionary computation methods.
- Claim 25: Koza's rule is that a result is human-competitive if it satisfies at least one of the eight criteria.
- Claim 38: the noise levels 0, 0.001, 0.01, 0.1 apply only to the ground-truth problems; the 1.29M core hours are for the black-box problems and the 436.8K for the ground-truth problems (Table 2).
- Claim 40: the 1–3 orders-of-magnitude size comparison is for the top five SR methods (aside from SBP-GP) against the ensemble tree-based methods.
