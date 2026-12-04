# browser-inference — fact sheet (batch 018)

## Scope

**This article answers:** what it means to run a trained model inside a web browser tab; why people do it (no install, data stays on the device, offline use, lower server cost, interactivity); the browser's compute options (plain JavaScript, WebAssembly with 128-bit SIMD and threads, WebGL fragment shaders, WebGPU compute); what limits it (download size and caching, memory ceilings such as the 32-bit WebAssembly address space, the 2 GB protobuf limit and browser ArrayBuffer limits, WebGPU default limits, float16 on some GPUs, the single main thread, cross-origin isolation for SharedArrayBuffer and threads); and how libraries (TensorFlow.js, ONNX Runtime Web) choose a backend.

**Neighbouring topics (catalogue IDs):**
- `quantization`, `post-training-quantization` (published): how int8/fp16 models are made smaller. Link them; this article only uses the size arithmetic.
- `gpu-computing` (published; owns the alias "WebGPU"): how to write WebGPU kernels. Link it; do not re-teach WGSL.
- `model-serving`, `inference-latency` (published): server-side serving and latency. Link them for the contrast.
- `floating-point`, `mixed-precision` (published): float formats. Link.
- `model-compilation` (published): graph lowering. Link once.
- `onnx`, `mobile-inference`, `edge-ai` (being written/checked in batch 018): inline code only.
- `federated-learning` (catalogue only): mention as inline code.

## Kind and level

`engineering`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `smilkov-tfjs-2019-scoped-018` | arXiv:1901.05350 v2 (28 Feb 2019; SysML 2019 paper), 6 pp., read in full as pdftotext output: abstract, §1, §2.1–2.3, §3.1–3.9, Table 1, §4 intro, §4.1–4.1.3, §4.2, §4.3, §5.1–5.2, §6.1–6.5, §7. References only skimmed. |
| `webgpu-crd-20260820-scoped-018` | W3C WebGPU, Candidate Recommendation Draft 20 August 2026 (https://www.w3.org/TR/2026/CRD-webgpu-20260820/), HTML converted to text. Read: header and Status, Abstract, §1 Introduction, all of §2.1 Security Considerations (§2.1.1–2.1.13), §2.2 opening paragraph, §3.6 opening, §3.6.1 Features (text), §3.6.2 Limits opening plus the table rows for maxStorageBufferBindingSize, maxBufferSize, maxComputeWorkgroupStorageSize and maxComputeInvocationsPerWorkgroup, §3.9 Origin Restrictions, §4.1 navigator.gpu, §25.11 "shader-f16". Not read: everything else (buffers, pipelines, WGSL, the rest of the limits table, §2.2.1–2.2.6 in detail). |
| `wasm-core-crd-20260826-scoped-018` | W3C WebAssembly Core Specification, Candidate Recommendation Draft 26 August 2026 (https://www.w3.org/TR/2026/CRD-wasm-core-2-20260826/; the document itself says it describes version 3.0 of the core standard, dated 2026-08-26). Read: §1.1 incl. 1.1.1–1.1.4, §1.2.1–1.2.2, §2.3.2 Vector Types, §2.3.11 Address Types, §2.3.12 Limits, §2.3.15 Memory Types, the opening of §2.4.9 Vector Instructions, and the sentence defining the 64 Ki page size. Not read: the rest (validation, execution, binary format, text format). |
| `tfjs-wasm-readme-v4220-scoped-018` | tensorflow/tfjs, tfjs-backend-wasm/README.md at tag tfjs-v4.22.0 (commit e5d5e93, 21 Oct 2024), raw Markdown, read in full (usage, cross-origin isolation, threads count, MobileNet example, bundlers, benchmarks with both tables, FAQ, development). |
| `mdn-shared-memory-c4ced66-scoped-018` | mdn/content at commit c4ced66 (31 Aug 2026), raw Markdown of three pages, read in full: Global_Objects/SharedArrayBuffer (description, security requirements, API availability, WebAssembly shared memory, growing; constructor/property lists skimmed), Web/API/Window/crossOriginIsolated, WebAssembly/Guides/Concepts. |
| `onnxruntime-web-docs-2026-scoped-018` | onnxruntime.ai docs pages as archived by the Wayback Machine (dated snapshots, not a versioned release): tutorials/web/ (snapshot 2026-08-08), tutorials/web/large-models.html (2026-07-19), tutorials/web/env-flags-and-session-options.html (2026-07-12), tutorials/web/deploy.html (2026-07-24; only the WebAssembly-binaries and file-size sections), tutorials/web/ep-webgpu.html (2026-07-31; basics and IO-binding sections). Read as text extracted from the archived HTML. |

## Key claims

1. TensorFlow.js runs models in JavaScript, in the browser and in Node.js; its authors list data privacy, accessibility and low-latency interaction as benefits of on-device computation. [tfjs §1]
2. In the browser, sensor access (camera, microphone, accelerometer) lets user data stay on the device; the authors connect this to medical, accessibility and personalised uses. [tfjs §2.2]
3. ONNX Runtime Web's docs list four reasons for in-browser inference: faster for suitably small models, safer for privacy because data never leaves the device, works offline, and cheaper on server costs. They list reasons for server-side instead: the model is too large, or you do not want the model downloaded to the device. [ort tutorials/web]
4. In 2019 the browser posed four challenges: several JS environments, performance (JS slower than compiled code; no direct GPU access for security reasons), cross-browser differences (e.g., Safari on WebGL 1.0), and a single main thread that must not be blocked. [tfjs §2.1]
5. WebAssembly is a safe, portable, low-level code format meant for efficient execution and compact representation; it is a virtual instruction set and makes no web-specific assumptions. [wasm §1.1, §1.1.2]
6. WebAssembly code is validated and runs in a memory-safe sandbox; it has no ambient access to its environment and can only call functions the embedder imports into it. [wasm §1.1.1, §1.1.3]
7. WebAssembly has four basic number types: integers and IEEE-754 floats, each 32 or 64 bits wide. There is no 16-bit float number type. It adds one 128-bit vector type (v128) for SIMD, which can hold four 32-bit floats, two 64-bit floats, or packed integers of 8 to 64 bits. [wasm §1.2.1, §2.3.2]
8. Vector instructions (SIMD, single instruction multiple data) apply one operation point-wise to each lane of a v128 value. [wasm §2.4.9]
9. Linear memory is a contiguous, growable byte array; accesses out of bounds trap. Memories are sized in pages of 65,536 bytes; address types are i32 or i64. [wasm §1.2.1, §2.3.11, §2.3.15]
10. In 2019 WebAssembly had no SIMD; the TensorFlow.js authors expected SIMD to speed up linear algebra by computing several products in one instruction. [tfjs §2.3, §4.3]
11. TensorFlow.js used WebGL (based on OpenGL ES, with no explicit general-purpose GPU support) by running fragment shaders, one per output value, in parallel; this gave about two orders of magnitude speed-up over plain JS. Table 1: MobileNet v1 1.0 inference took 3426 ms in plain JS and 49 ms in WebGL on an Intel Iris Pro (71x), averaged over 100 runs. [tfjs §3.9, Table 1, §4.1]
12. The authors observed a 3–10x gap between WebGL and CUDA, which they attribute to WebGL's lack of work groups and shared memory; they expected WebGPU to narrow it. [tfjs §3.9]
13. WebGL numerics varied by device: iOS used 16-bit floats; mobile Chrome accepted 32-bit uploads while computing in lower precision, so an epsilon of 1e-8 rounded to 0 and log(x + eps) became log(x). The fix was a device-dependent epsilon. [tfjs §4.1.3]
14. WebGL memory is not garbage-collected; TensorFlow.js exposes dispose() and tf.tidy(), recycles textures, and pages textures to the CPU above a threshold. [tfjs §3.7, §4.1.2]
15. The model converter packs weights into 4 MB files "optimizing for browser auto-caching" and can quantize weights to cut size by 4x. [tfjs §5.1]
16. WebGPU exposes GPU rendering and computation to the web, maps to post-2014 native GPU APIs, and is not related to WebGL. Its security rule is to validate every command before it reaches the GPU so a page can only work with its own data. [webgpu Abstract, §1, §2.1]
17. WebGPU initialises new resources to zero (conceptually), and bounds-checks or clamps shader accesses, to prevent reading other applications' leftover or out-of-bounds data. [webgpu §2.1.3, §2.1.4]
18. WebGPU allocations can fail; implementations may cap GPU memory and use a watchdog of a few seconds; capabilities that reveal hardware are a fingerprinting vector, so user agents must not reveal more than 32 distinguishable configurations. [webgpu §2.1.9, §2.1.11, §2.2, §3.6]
19. Optional features include "shader-f16", which allows the 16-bit float type f16 in WGSL; features must be requested and are not available everywhere. [webgpu §3.6.1, §25.11]
20. Default WebGPU limits that adapters always support include maxBufferSize 268,435,456 bytes (256 MiB), maxStorageBufferBindingSize 134,217,728 bytes (128 MiB), maxComputeWorkgroupStorageSize 16,384 bytes, maxComputeInvocationsPerWorkgroup 256 (128 in compatibility mode). Better limits can be requested if the adapter has them. [webgpu §3.6.2]
21. navigator.gpu is marked SecureContext and exists in windows and workers. [webgpu §4.1]
22. SharedArrayBuffer (shared memory between the page and its workers) was disabled in early 2018 after Spectre; to use it now a document must be a secure context and cross-origin isolated, via Cross-Origin-Opener-Policy: same-origin and Cross-Origin-Embedder-Policy: require-corp or credentialless. A shared WebAssembly.Memory has a SharedArrayBuffer behind it and needs the same. [mdn SharedArrayBuffer; mdn crossOriginIsolated]
23. TensorFlow.js's WASM backend ships three binaries (plain, SIMD, threaded SIMD) and loads the best one the runtime supports; without cross-origin isolation (needed from Chrome 92) it falls back to SIMD-only. It builds on XNNPACK. [tfjs-wasm README: cross-origin isolation, FAQ]
24. README benchmarks (Chrome 79, 200 runs): MobileNet V2 (3.48M params, ~300M multiply-adds) on a MacBook Pro 15 2019 took 893.5 ms plain JS, 98.4 ms WASM, 30.2 ms WASM+SIMD, 10.3 ms WASM+SIMD+threads, 19.6 ms WebGL. For medium models WASM was several times slower than WebGL; for lite models (~20–60M multiply-adds) comparable. WASM has better numerical stability and wider device support than WebGL. [tfjs-wasm README: Benchmarks, FAQ]
25. ONNX Runtime Web offers WebGL, WebGPU or WebNN for GPU and WebAssembly (or WebNN) for CPU; all ONNX operators are supported by WASM, only a subset by WebGL, WebGPU and WebNN. [ort tutorials/web]
26. ONNX Runtime Web's default thread count is half of navigator.hardwareConcurrency or 4, whichever is smaller; multi-threading is enabled only when the browser supports WebAssembly threads and the page is cross-origin isolated. A proxy worker moves computation off the main thread but cannot be used with the WebGPU provider. [ort env-flags]
27. Large-model limits in the ONNX Runtime Web docs: Chrome's maximum ArrayBuffer is 0x7fe00000 bytes (about 2 GB); a protobuf file (an .onnx model) is at most 2 GB, so larger models use external data files; WebAssembly memory is limited to 4 GB by 32-bit addressing, so models over 4 GB cannot run. Models can be cached with the Cache API or the origin private file system. [ort large-models]
28. With the WebGPU provider, inputs and outputs are copied CPU to GPU and back by default; IO binding keeps tensors on the GPU, useful when a model is run repeatedly on its own output. [ort ep-webgpu]
29. WebGPU can be abused for hidden computation (e.g., crypto-mining); browsers may throttle background tabs. [webgpu §2.1.13]

## Equations

$$S=P\cdot\frac{b}{8}$$
$S$ download size in bytes, $P$ number of parameters, $b$ bits per stored parameter (32, 16, 8). Ignores metadata and compression.

$$T_{\text{first}}=\frac{S}{B}+\left\lceil\frac{n}{c}\right\rceil t_{\text{rtt}}+t_{\text{init}},\qquad n=\left\lceil\frac{S}{s}\right\rceil$$
First-visit load time: transfer at bandwidth $B$, plus one round trip $t_{\text{rtt}}$ per wave of $c$ parallel requests over $n$ shards of size $s$, plus a fixed start-up cost $t_{\text{init}}$ (runtime compile, session build). Our simple model, not from a source.

$$T_{\text{repeat}}=\frac{S}{R}+t_{\text{init}}$$
Repeat visit with the shards in the browser cache, read at rate $R$. Our model.

## Worked example (example.py; numbers to quote)

All constants invented: shard 4 MB (mirrors the TF.js converter's 4 MB files), $B$ = 2.5 MB/s (20 Mbit/s), $t_{\text{rtt}}$ = 0.05 s, $c$ = 6, $R$ = 500 MB/s, $t_{\text{init}}$ = 0.3 s.

Part 1 (first / repeat seconds):
- small 3.5M: fp32 14.0 MB, 4 shards, 5.95 / 0.33; fp16 7.0 MB, 3.15 / 0.31; int8 3.5 MB, 1 shard, 1.75 / 0.31.
- medium 25M: fp32 100.0 MB, 25 shards, 40.55 / 0.50; fp16 50.0 MB, 13 shards, 20.45 / 0.40; int8 25.0 MB, 7 shards, 10.40 / 0.35.
- large 350M: fp32 1400.0 MB, 350 shards, 563.25 / 3.10; fp16 700.0 MB, 281.80 / 1.70; int8 350.0 MB, 88 shards, 141.05 / 1.00.

Part 2: a 1.1B-parameter model is 4.40 GB in fp32 (over the 4 GiB WebAssembly limit, over 2 GB protobuf, over Chrome's ArrayBuffer cap), 2.20 GB in fp16 (fits 4 GiB, but needs external data and cannot be one ArrayBuffer), 1.10 GB in int8 (fits all three). A 32000x2048 fp32 embedding matrix is 250.0 MiB: fits default maxBufferSize (256 MiB) but not the default maxStorageBufferBindingSize (128 MiB).

Part 3: 1e-8 stored as float16 is 0.0; log(0 + eps) is -18.421 in float32 and -inf in float16. Adding 1.0 4096 times in float16 stops at 2048. float16 max is 65504 while exp(12) = 162755, so a naive float16 softmax of logits (12, 3, -1) gives nan, 0, 0; subtracting the max first gives 1.000000, 0.000123, 0.000002. A random 256-256-10 ReLU network on 2000 random inputs: fp16 storage with fp32 accumulation, relative logit error 0.043%, top-1 agreement 99.85%; fp16 storage with fp16 accumulation, 0.294% and 99.70%.

Part 4: thread rule: not isolated → 1 thread always; isolated → 1 (2 cores), 2 (4 cores), 4 (8 cores), 4 (16 cores).

## Exercises (with answers)

1. (Understanding) Why does running a model in the browser help privacy, and what does it not guarantee? Answer: inputs such as camera frames can be processed locally and need not be sent to a server (tfjs §2.2; ort). It does not guarantee the page sends nothing: that depends on the app's code. WebGPU capabilities can also act as a fingerprinting vector, which is why the spec caps the distinguishable configurations at 32 (webgpu §2.2).
2. (Hand calculation) A 25M-parameter model in fp16, 4 MB shards, 2.5 MB/s, 6 parallel requests, 0.05 s round trip, 0.3 s init, cache read 500 MB/s. First and repeat load? Answer: S = 25e6 × 2 = 50 MB; n = ceil(50/4) = 13; waves ceil(13/6) = 3; T_first = 50/2.5 + 3×0.05 + 0.3 = 20 + 0.15 + 0.3 = 20.45 s; T_repeat = 50/500 + 0.3 = 0.40 s. Matches the program.
3. (Boundary) A 1.1B-parameter model in fp16 is 2.2 GB, under the 4 GB WebAssembly limit. Why can it still fail to load naively? Answer: 2.2 GB is above the 2 GB protobuf limit, so it must be exported with external data, and above Chrome's ~2 GB ArrayBuffer cap, so one response.arrayBuffer() call may fail; ONNX Runtime Web works around the latter with WebAssembly.Memory, which is not transferable and so does not work with the proxy worker (ort large-models). Int8 (1.1 GB) avoids all three.
4. (Method choice) A lite face detector (~20M multiply-adds) must run on phones, and the host cannot send COOP/COEP headers. Which backend? Answer: WASM with SIMD: for lite models WASM is comparable to WebGL and has better numerical stability and device support (tfjs-wasm FAQ); without cross-origin isolation threads are off, but the SIMD binary still loads. For a medium model, prefer a GPU backend (WebGPU or WebGL) with WASM as fallback; ONNX Runtime Web lets you list providers in order.
5. (Hand calculation) A cross-origin-isolated page runs on a 12-core laptop. How many threads does ONNX Runtime Web use by default? Answer: min(12/2, 4) = 4 (ort env-flags). Without isolation: 1.

## Chinese terminology

| English | Chinese |
|---|---|
| in-browser inference | 浏览器内推理 |
| WebAssembly (Wasm) | WebAssembly（Wasm） |
| SIMD (single instruction, multiple data) | SIMD（单指令多数据） |
| lane | 通道（向量通道） |
| linear memory | 线性内存 |
| sandbox | 沙箱 |
| WebGL / WebGPU | WebGL / WebGPU |
| fragment shader | 片元着色器 |
| compute shader / workgroup | 计算着色器 / 工作组 |
| backend | 后端 |
| execution provider | 执行提供者 |
| shard (weight file) | 分片 |
| cache / Cache API | 缓存 / Cache API |
| first visit / repeat visit | 首次访问 / 再次访问 |
| main thread | 主线程 |
| web worker | Web Worker（工作线程） |
| SharedArrayBuffer | SharedArrayBuffer（共享内存缓冲区） |
| cross-origin isolation | 跨源隔离 |
| secure context | 安全上下文 |
| float16 / half precision | float16 / 半精度 |
| float32 / single precision | float32 / 单精度 |
| accumulate | 累加 |
| external data (ONNX) | 外部数据 |
| fingerprinting | 指纹识别 |
| IO binding | IO 绑定 |

## Pitfalls for the writer

- The 71x, 685x and README timings are the sources' own benchmarks on their hardware (2019 and Chrome 79); do not present them as current or general.
- "Data never leaves the device" is ONNX Runtime's own phrasing about inference; the app can still send data. Say so.
- The 4 GB WebAssembly limit is stated by ONNX Runtime docs for 32-bit addressing; the 2026 core spec also defines i64 address types. Do not claim browsers cannot ever exceed 4 GB; say the ORT docs (2026-07 snapshot) say ORT Web cannot run models over 4 GB.
- WebAssembly has no f16 number type; WebGPU has f16 only with the optional "shader-f16" feature. Do not say browsers cannot do fp16.
- The load-time model and all constants are invented; the 4 MB shard size is the only sourced constant (TF.js converter).
- TensorFlow.js paper is from 2019; WebGPU was then experimental. The WebGPU spec read is a 2026 Candidate Recommendation Draft, not a final Recommendation.
- The numpy float16 simulation is not a GPU: it shows rounding effects, not how any browser computes.
