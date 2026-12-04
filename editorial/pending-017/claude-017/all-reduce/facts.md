# all-reduce — fact sheet (batch 017)

## Scope

**This article answers:** what the all-reduce collective computes (every worker contributes an equal-length array, the arrays are combined element by element, usually summed, and every worker receives the identical result); how it is built from simpler collectives (reduce + broadcast; reduce-scatter + all-gather); the alpha–beta cost model used to compare algorithms; the main algorithms — naive (gather to one root and send back), binomial tree, recursive doubling, recursive halving and doubling (Rabenseifner), ring — with their latency and bandwidth terms; the bandwidth lower bound 2(N−1)/N · S and why ring and halving/doubling meet it; why no single algorithm wins (short vs long messages, power-of-two vs not, network contention); two-level (hierarchical) variants; and how deep-learning systems (Goyal et al. 2017, Horovod, NCCL) use it, including tensor fusion and NCCL's bus-bandwidth convention.

**Neighbouring topics (catalogue IDs):**
- Published and linkable: `data-parallelism` (why gradients are all-reduced; DDP bucketing), `distributed-training` (overview, parameter servers), `tensor-parallelism`, `pipeline-parallelism`, `parallel-computing`, `gpu-computing`, `floating-point` (non-associativity of float addition), `gradient-accumulation`, `mixed-precision`.
- Unpublished (inline code): `zero-optimization`, `fsdp` (they use reduce-scatter and all-gather on their own), `checkpoint-recovery`.
- Not covered here: gradient compression/quantized communication, asynchronous SGD, all-to-all (only mentioned), the internals of NCCL's tree/NVLS/PAT algorithms (only named).

## Kind and level

`engineering`, level `intermediate`.

## Sources actually read (2026-12-03)

| ID | What was read |
|---|---|
| `thakur-mpich-collectives-2005-scoped-017` | R. Thakur, R. Rabenseifner, W. Gropp, "Optimization of Collective Communication Operations in MPICH", Int. J. High Performance Computing Applications 19(1), 2005. Open author copy (17 pp.) on W. Gropp's site, read in full as extracted PDF text: abstract, §1, §2, §3 cost model, §4.1–4.5 (allgather, broadcast, all-to-all, reduce-scatter, reduce and allreduce), §5 (5.1 vector halving and distance doubling, 5.2 binary blocks, 5.3 ring, 5.4 choosing the fastest, 5.5 comparison with vendor MPI), §6. Figures only via captions/text. References skimmed. The copy carries no journal pagination; the journal details are from the standard citation, not from the copy. |
| `patarasuk-yuan-bandwidth-optimal-2009-scoped-017` | P. Patarasuk, X. Yuan, "Bandwidth Optimal All-reduce Algorithms for Clusters of Workstations", J. Parallel Distrib. Comput. 69 (2009) 117–124 (journal details as cited in Horovod's reference list). Open preprint (24 pp.) on X. Yuan's FSU page, read in full: abstract, §1, §2 (operation, linear model T(m) = βm), §3 lower bound (Lemmas 1–5), §4 (4.1 ring algorithm, Theorem 1; 4.2 SMP clusters, Lemma 6), §5 experiments (NCSA, Draco, Ethernet), §6 related work, §7 conclusions. Plots only via text. |
| `sergeev-horovod-2018-scoped-017` | A. Sergeev, M. Del Balso, "Horovod: fast and easy distributed deep learning in TensorFlow", arXiv:1802.05799v3 (21 Feb 2018), 10 pp., read in full: abstract, Introduction, Going distributed, Leveraging a different type of algorithm, Introducing Horovod, Distributing your training job, Horovod Timeline, Tensor Fusion, Horovod Benchmarks, Next steps. Figures via captions. |
| `nccl-2-27-7-docs-scoped-017` | NVIDIA NCCL User Guide, archived release 2.27.7 (release notes "Last updated August 5, 2025"): "Overview of NCCL" page (whole), "Collective Operations" page (whole: AllReduce, Broadcast, Reduce, AllGather, ReduceScatter), "Environment Variables" page, NCCL_ALGO entry only. |
| `nccl-tests-performance-md-scoped-017` | NVIDIA nccl-tests, doc/PERFORMANCE.md at commit c6eb15875f508076f3f26de4f7da3899701bc4db (2024-07-25), read in full (time, algorithm bandwidth, bus bandwidth for AllReduce/ReduceScatter/AllGather/Broadcast/Reduce, summary). |
| `goyal-large-minibatch-v1` (existing row, reused unchanged) | arXiv:1706.02677v1. For this topic re-read §4 (4.1 gradient aggregation, 4.2 software, 4.3 hardware). |

Not read: Rabenseifner 2004 original, Chan et al. 2007 collective survey, the Baidu blog post, NCCL source code, Gemini or other later collective papers, MPI standard text. Do not cite them.

## Key claims

1. All-reduce combines values from all processes and distributes the result to all processes; in MPI it is MPI_Allreduce. [patarasuk §1]
2. In a sum all-reduce over k ranks, each rank provides an array of N values and receives identical results out[i] = in_0[i] + … + in_(k−1)[i]; operations such as min and max are also possible. [nccl Collective Operations, AllReduce]
3. Reduce followed by broadcast is equivalent to all-reduce, and so is reduce-scatter followed by all-gather. [nccl Collective Operations, notes under Reduce and AllGather; patarasuk §2.1]
4. Every rank must call the collective with the same count and datatype; otherwise behaviour is undefined, including hangs, crashes or data corruption. [nccl Collective Operations, intro]
5. MPI requires that all processes receive the same result; using the same reduction order and bracketing for all elements is not strictly required but should be strived for. [patarasuk §2.1]
6. Cost model: sending a message of n bytes between two nodes costs α + nβ (α latency per message, β transfer time per byte); time is assumed independent of which pairs communicate and of distance; links are bidirectional; each node sends one and receives one message at a time; γ is the per-byte cost of the local reduction. [thakur §3]
7. MPICH uses several algorithms per collective, chosen by message size and process count: short-message algorithms minimize latency, long-message algorithms minimize bandwidth use, with experimentally determined cutoffs. [thakur abstract, §1, §6]
8. A five-year profiling study on a Cray T3E at Stuttgart found more than 40% of MPI time in MPI_Allreduce and MPI_Reduce, and 25% of execution time in runs with a non-power-of-two process count. [thakur §1]
9. The old MPICH all-reduce was a binomial-tree reduce to rank 0 followed by a broadcast; the binomial-tree reduce costs ⌈lg p⌉(α + nβ + nγ) and the binomial-tree broadcast ⌈lg p⌉(α + nβ). [thakur §4.2, §4.5]
10. Recursive doubling all-reduce (pairs at distance 1, 2, 4, … exchange and reduce full vectors) costs lg p·α + n lg p·β + n lg p·γ; MPICH uses it for short messages. [thakur §4.5]
11. Rabenseifner's algorithm does a reduce-scatter by recursive halving, then an all-gather by recursive doubling; for power-of-two p it costs 2 lg p·α + 2(p−1)/p·nβ + (p−1)/p·nγ. [thakur §4.5, §5.1]
12. For non-power-of-two p, the halving/doubling algorithm first removes r = p − p′ processes (p′ the largest power of two below p); this roughly doubles the data transfer, to about (3 + 2⌊lg p⌋)α + 4nβ + (3/2)nγ; the binary blocks algorithm reduces this overhead in many cases. [thakur §5.1, §5.2]
13. The ring all-reduce (pairwise-exchange reduce-scatter, then ring all-gather) costs 2(p−1)α + 2nβ + nγ − (1/p)(2nβ + nγ); it is bandwidth-efficient for non-power-of-two p but its latency grows with p, so it suits small/medium p or large vectors. [thakur §5.3]
14. On the Cray T3E the fastest all-reduce depended on both buffer size and process count: recursive doubling for buffers up to 32 bytes; other algorithms for larger buffers. [thakur §5.4, Fig. 14]
15. The new algorithms improved all-reduce by up to 20% and reduce by up to 54% over the vendor implementation in the profiled usage scenarios on the T3E. [thakur §5.5]
16. Thakur et al. assume a flat network in which any pair communicates at the same cost; optimizing for hierarchical networks (clusters of SMPs) was left as future work. [thakur §6]
17. Lower bound: a one-item all-reduce on N processes needs at least 2(N−1) partial results to be communicated; for X items some process must communicate at least ⌈2(N−1)/N · X⌉ items, so the time is at least about twice the time to send the whole message. [patarasuk §3, Lemmas 3–5]
18. The ring algorithm splits the data into N segments; reduce-scatter runs N−1 iterations around a logical ring, each node sending one segment of msize/N per iteration and adding what it receives; then a ring all-gather runs N−1 more iterations. When X is divisible by N it meets the lower bound (bandwidth optimal) on tree topologies with a contention-free ring. [patarasuk §4.1, Theorem 1]
19. The ring is not latency-optimal (rounds proportional to N), and it computes different elements with different bracketing; it needs msize/N extra working memory, less than the butterfly's msize/2. [patarasuk §1, §4.1, §7]
20. The butterfly-like algorithm (recursive halving reduce-scatter, recursive doubling all-gather) is optimal in both terms when the network supports its pattern without contention, but causes contention on SMP/multi-core clusters. [patarasuk §1]
21. On 128 processors (NCSA Myrinet cluster) the ring beat the native butterfly above 256 KB; on a 32-node Gigabit Ethernet cluster above 256 KB too, a per-node threshold of 8 KB vs 2 KB, reflecting larger start-up cost; the break-even size grows with N. [patarasuk §5]
22. SMP-specific (hierarchical) all-reduce variants do an intra-node reduce, an inter-node step, and an intra-node broadcast; with binomial trees one process communicates O(log N · msize) data. [patarasuk §5]
23. Goyal et al.'s all-reduce has three phases: sum the 8 GPUs' buffers within each server, all-reduce across servers, broadcast back onto each GPU; NCCL handled the intra-server phases for buffers of 256 KB or more. [goyal §4.1]
24. For inter-server all-reduce, both halving/doubling and ring send and receive 2(p−1)/p · b bytes per server; halving/doubling takes 2 log2 p steps and ring 2(p−1), so halving/doubling is faster when latency matters; it was much faster up to about a million elements, and 3× faster than ring on 32 servers (256 GPUs). Non-power-of-two counts used binary blocks. [goyal §4.1]
25. All-reduce needs about 2× the bytes of the value on the network: for ResNet-50 (about 100 MB of parameters, 120 ms backprop per P100) this gave a peak need of about 12.8 Gbit/s, about 15 Gbit/s with overhead, so 50 Gbit Ethernet sufficed. [goyal §4.3]
26. Horovod's authors found standard parameter-server TensorFlow lost about half of the resources to communication on 128 GPUs; picking the worker/server ratio was hard and many servers make communication all-to-all. [horovod, Going distributed; Leveraging a different type of algorithm]
27. In ring-allreduce each of N nodes communicates with two peers 2(N−1) times; in the first N−1 iterations received values are added, in the second N−1 they replace local values. Baidu promoted it in 2017, based on Patarasuk and Yuan. [horovod, Leveraging a different type of algorithm]
28. Horovod replaced Baidu's ring implementation with NCCL (NCCL 2 can run rings across machines) and added a broadcast from rank 0 for consistent initialization. [horovod, Introducing Horovod]
29. Tensor Fusion: many tiny all-reduces are inefficient, so Horovod packs ready tensors of the same type into a fusion buffer (default 64 MB) and all-reduces it; up to 65% improvement on models with many layers on unoptimized TCP. [horovod, Tensor Fusion]
30. Horovod reached 88% scaling efficiency for Inception V3 and ResNet-101 over 25GbE TCP, about twice as fast as standard distributed TensorFlow; RDMA added 3–4% for those and 30% for VGG-16 with its many parameters. [horovod, Horovod Benchmarks]
31. NCCL implements each collective in a single kernel handling communication and computation, is topology-aware, and supports PCIe, NVLink, InfiniBand Verbs and IP sockets. [nccl Overview]
32. NCCL 2.27.7 accepts NCCL_ALGO values Ring and Tree (since 2.5), CollnetChain and CollnetDirect (2.14), NVLS (2.17), NVLSTree (2.18) and PAT (2.23); by default NCCL chooses automatically from topology and architecture. [nccl Environment Variables, NCCL_ALGO]
33. nccl-tests report algorithm bandwidth S/t and bus bandwidth; for all-reduce the best time with per-rank bandwidth B is t = (S/B)·2(n−1)/n, so busbw = algbw · 2(n−1)/n, comparable to hardware peak regardless of rank count. The factor is (n−1)/n for reduce-scatter and all-gather, 1 for broadcast and reduce. [nccl-tests PERFORMANCE.md]

## Equations

Symbols: N workers; S message size in bytes (each worker's array); α per-message latency; B link bandwidth (β = 1/B per byte); reduction compute ignored (γ = 0) unless noted.

$$T_{\text{ring}}=2(N-1)\,\alpha+2\,\frac{N-1}{N}\,\frac{S}{B}$$

$$T_{\text{tree}}=2\lceil\log_2 N\rceil\left(\alpha+\frac{S}{B}\right),\qquad T_{\text{h/d}}=2\log_2 N\,\alpha+2\,\frac{N-1}{N}\,\frac{S}{B}$$

$$\text{busbw}=\frac{S}{t}\cdot\frac{2(N-1)}{N}$$

First = Thakur §5.3 with γ = 0 (also Patarasuk Theorem 1 bandwidth term). Second = binomial reduce + binomial broadcast (Thakur §4.2, §4.5, γ = 0) and Rabenseifner halving/doubling, power-of-two N (Thakur §5.1). Third = nccl-tests.

Naive (gather to root, root sends back, single port): 2(N−1)(α + S/B) — our own count under Thakur's model, printed by the code; not from a source formula.

## Worked example (example.py, numpy only, ~0.3 s)

Rounds of messages simulated in one process; a round costs its slowest message under α = 10 µs, B = 12.5 GB/s (invented); reduction time ignored.

1. Exactness with integer-valued data: naive, tree, halving-doubling, ring all give max |error| 0 for N = 4, 16, 64, 256.
2. Real-valued data, N = 16: ring vs numpy sum max |diff| 2.2e-15; all 16 workers hold bit-identical results: True (each segment's final sum is computed once and copied).
3. N = 64, data sent per worker as multiple of S: naive rounds 126, max 63.000, min 1.000; tree rounds 12, max 6.000, min 1.000; halving-doubling rounds 12, max 1.969, min 1.969; ring rounds 126, 1.969 both; formula 2(N−1)/N = 1.969.
4. Time table (ms), naive / tree / halving-doubling / ring:
   - N=8: 4 KB 0.144 / 0.062 / 0.061 / 0.141; 1 MB 1.260 / 0.540 / 0.200 / 0.280; 256 MB 286.860 / 122.940 / 35.900 / 35.980.
   - N=64: 4 KB 1.300 / 0.124 / 0.121 / 1.261; 1 MB 11.340 / 1.080 / 0.278 / 1.417; 256 MB 2581.740 / 245.880 / 40.440 / 41.580.
   - N=256: 4 KB 5.263 / 0.165 / 0.161 / 5.101; 1 MB 45.900 / 1.440 / 0.319 / 5.259; 256 MB 10449.900 / 327.840 / 40.960 / 45.900.
   - Formula check N=64, 256 MB: ring 41.580 ms, tree 245.880 ms (match simulation). Ring beats tree at N = 64 once S > 1421 KB. Ring N=64, 256 MB: algbw 6.16 GB/s, busbw 12.12 GB/s (link 12.5).
5. Two-level, 4 nodes × 8 GPUs, 256 MB; intra-node 2 µs, 150 GB/s; inter-node 10 µs, 12.5 GB/s; toy assumption: every GPU has its own inter-node link and any round with a cross-node message is limited by it. Flat ring: 62 rounds, error 0, 40.30 ms, 62 rounds on slow links. Two-level (intra reduce-scatter, 8 parallel inter-node rings on 1/8 each, intra all-gather): 20 rounds, error 0, 6.91 ms, 6 rounds on slow links; closed-form 6.91 ms.

Readings: latency dominates small messages (tree/halving-doubling win, ring ≈ naive at 4 KB); bandwidth dominates large ones (ring and halving-doubling near 2S/B; tree pays log2 N full copies; naive pays N−1 at the root). In this contention-free model halving-doubling is never worse than ring; real networks differ (Patarasuk: contention; Goyal: halving/doubling 3× faster than ring on 32 servers). The hierarchical gain is a consequence of the toy assumption about links.

## Exercises (with answers)

1. **Understanding.** Why is reduce-scatter + all-gather an all-reduce, and why does it help? — After reduce-scatter each worker owns the full sum of one 1/N segment; all-gather copies every segment to everyone. Each worker sends only (N−1)/N·S in each phase, 2(N−1)/N·S total, versus a full S per step in a tree.
2. **Hand calculation.** N = 4, S = 100 MB, α = 10 µs, B = 12.5 GB/s. Ring: 6 × 10 µs + 2·(3/4)·100 MB / 12.5 GB/s = 0.06 + 12 = 12.06 ms. Binomial tree reduce + broadcast: 4 × (10 µs + 8 ms) = 32.04 ms. Lower bound on bandwidth term: 2·(3/4)·8 ms = 12 ms.
3. **Boundary.** N = 1024, S = 4 KB. Ring latency term alone 2·1023·10 µs ≈ 20.5 ms; tree 20·(10 µs + 0.33 µs) ≈ 0.21 ms. Bandwidth optimality does not help small messages.
4. **Transfer.** Cluster of 16 servers × 8 GPUs with fast intra-server links: choose a two-level scheme (intra-node reduce-scatter/reduce, inter-node all-reduce, intra-node all-gather/broadcast), as Goyal did; inter-node use halving/doubling for small/medium buffers, ring for very large or non-power-of-two; in practice let NCCL choose (NCCL_ALGO default) and measure busbw.
5. **Evidence judgment.** A benchmark shows busbw falling from 12 to 6 GB/s as N grows 8→256 at 4 KB. Hardware problem? — Not necessarily: at 4 KB the latency term dominates; busbw approaches link bandwidth only for large S. Re-measure at large S.

## Chinese terminology

| English | 中文 |
|---|---|
| all-reduce | 全归约（all-reduce） |
| collective communication / collective operation | 集合通信 / 集合操作 |
| reduce / broadcast | 归约 / 广播 |
| reduce-scatter / all-gather | 归约散射（reduce-scatter）/ 全收集（all-gather） |
| rank / worker / process | 秩（rank）/ 工作节点 / 进程 |
| root | 根进程 |
| ring all-reduce | 环形全归约 |
| binomial tree | 二项树 |
| recursive doubling / recursive halving and doubling | 递归倍增 / 递归减半与倍增 |
| butterfly | 蝶形 |
| latency term / bandwidth term | 延迟项 / 带宽项 |
| alpha–beta cost model | α–β 代价模型 |
| bandwidth optimal | 带宽最优 |
| lower bound | 下界 |
| network contention | 网络争用 |
| hierarchical (two-level) all-reduce | 分层（两级）全归约 |
| tensor fusion | 张量融合 |
| algorithm bandwidth / bus bandwidth | 算法带宽 / 总线带宽 |
| bracketing (order of additions) | 加法的结合次序 |
| message size | 消息大小 |

## Pitfalls for the writer

- "Bandwidth optimal" means meeting the 2(N−1)/N·S per-worker bound under the linear model and no contention; it says nothing about latency.
- Ring is not always the fastest. Goyal found halving/doubling 3× faster on 32 servers; Thakur's T3E map shows algorithm choice depends on size and count.
- The ring's results are identical on all workers but not bit-identical to a sequential sum; floating-point addition is not associative.
- Timing constants in the example are invented; the hierarchical speedup depends on the toy link assumption.
- NCCL algorithm names (Tree, CollNet, NVLS, PAT) are only named in the docs read; do not describe how they work.
- Thakur's open copy is an author manuscript; cite by section.
- Horovod's 88% and 65% are their benchmarks on their hardware.
