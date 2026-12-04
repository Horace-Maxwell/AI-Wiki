# model-extraction — fact sheet (batch 020)

## Scope

**This article answers:** what a model extraction (model stealing) attack is — recovering a functionally equivalent or near-equivalent copy of a model through its prediction API; why it matters (pay-per-query business models, a stepping stone to privacy attacks such as inversion, a stepping stone to evasion); the threat model and how fidelity is measured (agreement on test or uniform inputs); exact equation-solving for logistic models with d+1 queries (Tramèr et al. 2016); label-only extraction by retraining and its much higher query cost; knockoff-style imitation of deep image classifiers in outline (Orekondy, Schiele & Fritz, arXiv 2018); extraction of one layer of production language models as reported and dated by Carlini et al. (2024); and the defences the papers discuss (API minimisation, rounding and output perturbation, rate limits and query monitoring, architecture changes, watermarking). Security rule: conceptual level only; the toy targets a local synthetic function; no procedure against any real service.

**Neighbouring topics (catalogue IDs):**
- Published, link: `knowledge-distillation` (imitating a teacher's outputs — extraction is distillation without the teacher's cooperation; do not re-teach temperature or the KD loss), `model-serving` (what an API exposes), `inference-latency` (query latency bounds attack speed), `ai-cost-models` (per-query pricing), `build-buy-decisions` (API vs own model), `logistic-regression` (the toy target), `active-learning` (adaptive retraining borrows its ideas), `membership-inference`, `differential-privacy`.
- Batch-020 siblings, inline code only: `model-inversion` (pair sibling), `adversarial-examples` (substitute models for transfer attacks), `provenance-watermarking` (marking models or outputs to prove copying), `ai-red-teaming`.

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `tramer-stealing-models-2016-scoped-020` (new) | Tramèr, Zhang, Juels, Reiter, Ristenpart, "Stealing Machine Learning Models via Prediction APIs", arXiv:1609.02943v2 (3 Oct 2016), extended version of the USENIX Security 2016 paper. pdftotext; read the body in full: abstract; §1 introduction (incl. Table 1); §2 background; §3 model extraction attacks (services, Table 2, attack scenarios, threat model, error measures); §4.1 equation-solving attacks (§4.1.1 binary LR, §4.1.2 multiclass LR and MLP incl. Table 4, §4.1.3 kernel LR, §4.1.4 inversion on extracted models); §4.2 decision-tree path-finding (Algorithm 1, Tables 5–6 captions); §5 online attacks (BigML, Amazon, Table 7 caption); §6 class-label-only extraction (§6.1 linear binary, §6.2 multiclass LR, §6.3 neural networks, §6.4 RBF SVMs); §7 countermeasures; §8 related work; §9 conclusion. Not read: Appendices A–D. Figure curve values only through prose. The five authors appear in the PDF header (layout extraction) and on the arXiv listing. |
| `orekondy-knockoff-nets-2018-scoped-020` (new) | Orekondy, Schiele, Fritz, "Knockoff Nets: Stealing Functionality of Black-Box Models", arXiv:1812.02766v1 (6 Dec 2018). pdftotext; read the main paper: abstract; §1 introduction; §2 related work; §3 problem statement (victim, adversary's unknowns, attack, objective, victim's defence, comparison with KD); §4 generating knockoffs (§4.1 transfer-set construction, random and adaptive strategies, rewards; §4.2 training); §5 experimental setup (victims, Table 1, image distributions, overlaps); §6 results (§6.1 transfer set incl. truncated posteriors, Figure 9 caption; §6.2 architecture; §6.3 real-world API); §7 conclusion. Not read: supplementary appendix. Table 2 numbers only through prose. Publication venue beyond arXiv not checked. |
| `carlini-stealing-production-lm-2024-scoped-020` (new) | Carlini, Paleka, Dvijotham, Steinke, Hayase, Cooper, Lee, Jagielski, Nasr, Conmy, Yona, Wallace, Rolnick, Tramèr, "Stealing Part of a Production Language Model", arXiv:2403.06634v2 (v1 11 Mar 2024; v2 9 Jul 2024), footer: Proceedings of the 41st ICML, PMLR 235, 2024. pdftotext; read the main paper: abstract; §1 introduction incl. responsible disclosure; §2 related work; §3 problem formulation and threat model; §4 logit-vector APIs (§4.1 hidden dimension, Lemma 4.1, §4.2 full layer up to symmetries, Lemma 4.2, Table 2 caption); §5 logit-bias APIs and §6 logprob-free attacks (described here only conceptually); §7 evaluation (§7.1 logit validation, Table 4; §7.2 production models and Table 3); §8 defenses (§8.1 prevention, §8.2 mitigations); §9 future work; §10 conclusion and impact statement. Not read: appendices A–I. |

## Key claims

1. Tramèr et al. define a model extraction attack: an adversary with black-box access, but no prior knowledge of a model's parameters or training data, aims to duplicate its functionality ("steal" it). [tramer-stealing-models-2016-scoped-020 Abstract]
2. The goal is a model that achieves close to 100% agreement with the target on an input space of interest. [§1]
3. Motivations they list: avoiding pay-per-query charges (a "cross-user" extraction), violating training-data privacy (extraction as a stepping stone to attacks such as model inversion), and enabling evasion of models that detect spam, malware or fraud. [§3 "Attack scenarios"]
4. The cloud services they studied returned high-precision confidence values with labels and accepted partial queries; this differs from learning-theory settings that assume label-only membership queries. [§1]
5. They measure closeness by test error (disagreement on a test set) and uniform error (disagreement on 10,000 inputs drawn uniformly from the feature space); extraction accuracy is one minus the error. [§3 "Threat model in detail"]
6. For binary logistic regression, each query (x, f(x)) yields one linear equation w·x + β = σ⁻¹(f₁(x)), so d + 1 queries on linearly independent inputs are necessary and sufficient to recover w and β; the queries can be chosen in advance and sent as one batch. [§4.1.1]
7. On their binary datasets this gave zero test and uniform error with d + 1 queries, probability differences below 10⁻⁹, 41 queries on average and 113 at most; on Google's platform such an attack would have cost less than USD 0.10. The cost is independent of the training-set size. [§4.1.1]
8. Multiclass logistic regression and multilayer perceptrons give non-linear systems solved by minimising a loss; for multiclass LR about one query per unknown parameter sufficed; MLPs with 20 hidden units reached over 99.9% agreement with 5,410 queries on average (11,125 at most) and 100% with 54,100 on average. [§4.1.2; Table 4]
9. For kernel logistic regression, whose outputs are computed from stored training points, extraction leaked information about individual training points. [§4.1.3]
10. Decision trees were extracted with a path-finding algorithm that treats the returned confidence as a pseudo-identifier of the leaf; partial queries made it much more efficient. [§4.2]
11. Online case studies, run only against models trained in the authors' own accounts and disclosed to the services in February 2016: a 26-leaf BigML tree was extracted exactly with 1,722 or 1,150 queries; Amazon logistic regression models were extracted with 650 queries (Digits) and 1,485 (Adult), after reverse-engineering Amazon's feature extraction; attack time was dominated by query latency (about 100 ms per query on Amazon, about 500 ms on BigML). [§1 footnote 1; §5; Table 1]
12. Returning only class labels is the obvious countermeasure, but extraction stays possible at higher cost: up to 100× more queries than equation solving. [Abstract; §1]
13. For binary linear models, the label-only Lowd–Meek attack needed about 2,050 queries on average (5,650 at most), 50× more than equation solving; adaptive retraining (active-learning style) matched the target on over 99% of tested inputs with 827 queries on average. [§6.1]
14. For multiclass softmax models, 100·c·(d + 1) label-only queries (26,000 on average, 65,000 at most) gave over 99.9% agreement; equation solving achieved similar or better results with 100× fewer queries. Label-only retraining of MLPs reached 99.16% test and 98.24% uniform agreement with 108,200 queries on average. [§6.2; §6.3]
15. Countermeasures discussed: removing confidences and partial queries blocks many attacks but not label-only ones; rounding probabilities to 4–5 decimals (BigML already used 5) had no effect, rounding to 3 or 2 decimals weakened equation solving but it still vastly outperformed label-only retraining; for most trees rounding to 3–4 decimals severely undermined path-finding; differential privacy on training data is not designed to stop extraction (a trivial DP model that ignores the data and outputs zero weights is still extractable), and DP on the parameters was left open; ensembles might be more resilient (not tested). [§7]
16. Extraction resembles learning with membership queries, and the authors note that "improper" extraction techniques have been used non-adversarially for interpreting and compressing networks; Papernot et al. used a substitute model to craft adversarial examples that transfer. [§8]
17. Orekondy, Schiele & Fritz frame "functionality stealing": query a black-box image classifier with images, collect its predictions, and train a "knockoff" on the image–prediction pairs, without knowing the victim's training data, architecture or the meaning of its output classes. [orekondy-knockoff-nets-2018-scoped-020 Abstract; §3]
18. They treat knowledge distillation as a special case where the adversary knows the task, the data and has a white-box teacher; the knockoff instead lacks the teacher's logits and true labels. [§1; §2; §3 "Remarks"]
19. Querying random images from a large, different distribution (e.g., 1.2 million ILSVRC images) produced knockoffs recovering 0.81–0.96× of the victim's accuracy in the open-world setting and 0.84–0.97× in the closed-world setting at 60,000 queries; querying the victim's own training images recovered 0.92–1.05×. [§6.1]
20. An adaptive, reinforcement-learning query strategy improved sample efficiency in some settings (e.g., on CUBS200 it reached the random strategy's 60k-query accuracy of 68.3% with 10,000 queries). [§6.1]
21. More complex knockoff architectures performed better, and performance transferred across model families. [§6.2]
22. Truncating the victim's outputs only slightly hurt the knockoff: returning only the top label gave 0.76–0.84× of the full-output performance, top-2 0.91× and top-5 0.96×, and rounding to 2 decimals 0.99×. [§6.1 "truncated blackbox outputs"; Figure 9]
23. Against a commercial facial-attribute API, knockoffs reached 0.76–0.82× of the API's performance on the authors' test sets, with queries costing about USD 30. [§6.3]
24. Carlini et al. (arXiv March 2024; ICML 2024) report the first model-stealing attack that extracts precise, nontrivial information from black-box production language models: it recovers the final embedding projection layer of a transformer, up to symmetries. [carlini-stealing-production-lm-2024-scoped-020 Abstract]
25. Conceptually, the final layer maps a hidden vector of size h to a logit vector over a much larger vocabulary l, so all output logit vectors lie in an h-dimensional subspace; collecting more than h of them and counting the significant singular values reveals h, and the singular vectors give the layer up to an h × h transformation; recovering it exactly is impossible for transformers with residual connections. [§4.1; §4.2; Lemmas 4.1–4.2]
26. On open models the attack found the hidden size with an error of 0 or 1 in five of six cases (GPT-2 Small's 757 versus 768 is explained in an appendix). [§4.1–4.2; Table 2]
27. With advance permission from OpenAI, they attacked five OpenAI models available on 1 January 2024: hidden sizes of ada (1024) and babbage (2048) were confirmed; extracting their entire projection matrices cost under USD 20; the gpt-3.5-turbo models' sizes were recovered and confirmed but withheld at OpenAI's request; recovering a gpt-3.5-turbo full matrix was estimated at under USD 2,000. The extracted weights had error below 7·10⁻⁴ after alignment. [Abstract; §1; §7.2; Table 3]
28. The attack needed APIs that exposed log-probabilities together with a "logit bias" parameter; after responsible disclosure OpenAI and Google modified their APIs to prevent the attack or make it more expensive. [§1; §8; §10]
29. Defences discussed: remove the logit-bias parameter or replace it with a block-list; forbid combining logit bias and log-probabilities (the attack was 10× cheaper with both); add noise to outputs at some cost in usefulness; rate-limit logit-bias queries per prompt, which needs state and Sybil resistance and can raise privacy risks; change the architecture; detect malicious query patterns, though such detectors have often been evaded. [§8.1; §8.2]
30. The authors say the attack recovers a single layer, they see no obvious way to extend it beyond that, and learning this layer has no apparent immediate practical consequences; they present it as an existence proof. [§9; §10]

## Equations

Logistic model and its inverse (one query, one equation):

$$f(x)=\sigma(w^\top x+\beta),\qquad \ln\frac{f(x)}{1-f(x)}=w^\top x+\beta$$

Stacking d+1 queries:

$$\begin{bmatrix}x_1^\top & 1\\ \vdots & \vdots\\ x_{d+1}^\top & 1\end{bmatrix}\begin{bmatrix}w\\ \beta\end{bmatrix}=\begin{bmatrix}\ln\frac{p_1}{1-p_1}\\ \vdots\\ \ln\frac{p_{d+1}}{1-p_{d+1}}\end{bmatrix}$$

Agreement on fresh uniform inputs (Tramèr's 1 − R_unif):

$$\mathrm{Agree}=\frac{1}{\lvert U\rvert}\sum_{x\in U}\mathbf 1\big[\hat f(x)=f(x)\big]$$

Low rank of a language model's last layer (Carlini et al. Lemma 4.1, conceptual):

$$Q=W H,\qquad \operatorname{rank}(Q)\le h$$

$Q$ ($l\times n$) stacks n output logit vectors, $W$ ($l\times h$) is the final projection, $H$ ($h\times n$) the hidden states.

## Worked example (example.py, seed 2016, numpy only, synthetic, local)

Secret logistic regression, d = 8 weights (normal, sd 1.5) and bias 0.3; inputs uniform in [−1, 1]⁸; agreement measured on 10,000 fresh uniform inputs; 0.560 of fresh inputs labelled 1.

1. Full-precision probabilities, d+1 = 9 queries, solve the linear system: largest parameter error below 1e-9 (True), agreement 1.0000.
2. Rounded probabilities, least squares on usable queries (rounded 0 or 1 dropped):
   - 4 dp: 9 queries → 0.9991; 90 queries → 1.0000.
   - 2 dp: 9 → 0.9679; 90 (89 usable) → 0.9981.
   - 1 dp: 9 (7 usable) → 0.7160; 90 (76 usable) → 0.9875.
3. Labels only, logistic retraining on uniform random queries, mean of 5 runs: 9 → 0.8017; 30 → 0.8923; 100 → 0.9587; 300 → 0.9780; 1000 → 0.9931; 3000 → 0.9959; 10000 → 0.9978.

Lessons: confidences make extraction exact and cheap; rounding raises the query count but more queries recover most of the loss; label-only needs on the order of 1000 queries for 99% agreement here (about 100× the 9 queries of equation solving), echoing Tramèr's "up to 100×". Design note: the first draft printed the raw parameter error (4.0e-15), which is platform-dependent; it was replaced by a below-1e-9 check.

## Exercises (with answers)

1. Understanding. How do extraction, distillation and inversion differ? Answer: extraction copies a model's function through its API without the owner's cooperation; distillation trains a student on a teacher the trainer controls (Orekondy et al. call KD a special case with full knowledge); inversion infers inputs or attributes of people from a model and can use an extracted copy (Tramèr §4.1.4).
2. Hand calculation. A one-feature logistic API returns 0.5 at x = 0 and 0.8808 at x = 1. Recover w and β. How many queries for d = 20? Answer: ln(0.5/0.5) = 0 = β; ln(0.8808/0.1192) = ln 7.389 ≈ 2.0 = w + β, so w = 2.0. For d = 20, 21 queries.
3. Boundary. Rounding to 1 decimal: why do some queries become useless, and does rounding stop extraction? Answer: a probability rounded to 0.0 or 1.0 has infinite log-odds and gives no equation (7 of 9 usable in the toy). With 9 queries agreement is 0.7160 but with 90 queries 0.9875: rounding raises cost, it does not stop the attack; Tramèr found 2–3 decimals weakened but did not stop equation solving, and Orekondy found rounding to 2 decimals left knockoffs at 0.99×.
4. Evidence judgment. A headline says "researchers stole ChatGPT". What did Carlini et al. actually report? Answer: the final projection layer (up to an h × h transformation) and hidden size of OpenAI models available on 1 January 2024, with OpenAI's permission; sizes of ada and babbage disclosed, gpt-3.5-turbo sizes withheld; one layer only; APIs were changed after disclosure.
5. Transfer/method choice. You run a pay-per-query API for a small linear model. Which defences, and what do the toy numbers say? Answer: return labels or coarse scores if acceptable; block partial queries; rate-limit and monitor per account (in the toy a 100-query cap leaves label-only at 0.9587 but cannot stop the 9-query equation attack if confidences are returned); remember Sybil accounts; consider watermarking to prove copying (`provenance-watermarking`); weigh lost usefulness for honest users.

## Chinese terminology

model extraction 模型提取; model stealing 模型窃取; prediction API 预测接口 (API); query 查询; confidence value 置信度; class label 类别标签; label-only 仅标签; equation solving 方程求解; linear system 线性方程组; least squares 最小二乘; log-odds 对数几率; agreement 一致率; fidelity 保真度; test error / uniform error 测试误差 / 均匀误差; cross-user extraction 跨用户提取; ML-as-a-service 机器学习即服务; pay-per-query 按查询计费; membership query 成员查询（学习理论）; retraining 重训练; adaptive retraining 自适应重训练; active learning 主动学习; decision tree path-finding 决策树路径搜索; knockoff 仿冒模型; transfer set 迁移集; functionality stealing 功能窃取; knowledge distillation 知识蒸馏; substitute model 替代模型; evasion 逃避检测; rounding 舍入; truncation 截断; top-k; rate limit 速率限制; output perturbation 输出扰动; watermarking 水印; embedding projection layer 嵌入投影层; hidden dimension 隐藏维度; singular value decomposition 奇异值分解; logit bias logit 偏置; log-probabilities 对数概率; responsible disclosure 负责任披露; Sybil attack 女巫攻击.

## Pitfalls for the writer

- Tramèr's d+1 claim assumes full-precision probabilities and linearly independent queries; say so.
- Their online attacks targeted models in their own accounts; services were notified; do not imply they stole customers' models.
- "Up to 100× more queries" is for label-only versus equation solving in specific model classes (multiclass LR, NNs); for binary linear models Lowd–Meek was 50× and adaptive retraining needed 827 queries on average.
- Knockoff numbers are relative to the victim's accuracy and measured at 60k queries; the real API is not named in what I read — do not name it.
- Carlini et al.: report as dated (models available on 1 January 2024; arXiv March 2024, ICML 2024); one layer; mitigations deployed; no description of the logit-bias procedure beyond "needed logit bias plus log-probabilities".
- Do not claim watermarking prevents extraction; it is a provenance tool (sibling `provenance-watermarking`), not covered by our sources' experiments.
- Toy numbers are synthetic and seed-dependent (seed 2016 picked as a nod to the paper's year, not tuned).
- Security: no attack code against any real API; the toy API is a local function.

## Checker corrections (independent AI check, 2026-12-04)

- Claim 28: Carlini et al. state that all their attacks require a logit-bias parameter; log-probabilities are not strictly required (a logprob-free variant exists), but the attack is about 10x cheaper when both are available (§8.2; §9 "Removing the logit bias assumption"). The intro says the attack applies to APIs exposing full logprobs or a logit bias.
- Source venue: the CVF open-access page lists Knockoff Nets in the Proceedings of CVPR 2019 (June 2019); arXiv v1 is 6 December 2018 and has no journal-ref or comment field.
- Claim 22: the truncation numbers come from one experiment (Caltech-256 victim, ILSVRC queries, Figure 9).
- Claim 15: the rounding experiments for equation solving were on softmax models (Figure 7).
- Worked example: with 1-decimal rounding and 9 queries only 7 equations remain for 9 unknowns, so the least-squares solution is underdetermined (numpy returns the minimum-norm fit); the article now says so.
