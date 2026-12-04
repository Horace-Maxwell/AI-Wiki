# slice-evaluation — fact sheet (batch 018)

## Scope

**This article answers:** what slice evaluation is (measuring a model separately on subsets, or slices, of the evaluation data), why an aggregate metric can hide a failing subgroup (hidden stratification), how worst-group accuracy summarises group results, how slices are found (predefined, error auditing, automatic slice discovery with Slice Finder and Domino), why searching many slices produces false alarms and what multiple-comparison corrections do, why small slices are noisy, and how to report and gate on slices.

**Neighbouring topics (catalogue IDs):**
- Published, link: `model-evaluation` (protocols; mentions group slices), `generalization` (group-mixture shift and group DRO risk, already with a worked hidden-group example — do not repeat; this article is about evaluation practice), `confusion-matrix`, `calibration-metrics` (subgroup calibration), `ml-testing` (Breck's ML Test Score incl. Model 6 slice gates; points to this article), `ml-monitoring` (slice bias in production), `dataset-documentation` (subgroup composition), `multiple-testing` (Bonferroni, Holm, BH in depth), `hypothesis-testing`, `statistical-power`, `confidence-intervals`, `bootstrap`, `p-values`, `vision-robustness`.
- Not published, inline code only: `fairness-definitions`, `fairness-tradeoffs`, `model-cards`, `evaluation-reporting`, `out-of-distribution`, `stress-testing`, `effect-sizes`, `benchmark-design`.

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `oakden-rayner-hidden-stratification-2020-scoped-018` (new) | L. Oakden-Rayner, J. Dunnmon, G. Carneiro, C. Ré, "Hidden Stratification Causes Clinically Meaningful Failures in Machine Learning for Medical Imaging", ACM CHIL '20 (doi 10.1145/3368555.3384468); 9-page author copy on G. Carneiro's Adelaide page, pdftotext. Read: abstract, §1, §2, §3 (three measurement methods), §4.1 (CIFAR-100, Table 1, Fig. 1 caption; hip fracture Table 2; MURA Table 3, Fig. 2 caption), §4.2 (CXR-14 error audit), §4.3 (k-means, Table 4), §5, §6 first paragraph. Not read: rest of §6, references. Also read in full the shorter arXiv:1909.12475v2 (ML4H at NeurIPS 2019 extended abstract, 6 pp.), which is a different, earlier version; claims are cited to the CHIL paper. |
| `sagawa-group-shifts-2020` (reuse, row unchanged) | Sagawa, Koh, Hashimoto, Liang, ICLR 2020, arXiv:1911.08731v2. Read for this topic (evaluation side only): abstract, §1, §2 incl. Eqs. 1–4 and §2.1 applications (group = (attribute, label) pair; smallest-group sizes), §3 intro and §3.1 (ERM average vs worst-group test accuracies). Not read: §3.2 onward, algorithm and appendices. |
| `chung-slice-finder-2019-scoped-018` (new) | Y. Chung, T. Kraska, N. Polyzotis, K. H. Tae, S. E. Whang, "Automated Data Slicing for Model Validation: A Big data – AI Integration Approach", arXiv:1807.06068v3 (7 Jan 2019; the extended version of their Slice Finder work), pdftotext. Read: abstract, §1 (Example 1, Table 1, multiple comparisons 1 − 0.95^8 = 0.34), §2 (slice as conjunction of feature–value pairs, counterpart, Welch's t-test, effect size φ, Definition 1), §3 intro, §3.1.1 clustering baseline, §3.2 false discovery control (α-investing, mFDR, why not Bonferroni/BH), the §5 paragraph comparing Bonferroni, BH and α-investing. Not read: §3.1.2–3.1.3 algorithm details, §3.3 beyond its first lines, §4, most of §5, §7, references. |
| `eyuboglu-domino-2022-scoped-018` (new) | S. Eyuboglu, M. Varma, K. Saab, J.-B. Delbrouck, C. Lee-Messer, J. Dunnmon, J. Zou, C. Ré, "Domino: Discovering Systematic Errors with Cross-Modal Embeddings", ICLR 2022, arXiv:2203.14960v3, pdftotext. Read: abstract, §1, §2, §3, §4 (Algorithm 1, slice types, model generation, 1,235 settings, precision-at-10), §5 (embed, error-aware mixture model Eq. 1, describe), §6 (6.1–6.3), §7, §8 reproducibility, §9 ethics. Not read: appendices. |
| `breck-ml-test-score-2017-scoped-017` (reuse, row unchanged) | Google-hosted PDF re-downloaded 2026-12-04; re-read Model 6 (slices; global +1% while one country −50%; absolute and incremental release thresholds) and Monitor 7 (prediction bias in aggregate and on slices). |

Notes consulted for orientation only: none from the user's Obsidian vault.

Not read: Foster & Stine on α-investing; Holm 1979 (the published `multiple-testing` article covers Holm with its own sources); the Model Cards paper (Mitchell et al. 2019); Gulshan et al. and other studies cited by Oakden-Rayner.

## Key claims

1. Hidden stratification: a dataset contains unrecognised subsets of cases that affect training, measured performance and outcomes; it arises from labels that describe the meaningful variation only coarsely (e.g. a "lung cancer" class containing solid and subsolid tumours). [Oakden-Rayner abstract, §1]
2. When subsets are unlabelled, aggregate measures such as sensitivity or ROC-AUC can be dominated by larger subsets, so even held-out test results may be falsely reassuring. [Oakden-Rayner §1]
3. Three ways to measure it: schema completion (label a fuller set of subclasses on test data; limited by the schema author), error auditing (inspect model errors for regularities; depends on the auditor), algorithmic measurement (e.g. clustering; still needs human review and depends on separability). [Oakden-Rayner §3]
4. CIFAR-100 (20 superclasses × 5 subclasses): the worst subclass can trail its superclass by over 30 accuracy points; randomly permuting subclass labels reduced inter-subclass performance variance by 66% on average, so the spread is not random variation. [Oakden-Rayner §4.1, Fig. 1]
5. Dropping 75% of the dolphin subclass cut superclass accuracy by 4 points but dolphin accuracy by 14 points (0.78 to 0.64). [Oakden-Rayner Table 1]
6. A hip-fracture model with AUC 0.994 had overall sensitivity 0.981 but 0.900 on subtle fractures (38 cases) and 0.911 on cervical fractures (81 cases), significantly lower (p < 0.01). [Oakden-Rayner §4.1, Table 2]
7. On CXR-14 pneumothorax, overall AUC was 0.87, 0.94 with chest drains and 0.77 without; 80% of test pneumothoraces had drains; PPV 0.90 vs 0.60. Drains are a treatment, so the failing subset (untreated) is the clinically dangerous one. [Oakden-Rayner §4.2]
8. Simple k-means on pre-softmax features found clusters with very different drain prevalence on CXR-14 (0.17 vs 0.84) but no meaningful separation on MURA. [Oakden-Rayner §4.3, Table 4]
9. Hidden stratification occurred on subsets with low prevalence, poor label quality, subtle features or spurious correlates; testing for it is necessary but not sufficient; the authors argue models should not be certified for deployment without careful testing for it. [Oakden-Rayner abstract, §5, §6]
10. Models highly accurate on average can consistently fail on atypical groups, for example by relying on spurious correlations. [Sagawa abstract, §1]
11. Sagawa et al. form groups as (spurious attribute, label) pairs and report worst-group accuracy, the accuracy on the worst-performing group; the worst-case risk over group mixtures equals the maximum group risk. [Sagawa §2 Eq. 3, §2.1, §3]
12. Standard (ERM) models reached average test accuracy 97.3%, 94.8%, 82.5% on Waterbirds, CelebA, MultiNLI but worst-group accuracy 60.0%, 41.1%, 65.7%. [Sagawa §3.1]
13. The smallest training group was 56 examples in Waterbirds (waterbirds on land backgrounds) and 1387 in CelebA (blond-haired males). [Sagawa §2.1]
14. The average–worst gap came from different generalization gaps across groups, not from poor training accuracy (worst-group training accuracy ≥ 99.9%). [Sagawa §3.1]
15. Slice Finder defines a slice as a conjunction of feature–value predicates (e.g. country = DE ∧ gender = Male); fewer literals = more interpretable. [Chung §2.1]
16. On UCI Census, overall log loss was 0.35 but 0.56 on the Education = Doctorate slice (0.4k rows). [Chung Table 1]
17. Overall performance can fail to reflect smaller slices; but searching for the worst slices without safeguards finds slices too small to matter or false discoveries, because performance on small slices is noisy. [Chung §1]
18. A problematic slice is tested against its counterpart (the rest of the data) with Welch's t-test on per-example loss plus an effect-size threshold, because significance and magnitude answer different questions. [Chung §2.3]
19. With a 0.05 test, 8 tests already give 1 − 0.95^8 = 0.34 chance of at least one false positive (if independent), and slice searches test hundreds or thousands. [Chung §1]
20. Slice Finder controls marginal false discovery rate with α-investing because it allows an unknown number of tests in sequence; Bonferroni and Benjamini–Hochberg need the number of tests in advance or become conservative as it grows. [Chung §3.2]
21. Clusters are harder to interpret than predicate slices. [Chung §1, §3.1.1]
22. The same machinery compares two models by testing the per-example loss difference on each slice, e.g. before pushing a new model. [Chung §2.2]
23. Domino defines a data slice as a group of examples sharing an attribute; a model has degraded performance on a slice if its expected metric there is worse than outside by more than ε. [Eyuboglu §1 footnote, §3]
24. For images, audio and time series, important slices are often unlabelled; slice discovery methods embed inputs and then cluster or reduce dimension; good slices must be underperforming and coherent (a human-understandable concept). [Eyuboglu §1–§2]
25. Domino evaluated slice discovery methods on 1,235 generated settings (rare, correlation and noisy-label slices) with precision-at-10; Domino identified 36% of slices, 12 points better than prior methods, and named the slice exactly in 35% of settings. [Eyuboglu abstract, §4]
26. Domino's authors warn that such tools can give a false sense of security and that standard evaluation on accurately labelled, representative test sets is still needed. [Eyuboglu §9]
27. Breck et al.: slicing avoids fine-grained problems masked by a global metric, e.g. global accuracy +1% while one country drops 50%; release tests can impose absolute slice thresholds (error < 5%) and incremental ones (change < 1% versus the previous model). [Breck Model 6]
28. Breck et al.: prediction bias should be zero in aggregate and on slices; detecting bias is a useful canary. [Breck Monitor 7]

## Equations

Per-group accuracy, overall accuracy as a weighted average, worst-group accuracy (groups g with n_g rows, n total):
$$\mathrm{acc}_g=\frac{1}{n_g}\sum_{i\in g}\mathbf 1[\hat y_i=y_i],\qquad \mathrm{acc}=\sum_g\frac{n_g}{n}\,\mathrm{acc}_g,\qquad \mathrm{WGA}=\min_g\mathrm{acc}_g$$

Slice versus counterpart error rates (our choice of test: one-sided two-proportion z-test with pooled rate; Slice Finder uses Welch's t on per-example loss):
$$z=\frac{\hat e_S-\hat e_{S'}}{\sqrt{\bar e(1-\bar e)\big(\frac{1}{n_S}+\frac{1}{n_{S'}}\big)}}$$

Bonferroni and Holm (m tests, p-values sorted p_(1) ≤ … ≤ p_(m)):
$$\text{Bonferroni: } p_j\le\frac{\alpha}{m},\qquad \text{Holm: reject }p_{(1)},\dots,p_{(j)}\text{ while }p_{(j)}\le\frac{\alpha}{m-j+1}$$

95% normal-approximation half-width for an accuracy p measured on n rows:
$$h\approx1.96\sqrt{\frac{p(1-p)}{n}}$$

## Worked example (example.py; synthetic; numpy + stdlib; < 1 s; seed 1859)

Fixed scoring rule (not trained): label y ∈ {0,1}; spurious attribute a equals y 95% of the time; score = 0.5·(y + N(0, 0.9²)) + (a − 0.5); predict 1 if score > 0.25.
1. Overall accuracy 0.918 on 20,000 rows. Groups: y=0,a=0: 9452 rows (0.473), acc 0.952; y=0,a=1: 518 (0.026), 0.272; y=1,a=0: 526 (0.026), 0.304; y=1,a=1: 9504 (0.475), 0.954. Worst-group accuracy 0.272 (y=0,a=1). Rows where a ≠ y: 0.052 of data, accuracy 0.288.
2. Slice search: 20 random binary metadata columns (unrelated to errors) plus one real column "site" (= the a ≠ y indicator for 70% of rows, else 5% random). Single-column slices and all two-column conjunctions: 882 slices, 41 containing site=1, 841 not. One-sided z-tests: p < 0.05 flags 86 (41 with site=1, 45 without); Bonferroni flags 41 (41, 0); Holm flags 41 (41, 0). Smallest p among slices without site=1: 0.0016 (m00=0 & m14=0).
3. Half-widths at accuracy 0.90: n=25 ±0.118; 100 ±0.059; 400 ±0.029; 1600 ±0.015; 6400 ±0.007. 200 random slices of 25 rows at true 90%: observed min 0.68, max 1.00, share below 0.80: 0.040.

## Exercises (with answers)

1. (Understanding) Why is overall accuracy 0.918 when one group is at 0.272? — Overall accuracy is a weighted average; the two failing groups are 2.6% each, so their errors move the average little. Check: 0.473·0.952 + 0.026·0.272 + 0.026·0.304 + 0.475·0.954 ≈ 0.918.
2. (Hand calculation) 841 slices with no real effect, each tested at 0.05: expected false flags? Bonferroni threshold for 882 tests? — 841 × 0.05 ≈ 42 (linearity of expectation; no independence needed); observed 45. 0.05/882 ≈ 5.7 × 10⁻⁵; the smallest null p (0.0016) is far above it.
3. (Hand calculation) How many rows does a slice need for a ±0.02 half-width at accuracy 0.90? — n ≥ 1.96² · 0.09 / 0.02² ≈ 864.4, so 865.
4. (Boundary) A team reports worst-group accuracy over four predefined groups and declares the model safe. What can go wrong? — Groups not defined are not checked (hidden stratification); a group may hide subgroups; with small groups, the minimum of many noisy estimates is biased low (toy: true 0.90, worst of 200 slices of 25 rows 0.68). Report n and an interval per group; prespecify slices; use error audits or discovery tools, remembering they can miss slices (Domino §9).
5. (Transfer) Design a slice gate for a release. — Prespecify important slices (e.g. by country, device, label subclass) before seeing results; set absolute and incremental thresholds per slice (Breck Model 6); require a minimum slice size or use intervals; correct for the number of slices (Holm, or FDR control such as α-investing for exploratory search); log any discovered slice as a hypothesis to confirm on fresh data.

## Chinese terminology

| English | Chinese |
|---|---|
| slice / slice evaluation | 切片 / 切片评测 |
| subgroup / subclass / superclass | 子群 / 子类 / 超类 |
| hidden stratification | 隐藏分层 |
| aggregate metric | 汇总指标 |
| worst-group accuracy | 最差组准确率 |
| spurious correlation / attribute | 虚假相关 / 虚假属性 |
| schema completion | 模式补全 |
| error auditing | 错误审查 |
| algorithmic measurement | 算法化测量 |
| slice discovery | 切片发现 |
| counterpart | 补集（对照部分） |
| effect size | 效应量 |
| multiple comparisons | 多重比较 |
| false discovery | 假发现 |
| family-wise error | 族错误 |
| Bonferroni correction / Holm procedure | Bonferroni 校正 / Holm 方法 |
| alpha-investing | α 投资（alpha-investing） |
| confidence interval half-width | 置信区间半宽 |
| release gate | 发布关卡 |
| cross-modal embedding | 跨模态嵌入 |

## Pitfalls for the writer

- arXiv 1909.12475 is the shorter ML4H extended abstract; cite numbers to the CHIL paper (author copy).
- Sagawa's numbers are for ERM models trained to convergence with standard regularization; do not discuss group DRO training results (generalization covers the setup).
- Slice Finder uses Welch's t-test on per-example loss and α-investing; our code uses a two-proportion z-test and Bonferroni/Holm — say these are our choices.
- Domino's 36% and 12-point figures are from its abstract; the intro says prior methods reach no more than 23%; avoid deriving one from the other.
- The toy "model" is a fixed rule, and the site column is constructed to be informative; random metadata are independent of errors by construction.
- Holm and Bonferroni give the same result here; Holm is never less powerful but can coincide.
- Expected false positives use linearity of expectation; the 1 − 0.95^m formula needs independence, which overlapping slices violate.
