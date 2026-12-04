# tensor-parallelism — fact sheet (batch 017)

## Scope

**This article answers:** what tensor parallelism is (splitting the weight matrices inside one layer across devices, so each device holds and computes a slice of every layer); how Megatron-LM splits a transformer layer (MLP: first weight matrix by columns, second by rows, one sum at the end; attention: heads split across devices, output projection by rows), why that order needs only one all-reduce per block in the forward pass and one in the backward pass (two of each per transformer layer), what is replicated (layer norm, dropout, residual) and how the embedding and loss are handled; how much memory and communication it costs as the split grows; sequence parallelism (Korthikanti et al. 2022), which splits the replicated parts along the sequence and replaces each all-reduce by a reduce-scatter plus an all-gather; and why tensor parallelism is kept inside a server with fast links (NVLink/NVSwitch) while pipeline parallelism is used across servers.

**Neighbouring topics (catalogue IDs):**
- `pipeline-parallelism` (sibling in this pair, unpublished at writing time; inline code): splitting the model by layers into stages, micro-batches, bubbles. Only the comparison of communication patterns and the "TP inside a node, PP across nodes" rule are here.
- `distributed-training` (overview) and `data-parallelism` (being written in parallel; inline code): replicating the model and splitting the batch. Only the hybrid grouping (model-parallel groups inside a server, data-parallel groups across) is mentioned here.
- `all-reduce` (later; inline code): how ring all-reduce works. Here only the fact that a ring all-reduce is a reduce-scatter followed by an all-gather, and the 2(t−1)/t volume factor implied by Narayanan et al.'s cost model.
- `zero-optimization`, `fsdp` (later; inline code): sharding optimizer state, gradients and parameters across data-parallel ranks; mentioned only as an alternative family.
- Published, link: `transformer`, `multihead-attention`, `attention`, `matrix-multiplication`, `multilayer-perceptron`, `gelu-silu`, `layer-normalization`, `dropout`, `activation-checkpointing`, `gpu-computing`, `mixed-precision`, `backpropagation`, `parallel-computing`.

## Kind and level

`engineering`, level `advanced`.

## Sources actually read (2026-12-03)

| ID | What was read |
|---|---|
| `shoeybi-megatron-lm-2019-scoped-017` | M. Shoeybi, M. Patwary, R. Puri, P. LeGresley, J. Casper, B. Catanzaro, "Megatron-LM: Training Multi-Billion Parameter Language Models Using Model Parallelism", arXiv 1909.08053v4 (13 Mar 2020; v1 17 Sep 2019). PDF via pdftotext. Read in full: abstract, §1, §2 (2.1–2.3), §3 (model-parallel transformers, Code 1, Figs. 3–4 captions, embedding and loss), §4 (setup, data, optimisation), §5 (hardware, scaling analysis, Tables 1–5 text), §6 conclusion, Appendix A table, Appendix B (B.1 hybrid model and data parallelism, B.2 random number generation), Appendix D (D.1 attention heads, Table 7; D.2 strong scaling, Table 8), Appendix E text. Not read: Appendix C generated samples (skimmed only), reference list beyond lookups. Figures are images; only captions and text read. |
| `korthikanti-activation-recomputation-2022-scoped-017` | V. Korthikanti, J. Casper, S. Lym, L. McAfee, M. Andersch, M. Shoeybi, B. Catanzaro, "Reducing Activation Recomputation in Large Transformer Models", arXiv 2205.05198v1 (10 May 2022). PDF via pdftotext. Read: abstract, §1–§7 main text (pp. 1–13), Tables 1–5. Not read: Appendices A–C (FLOPs derivation, memory optimisation for the first pipeline stage, partial recomputation of microbatches), figures beyond captions. |
| `narayanan-megatron-ptdp-2021-scoped-017` | D. Narayanan, M. Shoeybi, J. Casper, P. LeGresley, M. Patwary, V. Korthikanti, D. Vainbrand, P. Kashinkunti, J. Bernauer, B. Catanzaro, A. Phanishayee, M. Zaharia, "Efficient Large-Scale Language Model Training on GPU Clusters Using Megatron-LM", SC '21; arXiv 2104.04473v5 (23 Aug 2021). PDF via pdftotext (13 pages). Read: abstract, §1, §2 (2.1, 2.2.1, 2.2.2, 2.3), §3 (3.1–3.5 with takeaways), §4 (4.1 scatter/gather, 4.2 computation optimisations), §5 (5.1–5.9 text; tables and figures through captions and text), §6 related work. Not read: appendix (FLOP derivation), §7 beyond its heading. Page numbers from the extracted text are unreliable, so locators use section numbers. |

The data.json row for `narayanan-megatron-ptdp-2021-scoped-017` is copied identically from the sibling `distributed-training` folder (same ID, same paper and version); this topic's own locators are in data.json `sourceChecks`.

Not read (do not cite): Mesh-TensorFlow (Shazeer et al. 2018), GSPMD, SageMaker model parallelism, Li et al. 2021 sequence parallelism (only as described by Korthikanti et al.), NCCL documentation, NVLink specifications for A100 (no bandwidth figure for A100 NVLink was read; the only intra/inter-server bandwidth numbers used are Megatron-LM's DGX-2H figures and Korthikanti's/Narayanan's 8 × 200 Gbps HDR InfiniBand per node).

## Key claims

1. Megatron-LM presents a simple intra-layer model-parallel approach for transformers that needs no new compiler or library changes and is implemented by inserting a few communication operations in native PyTorch; it is orthogonal and complementary to pipeline model parallelism. [shoeybi abstract, p. 1; §3, p. 5]
2. Shoeybi et al. describe two paradigms for scaling training: data parallelism (the minibatch is split across workers) and model parallelism (the model's memory use and computation are distributed); within model parallelism they distinguish layer-wise pipeline parallelism from more general distributed tensor computation, such as Mesh-TensorFlow. [shoeybi §2.3, p. 3]
3. For the MLP's first GEMM, Y = GeLU(XA), splitting A by rows (and X by columns) would give GeLU(X1A1 + X2A2), which is not equal to GeLU(X1A1) + GeLU(X2A2), so it would need a synchronisation point before the GeLU; splitting A by columns lets each device apply GeLU to its own slice independently. [shoeybi §3, eqs. 1–3, p. 4]
4. The second GEMM is split by rows, so it takes each device's GeLU output directly without communication; the partial outputs are then summed (reduced) across GPUs before dropout, which costs one all-reduce in the forward pass (operator g) and one in the backward pass (operator f). [shoeybi §3, p. 4]
5. Operator f is the identity in the forward pass and an all-reduce of the gradient in the backward pass; g is an all-reduce in the forward pass and the identity in the backward pass; the paper calls them conjugate and shows f in a few lines of PyTorch. [shoeybi §3, Code 1 and Fig. 3 caption, p. 4]
6. In self-attention, the GEMMs for queries, keys and values are split by columns so that each attention head's matrix multiplications run locally on one GPU; the output linear layer is split by rows; no communication is needed inside self-attention. [shoeybi §3, p. 4]
7. With this scheme all GEMMs in a transformer layer need only two all-reduces in the forward pass and two in the backward pass, four communication operations per layer in total. [shoeybi §3, p. 4; Fig. 4 caption, p. 5]
8. The input embedding is split along the vocabulary dimension and needs an all-reduce after it; for the output layer, instead of all-gathering b × s × v logits, Megatron fuses the parallel output GEMM with the cross-entropy loss so only b × s values are communicated. [shoeybi §3, pp. 4–5]
9. Dropout, layer normalisation and residual connections are duplicated on every GPU rather than computed once and broadcast; layer-norm parameters are duplicated; each model-parallel worker optimises its own parameters, so updated parameter values need not be communicated. [shoeybi §3, p. 5]
10. Hybrid model and data parallelism: GPUs inside a server form model-parallel groups (e.g. 8 GPUs) and GPUs with the same position across groups form data-parallel groups; the 8.3B model used 8-way model parallelism × 64-way data parallelism = 512 GPUs; all communication is NCCL called from PyTorch. [shoeybi App. B.1, p. 11]
11. Dropout outside model-parallel regions uses the same seed on all model-parallel workers; dropout inside model-parallel regions uses a separate generator seeded uniquely per worker. [shoeybi App. B.2, pp. 11–12]
12. Shoeybi et al.'s hardware: up to 32 DGX-2H servers (512 V100 32GB GPUs), 300 GB/s between GPUs inside a server via NVSwitch and 100 GB/s between servers using 8 InfiniBand adapters per server. [shoeybi §5, p. 6]
13. The 1.2B-parameter baseline on one V100 sustains 39 TFLOP/s (30% of peak); the 8.3B model with 8-way model parallelism reaches 77% of linear weak scaling, and 74% with 64-way data parallelism on 512 GPUs; the abstract reports 15.1 PFLOP/s sustained with 76% scaling efficiency. [shoeybi abstract, p. 1; §5.1.1 and Fig. 5, p. 6]
14. Strong scaling of the 1.2B model at fixed batch size 8: speedups of 1.64× on 2 GPUs, 2.34× on 4 and 2.98× on 8; returns diminish as per-GPU computation shrinks and memory bandwidth and communication overheads dominate. [shoeybi App. D.2, Table 8, pp. 14–15]
15. At 8.3B parameters and 8-way model parallelism, more heads (16, 24, 32) make some GEMMs smaller and the softmax larger, and scaling efficiency drops slightly (82%, 80%, 77%). [shoeybi App. D.1, Table 7, pp. 14–15]
16. Shoeybi et al. note that models over 16 billion parameters need more memory than the 16 GPUs of one DGX-2H and suggest hybrid intra-layer and inter-layer (pipeline) model parallelism with inter-node model parallelism for them. [shoeybi §6, p. 9]
17. Korthikanti et al.: tensor-level model parallelism increases communication and produces smaller, less efficient matrix multiplications, so it is typically limited to a small group of GPUs with high-speed links, such as GPUs connected with NVLink inside a DGX server. [korthikanti §1, p. 1]
18. Korthikanti et al. derive per-layer activation memory, in bytes with 16-bit activations and 1-byte dropout masks, of sbh(34 + 5as/h) without parallelism (attention block 11sbh + 5as²b, MLP 19sbh, two layer norms 4sbh). [korthikanti §4.1, eq. 1, p. 4]
19. With t-way tensor parallelism only the activations inside the attention and MLP blocks are split; block inputs, the layer norms and the dropouts after the blocks are replicated, so per-layer activation memory is sbh(10 + 24/t + 5as/(ht)), where the 10sbh term comes from the replicated parts. [korthikanti §4.2.1–4.2.2, eq. 2, pp. 5–6]
20. Sequence parallelism splits those non-tensor-parallel regions along the sequence dimension, since their operations are independent across positions; the converters are g (all-gather forward, reduce-scatter backward) and ḡ (reduce-scatter forward, all-gather backward); per-layer activation memory becomes sbh(34/t + 5as/(ht)), equation 1 divided by t. [korthikanti §4.2.2, eqs. 3–4, pp. 6–7]
21. Tensor parallelism needs four all-reduces per forward and backward pass; tensor plus sequence parallelism needs four all-gathers and four reduce-scatters; because a ring all-reduce consists of a reduce-scatter followed by an all-gather, the bandwidth used is the same, so sequence parallelism adds no communication volume. [korthikanti §4.2.2, p. 7]
22. Measured on one layer of a 22B model: sequence parallelism cut forward time from 7.7 to 7.2 ms because layer norm and dropout run on 1/t of the data, but the reduce-scatter plus all-gather executed slower than an all-reduce alone, reducing the gain. [korthikanti §6.2, Table 4, p. 11]
23. Sequence parallelism and selective activation recomputation each cut activation memory roughly in half, together about 5×; the paper reports 29.0–32.1% higher end-to-end throughput than full recomputation, and 54.2% model FLOPs utilisation for a 530B model on 2240 A100 GPUs. [korthikanti abstract, p. 1; §6.1, p. 10; §6.3, pp. 11–13]
24. Narayanan et al.: tensor parallelism works well up to about 20 billion parameters on DGX A100 servers (8 × 80GB A100); beyond that, its all-reduces must cross slower inter-server links instead of NVLink, and a high degree of model parallelism creates small GEMMs that can lower GPU utilisation. [narayanan2021 §1]
25. Narayanan et al.'s cost model: with tensor parallelism, tensors of size bsh are all-reduced among t ranks twice in the forward and twice in the backward pass per layer, for a total of 8bsh(t−1)/t per layer per device per micro-batch; pipeline parallelism sends bsh between each pair of consecutive devices per micro-batch (point-to-point). [narayanan2021 §3.2]
26. Takeaway #1 of Narayanan et al.: use tensor parallelism up to degree g on g-GPU servers, and pipeline parallelism to scale to larger models across servers. [narayanan2021 §3.2]
27. On 64 A100 GPUs with a GPT model of about 161–162 billion parameters, throughput peaked when the tensor-parallel size equalled the GPUs per node (8); sub-optimal combinations of tensor and pipeline parallelism gave up to 2× lower throughput even with fast inter-server links. [narayanan2021 §1; §5.4.1, Fig. 13]
28. Tensor parallelism needs its all-reduces for every micro-batch, while data parallelism communicates once per batch; across nodes this communication dominated training time in their 5.9B experiments, and larger t also means smaller matrix multiplications per GPU. [narayanan2021 §3.3.2; §5.4.3]
29. Narayanan et al. combine tensor, pipeline and data parallelism (PTD-P) to run training iterations of a 1-trillion-parameter GPT model at 502 PFLOP/s on 3,072 A100 GPUs (52% of peak per GPU). [narayanan2021 abstract; §1]

## Equations

Symbols: $X$ input activations (rows = tokens), $A$ ($h\times 4h$) and $B$ ($4h\times h$) the MLP weight matrices, $t$ tensor-parallel size, $A_i$ the $i$-th column block of $A$, $B_i$ the matching row block of $B$, $L$ the loss, $\odot$ elementwise product, $b$ micro-batch size, $s$ sequence length, $h$ hidden size, $a$ attention heads.

$$Y=\mathrm{GeLU}(XA),\qquad Z=YB$$

$$A=[A_1,\dots,A_t],\qquad B=\begin{bmatrix}B_1\\ \vdots\\ B_t\end{bmatrix},\qquad Z=\sum_{i=1}^{t}\mathrm{GeLU}(XA_i)\,B_i$$

$$\mathrm{GeLU}(X_1A_1+X_2A_2)\neq\mathrm{GeLU}(X_1A_1)+\mathrm{GeLU}(X_2A_2)$$

$$\frac{\partial L}{\partial X}=\sum_{i=1}^{t}\Big(\big(\tfrac{\partial L}{\partial Z}B_i^{\top}\big)\odot\mathrm{GeLU}'(XA_i)\Big)A_i^{\top}$$

$$V_{\mathrm{TP}}=8\,bsh\,\frac{t-1}{t}$$

$$M_{\mathrm{TP}}=sbh\Big(10+\frac{24}{t}+\frac{5as}{ht}\Big),\qquad M_{\mathrm{TP+SP}}=\frac{sbh}{t}\Big(34+\frac{5as}{h}\Big)$$

Readings: (1) the MLP is two matrix products with a GeLU between them. (2) Cut A into column blocks and B into matching row blocks; each device computes one term of the sum, and the only communication is adding the t terms (one all-reduce). (3) The other order fails because GeLU is not additive. (4) In the backward pass each device's contribution to the input gradient is again one term of a sum, so the input gradient needs one all-reduce (operator f). (5) Elements each device sends per layer per micro-batch (Narayanan's cost model; multiply by 2 for 16-bit bytes); it stays nearly constant as t grows, while each device's compute falls as 1/t. (6) Bytes of stored activations per layer per device with tensor parallelism alone and with sequence parallelism added (Korthikanti eqs. 2 and 4).

## Worked example (example.py, numpy only, < 1 s)

Synthetic: 16 tokens, hidden size 64, 8 heads, random Gaussian weights (seed 1909); "devices" are slices of arrays in one process; an all-reduce is a Python `sum` over the per-device partial results.

Printed numbers to quote:
- Part 1 (MLP): for t = 1, 2, 4, 8 the summed partial outputs match the unsplit output with max |error| 0.0e+00, 0.0e+00, 1.4e-15, 1.3e-15; the summed partial input gradients match the unsplit dX with max |error| 0.0e+00, 0.0e+00, 1.1e-15, 1.1e-15 (rounding from a different summation order, not an approximation). MLP weights per device 32768, 16384, 8192, 4096. The wrong order (row-split A, GeLU applied before the sum) gives max |error| 0.93.
- Part 2 (attention): heads split 4/2/1 per device for t = 2, 4, 8, output projection row-split, summed: max |error| 5.6e-16, 5.6e-16, 6.7e-16.
- Part 3 (cost model, Megatron 8.3B configuration h = 3072, a = 32, s = 1024, b = 8; assumptions: 39 TFLOP/s per GPU (Megatron's measured single-GPU rate), 300 GB/s inside a server, 12.5 GB/s per GPU between servers = 100 GB/s per server shared by 8 GPUs; no overlap, no latency, constant efficiency):
  - t=1: params/GPU 113.2 M, act TP 2198 MB, TP+SP 2198 MB, comm 0 MB, compute 150.7 ms.
  - t=2: 56.6 M, 1225, 1099, 201 MB, 75.3 ms, 0.67 ms in-server, 16.1 ms between servers.
  - t=4: 28.3 M, 738, 549, 302 MB, 37.7 ms, 1.01 ms, 24.2 ms.
  - t=8: 14.2 M, 495, 275, 352 MB, 18.8 ms, 1.17 ms, 28.2 ms.
  - t=16: 7.1 M, 373, 137, 377 MB, 9.4 ms, 1.26 ms, 30.2 ms.
  - t=32: 3.5 M, 312, 69, 390 MB, 4.7 ms, 1.30 ms, 31.2 ms.
  - Pipeline boundary for comparison: 50 MB per micro-batch per direction, once per stage.

Readings: the split is exact (to rounding) in both forward and backward, and the wrong split is visibly wrong. Weights per device fall as 1/t, communication per device rises towards 8bsh·2 bytes (≈ 403 MB) and never falls; at t = 8 the all-reduces would take about 6% of the compute time on 300 GB/s links but longer than the compute (28.2 vs 18.8 ms) on 12.5 GB/s links. Tensor parallelism alone leaves a floor of 10sbh replicated bytes (252 MB here, the TP column approaches it); adding sequence parallelism makes the activation memory fall as 1/t. The cost model ignores overlap, latency and the drop in GEMM efficiency at small sizes (Megatron's measured 2.98× on 8 GPUs shows the latter), so it is optimistic for large t.

## Exercises (with answers)

1. (Understanding) Why does Megatron split the first MLP matrix by columns and the second by rows, not the other way round? — Column-splitting A gives each device complete pre-activations for a subset of hidden units, so GeLU can be applied locally. Row-splitting B then needs exactly those subsets as inputs, so the only communication is summing the t partial outputs. Row-splitting A first would produce partial sums of pre-activations, and GeLU of a sum is not the sum of GeLUs (example: error 0.93), so a synchronisation would be needed before the GeLU.
2. (Hand calculation) b = 8, s = 1024, h = 3072, t = 4, 16-bit values. How many bytes does each device send per layer per micro-batch, and how long does it take at 300 GB/s and at 12.5 GB/s? — bsh = 8 × 1024 × 3072 = 25,165,824. V = 8 × bsh × 3/4 = 150,994,944 elements = 301,989,888 bytes ≈ 302 MB. Time ≈ 302 MB / 300 GB/s ≈ 1.01 ms; at 12.5 GB/s ≈ 24.2 ms. (Matches the t=4 row.)
3. (Hand calculation) Same model, t = 8: per-layer activation memory with tensor parallelism alone and with sequence parallelism. — 5as/(ht) = 5 × 32 × 1024 / (3072 × 8) = 6.667. TP: sbh(10 + 3 + 6.667) = 25,165,824 × 19.667 ≈ 495 MB. TP+SP: sbh(4.25 + 6.667) = 25,165,824 × 10.917 ≈ 275 MB.
4. (Boundary/counterexample) A model has 12 attention heads; someone sets t = 8, or t = 16 across two 8-GPU servers. What goes wrong? — Megatron's attention split assigns whole heads to devices, so the number of heads must divide by t; 12 heads cannot be split 8 ways head by head. With t = 16 across two servers, the four all-reduces per layer per micro-batch cross the slower inter-server links, and in the toy model a layer's communication (30.2 ms) would exceed its compute (9.4 ms); Narayanan et al. recommend t no larger than the GPUs per server.
5. (Transfer/method choice) 64 GPUs in 8 servers of 8 GPUs; a 160B-parameter model that does not fit in one server. How would you combine tensor and pipeline parallelism, and what would you add if activation memory is the bottleneck? — Tensor parallelism of 8 inside each server (fast NVLink/NVSwitch, all-reduces every micro-batch), pipeline parallelism across the 8 servers (only point-to-point boundary tensors), data parallelism if more GPUs are available. Narayanan et al. found this (t = 8) configuration fastest on 64 A100s for a ~161B model. For activation memory, add sequence parallelism (removes the replicated 10sbh term at no extra communication volume) and selective or full activation recomputation.

## Chinese terminology

| English | 中文 |
|---|---|
| tensor parallelism (catalogue title) | 张量并行 |
| tensor model parallelism / intra-layer model parallelism | 张量模型并行 / 层内模型并行 |
| pipeline parallelism | 流水线并行 |
| data parallelism | 数据并行 |
| model parallelism | 模型并行 |
| sequence parallelism | 序列并行 |
| column-parallel / row-parallel linear layer | 列并行 / 行并行线性层 |
| all-reduce / all-gather / reduce-scatter | 全归约（all-reduce）/ 全收集（all-gather）/ 归约散射（reduce-scatter） |
| point-to-point communication | 点对点通信 |
| conjugate operators f and g | 共轭算子 f 与 g |
| attention head | 注意力头 |
| GEMM (general matrix multiply) | 矩阵乘法（GEMM） |
| activation memory | 激活内存 |
| activation recomputation (selective / full) | 激活重计算（选择性 / 完整） |
| micro-batch | 微批次 |
| weak scaling / strong scaling | 弱扩展 / 强扩展 |
| scaling efficiency | 扩展效率 |
| intra-node / inter-node link | 节点内 / 节点间链路 |
| tensor-parallel group | 张量并行组 |
| replicated | 复制（在每个设备上各算一份） |
| rank | 进程编号（rank） |

## Pitfalls for the writer

- Two all-reduces per transformer layer in the forward pass and two in the backward pass: four per layer per training step for each micro-batch, not two in total.
- The split is exact algebra; the 1e-15 differences are floating-point summation order. Do not call them approximation error, and do not claim bit-identical results in general.
- Megatron's abstract says 76% scaling efficiency, Fig. 5 and §5.1.1 say 74% on 512 GPUs; quote them with their contexts (abstract 15.1 PFLOP/s, 76%; Fig. 5, 74%).
- Narayanan et al. give "161-billion-parameter" in the text and "162.2 billion" in the Fig. 13 caption; say "about 160 billion".
- The 300 GB/s and 100 GB/s figures are Megatron's DGX-2H (V100) hardware; 12.5 GB/s per GPU is our own division (100 GB/s across 8 adapters shared by 8 GPUs), an assumption. Do not present them as A100 numbers.
- The cost model in Part 3 is a toy: no overlap of communication and compute, no latency, constant GEMM efficiency. Real small-GEMM efficiency drops (Megatron Table 8).
- Sequence parallelism does not reduce communication volume; it reduces activation memory (and some layer-norm/dropout compute). Korthikanti et al. measured that reduce-scatter plus all-gather ran slower than one all-reduce.
- Korthikanti's activation formulas are approximations that ignore small buffers; they are in bytes assuming 16-bit storage.
- Tensor parallelism splits parameters and optimizer state of the attention and MLP blocks; layer-norm parameters are replicated.
- Keep ZeRO/FSDP as inline code (unpublished) and do not compare numbers with them beyond what Narayanan et al. state.
