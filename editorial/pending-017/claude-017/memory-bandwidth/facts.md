# memory-bandwidth — fact sheet (batch 017)

## Scope

**This article answers:** what memory bandwidth is and how theoretical and effective bandwidth are computed; the roofline model (attainable performance = min(peak compute, bandwidth × intensity), ridge point, ceilings) from Williams, Waterman & Patterson; arithmetic (operational) intensity and how to compute it for an operation; which operations are memory-bound and which compute-bound (elementwise ops, reductions, matrix-vector, matrix multiplication by size, attention); kernel fusion as the main fix for memory-bound chains; why LLM decoding is bandwidth-bound while prefill is compute-bound, including the cap the KV cache puts on intensity; and FlashAttention's IO-aware tiling as far as §§1–3.2 of the paper.

**Neighbouring topics (catalogue IDs):**
- `gpu-memory` (sibling 017, same pair): the capacity side — memory hierarchy levels and what fills memory. Here only the bandwidth of each level matters.
- Published and linkable: `gpu-computing`, `flash-attention` (full algorithm and derivation), `kv-cache`, `mixed-precision`, `matrix-multiplication`, `attention`, `parallel-computing`, `floating-point`, `speculative-decoding`, `grouped-query-attention`, `multiquery-attention`.
- Unpublished (inline code): `gpu-kernels`, `operator-fusion`, `model-compilation`, `model-serving`, `batch-inference`, `dynamic-batching`, `quantization`.

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-03)

| ID | What was read |
|---|---|
| `williams-roofline-2009-scoped-017` | S. Williams, A. Waterman, D. Patterson, "Roofline: An Insightful Visual Performance Model for Multicore Architectures", CACM 52(4), April 2009. Read the open copy deposited by Lawrence Berkeley National Laboratory on eScholarship (record 78h8v7mr; 11-page author manuscript titled "...for Floating-Point Programs and Multicore Architectures", marked "Submitted to CACM April 2008. Revised August and October 2008"), via pdftotext. Read §1, §2, §3 (operational intensity, the min formula, Opteron X2 example), §4 (ridge point, X2 vs X4, ceilings 1–5), §6.2 opening, §7 fallacies (all headings and answers that extracted cleanly), §8 conclusions. Not read: §6 kernel-by-kernel results and tables (text extraction scrambled), §5, the online appendix. The final typeset CACM version was not accessible (ACM blocked the fetch); wording may differ. |
| `nvidia-cuda-programming-guide-12-4-scoped-017` | CUDA C++ Programming Guide, archived 12.4.0 HTML: §5.1, §5.2.3, §5.3, §5.3.2 (as in gpu-memory; same row). |
| `nvidia-cuda-best-practices-12-4-scoped-017` | CUDA C++ Best Practices Guide, archived 12.4.0 HTML, via curl and text conversion: §8.2 Bandwidth, §8.2.1 Theoretical Bandwidth Calculation, §8.2.2 Effective Bandwidth Calculation, §8.2.3, §9 opening, §9.1 opening, §9.2 opening and Table 1 (memory spaces), §18.1 (overall strategies). Not read: the rest, including the coalescing examples in §9.2.1 and the occupancy chapter. |
| `nvidia-a100-whitepaper-2020-scoped-017` | A100 whitepaper V1.0: Table 1 p. 15, pp. 16, 33–37 (same row as gpu-memory). |
| `context-flashattention-v1` | (existing row, reused unchanged.) arXiv:2205.14135v1 via pdftotext and a rendered image of p. 6: abstract, §1, §2.1–2.2, Algorithm 0, §3.1 (tiling, recomputation, kernel fusion, Algorithm 1, Theorem 1), §3.2 (Theorem 2, Proposition 3, Fig. 2), §3.3 opening. Not read: §4 experiments beyond the §1 summary, §5, appendices. |
| `context-pagedattention-v1` | (existing row.) §2.1 (prompt vs generation phase), §2.3 (batching amortizes weight movement), §3 (same reading as gpu-memory). |
| `mixed-precision-training-2018-v3` | (existing row.) §1: the three performance limiters and how reduced precision addresses two of them. |

## Key claims

1. Williams et al. expected off-chip memory bandwidth to often be the constraining resource and built a model relating performance to off-chip memory traffic. [roofline §3]
2. They define operational intensity as operations per byte of DRAM traffic, counted after cache filtering; they avoid "arithmetic intensity" because that term measured processor–cache traffic. (FlashAttention and most ML writing say "arithmetic intensity" for operations per byte of memory access, citing the roofline paper.) [roofline §3; flash §2.1]
3. Roofline: attainable GFLOP/s = min(peak floating-point performance, peak memory bandwidth × operational intensity), drawn on log-log axes; the bound is computed once per machine and reused for every kernel. [roofline §3, §4]
4. The ridge point, where the slanted and flat roofs meet, is the minimum intensity needed to reach peak; far to the right means only high-intensity kernels can reach peak. Opteron X2 → X4 moved the ridge from 1.0 to 4.4. [roofline §4]
5. The roofline is an upper bound, not a prediction; ceilings below it (ILP/SIMD, FP balance, unit-stride access, memory affinity, software prefetching) show which optimizations are needed to approach it. [roofline §4]
6. Peak memory bandwidth in the model is a measured, sustainable figure (they wrote microbenchmarks; STREAM is an alternative), not DRAM pin bandwidth. [roofline §3]
7. The diagonal can be another level, such as L2 bandwidth, if the working set fits; long memory latency shows up as lower ceilings. [roofline §7]
8. On the 16 kernel–machine combinations measured, operational intensity ranged from 0.25 to 1.64 (median 0.60) while the x86 ridge points were 4.4 and 6.7. [roofline §8]
9. CUDA performance advice: identify the limiter first; optimizing instructions of a memory-limited kernel gains little; compare achieved FLOP/s or memory throughput with the device peak. [cuda-pg §5.1]
10. Global memory bandwidth is low compared with on-chip bandwidth and arithmetic throughput, so non-optimal global accesses hurt most; access patterns can change throughput by an order of magnitude. [cuda-pg §5.3; cuda-bpg §18.1]
11. Theoretical bandwidth = memory clock × bus width in bytes × 2 (double data rate): V100 0.877 GHz × 4096/8 × 2 = 898 GB/s (836.4 GiB/s with 1024³); use the same divisor for theoretical and effective figures. Effective bandwidth = (bytes read + bytes written)/10⁹/time. [cuda-bpg §8.2.1–8.2.2]
12. Device memory bandwidth (898 GB/s on V100) is far higher than host–device PCIe x16 Gen3 (16 GB/s). [cuda-bpg §9.1]
13. A100 (SXM4, 40 GB): HBM2 at 1215 MHz DDR on a 5120-bit interface, 1555 GB/s; peak FP16 Tensor Core 312 TFLOPS dense (624 with structured sparsity), FP32 19.5 TFLOPS; peaks are at boost clock. [a100 Table 1 p. 15, p. 16, Table 4 pp. 36–37]
14. Derived: A100 ridge point = 312e12 / 1555e9 ≈ 200.6 FLOP/byte for FP16 Tensor Core math, 12.5 for FP32. [arithmetic in example.py]
15. FlashAttention: on GPUs compute speed has outpaced memory speed, and most Transformer operations are bottlenecked by memory accesses. A100 example: 40–80 GB HBM at 1.5–2.0 TB/s and 192 KB SRAM per SM × 108 SMs at about 19 TB/s (estimated). [flash §1, §2.1]
16. Compute-bound: time set by arithmetic; examples matmul with large inner dimension, convolution with many channels. Memory-bound: time set by memory accesses; examples elementwise (activation, dropout) and reductions (sum, softmax, batch norm, layer norm). [flash §2.1]
17. Kernel fusion is the most common fix for memory-bound operations: load the input once and apply several operations; in training, intermediates still have to be written for the backward pass. [flash §2.1]
18. Standard attention writes S = QKᵀ and P = softmax(S) (N×N) to HBM and reads them back (Algorithm 0), Θ(Nd + N²) HBM accesses; FlashAttention tiles Q, K, V into SRAM and needs Θ(N²d²/M) accesses for SRAM size M (d ≤ M ≤ Nd); no exact algorithm does asymptotically better for all M. [flash §2.2, §3.2 Theorem 2, Proposition 3]
19. FlashAttention does more FLOPs (recomputation in backward) but less HBM traffic: GPT-2 medium (N = 1024, d = 64, 16 heads, batch 64) on A100, forward + backward: 66.6 vs 75.2 GFLOPs, 40.3 vs 4.4 GB HBM read/write, 41.7 vs 7.3 ms (standard vs FlashAttention). Beyond block size 256 the runtime is bottlenecked by other factors. [flash Fig. 2 left/middle, §3.2]
20. FlashAttention's recomputation is a form of selective gradient checkpointing that speeds up the backward pass because it avoids HBM reads. [flash §3.1]
21. LLM serving: the prompt (prefill) phase processes all prompt tokens with matrix–matrix products and uses GPU parallelism well; the generation (decode) phase processes one token per step with matrix–vector products, underutilizes compute, is memory-bound and dominates a single request's latency. [paged §2.1]
22. Batching requests amortizes moving the shared weights; with enough requests the computation dominates. [paged §2.3]
23. Program speed is limited by arithmetic bandwidth, memory bandwidth or latency; reduced precision lowers memory-bandwidth pressure (fewer bits per value) and on recent GPUs half-precision math is 2× to 8× faster. [mp §1]
24. History: Williams et al. CACM April 2009 (Berkeley tech report UCB/EECS-2008-134 of October 2008 is an earlier version, not read); FlashAttention arXiv May 2022; PagedAttention September 2023. [roofline deposit metadata; arXiv headers]

## Equations

$$P_{\text{attainable}}=\min\left(P_{\text{peak}},\ \beta\cdot I\right)$$
P_peak peak FLOP/s, β memory bandwidth (bytes/s), I arithmetic intensity (FLOP/byte). Roofline §3.

$$I=\frac{\text{FLOPs}}{\text{bytes moved to and from memory}},\qquad I^{*}=\frac{P_{\text{peak}}}{\beta}$$
I* ridge point.

$$I_{\text{matmul}}=\frac{2mkn}{b\,(mk+kn+mn)}$$
m×k times k×n, b bytes per value; for square n×n: 2n/(3b) = n/3 in fp16.

$$t\ \ge\ \max\left(\frac{\text{FLOPs}}{P_{\text{peak}}},\ \frac{\text{bytes}}{\beta}\right)$$
Lower bound on time (same model, written as time).

$$I_{\text{decode}}\approx\frac{B\,(2\Psi+4Lhc)}{2\Psi+B\cdot 2Lh\,c\cdot b}$$
Our model of one decode step: B sequences, Ψ parameters in fp16 (2Ψ bytes of weights read once), L layers, width h, c cached tokens per sequence, b bytes per value; numerator counts 2Ψ FLOPs per token for the weights and 4Lhc for attention. Not a source formula.

## Worked example (example.py, stdlib only, instant)

- A100 HBM2: 1215 MHz × 5120 bits / 8 × 2 = 1555.2 GB/s (whitepaper prints 1555 GB/s).
- Ridge points: FP16 Tensor Core 200.6, FP32 12.5 FLOP/byte.
- Intensity (fp16) and attainable TFLOP/s on the FP16 roofline: add two vectors 0.17 → 0.3 (memory); ReLU 0.25 → 0.4; matrix-vector 4096 1.00 → 1.6; matmul 64³ 21.33 → 33.2; matmul 512³ 170.67 → 265.4 (still memory); matmul 4096³ 1365.33 → 312.0 (compute).
- Fusing three elementwise ops on 2^28 fp16 values: 2.07 ms unfused vs 0.69 ms fused (bandwidth bound).
- Attention one head, N = 1024, d = 64, forward: standard 8.91 MB moved, 30.1 FLOP/byte; tiled with block 192 and 6 passes (on-chip budget 49152 values ≈ 96 KB) 2.62 MB, 102.4 FLOP/byte, 3.4× less traffic. Our simplified counter; not the paper's measurement.
- Decode, OPT-13B shape, context 1024: batch 1 → 1.0 FLOP/byte, ≥17.26 ms; 8 → 6.6, 21.04 ms; 64 → 21.6, 51.25 ms; 256 → 28.5, 154.82 ms; all memory-bound; cap 32.0 FLOP/byte as batch grows; batch 1 ≤ 60 tokens/s from weight reads; prefill of 1024 tokens 992 FLOP/byte → compute bound.

Limits: peak numbers are datasheet peaks; real kernels reach less; caches, overlap, latency, kernel launch costs and Tensor Core shape constraints are ignored. No timing is measured.

## Exercises (with answers)

1. **Understanding.** Why does doubling a GPU's peak FLOP/s not speed up layer normalization? — Layer norm is a reduction with intensity well below the ridge point; its time is bytes/bandwidth, which is unchanged. Only more bandwidth, fewer bytes (fusion, lower precision) help.
2. **Hand calculation.** fp16 matmul 1024×1024 times 1024×1024 on the A100 FP16 roofline: intensity and bound? — FLOPs 2·1024³ = 2.147e9; bytes 2·3·1024² = 6.29e6; I = 341.3 > 200.6 → compute-bound, time ≥ 2.147e9/312e12 = 6.9 µs (memory time 6.29e6/1555e9 = 4.0 µs).
3. **Boundary/counterexample.** "Matrix multiplication is compute-bound." Counterexamples? — Small or skinny matmuls: 64³ has I = 21.3, and matrix-vector (decode at batch 1) has I ≈ 1, both far below 200.6. Whether matmul is compute-bound depends on its shape and the hardware's ridge point.
4. **Transfer/method choice.** A chatbot serving a 13B model at batch 1 generates about 50 tokens/s on an A100 40GB. The team proposes buying a GPU with 2× FP16 FLOP/s and the same bandwidth. Advice? — Decode at batch 1 is bound by reading 26 GB of weights per token: 1555 GB/s / 26 GB ≈ 60 tokens/s ceiling. More FLOP/s barely helps. Options: batch more requests (amortizes weight reads, but KV reads cap intensity near 32 at 1K context), quantize weights and KV cache (fewer bytes), fewer KV heads (`grouped-query-attention`), `speculative-decoding`, or a GPU with more bandwidth.
5. **Evidence judgment.** FlashAttention does more FLOPs than standard attention yet runs 5.7× faster in Fig. 2. Contradiction? — No. Attention as implemented by Algorithm 0 is memory-bound; time follows HBM traffic (40.3 → 4.4 GB), not FLOPs (66.6 → 75.2). 41.7/7.3 = 5.7.

## Chinese terminology

| English | 中文 |
|---|---|
| memory bandwidth | 内存带宽 |
| theoretical / effective bandwidth | 理论带宽 / 有效带宽 |
| roofline model | 屋顶线模型（Roofline 模型） |
| arithmetic intensity | 算术强度 |
| operational intensity | 运算强度 |
| ridge point | 脊点 |
| ceiling | 天花板（性能上限线） |
| memory-bound | 访存受限（内存受限） |
| compute-bound | 计算受限 |
| peak FLOP/s | 峰值算力（每秒浮点运算次数） |
| elementwise operation | 逐元素运算 |
| reduction | 归约 |
| matrix-vector product | 矩阵-向量乘法 |
| kernel fusion | 核融合（算子融合） |
| IO-aware | IO 感知 |
| tiling | 分块 |
| prefill / decode | 预填充 / 解码 |
| HBM / SRAM | 高带宽内存（HBM）/ 片上 SRAM |
| double data rate | 双倍数据速率 |

## Pitfalls for the writer

- The roofline paper says "operational intensity" and counts DRAM traffic after caches; say so once, then use "arithmetic intensity" as ML practice does.
- The roofline gives an upper bound; achieved performance is usually lower.
- Ridge 200.6 uses dense FP16 Tensor Core peak; with FP32 math it is 12.5; with sparsity peak it would double. State which peak.
- The decode model ignores caches and overlap; quote its numbers as model outputs.
- The attention traffic counter is ours, forward only, one head; the paper's 9× fewer accesses (Fig. 2, fwd+bwd, full model) is a measurement.
- 19 TB/s SRAM bandwidth is FlashAttention's estimate, not an NVIDIA spec.
- Do not claim FlashAttention reduces FLOPs.
