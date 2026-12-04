# ml-testing — fact sheet (batch 018)

## Scope

**This article answers:** how to test a machine-learning system before and while it ships: unit tests for data and feature code, data validation (schema) tests, behaviour tests of the model in the CheckList style (minimum functionality, invariance, directional expectation), regression tests against a fixed "golden" set, training-pipeline smoke tests, flaky tests caused by nondeterministic training and how tolerances fix them, and how the ML Test Score rubric organises all of this. It also names the test oracle problem and metamorphic relations, from the Zhang et al. survey.

**Neighbouring topics (catalogue IDs):**
- Published, linkable: `ml-lifecycle` (already explains the ML Test Score scoring rule with the minimum over four sections and the Table V bands; this article only uses the rubric as a map and links there; the alias "ML Test Score" belongs to ml-lifecycle), `training-pipelines` (pipeline steps, validation step, continuous training), `data-pipelines`, `testing-numerical-code` (tolerances and references for numerical code; do not repeat its finite-difference material), `random-seeds`, `git-reproducibility`, `model-evaluation`, `train-test-splits`, `sentiment-analysis`, `debugging-models`, `deployment-strategies`, `canary-shadow`, `model-registry`, `data-versioning`, `experiment-tracking`.
- Unpublished (inline code only): `ml-ci-cd` (where these tests run and gate releases), `ml-monitoring`, `data-drift`, `stress-testing` (adversarial and extreme inputs), `slice-evaluation` (per-slice metrics in depth), `reproducibility`.
- Not covered: formal verification of neural networks, adversarial robustness testing in depth, coverage criteria for neural networks (DeepXplore-style neuron coverage), fairness testing in depth.

## Kind and level

`engineering`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `breck-ml-test-score-2017-scoped-017` (existing row, reused unchanged) | Google-hosted PDF (10 pp., created 2017-12-15), pdftotext. For this topic read pp. 1–8 in full: abstract, §I (p. 1), Data 1–7 (pp. 2–3), Model 1–7 (pp. 3–4), Infra 1–7 (pp. 4–5), Monitor 1–7 (pp. 6–7), §VI.A scoring and Table V (pp. 7–8), §VII.A–D (p. 8). Not read: references; Fig. 4 bar values. |
| `ribeiro-checklist-2020-scoped-018` (new) | M. T. Ribeiro, T. Wu, C. Guestrin, S. Singh, "Beyond Accuracy: Behavioral Testing of NLP Models with CheckList", arXiv:2005.04118v1 (8 May 2020), 11-page PDF, pdftotext. Published in Proceedings of ACL 2020, pp. 4902–4912 (venue and pages checked via the arXiv abstract page comment and Crossref, DOI 10.18653/v1/2020.acl-main.442; the ACL Anthology PDF itself was not opened). Read pp. 1–9 in full: abstract, §1 with Fig. 1, §2 (2.1 capabilities, 2.2 test types, 2.3 templates, masked-LM suggestions, open source), §3 with Tables 1–3 and footnotes 2–4, §4 (4.1 commercial-team session, 4.2 user study with Table 4), §5 related work, §6 conclusion. Not read: references and pp. 10–11. |
| `zhang-ml-testing-survey-2019-scoped-018` (new) | J. M. Zhang, M. Harman, L. Ma, Y. Liu, "Machine Learning Testing: Survey, Landscapes and Horizons", arXiv:1906.10742v2 (21 Dec 2019), 37-page PDF, pdftotext. Journal version IEEE Transactions on Software Engineering 48(1): 1–36, 2022 (checked via Crossref, DOI 10.1109/TSE.2019.2962027; journal PDF not opened). Read: abstract and §1 (pp. 1–2, incl. Fig. 1 caption and contributions), §2 preliminaries (pp. 2–4), §3.1 definitions (p. 4), §3.2 workflow incl. 3.2.1–3.2.3 (pp. 4–5), §3.3 components (p. 5), start of §3.4 and §3.4.1 correctness (pp. 5–6), §3.5 with Table 1 (pp. 8–9), start of §4.1 (p. 9), §5.2 intro, §5.2.1 metamorphic relations and start of §5.2.2 (pp. 12–14), §7.1 data testing incl. 7.1.1–7.1.4 (pp. 21–22), start of §10.1 (p. 27). Not read: §§3.4.2–3.4.8 beyond headings, §4.2 onward except the parts listed, §§5.1, 5.3–5.6, §6, §7.2–7.3, §§8–9, §10.2, references. |

Not read: Breck et al. 2019 "Data Validation for Machine Learning" (only known through Zhang §7.1), Segura et al. on metamorphic testing, the CheckList repository code, Google's Rules of ML, any flaky-test empirical studies.

## Key claims

1. ML system behaviour depends strongly on data and models that cannot be specified in advance; training is like compilation whose source is code plus data, so training data needs testing like code and a trained model needs production practices like a binary. [breck §I p. 1]
2. The ML Test Score lists 28 tests in four groups of seven (data, model, infrastructure, monitoring); it omits generic software practice such as unit-test coverage but calls out ML-specific places for unit or integration tests; each test is an assertion to check, the more often the better. [breck abstract, §I p. 1]
3. In a survey of several dozen Google teams, no test was implemented by more than 80% of teams. [breck §I p. 1]
4. Data 1: feature expectations should live in a schema that can be checked automatically (their example: an adult's height lies between one and ten feet); build it from training statistics adjusted by domain knowledge; use it on input data at training and serving time (Monitor 2). [breck Data 1 p. 2; Monitor 2 p. 6]
5. Data 7: feature creation code needs unit tests; once a feature bug enters data generation it can be almost impossible to detect, especially if it is present in both training and test data. One interviewed team found a thousand-line untested feature file. [breck Data 7 p. 3; §VII.A p. 8]
6. Model 6: a global metric can hide slice failures (global accuracy up 1% while one country drops 50%); release tests can use absolute thresholds per slice (error below 5%) and incremental ones (change below 1% versus the previous model). [breck Model 6 p. 3]
7. Infra 1: ideally training twice on the same data gives identical models; in practice training is often not reproducible; random number generation can be seeded, but initialization order and multithreaded or distributed data ordering are further sources of nondeterminism; ensembling can help. [breck Infra 1 p. 4]
8. Infra 2: a unit test that generates random input and trains for one gradient step catches many library mistakes; other checks are restoring from a checkpoint, training a few iterations and verifying the loss decreases, and overfitting a model to memorise its training data. [breck Infra 2 pp. 4–5]
9. Breck et al. advise avoiding "golden tests" that partially train a model and compare it with a previously generated model: they are hard to maintain without blindly updating the golden file, give little insight when they break, and flaky tests are a danger. [breck Infra 2 p. 5]
10. Infra 3: the whole pipeline (data assembly, features, training, verification, deployment) needs an automated integration test run continuously and with new model or server releases; fast versions on a data subset or simpler model can be backed by slower, production-like runs. In interviews this test had much lower adoption and often covered serving but not training. [breck Infra 3 p. 5; §VII.C p. 8]
11. Infra 4: before serving, an automated system must bless or veto a model; loose thresholds against a validation set catch slow degradation, and comparing predictions with the previous model under tighter thresholds catches sudden drops. [breck Infra 4 p. 5]
12. Canarying catches issues like unservable models, but typically long after the decisions that caused them; catching them in unit or integration tests is preferable. [breck §VII.C p. 8]
13. Scoring: half a point per test run manually with documented results, a full point if automated and repeated; sum per section; the final score is the minimum over the four sections. [breck §VI.A p. 7]
14. CheckList: held-out accuracy often overestimates NLP model performance, because held-out sets are not comprehensive and share the training data's biases, and one aggregate number hides where the model fails. [checklist abstract, §1 p. 1]
15. CheckList adopts behavioural (black-box) testing: validating input–output behaviour without knowledge of internal structure; this allows comparing models trained on different data or third-party models. [checklist §1 p. 1; §2 p. 2]
16. Tests form a matrix: capabilities as rows (Vocabulary+POS, Taxonomy, Robustness, NER, Fairness, Temporal, Negation, Coreference, Semantic Role Labeling, Logic) and test types as columns. [checklist §2, §2.1 p. 2]
17. A Minimum Functionality Test (MFT), inspired by unit tests, is a set of simple labelled examples checking one behaviour; an Invariance test (INV) applies label-preserving perturbations and expects the same prediction; a Directional Expectation test (DIR) expects the output to change in a known direction (e.g. sentiment should not become more positive after adding "You are lame."). INV and DIR are inspired by metamorphic testing and need no labels. [checklist §2.2 p. 3]
18. Test cases are generated at scale from templates filled by a Cartesian product of word lists, helped by masked-language-model suggestions. [checklist §2.3 p. 3; p. 4]
19. For INV tests, a model fails when its prediction changes and the probability changes by more than 0.1; DIR tests in Table 1 fail if sentiment moves the wrong way by more than 0.1. [checklist §3 footnote 4 p. 5; Table 1 p. 4]
20. On commercial sentiment APIs and fine-tuned BERT/RoBERTa, CheckList found high failure rates: e.g. a negation MFT failure rate of 76.4% for one commercial model (Fig. 1), location-name changes altering 20.8% of one model's predictions, and near-100% failure for all commercial models when the negation comes at the end. [checklist Fig. 1 p. 2; §3 p. 5]
21. BERT and RoBERTa failed simple negation MFTs although they were 91.5% and 93.9% accurate on the negation-containing subset of the SST-2 validation set. [checklist §3 p. 6]
22. Passing a test is not proof of a property: commercial models passed simple fairness sanity checks, which shows only that they are not unfair enough to fail those tests. [checklist §3 p. 5]
23. In a user study (18 participants, 2 hours, QQP model), users with capabilities plus templates wrote 13.5 tests (198 cases per test) and found 6.2 bugs of severity 3 or more, versus 5.8 tests and 2.2 bugs unaided; a Microsoft team in a roughly 5-hour session found new bugs in an extensively tested commercial model. [checklist §4.1 p. 7; §4.2, Table 4 p. 8]
24. CheckList cannot directly address non-behavioural issues such as data versioning problems, labelling errors, annotator biases, worst-case security or lack of interpretability. [checklist §5 p. 9]
25. Zhang et al. define an ML bug as any imperfection in an ML item causing a discordance between existing and required conditions, and ML testing as any activity designed to reveal ML bugs; they organise work by properties (what), components (where: data, learning program, framework) and workflow (how). [zhang §3.1 p. 4]
26. ML testing suffers a pernicious form of the oracle problem: systems are built to answer questions whose correct answer is not known. [zhang §1 p. 1]
27. Compared with traditional testing, ML testing tests data and code, behaviour changes over time with new data, the oracle is often unknown, adequacy criteria are unknown, false positives are prevalent, and testers include data scientists. [zhang §3.5, Table 1 pp. 8–9]
28. A metamorphic relation links a change in input to an expected change (or no change) in output across several executions, e.g. sin(x) = sin(π − x); it acts as a pseudo-oracle; in ML many relations are transformations of training or test data expected to leave predictions unchanged or change them predictably. [zhang §5.2.1 pp. 12–13]
29. Offline testing before deployment relies on test data that does not fully represent future data, so online testing (runtime monitoring, A/B tests, bandits) complements it; after a bug is repaired, regression testing checks the repair and that no new problem appeared. [zhang §3.2.1–3.2.3 pp. 4–5]
30. Data bugs matter because predictions are often logged and fed back into training, which can amplify small bugs; in Breck et al.'s production data validation system (part of TFX) the three most common data bug types were a new feature column, unexpected string values, and missing feature columns (as summarised by Zhang). [zhang §7.1, §7.1.4 pp. 21–22]
31. The survey covered 144 papers; about 120 address supervised learning, three unsupervised and one reinforcement learning; 93 centre on correctness and robustness. [zhang §1 p. 2]

## Equations

$$\hat f=\frac{1}{n}\sum_{i=1}^{n}\mathbf{1}[\text{case } i \text{ fails}]$$
Failure rate of a behaviour test with n generated cases. CheckList reports this per test (claim 20). Reading: the share of cases where the model breaks the expected behaviour.

$$\text{INV fails}\iff\hat y(x')\neq\hat y(x),\qquad\text{DIR fails}\iff s(x')-s(x)>\delta$$
x: original input; x′: perturbed input; ŷ: predicted label; s: score (here: sentiment); δ: tolerance (CheckList uses 0.1 on probabilities; our example uses 0.1 on a mean word score). DIR written for an edit that should not raise the score. Reading: invariance asks "same answer?", direction asks "did it move the wrong way by more than δ?".

$$P(\text{flaky failure})=P(A<\tau)\approx\Phi\!\left(\frac{\tau-\mu}{\sigma}\right)$$
A: the metric a test checks (accuracy) on one run with an unseeded random state; μ, σ: its mean and standard deviation across seeds; τ: the test threshold; Φ: the standard normal CDF. Normal approximation is ours. Reading: a threshold close to the typical value fails by luck often; a threshold several σ below fails almost never.

## Worked example (`example.py`)

Synthetic, numpy 1.26 + stdlib. A toy sentiment scorer averages word weights from a 10-word lexicon; a negator flips the next word's sign; "never" is deliberately missing from the negator list; the score is the mean weight per word (a deliberate design flaw for the DIR test). Label: pos if score > 0.05, neg if < −0.05, else neutral.

Printed output (quote these):
- unit test of one-hot with unknown bucket: rows sum to 1 True, unseen value in unknown bucket True.
- data checks on 200 synthetic rows: 3 missing ages, 2 ages outside [0, 120], 1 country not in schema.
- MFT negation, 40 cases (4 negators × 2 verbs × 5 nouns): failure rate 25.0% (all "never" cases).
- INV change place name, 450 cases (5 nouns × 10 × 9 ordered place pairs): failure rate 20.0% (every pair involving the city "Nice", which is also a positive lexicon word).
- DIR add negative phrase, 21 cases: failure rate 42.9% (9 of 21: the three most negative bases × 3 tails); e.g. score('awful.') = −3.00, score('awful. It was slow.') = −1.00 (averaging dilutes).
- golden set 43 examples, accuracy 0.977 → 0.930 after a tokenizer refactor that strips apostrophes; aggregate gate (drop ≤ 0.05) passes; flip gate fails with 2 flips, e.g. "I don't like the food." (and "I didn't love the flight."). The one old error is "I never liked the crew." (neutral instead of neg).
- smoke test: correct gradient, loss 0.693 → 0.400 after 5 steps, train accuracy 1.00 after 200 steps, pass; sign bug, loss 0.693 → 1.762, accuracy 0.25, FAIL.
- flaky tests: test accuracy over 400 seeds mean 0.810, sd 0.020, min 0.73, max 0.86; strict test acc ≥ 0.78 fails in 5.5% of runs (normal approx 6.7%); tolerance test acc ≥ 0.70 (5.5 sd below the mean) fails in 0.0%; exact equality on 200 pairs of runs with different seeds: weights equal 0%, accuracy equal 16%; same seed twice gives identical weights: True.

Limits: toy rule model, not a learned NLP model; tests are tiny; "unseeded" runs are simulated by different seeds; the flake rate depends on the invented data and threshold.

## Exercises (with answers)

1. **Understanding.** Why can an INV or DIR test run on unlabelled production text but an MFT cannot? — INV and DIR compare the model with itself before and after a perturbation (same label, or a known direction); no ground truth is needed. An MFT checks each case against a stated label, so someone must supply the labels (often by construction from a template).
2. **Hand calculation.** Accuracy across seeds has mean 0.81 and sd 0.02. A test requires accuracy ≥ 0.78. Using the normal approximation, how often will it fail on correct code? Where must the threshold sit for a failure chance below one in a million? — z = (0.78 − 0.81)/0.02 = −1.5, Φ(−1.5) ≈ 0.067, about 6.7% (the example measured 5.5%). Φ(−5) ≈ 2.9 × 10⁻⁷, so about 5 sd below the mean: 0.81 − 5 × 0.02 = 0.71 or lower (the example's 0.70 is 5.5 sd below).
3. **Boundary / counterexample.** A refactor drops golden-set accuracy from 0.977 to 0.930, within a 0.05 tolerance. Is the change safe? — Not necessarily: two specific negation examples flipped. Aggregate tolerances hide which cases changed; a flip check, or slice-level thresholds (Breck Model 6), reveals that one capability broke. Conversely, a flip is not always a regression; the reviewer must decide whether the new output is wrong.
4. **Boundary.** All 30 fairness MFTs pass. Can you claim the model is fair? — No. CheckList stresses that passing shows only that the model is not unfair enough to fail those simple tests; untested inputs and other definitions of fairness remain open.
5. **Transfer / method choice.** A team retrains a click model nightly. Which tests belong in the nightly pipeline and which on every code change? — Every code change: fast unit tests of feature code, a one-step or few-step training smoke test, schema checks on a sample. Nightly: data validation of the new batch, full training, validation against the current model with loose and tight thresholds and slice checks, then canary. Use tolerances rather than exact equality where training is nondeterministic.

## Chinese terminology

| English | 中文 |
|---|---|
| ML testing | 机器学习系统测试 |
| unit test | 单元测试 |
| integration test | 集成测试 |
| smoke test | 冒烟测试 |
| regression test | 回归测试 |
| golden set / golden test | 黄金集（golden set）/ 黄金测试 |
| data validation | 数据校验 |
| schema | 模式（schema） |
| behavioural (black-box) testing | 行为测试（黑盒测试） |
| capability | 能力 |
| Minimum Functionality Test (MFT) | 最小功能测试（MFT） |
| Invariance test (INV) | 不变性测试（INV） |
| Directional Expectation test (DIR) | 方向预期测试（DIR） |
| perturbation | 扰动 |
| template | 模板 |
| failure rate | 失败率 |
| test oracle, oracle problem | 测试预言，测试预言问题 |
| metamorphic relation / testing | 蜕变关系 / 蜕变测试 |
| flaky test | 不稳定测试（flaky test） |
| nondeterminism | 非确定性 |
| tolerance | 容差 |
| seed | 随机种子 |
| slice | 切片 |
| canary | 金丝雀 |
| model validation | 模型校验 |
| training-serving skew | 训练–服务偏差 |

## Pitfalls for the writer

- The 80% figure is about a survey of several dozen Google teams; not an industry statistic.
- Breck warns against golden tests that compare partially trained models with a stored model; our golden-set test compares deterministic predictions on fixed inputs. Say so and do not present golden tests as Breck's recommendation. Infra 4's "compare predictions to the previous version with tight thresholds" is the closest Breck idea.
- CheckList's numbers are for specific 2019–2020 commercial APIs and models; do not generalise to current models.
- The CheckList user-study bug counts are self-reported severities in a 2-hour study.
- Zhang's survey counts are up to June 2019.
- The ML Test Score scoring rule is explained in `ml-lifecycle`; do not reuse its alias "ML Test Score".
- The flake-rate formula is our normal approximation; the example's measured 5.5% differs from the approximate 6.7% because accuracy on 100 test examples is discrete and not exactly normal.
- Seeding makes a test reproducible but can hide that some seeds fail; seeded tests should still use tolerances.
