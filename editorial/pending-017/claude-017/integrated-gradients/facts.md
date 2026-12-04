# integrated-gradients — research fact sheet (batch 017)

Catalogue: `integrated-gradients|积分梯度|Integrated gradients` (`src/data/catalogue.txt` line 836, interpretability group).
Researched 2026-12-03 by a Claude research-and-writing subagent. Fact cutoff 2026-09-04. Sources are arXiv versions dated 2017–2020; nothing after the cutoff.

## Scope

**This article answers:** what integrated gradients (IG) computes (the gradient averaged along the straight line from a baseline input to the actual input, times the input's difference from the baseline); the two axioms Sundararajan, Taly & Yan start from (Sensitivity(a), Implementation Invariance) and why plain gradients fail the first and discrete-gradient methods (DeepLift, LRP) the second; completeness and how it follows from the fundamental theorem of calculus for path integrals; path methods, Friedman's uniqueness result as cited, symmetry and why the straight line is chosen; choosing a baseline (near-zero score, absence of signal; black image, zero embedding) and how much the baseline changes the answer, including Kindermans et al.'s constant-shift experiments; computing it with a Riemann sum, the step count (20–300 steps per the paper, 100–1000 for their translation model) and the completeness check; a brief relation to Shapley-style attribution (Aumann–Shapley cost sharing; the min(x1, x2) example where IG and Shapley–Shubik differ), with details left to `shap`.

**Belongs to neighbours (link or inline code, do not re-teach):**
- `saliency-maps` (sibling in this batch, unpublished at writing) — plain gradients, SmoothGrad, Grad-CAM, sanity checks. Inline code.
- `shap`, `lime` (batch 017; published by the time of writing, so linked) — Shapley values and local surrogates; one paragraph only.
- `backpropagation`, `chain-rule`, `automatic-differentiation`, `relu`, `sigmoid-tanh`, `multilayer-perceptron`, `vanishing-gradients`, `game-theory`, `feature-importance` (published) — link where useful.
- `mechanistic-interpretability`, `activation-patching` (later) — inline code.

## Kind and level
- kind: `concept`
- level: `intermediate`

## Sources actually read

PDFs downloaded from arXiv on 2026-12-03 and read as extracted text (pdftotext); page numbers are PDF pages.

| id | what was read |
|---|---|
| `sundararajan-ig-2017-scoped-017` | M. Sundararajan, A. Taly, Q. Yan, "Axiomatic Attribution for Deep Networks", Proceedings of the 34th ICML, Sydney, PMLR 70, 2017; arXiv:1703.01365v2 (v1 4 Mar 2017, v2 13 Jun 2017). Read the whole paper, pp. 1–11: abstract; §1 (Definition 1, Remark 1 on baselines); §2 (gradients, Sensitivity(a) with the 1 − ReLU(1 − x) example, DeConvNet/Guided BP violate it; Implementation Invariance; chain rule vs discrete gradients for DeepLift/LRP); §3 (Eq. 1, Proposition 1 completeness with footnote on almost-everywhere differentiability, Remark 2); §4 (evaluation difficulty, path methods Eq. 2, Remark 3, Sensitivity(b)/Dummy, Linearity, Proposition 2 citing Friedman 2004 Theorem 1, Remark 4 Aumann–Shapley, §4.2 symmetry, Theorem 1, Remark 5 Shapley–Shubik with min(x1, x2), cost of n!); §5 (baseline selection; Eq. 3 Riemann sum; 20–300 steps within 5%); §6 applications (GoogleNet black baseline; diabetic retinopathy; question classification with zero embedding; NMT with 100–1000 steps; chemistry, 46% / −3%, degenerate features in W1N2); §7 related work (LIME lacks sensitivity guarantee; attention); §8 conclusion (interactions not addressed); Appendix A proof of Theorem 1; Appendix B counterexamples (Figure 7: IG 1.5/−0.5 for both f and g; DeepLift and LRP 1.5/−0.5 for f but 2/−1 for g). Figures seen only as captions. |
| `kindermans-unreliability-2017-scoped-017` | P.-J. Kindermans, S. Hooker, J. Adebayo, M. Alber, K. T. Schütt, S. Dähne, D. Erhan, B. Kim, "The (Un)reliability of saliency methods", arXiv:1711.00867v1 (2 Nov 2017). Read main text pp. 1–10: abstract, §1, §2 (constant shift absorbed by first-layer bias: b2 = b1 − wᵀm2, identical weights otherwise and identical predictions; MNIST [0,1] vs [−1,0], 98.3% accuracy), §3.1–3.2 (gradients and signal methods input invariant), §3.3 (gradient × input not invariant; IG with zero reference not invariant, with black image min(x) reference invariant for the constant shift; checkered-box shift breaks all IG references; DTD/LRP/PA), §3.4 (SmoothGrad inherits the underlying method's invariance), §4 (reference choice; hand-drawn cat shift, clipped to [−.3, .3], makes all methods but PA show the cat). NOT read: the rest of p. 10 onward (conclusion details, references, appendix). |
| `adebayo-sanity-checks-2018-scoped-017` | (row shared with `saliency-maps`, identical) J. Adebayo et al., "Sanity Checks for Saliency Maps", NeurIPS 2018, arXiv:1810.03292v3. For this topic: p. 3 §2 (IG definition, "addresses gradient saturation"), p. 5 §3.1 (IG and gradient ⊙ input stay visually similar under cascading randomization; signed rank correlation drops to near zero), p. 7 §4 (IG masks on shuffled-label models still show input structure), pp. 8–9 §5.2–5.3 (input dominates input-gradient products; linear model). Full reading in saliency-maps facts. |
| `smilkov-smoothgrad-2017-scoped-017` | (row shared with `saliency-maps`, identical) D. Smilkov et al., "SmoothGrad", arXiv:1706.03825v1. For this topic: p. 2 §2.1 (saturation: strong global effect, small local derivative; LRP, DeepLift and IG estimate global importance), p. 4 §3.1 (multiplying by the input: zero-valued pixels never show), p. 5 §3.4 (SmoothGrad applied on top of IG improves visual coherence). |

Not read: Friedman 2004 (cited by Sundararajan for Proposition 2); Aumann & Shapley 1974; Shapley & Shubik 1971; Lundberg & Lee 2016/2017; Shrikumar et al. (DeepLift); Bach/Binder et al. (LRP); Montavon et al. (DTD); later IG variants (blur IG, guided IG, expected gradients); Captum or other library docs.

## Key claims

Abbreviations: SU = Sundararajan et al. (page); KI = Kindermans et al. (page); AD = Adebayo et al. (page); SG = Smilkov et al. (page).

**Setting and axioms**
1. SU: an attribution of the prediction F(x) relative to a baseline x′ is a vector (a1, …, an) giving each input feature's contribution. [SU p. 1 Definition 1]
2. SU: the baseline models "absence" of a cause; for most networks a natural baseline exists where the prediction is neutral, e.g. the black image for object recognition. [SU pp. 1–2 Remark 1]
3. SU: the paper took an axiomatic approach because attribution methods are hard to evaluate empirically: errors of the model, of the data perturbation and of the method are hard to tell apart. [SU p. 1; §4 p. 3]
4. SU Sensitivity(a): if an input and a baseline differ in one feature and have different predictions, that feature must get non-zero attribution. [SU p. 2 §2.1]
5. SU: gradients violate Sensitivity(a): for f(x) = 1 − ReLU(1 − x) with baseline 0 and input 2, f goes from 0 to 1 but the gradient at 2 is 0, because f is flat for x ≥ 1. [SU p. 2]
6. SU: DeConvNets and Guided back-propagation also violate Sensitivity(a) (they pass signal through a ReLU only if it is on). [SU p. 2; Appendix B p. 11]
7. SU Implementation Invariance: two networks with equal outputs for all inputs (functionally equivalent) must get identical attributions; gradients satisfy it because of the chain rule; DeepLift and LRP use discrete gradients, for which the chain rule fails, and break it. [SU pp. 2–3 §2.2]
8. SU Appendix B: for the equivalent networks f = ReLU(ReLU(x1) − 1 − ReLU(x2)) and g = ReLU(ReLU(x1 − 1) − ReLU(x2)) at x = (3, 1), reference 0, IG gives (1.5, −0.5) for both; DeepLift and LRP give (1.5, −0.5) for f but (2, −1) for g. [SU p. 10–11 Fig. 7]

**Method**
9. SU Eq. 1: IG_i(x) = (x_i − x′_i) × ∫₀¹ ∂F(x′ + α(x − x′))/∂x_i dα, the path integral of the gradients along the straight line from x′ to x. [SU p. 3]
10. SU Proposition 1 (completeness): if F is differentiable almost everywhere, the IG attributions sum to F(x) − F(x′); networks built from sigmoids, ReLUs and pooling satisfy the condition. [SU p. 3, footnote 1]
11. SU: completeness implies Sensitivity(a); IG satisfies Implementation Invariance because it uses only gradients of the function. [SU p. 3 Remark 2]
12. SU: if the baseline score is near 0 (true for the black image), the attributions can be read as distributing the output itself over the features. [SU p. 3]
13. SU path methods (Eq. 2): integrate gradients along any smooth path γ from x′ to x; all satisfy Implementation Invariance, Completeness and Sensitivity(a). [SU p. 4 Remark 3]
14. SU Proposition 2 (as cited from Friedman 2004, Theorem 1): path methods are the only methods that always satisfy Implementation Invariance, Sensitivity(b) (dummy: no dependence ⇒ zero attribution), Linearity and Completeness. [SU p. 4]
15. SU Theorem 1: IG is the unique path method that is symmetry-preserving (symmetric variables with equal input and baseline values get equal attribution). [SU p. 5; proof Appendix A p. 10]
16. SU Remark 4: IG corresponds to the Aumann–Shapley cost-sharing method. [SU p. 4]
17. SU Remark 5: averaging over n! extremal paths gives the Shapley–Shubik method (used by Lundberg & Lee and Datta et al.); for min(x1, x2) with baseline (0, 0) and input (1, 3), IG gives all credit to x1 while Shapley–Shubik gives 1/2 each; the authors call preferring either "somewhat subjective". Shapley–Shubik needs many network calls (n calls per path; n! paths), IG 20 to 300. [SU p. 5]

**Baselines**
18. SU: choose a baseline with near-zero score and one that conveys complete absence of signal; an adversarially constructed zero-score image would leak its artefacts into attributions; black image for images (noise images also qualify; black may give cleaner "edge" pictures), all-zero embedding for text. [SU p. 5 §5]
19. KI: a constant shift of the input absorbed by the first-layer bias leaves the network's predictions and gradients unchanged. [KI pp. 2–3 §2]
20. KI: IG with a zero-vector reference is not invariant to such a shift; IG with a black-image reference (minimum pixel value, computed after the shift) is invariant to it; a checkered-box shift breaks all IG references tried. [KI pp. 5–7 §3.3.2]
21. KI: the reference point is a hyper-parameter not fixed by the method and determines all subsequent attribution; with a hand-drawn cat shift (clipped to [−0.3, 0.3]) all methods except PatternAttribution show the cat in the attribution of an MNIST digit. [KI pp. 5, 9–10 §4]
22. KI: SmoothGrad inherits the invariance properties of the method it wraps. [KI p. 9 §3.4]

**Computation**
23. SU Eq. 3: approximate the integral by a Riemann sum with m steps, gradients at x′ + (k/m)(x − x′), k = 1…m; 20–300 steps were enough in practice (within 5%); check that attributions approximately add up to F(x) − F(x′) and increase m if not. [SU pp. 5–6 §5]
24. SU: the translation model needed 100–1000 steps because it is highly nonlinear. [SU p. 7 §6.4]

**Limits and context**
25. SU: the paper does not address interactions between input features or the network's logic. [SU p. 8 §8]
26. AD: in cascading randomization IG maps stay visually similar to the original (structure of the bird), though the signed rank correlation drops to near zero; on shuffled-label models IG still shows input structure, so an analyst could mistake it for a legitimate explanation. [AD pp. 5, 7]
27. AD: methods approximating input × gradient mostly return the input when gradients are noisy. [AD pp. 8–9 §5.2]
28. SG: SmoothGrad applied on top of IG improved visual coherence in their qualitative study. [SG p. 5 §3.4]
29. SU: in the chemistry application, completeness let them say bonded atom-pairs contribute 46% of the prediction score and all other pairs −3%. [SU p. 7 §6.5]

## Equations (identical in both languages)

1. $$\mathrm{IG}_i(x)=(x_i-x'_i)\int_{0}^{1}\frac{\partial F\big(x'+\alpha(x-x')\big)}{\partial x_i}\,d\alpha$$
   Reading: average the i-th partial derivative over the straight line from the baseline x′ to x, then multiply by how far feature i moved.
2. $$\sum_{i=1}^{n}\mathrm{IG}_i(x)=F(x)-F(x')$$
   Reading: completeness — the credits add up exactly to the change in output between baseline and input.
3. $$\mathrm{IG}^{\text{approx}}_i(x)=(x_i-x'_i)\,\frac{1}{m}\sum_{k=1}^{m}\frac{\partial F\big(x'+\tfrac{k}{m}(x-x')\big)}{\partial x_i}$$
   Reading: the Riemann sum with m steps used in practice (right endpoints, as in the paper).
4. $$\mathrm{PathIG}^{\gamma}_i(x)=\int_{0}^{1}\frac{\partial F(\gamma(\alpha))}{\partial \gamma_i}\,\frac{d\gamma_i(\alpha)}{d\alpha}\,d\alpha$$
   Reading: the same idea along any path γ from x′ (α = 0) to x (α = 1); IG is the straight-line case γ(α) = x′ + α(x − x′).

## Worked example (`example.py`, output in `example.stdout.txt`)

Original, numpy only, deterministic, < 0.5 s. Hand-built network (weights set by hand, not trained): inputs x1, x2, x3; hidden h1 = tanh(3 x1), h2 = tanh(x2 − x3); output F = sigmoid(2 h1 + h2 − 1). Hand-written gradient (chain rule). Input x = (2, 0.5, 0.2).

- Part 1: F(x) = **0.7844**, F(0) = **0.2689**, difference **0.5154**. Gradient at x: (**0** [x1 entry **2.5e-05**], **0.1548**, **−0.1548**); gradient × input (**0**, **0.0774**, **−0.031**); IG with zero baseline (midpoint rule, m = 300) (**0.4589**, **0.0943**, **−0.0377**), sum **0.5154**; x1's share of IG **0.890**.
- Part 2: completeness error vs m, right-endpoint rule (paper's Eq. 3): m = 1 **0.46894 (90.98%)**, 2 **0.45436 (88.15%)**, 5 **0.28462 (55.22%)**, 10 **0.13148 (25.51%)**, 20 **0.06223 (12.07%)**, 50 **0.02418 (4.69%)**, 100 **0.01197 (2.32%)**, 300 **0.00397 (0.77%)**. Midpoint rule: **0.439788, 0.234764, 0.021664, 0.007025, 0.001489, 0.000231, 0.000057, 0.000006**.
- Part 3 (midpoint, m = 300): baseline (0, 0, 0): F(base) 0.2689, IG (0.4589, 0.0943, −0.0377), sum 0.5154. Baseline (2, 0, 0): F(base) **0.7311**, IG (**0**, **0.0889**, **−0.0355**), sum **0.0533**. Baseline (1, 0.25, 0.25): F(base) **0.7291**, IG (**0.0019**, **0.0445**, **0.0089**), sum **0.0553**. Each sum equals F(x) − F(base).
- Part 4: f(x) = 1 − ReLU(1 − x): f(2) − f(0) = **1.0**, gradient at 2 = **0.0**, IG = **1.000**.
- Part 5: Appendix-B networks f and g at (3, 1): IG (**1.5**, **−0.5**) for both.
- Part 6: min(x1, x2), baseline (0, 0), input (1, 3): IG (**1**, **0**); Shapley values (**0.5**, **0.5**).

Readings: x1 drives most of the change (0.89 of IG) but its gradient is 2.5 × 10⁻⁵ because h1 = tanh(6) is saturated; gradient × input inherits the zero. The right-endpoint sum skips the steep region near the baseline (h1 changes fastest for small α), so with m = 20 it is still 12% off; it gets within 5% at m = 50. The midpoint rule is more accurate here (own choice, not from the paper). The baseline decides the question being asked: relative to (2, 0, 0) x1 did not move and gets 0; relative to (1, 0.25, 0.25) it gets 0.0019, because tanh(3) is already near saturation.

## Exercises (with worked answers)

1. **Understanding.** Why does IG need a baseline, while a plain gradient does not?
   *Answer:* A gradient is a local slope at one point. IG answers "how did the output get from F(x′) to F(x)?", which needs a starting point; the paper models absence of a cause with the baseline (SU Remark 1). Without stating the baseline, an IG map is not interpretable (Part 3).
2. **Hand calculation.** F(x1, x2) = x1 x2, input (2, 3), baseline (0, 0). (a) Compute IG exactly. (b) Check completeness. (c) Compute gradient × input. (d) Compute the right-endpoint Riemann sum with m = 2 and its completeness error.
   *Answer:* (a) On the path (2α, 3α): ∂F/∂x1 = x2 = 3α, so IG1 = 2∫₀¹ 3α dα = 3; ∂F/∂x2 = 2α, IG2 = 3∫₀¹ 2α dα = 3. (b) 3 + 3 = 6 = F(2, 3) − F(0, 0). (c) gradient (3, 2) times input (2, 3) = (6, 6), sum 12 ≠ 6. (d) α = 0.5, 1: mean of 3α = 2.25, IG1 ≈ 4.5; mean of 2α = 1.5, IG2 ≈ 4.5; sum 9, error 3 (50%).
3. **Boundary / counterexample.** "IG satisfies completeness and the axioms, so its map shows how the network reasons." Give two reasons this does not follow.
   *Answer:* (i) The result depends on the baseline: in Part 3 x1's credit goes from 0.4589 to 0.0019 when the baseline changes, and Kindermans et al. show a constant input shift can change IG with a zero reference while the model is unchanged. (ii) Axioms rule out method artefacts, not model or data artefacts, and IG says nothing about feature interactions (SU §8). Adebayo et al. found IG maps from random-weight networks still look like the input.
4. **Evidence judgment.** A report says: "we used IG with 10 steps; attributions sum to 0.61 while F(x) − F(x′) = 0.80." What do you conclude?
   *Answer:* The completeness check fails by about 24% (0.19/0.80), so the Riemann sum is too coarse; the paper recommends increasing m until the sum is close (20–300 steps usually within 5%; 100–1000 for a highly nonlinear model). In Part 2 the right-endpoint rule needed m = 50 to get under 5%.
5. **Transfer / method choice.** For min(x1, x2) at input (1, 3), baseline (0, 0): IG gives (1, 0), Shapley values give (0.5, 0.5). Which would you use to explain (a) "which input is binding right now", (b) "a fair split of credit over all orders of switching features on"?
   *Answer:* (a) IG: along the straight path x1 is always the smaller one, so only x1 moves the output. (b) Shapley values (see `shap`): they average over the orders, crediting x2 for the coalitions where it is the binding one. The paper calls the choice "somewhat subjective"; Shapley values also cost many more model calls.

## Chinese terminology

| English | Chinese | note |
|---|---|---|
| integrated gradients | 积分梯度 | catalogue |
| attribution | 归因 | |
| baseline / reference point | 基线 / 参考点 | shap uses 基线 |
| axiom | 公理 | |
| sensitivity | 敏感性 | |
| implementation invariance | 实现不变性 | |
| functionally equivalent | 函数等价 | |
| completeness | 完备性 | |
| dummy / linearity / symmetry-preserving | 哑元（虚拟参与者） / 线性性 / 保持对称性 | |
| path method / path integral | 路径方法 / 路径积分 | |
| straight-line path | 直线路径 | |
| Riemann sum / steps | 黎曼和 / 步数 | |
| right-endpoint / midpoint rule | 右端点法 / 中点法 | |
| fundamental theorem of calculus | 微积分基本定理 | |
| saturation | 饱和 | |
| discrete gradient | 离散梯度 | |
| cost sharing | 成本分摊 | |
| Aumann–Shapley / Shapley–Shubik | Aumann–Shapley / Shapley–Shubik | |
| input invariance | 输入不变性 | |
| constant shift | 常数平移 | |
| gradient × input | 梯度乘输入 | |
| embedding | 嵌入 | |

## Pitfalls for the writer

- The paper's "20 to 300 steps … within 5%" is their practical observation for their models, not a guarantee; our toy needed 50 steps with the right-endpoint rule.
- Proposition 2 is cited from Friedman (2004), not proved in the paper and not read by us; say "the paper cites a theorem of Friedman".
- Kindermans' "black image" reference means the minimum pixel value after the shift; their result is about one specific transformation. Also their §2.1 text calls Network 1 both a CNN and an MLP; avoid architecture details.
- Adebayo et al. do not say IG fails their tests outright; they report visual similarity from input structure and a sign change. Their §5.3 linear-model formula contains a stray /2 (IG of a linear model is (x − x̄) ⊙ w); do not repeat it.
- The midpoint rule in the example is our own choice; the paper's Eq. 3 uses right endpoints.
- IG's credit for x1 with baseline (0,0,0) is the toy's number; "0.89 of the change" is for this hand-built network only.
- Shapley relation: keep to Remarks 4–5; do not explain SHAP estimators (that is `shap`).
