# edge-ai — fact sheet (batch 018)

## Scope

**This article answers:** what edge AI is (running a trained model on or next to the device that produces the data: sensors, cameras, microcontrollers, gateways); why people do it (latency, uplink bandwidth and radio energy, privacy, working without a network); what the constraints are on the smallest devices (KB–MB of SRAM and flash, milliwatt power, no operating system, no dynamic memory, fragmented chips and tool chains); how TinyML frameworks cope (TensorFlow Lite Micro: interpreter, fixed memory arena, memory planner; MCUNet/TinyEngine: code generation, model-level memory scheduling, in-place depthwise convolution, co-designed architecture search; MCUNetV2: patch-based inference); and splitting a network between device and cloud (Neurosurgeon).

**Neighbouring topics (catalogue IDs):**
- `mobile-inference` (sibling, same pair): phones, runtimes and delegates, NPUs, thermal throttling. This article only mentions phones as the middle tier.
- `quantization`, `post-training-quantization` (published, link): int8 arithmetic itself. Here only "models are deployed in int8".
- `inference-latency` (published, link): latency definitions and measurement.
- `pruning`, `knowledge-distillation`, `quantization-aware-training`, `onnx` (018; published in src/content/articles by the time writing finished, so linked in the articles).
- `browser-inference`, `ml-containers` (later): inline code only.
- `federated-learning` (group C, unpublished): training across devices; not covered here.
- Published and linkable: `mobilenet`, `efficient-architectures`, `neural-architecture-search`, `receptive-fields`, `model-compilation`, `operator-fusion`, `memory-bandwidth`, `model-serving`, `profiling`.

## Kind and level

`engineering`, level `intermediate`.

## Sources actually read (2026-12-04)

All PDFs were fetched with WebFetch (binary saved locally) and read as `pdftotext` output.

| ID | What was read |
|---|---|
| `david-tflm-2021-scoped-018` | arXiv:2010.08678v3 (13 Mar 2021; MLSys 2021). Read the whole paper text: abstract, §1–§7 including Tables 1–3 and Figures 1–5 captions. Reference list skimmed only. |
| `lin-mcunet-2020-scoped-018` | arXiv:2007.10319v2 (19 Nov 2020; NeurIPS 2020). Read abstract, §1, Table 1, §2, §3.1, §3.2 (code generation, model-adaptive memory scheduling Eq. 1–2, kernel specialization, in-place depthwise with Fig. 7), §4.1, §4.2 with Tables 2–4 and Fig. 8 caption, §4.3 and the Broader Impacts statement. Not read: §4.4–§4.5 ablations in detail, appendix/supplement. Tables were partly garbled by text extraction; only numbers stated in running text are used. |
| `lin-mcunetv2-2021-scoped-018` | arXiv:2110.15352v1 (28 Oct 2021; NeurIPS 2021). Read abstract, §1, Fig. 1–4 captions, §2, §3.1 opening and Table 1 caption. Not read: rest of §3.1, §3.2 (joint NAS), §4 experiments, appendix. |
| `kang-neurosurgeon-2017-scoped-018` | ASPLOS 2017, DOI 10.1145/3037697.3037698; read from a copy of the paper PDF hosted on a University of Cambridge course page (no author-hosted copy found; the ACM copy was not opened). Read abstract, §1, §2, §3 (3.1–3.2), §4 (4.1–4.4 incl. Fig. 5–9 captions, Table 3), §5 opening, §5.1, §5.2 with Algorithm 1, §6.4 opening, Table 4 and Fig. 11 captions. Not read: §5.3, §6.1–6.3 and 6.5 in detail, §7–§8. |
| `sandler-mobilenetv2-arxiv-scoped-018` | arXiv:1801.04381v4 (21 Mar 2019). For this article only §5.1 (memory-efficient inference, Eq. 2 and the t-way split of the bottleneck) and Table 3 caption. (The sibling article uses more.) |

## Key claims

1. TinyML is the field where embedded systems and machine learning meet; the models are very small (a few hundred KB) and run on microcontrollers or DSP subsystems continuously with little battery impact. [tflm §1]
2. The best-known TinyML application is keyword (wake-word) spotting, run as always-on inference on billions of devices; others include predictive maintenance, acoustic anomaly detection, visual object detection and activity recognition from sensors. [tflm §1]
3. The world had over 250 billion microcontrollers by the authors' 2020 source (IC Insights). [tflm §1; mcunet §1]
4. Embedded platforms often lack dynamic memory management, virtual memory, an operating system, a file system and floating-point hardware; a portable framework must not rely on them. [tflm §2.1]
5. Microcontrollers typically cost less than a few dollars and may need only a few milliwatts, versus watts for mobile and desktop CPUs. [tflm §2.3]
6. A big embedded system has a few MB of flash and at most about 1 MB of SRAM; a small one has a few hundred KB or less, often split between ROM and RAM. [tflm §2.3]
7. MCUNet's example MCU (STM32F746, Cortex-M7) has 320 kB SRAM and 1 MB flash; microcontroller memory is about three orders of magnitude smaller than a phone's and 5–6 orders smaller than a cloud GPU's; MCUs are bare-metal, with no OS and no DRAM. [mcunet §1, Table 1, §2]
8. SRAM limits the activations (read and write); flash limits the model weights (read-only). [mcunet §2]
9. On that MCU, ResNet-50 exceeds the storage limit by about 100×, MobileNetV2 exceeds peak memory by 22×, and even int8 MobileNetV2 exceeds it by 5.3× (not counting runtime buffers). [mcunet §1]
10. At similar ImageNet accuracy, MobileNetV2 has 4.6× fewer parameters than ResNet-18 but 1.8× larger peak activation, so parameter count alone does not make a model fit an MCU. [mcunet §1, Fig. 1]
11. Peak memory during layer-by-layer inference is the maximum, over operations, of the total size of inputs and outputs held at once. [mnv2 §5.1 Eq. 2; mcunetv2 §3.1]
12. In MobileNetV2 the first 5 blocks have much higher peak memory than the remaining 13; the memory-intensive early stage is about 8× higher than the rest, because resolution halves per stage (4× fewer pixels) while channels grow by 2× or less. [mcunetv2 §1–§2]
13. The first MobileNetV2 layer at 224×224 needs 3×224² + 32×112² bytes = 539 kB in int8, too much for an MCU. [mcunetv2 §2]
14. TensorFlow Lite Micro (TFLM) is an open-source interpreter-based inference framework that reuses the TensorFlow Lite model format and converter; models are stored as FlatBuffers that can be compiled into the binary as C arrays, because devices lack file systems. [tflm abstract, §3.3, §4.3.1]
15. TFLM's application supplies one contiguous memory arena; all allocation happens at initialization and none during invocation; TFLM supports no dynamic shapes. [tflm §4.1, §4.4]
16. TFLM plans intermediate buffers by their lifetimes and packs them with a first-fit decreasing bin-packing heuristic, since optimal packing is unsolved in general; offline-planned layouts are also possible. [tflm §4.4.2]
17. TensorFlow has over 1,400 operations, while TensorFlow Lite supports about 130, so a model may not export. [tflm §2.4, §3.3]
18. On a Cortex-M4 (Sparkfun Edge, 96 MHz, 1 MB flash, 0.38 MB RAM) TFLM's interpreter overhead was under 0.1% of cycles for the Visual Wake Words model and about 3–4% for a short hotword model; vendor-optimized CMSIS-NN kernels gave over 4× speedup on VWW and 7.7× on a HiFi Mini DSP, but only 25% on the hotword model. [tflm §5.1–5.2, Tables 1–2]
19. TFLM's interpreter code is under 2 KB; Table 3 reports total memory of 9.04 kB (small conv model), 12.80 kB (hotword) and 81.79 kB (VWW, of which 26.50 kB persistent). [tflm §5.3, Table 3]
20. MCUNet argues interpreters cost extra SRAM and flash for metadata (up to 65% of peak memory, 22% latency in their measurement) and replaces them with code generation (TinyEngine), compiling only the operators a model uses. [mcunet §2, §3.2]
21. TinyEngine plans memory from whole-network statistics rather than layer by layer, reducing memory 3.4× and speeding inference 1.7–3.3× versus TF-Lite Micro and CMSIS-NN. [mcunet abstract, §1, §3.2]
22. In-place depthwise convolution: since depthwise filters do not mix channels, each finished channel's output can overwrite an input channel, reducing activation memory from 2N to N+1 channels; this cut measured memory by 1.6×. [mcunet §3.2, Fig. 7]
23. MCUNet co-designs the architecture (TinyNAS, which first chooses a search space by input resolution and width, then searches) with the engine, and reports 70.7% ImageNet top-1 on an STM32H743, the first above 70% on a commercial MCU (that board has 512 kB SRAM and 2 MB flash), deploying with int8 linear quantization. [mcunet §3.1, §4.1–4.2]
24. Patch-based inference runs the memory-heavy early layers on one small spatial patch at a time, keeping only one patch's activations plus the stage's output buffer; it reduces peak memory of existing networks by 4–8×. [mcunetv2 abstract, §1, Fig. 3]
25. The cost is repeated computation, because neighbouring input patches overlap; overlap grows with the receptive field of the patch stage. For MobileNetV2 with 4×4 patches, peak memory falls from 1372 kB to 172 kB while total computation rises 10%; redistributing the receptive field to later layers cuts that to 3%. [mcunetv2 §1, Table 1 caption]
26. Neurosurgeon (Kang et al., ASPLOS 2017) found that cloud-only processing spends most time sending data: for AlexNet on a 152 KB image, upload took 870 ms on 3G, 180 ms on LTE and 95 ms on Wi-Fi, while compute took 382 ms on mobile CPU, 81 ms on mobile GPU and 6 ms on a cloud GPU; over 94% of cloud-only latency was transfer. [neuro §3.2]
27. In CNNs, per-layer output size rises after convolutions and falls after pooling, while per-layer compute tends to rise toward the fully connected end; so a good cut may lie in the middle. For AlexNet with mobile GPU and Wi-Fi, cutting between pool5 and fc6 was 2.0× faster than cloud-only, and the energy-best cut (in the middle) used 18% less mobile energy. Networks with only fully connected layers (speech, NLP) are best cut at either end. [neuro §4.2–4.4]
28. Neurosurgeon predicts per-layer latency and power from layer type and configuration with regression models (profiled once per platform), then picks the split that minimizes end-to-end latency or mobile energy given current uplink bandwidth and server load. [neuro §5, §5.1, §5.2 Algorithm 1]
29. Across 8 DNNs it improved latency 3.1× on average (up to 40.7×), cut mobile energy 59.5% on average (up to 94.7%) and raised datacenter throughput 1.5× (up to 6.7×), and it shifted its split as LTE bandwidth varied. [neuro abstract, §6.4]
30. Processing raw sensor data locally helps protect privacy, because the data need not be transmitted, and lets places without Internet use the application. [mcunet Broader Impacts]
31. TFLM's benchmarks were adopted by MLPerf (tinyMLPerf). [tflm §5.4] Neurosurgeon's testbed was an NVIDIA Jetson TK1 (Tegra K1) mobile board and a server with a Tesla K40 GPU. [neuro §3.1]

## Equations

$$M_{\text{peak}}=\max_{\ell}\left(|x_{\ell-1}|+|x_{\ell}|\right)$$
Layer-by-layer peak activation memory: $|x_\ell|$ is the size in bytes of layer $\ell$'s output ($x_0$ is the input). Simplified from MobileNetV2 Eq. 2 (inputs plus outputs plus scratch, maximized over operations), ignoring scratch buffers.

$$T(j)=\sum_{i=1}^{j}T^{\text{dev}}_{i}+\frac{D_{j}}{B}+\sum_{k=j+1}^{N}T^{\text{cloud}}_{k}$$
End-to-end latency when the first $j$ of $N$ layers run on the device; $D_j$ is the data size after layer $j$ ($D_0$ the raw input), $B$ the uplink bandwidth. Neurosurgeon Algorithm 1, line 16 (they write $TU_j = D_j/B$; server load enters $T^{\text{cloud}}$).

$$E(j)=\sum_{i=1}^{j}T^{\text{dev}}_{i}P^{\text{dev}}_{i}+\frac{D_{j}}{B}P^{\text{radio}}$$
Mobile energy for the same split (Algorithm 1, line 18).

## Worked example (example.py, numpy only, under 0.1 s)

Synthetic, invented constants. A MobileNetV2-like CNN (13 layers) on a 160×160×3 int8 image; kB = 1024 bytes.
- Check line: MobileNetV2 first layer at 224×224 = 539.0 kB (matches MCUNetV2 §2).
- Layer-by-layer peak 150.0 kB (at pw2, and dw5 also 150.0 kB) vs invented SRAM budget 128 kB → does not fit. Weights 24,770 int8 parameters = 24.2 kB (fits a 1 MB flash easily). Total 9.08 M MACs.
- In-place depthwise: dw1 100.0 → 56.2 kB, dw5 150.0 → 76.6 kB; but network peak stays 150.0 kB (pw2).
- Patch-based first 4 layers (output 40×40×16, 25.0 kB stage buffer): 2×2 patches → patch-stage peak 64.4 kB, stage MACs +4.8% (network +1.5%); 4×4 → 35.6 kB, +14.7% (network +4.7%); 8×8 → 28.5 kB, +36.5% (network +11.6%). Patch alone: network peak still 150.0 kB (dw5). Remaining layers with in-place: 112.5 kB (pw6). Both together → 112.5 kB, fits 128 kB.
- Split point (device 50 MMAC/s, cloud 20 GMAC/s + 10 ms server delay; radio 0.80 W, compute 0.10 W): data after each layer: input 75.0, conv0 50.0, dw1 50.0, pw2 100.0, dw3 25.0, pw4 75.0, dw5 75.0, pw6 37.5, dw7 9.4, pw8 25.0, dw9 6.2, pw10 25.0, pool 0.2, fc 0.0 kB.
  - 0.25 Mbit/s: cloud-only 2468.1 ms, device-only 181.9 ms, best = device-only.
  - 1 Mbit/s: cloud-only 624.9 ms, device-only 181.7 ms, best = device-only; energy-best device-only 18.23 mJ.
  - 4 Mbit/s: cloud-only 164.1, device-only 181.6, best latency after dw3: 119.4 ms; best energy device-only 18.18 mJ.
  - 16 Mbit/s: best latency cloud-only 48.9 ms; best energy after dw3 16.03 mJ.
  - 64 Mbit/s: cloud-only 20.1 ms best for both (7.68 mJ).
  (Device-only still sends the 10-byte result, so its time changes slightly with bandwidth.)
- Raw 160×160 RGB at 10 fps = 6.14 Mbit/s vs one 1-byte label per frame = 0.08 kbit/s.

Hand check, 4 Mbit/s split after dw3: device MACs 1,382,400 + 460,800 + 819,200 + 230,400 = 2,892,800 → 57.9 ms; 25,600 B at 500,000 B/s → 51.2 ms; cloud 6.19 M MACs / 20 G = 0.3 ms + 10 ms → 119.4 ms.

Limits: invented throughputs and powers; no real kernel, radio, or scratch-buffer accounting; latency is a sum of averages, not a measurement.

## Exercises (with answers)

1. **Understanding.** Why can a model with fewer parameters still fail to run on an MCU? — Weights live in flash; activations in SRAM. Peak activation memory depends on resolution and channels of the widest layers, not on parameter count. MobileNetV2 has 4.6× fewer parameters than ResNet-18 but 1.8× larger peak activation (MCUNet §1). In the example, weights are 24.2 kB but activations peak at 150.0 kB.
2. **Hand calculation.** A 3×3 stride-2 conv takes a 96×96×3 int8 image to 48×48×16. Peak bytes for this layer layer-by-layer? With in-place? — 96·96·3 = 27,648 + 48·48·16 = 36,864 → 64,512 B = 63.0 kB. In-place depthwise does not apply (standard conv mixes channels; also stride 2 changes the shape).
3. **Hand calculation (split).** In the example at 4 Mbit/s, verify T after dw3 = 119.4 ms (see above). What happens to cloud-only latency at 16 Mbit/s? — 76,800 B / 2,000,000 B/s = 38.4 ms + 0.45 ms + 10 ms = 48.9 ms, faster than any split.
4. **Boundary/counterexample.** Does patch-based inference always reduce total peak memory? — No. It only lowers the peak inside the patch stage. If another layer later is the bottleneck (dw5 in the example, 150.0 kB), the network peak stays the same; also smaller patches add recomputation (8×8: +36.5% stage MACs) and the stage output buffer (25.0 kB) is a floor.
5. **Transfer/method choice.** A fully connected speech model has nearly constant layer sizes. Where should a split go, and why? — At an extreme (all device or all cloud). With no data-reducing layers, an interior cut sends about as much as the input, so it gets the worst of both (Neurosurgeon §4.4).

## Chinese terminology

| English | 中文 |
|---|---|
| edge AI | 边缘 AI |
| edge device | 边缘设备 |
| microcontroller (MCU) | 微控制器（MCU） |
| TinyML | TinyML（微型机器学习） |
| SRAM / flash | SRAM（静态随机存储器）/ 闪存 |
| bare-metal | 裸机 |
| peak activation memory | 峰值激活内存 |
| memory arena | 内存区（arena） |
| interpreter / code generation | 解释器 / 代码生成 |
| memory planner | 内存规划器 |
| bin packing | 装箱问题 |
| in-place depthwise convolution | 原地逐通道卷积 |
| patch-based inference | 分块推理 |
| receptive field | 感受野 |
| split computing / partition point | 切分计算 / 切分点 |
| uplink bandwidth | 上行带宽 |
| keyword spotting | 关键词检测 |
| kernel (compute) | 计算核 |
| gateway | 网关 |
| depthwise / pointwise convolution | 逐通道卷积 / 逐点卷积（matches zh mobilenet） |

## Pitfalls for the writer

- TFLM's "<0.1% interpreter overhead" is cycles on long models; MCUNet's "up to 65% of peak memory, 22% latency" is a different metric and their own measurement of existing interpreters. Present both as claims of their authors.
- 3.4×, 1.7–3.3×, 70.7%, 8×, 4–8×, 3.1×, 59.5% are the papers' reported results on their benchmarks, not general laws.
- Neurosurgeon's hardware (Jetson TK1, Tesla K40, 3G/LTE/Wi-Fi in 2016–17) is dated; the shape of the trade-off is the lesson, not the numbers.
- Neurosurgeon's latency formula has no return trip for the result and no round-trip delay; the example adds a fixed 10 ms server delay of its own.
- Privacy is a benefit only in the sense "raw data need not leave the device" (MCUNet Broader Impacts); do not claim edge AI guarantees privacy.
- The Neurosurgeon PDF was read from a Cambridge course page copy; cite DOI as the canonical record.
- Example numbers are synthetic and use 1 kB = 1024 B.
