# stress-testing — fact sheet (batch 018)

## Scope

**This article answers:** what a stress test of an ML model is (an evaluation on deliberately designed inputs that probes one required behaviour), why average-case i.i.d. test accuracy misses such behaviours, the main families of stress tests (competence, distraction and noise tests for NLI; CheckList's MFT/INV/DIR as a test-type grid; stratified, shifted and contrastive evaluations in D'Amour et al.; contrast sets with a consistency metric), the underspecification argument (many models with equal held-out accuracy behave differently on stress tests, so stress tests must be run on the model you will ship and their spread reported), and how stress tests differ from adversarial attacks and from average-case benchmarks. A synthetic bag-of-words sentiment model shows eight seeds that tie on the i.i.d. test set and split on targeted tests.

**Neighbouring topics (catalogue IDs):**
- Published, link: `ml-testing` (already explains CheckList MFT/INV/DIR, metamorphic tests, failure-rate formula and a toy CheckList suite — do not repeat; recap in two sentences and link), `benchmark-design` (published this batch: construct validity, annotation artifacts, adversarial/dynamic collection — link, do not repeat), `slice-evaluation` (stratified evaluation, worst-group accuracy), `vision-robustness` (ImageNet-C corruptions and pixel attacks), `natural-language-inference`, `sentiment-analysis`, `model-evaluation`, `deep-ensembles` (seed ensembles), `generalization`.
- Batch-018 sibling: `out-of-distribution` (shifted test sets, accuracy on the line). Unpublished, inline code: `adversarial-examples`, `ai-red-teaming`, `evaluation-reporting`, `effect-sizes`.

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-04, arXiv PDFs fetched with curl, read as pdftotext output)

| ID | What was read |
|---|---|
| `naik-nli-stress-2018-scoped-018` (new) | Naik, Ravichander, Sadeh, Rose, Neubig, "Stress Test Evaluation for Natural Language Inference", arXiv:1806.00692v3 (13 Jun 2018); arXiv comment "COLING 2018"; CC BY 4.0. Read the whole main text: abstract, §1, §2 error typology (100 errors, Table 1), §3 construction (competence: antonymy, numerical reasoning; distraction: word overlap, negation, length mismatch via tautologies; noise: spelling) with Table 2 and Table 3, §4 experiments (4.2–4.6, Tables 4–5), §5 related work, §6 conclusion. Not read: references, appendices. |
| `damour-underspecification-2020-scoped-018` (new) | D'Amour, Heller, Moldovan et al. (40 authors), "Underspecification Presents Challenges for Credibility in Modern Machine Learning", arXiv:2011.03395v2 (24 Nov 2020). Read: abstract, §1, §2.1–2.3 (definition of underspecification, structural vs underspecified failures, three stress-test types), §3.3 last paragraphs (PRS example result), §4 protocol (ensembles from seed perturbation; magnitude, unpredictability via Spearman, systematicness), §5 computer vision (ImageNet-C and ObjectNet results text), §7.3 NLI (BERT seeds, HANS and Naik stress tests), §9 discussion. Not read: §3.1–3.2, §6, §7.1–7.2, §8 except its conclusion, tables (numbers lost in extraction), appendices. A later journal version exists; not opened, so not cited. |
| `gardner-contrast-sets-2020-scoped-018` (new) | Gardner et al. (26 authors), "Evaluating Models' Local Decision Boundaries via Contrast Sets", arXiv:2004.02709v2 (1 Oct 2020). Read the whole main text: abstract, §1 with Fig. 1, §2 (toy illustration Fig. 2, local decision boundary, contrast set and contrast consistency definitions, not adversarial examples), §2 design choices (post hoc, crowdsourcing, automatic, adversarial construction, negative predictive power), §3 three dataset walkthroughs, §4 results (Table 2, humans Table 3, fine-grained analysis), §5 related work, §6 conclusion. Not read: appendices. Venue not verified; cited as arXiv v2. |
| `ribeiro-checklist-2020-scoped-018` (reuse, unchanged row) | Re-read 2026-12-04 for this topic: abstract, §1 with Fig. 1, §2 (capabilities, MFT/INV/DIR, templates and masked-LM suggestions), Table 1 header and examples. |

Obsidian notes consulted: none.

Not read (not cited): McCoy et al. 2019 (HANS) — only as described by D'Amour §7.3; Jia & Liang 2017 — only as described by Naik and Gardner; Jacovi et al. 2020 contracts; ObjectNet and ImageNet-C papers; Kaushik et al. counterfactual augmentation; the JMLR version of D'Amour et al.

## Key claims

1. Held-out accuracy often overestimates NLP model performance: held-out sets share the training data's biases, and one aggregate number hides where the model fails. [ribeiro §1]
2. Behavioural (black-box) testing checks input–output behaviour without looking inside the model, so it can compare models trained on different data or third-party models. [ribeiro §1, §2]
3. CheckList crosses capabilities (vocabulary, negation, robustness, NER, fairness, ...) with three test types: MFT (simple labelled cases for one behaviour), INV (label-preserving perturbation, prediction should stay) and DIR (perturbation with a known direction of change); INV and DIR need no labels. [ribeiro §2]
4. Naik et al. borrow "stress testing" from software engineering: testing beyond normal operational capacity to find weaknesses and check that specifications are met. [naik §1]
5. They built the stress tests from an error analysis of the best sentence-encoder model on MultiNLI: 100 misclassified examples, categories such as word overlap 29%, negation 13%, antonymy 5%, numerical reasoning 4%, length mismatch 3%, grammaticality 3%, real-world knowledge 12%, ambiguity 6%, unknown 26%. [naik §2]
6. They organise tests into competence tests (antonymy, numerical reasoning), distraction tests (word overlap, negation, length mismatch) and noise tests (spelling errors). [naik §3]
7. Distraction tests append a tautology, which preserves the entailment relation: "and true is true" to the hypothesis (word overlap), "and false is not true" (negation), "and true is true" five times to the premise (length mismatch). [naik §3.2]
8. Constructed labels were checked by annotators on samples (e.g. antonymy: 86% agreed contradiction; numerical: 91% agreed with the generated label). [naik §3.1]
9. All six models lost accuracy on every stress test; on numerical reasoning none beat the 33% random baseline; on negation accuracy fell by about 23 points on average. Example: NB 74.2% on MultiNLI matched dev vs 39.5% on negation and 15.1% on antonymy. [naik §4.2–4.4, Table 3]
10. Training on the negation distraction made a BiLSTM robust to that tautology, but it collapsed on a different tautology ("green is not red"). [naik §4.6, Table 5]
11. Naik et al. contrast their tests with Jia & Liang's adversarial distractors for reading comprehension, which are not label-preserving for NLI, not interpretable and break the single-sentence format; stress tests allow phenomenon-by-phenomenon evaluation. They intend stress tests to supplement standard evaluation. [naik §1, §6]
12. D'Amour et al.: an ML pipeline is underspecified when it can return many predictors with equivalently strong held-out performance in the training domain; such predictors can behave very differently in deployment. [damour abstract, §1, §2.1]
13. Underspecified failure differs from structural failure: in structural failure the i.i.d.-optimal predictor must use a spurious feature, so identically trained models share the defect; under underspecification the training data simply do not distinguish credible from spurious inductive biases. [damour §1, §2.2]
14. Stress tests are evaluations that probe a predictor by observing its outputs on specifically designed inputs, falsifying an explicit "contract" about expected behaviour. [damour §2.3]
15. They review three types: stratified evaluations (subgroups), shifted evaluations (a different test distribution, e.g. ImageNet-C noise or ObjectNet), and contrastive evaluations on matched sets of transformed inputs, citing CheckList. [damour §2.3]
16. Their protocol: build an ensemble by perturbing small parts of the pipeline (e.g. random seed), confirm near-equal i.i.d. performance, then run stress tests; they check the magnitude of variation, its unpredictability from i.i.d. performance (Spearman rank correlation) and that it is systematic. Variation, not uniform degradation, is the signature. [damour §1, §4]
17. 50 ResNet-50 models differing only in seed reached 75.9% ± 0.11 top-1; on some ImageNet-C corruptions the variation across seeds was an order of magnitude larger than i.i.d. variation, with weak correlation to i.i.d. accuracy. [damour §5]
18. Five BERT-Large pretraining checkpoints each fine-tuned 20 times on MultiNLI stayed within 83.4–84.4% on MNLI matched, yet varied widely on HANS and the Naik stress tests; the variation depended on fine-tuning and pretraining seeds, was hard to predict from validation accuracy, and different stress tests were weakly correlated. [damour §7.3]
19. Implications: test models on application-specific stress tests and check that performance is stable; designing stress tests matched to requirements is a major challenge; low correlation between stress tests means one test does not cover others; their seed-only exploration underestimates the problem. [damour §9]
20. Gardner et al.: when a dataset has systematic gaps, an i.i.d. test set can reward simple decision rules that miss the intended ability. [gardner abstract, §2]
21. A contrast set is a sample of points from the local decision boundary around a test instance (the pivot), created by experts through small perturbations that (typically) change the gold label. [gardner §1, §2]
22. Contrast consistency: whether the model is correct on every element of the set; reported as the share of sets fully correct. [gardner §2, Table 2 caption]
23. Contrast sets are not adversarial examples: adversarial examples change the model's decision but not the gold label, while contrast sets are model-agnostic and built without a model in the loop. [gardner §2]
24. Contrast sets have only negative predictive power: they can show misalignment but cannot confirm alignment. [gardner §2 design choices]
25. On 10 datasets, models scored lower on contrast sets than on original test sets (e.g. IMDb BERT 93.8 → 84.2, consistency 77.8; DROP 79.9 → 54.2 F1; UD parsing consistency 17.3); about 1–3 minutes per perturbed example for most datasets. [gardner §3, §4, Table 2]
26. Authors tested themselves on original and contrast examples and performed comparably on both, so the drops are not because contrast sets are harder or noisier. [gardner §4, Table 3]

## Equations

Stress-test accuracy (naik §3.2, our notation):
$$\text{Acc}_{\text{stress}}=\frac{1}{|D|}\sum_{i\in D}\mathbf 1\big[f(p_i,h_i\oplus a)=c_i\big]$$
D: dev set; p, h: premise and hypothesis; a: tautology appended; c: gold label.

Contrast consistency (gardner §2):
$$\text{consistency}=\frac{1}{M}\sum_{m=1}^{M}\prod_{(x',y')\in C_m}\mathbf 1\big[\hat y(x')=y'\big]$$
M: number of contrast sets, C_m includes the pivot.

Underspecification (damour §2.1, our notation): near-optimal set
$$F^{*}=\{f\in F:\ R_P(f)\le R_P^{\min}+\epsilon\}$$
and the stress spread across seeds, range of a stress metric over sampled members of F*.

## Worked example (example.py; synthetic; data seed 1806, model seeds 0–7; < 1 s)

Vocabulary: 3 positive and 3 negative verbs, 3 positive and 3 negative adjectives, 4 nouns, function words; training reviews "i {verb} it, a {adj} {noun}" with matching polarity; 10% label noise; 2,000 training and 4,000 i.i.d. test reviews. Bag-of-words logistic regression; weights start from N(0,1) by seed; 300 gradient steps; tokens never seen in training (never, not, and, true, is, but, the, end, was, unk) keep their random starting weights.
- All 8 seeds: i.i.d. accuracy 0.904 (range 0.000); template (pivot) accuracy 1.000.
- Per seed (MFT negation failure / INV distractor / INV typo / verb-only acc / adjective-only acc / DIR failure / contrast consistency):
  - 0: 1.000 / 0.000 / 0.000 / 1.000 / 1.000 / 0.000 / 0.000
  - 1: 1.000 / 0.500 / 0.000 / 1.000 / 1.000 / 0.000 / 0.000
  - 2: 0.736 / 0.000 / 0.500 / 1.000 / 1.000 / 0.000 / 0.264
  - 3: 1.000 / 0.097 / 0.000 / 1.000 / 1.000 / 1.000 / 0.000
  - 4: 1.000 / 0.000 / 0.000 / 1.000 / 0.917 / 0.000 / 0.000
  - 5: 0.847 / 0.000 / 0.500 / 1.000 / 1.000 / 0.000 / 0.153
  - 6: 1.000 / 0.000 / 0.500 / 0.500 / 0.667 / 0.000 / 0.000
  - 7: 0.500 / 0.431 / 0.000 / 1.000 / 1.000 / 0.000 / 0.500
- Summary: MFT negation failure range 0.500, mean 0.885, 0 seeds perfect; INV distractor range 0.500, mean 0.128, 5 perfect; INV typo range 0.500, mean 0.188, 5 perfect; verb-only range 0.500, mean 0.938, 7 perfect; adjective-only range 0.333, mean 0.948, 6 perfect; DIR range 1.000, mean 0.125, 7 perfect; contrast consistency range 0.500, mean 0.115, 0 perfect.
- seed 0 weights: loved 1.11, great 1.42, not −0.13, true −0.67.
- seed 1: "and true is true" adds +3.32 to every score; "but the end was dull" adds −5.94. seed 3: +2.13 and +1.48 (so DIR fails on all 36 positive cases).
- 72 cases per suite, 36 for DIR.

Interpretation: the i.i.d. test set cannot tell the eight models apart. Negation fails for every seed (a bag of words cannot represent it: a structural failure in D'Amour's sense). The other suites split the seeds: which model you get decides whether it survives a distractor, a typo or a missing cue. For a linear bag-of-words model an appended clause shifts every score by the same amount, which is why DIR is all or nothing.

## Exercises (with answers)

1. (Understanding) Why does a high i.i.d. test accuracy not show that an NLI model understands negation? Answer: the test set shares the training set's artifacts and rewards shortcuts; negation-word cues correlate with contradiction [naik §2–3]; a targeted test isolates the behaviour; NB fell from 74.2% to 39.5% [naik Table 3].
2. (Hand calculation) A contrast set suite has 4 sets of 3 examples. The model gets set 1 fully right, sets 2 and 3 two of three, set 4 one of three. Accuracy over all examples and contrast consistency? Answer: correct 3+2+2+1 = 8 of 12 = 0.667; consistency 1/4 = 0.25.
3. (Boundary / counterexample) Eight models have the same test accuracy and all fail a negation test. Is this evidence of underspecification? Answer: no; uniform failure points to a structural limit (here a bag of words cannot represent negation); underspecification shows as variation across equally good models (e.g. INV distractor 0 to 0.5 in the toy) [damour §1, §4].
4. (Distinction) A teammate generates inputs by gradient search that flip the model's prediction without changing the true label and calls it a stress test. What is different from a contrast set or a Naik-style stress test? Answer: that is an adversarial attack: model-specific, searched against one model, label-preserving with the decision changing; contrast sets are model-agnostic expert edits that change the gold label [gardner §2]; Naik's stress tests are fixed, interpretable, phenomenon-specific and applied to all models [naik §1].
5. (Transfer / method) You will ship one of several fine-tuned models that tie on validation. How do you use stress tests? Answer: write the required behaviours as contracts; build stress suites for each (MFT/INV/DIR, shifted, stratified, contrast sets); run them on every candidate, report spread across seeds, not only the mean; pick by the stress results relevant to deployment; keep held-out stress variants (Naik: training on one tautology did not transfer) [damour §9; naik §4.6].

## Chinese terminology

| English | Chinese |
|---|---|
| stress test | 压力测试 |
| behavioural testing | 行为测试 |
| Minimum Functionality test (MFT) | 最小功能测试（MFT） |
| Invariance test (INV) | 不变性测试（INV） |
| Directional Expectation test (DIR) | 方向预期测试（DIR） |
| competence / distraction / noise test | 能力测试 / 干扰测试 / 噪声测试 |
| tautology | 重言式 |
| natural language inference (NLI) | 自然语言推断（NLI） |
| entailment / contradiction / neutral | 蕴含 / 矛盾 / 中立 |
| underspecification | 欠规范（underspecification） |
| structural failure | 结构性失败 |
| inductive bias | 归纳偏置 |
| stratified / shifted / contrastive evaluation | 分层评测 / 偏移评测 / 对比评测 |
| contrast set | 对比集 |
| pivot | 枢轴样本 |
| contrast consistency | 对比一致性 |
| local decision boundary | 局部决策边界 |
| adversarial example | 对抗样本 |
| shortcut / spurious correlation | 捷径 / 虚假相关 |
| random seed | 随机种子 |

## Pitfalls for the writer

- ml-testing already teaches CheckList; here only recap and link.
- Naik's abstract says six models, the body calls four "state-of-the-art" plus two baselines; say six models (four strong encoders plus two baselines).
- Naik's 23.4-point negation drop is the paper's reported average; the text says state-of-the-art models, but Table 3 drops average about 23.3 over all six models and 25.3 over the four strong encoders (checker note), so state only the reported average.
- D'Amour's numbers: only the ones quoted above were read in text; tables were not extractable.
- Contrast sets "typically" change the label; not always.
- The toy's underspecification comes mostly from weights of tokens never seen in training keeping their random start, plus weights the data leave unconstrained; this is one simple mechanism, not D'Amour's experiments.
- Do not claim stress tests prove robustness: they only have negative predictive power (Gardner).
