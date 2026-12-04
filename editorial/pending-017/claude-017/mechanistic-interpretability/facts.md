# mechanistic-interpretability — research fact sheet (batch 017)

Catalogue: `mechanistic-interpretability|机制可解释性|Mechanistic interpretability` (`src/data/catalogue.txt` line 838, interpretability group).
Researched 2026-12-03 by a Claude research-and-writing subagent. Fact cutoff 2026-09-04. All sources are dated 2020–2023 (web articles read as served on 2026-12-03); nothing after the cutoff is used.

## Scope

**This article answers:** what mechanistic interpretability is (reverse-engineering the computations inside a trained network into human-understandable parts, as opposed to explaining only input-output behaviour); the circuits view (features as directions, circuits as weighted subgraphs, universality, polysemantic neurons; Olah et al. 2020); the transformer-circuits framework (residual stream as a linear communication channel, attention heads as independent additive components, QK and OV circuits, path expansion, zero/one/two-layer attention-only models, composition; Elhage et al. 2021); induction heads and their evidence base (Elhage et al. 2021; Olsson et al. 2022); superposition (Elhage et al. 2022 toy models: sparsity, importance, interference, phase change, geometry); dictionary learning with sparse autoencoders as one response (Bricken et al. 2023); and honest limits (toy models, MLPs hard, attention-only simplifications, correlational evidence in large models, no satisfying metric for SAEs, unexplained loss).

**Belongs to neighbours (link or inline code, do not re-teach):**
- `activation-patching` (sibling 017, unpublished → inline code) — causal interventions on activations (causal tracing, path patching, metrics). Here: one paragraph saying interventions are how circuit claims are tested.
- `transformer`, `self-attention`, `multihead-attention`, `attention`, `residual-connections`, `softmax`, `layer-normalization` (published) — architecture basics.
- `sparse-autoencoders` (published) — the generic SAE objective (KL-penalised sigmoid autoencoders). Here: only the interpretability use (overcomplete ReLU dictionary on activations, L1).
- `in-context-learning` (published) — the phenomenon. Here: induction heads as a proposed mechanism.
- `linear-probes` (published) — probing is a different, correlational tool.
- `saliency-maps`, `integrated-gradients`, `concept-activation-vectors`, `feature-importance` (017; only feature-importance published) — input attribution methods.
- `interpretable-models` (published 017) — models readable by design.

## Kind and level
- kind: `concept`
- level: `advanced`

## Sources actually read

| id | what |
|---|---|
| `olah-zoom-in-2020-scoped-017` | C. Olah, N. Cammarata, L. Schubert, G. Goh, M. Petrov, S. Carter, "Zoom In: An Introduction to Circuits", *Distill* (published 10 March 2020), https://distill.pub/2020/circuits/zoom-in/. Read the whole article text as served 2026-12-03: "Three Speculative Claims", Claim 1 (features, curve detectors and the seven arguments, high-low frequency detectors, polysemantic neurons), Claim 2 (circuits, "Cars in Superposition", circuit motifs), Claim 3 (universality), "Interpretability as a Natural Science", "Closing Thoughts". Figures (interactive diagrams) not inspected; glossary only skimmed. |
| `elhage-transformer-circuits-2021-scoped-017` | N. Elhage, N. Nanda, C. Olsson, T. Henighan, N. Joseph, B. Mann, … C. Olah, "A Mathematical Framework for Transformer Circuits", Transformer Circuits Thread (published 22 Dec 2021), https://transformer-circuits.pub/2021/framework/index.html. Read: Summary of Results (reverse-engineering results, conceptual take-aways), Transformer Overview (model simplifications, high-level architecture, residual stream as communication channel, virtual weights, subspaces and bandwidth, heads independent and additive, heads as information movement, observations), Zero-Layer, One-Layer (path expansion, QK/OV split, freezing attention patterns, skip-trigrams, copying), Two-Layer (three kinds of composition, path expansion, analysing a two-layer model, induction heads: function, how they work, checking the theory). NOT read: term importance analysis, virtual attention heads section in detail, related work, appendices, follow-up comments; videos not watched. |
| `olsson-induction-heads-2022-scoped-017` | C. Olsson, N. Elhage, N. Nanda, N. Joseph, N. DasSarma, T. Henighan, B. Mann, … C. Olah, "In-context Learning and Induction Heads", Transformer Circuits Thread (published 8 Mar 2022), https://transformer-circuits.pub/2022/in-context-learning-and-induction-heads/index.html. Read: introduction (definition of mechanistic interpretability, six arguments, 34 models, >50,000 head ablations), Key Concepts (in-context learning score, induction head definition: prefix matching + copying), Per-Token Loss Analysis (opening), the evidence-strength table, Argument 1 and "Looking at the phase change more closely" (opening). NOT read: Arguments 2–6 bodies (only their one-line summaries in the introduction), model analysis table, curiosities, discussion, appendices. |
| `elhage-toy-superposition-2022-scoped-017` | N. Elhage, T. Hume, C. Olsson, N. Schiefer, T. Henighan, S. Kravec, Z. Hatfield-Dodds, R. Lasenby, D. Drain, C. Chen, R. Grosse, S. McCandlish, J. Kaplan, D. Amodei, M. Wattenberg, C. Olah, "Toy Models of Superposition", Transformer Circuits Thread (published 14 Sept 2022), https://transformer-circuits.pub/2022/toy_model/index.html. Read: introduction and key results; Definitions and Motivation (features, features as directions, privileged basis, superposition hypothesis, hierarchy of properties); Demonstrating Superposition (setup, feature vector, linear vs ReLU output model, loss, basic results, mathematical understanding); Superposition as a Phase Change; "Safety, Interpretability & Solving Superposition" incl. Three Ways Out (L1 removes superposition in toy models; overcomplete basis = dictionary learning); Discussion "To what extent does superposition exist in real models?". NOT read: geometry sections in detail, learning dynamics, adversarial robustness, privileged-basis model, computation in superposition, related work, appendices. |
| `bricken-monosemanticity-2023-scoped-017` | T. Bricken, A. Templeton, J. Batson, B. Chen, A. Jermyn, … C. Olah et al., "Towards Monosemanticity: Decomposing Language Models With Dictionary Learning", Transformer Circuits Thread (published 4 Oct 2023), https://transformer-circuits.pub/2023/monosemantic-features/index.html. Read: Summary of Results; Problem Setup (setup table: one-layer transformer, 512-neuron MLP, dictionaries 512–131,072, The Pile, 8 billion activation samples, L2 + L1 loss); Features as a Decomposition (eq. 1, encoder formula); Superposition Hypothesis; What makes a good decomposition; Why not architectural approaches (the one-neuron cross-entropy toy: 3/4 ln 3 ≈ 0.8 vs ln 2 ≈ 0.7); Using SAEs; SAE setup (Adam, MSE + L1, dead-neuron resampling); How can we tell if the autoencoder is working; the one-layer model; notation; Caveats; How much of the model does our interpretation explain (79% for A/1, 94.5% for A/5); Do features tell us about the model or the data; Feature Splitting (opening). NOT read: the individual feature investigations (Arabic, DNA, base64, Hebrew) beyond their headings, automated interpretability details, universality section bodies, finite state automata, appendices (training details, resampling, advice). |

Not read (cite only as reported or not at all): Cunningham et al. 2023 (arXiv 2309.08600) — only its arXiv abstract page header was fetched (title, authors, v1–v3 dates); not used for claims. Cammarata et al. curve-detector articles, Feature Visualization (Olah 2017), Sharkey et al., Templeton et al. 2024 "Scaling Monosemanticity", Conmy et al. ACDC, Nanda et al. grokking — not read, not cited.

## Key claims

Abbreviations: Z = Olah et al. 2020 (section); F = Elhage et al. 2021 framework (section); I = Olsson et al. 2022 (section); T = Elhage et al. 2022 toy models (section); M = Bricken et al. 2023 (section).

**What the field is**
1. I: mechanistic interpretability tries to reverse engineer the detailed computations performed by a model; it is a subset of interpretability, distinguished by trying to systematically characterize the internal circuitry. [I, introduction]
2. Z offers three deliberately speculative claims: features are the fundamental unit and correspond to directions (linear combinations of neurons); features connected by weights form circuits (computational subgraphs); analogous features and circuits form across models and tasks (universality). [Z, "Three Speculative Claims"]
3. Z: curve detectors in InceptionV1 layer mixed3b respond to curves of radius about 60 pixels, come in families covering all orientations; evidence includes feature visualization, dataset examples, synthetic stimuli, rotation (joint tuning), reading the algorithm from the weights, downstream use and hand-written replacement weights. [Z, Claim 1, Example 1 and Arguments 1–7]
4. Z: polysemantic neurons respond to multiple unrelated inputs, e.g. InceptionV1 neuron 4e:55 responds to cat faces, fronts of cars and cat legs; they are a major challenge, since one five-meaning neuron connected to another gives effectively 25 connections. [Z, "Polysemantic Neurons"]
5. Z: in "cars in superposition", a car detector in mixed4c is spread over several next-layer neurons that mostly detect dogs; the authors call this superposition and suggest it saves neurons, relying on cars and dogs not co-occurring. [Z, Circuit 3]
6. Z: the evidence for universality was anecdotal at the time (a few low-level features across AlexNet, InceptionV1/V3, residual networks). [Z, Claim 3]
7. Z: circuits are falsifiable objects: if you understand a circuit, you should be able to predict what changes when you edit the weights; the cost is that statements are narrow in scope. [Z, "Interpretability as a Natural Science"]

**Transformer circuits framework**
8. F studies toy attention-only transformers (no MLPs), ignoring biases and layer norm; the authors say MLP layers have been much harder and call this a major weakness. [F, Model Simplifications]
9. F: the residual stream is the sum of the embedding and all previous layer outputs; every layer reads from it by a linear map and writes to it by adding a linear map; it has no privileged basis. [F, High-Level Architecture; residual stream section]
10. F: "virtual weights" — multiplying one layer's output weights by a later layer's input weights describes how much the later layer reads what the earlier wrote. [F, Virtual Weights]
11. F: concatenating head results and multiplying by W_O equals summing each head's own W_O^h r^h, so attention heads are independent and additive. [F, "Attention Heads are Independent and Additive"]
12. F: an attention head applies A ⊗ W_O W_V; the attention pattern A (from the softmax) decides which tokens information moves between, and W_OV = W_O W_V decides what is read and written; W_QK = W_Q^T W_K and W_OV are low-rank; with the attention pattern frozen, a head is linear. [F, "Attention Heads as Information Movement"; "Observations"]
13. F: a zero-layer transformer is W_U W_E and approximates bigram log-likelihoods. [F, Zero-Layer]
14. F: a one-layer attention-only model is an ensemble of a bigram model and skip-trigram models "A… B C"; the QK circuit W_E^T W_QK W_E and OV circuit W_U W_OV W_E are vocab × vocab matrices that can be read without running the model; many heads copy. With a ~50,000-token vocabulary a single OV matrix has ~2.5 billion entries. [F, One-Layer]
15. F: heads compose in three ways (Q-, K-, V-composition); Q and K composition change attention patterns, V composition creates "virtual attention heads". [F, Three Kinds of Composition]
16. F: in small two-layer attention-only models composition is used mainly to build induction heads: a previous-token head in layer 1 and K-composition, so the key is computed from the token one step back; the head finds an earlier copy of the current token and copies the token that followed, [a][b] … [a] → [b]; it works on repeated random tokens. [F, Induction Heads; How Induction Heads Work]
17. F checks the theory with eigenvalue statistics: induction heads have a copying OV circuit and a "same-matching" QK term. [F, Checking the Mechanistic Theory]

**Induction heads and in-context learning**
18. I defines an induction head by behaviour on repeated random token sequences: prefix matching (attends to tokens that were followed by the current token) and copying (raises the logit of the attended token). [I, Key Concepts]
19. I's in-context learning score: loss at the 500th token minus average loss at the 50th token. [I, Key Concepts]
20. I: early in training (roughly 2.5 to 5 billion tokens) a phase change occurs in models with more than one layer: induction heads form, in-context learning jumps (from under 0.15 nats to about 0.4 nats), and a bump appears in the loss curve; one-layer models show none of this. [I, Argument 1]
21. I presents six lines of evidence that induction heads may be the mechanism for the majority of in-context learning; they rate the evidence strong and causal for small attention-only models but mostly correlational for large models, and call the case circumstantial. [I, introduction and evidence table]

**Superposition**
22. T: superposition is when a model represents more features than it has dimensions; when features are sparse it allows compression beyond a linear model at the cost of interference that needs nonlinear filtering. [T, introduction]
23. T: a linear representation exhibits superposition if W^T W is not invertible. [T, "Summary: A Hierarchy of Feature Properties"]
24. T setup: x ∈ R^n with x_i = 0 with probability S, else uniform on [0, 1]; h = W x ∈ R^m; linear model x' = W^T W x + b; ReLU output model x' = ReLU(W^T W x + b); loss Σ I_i (x_i − x'_i)^2 weighted by importances I_i. [T, Experiment Setup; The Model; The Loss]
25. T: the linear model always learns the top-m most important features (like PCA); the ReLU model does the same on dense features, but as sparsity increases it represents more features in superposition, first as antipodal pairs, then other geometric structures; ||W_i|| shows whether a feature is represented and Σ_{j≠i}(Ŵ_i·W_j)^2 its interference. [T, Basic Results]
26. T: ReLU makes negative interference free for one-hot inputs, and a negative bias can turn small positive interference into negative. [T, Mathematical Understanding]
27. T: whether a feature is ignored, stored in superposition, or given a dedicated dimension changes sharply with sparsity and relative importance — a phase change. [T, Superposition as a Phase Change]
28. T: almost-orthogonal vectors (exponentially many in high dimension) and compressed sensing make superposition plausible. [T, The Superposition Hypothesis]
29. T: three ways out — models without superposition (an L1 penalty on hidden activations removes it in toy models, at a loss cost), finding an overcomplete basis afterwards (sparse coding / dictionary learning), or hybrids. [T, Three Ways Out]
30. T: the authors expect superposition and polysemanticity to generalise to real networks, but geometry and learning-dynamics results are much more uncertain. [T, Discussion]

**Sparse autoencoders / dictionary learning**
31. M decomposes activations as x ≈ b + Σ_i f_i(x) d_i with feature activations f_i(x) = ReLU(W_e(x − b_d) + b_e)_i and unit feature directions d_i (decoder columns); this is a linear matrix factorisation as in dictionary learning. [M, Features as a Decomposition, eq. 1]
32. M setup: a one-layer transformer with a 512-neuron ReLU MLP trained on The Pile (100 billion tokens); SAEs from 512 (1×) to 131,072 (256×) features trained on 8 billion MLP activation samples with L2 reconstruction plus L1 on the hidden activations; Adam; dead neurons resampled. [M, Problem Setup; SAE setup]
33. M: SAEs extract relatively monosemantic features, some invisible in the neuron basis (e.g. a Hebrew feature); features can steer generation; features split into families as the dictionary grows. [M, Summary of Results; Feature Splitting]
34. M: training models with one-hot activations removes superposition but not polysemanticity: with cross-entropy loss, one binary neuron on four exclusive features gets loss (3/4) ln 3 ≈ 0.8 if monosemantic and ln 2 ≈ 0.7 if it fires on two features. [M, Why not use architectural approaches?]
35. M: no satisfactory single metric tells whether an SAE works; they combined manual inspection, feature density, reconstruction loss and toy models. [M, How can we tell if the autoencoder is working?]
36. M: for run A/1, features recover 79% of the MLP's log-likelihood loss reduction (A/5 with 131,072 features: 94.5%); the authors say to take these numbers "with a significant grain of salt". [M, How much of the model does our interpretation explain?]
37. M: activations mix data and model; a dictionary on a randomly shuffled-weight model gave mostly single-token features, and downstream effects (logit weights, ablation, pinned sampling) are evidence the features are used by the model. [M, Do features tell us about the model or the data?]

## Equations (identical in both languages)

1. $$h(x)=\big(A\otimes W_OW_V\big)\,x,\qquad A=\mathrm{softmax}\!\big(x^{\top}W_Q^{\top}W_K\,x\big)$$
   Reading: one attention head = an attention pattern A that mixes positions, times a per-token linear map W_OV = W_O W_V. (F, causal mask omitted, as in the source's simplified form.)
2. $$x_{\mathrm{out}}=x_{\mathrm{in}}+\sum_{h}W_O^{h}r^{h}$$
   Reading: each head h writes its result r^h through its own block of W_O and the outputs simply add into the residual stream (F).
3. $$x'=\mathrm{ReLU}\!\big(W^{\top}Wx+b\big),\qquad L=\sum_{x}\sum_{i}I_i\,(x_i-x'_i)^2$$
   Reading: toy model of superposition (T).
4. $$\mathbf{x}\approx\mathbf{b}+\sum_i f_i(\mathbf{x})\,\mathbf{d}_i,\qquad f_i(\mathbf{x})=\mathrm{ReLU}\big(W_e(\mathbf{x}-\mathbf{b}_d)+\mathbf{b}_e\big)_i$$
   Reading: dictionary decomposition by a sparse autoencoder (M).

## Worked example (`example.py`, output `example.stdout.txt`)

Original, numpy only, seed 17, about 2.6 s wall (pinned numpy 1.26.4; identical output with one BLAS thread). Adam with hand-written gradients.

**Part 1 (toy model of superposition, own reimplementation of T's setup with own numbers):** n = 5 features, m = 2 hidden dims, importances 0.8^i = 1.00, 0.80, 0.64, 0.51, 0.41; batch 512, 2500 steps.
- linear model, sparse data (p_active = 0.05): ||W_i|| = 1.00 1.00 0.01 0.01 0.04 → 2 represented.
- ReLU model, dense (p = 1): 1.00 1.00 0.03 0.01 0.01 → 2.
- ReLU model, sparse (p = 0.05): 1.13 1.12 1.14 1.12 1.10 → 5 represented; directions at 22.61 95.20 163.79 234.60 308.79 degrees, gaps 72.59 68.59 70.81 74.19 73.82 (≈ 72°, a pentagon); interference 1.87 1.90 1.84 1.93 1.92; bias −0.22 −0.25 −0.25 −0.26 −0.24.
- Feature 0 alone (x_0 = 1): before ReLU 1.06 0.10 0.11 −1.29 −1.28; after ReLU 1.06 0.10 0.11 0.00 0.00 — the far features' negative interference is removed, the two neighbours leak 0.10 and 0.11.

**Part 2 (sparse autoencoder on the hidden vectors h = W x of the sparse model, 50,000 fresh samples):** true active features per input 0.25. |cos| of the five feature directions with hidden axis 1: 0.63 0.92 0.58 0.96 0.09; axis 2: 0.78 0.38 0.82 0.28 1.00 (each axis responds to several features; feature 4 happens to lie along axis 2). SAE: 5 latents, ReLU encoder, unit-norm decoder rows, MSE + L1, Adam with linearly decaying learning rate, 3000 steps, batch 256.
- L1 = 0.03: best cosine per true feature 1.00 0.95 0.97 0.97 0.84; variance explained 0.999; active latents per input 0.40.
- L1 = 0.3: 1.00 0.99 1.00 1.00 1.00; variance explained 0.904; active latents per input 0.27.
- Reading: the stronger sparsity penalty recovers the true directions almost exactly but reconstructs less (L1 shrinks activations); the weak penalty reconstructs nearly perfectly with blurrier directions and more active latents than true features. No single number certifies success (cf. M on metrics). In the toy the true features are known; in a real model they are not.

## Exercises (with worked answers)

1. **Understanding.** Why does the linear model never use superposition in Part 1, even on sparse data?
   *Answer:* Without the ReLU, any interference between two features stored in overlapping directions shows up directly as error, and there is no nonlinearity to filter it; T explains (via Saxe et al.) that the benefit of representing more features never outweighs interference in a linear model, so it learns the top m features like PCA. Part 1: linear norms 1.00 1.00 0.01 0.01 0.04.
2. **Hand calculation.** Five unit vectors at 72° spacing in 2-D, bias b_i = −0.3 for all. Only feature 0 is on with value 1. Compute x' for all five; then the interference Σ_{j≠0}(Ŵ_0·W_j)^2.
   *Answer:* cos 72° ≈ 0.309, cos 144° ≈ −0.809. Pre-activations: 1 − 0.3 = 0.7; neighbours 0.309 − 0.3 = 0.009; far ones −0.809 − 0.3 = −1.109. After ReLU: 0.7, 0.009, 0.009, 0, 0. Interference 2(0.309²) + 2(0.809²) = 0.191 + 1.309 = 1.50. (Part 1's 1.87 is larger because its norms are about 1.12: 1.50 × 1.12² ≈ 1.88.)
3. **Hand calculation / evidence.** Bricken et al.'s one-neuron toy: four mutually exclusive, equally likely features A–D each predicting its own token. Compute expected cross-entropy for (a) neuron fires only on A, (b) fires on A or B.
   *Answer:* (a) When A (prob 1/4) loss 0; otherwise uniform over B, C, D: ln 3. Expected (3/4) ln 3 ≈ 0.824. (b) Predict uniform over {A, B} when firing, over {C, D} otherwise: ln 2 ≈ 0.693 always. (b) is lower, so a polysemantic neuron wins even without superposition (M).
4. **Boundary / counterexample.** "Induction heads have been shown to cause most in-context learning in large language models." Correct this.
   *Answer:* Olsson et al. call their case circumstantial: causal (ablation) and mechanistic evidence is strong for small attention-only models; for large models the evidence is mainly correlational (co-occurrence with a phase change, architecture perturbation). The accurate statement: induction heads may be the mechanism for the majority of in-context learning; strong evidence in small models, suggestive in large.
5. **Transfer / method choice.** A team wants to know whether a model's MLP layer has a feature for "text is Python code". Options: (a) inspect the top-activating examples of each MLP neuron; (b) train a sparse autoencoder on the layer's activations and inspect features; (c) both, then intervene.
   *Answer:* (c). Neurons may be polysemantic, so (a) can miss a feature spread across neurons (M found features invisible in the neuron basis). (b) gives candidate directions, but SAE quality has no single metric and results depend on the L1 setting (Part 2). Then test causally: ablate or pin the feature and check downstream effects (M; see `activation-patching`).

## Chinese terminology

| English | Chinese | note |
|---|---|---|
| mechanistic interpretability | 机制可解释性 | catalogue |
| reverse engineering | 逆向工程 | |
| feature (direction) | 特征（方向） | |
| circuit | 回路 | "人在回路" uses 回路 elsewhere; MI circuit = 回路 |
| universality | 普遍性 | |
| polysemantic / monosemantic neuron | 多义神经元 / 单义神经元 | |
| superposition | 叠加（superposition） | first use with English |
| interference | 干扰 | |
| privileged basis | 特权基 | |
| residual stream | 残差流 | new; define |
| attention head | 注意力头 | existing usage |
| attention pattern | 注意力模式 | |
| QK circuit / OV circuit | QK 回路 / OV 回路 | |
| path expansion | 路径展开 | |
| skip-trigram | 跳跃三元组（skip-trigram） | |
| composition (Q/K/V) | （Q/K/V）组合 | |
| virtual attention head | 虚拟注意力头 | |
| induction head | 归纳头 | |
| previous-token head | 前一词元头 | |
| in-context learning | 上下文学习 | existing |
| phase change | 相变 | |
| sparse autoencoder | 稀疏自编码器 | existing |
| dictionary learning | 字典学习 | |
| overcomplete basis | 过完备基 | |
| dead latent / resampling | 死亡隐单元 / 重采样 | |
| feature splitting | 特征分裂 | |
| logit | logit | kept in English as in other zh articles |
| token | 词元 | |

## Pitfalls for the writer

- Do not claim induction heads are proven to cause most in-context learning in large models; Olsson et al. call the case circumstantial and largely correlational for large models.
- Zoom In's claims are explicitly "speculative"; universality evidence was anecdotal in 2020.
- The framework's results are for attention-only toy models without MLPs, biases and (mostly) layer norm.
- Superposition is demonstrated in toy ReLU models; real-network claims are hypotheses supported by consistency with observations (T Discussion).
- The 79% / 94.5% loss-recovered figures are for one one-layer model and come with the authors' own caveat.
- Bricken et al. found that removing superposition (one-hot activations) does not remove polysemanticity under cross-entropy; do not equate the two.
- Our toy SAE reads the hidden vector h, which has no activation function, so its axes are not "neurons" in a privileged basis; say "hidden axes". T notes superposition can occur without a privileged basis.
- Our SAE uses a decaying learning rate and unit-norm decoder rows; these are our choices, not settings taken from M (M's training appendix was not read).
- Cunningham et al. 2023 was not read; do not cite it.
