# industrial-inspection — fact sheet (batch 019)

## Scope

**This article answers:** what automated visual defect inspection is (a camera and a model decide whether a manufactured part is good or defective, and ideally where the defect is); why defects are rare and varied, so that defect examples are few or missing; why the common approach is unsupervised anomaly detection trained on normal images only; the MVTec AD benchmark (what it contains and how it is evaluated); memory-bank methods of the PatchCore kind (nearest-neighbour distance of image patches to a bank of normal patches, coreset subsampling); image-level versus pixel-level evaluation (AUROC, per-region overlap PRO, false-positive-rate limits); choosing a threshold from normal images only; the false-reject versus escape trade-off on a production line; and limits (lighting changes, new product variants, label ambiguity, transfer of pretrained features). A synthetic textured-surface example shows each step.

**Neighbouring topics (catalogue IDs):**
- Published, link: `knn` (nearest-neighbour distance), `one-class-svm`, `isolation-forest`, `local-outlier-factor` (other one-class/anomaly methods), `out-of-distribution` (detecting inputs unlike training data), `roc-auc`, `pr-auc`, `precision-recall`, `imbalanced-learning`, `cost-sensitive-learning`, `convolution`, `resnet`, `transfer-learning` (pretrained features), `autoencoders` (reconstruction-based detectors), `semantic-segmentation` and `object-detection` (supervised localisation when labelled defects exist), `data-labeling`, `vision-robustness`, `edge-ai`, `ml-monitoring`, `slice-evaluation` (recall per defect type), `application-selection`.
- Batch-019 siblings, unpublished, inline code only: `predictive-maintenance`, `remote-sensing`, `supply-chain-ai`.

## Kind and level

`engineering`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `bergmann-mvtec-ad-2019-scoped-019` (new) | P. Bergmann, M. Fauser, D. Sattlegger, C. Steger, "MVTec AD — A Comprehensive Real-World Dataset for Unsupervised Anomaly Detection", CVPR 2019, pp. 9592–9600, CVF open-access PDF. Read in full as pdftotext: abstract, §1, §2.1–2.2, §3 and Table 1, §4.1–4.4 (methods, augmentation, evaluation metric, results; Tables 2–3 captions — the table cell values did not survive text extraction and were not used), §5. |
| `bergmann-mvtec-ad-ijcv-2021-scoped-019` (new) | P. Bergmann, K. Batzner, M. Fauser, D. Sattlegger, C. Steger, "The MVTec Anomaly Detection Dataset: A Comprehensive Real-World Dataset for Unsupervised Anomaly Detection", IJCV 129:1038–1059 (2021), open access (CC BY), Springer PDF. Read as pdftotext: abstract, §1, §3, §4 (4.1 pixel-level metrics Eqs. 1–8, 4.2 PRO Eq. 9, 4.3 threshold-independent metrics), §5 threshold selection, §6 opening and §6.1 opening, §6.2 text (Table 2 and Table 3 discussion, per-method qualitative results), §6.3, §6.4, §7. Not read: §2 related work in detail, §6.1 per-method training setups, table cell values, Appendix A. |
| `roth-patchcore-2022-scoped-019` (new) | K. Roth, L. Pemula, J. Zepeda, B. Schölkopf, T. Brox, P. Gehler, "Towards Total Recall in Industrial Anomaly Detection", arXiv:2106.08265v2 (5 May 2022; arXiv comment "Accepted to CVPR 2022"). Read as pdftotext: abstract, §1, §2, §3.1–3.3 (Eqs. 1–7, Algorithm 1), §4.1–4.6 incl. Tables 1–3 and 5 (values read from layout text), §5 with limitations. Not read: the supplementary material (§A–C), Table 4 beyond its visible rows, references. |

Not read / not cited: Napoletano et al. 2018 (CNN feature dictionary), SPADE (Cohen & Hoshen), PaDiM (Defard et al.), Student–Teacher (Bergmann et al. 2020) — known only through the papers above, so claims about them are attributed to those papers; MVTec AD 2 and other later datasets; any vendor inspection documentation.

Notes consulted for orientation only: none from the user's Obsidian vault.

## Key claims

1. In manufacturing, optical inspection tasks often lack defective samples, or it is unclear which defects may appear. [mvtec19 §1; ijcv §1]
2. Industrial processes are optimised to produce few defective parts, so only a limited number of defect images exist next to many defect-free ones; this is why unsupervised methods trained on defect-free images matter. [mvtec19 §1; ijcv §1]
3. The IJCV paper separates novelty detection (image-level, inlier and outlier distributions differ strongly, e.g. relabelled classes of classification datasets) from anomaly detection (finding and ideally segmenting subtle deviations in small regions). [ijcv §1]
4. MVTec AD: 5354 high-resolution colour images, 15 categories (5 textures, 10 objects); 3629 training images (defect-free only) and 1725 test images (defect-free and defective); 73 defect types (about five per category); 1888 pixel-precisely annotated defect regions. [mvtec19 §1, §3, Table 1; ijcv §1, §3]
5. Defects (scratches, dents, contamination, structural changes, missing parts) were made by hand to look realistic; images come from a 2048×2048 industrial RGB sensor with telecentric lenses, cropped to 700×700–1024×1024; three categories are grayscale only; illumination was highly controlled, altered intentionally for some classes. [mvtec19 §3; ijcv §3]
6. Some objects are rigid, some deformable or naturally variable; some are roughly aligned, others randomly rotated. [ijcv §3]
7. Annotation choices: border or ambiguous pixels were preferably labelled anomalous; missing parts were annotated at their expected location. [ijcv §3]
8. In the 2019 benchmark no method performed consistently well across all categories; a high ROC AUC did not guarantee good per-region overlap at a threshold estimated from defect-free images, showing how hard threshold estimation is. [mvtec19 §4.4]
9. Pixel-level metrics treat every pixel as independent, which biases them towards large defects; one large detected defect can make up for many missed small ones. [ijcv §4.1]
10. PRO (per-region overlap) averages, over all ground-truth connected components, the fraction of each component's pixels predicted anomalous (Eq. 9); it is like a TPR averaged per region. [ijcv §4.2]
11. Only 2.7% of MVTec AD test pixels are anomalous; at large false-positive rates segmentations become meaningless, and in industry they would mean many defect-free parts wrongly rejected; the authors therefore integrate ROC/PRO curves only up to an FPR limit (0.3 by default) and normalise. [ijcv §4.3, §6.2]
12. The ranking of methods depends on that limit (e.g. the CNN Feature Dictionary ranks second over the full PRO area but fourth up to FPR 1%); lowering the limit cut AU-PRO by factors between 2 and 11 across methods. [ijcv §6.2]
13. Methods that use descriptors from networks pretrained on ImageNet (Student–Teacher, CNN Feature Dictionary) outperformed generative models (autoencoders, GANs) trained from scratch. [ijcv abstract, §6.2, §7]
14. The authors prefer estimating thresholds from anomaly-free validation data even when a few defects are available, because those samples need not cover all possible defects. They study maximum, p-quantile, k-sigma and max-area thresholds. [ijcv §5]
15. In their tests, p-quantile and k-sigma thresholds aimed at 1% false positives gave significantly higher false-positive rates on the test set; the maximum threshold sometimes detected nothing; threshold selection from normal data alone is "highly challenging". [ijcv §6.3]
16. Local patch-based methods miss anomalies that need global context (a missing transistor leg; wrong insulation colour in a cable cross-section); strong reflections raise scores on normal regions. [ijcv §6.2]
17. Methods operating on gray-scale images miss colour defects. [mvtec19 §4.4; ijcv §6.2]
18. PatchCore addresses the cold-start setting: fitting a model with nominal (defect-free) images only, which the authors note is also called one-class classification. [patchcore abstract, §1]
19. PatchCore builds a memory bank of locally aggregated mid-level patch features from an ImageNet-pretrained network (default WideResNet-50, hierarchy levels 2 and 3, neighbourhood size 3), avoiding the most ImageNet-specific deep features. [patchcore §3.1, §4.4.1]
20. An image is judged anomalous as soon as one patch is anomalous: the image score is the largest distance from any test patch to its nearest memory-bank patch (Eq. 6), with a re-weighting (Eq. 7); patch scores also give the segmentation map (upsampled, Gaussian-smoothed with σ = 4). [patchcore §1, §3.3]
21. Greedy coreset subsampling (an approximation of the minimax facility-location objective, Eq. 5) shrinks the bank while keeping its coverage; random subsampling loses information; a bank reduced to 1% performed comparably to the full bank, and per-image inference fell from 0.6 s (100%) to 0.17 s (1%) in their setup. [patchcore §3.2, §4.4.2, Table 5]
22. On MVTec AD, PatchCore-25% reached a class-average image-level AUROC of 99.1% (PaDiM 95.3%, or 97.9% with problem-specific backbone selection), with 42 of 1725 test images misclassified at an F1-optimal threshold; pixel-wise AUROC 98.1 and PRO 93.5; up to 99.6% image AUROC with larger setups. [patchcore abstract, Tables 1–3, §4.2]
23. With one fifth of the nominal training data, PatchCore still matched the earlier state of the art. [patchcore §4.5]
24. Images were resized to 256 and centre-cropped to 224 without augmentation, because augmentation needs prior knowledge of which changes keep a part normal. [patchcore §4.1]
25. Stated limitation: applicability is limited by how well the pretrained features transfer to the domain. [patchcore §5 Limitations]

## Equations

Patch-distance anomaly score (form of patchcore Eq. 6 without its re-weighting; our notation):
$$s(x)=\max_{p\in\mathcal P(x)}\;\min_{m\in\mathcal M}\lVert p-m\rVert_2$$
P(x): patch descriptors of test image x; M: memory bank of normal patch descriptors.

Coreset objective (patchcore Eq. 5):
$$\mathcal M_C^{*}=\arg\min_{\mathcal M_C\subset\mathcal M}\;\max_{m\in\mathcal M}\;\min_{n\in\mathcal M_C}\lVert m-n\rVert_2$$
Choose the subset whose worst-covered bank point is as close as possible to a chosen point.

Per-region overlap at a threshold (ijcv Eq. 9):
$$\text{PRO}=\frac{1}{N}\sum_{i}\sum_{k}\frac{\lvert P_i\cap C_{i,k}\rvert}{\lvert C_{i,k}\rvert}$$
P_i: pixels predicted anomalous in image i; C_{i,k}: k-th ground-truth defect region of image i; N: number of regions.

Expected cost per inspected part (ours):
$$\text{cost}=C_{\text{fr}}\,(1-\pi)\,\text{FRR}+C_{\text{esc}}\,\pi\,(1-\text{recall})$$
π: defect rate; FRR: share of good parts rejected; recall: share of defective parts caught; C_fr, C_esc: costs of a false reject and of an escape.

## Worked example (example.py; synthetic, seed 19, about 3 s)

World: 32×32 grayscale "woven" surfaces (two crossing sine waves, wavelength about 6 px with ±3% jitter, small angle jitter, random phase, Gaussian noise sd 0.05). Defects: scratch (line of 5–12 px, +0.25), spot (disc radius 1–2.5 px, −0.2), weave fault (square of side 6–10 px where the pattern drops to a quarter strength). Descriptors: raw 8×8 patches at stride 4 (49 per image). Memory bank: 100 normal images → 4900 patches. Image score: max over patches of nearest-bank distance. Defect contrasts were tuned in two drafts so the toy is neither trivial nor hopeless (first draft AUROC 0.999, second 0.852); seed unchanged.

Printed numbers:
- Test: 800 normal, 100 defective (38 scratch, 25 spot, 37 weave).
- Image-level AUROC: full bank 0.988; greedy coreset 10% 0.983; random 10% 0.966.
- Threshold that catches 99 of 100 defects (t = 0.568): false-reject rate 0.234, recall 0.99; per 10,000 parts at 1% defects: 2314 false rejects, 1 escape, cost 2364 (false reject 1, escape 50).
- Threshold = 99.5% quantile of 200 extra normal images (t = 0.625): FRR 0.004, recall 0.84; 37 false rejects, 16 escapes, cost 837.
- Recall by kind at the normal-only threshold: scratch 1.00, spot 0.80, weave 0.70.
- Pixel-level AUROC 0.989; 0.3% of test pixels are defective.
- At a 1% pixel false-positive rate: per-region overlap 0.72; mean defect area 3.0% of the image.
- FRR at the normal-only threshold: same product and lighting 0.005; lamp 0.03 brighter 0.215; new variant with wavelength 7 px 0.945.

Interpretation: an AUROC near 0.99 still hides a hard operating choice. Demanding 99% defect recall rejects about a quarter of good parts; a threshold set from normal parts alone keeps false rejects near 0.5% but lets 16% of defects escape, mostly the subtle weave faults. Which is cheaper depends on the cost ratio and defect rate (here 1:50 and 1%). Raw-pixel patches make the detector fragile: a small brightness change and a slightly different product both look anomalous. Coreset subsampling keeps more of the bank's coverage than random subsampling at the same size.

## Exercises (with answers)

1. (Understanding) Why do inspection systems often train only on images of good parts? Answer: defects are rare, because processes are tuned to avoid them, and new defect types keep appearing; a model of "normal" can flag anything that does not fit, including defects never seen before (mvtec19 §1; patchcore §1).
2. (Hand calculation, PRO vs pixel TPR) Two defects: a large one of 1000 pixels of which 900 are flagged, a small one of 10 pixels of which 1 is flagged. Pixel TPR and PRO? Answer: pixel TPR = 901/1010 ≈ 0.892; PRO = (0.9 + 0.1)/2 = 0.5. PRO reveals that the small defect was mostly missed.
3. (Hand calculation, line cost) Defect rate 0.5%, false reject costs 2, escape costs 100. Threshold A: FRR 0.02, recall 0.99. Threshold B: FRR 0.002, recall 0.90. Cost per 10,000 parts? Answer: 9950 good, 50 defective. A: 9950 × 0.02 × 2 = 398, plus 50 × 0.01 × 100 = 50 → 448. B: 9950 × 0.002 × 2 = 39.8, plus 50 × 0.10 × 100 = 500 → 539.8. A is cheaper here, unlike the toy's cost ratio.
4. (Boundary/counterexample) A detector has image AUROC 0.988. Is it ready for the line? Answer: not necessarily. AUROC averages over all thresholds; at the threshold that catches 99% of defects the toy still rejects 23.4% of good parts. Check FRR and recall at the operating threshold, recall per defect type (weave 0.70), and robustness to lighting (FRR 0.215 after a 0.03 brightness change).
5. (Transfer/method choice) The factory introduces a new product variant next month. What do you change? Answer: collect normal images of the variant and rebuild the memory bank (the toy's old bank rejects 94.5% of the new variant's good parts), re-estimate the threshold on new normal validation images, check whether pretrained features transfer (patchcore limitation), monitor the false-reject rate after launch, and keep a human review path for rejected parts.

## Chinese terminology

| English | Chinese |
|---|---|
| industrial visual inspection | 工业视觉质检 |
| defect | 缺陷 |
| anomaly detection (unsupervised) | （无监督）异常检测 |
| novelty detection | 新颖性检测 |
| one-class classification | 单类分类 |
| cold start | 冷启动 |
| normal / nominal sample | 正常样本 |
| patch | 图像块 |
| memory bank | 记忆库 |
| coreset subsampling | 核心集子采样 |
| nearest-neighbour distance | 最近邻距离 |
| anomaly map / segmentation | 异常图 / 分割 |
| image-level / pixel-level | 图像级 / 像素级 |
| per-region overlap (PRO) | 逐区域重叠（PRO） |
| false-positive rate (FPR) | 假阳性率（FPR） |
| false reject, false-reject rate | 误拒，误拒率 |
| escape (missed defect) | 漏检（漏出的缺陷） |
| threshold selection | 阈值选择 |
| pretrained features | 预训练特征 |
| illumination / lighting | 光照 |
| product variant | 产品变种（新型号） |
| label noise / annotation ambiguity | 标注噪声 / 标注歧义 |
| telecentric lens | 远心镜头 |

## Pitfalls for the writer

- MVTec defects were made by hand for the dataset; it mimics, but is not, a production line.
- PatchCore numbers are the authors' own results on MVTec AD with their backbone; do not generalise them to factories. 99.6% is the best larger setup (abstract), 99.1% the default PatchCore-25% in Table 1.
- SPADE, PaDiM, Student–Teacher and the CNN Feature Dictionary were not read directly; attribute statements about them to the papers that describe them.
- The PRO in our toy is computed at one threshold (one region per image), not the area under the PRO curve that the papers report.
- Our raw-pixel patches are far simpler than pretrained CNN features; the lighting fragility is exaggerated by that choice (say so).
- The defect contrasts in the toy were tuned; disclose next to the numbers.
- Do not claim the cost ratio 1:50 is typical of any industry.

## Checker corrections (2026-12-04)

- Claim 22: PRO 93.5 (Table 3 and §4.2 text) belongs to PatchCore-10%; PatchCore-25% has 93.4. The 99.1 image AUROC and the 42 misclassifications (F1-optimal threshold) are PatchCore-25% in Table 1.
- Claims 14–15: the threshold rules studied in IJCV §5 and §6.3 are pixel-level segmentation thresholds (p = 0.99 means 1% of validation pixels flagged), not image-level accept/reject thresholds.
- Claim 6, stated exactly: rigid (bottle, metal nut) versus deformable or naturally varying objects, and roughly aligned (toothbrush, capsule, pill) versus randomly rotated (metal nut, screw, hazelnut) are two separate distinctions.
- The 30% FPR integration limit is the default stated in IJCV §6.2; §4.3 explains why a limit is used.
