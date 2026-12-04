# quantization-aware-training — fact sheet (batch 018)

## Scope

**This article answers:** what quantization-aware training (QAT) is: training (usually fine-tuning a trained float model) with quantization simulated in the forward pass by fake-quant (quantize-dequantize) nodes; why rounding has no useful gradient and how the straight-through estimator (STE) gets around it; how the step size (scale) itself can be learned (LSQ); why batch-norm folding must be simulated during QAT; when QAT beats post-training quantization (mainly at 4 bits and below, and for activations); and what QAT costs (training time, labelled data, hyper-parameters).

**Neighbouring topics (catalogue IDs):**
- `quantization` (018 sibling, unpublished): the uniform affine quantizer, scale and zero-point, granularity, integer-only matmul. Assumed here; recapped in one paragraph.
- `post-training-quantization` (018 sibling, unpublished): calibration, CLE, AdaRound, GPTQ/AWQ, LLM outliers. Here only as the baseline QAT is compared with.
- `knowledge-distillation` (later, unpublished): mentioned once (LSQ + distillation).
- `pruning` (018 sibling, this pair): mentioned once as another compression route.
- Published and linkable: `batch-normalization`, `backpropagation`, `automatic-differentiation`, `computational-graphs`, `floating-point`, `mixed-precision`, `qlora`, `adam`, `gpu-memory`, `memory-bandwidth`, `matrix-multiplication`, `relu`.

## Kind and level

`engineering`, level `intermediate`.

## Sources actually read (2026-12-04)

All arXiv PDFs downloaded and read as `pdftotext` output.

| ID | What was read |
|---|---|
| `bengio-ste-2013-scoped-018` (new) | arXiv:1308.3432v1 (15 Aug 2013), whole paper: abstract, §1–1.2, §2 noisy rectifier and §2.2 STS units, §3 unbiased estimator (Theorem 1, Corollary 1), §4 straight-through estimator (Eq. 13), §5 conditional-computation experiments with Fig. 2 table, §6 conclusion, Appendix A.1–A.4. |
| `esser-lsq-2020-scoped-018` (new) | arXiv:1902.08153v3 (7 May 2020, ICLR 2020 version): abstract, §1 with Table 1 (also read in `pdftotext -layout`), §2 (Eq. 1–2 quantizer, §2.1 step-size gradient Eq. 3 and Fig. 2 caption, §2.2 gradient scale Eq. 4, §2.3 training Eq. 5), §3.1–3.7 (weight decay Table 2, comparison, accuracy vs model size Fig. 3, gradient-scale impact Table 3, cosine LR, quantization error, distillation), §4 conclusions. Not read: Appendix A (derivation of the gradient scale), Table 4 values in detail. |
| `jacob-integer-only-inference-2018-scoped-018` (reused row from sibling) | arXiv:1712.05877v1. For this article re-read §3 opening, §3.1 (Eq. 12–13, EMA ranges, delay activation quantization, Algorithm 1), §3.2 (Eq. 14 BN folding), Fig. 1.1 caption, §4.1.1 Table 4.1. |
| `nagel-quantization-white-paper-2021-scoped-018` (reused row from sibling) | arXiv:2106.08295v1. For this article read §2.3 and §2.3.1 (simulation, Eq. 9–12), all of §4 (4.1 STE Eq. 36–40, 4.2 BN folding and Table 7, 4.3 initialization Tables 8–9 and Fig. 11 caption, 4.4 standard pipeline Fig. 12, 4.5 experiments Table 10), §5 conclusions, and Table 6 of §3.6 for the PTQ comparison. The shared row's note (written by the sibling) says §4 was not read; that refers to the sibling's reading only. |

## Key claims

1. QAT models the quantization noise during training through simulated quantization operations, which lets the model find better solutions than PTQ; the price is the usual cost of training: longer time, labelled data and hyper-parameter search. [nagel §4 opening, §5]
2. Nagel et al. treat PTQ as the first tool; PTQ may not be enough at 4 bits and below, especially for activations, and QAT is the fallback. [nagel §4 opening]
3. Simulated (fake) quantization inserts quantizer blocks into a float graph: between the weights and the convolution, and after the activation function; input and output of a quantizer are floats, but the output lies on the quantization grid; the bias is often left unquantized. [nagel §2.3]
4. Jacob et al. keep all weights and biases in floating point so that small updates accumulate, while the forward pass simulates the integer rounding of inference; backpropagation runs as usual. [jacob §3]
5. Jacob et al.'s workflow (Algorithm 1): build the float training graph, insert fake-quantization ops where tensors will be downcast at inference, train until convergence, then build and run the integer inference graph. [jacob §3.1 Algorithm 1]
6. Jacob et al. set weight ranges from min and max of the weights (int8 restricted to [−127, 127]); activation ranges are tracked with an exponential moving average, and activation quantization is disabled for the first 50 thousand to 2 million steps so ranges can settle. [jacob §3.1]
7. The derivative of round-to-nearest is zero or undefined everywhere, which makes plain gradient training impossible through a quantizer. [nagel §4.1]
8. The straight-through estimator treats the rounding operator's gradient as 1; for a clipped quantizer the resulting gradient with respect to the input is 1 inside the grid range and 0 outside. [nagel §4.1 Eq. 36–37; esser §2.3 Eq. 5]
9. Bengio, Léonard and Courville (2013) named the straight-through estimator: back-propagate through a hard threshold as if it were the identity; they attribute the idea to Hinton's 2012 Coursera lecture (15b). [bengio §4]
10. Bengio et al. note that the STE is clearly biased; for a single layer it has the right sign, which is not guaranteed through several hidden layers. [bengio §4]
11. Bengio et al. studied stochastic binary neurons for conditional computation, not weight quantization; in their MNIST gating experiment the straight-through units gave the best validation and test error (1.42% and 1.39%). [bengio §5 Fig. 2, §6]
12. LSQ defines v̄ = round(clip(v/s, −Q_N, Q_P)) and v̂ = v̄·s; for b bits, Q_N = 0, Q_P = 2^b − 1 for unsigned activations and Q_N = 2^(b−1), Q_P = 2^(b−1) − 1 for signed weights. [esser §2 Eq. 1–2]
13. LSQ learns the step size s with the gradient of Eq. 3 (round(v/s) − v/s inside the range, −Q_N or Q_P outside), derived by applying the STE only to the round function; unlike earlier methods, this gradient grows as v nears a transition point between levels. [esser §2.1, Fig. 2]
14. LSQ initialises each step size to 2⟨|v|⟩/√Q_P and multiplies the step-size gradient by g = 1/√(N_W·Q_P) for weights (N_F features for activations), to balance step-size updates against weight updates. [esser §2.1–2.2]
15. Without the gradient scale, LSQ's 2-bit ResNet-18 did not converge at the normal learning rate; the best unscaled run was 3.4 points below baseline. [esser §3.4]
16. LSQ fine-tunes from a trained float model, keeps first and last layers at 8 bits, trains 2-, 3- and 4-bit networks for 90 epochs and 8-bit for 1 epoch on ImageNet. [esser §2.3]
17. LSQ ResNet-18 ImageNet top-1: full precision 70.5; 2-bit 67.6, 3-bit 70.2, 4-bit 71.1, 8-bit 71.1. [esser Table 1]
18. LSQ's learned step sizes did not minimise quantization error (MSE, MAE or KL); the authors conclude that fitting the quantizer to the data distribution may not be optimal for the task. [esser §3.6, §4]
19. LSQ combined with distillation from a full-precision teacher let 3-bit networks reach full-precision accuracy. [esser §3.7] (One sentence; distillation is a later topic.)
20. Later QAT work learns scale and zero-point with the STE (Nagel cites Esser et al.; Jain et al.; Bhalgat et al.); earlier work updated ranges each iteration from min–max. Nagel et al. recommend learnable quantization parameters, with a lower learning rate for them under SGD, or an adaptive optimizer such as Adam. [nagel §4.1, §4.4]
21. Batch norm is folded into the preceding linear layer for inference: W̃ = γW/√(σ² + ε), b̃ = β − γμ/√(σ² + ε); QAT must simulate this, quantizing the weights after scaling. [jacob §3.2 Eq. 14; nagel §2.3.1 Eq. 9–12]
22. With per-tensor quantization, training with BN unfolded and folding only at deployment trains the network against the wrong noise; static folding from a converged model works well and was on par or better than Jacob et al.'s double-forward correction in Nagel's Table 7; with per-channel weights the BN scale can be absorbed into the per-channel scale. [nagel §4.2, Table 7, Eq. 41]
23. Nagel et al.'s standard QAT pipeline: start from a pre-trained model, apply CLE if needed, add quantizers (symmetric weights, asymmetric activations, per-channel weights if supported), set ranges with MSE, make quantization parameters learnable, train. [nagel §4.4, Fig. 12]
24. Initialization matters less than training length: for 4-bit ResNet-18 weights, naive min-max PTQ gives 0.12% and MSE-initialised PTQ 18.58% ImageNet accuracy, but after 20 epochs of QAT both reach about 69.6–69.8%. [nagel §4.3 Table 8]
25. QAT vs PTQ in Nagel's tables (ResNet-18, FP32 69.68): PTQ pipeline per-tensor W4A8 68.62 (Table 6); QAT per-tensor W4A8 69.76 and W4A4 68.32 (Table 10). PTQ results for W4A4 are not reported in Table 6. [nagel Tables 6, 10]
26. With QAT, W8A8 and W4A8 for networks without depth-wise separable convolutions are on par with or above float, possibly from the regularizing quantization noise or the extra fine-tuning; W4A4 drops a little but stays within 1%; depth-wise separable networks lose more (up to about 5% at W4A4 even per-channel). [nagel §4.5]
27. QAT with range learning kept all BERT-base activations at 8 bits, which PTQ could not; W4A8 stays within 1% of the GLUE score. [nagel §4.5]
28. Nagel et al. trained the vision models for 20 epochs on ImageNet in their QAT experiments (DeepLabV3 80 epochs, EfficientDet 20 epochs on COCO), with Adam. [nagel §4.5]
29. Jacob et al. report 8-bit integer-only ResNet-50 at 74.9% versus 76.4% float (within 2%), trained with their simulated quantization. [jacob §4.1.1 Table 4.1]
30. Jacob et al. found plain train-then-quantize works for large models but loses significant accuracy for small ones. [jacob §3.1]

## Equations

$$\hat{v}=s\cdot\operatorname{clip}\!\left(\left\lfloor \tfrac{v}{s}\right\rceil,\,-Q_N,\,Q_P\right)$$
v real value (weight or activation), s step size (scale), ⌊·⌉ round to nearest, Q_N and Q_P number of negative and positive levels. LSQ Eq. 1–2 (clip and round in LSQ's order are equivalent for integer bounds). In example.py, Q_N = Q_P = 2^(b−1) − 1 (restricted symmetric grid).

$$\frac{\partial \hat{v}}{\partial v}\approx\begin{cases}1 & -Q_N\le v/s\le Q_P\\ 0 & \text{otherwise}\end{cases}$$
STE. LSQ Eq. 5, Nagel Eq. 37.

$$\frac{\partial \hat{v}}{\partial s}=\begin{cases}\left\lfloor v/s\right\rceil-v/s & -Q_N< v/s< Q_P\\ -Q_N & v/s\le -Q_N\\ Q_P & v/s\ge Q_P\end{cases}$$
LSQ Eq. 3 (Nagel Eq. 38 is the same).

$$W_{\text{fold}}=\frac{\gamma\,W}{\sqrt{\sigma^{2}+\epsilon}},\qquad b_{\text{fold}}=\beta-\frac{\gamma\,\mu}{\sqrt{\sigma^{2}+\epsilon}}$$
Per output channel; γ, β learned BN scale and shift, μ and σ² running mean and variance. Nagel Eq. 11–12; Jacob Eq. 14.

## Worked example (example.py, numpy only, about 2 s with one BLAS thread)

Synthetic: a fixed random teacher network (10 → 24 tanh → 3) labels Gaussian points; student MLP 10 → 32 ReLU → 3, trained with full-batch Adam (lr 0.01) for 1500 steps on 3000 points. Weight-only quantization of both layers, per-tensor, restricted symmetric grid (Q = 2^(b−1) − 1: 127 levels each side at 8 bits, 7 at 4 bits, 1 at 2 bits, so 2 bits means the three values −s, 0, s). Activations stay float.

Prints (exact):
- Float: train 0.946, test 0.839; majority class 0.401.
- Finite-difference slope of round() at 0.3: 0.0; STE uses 1.0.
- Test accuracy, PTQ min-max / PTQ MSE / QAT (STE + learned step, LSQ init and gradient scale, Adam lr 0.002, 600 steps): 8-bit 0.839 / 0.841 / 0.838; 4-bit 0.747 / 0.783 / 0.831; 2-bit 0.452 / 0.424 / 0.762.
- Control (float trained 600 more steps, then PTQ MSE): 4-bit 0.778, 2-bit 0.441 (float itself 0.838). So QAT's gain is not from the extra steps.
- 2-bit learned steps vs MSE-optimal steps for the final weights: w1 1.454 vs 1.608; w2 1.271 vs 1.324. Levels used [−1, 0, 1], 37% zeros in w1.
- BN folding identity holds (max difference below 1e-12: True). 4-bit per-tensor output error: quantize W then apply BN 8.23%; fold then quantize 10.21% (mismatch between an unfolded training graph and deployment).
- Training steps: float 1500, PTQ 0, QAT 600 per bit width (40% of the float run).

Limits: toy task, weights only, no activation quantization, no integer kernel, one seed; 2-bit here is ternary; accuracy differences of about 0.01 are within noise.

## Exercises (with answers)

1. **Understanding.** Why can't you back-propagate through round() directly, and what does the STE do instead? — Its derivative is 0 almost everywhere (undefined at half-integers), so no signal reaches the weights; the STE uses 1 inside the clipping range and 0 outside (Nagel Eq. 36–37). The example's finite difference at 0.3 gives 0.0.
2. **Hand calculation.** 2-bit signed LSQ grid (Q_N = 2, Q_P = 1), s = 0.5. For v = 0.3, v = 0.6 and v = −1.4: v̂, ∂v̂/∂v (STE) and ∂v̂/∂s. — v/s = 0.6 → round 1 → v̂ = 0.5; inside, ∂v̂/∂v = 1; ∂v̂/∂s = 1 − 0.6 = 0.4. v = 0.6: v/s = 1.2 ≥ Q_P → clipped, v̂ = 0.5; ∂v̂/∂v = 0; ∂v̂/∂s = Q_P = 1. v = −1.4: v/s = −2.8 ≤ −2 → v̂ = −1.0; ∂v̂/∂v = 0; ∂v̂/∂s = −Q_N = −2.
3. **Boundary / counterexample.** A colleague sees 8-bit PTQ lose 0.2 points and proposes QAT. Good idea? — Usually not worth it: Nagel et al. find PTQ at 8 bits within 0.7% of float for all their models (Table 6 text) and QAT costs a training run; in the example 8-bit PTQ (0.839/0.841) equals QAT (0.838). QAT pays off at 4 bits and below (0.783 → 0.831 at 4 bits; 0.452 → 0.762 at 2 bits).
4. **Evidence judgment.** QAT gives +4.8 points at 4 bits in the toy. Could it be just 600 more training steps? — The control trains the float model 600 more steps and then applies PTQ: 0.778, no better than 0.783. So the gain comes from training against the quantizer. Nagel et al. also raise the extra-fine-tuning explanation for QAT results above float (§4.5).
5. **Transfer.** You will deploy a CNN with BN on an accelerator that supports only per-tensor weights. How should QAT handle BN? — Fold BN into the weights during QAT (static folding from the converged model) and quantize the folded weights; otherwise training sees different noise than deployment (Nagel §4.2; example 8.23% vs 10.21%). With per-channel weights BN can stay and be absorbed into the per-channel scales.
6. **Hand calculation (gradient scale).** A layer has 4096 weights at 4 bits signed (Q_P = 7). LSQ's g? — 1/√(4096·7) = 1/√28672 ≈ 1/169.3 ≈ 0.0059.

## Chinese terminology

| English | 中文 |
|---|---|
| quantization-aware training (QAT) | 量化感知训练 |
| post-training quantization (PTQ) | 训练后量化 |
| fake quantization / simulated quantization | 伪量化 / 模拟量化 |
| quantize-dequantize | 量化再反量化 |
| straight-through estimator (STE) | 直通估计器 |
| step size (scale) | 步长（缩放因子） |
| learned step size quantization (LSQ) | 可学习步长量化（LSQ） |
| gradient scale | 梯度缩放系数 |
| clipping range | 裁剪范围 |
| batch-norm folding | 批量归一化折叠 |
| running mean / variance | 滑动均值 / 方差 |
| exponential moving average | 指数滑动平均 |
| per-tensor / per-channel | 逐张量 / 逐通道 |
| bit width | 位宽 |
| ternary | 三值 |
| knowledge distillation | 知识蒸馏 |
| depth-wise separable convolution | 深度可分离卷积 |

## Pitfalls for the writer

- The STE was named by Bengio et al. for stochastic binary neurons, credited by them to Hinton's lecture; do not say Bengio et al. invented QAT or applied it to quantization.
- "QAT beats PTQ" is a statement about low bit widths; at 8 bits the sources show PTQ is usually enough.
- Nagel's PTQ (Table 6) and QAT (Table 10) numbers come from different pipelines and run counts (5 vs 3 runs); compare cautiously.
- LSQ's 3-bit = full precision claim needs distillation (Table 4); without it 3-bit ResNet-18 is 70.2 vs 70.5.
- Results above float after QAT may be regularization or extra fine-tuning (Nagel says "could be").
- Toy numbers: one seed, weights only, ternary at "2 bits".
