# out-of-distribution — fact sheet (batch 018)

## Scope

**This article answers:** what it means to evaluate a model out of distribution (OOD), i.e. on data that differ from the training data; the three textbook kinds of shift in one paragraph each (covariate, label, concept), with links for detail; how OOD test sets are built (natural-shift benchmarks such as WILDS, re-collected test sets such as ImageNetV2 and CIFAR-10.1, synthetic perturbations); how to measure the size of a shift honestly (which "in-distribution" baseline to compare with); the empirical regularity that ID and OOD accuracy often lie on a line after a probit transform ("accuracy on the line") and where it breaks; and OOD detection as an evaluation task, with the maximum softmax probability (MSP) baseline and the AUROC and FPR-at-95%-TPR metrics.

**Neighbouring topics (catalogue IDs):**
- Published, link: `data-drift` (tests that detect a change in p(x): KS, chi-square, MMD, PSI — do not repeat), `concept-drift` (p(y|x) changes, label shift and BBSE, detectors — do not repeat), `domain-adaptation` (covariate shift correction, importance weighting — do not repeat), `vision-robustness` (ImageNet-C/P, mCE, adversarial attacks — do not repeat), `slice-evaluation` (hidden stratification, worst-group accuracy — WILDS subpopulation shift links there), `uncertainty-calibration`, `calibration-metrics`, `roc-auc` (AUROC itself), `deep-ensembles`, `aleatoric-epistemic`, `model-evaluation`, `generalization`, `train-test-splits`, `benchmark-design` (published in this batch: construct validity, artifacts, adversarial collection), `imagenet-history`.
- Batch-018 sibling: `stress-testing` (targeted probes; underspecification). Later topics, inline code: `evaluation-reporting`, `effect-sizes`, `adversarial-examples`.

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-04, PDFs fetched from arXiv with curl, converted with pdftotext)

| ID | What was read |
|---|---|
| `koh-wilds-2021-scoped-018` (new) | Koh, Sagawa et al., "WILDS: A Benchmark of in-the-Wild Distribution Shifts", arXiv:2012.07421v3 (16 Jul 2021); first page states Proceedings of the 38th ICML, PMLR 139, 2021. Read: abstract, §1 introduction, §2 existing benchmarks, §3 problem settings (3.1 domain generalization, 3.2 subpopulation shift, hybrid), start of §4.1.1 (iWildCam), §5 performance drops (5.1 ID on P_test vs P_train, 5.2 five ID settings, 5.3 model selection with OOD validation set, 5.4 results) with Table 1, §6 baseline algorithms with Table 2 (CORAL, IRM, Group DRO), §7.1–7.3 empirical trends, §9.3–9.4 guidelines. Not read: other §4 dataset descriptions, §8, §10, appendices. |
| `recht-imagenet-v2-2019-scoped-018` (new) | Recht, Roelofs, Schmidt, Shankar, "Do ImageNet Classifiers Generalize to ImageNet?", arXiv:1902.10811v2 (12 Jun 2019). Read main text pp. 1–14: abstract, §1 with Fig. 1, §2 (decomposition into adaptivity, distribution and generalization gaps), §3 dataset creation, §4 results with Table 1 and the linear fits, §4 MTurk sampling strategies with Table 2 and Fig. 2, §5 discussion incl. §5.3 probit model, §6 related work, §7 start. Not read: §7 remainder, appendices. |
| `miller-accuracy-line-2021-scoped-018` (new) | Miller, Taori, Raghunathan, Sagawa, Koh, Shankar, Liang, Carmon, Schmidt, "Accuracy on the Line: On the Strong Correlation Between Out-of-Distribution and In-Distribution Generalization", arXiv:2107.04649v2 (7 Oct 2021). Read main text: abstract, §1 with Fig. 1 caption, §2 experimental procedure and probit axes, §3 linear trends (3.1 shift categories, 3.2 hyperparameters/training duration/data size, Fig. 2), §4 weaker correlations (Camelyon17, CIFAR-10-C Gaussian noise, Fig. 3–4), §5 pretrained models (fine-tuning, zero-shot), §6 summary, §7 Gaussian model (Theorem 1 statement, departures: adversarial shifts, pretraining data, covariance shift), §8 related work (domain adaptation bounds, effective robustness), §9 discussion (correlation property, Conjecture 1). Not read: appendices, proof. Venue not checked; cited as arXiv v2. |
| `hendrycks-msp-baseline-2017-scoped-018` (new) | Hendrycks, Gimpel, "A Baseline for Detecting Misclassified and Out-of-Distribution Examples in Neural Networks", arXiv:1610.02136v3 (3 Oct 2018); header and arXiv comment: published at ICLR 2017. Read the whole main text: abstract, §1, §2 problem formulation and metrics (AUROC, AUPR, footnote 2), §3 MSP baseline (3.1 vision with Tables 1–2, 3.2 NLP incl. IMDB Tables 3–4, text categorization, POS tagging, 3.3 speech), §4 abnormality module, §5 discussion, §6 conclusion. Some numeric tables (5–11) lost in extraction and not used. |
| `liang-odin-2018-scoped-018` (new) | Liang, Li, Srikant, "Enhancing the Reliability of Out-of-distribution Image Detection in Neural Networks", arXiv:1706.02690v5 (30 Aug 2020); header and arXiv comment: ICLR 2018. Read: abstract, §1, §2 problem statement, §3 ODIN (temperature scaling, input preprocessing, detector), §4.1–4.3 (training setup, OOD datasets, evaluation metrics incl. FPR at 95% TPR and detection error) and Table 2. Not read: §4.4 onward, appendices. Cited only for the metric definition and the baseline-vs-ODIN example. |
| `lipton-bbse-2018-scoped-018` (reuse, unchanged row) | Re-read 2026-12-04: abstract and §1 (covariate shift keeps p(y|x); label shift keeps p(x|y); pneumonia example). |

Obsidian notes consulted: none.

Not read (not cited): Quiñonero-Candela et al., *Dataset Shift in Machine Learning*; Taori et al. 2020 (effective robustness, only as described by Miller §8); Hendrycks & Dietterich 2019 (ImageNet-C, covered in vision-robustness); ODIN §4.4 onward; WILDS appendices; any later OOD-detection benchmark (OpenOOD etc.).

## Key claims

1. Standard evaluation uses a test set from the same distribution as training; a small test error certifies performance only on new samples from exactly that distribution. [miller §1]
2. Distribution shifts are common in deployment but under-represented in widely used ML datasets, which were designed for the i.i.d. setting. [koh §1]
3. Covariate shift: p(x) changes while p(y|x) stays the same; label shift: p(y) changes while p(x|y) stays the same. [lipton abstract, §1]
4. WILDS is a curated benchmark of 10 datasets with natural shifts (hospitals, camera traps, time and region in satellite images, etc.). [koh abstract, §1]
5. WILDS distinguishes domain generalization (test domains disjoint from training domains; usually average error) from subpopulation shift (test domains seen in training but in different proportions; usually worst-domain error), plus hybrids such as FMoW (time and region). [koh §3]
6. Robustness to synthetic shifts need not transfer to real-world shifts. [koh §1, §2]
7. To isolate the effect of a shift, ID performance should be measured on the test distribution P_test (e.g. train on a mix and test on P_test), not on held-out P_train data; otherwise a gap may reflect P_test simply being harder or easier. [koh §5.1]
8. WILDS uses five ID settings (test-to-test, mixed-to-test, train-to-train, average, random split) and picks per dataset what is feasible. [koh §5.2]
9. WILDS selects hyperparameters with a separate OOD validation set from domains distinct from both training and test, and asks developers to use OOD test sets only for final evaluation. [koh §5.3, §9.3]
10. On every WILDS dataset ERM's OOD performance is substantially lower than ID; e.g. Camelyon17 average accuracy 93.2 ID (train-to-train setting, held-out data from training hospitals) vs 70.3 OOD; CivilComments worst-group accuracy 56.0 vs average 92.2. [koh Table 1]
11. CORAL, IRM and Group DRO generally did not beat ERM OOD, except on CivilComments, where Group DRO reached 70.0% worst-group accuracy vs 56.0% for ERM. [koh §6, Table 2]
12. WILDS asks developers to report both ID and OOD performance, citing the strong ID–OOD correlation. [koh §9.4]
13. Recht et al. rebuilt test sets for CIFAR-10 and ImageNet by closely following the original collection; accuracy dropped by 3–15% (CIFAR-10) and 11–14% (ImageNet). [recht abstract, §1]
14. The ImageNet drop of the best model (6% in top-5) corresponds to about five years of progress. [recht §1, §3.3] (checker correction: was §4)
15. Model ranking was almost preserved; new accuracy followed a linear function of original accuracy with slope above 1: acc_new ≈ 1.69·acc_orig − 72.7% (CIFAR-10) and 1.11·acc_orig − 20.2% (ImageNet). [recht §3.3 (checker correction: was §4), Fig. 1]
16. The authors attribute the drop mainly to a distribution gap rather than to adaptive overfitting, because there were no diminishing returns. [recht §2, §5]
17. Different MTurk sampling strategies for the same candidate pool changed average top-1 accuracy by about 14% (−11.8% MatchedFrequency to +2.1% TopImages). [recht §4, Table 2]
18. Recht et al. found better fits on a probit scale (Φ⁻¹ of accuracy) and showed that a Gaussian "difficulty" model yields a line on that scale. [recht §5.3]
19. Miller et al. found precise linear trends between ID and OOD accuracy (probit axes) across many models and shifts: dataset reproductions (CIFAR-10.1/10.2, ImageNetV2), benchmark-to-benchmark (CINIC-10, STL-10), some synthetic corruptions (CIFAR-10-C fog), and FMoW-WILDS and iWildCam-WILDS; over 3,000 models. [miller §1, §2, §3.1]
20. Varying hyperparameters, training duration or training-set size moves models along the line rather than off it (R² = 0.99 in each CIFAR-10.2 case). [miller §3.2, Fig. 2]
21. The trend is weak or absent on Camelyon17-WILDS (models with 95% ID accuracy ranged from about 50% to 95% OOD) and on some CIFAR-10-C corruptions such as Gaussian noise. [miller §4, Fig. 3]
22. When added noise had the same covariance as the data, the linear fit improved (R² 0.93 vs 0.44 for isotropic noise), consistent with their Gaussian model. [miller §4.2, §7.2]
23. Pretrained models fine-tuned on ID data sometimes stay on the line (CIFAR-10, FMoW) and sometimes do not (iWildCam); zero-shot models deviate. [miller §5]
24. Classical domain-adaptation bounds only limit |acc_D − acc_D'| by a distance between distributions and do not predict the observed precise trend. [miller §1, §8]
25. "Effective robustness" denotes how far a model lies above the linear trend of models trained only on ID data. [miller §8]
26. Hendrycks & Gimpel: correctly classified examples tend to have higher maximum softmax probability than misclassified and OOD examples, so the MSP is a simple baseline detector. [hendrycks abstract, §3]
27. Softmax probabilities are poor direct confidence measures; e.g. Gaussian noise fed to an MNIST classifier received about 91% predicted-class probability. [hendrycks §1, §3.1]
28. They score detectors with AUROC (threshold-free; probability a positive scores above a negative; 50% random) and AUPR, reporting AUPR with either class as positive because AUPR depends on base rates. [hendrycks §2]
29. They recommend also reporting the classifier's accuracy and testing detectors on several tasks and architectures. [hendrycks §5]
30. Liang et al. define FPR at 95% TPR as the probability that an OOD example is accepted as in-distribution when 95% of in-distribution examples are accepted; ODIN reduced it from 34.7% (baseline) to 4.3% for DenseNet on CIFAR-10 vs TinyImageNet (crop). [liang abstract, §4.3, Table 2]

## Equations

Shift types (standard factorisations; covariate/label from lipton §1):
$$p_{\text{test}}(x,y)=p_{\text{test}}(x)\,p(y\mid x)\quad\text{(covariate shift)},\qquad p_{\text{test}}(x,y)=p_{\text{test}}(y)\,p(x\mid y)\quad\text{(label shift)}$$

Accuracy under label shift (follows from fixed per-class recall; ours):
$$\text{acc}_{\text{test}}=\sum_{k} q(y=k)\,\text{recall}_k$$

Probit-linear trend (recht §5.3; miller §2, Conjecture 1):
$$\Phi^{-1}(\text{acc}_{\text{OOD}})\approx a\,\Phi^{-1}(\text{acc}_{\text{ID}})+b$$

MSP score:
$$s(x)=\max_{k}\,\operatorname{softmax}_k\big(f(x)\big)$$

FPR at 95% TPR (in-distribution positive):
$$\text{FPR@95}=\Pr_{x\sim\text{OOD}}\big[s(x)\ge\tau_{95}\big],\qquad \Pr_{x\sim\text{ID}}\big[s(x)\ge\tau_{95}\big]=0.95$$

Gap decomposition used in the example (ours, following koh §5.1):
$$\underbrace{\text{acc}_{S\to S}-\text{acc}_{S\to T}}_{\text{naive gap}}=\underbrace{\text{acc}_{S\to S}-\text{acc}_{T\to T}}_{\text{difficulty difference}}+\underbrace{\text{acc}_{T\to T}-\text{acc}_{S\to T}}_{\text{shift effect}}$$

## Worked example (example.py; synthetic, seed 2107; about 1 s with one BLAS thread)

Part 1a, covariate shift. 2-D inputs, true p(y=1|x) = sigmoid(3(x1 + 0.5 x2² − 0.5)), linear logistic model. Train centre (0,0), shifted test centre (0,2).
- source→source 0.788 (Bayes 0.854); source→shifted 0.634 (Bayes 0.925); shifted→shifted 0.913.
- naive gap 0.154 = difficulty difference −0.125 + shift effect 0.279. The shifted data are easier, so the naive gap understates the harm.

Part 1b, label shift. Gaussian classes (positive class wider, spread 1.6), trained at positive share 0.5, tested at 0.1.
- share 0.5: accuracy 0.810, recall(pos) 0.774, recall(neg) 0.845, precision 0.832, predicted positive share 0.463.
- share 0.1: accuracy 0.840, recall(pos) 0.786, recall(neg) 0.846, precision 0.364, predicted positive share 0.218.
- check 0.1·0.786 + 0.9·0.846 = 0.840. Accuracy rises; precision collapses.

Part 2, accuracy on the line. d = 400, classes N(±μ, I), μ = 1.5 e1; OOD mean αμ + βΔ with α = 0.7, β = 0.5, γ = 1 (Miller's Gaussian setting); 27 ridge models (n from 10 to 2560, λ ∈ {1, 30, 300}); exact accuracies via Φ.
- ID 0.592–0.910, OOD 0.557–0.825.
- probit fit OOD = 0.693·ID + 0.003, R² = 0.9919; raw-scale fit R² = 0.9872.
- a "pretrained" model with a component along Δ: ID 0.883, OOD 0.820, line predicts 0.796, above line by 0.024.
- Part 2b (unequal feature variances 0.3–3.0, white noise of variance 1 added at test; d = 100): ID 0.539–0.896, OOD 0.535–0.743; probit fit OOD = 0.414·ID + 0.114, R² = 0.8779; models (n=320, λ=300) and (n=160, λ=1): ID 0.770 vs 0.773, OOD 0.716 vs 0.663.

Part 3, MSP detection. Three Gaussian classes at radius 2.5, softmax regression. Accuracy 0.974; mean ID MSP 0.975.
- centre blob: mean MSP 0.766, AUROC 0.933, FPR@95%TPR 0.453.
- between classes 0 and 1 at r = 4: mean MSP 0.869, AUROC 0.853, FPR 0.709.
- beyond class 0 at r = 7: mean MSP 1.000, AUROC 0.000, FPR 1.000 (linear softmax grows more confident far from the data).

## Exercises (with answers)

1. (Understanding) Why can a 90% i.i.d. test accuracy not tell you how a model will do at a new hospital? Answer: the test set certifies only the training distribution [miller §1]; the new hospital is a different domain (domain generalization in WILDS terms), and Camelyon17 fell from 93.2 to 70.3 [koh Table 1].
2. (Hand calculation) A classifier has recall 0.80 on positives and 0.90 on negatives. Positives are 50% in validation and 5% in deployment. Accuracy in each? Precision in deployment? Answer: 0.5·0.8+0.5·0.9 = 0.85; 0.05·0.8+0.95·0.9 = 0.895. Deployment precision = 0.04/(0.04+0.095) = 0.296.
3. (Boundary) Two models have ID accuracy 0.770 and 0.773. Can you assume their OOD accuracies are close? Answer: only if the shift is one where models lie on a line; under covariance-changing noise the toy gives 0.716 vs 0.663, and Camelyon17 showed 50–95% at the same ID accuracy [miller §4].
4. (Evidence judgment) A detector scores AUROC 0.93 on one OOD set. Is it a good OOD detector? Answer: only for that kind of OOD; in the toy, the same MSP score gets 0.933 on a centre blob and 0.000 on far-away points; report several OOD sets, FPR@95, and classifier accuracy [hendrycks §5].
5. (Transfer / method) You must estimate how much a shift from region A to region B hurts. Plan. Answer: hold out region-B data; compare training on A vs on a mix (or B) both tested on B (mixed-to-test) rather than A→A vs A→B; choose hyperparameters on a third region's validation data; report ID and OOD and whether the model lies on the ID–OOD line [koh §5, §9].

## Chinese terminology

| English | Chinese |
|---|---|
| out-of-distribution (OOD) | 分布外（OOD） |
| in-distribution (ID) | 分布内（ID） |
| distribution shift | 分布偏移 |
| covariate shift | 协变量偏移 |
| label shift | 标签偏移 |
| concept shift / drift | 概念漂移 |
| domain generalization | 领域泛化 |
| subpopulation shift | 子群体偏移 |
| worst-group accuracy | 最差组准确率 |
| re-collected test set / dataset reproduction | 重新采集的测试集 / 数据集复现 |
| adaptive overfitting | 自适应过拟合 |
| probit scale | probit 尺度（标准正态分位数尺度） |
| accuracy on the line | “准确率在一条线上”现象 |
| effective robustness | 有效鲁棒性 |
| OOD detection | 分布外检测 |
| maximum softmax probability (MSP) | 最大 softmax 概率（MSP） |
| true/false positive rate | 真正例率 / 假正例率 |
| empirical risk minimization (ERM) | 经验风险最小化（ERM） |
| OOD validation set | 分布外验证集 |

## Pitfalls for the writer

- WILDS numbers are from ERM baselines under WILDS' own ID settings; the ID metric differs by dataset (CivilComments compares average vs worst-group).
- Recht's percentages are percentage points of accuracy; "about five years of progress" refers to top-5 accuracy.
- Miller et al. do not claim the line holds for all shifts; Camelyon17 and Gaussian noise are counterexamples. The 1%-approximate correlation property is a conjecture.
- FPR@95%TPR comes from Liang et al. (not Hendrycks & Gimpel, who used AUROC and AUPR).
- The toy's "pretrained" model is a hand-made vector with a component along the shift direction, not a real pretrained network.
- Part 2 accuracies are exact population values from a formula, not sampled test sets; the probit-vs-raw R² difference in the toy is small (0.9919 vs 0.9872).
- MSP's AUROC of 0.000 on far points is a property of this linear softmax toy; do not generalise to all networks.
