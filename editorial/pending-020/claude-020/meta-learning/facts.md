# meta-learning — fact sheet (batch 020)

Research by a Claude subagent on 2026-12-06. Prose is to be written by Gemini (Neon) from this file only; an independent Claude agent checks it afterwards. Every fact below carries a locator into a source that was fetched and read. Use only these facts and keep every hedge.

## Scope

**This article answers:** what meta-learning ("learning to learn") is in contemporary neural-network work: an outer learning process improves an inner learning algorithm over many learning episodes, usually tasks drawn from a task distribution; the task-distribution and bilevel (inner/outer loop) views; support and query sets and episodic training; two concrete methods — MAML (learn an initialisation that adapts in a few gradient steps; its first-order approximation) and prototypical networks (learn an embedding, classify by distance to class means); how meta-learning differs from transfer, multi-task and continual learning and hyperparameter optimisation; and its limits (meta-overfitting, narrow task families, compute and memory cost, benchmark caveats).

**Not here (neighbours):**
- Published, link these: [Transfer learning](/en/wiki/transfer-learning/) (`/zh/wiki/transfer-learning/`) — prior from vanilla source training, no meta-objective (claim 22); [Multi-task learning](/en/wiki/multi-task-learning/) — fixed known tasks, single-level (claim 23); [Hyperparameter search](/en/wiki/hyperparameter-search/) and [Neural architecture search](/en/wiki/neural-architecture-search/) — the survey counts end-to-end gradient-based HO and NAS as meta-learning but not random search or Bayesian optimisation (claim 24); [Few-shot prompting](/en/wiki/few-shot-prompting/) and [In-context learning](/en/wiki/in-context-learning/) — few examples given in a prompt without weight updates; mention only as a contrast, no claims about LLMs from these sources; [Metric learning](/en/wiki/metric-learning/), [Siamese networks](/en/wiki/siamese-networks/) and [Nearest centroid](/en/wiki/nearest-centroid/) — prototypical networks are a learned-embedding nearest-class-mean classifier; [Domain adaptation](/en/wiki/domain-adaptation/) — the survey's DA/DG contrast (claim 22); [Gradient descent](/en/wiki/gradient-descent/), [Multilayer perceptron](/en/wiki/multilayer-perceptron/), [The Hessian](/en/wiki/hessian/) (second derivatives in the MAML meta-gradient), [Automatic differentiation](/en/wiki/automatic-differentiation/); [Softmax](/en/wiki/softmax/) and [Cross-entropy](/en/wiki/cross-entropy/) for the prototypical-network classifier; [Policy gradients](/en/wiki/policy-gradients/) (MAML's RL variant uses them).
- Batch-020 siblings, write as inline code only: `continual-learning` (sequence of tasks without forgetting; the survey says most CL methods are not meta-learning, claim 23), `open-ended-learning`, `neuroevolution` / `evolutionary-computation` (evolutionary outer optimisers, claim 27).
- Do NOT link `heterogeneous-treatment-effects`: its "meta-learners" (元学习器) are a different, causal-inference use of the word. Do not use "元学习器" for MAML-style learners; use "元学习方法" or "外层学习器".

## Kind, level, titles

- kind `concept`, level `advanced`.
- en title: "Meta-learning: learning how to learn from many tasks"
- zh title: "元学习：从许多任务中学会如何学习"
- en description: "Learning to learn: an outer loop tunes how an inner learner adapts, as in MAML and prototypical networks; tested on synthetic five-shot sine regression."
- zh description: "学会学习：外层循环调整内层学习器的适应方式，以 MAML 和原型网络为例；用合成的五样本正弦回归做测试。"

## Sources (read 2026-12-06)

| ID | Work | URL for reference links |
|---|---|---|
| `finn-maml-2017-scoped-020` | C. Finn, P. Abbeel & S. Levine, "Model-Agnostic Meta-Learning for Fast Adaptation of Deep Networks", ICML 2017 (PMLR 70); arXiv:1703.03400v3 (18 Jul 2017), 13 pp. | https://arxiv.org/abs/1703.03400v3 |
| `snell-protonets-2017-scoped-020` | J. Snell, K. Swersky & R. S. Zemel, "Prototypical Networks for Few-shot Learning", arXiv:1703.05175v2 (19 Jun 2017), 13 pp. (NeurIPS 2017 per common citation; venue not printed in the version read — do not state it) | https://arxiv.org/abs/1703.05175v2 |
| `hospedales-metalearning-survey-2021-scoped-020` | T. Hospedales, A. Antoniou, P. Micaelli & A. Storkey, "Meta-Learning in Neural Networks: A Survey", arXiv:2004.05439v2 (7 Nov 2020), 20 pp.; published in IEEE TPAMI 2021 (DOI 10.1109/TPAMI.2021.3079209 per Crossref metadata; the journal version was not read) | https://arxiv.org/abs/2004.05439v2 |

All three read as pdftotext output of the arXiv PDFs; page = PDF page.

**Not read (never cite; mention only as "cited by"):** Schmidhuber 1987, Thrun & Pratt 1998, Bengio et al. 1990/1992 (history only as the survey reports it); Vinyals et al. 2016 matching networks and Ravi & Larochelle 2017 (only as described by Snell et al. / Finn et al.); Nichol et al. (Reptile) — not read, do not mention; MAML appendices A–C; prototypical networks §3.3 zero-shot CUB results and appendices; survey §§4.1 (rest), 5.2–5.6, 5.8+, and its reference list.

## Key claims

### Definition and framing
1. Hospedales et al. describe meta-learning as improving the learning algorithm itself from the experience of multiple learning episodes, in contrast to solving each task from scratch with a fixed, hand-designed learning algorithm. [hospedales-metalearning-survey-2021-scoped-020 p. 1, abstract and §1]
2. The survey notes that the term is used inconsistently; Thrun's operational definition (performance on tasks from a family improves with the number of tasks seen) is broad enough to include transfer, multi-task, feature-selection and ensemble learning, which are not usually called meta-learning today. [hospedales p. 1, §1]
3. The survey's own focus: learning the algorithm end to end against an explicitly defined meta-level objective; conventional procedures such as random search of hyperparameters by cross-validation fit the loose definition but lack this characteristic. [hospedales pp. 1–2, §1–§2]
4. In the survey's terms, an inner (base) algorithm solves a task such as image classification; an outer (meta) algorithm updates the inner algorithm so that the model it learns improves an outer objective, for example generalisation or learning speed. [hospedales p. 2, §2]
5. Task-distribution view: a task is loosely a dataset plus a loss; the "how to learn" knowledge ω (meta-knowledge) is chosen to minimise expected loss over tasks drawn from p(T); each source task has training and validation data, often called the support set and the query set. [hospedales p. 2, §2.1, Eqs. 2–3]
6. Meta-test: target tasks are new; the learned ω* is used to train a base model on each target task's training split and accuracy is measured on its test split. [hospedales p. 2, §2.1, Eq. 4]
7. Bilevel view: the outer problem chooses ω to minimise the sum of validation (meta) losses of models θ*(ω) that solve the inner training problem; the survey stresses a leader–follower asymmetry (the inner problem cannot change ω) and says this picture is "arguably only accurate" for optimisation-based methods. ω can be an initial condition, a hyperparameter such as regularisation strength, or a parameterised loss. [hospedales p. 3, §2.1, Eqs. 5–6]
8. A task distribution is common but not necessary: with a single dataset one can split training data into train/validation episodes and still learn ω over several episodes. [hospedales p. 3, §2.1]
9. Feed-forward (amortised) view: a network g_ω maps a support set directly to the parameters of a predictor, so adapting to a new task is a forward pass. [hospedales p. 3, §2.1, Eq. 7]
10. History as the survey reports it: meta-learning and learning-to-learn first appear in 1987 with Schmidhuber's self-referential learning; Bengio et al. proposed meta-learning biologically plausible learning rules; Thrun et al. defined "learning to learn" more clearly; gradient-based meta-learning proposals date from 1991, with use in reinforcement learning from 1995. [hospedales p. 3, §2.2] (Report these only as the survey's account; the original papers were not read.)
11. Meta-overfitting: meta-knowledge learned on source tasks fails to generalise to target tasks; the survey calls it relatively common, especially with few source tasks. [hospedales p. 2, §2.1]

### Taxonomy
12. Earlier surveys split methods three ways — optimisation-based, model-based (black-box), and metric-based (non-parametric) — and Hospedales et al. propose instead three axes: meta-representation ("what" is learned), meta-optimiser ("how" the outer level is optimised), and meta-objective ("why"). [hospedales pp. 4–5, §3.1–§3.2]
13. MAML is the survey's "famous example" of optimisation-based meta-learning: ω is the initialisation θ0, learned by differentiating through the inner updates. [hospedales p. 4, §3.1]
14. Model-based methods wrap inner learning into the forward pass; the survey reports they have simpler optimisation (no second-order gradients) but have been observed to generalise less well to out-of-distribution tasks and been criticised as asymptotically weaker. [hospedales pp. 4–5, §3.1]
15. Metric-based methods compare query points with support points in a learned feature space (siamese, matching, prototypical, relation, graph networks, in the survey's order); the survey says these are largely restricted to few-shot applications. [hospedales p. 5, §3.1]
16. For initialisation-based meta-learning the outer problem has as many parameters as the inner one — the survey says potentially hundreds of millions in large CNNs. [hospedales p. 5, §4.1]
17. Gradient-based meta-optimisers need dL_meta/dω through the inner optimisation; the survey lists differentiating through many inner steps, second-order gradients, gradient degradation that worsens with more inner steps, and non-differentiable components as key challenges. Reinforcement learning and evolutionary algorithms are alternative outer optimisers; EAs avoid backpropagation but need populations that grow quickly with the number of parameters. [hospedales p. 8, §4.2]
18. Meta-objective design choices include few- vs many-shot episodes, measuring validation loss only at the end of the inner episode (rewards final performance) vs summed over inner steps (also rewards speed), and multi-task vs single-task episodes. [hospedales p. 8, §4.3]

### MAML
19. Finn, Abbeel & Levine propose a meta-learning algorithm that is "model-agnostic": compatible with any model trained by gradient descent and applied to classification, regression and reinforcement learning; the parameters are trained so that a few gradient steps on a small amount of new-task data generalise well, which the authors summarise as training the model to be easy to fine-tune. [finn-maml-2017-scoped-020 p. 1, abstract]
20. Problem set-up: a distribution over tasks p(T); in K-shot learning a sampled task provides K examples for learning, and the test error on new samples from that task serves as the training error of meta-learning ("treats entire tasks as training examples"); meta-test tasks are generally held out. [finn p. 2, §2.1]
21. MAML's inner step is θ'_i = θ − α∇θ L_Ti(f_θ) (one or more steps; α fixed or meta-learned) and its outer update is θ ← θ − β∇θ Σ_i L_Ti(f_θ'_i), with β the meta step size; the meta-gradient is "a gradient through a gradient" and needs Hessian-vector products, which standard libraries support. [finn p. 3, §2.2, Alg. 1, Eq. 1]
22. In Algorithm 2 (supervised), the inner gradient uses K datapoints D from task T_i and the meta-update uses separately sampled datapoints D'_i from the same task. K-shot N-way classification uses K examples per class, NK in total. [finn pp. 3–4, §3.1, Alg. 2]
23. Sinusoid experiment: amplitude in [0.1, 5.0], phase in [0, π], x uniform in [−5, 5], MSE loss, a 2×40 ReLU network, one inner step with K = 10 and α = 0.01, Adam as meta-optimiser; baselines are pretraining on all tasks then fine-tuning (automatically tuned step size) and an oracle given amplitude and phase. [finn p. 5, §5.1]
24. Reported qualitative result: the MAML model adapts with 5 datapoints and can infer the curve in the half of the range without datapoints, while the pretrained model "is unable to adequately adapt" with so few points; MAML keeps improving with more gradient steps although trained for one step. [finn pp. 5–6, §5.1, Figs. 2–3]
25. First-order approximation: dropping the second derivatives (still evaluating the meta-gradient at the post-update parameters) gave MiniImagenet accuracy "nearly the same" as full MAML — 48.07 ± 1.75 % vs 48.70 ± 1.84 % (5-way 1-shot) and 63.15 ± 0.91 % vs 63.11 ± 0.92 % (5-way 5-shot) — and roughly a 33 % speed-up in network computation; the authors suggest ReLU networks being locally almost linear may partly explain this. [finn p. 7, §5.2, Table 1]
26. On 5-way Omniglot the paper reports 98.7 ± 0.4 % (1-shot) and 99.9 ± 0.1 % (5-shot) for MAML, and notes Omniglot results "may not be strictly comparable" because prior splits were unavailable. [finn p. 7, Table 1 and caption]
27. In the RL locomotion tasks the authors report that MAML adapts faster than pretraining or random initialisation, and that pretraining is "in some cases worse than random initialization". [finn p. 8, §5.3]
28. Because MAML only produces an initialisation, the authors note adaptation can use any amount of data and any number of gradient steps. [finn p. 8, §6]

### Prototypical networks
29. Snell, Swersky & Zemel address few-shot classification (generalising to classes unseen in training from a few examples each) by assuming a very simple inductive bias to limit overfitting: an embedding f_φ in which each class's prototype c_k is the mean of its embedded support points. [snell-protonets-2017-scoped-020 pp. 1–2, §1, §2.2, Eq. 1]
30. A query x is classified by a softmax over negative distances to the prototypes; training minimises the negative log-probability of the true class by SGD over episodes formed by sampling a subset of classes, support examples and query examples. [snell p. 2, §2.2, Eq. 2, Alg. 1]
31. With squared Euclidean distance the classifier is linear in the embedding, with w_k = 2c_k and b_k = −c_kᵀc_k; for Bregman divergences the class mean is the optimal cluster representative, which the authors use to justify mean prototypes. [snell pp. 3–4, §2.3–§2.4, Eqs. 7–8]
32. In the one-shot case prototypes equal the single support points and prototypical networks coincide with matching networks. [snell p. 4, §2.5]
33. Design choices the authors report: squared Euclidean distance greatly outperformed cosine distance; training with more classes per episode ("way") than at test helped; matching train and test "shot" was usually best. [snell p. 2, §1; p. 4, §2.6; p. 6, §3.2, Fig. 2]
34. Reported 5-way miniImageNet accuracy over 600 test episodes: 49.42 ± 0.78 % (1-shot) and 68.20 ± 0.66 % (5-shot), against 43.44 ± 0.77 % and 60.60 ± 0.71 % for the meta-learner LSTM as reported by Ravi & Larochelle. [snell p. 6, Table 2]

### Relations and limits (survey)
35. Transfer learning extracts a prior by vanilla learning on the source task without a meta-objective; in meta-learning the prior is defined by an outer optimisation that evaluates its benefit for learning a new task, "as illustrated by MAML". Vanilla domain adaptation and domain generalisation likewise lack a meta-objective. [hospedales pp. 3–4, §2.3]
36. Multi-task learning is single-level and aims to solve a fixed set of known tasks, whereas meta-learning often aims at unseen future tasks; most continual-learning methods are not meta-learning because they do not explicitly solve a meta-objective, though a few studies encode continual-learning performance as a meta-objective. [hospedales p. 4, §2.3]
37. Hyperparameter optimisation is within meta-learning's remit when the meta-objective is trained end to end (gradient-based hyperparameter learning, NAS); random search and Bayesian hyperparameter optimisation are excluded as rarely considered meta-learning. [hospedales p. 4, §2.3]
38. Few-shot image classification is the most common application; the survey says performance is "still far behind" fully supervised methods. [hospedales p. 9, §5.1.1]
39. Open challenges named by the survey: many successes are within narrow task families and diverse or multi-modal task distributions are harder; meta-generalisation to new tasks is hard because meta-training tasks are few; memorisation, where tasks can be solved without using the support set, is a known failure mode; generalising to task distributions different from training (e.g. everyday images to medical images); and naive bilevel optimisation is expensive in time and in memory, which is why much work has focused on the few-shot regime. [hospedales p. 14, §6; p. 15, §6]

## Equations (identical in en and zh)

$$
\min_{\omega}\; \mathbb{E}_{\mathcal{T}\sim p(\mathcal{T})}\, \mathcal{L}(\mathcal{D};\omega)
$$

Plain reading: choose the "how to learn" settings ω that do well on average over tasks drawn from the task distribution. (Survey Eq. 2, notation simplified.)

$$
\theta_i' = \theta - \alpha \nabla_\theta \mathcal{L}_{\mathcal{T}_i}^{\text{support}}(\theta),
\qquad
\theta \leftarrow \theta - \beta \nabla_\theta \sum_i \mathcal{L}_{\mathcal{T}_i}^{\text{query}}(\theta_i')
$$

Plain reading: adapt a copy of the shared starting point to each task with a gradient step on its few support examples; then move the starting point so that the adapted copies do well on fresh query examples. (MAML Alg. 2 / Eq. 1; the support/query superscripts are this article's labels for D and D'_i.)

$$
c_k = \frac{1}{|S_k|}\sum_{(x_i,y_i)\in S_k} f_\phi(x_i),
\qquad
p_\phi(y=k\mid x) = \frac{\exp(-d(f_\phi(x),c_k))}{\sum_{k'}\exp(-d(f_\phi(x),c_{k'}))}
$$

Plain reading: each class's prototype is the average embedding of its support examples; a query is assigned to classes by how close it is to each prototype. (Snell Eqs. 1–2.)

Optional, for the first-order discussion (1-D quadratic, used in the example and exercise 2): for L(θ) = (h/2)(θ − c)², one inner step gives θ' − c = (1 − αh)(θ − c); the exact meta-gradient is (1 − αh)² h (θ − c), while the first-order estimate is ∇L(θ') = (1 − αh) h (θ − c). This derivation is the example's own illustration, not from a source.

## Worked example (example.py → example.stdout.txt)

Synthetic, original, numpy only, deterministic; about 4 s CPU single-threaded on the researcher's (busy) machine; identical output with 1, 2 and 4 BLAS threads. It follows the MAML paper's sinusoid task family (claim 23) but is a small re-implementation, not a reproduction: K = 5 support points, 10 query points per task in meta-training, MLP 1-40-40-1 with ReLU, **first-order MAML only** (no second derivatives), one inner step with α = 0.03, Adam (lr 1e-3) as outer optimiser, 8,000 meta-iterations × 10 tasks. "Pooled pretraining" trains the same network with Adam on all tasks' points mixed together (same number of updates and tasks); "scratch" is a random initialisation. At test time each model is fine-tuned with plain gradient descent on the K support points; the fine-tuning step size for each model is chosen on 200 validation tasks from {0.001, 0.003, 0.01, 0.03, 0.1}, then MSE is measured on 100 query points for 500 new test tasks.

**Disclose in the article (changes after seeing results):** seeds (1 scratch, 2 pooled, 3 MAML, 10/11/12 evaluation sets) were fixed before the first run. The first version used α = 0.01, 4,000 iterations × 25 tasks and raw inputs; fine-tuning diverged (NaN) at step sizes ≥ 0.01 and first-order MAML barely beat pooled pretraining. The researcher then (a) divided inputs by 5 before the first layer, (b) changed the inner step size to 0.03 and the schedule to 8,000 × 10 after trying a few settings, (c) made divergent step sizes print as "diverged". Say that these settings were chosen after seeing results, and that a full second-order MAML was not run.

Part 1 (1-D quadratic, h = 4, c = 1, θ = 3, α = 0.1): θ' = 2.200; full meta-gradient 2.8800 (finite difference 2.8800); first-order estimate 4.8000 (ratio 1.667).

Part 2 numbers to quote:
- Mean squared amplitude / 2 on test tasks (MSE of always predicting 0): 4.029.
- Validation MSE after 10 steps by step size: scratch 3.982 / 3.908 / 4.262 / 5.299 / 6.954 (chosen 0.003); pooled 2.548 / 2.345 / 2.222 / 2.507 / diverged (chosen 0.01); first-order MAML 1.777 / 1.093 / 0.723 / 0.625 / diverged (chosen 0.03).
- Test MSE, K = 5, after 0 / 1 / 5 / 10 steps: scratch 3.988 / 3.922 / 3.790 / 3.778 (SE 0.156 at 10 steps); pooled pretraining 2.834 / 2.458 / 2.250 / 2.177 (SE 0.107); first-order MAML 2.936 / 0.831 / 0.664 / 0.626 (SE 0.051).
- K = 10, 0 / 10 steps: scratch 4.395 / 4.072; pooled 3.240 / 1.981; first-order MAML 3.383 / 0.356.

Reading (hedged): before adaptation, pooled pretraining is slightly better than first-order MAML (2.834 vs 2.936), because it learned an average curve; after one gradient step on five points the meta-learned initialisation is far better (0.831 vs 2.458), and the gap persists after 10 steps (0.626 vs 2.177). This mirrors, in a toy, the paper's qualitative claim 24, not its numbers. Scratch barely improves. More support points help the meta-learned start most (0.356 at K = 10). One synthetic task family, one seed per model, first-order only, hand-chosen settings: do not generalise, and do not compare these MSEs with the paper's figures.

## Exercises (with answers)

1. **Understanding.** In MAML, what plays the role of a "training example" for the outer loop, and what are the support and query sets used for?
   *Answer:* A whole task. For each sampled task, the support set (K examples) is used for the inner gradient step(s) that adapt θ to θ'_i; the query set (fresh examples from the same task) measures how good the adapted model is, and that loss is what the outer update minimises with respect to θ. Meta-test tasks are new tasks held out from meta-training (claims 20–22; survey claim 5).

2. **Hand calculation.** Take L(θ) = 2(θ − 1)² (so h = 4, c = 1), θ = 3, inner step α = 0.1. Compute θ', the exact one-step MAML meta-gradient and the first-order estimate.
   *Answer:* ∇L(θ) = 4(3 − 1) = 8, so θ' = 3 − 0.1·8 = 2.2. The meta-objective is L(θ') with θ' − 1 = (1 − 0.4)(θ − 1), so dL(θ')/dθ = (1 − αh)²·h·(θ − c) = 0.36·4·2 = 2.88. The first-order estimate ignores dθ'/dθ and uses ∇L(θ') = 4·1.2 = 4.8 — larger by the factor 1/(1 − αh) = 1.667. The example prints 2.8800, finite difference 2.8800, and 4.8000. In this quadratic the direction is the same and only the scale differs; in general the dropped term involves the Hessian (claim 21).

3. **Boundary / counterexample.** A colleague trains one network on data pooled from all sine tasks and calls it "meta-learning because it saw many tasks". Using the survey's definition and the example, explain why this is not meta-learning, and what the example shows.
   *Answer:* Pooled pretraining is single-level: it minimises loss on the pooled data and never evaluates how well the model learns a new task after adaptation, so there is no meta-objective (claims 3, 35). In the example it gives the better zero-step guess (2.834 vs 2.936) but after one step on 5 points it reaches only 2.458 versus 0.831 for first-order MAML, because the sine tasks' targets conflict when pooled (different phases at the same x). Thrun's broad definition might include it (claim 2), which is exactly why the survey narrows the term.

4. **Transfer / method choice.** You must classify 5 new product categories from 5 photos each and have a large labelled archive of other categories. Compare prototypical networks, MAML and plain fine-tuning of a pretrained network.
   *Answer:* Prototypical networks fit naturally: train an embedding with episodes sampled from the archive (more ways per training episode than at test, same shot, claim 33), then classify new photos by distance to the 5 class means — no gradient steps at test time (claims 29–30). MAML also applies but needs inner-loop gradient steps and is costlier to meta-train (second derivatives, or the first-order approximation, claims 21, 25). Plain fine-tuning on 25 images risks overfitting (Snell's motivation, claim 29) but is the baseline to report. Watch for meta-overfitting if the archive has few categories, and for domain shift if the new categories look unlike the archive (claims 11, 39).

5. **(Optional) Evidence judgment.** A paper reports a new few-shot method beating MAML on Omniglot by 0.2 points. What would you check?
   *Answer:* Whether train/test splits match (Finn et al. warn Omniglot results may not be strictly comparable, claim 26), confidence intervals over test episodes (e.g. ±0.4 at 1-shot), the same backbone and number of test episodes, and whether hyperparameters were tuned on validation classes only.

## Chinese terminology

| English | Chinese |
|---|---|
| meta-learning | 元学习 |
| learning to learn | 学会学习 |
| meta-knowledge | 元知识 |
| task distribution | 任务分布 |
| support set / query set | 支持集 / 查询集 |
| episode, episodic training | 训练回合（episode）、按回合训练 |
| inner loop / outer loop | 内层循环 / 外层循环 |
| base learner | 基础学习器 |
| meta-objective | 元目标 |
| meta-training / meta-testing | 元训练 / 元测试 |
| bilevel optimisation | 双层优化 |
| initialisation | 初始化 |
| MAML (model-agnostic meta-learning) | MAML（模型无关元学习） |
| first-order approximation | 一阶近似 |
| second derivative, Hessian-vector product | 二阶导数、海森矩阵–向量积 |
| meta step size | 元步长 |
| few-shot learning, K-shot, N-way | 少样本学习、K 样本、N 类 |
| prototypical network, prototype | 原型网络、原型 |
| embedding function | 嵌入函数 |
| squared Euclidean distance / cosine distance | 欧氏距离平方 / 余弦距离 |
| Bregman divergence | Bregman 散度 |
| matching networks | 匹配网络 |
| meta-overfitting / memorisation | 元过拟合 / 记忆化 |
| meta-representation / meta-optimiser | 元表示 / 元优化器 |
| optimisation-based / model-based (black-box) / metric-based | 基于优化 / 基于模型（黑盒） / 基于度量 |
| amortised (feed-forward) | 摊销式（前馈） |
| pretraining, fine-tuning | 预训练、微调 |
| transfer learning / multi-task learning | 迁移学习 / 多任务学习 |
| domain adaptation / domain generalisation | 领域自适应 / 领域泛化 |
| hyperparameter optimisation / neural architecture search | 超参数优化 / 神经架构搜索 |
| oracle | 预言机基线（知道真实任务参数） |

## Outline of the six sections

1. **intuition** — Plain 2–3 sentence summary: ordinary training learns one task from scratch with a fixed recipe; meta-learning trains on many related tasks so that learning the next task is faster or needs fewer examples — the "recipe" itself (an initialisation, an embedding, a step size) is what gets learned. Example first: sine curves with different amplitude and phase; seeing 5 points of a new curve. Link [transfer learning](/en/wiki/transfer-learning/), [few-shot prompting](/en/wiki/few-shot-prompting/) (contrast only).
2. **theory** — Task-distribution view (claims 4–6, Eq. 1); bilevel view and its caveat (7–8); feed-forward view (9); MAML (19–22, Eq. 2) and the first-order approximation (25, the quadratic derivation as the article's own illustration); prototypical networks (29–33, Eq. 3); taxonomy (12–15); history in brief as the survey reports it (10); relation to neighbours (35–37).
3. **implementation** — the example with all disclosures (including the post-hoc changes and first-order-only), the tables, the reading.
4. **limitations** — meta-overfitting and memorisation (11, 39); narrow task families and out-of-distribution tasks (14, 39); compute and memory, second derivatives (16, 17, 39); pretraining vs MAML depends on setting (27); benchmark caveats (26, 34, 38); toy limits.
5. **exercises** — the four (or five) above.
6. **research** — open challenges from the survey (39); alternative outer optimisers (17; name `neuroevolution` / `evolutionary-computation` as inline code); meta-objectives beyond few-shot (18); link to `continual-learning` (36) and `open-ended-learning` as inline code; [neural architecture search](/en/wiki/neural-architecture-search/) and [hyperparameter search](/en/wiki/hyperparameter-search/) as related meta-level problems (37).

## Pitfalls for the writer

- The example is **first-order** MAML on a toy; never call it MAML without "first-order", and never compare its MSE values with the paper's.
- The first-order MiniImagenet numbers are Finn et al.'s own (claim 25), with overlapping confidence intervals; say "nearly the same", not "identical" or "better".
- MAML's sine experiment trained with K = 10 (claim 23); the example trains and tests with K = 5. Do not attribute K = 5 training to the paper.
- History (1987, 1991, 1995) is the survey's account; the original papers were not read.
- "Model-agnostic" means any model trained by gradient descent, not any model whatsoever.
- The two miniImageNet splits differ between sources (Finn et al. state 64/12/24 classes; Snell et al. use Ravi & Larochelle's 64/16/20). Do not state a split.
- Prototypical networks are not "always better" than MAML: the papers report different tables with different baselines; do not put their numbers side by side as a fair comparison.
- Do not write about LLM in-context learning as meta-learning; none of the read sources makes that claim.
- Keep the post-hoc example changes visible in the article text.
- Do not use 元学习器 (owned by the causal-inference "meta-learners" in another article).

## Checker corrections (independent Claude check, 2026-12-10)

- Worked-example reading, K = 10: the K = 10 results use a different test set (seed 12) from the K = 5 results (seed 11), so the article says only that first-order MAML again has the lowest error after 10 steps at K = 10 (0.356 vs 1.981 pooled and 4.072 scratch), not that it "benefits most" from more support points.
- Exercise 3: "because the sine tasks' targets conflict when pooled" is the toy's likely explanation (consistent with Finn et al.'s Fig. 2 caption about contradictory outputs on the pretraining tasks), not a measured fact; the article now hedges it ("a likely reason").
- Claim 39 (memorisation) runs across the page break: survey pp. 14–15, not p. 15 alone.
