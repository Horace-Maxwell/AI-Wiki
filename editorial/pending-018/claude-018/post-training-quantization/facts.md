# post-training-quantization — fact sheet (batch 018)

## Scope

**This article answers:** how to quantize a model that is already trained, without retraining it: what calibration data is for; how clipping ranges are chosen (min-max, percentile, MSE, cross-entropy, BN-based); static versus dynamic activation ranges; standard repair steps for convolutional networks (cross-layer equalization, bias correction, AdaRound) and Nagel et al.'s pipeline; why large language models are harder (systematic activation outliers, LLM.int8()); and the main LLM methods: mixed-precision decomposition (LLM.int8()), smoothing activations into weights (SmoothQuant, W8A8), and weight-only low-bit methods with error compensation (GPTQ) or activation-aware scaling (AWQ).

**Neighbouring topics (catalogue IDs):**
- `quantization` (sibling 018): the quantizer itself — scale, zero-point, symmetric vs asymmetric, granularity, integer-only matmul. Assumed here; linked inline as code (unpublished at writing time).
- `quantization-aware-training` (018, unpublished): fine-tuning with simulated quantization; the alternative when PTQ is not accurate enough.
- `pruning`, `knowledge-distillation` (018, unpublished).
- Published and linkable: `qlora` (NF4 storage + LoRA fine-tuning), `lora`, `gpu-memory`, `memory-bandwidth`, `kv-cache`, `model-serving`, `hessian`, `batch-normalization`, `relu`, `layer-normalization`, `transformer`, `gpt`, `bert`, `mixed-precision`, `floating-point`, `matrix-multiplication`.

## Kind and level

`engineering`, level `advanced`.

## Sources actually read (2026-12-03)

All arXiv PDFs read as `pdftotext` output (plain and layout modes).

| ID | What was read |
|---|---|
| `nagel-quantization-white-paper-2021-scoped-018` | arXiv:2106.08295v1. Read abstract, §1, §2 (used in sibling), §3 opening, §3.1 range setting with Tables 1–2, §3.2 CLE incl. absorbing high biases and Table 3, §3.3 bias correction (opening), §3.4 AdaRound (text; equations only skimmed), §3.5 standard PTQ pipeline with footnote 4, §3.6 experiments text and Table 6 caption. Not read: §3.7 debugging in detail, §4 QAT, §5. |
| `gholami-quantization-survey-2021-scoped-018` | arXiv:2103.13630v3. Read §III-B to §III-E (incl. the percentile and KL-divergence calibration paragraph and static vs dynamic), §III-G2 PTQ, §IV-A. Not read: other sections. |
| `dettmers-llm-int8-2022-scoped-018` | arXiv:2208.07339v2 (NeurIPS 2022). Read abstract, §1, Fig. 1–2 captions, §2.1, §3 opening, §3.1, §3.2, §3.3, §3.4 with Table 1, §4 opening and start of §4.1. Not read: rest of §4, §5–§7, appendices (incl. Appendix D runtime). |
| `xiao-smoothquant-2022-scoped-018` | arXiv:2211.10438v1 (18 Nov 2022). Read abstract, §1, §2 preliminaries (Eq. 1, granularity, Fig. 2 caption), §3 (three observations, Table 2, Eq. 2, Fig. 3 caption), §4 (Eq. 3–4, migration strength, Fig. 4–5 captions, start of "Applying SmoothQuant to Transformer blocks"). Not read: §5 experiments, appendix. |
| `frantar-gptq-2023-scoped-018` | arXiv:2210.17323v2 (ICLR 2023). Read abstract, §1, §2, §3 (layer-wise quantization, OBQ, Eq. 1–3), §4 (Steps 1–3, Eq. 4–5, Algorithm 1), §5 opening through "Language Generation" first paragraphs (setup, baselines, small models, runtime). Not read: Tables 1–4 numbers beyond text, rest of §5, §6, appendix. |
| `lin-awq-2023-scoped-018` | arXiv:2306.00978v1 (1 Jun 2023). Read abstract, §1, Fig. 1 caption, §2 preliminaries, §2.1 with Table 1 caption, §2.2 (heuristic scaling, searching to scale, GPTQ reordering, advantages), §2.3 opening, Table 3 caption. Not read: §3 experiments, appendix; the AWQ paper has later revised versions that were not read. |

## Key claims

1. Post-training quantization (PTQ) converts a pre-trained FP32 network directly into a fixed-point network without the original training pipeline; it is data-free or needs only a small calibration set, with almost no hyperparameter tuning. [nagel §3]
2. PTQ usually suffices for 8-bit quantization with close to floating-point accuracy; quantization-aware training (QAT) needs fine-tuning and labelled data but enables lower bit widths. [nagel abstract]
3. PTQ's overhead is very low and it works with limited or unlabelled data, but it often loses more accuracy than QAT, especially at low precision. [gholami §III-G2]
4. Range setting chooses the clipping thresholds q_min and q_max; it trades clipping error against rounding error and usually optimizes a local cost rather than the task loss, to stay fast. Weights need no calibration data; activation ranges usually need a few calibration batches. [nagel §3.1]
5. Min-max sets the range to the tensor's minimum and maximum: no clipping error, but strong outliers cause large rounding error. [nagel §3.1 Eq. 14–15]
6. MSE range setting picks q_min, q_max minimizing the squared Frobenius norm between the tensor and its quantized version, by grid search, golden-section search or closed-form approximations. [nagel §3.1 Eq. 16]
7. For last-layer logits Nagel et al. minimize the cross-entropy between softmax outputs instead, because order of the few large logits matters; BN-based range setting uses β ± αγ from batch-norm parameters (α = 6), needing no data. [nagel §3.1 Eq. 17–19]
8. Instead of min/max, one can use a percentile (the i-th largest/smallest value) or choose the range minimizing KL divergence between real and quantized values. [gholami §III-C (range calibration paragraph)]
9. Activation ranges can be computed per input at run time (dynamic) or fixed in advance from calibration inputs (static); static is cheaper and most common. [gholami §III-D]; SmoothQuant uses the same terms. [smooth §2]
10. Weight range ablation (ResNet18, FP32 69.68%, activations FP32): at 4 bits per-tensor, min-max 0.12% vs MSE 18.82%; per-channel 44.49% vs 54.67%; at 8 bits all are near 69.5–69.7%. [nagel Table 1]
11. Activation range ablation (ResNet18, weights FP32) at 4 bits: min-max 18.82%, MSE 31.40%, MSE with cross-entropy for the last layer 59.07%, BN-based 23.83%; at 8 bits all ≈ 69.5–69.6%. [nagel Table 2]
12. Cross-layer equalization (CLE) uses the positive scaling equivariance f(sx) = s f(x) of ReLU-like functions to scale a channel of one layer by 1/s_i and the matching input of the next by s_i, equalizing ranges without changing the function. [nagel §3.2 Eq. 20–22]
13. MobileNetV2 (FP32 71.72%) with per-tensor INT8: 0.12% originally, 69.91% with CLE, 70.92% with CLE and bias absorption, better than per-channel quantization's 70.65%. [nagel §3.2 Table 3]
14. Quantization error is often biased (the expected output shifts), mainly from clipping a few strong outliers; bias correction compensates. [nagel §3.3]
15. Rounding to nearest is not optimal: among 100 stochastic roundings of ResNet18's first layer at 4 bits, the best beat round-to-nearest by over 10%; AdaRound learns the rounding per layer from a small unlabelled set by minimizing layer-output MSE. [nagel §3.4]
16. Nagel et al.'s standard PTQ pipeline: CLE; add quantizers (symmetric weights, asymmetric activations, per-channel weights if supported); MSE weight ranges; AdaRound if calibration data exists, else bias correction; MSE activation ranges (or BN-based for a data-free pipeline). 500–1000 unlabelled images usually suffice. [nagel §3.5, footnote 4]
17. With this pipeline, W8A8 stays within 0.7% of floating point for all models tested; at W4A8 per-tensor, MobileNetV2 and EfficientNet-lite drop 2.5% and 4.2%, and per-channel gives EfficientNet-lite +2.8%; BERT-base needed a few activation tensors kept at 16 bits, then 4-bit weights stayed within 1.5% on GLUE. [nagel §3.6]
18. In transformers at and beyond 6.7B parameters, feed-forward and attention projection layers hold 95% of parameters and 65–85% of computation. [int8 §1]
19. Dettmers et al. find outlier features with magnitudes up to 20× larger than other dimensions; they appear in about 25% of layers and, at about 6.7B parameters, a phase shift puts them in all layers and 75% of sequence positions. [int8 §1]
20. These outliers are systematic: at 6.7B, about 150,000 per sequence but in only 6 feature dimensions; zeroing them cuts top-1 attention probability mass by over 20% and degrades validation perplexity by 600–1000%, though they are about 0.1% of input features. [int8 §1]
21. With one scale per tensor, one outlier lowers the precision of all other values; vector-wise quantization gives each row of X and each column of W its own absmax constant and dequantizes by their outer product. [int8 §3 opening, §3.1 Eq. 7]
22. Mixed-precision decomposition multiplies, in 16-bit, every feature dimension that has at least one value of magnitude ≥ α = 6, and the rest in 8-bit; over 99.9% of values are multiplied in 8-bit; |O| ≤ 7 for models up to 13B; about 0.1% extra memory. LLM.int8() = vector-wise quantization + decomposition. [int8 §3.2 Eq. 8]
23. On C4 perplexity at 13B (FP32 12.45): Int8 absmax 19.08, absmax vector-wise 16.48, zeropoint 13.94, LLM.int8() 12.45. [int8 Table 1]
24. LLM.int8() lets a 175B checkpoint be converted and used without degradation and halves inference memory (BLOOM-176B footprint reduced 1.96×); its overhead slows models below 6.7B, while large matmuls like those of 175B models ran about 2× faster. [int8 abstract, §3 opening, §3.4]
25. SmoothQuant targets W8A8 for all GEMMs in LLMs. It observes that weights are easy to quantize, activation outliers are about 100× larger than most values, and outliers persist in fixed channels across tokens. [smooth abstract, §3]
26. With per-tensor scaling, channel i keeps only 2^8 · m_i/m effective levels (m_i its maximum, m the tensor maximum), often 2–3 for non-outlier channels. [smooth §3]
27. Per-channel activation quantization would preserve accuracy but INT8 GEMM kernels can only scale along outer dimensions (tokens, output channels); for OPT-175B (FP16 71.6%), per-tensor INT8 activations give 32.3%, per-token 31.7%, per-channel 71.4%. [smooth §3, Table 2]
28. SmoothQuant divides each input channel j of X by s_j and multiplies row j of W by s_j: Y = (X diag(s)^−1)(diag(s) W), mathematically equivalent and fused offline into the previous layer. [smooth §4 Eq. 3]
29. s_j = max|X_j|^α / max|W_j|^(1−α); α = 0.5 works for all OPT and BLOOM models; GLM-130B needs larger α such as 0.75; α = 1 (s_j = max|X_j|) pushes all difficulty into weights and degrades accuracy. [smooth §4 Eq. 4]
30. SmoothQuant keeps OPT-175B, BLOOM-176B and GLM-130B accurate with per-tensor static quantization, up to 1.56× speedup and 2× memory reduction, serving with half the GPUs of FP16. [smooth abstract, §1]
31. GPTQ quantizes layer by layer, minimizing ||WX − ŴX||² for a small set of inputs X, on a grid fixed in advance. [gptq §3 Eq. 1]
32. It builds on Optimal Brain Quantization (OBQ): quantize one weight at a time and update the remaining weights using the inverse Hessian of the layer objective, H = 2XXᵀ. [gptq §3 Eq. 2–3]
33. GPTQ quantizes all rows in the same column order (an arbitrary order works almost as well on large layers), updates in lazy blocks of B = 128 columns to relieve memory bandwidth, and uses a Cholesky form of H⁻¹ with dampening of 1% of the mean diagonal. [gptq §4 Steps 1–3, Algorithm 1]
34. GPTQ quantizes OPT-175B and BLOOM-176B to 3–4 bits in about four GPU hours; at 4 bits OPT-175B loses 0.03 perplexity versus 2.2 for round-to-nearest, and round-to-nearest collapses at 3 bits. [gptq abstract, §1, §5]
35. GPTQ's calibration set is 128 random 2048-token segments of C4; it uses per-row asymmetric min-max grids and quantizes each block on inputs from the already-quantized earlier blocks. [gptq §5 Setup]
36. GPTQ fits OPT-175B on a single 80 GB A100; its kernels give about 3.25× (A100) and 4.5× (A6000) end-to-end speedups from faster memory loading, but no faster multiplications (no FP16×INT4 hardware) and no activation quantization. [gptq §1]
37. AWQ is weight-only: decoding at batch size 1 is memory-bound and memory is dominated by weights; it uses groups of 128. [awq §2]
38. Keeping 0.1–1% of salient weight channels in FP16 restores much of the accuracy, but only if salience is judged by activation magnitude, not weight norm; e.g. OPT-6.7B INT3 group-128 perplexity 43.2 with round-to-nearest vs 13.0 with 1% salient weights kept. [awq §1, §2.1, Fig. 1]
39. Mixed-precision storage is hard to implement, so AWQ scales salient input channels up before quantization: minimize ||Q(W·s)(s⁻¹·X) − WX|| with s = s_X^α · s_W^(−β), found by grid search over [0, 1], without backpropagation or reconstruction. [awq §2.2]
40. AWQ argues that avoiding reconstruction reduces overfitting to the calibration set, and that GPTQ needs a hardware-inefficient reordering on some models (LLaMA-7B, OPT-66B); its kernels report 1.45× over GPTQ and 1.85× over cuBLAS FP16. [awq abstract, §1, §2.2]
41. History: LLM.int8() was posted in August 2022 (NeurIPS 2022), GPTQ in October 2022 (ICLR 2023), SmoothQuant in November 2022 and AWQ in June 2023 (arXiv identifiers/headers). Earlier PTQ work centred on vision models. [arXiv headers; gptq §2]

## Equations

$$\hat{x}=\operatorname{clip}\!\left(\left\lfloor \tfrac{x}{s}\right\rceil,\,-q_{\max},\,q_{\max}\right)s,\qquad s=\frac{c}{q_{\max}},\quad q_{\max}=2^{b-1}-1$$
Symmetric quantizer with clipping threshold c. Choosing c is range setting.

$$c^{\ast}=\arg\min_{c}\ \lVert V-\hat{V}(c)\rVert_F^{2}$$
MSE range setting (Nagel Eq. 16, symmetric form with one threshold).

$$Y=\left(X\operatorname{diag}(s)^{-1}\right)\left(\operatorname{diag}(s)\,W\right),\qquad s_j=\frac{\max\lvert X_j\rvert^{\alpha}}{\max\lvert W_j\rvert^{1-\alpha}}$$
SmoothQuant Eq. 3–4.

$$\hat{W}^{\ast}=\arg\min_{\hat{W}}\ \lVert WX-\hat{W}X\rVert_2^{2}$$
GPTQ layer-wise objective (Eq. 1); W is (outputs × inputs), X is (inputs × samples).

## Worked example (example.py, numpy only, about 0.2 s)

Synthetic. Prints:
1. Calibration (activations N(0,1) with 0.02% replaced by ±10..20; calibration 512×64, test 4096×64): calibration absmax 19.86, test absmax 19.95.
   - 8-bit test error % (inlier / outlier): min-max clip 19.86 → 4.44 (4.52 / 0.30); percentile 99.9 clip 3.43 → 14.97 (1.21 / 77.75); percentile 99.99 clip 16.92 → 3.99 (3.84 / 6.79); MSE search clip 18.67 → 4.20 (4.26 / 2.07).
   - 4-bit: min-max 76.21 (77.64 / 5.89); percentile 99.9 20.43 (14.22 / 77.75); percentile 99.99 67.18 (68.44 / 7.73); MSE search clip 2.98 → 19.73 (12.47 / 80.67).
2. W8A8 linear layer (256 tokens, 256→256), three outlier channels at about 90, −80, 100 (maxima 105.7, 91.0, 112.7), typical channel max 3.01; effective int8 levels for a typical channel 6.8. Output error: per-tensor static 2.79%; per-token activations + per-channel weights 2.45%; per-channel activations (not GEMM-friendly) 1.03%; SmoothQuant-style α = 0.5 0.98%; 3 of 256 columns in float by |x| ≥ 6 + int8 rest 0.10%.
3. Weight-only, layer 64×128, group 32, four input channels 8× larger; held-out output error %:
   - correlated inputs (rank 32 + noise 0.2): 4-bit RTN 7.91, AWQ-like 6.32 (α 0.35), GPTQ-like 3.10; 3-bit RTN 16.79, AWQ-like 13.48 (α 0.25), GPTQ-like 6.78.
   - weakly correlated (rank 128 + noise 0.5): 4-bit 7.78 / 6.10 (0.25) / 6.90; 3-bit 16.80 / 12.92 (0.25) / 14.88.

Limits: everything synthetic and tiny; relative output error of one layer, not perplexity; the AWQ-like and GPTQ-like functions are simplified teaching versions (AWQ: only s_X^α, no s_W term, no clip search; GPTQ: no lazy blocks, explicit inverse, group grids computed when the group starts). Outlier settings are invented to mimic the qualitative pattern in the papers.

## Exercises (with answers)

1. **Understanding.** Why does PTQ need calibration data for activations but not for weights? — Weights are fixed numbers in the checkpoint, so their range is known; activations depend on the input, so their range must be measured on representative inputs (or estimated, e.g. from BN parameters) (Nagel §3.1).
2. **Hand calculation.** Per-tensor int8, tensor maximum 100, a channel's maximum 3: effective levels? After SmoothQuant with α = 0.5 and that channel's weight max 0.1 versus the outlier channel's activation max 100 and weight max 0.1, what are s for both channels and the new activation maxima? — Levels: 256·3/100 = 7.68. s_normal = √3/√0.1 = 5.477; s_outlier = √100/√0.1 = 31.62. New activation maxima: 3/5.477 = 0.548 and 100/31.62 = 3.162, ratio 5.77 instead of 33.3; weight maxima become 0.548 and 3.162 too (each channel's activation and weight share max √(max|X|·max|W|)).
3. **Boundary/counterexample.** A colleague sets activation clipping to the 99.9th percentile because it "always beats min-max". When is that wrong? — When the outliers carry signal. In the example at 8 bits, percentile 99.9 clips to 3.43 and error rises to 14.97% (outlier error 77.75%), versus 4.44% for min-max; Dettmers et al. show zeroing LLM outlier features wrecks perplexity. Clipping is a trade-off, judged on held-out outputs.
4. **Transfer/method choice.** You serve a 70B LLM at batch size 1 and memory is the limit; hardware has fast INT8 GEMM but no INT4×FP16 kernels are available. Weight-only 4-bit or W8A8? — At batch 1 decoding is memory-bound (AWQ §2), so 4-bit weight-only halves weight traffic versus int8 — but only with a kernel that dequantizes on the fly; without one, W8A8 with SmoothQuant uses the INT8 GEMMs and halves memory versus FP16. Measure accuracy on held-out tasks either way.
5. **Evidence judgment.** A paper reports "no degradation" for 8-bit LLM inference measured only on one model below 1B parameters. Is that evidence for 175B? — No: Dettmers et al. show systematic outliers emerge around 6.7B and plain 8-bit methods that work below that size fail above it (Table 1).

## Chinese terminology

| English | 中文 |
|---|---|
| post-training quantization (PTQ) | 训练后量化（PTQ） |
| quantization-aware training (QAT) | 量化感知训练（QAT） |
| calibration set | 校准集 |
| range setting | 范围设定 |
| clipping threshold | 裁剪阈值 |
| min-max / percentile / MSE | 最小-最大值 / 百分位 / 均方误差 |
| static / dynamic quantization | 静态 / 动态量化 |
| cross-layer equalization | 跨层均衡 |
| bias correction | 偏置校正 |
| adaptive rounding (AdaRound) | 自适应舍入（AdaRound） |
| round-to-nearest (RTN) | 就近舍入（RTN） |
| outlier feature | 离群特征 |
| emergent | 涌现 |
| vector-wise quantization | 向量级量化 |
| mixed-precision decomposition | 混合精度分解 |
| per-token | 逐 token |
| smoothing factor / migration strength | 平滑因子 / 迁移强度 |
| weight-only quantization | 仅权重量化 |
| salient weights | 显著权重 |
| layer-wise reconstruction | 逐层重建 |
| inverse Hessian | 逆海森矩阵 |
| perplexity | 困惑度 |
| W8A8 / W4A16 | W8A8 / W4A16（权重位宽/激活位宽） |

## Pitfalls for the writer

- Nagel's 0.7% and 1.5% figures are for their pipeline on their models (vision models and BERT-base), not LLMs.
- "Up to 20×" (LLM.int8()) and "about 100×" (SmoothQuant) describe different measurements; attribute each.
- GPTQ's 3.25×/4.5× are end-to-end generation speedups from memory loading with custom kernels; GPTQ itself states no speedup for the multiplications.
- AWQ v1 numbers only; later versions were not read. AWQ's claim about GPTQ overfitting is the AWQ authors' argument.
- LLM.int8() is about memory; its speed depends on model size (slower below 6.7B).
- The example's AWQ-like and GPTQ-like functions are simplified; never present their numbers as the methods' real performance. The GPTQ-like gain depends on input correlation (shown by the weakly correlated case).
- Do not claim SmoothQuant is lossless in general; claims are for the models the paper tested.
