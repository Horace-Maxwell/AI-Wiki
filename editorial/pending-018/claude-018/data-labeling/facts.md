# data-labeling — fact sheet (batch 018)

## Scope

**This article answers:** how a labeled dataset is made. It covers the label schema (the set of allowed labels) and the written annotation guidelines; who labels (crowdworkers on a marketplace, contracted labelers, domain experts) and the trade-off between them; quality control: qualification and gold questions, redundancy (several labels per item) and aggregation by majority vote or by a model of each labeler's error rates (Dawid–Skene); cost and throughput; labeler pay and working conditions as an issue that datasets should document; and label errors that survive into benchmark test sets and can change which model looks best. A synthetic crowd of 30 workers shows majority vote versus Dawid–Skene as redundancy grows, cost per correct label, gold-question filtering, and how a test set with systematic label errors can rank two models the wrong way round.

**Neighbouring topics (catalogue IDs):**
- Published, link: `active-learning` (choosing *which* items to label; Sheng et al. contrast their setting with it), `semi-supervised-learning` and `pseudo-labeling` (using unlabeled data instead of more labels), `rlhf` (preference labels from contracted labelers), `model-evaluation`, `train-test-splits`, `ai-benchmarks-history`, `imagenet-history` (ImageNet used paid Mechanical Turk workers), `synthetic-data-generation`, `multi-label-learning` (several correct labels per item, unlike repeated noisy labels), `label-smoothing`.
- Batch-018 siblings or later, inline code only: `inter-annotator-agreement` (how to measure agreement; this article only uses agreement as a quality signal and defers coefficients to it), `dataset-documentation` (datasheets), `human-evaluation`, `benchmark-design`, `confusion-matrix`.
- Not in the catalogue as separate published topics: weak supervision, label noise, crowdsourcing; mention in prose without links.

## Kind and level

`engineering`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `snow-cheap-fast-2008-scoped-018` (new) | Rion Snow, Brendan O'Connor, Daniel Jurafsky, Andrew Y. Ng, "Cheap and Fast — But is it Good? Evaluating Non-Expert Annotations for Natural Language Tasks", EMNLP 2008, pp. 254–263, ACL Anthology D08-1027 PDF, pdftotext. Read in full: abstract, §§1–7 (incl. Tables 1–4, Figs. 1–7 captions and the text around them), references skimmed. |
| `northcutt-label-errors-2021-scoped-018` (new) | Curtis G. Northcutt, Anish Athalye, Jonas Mueller, "Pervasive Label Errors in Test Sets Destabilize Machine Learning Benchmarks", NeurIPS 2021 Datasets and Benchmarks track, arXiv:2103.14749v4 (7 Nov 2021), pdftotext. Read the body pp. 1–10 in full: abstract, §§1–7, Tables 1–3, Figs. 1–5 captions. Not read: appendix (pp. 14–24) and references beyond spot checks. |
| `sheng-repeated-labeling-2008-scoped-018` (new) | Victor S. Sheng, Foster Provost, Panagiotis G. Ipeirotis, "Get Another Label? Improving Data Quality and Data Mining Using Multiple, Noisy Labelers", KDD 2008, pp. 614–622; author-hosted PDF (ipeirotis.com), pdftotext. Read: abstract, §§1–3 (incl. Eq. 1, §3.2.2 three labelers of differing quality, §3.3 multiplied examples), §4.1–4.2 (setup, round-robin strategies, Eqs. 2–3, Figs. 5–8 captions), §4.3 (what not to do, label uncertainty Eq. 4, MU, LMU Eqs. 5–6, Table 2 caption, Fig. 11 text), §5 conclusions and limitations. Table values in Table 2 not read (extraction garbled). |
| `artstein-poesio-agreement-2008-scoped-018` (new; shared with `inter-annotator-agreement`) | Ron Artstein, Massimo Poesio, "Inter-Coder Agreement for Computational Linguistics", Computational Linguistics 34(4):555–596, 2008, ACL Anthology J08-4004 PDF (42 pp.), pdftotext. For this topic used: §2.1 (reliability vs validity), §4.1.1 (Krippendorff's requirements for reproducibility data), §4.1.4 (agreement vs machine learning), §5.1 (experts vs naive coders). Full reading list in the sibling fact sheet. |
| `ouyang-instructgpt-2022-v1` (reuse, unchanged row) | arXiv:2203.02155v1 (4 Mar 2022), pdftotext. Read for this topic: §3.4 Human data collection (p. 7–8), §5.2 "Who are we aligning to?" opening caveats (p. 18), Appendix B.1 labeler selection, B.2 labeling instructions, B.4 labeler satisfaction survey (pp. 36–38). |
| `gebru-datasheets-2021-scoped-017` (reuse, unchanged row) | arXiv:1803.09010v8. Read for this topic: p. 7 (the collection-process questions, including who was involved and how they were compensated, and ethical review). The row's own note says p. 7 was mostly not read in the earlier topic; this topic's reading is recorded in sourceChecks. |

**Not read (do not cite directly):** Dawid & Skene 1979, *Applied Statistics* 28(1):20–28 (JSTOR, no open copy found; an academia.edu copy requires login). It is cited only *through* Snow et al. §5 and Sheng et al. §3.1, which describe it. Not read: Feinstein & Cicchetti 1990, Cohen 1960 (see sibling), the confident-learning paper (Northcutt et al. JAIR), the labelerrors.com site, any platform terms or wage studies.

Obsidian notes consulted: none.

## Key claims

1. Large annotation projects (TreeBank, PropBank, FrameNet and others) are expensive in annotator-hours and money; Snow et al. tested whether paid non-experts on Amazon Mechanical Turk (AMT) could replace experts for five language tasks. [snow §1]
2. AMT is an online labor market where workers are paid small amounts for small tasks (HITs); requesters set how many unique annotations per HIT they pay for, can require qualifications such as accuracy on a small test set, and may approve work, pay bonuses, or deny payment. [snow §3.1, §5]
3. Snow et al.'s design principles: keep task descriptions short and give demonstrative examples for each class; they collected 10 independent annotations per item. [snow §3.2]
4. Across five tasks they collected 21,690 labels for US$25.82 in 143.9 hours of elapsed time (Table 3; time is from submission to last answer, not working time). Example: 300 word-similarity labels were finished by 10 workers in under 11 minutes. [snow §4.2, §4.6 Table 3]
5. On affect rating, pooling all seven tasks, about 4 non-expert labels per item were needed to match the agreement of one expert; at 3,500 non-expert labels per dollar this is at least 875 expert-equivalent labels per dollar. [snow §4.1, Table 2]
6. On textual entailment (RTE), majority vote over 10 workers reached 89.7% accuracy; reported expert agreement on subsets of that corpus was 91% and 96%. [snow §4.3]
7. On word-sense disambiguation the non-expert vote disagreed with the gold standard on a single item, voting 9-to-1 against it; that gold label was in fact wrong, and after correcting it non-expert accuracy was 100% on 177 items. [snow §4.5]
8. Worker reliability varies and a relatively small number of workers do a large share of the work; Snow et al. list three remedies: more workers per item, payment incentives (bonuses, denying payment), and modelling each worker's reliability and bias. [snow §5]
9. Dawid and Skene (1979) were the first to consider multiple annotators per item with unknown true labels and introduced an EM algorithm that jointly estimates annotator biases and the latent true classes (as described by Snow et al.); Sheng et al. describe it as an EM framework for estimating labeler quality when all labelers label all examples. [snow §5; sheng §3.1]
10. Following Dawid and Skene, Snow et al. model each worker's response as conditionally independent given the true label; the posterior log-odds is a weighted vote in which each label counts by its log-likelihood ratio: workers above 50% accuracy get positive weight, pure noise zero, anti-correlated workers negative. They estimated worker confusion matrices from gold-standard items (Laplace smoothing, 1 pseudocount). [snow §5.1]
11. This gold-calibrated weighting improved accuracy over naive majority voting by +4.0% on RTE and +3.4% on temporal ordering, averaged over 2 to 10 annotators. [snow §5.1.1, Fig. 7]
12. A classifier trained on one set of non-expert labels beat one trained on a single expert's labels for five of seven affect tasks; the authors suggest a hypothesis that mixing several labelers reduces individual bias. [snow §6.2, Table 4]
13. With 2N+1 labelers of equal quality p and majority vote, the integrated quality is Eq. 1; it exceeds p only when p > 0.5, and the marginal gain shrinks as labelers are added. [sheng §3.2.1, Fig. 2]
14. At p = 0.7, going from one to three labelers raises integrated quality by about 0.1; at p = 0.9 there is little benefit from going from 3 to 11 labelers. [sheng §3.2.1, Fig. 3]
15. With three labelers of quality p − d, p, p + d, majority vote beats the single best labeler only when d is small enough; otherwise using the best labeler alone is better. [sheng §3.2.2, Fig. 4]
16. Sheng et al. separate the cost of obtaining an unlabeled example C_U from the cost of one label C_L; when labels are noisy and cheap relative to examples, repeated labeling can beat labeling more new examples, but at high label quality or on steep parts of the learning curve single labeling can win. [sheng §3.1, §4.2, Fig. 5]
17. Majority voting loses the uncertainty in the label multiset; keeping it as weighted soft labels ("multiplied examples") helped when labeler quality was low (p = 0.6) but not at p = 0.8. [sheng §3.3, §4.2.2]
18. Choosing which items to relabel using the uncertainty of their current labels, combined with model uncertainty (LMU), beat round-robin relabeling in their experiments. [sheng §4.3]
19. Sheng et al.'s assumptions: labeler quality is the same for every item, errors are independent, and noise was injected synthetically into benchmark data; they list correlated errors, items of varying difficulty and pay-dependent quality as open issues. [sheng §3.1, §5]
20. Krippendorff's requirements for data used to measure reproducibility, as summarised by Artstein and Poesio: an exhaustive, clear coding scheme with step-by-step instructions fixed in advance; clearly specified criteria for choosing coders; coders working independently. Adding rules while coding, relying on long-term expert collaborators, and discussing judgments or voting break these requirements. [artstein §4.1.1]
21. Artstein and Poesio argue that in computational linguistics expert annotation is often the only practical route to useful corpora, but high reliability reached through professionals or intensive training is not replicable across sites. [artstein §5.1]
22. Agreement shows reliability, not validity: two observers can share a prejudice and both be wrong. Reidsma and Carletta's simulations (reported by Artstein and Poesio) show agreement coefficients are poor predictors of machine-learning success. [artstein §2.1, §4.1.4]
23. For InstructGPT, OpenAI hired about 40 contractors through Upwork and Scale AI, chose them with a screening test (soft cutoffs of 75% agreement with researchers on sensitivity flags and rankings, and a 6/7 demonstration score), ran onboarding, wrote detailed instructions, and answered questions in a shared chat room. [ouyang §3.4, App. B.1]
24. The InstructGPT instructions changed during the project and were amended when confusing or inconsistent; the authors note their labelers' preferences were shaped by the instructions and by the context of a paid job. [ouyang App. B.2, §5.2]
25. In a satisfaction survey with 19 respondents, InstructGPT labelers reported enjoying the task and thinking they were paid fairly; some found it repetitive. This is self-report from one project. [ouyang App. B.4]
26. Datasheets for Datasets asks creators to document who was involved in data collection (students, crowdworkers, contractors), how they were compensated, and whether an ethical review took place. [gebru p. 7, §3.3]
27. Northcutt et al. estimate an average of at least 3.3% label errors across the test sets of 10 common benchmarks, ranging from 0.15% (MNIST) to 10.12% (QuickDraw); about 2,916 errors (6%) in the ImageNet validation set. [northcutt Abstract, §1, Table 1]
28. Their method: an algorithm (confident learning) flags likely errors, cutting human checking by often as much as 90%; each flagged item goes to five MTurk workers, and it counts as an error if fewer than three agree with the given label. On average 51% of flagged items were confirmed. [northcutt §3, §4]
29. Removing the errors left model rankings on ImageNet largely unchanged, but on the corrected subset rankings flipped (ResNet-18 rose from 34/34 to 1/34, NASNet fell from 1/34 to 29/34); ResNet-18 overtakes ResNet-50 on corrected labels if the share of mislabeled test items rises by about 6 points (from 2.9% to about 9%). The authors interpret this as larger models fitting the systematic label errors. [northcutt §5.1–5.2, Fig. 3–4]
30. In an expert review of ImageNet, experts agreed on 77% of images in the first phase and spent about 13 times longer per image than MTurk workers; CL-flagged images were 2.6 times as likely to be mislabeled, and the authors extrapolate that the validation set may hold closer to 20% errors. [northcutt §6, Table 3]
31. Northcutt et al. recommend correcting test labels and spending annotation budget on high-quality test labels even if training labels stay noisier. [northcutt §5.2, §7]

## Equations

1. Majority-vote quality (Sheng et al. Eq. 1), for 2N+1 independent labelers each right with probability p:
$$q=\sum_{i=0}^{N}\binom{2N+1}{i}\,p^{\,2N+1-i}\,(1-p)^{i}$$
$i$ counts wrong labels; the vote is right when wrong labels are a minority.

2. Weighted vote under the Dawid–Skene model (as written by Snow et al. §5.1), true label $x_i\in\{Y,N\}$, worker labels $y_{iw}$:
$$\log\frac{P(x_i=Y\mid y_{i1},\dots,y_{iW})}{P(x_i=N\mid y_{i1},\dots,y_{iW})}=\log\frac{P(x_i=Y)}{P(x_i=N)}+\sum_{w}\log\frac{P(y_{iw}\mid x_i=Y)}{P(y_{iw}\mid x_i=N)}$$
Each worker's label adds its log-likelihood ratio. Dawid–Skene EM alternates between this posterior (E-step) and re-estimating each worker's confusion matrix from the posteriors (M-step); the M-step description is our own summary of the EM idea named in the sources, since the 1979 paper was not read.

3. Cost per correct label (our notation): with k labels per item at price c per label, plus a fixed gold overhead G spread over n items,
$$\text{cost per correct label}=\frac{k\,c+G/n}{\text{accuracy}}$$

## Worked example (example.py; synthetic, seed 2018, < 1 s)

All workers, prices and models are invented. Price: $0.02 per label (assumption). 2,000 binary items, 30% positive.

- Sheng Eq. 1 check: p=0.7 → q = 0.700, 0.784, 0.837, 0.922 for 1, 3, 5, 11 labels (so 1→3 is +0.084, "about 0.1"); p=0.9 → 0.900, 0.972, 0.991, 1.000; p=0.6 → 0.600, 0.648, 0.683, 0.753.
- Pool: 10 careful (sensitivity = specificity = 0.92), 10 sloppy (0.72), 6 spammers (0.50, random), 4 yes-sayers (sensitivity 0.95, specificity 0.35). Labels per item drawn from random distinct workers.
- Majority vote / Dawid–Skene accuracy: k=1 0.716 / 0.699; k=3 0.823 / 0.903; k=5 0.845 / 0.936; k=7 0.888 / 0.966; k=9 0.923 / 0.984.
- Cost per item and per correct label (MV, DS): k=1 $0.02, $0.0280, $0.0286; k=3 $0.06, $0.0729, $0.0664; k=5 $0.10, $0.1183, $0.1068; k=9 $0.18, $0.1949, $0.1830.
- DS estimates at k=5 (true in brackets): careful 0.91/0.92 [0.92/0.92]; sloppy 0.68/0.70 [0.72]; spammer 0.53/0.49 [0.50]; yes-sayer 0.91/0.33 [0.95/0.35]. Without any gold data, EM recovers who is careful, who is random and who says yes too often.
- Gold filter: 20 gold items per worker, keep ≥ 75% right → 12 of 30 kept (10 careful, 2 sloppy, 0 spammers, 0 yes-sayers). Gold overhead 600 labels = $12, $0.006 per item. Majority vote with kept workers: k=3 0.960 ($0.0660 per item, $0.0688 per correct label); k=5 0.985 ($0.1060, $0.1077).
- Test-set label errors: 10,000 items, 608 (6%) flipped systematically. "Big" model has learned the error pattern; "small" model has not. Big: 0.943 on given labels, 0.905 on corrected labels, 0.192 on the mislabeled items. Small: 0.878 given, 0.930 corrected, 0.926 on mislabeled. The noisy test set ranks big first; corrected labels rank small first. This mirrors the *direction* of Northcutt et al.'s finding, not its size; the models are coin-flip simulators, not trained networks.

Reading: at one label per item DS cannot beat MV (one label carries no information about who is reliable); with 3+ labels DS gives a cheaper correct label than MV in this pool; filtering with gold questions beats both at the same number of labels per item because it removes bad workers entirely — at the price of the gold labels and of having gold items at all.

## Exercises (with answers)

1. (Understanding) Why can adding more labelers make a majority vote worse? — Answer: if each labeler is right with probability below 0.5 (or errors are correlated and systematic), the majority of wrong labels grows with more labelers; Sheng et al. show q > p only when p > 0.5. Example: p = 0.4 with 3 labelers gives q = 0.4³ + 3·0.4²·0.6 = 0.352.
2. (Hand calculation) Three independent labelers each have p = 0.8. What is the majority-vote accuracy? Compare with five. — Answer: q₃ = 0.8³ + 3·0.8²·0.2 = 0.512 + 0.384 = 0.896. q₅ = 0.8⁵ + 5·0.8⁴·0.2 + 10·0.8³·0.2² = 0.32768 + 0.4096 + 0.2048 = 0.94208.
3. (Boundary) Labelers of quality 0.55, 0.75 and 0.95. Is majority vote better than the best labeler? — Answer: using p=0.75, d=0.2 in Sheng's formula −2p³ + 2pd² + 3p² − d² = −0.84375 + 0.06 + 1.6875 − 0.04 = 0.86375 < 0.95. Use the best labeler alone. Counterexample to "more labels always help".
4. (Evidence judgment) A team reports "our labels are 96% accurate against an expert gold set". What else should you ask? — Answer: how the gold set was made and whether it has errors itself (Snow et al. found a gold error with a 9-to-1 vote); whether accuracy is per class (a rare class can be poor while overall accuracy is high); whether the test split was checked as carefully as training (Northcutt et al.); who labeled and how they were paid and instructed (datasheet questions).
5. (Transfer / method choice) You have budget for 30,000 labels on 10,000 items, no gold data, and workers of unknown quality. Plan. — Answer: collect 3 labels per item from overlapping workers so each worker sees many items; aggregate with Dawid–Skene rather than plain majority (in the toy 0.903 vs 0.823 at 3 labels); spend a small part on a gold or expert-checked sample to validate the aggregate; route items with split votes to more labels (Sheng's selective relabeling); keep the test split's labels to a higher standard.

## Chinese terminology

| English | Chinese |
|---|---|
| data labeling / annotation | 数据标注 |
| labeler / annotator | 标注者 |
| label schema | 标签体系 |
| annotation guidelines | 标注指南 |
| crowdworker / crowdsourcing | 众包工作者 / 众包 |
| domain expert | 领域专家 |
| gold question / gold standard | 金标准题 / 金标准 |
| redundancy (repeated labeling) | 冗余标注（重复标注） |
| majority vote | 多数投票 |
| aggregation | 聚合 |
| Dawid–Skene model | Dawid–Skene 模型 |
| EM algorithm | EM 算法（期望最大化） |
| confusion matrix | 混淆矩阵 |
| sensitivity / specificity | 敏感度 / 特异度 |
| qualification test | 资格测试 |
| throughput | 吞吐量 |
| label error / label noise | 标签错误 / 标签噪声 |
| test set | 测试集 |
| soft label | 软标签 |
| confident learning | 置信学习 |
| inter-annotator agreement | 标注者间一致性 |

## Pitfalls for the writer

- Do not cite Dawid & Skene 1979 directly as read; always "as described by Snow et al. / Sheng et al.". The EM M-step wording is ours.
- Snow et al.'s "time" is elapsed wall-clock time from posting to last answer; do not compute an hourly wage from Table 3, and do not claim anything about typical crowd pay. Say only what the sources state: costs in cents per label; requesters can deny payment; datasheets ask for compensation; one project's labelers self-reported fair pay (19 respondents).
- "4 non-expert labels ≈ 1 expert" is for the affect task pooled over seven sub-tasks, measured as agreement (Pearson correlation), not a universal ratio.
- Northcutt's 3.3% is a lower-bound average; 20% for ImageNet is an extrapolation from an expert sample. Rankings were largely unchanged on the full corrected set; flips happen on the correctable subset and at higher noise prevalence.
- The toy's DS gains depend on the invented pool (yes-sayers and spammers); real crowds have correlated errors and item difficulty, which the toy and Sheng et al. both ignore.
- Artstein & Poesio talk about computational linguistics and content analysis; do not generalise their expert-vs-naive view to all fields without saying so.
