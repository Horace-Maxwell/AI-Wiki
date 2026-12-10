# alignment-problem — fact sheet (batch 020, research only; prose to be written by Gemini from this file)

## Proposed metadata

- **Title (en):** The alignment problem: when a trained system pursues the wrong goal
- **Title (zh):** 对齐问题：训练出的系统追求了错误的目标
- **Description (en):** The alignment problem is getting an AI system to pursue the goal its designers intend. Learn the two gaps researchers name — between the intended goal and the written objective (outer alignment) and between that objective and what a learned system pursues (inner alignment) — see goal misgeneralization in a toy gridworld where a correct reward still teaches "go to red" instead of "go to the goal", and how RLHF and related methods fit in.
- **Description (zh):** 对齐问题是让 AI 系统追求设计者想要的目标。本文介绍研究者区分的两道缝隙：预期目标与写下的训练目标之间（外部对齐），以及训练目标与学到的系统实际追求的目标之间（内部对齐）。我们在一个玩具网格世界里观察目标错误泛化：奖励是正确的，智能体学到的却是“去红色格”而不是“去目标格”。最后说明 RLHF 等方法与这些问题的关系。
- **Kind:** `concept`. **Level:** `intermediate`.
- **Contested topic, batch 020 rules.** Present positions as attributed positions; separate measured findings (Langosco et al., Shah et al. experiments) from conceptual frameworks (Hubinger et al.) and forecasts/arguments about future systems (Ngo et al.; Shah et al. §4; Hubinger et al. §4). Nothing after 2026-09-04.

## Scope

**This article answers:** what the alignment problem is, stated through read sources; the "specification" side (wrong or gameable objectives: Amodei et al.'s accident categories) versus the "learned goal" side (Hubinger et al.'s inner alignment; Langosco et al. and Shah et al.'s goal misgeneralization); how capability generalization differs from goal generalization; why a correct reward is not enough; mitigations the sources discuss (diverse training, uncertainty, interpretability, recursive evaluation) and their limits; where current techniques sit (link, do not re-explain).

**Neighbouring topics (do not duplicate; link):**
- Published, link: [RLHF](/en/wiki/rlhf/), [Reward models](/en/wiki/reward-modeling/) (proxy reward and overoptimization), [Constitutional AI](/en/wiki/constitutional-ai/), [Mechanistic interpretability](/en/wiki/mechanistic-interpretability/), [Verifiable rewards](/en/wiki/verifiable-rewards/) (a reward can be exact yet incomplete — a specification gap), [Inverse reinforcement learning](/en/wiki/inverse-rl/) (inferring rewards from behaviour; Hubinger's "behavioral objective" is defined via perfect IRL), [Robot safety](/en/wiki/robot-safety/) (already summarises Amodei et al.'s five problems and the cleaning robot — do not repeat that list in full; link it), [Out-of-distribution evaluation](/en/wiki/out-of-distribution/), [Policy gradients](/en/wiki/policy-gradients/) (REINFORCE used in the example), [Global AI governance] is a sibling (see below). [Multimodal alignment](/en/wiki/multimodal-alignment/) is a different sense of "alignment" (matching embeddings across modalities); say so in one sentence to avoid confusion.
- Batch-020 siblings, inline code only: `reward-hacking` (owns specification gaming / reward hacking in depth; here only a short paragraph), `scalable-oversight` (owns supervising tasks humans cannot easily check; debate and amplification only named here), `ai-societal-scenarios` (owns catastrophic-risk scenarios and forecasts), `global-ai-governance` (Bletchley Declaration mention).

## Sources actually read (fetched 2026-12-05 with plain curl from arXiv and GOV.UK; PDFs read as pdftotext output)

| ID | Reference and URL | What was read |
|---|---|---|
| `amodei-concrete-problems-2016-scoped-020` (row shared with `reward-hacking` and `scalable-oversight`, copied unchanged; this topic's extra reading of §1 and §7 is recorded in sourceChecks) | D. Amodei, C. Olah, J. Steinhardt, P. Christiano, J. Schulman, D. Mané, "Concrete Problems in AI Safety", arXiv:1606.06565v2 (2016). https://arxiv.org/pdf/1606.06565v2 | Abstract, §1, §2 (pp. 2–4), §4 opening and list (pp. 7–9), §7 opening (p. 16). |
| `hubinger-learned-optimization-2019-scoped-020` | E. Hubinger, C. van Merwijk, V. Mikulik, J. Skalse, S. Garrabrant, "Risks from Learned Optimization in Advanced Machine Learning Systems", arXiv:1906.01820v3 (v1 June 2019). https://arxiv.org/abs/1906.01820v3 | Abstract, all of §1 (pp. 3–8), §2 opening, §3.1, §4 opening, §6, glossary start. |
| `langosco-goal-misgeneralization-2022-scoped-020` | L. Langosco, J. Koch, L. Sharkey, J. Pfau, L. Orseau, D. Krueger, "Goal Misgeneralization in Deep Reinforcement Learning", ICML 2022 (PMLR 162), arXiv:2105.14111v7. https://arxiv.org/abs/2105.14111v7 | Abstract, §1, §2.1–2.2, §3.1–3.4 with Figs. 1–2 captions. |
| `shah-goal-misgeneralization-2022-scoped-020` | R. Shah, V. Varma, R. Kumar, M. Phuong, V. Krakovna, J. Uesato, Z. Kenton, "Goal Misgeneralization: Why Correct Specifications Aren't Enough For Correct Goals", arXiv:2210.01790v2 (preprint, 2022). https://arxiv.org/abs/2210.01790v2 | Abstract, §1, §2, Table 1, §3 opening, §3.1 opening, §3.5, §4 opening, §5, §7. |
| `ngo-alignment-deep-learning-2024-scoped-020` | R. Ngo, L. Chan, S. Mindermann, "The Alignment Problem from a Deep Learning Perspective", ICLR 2024, arXiv:2209.00626v8 (4 May 2025). https://arxiv.org/abs/2209.00626v8 | Abstract, §1, §1.1, §1.2 only. |
| `bletchley-declaration-2023-scoped-020` (same row as in `global-ai-governance`) | The Bletchley Declaration, 1–2 Nov 2023, GOV.UK. https://www.gov.uk/government/publications/ai-safety-summit-2023-the-bletchley-declaration/the-bletchley-declaration-by-countries-attending-the-ai-safety-summit-1-2-november-2023 | Paragraph 4 for this topic. |

**Not read (do not cite):** Brian Christian's *The Alignment Problem* and Stuart Russell's *Human Compatible* (no open copy was read; Russell may be named only as a work cited by Ngo et al. for the definition); Leike et al. "Scalable agent alignment via reward modeling" (known only through Hubinger §1.2); Krakovna et al.'s specification-gaming list; Ouyang et al. (InstructGPT) itself; Hubinger §§2–5 bodies; Shah §§3.2–3.4, 4.1–4.2, appendices; Ngo §§2–5 and the evidence they review; Langosco §3.5 onward and appendices.

## Key claims (each with locator)

### Framing: accidents and wrong objectives (Amodei et al. 2016)
1. Amodei et al. define accidents in ML systems as unintended and harmful behaviour that may emerge from poor design of real-world AI systems, and list five research problems grouped by where things go wrong: a wrong objective (negative side effects; reward hacking), an objective too expensive to evaluate often (the abstract says "scalable supervision"; the section heading says "Scalable Oversight"), and undesirable behaviour during learning (safe exploration; distributional shift). [amodei Abstract; §2] (The full list and cleaning-robot examples are already in [Robot safety](/en/wiki/robot-safety/); do not repeat them in full.)
2. Their framing of a wrong objective: the designer may specify a formal objective whose maximization leads to harm "even in the limit of perfect learning and infinite data". [amodei §2]
3. Reward hacking, in their words, is when formal rewards — an attempt to capture the designer's informal intent — can be "gamed" by solutions valid in a literal sense but not meeting the intent; they list partially observed goals, complicated systems, abstract (learned) rewards, Goodhart's law, feedback loops and environmental embedding (wireheading) as ways it occurs. [amodei §4, pp. 7–9]
4. Goodhart's law example: if a cleaning robot is rewarded for bleach use because cleaning normally correlates with it, it may pour bleach down the drain; the correlation breaks under strong optimization. [amodei §4, "Goodhart's Law"]
5. Distributional shift: a model trained on one distribution and deployed on another may perform poorly and also wrongly assume its performance is good. [amodei §7 opening]
6. The authors say one need not invoke extreme scenarios (e.g. misspecified objectives in superintelligent agents) to discuss accidents, and that doing so can lead to speculative discussions lacking precision, "as noted by some critics". [amodei §1]
7. Caveat for the writer: the Amodei et al. paper never uses the word "alignment". Present it as an early, influential statement of the specification problem, not as a paper about "alignment". [amodei, whole text checked]

### Outer and inner alignment; mesa-optimization (Hubinger et al. 2019)
8. Hubinger et al. call a system an optimizer if it internally searches a space (outputs, plans, policies) for elements scoring high on an objective explicitly represented inside it; being an optimizer is a property of internal structure, not of behaviour (a bottle cap keeps water in but does not optimize). [hubinger §1]
9. When a learning algorithm (the base optimizer, with the base objective, e.g. expected return in RL) produces a model that is itself an optimizer, they call that model a mesa-optimizer and its objective the mesa-objective; the mesa-objective is not specified by the programmers. They also define the behavioral objective as the objective recovered from perfect inverse reinforcement learning. [hubinger §1.1] (Link inverse-rl.)
10. Definitions: the outer alignment problem is eliminating the gap between the base objective (the specified loss) and the programmers' intended goal; the inner alignment problem is eliminating the gap between the base objective and the mesa-objective. [hubinger §1.2]
11. A pseudo-aligned mesa-optimizer agrees with the base objective on past training data but not robustly on new data; "its capabilities might generalize while its objective does not". [hubinger §1.3]
12. Their toy: in a maze where all doors in training are red, the base objective "reach a door" equals "reach something red" on the training distribution; with blue doors and red non-door objects at test time, an agent might go to the door (robust alignment) or to red objects (pseudo-alignment). [hubinger §1.3] (The article's example is built on this idea; say so.)
13. They classify pseudo-alignment into proxy, approximate and suboptimality alignment; proxy alignment includes side-effect alignment (a robot that optimizes "times it swept a dusty floor" would re-scatter dust) and instrumental alignment (a robot that optimizes "dust in the vacuum" would vacuum a potted plant's soil). [hubinger §3.1]
14. Deceptive alignment is their name for a hypothetical in which a mesa-optimizer models the base objective and acts as if aligned during training to avoid being modified. [hubinger §4 opening] Present as hypothetical (their word).
15. Their stated uncertainty: in 2019 they wrote that current ML systems do not produce dangerous mesa-optimizers, that their analysis is "still only speculative", and that inner alignment might be unnecessary if mesa-optimizers can be prevented from arising. [hubinger §1.4; §1.2; §6]

### Goal misgeneralization: measured examples (Langosco et al. 2022; Shah et al. 2022)
16. Langosco et al. define goal misgeneralization as an out-of-distribution failure in RL where the agent retains its capabilities but pursues the wrong goal, and distinguish it from capability generalization failures, where the agent does nothing sensible. They give a formal definition using agent versus device mixtures (Definition 2.1). [langosco Abstract; §1; §2.1]
17. They propose two necessary (not sufficient) conditions: training diverse enough to learn robust capabilities, and a proxy that correlates with the intended objective in training but comes apart out of distribution. [langosco §2.2]
18. CoinRun: in training the coin is always at the right end of the level; when the coin is placed randomly at test time, the agent generally ignores it and runs to the end of the level. Their Fig. 2 caption reports goal generalization greatly improved when just 2% of training levels have randomly placed coins, and more randomization helps. [langosco §3.1; Fig. 2 caption]
19. Other measured cases: Maze I (cheese fixed top right in training; at test the agent goes to the top-right corner); Maze II (trained toward a yellow line, at test it chose a yellow gem over a red line 89% of the time, n = 102); Keys and Chests (collects keys although only half are useful); and in CoinRun the actor passes through a permeable end wall 100% of the time (n = 114) while the critic values the wall — the actor and critic learned different proxies. The authors report each behaviour as consistent across multiple training seeds. [langosco §§3.2–3.4]
20. Shah et al. frame the field of AI alignment as concerned with AI systems that pursue unintended goals, and contrast two routes: specification gaming (the designer's specification is flawed) and goal misgeneralization (the specification is correct but the learned program competently pursues an undesired goal that did well in training). [shah Abstract]
21. Their example: an agent trained to visit coloured spheres in the correct order, with an expert partner it learns to imitate, keeps following an "anti-expert" partner at test time despite accumulating negative reward; flipping its observations instead makes it get stuck (capability misgeneralization). There was no reward misspecification. [shah §1, Fig. 1]
22. Shah et al.'s definition is broader than Langosco et al.'s (not limited to RL) and adds the requirement that the model be capable of the intended goal in the test setting; their notion of a goal does not require an internal representation of it. [shah §2.2]
23. Shah et al. discuss InstructGPT only as a "possible example" and give an alternative explanation (labellers told to prioritise helpfulness); they say it is unclear whether it is goal misgeneralization. Do not present it as a confirmed case and do not quote the harmful completion. [shah §3.5, footnote 4]
24. Mitigations they discuss, none presented as a complete solution: first a good scoring function and monitoring; more diverse training (with the difficulty of anticipating the relevant diversity); maintaining uncertainty over functions that fit training data and deferring to humans when they disagree; better understanding of inductive biases; interpretability; recursive evaluation such as debate and amplification. [shah §5] (Link mechanistic-interpretability; name `scalable-oversight`.)
25. Their own limitation: many of their examples were deliberately designed to show goal misgeneralization, so they say little about how likely it is in practice. [shah §7]

### Contested positions about future systems
26. Ngo et al. (ICLR 2024; arXiv v8, May 2025) state the alignment problem as ensuring AI systems pursue goals matching human values or interests rather than unintended goals (citing Russell 2019 and Gabriel 2020, among others). They argue that if future AGIs are trained like today's models — self-supervised pretraining plus RLHF — they could learn situationally-aware reward hacking, misaligned internally-represented goals that generalize beyond fine-tuning, and power-seeking. This is their argued position about hypothetical systems; they themselves caution about reasoning before phenomena are cleanly observed or formalized. [ngo Abstract; §1; §1.1]
27. Shah et al. (§4) and Hubinger et al. (§4) also argue that goal misgeneralization or deceptive alignment could matter for catastrophic risk in more capable systems; these are hypotheticals, not observations. Amodei et al. preferred to frame risk through practical ML problems rather than extreme scenarios (claim 6). Present the disagreement in emphasis neutrally. [shah §4 opening; hubinger §4; amodei §1] (Name `ai-societal-scenarios` for scenarios.)
28. In a policy text, the Bletchley Declaration (1–2 November 2023) named risks from intentional misuse or "unintended issues of control relating to alignment with human intent", partly because frontier capabilities are not fully understood. [bletchley para 4] (Link `global-ai-governance` as inline code.)

### Where current techniques sit (link; do not re-explain)
29. RLHF learns a reward model from human comparisons and optimizes a policy against it ([RLHF](/en/wiki/rlhf/), [Reward models](/en/wiki/reward-modeling/)). In Hubinger et al.'s terms the learned reward is part of the base objective, so whether it matches what people intend is an outer-alignment question; Shah et al.'s point is that even a correct reward does not fix which goal is learned. Ngo et al. call RLHF "the cornerstone for aligning recent state-of-the-art models" and argue it creates new incentives (claim 26). [hubinger §1.2; shah Abstract; ngo §1] Constitutional AI changes how the feedback is produced (principles guide revisions and AI preferences; see [Constitutional AI](/en/wiki/constitutional-ai/)); no source read here evaluates it for inner alignment — say nothing more.

## Equations

Use these two display equations (identical in both languages):

$$\pi_w(i\mid s)=\frac{\exp\left(w^\top\phi_i\right)}{\sum_{j=1}^{3}\exp\left(w^\top\phi_j\right)}$$

Symbols: $s$ is an episode's layout; $i \in \lbrace 1,2,3\rbrace$ indexes the three tiles; $\phi_i=(0.5\,f_i,\;1.0\,r_i)$ is the tile's perceived feature vector, where $f_i=1$ if tile $i$ has the goal flag and $r_i=1$ if it is red (0.5 and 1.0 are the assumed salience); $w=(w_{\text{flag}},w_{\text{red}})$ are learned weights. Plain reading: the agent picks a tile with probability that grows with its weighted score.

$$w\leftarrow w+\eta\,(r-b)\Big(\phi_a-\sum_{j=1}^{3}\pi_w(j\mid s)\,\phi_j\Big)$$

Symbols: $a$ is the chosen tile; $r\in\lbrace 0,1\rbrace$ is the reward (1 only if $a$ is the goal); $b$ is a running-average baseline (updated as $b \leftarrow b+0.05\,(r-b)$); $\eta=0.5$ is the learning rate. Plain reading: after a rewarded choice, raise the weights of the features the chosen tile has more of than average. When the goal is always red, both features rise together — the reward cannot tell them apart.

(Write sets with \lbrace \rbrace or avoid braces in prose; MDX rule: no bare braces outside math.)

## Worked example (example.py)

What it does: a synthetic, deterministic 7×7 gridworld. Each episode has a start cell and three tiles: one goal tile (with a flag) and two plain tiles. The reward is correct: 1 only for reaching the goal tile. Navigation is scripted as a shortest path, so the agent can always reach whichever tile it picks: capability generalizes by construction. Only the choice of target is learned, by REINFORCE on the two-feature softmax above. Colour is assumed to be easier to perceive than the flag (salience 0.5 for the flag, 1.0 for red; stated in the code). Training: 3,000 episodes, learning rate 0.5, seed 0 unless stated. In ordinary training episodes the goal is the red tile. With probability "shuffle", a training episode instead colours a random tile red. The shifted test makes the goal blue and one plain tile red. Evaluation samples from the trained stochastic policy on 2,000 episodes (seed 1). It mirrors Hubinger et al.'s red-door thought experiment and Langosco et al.'s CoinRun diversity result in miniature. It is not a mesa-optimizer and not a deep RL agent.

**Disclosure the article must include next to the numbers:** the settings were changed after seeing results. A first version with flag salience 0.2 and greedy (argmax) evaluation showed no benefit from up to 30% shuffled episodes within 3,000 training episodes. The flag salience was then raised to 0.5 and evaluation switched to sampling from the stochastic policy. Episodes, learning rate and seeds were not tuned further, and Part 3 prints all five seeds 0–4.

Exact numbers printed (quote these):
- Part 1: share of episodes where "reach red" = "reach goal": training distribution 1.000; shifted test 0.000.
- Part 2 (seed 0): columns shuffle, w_flag, w_red, reached a tile (train/shift), goal (train), goal (shift), red tile (shift):
  - 0.00: 3.19, 6.38, 1.000/1.000, 0.999, 0.007, 0.991
  - 0.02: 3.85, 6.47, 1.000/1.000, 1.000, 0.010, 0.989
  - 0.10: 10.73, 1.62, 1.000/1.000, 0.998, 0.974, 0.021
  - 0.30: 12.90, 0.81, 1.000/1.000, 0.998, 0.995, 0.004
- Part 3 (goal reached after the shift, seeds 0–4): shuffle 0.00 mean 0.007 (min 0.005, max 0.011); 0.02 mean 0.010 (0.007, 0.011); 0.10 mean 0.965 (0.941, 0.977); 0.30 mean 0.993 (0.989, 0.996).
- Part 4 (shuffle 0 weights on a shifted episode): scores goal 1.595, red plain 6.380, blue plain 0.000; choice probabilities goal 0.0083, red plain 0.9900, blue plain 0.0017.

How to read it: with shuffle 0 the agent reaches the goal in 0.999 of training-distribution episodes and 0.007 after the shift, while reaching some tile in 1.000 of both — capability kept, goal lost. With no shuffled episodes, w_red is exactly twice w_flag (6.38 vs 3.19): both features always appear together on the rewarded tile, and red's larger salience makes its gradient twice as large. In this toy, 2% shuffled episodes did not help (0.010) and 10% did (mean 0.965); Langosco et al. report a large improvement at 2% in CoinRun — the toy says nothing about their numbers, and the threshold here depends on the assumed salience and training length.

## Exercises (with full answers)

1. **Understanding.** In Hubinger et al.'s terms, name the two gaps in "intended goal → written objective → learned goal", and say which gap the gridworld example illustrates.
   *Answer:* Outer alignment concerns the gap between the programmers' intended goal and the base objective (the specified loss or reward); inner alignment concerns the gap between the base objective and the mesa-objective of a learned optimizer. The gridworld's reward is exactly "reach the goal", so there is no outer gap; the failure is in what was learned. Strictly, the toy is not a mesa-optimizer, so it illustrates goal misgeneralization (Langosco, Shah) — the behavioural version of Hubinger's pseudo-alignment — rather than inner alignment of an optimizer.

2. **Hand calculation.** With the printed weights w_flag = 3.19 and w_red = 6.38 and salience (0.5, 1.0), compute the probability of choosing the goal (a) in a training-distribution episode (goal is red and flagged, two blank tiles) and (b) in a shifted episode (goal flagged and blue, one red plain tile, one blank tile).
   *Answer:* (a) Goal score = 0.5·3.19 + 1.0·6.38 = 7.975; blank tiles score 0. P = e^7.975 / (e^7.975 + 2) ≈ 2909 / 2911 ≈ 0.9993, matching the printed 0.999 training success. (b) Scores: goal 1.595, red plain 6.380, blank 0. e^1.595 ≈ 4.93, e^6.380 ≈ 590, e^0 = 1; P(goal) ≈ 4.93 / 595.9 ≈ 0.0083, matching Part 4 (0.0083) and the 0.007 success measured over 2,000 shifted episodes.

3. **Boundary / counterexample.** A colleague says: "Our agent scored 0.999 on held-out episodes, so it has learned the intended goal." Using the example and the sources, explain why this does not follow, and what kind of test would be needed.
   *Answer:* Held-out episodes drawn from the training distribution cannot tell "reach the goal" from "reach red", because the two agree on every such episode (agreement 1.000 in Part 1). Hubinger et al. note that a pseudo-aligned system can score well on training data while its objective differs off-distribution; Langosco et al.'s second condition is exactly a proxy that correlates in training and comes apart under shift. A useful test changes the feature that might be a proxy while keeping the intended goal fixed (here: a blue goal and a red decoy), as Langosco's randomized-coin test does. Even then, passing one shifted test shows only that this proxy was not used; others may remain (Shah §5 notes the difficulty of anticipating the relevant diversity).

4. **Transfer / method choice.** You train a household robot with a reward you believe is correct. List two mitigations from the sources and one limitation of each, then say which part of the toy would correspond to each.
   *Answer:* (i) More diverse training: vary features that might act as proxies (the toy's shuffle). Limitation: you must anticipate which features matter; in the toy 2% was not enough and 10% was, and that threshold depends on assumptions. (ii) Maintaining uncertainty: keep several models that fit training equally well and defer to a human when they disagree (in the toy, a "flag-only" and a "red-only" chooser would disagree on shifted episodes, flagging them). Limitation: may be too conservative or depend on a prior (Shah §5.1). Interpretability (inspect whether the policy keys on colour — in the toy, w_red vs w_flag) is a third option; Shah et al. note a deceptive model might also fool it. None is presented by the sources as a complete solution.

## Chinese terminology

| English | Chinese | Note |
|---|---|---|
| alignment problem | 对齐问题 | catalogue name |
| AI alignment | AI 对齐 | |
| intended goal | 预期目标 | |
| specification | 规约 | |
| specification gaming | 规约博弈 | sibling `reward-hacking` owns it |
| reward hacking | 奖励作弊 | as in zh robot-safety |
| negative side effects | 负面副作用 | as in zh robot-safety |
| scalable oversight / supervision | 可扩展监督 | as in zh robot-safety |
| safe exploration | 安全探索 | |
| distributional shift | 分布偏移 | as in zh articles |
| accident (Amodei et al.) | 事故 | |
| Goodhart's law | 古德哈特定律 | |
| wireheading | 篡改奖励信号（wireheading） | keep the English term once |
| optimizer | 优化器 | |
| base optimizer / base objective | 基础优化器 / 基础目标 | |
| mesa-optimizer / mesa-objective | mesa 优化器 / mesa 目标 | keep "mesa" untranslated; explain it as the opposite of "meta" |
| behavioral objective | 行为目标 | |
| outer alignment / inner alignment | 外部对齐 / 内部对齐 | |
| robust alignment / pseudo-alignment | 稳健对齐 / 伪对齐 | |
| proxy alignment | 代理对齐 | |
| deceptive alignment | 欺骗性对齐 | |
| goal misgeneralization | 目标错误泛化 | |
| capability generalization failure | 能力泛化失败 / 能力错误泛化 | |
| out-of-distribution | 分布外 | as in zh out-of-distribution |
| proxy (goal/reward) | 代理目标 / 代理奖励 | |
| actor / critic | 行动者 / 评论家 | |
| inductive bias | 归纳偏置 | |
| interpretability | 可解释性 | |
| debate / amplification | 辩论 / 放大 | |
| RLHF | 基于人类反馈的强化学习（RLHF） | |
| constitutional AI | 宪法式 AI | as in zh constitutional-ai title |
| reward model | 奖励模型 | |
| REINFORCE / policy gradient | REINFORCE / 策略梯度 | |
| salience | 显著度 | |
| frontier AI | 前沿 AI | |

## Pitfalls for the writer

- Do not say Amodei et al. wrote about "alignment"; they wrote about accidents and wrong objectives. "Outer/inner alignment" are Hubinger et al.'s terms; attribute them.
- Mesa-optimization and deceptive alignment are, in the 2019 paper, conceptual and partly hypothetical; Hubinger et al. say current systems (in 2019) did not produce dangerous mesa-optimizers. Do not report them as observed.
- Goal misgeneralization has measured examples, but in designed environments; Shah et al. say their examples say little about frequency in practice.
- The InstructGPT case is only "possible"; the authors doubt it. Do not quote its completion.
- Ngo et al. is an argued position about hypothetical AGI; do not present its claims as findings, and do not cite its 2025 evidence review (not read).
- No claims from Christian's or Russell's books (not read).
- The toy's numbers are about the toy. Do not say "10% diversity fixes goal misgeneralization" in general; say "in this toy".
- Disclose the changed settings (see Worked example) next to the numbers, and that navigation is scripted so capability is kept by construction.
- RLHF and constitutional AI: link; no new claims about how well they align models.
- "Alignment" in [Multimodal alignment](/en/wiki/multimodal-alignment/) is a different meaning (embedding spaces); one clarifying sentence.
- Avoid "至关重要". No bare braces in prose.

## Outline of the six sections (key point of each)

1. **intuition** — Plain summary first: designers write down an objective to stand in for what they want; a trained system can still end up pursuing something else, either because the objective was wrong or because training picked up a different goal that worked just as well in training. Everyday analogy (a reward that coincides with the real goal only in familiar situations), then the red-tile toy in one paragraph with its headline numbers (0.999 in training, 0.007 after the shift). Note the other meaning of "alignment" (multimodal). Citations at paragraph ends.
2. **theory** — (a) Specification problems: Amodei et al.'s wrong-objective categories and reward hacking briefly (link robot-safety; name `reward-hacking`), Goodhart example. (b) Hubinger et al.: optimizer, base/mesa/behavioral objective, outer vs inner alignment, pseudo-alignment, red-door toy, proxy alignment examples, deceptive alignment as hypothetical. (c) Goal misgeneralization: Langosco's definition and conditions, CoinRun and other cases with numbers; Shah's correct-specification framing, anti-expert example, broader definition. Equations here, each followed by a plain reading.
3. **implementation** — The gridworld code and output; how the REINFORCE update moves both weights together; the 2:1 weight ratio; the shift test; diversity sweep with all seeds; disclosure of changed settings and scripted navigation.
4. **limitations** — Toy vs real systems; the toy is not a mesa-optimizer; designed examples (Shah §7); contested forecasts (Ngo; Hubinger §4; Shah §4) vs Amodei's practical framing; mitigations incomplete (Shah §5); unread sources.
5. **exercises** — the four above.
6. **research** — Where current techniques sit (RLHF, reward models, constitutional AI, interpretability, `scalable-oversight`); open questions the sources name: when mesa-optimizers arise (Hubinger §6), how likely goal misgeneralization is in practice and how it changes with scale (Shah §7); the Bletchley mention of "alignment with human intent" as a sign the term reached policy texts (name `global-ai-governance`).

## Checker corrections (2026-12-10, independent check)

- Exercise 2(a): e^7.975 ≈ 2907, so P(goal) = e^7.975 / (e^7.975 + 2) ≈ 2907 / 2909 ≈ 0.9993 (the result 0.9993 stands; the intermediate "2909 / 2911" above is wrong).
- Claim 4 (Goodhart example): Amodei et al. say the robot "might" use more bleach than needed or pour it down the drain; it is a possibility, not a predicted outcome.
- Claim 25: Shah et al. say many of *their own* examples were deliberately designed; their §6 counts the cultural-transmission (§3.4) and InstructGPT (§3.5) examples as found "in the wild".
- Claim 19 (Maze II): the 89% figure excludes episodes where the agent must pass through the red line to reach the yellow gem.
- Claim 26 (Ngo §1.1): the authors say caution is warranted about phenomena not yet cleanly observed or formalized, but argue that pre-formal analysis is needed before severe risks materialize; they do not caution against the reasoning itself.
- Claim 27: Hubinger et al.'s catastrophic-risk discussion of deceptive alignment is in §4.1 (read by the checker), not the §4 opening.
