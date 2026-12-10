# artificial-general-intelligence — fact sheet (batch 020, research only; prose to be written by Gemini from this file)

## Proposed metadata

- **Title (en):** Defining and evaluating general intelligence: universal intelligence, skill-acquisition efficiency and levels of AGI
- **Title (zh):** 通用人工智能的定义与评估：普适智能、技能获取效率与 AGI 等级
- **Description (en):** What people mean by "artificial general intelligence", why the term has no agreed definition, and three attempts to make it measurable: Legg and Hutter's universal intelligence, Chollet's skill-acquisition efficiency with the ARC benchmark, and the Levels of AGI matrix of performance and generality, with the positions that dispute them.
- **Description (zh):** 人们说“通用人工智能”时指什么，这个词为什么没有公认定义，以及让它可测量的三种尝试：Legg 与 Hutter 的普适智能、Chollet 的技能获取效率与 ARC 基准、按性能与通用性划分的 AGI 等级矩阵，还有对它们的不同意见。
- **Kind:** `concept`. **Level:** `intermediate`.
- **Contested topic (batch-020 rule).** Whether any system "is AGI", when AGI might arrive, and whether the concept is coherent are contested. Every such statement below is attributed to its source and dated. The article does not say whether any real system is or is not AGI, does not forecast, and treats each framework as a proposal by its authors. Nothing after 2026-09-04 (sources date from 2007 to September 2025).

## Scope

**This article answers:** what "AGI" is used to mean (and how the IASR distinguishes it from "general-purpose AI"); the documented history of the term only as Morris et al. state it; three ways to make general intelligence precise — Legg & Hutter's universal intelligence Υ (2007), Chollet's skill-acquisition efficiency and the ARC benchmark (2019), and Morris et al.'s Levels of AGI (performance × generality, plus autonomy levels; 2023–2025); what each framework can and cannot measure; and attributed disagreements (LLMs as already-AGI vs "Emerging AGI"; the "moving goalpost" and "intelligence is not one scale" critique by Narayanan & Kapoor). A synthetic example contrasts skill with skill-acquisition efficiency and shows how a Morris-style rating depends on an unspecified "most tasks" threshold.

**Neighbouring topics (do not duplicate; link):**
- Published, link: [The Turing test and its debates](/en/wiki/turing-test/) — the imitation game; mention only as one case study and link. [The Chinese room](/en/wiki/chinese-room/) — "strong AI" and understanding; link from the "capabilities, not processes" principle. [Dartmouth](/en/wiki/dartmouth/) — 1956 proposal; link when mentioning it. [Deep Blue](/en/wiki/deep-blue/) — used as the narrow-system example by Legg & Hutter and Chollet. [Generalization](/en/wiki/generalization/), [Benchmark design](/en/wiki/benchmark-design/) (construct and ecological validity), [Benchmark contamination](/en/wiki/benchmark-contamination/) (why ARC keeps a private evaluation set), [Program synthesis](/en/wiki/program-synthesis/) (the example's small-prior learner is a tiny program search), [In-context learning](/en/wiki/in-context-learning/), [Intelligent agents](/en/wiki/intelligent-agents/) (agent–environment framework behind Υ), [Reasoning evaluation](/en/wiki/reasoning-evaluation/), [Scaling laws](/en/wiki/scaling-laws/).
- Batch-020 siblings, inline code only (not yet published): `ai-societal-scenarios` (expert forecasts such as HLMI dates belong there), `alignment-problem`, `ai-open-problems`, `meta-learning`, `continual-learning`, `open-ended-learning`, `neurosymbolic-ai`.

## Sources actually read (fetched 2026-12-05 with plain curl; PDFs read as `pdftotext -layout` output)

| ID | Full reference and URL | What was read |
|---|---|---|
| `legg-hutter-universal-intelligence-2007-scoped-020` (new) | S. Legg, M. Hutter, "Universal Intelligence: A Definition of Machine Intelligence", arXiv:0712.3329v1 (20 Dec 2007; IDSIA-10-07; arXiv page: Minds & Machines 17(4):391–444, 2007). https://arxiv.org/abs/0712.3329v1 (PDF sha256 03c6a3e6ed63…) | Abstract, contents; end of §2.6 (informal definition); §3.2 value function, discounting, reward-summable environments (Eqs. 1–2), "space of environments"; §3.3 formal definition; §3.4 (random, Deep Blue, simple learning, very intelligent, AIXI; the alternating-action example only skimmed); §3.5 properties (definition vs test, incomputable, reference machine). Not read: §§2.1–2.5, 2.7, §4, §5, journal version. |
| `chollet-measure-of-intelligence-2019-scoped-020` (new) | F. Chollet, "On the Measure of Intelligence", arXiv:1911.01547v2 (25 Nov 2019; text dated 5 Nov 2019). https://arxiv.org/abs/1911.01547v2 (PDF sha256 773b9ecec3df…) | Abstract, contents; §I.1; opening of §I.2; opening of §II.1.1; opening of §II.2.1 (central definition, problem setup) and the "Defining intelligence" subsection (formulas, schematic, plain-English statement, contrast with AIXI/Universal Intelligence); §III.1.1; §III.1.2 category headings; §III.2. Not read: §I.3, §§II.1.2–II.1.3, full derivations of GD/priors/experience, §§II.2.2–II.3, §§III.1.3–III.1.4, §III.3; later ARC Prize / ARC-AGI documents. |
| `morris-levels-of-agi-2023-scoped-020` (new) | M. R. Morris, J. Sohl-Dickstein, N. Fiedel, T. Warkentin, A. Dafoe, A. Faust, C. Farabet, S. Legg, "Position: Levels of AGI for Operationalizing Progress on the Path to AGI", ICML 2024 (PMLR 235); arXiv:2311.02462v5 (24 Sep 2025; v1 4 Nov 2023). https://arxiv.org/abs/2311.02462v5 (PDF sha256 fe9a2a1b9abc…) | Pages 1–8 in full: abstract, §1, §2 (nine case studies), §3 (six principles), §4 with Table 1 and footnote 3, §5, §6.1, opening of §6.2 with Table 2. Not read: rest of §6.2 onwards, references, appendix. (The PDF's author line spells two names "Wartkentin" and "Farbaret"; the arXiv metadata gives Warkentin and Farabet — use the metadata spelling.) |
| `bengio-international-ai-safety-report-2025-scoped-020` (new; shared with `ai-societal-scenarios`) | International AI Safety Report, January 2025, arXiv:2501.17805v1. https://arxiv.org/abs/2501.17805v1 | For this topic only: Introduction p. 27 (general-purpose AI vs AGI) and Chair's note pp. 11–12 (o3 and the "key abstract reasoning test"; Fig. 0.1 caption lists ARC-AGI). Full reading record in the shared source row. |
| `narayanan-kapoor-normal-technology-2025-scoped-020` (new; shared) | A. Narayanan, S. Kapoor, "AI as Normal Technology", Knight First Amendment Institute, April 2025. https://knightcolumbia.org/content/ai-as-normal-technology | For this topic: Part I "Economic impacts are likely to be gradual" and "Speed limits to progress in AI methods" (AGI definitions, moving goalpost, false summits, Turing test, Dartmouth), opening of Part II (intelligence not one-dimensional; capability and power). Full record in the shared row. |

Not read and not cited: Gubrud (1997), Legg (2008 thesis; 2022), Goertzel (2014), Hutter's AIXI book (2005), Bubeck et al. "Sparks", Agüera y Arcas & Norvig (2023), the OpenAI charter itself, Marcus, Suleyman, Shanahan, Searle (beyond the published chinese-room article), Hernández-Orallo, ARC Prize reports and ARC-AGI-2. Anything about them must be phrased "Morris et al. cite …" / "as quoted by Morris et al.".

## Key claims (each with locator)

### A. What the term means and where it came from
1. The International AI Safety Report (January 2025) says the term AGI "lacks a universal definition"; it is typically used for a potential future AI that equals or surpasses human performance on all or almost all cognitive tasks. The report contrasts it with "general-purpose AI" (AI that can perform or be adapted to a wide variety of tasks), which it says several current systems already are. [iasr p. 27]
2. Morris et al. call AGI an important and sometimes controversial concept, used for an AI system at least as capable as a human at most tasks; they say it maps onto goals, predictions and risks in AI. [morris §1]
3. History of the term, as Morris et al. state it: the original use of "artificial general intelligence" was a 1997 article on military technologies by Mark Gubrud; Legg and Goertzel popularised the term among computer scientists in 2001 (Morris et al. cite Legg 2022 for this), describing a machine able to do the cognitive tasks people can typically do. [morris §2, case studies 3–4] — not independently verified; attribute.
4. Human-level machine intelligence as a goal goes back to the 1956 Dartmouth project, per Morris et al.; Narayanan & Kapoor note the Dartmouth organisers hoped for significant progress through a "2-month, 10-man" effort. [morris §1; nk Part I "Speed limits to progress in AI methods"]
5. Morris et al. review nine earlier definitions or tests: the Turing test; "strong AI" with consciousness (Searle); analogies to the human brain (Gubrud); human-level performance on cognitive tasks (Legg, Goertzel); the ability to learn tasks (Shanahan); economically valuable work (the OpenAI charter, quoted by them as "highly autonomous systems that outperform humans at most economically valuable work"); flexibility and generality with Marcus's five tasks and the "coffee test"; Suleyman's "Artificial Capable Intelligence" and a "Modern Turing Test"; and the claim by Agüera y Arcas and Norvig (2023) that state-of-the-art LLMs already are AGIs. [morris §2]
6. Morris et al. judge the Turing test insufficient for operationalising AGI because modern LLMs pass some framings and it often shows how easily people are fooled; they propose defining AGI by capabilities rather than processes. [morris §2 case study 1]

### B. Universal intelligence (Legg & Hutter, 2007)
7. After surveying informal definitions of human intelligence, Legg & Hutter distil the working definition: intelligence measures an agent's ability to achieve goals in a wide range of environments. [lh end of §2.6] (Chollet calls it a summary of no fewer than 70 definitions [chollet §I.2].)
8. They formalise it in an agent–environment framework: the agent π receives observations and rewards from an environment μ; environments are restricted to computable ones whose total reward is at most 1 ("reward-summable"), which removes the need for a discount parameter; $V^\pi_\mu$ is the expected total reward. [lh §3.2, Eqs. 1–2]
9. Universal intelligence is the sum over all such environments of $2^{-K(\mu)} V^\pi_\mu$, where $K$ is Kolmogorov complexity (length of the shortest program describing μ on a reference universal machine). Simpler environments get more weight, which the authors present as a formal Occam's razor. [lh §3.3]
10. Consequences they draw: a random agent scores low; a very specialised system such as Deep Blue scores very low because it does well only in one complex environment; a simple general learner scores above Deep Blue; the theoretical agent AIXI maximises Υ. [lh §3.4]
11. Limits they state: Υ is a definition, not a practical test; it is not computable because $K$ is not; a real test could only sample a finite set of environments; and the ordering of agents can change with the choice of reference machine (the distribution is invariant only up to a multiplicative constant). [lh §3.3 end, §3.5]

### C. Skill-acquisition efficiency and ARC (Chollet, 2019)
12. Chollet contrasts two historical conceptions: intelligence as a collection of task-specific skills, and intelligence as a general learning ability. [chollet §I.2]
13. His central argument: measuring skill at a task is not measuring intelligence, because skill is heavily modulated by prior knowledge and experience; unlimited priors or unlimited training data let developers "buy" arbitrary skill while masking the system's own generalisation power. Deep Blue (1997) is his example of a task solved by shortcuts that taught little about general cognition. [chollet abstract, §II.1.1]
14. Definition: the intelligence of a system is a measure of its skill-acquisition efficiency over a scope of tasks, with respect to priors, experience and generalisation difficulty; in plain words, the rate at which a learner turns experience and priors into new skills. He defines these quantities with algorithmic information theory. [chollet §II.2.1]
15. He stresses that this is not "the one true" definition and is not meant to achieve consensus; its purpose is to be actionable. [chollet §II.2.1]
16. Schematically, each task contributes the expectation of skill × generalisation difficulty divided by priors + experience, weighted by a task value and averaged over the scope. [chollet §II.2.1 "Defining intelligence"] He says his approach is "a very different perspective" from AIXI and Universal Intelligence. [same]
17. ARC (Abstraction and Reasoning Corpus): 400 training tasks and 600 evaluation tasks (400 public, 200 private), all unique, training and test disjoint; each task has on average 3.3 demonstration input/output grids and usually one test input; grids up to 30×30 with 10 colours; 3 trials per test input, binary success; the score is the fraction of evaluation tasks solved. [chollet §III.1.1]
18. ARC is meant to measure "developer-aware generalisation" (tasks unknown to the test-taker and its developer in advance), control experience by giving few examples, and assume only priors close to innate human "Core Knowledge" (objectness, goal-directedness, numbers and counting, basic geometry and topology). Chollet stated in 2019 that a typical human can solve most of the evaluation set without previous training. [chollet §III.1.1–III.1.2]
19. Weaknesses he lists: generalisation is not quantified; test validity is not established; only 1,000 tasks with possible overlap, so shortcuts may exist; the format is closed-ended and binary; Core Knowledge priors may not be well captured. [chollet §III.2]
20. In January 2025 the IASR Chair's note reported that OpenAI's o3 achieved "a breakthrough on a key abstract reasoning test" that many experts, including the Chair, had thought out of reach (Fig. 0.1 lists ARC-AGI, "semi-secret evaluation"), with improved scaffolding and more test-time computation, and that there was no public information about its real-world capabilities. [iasr pp. 11–12] — attribute and date; do not state scores.

### D. Levels of AGI (Morris et al., 2023; ICML 2024; arXiv v5 2025)
21. Six principles proposed for any AGI definition: focus on capabilities, not processes; on generality and performance; on cognitive and metacognitive (not physical) tasks; on potential, not deployment; on ecological validity; on the path to AGI, not a single endpoint. [morris §3]
22. Table 1 crosses **performance** (depth: comparison with humans on a task) with **generality** (breadth: the range of tasks on which a target performance is reached). Levels: 0 No AI; 1 Emerging (equal to or somewhat better than an unskilled human); 2 Competent (at least 50th percentile of skilled adults); 3 Expert (at least 90th); 4 Exceptional (at least 99th; called "Virtuoso" in earlier versions); 5 Superhuman (outperforms 100% of humans). Columns: Narrow (a clearly scoped task or set of tasks) and General (a wide range of non-physical tasks, including metacognitive ones such as learning new skills). Level 5 General is "Artificial Superintelligence (ASI)". [morris §4, Table 1, footnote 3]
23. A rating is the minimum performance reached on **most** tasks; a Competent AGI must be at least at the 50th percentile of skilled adults on most cognitive tasks but may be higher on some. Percentiles are against adults who have the relevant skill. [morris §4]
24. Authors' own example placements (approximate, "as of this writing in September 2023"): frontier language models such as ChatGPT, Bard and Llama 2 are Level 1 "Emerging AGI" (Competent on some tasks like short essays and simple coding, Emerging on most); Competent AGI and higher general levels "not yet achieved"; Deep Blue and AlphaGo Exceptional Narrow; AlphaFold, AlphaZero and Stockfish Superhuman Narrow. They suggest Agüera y Arcas & Norvig's definition corresponds to Emerging AGI, OpenAI's labour-replacement threshold to Exceptional AGI, and Competent AGI to many prior definitions. [morris §3 principle 6, §4, Table 1]
25. They do not propose a benchmark and hesitate to specify the share of tasks a system must pass; they expect it to be very high but probably not 100%, and call it an open research question. An AGI benchmark should be "living", include metacognitive tasks (learning new skills, knowing when to ask for help, theory of mind), and showing that something is *not* AGI at a level only needs tasks people can typically do but the system cannot. [morris §5]
26. Deployed performance can fall below measured capability (their example: an image model judged Expert in principle but only Competent in practice because prompting is hard). [morris §4]
27. Separately from capability, they define six Levels of Autonomy (0 No AI; 1 AI as a Tool; 2 Consultant; 3 Collaborator; 4 Expert; 5 Agent); higher autonomy is "unlocked" by capability, but the appropriate level need not be the maximum available. [morris §6.2, Table 2]
28. They link levels to risk speculatively: e.g., Expert AGI likely involves structural risks such as job displacement; Exceptional AGI and ASI are where many existential-risk concerns would most likely emerge; below Expert AGI, risks more likely stem from human actions such as misuse. [morris §6.1] — attribute as their position.

### E. Contested status (attributed positions)
29. Morris et al. report that some experts believe "sparks" of AGI are already present in LLMs (citing Bubeck et al., 2023) and that some assert current LLMs are AGIs (Agüera y Arcas & Norvig, 2023); Morris et al. disagree, arguing generality must be paired with performance, so they rate such models Emerging AGI. [morris §1, §2 case study 9]
30. Narayanan & Kapoor (April 2025) argue that "the goalpost of AGI will continually move" because automation changes which tasks are economically valuable; that solving a benchmark repeatedly reveals a "false summit"; that the Turing test's significance waned once LLMs could arguably pass it; and that intelligence is not well defined or measurable on a one-dimensional scale, so capability and power are the better concepts. They mention one definition of AGI as a unified system capable of performing all economically valuable tasks. [nk Part I; Part II opening]
31. The IASR (claim 1) avoids the term for its scope precisely because it lacks a universal definition. [iasr p. 27]
32. Comparing the frameworks (our reading of the formulas, state as such): Υ weights performance across all computable environments by simplicity and has no term for priors or experience; Chollet's measure divides by priors plus experience and weights by generalisation difficulty; Morris et al. use human percentiles on a task suite. They can rank the same system differently.

## Equations

$$\Upsilon(\pi)=\sum_{\mu\in E}2^{-K(\mu)}\,V^{\pi}_{\mu},\qquad V^{\pi}_{\mu}=\mathbb{E}\Big[\sum_{i=1}^{\infty}r_i\Big]\le 1$$
Legg & Hutter's universal intelligence (§3.3, Eq. 2). $\pi$ agent; $\mu$ environment from $E$, the computable environments whose total reward is at most 1; $K(\mu)$ Kolmogorov complexity of $\mu$ with respect to a reference universal machine; $r_i$ reward at step $i$; $V^\pi_\mu$ expected total reward. Plain reading: score an agent in every computable world, count simple worlds more, and add up.

$$I_{\text{scope}}\;\propto\;\operatorname*{Avg}_{T\in\text{scope}}\;\omega_T\;\mathbb{E}_{C}\!\left[\frac{\text{skill}_T\times \mathrm{GD}_{T,C}}{P_{T}+E_{T,C}}\right]$$
Schematic form of Chollet's definition (§II.2.1 "Defining intelligence"; the paper's exact formulas add skill thresholds, curriculum probabilities and a sufficient/optimal case — present this as a schematic, not his exact equation). $T$ task in the scope; $\omega_T$ value placed on the task; $C$ curriculum (the experience the system receives); $\mathrm{GD}$ generalisation difficulty; $P_T$ priors; $E_{T,C}$ experience. Plain reading: more skill on harder-to-generalise tasks counts for more, and needing more built-in knowledge or more practice counts against you.

$$\text{level}_q(s)=\max\{\,L:\ \tfrac{1}{n}\#\{j:\ \ell_{s,j}\ge L\}\ \ge q\,\}$$
Toy formalisation used in the example (ours, not Morris et al.'s): $\ell_{s,j}\in\{0,\dots,5\}$ is system $s$'s performance level on task $j$ of $n$; $q$ is the share that counts as "most", which Morris et al. leave open. Plain reading: the general rating is the highest level reached on at least a share $q$ of tasks.

## Worked example (example.py; synthetic, deterministic, about 0.1 s)

All tasks, learners, systems and levels are invented; no real AI system is rated. Seed 11 was set before the first run. **Disclose in the article:** after the first run the code was changed once — the identity function (which arose from compositions like reverse-then-reverse) was removed from the task pool, which changed the seen/novel split from 10/10 to 9/10 and the printed numbers; column widths and the wording of the last two lines were also changed. Nothing else was tuned.

**Part A — skill versus skill-acquisition efficiency (toy, after Chollet's argument).** Tasks map a list of three digits 0–4 (125 possible inputs) to another list; each task is a distinct composition of two of six primitives (reverse, rotate, add 1 mod 5, times 2 mod 5, sort, swap first two). There are 26 functionally distinct programs; 19 two-step tasks, split at random into 9 "seen" families (known to the developer) and 10 "novel" ones. Each learner gets k random demonstrations; accuracy is measured on all 125 inputs, averaged over tasks and 20 draws.
- lookup (no prior): seen 0.008 / 0.024 / 0.077 / 0.549 / 0.909 at k = 1 / 3 / 10 / 100 / 300; novel 0.008 / 0.024 / 0.077 / 0.552 / 0.908.
- lookup + preloaded tables (developer stored all 1,125 outputs of the 9 seen tasks): seen 1.000 at every k; novel 0.008 / 0.024 / 0.078 / 0.553 / 0.911.
- program search (small prior: 6 primitives + rule "compose up to two"): seen 0.608 / 0.934 / 1.000 / 1.000 / 1.000; novel 0.686 / 0.963 / 1.000 / 1.000 / 1.000.
- accuracy change seen → novel at k = 3: preloaded lookup −0.976; program search +0.029.
- Points: on seen tasks the preloaded learner looks perfect — skill "bought" with a large prior; on novel tasks it is no better than plain lookup, which needs hundreds of examples. The small-prior learner reaches about 0.96 with 3 examples on novel tasks. Its slightly higher novel score is an artefact of this split and of ambiguity among candidates when demonstrations are few. The "prior size" comparison (1,125 stored outputs vs 6 primitives) is a toy proxy, not Chollet's algorithmic-information measure.

**Part B — Morris-style table for four invented systems on ten invented tasks** (levels 0–5 per task; general rating = highest level reached on at least a share "most" of tasks):
- system P: best single task Competent; most = 0.5 → Competent, 0.7 → Emerging, 0.9 → Emerging.
- system Q: best Expert; Competent at all three thresholds.
- system R: best Expert; Expert, Expert, Competent.
- system S: Superhuman on one task, none elsewhere; general rating "none" at every threshold (in Morris et al.'s terms it would be a Superhuman Narrow system).
- Point: the same scores give different labels depending on the unspecified "most"; Morris et al. explicitly leave this open (claim 25).

## Exercises (with answers)

1. **Understanding.** Why does Chollet say measuring skill alone does not measure intelligence? Answer: skill depends on priors and experience; with enough built-in knowledge or training data a developer can "buy" high skill on a task without the system being able to generalise (chollet abstract, §II.1.1). In the example the preloaded learner scores 1.000 on seen tasks and 0.024 on novel tasks with three demonstrations.
2. **Hand calculation (Υ, truncated toy).** Pretend only two environments exist: μ1 with K = 3 bits and μ2 with K = 6 bits. Agent A has V = 0.9 in μ1 and 0.5 in μ2; agent B has 0.6 and 1.0. Compute the weighted sums. Answer: A: 0.9·2⁻³ + 0.5·2⁻⁶ = 0.1125 + 0.0078125 = 0.1203125; B: 0.6/8 + 1.0/64 = 0.075 + 0.015625 = 0.090625. A ranks higher because the simpler environment carries eight times the weight. (The real Υ sums over all computable environments and is not computable.)
3. **Hand calculation (levels).** A system's levels on ten tasks are 3, 3, 2, 2, 2, 2, 1, 1, 2, 3. What is its general rating with "most" = 0.5 and with 0.9? Answer: share ≥ 1 is 10/10; ≥ 2 is 8/10; ≥ 3 is 3/10. With q = 0.5: Competent (0.8 ≥ 0.5, 0.3 < 0.5). With q = 0.9: Emerging (0.8 < 0.9).
4. **Boundary / counterexample.** A system predicts protein structures better than any human expert but does nothing else. Is it AGI under each framework? Answer: Morris et al. place AlphaFold as Superhuman Narrow AI, not AGI (Table 1). Legg & Hutter would give a single-environment specialist a very low Υ (their Deep Blue argument, §3.4). Chollet would ask how efficiently it acquired that skill and whether it generalises to novel tasks; its skill alone says little (§II.1.1). All three agree that peak skill is not generality.
5. **Evidence judgment.** A press release says "our model scored highly on an ARC-style test, so it is AGI." What would each source want to know? Answer: Chollet: were the evaluation tasks unknown to the developer (private set), how much task-specific experience and built-in knowledge were used, and he himself lists ARC's unestablished test validity and possible shortcuts (§III.1.1, §III.2). Morris et al.: one test is not a broad, living task suite; generality requires most tasks at a performance level, including metacognitive ones (§5). The IASR Chair noted, for o3 in January 2025, that strong test results came without public information about real-world capabilities (pp. 11–12). Narayanan & Kapoor would warn of a "false summit" (Part I). None of these settles whether the claim is true.
6. **Method choice / transfer.** You must evaluate whether a new system is "more general" than an old one. Which design choices follow from the three frameworks? Answer: use held-out, novel tasks unknown to the developer and keep a private set (Chollet; see benchmark-contamination); report the experience given (number of demonstrations) and prior knowledge, not only final scores (Chollet); cover a broad suite of tasks with human-percentile baselines and report the fraction of tasks at each level and the chosen "most" threshold (Morris); test across many environments of varying complexity rather than one (Legg & Hutter, in spirit). State what remains unmeasured (deployment, autonomy, real-world usefulness).

## Chinese terminology

| English | Chinese |
|---|---|
| artificial general intelligence (AGI) | 通用人工智能（AGI） |
| general-purpose AI (IASR) | 通用型 AI |
| narrow AI | 狭义 AI（专用 AI） |
| artificial superintelligence (ASI) | 人工超级智能（ASI） |
| strong AI | 强人工智能 |
| universal intelligence | 普适智能 |
| agent / environment | 智能体 / 环境 |
| reward-summable environment | 奖励总和有界的环境 |
| Kolmogorov complexity | 科尔莫戈罗夫复杂度 (spelling as in the existing zh article on Chapman–Kolmogorov) |
| algorithmic probability | 算法概率 |
| reference (universal) machine | 参考（通用）机 |
| Occam's razor | 奥卡姆剃刀 |
| incomputable | 不可计算 |
| skill-acquisition efficiency | 技能获取效率 |
| priors | 先验（先验知识） |
| experience | 经验 |
| generalization difficulty | 泛化难度 |
| developer-aware generalization | 开发者未知任务上的泛化（“开发者感知的泛化”） |
| Abstraction and Reasoning Corpus (ARC) | 抽象与推理语料库（ARC） |
| Core Knowledge priors | 核心知识先验 |
| demonstration example | 示范样例 |
| performance (depth) / generality (breadth) | 性能（深度）/ 通用性（广度） |
| Emerging / Competent / Expert / Exceptional / Superhuman | 初现 / 胜任 / 专家 / 卓越 / 超人 |
| levels of autonomy | 自主性等级 |
| metacognition | 元认知 |
| ecological validity | 生态效度 |
| construct validity | 构念效度 |
| living benchmark | 动态更新的基准（“活基准”） |
| Turing test | 图灵测试 |
| Deep Blue | Deep Blue (keep English, as in the deep-blue zh article) |

## Article outline (six sections, same anchors in both languages)

1. `intuition` — Plain summary: "AGI" names an AI as capable as people across most tasks, but there is no agreed definition (IASR p. 27); researchers have tried to pin it down by (a) averaging success over many environments, (b) measuring how efficiently a system learns new skills, (c) rating performance and breadth separately. Hook: a superhuman narrow system is not general (AlphaFold per Morris; Deep Blue per Legg & Hutter and Chollet). Link turing-test, deep-blue, generalization.
2. `theory` — (a) Meaning and history of the term (claims 1–6), clearly "as stated by Morris et al.". (b) Universal intelligence: equation 1 with plain reading, consequences and limits (7–11). (c) Chollet: skill vs intelligence, definition, schematic equation 2 (labelled schematic), ARC design (12–19). (d) Levels of AGI: principles, Table 1 as a small table in the article (levels with percentile thresholds; Narrow vs General with the authors' approximate 2023 example placements), "most" left open, autonomy levels, risk speculation (21–28). (e) Comparing the frameworks (32).
3. `implementation` — The synthetic example: Part A table, Part B table, equation 3 (labelled as our toy formalisation); disclosures (seed 11 set before first run; identity removed after first run; prior-size proxy is not Chollet's measure).
4. `limitations` — Υ incomputable and machine-dependent; Chollet's measure hard to compute in practice and ARC's own weaknesses (19); Morris levels need a benchmark that does not exist yet, percentile baselines and an unspecified "most"; capability vs deployment gap; all three are proposals by their authors, and the term itself is disputed (29–31). Toy limits.
5. `exercises` — the six above.
6. `research` — Timeline: 1956 Dartmouth (link); 1997 Gubrud and 2001 popularisation (as stated by Morris et al.); 2007 Legg & Hutter; 2019 Chollet and ARC; 2023 Levels of AGI (ICML 2024; v5 September 2025 renames Level 4 "Exceptional"); January 2025 IASR (AGI undefined; o3 note); April 2025 Narayanan & Kapoor. Open questions named by the sources: which tasks and what share define generality (Morris §5); quantifying generalisation and test validity (Chollet §III.2); approximating Υ with practical tests (Legg & Hutter §3.5). Next: `meta-learning`, `continual-learning`, `open-ended-learning`, `neurosymbolic-ai`, `ai-open-problems`, `ai-societal-scenarios`, `alignment-problem` as inline code; program-synthesis, benchmark-design as links.

## Reference-link definitions (for the writer)

- [lh]: https://arxiv.org/abs/0712.3329v1
- [chollet]: https://arxiv.org/abs/1911.01547v2
- [morris]: https://arxiv.org/abs/2311.02462v5
- [iasr]: https://arxiv.org/abs/2501.17805v1
- [nk]: https://knightcolumbia.org/content/ai-as-normal-technology

## Pitfalls for the writer

- Never state or imply that any real system is or is not AGI; only report the authors' own placements with their date ("as of September 2023, Morris et al. placed…").
- Level 4 is "Exceptional" in the cited v5 (formerly "Virtuoso"); use "Exceptional" and mention the rename once.
- Morris et al. do not specify what "most tasks" means; equation 3 and the q values are ours.
- Equation 2 is a schematic of Chollet's definition, not his exact formula; say so.
- ARC numbers are from the 2019 paper (400 + 600 tasks); later ARC versions, prizes and scores were not read — do not mention them except the IASR's January 2025 note, attributed.
- Gubrud 1997 / 2001 popularisation: attribute to Morris et al.; we did not read the originals.
- "General-purpose AI" (IASR) ≠ AGI; HLMI (survey term) belongs to `ai-societal-scenarios`.
- The example's "prior size" is a toy count, not algorithmic information; its learners are not models of real systems.
- No predictions, no timelines.

## Checker corrections (independent check, 2026-12-10)

- Claim 7: Chollet's "no fewer than 70 definitions" (§I.2) cites a separate 2007 Legg and Hutter paper, "A collection of definitions of intelligence" (his reference 53), not the Universal Intelligence paper. In arXiv:0712.3329v1 the working definition closes §2.6 ("Ten definitions of human intelligence"). The article now says this.
- Claim 31: IASR p. 27 does not say the report avoids the term AGI because it lacks a universal definition. It says general-purpose AI "is not to be confused with" AGI, a term that lacks a universal definition. The causal wording was dropped.
- Claims 22 and 24: v5 Table 1 also lists Gemini among the Emerging AGI examples, and gives "General Non-AI: human-in-the-loop computing, e.g. Amazon Mechanical Turk" for Level 0 General (the article had "Not applicable"). The caption calls the placements approximate and "at the time of writing". Only the text dates the frontier-LM placement to September 2023, so the whole table is not labelled a September 2023 snapshot.
- Claim 26: Morris et al. hedge the deployment example. The image model "may only be" Competent in practice.
- Claim 30: Narayanan and Kapoor scope the claim. Intelligence, "especially as a comparison between different species", is not well defined, let alone measurable on a one-dimensional scale. The goalpost sentence is tied to the economically-valuable-tasks definition of AGI.
- Claim 2: Morris et al. §1 says AGI is "important and sometimes controversial". The "no universal definition" wording comes from the IASR, and the article now cites it there.
