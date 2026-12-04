# gpu-kernels — fact sheet (batch 017)

## Scope

**This article answers:** what a GPU kernel is (a function that one launch runs on many threads at once); the CUDA execution model (grid of thread blocks, threads, warps of 32, SIMT execution and branch divergence, blocks scheduled independently on streaming multiprocessors); how a kernel is launched and why each launch has a fixed host-side cost (and what CUDA Graphs do about it); occupancy (resident warps over maximum warps) and the per-SM limits that cap it (threads/warps, blocks, registers, shared memory); memory coalescing (a warp's loads are served in 32-byte segments); shared-memory tiling for matrix multiply (each element of A and B is fetched from global memory T times fewer); and how frameworks get kernels: vendor libraries (cuBLAS, cuDNN), compiler-generated kernels (XLA), and custom kernels written in CUDA or in Triton.

**Neighbouring topics (catalogue IDs):**
- Sibling 017 topics written in parallel and not yet published (inline code): `gpu-memory` (the levels of GPU memory and what fills them; this article uses only what a kernel needs), `memory-bandwidth` (roofline, arithmetic intensity, memory-bound vs compute-bound; this article only mentions "FLOPs per global load" and points there), `operator-fusion` (merging several operations into one kernel; this article only motivates it via launch overhead and global-memory round trips).
- Later 017 topics (inline code): `model-compilation`, `model-serving`, `batch-inference`, `dynamic-batching`.
- Published and linkable: `gpu-computing` (tiled matrix product in WebGPU with workgroups and barriers; the same tiling idea in another API), `matrix-multiplication`, `parallel-computing`, `flash-attention`, `floating-point`, `mixed-precision`, `attention`, `convolution`.

## Kind and level

`engineering`, level `intermediate` (siblings `gpu-memory` and `memory-bandwidth` are intermediate; needs matrix multiplication and basic parallel computing).

## Sources actually read (2026-12-03)

| ID | What was read |
|---|---|
| `nvidia-cuda-programming-guide-12-4-scoped-017` | Row copied unchanged from the sibling `gpu-memory`/`memory-bandwidth` folders. For this article I downloaded the archived 12.4.0 HTML again (curl, converted to text) and read: §1.1, §1.3 (scalable programming model and its Note on SMs), §2.1 Kernels, §2.2 Thread Hierarchy (full, incl. 1024-thread limit, grid/block indices, block independence, `__syncthreads()`), §2.2.1 opening (clusters, only noted), §2.3, §2.4, §3.2.4 Shared Memory (prose around the two matrix-multiplication samples; code read for `BLOCK_SIZE 16` and the tile loop), §3.2.8.7 CUDA Graphs (opening four paragraphs on launch overhead), §4 Hardware Implementation, §4.1 SIMT Architecture, §4.2 Hardware Multithreading, §5.1, §5.2.1–5.2.3 and §5.2.3.1 (occupancy calculator), §5.3, §5.3.1, §5.3.2 (global memory, size/alignment, 2D arrays, local, shared memory banks, constant, texture), §5.4 opening, §16.7.1–16.7.3, §16.8.1–16.8.4, and Table 21 (parsed from the HTML table with column spans: rows for warps, blocks, threads, registers, shared memory). Figures not seen. |
| `nvidia-cuda-best-practices-12-4-scoped-017` | Row copied unchanged from the sibling `memory-bandwidth` folder. For this article I read (same archived 12.4.0 HTML, converted to text): §5.1 Parallel Libraries, §5.2, §5.3 Coding to Expose Parallelism, §9.2.1 and §9.2.1.1–9.2.1.4 (coalescing, misalignment, strides), §9.2.3.1–9.2.3.3 (banks, shared memory in C = AB and C = AAᵀ, Tables 2–3), §10 opening, §10.1, §10.1.1, §10.2, §10.3, §10.4, §10.5. Figures not seen. Not read: §9.2.3.4 onward in §9, §11–§18 except as listed in the sibling row. |
| `tillet-triton-2019-scoped-017` | P. Tillet, H. T. Kung, D. Cox, "Triton: An Intermediate Language and Compiler for Tiled Neural Network Computations", MAPL '19 (June 22, 2019), DOI 10.1145/3315508.3329973; open copy on H. T. Kung's Harvard publication page, 10 pp., pdftotext. Read the whole body: abstract, §1, §2, §3 (3.1–3.3), §4 (4.1–4.3), §5 (5.1–5.3), §6 (6.1, 6.2.1, 6.2.2) as far as the text layer allows (figure values are images; only prose statements used). Not read: §7 conclusion beyond a glance, references. |
| `openxla-gpu-architecture-doc-scoped-017` | "XLA:GPU Architecture Overview", `docs/gpu_architecture.md` in openxla/xla at commit 21a715c24ab7b446c4784589778b54c16c05a99c (2026-08-31; the file last changed 2025-06-18), read in full as Markdown (253 lines). Images not seen. |

Not read: the cuBLAS and cuDNN documentation, CUTLASS, the Triton project documentation or later Triton versions, the Nsight Compute occupancy calculator, PTX ISA.

## Key claims

1. CUDA C++ lets a programmer define kernels: functions that, when called, are executed N times in parallel by N CUDA threads; a kernel is marked `__global__` and launched with the `<<<blocks, threads>>>` execution configuration, and each thread gets built-in indices (`threadIdx`, `blockIdx`, `blockDim`). [cuda-guide §2.1, §2.2]
2. Threads are grouped into thread blocks of up to three dimensions; on current GPUs a block may contain up to 1024 threads, because all threads of a block reside on one streaming multiprocessor (SM) and share its limited resources. [cuda-guide §2.2; Table 21 "Maximum number of threads per block 1024"]
3. Blocks form a grid; the number of blocks is usually set by the data size; blocks must be able to execute independently in any order, in parallel or in series, which lets the same compiled program scale to GPUs with different numbers of SMs. [cuda-guide §1.3, §2.2]
4. Threads within a block can cooperate through shared memory and synchronize with `__syncthreads()`, a barrier all threads of the block must reach before any continues; threads in different blocks can only share data through global memory across two separate kernel invocations, which adds launch overhead and global-memory traffic. [cuda-guide §2.2, §5.2.1]
5. Memory spaces: each thread has private local memory, each block has shared memory with the block's lifetime, and all threads see global memory; global, constant and texture memory persist across kernel launches; host and device have separate memories managed through the CUDA runtime. [cuda-guide §2.3, §2.4]
6. When a kernel grid is launched, its blocks are distributed to SMs with available capacity; one block's threads run concurrently on one SM, several blocks can share an SM, and new blocks start as old ones finish. [cuda-guide §4]
7. The SM creates, schedules and executes threads in groups of 32 called warps; a block is split into warps of consecutive thread IDs, warp 0 containing thread 0. [cuda-guide §4.1]
8. SIMT: a warp executes one common instruction at a time; if threads of a warp take different branches, the warp executes each path in turn with the other threads disabled (branch divergence happens only within a warp). For correctness the programmer can ignore SIMT; for performance divergence should be rare. [cuda-guide §4.1]
9. Since Volta, Independent Thread Scheduling keeps a program counter and call stack per thread, so threads may diverge and reconverge at sub-warp granularity; code that assumed warp-synchronous execution must be revisited. [cuda-guide §4.1]
10. Each warp's execution context stays on chip for the warp's lifetime, so switching between warps costs nothing; the registers are partitioned among warps and shared memory among blocks, so the number of resident blocks and warps depends on the kernel's register and shared-memory use; if not even one block fits, the launch fails. A block has ceil(T/32) warps. [cuda-guide §4.2]
11. Latency hiding: utilization depends on resident warps; on compute capability 7.x most arithmetic instructions take about 4 cycles, so 16 active warps per SM (4 cycles × 4 schedulers) hide that latency if warps have no instruction-level parallelism; off-chip memory latency is typically hundreds of cycles and needs more warps. [cuda-guide §5.2.3; bp §10.2]
12. Occupancy is the ratio of active warps per SM to the maximum possible; higher occupancy does not always mean higher performance, but low occupancy interferes with hiding memory latency. [bp §10.1; cuda-guide §5.2.3.1]
13. Registers can decide occupancy: on compute capability 6.x a kernel using 64 registers with 512-thread blocks fits two blocks (32 warps) per SM because 2 × 512 × 64 equals the register file; at 65 registers only one block (16 warps) fits. [cuda-guide §5.2.3]
14. Register allocation has a granularity: allocations are rounded up to the nearest 256 registers per warp; on compute capability 7.0, 128-thread blocks with 37 registers per thread give 12 resident blocks and 75% occupancy, while 320-thread blocks with 37 registers give only four blocks and 63%. NVIDIA provides an occupancy calculator (spreadsheet, Nsight Compute, runtime API) because the exact relationship is hard to determine by hand. [bp §10.1.1; cuda-guide §5.2.3.1]
15. Per-SM limits in Table 21 for compute capability 8.0 (A100): 64 resident warps, 2048 resident threads, 32 resident blocks, 64K 32-bit registers, at most 255 registers per thread, 164 KB shared memory per SM and 163 KB per block; for 7.0: 64 warps, 32 blocks, 64K registers, 96 KB shared memory per SM; for 6.0: 64 warps, 32 blocks, 64K registers, 64 KB. [cuda-guide Table 21, §16.7.3]
16. Heuristics: threads per block should be a multiple of 32; at least 64 threads per block; 128–256 is a good starting range; the grid should have more blocks than SMs, and thousands of blocks per launch to scale to future devices; a larger block does not imply higher occupancy. [bp §10.3; cuda-guide §5.2.3]
17. Global memory is accessed in naturally aligned 32-, 64- or 128-byte transactions; a warp's accesses are coalesced into as few transactions as possible, and scattered addresses waste bandwidth: if each thread's 4-byte access needs its own 32-byte transaction, throughput is divided by 8. [cuda-guide §5.3.2]
18. For compute capability 6.0 and higher, a warp's concurrent accesses coalesce into as many transactions as the number of 32-byte segments needed: adjacent 4-byte words aligned → four segments; sequential but misaligned → five; stride 2 → eight segments and 50% load efficiency; large strides → up to 32 segments for 32 threads. [bp §9.2.1.1, §9.2.1.2, §9.2.1.4]
19. On a V100 the offset-copy kernel reached about 790 GB/s when aligned; with misalignment it reached about 9/10 of that rather than the expected 4/5 because neighbouring warps reused fetched cache lines. [bp §9.2.1.3]
20. Shared memory is on chip, with much higher bandwidth and lower latency than global memory; it is a user-managed cache, used in a load–synchronize–compute–synchronize–store pattern; it is split into 32 banks, and addresses that fall in the same bank serialize (bank conflicts), except that threads reading the same address get a broadcast. [cuda-guide §5.3, §5.3.2; bp §9.2.3.1]
21. In the guide's plain matrix multiply each thread reads one row of A and one column of B, so A is read B.width times and B is read A.height times from global memory; in the shared-memory version each block computes one square sub-matrix of C, loading pairs of block_size × block_size tiles into shared memory (one element per thread) and accumulating in a register, so A is read only B.width/block_size times and B only A.height/block_size times. The sample uses block_size 16. [cuda-guide §3.2.4]
22. The Best Practices Guide's C = AB example on a V100 reports effective bandwidth of 119.9 GB/s unoptimized, 144.4 GB/s with a tile of A in shared memory, and 195.5 GB/s also keeping the tile of B in shared memory; the gain comes from avoiding redundant global loads, not from better coalescing. For C = AAᵀ, 12.8 → 140.2 → 199.4 GB/s, the last step by padding the shared tile to w+1 columns to remove bank conflicts. [bp §9.2.3.2, §9.2.3.3, Tables 2–3]
23. A 64 × 64 shared-memory tile cannot be processed with one thread per element because of the 1024-thread limit; one launches 32 × 32 or 64 × 16 threads and lets each thread handle several elements. [bp §10.4]
24. Launch overhead: placing a kernel into a stream makes the host driver run setup operations for each kernel; for a kernel with a short execution time this overhead can be a significant fraction of end-to-end time. CUDA Graphs define a sequence of operations once, instantiate it and launch it repeatedly, reducing CPU launch cost. [cuda-guide §3.2.8.7]
25. The guides recommend existing libraries first: the CUDA Toolkit includes tuned libraries such as cuBLAS and cuFFT, useful when they match the application; custom CUDA kernels are for hotspots that libraries do not cover. For Hopper's asynchronous warp-group matrix instructions the guide strongly recommends using cuBLAS, cuDNN, cuFFT or CUTLASS rather than inline PTX. [bp §5.1, §5.3; cuda-guide §16.8.4]
26. XLA's GPU backend chooses for each operation between a library (cuBLAS, cuDNN, NCCL), which has verified fast performance but often precludes complex fusion, and generated code: LLVM IR emitted directly for operations such as reductions and transposes, and Triton for advanced fusions that include matrix multiplication or softmax. [xla-gpu "Library Selection", "Direct code generation", "Triton code generation"]
27. Triton (Tillet, Kung and Cox, MAPL 2019) starts from the observation that operations not covered by vendor libraries (cuBLAS, cuDNN) risk poor device utilization unless experts write custom kernels; it is a C-like language and LLVM-based IR built around tiles, statically shaped multi-dimensional sub-arrays. [triton abstract, §1]
28. In Triton's programming model each kernel instance is single-threaded and automatically parallelized and is associated with a set of global ranges, so CUDA-style concurrency primitives (shared-memory synchronization, inter-thread communication) do not appear in the source; the compiler handles hierarchical tiling, memory coalescing, shared-memory allocation and inserting barriers, and an auto-tuner searches tile sizes over powers of two. [triton §3.3, §5.2.1–5.2.4, §5.3]
29. On a GeForce GTX 1070 the paper reports Triton matrix multiplication generally on par with cuBLAS 10.0 (both above 90% of peak), cuBLAS faster on shallow transformer shapes thanks to a 3D algorithm, other DSLs 2–3× slower than Triton (TVM under 2× when shapes are multiples of 32), a re-implementation of cuDNN's IMPLICIT_GEMM convolution without loss, and a fused shift-convolution kernel that almost hides the cost of shifting. [triton §6.1, §6.2.1, §6.2.2]
30. History: NVIDIA introduced CUDA in November 2006. [cuda-guide §1.2]

## Equations

Symbols: M, N, K matrix sizes (A is M×K, B is K×N); T tile edge; L_naive, L_tiled element loads from global memory; W_res resident warps per SM; W_max maximum warps per SM.

$$L_{\text{naive}}=2MNK,\qquad L_{\text{tiled}}=\frac{M}{T}\cdot\frac{N}{T}\cdot\frac{K}{T}\cdot 2T^{2}=\frac{2MNK}{T}$$

Reading: without tiles every multiply-add fetches its two operands from global memory; with T×T tiles each fetched element is reused T times from shared memory, so loads drop by a factor of T. (Derived from cuda-guide §3.2.4's read counts; our formula.)

$$\text{occupancy}=\frac{W_{\text{res}}}{W_{\max}},\qquad W_{\text{res}}=\left\lceil \frac{T_b}{32}\right\rceil\cdot\min\left(B_{\text{warps}},\,B_{\text{blocks}},\,B_{\text{regs}},\,B_{\text{smem}}\right)$$

where T_b is threads per block and each B is the number of blocks that one limit allows (warps per SM, blocks per SM, registers, shared memory). Reading: the scarcest resource sets how many blocks live on an SM, and occupancy counts the warps they bring. (Definition from bp §10.1 and cuda-guide §5.2.3.1; the min-over-limits form is our summary of cuda-guide §4.2.)

## Worked example (example.py, numpy only, about 0.1 s)

1. Tiled matrix multiply, M = N = K = 64, small-integer float32 matrices (so all sums are exact): naive 524288 global loads, FLOPs per load 1; tile 8: 65536 loads (8 FLOPs per load), tile 16: 32768 (16), tile 32: 16384 (32); every result exactly equals `A @ B` ("exact match True"). Threads per block 64 / 256 / 1024; shared memory per block 512 / 2048 / 8192 bytes (two float32 tiles). Tile 64 would need 4096 threads, over the 1024 limit.
2. Coalescing (one warp, 4-byte words, 32-byte segments): aligned adjacent 4 segments (100% useful), shifted by one word 5 (80%), stride 2 8 (50%), stride 32 32 (12.5%), all threads same word 1 segment (4 useful bytes of 32, 12.5%).
3. Occupancy (simple model: warps, blocks, registers rounded to 256 per warp, shared memory; Table 21 limits):
   - 6.0, 512 threads, 64 registers: 2 blocks, 32 warps, 50.0%; 65 registers: 1 block, 16 warps, 25.0% (matches cuda-guide §5.2.3).
   - 7.0, 128 threads, 37 registers: 12 blocks, 48 warps, 75.0% (matches bp §10.1.1). 7.0, 320 threads, 37 registers: model says 5 blocks, 50 warps, 78.1%, but the guide reports 4 blocks and 63%: the official calculator applies allocation rules this simple model omits. Use this disagreement in the article as the reason to trust the official calculator.
   - 8.0, 256 threads, 32 registers, 2048 B shared: 8 blocks, 64 warps, 100.0% (warps and registers both bind). 64 registers: 4 blocks, 32 warps, 50.0% (registers). 32 registers but 49152 B shared: 3 blocks, 24 warps, 37.5% (shared memory). 1024 threads, 32 registers, 8192 B: 2 blocks, 64 warps, 100.0%.
   - No timing anywhere; nothing runs on a GPU.

## Exercises (with answers)

1. **Understanding.** Why must thread blocks be independent, and what does that buy? — The hardware may run blocks in any order, at the same time or one after another, on any SM. Because the program cannot rely on an order, the same kernel runs unchanged on a GPU with 20 SMs or 100 SMs; the runtime just schedules more blocks at once on the bigger GPU (cuda-guide §1.3, §2.2). The price: blocks cannot synchronize with each other inside one kernel; they must communicate through global memory across two launches (§5.2.1).
2. **Hand calculation.** C = AB with M = N = K = 1024 in float32, tile T = 32. How many element loads from global memory without and with tiles, and how much shared memory does one block need? — Naive: 2 × 1024³ = 2,147,483,648 loads. Tiled: 2 × 1024³ / 32 = 67,108,864 loads (32 times fewer). Shared memory: two 32 × 32 float32 tiles = 2 × 1024 × 4 = 8192 bytes; the block has 1024 threads, exactly the limit.
3. **Hand calculation (occupancy).** On compute capability 8.0 (64 warps, 32 blocks, 65,536 registers, 164 KB shared memory per SM), a kernel uses 256-thread blocks, 40 registers per thread and 20 KB shared memory per block. Which limit binds and what is the occupancy (simple model)? — Warps per block 8 → warp limit 64/8 = 8 blocks. Registers: 40 × 32 = 1280 per warp (already a multiple of 256) → 10,240 per block → 65,536 / 10,240 = 6.4 → 6 blocks. Shared memory: 164 / 20 = 8.2 → 8 blocks. Block limit 32. Minimum 6 blocks → 48 warps → 75%. Registers bind. Cutting to 32 registers would allow 8 blocks (100%), if the compiler can do it without spilling to local memory.
4. **Boundary/counterexample.** A colleague raises a kernel's occupancy from 50% to 100% by forcing fewer registers per thread, and the kernel gets slower. How can that be? — Higher occupancy does not always mean more speed (bp §10.1, §10.3). Forcing fewer registers can cause register spilling into local memory, which lives in device memory with global-memory latency (cuda-guide §5.3.2). A kernel with enough instruction-level parallelism can hide latency at lower occupancy. Measure instead of maximizing occupancy blindly.
5. **Transfer/method choice.** You need (a) a large dense fp16 matrix multiply, (b) a new attention variant with an unusual mask, (c) a long chain of small elementwise operations called thousands of times per second. Library, compiler, or custom kernel? — (a) a vendor library (cuBLAS), which the guides recommend when it matches the need (bp §5.1). (b) A custom kernel, for example in Triton, because libraries cover a restricted set of operations and anything else needs a custom kernel (triton abstract, §1). (c) A compiler that fuses the chain into fewer kernels (XLA) and possibly CUDA Graphs, since each short kernel pays a launch cost (cuda-guide §3.2.8.7). Fusion details belong to `operator-fusion`.

## Chinese terminology

| English | 中文 |
|---|---|
| GPU kernel | GPU 核函数（kernel） |
| launch / launch configuration | 启动 / 启动配置（执行配置） |
| thread / thread block / grid | 线程 / 线程块 / 网格 |
| thread block cluster | 线程块簇 |
| warp | 线程束（warp） |
| SIMT (single instruction, multiple threads) | 单指令多线程（SIMT） |
| branch divergence | 分支发散 |
| streaming multiprocessor (SM) | 流式多处理器（SM） |
| warp scheduler | 线程束调度器 |
| latency hiding | 延迟隐藏 |
| occupancy | 占用率 |
| register / register file / register spilling | 寄存器 / 寄存器文件 / 寄存器溢出 |
| shared memory / global memory / local memory | 共享内存 / 全局内存 / 局部内存 |
| memory coalescing / transaction / segment | 合并访问 / 访存事务 / 段 |
| bank conflict | 存储体冲突（bank 冲突） |
| tile / tiling | 分块（tile） / 分块计算 |
| barrier synchronization | 屏障同步 |
| launch overhead | 启动开销 |
| CUDA Graphs | CUDA 图（CUDA Graphs） |
| vendor library | 厂商库 |
| auto-tuner | 自动调优器 |
| intermediate representation (IR) | 中间表示（IR） |
| compute capability | 计算能力 |

## Pitfalls for the writer

- "Up to 1024 threads per block" is the guide's statement for current GPUs (Table 21: all listed compute capabilities). Per-SM limits differ by compute capability; quote them with the compute capability.
- Occupancy is not speed. The guide says higher occupancy does not always help; low occupancy hurts latency hiding. Do not write "aim for 100%".
- Our occupancy calculator is a simplified model (warps, blocks, registers rounded to 256 per warp, shared memory). It reproduces three of the guides' four worked numbers but not the 320-thread case (model 5 blocks / 78.1%, guide 4 blocks / 63%). Say so; do not invent the missing rule. The 1 KB of shared memory per SM reserved for system use (§16.7.3) and shared-memory allocation granularity are also ignored.
- Load counts in the example are element counts in a model that ignores caches. Real kernels hit in L1/L2 (the V100 offset example got 9/10 instead of 4/5 because of cache reuse). The factor T is the shared-memory reuse, not a measured speedup.
- The BP guide's GB/s figures (119.9, 144.4, 195.5; 12.8, 140.2, 199.4; ~790) are V100 measurements from NVIDIA's document, not ours.
- Triton's results are from one 2019 paper on a GTX 1070 against cuBLAS 10.0 / cuDNN 7.0. Do not generalize to current Triton versions or GPUs. Present Triton as the 2019 paper describes it (Triton-C, Triton-IR, Triton-JIT); later versions were not read, so say nothing about them.
- XLA's statements come from a documentation page at a fixed commit; "near-roofline on Ampere" is XLA's own observation, not a benchmark we checked.
- Launch overhead: the guide gives no number. Do not quote microseconds.
- No GPU timing exists in the example; all numbers are counts.
