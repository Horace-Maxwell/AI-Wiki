# model-compilation — fact sheet (batch 017)

## Scope

**This article answers:** what a model compiler does (turn a model's computation graph into efficient device code); how the graph is captured from a Python program (tracing/record-replay, scripting/static parsing, lazy tensors, and TorchDynamo's bytecode-level JIT with guards and graph breaks); intermediate representations and lowering (graph IR → loop-level IR → Triton/C++/LLVM); graph-level optimisations (constant folding and parameter freezing, dead-code elimination, common-subexpression elimination, layout assignment, buffer planning, with fusion only named); kernel generation, schedules and autotuning (TVM's tensor expressions, schedules and ML cost model; XLA's Triton tile parameters and persisted autotuning caches); just-in-time vs ahead-of-time compilation; and recompilation when input shapes change (static shapes, symbolic shapes, 0/1 specialisation, bucketing).

**Neighbouring topics (catalogue IDs):**
- Published and linkable: `computational-graphs` (what a graph is; CSE and fusion mentioned), `automatic-differentiation` (backward graphs), `gpu-computing` (GPU programming basics), `batch-normalization` (the folded layer in the example), `flash-attention` (a hand-fused kernel), `mixed-precision`, `kv-cache`, `model-registry`.
- Unpublished (inline code only): `operator-fusion` (fusion rules and memory traffic in depth; written in parallel), `gpu-kernels` (threads, warps, tiling; written in parallel), `memory-bandwidth` and `gpu-memory` (being checked), `model-serving` (sibling), `quantization`, `onnx`, `edge-ai`.
- Not covered: polyhedral compilation, MLIR internals, sparse compilers, distributed sharding passes (SPMD partitioner only named), quantisation passes, compiler-correctness proofs.

## Kind and level

`engineering`, level `intermediate`.

## Sources actually read (2026-12-03)

| ID | What was read |
|---|---|
| `ansel-pytorch2-2024-scoped-017` (new) | J. Ansel et al., "PyTorch 2: Faster Machine Learning Through Dynamic Python Bytecode Transformation and Graph Compilation", ASPLOS '24 (DOI 10.1145/3620665.3640366). Open author/PyTorch-hosted PDF (18 pp., pytorch.org/assets/pytorch2-2.pdf), read as pdftotext output (plain and layout modes): abstract, §1, §2.1–2.6, §3.1–3.9, §4.1–4.8, §5 and §5.1–5.3, §6 and §6.1–6.4 incl. Tables 1–4 (Table 3 only the TorchInductor rows were used), §7, artifact appendix skimmed. Figures via captions. References not read. |
| `chen-tvm-2018-scoped-017` (identical row from sibling `operator-fusion`, reused unchanged) | arXiv:1802.04799v3 (5 Oct 2018), 16 pp., read as pdftotext output in full for this topic: abstract, §1, §2, §3, §4.1–4.4, §5 (schedule space, ML cost model, explorer, RPC device pool, Table 1, Fig. 12–13), §6.1–6.4 (prose and captions; bar values in figures not read), §7 related work, §8 conclusion. References not read. |
| `openxla-architecture-doc-scoped-017` (identical sibling row, reused) | openxla/xla docs/architecture.md at commit 21a715c (byte-identical to the file at 0644417, 2026-08-30, which I fetched first; I also fetched 21a715c and compared), 71 lines, read in full. |
| `openxla-gpu-architecture-doc-scoped-017` (identical sibling row, reused) | openxla/xla docs/gpu_architecture.md at commit 21a715c (byte-identical check as above), 253 lines, read in full; images not seen. |
| `openxla-persisted-autotuning-doc-scoped-017` (new) | openxla/xla docs/persisted_autotuning.md at commit 21a715c (file last changed 2026-06-17), 108 lines, read in full. |

Not read: TorchDynamo/torch.compile online docs, the Torch FX paper, Halide papers, the XLA operation-semantics page, MLIR papers, TVM's later Ansor/MetaSchedule papers, Triton (MAPL 2019) paper (used by `gpu-kernels`, not here). Do not cite them.

## Key claims

1. Eager (define-by-run) frameworks execute model code operator by operator; graph-mode (define-and-run) frameworks first build a graph and then run it. Users strongly prefer eager mode, but an eager framework sees one operator at a time and cannot by itself apply cross-operator optimisations such as fusion or scheduling. The user preference has pushed traditionally graph-mode frameworks towards eager programming models. [ansel §1]
2. `torch.jit.trace` records the operators run on example inputs (record/replay at the C++ dispatcher). It does not capture Python control flow, so the graph is specialised to the example's path and gives wrong results for inputs that take another branch; non-PyTorch code (prints, external libraries, side effects) is dropped. [ansel §2.1]
3. `torch.jit.script` parses the Python AST and is sound, but it is all-or-nothing: one unsupported Python feature makes the whole program uncapturable; it works on about half of real-world TorchBench models. [ansel §2.2; Table 1: 36/80 = 45%]
4. Lazy Tensors (PyTorch/XLA) defer execution to accumulate a graph each iteration, hash it to avoid recompiling identical graphs, but add run-time overhead, delay the first kernel launch, and must recompile whenever the graph hash changes. [ansel §2.3]
5. `torch.fx.symbolic_trace` traces at Python level with Proxy objects; it is still unsound: a `torch.rand` call can be burned into the graph as a constant and an increment of a Python global is lost. [ansel §2.4]
6. `jax.jit` does not support data-dependent Python control flow and requires functionally pure code; JAX was designed around XLA from the start. [ansel §2.6]
7. TorchDynamo (PyTorch 2, released March 2023) is a Python-level JIT compiler: it installs a CPython frame-evaluation hook (PEP 523), symbolically evaluates bytecode, extracts PyTorch operations into an FX graph, and hands the graph to a backend compiler (default TorchInductor). [ansel abstract, §1, §3.1–3.4]
8. Guards are checks on the dynamic properties a compilation relied on (tensor properties, Python types, constants, module instances, global state; about 30 guard types at the time); cached code is reused only if all guards pass. [ansel §3.3]
9. Control flow on tensor type, size or shape is specialised away with guards; branching on a tensor's values, or calling an unsupported library, causes a graph break: the partial graph is compiled, the unsupported code runs in normal Python, and analysis resumes in a continuation function. [ansel §3.6, §3.8]
10. On TorchBench, TorchDynamo captured 74 of 80 models (93%) against TorchScript's 36 (45%); on HuggingFace 46/46 against 0/46. Capture overhead was 5% (inference) and 1% (training) against 38% and 90% for Lazy Tensors (float32, V100). [ansel §6.1–6.2, Tables 1–2]
11. AOTAutograd records a joint forward and backward graph on fake tensors, splits it with a min-cut algorithm to save memory (recomputing cheap activations), applies decompositions into primitive operators, and removes mutation (functionalisation). [ansel §3.9]
12. TorchInductor lowers the FX graph into a define-by-run loop-level IR (54 primitive ops at the time; 191 decompositions, lowerings for 433 operators; unknown operators fall back to eager kernels) and generates Triton code for GPUs and C++/OpenMP for CPUs. [ansel abstract, §4.2–4.3, §4.5–4.6]
13. The TorchInductor scheduler decides which nodes to fuse, kernel order and buffer reuse; fusion is legal only if dependencies allow it (a consumer reading a buffer in reverse order cannot be fused with its producer), and candidates are scored by category, memory traffic saved and graph distance. [ansel §4.4]
14. Code generation also performs common-subexpression elimination; matmul and convolution use Triton templates chosen by an autotuner in `max-autotune` mode; `reduce-overhead` mode uses CUDA Graphs to remove launch overhead, but only when safe (disabled e.g. with dynamic shapes). [ansel §4.5, §4.7, §6.4]
15. Across 180+ models on an A100, TorchInductor gave geometric-mean speedups of 2.27× (inference) and 1.41× (training) over eager PyTorch, faster on average than six other backends; in the same comparison TVM and Hidet slowed down all but 4 and 2 GPU models respectively, and ONNX Runtime slowed down more than half of CPU models. Timings excluded 3 warm-up iterations. [ansel abstract, §6, §6.3]
16. In the ablation (float16 HuggingFace, A100), all optimisations gave 1.91× (inference); without parameter freezing 1.85×; without both fusion and inlining 0.80×, a slowdown, because decompositions split big operators into small ones that only fusion recombines. Parameter freezing is an inference-only optimisation that constant-folds parts of the model that depend only on parameters. [ansel §6.4, Table 4]
17. Deep-learning compilers commonly support only static shapes and recompile whenever an input shape changes; batch size and sequence length vary (e.g. an inference service doing adaptive batching), and some models have data-dependent output shapes. [ansel §5]
18. PyTorch 2 uses symbolic sizes with a size hint from the first input, picks one branch on shape conditions and adds a guard; by default inputs are assumed possibly dynamic and weights static; sizes 0 and 1 are specialised as constants (with a guard); sizes from `.nonzero()` or `.item()` cause graph breaks. A major motivation is reducing compile time versus recompiling per shape. [ansel §5.1–5.3]
19. A computational graph's nodes are operations on large multi-dimensional tensors, unlike a low-level IR such as LLVM; it gives a global view without saying how each operator is implemented, and can be rewritten into equivalent graphs. TVM also exploits fixed input shapes. [chen §3]
20. TVM's graph-level optimisations: operator fusion, constant folding (pre-computing graph parts that can be determined statically), static memory planning (pre-allocating each intermediate tensor) and data-layout transformation (converting between producer and consumer layouts when they disagree). [chen §3]
21. Hand-writing fused kernels does not scale: the number of fused patterns grows combinatorially with data layouts, data types and accelerator intrinsics, so TVM generates operator code instead. [chen §3]
22. TVM describes each operator in a tensor expression language and maps it to low-level code with a schedule (Halide's compute/schedule separation); schedule primitives (tiling, thread binding, memory scopes, tensorisation, latency hiding) preserve logical equivalence. [chen §4, §4.1–4.4, Fig. 6]
23. TVM specialises each operator to its input shape and layout; the space has billions of configurations. Black-box autotuning needs many measurements, predefined cost models are hard to build per device, so TVM trains an ML cost model (gradient tree boosting by default, ranking objective, about 0.67 ms per prediction) and explores with parallel simulated annealing, measuring candidates on real devices via RPC. [chen §5, Table 1]
24. End-to-end on a Titan X, TVM was 1.6×–3.8× faster than MXNet, TensorFlow and TensorFlow XLA; the 3.8× (DQN) came from unconventional operators that cuDNN did not optimise well. [chen §6.1]
25. TVM compiles a model into a deployable module (optimised graph, generated operators, parameters) that is then loaded and run on the target. [chen §2]
26. XLA takes StableHLO graphs (about 100 statically shaped instructions), runs target-independent passes (CSE, fusion, buffer analysis), converts to HLO, runs target-specific HLO passes (GPU fusion, stream assignment, library pattern matching), then generates code via LLVM. An objective is to specialise known tensor shapes for more aggressive constant propagation. [xla-arch Objectives, How it works; xla-gpu Introduction]
27. XLA separates logical shape from physical layout; layout assignment picks a preferred layout per operation and inserts `copy` operations where layouts conflict. Buffer assignment can plan memory for the whole program because, unlike an eager allocator, it knows the graph in advance. [xla-gpu Layout Assignment; Buffer Assignment and Scheduling]
28. For each HLO instruction XLA:GPU chooses between a library call (cuBLAS, cuDNN, NCCL; fast but blocks some fusions) and generated code (LLVM IR directly, or Triton with chosen tiling parameters, near roofline with properly tuned tile sizes). The runtime can be compiled into a CPU executable that is stored for ahead-of-time compilation. [xla-gpu Library Selection, Triton code generation, Runtime]
29. Triton fusions need per-fusion parameter tuning that can take a long time; XLA can persist autotuning results in a per-fusion cache directory, but invalidation and XLA version checks are the user's job, and a cache goes stale when the GPU type changes or the compiler produces different fusions. [xla-autotune whole page]

## Equations

$$\gamma\,\frac{x-\mu}{\sqrt{\sigma^{2}+\epsilon}}+\beta=s\,x+b,\qquad s=\frac{\gamma}{\sqrt{\sigma^{2}+\epsilon}},\quad b=\beta-s\,\mu$$

Batch normalisation at inference with frozen statistics $\mu,\sigma^2$ and parameters $\gamma,\beta$ (all per channel); $\epsilon$ a small constant. Everything except $x$ is known at compile time, so constant folding turns four elementwise operations into one multiply-add. (Standard algebra; the compiler pass that does this is "parameter freezing", ansel §6.4.)

$$N^{*}=\frac{T_{\text{compile}}}{t_{\text{eager}}-t_{\text{compiled}}}$$

Break-even number of calls for a JIT compile: compile time divided by time saved per call. Our own back-of-envelope formula, not from a source; the article must say so.

$$\text{waste}=1-\frac{\sum_i n_i}{\sum_i 2^{\lceil\log_2 n_i\rceil}}$$

Fraction of computed rows that are padding when batch size $n_i$ is padded up to the next power of two (bucketing). Our own definition for the example.

## Worked example (`example.py`, numpy + stdlib, about 0.2 s)

A toy compiler. The traced function is batch-norm-at-inference plus a residual mix, `relu(0.5*BN(x) + 0.5*x)`, with an unused `exp` ("debug") on a 64×16 input; frozen per-channel parameters (16). The tracer runs the function on an example input and records every op with its example value (record/replay). Passes: constant folding (ops whose inputs are all constants), an affine-chain rewrite (collapse add/sub/mul/div-by-constant chains on one input into `s*x+b`, a stand-in for pattern-matching rewrites), dead-code elimination (keep nodes reachable from the output), and code generation of one fused loop kernel, compiled with `exec`. Memory traffic counted in elements read plus written if every op were its own kernel.

Exact printed numbers to quote:
- Traced graph: 19 nodes, 11 ops, traffic 19587 elements; ops `sub add sqrt div mul add exp mul mul add relu`.
- Constant folding evaluates 2 ops (`var + eps`, `sqrt`) → 9 ops left.
- After simplify + DCE: 2 ops (`fma relu`), traffic 4128 elements as separate kernels.
- Fused kernel: 2080 elements (x read once, s and b once, y written once); ratio traced/fused 9.4×.
- New input: max |compiled − eager| = 8.9e-16 (rounding from reassociation).
- Control flow: traced on [1, 2, 3] → graph `input sum const mul` (the `x*2` branch); replay on [−1, −2, −3] gives [−2, −4, −6], correct is [−2, −3, −4]; guard `x.sum() > 0` fails → retrace.
- 300 calls with batch sizes 1–64 (seeded): 63 distinct sizes → 63 compilations if specialised on exact shape; 7 with power-of-two buckets, 23.5% of computed rows padding; 2 with a symbolic batch dimension that keeps size 1 apart.

Limits: no GPU, no timing (timings would be non-deterministic), traffic is an element count not bytes, the "symbolic" policy is a counting rule, not a real symbolic-shape system.

## Exercises (with answers)

1. **Understanding.** Why does a trace of `if x.sum() > 0: return x*2 else: return x-1` give wrong answers, and what do guards do about it? — Tracing runs the function once and records only the operations that ran; the comparison happens in Python, so the graph contains only the `x*2` branch. A guard records the assumption (`x.sum() > 0` was true) and checks it before reusing the graph; if it fails, the system recompiles or falls back (PyTorch 2 guards on shapes and types and graph-breaks on value-dependent branches).
2. **Hand calculation.** Fold a BN channel with γ = 2, μ = 1, σ² = 3, ε = 1, β = 0.5; check x = 3. Then: JIT compile takes 40 s, eager call 12 ms, compiled 8 ms; break-even? — √(3+1) = 2, s = 2/2 = 1, b = 0.5 − 1·1 = −0.5. Original: 2·(3−1)/2 + 0.5 = 2.5; folded: 1·3 − 0.5 = 2.5. N* = 40 / 0.004 = 10,000 calls.
3. **Boundary / counterexample.** Is it always safe to constant-fold an operation whose inputs are all constants? — Only if the operation is pure and deterministic. `torch.rand(10)` has no tensor inputs, yet folding it freezes one random draw into the graph (the `symbolic_trace` bug in ansel §2.4); ops with side effects (logging, counters) must not be removed by DCE either.
4. **Transfer / method choice.** A service sees batch sizes from 1 to 64. Compare exact-shape specialisation, power-of-two padding and symbolic shapes. — Example: 63, 7 and 2 compilations; padding computes 23.5% wasted rows; symbolic shapes avoid both costs but give the compiler less to specialise (and features such as CUDA Graphs may be disabled with dynamic shapes, ansel §4.7). Choose buckets when compile time dominates and padding is cheap; symbolic shapes when shapes vary widely.
5. **Evidence judgment.** A post reports a compiler "made the first request 30× slower, so compilation hurts". — The first call includes compilation (and autotuning). PyTorch 2's benchmarks exclude warm-up iterations; judge steady-state speed separately from compile cost and compute the break-even count.

## Chinese terminology

| English | 中文 |
|---|---|
| model compilation / ML compiler | 模型编译 / 机器学习编译器 |
| computational graph | 计算图 |
| graph capture | 图捕获 |
| tracing (record/replay) | 追踪（记录与回放） |
| scripting (AST parsing) | 脚本化（解析语法树） |
| eager mode / graph mode | eager 模式（逐个执行算子）/ 图模式 |
| just-in-time (JIT) / ahead-of-time (AOT) | 即时编译（JIT）/ 提前编译（AOT） |
| intermediate representation (IR) | 中间表示（IR） |
| lowering | 降级（lowering） |
| constant folding | 常量折叠 |
| parameter freezing | 参数冻结 |
| dead-code elimination | 死代码消除 |
| common-subexpression elimination | 公共子表达式消除 |
| data layout / layout assignment | 数据布局 / 布局分配 |
| buffer planning | 缓冲区规划 |
| operator / decomposition | 算子 / 算子分解 |
| operator fusion | 算子融合 |
| kernel | 核函数 |
| code generation | 代码生成 |
| schedule (TVM) | 调度 |
| autotuning / cost model | 自动调优 / 代价模型 |
| guard / graph break | 守卫 / 图中断 |
| recompilation | 重新编译 |
| static / dynamic / symbolic shape | 静态形状 / 动态形状 / 符号形状 |
| bucketing / padding | 分桶 / 填充 |
| warm-up | 预热 |

## Pitfalls for the writer

- The 2.27× / 1.41× speedups are geometric means over 180+ models on one GPU with a 2023 nightly; not a promise for any model.
- "TorchScript works on about half" is the paper's TorchBench measurement (45%), not universal.
- Do not describe TorchDynamo as sound in all cases beyond what the paper claims; the paper argues soundness by induction over bytecodes.
- Fusion is owned by `operator-fusion`; give one paragraph and a pointer.
- XLA docs are pinned at a 2026 commit; describe "the docs at that commit", not XLA in general history.
- TVM numbers are 2018 hardware and library versions.
- The break-even formula and the waste formula are ours.
- The example's traffic is an element count of a toy; the 9.4× ratio is not a measured speedup.
