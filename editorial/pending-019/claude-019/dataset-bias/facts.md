# dataset-bias — fact sheet (batch 019)

## Scope

**This article answers:** how a dataset comes to misrepresent the world or the people a model will serve. It uses Suresh and Guttag's life-cycle framework to separate historical bias, representation (sampling and coverage) bias, measurement bias (proxy features and labels), aggregation bias and evaluation bias, with learning and deployment bias named briefly. It reports three classic measurements of skew: Torralba and Efros's cross-dataset tests for vision benchmarks, Shankar et al.'s geographic audit of ImageNet and Open Images, and Buolamwini and Gebru's intersectional audit of commercial gender classifiers. A synthetic example shows an undersampled group, a proxy label that misses true positives, an intersectional cell hidden by marginal averages, and what reweighting, more data from the same process, and corrected labels each change.

**Neighbouring topics (catalogue IDs):**
- Published, link: `sampling-bias` (inclusion probabilities, inverse-probability weights; do not re-derive), `slice-evaluation` (subgroup metrics, worst-group accuracy, multiple testing; do not repeat), `dataset-documentation` (datasheets; recording composition), `data-labeling`, `inter-annotator-agreement`, `medical-imaging` (shortcut learning in X-ray models), `benchmark-design` (annotation artifacts), `face-recognition`, `genomics-ai` (ancestry skew in genomic data), `out-of-distribution`, `domain-adaptation`, `imbalanced-learning`, `importance-sampling`.
- Batch-019 siblings, inline code only: `representation-harms` (stereotyping and erasure; this article stays with data), `fairness-definitions`, `fairness-tradeoffs` (which error rates to equalise), `algorithmic-discrimination` (legal and allocation questions), `responsible-ai`.

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `suresh-guttag-harms-2021-scoped-019` | H. Suresh, J. Guttag, "A Framework for Understanding Sources of Harm throughout the Machine Learning Life Cycle", EAAMO '21 (ACM, doi 10.1145/3465416.3483305), arXiv:1901.10002v5 (1 Dec 2021). pdftotext; read the whole body: abstract, §1 (incl. heart-attack vs hiring example, allocative vs representational harms citing Barocas et al. 2017), §2 ML overview and Fig. 1 caption, §3 intro and §§3.1–3.8 (seven sources with examples), §4.1 formalisation (Fig. 2) and §4.2 mitigations, §5 conclusion. References only spot-checked. |
| `buolamwini-gender-shades-2018-scoped-019` | J. Buolamwini, T. Gebru, "Gender Shades: Intersectional Accuracy Disparities in Commercial Gender Classification", PMLR 81 (FAT* 2018), proceedings PDF (first page: PMLR 81:1–15). pdftotext (plain and layout); read the whole paper: abstract, §1, §2, §3 (3.1–3.5, Tables 1–3, Fig. 3 values and caption), §4 (4.1–4.7, Tables 4–5, Fig. 4 caption), §5. Supplementary materials not read. |
| `shankar-geodiversity-2017-scoped-019` | S. Shankar, Y. Halpern, E. Breck, J. Atwood, J. Wilson, D. Sculley, "No Classification without Representation: Assessing Geodiversity Issues in Open Data Sets for the Developing World", arXiv:1711.08536v1 (22 Nov 2017); page footer names NIPS 2017, Long Beach. Read in full (5 pp.): abstract, §§1–5, Figs. 1–5 captions. |
| `torralba-efros-dataset-bias-2011-scoped-019` | A. Torralba, A. A. Efros, "Unbiased Look at Dataset Bias", CVPR 2011, pp. 1521–1528; PDF from the first author's MIT page. Read in full: abstract, §1 (Name That Dataset), §2 and 2.1, §3 (3.1 cross-dataset generalization, Table 1; 3.2 negative set bias, Table 2), §4 (sample value, Table 3, Fig. 6 caption), §5, §6. |

Not read: Barocas et al. 2017 (cited through Suresh & Guttag only), Popejoy & Fullerton (only cited inside Gender Shades), the ACM typeset EAAMO version, Gender Shades supplementary tables.

## Key claims

1. Suresh and Guttag argue that "data is biased" is too coarse because it treats data as a static artifact separate from the process that produced it; they break harm into seven sources across data collection, development and deployment. [suresh §1, §3]
2. The seven sources are historical, representation, measurement, aggregation, learning, evaluation and deployment bias; the authors say the categories are not mutually exclusive. [suresh §3]
3. Historical bias arises even if data are perfectly measured and sampled, when the world as it is or was leads a model to harmful outcomes; their example is word embeddings reflecting stereotypes of their decade. [suresh §3.1, §3.1.1]
4. Representation bias occurs when the development sample underrepresents part of the population, so the model generalises poorly for part of the use population; it can come from a target population that does not match the use population, from small groups inside the target population, or from uneven sampling. [suresh §3.2]
5. Their minority-group example: if pregnant people are 5% of a target population of adults aged 18–40, a model may be less robust for them even with perfect sampling, because there is less data to learn from. [suresh §3.2 (2)]
6. Measurement bias arises when features or labels are proxies for an unobservable construct, and the proxy oversimplifies, is measured differently, or is measured with different accuracy across groups; "diagnosed with condition X" standing in for "has condition X" is their medical example. [suresh §3.3]
7. Aggregation bias arises when one model is used for groups whose input–label mapping differs; evaluation bias arises when benchmark data do not represent the use population, and aggregate metrics can hide subgroup underperformance. [suresh §3.4, §3.6]
8. Opening scenario: more data on women fixed a heart-attack model whose errors came from too few examples, but did not fix a hiring model whose labels were human ratings that allowed discrimination by gender. [suresh §1]
9. In their formalisation, collecting more data (changing the sampling function s) is likely ineffective against measurement or historical bias, because the new data pass through the same transformations; fixing representation bias by changing s implicitly assumes the feature and label proxies are acceptable. [suresh §4.2]
10. The authors deliberately give no checklist of mitigations, to avoid implying a comprehensive or general set of solutions; they recommend choosing groups and metrics with domain specialists and affected people. [suresh §4.2]
11. Torralba and Efros trained a 12-way linear SVM to guess which of 12 recognition datasets an image came from (1000 training images per dataset); the best descriptor reached 39% against 8% chance, with no sign of saturation as training data grew. [torralba §1, Fig. 2]
12. On car crops from five datasets the dataset-guessing classifier still reached 61% against 20% chance. [torralba §1]
13. In cross-dataset tests, average "car" classification performance fell from 53.4% (train and test on the same dataset) to 27.5% (test on others); the authors name selection bias, capture bias, category or label bias and negative set bias as likely causes. [torralba §3.1, Table 1]
14. They define a sample's "market value" across datasets; one LabelMe car sample was worth 0.26 PASCAL samples on the PASCAL benchmark, and all cross-dataset values were below 1. [torralba §4, Table 3]
15. Their suggested remedies include gathering from multiple sources, crowd-labelling a large unannotated collection, flipping or jittering images against capture bias, and adding negatives from other datasets. [torralba §6]
16. Shankar et al. obtained country-level locations for about 2 million of Open Images' roughly 9 million images: more than 32% were US-based, 60% came from the six most represented countries in North America and Europe, and China and India had 1% and 2%. [shankar §3]
17. For the fall 2011 ImageNet release (14 million images; lower location coverage), about 45% of located images were US-based, with China at 1% and India at 2.1%. [shankar §3]
18. Classifiers trained on ImageNet and on Open Images gave much lower likelihoods to bridegroom images supplied by raters in Hyderabad than to standard test images; US bridegroom images clustered at high confidence while images from Ethiopia and Pakistan spread out. [shankar §4, Figs. 3–5]
19. Shankar et al. note that even their geographically diverse test images were found with tools that partly rely on image classifiers, and present the work as a case study rather than a criticism. [shankar §1, §4]
20. Buolamwini and Gebru labelled subjects with the Fitzpatrick skin-type scale (I–III lighter, IV–VI darker): IJB-A was 79.6% and Adience 86.2% lighter-skinned. [gendershades abstract, §3.5, Table 3]
21. Their Pilot Parliaments Benchmark (PPB) has 1270 parliamentarians from Rwanda, Senegal, South Africa, Iceland, Finland and Sweden: 53.6% lighter, 46.4% darker; darker female 21.3%, darker male 25.0%, lighter female 23.3%, lighter male 30.3%. [gendershades §3.3, Table 2]
22. They audited three commercial gender classifiers (Microsoft, IBM, Face++) as available in April–May 2017; overall accuracy (all-subject TPR) was 93.7%, 90.0% and 87.9%. [gendershades §4.2, Table 4]
23. Error rates on darker-skinned females were 20.8% (Microsoft), 34.5% (Face++) and 34.7% (IBM); on lighter-skinned males 0.0%, 0.8% and 0.3%; the largest best-vs-worst gap was 34.4 points. [gendershades §4.1, Table 4]
24. Female–male error differences ranged 8.1–20.6 points and darker–lighter differences 11.8–19.2 points; the intersectional breakdown showed the worst group for all three, which single-axis breakdowns do not show. [gendershades §4.1, §4.5]
25. Darker females were 21.3% of PPB but 61.0% to 72.4% of each classifier's errors. [gendershades §4.4]
26. A South African subset with consistent image quality showed the same pattern, so the authors conclude image quality does not fully explain the gaps; they add that darker skin alone may not be responsible, since it may correlate with facial geometry or gender display norms underrepresented in training data. [gendershades §4.4, §4.7]
27. The authors note that binary sex labels are a reductionist view of gender and that the companies did not document whether they classify gender identity or biological sex. [gendershades §3.4]
28. Suresh and Guttag use Gender Shades as their example of evaluation bias, stating that darker-skinned women were 7.4% of Adience and 4.4% of IJB-A. [suresh §3.6.1]

## Equations

$$X_N\xrightarrow{\;s\;}X_n,\qquad X\xrightarrow{\;r\;}X',\qquad Y\xrightarrow{\;t\;}Y'$$
Suresh–Guttag notation: $s$ samples a development set of size $n$ from a target population of size $N$; $r$ and $t$ map the constructs $X$ (features) and $Y$ (label) to measured proxies $X'$, $Y'$. The model learns $f_{\text{actual}}:X'\to Y'$ instead of $f_{\text{ideal}}:X\to Y$.

$$\mathrm{acc}=\sum_{c}\pi_c\,\mathrm{acc}_c$$
Overall accuracy is the population-share-weighted average of cell accuracies; $\pi_c$ is cell $c$'s share. A small cell barely moves the total. (Standard identity; our presentation.)

$$w_i=\frac{\pi_{c(i)}}{q_{c(i)}}$$
Reweighting: row $i$ in cell $c(i)$ gets weight population share over sample share $q$. (Our notation; the published `sampling-bias` article covers inverse-probability weighting.)

## Worked example (example.py, seed 2019, fixed before the first run and not tuned)

Synthetic world: four cells (group g × subtype s) with population shares 0.45, 0.25, 0.20, 0.10. Outcome depends on two features; in cell g1,s1 the second feature works the other way. The development sample over-draws group 0: cell shares 0.620, 0.301, 0.070, 0.008 (3100, 1507, 352, 41 people of 5000). In group 1 only 60% of true positives are recorded as positive: true positive rate 0.415, recorded 0.247; group 0 0.463 both. Logistic regression with group, subtype, their product and a product feature for the second input (so the model could learn cell g1,s1 if it had enough correct data); L2 penalty 0.02. Test set: 200,000 people drawn with population shares and true labels.

Accuracy (all, g=0, g=1, s=0, s=1, g0s0, g0s1, g1s0, g1s1):
- A baseline (proxy labels): 0.774 0.796 0.725 0.789 0.748 0.796 0.795 0.773 0.629
- B reweighted to population: 0.772 0.795 0.720 0.778 0.761 0.794 0.795 0.741 0.677
- C +5000 group-1 rows, proxy: 0.761 0.791 0.691 0.763 0.758 0.792 0.791 0.699 0.676
- D original rows, true labels: 0.779 0.796 0.740 0.795 0.750 0.796 0.796 0.792 0.637
- E +5000 rows, true labels: 0.794 0.795 0.793 0.793 0.796 0.794 0.795 0.790 0.799

False negative rate (same columns):
- A 0.313 0.252 0.454 0.290 0.354 0.245 0.264 0.391 0.580
- B 0.347 0.266 0.536 0.340 0.359 0.266 0.266 0.507 0.592
- C 0.403 0.297 0.649 0.396 0.414 0.293 0.305 0.629 0.688
- D 0.265 0.240 0.324 0.238 0.316 0.230 0.257 0.254 0.463
- E 0.243 0.239 0.253 0.242 0.246 0.235 0.247 0.257 0.243

Baseline gaps: by group 0.071, by subtype 0.041, worst vs best cell 0.167. A benchmark built like the training data (proxy labels) scores the baseline 0.796 overall and 0.615 on g1,s1, with only 52 such people.

Design change after seeing results (disclosed in the article): model D (true labels on the original rows) was added after the first run to separate the label fix from the data fix, and a people count was added to the first table. Neither changed any other printed number; the seed and world were unchanged.

Readings: reweighting and more data each help the rare cell's accuracy but raise group 1's false negative rate, because they give more weight to the proxy labels. Correct labels alone fix g1,s0 but not g1,s1. Only correct labels plus enough data close the gaps. This mirrors Suresh–Guttag's claim 9, but is a toy.

## Exercises (with answers)

1. (Understanding) A hiring model trained on past human ratings rates women lower. A colleague proposes collecting twice as many résumés from women, rated the same way. Will this help? — Answer: Probably not. If the ratings (the label proxy) encode the bias, more data from the same process reproduces it; Suresh and Guttag's hiring example and §4.2 make exactly this point. In the toy, model C (more data, proxy labels) raised group 1's false negative rate from 0.454 to 0.649. Changing the label (how quality is measured) is needed.
2. (Hand calculation) Using population shares 0.45, 0.25, 0.20, 0.10 and baseline cell accuracies 0.796, 0.795, 0.773, 0.629, compute overall accuracy. What would overall accuracy be if g1,s1 were perfect? — Answer: 0.3582 + 0.19875 + 0.1546 + 0.0629 = 0.7745, matching the printed 0.774. With 1.000 in g1,s1, the last term becomes 0.100 and the total 0.8116: a cell that is 10% of people can move the total by at most 0.037 here.
3. (Hand calculation) The development sample holds 41 of 5000 people in g1,s1, against a population share of 0.10. What weight does each get under reweighting? — Answer: q = 41/5000 = 0.0082, so w = 0.10/0.0082 ≈ 12.2. Forty-one people then stand in for a tenth of the population, so their noise and their proxy labels are amplified.
4. (Boundary) An auditor reports that a model's accuracy differs by only 0.071 between groups and 0.041 between subtypes and concludes no subgroup is badly served. Is that justified? — Answer: No. In the toy baseline the worst cell (g1,s1, 0.629) trails the best by 0.167. Gender Shades found the same pattern: darker-skinned women had 20.8–34.7% error while single-axis gaps were smaller. Check intersections, with enough data per cell (see `slice-evaluation`).
5. (Evidence judgment) Torralba and Efros found a classifier can tell datasets apart at 39% versus 8% chance. Does that prove the datasets misrepresent the world? — Answer: It shows each dataset has an identifiable signature, i.e. they differ from each other; it cannot by itself say which, if any, matches the world, because the "real visual world" is not available as an unbiased dataset (their §3). The cross-dataset drop from 53.4% to 27.5% is the stronger evidence that results do not transfer.
6. (Transfer/method choice) A skin-lesion team finds its validation set is 90% lighter-skinned patients. Rank: (a) reweight, (b) collect labelled images from darker-skinned patients, (c) check how labels were produced. — Answer: Start with (c): if labels for some patients come from a less reliable process, more data or weights will not fix it (measurement bias). Then (b), with evaluation sets large enough per group; (a) helps only when the underrepresented group's labels are trustworthy and the cell is not tiny, and it amplifies noise (exercise 3).

## Chinese terminology

| English | 中文 |
|---|---|
| dataset bias | 数据集偏差 |
| historical bias | 历史偏差 |
| representation bias | 代表性偏差 |
| measurement bias | 测量偏差 |
| aggregation bias | 聚合偏差 |
| learning bias | 学习偏差 |
| evaluation bias | 评估偏差 |
| deployment bias | 部署偏差 |
| sampling bias | 抽样偏差 |
| target population / use population | 目标总体 / 使用总体 |
| development sample | 开发样本 |
| proxy (label) | 代理变量（代理标签） |
| construct | 构念 |
| intersectional | 交叉的（交叉性分析） |
| false negative rate | 假阴性率 |
| reweighting | 重加权 |
| benchmark | 基准 |
| capture bias / selection bias / negative set bias | 拍摄偏差 / 选择偏差 / 负样本集偏差 |
| skin type (Fitzpatrick) | 皮肤类型（Fitzpatrick 分型） |
| allocative / representational harm | 分配性伤害 / 表征伤害 |

## Pitfalls for the writer

- Gender Shades error rates are per subgroup TPR complements on PPB, for products as they were in April–May 2017; do not describe current products. "Up to 34.7%" is IBM; Face++ was 34.5%.
- Fig. 3 of Gender Shades has a caption saying 4.4% of Adience subjects are darker-skinned females, but the bar values and §3.5 text give 4.4% for IJB-A and 7.4% for Adience; Suresh & Guttag also give 7.4% Adience / 4.4% IJB-A. Use the bar/text values and mention the caption slip only if needed.
- Shankar's ImageNet geography is for the fall 2011 release (14M images), not the 1.2M ILSVRC set; Suresh & Guttag's summary attaches the 45% figure to the 1.2M-image description. Say "ImageNet (fall 2011 release)".
- Shankar et al.'s locations are proxies from metadata, with partial coverage.
- Suresh & Guttag's COMPAS example is their characterisation; if mentioned, attribute it and keep it brief. Contested territory belongs to `algorithmic-discrimination`.
- The toy's numbers are one seed of a constructed world; do not generalise "reweighting hurts". The direction of the effect follows from the planted proxy labels.

## Checker corrections (independent check, 2026-12-04)

- Claim 22: Table 4 of Gender Shades lists the classifiers in the order Microsoft, Face++, IBM, so overall accuracy was 93.7% (Microsoft), 90.0% (Face++) and 87.9% (IBM). Error on lighter-skinned males was 0.0% (Microsoft), 0.8% (Face++) and 0.3% (IBM). The draft had paired these numbers with the order Microsoft, IBM, Face++; the article now names the vendors in the table's order.
- Shankar et al. was presented at the NIPS 2017 Workshop on Machine Learning for the Developing World (arXiv comment). The ImageNet classifier it tested was trained on the 2012 release (about 1.2 million images), while its location counts are for the fall 2011 release (14 million images); the Ethiopia/Pakistan spread in Fig. 5 is for the Open Images classifier.
