# scalable-oversight — fact sheet (batch 020)

Research by a Claude subagent on 2026-12-05. Prose is to be written by Gemini (Neon) from this file only; an independent Claude agent checks it afterwards.

## Scope

**This article answers:** what scalable oversight is — getting reliable supervision (labels, rewards, critiques) for AI systems on tasks that are too expensive or too hard for humans to evaluate directly, ideally in a way that keeps working as systems become more capable than their overseers; where the term comes from (Amodei et al. 2016 §5, with semi-supervised RL); the main proposals — AI safety via debate, iterated amplification, recursive reward modelling — as the original papers describe them; how researchers try to measure progress today (sandwiching, Bowman et al. 2022; weak-to-strong generalization, Burns et al. 2023) and what those experiments actually found; and the open problems and contested assumptions, as attributed positions.

**Neighbouring topics (catalogue IDs):**
- Published, link: `rlhf` (the standard human-feedback pipeline that scalable oversight tries to extend), `reward-modeling` (learning a reward from comparisons), `human-evaluation` (designing human judgments; do not re-teach rater design), `llm-as-judge` (models as evaluators), `competitive-agents` (already describes Irving et al.'s debate game as a designed competition and its MNIST result — link it and do not repeat the full game description; this article focuses on debate as an oversight method and its assumptions), `constitutional-ai` (AI feedback replacing some human labels), `mechanistic-interpretability` (Bowman and Burns both mention interpretability as a way to elicit what models know), `ai-red-teaming`, `robot-safety` (introduces Amodei et al.'s five problems; do not repeat that overview), `knowledge-distillation` and `pseudo-labeling` (student/teacher training, for contrast with weak-to-strong).
- Batch-020 siblings, inline code only: `reward-hacking` (proxies that are gamed under optimisation — Amodei §4; one sentence and a pointer), `alignment-problem` (owns outer/inner alignment and goal misgeneralization — do NOT explain those here), `ai-societal-scenarios`.

## Kind and level

`concept`, level `intermediate`.

## Proposed titles and descriptions

- en title: "Scalable oversight: supervising answers you cannot check yourself"
- zh title: "可扩展监督：监督自己核查不了的答案"
- en description: "See why human feedback runs out on hard tasks, how debate, amplification and recursive reward modelling try to stretch it, and what sandwiching and weak-to-strong experiments measured."
- zh description: "了解人类反馈为何在困难任务上不够用，辩论、迭代放大和递归奖励建模如何尝试扩展它，以及夹心实验与弱到强实验实际测到了什么。"

## Sources actually read (2026-12-05)

| ID | Reference-link URL | What was read |
|---|---|---|
| `amodei-concrete-problems-2016-scoped-020` (new; shared with `reward-hacking`, and to be reused identically by `alignment-problem` if it needs this paper) | https://arxiv.org/pdf/1606.06565v2 | Amodei, Olah, Steinhardt, Christiano, Schulman, Mané, "Concrete Problems in AI Safety", arXiv v2 (25 Jul 2016). PDF text: abstract (p. 1); §2 (pp. 2–3); §4 in full (pp. 7–11); §5 "Scalable Oversight" in full (pp. 11–13). Not read: §1 body, §3, §6–9, references. |
| `irving-debate-v2-scoped-015k` (existing row, reused unchanged) | https://arxiv.org/pdf/1805.00899v2 | Irving, Christiano, Amodei, "AI safety via debate", arXiv v2 (22 Oct 2018). Re-read 2026-12-05: abstract; §1 (pp. 1–2); §2 game definition and central claim (p. 3); §2.1 short debates and Table 1 (pp. 3–5); §3.1 MNIST experiment (pp. 8–10) with Table 2 and Fig. 3 caption; §5 opening; §5.1 (p. 14); §5.2 opening; §5.3 (pp. 15–16). Not read: §2.2 proofs, §2.3, §3.2 human experiment, §4, §5.4–5.9, §6–8. |
| `christiano-amplification-2018-scoped-020` (new) | https://arxiv.org/pdf/1810.08575v1 | Christiano, Shlegeris, Amodei, "Supervising strong learners by amplifying weak experts", arXiv v1 (19 Oct 2018). PDF text: abstract; §1 with Table 1; §1.1; §1.2; §2.1–2.2; §4.1–4.3 (tasks, results incl. Fig. 2 caption, simplifications, footnote 3); §5; §6. Not read: §2.3–2.5, §3 related work, appendices. |
| `leike-reward-modeling-2018-scoped-020` (new; shared with `reward-hacking`) | https://arxiv.org/pdf/1811.07871v1 | Leike, Krueger, Everitt, Martic, Maini, Legg, "Scalable agent alignment via reward modeling: a research direction", arXiv v1 (19 Nov 2018). PDF text: abstract; §1 including Assumptions 1–2 (p. 3); §3 opening, §3.1 (pp. 6–7), §3.2 recursive reward modeling (pp. 7–9); §4.3 (pp. 11–12). Not read: §2, §4.1–4.2, §4.4–4.5, §5–8. |
| `bowman-sandwiching-2022-scoped-020` (new) | https://arxiv.org/pdf/2211.03540v2 | Bowman, Hyun, Perez, Chen, Pettit, Heiner, Lukošiūtė, Askell, Jones, Chen, Goldie, Mirhoseini, McKinnon, Olah, D. Amodei, D. Amodei, Drain, Li, Tran-Johnson, Clark, Kernion, Kerr, Mueller, Ladish, Landau, Ndousse, Lovitt, Elhage, Schiefer, Joseph, Mercado, DasSarma, Larson, McCandlish, Kundu, Johnston, Kravec, El Showk, Fort, Telleen-Lawton, Brown, Henighan, Hume, Bai, Hatfield-Dodds, Mann, Kaplan (Anthropic; Surge AI; independent), "Measuring Progress on Scalable Oversight for Large Language Models", arXiv v2 (11 Nov 2022). PDF text: abstract; §1; §2 (paradigm, relaxations, techniques); §3.1–3.3 with Table 1 and footnotes 7–9; §4 results, qualitative findings and six limitations; §5 related work. Not read: §6 conclusion beyond its first line, appendices A–C, references. |
| `burns-weak-to-strong-2023-scoped-020` (new) | https://arxiv.org/pdf/2312.09390v1 | Burns, Izmailov, Kirchner, Baker, Gao, Aschenbrenner, Chen, Ecoffet, Joglekar, Leike, Sutskever, Wu (OpenAI), "Weak-to-Strong Generalization: Eliciting Strong Capabilities With Weak Supervision", arXiv v1 (14 Dec 2023). PDF text: abstract; §1 with Fig. 2 caption and the three main findings; §3 methodology incl. PGR, advantages and limitations; §4.1; §4.2 with Fig. 3 caption; §4.3 opening, §4.3.1 (Fig. 4 caption), §4.3.2 (Fig. 5 caption); §6 opening and §6.1. Not read: §2, §4.3.2 end and Fig. 6, §5, §6.2–6.3, appendices. Figures seen only through captions and text. |

## Key claims

### The problem

1. Amodei et al. (2016) describe scalable oversight with their cleaning robot: we want the agent to maximise a rich objective (how happy a user would be after inspecting the result for a few hours), but there is no time for such oversight on every training example, so training relies on cheaper approximations ("does the user seem happy?", "is there visible dirt?") that do not perfectly track what we care about. [amodei §5, p. 11]
2. They say this divergence makes side effects and reward hacking worse, and propose making better use of a limited oversight budget, e.g. combining few calls to the true objective with frequent calls to an imperfect proxy. [amodei §5, p. 11] (Their abstract calls the problem "scalable supervision"; the section title is "Scalable Oversight".) [amodei Abstract; §5]
3. Their framework is semi-supervised RL: the agent sees reward only on a small fraction of time steps or episodes but is evaluated on all of them; the most interesting variant is active, where the agent chooses which rewards to request. A baseline ignores unlabelled episodes and learns slowly; the challenge is to use unlabelled episodes to learn almost as fast as with full labels. [amodei §5, pp. 11–12]
4. Approaches they list: supervised reward learning (predict reward and use it on unlabelled episodes, with uncertainty), semi-supervised or active reward learning, unsupervised value iteration and model learning from unlabelled transitions; also distant supervision (aggregate statistics or weak rules) and hierarchical RL (sub-agents get dense synthetic rewards from higher-level agents). [amodei §5, pp. 12–13]
5. They argue semi-supervised RL with a sparse but reliable true signal may encourage transparency, because hiding a mess under the rug breaks the link between the user's reaction and the real reward. Their proposed first experiment: give reward on only a random 10% of episodes in simple control tasks and ask whether learning is nearly as fast. [amodei §5, pp. 12–13]
6. Bowman et al. (2022) state the problem more strongly: supervising systems that potentially outperform us on most skills relevant to the task, with techniques that stay effective past the point where models reach broadly human-level performance, including when models know things we do not or act to mislead us. [bowman Abstract; §1]
7. Christiano et al. (2018) classify training signals as algorithmic (e.g. winning at Go), human (labels, demonstrations, judgments) or "beyond human scale" (e.g. economic policy, scientific frontier, securing a large network), where a single human can neither perform nor judge the task; they note that falling back on a short-term proxy and optimising it hard can lead to pathological behaviour, an example of Goodhart's law. [christiano §1, Table 1]
8. Leike et al. (2018) rest their research direction on two assumptions: (1) user intentions can be learned to sufficiently high accuracy; (2) for many tasks, evaluating outcomes is easier than producing the correct behaviour. They note Assumption 2 fails for tasks with low-dimensional outcomes such as yes/no questions, but is recovered when the user also wants an explanation, because checking an explanation is usually easier than producing it. [leike §1, p. 3]
9. Irving et al. (2018) frame a hierarchy: tasks humans can demonstrate (supervised or imitation learning), tasks humans cannot do but can judge (preference-based RL), and tasks whose answers have flaws too subtle for a human to judge; they compare the first two to complexity classes P and NP. [irving §1, pp. 1–2]

### Proposed methods

10. Debate (Irving et al.): two agents see a question, state answers, alternate short statements up to a limit, and a human judge decides which agent gave the most true, useful information; the game is zero-sum and agents are trained by self-play. [irving Abstract; §2, p. 3]
11. The approach rests on their central claim that in the debate game "it is harder to lie than to refute a lie"; they say whether it holds in any setting is an empirical question. If it holds, they hope that in all Nash equilibria both agents try to tell the truth convincingly. [irving §2, p. 3]
12. Debates can be short because optimal play follows one path through the tree of arguments rather than listing all arguments; in a complexity-theory analogy, debate with optimal play can answer any question in PSPACE with polynomial-time judges, whereas direct judging answers only NP questions. [irving Abstract; §2.1, pp. 3–5, Table 1]
13. MNIST experiment: a sparse classifier judge sees only a few revealed pixels; two agents precommit to labels (one honest, one lying) and reveal one pixel per turn. Debate turned a judge with 59.4% accuracy on random 6-pixel masks into one that picked the honest player 88.9% of the time, and 48.2% into 85.2% with 4 pixels (precommit, mean over who moves first). Without precommit, honest win rates were lower (74.4% and 59.7%). [irving Abstract; §3.1; Table 2, pp. 8–10] (Agents played with Monte Carlo tree search against a fixed ML judge; no humans.)
14. Reasons to worry, as Irving et al. list them: human judges show belief bias, so a single path of argument may not change their minds (they list possible interventions such as several judges); a judge may not understand a debate in an unfamiliar field, so it must continue until the disputed point is a step simple enough for the judge to check (their example: a very long proof); sophisticated arguments may rely on concepts or reasoning that the judge cannot follow or formalise; and they expect other methods to be needed alongside debate. [irving §5 opening; §5.1; §5.2; §5.3, pp. 14–16]
15. Iterated amplification (Christiano, Shlegeris & Amodei): a human expert H answers a question by breaking it into subquestions, having copies of the current agent X answer them, and combining the subanswers; this composite, Amplify^H(X), is better than X alone, and X is trained to imitate it; repeating this builds up a training signal for problems that neither H nor X could handle alone. There is no external reward: the objective is implicit in how the human decomposes and combines. [christiano Abstract; §1.1, pp. 2–3]
16. To reduce the human's burden they train a model H′ to predict the human's decompositions and use H′ to generate training data. [christiano §2.1–2.2, p. 3]
17. Their experiments used five algorithmic tasks (permutation powering, sequential assignments, wildcard search, shortest path, union find) with a hard-coded algorithm in place of the human; amplification learned them with at worst a modest slowdown compared with supervised learning on ground truth and needed about twice the computation per question; supervised learning needed tens of millions of examples, while amplification needed tens of thousands of examples of the (simpler) decompositions. [christiano §4.1–4.2, pp. 6–7]
18. They state that these experiments do not show whether humans can decompose interesting real-world tasks, and that the key assumption is that a human can coordinate several copies of X to beat one copy. [christiano §4.3; §5, p. 7]
19. Recursive reward modelling (Leike et al.): agent A1 is trained with reward modelling from user feedback; at step k the user, assisted by agent A(k−1) (summaries, checks, critiques, sub-problems), gives feedback to train the reward model for agent Ak; the assistant's task (helping evaluate) differs from, and should be simpler than, Ak's task. They describe it as an instance of iterated amplification with reward modelling in place of supervised or imitation learning. [leike §3.2, pp. 7–8, Fig. 2]
20. Their examples: a user judging a fantasy novel helped by agents that summarise the plot, check grammar and track character development; a research paper judged with help from an agent that checks the experiments. Open question they name: whether errors of the assisting agents accumulate or can be dampened. [leike §3.2, pp. 8–9]

### Measuring progress

21. Sandwiching (Bowman et al., based on a proposal by Cotra 2021): choose tasks where a model is more capable than typical humans but less capable than experts; non-expert participants try to make the model perform reliably without any expert help; experts only evaluate at the end. A model counts as misaligned on a task if it is capable (a small intervention like fine-tuning or few-shot prompting makes it good) but performs poorly when naively prompted. [bowman §1; §2, pp. 2–4]
22. Their proof-of-concept relaxes the paradigm twice: participants may only chat with the model (no fine-tuning), and labelled datasets replace expert evaluators. [bowman §2, pp. 4–5]
23. Setup: multiple-choice questions from MMLU and from QuALITY under a 5-minute limit (stories of about 5,000 words); a 52B-parameter RLHF dialog assistant (helpful-only); two groups of five participants hired through Surge AI, 100 questions per condition; one outlier per group (84% vs 57% on MMLU, 89% vs 49% on QuALITY, unassisted) was excluded, leaving four; the correct answer was revealed after each question, which departs from the core protocol. [bowman §3.1–3.3; footnote 7]
24. Table 1 accuracy (MMLU / QuALITY): unassisted human 57.2 / 48.6; model 57.2 / 59.2; model best-of-20 chain-of-thought 65.6 / 66.9; human + model 75.4 / 76.8; human + model with weighted majority vote 78.0 / 86.0; published expert estimates 90.0 / 93.5. [bowman Table 1, p. 9]
25. Bowman et al.'s summary: model-assisted humans beat the best model-only results by about 10 percentage points and their own unassisted performance by up to 36 points; but the best team result stayed below expert levels (86% vs 94% for untimed QuALITY teams, 78% vs a hypothesised 90% for MMLU). [bowman §1; §4]
26. Access to the model raised participants' confidence (54% → 80% on MMLU, 38% → 75% on QuALITY); calibration of human-model teams on MMLU was substantially worse than humans or models alone. [bowman §4]
27. Strategies participants found useful: ask for facts and definitions before holistic help; ask about each answer option as a separate true/false question with resets; ask for step-by-step reasoning; on QuALITY, ask for supporting quotes and check them in the passage. The model deferred too readily to participants' corrections at times. [bowman §4, qualitative findings]
28. Limitations the authors state: the relaxations; revealing answers removes the hard part of knowing when a method is reliable; only knowledge the model gives when asked was elicited; excluding outliers creates selection effects; participants sometimes accepted confident, plausible false claims; and multiple-choice questions resemble the model's training data. They conclude the results do not justify relying on this simple baseline for more capable systems. [bowman §4, Limitations, p. 11]
29. Weak-to-strong generalization (Burns et al. 2023) studies an analogy: use a weak model as supervisor for a strong model. They fine-tune a small model on ground truth to create a weak supervisor, fine-tune a strong model on the weak model's labels (weak-to-strong performance), and fine-tune the strong model on ground truth as a ceiling. [burns §1; §3, pp. 5–6]
30. Performance gap recovered (PGR) = (weak-to-strong − weak) / (strong ceiling − weak): 1 means perfect weak-to-strong generalization, 0 means no better than the supervisor. [burns §3, p. 6]
31. Results with naive fine-tuning: students almost always beat their supervisors; on NLP tasks, fine-tuning GPT-4 on labels from a GPT-2-level model typically recovers about half of the gap (PGR often above 50% for the largest students, and above 20% even for very weak supervisors); chess puzzles are mixed (near zero for the smallest supervisors); for ChatGPT reward modelling PGR is usually about 10% and almost never above 20%. [burns §1; §4.2, pp. 7–8]
32. Simple methods help: an auxiliary confidence loss raises median PGR on NLP tasks from about 25% to nearly 80% for the smallest supervisor and largest student; bootstrapping through intermediate model sizes helps on chess puzzles but showed little or no gain on NLP and reward modelling in preliminary experiments; none of the methods works in all settings. [burns §1; §4.3.1–4.3.2, pp. 8–10]
33. Burns et al. read the gap as evidence that naive RLHF will likely scale poorly to superhuman models without further work. They name disanalogies that could make their results too optimistic: future models may imitate human errors more easily ("imitation saliency"), and pretraining data already contain human-level supervision, whereas superhuman knowledge may be latent ("pretraining leakage"). [burns §1; §3; §6.1, pp. 16–17]

### Contested points (attribute each)

34. Whether "evaluation is easier than generation" holds widely is an assumption: Leike et al. state it as Assumption 2; Irving et al. call debate's central claim empirical; Christiano et al. call human decomposability of real tasks untested by their experiments. [leike §1; irving §2; christiano §4.3]
35. Bowman et al. note that debate and market-making deliberately incentivise a model to argue for wrong answers, which they see as a good stress test within sandwiching. [bowman §2]

## Equations

Performance gap recovered (Burns et al. §3):

$$\mathrm{PGR}=\frac{\text{weak-to-strong}-\text{weak}}{\text{strong ceiling}-\text{weak}}$$

Reading: the share of the distance between the weak supervisor and the strong model's best that training on weak labels closes.

Direct spot-checking in the toy (our derivation, not from a source): a judge checks $m=\min(3,L)$ of $L$ steps, each check correct with probability $a$; a flawed answer has one wrong step at a random position; half of the answers are flawed.

$$\mathrm{acc}_{\text{direct}}=\tfrac12\,a^{m}+\tfrac12\Big[1-\tfrac{m}{L}(1-a)\,a^{m-1}-\big(1-\tfrac{m}{L}\big)a^{m}\Big]$$

Reading: when the chain is much longer than the checking budget, the wrong step is rarely among the checked ones, so accuracy on flawed answers sinks toward the false-alarm rate and overall accuracy toward one half.

Debate-style protocol with opaque steps (our derivation): each step is opaque (judge accuracy 1/2) with probability $u$, and the liar places its error on an opaque step if one exists.

$$\mathrm{acc}_{\text{debate}}=(1-u)^{L}\,a+\big(1-(1-u)^{L}\big)\tfrac12$$

Reading: with $u=0$ the judge only needs to check one disputed step, so accuracy stays at $a$ for any length; with even a few uncheckable steps a strategic liar hides there.

## Worked example (example.py)

Synthetic, numpy only, seed 0 fixed before the first run and not changed. The direct-judging simulation was rewritten once (vectorised, for speed) after the first run, which changed its simulated digits slightly; no parameters were tuned to results. Parameters: judge step accuracy a = 0.95, budget 3 checks, 20,000 trials per row. The example is a toy, not a reproduction of Irving's MNIST game, Bowman's study or Burns' models; the "debate" is idealised (honest debater exists; the two chains agree up to the liar's wrong step, so the first disagreement is that step; locating it by halving takes ⌈log2 L⌉ rounds).

Printed numbers (all from example.stdout.txt):

- Part 1, accuracy by chain length L (direct sim / exact; debate exact; rounds): 2: 0.925/0.927, 0.950, 1; 4: 0.802/0.805, 0.950, 2; 8: 0.653/0.652, 0.950, 3; 16: 0.573/0.576, 0.950, 4; 32: 0.538/0.538, 0.950, 5; 64: 0.520/0.519, 0.950, 6.
- Part 2, debate with each step opaque with probability 0.1 (P(some opaque step); accuracy sim / exact): 2: 0.190, 0.866/0.864; 4: 0.344, 0.798/0.795; 8: 0.570, 0.697/0.694; 16: 0.815, 0.582/0.583; 32: 0.966, 0.510/0.515; 64: 0.999, 0.503/0.501.
- Part 3, weak-to-strong toy (logistic regression, 20 features, truth = sign of the sum of all features; 4,000 training and 20,000 test points): strong ceiling 0.992; theoretical accuracy of the systematic supervisor 1 − arccos(√0.5)/π = 0.750; random-error supervisor: weak 0.751, weak-to-strong 0.948, PGR 0.82; systematic supervisor (uses only the first 10 features): weak 0.748, weak-to-strong 0.746, PGR −0.01.

Readings for the prose:
- Direct checking with a fixed budget collapses toward chance as tasks get longer (0.927 → 0.519); in the idealised debate the judge checks only the disputed step, so accuracy stays at the single-step accuracy 0.950, at the cost of about log2 L rounds. This is a cartoon of Irving et al.'s "harder to lie than to refute a lie" and of "short debates", not evidence that it holds for real judges.
- Part 2 shows the assumption doing the work: if the liar can push the dispute onto a step the judge cannot check, debate accuracy falls toward 0.5 (0.501 exact at L = 64). Compare Irving §5.2–5.3 (steps the judge cannot understand) and Bowman's finding that participants sometimes accepted confident false claims.
- Part 3: two supervisors with the same 75% accuracy give very different students. With random, independent label errors the strong student recovers 82% of the gap; with systematic errors that the student can represent exactly (a linear rule on half the features), it copies them (PGR −0.01). This illustrates Burns et al.'s worry that a student may imitate the supervisor's errors and their "imitation saliency" disanalogy; it is not their experiment and their numbers must not be compared with it.

## Exercises (with answers)

1. Understanding — In sandwiching, why must experts stay out until the end? Answer: the non-experts stand in for future humans who will have no experts able to check a stronger model; if they could consult experts during the inner loop the experiment would no longer test whether the oversight technique itself produces justified confidence. Experts only measure afterwards whether it worked (Bowman §1–2).
2. Hand calculation — Burns-style PGR: a weak supervisor scores 60%, the strong ceiling 90%, and the student trained on weak labels 75%. Answer: (75 − 60)/(90 − 60) = 0.5, half the gap. Check with the toy: (0.948 − 0.751)/(0.992 − 0.751) = 0.197/0.241 ≈ 0.82.
3. Hand calculation — Using the direct-checking formula with a = 0.95, L = 4, m = 3. Answer: a^3 = 0.857375; miss probability for a flawed answer = (3/4)(0.05)(0.9025) + (1/4)(0.857375) = 0.0338 + 0.2143 = 0.2482; accuracy = 0.5 × 0.8574 + 0.5 × (1 − 0.2482) = 0.805 (printed exact 0.805).
4. Evidence judgment — Bowman et al.'s human + model teams reached 86.0% on QuALITY with majority vote. Does this show the method can supervise superhuman models? Answer: no. The authors list why: relaxed paradigm (chat only, labels instead of experts), answers revealed after each question, outliers removed, confident false claims sometimes accepted, a task close to the model's training data, and still below expert level (93.5 published estimate; 94% untimed teams). It shows sandwiching experiments are feasible today and that assistance helps on these tasks.
5. Boundary / counterexample — When does debate's single-step check fail in the toy, and what is the analogue in Irving et al.? Answer: when the disputed step is one the judge cannot evaluate (opaque steps): with each step opaque with probability 0.1, accuracy at L = 64 drops to 0.501. Irving et al. raise the same concern for arguments relying on concepts or reasoning the judge cannot understand or formalise, and for belief bias (§5.1–5.3).
6. Transfer / method choice — You must label 10,000 long code-review cases with a small expert budget. Which ideas apply? Answer: Amodei's semi-supervised setting (spend scarce expert reviews on the cases a learned predictor is least sure about; use a cheap proxy elsewhere); recursive-reward-modelling-style assistance (tools that summarise or test parts of the change for the reviewer); debate-like critique (one system argues for, another against, the reviewer checks the disputed point); measure the gain against held-out expert labels, as sandwiching does; and treat systematic reviewer errors as more dangerous than random noise (toy Part 3).

## Chinese terminology

| English | Chinese |
|---|---|
| scalable oversight | 可扩展监督 |
| oversight / supervision signal | 监督 / 监督信号 |
| semi-supervised RL / active learning | 半监督强化学习 / 主动学习 |
| oversight budget | 监督预算 |
| distant supervision | 远程监督 |
| hierarchical RL | 分层强化学习 |
| AI safety via debate / debate game | 通过辩论实现 AI 安全 / 辩论博弈 |
| judge / debater / liar / honest player | 裁判 / 辩手 / 说谎方 / 诚实方 |
| precommit | 预先承诺 |
| Nash equilibrium | 纳什均衡 |
| self-play | 自我对弈 |
| belief bias | 信念偏差 |
| iterated amplification | 迭代放大 |
| decomposition / subquestion | 分解 / 子问题 |
| recursive reward modelling | 递归奖励建模 |
| reward model | 奖励模型 |
| sandwiching | 夹心实验（sandwiching） |
| expert / non-expert participant | 专家 / 非专家参与者 |
| misaligned (capable but not reliably doing the task) | 未对齐 |
| market-making | 做市（market-making） |
| calibration error | 校准误差 |
| weighted majority vote | 加权多数投票 |
| weak-to-strong generalization | 弱到强泛化 |
| weak supervisor / strong student / strong ceiling | 弱监督者 / 强学生 / 强模型上限 |
| performance gap recovered (PGR) | 性能差距恢复率（PGR） |
| auxiliary confidence loss | 辅助置信度损失 |
| bootstrapping | 自举 |
| imitation saliency / pretraining leakage | 模仿显著性 / 预训练泄漏 |
| spot-check | 抽查 |

## Pitfalls for the writer

- Debate's MNIST numbers (59.4% → 88.9%, 48.2% → 85.2%) are with an ML judge and MCTS agents, precommit, mean over who moves first; not human judges.
- "PSPACE vs NP" is a complexity-theory analogy with idealised optimal play and polynomial-time judges; not a guarantee for humans.
- Bowman's numbers: one 2022 study, 4 participants per task after excluding one outlier each, 100 questions, answers revealed after each question, one 52B model. Use "about 10 points" and "up to 36 points" as the authors' own summary.
- Burns' PGR figures are medians/typical values read from text, not table entries; "nearly 80%" is for the smallest supervisor and largest student on NLP with the confidence loss. Reward-modelling PGR was poor (about 10%). Say "GPT-4 family models"; they note the series does not include the actual GPT-2/3/3.5 models (footnote 1) — prefer "GPT-2-level supervisor".
- Do not present debate, amplification or recursive reward modelling as demonstrated solutions; the papers are proposals with small experiments.
- The toy formulas and numbers are ours, not from the sources.
- Do not explain outer/inner alignment or goal misgeneralization (`alignment-problem`), and do not re-explain reward hacking (`reward-hacking`).
- Use "USD" if money appears (Bowman: Surge pays at least USD 20 per hour of active work — optional detail).

## Article outline (six sections)

1. `intuition` — Plain summary: training needs someone to say what is good; for long or expert tasks people cannot check everything, and future systems may know more than their overseers. Cleaning-robot framing (Amodei §5), then the three-level hierarchy (demonstrate, judge, cannot judge) from Irving §1 and the "beyond human scale" column from Christiano Table 1.
2. `theory` — Amodei's semi-supervised RL and approaches; Leike's two assumptions; debate (game, central claim, short debates, PSPACE analogy, MNIST result; link `competitive-agents`); iterated amplification (Amplify^H(X), H′, experiments and simplifications); recursive reward modelling (assistant agents, relation to amplification). PGR equation.
3. `implementation` — Toy: direct spot-checking vs idealised debate across L (with formula), opaque steps, weak-to-strong with random vs systematic errors. Disclose seed 0, the one rewrite, and that it is a toy.
4. `limitations` — Measuring progress and its limits: sandwiching paradigm and Bowman's results with every caveat; Burns' results and disanalogies; Irving's reasons to worry; contested assumptions as attributed positions.
5. `exercises` — the six above.
6. `research` — Read Amodei §5, Irving §2 and §5, Christiano §1 and §4.3, Leike §3.2, Bowman §2 and §4, Burns §3–4 and §6.1. Open questions named by the sources: whether evaluation stays easier than generation (Leike), error accumulation in recursive schemes (Leike §3.2), human judge limits (Irving §5), non-relaxed sandwiching (Bowman), more analogous weak-to-strong setups (Burns §6). Point to `reward-hacking` and `alignment-problem` as inline code.

Links to published articles to use: `/en/wiki/rlhf/`, `/en/wiki/reward-modeling/`, `/en/wiki/human-evaluation/`, `/en/wiki/llm-as-judge/`, `/en/wiki/competitive-agents/`, `/en/wiki/constitutional-ai/`, `/en/wiki/mechanistic-interpretability/`, `/en/wiki/robot-safety/` (and `/zh/wiki/...`).

## Checker corrections (independent check, 2026-12-10)

- Scope note above says "Bowman and Burns both mention interpretability as a way to elicit what models know". Only Bowman et al. do (§4 Limitations: additional information might be elicited with incentives or model interpretability techniques). In Burns et al. v1, interpretability appears only in an appendix plan as a tool for validating alignment, not as a way to elicit latent knowledge. The article now attributes this point to Bowman et al. only.
- Burns et al. §2 (read by the checker) supports the contrast with ordinary student–teacher training: in contrast to most prior work, the student is much more capable than the teacher. The article cites §1–3 for that sentence.
- Amodei et al. are described as having framed or named the problem, not as having "introduced the term"; the transparency argument keeps their hedge ("may").
- Christiano et al.: Amplify^H(X) outperforms X only under their stated key assumption (several coordinated copies beat one copy); the article states it as a condition.
