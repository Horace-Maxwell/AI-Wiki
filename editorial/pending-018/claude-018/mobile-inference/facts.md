# mobile-inference — fact sheet (batch 018)

## Scope

**This article answers:** what mobile inference is (running a trained model on a phone or tablet); how architectures are made cheap enough (depthwise separable convolution, width and resolution multipliers, inverted residuals — only as much as needed, since `mobilenet` and `efficient-architectures` are published); why operation counts do not predict phone latency; how runtimes work (TensorFlow Lite interpreter and delegates, graph partitioning and CPU fallback, NNAPI, Core ML compute units and precision); hardware heterogeneity and software fragmentation (CPU big.LITTLE clusters, GPU, DSP, NPU; vendor SDKs); float vs int8 on phones; thermal throttling, battery and how to benchmark fairly (MLPerf Mobile run rules); and on-device LLMs only as far as the Core ML docs support (memory pressure of >1B models, stateful KV cache).

**Neighbouring topics (catalogue IDs):**
- `edge-ai` (sibling, same pair): microcontrollers, TinyML, split computing.
- `mobilenet`, `efficient-architectures` (published, link): full derivations of depthwise separable convolution and inverted residuals. Here only the cost ratio and one table.
- `quantization`, `post-training-quantization` (published, link): int8 mechanics.
- `inference-latency` (published, link): latency definitions, percentiles.
- `memory-bandwidth`, `kv-cache` (published, link): decode is limited by reading weights; the KV cache.
- `quantization-aware-training`, `pruning`, `knowledge-distillation`, `onnx` (018; published by the time writing finished, so linked in the articles).
- `browser-inference`, `ml-containers` (later): inline code only.
- Also linkable: `model-compilation`, `operator-fusion`, `profiling`, `neural-architecture-search`, `gpu-computing`, `mixed-precision`.

## Kind and level

`engineering`, level `intermediate`.

## Sources actually read (2026-12-04)

PDFs fetched with WebFetch (binary saved) and read as `pdftotext` output; documentation files fetched as raw Markdown from fixed Git tags with curl and read in full.

| ID | What was read |
|---|---|
| `howard-mobilenet-v1-architecture` (existing row, reused unchanged) | arXiv:1704.04861v1. Read abstract, §1, §2, §3.1–3.4 with Eq. 1–7 and Tables 2–6. Used only §3 formulas and Tables 2–3 (no benchmark accuracies, consistent with the existing row's note). |
| `sandler-mobilenetv2-arxiv-scoped-018` | arXiv:1801.04381v4 (21 Mar 2019). New row because the existing rows point at the CVF copy, which returned HTTP 403. Read abstract, §3.1, §3.3, §4 opening, §5.1, Table 3 caption, §6.1 with Table 4. |
| `ignatov-ai-benchmark-2019-scoped-018` | arXiv:1910.06663v1 (15 Oct 2019). Read abstract, §1, §2 opening (four SoC generations), §3 opening, §3.1 (NNAPI 1.2), §3.2 (TFLite delegates), §3.3 (GPU delegate, NNAPI flaws, market fragmentation), §3.4 (float vs quantized). Not read: §2.1–2.6 vendor details beyond skimming, §4 benchmark design, §5–§7 results. |
| `reddi-mlperf-mobile-2022-scoped-018` | arXiv:2012.02328v4 (6 Apr 2022; MLSys 2022). Read abstract, §1, §2 (2.1–2.5), §5 code-path paragraph, §6.1 (run rules: test control, thermal throttling, cooldown, battery), §7.2 end, §7.3, §7.4, §7.5, the power paragraph in the future-work section and the artifact run-time state line. Not read: §3–§4 task and model details, §7.1 figures, other appendices. |
| `tflite-performance-docs-v2-15-scoped-018` | TensorFlow repository tag v2.15.0, `tensorflow/lite/g3doc/performance/`: `delegates.md` (whole), `implementing_delegate.md` (sections up to "Implementing your own Custom delegate"), `best_practices.md` (whole), `coreml_delegate.md` (opening and supported devices/models). `gpu.md` and `nnapi.md` were not used. |
| `coremltools-docs-8-0-scoped-018` | apple/coremltools tag 8.0, `docs-guides/source/`: `typed-execution.md` (whole), `load-and-convert-model.md` ("Set the Compute Units" section), `opt-overview.md` (whole), `stateful-models.md` (opening, "Applications" section). Not read: Apple's developer site, `model-prediction.md`. |
| `litert-readme-v1-4-0-scoped-018` | google-ai-edge/LiteRT tag v1.4.0 (committed 2025-06-30), `README.md`, whole. |

## Key claims

1. A depthwise separable convolution splits a standard convolution into a depthwise convolution (one filter per input channel) and a 1×1 pointwise convolution that combines channels. [mnv1 §3.1]
2. Standard convolution costs $D_K^2 M N D_F^2$ multiply-adds; depthwise separable costs $D_K^2 M D_F^2 + M N D_F^2$; the ratio is $1/N + 1/D_K^2$, so 3×3 kernels use 8 to 9 times less computation. [mnv1 §3.1, Eq. 2, 5]
3. Mult-adds alone are not enough; operations must be efficiently implementable. 1×1 convolutions map directly to GEMM without the im2col reordering; MobileNet puts 94.86% of its mult-adds and 74.59% of its parameters in 1×1 convolutions (the text says 95% of computation time). [mnv1 §3.2, Table 2]
4. A width multiplier α thins every layer and cuts cost and parameters by roughly α²; a resolution multiplier ρ cuts cost by ρ². For one layer (Dk=3, M=N=512, DF=14): 462 M mult-adds standard, 52.3 M separable, 29.6 M with α=0.75, 15.1 M with ρ=0.714; parameters 2.36 M, 0.27 M, 0.15 M, 0.15 M. [mnv1 §3.3–3.4, Table 3]
5. MobileNetV2 builds on inverted residual bottlenecks; its block costs h·w·d′·t(d′+k²+d″) multiply-adds; the base network has 300 M multiply-adds and 3.4 M parameters; it uses ReLU6 for robustness with low-precision computation. [mnv2 §3.3, §4]
6. On one large core of a Pixel 1 with TF-Lite: MobileNetV2 72.0% top-1, 300 M MAdds, 75 ms; MobileNetV1 70.6%, 575 M, 113 ms; NASNet-A 74.0%, 564 M, 183 ms. Similar MAdds can mean very different latency. [mnv2 Table 4]
7. With inverted residuals, inference memory is dominated by the small bottleneck tensors, not the expanded inner tensors. [mnv2 §5.1]
8. By default TensorFlow Lite runs CPU kernels optimized for Arm Neon; delegates hand parts of a model to accelerators such as GPUs and DSPs; the docs cite up to 5× latency speedup on GPU and up to 75% lower power on a Hexagon DSP in Google's experiments. [tfl delegates.md]
9. Delegates exist per platform: GPU (Android and iOS), NNAPI (Android 8.1+, may use GPU, DSP or NPU), Hexagon (older Android), Core ML (iPhones/iPads with Neural Engine, A12 or later). A delegate given a model type it does not support rejects all ops and the model runs entirely on CPU. [tfl delegates.md; coreml_delegate.md]
10. TensorFlow Lite partitions the graph: ops the delegate supports are grouped into partitions, each replaced by a delegate node; the rest run on the CPU. Each switch between delegate and main graph costs memory copies (e.g., GPU to CPU), which can offset the gains, so multiple partitions are undesirable. [tfl implementing_delegate.md; aib §3.2]
11. NNAPI's weaknesses (2019): updates bundled with OS updates (up to a year for new drivers); an unsupported op computed on CPU between two accelerated parts "ruins the performance". [aib §3.3]
12. Mobile hardware is fragmented: the 30 most popular SoC designs covered 51% of the market and 225 SoCs covered 95%; most will never get NNAPI drivers, but about 23% have GPUs at least 2× faster than their CPUs, which motivated the GPU delegate. [aib §3.3]
13. The GPU delegate compiles shader programs, which can take milliseconds to seconds; apps hide this at model load. [aib §3.3]
14. Converting FP16 to int8 cuts size and RAM 4× and may speed execution 2–3× and save energy, but accuracy loss ranges from small to near-total depending on the task; there was no general recipe. Do not compare a float model on one device with a quantized model on another. [aib §3.4]
15. Mobile AI accelerator performance nearly doubled with each SoC generation in 2017–2019; AI Benchmark groups SoCs into four generations by NNAPI support and model types accelerated. Only 4 commercial phones had NNAPI drivers as of September 2018. [aib abstract, §1, §2]
16. Delegates usually compute at a different precision than the CPU, so small accuracy differences are expected; each delegate supports a fixed op set and behaves differently per device (NNAPI may use an Edge TPU on a Pixel and a DSP elsewhere), so benchmark on target devices. [tfl delegates.md]
17. More threads can speed up kernels but use more power and add variability; an isolated 2× speedup can become slower than single-threaded when another app runs. [tfl best_practices.md]
18. Core ML's compute_units: ALL (default: Neural Engine, CPU, GPU), CPU_ONLY, CPU_AND_GPU, CPU_AND_NE. [cml load-and-convert-model.md]
19. The Core ML runtime partitions a network into Neural Engine, GPU and CPU sections; GPU and NE use float16, CPU float32; the partition varies with hardware and software versions. ML programs are typed float16 by default; a float32-typed model can run on CPU and GPU but not the NE. [cml typed-execution.md]
20. Core ML compression options: palettization (1–8 bits), linear quantization (int4/int8 weights, int8 activations), pruning. Gains depend on whether the model is compute- or memory-bound and on the compute unit; some backends decompress weights before running, giving float16 latency; W8A8 can be faster on the NE of newer chips (A17 Pro, M4). Models above 1 B parameters may need compression to run reasonably on an iPhone. [cml opt-overview.md]
21. From iOS 18 / macOS 15 Core ML models can hold state; a transformer language model can keep its key and value cache as state between token steps; the docs point to a Mistral 7B example on a MacBook Pro GPU. [cml stateful-models.md]
22. A phone SoC typically contains a CPU cluster (often heterogeneous big.LITTLE cores), GPU, DSP, NPU and other units; any can run ML, which makes fair benchmarking hard. Software is fragmented across OSs, vendor SDKs and generic frameworks such as TFLite and NNAPI; NNAPI can be about 10% slower than vendor back ends, or 7× slower with buggy support. OEM software updates lag by months. [mlperf §1, §2.1–2.5]
23. MLPerf Mobile run rules: single-stream mode reports 90th-percentile latency over at least 1,024 samples and at least 60 s; heavy models can trigger thermal throttling, so the phone needs ventilation and 20–25 °C room temperature; 0–5 minute cooldown between tests and 10 minutes between suite runs; run on battery after a full charge to avoid power-saving mode. [mlperf §6.1]
24. MLPerf Mobile does not measure power; most smartphone chipsets are capped at about 3 W TDP, an artificial thermal/power ceiling. [mlperf future-work section]
25. Vendors use several accelerators at once (accelerator-level parallelism) for throughput, but rarely in latency-bound single-stream mode because coordination overhead becomes a bottleneck; the CPU orchestrates and does pre/post-processing. [mlperf §7.2–7.3]
26. Vision tasks on phones use INT8 heavily for speed and battery; NLP used FP16 because many AI engines lacked efficient support for non-vision tasks. [mlperf §7.5]
27. Between two benchmark rounds six months apart, latency improved by up to 12× (2× on average), largely through the software stack. [mlperf abstract, §1]
28. LiteRT is the name under which the TensorFlow Lite interpreter API now ships; a newer LiteRT Next CompiledModel API (alpha in mid-2025) aims at automatic accelerator selection without explicit delegates, with NPU access via an early-access program. [litert README v1.4.0]

## Equations

$$\frac{D_K^2MD_F^2+MND_F^2}{D_K^2MND_F^2}=\frac{1}{N}+\frac{1}{D_K^2}$$
Cost of depthwise separable relative to standard convolution. $D_K$ kernel size, $M$ input channels, $N$ output channels, $D_F$ feature-map side. Howard et al. §3.1.

$$T=\sum_{i=1}^{n}t_i+s\,t_{\text{copy}}$$
Our simple delegate model: $t_i$ is op $i$'s time on the unit it runs on (accelerator or CPU), $s$ the number of hand-offs between CPU and accelerator, $t_{\text{copy}}$ the cost of one hand-off. Motivated by the TFLite docs (partition switches cost copies); constants invented.

## Worked example (example.py, numpy only, ~0.1 s)

1. One 3×3 layer, 512→512, 14×14: standard 462.4 M mult-adds, 2.36 M params; separable 52.3 M, 0.27 M; +width 0.75: 29.6 M, 0.15 M; +resolution 10/14: 15.1 M, 0.15 M. Ratio 0.1131 = 1/512 + 1/9. (Reproduces Howard Table 3.)
2. 60-op graph, CPU 0.5 ms/op, accelerator 0.08 ms/op, 0.4 ms per CPU↔accelerator switch (invented). CPU only 30.0 ms. All supported 5.6 ms (1 partition, 2 switches). 1 unsupported op in the middle 6.8 ms (2 partitions, 4 switches). 3 unsupported clustered at the end 6.9 ms (1 partition, 2 switches). 3 scattered 9.3 ms (4 partitions, 8 switches). 10 scattered 17.8 ms (11 partitions, 22 switches).
3. Thermal model (invented: ambient 25 °C, throttle above 45 °C, recover below 42 °C, R=6 K/W, C=6 J/K, idle 0.3 W, dynamic 4.5 W × f³, 20 ms at full clock, clock levels 1.0/0.8/0.6/0.45), 600 s:
   - As fast as possible: first throttle at 43 s; first 10 s 50.0 fps at 20.0 ms; last 60 s 41.9 fps at 24.6 ms average latency; max temp 45.0 °C; energy per inference 96.0 → 75.4 mJ; one hour at that rate 150,690 inferences, 21.0% of a 15 Wh battery.
   - Capped at 15 fps: never throttles; 15.0 fps at 20.0 ms throughout; max 34.9 °C; 110.0 mJ per inference (idle power is spread over fewer inferences); one hour 54,000 inferences, 11.0% of the battery.
4. LLM weights and decode bound at an invented 50 GB/s: 1B params fp16 2.00 GB ≤ 25.0 tok/s, int8 1.00 GB ≤ 50.0, int4 + fp16 scale per 32 (4.5 bits) 0.56 GB ≤ 88.9; 3B: 6.00/8.3, 3.00/16.7, 1.69/29.6; 7B: 14.00/3.6, 7.00/7.1, 3.94/12.7.

Hand checks: (2) 4.8 + 0.8 = 5.6; 59×0.08 + 0.5 + 4×0.4 = 6.82. (3) 0.3 + 4.5 = 4.8 W / 50 fps = 96 mJ; capped busy 0.3 → 1.65 W / 15 = 110 mJ; steady temp 25 + 1.65×6 = 34.9 °C; uncapped would settle at 25 + 4.8×6 = 53.8 °C > 45; time constant RC = 36 s, crossing 45 °C at 36 ln(28.8/8.8) ≈ 42.7 s. (4) 1e9 × 2 B = 2 GB; 50/2 = 25.

Limits: invented constants; the thermal model is one lumped node with cubic dynamic power, not a real phone; the decode bound ignores compute, KV cache and activation traffic.

## Exercises (with answers)

1. **Understanding.** Why can two networks with similar multiply-add counts have very different phone latency? — Latency depends on how operations map to kernels and memory (1×1 convolutions map straight to GEMM; other structures may not), on the runtime and on which unit runs them. MobileNetV1 575 M MAdds 113 ms vs NASNet-A 564 M MAdds 183 ms on one Pixel 1 core (MobileNetV2 Table 4).
2. **Hand calculation.** 3×3 depthwise separable vs standard, 256→256, 28×28. — Standard 9·256·256·784 = 462.4 M; separable 9·256·784 + 256·256·784 = 1.806 M + 51.38 M = 53.2 M; ratio 0.1150 = 1/256 + 1/9.
3. **Hand calculation (delegate).** In the 60-op model, 2 unsupported ops adjacent in the middle: latency? — 58×0.08 + 2×0.5 = 4.64 + 1.0 = 5.64; 2 partitions → 4 switches = 1.6 → 7.24 ms.
4. **Boundary.** Is delegating to an accelerator always faster than the CPU? — No: if unsupported ops are scattered, switch copies dominate (10 scattered: 17.8 ms vs 5.6 ms all-supported; with costlier copies it can exceed CPU-only 30 ms); a model type the delegate does not support runs fully on CPU; NNAPI drivers can be slow or buggy (MLPerf: 7×). Benchmark per device.
5. **Transfer.** Benchmarking a phone model for a sustained camera feature: what protocol? — Run long enough to reach thermal steady state (minutes, not seconds), report percentiles, control ambient temperature and ventilation, run on battery with a full charge, cool down between runs (MLPerf §6.1), and report the unit/framework/precision used. Compare same precision on both devices (AI Benchmark §3.4).

## Chinese terminology

| English | 中文 |
|---|---|
| mobile inference / on-device inference | 移动端推理 / 端侧推理 |
| depthwise / pointwise convolution | 逐通道卷积 / 逐点卷积 |
| depthwise separable convolution | 深度可分离卷积 |
| width / resolution multiplier | 宽度系数 / 分辨率系数 |
| inverted residual | 倒残差 |
| multiply-add (MAdd) | 乘加 |
| runtime | 运行时 |
| delegate | 委托（delegate） |
| graph partitioning | 图划分 |
| CPU fallback | 回退到 CPU |
| system on a chip (SoC) | 片上系统（SoC） |
| neural processing unit (NPU) | 神经处理单元（NPU） |
| digital signal processor (DSP) | 数字信号处理器（DSP） |
| Neural Engine | 神经网络引擎（Neural Engine） |
| compute unit | 计算单元 |
| shader | 着色器 |
| thermal throttling | 热降频 |
| cooldown | 冷却 |
| thermal design power (TDP) | 热设计功耗（TDP） |
| accelerator-level parallelism | 加速器级并行 |
| palettization | 调色板化（查找表量化） |
| stateful model | 有状态模型 |
| KV cache | KV 缓存 |

## Pitfalls for the writer

- 5× GPU speedup and 75% DSP power reduction are "up to" figures from the TFLite docs' own experiments.
- AI Benchmark's NNAPI driver state and fragmentation numbers are 2019; MLPerf's are 2020–2021. Frame as of then.
- AI Benchmark says NNAPI 1.2 adds 60 new ops in §1 and 56 new operators in §3.1; do not quote either count.
- The "3 W TDP" is MLPerf authors' statement about most smartphone chipsets, not a spec.
- MobileNet Table 4 latency is on one Pixel 1 large core with an internal TF-Lite (2018); not a modern NPU.
- LiteRT naming: only say the TFLite interpreter API ships as LiteRT (README v1.4.0). Do not give rename dates.
- On-device LLMs: only the Core ML docs statements (>1B params memory, stateful KV cache, Mistral 7B on a Mac GPU). Decode bound in the example is our arithmetic with invented bandwidth.
- All example constants are invented; the thermal curve is illustrative.
