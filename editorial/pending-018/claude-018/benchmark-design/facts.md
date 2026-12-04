# benchmark-design — fact sheet (batch 018)

## Scope

**This article answers:** what makes a benchmark useful as a measuring instrument: a clear claim about what the score is supposed to measure (construct validity); how tasks and items are chosen; difficulty and headroom; saturation; label quality; how many items are needed to separate models (statistical power); annotation artifacts and shortcuts that let trivial models score well; adversarial and dynamic collection with models in the loop; and the lifecycle of a benchmark from release through saturation to refresh or retirement. A synthetic example computes power against item count, accuracy curves on an easy and a hard test, the ceiling set by wrong labels, and a hypothesis-only shortcut rule on an artifact-laden and a balanced test.

**Neighbouring topics (catalogue IDs):**
- Published, link: `ai-benchmarks-history` (GLUE, SuperGLUE, MMLU history; task-balanced vs pooled aggregation — do not repeat), `model-evaluation`, `statistical-power` (exact binomial power; this article only applies power to item counts), `hypothesis-testing`, `bootstrap`, `data-labeling` (how labels are made; Northcutt's ranking flip is already there — only cite the error rate here), `inter-annotator-agreement`, `natural-language-inference`, `language-evaluation`, `reasoning-evaluation`, `data-leakage`.
- Batch-018 or later, inline code only: `benchmark-contamination`, `effect-sizes`, `evaluation-reporting`, `stress-testing`, `out-of-distribution`, `human-evaluation`, `llm-as-judge`, `slice-evaluation`.

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `raji-everything-benchmark-2021-scoped-018` (new) | Raji, Bender, Paullada, Denton, Hanna, "AI and the Everything in the Whole Wide World Benchmark", NeurIPS 2021 Datasets and Benchmarks track, arXiv:2111.15366v1 (26 Nov 2021), pdftotext. Read the body §§1–6 (pp. 1–10): introduction, background (generality, history of benchmarking incl. the Common Task Framework, construct validity §2.3), §3 case studies ImageNet and GLUE/SuperGLUE, §4 limits (task design, de-contextualized data, community use), §5 alternatives, §6 conclusion. Not read: appendix A and references beyond spot checks. |
| `card-little-power-2020-scoped-018` (new) | Card, Henderson, Khandelwal, Jia, Mahowald, Jurafsky, "With Little Power Comes Great Responsibility", EMNLP 2020, pp. 9263–9274, ACL Anthology PDF, pdftotext. Read abstract, §1, §2 (simulation algorithm, Fig. 2), §3 (3.1 McNemar's test, Table 1, 3.2 parameter estimation, 3.3 Table 2 MDE and the 46% / 51% / 37% figures), the §4 summary sentence on machine translation (2,000 sentences ≈ 75% power for 1 BLEU), the §5 key-takeaways list, §6 overall recommendations and §7 conclusion. Not read: body of §4 and §5 beyond those parts, appendices. |
| `gururangan-annotation-artifacts-2018-scoped-018` (new) | Gururangan, Swayamdipta, Levy, Schwartz, Bowman, Smith, "Annotation Artifacts in Natural Language Inference Data", NAACL-HLT 2018 (short), pp. 107–112, ACL Anthology PDF. Read the whole body §§1–6 incl. Tables 1–5 and Fig. 1 caption. Not read: references beyond spot checks. |
| `kiela-dynabench-2021-scoped-018` (new) | Kiela et al., "Dynabench: Rethinking Benchmarking in NLP", NAACL-HLT 2021, pp. 4110–4124, ACL Anthology PDF. Read abstract, §1 (Fig. 1 caption), §2 background (2.1–2.3), §3 (3.1 features, 3.2 the four initial tasks, 3.3 Table 1 vMER), §4 caveats and objections up to "Is it expensive?". Not read: the rest of §4 after the cost paragraph's opening, §5 onward, appendices. |
| `northcutt-label-errors-2021-scoped-018` (reuse, unchanged row) | Re-read 2026-12-04: abstract, §1 (contributions; lower bound 3.3%; 2,916 (6%) ImageNet validation errors; rankings unchanged after removing errors), §5 definitions 1–7, §5.1 correctable-set ranking changes and §5.2 opening. |

Notes consulted for orientation only: none from the user's Obsidian vault.

Not read (not cited): Bowman & Dahl 2021 (quoted in Raji only); Nie et al. 2020 ANLI paper (only as described in Dynabench); Schlangen 2021; Recht et al. 2019; Poliak et al. 2018; IRT literature (our logistic difficulty model is a modelling choice, not a sourced claim).

## Key claims

1. Raji et al. define a benchmark as a dataset (at least test data) plus a metric, taken to represent one or more tasks or abilities and adopted by a community as a shared framework for comparing methods. [raji §2.2]
2. Construct validity, in their usage, is how well a benchmark's data and metrics represent the task or claim it is used to support. [raji §2.3]
3. They quote Bowman and Dahl that there is no simple test for whether a benchmark validly measures model ability. [raji §2.3]
4. Their main argument: benchmarks presented as measures of "general" abilities (for example ImageNet for visual understanding, GLUE for language understanding) cannot support that claim, because any dataset is specific, finite and contextual. [raji abstract, §1, §4]
5. Task selection for such benchmarks looks like convenience sampling: GLUE's tasks came from about 30 proposals gathered informally from colleagues and were filtered by practical criteria such as licensing, formats and insufficient headroom. [raji §4.1.1]
6. Their recommendation: develop and present benchmarks for concrete, well-scoped, contextualized tasks, and use other methods (test suites, audits, adversarial testing, error and disaggregated analysis, ablations) for broader questions. [raji §5]
7. The Common Task Framework (public training data, competitors, a scoring referee) from the 1980s is the precursor of modern benchmarking; it targeted tightly scoped practical tasks like speech recognition and machine translation. [raji §2.2, §3]
8. Card et al.: power is the probability that an experiment detects a true effect; underpowered comparisons miss real improvements and, when significant, tend to exaggerate (Type M) or reverse (Type S) the true effect. [card abstract, §1]
9. They propose estimating power by simulation: generate many datasets under assumed effect and variance, run the planned test on each, and count the share that are significant with the correct sign. [card §2, Fig. 2]
10. For two classifiers on the same items, the standard test is McNemar's test, which uses only items where the models disagree; power depends on test-set size, expected accuracy difference and agreement rate. [card §3.1, Fig. 3]
11. Their Table 2 estimates minimum detectable effects (80% power) against the May 2020 state of the art: for example WNLI (147 items) +5.26 points, MRPC (1,725) +1.62, SST-2 (1,821) +1.02, versus average claimed improvements of +1.72, +0.63 and +0.57; so most comparisons on WNLI, MRPC and SST-2 are unlikely to be adequately powered. [card §3.3, Table 2]
12. In a leave-one-out analysis of reported GLUE improvements, only 46% would have had adequate power and about 51% would have been significant. [card §3.3]
13. For machine translation, test sets of about 2,000 sentences have roughly 75% power to detect a 1-BLEU difference. [card abstract, §4]
14. Recommendations: run power analyses before evaluation; for new datasets, the test size determines the minimum detectable effect and should be chosen accordingly; for tasks that can no longer detect typical improvements, enlarge the test set or retire the task. [card §5 takeaways, §6]
15. Gururangan et al. show that crowd-written NLI hypotheses contain annotation artifacts: a fastText classifier that sees only the hypothesis reaches 67.0% on SNLI and 53.9% / 52.3% on MultiNLI matched / mismatched, against majority baselines of 34.3% and 35.4% / 35.2%. [gururangan §2, Table 2]
16. Artifacts trace to annotator heuristics: negation words (no, nobody, never, nothing) mark contradictions; generic words (animal, outdoors) and removal of gender mark entailments; modifiers, superlatives and purpose clauses mark neutral; neutral hypotheses are longer; 8.8% of SNLI entailments are fully contained in their premise vs 0.2% of others. The guideline example itself may have primed some heuristics. [gururangan §3, Tables 3–4]
17. Splitting test sets into Easy (the hypothesis-only model is right) and Hard (it is wrong), three strong NLI models drop sharply on Hard: e.g. DIIN 86.5 full, 93.4 Easy, 72.7 Hard on SNLI; on MultiNLI matched DIIN 77.0 full, 87.6 Easy, 64.1 Hard. [gururangan §4, Table 5]
18. Removing Easy examples is not a clean fix: it can create new artifacts (e.g. "no" then mostly appears in other classes) and removes real inference phenomena; artifacts are a property of the sample distribution, so balancing them across labels may be better. [gururangan §4]
19. They conclude that NLI progress had been overestimated and that supervised models will exploit shortcuts in data if they exist. [gururangan abstract, §5]
20. Dynabench's Figure 1 shows benchmark saturation: newer benchmarks reach estimated human performance within a few years; GLUE saturated within a year of release. [kiela §1 Fig. 1, §2]
21. Kiela et al. argue models that reach "super-human" benchmark scores still fail simple challenge examples, because benchmarks contain unwanted statistical and social biases that make them artificially easy. [kiela §1]
22. Dynabench collects data dynamically over rounds with models in the loop: annotators try to write examples a target model gets wrong but another person gets right, and other humans validate them; the validated model error rate (vMER) was 33–44% across the four initial tasks. [kiela abstract, §3, Table 1]
23. In ANLI (seed for the Dynabench NLI task) models with over 90% on SNLI and MNLI could not exceed 50% on rounds 2 and 3. [kiela §3.2]
24. Risks they acknowledge: annotators may overfit to one model, distributions may become unnatural, and results may not transfer to future models; they suggest ensembles of models in the loop, evaluating on all rounds plus static test sets, and mixing adversarial with non-adversarial data. [kiela §4]
25. Northcutt et al. estimate at least 3.3% label errors on average across ten popular test sets, including 2,916 (6%) in the ImageNet validation set; removing errors left overall rankings largely unchanged, but rankings on the corrected subset changed a lot. [northcutt abstract, §1, §5.1]

## Equations

McNemar statistic (Card §3.1, in counts):
$$\chi^2=\frac{(b-c)^2}{b+c}$$
b: items only model B gets right; c: items only model A gets right. Compare with 3.841 for α = 0.05 (one degree of freedom).

Logistic difficulty model for the toy (our modelling choice):
$$P(\text{correct}\mid\theta,d)=\frac{1}{1+e^{-1.7(\theta-d)}}$$
θ: model ability; d: item difficulty.

Measured accuracy with symmetric label noise (binary task; derived):
$$\mathrm{Acc}_{\text{obs}}=(1-\varepsilon)\,a+\varepsilon\,(1-a)$$
a: accuracy against true labels; ε: share of wrong labels, independent of the model's errors. Consequences: ceiling 1 − ε; measured gaps shrink by the factor 1 − 2ε.

## Worked example (example.py; synthetic, seed 1958, < 1 s)

1. Power of McNemar's test, models disagree on 15% of items, 4,000 simulations per cell, significant with the right sign:
   - gap 0.01: n=100 0.04, 300 0.06, 1000 0.13, 3000 0.29, 10000 0.73
   - gap 0.02: 0.07, 0.14, 0.38, 0.81, 1.00
   - gap 0.03: 0.11, 0.26, 0.68, 0.99, 1.00
   - gap 0.05: 0.25, 0.61, 0.98, 1.00, 1.00
2. Expected accuracy of five model generations (abilities −1, 0, 1, 2, 3) on 1,000 items:
   - easy test (difficulties ~ N(−1.5, 1)): 0.636 0.852 0.956 0.990 0.998; step gains +0.216 +0.105 +0.033 +0.008
   - hard test (~ N(1.5, 1)): 0.044 0.149 0.363 0.639 0.856; step gains +0.105 +0.214 +0.276 +0.217
3. 5% wrong labels: true 0.90 → 0.860; 0.95 → 0.905; 0.99 → 0.941; 1.00 → 0.950.
4. Shortcut (3,000 items, 3 classes): artifact-laden test (negation in 5% / 8% / 60% of entail / neutral / contradict; mean length 6 / 10 / 8): majority 0.344, hypothesis-only rule 0.680; a model that reads the premise half the time and otherwise follows the rule: full 0.844, Easy 1.000, Hard 0.511. Balanced test (negation 20% everywhere, length 8 everywhere): majority 0.337, rule 0.336; same model: full 0.669, Easy 1.000, Hard 0.502.

Analytic check of one power cell: gap 0.03, n = 1000: b + c ≈ 150, E[b − c] = 30, sd ≈ √150 ≈ 12.2, z ≈ 2.45, power ≈ Φ(2.45 − 1.96) ≈ 0.69 (simulation 0.68).

Interpretation: a 2-point difference needs about 3,000 items for 80% power when the models disagree on 15% of items; 100 items detect almost nothing. On the easy test the last generations gain under one point each (saturation) while the hard test still separates them. Wrong labels cap the measurable score at 0.95 and shrink gaps by 10%. The shortcut rule doubles the majority baseline on the artifact-laden test and inflates the model's score from 0.669 to 0.844 with no change in its true skill; the Easy/Hard split exposes it. Easy = 1.000 is by construction (the model falls back on the rule).

## Exercises (with answers)

1. (Understanding) What is construct validity, and why can a high score on a "general language understanding" benchmark fail it? Answer: whether the benchmark's items and metric represent the claimed ability; a fixed, finite set of English sentence-classification tasks chosen for convenience cannot stand for language understanding in general (Raji §4).
2. (Hand calculation) Two models disagree on 200 of 1,000 items; B alone is right on 112, A alone on 88. Is the difference significant at 0.05? Answer: χ² = (112 − 88)² / 200 = 576/200 = 2.88 < 3.841 → not significant, although the accuracy gap is 2.4 points.
3. (Hand calculation) With 5% random label errors on a binary task, model A has true accuracy 0.97, model B 0.99. Measured? Answer: A: 0.95·0.97 + 0.05·0.03 = 0.9215 + 0.0015 = 0.923; B: 0.9405 + 0.0005 = 0.941; true gap 0.02, measured gap 0.018 = 0.9 × 0.02.
4. (Boundary) A benchmark's hypothesis-only baseline scores 0.68 on a 3-class task. Does that mean the items are wrong? Answer: no; artifacts do not make items incorrect, they skew the sample (Gururangan §4). It means part of the score can be earned without the intended skill; report baselines that see partial inputs and the Easy/Hard split.
5. (Transfer) You must design a benchmark to compare chat models that differ by about 2 points. List design decisions. Answer: state the claim (construct) and the population of tasks; estimate disagreement and run a power analysis (toy: ~3,000 items for 80% at a 15% disagreement rate); calibrate difficulty so current models sit away from the ceiling; audit labels and agreement; run partial-input baselines; plan refreshes (adversarial rounds or new items) and a retirement rule when the minimum detectable effect exceeds typical gains (Card §6).

## Chinese terminology

| English | Chinese |
|---|---|
| benchmark | 基准（基准测试） |
| construct validity | 构念效度 |
| construct | 构念 |
| headroom | 余量 |
| saturation | 饱和 |
| ceiling | 天花板（上限） |
| item, item difficulty | 题目、题目难度 |
| statistical power | 统计功效 |
| minimum detectable effect (MDE) | 最小可检测效应（MDE） |
| McNemar's test | McNemar 检验 |
| agreement rate / disagreement | 一致率 / 分歧 |
| Type M / Type S error | M 型错误（幅度） / S 型错误（符号） |
| label noise, label error | 标签噪声、标签错误 |
| annotation artifact | 标注伪迹 |
| shortcut | 捷径 |
| hypothesis-only baseline | 仅看假设句的基线 |
| premise / hypothesis | 前提 / 假设句 |
| adversarial data collection | 对抗式数据收集 |
| model in the loop | 模型在环 |
| dynamic benchmark | 动态基准 |
| validated model error rate (vMER) | 经验证的模型错误率（vMER） |
| Common Task Framework | 共同任务框架 |
| retire a benchmark | 让基准退役 |

## Pitfalls for the writer

- Card's MDE numbers are tied to May 2020 SOTA and their regression assumptions; they are estimates.
- Our power numbers assume a 15% disagreement rate and independent items; real benchmarks have clustered items and different agreement.
- Gururangan's percentages are for specific datasets in 2018; artifacts are a distributional property, not item errors.
- Dynabench's vMER numbers are not comparable across tasks (the paper says so).
- Raji et al. is a position paper; present it as argument, not measurement.
- Northcutt's ranking flip on the corrected subset is covered in `data-labeling`; here cite only the error rates and "rankings largely unchanged overall".
- The logistic difficulty model, label-noise formula and shortcut world are our constructions.

## Checker corrections (supersede the notes above)

- Raji et al.: GLUE drew on 30 proposals (not "about 30").
- Dynabench: validated model error rate = validated model errors / all examples collected.
