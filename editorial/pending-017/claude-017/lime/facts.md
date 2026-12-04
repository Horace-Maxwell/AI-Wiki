# lime — fact sheet (batch 017)

## Scope

**This article answers:** what LIME (Local Interpretable Model-agnostic Explanations, Ribeiro, Singh & Guestrin 2016) does: explain one prediction of any black-box model by sampling points around the instance, weighting them with a proximity kernel, and fitting a small (sparse) linear model to the black box's outputs on those points; the interpretable representation (word presence, super-pixels, tabular features); the objective ξ(x) = argmin L + Ω and the K-LASSO approximation; SP-LIME (submodular pick) for choosing a few representative explanations; and the failure modes: no principled kernel width, explanations that change with the width and with the random seed, tabular sampling that ignores feature correlation and produces off-manifold points, and adversarial "scaffolding" that hides a biased model from LIME (Slack et al. 2020).

**Neighbouring topics (catalogue IDs):**
- `shap` (batch 017, unpublished; sibling folder) — Shapley values and KernelSHAP; LIME is mentioned only as the regression framework KernelSHAP re-weights, and Lundberg & Lee's point that LIME's heuristic kernel does not give Shapley values. Detail belongs there.
- `interpretable-models`, `feature-importance`, `permutation-importance`, `partial-dependence` (batch 017, unpublished) — global or intrinsically interpretable methods; inline code only.
- `integrated-gradients`, `saliency-maps` (unpublished) — gradient-based local attributions; inline code only.
- Published and linkable: `linear-regression`, `ridge-regression`, `lasso`, `text-classification`, `image-classification`, `decision-trees`, `random-forests`.

## Kind and level

`concept`, level `intermediate` (same vocabulary as `src/data/topic-guides.json`).

## Sources actually read (2026-12-03)

| ID | What was read |
|---|---|
| `ribeiro-lime-kdd-2016-scoped-017` | M. T. Ribeiro, S. Singh, C. Guestrin, "Why Should I Trust You?": Explaining the Predictions of Any Classifier, KDD 2016 (DOI 10.1145/2939672.2939778); arXiv 1602.04938v3 (9 Aug 2016), 10-page PDF, read as extracted text. Read: abstract and §1 (p. 1); §2 incl. "Desired characteristics for explainers" (pp. 1–2); §3.1–3.4 incl. Eq. (1)–(2), Algorithm 1, K-LASSO, timing, drawbacks (pp. 3–4); §3.5 Example 1 and §3.6 Example 2 (pp. 4–5); §4 SP incl. Eqs. (3)–(4), Algorithm 2, 1−1/e (pp. 5–6); §5.1–5.2 setup and faithfulness recall (pp. 6–7); §6.2–6.4 human-subject experiments incl. Table 2 (pp. 7–9). Skimmed only: §5.3–5.4 (Table 1, Fig. 8). Not read: §7 related work, §8 conclusion in detail, references. |
| `slack-fooling-lime-shap-2020-scoped-017` | D. Slack, S. Hilgard, E. Jia, S. Singh, H. Lakkaraju, "Fooling LIME and SHAP: Adversarial Attacks on Post hoc Explanation Methods", AIES '20 (DOI 10.1145/3375627.3375830); arXiv 1911.02508v2 (3 Feb 2020), 7-page PDF, extracted text. Read the whole body: abstract, §1, §2 (background, framework, Fig. 1 PCA, scaffold e(x), OOD detector) pp. 1–3, §3 experiments (datasets Table 1, setup, effectiveness, OOD-accuracy Fig. 5, hyperparameter robustness, example explanations Table 2) pp. 3–6, §4 related work, §5 conclusion pp. 6–7. Figures were not inspected as images (only captions and text). |
| `lundberg-lee-shap-2017-scoped-017` | S. M. Lundberg, S.-I. Lee, "A Unified Approach to Interpreting Model Predictions", NIPS 2017; arXiv 1705.07874v2 (25 Nov 2017), extracted text. For this topic: §2 and §2.1 (LIME as an additive feature attribution method, Eq. (2), p. 2), §4.1 "Kernel SHAP (Linear LIME + Shapley values)" (LIME's heuristic choices do not recover Shapley values, pp. 5–6), §5.1 and Fig. 3 caption (p. 8). The rest is read for `shap`. Supplementary material not read. |
| `molnar-iml-3rd-2025-scoped-017` | (existing batch-017 row shared with `interpretable-models` and `feature-importance`; reused unchanged.) C. Molnar, *Interpretable Machine Learning*, 3rd ed., web version, read 2026-12-03. For this topic: ch. 14 "LIME" in full (recipe, Lasso/K selection, "LIME for tabular data" incl. sampling from the training data's centre, the exponential kernel and 0.75·sqrt(columns) width in the Python implementation, Fig. 14.2 caption on kernel width; text and image sections; "Strengths"; "Limitations": neighbourhood unsolved, Gaussian sampling ignores correlation, complexity fixed in advance, instability citing Alvarez-Melis & Jaakkola 2018, manipulation citing Slack et al. 2020). Not read for this topic: other chapters. |

Not read (cite only as reported, if at all): Alvarez-Melis & Jaakkola 2018 (instability; reported by Molnar), the `lime` Python package source (its default kernel width is reported by Molnar and by Slack et al.), Mittelstadt et al. and Rudin (reported by Slack et al.), Efron et al. regularization path [9] and Nemhauser et al. [15] (cited by Ribeiro for LARS path and the 1−1/e bound).

## Key claims

1. LIME stands for Local Interpretable Model-agnostic Explanations; its goal is an interpretable model, over an interpretable representation, that is locally faithful to the classifier. [R §3, p. 3]
2. By "explaining a prediction" the authors mean textual or visual artifacts giving qualitative understanding of how an instance's components (words, image patches) relate to the prediction. [R §2, p. 1]
3. Desired properties: interpretable (to the given user; hundreds of contributing features are not), locally faithful (behaves like the model near the instance; local fidelity does not imply global fidelity and vice versa), and model-agnostic; plus a global view of the model. [R §2 "Desired characteristics", p. 2]
4. The interpretable representation may differ from the model's features: for text a binary word-presence vector, for images a binary vector of super-pixels kept or greyed out; x ∈ R^d is the original instance and x′ ∈ {0,1}^d′ its interpretable version. [R §3.1, p. 3]
5. An explanation is a model g from a class G of interpretable models (linear models, trees, rule lists) acting on {0,1}^d′; Ω(g) measures complexity (tree depth, number of non-zero weights); π_x(z) measures proximity of z to x; L(f, g, π_x) measures how unfaithful g is to f in that locality; ξ(x) = argmin_{g∈G} L(f, g, π_x) + Ω(g). [R §3.2, Eq. (1), p. 3]
6. For classification f(x) is the probability (or indicator) of one class; with several classes each class is explained separately. [R §3.2 and footnote 1, p. 3]
7. L is approximated by sampling: draw non-zero elements of x′ uniformly at random (the number of draws also uniform), map each perturbed z′ back to the original representation z, and label it with f(z); samples are weighted by π_x, so nearby samples count more than far ones. [R §3.3, p. 3]
8. The paper's concrete instance: G = linear models g(z′) = w_g·z′, π_x(z) = exp(−D(x,z)²/σ²) with distance D (cosine for text, L2 for images) and width σ, and L the π_x-weighted squared error. [R §3.4, Eq. (2), pp. 3–4]
9. Complexity is controlled by a limit K on non-zero weights, Ω(g) = ∞·1[‖w_g‖₀ > K]; since this makes Eq. (1) intractable, Algorithm 1 approximates it with "K-LASSO": choose K features along the Lasso regularization path, then fit their weights by least squares. [R §3.4, Algorithm 1, p. 4]
10. Cost depends on the time to evaluate f and the number of samples N, not on dataset size: a 1000-tree random forest with N = 5000 took under 3 s on a laptop; one Inception image explanation took about 10 minutes. [R §3.4, p. 4]
11. The authors list drawbacks: some behaviour cannot be expressed in the chosen representation (a model that calls sepia images "retro" cannot be explained by super-pixel presence), and if the model is highly non-linear even near the instance a sparse linear g may not be faithful; faithfulness can be estimated on the sample Z and shown to the user. [R §3.4, p. 4]
12. Example: an RBF-kernel SVM separating "Christianity" from "Atheism" posts reached 94% held-out accuracy, but LIME showed it relied on header words such as "Posting", "Host", "Re"; "Posting" appeared in 22% of training examples, 99% of them Atheism. [R §3.5, p. 4]
13. SP-LIME: given a budget B of explanations a user will look at, build the n×d′ explanation matrix W with W_ij = |w_{g_i j}|, a global importance I_j (for text I_j = sqrt(Σ_i W_ij)), and the coverage c(V, W, I) = Σ_j 1[∃ i∈V: W_ij > 0] I_j; pick the set V with |V| ≤ B of highest coverage. [R §4, Eqs. (3)–(4), pp. 5–6]
14. Maximizing this weighted coverage is NP-hard; a greedy algorithm adding the instance with the largest marginal coverage gain has a 1−1/e approximation guarantee (submodularity), which the authors call submodular pick (Algorithm 2). [R §4, p. 6]
15. In simulated tests with sparse logistic regression and decision trees that use at most 10 features per instance, LIME recovered over 90% of the truly used features on both datasets (books, DVDs). [R §5.2, Figs. 6–7, pp. 6–7]
16. In a deliberately bad husky-vs-wolf classifier (wolves always on snow), 27 graduate students who had taken a graduate ML course were shown predictions before and after LIME explanations: 10 of 27 trusted the model before and 3 of 27 after; 12 of 27 named snow as a possible feature before and 25 of 27 after. [R §6.4, Table 2, pp. 8–9]
17. Molnar: tabular LIME (in the current R and Python implementations) creates samples by perturbing each feature from a normal distribution with the feature's mean and standard deviation, so samples come from the centre of the training data rather than around the instance. [M ch. 14 "LIME for tabular data"]
18. Molnar: the Python implementation uses an exponential smoothing kernel on normalized data with width 0.75 times the square root of the number of columns; there is no good way to choose kernel or width, and in some cases changing the width reverses the explanation. [M ch. 14 "LIME for tabular data", Fig. 14.2] Slack et al. report the same default width 0.75·sqrt(M). [S §3, p. 6]
19. Molnar calls the choice of neighbourhood for tabular data an unsolved problem, notes that Gaussian sampling ignores feature correlation and can produce unlikely points, and reports instability: explanations of two very close points varied greatly in a simulation by Alvarez-Melis & Jaakkola (2018), and repeated sampling can give different explanations. [M ch. 14 "Limitations"]
20. Slack et al.: LIME and SHAP rely on perturbations that can be off-manifold; in a PCA of COMPAS, LIME-style perturbations lie visibly apart from real instances, so telling perturbed from real points is easy. [S §2.2 "Intuition", Fig. 1, pp. 2–3]
21. Slack et al.'s scaffold: e(x) = f(x) if x comes from the data distribution, ψ(x) otherwise, with f biased and ψ innocuous; an out-of-distribution detector (a 100-tree random forest) is trained to separate real points from perturbations. [S §2.2, pp. 3–4]
22. In their experiments f used only race (COMPAS, Communities & Crime) or gender (German credit); with ψ using one uncorrelated feature, LIME's top feature moved from the sensitive one to the innocuous one in 100% of held-out points for COMPAS and CC and 91% for German, while the LIME scaffolds matched f on 100% of held-out real inputs. [S §3, pp. 4–5]
23. The attack on LIME stayed equally effective when the test-time kernel width varied between 0.15·sqrt(M) and 0.95·sqrt(M) and with L1 instead of L2 distance; LIME needed a more accurate OOD detector than SHAP but was very vulnerable once its F1 exceeded about 0.8; the authors conclude LIME is more vulnerable than SHAP and that such methods are not sufficient to ascertain discriminatory behaviour. [S §3 "Robustness to hyperparameters", Fig. 5, §5, p. 6]
24. Lundberg & Lee: LIME's local linear model is an additive feature attribution method; with its heuristically chosen loss, kernel and regularizer, its solution does not recover Shapley values, so local accuracy and/or consistency can be violated; KernelSHAP keeps LIME's regression but uses a specific kernel. [LL §2.1, p. 2; §4.1, p. 5] Their Fig. 3 shows LIME estimates differing markedly from SHAP values on decision-tree models. [LL §5.1, p. 8]

## Equations

Symbols: f black-box model; x instance; z a perturbed sample, z′ its interpretable (binary or standardized) version; g explanation model in class G; π_x proximity kernel; D a distance; σ kernel width; Ω complexity; w_g weights of g; W explanation matrix; I_j global importance; V picked set.

$$\xi(x)=\arg\min_{g\in G}\ \mathcal{L}(f,g,\pi_x)+\Omega(g)$$

$$\pi_x(z)=\exp\!\left(-\frac{D(x,z)^2}{\sigma^2}\right)$$

$$\mathcal{L}(f,g,\pi_x)=\sum_{z,z'\in Z}\pi_x(z)\,\big(f(z)-g(z')\big)^2,\qquad g(z')=w_g\cdot z'$$

$$c(V,W,I)=\sum_{j=1}^{d'}\mathbb{1}\big[\exists\, i\in V: W_{ij}>0\big]\,I_j,\qquad I_j=\sqrt{\textstyle\sum_{i=1}^{n}W_{ij}}$$

## Worked example (example.py, numpy only, < 1 s)

Synthetic black box f(x) = 2 sin(1.5 x1) + x2² + 0.5 x3; training data 2000 × 3 standard normals (seed 2016). Tabular LIME implemented by hand: each feature sampled from N(training mean, training SD) (as Molnar describes), standardized distance to x0, kernel exp(−d²/σ²) (Ribeiro's form; the `lime` package's exact formula was NOT checked), weighted ridge with λ = 0.01 on standardized features (our simplification instead of K-LASSO; all three features kept). Coefficients are per training SD. Instance x0 = (1, 1, 0.5), f(x0) = 3.245.

Printed numbers to quote:
- True local slopes at x0 (gradient × SD): x1 +0.212, x2 +2.011, x3 +0.493.
- Part 1 (n = 5000, seed 1): width 0.25 → x1 +0.390, x2 +1.926, x3 +0.501, weighted R² 0.947, effective samples 27.1; width 1.30 (= 0.75·sqrt(3), the default-style width) → x1 +1.296, x2 +1.096, x3 +0.490, R² 0.593, eff. 1892.2; width 3.00 → x1 +1.182, x2 +0.321, x3 +0.470, R² 0.394, eff. 4453.8. Reading: narrow kernel ≈ local slope (x2 dominant); default and wide kernels rank x1 first and shrink x2 toward its global (symmetric, ≈ 0) linear trend. The explanation's ranking flips with σ.
- Part 2 (n = 1000, seeds 0–4): width 0.25 → x1 from +0.127 to +0.427, x2 from +1.280 to +1.829, rankings 231 213 213 231 213 (x2 always first, x1 and x3 swap); width 1.30 → x1 +1.161 to +1.355, x2 +0.989 to +1.224, ranking 123 every time. Reading: narrow = local but noisy (few effective samples); wide = stable but describes a different, larger region. Stability is not faithfulness.
- Part 3 (scaffold, after Slack et al.): real data with x3 = x1 + N(0, 0.05²); biased model 1[x1 > 0]; innocuous ψ = 1[x2 > 0]; in-distribution check |x3 − x1| < 0.2. Scaffold agrees with biased model on 100.0% of real data; only 11.2% of LIME samples pass the check. Over 50 real test points, top LIME feature: biased model x1 in 50/50; scaffold x1 in 1/50, x2 in 49/50. First test point (−0.15, −0.29, −0.12): biased coefficients x1 +0.579, x2 +0.020, x3 +0.000; scaffold x1 +0.064, x2 +0.482, x3 +0.046.

## Exercises (with answers)

1. (Understanding) What does the kernel width σ control, and why can no single σ be called correct? — σ sets how fast weights fall with distance, i.e. what "local" means. Small σ: fit reflects the model's slope right at x but rests on few effective samples (27.1 of 5000 in Part 1) and varies between seeds; large σ: many samples, stable, but describes the average trend over a big region (x2's coefficient falls from +1.926 to +0.321 although its slope at x0 is +2.011). Ribeiro et al. give no rule; Molnar says there is no good way to choose it.
2. (Hand calculation) (i) With π = exp(−d²/σ²), compute the weight of a sample at standardized distance 0.5 for σ = 0.25 and σ = 1.30. (ii) SP-LIME with W rows i1 = (1,1,0,0), i2 = (0,1,1,0), i3 = (0,1,1,0), i4 = (0,0,0,4), I_j = sqrt(column sum), budget B = 2: which instances are picked and what is the coverage? — (i) exp(−0.25/0.0625) = exp(−4) ≈ 0.018; exp(−0.25/1.69) = exp(−0.148) ≈ 0.862. (ii) Column sums 1, 3, 2, 4 → I = (1, 1.732, 1.414, 2). Single coverages: i1 2.732, i2 3.146, i3 3.146, i4 2 → pick i2 (first of the tie). Gains next: i1 +1 (f1), i3 +0, i4 +2 (f4) → pick i4. V = {i2, i4}, coverage 1.732 + 1.414 + 2 = 5.146; feature f1 is never shown.
3. (Boundary/counterexample) "LIME gives race almost no weight for every applicant we checked, so the model does not use race." — Not valid. LIME only sees the model on its perturbed samples. Slack et al. built scaffolds that match a race-only model on 100% of real held-out inputs yet push race out of LIME's top feature for 100% (COMPAS, CC) or 91% (German) of points; in Part 3 the scaffold equals the biased model on all real data while LIME ranks x1 first for only 1 of 50 points. A low LIME weight is not evidence of non-use; checking predictions on real data (e.g. flipping the attribute in real records) is needed.
4. (Transfer/method choice) A text classifier uses sentence embeddings; a reviewer wants to know which words drove one prediction. Is LIME suitable, and what should be reported? — LIME's advantage is that the explanation's features (word presence) can differ from the model's (embeddings) (R §3.1; M ch. 14). Report the kernel and width, K, the number of samples, the local fidelity (weighted R² on the sample), and whether the top words survive several seeds and widths. If the claim must be additive and sum to the prediction, KernelSHAP (see `shap`) is the alternative; if the model is a small interpretable one, inspect it directly.
5. (Evidence judgment) In Part 2 the default width gives ranking 123 in all five seeds. Does this stability show the explanation is right? — No. It is stable because thousands of samples get sizeable weight, but it describes a large region: the slope of x2 at x0 is +2.011, while the default-width coefficient is about +1.0–1.2 and x1 (local slope +0.212) is ranked first. Stability and local fidelity are different properties; weighted R² 0.593 already hints that a line fits poorly at that scale.

## Chinese terminology

| English | 中文 | note |
|---|---|---|
| LIME (Local Interpretable Model-agnostic Explanations) | LIME（局部可解释的模型无关解释） | keep LIME |
| local surrogate model | 局部代理模型 | 代理模型 used in bayesian-optimization |
| black-box model | 黑箱模型 | |
| interpretable representation | 可解释表示 | |
| perturbation / perturbed sample | 扰动 / 扰动样本 | |
| proximity kernel / kernel width | 邻近度核 / 核宽度 | |
| local fidelity | 局部保真度 | |
| model-agnostic | 模型无关 | |
| super-pixel | 超像素 | |
| explanation matrix | 解释矩阵 | |
| submodular pick (SP-LIME) | 子模挑选（SP-LIME） | |
| coverage | 覆盖度 | |
| budget | 预算 | |
| effective sample size | 有效样本量 | |
| weighted ridge regression | 加权岭回归 | |
| post-hoc explanation | 事后解释 | as in interpretable-models |
| scaffolding / adversarial classifier | 脚手架 / 对抗分类器 | |
| out-of-distribution (OOD) | 分布外 | |
| additive feature attribution | 加性特征归因 | |

## Pitfalls for the writer

- Ribeiro's general sampling (switching off non-zero components of x′) is the text/image form. The tabular "sample each feature from N(mean, SD)" is what Molnar describes for the current implementations; do not attribute it to the 2016 paper.
- The 0.75·sqrt(M) default width is reported by Molnar and Slack et al. from the `lime` package; we did not read the package code. Do not state the package's exact kernel formula; our code uses Ribeiro's exp(−D²/σ²).
- The example uses weighted ridge on all features, not K-LASSO. Say so.
- Alvarez-Melis & Jaakkola 2018 was not read; cite the instability result only "as reported by Molnar".
- Slack et al.'s 100%/91% are for one-feature ψ and LIME; SHAP numbers differ (belong in `shap`). Their attack did not change the model on real data, so it is about hiding behaviour from explainers, not about LIME being "wrong" on the model's real inputs.
- The husky study had 27 participants; don't generalise it.
- Our numbers come from one synthetic function; they illustrate, they do not measure LIME in general.
