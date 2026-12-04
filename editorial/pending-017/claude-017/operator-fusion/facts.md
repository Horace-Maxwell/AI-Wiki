# operator-fusion — fact sheet (batch 017)

## Scope

**This article answers:** what operator fusion (kernel fusion) is: running several operations of a computation graph in one GPU kernel so that intermediate results stay in registers or shared memory instead of being written to and read back from device memory (HBM); why it helps memory-bound operations (elementwise ops, reductions) and saves kernel launches; the main patterns (elementwise chains, a reduction fused with its injective inputs, elementwise work fused into the output "epilogue" of a matrix multiply or convolution); FlashAttention as fused attention made possible by tiling plus online softmax; compiler-driven fusion (TVM's four operator categories and fusion rules, XLA's fusion pass and its invariants, Triton as XLA's code generator for fusions with matmul or softmax); and when fusion does not help (compute-bound operators, intermediates that must be saved for the backward pass, opaque operators, library calls that cannot be fused, combinatorial growth of hand-written fused kernels).

**Neighbouring topics (catalogue IDs):**
- Sibling 017 topics, unpublished (inline code): `gpu-kernels` (what a kernel is, launch overhead, shared memory; written in this pair), `memory-bandwidth` (roofline and arithmetic intensity, the reason memory-bound ops benefit; written in parallel), `gpu-memory` (memory levels), later `model-compilation` (whole-model compilers; fusion is one of their passes).
- Published and linkable: `flash-attention` (the full online-softmax derivation; this article only uses FlashAttention as an example of fusion), `attention`, `softmax`, `computational-graphs`, `matrix-multiplication`, `gpu-computing`, `activation-checkpointing` (recomputation instead of storing), `activation-functions`, `gelu-silu`, `layer-normalization`, `dropout`, `convolution`, `relu`.

## Kind and level

`engineering`, level `advanced` (uses kernels, memory hierarchy and the attention softmax; FlashAttention part is advanced). Prerequisites point to published topics.

## Sources actually read (2026-12-03)

| ID | What was read |
|---|---|
| `context-flashattention-v1` | Existing row in sources.ts, reused unchanged. For this article I downloaded arXiv:2205.14135v1 and read via pdftotext: abstract, §1, §2.1 (memory hierarchy, execution model, compute- vs memory-bound, kernel fusion paragraph), §2.2 with Algorithm 0, §3.1 (tiling, recomputation, "Implementation details: Kernel fusion", Algorithm 1, Theorem 1), §3.2 (Theorem 2, Proposition 3, Fig. 2 incl. the table), §3.3 (block-sparse), the §4 opening bullet list, and the "Limitations and Future Directions" section. Rendered pp. 5–6 as images to check Algorithm 1 and the Fig. 2 table. Not read: §4.1–4.3 details, appendices (backward pass, proofs). |
| `chen-tvm-2018-scoped-017` | T. Chen, T. Moreau, Z. Jiang, L. Zheng, E. Yan, M. Cowan, H. Shen, L. Wang, Y. Hu, L. Ceze, C. Guestrin, A. Krishnamurthy, "TVM: An Automated End-to-End Optimizing Compiler for Deep Learning", arXiv:1802.04799v3 (5 Oct 2018; OSDI 2018), pdftotext. Read abstract, §1, §2 (overview), §3 (graph-level optimizations: operator fusion with the four categories and rules, Fig. 4, data layout transformation, the paragraph on fused-kernel combinatorics), and the opening of §4 and §4.1. Not read: rest of §4, §5 (ML cost model), §6 evaluation, §7–§8, references. |
| `openxla-gpu-architecture-doc-scoped-017` | "XLA:GPU Architecture Overview", `docs/gpu_architecture.md` at openxla/xla commit 21a715c24ab7b446c4784589778b54c16c05a99c (2026-08-31; file last changed 2025-06-18), read in full (253 lines, Markdown). Images not seen. |
| `openxla-architecture-doc-scoped-017` | "XLA architecture", `docs/architecture.md` at the same commit (file last changed 2023-02-27), read in full (71 lines). |
| `nvidia-cuda-programming-guide-12-4-scoped-017` | Row copied unchanged from the sibling folders. For this article: §5.2.1 (data shared between blocks needs two kernel invocations through global memory), §3.2.8.7 opening (per-kernel launch overhead, CUDA Graphs), §5.3 (stage data in shared memory; global bandwidth low compared with on-chip bandwidth). Same reading as recorded in `gpu-kernels`. |

Not read: the XLA source code or the `GpuInstructionFusion` pass, PyTorch's compiler (TorchInductor) documentation, cuBLASLt epilogue documentation, CUTLASS, FlashAttention-2/3, Apex FMHA, the TVM evaluation section.

## Key claims

1. Operator fusion combines multiple operators into a single kernel without saving the intermediate results in memory; TVM's authors say it can greatly reduce execution time, particularly on GPUs and specialized accelerators. [tvm §3]
2. Kernel fusion is the most common way to accelerate memory-bound operations: if several operations apply to the same input, the input is loaded from HBM once instead of once per operation; compilers can fuse many elementwise operations automatically. [flashattention §2.1]
3. Memory-bound operations are those whose time is set by memory accesses, not arithmetic: elementwise ops (activation, dropout) and reductions (sum, softmax, batch norm, layer norm); compute-bound examples are matrix multiplies with a large inner dimension and convolutions with many channels. [flashattention §2.1]
4. Each GPU kernel loads inputs from HBM to registers and SRAM, computes, and writes outputs to HBM; on an A100, HBM is 40–80 GB at 1.5–2.0 TB/s, while on-chip SRAM is 192 KB per SM on 108 SMs at an estimated 19 TB/s (the paper's figures). [flashattention §2.1]
5. XLA's documentation calls fusion its single most important optimization: it groups multiple operations into one kernel, which speeds up memory-bound GPU workloads by passing intermediates in registers or shared memory instead of writing them to HBM and reading them back. [xla-gpu "Fusion"]
6. XLA's fusion invariants: no intermediate inside a fusion is materialized in HBM, and a fusion is always compiled to exactly one GPU kernel. [xla-gpu "Fusion"]
7. XLA example: the JAX function -((a @ b) * 0.125), with a type conversion, a dot, a multiply by a broadcast constant and a negation, becomes a single fusion whose backend config says Triton generates it with chosen tile sizes (block_m/n/k 64). [xla-gpu "Running Example", "HLO Optimizations on Running Example"]
8. XLA runs target-independent operation fusion first, then the GPU backend performs further fusions that suit the GPU programming model and may pattern-match operations to optimized library calls. [xla-arch "How it works" steps 1–2]
9. One stated objective of XLA is to reduce reliance on custom ops by making automatically fused low-level ops as fast as custom ops that were originally fused by hand; another is to eliminate runtime overhead of short-lived ops by compiling subgraphs. [xla-arch "Objectives"]
10. Libraries such as cuBLAS and cuDNN have verified fast performance but often preclude complex fusion opportunities; XLA uses Triton for advanced fusions that include matrix multiplication or softmax and emits LLVM IR directly for reductions, transposes and similar operations. [xla-gpu "Library Selection", "Triton code generation"]
11. TVM sorts graph operators into four categories: injective (one-to-one map, e.g. add), reduction (e.g. sum), complex-out-fusable (can fuse elementwise maps to its output, e.g. conv2d), and opaque (cannot be fused, e.g. sort). [tvm §3]
12. TVM's rules: multiple injective operators fuse into another injective operator; a reduction can be fused with its input injective operators (e.g. scale and sum); a complex-out-fusable operator such as conv2d can fuse elementwise operators to its output. [tvm §3]
13. TVM reports fused operators giving 1.2× to 2× speedups by reducing memory accesses, on conv+bn+relu, depthwise-conv+bn+relu, an RNN cell and an LSTM cell on an NVIDIA Titan X (Fig. 4). [tvm §3, Fig. 4]
14. Frameworks that relied on an operator library needed the library to provide every fused pattern; the number of fused kernels grows combinatorially with data layouts, data types and accelerator intrinsics, which TVM's authors call unsustainable and answer with generated code. [tvm §3]
15. Standard attention (Algorithm 0) writes S = QKᵀ to HBM, reads it back to compute P = softmax(S), writes P, then reads P and V to compute O; it needs Θ(Nd + N²) HBM accesses and O(N²) memory for S and P. Masking or dropout on the attention matrix adds further elementwise passes, and fusing masking with softmax had been tried before. [flashattention §2.2, Theorem 2]
16. FlashAttention splits Q, K, V into blocks, loads them into on-chip SRAM, and computes the softmax one block at a time by keeping two statistics per row, the running maximum m and the running sum ℓ, rescaling earlier partial results when the maximum changes; this gives the exact softmax. [flashattention §3.1, Algorithm 1]
17. Tiling lets FlashAttention implement the whole computation (matrix multiply, softmax, optional masking and dropout, matrix multiply) in one CUDA kernel that loads inputs from HBM and writes only the result back. [flashattention §3.1 "Implementation details: Kernel fusion"]
18. Algorithm 1 returns softmax(QKᵀ)V exactly with O(N²d) FLOPs and O(N) extra memory beyond inputs and output; it needs Θ(N²d²M⁻¹) HBM accesses for SRAM size M (d ≤ M ≤ Nd), and no exact attention algorithm can asymptotically do better for all M in [d, Nd]. [flashattention Theorem 1, Theorem 2, Proposition 3]
19. For the backward pass FlashAttention stores O and the softmax statistics and recomputes S and P on chip instead of reading a stored N×N matrix; the authors describe this as selective gradient checkpointing that speeds up the backward pass despite more FLOPs. [flashattention §3.1 "Recomputation"]
20. On GPT-2 medium (sequence 1024, head dimension 64, 16 heads, batch 64, A100, forward + backward), standard attention needed 66.6 GFLOPs, 40.3 GB of HBM reads and writes and 41.7 ms; FlashAttention 75.2 GFLOPs, 4.4 GB and 7.3 ms. Larger blocks reduce HBM accesses and runtime until other factors bind beyond block size 256. [flashattention Fig. 2 and §3.2]
21. Limit stated by the FlashAttention authors: in the context of training, intermediate values still need to be written to HBM for the backward pass, which reduces the effectiveness of naive kernel fusion. [flashattention §2.1]
22. Limit stated by the FlashAttention authors: each new attention variant needs a new hand-written CUDA kernel in a much lower-level language than PyTorch, which takes significant engineering effort and may not transfer across GPU architectures; they call for compiling high-level descriptions to IO-aware CUDA. [flashattention "Limitations and Future Directions"]
23. Data shared between thread blocks has to go through global memory in two separate kernel invocations, which adds both kernel-launch overhead and global-memory traffic; the guide advises keeping communicating computation within one block where possible. [cuda-guide §5.2.1]
24. Each kernel placed into a stream costs host-side setup; for short kernels this overhead can be a significant fraction of end-to-end time; CUDA Graphs reduce it by setting up a whole sequence once. [cuda-guide §3.2.8.7]
25. Global memory bandwidth is low compared with on-chip bandwidth and arithmetic throughput, so the guide's first rule is to maximize use of on-chip memory (shared memory, caches). [cuda-guide §5.3]

## Equations

Symbols: n elements per tensor; k operations in an elementwise chain; each op reads one tensor and writes one (extra inputs counted separately); N sequence length; d head dimension; B_c rows of K and V per block.

$$\text{traffic}_{\text{unfused}}=2kn,\qquad \text{traffic}_{\text{fused}}=2n$$

Reading: a chain of k one-input elementwise kernels reads and writes the whole tensor k times; fused, it reads the input once and writes the output once. (Our counting model; extra inputs such as a bias add a term.)

$$A_{\text{standard}}=4Nd+4N^{2},\qquad A_{\text{tiled}}=2Nd+\frac{N}{B_c}\left(3Nd+4N\right)$$

Reading: standard attention reads Q, K, V, writes O, and writes and re-reads both N×N matrices; the tiled kernel reads K and V once, but for every K/V block it re-reads and rewrites the output and the row statistics, so bigger K/V blocks mean fewer passes. (Our element count of Algorithm 0 and Algorithm 1 as written, each matrix read/written once per step; the paper gives only Θ bounds.)

$$m=\max(m_{1},m_{2}),\qquad \ell=e^{m_{1}-m}\ell_{1}+e^{m_{2}-m}\ell_{2}$$

Reading: two partial softmax sums computed with different maxima can be merged exactly by rescaling each to the common maximum. [flashattention §3.1]

## Worked example (example.py, numpy only, about 0.2 s)

An `HBM` class holds named arrays and counts every element loaded or stored; "kernels" are counted explicitly. Nothing runs on a GPU.

1. y = gelu(x + bias) + res on 1024 × 1024 float32 (n = 1,048,576): unfused 3 kernels move 7,341,056 elements (29.36 MB); fused 1 kernel moves 3,146,752 (12.59 MB), 2.33× less; fused but also saving t1 = x + bias for the backward pass moves 4,195,328 (16.78 MB), only 1.75× less than unfused. Outputs bitwise equal (same float32 operations, only the tiling differs). Hand check: 7n + 1024, 3n + 1024, 4n + 1024.
2. Epilogue fusion Y = relu(AW + b), A 512×256, W 256×512 (small integers): separate kernels (matmul, bias add, ReLU) 3 launches, 1,573,376 elements; fused epilogue 1 launch, 524,800 elements, ratio 3.00, bitwise equal. Inputs counted as read once in both (an idealization; see `gpu-kernels` for tiling re-reads). Hand check: MK + KN + 5MN + N vs MK + KN + MN + N.
3. Attention N = 1024, d = 64 in float64: standard 4,456,448 element accesses and 2,097,152 extra elements stored (S and P); tiled with online softmax, B_r = 64: B_c = 64 → 3,342,336 (ratio 1.33), B_c = 128 → 1,736,704 (2.57), B_c = 256 → 933,888 (4.77); the measured counts equal the formula; max |O_tiled − O_standard| < 1e-12 in every case; extra storage 2048 (row max and row sum).
4. Simplified TVM rules on the chain conv2d, bias_add, relu, scale, sum, sort, exp, mul: 8 operators → 4 kernels: conv2d+bias_add+relu+scale | sum | sort | exp+mul. (Our simplification: we do not fuse a reduction onto a group headed by conv2d, because the paper's rules do not say so.)

## Exercises (with answers)

1. **Understanding.** Why does fusing x → relu → scale → add-bias help on a GPU even though the arithmetic is unchanged? — Each op is memory-bound: its time is set by reading and writing the tensor, not by the few FLOPs per element (flashattention §2.1). Unfused, the tensor goes to HBM and back three times and the GPU pays three launch overheads; fused, it is read once and written once, with intermediates in registers (xla-gpu "Fusion"; cuda-guide §3.2.8.7).
2. **Hand calculation.** A chain of four one-input elementwise ops on a float16 tensor of 8 million elements. Bytes moved unfused and fused? — Unfused: 4 ops × (read + write) × 8e6 × 2 bytes = 128 MB. Fused: (read + write) × 8e6 × 2 = 32 MB, 4× less. If the backward pass needs the outputs of ops 1 and 3 saved, the fused kernel must also write them: 32 + 2 × 16 = 64 MB, only 2× less.
3. **Hand calculation (attention).** N = 2048, d = 64, B_c = 128 with the counting model above. — Standard: 4 × 2048 × 64 + 4 × 2048² = 524,288 + 16,777,216 = 17,301,504. Tiled: 2 × 2048 × 64 + (2048/128) × (3 × 2048 × 64 + 4 × 2048) = 262,144 + 16 × (393,216 + 8,192) = 262,144 + 6,422,528 = 6,684,672. Ratio ≈ 2.59.
4. **Boundary/counterexample.** Someone proposes fusing a sort into the elementwise kernel before it, and fusing a bias add into a huge 8192×8192×8192 matrix multiply "for a 3× saving". What do you say? — Sort is opaque in TVM's classification and cannot be fused (tvm §3). For the big matrix multiply, the epilogue saves a few passes over the 8192² output, but the matmul does 2 × 8192³ FLOPs and is compute-bound (flashattention §2.1 lists large matmuls as compute-bound); the saved traffic is a small share of its runtime, so the end-to-end gain is small even though the byte count of the epilogue part drops 3×. Fusion pays most where memory traffic dominates.
5. **Transfer/method choice.** A new attention variant with a custom mask is slow in PyTorch eager mode. Options: write a CUDA kernel, write a Triton kernel, rely on a compiler. — A compiler (XLA) fuses elementwise and reduction chains automatically and can use Triton for fusions with matmul or softmax (xla-gpu). If the variant needs the FlashAttention-style tiling with online softmax, a compiler may not discover it; the FlashAttention authors note that each variant then needs a hand-written CUDA kernel (flashattention Limitations). A tile-level language such as Triton lowers that cost (see `gpu-kernels`). Check the result against standard attention to within rounding, as the example does.

## Chinese terminology

| English | 中文 |
|---|---|
| operator fusion / kernel fusion | 算子融合 / 核融合 |
| fused kernel | 融合核函数 |
| operator (graph node) | 算子 |
| computation graph | 计算图 |
| intermediate result / materialize | 中间结果 / 物化（写回显存） |
| elementwise operation | 逐元素运算 |
| reduction | 归约 |
| injective operator | 单射型算子（一对一映射） |
| complex-out-fusable | 输出可融合的复杂算子 |
| opaque operator | 不透明算子 |
| epilogue | 尾处理（epilogue） |
| memory-bound / compute-bound | 访存受限 / 计算受限 |
| HBM / on-chip SRAM | 高带宽内存（HBM）/ 片上 SRAM |
| tiling | 分块 |
| online softmax | 在线 softmax |
| running maximum / running sum | 运行最大值 / 运行和 |
| recomputation | 重计算 |
| IO-aware | IO 感知 |
| launch overhead | 启动开销 |
| code generation | 代码生成 |
| pattern matching | 模式匹配 |
| backward pass | 反向传播 |

## Pitfalls for the writer

- Fusion saves memory traffic and launches, not arithmetic. FlashAttention even does more FLOPs (75.2 vs 66.6 GFLOPs) and is faster because HBM traffic falls (40.3 → 4.4 GB). Those numbers are from the paper's Fig. 2 on an A100, not ours.
- The example's counts are element accesses in a model that ignores caches and assumes each matrix is read once per algorithm step; they are not bytes measured on hardware. The standard-attention count is a minimum for Algorithm 0.
- The tiled count shows why block size matters: with B_c = d = 64 the saving is only 1.33×. The paper's asymptotic Θ(N²d²/M) requires blocks that grow with SRAM size M. Do not quote Algorithm 1 line 1's block-size rule: in v1 as printed it reads B_r = ⌈M/4d⌉, B_c = min(⌈M/4d⌉, d), which caps B_c at d and would not give the theorem's bound; we set block sizes directly and avoid the issue.
- "Exact" for FlashAttention means mathematically identical; in floating point the result differs from standard attention at rounding level (example: below 1e-12 in float64). The elementwise fusion and epilogue examples are bitwise equal only because the same float32 operations are applied in the same order (and integer-valued matrices make matmul sums exact).
- TVM's 1.2–2× fusion speedups are from its Fig. 4 on a Titan X for four workloads. Do not generalize.
- XLA documentation statements ("single most important optimization", "near-roofline") are the XLA team's descriptions at commit 21a715c, not measurements we checked.
- The toy TVM fuser is our simplified reading of four rules, not TVM's implementation.
- Fusing a producer into several consumers can duplicate work; no source read says how XLA or TVM handle that, so do not claim specifics.
- `flash-attention` is published: link to it for the derivation rather than re-deriving everything.
