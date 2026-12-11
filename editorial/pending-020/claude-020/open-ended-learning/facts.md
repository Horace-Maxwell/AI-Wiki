# open-ended-learning — fact sheet (batch 020, research only; prose to be written by Gemini from this file)

## Proposed metadata

- **Title (en):** Open-ended learning: novelty search, POET and XLand
- **Title (zh):** 开放式学习：新颖性搜索、POET 与 XLand
- **Description (en):** Systems that keep producing new tasks or new solutions instead of optimising one fixed objective: what "open-ended" means (continual novelty; novel and learnable to an observer), and three systems that try it — novelty search, POET's paired environments and agents, and XLand's dynamically generated tasks — with the limits their authors report.
- **Description (zh):** 不去优化一个固定目标、而是不断产生新任务或新解的系统：“开放式”是什么意思（持续产生新颖性；对观察者而言既新颖又可学习），以及三个尝试这样做的系统——新颖性搜索、POET 中成对演化的环境与智能体、XLand 中动态生成的任务——还有作者自己报告的局限。
- **Kind:** `concept`. **Level:** `intermediate`.
- **Fact cutoff:** nothing after 2026-09-04. Sources date from 2011 to 2024. Do not describe later systems, versions or results.

## Scope

**This article answers:** what "open-ended" means in AI (no agreed definition; two definitions given by their authors: Lehman & Stanley's continual production of novelty, and Hughes et al.'s observer-relative "novel and learnable"); why a fixed objective can mislead search (deception, stepping stones); three mechanisms that keep generating novelty — novelty search (reward behaviour that differs from what has been seen), POET (generate environments and agents together, admit only not-too-hard/not-too-easy environments, transfer agents between environments) and XLand (a vast procedurally generated task space, tasks filtered by the agent's own current performance, an evaluation metric that is itself updated); how such systems are evaluated and why that is hard; the limits the authors report; and the 2024 position that open-endedness is essential for superhuman AI, with its safety concerns, attributed.

**Neighbouring topics (do not duplicate; link):**
- Published, link: [Curriculum learning](/en/wiki/curriculum-learning/) (POET and XLand build curricula automatically; a hand-made curriculum is POET's control), [Exploration and exploitation](/en/wiki/exploration-exploitation/) (novelty as an exploration signal), [Self-play](/en/wiki/self-play/) (Hughes et al. call AlphaGo-style self-play open-ended but narrow; POET's introduction relates self-play to coevolution), [Multi-agent RL](/en/wiki/multi-agent-rl/) (XLand is multi-player), [Population-based training](/en/wiki/population-based-training/) (used inside XLand), [AlphaZero](/en/wiki/alphazero/) (self-play family; mention only), [Hill climbing](/en/wiki/hill-climbing/) and [Local search](/en/wiki/local-search/) (why a greedy objective gets stuck in a local optimum), [Generalization](/en/wiki/generalization/), [Transfer learning](/en/wiki/transfer-learning/) (POET's transfer and XLand's finetuning), [World models](/en/wiki/world-models/) (Hughes et al. name learned world models as one path; mention only), [Locomotion](/en/wiki/locomotion/) (the biped tasks).
- Batch-020 siblings, inline code only (not yet published): `neuroevolution` (owns NEAT and the general novelty-search-in-neuroevolution account; do NOT re-explain NEAT), `evolutionary-computation`, `evolution-strategies` (POET's optimiser is ES; name only), `meta-learning`, `continual-learning`, `artificial-general-intelligence` (Levels of AGI, ASI; Hughes et al. cite Morris et al. for ASI), `ai-open-problems`, `reward-hacking` (specification gaming), `alignment-problem`.

## Sources actually read (fetched 2026-12-06 with plain curl from arXiv and an author-manuscript copy; PDFs read as pdftotext output)

| ID | Full reference and URL | What was read |
|---|---|---|
| `lehman-stanley-novelty-2011-scoped-020` (reused unchanged from `neuroevolution`) | J. Lehman, K. O. Stanley, "Abandoning Objectives: Evolution through the Search for Novelty Alone", Evolutionary Computation 19(2):189–223, 2011; authors' manuscript (39 pp., own page numbers). https://www.cs.swarthmore.edu/~meeden/cs81/f17/papers/lehman_ecj11.pdf | Abstract; §2.3 (pp. 8–9); §3 (pp. 11–12); §4 (pp. 12–14); §5 (pp. 14–16); §6 incl. 6.2–6.3 (pp. 16–19); §8 opening (p. 26); §9.1, 9.2, 9.4 (pp. 27–30); §10 (p. 31). Manuscript page numbers, not journal pages. |
| `wang-poet-2019-scoped-020` (new) | R. Wang, J. Lehman, J. Clune, K. O. Stanley, "Paired Open-Ended Trailblazer (POET): Endlessly Generating Increasingly Complex and Diverse Learning Environments and Their Solutions", arXiv:1901.01753v3 (21 Feb 2019; v1 7 Jan 2019). https://arxiv.org/abs/1901.01753v3 | Abstract, §1, §3 with Algorithm 2 (pp. 6–8), §4.1–4.3 (pp. 8–18), opening of §5 (pp. 18–19). |
| `xland-open-ended-learning-2021-scoped-020` (new) | Open Ended Learning Team et al. (DeepMind), "Open-Ended Learning Leads to Generally Capable Agents", arXiv:2107.12808v2 (31 Jul 2021; v1 27 Jul 2021). https://arxiv.org/abs/2107.12808v2 | Abstract, §1, §2 opening and §2.1, §4 (pp. 10–13), §5.2–5.4 (pp. 15–18), §6.1–6.3.1 (pp. 19–21), §6.4.4–6.5 (p. 28), §8. |
| `hughes-open-endedness-asi-2024-scoped-020` (new) | E. Hughes, M. Dennis, J. Parker-Holder, F. Behbahani, A. Mavalankar, Y. Shi, T. Schaul, T. Rocktäschel, "Open-Endedness is Essential for Artificial Superhuman Intelligence", ICML 2024 (PMLR 235), arXiv:2406.04268v1 (6 Jun 2024). https://arxiv.org/abs/2406.04268v1 | Main text pp. 1–9 (§1–§5). Not the appendices. |

Not read and not cited: Stanley & Lehman's book "Why Greatness Cannot Be Planned" (2015), Soros & Stanley (2014), Sigaud et al. (2023), MAP-Elites, minimal criterion coevolution (MCC), Enhanced POET, AdA (Bauer et al. 2023), XLand2, PAIRED/unsupervised environment design papers, Voyager, FunSearch, Tierra/PolyWorld/Geb originals. Anything about them must be phrased "as described by Lehman & Stanley / Wang et al. / Hughes et al.".

## Key claims (each with locator)

### A. What "open-ended" means (definitions as the authors give them)
1. Lehman & Stanley (2011) report that in artificial life a precise definition of open-ended evolution "is not uniformly accepted"; the general intuition, which they quote from Maley (1999), is a system that keeps creating individuals of greater complexity and diversity than the initial ones. [lehman-stanley ms pp. 8–9 §2.3]
2. They describe artificial-life worlds such as Tierra, PolyWorld and Geb as having no objective beyond survival and reproduction, and say such systems eventually struggle to keep producing novelty (as they report from the literature). [ms p. 9 §2.3]
3. Lehman & Stanley propose a simpler, fitness-agnostic view: open-endedness "can be defined simply as the continual production of novelty"; they acknowledge this contrasts with the more commonly accepted notion of prolonged production of adaptive traits. [ms p. 9 §2.3; p. 29 §9.2]
4. Hughes et al. (ICML 2024) define: from the perspective of an observer, a system is open-ended if and only if the sequence of artifacts it produces is both **novel** and **learnable**. The observer has a statistical model that predicts future artifacts from past ones and a loss that measures prediction quality. [hughes §2.1 pp. 2–3]
5. In their definition, **novelty** means artifacts keep becoming less predictable for the observer's model at any fixed time (there is always a less predictable artifact further in the future); **learnability** means conditioning on a longer history makes artifacts more predictable. [hughes §2.1 p. 3; equations below]
6. Their two counter-examples: a TV showing uniform random noise is learnable but stops being novel once the observer has modelled the noise; a TV whose channel is switched at random is novel but not learnable, because past channels do not predict the next. [hughes §2.1 p. 3]
7. Open-endedness is observer-dependent in their account (Fig. 1: aircraft designs that a mouse cannot learn from, a human aerospace student finds novel and learnable, and a superintelligent alien finds unsurprising). The loss must be fixed in advance without knowledge of the system. Interestingness is represented by the observer's choice of loss. [hughes Fig. 1 p. 2; §2.1 p. 3; footnote 2 p. 4]
8. They add a time horizon τ: a system is "finitely open-ended" if it is open-ended only up to τ, "infinitely open-ended" if for any τ. Their example: an agent trained with an automatic curriculum (AdA) is, by their reading of Bauer et al. 2023, finitely open-ended with a horizon of about one month, because novelty plateaus. [hughes §2.3 p. 4] — attribute; AdA was not read.

### B. Why a fixed objective can mislead: deception and stepping stones (Lehman & Stanley 2011)
9. In evolutionary computation the fitness function usually measures progress toward an objective; Lehman & Stanley argue that through **deception** such objectives "may actually prevent the objective from being reached" by directing search toward dead ends. [ms p. 1 abstract]
10. Their diagnosis: the objective does not reward the intermediate **stepping stones** that lead to it, and the more ambitious the objective, the harder it is to identify them in advance. [ms p. 11 §3; p. 28 §9.1]
11. **Novelty search** replaces the fitness function with a novelty metric and rewards any behaviour significantly different from what has been found before; it ignores the objective even in an objective-based problem. [ms p. 1 abstract; p. 11 §3; pp. 12–13 §4]
12. Novelty is measured in a **behaviour space** that must be designed for the domain, like a fitness function; the novelty (sparseness) of a behaviour is the mean distance to its k nearest neighbours among the current population and a permanent **archive** of past individuals that were novel enough (above a threshold ρ_min) when they appeared. [ms pp. 12–13 §4, Eq. 1]
13. Why it is not exhaustive search, in their argument: many genomes collapse to the same behaviour (e.g. a robot characterised only by where it ends), and domain constraints (walls, physics, body) limit the behaviours that can exist. The archive prevents the backtracking a random walk would do. Combined with NEAT, which grows networks over time, simple behaviours tend to be found before complex ones. [ms pp. 11–14 §§3–4]
14. They state novelty search is best suited to domains with deceptive fitness landscapes, intuitive behaviour characterisations and domain constraints on possible behaviours. [ms p. 14 §4]
15. Maze experiment design: a simulated robot controlled by a neural network evolved with NEAT; fitness = a bias minus the robot's distance to the goal at the end; behaviour = ending position; novelty metric = squared Euclidean distance between ending positions; NEAT settings identical for both methods; a third condition assigns random fitness (random selection). [ms pp. 14–16 §5]
16. Results: medium maze — novelty search 18,274 evaluations on average (sd 20,447) vs 56,334 (sd 48,705) for fitness-based NEAT, 40 runs, p < 0.001; random selection solved 21 of 40 runs. Hard maze — fitness-based NEAT 3 of 40 runs, random selection 4 of 40, novelty search 39 of 40 (35,109 evaluations on average when successful). [ms pp. 16–17 §6]
17. Capping the archive at 250 entries (a queue, same size as the population) still solved the hard maze in 40 of 40 runs (38,324 evaluations on average), not significantly different. [ms pp. 17–18 §6.2]
18. Limit 1 — unconstrained behaviour space: in an "unenclosed" version of the hard maze with two walls removed, novelty search solved it 5 times in 100 runs vs 2 in 100 for fitness-based NEAT, not significantly different; they conclude constraining the behaviour space matters for novelty search in some domains, while fitness fares no better. [ms pp. 18–19 §6.3]
19. Biped walking (50 runs): novelty search controllers travelled 4.04 m on average (sd 2.57) vs 2.88 m (sd 1.04) for fitness-based search (p < 0.01); best gaits 13.7 m vs 6.8 m. [ms p. 26 §8]
20. Limit 2 — no optimisation pressure: once a solution is found, novelty search has no bias to refine it; they suggest optimising its results with the objective afterwards or treating novelty and fitness as two objectives (citing Mouret 2009). Pattern classification lacks the domain constraints of control tasks. They warn against reading their results as "novelty search is better"; their lesson is that search can be guided by information other than objectives. [ms pp. 27–29 §9.1]
21. Limit 3 — interestingness: in the maze, novelty search can continue after the goal by ending in slightly different places, which they call underwhelming; "functional complexity alone is not interesting", and the gap to interesting complexity is a future direction. [ms p. 30 §9.4]

### C. POET: generating problems and solutions together (Wang et al. 2019)
22. POET's question: can an algorithm generate the problems at the same time as it solves them, building its own diverse, expanding curricula in which solutions to some problems become stepping stones for others? [poet abstract, §1 pp. 1–3]
23. Mechanism: POET keeps a population of **environment–agent pairs**, starting from one flat, simple environment and a random agent. Each iteration it (1) creates new environments by mutating the parameter vectors of active ones, (2) optimises each agent in its paired environment (here one step of evolution strategies), and (3) periodically tries **transferring** agents between environments, replacing an incumbent if the transferred agent does better. [poet §3 pp. 6–8, Algorithm 2]
24. New environments are admitted only if parent agents have made enough progress and the child is neither too hard nor too easy for current agents; among candidates, the most novel get priority; the active population is capped and the oldest environments are removed first. [poet §3 p. 7]
25. Concrete settings in their bipedal-walker domain (a modified OpenAI Gym "Bipedal Walker Hardcore"; obstacles: stump height, gap width, step height, step number, surface roughness): falling gives −100; an episode lasts at most 2,000 steps; an environment counts as solved when the agent reaches the end with a score of at least 230; a parent may reproduce once its agent scores at least 200; a child is kept only if 50 ≤ E_child(θ_child) ≤ 300 (the "minimal criterion"); up to 512 children per reproduction step. [poet §4.1–4.2 pp. 8–10]
26. Control 1 — direct optimisation: for five POET-generated environments, ES run five times from scratch for up to 16,000 ES steps reached maximum scores of 17.9, 39.6, 13.6, 24.0 and 19.2, far below 230; the agents learned to move forward and then freeze before obstacles to avoid the fall penalty. [poet §4.3 pp. 10–11]
27. Because each POET environment is unique, there is only one POET score per environment; the authors use single-sample t-tests (p < 0.01) and note that statistical comparison is hard for algorithms that do not target a preconceived goal. [poet §4.3 p. 13]
28. Control 2 — a hand-designed direct-path curriculum toward each POET target, given the same number of ES steps POET spent: it often (not always) reached "challenging" targets but failed at "very challenging" and "extremely challenging" ones. Each POET run: up to 25,200 iterations with 20 active environments, about 10 days on 256 CPU cores; mean iterations to solve 638 ± 133, 1,180 ± 343 and 2,178 ± 368 for the three difficulty levels. [poet §4.3 pp. 13–16, Table 2]
29. Transfer: in one example an agent on flat ground learned a crouching gait (a local optimum); after a child environment with stumps taught a standing gait, transferring it back raised the flat-ground score after 3,000 iterations from 309 to 349. Across three runs, 18,894, 19,014 and 18,798 transfer ("replacement") attempts were made, of which 53.62 %, 49.26 % and 48.89 % succeeded. With transfer disabled, no "extremely challenging" environment was solved, and coverage of the environment space was significantly lower. [poet §4.3 pp. 16–18, Fig. 8 p. 19]
30. Limits they state: the environment encoding is bounded (maximum gap width, stump height), so difficulty can eventually "max out"; the agent's body is fixed; they propose richer encodings (CPPNs) and note any RL algorithm could replace ES. [poet §5 pp. 18–19]

### D. XLand: open-ended task generation for a single generally capable agent (DeepMind 2021)
31. XLand is a 3-D environment space of procedurally generated worlds and multi-player games (competitive, cooperative and mixed); a task is a world, a game (one goal per player) and the policies of the co-players; reward is 1 at each step where the player's goal is satisfied; episodes last 900 steps. [xland abstract; §2 pp. 3–5]
32. The authors say "general capability is not strictly defined" and give desiderata: fail catastrophically on as few tasks as possible, be competent on as many as possible, prefer broad over narrow ability. Averaging returns would hide failures and the worst case gives no learning signal. [xland §4–4.1 pp. 10–11]
33. Their metric: normalise each task's score by the best mixture (Nash equilibrium) of known agents for that game, then describe an agent by 51 numbers — the normalised score at each percentile from 0 to 50; agent A is better than B only if it is at least as good at every percentile and strictly better at one (Pareto dominance). Because the normalisers improve as better agents appear, this gives an iterative notion of improvement rather than a fixed objective. [xland §4.1 pp. 10–11]
34. Evaluation: a test set of 1,678 world–game pairs with 7 co-players (11,746 tasks) and 42 hand-authored tasks (e.g. Capture the Flag, Hide and Seek), all held out from training. [xland §4.2–4.3 pp. 12–13]
35. **Dynamic task generation:** proposed training tasks are kept only if the agent does not already score high, the agent beats a random-action control policy with high probability, and the control policy itself does not score well — i.e. not too easy, not too hard, not trivially rewarding; population based training adjusts these thresholds; generations of agents are trained by distilling from the previous best agent, and early generations use a "self reward-play" objective to encourage exploration. [xland §5.2–5.3 pp. 15–17]
36. The authors call the combined process "potentially open-ended", limited by the expressivity of the environment space and of the agent's network. [xland §5.4]
37. Results (test set): five generations; the final agent reached 95 % participation (some reward), a 10th-percentile normalised score of 82 % and a median of 112 %; the authors report it participated in every test task a human could solve, the rest being impossible. Each agent trained on 8 TPUv3s at about 50,000 steps per second. [xland §6.1–6.3.1 pp. 19–21]
38. Ablation (third-generation-like setup, 10th-percentile score): replacing PBT with a sweep cost about 20 %; additionally replacing their GOAT architecture cost about another 30 %; removing dynamic task generation (other aspects kept) cost about 65 %. [xland §6.2.2 p. 21] — report as worded; the baseline of the 65 % figure is the full method as they phrase it.
39. Failures they report: tasks with inescapable chasms (agents fall in), tasks needing several ramps, and a "following" task that would require manipulating the co-player (they say the agent lacks the theory of mind for it). [xland §6.4.5 p. 28]
40. Finetuning for 100 million steps (about 30 minutes) on hand-authored tasks improved reward by 340 % on average over zero-shot; against a loose upper bound, training from scratch reached at least 9 %, zero-shot 39 %, finetuned 77 %. [xland §6.5 p. 28]

### E. The 2024 position paper (Hughes et al.) — attribute as their position
41. Position: open-endedness is an essential property of any artificial superhuman intelligence (ASI, citing Morris et al. for the term); the authors argue the ingredients to achieve it "with respect to a human observer" are now in place, through foundation models. [hughes abstract; §1]
42. Their examples: AlphaGo is open-ended to human experts but narrow; POET is open-ended until it plateaus "once the agent can solve all possible terrains"; contemporary foundation models trained on fixed datasets are, by their definition, not open-ended for an observer who can model the training data. [hughes §2.4 pp. 4–5]
43. They believe improving foundation models by scaling passive data alone "will soon plateau" and sketch four paths: reinforcement learning, self-improvement, task generation (the "problem problem"), and evolutionary algorithms with foundation models as mutation/selection operators. [hughes §3 pp. 6–7] — their belief, not a finding.
44. Safety concerns they list: dual-use creations and agency (goal misgeneralisation, specification gaming); humans must be able to understand the artifacts — otherwise the system is no longer learnable for them, hence no longer open-ended for them; how to guide a system without a fixed objective; society adapting; emergent risks when open-ended systems interact. [hughes §4 pp. 8–9]

## Equations (same in both languages)

$$\rho(x)=\frac{1}{k}\sum_{i=1}^{k}\operatorname{dist}(x,\mu_i)$$
Lehman & Stanley's sparseness (novelty) score (ms Eq. 1; the manuscript prints the sum index starting at 0 — write it as the mean over the k nearest neighbours, as here). $x$ a behaviour; $\mu_i$ its $i$-th nearest neighbour among the current population and the archive; dist a domain-specific behaviour distance. Plain reading: a behaviour is novel if the closest things already seen are far away.

$$\forall t,\ \forall T>t,\ \exists T'>T:\ \mathbb{E}\big[\ell(t,T')\big]>\mathbb{E}\big[\ell(t,T)\big]$$
$$\forall T,\ \forall t<T,\ \forall t'\ \text{with}\ t<t'<T:\ \mathbb{E}\big[\ell(t',T)\big]<\mathbb{E}\big[\ell(t,T)\big]$$
Hughes et al.'s novelty (first) and learnability (second) conditions (§2.1). $\ell(t,T)$ is the observer's loss when predicting artifact $X_T$ with a model trained on artifacts up to time $t$; the expectation is over randomness in the artifacts. Plain reading: novelty — later artifacts keep surprising a model frozen at time $t$; learnability — a model that has seen more history predicts a given artifact better.

$$50\le E_{\text{child}}(\theta_{\text{child}})\le 300$$
POET's minimal criterion for admitting a new environment (§4.2): the score of the agent paired with the child environment must lie between 50 and 300. Plain reading: keep a new obstacle course only if current agents find it neither hopeless nor trivial (230 counts as solved).

## Worked example (example.py; synthetic, deterministic, about 3 s)

A toy **deceptive grid maze**, not a replication of any paper. The 15 × 15 maze has a cup-shaped wall around the start: the wall in front of the start is close to the goal, and the only way out is backwards through the open side of the cup, which takes the walker *farther* from the goal first. A "genome" is a fixed list of 40 moves (up/down/left/right; moves into walls are ignored); its "behaviour" is the cell where it ends. Population 50, truncation selection (parents drawn from the top 10), each move mutated with probability 0.05. Three selection scores, everything else identical: **objective** (negative distance to the goal), **novelty** (mean distance to the 10 nearest end cells among the population and an archive; 2 random members are added to the archive each generation), **random** (random scores). 20 runs per method, 200 generations (10,000 evaluations per run). A second maze adds an empty 15 × 30 area behind the start (in the spirit of Lehman & Stanley's unenclosed maze, not the same).

Printed output (quote exactly):
- Distance to goal (the objective) from: start 9.0 | dead end in front of the wall 4.0 | outside the cup mouth 12.5 | gap above the wall 6.7. → the way out of the cup first scores *worse* than the start (12.5 vs 9.0) while the dead end scores best (4.0): the objective is deceptive by construction.
- Enclosed maze 15×15: free cells 200, budget 10000 evaluations per run, 20 runs.
  - objective: reached goal 4/20, mean evaluations when reached 4788, mean distinct end cells 87.3, archive size 0
  - novelty: reached goal 13/20, mean evaluations when reached 5085, mean distinct end cells 185.1, archive size 400
  - random: reached goal 0/20, mean distinct end cells 127.5
- Same maze plus an open 15×30 area behind the start: free cells 650.
  - objective: 1/20 (mean 5300 evaluations when reached), 83.6 distinct end cells
  - novelty: 3/20 (mean 5483 when reached), 447.1 distinct end cells, archive size 400
- Points the prose can make: novelty search reached the goal in more runs in the enclosed toy (13 vs 4 of 20) and visited far more distinct end cells (185.1 of 200 free cells vs 87.3); random selection never reached the goal, so novelty search is not just random drift here; when an empty region is added, novelty search spends its budget covering it (447.1 distinct end cells) and success drops to 3/20 — echoing, not reproducing, Lehman & Stanley's unenclosed-maze limit (claim 18). With 20 runs these are rough counts.

**Example design history — the article must disclose this (batch rule).** The seeds (100, 101, 102 for the three methods) were fixed in the first version and never changed. The maze and budget were changed after seeing results, until the objective was actually deceptive: (1) a 21 × 21 maze with one straight wall, 120 generations, 20 runs: no method reached the goal; (2) a 15 × 15 maze with one straight wall, 100 generations, 30 runs: objective 18/30, novelty 22/30 (not deceptive enough); (3) arms added to make a cup with the start outside it: objective 25/30, novelty 18/30; (4) start moved inside the cup: objective 4/30, novelty 8/30 at 5,000 evaluations; (5) budget doubled to 200 generations and runs cut to 20 to keep the run time under 5 s: objective 4/20, novelty 16/20; (6) two speed-only rewrites of the novelty computation and the walker simulation changed tie-breaking, giving the printed 13/20, and the random baseline was dropped from the open-area maze to save time. Say plainly in the article: "the maze was redesigned until the objective was deceptive; the numbers show what deception does in this toy, not how often novelty search wins in general."

Differences from Lehman & Stanley to state: no neural networks or NEAT (fixed move lists), archive filled with 2 random members per generation instead of a novelty threshold, Euclidean instead of squared Euclidean distance, a grid instead of continuous space, 20 runs.

## Exercises (with answers)

1. **Understanding.** Why can an objective function prevent a search from reaching the objective? Answer: the fitness landscape can be deceptive — points that score well (a dead end next to the goal) are local optima, while the path to the goal passes through points that score worse; the objective does not reward the stepping stones (claims 9–10). In the toy, leaving the cup raises the distance from 9.0 to 12.5, so selection on distance pushes walkers into the dead end at 4.0.
2. **Hand calculation (sparseness).** A behaviour x = (0, 0) has neighbours at (1, 0), (0, 2), (3, 4) and (6, 8). Compute ρ(x) with k = 3, and compare with y = (5, 5) whose three nearest neighbours are at distances 2, 3 and 3. Answer: distances from x are 1, 2, 5, 10; the three nearest give (1 + 2 + 5)/3 = 8/3 ≈ 2.67. For y: (2 + 3 + 3)/3 = 8/3 ≈ 2.67 as well — a tie, so novelty alone does not prefer either; adding the fourth neighbour (k = 4) gives x (1+2+5+10)/4 = 4.5.
3. **Boundary / counterexample.** Is a television showing random static open-ended under Hughes et al.'s definition? What about one whose channel is switched at random? Answer: static is learnable (the observer can model uniform noise) but loses novelty once modelled; random channel switching is novel but not learnable because past channels do not predict the next. Neither is open-ended — both conditions are needed (claim 6).
4. **Evidence judgment.** A team reports "our open-ended system solved 30 environments that direct training could not". What would POET's authors have needed to check before such a claim? Answer: run direct optimisation from scratch on the same environments with a fair budget (POET used five ES runs of up to 16,000 steps); compare with a hand-made direct-path curriculum given the same number of optimisation steps; note that each generated environment yields only one score for the open-ended method, so tests such as single-sample t-tests and their assumptions must be stated; and run an ablation (e.g. without transfer) to show which component matters (claims 26–29).
5. **Transfer / method choice.** You want a robot-arm controller that is good at many tasks, and you can generate tasks procedurally. Which ideas from XLand and POET apply, and what would you measure? Answer: filter generated tasks by the current agent's performance (not too easy, not too hard, not trivially rewarding — XLand's three criteria; POET's 50–300 minimal criterion); keep a population and try transferring policies between tasks (POET); evaluate on held-out tasks with a multi-number summary such as normalised score percentiles and participation, not an average that hides failures (XLand §4); also report the limits: bounded task encodings can "max out" (POET §5), and hand-authored probes reveal failures the averages hide (XLand §6.4.5).
6. **Boundary.** When would you not expect novelty search to help? Answer: when the behaviour space is unconstrained, so meaningless variation looks novel (unenclosed maze 5/100 vs 2/100; in the toy, 3/20 with the open area), when a good behaviour descriptor is hard to define (e.g. pattern classification, per Lehman & Stanley), and when precise optimisation is needed after a solution is found — then refine with the objective or combine novelty and fitness (claims 18, 20).

## Chinese terminology

| English | Chinese |
|---|---|
| open-ended learning | 开放式学习 |
| open-endedness | 开放性 |
| open-ended evolution | 开放式演化 |
| objective / fitness function | 目标 / 适应度函数 |
| deception, deceptive objective | 欺骗性、欺骗性目标 |
| stepping stone | 垫脚石 |
| local optimum / dead end | 局部最优 / 死胡同 |
| novelty search | 新颖性搜索 (as in `neuroevolution`) |
| behaviour space / behaviour characterisation | 行为空间 / 行为刻画 |
| novelty metric, sparseness | 新颖性度量、稀疏度 |
| archive | 存档 |
| random selection (baseline) | 随机选择（基线） |
| neuroevolution | 神经进化 |
| evolution strategies (ES) | 进化策略（ES） |
| environment–agent pair | 环境–智能体对 |
| minimal criterion | 最小准则 |
| transfer (POET) | 迁移 |
| direct-path curriculum | 直接路径课程 |
| automatic curriculum | 自动课程 |
| procedurally generated | 程序化生成 |
| co-player | 同场玩家（共同玩家） |
| normalised score percentiles | 归一化得分百分位数 |
| participation | 参与率 |
| Pareto dominance | 帕累托占优 |
| Nash equilibrium | 纳什均衡 |
| dynamic task generation | 动态任务生成 |
| population based training (PBT) | 群体训练（PBT） (as in the published zh article) |
| policy distillation | 策略蒸馏 |
| self reward-play | 自我奖励博弈 |
| zero-shot / finetuning | 零样本 / 微调 |
| observer | 观察者 |
| artifact | 产物 |
| novel / learnable | 新颖的 / 可学习的 |
| finitely / infinitely open-ended | 有限开放 / 无限开放 |
| foundation model | 基础模型 |
| artificial superhuman intelligence (ASI) | 人工超人智能（ASI） |
| specification gaming / goal misgeneralisation | 规范博弈 / 目标错误泛化 |

## Article outline (six sections, same anchors in both languages)

1. `intuition` — Plain summary first: most machine learning optimises one fixed goal; open-ended learning instead tries to keep producing new problems or new solutions, the way evolution or science seems to. Hook: a maze where heading straight for the goal leads into a dead end (Lehman & Stanley; and the toy's 9.0 / 4.0 / 12.5 distances). Name the three systems. No agreed definition (claim 1). Link curriculum-learning, exploration-exploitation, hill-climbing.
2. `theory` — (a) Definitions: Lehman & Stanley (claims 1–3) and Hughes et al. with the two inequalities, plain readings, noisy-TV examples, observer and time horizon (4–8). (b) Deception and novelty search: claims 9–14, ρ equation, maze design and results 15–17, biped 19. (c) POET: 22–25 with the minimal-criterion equation, controls and transfer 26–29. (d) XLand: 31–35 (metric in words; three filtering criteria), results 37. Keep "the authors report" language.
3. `implementation` — The toy maze: what a genome and a behaviour are, the three selection scores, the printed table, what it shows; the design-history disclosure and the differences from the paper (mandatory).
4. `limitations` — From the sources: unconstrained behaviour spaces (18) and no optimisation pressure (20); interestingness (21); POET's bounded encoding and fixed body (30) and the statistics problem (27); XLand's "potentially" open-ended, limited by environment space (36), failures (39), large compute (8 TPUv3s per agent; 256 cores for ~10 days per POET run); Hughes et al.'s point that systems plateau when the task space is exhausted (42) and the human-understanding requirement (44). Toy limits (20 runs, redesigned maze).
5. `exercises` — the six above.
6. `research` — Timeline: 2011 novelty search (journal version; the paper says a 2008 conference paper came first); 2019 POET; 2021 XLand; 2024 Hughes et al. position (ICML). Open questions named by the sources: defining behaviour spaces and interestingness (Lehman & Stanley §9.1, §9.4), unbounded encodings (POET §5), measuring progress without a fixed objective (XLand §4; POET's statistics), directing open-ended systems safely (Hughes §4.3, §4.5). Name siblings as inline code: `neuroevolution`, `evolution-strategies`, `meta-learning`, `continual-learning`, `artificial-general-intelligence`, `ai-open-problems`, `reward-hacking`. Link self-play, multi-agent-rl, population-based-training, transfer-learning, world-models, generalization.

## Reference-link definitions (for the writer)

- [ls]: https://www.cs.swarthmore.edu/~meeden/cs81/f17/papers/lehman_ecj11.pdf
- [poet]: https://arxiv.org/abs/1901.01753v3
- [xland]: https://arxiv.org/abs/2107.12808v2
- [hughes]: https://arxiv.org/abs/2406.04268v1

## Pitfalls for the writer

- "Open-ended" has no agreed definition; present Lehman & Stanley's and Hughes et al.'s as *their* definitions. Hughes et al.'s claims about ASI, foundation models and "soon plateau" are a position, not findings.
- Lehman & Stanley explicitly say their results should not be read as "novelty search is better than objectives". Do not write that it is.
- Lehman & Stanley's page numbers are manuscript pages, not journal pages; the novelty metric in their maze is *squared* Euclidean distance (the toy uses Euclidean).
- POET numbers come from one domain (2-D bipedal walker) with a bounded encoding; the "cannot be solved by direct optimisation" claim is about ES from scratch and their direct-path curriculum control under their budgets.
- XLand percentages (95 %, 82 %, 112 %) are normalised scores on their own test set, normalised by their own agents; a median above 100 % means better than the normalising Nash mixture, not "superhuman". Do not call the agent "general" without their qualifiers. The ablation figures are approximate ("∼") and on a third-generation-like setup.
- AdA, XLand2 and the "about one month" plateau are Hughes et al.'s description of work not read here; attribute.
- The toy example's maze was redesigned after seeing results; say so next to the numbers. 13/20 vs 4/20 is a toy count from 20 runs.
- Do not explain NEAT or evolution strategies in detail; name `neuroevolution` and `evolution-strategies`.
- No forecasts about when open-ended systems or ASI will arrive.

## Checker corrections (independent check, 2026-12-10)

- Claim 13: the archive *mitigates* (reduces) the backtracking a random walk would do (ms p. 14); it does not prevent it.
- Claim 29: the flat-ground example is a comparison, not a rise. Given 3,000 iterations, the agent with the original crouching gait reaches 309 and the agent with the transferred standing gait reaches 349 (pp. 17–18). The 18,894 / 19,014 / 18,798 figures are "replacement attempts", each covering a group of incoming transfer attempts (p. 18).
- Claim 32: the worst-case score gives no learning signal only if some tasks are impossible or extremely hard (p. 10).
- Claim 33: the normaliser that improves as better agents appear is the validation-set metric used to guide training; all results in §6 are reported on the test set with a fixed set of co-player policies (p. 16).
- Claim 38: the 65 % figure is for removing dynamic task generation "whilst keeping other aspects constant" (p. 21).
- Claim 41: Hughes et al.'s position is that open-endedness is essential to artificial *superhuman* intelligence (ASI); they do not make that claim about AGI. AlphaZero is not named in the paper (it names AlphaGo).
- Claim 42: Hughes et al. state that POET "will plateau once the agent can solve all possible terrains" (p. 5); this is about POET, not "systems like POET".
- The Gemini draft cited the 95 % / 82 % / 112 % results at pp. 19–21; they are on PDF p. 20 (setup p. 19, coverage p. 22). The 9 % / 39 % / 77 % finetuning figures continue onto p. 29.
