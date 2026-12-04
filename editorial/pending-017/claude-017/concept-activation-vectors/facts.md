# concept-activation-vectors — fact sheet (batch 017)

## Scope

**This article answers:** what a concept activation vector (CAV) is and how TCAV (Testing with CAVs, Kim et al. 2018) uses it: define a concept by a set of example inputs; collect a layer's activations for the concept set and for random counterexamples; fit a linear classifier; take the normal to its decision boundary as the CAV; measure the directional derivative of a class logit along the CAV (conceptual sensitivity); the TCAV score as the fraction of class inputs with a positive directional derivative; repeating the CAV training against many random sets and testing the scores for significance; relative CAVs; the paper's validation experiments and its limits (concept set choice, layer choice, sign-only score, spurious CAVs). Concept bottleneck models (Koh et al. 2020) are covered as the "train the concepts in" alternative, as far as read.

**Neighbouring topics (catalogue IDs):**
- `linear-probes` (published): linear classifiers on frozen activations; a CAV is the weight vector of such a probe used as a direction. Link.
- `saliency-maps`, `integrated-gradients` (batch 017, unpublished): per-input, per-pixel gradient attributions; TCAV contrasts itself with saliency. Inline code.
- `shap`, `lime`, `feature-importance`, `interpretable-models` (published): feature-level attribution and glass-box models. Link.
- `mechanistic-interpretability`, `activation-patching` (batch 017, unpublished): circuit-level analysis and causal interventions on activations. Inline code.
- Published and linkable: `logistic-regression`, `partial-derivatives`, `hypothesis-testing`, `multiple-testing`, `representation-geometry`, `sparse-autoencoders`, `disentanglement`.

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-03)

| ID | What was read |
|---|---|
| `kim-tcav-2018-scoped-017` | B. Kim, M. Wattenberg, J. Gilmer, C. Cai, J. Wexler, F. Viegas, R. Sayres, "Interpretability Beyond Feature Attribution: Quantitative Testing with Concept Activation Vectors (TCAV)", arXiv 1711.11279v5 (7 Jun 2018), 18-page PDF, pdftotext. Read the whole main text pp. 1–8: abstract, §1 (goals: accessibility, customization, plug-in readiness, global quantification), §2.1–2.3, §3.1–3.6 (Eqs. (1)–(2)), §4.1–4.4 incl. Figs. 1–10 captions, §5; appendix A (adversarial examples, p. 10). Not read: appendix figures B–D as images (captions only), references beyond a skim. Figures not inspected as images. The ICML 2018 venue is not stated on this arXiv PDF and was not checked. |
| `koh-concept-bottleneck-2020-scoped-017` | P. W. Koh, T. Nguyen, Y. S. Tang, S. Mussmann, E. Pierson, B. Kim, P. Liang, "Concept Bottleneck Models", ICML 2020 (PMLR 119, stated on PDF p. 1), arXiv 2007.04612v3 (29 Dec 2020), pdftotext. Read pp. 1–9: abstract, §1, §2 (related work incl. "Causal models" and "Post-hoc concept analysis"), §3 (setup, independent/sequential/joint, Table 1), §4.1–4.2 (Table 2, Fig. 2 caption), §5 (post-hoc linear probes vs bottleneck), §6.1–6.2 (test-time intervention), §7 (TravelingBirds, Table 3), opening of §8. Not read: rest of §8, appendices, references. |
| `tcav-repo-b922c44-scoped-017` | tensorflow/tcav GitHub repository at fixed commit b922c44bcc64c6bdddb8f661d732fa2145c99d95 (committed 2021-09-16). Read: `tcav/tcav.py` lines 30–110 (sign of directional derivative, TCAV score) and 139–190, 321–372 (constructor defaults, random experiments); `tcav/cav.py` lines 36–50 (default hparams), 150–217 (training with sklearn `SGDClassifier` or `LogisticRegression`, sign flip, CAV direction), 234–270 (held-out split 0.33, accuracy); `tcav/utils_plot.py` lines 20–125 (two-sample `ttest_ind` between concept and random-concept TCAV scores, default `min_p_val=0.05`). Not read: other files, notebooks, tests. |

Not read (cite only as reported by Kim et al. or Koh et al.): Alain & Bengio 2016 (there is an existing `linear-probes-2016-v1` row; not re-read here, so not cited), Bau et al. 2017 (Network Dissection), Adebayo et al. 2018, Kindermans et al. 2017, Ghorbani et al. 2017/2019, Stock & Cisse 2017, Krause et al. 2017, Melis & Jaakkola 2018 (SENN), Kumar et al. 2009 and Lampert et al. 2009.

## Key claims

1. Most models operate on low-level features (pixels) and internal activations that do not correspond to human concepts; Kim et al. frame an interpretation as a map g from the model's vector space E_m to a space of human concepts E_h, called a linear interpretability when g is linear. [K §1, p. 1]
2. In TCAV a concept is defined by a set of example inputs chosen by the user (e.g. images of striped textures), which need not be among the model's training data or labels. [K §1, p. 1; §3.1, p. 3]
3. A CAV for concept C at layer l is obtained by training a binary linear classifier to separate the layer-l activations f_l(x) of concept examples P_C from those of a negative set N (e.g. random images), and taking the vector normal to the decision boundary, v_C^l ∈ R^m. For convnets the layer is flattened to m = w × h × c activations. [K §3.2 and footnote 1, pp. 3–4; Fig. 1 caption, p. 2]
4. The authors justify a linear direction by prior work showing that linear combinations of neurons can encode meaningful information and that meaningful directions can be learned with simple linear classifiers (Alain & Bengio 2016; Bau et al. 2017, as reported). [K §2.3, p. 3]
5. Saliency maps use gradients of a class logit with respect to individual pixels; TCAV instead takes the derivative of the logit with respect to a move of the layer-l activations in the CAV direction. [K §3.3, p. 4]
6. Conceptual sensitivity S_{C,k,l}(x) is the directional derivative of h_{l,k} (the logit for class k as a function of layer-l activations) at f_l(x) along the unit CAV, equal to ∇h_{l,k}(f_l(x)) · v_C^l (Eq. (1)); it is a per-concept scalar, not a per-feature map. [K §3.3, Eq. (1), p. 4]
7. The TCAV score for class k is the fraction of class-k inputs whose sensitivity is positive, TCAVQ_{C,k,l} = |{x ∈ X_k : S_{C,k,l}(x) > 0}| / |X_k| ∈ [0, 1] (Eq. (2)); it depends only on the sign of S, and the authors note a magnitude-based metric could be used instead. [K §3.4, Eq. (2), p. 4]
8. TCAV is a global method: one number per class and concept, rather than an explanation of a single input; its stated goals are accessibility, customization, plug-in readiness (no retraining) and global quantification. [K §1, p. 2; §2.1, p. 2–3]
9. Pitfall named by the authors: a CAV can be learned even from a randomly chosen set of images, so a CAV can be meaningless. [K §3.5, p. 4]
10. Their safeguard: train the CAV many times (typically 500 runs) against different random negative batches; a meaningful concept should give consistent TCAV scores across runs; they run a two-sided t-test, rejecting the null hypothesis of a TCAV score of 0.5, and apply a Bonferroni correction (p < α/m with m = 2). All results in the paper passed this test. [K §3.5, p. 4]
11. The reference implementation (fixed commit) compares the TCAV scores of the concept's CAVs with the TCAV scores of CAVs trained on random concepts at the same layer, using a two-sample t-test (`ttest_ind`) with default threshold p = 0.05; non-significant results are drawn as tiny bars and marked. Its constructor default is 5 random experiments and it errors below 2. [REPO utils_plot.py lines 20–125; tcav.py lines 139–190]
12. In the implementation, CAVs are trained with scikit-learn's `SGDClassifier` (default, alpha 0.01) or `LogisticRegression`, with a 33% held-out split for CAV accuracy; the sign of the directional derivative is computed as the dot product of a gradient and the CAV direction. [REPO cav.py lines 36–50, 150–183, 234–270; tcav.py lines 40–108]
13. Relative CAVs: train the linear classifier between two concept sets P_C and P_D (instead of concept vs random) to get v_{C,D}^l; used for related, non-orthogonal concepts such as dotted, striped and meshed textures, with each concept's negative set formed from the other concepts' examples. [K §3.6, p. 4]
14. Validation of CAVs: sorting held-out images by cosine similarity to a CAV, and "empirical deep dream" (activation maximization along a CAV) produced patterns matching the concepts. [K §4.1.1–4.1.2, p. 5]
15. Applied to GoogLeNet and Inception V3, TCAV confirmed expected relations (red for fire engine, striped for zebra, Siberian husky for dogsled) and found sensitivity to gender and race concepts (e.g. "female" relevant to "apron"; a race concept for ping-pong ball), though none of these concepts were class labels. [K §4.2.1, p. 5; Fig. 4 caption, p. 6]
16. Statistical testing removed spurious CAVs, e.g. a high TCAV score of "dotted" for zebra at layer mixed4a; CAVs that passed testing consistently ranked "striped" first. Some CAVs were learned from 30 pictures from an image search engine. [K §4.2.1, p. 6]
17. Layer choice: CAV classifier accuracy per layer gives a lower bound on where a concept is linearly represented; simple concepts (colours) reach high accuracy in low layers, abstract ones (objects, people) only in higher layers; TCAV scores near the logit layer represent more direct influence on the prediction. [K §4.2.2, p. 6; Fig. 4–5 captions]
18. Controlled experiment: images of three classes with captions whose agreement with the class is controlled by a noise parameter p; networks trained at different p; TCAV scores tracked an approximate ground truth (accuracy on caption-free images). [K §4.3–4.3.1, pp. 6–7]
19. In a 50-person Mechanical Turk study, saliency maps communicated the more important concept (image vs caption) correctly only 52% of the time (chance 50%), and participants were about equally confident when wrong. [K §4.3.2, p. 7]
20. Medical example: on a diabetic retinopathy model, TCAV scores were high for diagnostic concepts at level 4; at level 1 a concept (HMA) associated with level 2 had a high score, consistent with the model over-predicting level 1 as level 2. [K §4.4, p. 8]
21. Appendix: adversarial images classified as zebra had a different distribution of TCAV scores from real zebras; the authors suggest this is not by itself a defence. [K App. A, p. 10]
22. Koh et al.: concept bottleneck models first predict human-specified concepts c from x, then predict y only from the predicted concepts; trained on (x, c, y), concept labels are needed at training time but not at test time; variants independent, sequential and joint (λ trades concept vs task loss). [Koh §1, §3, pp. 1–3]
23. On knee x-ray grading (OAI, 10 concepts) and bird species (CUB, 112 attributes), bottleneck models reached task accuracy comparable to standard end-to-end models. [Koh §4.2, Table 1, pp. 4–5]
24. Following Kim et al., Koh et al. trained linear probes to predict concepts from layers of a standard model: probes were worse than reading concepts from the bottleneck (OAI concept RMSE 0.68 vs 0.53; CUB concept error 0.09 vs 0.03). They argue post-hoc analysis is necessary-but-not-sufficient: even a well-predicting direction does not show how to change the model's view of one concept alone. [Koh §5, p. 6]
25. Bottleneck models allow test-time intervention: replacing predicted concepts with true values (oracle) and propagating; on OAI querying 2 concepts reduced task RMSE from above 0.4 to about 0.3; interventions concern the model's concept values, not concepts in reality. [Koh §6.1, pp. 6–7; §2 "Causal models", p. 3]
26. Drawback stated by Koh et al.: bottleneck models require annotated concepts at training time; whether they are more robust depends on the concept set chosen. [Koh §7–8, p. 9]

## Equations

Symbols: x input; l layer; m number of activations in layer l; f_l(x) ∈ R^m layer-l activations; h_{l,k}: R^m → R logit of class k as a function of layer-l activations; v_C^l unit CAV of concept C; S conceptual sensitivity; X_k inputs of class k; P_C concept examples, N negative examples; w, b weights and bias of the linear classifier.

$$v_C^l=\frac{w}{\lVert w\rVert},\qquad w,b=\arg\min_{w,b}\sum_{x\in P_C\cup N}\ell\big(w^\top f_l(x)+b,\;\mathbb{1}[x\in P_C]\big)$$

(ℓ = logistic loss; the paper says "linear classifier"; the code uses SGDClassifier or LogisticRegression. Present as "for example, logistic regression".)

$$S_{C,k,l}(x)=\lim_{\epsilon\to0}\frac{h_{l,k}\big(f_l(x)+\epsilon v_C^l\big)-h_{l,k}\big(f_l(x)\big)}{\epsilon}=\nabla h_{l,k}\big(f_l(x)\big)\cdot v_C^l$$

$$\mathrm{TCAV}_{C,k,l}=\frac{\big|\{x\in X_k:\;S_{C,k,l}(x)>0\}\big|}{|X_k|}$$

$$t=\frac{\bar s_C-\bar s_{\text{rand}}}{s_p\sqrt{1/R_C+1/R_{\text{rand}}}}$$

(two-sample t statistic over R runs with pooled sd s_p; the code's `ttest_ind`; the paper text describes a t-test against 0.5.)

## Worked example (example.py, numpy only, about 1.5 s)

A hand-built network: 12 inputs (0–2 "striped", 3–5 "dotted", 6–11 other), layer l = ReLU of 8 hidden units (units 0–1 read stripe inputs, 2–3 read dot inputs, 4–7 mix others), head h(a) = u · tanh(V a + c) with 3 tanh units; the first reads units 0–1 (stripes), the third reads unit 2 with +0.7 and unit 3 with −0.7 so dot effects nearly cancel. Class examples: 200 inputs with stripe features shifted by +1. Concept sets: 30 inputs with stripe (or dot) features shifted by +2; negatives and random concepts: 30 standard-normal inputs. CAV = unit weight vector of an L2-regularized logistic regression on centred activations (gradient descent, 1500 steps).

Printed numbers to quote:
- Ground truth (Part 0): adding +0.5 to the three stripe inputs raises the class logit by +0.9668 on average; adding it to the dot inputs by +0.0386.
- CAV held-out accuracy (500 vs 500 fresh inputs): striped 0.960, dotted 0.941, random 0.514.
- Striped CAV components: +0.64 +0.68 −0.26 +0.03 +0.01 +0.23 +0.01 −0.10 (mostly on units 0–1, but not purely).
- Directional derivative for one class input: gradient · v = 0.5817, finite difference = 0.5817.
- One CAV each: striped TCAV 0.850 (mean S +0.3964); dotted TCAV 1.000 (mean S +0.3986); random TCAV 0.000 (mean S −0.6905).
- 40 runs (fresh concept set and fresh random negatives each run): striped mean 0.975, sd 0.062, min 0.640, 40/40 above 0.5; dotted mean 0.651, sd 0.444, min 0.000, max 1.000, 26/40 above 0.5; random (random vs random) mean 0.515, sd 0.445, 22/40 above 0.5.
- t-tests vs random concept scores (pooled two-sample, df 78), Bonferroni α = 0.05/2 = 0.025: striped t = 6.47, p = 7.9e-09, significant; dotted t = 1.37, p = 0.17, not significant.
- t survival-function self-check: P(T > 2.0) for df 10 = 0.0367 (matches tables).
- Reading: a single run gave the irrelevant "dotted" concept a perfect score, because its CAV picked up noise directions (units 4–7) along which the class gradient consistently points; random CAVs have scores near 0 or 1 in each run, so a single score is uninformative and only the comparison across runs distinguishes the planted concept. This mirrors (does not reproduce) Kim et al.'s spurious "dotted" result for zebras.

## Exercises (with answers)

1. (Understanding) What does a TCAV score of 0.85 for (striped, zebra, layer l) mean, and what does it not mean? — 85% of zebra inputs have a positive directional derivative of the zebra logit along the striped CAV at layer l: nudging their activations toward "striped" would raise the logit. It does not say how much (sign only), does not say the model "uses stripes" in the input sense, and means nothing until compared with random CAVs across runs.
2. (Hand calculation) Gradient of the logit at layer l is g = (2, −1, 0.5); CAV direction w = (3, 0, 4) before normalizing. Compute S. For five inputs the sensitivities are 0.4, −0.1, 1.2, 0.0, 0.3: compute the TCAV score. — v = (0.6, 0, 0.8); S = 2·0.6 + (−1)·0 + 0.5·0.8 = 1.6. TCAV = 3/5 = 0.6 (0.0 is not > 0).
3. (Boundary/counterexample) A team reports a TCAV score of 1.00 for "dotted" on zebras from one CAV. Why is that not evidence? — Random CAVs often score near 0 or 1 because class gradients point in similar directions, so a CAV that partly aligns with them by chance gets an extreme score. In the example a single dotted CAV scored 1.000 though the planted effect was +0.0386; across 40 runs it was indistinguishable from random (p = 0.17). Need many runs against fresh random sets and a test against random-concept scores, with correction for the number of concepts.
4. (Transfer/method choice) A hospital wants doctors to correct a model's view of "bone spurs" at prediction time. TCAV or concept bottleneck model? — A concept bottleneck model, if concept labels exist for training: its predicted concepts can be replaced and the prediction updated (Koh §6). TCAV is post hoc: it measures sensitivity of an existing model to a direction but gives no way to change the model's view of one concept alone (Koh §5). TCAV fits when the model is fixed and concepts are only available as example sets.
5. (Evidence judgment) A CAV for "wheels" reaches 0.55 held-out accuracy at layer 3 and 0.93 at layer 9. What do you conclude and which layer do you test? — Accuracy near 0.5 at layer 3 means the concept is not linearly separable there (a lower bound: it may be encoded non-linearly); at layer 9 it is. Test at layer 9 (or report all layers); TCAV at a layer whose CAV cannot separate the concept is measuring a near-random direction.

## Chinese terminology

| English | 中文 |
|---|---|
| concept activation vector (CAV) | 概念激活向量（CAV） |
| TCAV (Testing with CAVs) | TCAV（用概念激活向量做检验） |
| concept | 概念 |
| layer activations | 层激活 |
| linear classifier / linear probe | 线性分类器 / 线性探针 |
| decision boundary / normal vector | 决策边界 / 法向量 |
| directional derivative | 方向导数 |
| conceptual sensitivity | 概念敏感度 |
| TCAV score | TCAV 分数 |
| random concept / random counterexamples | 随机概念 / 随机反例 |
| statistical significance test | 统计显著性检验 |
| two-sided t-test | 双侧 t 检验 |
| Bonferroni correction | Bonferroni 校正 |
| relative CAV | 相对 CAV |
| saliency map | 显著性图 |
| concept bottleneck model | 概念瓶颈模型 |
| test-time intervention | 测试时干预 |
| post hoc | 事后 |
| logit | logit |

## Pitfalls for the writer

- The paper's §3.5 text describes a t-test against a TCAV score of 0.5; the reference implementation tests concept scores against random-concept scores. Report both precisely; the example follows the implementation.
- "500 runs" is "typically" in the paper; the code default is 5. Do not say TCAV always uses 500.
- Sign only: TCAV score ignores magnitude (stated by the authors as a design choice).
- CAV accuracy is a lower bound on linear representation; low accuracy does not prove the concept is absent.
- The concept is whatever distinguishes the example set from the negatives, including unintended correlates (Fig. 2 sorting by "CEO" surfaced pinstripes; by "model women" surfaced women in neckties). Phrase this as the paper's sorting results plus our inference; the paper itself suggests CAVs can reveal biases in the example images.
- Koh et al. numbers are on their datasets; CUB interventions are optimistic (class-level denoised concepts, oracle).
- The 2018 venue (ICML) is not on the arXiv PDF; describe the paper as "Kim et al. (2018)" without venue claims.
- The example is a synthetic toy; its scores say nothing about real networks.
