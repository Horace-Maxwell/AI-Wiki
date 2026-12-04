# data-poisoning — fact sheet (batch 020)

## Scope

**This article answers:** what data poisoning is (an attacker corrupts training data so that the learned model is worse or behaves as the attacker wants), the main threat-model axes (availability or indiscriminate versus targeted; label flipping versus injected points versus clean-label poisons; attacker knowledge), the classic optimisation view (Biggio, Nelson and Laskov on SVMs; the bilevel formulation in Goldblum et al.), clean-label targeted poisoning (Shafahi et al.), how poisons actually get into web-scale datasets (Carlini et al.: split-view and frontrunning poisoning), and defences: sanitisation with robust statistics, robust training ideas, and provenance and integrity checks. Conceptual level only, toy synthetic example, emphasis on threat models, evaluation and defence.

**Neighbouring topics (catalogue IDs):**
- Published, link: `federated-learning` (poisoning by clients in FL; mention only), `secure-aggregation` (masked updates cannot be screened), `data-labeling` (label noise and quality control), `dataset-documentation` (datasheets, provenance records), `cybersecurity-ai` (Arp et al. pitfalls; evasion versus poisoning in security ML), `benchmark-contamination`, `data-leakage`, `differential-privacy` (bounded influence of one record), `membership-inference`, `ml-testing`, `robust-regression` (robust estimators), `logistic-regression`, `svm`, `transfer-learning`, `data-versioning`, `data-deduplication`, `local-outlier-factor`.
- Unpublished batch-020 siblings, inline code only: `backdoor-attacks` (trigger-based poisoning, owned by the sibling article; here only a pointer), `adversarial-examples` (test-time evasion), `adversarial-training`, `prompt-injection`, `ai-red-teaming`, `model-extraction`, `provenance-watermarking`.

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `biggio-poisoning-svm-2012-scoped-020` (new) | B. Biggio, B. Nelson, P. Laskov, "Poisoning Attacks against Support Vector Machines", ICML 2012 (footer: Proceedings of the 29th ICML, Edinburgh). arXiv:1206.6389 v3 (25 Mar 2013), PDF downloaded with curl and read in full as pdftotext output: abstract, §1, §2 (2.1 derivation, Eq. 1–10, 2.2 kernelization, 2.3 Algorithm 1), §3 (3.1 artificial data, Fig. 1; 3.2 MNIST, Figs. 2–3), §4 conclusions. References skimmed. |
| `shafahi-poison-frogs-2018-scoped-020` (new) | A. Shafahi, W. R. Huang, M. Najibi, O. Suciu, C. Studer, T. Dumitras, T. Goldstein, "Poison Frogs! Targeted Clean-Label Poisoning Attacks on Neural Networks", NeurIPS 2018 (footer: 32nd NIPS, Montréal). arXiv:1804.00792 v2 (10 Nov 2018), pdftotext, read §1 (incl. related work and contributions), §2 (Eq. 1, Algorithm 1), §3 (3.1 one-shot kill, Figs. 1–2), §4 (single poison, watermarking, 4.2.1 multiple poisons, Figs. 3–5), §5 conclusion. Not read: supplementary material and appendix tables. |
| `carlini-web-scale-poisoning-2023-scoped-020` (new) | N. Carlini, M. Jagielski, C. A. Choquette-Choo, D. Paleka, W. Pearce, H. Anderson, A. Terzis, K. Thomas, F. Tramèr, "Poisoning Web-Scale Training Datasets is Practical", arXiv:2302.10149 v2 (6 May 2024; v1 20 Feb 2023). pdftotext; read the whole body: abstract, §1–§7 (threat model §3, split-view §4 incl. Table 1, Fig. 1, §4.3 downloads, §4.4 in the wild, §4.5 putting it together; frontrunning §5 incl. 5.2–5.6; defences §6.1–6.5; conclusion). Not read: appendices A–C and the reference list beyond spot checks. No venue claimed (none printed in the PDF). |
| `goldblum-dataset-security-2020-scoped-020` (new, shared with `backdoor-attacks`) | M. Goldblum, D. Tsipras, C. Xie, X. Chen, A. Schwarzschild, D. Song, A. Mądry, B. Li, T. Goldstein, "Dataset Security for Machine Learning: Data Poisoning, Backdoor Attacks, and Defenses", arXiv:2012.10544 v4 (31 Mar 2021; v1 18 Dec 2020). pdftotext; read the whole body §1–§5 (training-only attacks §2.1–2.8, backdoor attacks §3.1–3.4, defences §4.1–4.6, conclusion); reference list used only to check entries for Wang et al. 2019 and Tran et al. 2018. No journal venue claimed. |

## Key claims

1. Biggio et al. classify attacks on learners into causative (manipulating training data) and exploratory; poisoning is a causative attack in which crafted attack points are injected into the training data. [biggio §1]
2. Biggio et al. argue poisoning matters in practice because an attacker usually cannot change an existing training database but can supply new data, for example to web repositories and honeypots that collect malware samples. [biggio §1]
3. Their analysis assumes the attacker knows the learning algorithm and even the training data, which they call generally unrealistic; with a surrogate training set it becomes a worst-case analysis. [biggio §1]
4. The attack point is chosen to maximise the hinge loss on a validation set of the SVM retrained with that point added (Eq. 1), using gradient ascent that relies on the smooth dependence of the SVM solution on the data (incremental SVM). The objective is non-convex. [biggio §2.1, §2.3]
5. For the linear kernel the validation-error surface is unbounded, so the procedure stops when the attack point leaves a bounded region; in the 2-D example it ends at the corner of the box. [biggio §2.3, §3.1]
6. On MNIST two-class tasks (7 vs 1, 9 vs 8, 4 vs 0; linear kernel, 100 training and 500 validation points), a single attack point raised classification error in exemplary runs from initial rates of 2–5% to 15–20%. [biggio §3.2]
7. Because the starting point is a random point with a flipped label, the first iteration equals a random label flip; the optimised attack reached clearly higher error than random flips. More attack points gave steadily higher error (Fig. 3, up to 8% of the training data). [biggio §3.2]
8. Biggio et al. name as an important limitation that the attacker is assumed to control the labels of the injected points, which may not hold when trusted sources such as users assign labels. [biggio §4]
9. Goldblum et al. separate training-only attacks (which need no access to test inputs), attacks on both training and testing (backdoors or trojans with a trigger), and defences. [goldblum §1]
10. They distinguish targeted attacks, which change behaviour on particular inputs or individuals, from untargeted attacks meant to affect behaviour on a wide range of inputs. [goldblum §2.1]
11. Data poisoning can in general be written as a bilevel optimisation problem: choose permissible poisons so that the model trained on poisoned plus clean data achieves the attacker's goal (Eq. 2); other methods can be seen as heuristics for it. [goldblum §2.3]
12. Label flipping changes labels but not inputs; Goldblum et al. note that adversarially chosen flips can poison SVMs even when trained robustly (Biggio et al. 2011, not read here). [goldblum §2.4]
13. Shafahi et al. define clean-label attacks: the attacker does not control labelling, and poisons look correctly labelled to an expert; targeted attacks change the prediction on one chosen test instance without noticeably degrading overall performance. [shafahi abstract, §1]
14. They note clean-label poisons could be placed online and left for a data-collection bot to scrape. [shafahi abstract, §1]
15. Their poisons use feature collision: stay close to a base image in input space while moving close to the target in the feature space of the network (Eq. 1). [shafahi §2]
16. In transfer learning with a frozen InceptionV3 feature extractor (dog vs fish), one poison gave a 100% success rate over 1099 experiments; overall test accuracy dropped on average by 0.2% (worst 0.4%) from 99.5%. They compare with 57% reported for an influence-function method on the same task. [shafahi §3.1]
17. They caution that 100% is not generally achievable; here there were more trainable weights (2048) than training examples (1801). [shafahi §3.1]
18. With end-to-end training a single poison failed; using 50 poisons from diverse bases plus a 30%-opacity "watermark" of the target gave about 60% success (bird vs dog), and 70% for 50 low-confidence outlier targets. [shafahi §4]
19. Shafahi et al. end by hoping the work raises attention to data reliability and provenance. [shafahi §5]
20. Carlini et al. observe that models are resilient to random label noise, yet small amounts of adversarial noise suffice for targeted mistakes; prior work showed poisoning rates as low as 0.001% effective for some attack classes. [carlini §1, §2]
21. Their question is whether an adversary can actually get poisons into a web-scale dataset. Many such datasets are distributed as an index of URLs plus labels or captions that each client must download, or as periodic snapshots. [carlini §1, §3.1]
22. Threat model: a low-resource adversary who can change the content behind a small number of URLs, cannot change labels or captions, cannot add URLs, and has no insider knowledge; assumptions are that clients do not check content integrity and that curators need some time to detect malicious edits. [carlini §3.2]
23. Split-view poisoning: the content a client downloads later can differ from what the curator saw; domains expire and can be bought. At least 0.01% of each studied dataset could be controlled for less than 60 USD per year; the abstract states 0.01% of LAION-400M or COYO-700M for 60 USD. [carlini abstract, §4.2]
24. COYO-700M already had 0.1% of images on expired domains costing under 1,000 USD on its release day (30 Aug 2022), because collection took nearly a year. [carlini §4.2]
25. By monitoring requests to six bought domains per dataset (serving 404 to everyone), they found even the oldest datasets still had at least 3 downloads per month and over 800 downloads in six months that could have been poisoned. They found no evidence of the attack in the wild. [carlini §4.3, §4.4]
26. In a local simulation (no real dataset was poisoned), 1,000 replaced images (0.00025% of the data) gave 60% success in flipping a CLIP model's zero-shot class for a target image, and above 90% for an NSFW-filter objective. [carlini §4.5]
27. Frontrunning poisoning: Wikipedia-derived datasets use snapshots whose per-article timing is predictable, so a short-lived edit timed before the snapshot persists even if reverted. Their conservative estimate is 6.5% of English Wikipedia documents, absent other defences; they note rate limits and IP bans would likely prevent reaching this. [carlini §5.1, §5.4]
28. Defences: publish cryptographic hashes (e.g. SHA-256) of content so downloaders can discard changed items; six datasets adopted this after disclosure. Cost: of 3.3 million CC3M images from 2018, 2.9 million were still online in 2023 but only 1.1 million matched their original hashes. Perceptual hashes keep more data but can be fooled adversarially. [carlini §6.2]
29. Against frontrunning, curators can randomise snapshot order or delay snapshots and apply trusted reverts; with an average vandalism detection time of 2.5 hours and a snapshot spread uniformly over 24 hours, they compute 89.5% of articles protected. [carlini §6.3]
30. For general web crawls there is no trusted golden snapshot or curator; Carlini et al. suggest consensus approaches and transparency logs, and leave application-specific solutions open. [carlini §6.4, §6.5]
31. Goldblum et al. tie input-space outlier detection to robust statistics (Tukey, Huber); Steinhardt et al. 2017 (not read) remove points far from their class centroids; Goldblum et al. note such defences can be bypassed by adaptive attacks that place poisons close together (Koh et al. 2018, not read). [goldblum §4.1.1]
32. Other training-time defences surveyed: differential privacy bounds the influence of single points, majority votes over models trained on disjoint data partitions, randomized smoothing with certificates; certified defences are still far from meaningful guarantees in realistic large-scale settings. [goldblum §4.4, §4.6]
33. Goldblum et al. report a practitioner survey (Kumar et al. 2020, not read) in which organisations feared data poisoning more than other adversarial ML threats. [goldblum §1]
34. In federated learning, secure aggregation masks updates, making it impossible to screen them for corruption. [goldblum §2.1]
35. Open problems listed include detecting poisons that do not look anomalous, and the finding (Schwarzschild et al. 2020, not read) that many poisoning methods are less effective than advertised when the victim's training setup differs. [goldblum §2.8, §4.6]

## Equations

Bilevel view (following Goldblum Eq. 2 and Biggio Eq. 1, our notation):
$$\max_{D_p\in\mathcal C}\;\mathcal L_{\text{adv}}\big(\hat\theta(D_p)\big)\quad\text{where}\quad \hat\theta(D_p)=\arg\min_{\theta}\sum_{(x,y)\in D\cup D_p}\ell(\theta;x,y)$$
D: clean training set; D_p: poison set chosen from permissible set C; ℓ: training loss; L_adv: attacker's objective (validation loss for availability, loss on target for targeted).

Feature collision (Shafahi Eq. 1):
$$p=\arg\min_{x}\;\lVert f(x)-f(t)\rVert_2^2+\beta\,\lVert x-b\rVert_2^2$$
f: feature extractor (penultimate layer), t: target, b: base instance, β: closeness weight.

Robust filter (our toy; median and MAD as in standard robust statistics):
$$d(x)=\sqrt{\sum_{j}\left(\frac{x_j-\operatorname{med}_j}{1.4826\,\operatorname{MAD}_j}\right)^{2}},\qquad \text{drop }x\text{ if }d(x)>3.5$$
med_j and MAD_j computed per labelled class, per coordinate j; 1.4826 makes MAD match the standard deviation for normal data.

## Worked example (example.py; synthetic, seed 20 first value tried, < 1 s)

Two Gaussian classes in 2-D, means (±1.5, 0), unit variance; 400 training and 4000 test points; L2-regularised logistic regression fitted by Newton steps.
- Clean test accuracy 0.939.
- Budget k = rate × 400. Table (random flip | far flip | corner injection | corner injection after filter):
  - 0.05: 0.939 | 0.938 | 0.880 | 0.939
  - 0.10: 0.940 | 0.926 | 0.862 | 0.939
  - 0.20: 0.930 | 0.885 | 0.846 | 0.939
  - 0.30: 0.929 | 0.448 | 0.836 | 0.836
  Far flip = flip labels of the points the clean model is most confident about (attacker knows the clean model). Corner injection = near-copies of (−4, 4) labelled +1 (echoing Biggio's box-corner observation; not optimised).
- Filter at rate 0.20: far flip 40/80 poisons removed, 0/320 clean removed, 0.885 → 0.931; corner injection 80/80 removed, 0/400 clean, 0.846 → 0.939. At rate 0.30: 0/120 removed, 0.836 → 0.836; poisons make up 0.375 of points labelled +1, enough to drag median and MAD so the cluster looks normal.
- Filter-aware injection at (−0.59, 2.21), inside the filter radius: 0/80 removed, accuracy 0.916 → 0.916.
- Targeted: copies of a class −1 point labelled +1 until it flips: (−0.4, 2.0), distance 0.28 from clean boundary: 8 poisons (2.0%), accuracy 0.940; (−0.5, 1.0), 0.42: 26 (6.5%), 0.928; (−0.5, 0.0), 0.47: 54 (13.5%), 0.916; (−1.0, 0.5), 0.95: not flipped with 80. Filter removes 0 of the targeted poisons in every case.

Interpretation: random flips barely hurt; adversarially placed points hurt much more for the same budget; a robust filter removes obvious outliers but breaks down at high contamination and misses inlier-like or filter-aware poisons; targeted poisoning leaves overall accuracy almost unchanged, so accuracy monitoring does not reveal it.

## Exercises (with answers)

1. (Understanding) Availability vs targeted poisoning; why accuracy monitoring misses targeted attacks. Answer: availability lowers accuracy broadly; targeted changes one prediction. Toy: 8 poisons flip (−0.4, 2.0) while test accuracy is 0.940 vs clean 0.939; Shafahi: 0.2% average drop.
2. (Hand calculation) With idealised class +1 median (1.5, 0) and robust scale 1 per coordinate, d for (−4, 4) = sqrt(5.5² + 4²) = sqrt(46.25) ≈ 6.80 > 3.5, removed. A point at 0.95 × 3.5 = 3.325 is kept. Also: 0.01% of LAION-400M (408 million entries per Table 1) = 40,800 images.
3. (Boundary) Why does the filter fail at rate 0.30? 120 of 320 points labelled +1 (0.375) sit at one place; median and MAD move and widen, so the cluster's distance falls under 3.5. Robust estimators tolerate only a limited contaminated fraction. Also filter-aware and targeted poisons are inliers.
4. (Transfer) A team trains on a URL-index image–caption dataset and on a Wikipedia dump. Answer: download-time integrity checks with cryptographic hashes (accepting utility loss: 1.1M of 2.9M CC3M images matched), keep own snapshot and record provenance; for snapshots, curators randomise/delay; plus training-time defences (outlier filtering in feature space, partition voting, DP) with known limits; evaluate under an explicit threat model.

## Chinese terminology

| English | Chinese |
|---|---|
| data poisoning | 数据投毒 |
| poison (sample) | 毒样本 |
| availability (indiscriminate) attack | 可用性攻击（无差别攻击） |
| targeted poisoning | 定向投毒 |
| label flipping | 标签翻转 |
| clean-label poisoning | 干净标签投毒 |
| feature collision | 特征碰撞 |
| bilevel optimization | 双层优化 |
| threat model | 威胁模型 |
| causative / exploratory attack | 致因攻击 / 探索性攻击 |
| hinge loss | 合页损失 |
| sanitization | 数据净化 |
| robust statistics | 稳健统计 |
| median absolute deviation (MAD) | 中位数绝对偏差（MAD） |
| contamination fraction | 污染比例 |
| adaptive attack | 自适应攻击 |
| split-view poisoning | 分视图投毒 |
| frontrunning poisoning | 抢跑投毒 |
| expired domain | 过期域名 |
| integrity check, cryptographic hash | 完整性校验、密码学哈希 |
| perceptual hash | 感知哈希 |
| snapshot | 快照 |
| provenance | 来源（溯源） |
| transfer learning | 迁移学习 |
| certified defence | 可认证防御 |

## Pitfalls for the writer

- Biggio's 2–5% → 15–20% is "in exemplary runs" for single attack points; not an average.
- Shafahi's 100% is for frozen-feature transfer learning on one task; they say it is not generally achievable. End-to-end: about 60% with 50 poisons and watermarking.
- Carlini et al. did not poison any dataset; 60 USD, 0.01%, 6.5% are their estimates under stated assumptions; 1,000-image results are local simulations. Report as theirs.
- Steinhardt 2017, Koh 2018, Biggio 2011, Kumar 2020, Schwarzschild 2020 were not read; attribute via Goldblum only.
- Toy: corner location, filter radius, targets and seed are our choices; the targets were picked to span distances from the boundary after a first run showed a target at distance 0.95 could not be flipped within 80 poisons. Say so in the article.
- No recipe language: the toy is 2-D synthetic logistic regression; describe attacks at the level of the papers.

## Checker corrections (independent AI check, 2026-12-04)

- Claim 25: Carlini et al. bought six domains per dataset (three most popular, three random) and answered every request for a dataset URL with 404; a request to the root domain returned 403 with a notice about the research study. Their §4.3 ethics statement says no dataset was actually poisoned, and §5.6 says they made no edits to Wikipedia. The article now cites §4.3 and §5.6 for "did not poison any real dataset".
- Claim 18 and pitfalls: the 100% (frozen InceptionV3, dog vs fish) and the about 60% (end-to-end AlexNet-style network on CIFAR-10, bird vs dog, 50 poisons with 30% watermark) come from different tasks; the article no longer says the 100% "drops to" 60%.
- Claim 21: Carlini et al. §1 describes datasets crawled from the web and snapshots of user-generated content such as Wikipedia; "user uploads" was removed from the article.
