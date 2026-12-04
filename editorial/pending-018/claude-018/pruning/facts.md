# pruning — fact sheet (batch 018)

## Scope

**This article answers:** what neural-network pruning is (setting weights or whole structures to zero, described by a binary mask); magnitude pruning and Han et al.'s 2015 train–prune–retrain pipeline (iterative pruning, layer sensitivity, retraining is essential); unstructured versus structured pruning (neurons, filters, channels, heads) and semi-structured N:M sparsity; why unstructured sparsity rarely speeds up dense matrix hardware while structured pruning and NVIDIA's 2:4 pattern do (Mishra et al. 2021); the lottery ticket hypothesis as the key scientific finding about pruned subnetworks (short; links to the published `lottery-ticket` article); and Blalock et al.'s 2020 meta-analysis on how hard pruning papers are to compare, with their reporting recommendations.

**Neighbouring topics (catalogue IDs):**
- `lottery-ticket` (published): full treatment of the hypothesis; here one section plus a toy.
- `quantization`, `post-training-quantization`, `quantization-aware-training` (018, unpublished): other compression routes; Mishra et al. combine 2:4 sparsity with INT8.
- `knowledge-distillation` (later, unpublished): one sentence.
- `efficient-architectures`, `mobilenet` (published): designing small models instead of pruning big ones (Blalock's comparison).
- `cart` and `alpha-beta` (published) use "pruning" for decision trees and game search — different meanings.
- Also published: `dropout`, `regularization`, `matrix-multiplication`, `gpu-computing`, `memory-bandwidth`, `multilayer-perceptron`.

## Kind and level

`engineering`, level `intermediate`.

## Sources actually read (2026-12-04)

All arXiv PDFs, read as `pdftotext` output (layout mode for tables).

| ID | What was read |
|---|---|
| `han-pruning-2015-scoped-018` (new) | arXiv:1506.02626v3 (30 Oct 2015, NIPS 2015), whole paper: abstract, §1–§3 (three-step pipeline, regularization, dropout ratio adjustment Eq. 1–2, local pruning and co-adaptation, iterative pruning, pruning neurons), §4 experiments (Tables 1–5 text, LeNet, AlexNet, VGG-16), §5 discussion (Fig. 5–7 captions, Table 6), §6 conclusion. Per-layer percentages in Tables 2–5 extract poorly; only totals and text used. |
| `mishra-2to4-2021-scoped-018` (new) | arXiv:2104.08378v1 (16 Apr 2021), whole body: abstract, §1, §2 related work, §3 (3.1 2:4 pattern and compressed format, 3.2 Sparse Tensor Cores, Table 1 in layout mode, Fig. 3 caption), §4 workflow (4.1 steps, permutations Fig. 6, 4.2 layers to prune, 4.3 multi-phase training, 4.4 quantization), §5 results (Tables 2–7 headers and selected rows in layout mode: ResNet-50), §6 conclusions. References not read. |
| `lottery-ticket-2019-v5` (existing row, reused unchanged) | arXiv:1803.03635v5 (4 Mar 2019, ICLR 2019): abstract, §1 (hypothesis, formal statement, identifying winning tickets steps 1–4, one-shot vs iterative), §2 (Lenet: iterative pruning, random reinitialization, one-shot), §3 (Conv-2/4/6, dropout), §4 (VGG-19, ResNet-18, global pruning, warmup), §5 discussion, §6 limitations, §7 related work. Appendices not read. |
| `blalock-pruning-state-2020-scoped-018` (new) | arXiv:2003.03033v1 (6 Mar 2020, MLSys 2020), whole body: abstract, §1, §2 overview (definitions, Algorithm 1, structure/scoring/scheduling/fine-tuning, evaluation), §3 lessons (corpus of 81 papers, effectiveness, pruning vs architecture Fig. 1), §4 missing controlled comparisons (Table 1, Figs. 2–5 captions, confounders), §5 further barriers (architecture and metrics ambiguity, FLOP counts), §6 recommendations, §7 ShrinkBench (baselines, Figs. 6–8), §8 conclusion. Appendices not read. |

## Key claims

1. Blalock et al. define pruning as taking a model f(x; W) and producing f(x; M ⊙ W′), where M ∈ {0,1}^|W| is a binary mask fixing some parameters to zero and W′ may differ from W; in practice pruned parameters are fixed to zero or removed. [blalock §2.1]
2. Nearly all pruning methods in their survey derive from Han et al.'s algorithm: train to convergence, score each parameter or structure, prune by score, fine-tune to recover accuracy, and often iterate. [blalock §2.2, Algorithm 1]
3. Methods differ in structure (unstructured individual weights vs structured neurons, filters or channels), scoring (magnitude, learned importance, activations, gradients; local per layer vs global), scheduling (one shot vs iterative) and fine-tuning (continue from trained weights, rewind to an earlier state, or reinitialize). [blalock §2.3]
4. Han et al. (2015) prune in three steps: train to learn which connections matter, remove connections with weights below a threshold, retrain the remaining sparse network; the threshold is a quality parameter times the standard deviation of the layer's weights. [han §3, §4]
5. Han et al. call retraining critical: without it accuracy suffers; in their trade-off curve accuracy starts dropping at 1/3 of connections without retraining, but at 1/10 with retraining; 2× pruning was free even without retraining. [han §3, §5]
6. Iterative pruning (prune, retrain, repeat) raised AlexNet's lossless pruning rate from 5× to 9× compared with single-step pruning. [han §3.4, §5]
7. Results: AlexNet 61M → 6.7M parameters (9×), VGG-16 138M → 10.3M (13×), LeNet-300-100 and LeNet-5 12×, without accuracy loss; AlexNet computation was reduced 3×. [han abstract, Table 1, §4]
8. Retraining the pruned AlexNet took 173 hours versus 75 hours for the original training (Titan X); Han et al. argue retraining time matters less because pruning is applied once before deployment. [han §4]
9. Han et al. keep surviving weights rather than reinitializing them, because re-initialized pruned layers retrain worse; L2 regularization beat L1 after retraining; the first convolutional layer was the most sensitive. [han §3, §5]
10. Han et al.'s motivation is energy: off-chip DRAM access costs about 640 pJ per 32-bit value versus 5 pJ for on-chip SRAM (45 nm), so a model small enough for on-chip storage saves energy; sparse storage overhead was 15.6%; they target fixed-function sparse hardware "given the limitation of general purpose hardware on sparse computation". [han §1, §5]
11. Blalock et al. note that Han et al. reintroduced the magnitude-based pruning of Janowsky (1989), and that pruning dates to the late 1980s. [blalock §1, §4.1]
12. Unstructured pruning yields a sparse network that may not be arranged in a way modern libraries and hardware can speed up; structured pruning removes neurons, filters or channels to keep computation dense. [blalock §2.3; mishra §2]
13. Mishra et al.: fine-grained (unstructured) sparsity keeps accuracy but uses memory poorly and does not beat dense models on GPUs; coarse-grained sparsity uses hardware well but loses accuracy beyond moderate sparsity; e.g. channel pruning gave ResNet-50 a 2× speedup but lost close to 1.5% accuracy; unstructured benefits can be negligible or negative even at 95% sparsity. [mishra §1, §2]
14. The 2:4 pattern requires at least two zeros in every group of four consecutive values (50% sparsity); only the two nonzeros are stored, with 2-bit indices as metadata. [mishra §1, §3.1]
15. Storage: for 16-bit values 2:4 needs 2·16 + 2·2 = 36 bits per group instead of 64 (about 44% saving); for 8-bit values about 38%; metadata overhead 12.5% (16-bit) and 25% (8-bit); CSR metadata for unstructured sparsity can reach 200% overhead. [mishra §3.1]
16. NVIDIA Ampere Sparse Tensor Cores multiply a 2:4 compressed first matrix by a dense second matrix, skipping half the multiply-adds, for up to 2× throughput; A100 dense/sparse TOPS: FP16 312/624, INT8 624/1248; TF32 uses a 1:2 pattern. [mishra §3.2, Table 1]
17. Speedup depends on GEMM size: larger GEMMs approach 2× (INT8 cuSPARSELt vs cuBLAS on A100). [mishra §3.2 Fig. 3]
18. Mishra et al.'s workflow: train dense; prune the two smallest-magnitude weights in each group of four; retrain with the same optimizer, schedule and epochs and a fixed mask, resetting optimizer state. It doubles training time but needs no hyperparameter search. [mishra §4.1, §6]
19. With this workflow, accuracy matched dense models across many tasks; e.g. ResNet-50 ImageNet top-1 dense FP16 76.1, 2:4 sparse FP16 76.2, sparse INT8 76.2. Small parameter-efficient networks (MobileNet v2, EfficientNet) needed channel permutations before pruning. [mishra §5.1 Table 2–3]
20. Mishra et al. recommend applying quantization calibration after pruning and retraining for sparsity. [mishra §4.4]
21. Lottery ticket hypothesis: a randomly initialized dense network contains a subnetwork that, trained in isolation from its original initialization, matches the original test accuracy in at most the same number of iterations. [frankle §1]
22. Frankle and Carbin find winning tickets by training, pruning the smallest-magnitude weights and resetting survivors to their initial values; iterative pruning finds smaller tickets than one-shot; tickets were 10–20% (or less) of the original size on MNIST and CIFAR-10 networks. [frankle abstract, §1]
23. Randomly reinitialized tickets learn more slowly and lose accuracy; e.g. on Lenet at 21% of weights the ticket reached minimum validation loss 2.51× faster than when reinitialized; on VGG-19 and ResNet-18 tickets were found only with lower learning rates or warmup. [frankle §2, §4]
24. Liu et al. found pruned VGG-19 networks trainable when reinitialized at up to 80% pruning; Frankle and Carbin confirm this at that level and find initialization matters only beyond it. [frankle §5]
25. Limitations: iterative pruning means training 15 or more times; the sparse tickets are not optimized for modern libraries or hardware. [frankle §6]
26. Blalock et al.: magnitude pruning compresses networks substantially without reducing accuracy, and many methods beat random pruning (at least for large amounts of pruning); for small amounts, pruning can raise accuracy. [blalock §1, §3.2]
27. Pruning generally helped less than switching to a better architecture, and helped more for architectures that were less efficient to begin with (Fig. 1, ImageNet). [blalock §3.3]
28. Of 81 papers, a quarter compared to no other pruning method and half to at most one; 49 datasets, 132 architectures and 195 combinations appeared; the most common pair (VGG-16 on ImageNet) was used by only 22 papers. [blalock §1, §4.2, Table 1]
29. Parameter and FLOP counts are a loose proxy for latency, memory and power; reported FLOPs for AlexNet varied up to 4× between papers (371, 724, 1500 MFLOPs); "compression ratio" and "pruned%" are used inconsistently. [blalock §2.4, §5.2]
30. Recommendations: report both compression ratio (original size / new size) and theoretical speedup (original multiply-adds / new multiply-adds); use at least three dataset–architecture pairs including modern large ones; at least five operating points such as {2, 4, 8, 16, 32}; means and standard deviations; identical code for compared methods. [blalock §6]
31. In ShrinkBench, global magnitude pruning beat layer-wise at a fixed model size but the reverse held at fixed theoretical speedup (ResNet-18, ImageNet); different initial models of the same architecture changed which method looked better, even when reporting accuracy change. [blalock §7.3, Figs. 6, 8]

## Equations

$$f\!\left(x;\,m\odot W\right),\qquad m\in\{0,1\}^{|W|}$$
Mask m (1 keep, 0 prune), ⊙ elementwise product. Blalock §2.1; Frankle §1.

$$m_i=\begin{cases}1 & |w_i|\ge\tau\\ 0 & |w_i|<\tau\end{cases}$$
Magnitude pruning with threshold τ (Han: quality parameter × layer std; example: a percentile).

$$\mathrm{CR}=\frac{N_{\text{orig}}}{N_{\text{pruned}}},\qquad \mathrm{TS}=\frac{\mathrm{MAC}_{\text{orig}}}{\mathrm{MAC}_{\text{pruned}}}$$
Compression ratio and theoretical speedup as Blalock §6 defines them.

$$\frac{2\cdot 16+2\cdot 2}{4\cdot 16}=\frac{36}{64}\approx 0.56$$
2:4 storage per group of four 16-bit values (Mishra §3.1).

## Worked example (example.py, numpy only, about 4 s with one BLAS thread)

Synthetic: a random teacher (16 → 8 tanh → 3) labels Gaussian points; student MLP 16 → 128 ReLU → 3 (2432 weights), full-batch Adam lr 0.01, 400 steps, 1000 training points. Pruning is layer-wise magnitude; the small output layer is pruned at half the rate of the first layer (as Frankle and Carbin do for output connections). Fine-tuning: 150 Adam steps at lr 0.003 with the mask fixed.

Prints (exact):
- Dense test accuracy 0.846; majority class 0.447.
- Sweep (first-layer sparsity; kept weights and share; no fine-tune; fine-tuned): 0.50 → 1312 (0.539) 0.821 / 0.843; 0.80 → 641 (0.264) 0.787 / 0.832; 0.90 → 417 (0.171) 0.722 / 0.835; 0.95 → 305 (0.125) 0.623 / 0.790; 0.98 → 237 (0.097) 0.572 / 0.704.
- Same 50% budget (both layers 50%): nonzero MACs 1216 for all three; MACs a dense kernel runs: unstructured 2432, structured (64 of 128 hidden units removed) 1216, 2:4 2432 (1216 on sparse matrix hardware). Accuracy no fine-tune / fine-tuned: unstructured 0.800 / 0.841; structured 0.801 / 0.840; 2:4 0.796 / 0.833. Storage per group of four 16-bit values: 64 vs 36 bits. Every group of 4 keeps exactly 2: True.
- Toy lottery ticket, 3 seeds, first-layer sparsity 0.98 (9.7% of weights kept), sparse nets retrained 400 steps from the start: dense mean 0.844; winning ticket (mask + original init) mean 0.809 (0.786–0.827); same mask, random re-init 0.768 (0.746–0.783); random mask, original init 0.774 (0.730–0.836). Cost: 800 training steps per ticket.

Limits: toy, 3 seeds; at moderate sparsity (tested during development at 0.9) the three variants were within about 0.01 of each other, and with 600 instead of 1000 training points the ticket advantage at 0.98 disappeared — the toy effect is fragile. No sparse kernel is run; MAC counts are arithmetic, not timings.

## Exercises (with answers)

1. **Understanding.** Why does 90% unstructured sparsity often not make a model faster on a GPU? — The zeros are scattered; dense kernels still multiply them, and sparse formats need indices and irregular memory access (Mishra §2–3.1; Blalock §2.3). Example: unstructured 50% leaves 1216 useful MACs but a dense kernel still runs 2432.
2. **Hand calculation.** Apply 2:4 pruning to the group [0.3, −1.2, 0.05, 0.8] and give the stored values, the metadata and the storage for 8-bit values. — Keep −1.2 and 0.8 (positions 1 and 3); stored values [−1.2, 0.8], metadata [1, 3] (2 bits each). Storage 2·8 + 2·2 = 20 bits instead of 32: 37.5% saving (Mishra: about 38%).
3. **Metrics.** A paper says "90% pruned". What compression ratio is that, and why must you check? — If 90% of parameters are removed, CR = 1/0.1 = 10. But "pruned%" sometimes means the fraction remaining, and some authors define compression ratio as 1 − compressed/original (Blalock §5.2). And parameter count is not speed: report theoretical speedup too.
4. **Boundary / counterexample.** Structured pruning of 50% of hidden units halves the MACs. Is the model then twice as fast? — Not necessarily: Blalock et al. call FLOP counts a loose proxy for latency; Mishra et al. show even 2:4 reaches about 2× only for large GEMMs. Small layers are often limited by memory traffic and overheads.
5. **Evidence judgment.** Method A reports +0.3 points over method B at 10× compression on one network, with one run each and different starting checkpoints. Convincing? — No: Blalock et al. show different initial models of the same architecture can reverse rankings, accuracy changes are often under 1%, and recommend ≥3 dataset–architecture pairs, ≥5 operating points and means with standard deviations.
6. **Transfer / method choice.** You must cut inference cost of a ResNet-style CNN on an A100 by up to 2× and can afford a second full training run. Which pruning? — 2:4 semi-structured with Mishra's workflow (train dense, prune 2 of every 4, retrain with the same schedule) keeps accuracy in their tests and runs on Sparse Tensor Cores; then quantize. Unstructured sparsity would not speed up dense kernels; channel pruning gives dense speedups but may cost accuracy (e.g. ~1.5% at 2× for ResNet-50).

## Chinese terminology

| English | 中文 |
|---|---|
| pruning | 剪枝 |
| magnitude pruning | 幅值剪枝 |
| mask | 掩码 |
| sparsity | 稀疏度 |
| unstructured / structured pruning | 非结构化剪枝 / 结构化剪枝 |
| semi-structured (N:M) sparsity | 半结构化（N:M）稀疏 |
| 2:4 sparsity | 2:4 稀疏 |
| channel / filter / neuron / attention head | 通道 / 卷积核 / 神经元 / 注意力头 |
| fine-tuning / retraining | 微调 / 重新训练 |
| iterative / one-shot pruning | 迭代剪枝 / 一次性剪枝 |
| layer-wise / global pruning | 逐层剪枝 / 全局剪枝 |
| multiply-accumulate (MAC) | 乘加运算 |
| compression ratio | 压缩比 |
| theoretical speedup | 理论加速比 |
| metadata | 元数据 |
| Sparse Tensor Core | 稀疏 Tensor Core |
| lottery ticket hypothesis / winning ticket | 彩票假说 / 中奖彩票 |
| rewind / reset to initialization | 回退到初始值 |
| random reinitialization | 随机重新初始化 |

## Pitfalls for the writer

- Han's 9×/13× are parameter reductions, not speedups; AlexNet computation fell 3×, and they target special sparse hardware.
- 2× for 2:4 is peak math throughput; real GEMM speedups approach it only for large matrices.
- Lottery tickets were found on small vision datasets; VGG-19/ResNet-18 needed lower learning rates or warmup; tickets are unstructured and do not speed up dense hardware.
- Blalock's conclusion is about comparability, not that pruning does not work (they confirm it works).
- Toy lottery result is fragile (see limits); present as a toy.
- Rewinding to an earlier training state (Frankle et al. 2019) is mentioned by Blalock §2.3 only by name; do not describe its results.
