# continual-learning — fact sheet (batch 020)

Research by a Claude subagent on 2026-12-06. Prose is to be written by Gemini (Neon) from this file only; an independent Claude agent checks it afterwards. Every fact below carries a locator into a source that was fetched and read. Use only these facts and keep every hedge.

## Scope

**This article answers:** what continual (lifelong) learning is — one model learning a sequence of tasks, seeing only the current task's data, without catastrophically forgetting earlier tasks; why plain sequential training forgets; how evaluation works (the accuracy matrix, average accuracy, backward and forward transfer); the three scenarios of van de Ven & Tolias (task-, domain-, class-incremental); and three families of remedies with one representative each: regularisation (elastic weight consolidation, EWC), replay of stored data (GEM's episodic memory; CLEAR's experience replay in RL), and task-specific components. Limits: the stability–plasticity trade-off, dependence on scenario and on hyperparameters, memory and privacy costs of replay, and evaluation that is hard to compare.

**Not here (neighbours):**
- Published, link these: [Concept drift](/en/wiki/concept-drift/) (`/zh/wiki/concept-drift/`) — a changing target in a data stream; continual learning instead cares about keeping old tasks (the relationship already exists in the catalogue); [Online learning](/en/wiki/online-learning/) — predict, get feedback, update; GEM's setting sees each example once (claim 14); [Experience replay](/en/wiki/experience-replay/) — the RL buffer for data efficiency; here replay is used against forgetting (claims 24–26); [Multi-task learning](/en/wiki/multi-task-learning/) — all tasks' data available at once (EWC's "multitask learning paradigm", claim 4) and the "joint training" upper bound; [Transfer learning](/en/wiki/transfer-learning/) — forward transfer; [Regularization](/en/wiki/regularization/) — EWC is a weighted quadratic penalty; a uniform L2 penalty is the contrast in claim 10; [Knowledge distillation](/en/wiki/knowledge-distillation/) — LwF's soft targets (claim 21); [The Hessian](/en/wiki/hessian/) and [Bayes' theorem](/en/wiki/bayes-theorem/) — EWC's derivation; [Multilayer perceptron](/en/wiki/multilayer-perceptron/), [SGD](/en/wiki/sgd/), [Softmax](/en/wiki/softmax/), [Cross-entropy](/en/wiki/cross-entropy/) — the example's model and loss; [Nearest centroid](/en/wiki/nearest-centroid/) — iCaRL's nearest-class-mean rule (claim 22); [Domain adaptation](/en/wiki/domain-adaptation/).
- Batch-020 siblings, write as inline code only: `meta-learning` (Hospedales et al. treat meta-learning for continual learning; name only, no claims beyond "see also"), `open-ended-learning`.

## Kind, level, titles

- kind `concept`, level `intermediate`.
- en title: "Continual learning: new tasks without forgetting old ones"
- zh title: "持续学习：学新任务，不忘旧任务"
- en description: "Learning a sequence of tasks without catastrophic forgetting: the three scenarios, EWC's weighted penalty and replay, measured with an accuracy matrix on synthetic tasks."
- zh description: "按顺序学习多个任务而不发生灾难性遗忘：三种场景、EWC 的加权惩罚与回放，并在合成任务上用准确率矩阵衡量。"

## Sources (read 2026-12-06)

| ID | Work | URL for reference links |
|---|---|---|
| `kirkpatrick-ewc-2017-scoped-020` | J. Kirkpatrick, R. Pascanu, N. Rabinowitz, J. Veness et al. (DeepMind; Imperial College), "Overcoming catastrophic forgetting in neural networks", arXiv:1612.00796v2 (25 Jan 2017), 13 pp. Published in PNAS 2017 (van de Ven & Tolias's reference list gives "Proceedings of the National Academy of Sciences … 2017"); the PNAS version itself was not read. | https://arxiv.org/abs/1612.00796v2 |
| `vandeven-three-scenarios-2019-scoped-020` | G. M. van de Ven & A. S. Tolias, "Three scenarios for continual learning", arXiv:1904.07734v1 (15 Apr 2019), 18 pp.; extended version of a NeurIPS 2018 Continual Learning workshop paper. | https://arxiv.org/abs/1904.07734v1 |
| `lopezpaz-gem-2017-scoped-020` | D. Lopez-Paz & M. Ranzato, "Gradient Episodic Memory for Continual Learning", NIPS 2017; arXiv:1706.08840v6 (13 Sep 2022), 17 pp. | https://arxiv.org/abs/1706.08840v6 |
| `rolnick-clear-2019-scoped-020` | D. Rolnick, A. Ahuja, J. Schwarz, T. P. Lillicrap & G. Wayne, "Experience Replay for Continual Learning", NeurIPS 2019; arXiv:1811.11682v2 (26 Nov 2019), 14 pp. | https://arxiv.org/abs/1811.11682v2 |

All four read as pdftotext output of the arXiv PDFs; page = PDF page.

**Not read (never cite; mention only as "cited by"):** McCloskey & Cohen 1989 and French 1999 (only as the term's origin cited by Kirkpatrick et al. and Lopez-Paz & Ranzato); Grossberg 1982 (stability–plasticity dilemma, cited by Rolnick et al.); Zenke et al. 2017 (SI), Li & Hoiem (LwF), Shin et al. (DGR), Rebuffi et al. (iCaRL), Masse et al. (XdG), Progress & Compress — only as described by the read papers; the PNAS version of EWC; EWC appendices; van de Ven & Tolias appendices A–D; GEM appendices A–B and Table 3's cell values; CLEAR appendices and Figure 7 table cells.

## Key claims

### The problem
1. Kirkpatrick et al. define continual learning as the ability to learn consecutive tasks without forgetting how to perform previously trained tasks, and write that it had been widely thought that catastrophic forgetting is an inevitable feature of connectionist models. [kirkpatrick-ewc-2017-scoped-020 p. 1, abstract and §1]
2. They describe catastrophic forgetting as knowledge of a previous task (A) being abruptly lost as information for the current task (B) is incorporated, because weights important for A are changed to meet B's objectives; they cite McCloskey & Cohen (1989) and French (1999), among others, for the term. [kirkpatrick p. 1, §1] Lopez-Paz & Ranzato likewise cite McCloskey & Cohen (1989) for "catastrophic forgetting". [lopezpaz-gem-2017-scoped-020 p. 1, §1] (These 1989/1999 works were not read: attribute only as "cited by".)
3. Rolnick et al. frame the goal as balancing plasticity (acquiring new knowledge) and stability (preserving old knowledge) — the stability–plasticity dilemma, which they attribute to Grossberg — and call catastrophic forgetting the failure of stability. [rolnick-clear-2019-scoped-020 p. 1, abstract and §1]
4. Kirkpatrick et al. note that forgetting does not occur when data from all tasks are available together and interleaved (the multitask regime); with sequential tasks this would require storing and replaying data, which they call impractical for many tasks because memory would grow with the number of tasks. [kirkpatrick p. 1, §1]
5. Rolnick et al. separate interference (tasks being incompatible or mutually helpful within one model) from forgetting (a task's performance drops because training on a later task overwrites it); in their DMLab experiment separate and simultaneous training differed little, while sequential training showed very dramatic forgetting. [rolnick pp. 3–4, §4.1, Fig. 1]

### Evaluation
6. Lopez-Paz & Ranzato build an accuracy matrix R ∈ ℝ^{T×T}, where R_{i,j} is test accuracy on task j after learning task i, and define average accuracy ACC = (1/T) Σ_i R_{T,i}, backward transfer BWT = (1/(T−1)) Σ_{i<T} (R_{T,i} − R_{i,i}) and forward transfer FWT = (1/(T−1)) Σ_{i≥2} (R_{i−1,i} − b̄_i), with b̄ the accuracy at random initialisation; large negative backward transfer is what they call (catastrophic) forgetting. [lopezpaz pp. 2–3, §2, Eqs. 2–4]
7. They argue most prior work used few tasks, many examples per task, several passes, and reported only average performance; they instead study many tasks, few examples, a single pass, and report transfer and forgetting. [lopezpaz p. 2, §2]
8. Van de Ven & Tolias write that differing evaluation protocols make methods hard to compare, that many claim "state-of-the-art", and that EWC is reported to perform well in some studies and to fail dramatically in others. [vandeven-three-scenarios-2019-scoped-020 p. 1, abstract and §1]

### Three scenarios (van de Ven & Tolias)
9. They distinguish three scenarios by what is required at test time: task-incremental learning (Task-IL) — task identity is provided; domain-incremental learning (Domain-IL) — task identity is not provided but only the task at hand must be solved; class-incremental learning (Class-IL) — the model must solve each task seen so far and infer which task it is facing. They present these as of increasing difficulty and note any sequence of well-defined tasks can be run in each scenario. [vandeven p. 2, §2, Table 1; p. 3, §2.2]
10. Task-IL typically uses a "multi-headed" output layer, one set of output units per task; Domain-IL's typical example keeps task structure fixed while the input distribution changes; Class-IL includes incrementally learning new classes. [vandeven p. 2, §2]
11. For split MNIST (five two-way tasks) the scenarios become: with the task given, first or second class; with the task unknown, first or second class (odd vs even digit); with the task unknown, which digit 0–9. [vandeven p. 3, Table 2]
12. The scenarios assume clear task boundaries during training; without them (gradual transitions) the authors say the scenarios no longer apply and the problem becomes less structured and potentially harder. [vandeven p. 3, §2.3]

### Families of methods
13. Regularisation: Kirkpatrick et al.'s elastic weight consolidation (EWC) slows learning on weights according to their importance for previous tasks; it is motivated by task-specific synaptic consolidation in the mammalian neocortex, which they describe from cited neuroscience evidence. [kirkpatrick pp. 1–2, §1]
14. Lopez-Paz & Ranzato's setting: the learner observes a continuum of (x, t, y) triplets, example by example, with a task descriptor t; the data are not i.i.d. because a whole sequence from one task may arrive before the switch, and they assume each triplet is locally i.i.d. within its task. [lopezpaz pp. 1–2, §1–§2]
15. EWC's rationale: over-parameterisation makes it likely that a good solution for task B lies near the solution θ*_A for task A, so EWC keeps parameters in a low-error region for A — a quadratic penalty imagined as a spring anchoring the parameters, stiffer for the parameters that matter most for A. [kirkpatrick p. 2, §2]
16. Derivation: with Bayes' rule, log p(θ|D) = log p(D_B|θ) + log p(θ|D_A) − log p(D_B), so information about A sits in the posterior p(θ|D_A); EWC approximates it (Laplace approximation, after MacKay) by a Gaussian with mean θ*_A and diagonal precision given by the diagonal of the Fisher information matrix F. [kirkpatrick pp. 2–3, §2, Eqs. 1–2]
17. The authors list three properties of F: it equals the second derivative of the loss near a minimum, can be computed from first-order derivatives alone, and is positive semi-definite. The EWC loss is L(θ) = L_B(θ) + Σ_i (λ/2) F_i (θ_i − θ*_{A,i})², where λ sets how important the old task is relative to the new one; for a third task one can use two separate penalties or their sum. [kirkpatrick p. 3, §2, Eq. 3]
18. On permuted MNIST (each task a fixed random pixel permutation) plain SGD forgot task A, a uniform L2 penalty protected A but could not learn B well because it "protects all weights equally", and EWC learned B without forgetting A; they report EWC scaled to many tasks with only modest growth in error, unlike SGD with dropout. [kirkpatrick pp. 3–4, §2.1, Fig. 2A–B]
19. In their Atari experiments (ten games, a DQN with a task-recognition module, EWC applied only to games with at least 20 million frames), plain gradient descent never learned more than one game and total human-normalised score stayed below one, while EWC agents learned several games — but did not reach the score of ten separately trained DQNs. [kirkpatrick pp. 4–6, §2.2, Fig. 3]
20. Kirkpatrick et al. themselves call the point estimate of the posterior variance (Laplace-style, diagonal) a significant weakness and suggest the method under-estimates parameter uncertainty; its run time is linear in the number of parameters and training examples. [kirkpatrick p. 6, §2.2; p. 7, §3]
21. Van de Ven & Tolias group methods as: task-specific components (e.g. context-dependent gating, XdG; limited to Task-IL because task identity is needed to select components); regularised optimisation (EWC, Online EWC, SI); modifying the training data by replay — LwF replays current inputs with soft targets from the previous model (a distillation idea), DGR generates inputs with a separately trained generative model, and "exact replay" stores past data, which is not always possible for privacy or memory reasons; and exemplars (iCaRL classifies by nearest class mean of stored data). [vandeven pp. 4–5, §3]
22. GEM keeps an episodic memory of the last m examples per task (total budget M) and treats the loss on each past task's memory as an inequality constraint that may not increase; it checks this through inner products between the current gradient g and each memory gradient g_k, and if any is negative projects g to the closest gradient (in squared ℓ2) satisfying all constraints, by solving a small dual quadratic program with as many variables as past tasks. [lopezpaz pp. 3–4, §3, Eqs. 5–11]
23. Lopez-Paz & Ranzato report that GEM minimised negative backward transfer and performed better than EWC with less computation on their MNIST permutations/rotations and incremental CIFAR-100 benchmarks (20 tasks, each example seen once); its stated drawbacks: no use of structured task descriptors, simple memory management, and one backward pass per past task per iteration. [lopezpaz p. 5, §4.1; p. 7, §4.4; p. 8, §6]
24. Rolnick et al.'s CLEAR mixes on-policy learning from new experience (plasticity) with off-policy learning from replayed experience plus behavioural cloning towards the past policy (stability); it does not need task identities or boundaries. [rolnick pp. 1–3, abstract, §1, §3]
25. They generally use a 50–50 mix of new and replayed experience, report performance not very sensitive to this ratio, and found 75–25 already gave significant resistance to forgetting while 100 % replay was extremely resistant at the cost of a slight drop in performance. [rolnick p. 3, §3; pp. 6–7, §4.4]
26. With reservoir sampling the buffer holds a uniform random sample of all past experience; in a 900-million-frame task sequence, buffers of 450, 50 and 5 million frames all performed well, with only the 5-million buffer showing a slight decrease in robustness to forgetting. [rolnick p. 7, §4.5, Fig. 6]
27. Rolnick et al. suggest methods may lie on a Pareto frontier: where storing a buffer is prohibitive, parameter-protection methods may be more suitable; and scenarios such as a changed action space could make any forgetting-prevention method harmful. [rolnick p. 9, §5]

### Results by scenario (van de Ven & Tolias)
28. Set-up: same MLP for all methods (2 hidden layers of 400 units for split MNIST, 1000 for permuted MNIST), Adam, 20 random seeds; baselines "None" (plain sequential training, i.e. fine-tuning, a lower bound) and "Offline" (training on all data so far, i.e. joint training, an upper bound); regularisation strength chosen by grid search. [vandeven pp. 5–6, §4.2; p. 7, Table 4 caption]
29. Split MNIST average accuracy (mean over 20 seeds): fine-tuning 87.19 % Task-IL, 59.21 % Domain-IL, 19.90 % Class-IL; EWC 98.64 %, 63.95 %, 20.01 %; DGR 99.50 %, 95.72 %, 90.79 %; iCaRL (memory budget 2000) 94.57 % Class-IL; offline 99.66 %, 98.42 %, 97.94 %. [vandeven p. 7, Table 4]
30. Permuted MNIST: fine-tuning 81.79 / 78.51 / 17.26 %; EWC 94.74 / 94.31 / 25.04 %; DGR+distill 97.51 / 97.35 / 96.38 %; offline 97.68 / 97.59 / 97.59 % (Task-IL / Domain-IL / Class-IL). [vandeven p. 7, Table 5]
31. Their conclusion: in Class-IL only replay-based methods gave acceptable results, and regularisation-based methods such as EWC and SI "completely fail" even on MNIST; on split MNIST they also struggle in Domain-IL; replay "might be an unavoidable tool" when task identity is not provided. They add the caveat that MNIST images are relatively easy to generate, so whether generative replay works as well on harder inputs is open. [vandeven p. 8, §6]
32. They obtained competitive EWC results on Task-IL split MNIST only after searching a much wider hyperparameter range (values several orders of magnitude larger than usual), explaining in a footnote that the easy tasks leave very small gradients and thus very small Fisher information. [vandeven p. 7, §5 and footnote 1]

## Equations (identical in en and zh)

$$
\mathcal{L}(\theta) = \mathcal{L}_B(\theta) + \sum_i \frac{\lambda}{2} F_i \,(\theta_i - \theta^{*}_{A,i})^2
$$

Plain reading: learn the new task B, but pay a price for moving each weight away from where task A left it; the price is higher for weights that the Fisher information F says mattered for A. (Kirkpatrick Eq. 3.)

$$
\mathrm{ACC} = \frac{1}{T}\sum_{i=1}^{T} R_{T,i},
\qquad
\mathrm{BWT} = \frac{1}{T-1}\sum_{i=1}^{T-1}\left(R_{T,i} - R_{i,i}\right)
$$

Plain reading: ACC is the average final accuracy over all tasks; BWT compares each task's final accuracy with its accuracy right after it was learned — negative values mean forgetting. (Lopez-Paz & Ranzato Eqs. 2–3.)

## Worked example (example.py → example.stdout.txt)

Synthetic, original, numpy only, deterministic; about 3 s CPU (including the audit diagnostics); identical output with 1, 4 and default BLAS threads. Model: MLP with 2 inputs, 32 tanh hidden units and a softmax output, trained with plain minibatch SGD (batch 32, learning rate 0.1, 20 epochs per task, 400 training and 1,000 test points per task). Three tasks arrive in order; the accuracy matrix and ACC/BWT follow Lopez-Paz & Ranzato's definitions (claim 6) with T = 3.

Two task streams, both synthetic 2-D:
- **"Domain-incremental"** (two shared labels, no task label at test time): task 1 is a Gaussian cloud centred at (−3, 0) labelled by whether x₂ is above the centre; task 2 at (3, 0) labelled by whether x₂ is *below* the centre (the opposite rule); task 3 at (0, 3) labelled by whether x₁ is right of the centre. Inputs from different tasks occupy different regions, so a single network can solve all three (joint training shows this). This is "domain-incremental" in van de Ven & Tolias's sense only loosely: one shared output, no task identity given.
- **Class-incremental**: six classes on a circle of radius 3 (class k at angle k·60°, noise 0.6); task k introduces classes 2k and 2k+1; one 6-way output; at test time the model must pick among all six.

Methods: fine-tuning (plain sequential SGD); EWC with λ ∈ {1, 10, 100, 1000, 10000}, diagonal Fisher computed under the model's own predictive distribution on 200 training points after each task (the expected or "true" Fisher: an exact average over all labels weighted by the model's probabilities — no sampled labels, and not the empirical Fisher, which would use the true labels), one penalty per past task; replay of a fixed buffer with 5, 20 or 100 stored examples per past task, each SGD step averaging the current-batch gradient and a 32-example buffer batch (50–50, as in CLEAR's default mix, claim 25); joint training on all data seen so far (upper-bound reference, like "Offline", claim 28). Each line prints the seed-0 accuracy matrix (rows: after task 1, 2, 3; columns: tasks 1, 2, 3), seed-0 ACC and BWT, and ACC mean (min–max) over seeds 0–2 (seeds change initialisation, minibatch order and buffer choice; the data are fixed).

**Disclose in the article (changes after seeing results):** seeds (0–2 for training, 100 for data) and both task designs were fixed before the first run. In the first run EWC used an ordinary gradient step on the penalty and diverged at λ = 1000 (λ·F·learning rate too large). The researcher then (a) switched EWC to an exact implicit (proximal) step on the quadratic penalty, which is stable for any λ — this is an implementation choice, not part of the EWC paper — (b) added λ = 10000, and (c) added the three-seed summary column. Say these were changed after seeing results. Also say that seed 0 is not always representative: for "replay 5/task" in the domain stream, seed-0 ACC is 0.950 but the three-seed mean is 0.859 (0.725–0.950).

Numbers to quote (from example.stdout.txt):
- Domain stream, fine-tuning: after task 2, task 1 accuracy 0.06 (it was 0.94); after task 3: 0.51 / 0.48 / 0.98; ACC 0.656, BWT −0.471; 3-seed ACC 0.654 (0.646–0.661).
- Domain stream, EWC: λ = 1 → ACC 0.658; λ = 10 → 0.656; λ = 100 → 0.645 (3 seeds 0.693, 0.645–0.757); λ = 1000 → 0.528 (3 seeds 0.549); λ = 10000 → after task 2 accuracies 0.82 / 0.26 (task 1 kept, task 2 not learned), ACC 0.536, BWT −0.058.
- Domain stream, replay: 5/task ACC 0.950 (3 seeds 0.859, 0.725–0.950); 20/task 0.923 (3 seeds 0.945); 100/task 0.962, BWT +0.011 (3 seeds 0.967). Joint 0.976 (3 seeds 0.972).
- Class stream, fine-tuning: after task 2, task 1 drops 0.99 → 0.47; after task 3: 0.33 / 0.90 / 0.99; ACC 0.741, BWT −0.379; 3 seeds 0.673 (0.520–0.756).
- Class stream, EWC: λ = 1 → 0.816; λ = 10 → 0.885; λ = 100 → 0.857 (3 seeds 0.915, 0.857–0.949); λ = 1000 → 0.905, final row 0.98 / 0.99 / 0.74, BWT −0.006 (3 seeds 0.870, 0.771–0.934); λ = 10000 → 0.694, final row 0.99 / 0.87 / 0.22 (3 seeds 0.630).
- Class stream, replay: 5/task 0.984 (3 seeds 0.923, 0.805–0.984); 20/task 0.987 (3 seeds 0.984); 100/task 0.987 (3 seeds 0.986). Joint 0.987.
- Hand check: EWC penalty with λ = 2, F = (4, 0.25), shift (0.5, 2): 2.00.
- Audit lines (end of the output; see "Example audit"): (a) seed 0, after task 2, task-1 training-loss rise vs EWC's own quadratic estimate — domain λ = 100: distance moved 4.05, actual rise 2.092, diagonal-F estimate 0.003, full-F estimate 0.067; domain λ = 1000: 6.73, 1.524, 0.001, 0.011; class λ = 100: 2.28, 0.420, 0.000, 0.005; class λ = 1000: 2.10, 0.078, 0.000, 0.002. (b) Class stream fine-tuning, after task 3, share of task-1/2 test points predicted as a task-3 class: 0.196, 0.450, 0.168 (seeds 0–2). (c) Class stream with only the seen classes' output units active: fine-tuning 3-seed ACC 0.544 (0.457–0.674); EWC λ = 10 → 0.606 (0.485–0.777); λ = 100 → 0.646 (0.502–0.786); λ = 1000 → 0.662 (0.591–0.737); seed-0 final row for EWC λ = 100: 0.00 / 0.96 / 0.99.

Reading (hedged): plain sequential training forgets sharply in both streams (in the domain stream the network applies task 2's opposite rule to task 1's region, 0.94 → 0.06). EWC shows the stability–plasticity trade-off directly: small λ barely protects, very large λ protects old tasks but blocks the new one (domain stream λ = 10000: 0.82 kept, 0.26 learned; class stream λ = 10000: task 3 only 0.22). In the domain stream no λ tried came near replay; in the class stream a mid-range λ helped a lot (3-seed means 0.866–0.915 for λ = 10 to 1000) but stayed below replay. A handful of stored examples per task brought replay close to joint training in both streams. **This toy reproduces van de Ven & Tolias's scenario pattern only in part** (details in "Example audit"). Domain stream: EWC stays close to fine-tuning, which points the same way as their split-MNIST Domain-IL row (EWC "struggled", 63.95 % vs 59.21 %, claims 29, 31) but not their permuted-MNIST Domain-IL row (94.31 % vs 78.51 %, claim 30). Class stream: a mid-range λ clearly beats fine-tuning, unlike their Class-IL rows, where EWC is about as bad as fine-tuning (claims 29–31). The audit found no implementation bug; it traces the class-stream difference largely to the toy's design: all six output units are trained from task 1 on (van de Ven & Tolias activate only the classes seen so far), and old classes sit in input regions that later tasks never visit. With their head handling EWC's gain in the toy shrinks (audit line c). Compare directions only, never the numbers. Present the toy as an illustration of the trade-off and of replay's strength, not as evidence about scenarios. One architecture, one data draw, three seeds.

## Example audit (2026-12-06)

An independent Claude audit checked example.py for bugs before any article is written, because EWC failing in the domain stream and partly working in the class stream looked like the reverse of van de Ven & Tolias. Papers re-read for the audit (PDF page numbers, pdftotext): Kirkpatrick et al. arXiv:1612.00796v2 pp. 2–3 (§2, Eqs. 1–3), p. 5 (§2.2, Fisher recomputed at each task switch, λ by hyperparameter search), p. 6 (Fig. 3C, over-confidence about unimportant parameters), p. 7 (§3), pp. 10–12 (appendix §4.1, Tables 1–2: "num. samples Fisher" 100 minibatches, "Fisher multiplier" 400), p. 13 (§4.3 Fisher overlap); van de Ven & Tolias arXiv:1904.07734v1 pp. 2–3 (§2), pp. 5–7 (§4.2, §5, Tables 4–5, footnote 1), pp. 12–13 (App. A.2.1–A.2.2, Eqs. 4–6, footnote 3), pp. 16–18 (App. D).

**Verdict: no implementation bug.** Nothing in the method was changed; the original output lines are byte-identical. The audit added an optional `mask` argument to `run` (off for every original line) and three diagnostic blocks at the end of the output.

What was verified:
1. **Fisher.** `fisher_diag` returns the diagonal of the expected ("true") Fisher: per input, the squared gradient of log p(c|x) for every class c, weighted by the model's own probability p(c|x) and averaged over inputs — an exact expectation over labels, not sampled labels and not the empirical Fisher (true labels). It is computed on the first 200 training points of the task just finished, at the parameters reached at the end of that task. Both it and the cross-entropy gradient agree with central finite differences to about 1e-10 (scratch check). Kirkpatrick et al. only say F can be computed from first-order derivatives (p. 3); van de Ven & Tolias write that Kirkpatrick et al. do not specify the calculation, define F_ii as this expectation (Eq. 5), report being told the original used the model's most likely label (Eq. 6), and say that sampled labels or the empirical Fisher change their results little (footnote 3, p. 12). The toy's choice is within that range.
2. **Anchors.** θ* is copied after the last epoch of each task, at the same point as its Fisher; never before or mid-task. During task 1 EWC is plain SGD, so its first matrix row equals fine-tuning's.
3. **Several tasks.** One penalty per finished task, each with its own anchor and Fisher, summed: (λ/2) Σ_k Σ_i F_i^(k) (θ_i − θ*_i^(k))². This is Kirkpatrick et al.'s "two separate penalties" option (p. 3) and van de Ven & Tolias's Eq. 4 (p. 12), not online EWC; it matches "one penalty per past task" above.
4. **Scale, λ and the proximal step.** The task loss is the minibatch mean cross-entropy and F is a mean over examples, the same per-example scaling as van de Ven & Tolias (losses averaged over the batch, λ multiplying the regulariser, p. 6). With 400 examples per task, λ = 1 is the weight that Kirkpatrick et al.'s Bayesian derivation would give under this scaling (the audit's own derivation from their Eq. 2, not stated in either paper); the grid 1–10000 spans four orders of magnitude above it. The "exact implicit (proximal) step" minimises (1/2η)‖θ − (θ_old − η g)‖² + (λ/2) Σ_k Σ_i F_i^(k)(θ_i − θ*_i^(k))² in closed form; the code's formula satisfies that minimum's stationarity condition to 1e-14 (scratch check). Its fixed points are exactly the stationary points of loss + penalty, so it changes how the penalty is stepped, not what is minimised.
5. **Heads and conflicting tasks.** Domain stream: one 2-unit head shared by all tasks; joint training reaches 0.98 / 0.96 / 0.98, so one parameter set does solve all three tasks. Class stream: one 6-unit softmax with **all six units active from task 1 on**, so task-1 training already pushes down classes 2–5 on task-1 inputs and task 1's Fisher covers those units. Van de Ven & Tolias activate only the units of classes seen so far (p. 5, §4.2). This is a design difference, not a coding error, but it matters (line c below).
6. **Seeds, learning rate, epochs.** Seeds 0–2 change initialisation, minibatch order and buffer choice; the data seed (100) is fixed; learning rate 0.1, batch 32, 20 epochs = 260 steps per task, the same for every method. Domain task 1 reaches only 0.94 after 20 epochs; a scratch run with 40 epochs (not in example.py, so no numbers are quoted) learned task 1 better and left the EWC pattern in the domain stream unchanged.

Where and why the toy differs from van de Ven & Tolias (numbers printed by example.py):
- **Domain stream — agrees with split MNIST, differs from permuted MNIST.** EWC close to fine-tuning is what van de Ven & Tolias report for split-MNIST Domain-IL (claim 29); the toy differs only from their permuted-MNIST Domain-IL row (claim 30). Line (a) shows the mechanism in seed 0: after task 2 with λ = 100 the weights have moved 4.05 (Euclidean distance) from θ*₁ and the task-1 training loss has risen by 2.092, while EWC's own quadratic estimate of that rise, ½ Σ F_i (θ_i − θ*_i)², is 0.003 (0.067 even with the full Fisher matrix); at λ = 1000: 6.73, 1.524, 0.001, 0.011. EWC lets the weights travel far along directions the Fisher at θ*₁ rates as unimportant, and the loss rises anyway — so the local quadratic (Laplace) approximation itself breaks down, not only its diagonal form. This is the weakness Kirkpatrick et al. describe (over-confidence that some parameters are unimportant, p. 6; point estimate of the posterior variance, p. 7). That task 2 forces such large moves because its rule is the opposite of task 1's on the same input coordinate is the auditor's reading, not tested separately.
- **Class stream — differs, largely because of the toy's design.** (b) Plain fine-tuning does not collapse onto the newest classes: after task 3 only 0.196, 0.450 and 0.168 (seeds 0–2) of task-1/2 test points are predicted as a task-3 class, because old classes occupy input regions that later tasks never visit. (Van de Ven & Tolias's Class-IL fine-tuning, 19.90 % over five split-MNIST tasks, is close to recognising only the last task — an inference; they do not report such a share.) (c) With their head handling (only seen classes' units active during training and evaluation), EWC's advantage shrinks: 3-seed ACC fine-tuning 0.544, EWC λ = 10 / 100 / 1000 → 0.606 / 0.646 / 0.662, against 0.673 and 0.866 / 0.915 / 0.870 with all six units active; in seed 0 task 1 drops to 0.00 for fine-tuning and every λ in (c) (EWC λ = 100: 0.00 / 0.96 / 0.99). So the class-stream result "a mid-range λ helped a lot" holds only under the toy's all-units-active head; with van de Ven & Tolias's head EWC still beats fine-tuning but loses task 1 completely in seed 0, and it still does not fall to fine-tuning's level as on MNIST.

## Exercises (with answers)

1. **Understanding.** Name the three scenarios of van de Ven & Tolias and say what each requires at test time. Why does task-specific gating (XdG) only work in one of them?
   *Answer:* Task-IL: solve the tasks so far, task identity given. Domain-IL: solve them without task identity, but only the task at hand. Class-IL: solve them and infer which task (i.e. pick among all classes seen so far). XdG chooses a task-specific subset of units, which needs the task identity at test time, so it only applies to Task-IL (claims 9, 21).

2. **Hand calculation.** (a) Two weights have Fisher values F = (4, 0.25). After task A they were at θ* = (1, 1); training on B moves them to (1.5, 3). With λ = 2, what is the EWC penalty? (b) From the class stream's fine-tuning matrix — R₁₁ = 0.99, R₂₂ = 0.99, R₃₁ = 0.33, R₃₂ = 0.90, R₃₃ = 0.99 — compute ACC and BWT.
   *Answer:* (a) (λ/2)·[4·0.5² + 0.25·2²] = 1·[1 + 1] = 2.00, as the example prints; the big move on the unimportant weight costs as much as the small move on the important one. (b) ACC = (0.33 + 0.90 + 0.99)/3 = 0.74 (the program prints 0.741 from unrounded accuracies). BWT = [(0.33 − 0.99) + (0.90 − 0.99)]/2 = −0.375 from the rounded numbers; the program prints −0.379.

3. **Boundary / counterexample.** "EWC prevents catastrophic forgetting." Qualify this with the sources and the example.
   *Answer:* Kirkpatrick et al. show it on permuted MNIST and Atari, but their Atari agent did not reach ten separate DQNs and they call the Laplace point estimate a significant weakness (claims 18–20). Van de Ven & Tolias find EWC "completely fails" in Class-IL on MNIST (20.01 % on split MNIST) and needs very large λ even in Task-IL (claims 29, 31, 32). In the toy, λ = 1 and 10 changed nothing in the domain stream (ACC 0.658, 0.656 vs 0.656), and λ = 10000 kept task 1 (0.82) but could not learn task 2 (0.26). Whether it works depends on scenario, λ and how much the tasks conflict.

4. **Transfer / method choice.** A hospital model must learn a new imaging site every few months; past patients' images may not be kept. Which method families are available, and what would you measure?
   *Answer:* Exact replay is ruled out if past data cannot be stored (van de Ven & Tolias note privacy limits, claim 21); options are regularisation such as EWC (no stored data, but λ must be tuned and it can fail without task identity, claims 17, 31, 32), generative replay (open whether it works on complex images, claim 31), or task-specific components if the site is known at test time (claim 21). This looks like a domain-incremental setting if the site is not given at test time (claim 10). Report the full accuracy matrix, ACC and BWT (claim 6) on held-out data from every site, compare with fine-tuning and joint-training references (claim 28), and report several seeds. Rolnick et al.'s Pareto-frontier remark applies: where a buffer is impossible, parameter protection may be the more suitable choice (claim 27). No advice for real clinical deployment is implied.

5. **(Optional) Evidence judgment.** Paper X says "our method is state of the art on split MNIST". What do you need to know?
   *Answer:* Which scenario (Task-IL and Class-IL split MNIST differ hugely: 87.19 % vs 19.90 % for plain fine-tuning, claim 29), whether task identity was used, how hyperparameters such as λ were searched (claim 32), memory budget for replay or exemplars, number of seeds, and whether ACC alone or also BWT is reported (claims 6–8).

## Chinese terminology

| English | Chinese |
|---|---|
| continual learning / lifelong learning | 持续学习 / 终身学习 |
| catastrophic forgetting | 灾难性遗忘 |
| interference (constructive / destructive) | 干扰（建设性 / 破坏性） |
| stability–plasticity dilemma | 稳定性–可塑性困境 |
| task-incremental / domain-incremental / class-incremental learning | 任务增量学习 / 领域增量学习 / 类别增量学习 |
| task identity (task-ID) | 任务身份（任务编号） |
| multi-headed / single-headed output layer | 多头 / 单头输出层 |
| task boundary | 任务边界 |
| elastic weight consolidation (EWC) | 弹性权重巩固（EWC） |
| synaptic consolidation | 突触巩固 |
| Fisher information matrix (diagonal) | Fisher 信息矩阵（对角） |
| Laplace approximation | 拉普拉斯近似 |
| posterior / prior | 后验 / 先验 |
| quadratic penalty | 二次惩罚 |
| replay, experience replay, replay buffer | 回放、经验回放、回放缓冲区 |
| exact replay / generative replay | 精确回放 / 生成式回放 |
| episodic memory | 情景记忆 |
| reservoir sampling | 蓄水池抽样 |
| exemplar | 样例 |
| pseudo-data, soft targets | 伪数据、软目标 |
| behavioural cloning | 行为克隆 |
| gradient projection, quadratic program | 梯度投影、二次规划 |
| accuracy matrix | 准确率矩阵 |
| average accuracy (ACC) | 平均准确率（ACC） |
| backward transfer (BWT) / forward transfer (FWT) | 后向迁移（BWT） / 前向迁移（FWT） |
| fine-tuning (lower bound) / joint training (upper bound) | 微调（下界） / 联合训练（上界） |
| permuted MNIST / split MNIST | 置换 MNIST / 拆分 MNIST |
| proximal (implicit) step | 近端（隐式）步 |

## Outline of the six sections

1. **intuition** — Plain 2–3 sentence summary: a network trained on task B after task A usually overwrites what it learned for A; continual learning asks how one model can keep learning new tasks while keeping the old ones, without retraining on everything. Example first: the toy's 0.94 → 0.06. Link [multi-task learning](/en/wiki/multi-task-learning/) (all data at once avoids the problem), [concept drift](/en/wiki/concept-drift/) (different goal).
2. **theory** — Definitions and forgetting (claims 1–5); stability–plasticity (3); evaluation: accuracy matrix, ACC, BWT, FWT (6–7, Eq. 2); three scenarios (9–12); method families (21); EWC derivation and penalty (15–17, Eq. 1); GEM's constraint and projection (22); CLEAR replay (24–26).
3. **implementation** — the example with all disclosures (proximal EWC step, post-hoc changes, seed-0 caveat, the "reproduces only in part" statement and the audit's three diagnostics), the tables, the reading.
4. **limitations** — EWC's own weaknesses and Atari gap (19–20); scenario dependence and hyperparameter sensitivity (29–32); replay's memory and privacy costs (4, 21, 26); GEM's compute cost (23); task-boundary assumption (12); comparability of benchmarks (8); MNIST caveat (31); toy limits.
5. **exercises** — the four (or five) above.
6. **research** — boundary-free and task-agnostic settings (12, 24); generative replay on harder data (31); Pareto frontier between buffer-based and parameter-protection methods (27); better posterior estimates than the diagonal Laplace approximation (20); see also `meta-learning` and `open-ended-learning` as inline code; [experience replay](/en/wiki/experience-replay/) and [online learning](/en/wiki/online-learning/) as related published topics.

## Pitfalls for the writer

- McCloskey & Cohen 1989 and French 1999 were not read; write "the term is traced, by Kirkpatrick et al., to …", never describe their experiments.
- Do not say EWC "solves" forgetting. Keep the authors' own caveats (claims 19–20) and van de Ven & Tolias's Class-IL failure (claim 31).
- The van de Ven & Tolias numbers are MNIST averages over 20 seeds in their set-up; do not compare them with the toy's numbers.
- The toy reproduces van de Ven & Tolias's scenario pattern only in part; say so explicitly, and say that the class-stream EWC success depends on the toy's head handling (audit line c). Its "domain-incremental" label is loose. Do not call the audit's findings a bug: none was found.
- The proximal EWC step is the example's implementation choice; Kirkpatrick et al. describe a penalty added to the loss, not an update rule.
- The example's 50–50 replay mix echoes CLEAR's default (an RL method with behavioural cloning); the example's replay is plain supervised replay of stored examples — do not call it CLEAR.
- GEM's results (claim 23) are the authors' own comparisons; keep "they report".
- "Exact replay is not always possible" is about privacy or memory constraints (claim 21); do not give advice for real medical or legal settings.
- Keep the post-hoc example changes and the seed-0 caveat visible in the article text.
- Do not use the alias "GEM" (owned by another topic); spell out "gradient episodic memory".

## Checker corrections (2026-12-10)

Independent Claude checker, after re-reading all four arXiv PDFs (pdftotext) in full main text.

- Claim 20: Kirkpatrick et al. say the method "likely" under-estimates parameter uncertainty (p. 6, from a weight-perturbation test); keep that hedge. They also suggest, on p. 7, that Bayesian neural networks might improve on the local (point) estimate; the article's research section now cites this (p. 7), which was read by the checker but was not in the list above.
- Reading of the example: "a handful of stored examples per task brought replay close to joint training" is too broad. With 5 examples per task the domain-stream three-seed mean is 0.859 (0.725–0.950) against 0.972 for joint training; only 20 and 100 per task come close (0.945, 0.967 domain; 0.984, 0.986 class). The article states it that way.
- Claim 23: GEM's "less computation" refers to the authors' own MNIST CPU-time table (Table 1, p. 6) and their statement on p. 7; keep "they report".
- No other fact above was found to be wrong.
