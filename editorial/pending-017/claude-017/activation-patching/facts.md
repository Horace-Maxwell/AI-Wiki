# activation-patching — research fact sheet (batch 017)

Catalogue: `activation-patching|激活修补|Activation patching` (`src/data/catalogue.txt` line 839, interpretability group).
Researched 2026-12-03 by a Claude research-and-writing subagent. Fact cutoff 2026-09-04. Sources 2022–2024 (arXiv versions pinned below); nothing after the cutoff.

## Scope

**This article answers:** what activation patching is (run a model on two inputs, copy chosen internal activations from one run into the other, and measure how the output moves); its causal reading (an intervention on a mediator in the network's computation graph; total vs indirect effect); causal tracing in ROME (Gaussian-noise corruption, restoring single hidden states, AIE over 1000 facts, the mid-layer MLP finding); path patching and the IOI circuit (patching only chosen paths, name movers, negative and backup heads, faithfulness and completeness); the methodological choices — corruption (Gaussian noise vs symmetric token replacement), metric (probability, logit difference, KL, log-prob, discrete), direction (denoising = sufficiency vs noising = necessity, AND/OR gates), sliding windows — and their pitfalls; attribution patching named only as a fast approximation.

**Belongs to neighbours (link or inline code, do not re-teach):**
- `mechanistic-interpretability` (sibling 017, unpublished → inline code) — features, circuits, residual stream, superposition, induction heads.
- `counterfactuals`, `do-calculus`, `causal-graphs`, `structural-causal-models` (published) — the formal intervention vocabulary. Link where the intervention view helps.
- `transformer`, `attention`, `multihead-attention`, `residual-connections`, `softmax`, `kl-divergence`, `cross-entropy`, `gpt` (published).
- `integrated-gradients`, `saliency-maps` (017 unpublished → inline code) — gradient attribution on inputs.
- `linear-probes` (published) — correlational read-outs.

## Kind and level
- kind: `concept`
- level: `advanced`

## Sources actually read

| id | what |
|---|---|
| `meng-rome-2022-scoped-017` | K. Meng, D. Bau, A. Andonian, Y. Belinkov, "Locating and Editing Factual Associations in GPT", arXiv:2202.05262 **v5** (13 Jan 2023; NeurIPS 2022), https://arxiv.org/abs/2202.05262v5. Read pp. 1–4: abstract, §1, Fig. 1, §2 (hidden-state grid and eq. 1), §2.1 causal tracing (clean, corrupted, corrupted-with-restoration runs; noise ν = 3× embedding std, footnote 4; TE and IE definitions; footnote 5 on direct effect), §2.2 results (ATE 18.6%, AIE 8.7% at layer 15, MLP 6.6% vs attention 1.6% at last subject token; severing MLPs, Fig. 3; IG comparison stated, Fig. 16 not viewed), §2.3 hypothesis, opening of §3; and §3.7 Limitations (p. 8). NOT read: §3.1–3.6 (ROME editing method and evaluations), appendices. |
| `wang-ioi-2022-scoped-017` | K. Wang, A. Variengien, A. Conmy, B. Shlegeris, J. Steinhardt, "Interpretability in the Wild: a Circuit for Indirect Object Identification in GPT-2 small", arXiv:2211.00593 **v1** (1 Nov 2022), https://arxiv.org/abs/2211.00593v1. Read pp. 1–6 (abstract, §1, §2 task, metrics: logit difference 3.56 and IO probability 49% over 100,000 examples, IO over S 99.3%; architecture; §2.1 circuits and knockouts: zero vs mean ablation, p_ABC; §3 circuit overview with the seven head classes, Fig. 2; §3.1 path patching definition and the name mover / negative name mover result), p. 9–10 (§4 faithfulness 87%, |F(M) − F(C)| = 0.46; §4.1 completeness, incompleteness up to 3.09), p. 12 (§5 discussion and limitations). NOT read: §3.2–3.5 detailed experiments, §4.2 minimality, §4.3 adversarial examples, appendices (including Appendix B path-patching details). |
| `zhang-nanda-patching-2023-scoped-017` | F. Zhang, N. Nanda, "Towards Best Practices of Activation Patching in Language Models: Metrics and Methods", arXiv:2309.16042 **v2** (17 Jan 2024; ICLR 2024 per later records, not checked), https://arxiv.org/abs/2309.16042v2. Read pp. 1–8: abstract, §1 (three passes; GN vs STR; findings and recommendations), §2.1 (corruption methods, metric definitions incl. normalised logit difference and KL), §2.2, §3 (MLP localisation GN peak 2×–5× higher than STR; Table 1 IOI head detection inconsistency; §3.2 OOD evidence: name movers' attention 0.58 to IO clean vs 0.26/0.21 IO/S1 under GN; restoring S-inhibition values gives logit difference 1.04 under STR vs 0.49 under GN), §4 (probability vs logit difference: ratios 4.33× vs 1.22× STR, 1.74× vs 0.77× GN; probability misses negative name mover 11.10; corrupted P(IO) 0.03 STR, 0.13 GN, 5e−4 under p_ABC), §5 (sliding window 1.40×/1.75×/1.59×; ≥20% more peak effect), §6 recommendations. NOT read: appendices. |
| `heimersheim-nanda-patching-2024-scoped-017` | S. Heimersheim, N. Nanda, "How to use and interpret activation patching", arXiv:2404.15255 **v1** (23 Apr 2024), https://arxiv.org/abs/2404.15255v1. Read the whole text pp. 1–11: §1 (definition, other names, relation to ablation, Colosseum example, six-step recipe), §2 (exploratory vs confirmatory; granularity; path patching; attribution patching mentioned as a fast approximation; noising vs denoising; AND vs OR example; ablations and Gaussian-noise patching; corrupted-prompt choices for IOI), §3 (sufficiency vs necessity; Nobel Peace walkthrough; gotchas: scope, no minimality, backup heads ~0.7×, negative components), §4 (metrics: logit difference, logprob, probability, discrete, logits, KL), §5 summary. References skimmed only. |

Not read (cite only as reported or not at all): Vig et al. 2020 causal mediation analysis; Pearl 2001 (direct and indirect effects); Geiger et al. interchange interventions; Chan et al. causal scrubbing; Conmy et al. ACDC; Nanda 2023 attribution patching post and AtP* — mentioned only as named in Heimersheim & Nanda §2.2; McGrath et al. Hydra effect (only via H&N).

## Key claims

Abbreviations: R = Meng et al. v5 (page); W = Wang et al. v1 (page/section); ZN = Zhang & Nanda v2 (page/section); HN = Heimersheim & Nanda v1 (section).

**Definition and causal reading**
1. HN: activation patching overwrites some activations during a model run with cached activations from a run on a different input and observes the output; also called interchange intervention, causal tracing, resample ablation, causal mediation analysis. [HN §1.1]
2. ZN: the standard procedure uses three forward passes: clean run (cache activations), corrupted run, and corrupted run with one component's activation restored from the clean cache. [ZN §1, §2.1]
3. HN: unlike ablation (zeroing), patching replaces activations with other activations, so one can choose which piece of information to change and control for the others (e.g. "The Louvre is in" vs "The Colosseum is in"). [HN §1.2–1.3]
4. R: the grid of hidden states forms a causal graph; following Vig et al., the authors use causal mediation analysis. TE = P[o] − P*[o]; indirect effect of state h_i^(l): IE = P*,clean h_i^(l)[o] − P*[o]; averaged over statements: ATE and AIE. [R §2.1, p. 3]

**Causal tracing in ROME**
5. R corruption: add Gaussian noise ε ~ N(0; ν) to the embeddings of the subject tokens, with ν three times the empirical standard deviation of embeddings. [R §2.1, footnote 4]
6. R results on GPT-2 XL (1.5B), 1000 factual statements: ATE 18.6%; strongly causal individual states at the last subject token (AIE 8.7% at layer 15); MLP contributions peak at AIE 6.6% vs attention 1.6% at the last subject token; attention matters more at the last token. [R §2.2, p. 3]
7. R: severing MLP computation (freezing MLPs in the corrupted state) removes the causal effect of low-layer states, supporting an essential role for mid-layer MLPs; no such transition when severing attention. [R §2.2, Fig. 3]
8. R states causal tracing is more informative than gradient-based salience such as integrated gradients (their Fig. 16, not viewed here). [R p. 3]
9. R hypothesis: mid-layer MLPs at the last subject token recall facts about the subject, then attention copies the information to the last token. [R §2.3]
10. R limitations: ROME edits one fact at a time, edits are directional, other kinds of knowledge not investigated. [R §3.7, p. 8]

31. R and W both build on causal mediation analysis as applied to language models by Vig et al. (2020); W says path patching generalises it; ZN calls theirs the first systematic study of patching methodology; W calls IOI the largest end-to-end reverse-engineering attempt of a natural behaviour in a language model, to their knowledge. [R §1, §2.1; W §3 p. 5, abstract; ZN §1]

**Path patching and IOI**
11. W: IOI task — "When Mary and John went to the store, John gave a drink to" → "Mary"; metrics logit difference (IO minus S) and IO probability; GPT-2 small mean logit difference 3.56 (IO over S 99.3% of the time), mean IO probability 49%, over 100,000 examples. [W §2, p. 3]
12. W: knockouts by mean ablation over a reference distribution p_ABC (three unrelated names) rather than zero ablation, because 0 is arbitrary and zero ablation was noisy. [W §2.1, pp. 3–4]
13. W: path patching runs the forward pass on x_orig but, for chosen paths P from a node h to receivers R, replaces h's activations with those from x_new; layers after R are recomputed normally; it separates direct from indirect effects. [W §3.1, p. 5]
14. W: patching h → logits at the END position shows heads 9.6, 9.9, 10.0 drop the logit difference (name movers, positive) and 10.7, 11.10 raise it (negative name movers). [W §3.1, p. 5]
15. W: the circuit has 26 attention heads in 7 classes (1.1% of (head, position) pairs), including duplicate token, S-inhibition, name mover, negative name mover, previous token, induction, backup name mover heads. [W §1, §3]
16. W: backup name mover heads take over only when regular name movers are knocked out. [W §1, §3]
17. W: faithfulness |F(M) − F(C)| = 0.46, i.e. the circuit gets 87% of F(M) = 3.56; completeness tests with greedily chosen knockout sets found incompleteness scores up to 3.09; limitations include not understanding MLPs and layer norm and model scale. [W §4, pp. 9–10; §5 p. 12]

**Methodological choices (ZN)**
18. ZN: two corruptions — Gaussian noising (GN, ROME-style) and symmetric token replacement (STR, swap key tokens for similar ones, e.g. "The Eiffel Tower" → "The Colosseum"); metrics — probability P_pt(r) − P*(r), logit difference LD(r, r') normalised by LD_cl − LD*, KL divergence. [ZN §1, §2.1]
19. ZN: in GPT-2 XL factual recall, the peak at mid-layer MLPs under GN is 2×–5× higher than under STR; the clear peak around layer 16 under GN is not salient under STR. They do not claim GN results are illusory. [ZN §3.1]
20. ZN: GN and STR detect different sets of IOI heads (Table 1); they give evidence that GN puts the model off distribution (name movers' attention 0.58 to IO on clean prompts, split 0.26/0.21 under GN; restoring S-inhibition values recovers LD 1.04 under STR vs 0.49 under GN). [ZN §3.1–3.2]
21. ZN: probability can overlook negative components: if corruption pushes P(correct) near zero, the patching effect is bounded below by −P*(correct); under STR P*(IO) = 0.03, and head 11.10 went undetected with probability; under p_ABC P(IO) ≈ 5e−4 and probability detected neither negative head, while logit difference did. [ZN §4.2, p. 7]
22. ZN: sliding-window patching (restoring several adjacent layers) gives at least about 20% more peak effect than summing single-layer patches, so it can amplify weak localisation. [ZN §5]
23. ZN recommendations: prefer STR (in-distribution); avoid probability; logit difference controls for components that boost all names; KL reasonable for circuit discovery. [ZN §6]

**Direction, interpretation, metrics (HN)**
24. HN: denoising (clean → corrupt) shows which activations are sufficient to restore behaviour; noising (corrupt → clean) shows which are necessary; the two are not symmetric. [HN §2.3, §3, §5]
25. HN: in an AND circuit, denoising A or B alone does nothing and noising either breaks it; in an OR circuit the reverse. [HN §2.4]
26. HN: path patching lets each patch affect only one target component; start coarse (residual stream), then finer, then path patching; attribution patching is a fast approximation for large models. [HN §2.2]
27. HN: the corrupted prompt decides what is traced; patching finds components that deal with the difference between clean and corrupt prompts, and says nothing outside the prompt distribution. [HN §2.5–2.6, §3.2]
28. HN: Gaussian-noise patching is highly sensitive to the noise level; slightly lower noise than ROME's lets the model recover the answer. [HN §2.5, footnote 3]
29. HN: backup heads compensate lossily (Hydra effect paper: about 0.7×); negative components make circuit quality hard to judge — an unsolved problem. [HN §3.2]
30. HN metrics: logit difference is roughly linear in the residual stream and controls for components boosting both answers, but a patch that damages the model can raise it by lowering the wrong answer; probabilities are exponential in logits (a +2 logit can mean a 1 or 40 point change); log-prob saturates; discrete metrics jump at thresholds; use several metrics, trust logit difference most when they disagree. [HN §4]

## Equations (identical in both languages)

1. $$\mathrm{IE}=P_{*,\,\mathrm{clean}\,h_i^{(l)}}[o]-P_{*}[o],\qquad \mathrm{TE}=P[o]-P_{*}[o]$$
   Reading: indirect effect of one restored state vs total effect of the corruption (R).
2. $$\mathrm{LD}=\mathrm{logit}(r)-\mathrm{logit}(r'),\qquad E_{\mathrm{LD}}=\frac{\mathrm{LD}_{\mathrm{pt}}-\mathrm{LD}_{*}}{\mathrm{LD}_{\mathrm{cl}}-\mathrm{LD}_{*}}$$
   Reading: normalised logit-difference effect, 0 = corrupted, 1 = fully restored (ZN, following W).
3. $$E_{P}=\frac{P_{\mathrm{pt}}(r)-P_{*}(r)}{P_{\mathrm{cl}}(r)-P_{*}(r)}\ \ge\ \frac{-P_{*}(r)}{P_{\mathrm{cl}}(r)-P_{*}(r)}$$
   Reading: normalised probability effect and its floor; when P*(r) ≈ 0 a harmful component cannot score much below 0 (our normalisation of ZN's argument).

## Worked example (`example.py`, output `example.stdout.txt`)

Original hand-built toy, numpy only, deterministic (noise from seed 17), < 0.5 s. Residual stream of 8 numbers: dims 0–3 subject one-hot, dims 4–7 one direction per city. Components: M1 (ReLU "fact MLP": writes 2.0 × subject k onto city k), M2 (writes 1.5 onto all four cities if a subject is present, clipped to [0, 1.5]), H (layer-2 "mover": 1.5 × the mean-centred city part of its input), N (layer-2 "negative head": −0.5 × the same). Logits: 4 cities read dims 4–7; 4 filler tokens have logit 0. Metrics: city0 − city1 logit difference, P(city0), both normalised as in eqs. 2–3.

Clean run (subject 0): LD 4.000, P(city0) 0.924. (By hand: city0 logit = 2 + 1.5 + 2.25 − 0.75 = 5; other cities 1.5 − 0.75 + 0.25 = 1; P = e^5/(e^5 + 3e + 4) = 0.924.)

**Part 1, STR (subject 0 → subject 1):** corrupted LD −4.000, P(city0) 0.017. Denoising, one component at a time (LD effect | probability effect): M1 1.000 | 1.000; M2 0.000 | 0.000; H 0.750 | 0.824; N −0.250 | −0.016. Path patching of clean M1 into one reader only: → logits 0.500 | 0.428; → H 0.750 | 0.824; → N −0.250 | −0.016. Path effects add up: 0.5 + 0.75 − 0.25 = 1.0 (the model is linear given the subject).

**Part 2, GN (noise ν = 3 × embedding std = 0.992 on the clean embedding, 500 draws):** corrupted mean LD 2.476, P(city0) 0.458 (the noise often fails to remove the answer). Denoising: M1 0.957 | 0.542; M2 0.000 | 0.026; H 0.750 | 0.767; N −0.250 | −0.105.

**Part 3, AND vs OR gates:** clean A = B = C = 1, corrupted 0. AND: denoising A or B alone → output 0 (no restoration), only C → 1; noising A, B or C → 0 (each breaks it). OR: denoising A, B or C → 1; noising A or B → 1 (no break), only C → 0.

Readings: (1) the probability metric nearly hides the negative head N under STR (−0.016 vs LD −0.250) because P*(city0) = 0.017 is near zero, as ZN argue; under GN, where P* = 0.458, it shows N (−0.105). (2) M2 boosts all cities equally: LD is blind to it, but under GN the probability metric gives it 0.026 — probability is unspecific (HN). (3) Under GN, restoring M1 no longer fully restores LD (0.957), because noise in other parts of the embedding still reaches the logits. (4) Part 3 reproduces HN's AND/OR asymmetry.

## Exercises (with worked answers)

1. **Understanding.** In Part 1, patching M1 gives 1.000 but patching H gives 0.750. Why can an early component score higher than a later one that sits on the same path?
   *Answer:* Denoising M1 lets every downstream reader (H, N and the direct path) recompute from clean information, so its effect includes all paths through it. Patching H restores only H's contribution. HN: if you patch a component, everything downstream sees its clean value.
2. **Hand calculation.** Using the model's numbers, compute the corrupted-run logits after patching N's clean output, then the normalised LD effect and the normalised probability effect.
   *Answer:* Corrupted (subject 1): city1 = 5, city0 = 1, other cities 1. N_clean writes −0.75 on city0 and +0.25 on others; N_corrupt wrote +0.25 on city0 and −0.75 on city1. Patched: city0 = 1 − 1 = 0, city1 = 5 + 1 = 6, others 1. LD = −6; effect (−6 − (−4))/(4 − (−4)) = −0.25. P(city0) = 1/(1 + e^6 + 2e + 4) ≈ 1/(1 + 403.4 + 5.44 + 4) ≈ 1/413.9 ≈ 0.0024; effect (0.0024 − 0.0169)/(0.9243 − 0.0169) ≈ −0.016.
3. **Boundary / counterexample.** "Denoising found only C, so A and B are irrelevant." When is this wrong?
   *Answer:* If C = A AND B: restoring A alone leaves B corrupted, so nothing is restored, yet both are necessary; noising shows it (Part 3; HN §2.4). Denoising tests sufficiency, not necessity.
4. **Evidence judgment.** A paper uses Gaussian-noise corruption and probability as the metric and reports one sharp peak at middle MLP layers with a five-layer sliding window. What would you re-check?
   *Answer:* ZN found the GN peak 2×–5× higher than under STR, sliding windows give ≥ ~20% more peak effect than summed single-layer patching, and probability can hide negative components and exaggerate effects near thresholds. Re-run with STR prompts, single-layer patching and logit difference (plus a second metric), and report what changes. ROME's own mid-layer MLP finding also rests on a severing experiment (R Fig. 3), which is separate evidence.
5. **Transfer / method choice.** You want to know whether an attention head affects the output directly or only through a later head. Which experiment?
   *Answer:* Path patching: patch the head's output only along its direct path to the logits, then only into the later head's input (W §3.1; HN §2.2). In the toy, M1 → logits 0.500 vs M1 → H 0.750. Ordinary activation patching would mix the two.

## Chinese terminology

| English | Chinese | note |
|---|---|---|
| activation patching | 激活修补 | catalogue |
| clean / corrupted / patched run | 干净运行 / 损坏运行 / 修补运行 | |
| causal tracing | 因果追踪 | |
| causal mediation analysis | 因果中介分析 | |
| interchange intervention | 交换干预 | |
| resample ablation | 重采样消融 | |
| zero / mean ablation | 零消融 / 均值消融 | |
| total / indirect / direct effect | 总效应 / 间接效应 / 直接效应 | |
| average indirect effect (AIE) | 平均间接效应（AIE） | |
| path patching | 路径修补 | |
| denoising / noising | 去噪修补 / 加噪修补 | |
| sufficiency / necessity | 充分性 / 必要性 | |
| Gaussian noising (GN) | 高斯加噪（GN） | |
| symmetric token replacement (STR) | 对称词元替换（STR） | |
| logit difference | logit 差 | |
| sliding-window patching | 滑动窗口修补 | |
| indirect object identification (IOI) | 间接宾语识别（IOI） | |
| name mover head | 名字搬运头 | |
| negative name mover head | 负名字搬运头 | |
| backup name mover head | 备用名字搬运头 | |
| faithfulness / completeness / minimality | 忠实性 / 完备性 / 最小性 | |
| out of distribution (OOD) | 分布外 | |
| attribution patching | 归因修补 | |
| residual stream | 残差流 | same as MI article |

## Pitfalls for the writer

- "Causal tracing" names both ROME's Gaussian-noise method and clean → corrupt patching in general; HN recommend avoiding the name. Be explicit.
- ZN do not claim GN results are illusory; they report discrepancies and recommend STR.
- ROME's numbers (ATE 18.6%, AIE 8.7%, 6.6% vs 1.6%) are averages over 1000 statements in GPT-2 XL; do not generalise.
- W's 87% faithfulness is for logit difference under mean ablation on p_ABC; the circuit fails the hardest completeness tests.
- Attribution patching: only named in HN §2.2 as a fast approximation; we did not read its derivation — do not describe its formula beyond "a gradient-based approximation" (the brief allows "as far as read"; HN only say "fast approximation", so do not even call it gradient-based without hedging).
- The toy is hand-built and linear given the subject; real models are not, so path effects need not add up.
- Equation 3's floor is our algebraic restatement of ZN's argument, not a formula printed in ZN.
