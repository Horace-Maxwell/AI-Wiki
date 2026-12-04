# quantization — fact sheet (batch 018)

## Scope

**This article answers:** what neural-network quantization is (storing weights and activations as low-bit integers plus a few real-valued parameters); the uniform affine quantizer with scale and zero-point; clipping versus rounding error; symmetric versus asymmetric grids; per-tensor, per-channel and per-group granularity; how a matrix multiplication runs in integer arithmetic only (Jacob et al. 2018) with an int32 accumulator and a fixed-point rescale; simulated (fake) versus integer-only quantization; static versus dynamic activation ranges; what quantization saves (memory, bandwidth, energy and area of arithmetic) and what it costs (error, sensitivity to outliers, hardware support limits).

**Neighbouring topics (catalogue IDs):**
- `post-training-quantization` (sibling 018, same pair): calibration methods, range setting compared, CLE/AdaRound pipeline, LLM outliers, LLM.int8(), SmoothQuant, GPTQ, AWQ. This article only previews these.
- `quantization-aware-training` (018, unpublished): training with fake-quantization nodes and straight-through gradients. Mentioned only as the alternative to PTQ.
- `pruning`, `knowledge-distillation` (018, unpublished): other compression routes; one sentence each.
- Published and linkable: `floating-point` (float formats and rounding), `mixed-precision` (FP16/BF16 training), `gpu-memory`, `memory-bandwidth`, `matrix-multiplication`, `qlora` (NF4, a non-uniform 4-bit format, double quantization), `product-quantization` (vector quantization for nearest-neighbour search — a different meaning of the word), `batch-normalization`, `relu`, `gelu-silu`, `kv-cache`, `model-serving`, `transformer`.

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-03)

All downloaded from arXiv as PDF and read as `pdftotext` output (plain and layout modes).

| ID | What was read |
|---|---|
| `jacob-integer-only-inference-2018-scoped-018` | arXiv:1712.05877v1 (15 Dec 2017). Read abstract, §1, §2.1–2.4 (scheme, integer-only matmul, zero-point handling, fused layer), §3 opening, §3.1 (ranges, Eq. 12–13, Algorithm 1), §3.2 (BN folding, Eq. 14), §4 opening, §4.1.1–4.1.2 with Tables 4.1–4.3. Not read: §4.2 latency experiments in detail, §4.3, appendices A–D. |
| `nagel-quantization-white-paper-2021-scoped-018` | arXiv:2106.08295v1 (15 Jun 2021). Read abstract, §1, §2 (2.1 hardware background, 2.2 uniform affine quantization incl. 2.2.1–2.2.3, 2.3 simulation incl. 2.3.1–2.3.3, 2.4 practical considerations), §3 opening and §3.1 with Tables 1–2. (The rest of §3 is used in the sibling article.) Not read for this article: §4 QAT, §5. Figures are images; only captions and text. |
| `gholami-quantization-survey-2021-scoped-018` | arXiv:2103.13630v3 (21 Jun 2021). Read abstract, §III-A to §III-F opening (problem setup, uniform quantization, symmetric/asymmetric, range calibration static vs dynamic, granularity, non-uniform definition), §III-G2 (PTQ), §IV-A (simulated vs integer-only, Fig. 7 caption, energy/area figures). Not read: §I–II history in full, §III-G1/G3, §IV-B onward, §V–VIII. |
| `dettmers-llm-int8-2022-scoped-018` | arXiv:2208.07339v2 (NeurIPS 2022). For this article only abstract, §1 and §2.1 (absmax and zeropoint quantization) are used; the sibling article uses §3–§4. |

## Key claims

1. In neural-network quantization the weights and activation tensors are stored in lower bit precision than the 16- or 32-bit precision used in training. [nagel §1]
2. Going from 32 to 8 bits cuts tensor storage by 4×, and Nagel et al. state that the cost of matrix multiplication drops quadratically, by 16×. [nagel §1]
3. Multiply-accumulate (MAC) operations and data transfer consume most of the energy of neural-network inference; low-bit fixed-point formats such as INT8 cut both data transfer and the size and energy of each MAC, because digital arithmetic cost grows linearly to quadratically with bit width and fixed-point addition is cheaper than floating-point addition. [nagel §2.1]
4. Gholami et al., citing Horowitz's 45 nm figures, say an INT8 addition is 30× more energy-efficient and 116× more area-efficient than an FP32 addition. [gholami §IV-A]
5. Gholami et al. say moving to fixed integers of four bits or less could cut memory footprint and latency by up to 16×, and that 4× to 8× reductions are often realized in practice. [gholami abstract]
6. Jacob et al. require the quantization scheme to be an affine map r = S(q − Z) from integers q to real numbers r, with a positive real scale S and an integer zero-point Z of the same type as q; Z is the integer that represents real 0 exactly, which zero-padding needs. [jacob §2.1]
7. In Jacob et al.'s scheme one (S, Z) pair is shared by all values of an activation array or a weight array; separate arrays get separate parameters; bias vectors are int32. [jacob §2.1]
8. Nagel et al. define uniform affine (asymmetric) quantization by scale s, zero-point z and bit width b: x_int = clamp(round(x/s) + z; 0, 2^b − 1), and de-quantization x̂ = s(x_int − z). [nagel §2.2 Eq. 4–7]
9. The grid covers q_min = −sz to q_max = s(2^b − 1 − z); values outside are clipped (clipping error); a larger scale lowers clipping error but raises rounding error, which lies in [−s/2, s/2]. [nagel §2.2]
10. Symmetric quantization fixes z = 0, which removes the zero-point overhead; an unsigned symmetric grid suits one-sided data such as ReLU outputs, a signed one suits data roughly symmetric about zero. [nagel §2.2.1]
11. A symmetric grid can use the "restricted" range [−127, 127] or the "full" range [−128, 127] in 8 bits; asymmetric ranges are tighter for imbalanced data such as post-ReLU activations. [gholami §III-B/C]. Jacob et al. keep int8 weights in [−127, 127] for an implementation optimization. [jacob §3.1]
12. Multiplying asymmetric weights by asymmetric activations creates a term that depends on the input data and costs about as much as an extra channel; hence the common choice of asymmetric activations with symmetric weights. [nagel §2.4.1 Eq. 13]
13. Per-tensor quantization (one quantizer per tensor) is the most common because all accumulators share one scale; per-channel weight quantization (one scale per output channel) can be applied after accumulation without rescaling; per-channel activation quantization is much harder because the scale cannot be factored out of the sum. [nagel §2.2.3, §2.4.2]
14. Finer groups than channels generally improve accuracy at extra overhead, and in 2021 most fixed-point accelerators did not support them. [nagel §2.2.3]
15. With layerwise (per-tensor) ranges, a filter with a narrow range loses resolution to a wide filter in the same layer; channelwise quantization is the standard for convolution kernels; groupwise quantization was used in Q-BERT for transformers. [gholami §III-E]
16. Jacob et al. name two failure modes of simple post-training quantization for small models: output-channel weight ranges differing by more than 100× under one shared scale, and outlier weights that make all other weights less precise. [jacob §3]
17. For a product of quantized matrices, q3 = Z3 + M Σ_j (q1 − Z1)(q2 − Z2) with M = S1S2/S3; M is the only non-integer and is computed offline. [jacob §2.2 Eq. 4–5]
18. Jacob et al. found M always in (0, 1) and write M = 2^(−n) M0 with M0 in [0.5, 1); M0 is stored as the int32 nearest to 2^31 M0 (at least 30 bits of relative accuracy), and 2^(−n) is a rounding bit shift. [jacob §2.2 Eq. 6]
19. Expanding the zero-points leaves a core sum Σ q1 q2 of uint8 products accumulated in int32 (2N³ operations) plus row and column sums that cost only 2N² additions. [jacob §2.3 Eq. 7–10]
20. The bias is int32 with scale S1S2 and zero-point 0, because bias error acts as a systematic offset; the accumulator is then rescaled by M, cast with saturation to uint8 [0, 255], and clamped for ReLU/ReLU6. [jacob §2.4 Eq. 11]
21. Accumulators must be wider than the operands, typically 32 bits, to avoid overflow; the results are requantized to INT8 before being written to memory for the next layer. [nagel §2.1]
22. Simulated (fake) quantization stores low-precision parameters but dequantizes them and computes in floating point; integer-only quantization does all arithmetic in integers. Fake quantization can still help bandwidth-bound workloads. [gholami §IV-A]; Nagel et al. use simulation with quantizer blocks to test configurations on ordinary hardware. [nagel §2.3]
23. Weights are fixed, so their ranges can be set ahead of time; activation ranges are either computed per input at run time (dynamic: more accurate, more overhead) or fixed in advance from calibration inputs (static: no run-time cost). [gholami §III-D]
24. Batch normalization is folded into the preceding layer's weights and biases before quantization, removing it at inference. [jacob §3.2; nagel §2.3.1]
25. Jacob et al. report 8-bit integer-only ResNets within 2% of float on ImageNet, e.g. ResNet-50 76.4% vs 74.9%. [jacob §4.1.1 Table 4.1]; Inception v3 with ReLU6 lost less accuracy than with ReLU, because a fixed [0, 6] range is easier to quantize. [jacob §4.1.2]
26. Nagel et al.: PTQ alone usually reaches 8-bit accuracy close to floating point; QAT enables lower bit widths. [nagel abstract]
27. Non-uniform quantizers place levels unevenly to fit bell-shaped distributions. [gholami §III-F]
28. Absmax quantization divides by the tensor's largest absolute value and multiplies by 127, so one large outlier lowers the precision of every other value; Dettmers et al. find that systematic outlier features appear in transformers from about 6.7B parameters and break plain 8-bit quantization. [int8 §1, §2.1, §3 opening]
29. History: Jacob et al. appeared on arXiv in December 2017; the scheme is the one adopted in TensorFlow Lite and was first described in the gemmlowp documentation. [jacob footnotes 1–2, arXiv header]. Gholami et al.'s survey dates from March 2021 (v3 June 2021) and Nagel et al.'s white paper from June 2021. [arXiv headers]

## Equations

$$\hat{x}=s\,(x_{\text{int}}-z),\qquad x_{\text{int}}=\operatorname{clamp}\!\left(\left\lfloor \tfrac{x}{s}\right\rceil+z;\,0,\,2^{b}-1\right)$$
s scale (step size), z zero-point (integer), b bit width, ⌊·⌉ round to nearest. Nagel Eq. 4–7 (Jacob writes r = S(q − Z)).

$$s=\frac{\beta-\alpha}{2^{b}-1}$$
[α, β] clipping range. Gholami Eq. 4; asymmetric min-max choice α = min, β = max.

$$q_3=Z_3+M\sum_{j}\left(q_1^{(j)}-Z_1\right)\left(q_2^{(j)}-Z_2\right),\qquad M=\frac{S_1S_2}{S_3}$$
Jacob Eq. 4–5 (indices simplified to one inner index j).

$$M=2^{-n}M_0,\qquad M_0\in[0.5,1)$$
Jacob Eq. 6.

## Worked example (example.py, numpy only, about 0.1 s)

Synthetic. Prints:
- Weight matrix 64×128 whose row ranges differ by 93× (largest/smallest).
- Symmetric quantization, weight error % and layer output error % (Y = X Wᵀ on 256 random inputs):
  - 8-bit: per-tensor 1.59 / 1.56; per-channel 0.62 / 0.62; per-group-32 0.52 / 0.51.
  - 4-bit: per-tensor 22.43 / 22.29; per-channel 11.15 / 11.01; per-group-32 9.35 / 9.13.
  - 3-bit: per-tensor 43.76 / 43.06; per-channel 25.75 / 25.21; per-group-32 21.61 / 21.67.
- GELU-like activations (range [−0.164, 3.814]): 8-bit symmetric 1.38% vs asymmetric 0.72% (z = 10); 4-bit 21.69% vs 13.95% (z = 1).
- Integer-only matmul (16×64 by 64×8, uint8, int32 accumulator): zero-point expansion equals direct product (True); largest |accumulator| 90014; max |S1S2·acc − dequantized product| 3.6e-15; integer product vs float product 0.63%; M = 0.001973 = 2^−8 × 0.505171, M0 int32 = 1084846845; fixed-point vs float requantization: 0 of 128 outputs differ; final uint8 output error vs float 0.83%.
- Storage for 7B parameters: fp32 28.00 GB, fp16 14.00, int8 7.00, int4 3.50, int4 + one fp16 scale per 128 weights 4.125 bits → 3.61 GB.

Limits: synthetic Gaussian data, not a trained model; relative error is not task accuracy; no real int8 kernel or speed is measured.

## Exercises (with answers)

1. **Understanding.** Why does the zero-point have to be an integer? — So that real 0 maps to an exact grid value; padding with zeros and ReLU outputs at 0 then carry no error (Jacob §2.1, Nagel §2.2).
2. **Hand calculation.** Asymmetric 8-bit quantization of a tensor with range [−1, 3]: s, z, and the code and reconstruction of 1.3? — s = 4/255 ≈ 0.015686; z = round(1/0.015686) = round(63.75) = 64; code = round(1.3/0.015686) + 64 = round(82.875) + 64 = 83 + 64 = 147; x̂ = s(147 − 64) = 83 × 0.015686 ≈ 1.30196, error ≈ 0.002, within s/2 ≈ 0.0078.
   (Note: with z rounded to 64, real 0 maps to code 64 exactly; the representable range becomes [−64s, 191s] ≈ [−1.004, 2.996], so 3.0 is clipped by about 0.004.)
3. **Boundary.** A weight matrix has one row 100× larger than the others; you use one per-tensor scale at 4 bits. What happens and what fixes it? — The scale follows the big row, so the small rows get only a few levels (often round to 0). Per-channel scales fix it (example: 22.43% → 11.15% weight error at 4 bits); Jacob §3 names this failure mode.
4. **Transfer.** Your accelerator supports per-tensor activations and per-channel weights only. Which choice for activations: symmetric or asymmetric? For weights? — Asymmetric activations (tighter range for skewed data; its correction term is cheap when weights are symmetric), symmetric per-channel weights (no data-dependent cross term) (Nagel §2.4.1, §2.4.2).
5. **Hand calculation (memory).** A 13B model in int4 with one fp16 scale per 64 weights: bits per weight and total? — 4 + 16/64 = 4.25 bits; 13e9 × 4.25 / 8 = 6.906 GB, versus 26 GB in fp16.

## Chinese terminology

| English | 中文 |
|---|---|
| quantization | 量化 |
| dequantization | 反量化 |
| bit width | 位宽 |
| scale (factor) | 缩放因子（步长） |
| zero-point | 零点 |
| uniform affine quantization | 均匀仿射量化 |
| symmetric / asymmetric quantization | 对称量化 / 非对称量化 |
| clipping range | 裁剪范围 |
| clipping error / rounding error | 裁剪误差 / 舍入误差 |
| per-tensor / per-channel / per-group | 逐张量 / 逐通道 / 分组 |
| granularity | 粒度 |
| integer-only inference | 纯整数推理 |
| accumulator | 累加器 |
| requantization | 再量化 |
| fixed-point multiplier | 定点乘数 |
| simulated (fake) quantization | 模拟量化（伪量化） |
| static / dynamic quantization | 静态 / 动态量化 |
| calibration | 校准 |
| outlier | 离群值 |
| batch-norm folding | 批量归一化折叠 |
| multiply-accumulate (MAC) | 乘加运算（MAC） |
| non-uniform quantization | 非均匀量化 |

## Pitfalls for the writer

- The 16× matmul cost reduction is Nagel et al.'s hardware-cost statement, not a measured speedup.
- 30×/116× are 45 nm circuit figures quoted by Gholami from Horowitz, for additions only.
- "4×–8× in practice" is Gholami's general statement, not a specific benchmark.
- Jacob's sign convention r = S(q − Z) differs from Gholami's Q(r) = Int(r/S) − Z; use Nagel/Jacob's form in equations.
- Per-group overhead: the 4.125 bits is our arithmetic (one fp16 scale per 128 weights, no zero-point).
- Example errors are synthetic relative errors, not accuracy.
- Do not say LLM.int8() or GPTQ details here beyond one preview sentence; they belong to `post-training-quantization`.
