# saliency-maps — research fact sheet (batch 017)

Catalogue: `saliency-maps|显著性图|Saliency maps` (`src/data/catalogue.txt` line 837, interpretability group).
Researched 2026-12-03 by a Claude research-and-writing subagent. Fact cutoff 2026-09-04. All sources are arXiv versions dated 2013–2020; nothing after the cutoff.

## Scope

**This article answers:** what a gradient-based saliency map is (the gradient of one class score with respect to every input pixel, read as "which pixels would change the score most if nudged"); the vanilla-gradient method of Simonyan, Vedaldi & Zisserman (first-order Taylor reading, absolute value, max over colour channels, one backward pass, weak localisation use); why raw gradient maps look noisy and SmoothGrad's fix (average gradients over noisy copies, hyper-parameters σ and n); gradient saturation (an important input with a flat score has a near-zero gradient); gradient × input as a common variant and its pull toward the input's own structure; Grad-CAM at the level of its two equations (channel weights from averaged gradients at the last convolutional layer, ReLU of the weighted sum, coarse map, Guided Grad-CAM); the sanity checks of Adebayo et al. (model-parameter randomization, cascading and independent; data/label randomization; edge-detector comparison; which methods passed in their study).

**Belongs to neighbours (link or inline code, do not re-teach):**
- `backpropagation`, `chain-rule`, `automatic-differentiation`, `multilayer-perceptron`, `relu`, `sigmoid-tanh`, `convolution`, `vgg`, `image-classification`, `softmax`, `taylor-expansion` (published) — how gradients are computed and what the networks are.
- `integrated-gradients` (sibling in this batch, unpublished at writing) — the path-integral fix for saturation, axioms, baselines. Here: one paragraph and a pointer.
- `feature-importance`, `interpretable-models` (published) — global scores and models readable by design.
- `lime`, `shap` (batch 017; published by the time of writing, so linked) — model-agnostic local explanations.
- `mechanistic-interpretability`, `activation-patching`, `concept-activation-vectors` (later, unpublished) — inline code.
- `adversarial-examples` (catalogue, unpublished) — inline code if mentioned.

## Kind and level
- kind: `concept`
- level: `intermediate`

## Sources actually read

All PDFs downloaded from arXiv on 2026-12-03 and read as extracted text (pdftotext); page numbers are the PDF pages (they match the printed page numbers where printed).

| id | what was read |
|---|---|
| `simonyan-saliency-2014-scoped-017` | K. Simonyan, A. Vedaldi, A. Zisserman, "Deep Inside Convolutional Networks: Visualising Image Classification Models and Saliency Maps", arXiv:1312.6034v2 (v1 20 Dec 2013, v2 19 Apr 2014). All 8 pages: abstract, §1 (pp. 1–2: contributions, ConvNet details: ILSVRC-2013, conv64-conv256×4-full4096×2-full1000, top-1/top-5 error 39.7%/17.7%), §2 class model visualisation (Eq. 1, unnormalised scores vs soft-max posteriors), §3 Eqs. 2–4 (linear score, Taylor expansion, derivative), §3.1 saliency extraction (absolute value, max over channels, single back-propagation pass, 10 crops averaged), §3.2 weakly supervised localisation (GraphCut, 95%/30% quantiles, 46.4% top-5 localisation error vs winner 29.9%), §4 relation to DeconvNet (ReLU difference), §5. Figures seen only as captions. |
| `smilkov-smoothgrad-2017-scoped-017` | D. Smilkov, N. Thorat, B. Kim, F. Viégas, M. Wattenberg, "SmoothGrad: removing noise by adding noise", arXiv:1706.03825v1 (12 Jun 2017). Read all text pp. 1–6 and figure captions pp. 6–10: §1, §2 (sensitivity map definition, §2.1 saturation and prior work, §2.2 hypothesis of sharply fluctuating derivatives, Fig. 2 noise N(0, 0.01²), SmoothGrad equation p. 3), §3.1 visualization choices (absolute value, capping at 99th percentile, multiplying by input and zero pixels), §3.2 noise level 10%–20% and n > 50 diminishing returns (p. 4–5), §3.3 qualitative comparison on 200 images, §3.4 combining with IG and Guided BackProp, §3.5 training with noise, §4 conclusion. References not read. |
| `selvaraju-gradcam-v4-scoped-017` | R. R. Selvaraju, M. Cogswell, A. Das, R. Vedantam, D. Parikh, D. Batra, "Grad-CAM: Visual Explanations from Deep Networks via Gradient-based Localization", arXiv:1610.02391v4 (v1 7 Oct 2016, v4 3 Dec 2019). Read pp. 1–6: abstract, §1 contributions list and Fig. 1 caption, §2 the CAM paragraph and its drawback (p. 3–4), §3 Eqs. 1–2 (p. 4–5; 14 × 14 maps for VGG/AlexNet last conv layers; ReLU reason; footnote on global-average vs global-max pooling), §3.1 opening (CAM as special case), §3.2 Guided Grad-CAM (bilinear upsampling, element-wise product), first lines of §3.3. NOT read: §4–§9 evaluations (localisation, faithfulness, human studies, captioning, VQA), appendices. |
| `adebayo-sanity-checks-2018-scoped-017` | J. Adebayo, J. Gilmer, M. Muelly, I. Goodfellow, M. Hardt, B. Kim, "Sanity Checks for Saliency Maps", NeurIPS 2018, arXiv:1810.03292v3 (v1 8 Oct 2018, v3 6 Nov 2020). Read main text pp. 1–10: abstract, §1 (randomization tests, contributions list p. 3), §2 method definitions (gradient, gradient ⊙ input, IG, Guided BackProp, Guided GradCAM, SmoothGrad), §2.2 metrics (Spearman with/without absolute value, SSIM, HOGs), §3 model-parameter randomization (§3.1 cascading, §3.2 independent; footnote 5 correcting the earlier claim of complete invariance), §4 data randomization (>95% train accuracy on permuted labels), §5 discussion (§5.1 architecture prior, §5.2 input-gradient products dominated by input, §5.3 linear model and 1-layer conv sum-pool, §5.4 edge detectors), §6 conclusion. NOT read: appendices pp. 11–30 beyond the reference list start. |
| `sundararajan-ig-2017-scoped-017` | (row shared with `integrated-gradients`, identical) M. Sundararajan, A. Taly, Q. Yan, "Axiomatic Attribution for Deep Networks", ICML 2017 (PMLR 70), arXiv:1703.01365v2. For this topic: p. 2 "Gradients" paragraph and the one-ReLU counterexample f(x) = 1 − ReLU(1 − x) for Sensitivity(a). Full reading recorded in the integrated-gradients facts. |

Not read (cite only as reported, or not at all): Baehrens et al. 2010 (earlier gradient explanations, cited by Simonyan and Smilkov); Zeiler & Fergus 2014 (DeconvNet); Springenberg et al. 2014 (Guided BackProp); Zhou et al. 2016 (CAM); Erhan et al. 2009; Kindermans et al. 2017 (read for `integrated-gradients`, not used here); Ghorbani et al. (fragility).

## Key claims

Abbreviations: SVZ = Simonyan et al. (page); SG = Smilkov et al. (page); GC = Selvaraju et al. v4 (page); AD = Adebayo et al. (page); IG = Sundararajan et al. (page).

**What a saliency map is**
1. SVZ: given image I0, class c and class score Sc(I), the goal is to rank pixels by their influence on Sc(I0). [SVZ p. 2 §3]
2. SVZ: for a linear score Sc(I) = wcᵀI + bc the magnitude of each weight gives the importance of the corresponding pixel; for a ConvNet the score is approximated near I0 by its first-order Taylor expansion, whose weight vector w is the derivative ∂Sc/∂I at I0. [SVZ p. 2, Eqs. 2–4]
3. SVZ: another reading: the magnitude of the derivative says which pixels need to change least to affect the class score most. [SVZ pp. 2–3]
4. SVZ: the map is computed by one back-propagation pass; for a grey image Mij = |w at pixel (i, j)|; for RGB, the maximum absolute value over the colour channels. [SVZ p. 4 §3.1]
5. SVZ: the maps use a network trained on image labels only, with no boxes or masks; they used unnormalised class scores, not soft-max posteriors (in the class-model section, because a posterior can be raised by lowering other classes). [SVZ p. 2 §2, p. 4 §3.1]
6. SVZ: saliency maps were used for weakly supervised localisation (GraphCut colour segmentation seeded from the top 5% and bottom 30% of saliency), reaching 46.4% top-5 localisation error on ILSVRC-2013 test, vs 29.9% for the (fully supervised) winner. [SVZ p. 4 §3.2]
7. SVZ: DeconvNet reconstruction equals gradient back-propagation except at ReLU layers, where DeconvNet gates by the sign of the reconstruction instead of the layer input. [SVZ p. 7 §4]
8. SG: the gradient Mc(x) = ∂Sc(x)/∂x is called a sensitivity map; "sensitivity map", "saliency map" and "pixel attribution map" are used in different contexts; raw gradient maps are typically visually noisy. [SG p. 2 §2]

**Noise and SmoothGrad**
9. SG hypothesis: the derivative of Sc may fluctuate sharply at small scales; ReLU networks are not even continuously differentiable; Fig. 2 shows large swings in partial derivatives along a step of noise N(0, 0.01²) that a person cannot see. [SG pp. 2–3]
10. SG definition: average the sensitivity maps of n copies of x with added Gaussian noise N(0, σ²). [SG p. 3]
11. SG: noise of 10%–20% of the input range (σ/(xmax − xmin)) balanced sharpness and structure for Inception; the best level depends on the input; little visible change for n > 50. [SG pp. 4–5 §3.2]
12. SG: evaluation was qualitative (visual coherence and discriminativity on 200 inspected images); there is no ground truth for quantitative evaluation. [SG p. 5 §3.3]
13. SG: SmoothGrad can wrap other gradient methods (IG, Guided BackProp); adding noise at training time also sharpened maps; the authors call their explanation of the noise a conjecture. [SG p. 5 §3.4–3.5, p. 5 §4]
14. SG: visualization choices matter: absolute value gave clearer ImageNet pictures; capping the top 1% of values; multiplying by the input sharpens pictures but zero-valued pixels can never appear. [SG pp. 3–4 §3.1]

**Saturation**
15. SG: an important feature may "saturate" the score: strong global effect, small local derivative; methods such as IG estimate global importance instead. [SG p. 2 §2.1]
16. IG: gradients break Sensitivity(a); for f(x) = 1 − ReLU(1 − x), baseline 0 and input 2, the output changes from 0 to 1 but the gradient at 2 is 0. [IG p. 2]
17. AD: gradient ⊙ input and IG are described as addressing gradient saturation. [AD p. 3 §2]

**Grad-CAM**
18. GC: Grad-CAM uses the gradients of a target score flowing into the final convolutional layer to produce a coarse localisation map; it needs no architectural change or retraining. [GC p. 1 abstract]
19. GC: weights αkc are the gradients ∂yc/∂Akij of the pre-softmax score averaged over the spatial positions of feature map k (Eq. 1); the map is ReLU(Σk αkc Ak) (Eq. 2). [GC pp. 4–5]
20. GC: the map has the size of the last convolutional feature maps (14 × 14 for VGG and AlexNet); the ReLU keeps features with positive influence, and without it maps sometimes highlight more than the class. [GC p. 5]
21. GC: CAM required global average pooling right before the softmax; for fully convolutional architectures CAM is a special case of Grad-CAM. [GC p. 4]
22. GC: Guided Grad-CAM upsamples the map bilinearly and multiplies it element-wise with Guided Backpropagation to get high-resolution, class-discriminative pictures. [GC p. 6 §3.2]

**Sanity checks**
23. AD: visual assessment alone can mislead; some saliency methods were found to be independent of both the model parameters and the training labels. [AD p. 1 abstract, p. 2]
24. AD: the model-parameter randomization test compares maps from a trained model with maps from the same architecture with randomly re-initialized weights; done cascading from the top layer down, and one layer at a time. [AD pp. 2, 4 §3]
25. AD: the data randomization test retrains on a copy of the data with permuted labels (to >95% training accuracy; test accuracy near chance) and compares maps. [AD p. 2, p. 6 §4]
26. AD: of the methods tested, gradients and GradCAM passed; Guided BackProp and Guided GradCAM were invariant to higher-layer parameters and failed. [AD p. 3 contribution 3; p. 4 §3.1] (v3 footnote 5: Guided BackProp is not entirely invariant; it changes once lower layers are randomized.) [AD p. 5]
27. AD: gradient ⊙ input and IG still look like the bird after many blocks are randomized (SSIM, absolute-value rank correlation stay high), but the rank correlation without absolute values drops to near zero almost immediately. [AD p. 5]
28. AD: for input-gradient products the input dominates: x ⊙ u and x ⊙ v with random u, v look similar. [AD pp. 8–9 §5.2]
29. AD: an edge detector, which uses no model or data, produces maps strikingly similar to some saliency methods; a 1-layer conv + ReLU + sum-pool network gives edge-like gradient maps because the local activation pattern determines the gradient. [AD p. 2 Fig. 1, pp. 9–10 §5.3–5.4]
30. AD: the tests are offered as sanity checks before use, "a stepping stone" rather than a verdict on existing methods. [AD p. 10 §6]

## Equations (identical in both languages)

1. $$S_c(I)\approx w^{\top}I+b,\qquad w=\left.\frac{\partial S_c}{\partial I}\right|_{I_0}$$
   Reading: near the image $I_0$ the class score behaves like a linear function whose weights are the gradient (SVZ Eqs. 3–4).
2. $$M_{ij}=\max_{k}\,\lvert w_{h(i,j,k)}\rvert$$
   Reading: the saliency of pixel (i, j) is the largest absolute gradient over its colour channels k, h(i,j,k) indexing the entry of w (SVZ §3.1).
3. $$\hat M_c(x)=\frac{1}{n}\sum_{t=1}^{n}M_c\big(x+\varepsilon_t\big),\qquad \varepsilon_t\sim\mathcal N(0,\sigma^2 I)$$
   Reading: SmoothGrad averages the gradient map over n noisy copies (SG p. 3).
4. $$\alpha_k^c=\frac{1}{Z}\sum_{i}\sum_{j}\frac{\partial y^c}{\partial A^k_{ij}},\qquad L^c_{\text{Grad-CAM}}=\mathrm{ReLU}\Big(\sum_k\alpha_k^c A^k\Big)$$
   Reading: weight each feature map by its spatially averaged gradient (Z = number of positions), sum, keep the positive part (GC Eqs. 1–2).
5. $$\frac{\partial p}{\partial x}=p\,(1-p)\,\frac{\partial S}{\partial x},\qquad p=\frac{1}{1+e^{-S}}$$
   Reading: the probability gradient is the logit gradient shrunk by p(1 − p), which goes to 0 as p → 1 (saturation; standard calculus, shown by the example).

## Worked example (`example.py`, output in `example.stdout.txt`)

Original synthetic data, numpy only, fixed seeds, ~1 s with OPENBLAS_NUM_THREADS=1 (set inside the script; output identical with 4 threads, checked by diff). 8 × 8 images (64 pixels): background uniform 0–0.3, a bright distractor bar (4 pixels, value 0.8–1.0) in the lower half of every image, and for class 1 the fixed 3 × 3 "patch" (9 pixels, rows/cols 1–3) brightened by 0.08. Network 64 → 16 ReLU → 1 logit, hand-written backprop, full-batch gradient descent (lr 0.5, 1500 epochs, weight decay 0.003), 600 training and 200 test images. Saliency = gradient of the logit S with respect to the input.

- Trained network: train accuracy **0.890**, test accuracy **0.875**. Chance share of the patch: 9/64 = **0.141**.
- Part 1 (share of |map| inside the patch / on the bar, mean over test images): gradient **0.607 / 0.025**; gradient × input **0.589 / 0.120**.
- Part 2 (saturation, one class-1 image with logit near 1; patch brightened by k): k = 0: logit **0.97**, p **0.7247**, patch Σ|dS/dx| **77.69**, patch Σ|dp/dx| **15.4994**; k = 0.05: **4.61**, **0.9901**, **51.28**, **0.5025**; k = 0.10: **7.15**, **0.9992**, **50.66**, **0.0398**; k = 0.20: **12.11**, **1.0000**, **49.13**, **0.0003**; k = 0.40: **21.94**, **1.0000**, **49.13**, **0.0000**.
- Part 3 (SmoothGrad, σ = 0.15): relative gap between two independent SmoothGrad runs (mean over 20 test images) n = 1 **0.292**, 10 **0.087**, 50 **0.058**, 200 **0.025**. SmoothGrad n = 50 shares: patch **0.614**, bar **0.025**. Rank correlation of |maps| at x and x + N(0, 0.05²): vanilla **0.966**, SmoothGrad **0.992**.
- Part 4 (cascading randomization; mean Spearman of |map| with trained map): output layer random: test acc **0.345**, gradient **0.752**, gradient × input **0.826**; all layers random: test acc **0.475**, gradient **−0.004**, gradient × input **0.393**. All-random network: rank correlation of |gradient × input| with the input image itself **0.634**.
- Part 5 (shuffled labels, 4000 epochs, no weight decay): train accuracy on shuffled labels **0.995**, test accuracy on true labels **0.475**; rank correlation with the true-label map: gradient **0.031**, gradient × input **0.407**.

Readings: the gradient concentrates on the patch (0.607 vs chance 0.141) and nearly ignores the bright bar the label does not depend on; multiplying by the input pulls weight toward the bar (0.025 → 0.120). The probability gradient collapses (15.5 → 0.0003) while the logit gradient stays near 50: saturation of the output sigmoid. SmoothGrad's run-to-run gap shrinks roughly like 1/√n and the map becomes steadier under a small input change; on this easy toy the patch share rises only a little (0.607 → 0.614). The gradient map passes both randomization checks (−0.004, 0.031), while gradient × input keeps about 0.4 rank correlation with the trained map even for a random or shuffled-label network, because it inherits the image's own structure (0.634 with the input).

## Exercises (with worked answers)

1. **Understanding.** Why does Simonyan et al.'s map take one backward pass, and what question does it answer?
   *Answer:* The map is the gradient of one class score with respect to all pixels, which back-propagation delivers in one pass. It answers a local question: which pixels, nudged a tiny amount from this image, move the score most (first-order Taylor reading). It does not say which pixels the score would lose most if they were removed.
2. **Hand calculation.** A network outputs logit S with ∂S/∂x = (2, −1, 0.5) at x = (0.3, 0.9, 0.0), and S = 3. (a) Give the vanilla saliency (absolute values) and the ranking. (b) Give gradient × input. (c) The probability is p = σ(3) ≈ 0.9526: what is the gradient of p?
   *Answer:* (a) (2, 1, 0.5): ranking x1, x2, x3. (b) (0.6, −0.9, 0): by magnitude x2 first, x3 gets 0 because its value is 0. (c) p(1 − p) ≈ 0.9526 × 0.0474 ≈ 0.0452, so ∂p/∂x ≈ (0.0904, −0.0452, 0.0226): same direction, 22 times smaller.
3. **Boundary / counterexample.** "Pixel j has zero gradient, so the model does not use it." Refute with an example.
   *Answer:* f(x) = 1 − ReLU(1 − x): from x = 0 to x = 2 the output rises from 0 to 1, yet the gradient at 2 is 0 (IG p. 2). In the example, the patch gradient of p fell to 0.0003 when the patch was brightened though the patch decides the class. A zero gradient means "flat here", not "unused". Integrated gradients or occlusion-type tests address this.
4. **Evidence judgment.** A colleague shows saliency maps of a medical classifier that outline organs crisply, computed with gradient × input. What check would you run, and what result would worry you?
   *Answer:* Run the model-parameter randomization test (re-initialize weights, cascading from the top) and the label randomization test (AD §3–4). If the maps of a random or shuffled-label model still outline the organs (high rank correlation with the trained maps), the picture mostly reflects the input and architecture, not what the model learned. In the toy, gradient × input kept ~0.4 rank correlation under both tests while the plain gradient fell to about 0.
5. **Transfer / method choice.** You need (a) a quick look at which region of a photo a CNN used for "dog", for a slide; (b) a pixel-level map that is stable under tiny image changes; (c) per-input credit that adds up to the change in score from a reference image. Which method fits each?
   *Answer:* (a) Grad-CAM: coarse, class-discriminative, one forward and partial backward pass. (b) SmoothGrad (n ≈ 50, noise 10–20% of range per SG), and run the sanity checks. (c) `integrated-gradients`, which satisfies completeness; plain gradients do not.

## Chinese terminology

| English | Chinese | note |
|---|---|---|
| saliency map | 显著性图 | catalogue name |
| sensitivity map | 敏感度图 | |
| pixel attribution | 像素归因 | |
| attribution | 归因 | as in shap facts |
| class score / logit | 类别得分 / logit（未归一化得分） | softmax article uses logit |
| gradient / partial derivative | 梯度 / 偏导数 | |
| vanilla gradient | 原始梯度（vanilla gradient） | |
| gradient × input | 梯度乘输入 | |
| first-order Taylor expansion | 一阶泰勒展开 | taylor-expansion article |
| backward pass / back-propagation | 反向传递 / 反向传播 | |
| saturation | 饱和 | |
| SmoothGrad | SmoothGrad | not translated |
| noise level / sample size | 噪声水平 / 样本数 | |
| Grad-CAM / CAM | Grad-CAM（梯度加权类激活映射） / CAM（类激活映射） | |
| feature map | 特征图 | |
| global average pooling | 全局平均池化 | |
| Guided Backpropagation / Guided Grad-CAM | 引导反向传播 / Guided Grad-CAM | |
| weakly supervised localisation | 弱监督定位 | |
| sanity check | 健全性检查 | |
| model-parameter randomization test | 模型参数随机化检验 | |
| cascading / independent randomization | 级联随机化 / 逐层独立随机化 | |
| data (label) randomization test | 数据（标签）随机化检验 | |
| Spearman rank correlation | Spearman 秩相关 | |
| edge detector | 边缘检测器 | |
| distractor | 干扰物 | |

## Pitfalls for the writer

- Simonyan et al. did not call it "vanilla"; that name is from SmoothGrad (SG p. 4). The 2013 paper also computed class model visualisations; keep the focus on §3.
- The 46.4% figure is top-5 localisation error of a weakly supervised method on ILSVRC-2013; it is not a classification number, and the comparison with 29.9% is with a supervised winner.
- SmoothGrad's evidence is qualitative; its noise-level and n > 50 advice are observations for their models. Its explanation of the noise is a conjecture.
- Adebayo et al.: "gradients and GradCAM pass" is their result for their tests and models. Guided BackProp is invariant to higher-layer weights, not to all weights (v3 footnote 5). Do not say IG "fails" outright: they report visual similarity driven by the input and a sign change, and warn an analyst could be confused.
- Adebayo §5.3 writes the linear-model IG as (x − x̄) ⊙ w/2; the integral of the constant gradient w gives (x − x̄) ⊙ w. Do not repeat the /2.
- Grad-CAM: read only §1–§3.2; do not quote its evaluation numbers or human studies.
- Example: synthetic 8 × 8 images, one small MLP (not a CNN), shares and correlations are toy measurements; "patch share" is our own metric. Grad-CAM is not computed in the code (no conv layers).
