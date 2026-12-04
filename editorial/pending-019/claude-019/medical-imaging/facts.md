# medical-imaging — fact sheet (batch 019)

## Scope

**This article answers:** what AI for medical images does (classification of a whole image, such as "pneumonia or not", and segmentation, which labels every pixel, such as the outline of a lesion), in which specialties it is studied (radiology, pathology/microscopy, dermatology, ophthalmology), what two well-known studies did and did not show (Esteva et al. 2017 on skin lesions; Zech et al. 2018 on chest radiographs across hospitals), why models can learn shortcuts such as a hospital's corner token instead of the disease, why a high retrospective accuracy against a few readers is not the same as clinical benefit (Nagendran et al. 2020), and what reporting checklists ask for (CLAIM, Mongan et al. 2020). A synthetic example shows a pooled multi-hospital model whose internal AUROC is inflated by a site token, and how Dice and IoU score a toy segmentation.

**Neighbouring topics (catalogue IDs):**
- Published, link: `image-classification`, `semantic-segmentation`, `unet` (architecture details — do not repeat), `convolution`, `densenet`, `inception`, `transfer-learning`, `visual-data-augmentation`, `data-labeling`, `inter-annotator-agreement`, `slice-evaluation` (hidden stratification is covered there — link, do not repeat), `out-of-distribution`, `domain-adaptation`, `vision-robustness`, `confounding`, `roc-auc`, `confusion-matrix`, `calibration-metrics`, `data-leakage`, `saliency-maps`, `human-evaluation`, `evaluation-reporting`, `dataset-documentation`.
- Batch-019 siblings, unpublished, inline code only: `clinical-prediction` (written in this pair), `human-ai-teaming`, `dataset-bias`, `fairness-definitions`, `ai-privacy`, `application-failure-analysis`.

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `ronneberger-unet-2015` (existing row, reused unchanged) | O. Ronneberger, P. Fischer, T. Brox, "U-Net: Convolutional Networks for Biomedical Image Segmentation", arXiv:1505.04597v1 (18 May 2015), 8-page PDF, read in full as pdftotext text: abstract, §1–§5 (incl. Fig. 1–4 captions, Tables 1–2, Eq. 1–2). |
| `esteva-dermatology-cnn-2017-scoped-019` (new) | A. Esteva, B. Kuprel, R. A. Novoa, J. Ko, S. M. Swetter, H. M. Blau, S. Thrun, "Dermatologist-level classification of skin cancer with deep neural networks", Nature 542:115–118 (2017), DOI 10.1038/nature21056. Read the NIH author manuscript PMC8382232 (full-text XML from NCBI E-utilities, converted to text): main text, Methods (datasets, taxonomy, data preparation, sample selection, partitioning, training, inference, confusion matrices, saliency maps, sensitivity–specificity with different questions, human subjects, data availability) and Extended Data figure captions 1–4. Figures 1–4 seen only through text references; Extended Data Tables only partly (algorithm listing). The 2017 corrigendum (Nature 546:686) was not read. |
| `zech-pneumonia-generalization-2018-scoped-019` (new) | J. R. Zech, M. A. Badgeley, M. Liu, A. B. Costa, J. J. Titano, E. K. Oermann, "Variable generalization performance of a deep learning model to detect pneumonia in chest radiographs: A cross-sectional study", PLOS Medicine 15(11):e1002683 (2018). Read the PMC6219764 HTML in full: abstract, author summary, introduction, methods (datasets, CNNs, preprocessing, labels, splits, MSH departments, training, internal/external testing, hospital prediction, activation maps, engineered prevalence, statistics), results incl. Tables 1–2 and Fig. 1–3 captions, discussion incl. limitations, conclusion. Supporting files (S1–S2 Tables, S1–S15 Figs) not opened. |
| `mongan-claim-2020-scoped-019` (new) | J. Mongan, L. Moy, C. E. Kahn Jr, "Checklist for Artificial Intelligence in Medical Imaging (CLAIM): A Guide for Authors and Reviewers", Radiology: Artificial Intelligence 2(2):e200029 (2020), PMC8017414. Read the PMC HTML in full: introduction, all 42 item descriptions grouped by manuscript section, conclusion. The downloadable Word checklist was not opened; the 2024 CLAIM update was not read and is not described. |
| `nagendran-ai-vs-clinicians-2020-scoped-019` (new) | M. Nagendran, Y. Chen, C. A. Lovejoy, A. C. Gordon, M. Komorowski, H. Harvey, E. J. Topol, J. P. A. Ioannidis, G. S. Collins, M. Maruthappu, "Artificial intelligence versus clinicians: systematic review of design, reporting standards, and claims of deep learning studies", BMJ 368:m689 (2020), PMC7190037. Read the PMC HTML text: abstract, introduction, methods (search, eligibility, definitions, TRIPOD/PROBAST/CONSORT assessment), results (trial registrations, two completed trials, 81 non-randomised studies, validation, comparator groups, risk of bias, TRIPOD adherence), discussion (five findings, limitations, conclusions). Tables 1–3 only partly (cell text partly lost); figures and appendix not read. |

**Not read (not cited):** Gulshan et al. 2016, JAMA (diabetic retinopathy). The JAMA page returned a 403 bot-check page to an ordinary fetch, OpenAlex lists no open copy, and a browser attempt was not permitted; so no claim about that study appears in the article. Oakden-Rayner et al. 2020 (hidden stratification) is cited by the published `slice-evaluation` article; this article links there instead of repeating it.

## Key claims

1. Biomedical image tasks often need localization — a class label for each pixel — and thousands of training images are usually out of reach. [ronneberger §1]
2. U-Net has a contracting path that captures context and a roughly symmetric expanding path that enables precise localization; high-resolution features from the contracting path are copied (cropped) and concatenated into the expanding path; 23 convolutional layers in total. [ronneberger Abstract, §1, §2]
3. U-Net relied on strong data augmentation, especially random elastic deformations, to train from very few annotated images, and used a weighted loss so the thin background borders between touching cells count more. [ronneberger §1, §3, §3.1]
4. U-Net's reported results are on microscopy: EM neuronal-structure segmentation (30 training images) and ISBI cell tracking 2015, where it reached average IoU 92% (PhC-U373) and 77.5% (DIC-HeLa) vs 83% and 46% for the second-best entries. [ronneberger §4, Table 2]
5. Esteva et al. fine-tuned an ImageNet-pretrained Inception v3 network (transfer learning) on 129,450 clinical images covering 2,032 diseases, using 757 training classes. [esteva main text; Methods "Training algorithm"]
6. They compared the network with at least 21 board-certified dermatologists on biopsy-proven images for keratinocyte carcinoma vs seborrheic keratosis and melanoma vs nevus (standard and dermoscopy images); AUC was over 91% for each task, and the network performed on par with the tested dermatologists. [esteva main text]
7. The reader comparison used small samples: 135 epidermal, 130 melanocytic and 111 melanocytic-dermoscopy images; larger biopsy-labelled sets (707, 225, 1,010) were used for the network's curves alone. [esteva main text; Methods "Sample selection"]
8. Dermatologists were asked whether to biopsy/treat or reassure, from the image only; the authors acknowledge that real diagnosis uses contextual factors beyond the image and that further research is needed in a real-world clinical setting. [esteva main text]
9. Esteva et al. kept images of the same lesion from straddling the training/validation split by building a similarity graph over images and assigning connected components to one side. [esteva Methods "Data preparation"]
10. Zech et al. trained pneumonia CNNs on 158,323 chest radiographs from three hospital systems (NIH 112,120; Mount Sinai 42,396; Indiana 3,807). [zech Abstract, Table 1]
11. Pneumonia prevalence was 34.2% at Mount Sinai against 1.2% at NIH and 1.0% at Indiana. A trivial score that only ranked by hospital system reached AUC 0.861 on the joint Mount Sinai–NIH test set. [zech Abstract, Results]
12. Internal performance beat external performance in 3 of 5 natural comparisons. The jointly trained Mount Sinai–NIH model had internal AUC 0.931 on the joint test set but 0.815 on Indiana, and only 0.805 (Mount Sinai) and 0.733 (NIH) on each internal site alone. [zech Abstract, Results, Table 2]
13. A CNN identified the hospital system of a radiograph with 99.95% (NIH), 99.98% (Mount Sinai) and 95.59% (Indiana, 737/771) accuracy, and Mount Sinai departments (inpatient vs emergency) with 100% accuracy; inpatient portable films had higher pneumonia prevalence (41.1% vs 32.8%). [zech Results]
14. Activation maps showed that many image regions, especially the corners, predicted hospital system; laterality tokens placed by technicians were particularly influential. [zech Results, Fig. 2 caption]
15. When training sites were subsampled to equal prevalence, internal and external AUC agreed (0.739 vs 0.732, P = 0.88); imbalanced-prevalence cohorts did better internally but not externally. [zech Results]
16. Zech et al. note that external performance can in principle be better or worse than internal, and that confounders reflecting common practice (e.g., chest tubes in pneumothorax films, portable scanners) can even generalize but limit clinical use. [zech Discussion]
17. Zech et al.'s limitations include not knowing all factors behind site bias, more liberal NLP-derived labels at Mount Sinai, no clinical history in the model, and a small Indiana set with wide confidence intervals. [zech Discussion "limitations"]
18. Nagendran et al. reviewed studies to June 2019 comparing diagnostic deep learning in medical imaging with expert clinicians: 10 randomised-trial records (2 published, 8 ongoing) and 81 non-randomised studies. [nagendran Abstract, Results]
19. Of the 81 non-randomised studies, 9 were prospective and 6 were tested in a real-world clinical setting; the median number of experts in the comparator group was 4; data and code were unavailable in 95% and 93%. [nagendran Abstract, Results]
20. Risk of bias was high in 58 of 81 studies; 61 of 81 abstracts stated that AI performance was at least comparable to clinicians'; only 31 of 81 (38%) called for further prospective studies or trials. [nagendran Abstract, Results]
21. Nagendran et al. argue that, as with surrogate endpoints, a higher AUC might not lead to clinical benefit and could have unintended effects, such as a high false-positive rate not visible in silico. [nagendran Discussion, second finding]
22. In one completed randomised trial summarised by Nagendran et al. (350 paediatric cataract patients), AI diagnosis accuracy was 87% — lower than senior consultants (99%) and lower than the same AI's earlier non-randomised result (98%). [nagendran Results, first completed trial]
23. Including non-experts in a comparator group can dilute average human performance and make an algorithm look better. [nagendran Discussion, fourth finding]
24. CLAIM is a 42-item checklist for AI manuscripts in medical imaging, modelled on STARD and extended to classification, reconstruction, text analysis and workflow optimization; it is meant as best practice for authors and reviewers. [mongan Introduction, Conclusion]
25. CLAIM asks, among other items, for data partitions disjoint at the patient level or higher (item 21), the rationale and limitations of the reference standard (item 15), inter- and intrarater variability (item 18), performance on data from a different source than training — or a justification when not (item 32) — and the subpopulations where the model worked best and worst (item 36). [mongan items 15, 18, 21, 32, 36]
26. CLAIM recommends prospective evaluation where possible (item 5) and a statement of the intended use and the AI's role relative to other approaches, such as triage, replacement or add-on (item 6). [mongan items 5, 6]

## Equations

Dice coefficient and intersection-over-union (IoU, Jaccard) for a predicted mask $P$ and a true mask $T$ (sets of pixels):

$$\mathrm{Dice}(P,T)=\frac{2\,|P\cap T|}{|P|+|T|},\qquad \mathrm{IoU}(P,T)=\frac{|P\cap T|}{|P\cup T|}=\frac{\mathrm{Dice}}{2-\mathrm{Dice}}$$

$|\cdot|$ counts pixels. Both are 1 for a perfect outline and 0 for no overlap. The identity follows from $|P\cup T|=|P|+|T|-|P\cap T|$. U-Net reports IoU; the Dice formula is a standard definition (not from a cited source), included for the example.

AUROC as a ranking probability:

$$\mathrm{AUROC}=\Pr\big(s(x^{+})>s(x^{-})\big)$$

where $s$ is the model's score, $x^{+}$ a random diseased case and $x^{-}$ a random healthy case (ties count one half). This reading is stated in the published `roc-auc` article; Wong et al. (clinical sibling) state the same reading.

## Worked example (example.py; synthetic, seed 2019, < 1 s)

Toy "scans" are 8×8 pixel arrays of standard normal noise. A diseased scan gets +0.6 on a central 2×2 lesion. Every scan gets a bright token (+3) in one corner that depends only on the hospital: A top-left, B top-right, external hospital C bottom-left. Training: A (2000 scans, prevalence 0.40) and B (2000, prevalence 0.05); tests: A 1000, B 1000, external C 2000 (prevalence 0.10). Model: L2-penalised logistic regression on the 64 pixels, plain gradient descent (400 steps, learning rate 0.5). A second model uses training sets from A and B that both have prevalence 0.20. The seed was not tuned.

Printed output (quote exactly):
- Pooled-prevalence model: internal AUROC on pooled A+B test **0.850**; A only **0.760**; B only **0.805**; external C **0.753**.
- Hospital-only score (prevalence of the scan's hospital) on the pooled test: **0.733**.
- Pooled model weights: mean lesion-pixel weight **0.585**; token weights A **0.295**, B **−0.333**.
- Equal-prevalence model: internal pooled **0.784**; external C **0.777**; mean lesion-pixel weight **0.610**; token weights A **−0.003**, B **0.016**.
- Segmentation (32×32 grid, predicted disk one pixel wider in radius): radius 10 — true 316 px, predicted 384, Dice **0.903**, IoU **0.823**; radius 3 — true 32 px, predicted 52, Dice **0.762**, IoU **0.615** (IoU from Dice matches).

Reading: pooling sites with different prevalence lets the token act as a prevalence signal, so the pooled internal AUROC (0.850) is higher than within either site (0.760, 0.805) and than the external site (0.753) — the same shape as Zech's 0.931 vs 0.805/0.733 vs 0.815, at a much smaller scale. Equal prevalence removes the token's usefulness (weights near 0) and internal ≈ external (0.784 vs 0.777). The external gap between the two models (0.753 vs 0.777) is small and may partly be noise. The same one-pixel boundary error costs a small lesion far more Dice than a large one.

## Exercises (with answers)

1. (Understanding) Why can a model trained on two hospitals score higher on a pooled test set than on either hospital alone? — Because when prevalence differs by hospital, anything that reveals the hospital (a token, scanner look, department) also ranks cases by baseline risk across the pooled set. Within one hospital that signal is constant and useless. Zech: 0.931 pooled vs 0.805 and 0.733 per site; toy: 0.850 vs 0.760 and 0.805.
2. (Hand calculation) A true lesion mask has 200 pixels, the predicted mask 180, and they overlap on 150. Dice and IoU? — Dice = 2·150/(200+180) = 300/380 ≈ 0.789. Union = 200+180−150 = 230, IoU = 150/230 ≈ 0.652. Check: 0.789/(2−0.789) ≈ 0.652.
3. (Boundary/counterexample) "Our external AUROC equals our internal AUROC, so the model is not using shortcuts." — Not necessarily. Zech notes that confounders that reflect common practice everywhere (e.g., chest tubes in treated pneumothorax) can generalize across hospitals yet make the model useless for the clinical question (detecting untreated cases). Equal AUROCs also say nothing about calibration or the patients who matter.
4. (Evidence judgment) A paper reports AUROC 0.95 against four radiologists on a retrospective test set from the training hospital and concludes the AI "outperforms radiologists". Which caveats apply? — Retrospective, single-source test (CLAIM item 32 asks for a different source or a justification); a small comparator group (Nagendran median of 4 experts; non-experts can dilute); readers saw images without clinical context; no prospective or real-world evaluation (Nagendran: 9 of 81 prospective, 6 in real settings); a higher AUC may not mean clinical benefit.
5. (Transfer/method choice) You build a fracture classifier from two hospitals, one a trauma centre. What do you do in data splitting and evaluation? — Split by patient (CLAIM item 21); record site, scanner and department; check whether the model can predict site; balance or stratify prevalence across sites, or evaluate within each site; hold out a whole external site; report per-site and per-subgroup results (CLAIM item 36; see `slice-evaluation`).

## Chinese terminology

| English | Chinese |
|---|---|
| medical imaging AI | 医学影像 AI |
| classification / segmentation | 分类 / 分割 |
| radiology, pathology, dermatology, ophthalmology | 放射科、病理科、皮肤科、眼科 |
| chest radiograph | 胸部 X 光片 |
| lesion | 病灶 |
| mask | 掩码 |
| Dice coefficient | Dice 系数 |
| intersection over union (IoU) | 交并比（IoU） |
| shortcut learning | 捷径学习 |
| confounder / confounding | 混杂因素 / 混杂 |
| prevalence | 患病率 |
| internal / external validation | 内部验证 / 外部验证 |
| hospital system | 医院体系 |
| laterality token (metal marker) | 左右侧标记（金属标记物） |
| reader study | 读片研究 |
| board-certified dermatologist | 持证皮肤科医生 |
| biopsy-proven | 经活检证实 |
| reference standard / ground truth | 参考标准 / 真值 |
| prospective / retrospective | 前瞻性 / 回顾性 |
| randomised controlled trial | 随机对照试验 |
| risk of bias | 偏倚风险 |
| reporting checklist | 报告清单 |
| transfer learning | 迁移学习 |
| data augmentation, elastic deformation | 数据增强、弹性形变 |
| AUROC | ROC 曲线下面积（AUROC） |

## Pitfalls for the writer

- Do not say Esteva's network "beats" dermatologists; the paper says on par with all tested experts, on small sampled test sets, image-only, with a stated need for real-world testing.
- Zech's 0.861 is a trivial hospital-prevalence ranking, not a CNN. Do not mix it with the 0.931.
- U-Net's reported results are microscopy, not radiology.
- Nagendran's numbers are up to June 2019; do not present them as the current state of the field.
- Do not mention any regulatory approval status for a specific product. Nagendran mentions "at least 16" FDA-approved algorithms as of their review; if used, date it (2020 paper) and attribute.
- Do not describe Gulshan et al. (not read).
- No medical advice; the toy is not a diagnostic tool.

## Additional claims used in the article (added while writing)

27. Earlier dermatology work typically used datasets of fewer than a thousand skin-lesion images. [esteva main text]
28. Zech et al. knew of no prior study assessing whether radiological CNNs generalize to external datasets. [zech Introduction, Discussion]
29. Radiology: Artificial Intelligence adopted CLAIM as part of its standard for reviewing manuscripts. [mongan Conclusion]
30. In Nagendran et al.'s 81 studies the top five specialties were radiology (44%), ophthalmology (21%), dermatology (11%), gastroenterology (6%) and histopathology (6%). [nagendran Results]
31. Esteva et al. restricted comparisons to image-based classification. [esteva main text]

## Checker corrections (2026-12-04, independent AI check)

- Readers' access to clinical context: Nagendran et al. report that human readers were blinded to all clinical information except the image in 33 of 81 studies. The article's "usually without clinical context" overstated this and now says "often".
- Claim 29: Radiology: Artificial Intelligence adopted CLAIM "as part of" its standard for reviewing manuscripts; the Chinese text now says so.
