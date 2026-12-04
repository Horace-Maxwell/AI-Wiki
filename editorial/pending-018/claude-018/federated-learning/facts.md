# federated-learning — fact sheet (batch 018)

## Scope

**This article answers:** how to train one model across many phones or many organizations when the raw training data stay where they were produced. It covers the setting (clients, a coordinating server, rounds), Federated Averaging (FedAvg) and its baseline FedSGD, the two main settings (cross-device and cross-silo), non-IID client data and client drift, partial participation and unreliable clients, why communication rounds are the cost that matters, and what federated learning does and does not protect: model updates are smaller than raw data but can still reveal training examples.

**Neighbouring topics (catalogue IDs):**
- Published, link: `data-parallelism` (datacenter version: shuffled, balanced shards, gradient averaging every step), `all-reduce` (how datacenter workers average gradients; FL instead uses a hub-and-spoke server), `distributed-training` (overview), `edge-ai` and `mobile-inference` (running models on devices; FL trains on them), `sgd`, `logistic-regression` (the toy model), `domain-adaptation` (dataset shift), `multi-task-learning` (personalization is mentioned only).
- Batch-018 sibling, inline code only: `secure-aggregation` (the server learns only the sum; this article names it and links forward), `privacy-engineering` (system-level privacy practice; being written in parallel).
- Unpublished, inline code only: `differential-privacy`, `membership-inference`, `model-inversion`, `meta-learning`.

## Kind and level

`engineering`, level `intermediate` (same vocabulary as `edge-ai`, `mobile-inference`, `data-parallelism`).

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `mcmahan-fedavg-2017-scoped-018` (new) | H. B. McMahan, E. Moore, D. Ramage, S. Hampson, B. Agüera y Arcas, "Communication-Efficient Learning of Deep Networks from Decentralized Data", arXiv:1602.05629v4 (26 Jan 2023; AISTATS 2017, PMLR 54 per the first-page footnote). 11-page PDF, pdftotext, read in full: abstract, §1 (incl. Federated Learning, Privacy, Federated Optimization, Related Work), §2 (FedSGD, FedAvg, Fig. 1, Algorithm 1 with erratum footnote 4), §3 (setup, Table 1, Table 2, Fig. 2–5, Table 3, CIFAR and large LSTM), §4, appendix Table 4 and figure captions 6–10. References skimmed only. |
| `kairouz-fl-open-problems-2021-scoped-018` (new) | P. Kairouz, H. B. McMahan et al., "Advances and Open Problems in Federated Learning", arXiv:1912.04977v3 (9 Mar 2021), 121-page PDF, pdftotext. Read: abstract (p. 1); §1 to §1.3 (pp. 4–10, incl. the definition, Table 1, §1.1.1 lifecycle, §1.1.2 training process, Table 2); §2.1 opening (p. 11); §2.2 cross-silo (pp. 14–16); §3.1 and §3.1.1 non-IID data (pp. 18–20); §3.2 opening with Algorithm 1 and Table 4, §3.2.1 opening (pp. 20–21); §3.2.2 with Table 6 (pp. 25–27); §4 opening, §4.1 with Table 7, §4.2 opening, §4.2.1 (secure computation, HE, TEEs, secure aggregation, shuffling, PIR), §4.2.2 (DP definition, local, distributed, hybrid) (pp. 36–46); §4.4.1–§4.4.2 and parts of §4.4.3 (pp. 53–58). NOT read: §3.2.1 body, §3.3–3.6, §4.3, §4.4.4, §4.5, §5–§7, appendices. |
| `zhu-deep-leakage-2019-scoped-018` (new) | L. Zhu, Z. Liu, S. Han, "Deep Leakage from Gradients", arXiv:1906.08935v2 (19 Dec 2019; NeurIPS 2019 per the first-page footer). 11-page PDF, pdftotext, read in full: abstract, §1, §2, §3 (Eq. 1–5, Algorithm 1, Table 1), §4 (setup, image and masked-LM experiments, Table 2), §5 (noise, half precision, Int-8, pruning, Table 3, large batch and cryptography), §6. Figures read through captions only. |
| `karimireddy-scaffold-2020-scoped-018` (new) | S. P. Karimireddy, S. Kale, M. Mohri, S. J. Reddi, S. U. Stich, A. T. Suresh, "SCAFFOLD: Stochastic Controlled Averaging for Federated Learning", arXiv:1910.06378v4 (9 Apr 2021; ICML 2020, PMLR 119 per the first-page footnote). Read: abstract, §1 (incl. contributions and related work), §3.2 (lower bound and the client-drift mechanism, Theorem II statement, Fig. 1 caption), §4 opening (method, Eq. 3). NOT read: §2 assumptions in detail, §3.1, §4 analysis, §5–§7, appendices and proofs. |

Not read: the CCS 2017 secure aggregation paper (cited in the sibling article from its 2016 arXiv version), Bonawitz et al. 2019 "Towards federated learning at scale", FedProx, any production documentation.

## Key claims

1. McMahan et al. coined "federated learning": a loose federation of devices (clients), coordinated by a server, learns a shared model; each client's local training data are never uploaded, only an update to the current model. [mcmahan §1, p. 1]
2. They present FL as an application of focused collection or data minimization; updates are ephemeral, need not be stored after use, and by the data processing inequality contain no more information than the raw data, generally much less. Some trust in the server is still required. [mcmahan §1, pp. 1–2]
3. Their footnote warns that privacy depends on update content: for a sparse bag-of-words model, nonzero gradient entries reveal exactly which words a user typed; sums over many users are harder to attack, "though attacks are still possible". [mcmahan §1 fn. 1, p. 2]
4. Federated optimization differs from datacenter distributed optimization in four ways: non-IID client data, unbalanced amounts, massively many clients (more clients than examples per client) and limited, unreliable communication. [mcmahan §1 "Federated Optimization", p. 2]
5. In FL, communication dominates: they assume upload bandwidth of 1 MB/s or less, clients that join only when charging, plugged in and on unmetered Wi-Fi, a few rounds per client per day; local computation is nearly free by comparison, so the goal is to spend more computation to need fewer rounds. [mcmahan §1, p. 2]
6. Rounds: each round a random fraction C of the K clients receives the current model, computes locally and returns an update; the server applies the updates. FedSGD: each selected client computes one gradient on all its data and the server takes a weighted average; equivalently each client takes one gradient step and the server averages models. [mcmahan §1 p. 2; §2 p. 3]
7. FedAvg adds local work: each client runs E passes of minibatch SGD with batch size B on its data before averaging, weighting clients by data size; u = E·n_k/B local updates per round; B = ∞, E = 1 recovers FedSGD. The erratum notes the average runs over the selected clients only. [mcmahan §2 p. 3, Algorithm 1 and fn. 4, p. 4]
8. Averaging models trained from different random initializations can be worse than either; from a shared initialization, averaging two MNIST models gave lower loss than either parent (Fig. 1). FedAvg always starts every round from the shared global model. [mcmahan §2, Fig. 1, p. 3]
9. Experiments: MNIST split across 100 clients either IID or pathologically non-IID (sort by label, 200 shards of 300, two shards per client, so most clients see two digits); Shakespeare with 1146 clients, one per speaking role (unbalanced, non-IID). [mcmahan §3, pp. 4–5]
10. With C = 0.1 and more local computation, rounds to target fell sharply: MNIST CNN to 99% accuracy took 626 rounds with FedSGD on IID data and 18 with E = 20, B = 10 (34.8×); on the pathological non-IID split 483 vs 173 rounds (2.8×). Shakespeare LSTM to 54%: FedSGD 2488 (IID) and 3906 (non-IID) rounds; FedAvg E = 5, B = 10: 192 (13.0×) and 41 (95.3×). [mcmahan Table 2, p. 5]
11. Client fraction: with B = 10, using C ≥ 0.1 helped noticeably, especially non-IID; beyond that, returns were small, and they fixed C = 0.1. [mcmahan Table 1 and text, p. 5]
12. Very many local epochs can make FedAvg plateau or diverge (Shakespeare LSTM, Fig. 3); the authors suggest decaying local computation late in training. [mcmahan §3, p. 6]
13. On CIFAR-10, FedAvg reached 85% test accuracy in 2,000 rounds, while baseline SGD reached 86% after 197,500 minibatch updates (each a round in the federated setting). On a word LSTM over 500,000+ clients, FedAvg reached 10.5% accuracy in 35 rounds vs 820 for FedSGD (23× fewer). [mcmahan §3, pp. 6–7]
14. The paper's conclusion names differential privacy and secure multi-party computation as ways to give stronger guarantees; a footnote added later points to Bonawitz et al.'s secure aggregation protocol. [mcmahan §4 and fn. 8, p. 7]
15. Kairouz et al. give a broader definition: multiple clients collaborate on a learning problem under a central server; raw data stay local; "focused updates intended for immediate aggregation" are used instead. This distinguishes FL from fully peer-to-peer learning. [kairouz §1, pp. 4–5]
16. Kairouz Table 1 contrasts settings: cross-silo has typically 2–100 clients that are organizations or data centers, almost always available, addressable and stateful, possibly feature-partitioned; cross-device has up to 10^10 mobile or IoT clients, only a fraction available at any time, stateless (a client usually joins a task once), highly unreliable (5% or more of a round's clients expected to drop out), with communication often the bottleneck. [kairouz Table 1, p. 6]
17. Typical cross-device scale (order of magnitude): population 10^6–10^10 devices, 50–5000 devices per round, 10^5–10^7 devices touching one model, 500–10000 rounds, 1–10 days of wall-clock training. [kairouz Table 2, p. 8]
18. A typical round: client selection (eligible devices, e.g. charging, unmetered Wi-Fi, idle), broadcast, client computation, aggregation (stragglers may be dropped; this is where secure aggregation, compression, clipping and noise plug in), model update. [kairouz §1.1.2, p. 8]
19. Kairouz's non-IID taxonomy: feature distribution skew, label distribution skew, same label with different features, same features with different labels, and quantity skew; plus violations of independence such as diurnal availability, which also creates geographic bias. Most synthetic non-IID experiments use label skew. [kairouz §3.1, pp. 18–19]
20. Non-IID data can motivate per-client models (personalization); a pathological client holding one label is trivial locally but hard for a single global model. [kairouz §3.1.1, pp. 19–20]
21. Cross-device settings need client sampling and stateless algorithms, which rules out stateful methods such as ADMM; FedAvg is local SGD on a sampled subset with a specific weighting. [kairouz §3.2, pp. 20–21]
22. Theory: under non-IID data, local SGD's error bound worsens; FedProx adds a proximal term; Li et al.'s analysis of FedAvg suggests local steps K > 1 could slow convergence, and when K > 1 helps or hurts is an open problem. Heterogeneous numbers of local steps make FedAvg converge to a mismatched objective ("objective inconsistency"). [kairouz §3.2.2, pp. 25–27]
23. Karimireddy et al. prove that with heterogeneous data FedAvg suffers "client drift": each client's local steps move toward its own optimum, so the averaged update heads toward the mean of client optima rather than the true optimum; the drift persists with full-batch gradients and full participation, and forces smaller step sizes. SCAFFOLD corrects it with control variates (client and server state). [scaffold abstract, §1, §3.2 with Fig. 1, §4]
24. Kairouz: FL offers data minimization (raw data stay on device, updates are focused and held ephemerally) but "no formal guarantee of privacy" in the baseline; knowing the previous model and a user's update can allow inferring a training example. [kairouz §4 opening, p. 37]
25. Kairouz Table 7: an honest-but-curious server can inspect all messages it receives but not tamper; a malicious server can inspect and tamper; analysts see outputs; the deployed model faces the rest of the world. [kairouz §4.1, Table 7, p. 39]
26. Zhu et al. (DLG) recover training inputs and labels from shared gradients by optimizing dummy inputs and labels so their gradients match the real ones; images come back almost pixel-exact, text mostly token-exact; the attack needs a twice-differentiable model (they swap ReLU for sigmoid) and worked for batches up to 8 and images up to 64×64. [zhu abstract, §3.1, §3.2 Table 1, §4.1, §5.3]
27. DLG defenses: Gaussian or Laplacian noise of variance about 10^-2 or more stopped the attack but cut CIFAR-100 accuracy from 76.3% to about 45–46%; fp16/bfloat16 did not protect; Int-8 protected but dropped accuracy to 53.7%; pruning more than about 20% of small gradient entries prevented recognizable recovery. [zhu §5.1–5.2, Table 3]
28. Zhu et al. list secure aggregation and homomorphic encryption as cryptographic defences, noting the limits they saw: secure aggregation needs integer inputs, HE as discussed protects only against the parameter server. [zhu §5.3]

## Equations

Global objective over clients (McMahan §1; Kairouz §3.2.2):

$$f(w)=\sum_{k=1}^{K}\frac{n_k}{n}F_k(w),\qquad F_k(w)=\frac{1}{n_k}\sum_{i\in\mathcal P_k}\ell(x_i,y_i;w)$$

$K$ clients, client $k$ holds the examples indexed by $\mathcal P_k$, $n_k=\lvert\mathcal P_k\rvert$, $n=\sum_k n_k$.

FedAvg round (McMahan Algorithm 1 with erratum; full-batch local steps as in our toy):

$$w^{k}\leftarrow w_t,\quad w^{k}\leftarrow w^{k}-\eta\nabla F_k(w^{k})\ \ (\text{repeat }K_{\text{loc}}\text{ times}),\qquad w_{t+1}=\sum_{k\in S_t}\frac{n_k}{m_t}w^{k}$$

$S_t$: clients selected in round $t$; $m_t=\sum_{k\in S_t}n_k$; $\eta$: learning rate. With one local step this equals one gradient step on the selected clients' pooled data (FedSGD).

Single-example leakage for a logistic model with a bias (our derivation, standard calculus):

$$\nabla_{w}\ell=(\sigma(w^\top x+b)-y)\,x,\qquad \frac{\partial\ell}{\partial b}=\sigma(w^\top x+b)-y\ \Rightarrow\ x=\frac{\nabla_w\ell}{\partial\ell/\partial b}$$

Communication per round (our arithmetic): uploads per round = clients per round; total uploads to target = rounds × clients per round.

## Worked example (example.py; synthetic, our construction)

Logistic regression with 5 features plus bias, L2 penalty 0.01, learning rate 0.1. 50 clients with 40 examples each (2000 training examples; 4000 test examples). Labels drawn from a logistic model with true weights 2.5 × N(0,1). IID split: shuffle. Non-IID split: sort by label, 100 shards of 20, two shards per client (a scaled-down analogue of McMahan's pathological MNIST split). Local steps are full-batch gradient steps (B = ∞), K ∈ {1, 5, 20, 50}. Target: training loss within 0.002 of the centralized optimum (found by Newton's method).

Printed numbers to quote:
- Centralized optimum: training loss 0.4860, test accuracy 0.789.
- IID clients: share of positives 0.30–0.68, 0 one-class clients. Non-IID: 0.00–1.00, 21 of 50 clients hold one class only.
- Rounds to target, all 50 clients each round: IID 181 / 37 / 10 / 4 for K = 1/5/20/50; non-IID 181 / 39 / 12 / 6. (K = 1 is FedSGD; identical 181 because one full-batch step on all clients is the same as centralized gradient descent.)
- Client drift after 4000 local steps in total (fixed point): distance from w* — IID 0.0000, 0.0010, 0.0057, 0.0272; non-IID 0.0000, 0.0168, 0.0611, 0.1008. Loss gap: IID up to 0.00003; non-IID 0.00001, 0.00017, 0.00048 (K = 5/20/50). Test accuracy 0.789–0.790 throughout. Client spread (mean distance of each client's locally trained model from the global model after one more round): IID 0.015/0.071/0.245/0.477; non-IID 0.022/0.107/0.373/0.739.
- Partial participation, K = 5, 400 rounds: IID 5 clients: target first at round 45 (225 uploads), loss gap over last 100 rounds mean 0.00041, sd 0.00031; 10 clients: 40 (400), 0.00025, 0.00014; 50 clients: 37 (1850), 0.00000. Non-IID 5 clients: 44 (220), mean 0.00193, sd 0.00186; 10 clients: 38 (380), 0.00055, 0.00042; 50 clients: 39 (1950), 0.00001, 0.00000.
- Per-client sizes: raw data 240 numbers once vs a 6-number update per participation.
- Leakage: example 7, label 0, at w = 0 bias gradient +0.500 reveals label 0; features [-1.259 1.514 1.346 0.781 0.264] recovered exactly (largest error 0.0e+00). Same formula on gradients averaged over 2, 8, 32 examples: nearest true example 1.45, 2.31, 1.42 away.

Interpretation for the writer: local steps cut rounds 45× on IID (181 → 4) and 30× on non-IID (181 → 6). Non-IID makes FedAvg settle away from the optimum and grows with K (drift); here the cost in loss is tiny and accuracy is unchanged, because the toy is convex and mild — do not generalize the size. Fewer clients per round save uploads (225 vs 1850 to the first hit) but leave the model wobbling, much more on non-IID data (gap sd 0.00186 vs 0.00031 with 5 clients): the "first hit" for 5 non-IID clients is luck, since the mean gap afterwards stays near the target. FL's communication argument assumes data large relative to the model; in this tiny toy the 6-number model times many rounds exceeds 240 numbers of raw data (a client joining 40 rounds uploads exactly 240). The leakage demo is our analytic one-layer shortcut, not DLG's optimization attack; averaging over a batch breaks this particular shortcut, but DLG still recovered batches of up to 8 in deep networks.

## Exercises (with answers)

1. (Understanding) Why does FedAvg need fewer rounds than FedSGD, and what is the price? Answer: each round does more local optimization, so progress per communication is larger (McMahan Table 2: 626 → 18 rounds on IID MNIST CNN). The price is that local steps optimize the client's own objective; with non-IID data they drift toward client optima, so the average can settle away from the global optimum and, with very many local steps, plateau or diverge (McMahan Fig. 3; SCAFFOLD §3.2).
2. (Hand calculation) 1000 clients per round, a model of 10 million 32-bit parameters, 2000 rounds, upload only. Total upload, and per participating client? Answer: one update = 10^7 × 4 bytes = 40 MB. Per round 1000 × 40 MB = 40 GB; over 2000 rounds 80 TB. At 1 MB/s upload a single update takes 40 s. If each device joins once (stateless cross-device), 2 million devices each upload 40 MB once.
3. (Hand calculation, leakage) A client sends the gradient of a logistic model on one example: weight gradient (0.30, −0.60, 0.15), bias gradient −0.30. Recover x and y. Answer: x = (0.30, −0.60, 0.15)/(−0.30) = (−1.0, 2.0, −0.5). Bias gradient σ − y = −0.30 < 0, so y = 1 (σ = 0.70).
4. (Boundary/counterexample) "Raw data never leave the device, so FL is private." Give two counterexamples. Answer: (a) a single-example or sparse update reveals the example (McMahan fn. 1; our toy; DLG for deep nets); (b) an honest-but-curious server sees each client's update; even a sum of updates or the final model can leak (Kairouz §4 says no formal guarantee). Protections such as `secure-aggregation` (hide individual updates) and `differential-privacy` (bound what the result reveals) target different parts.
5. (Transfer/method choice) Five hospitals each hold patient records with the same schema and want a shared diagnostic model; a phone keyboard maker wants next-word prediction from millions of phones. Which setting is each, and what changes? Answer: hospitals = cross-silo (2–100 reliable, addressable, stateful clients; can use all clients every round; legal agreements; threat from other participants matters; stateful methods like SCAFFOLD are usable). Keyboard = cross-device (huge population, few per round, stateless, unreliable with ≥5% dropouts, communication-bound, eligibility only when charging/idle/Wi-Fi; diurnal availability bias). [Kairouz Table 1, §2.2]

## Chinese terminology

| English | Chinese |
|---|---|
| federated learning | 联邦学习 |
| client / server | 客户端 / 服务器 |
| round (of communication) | 通信轮次、轮 |
| Federated Averaging (FedAvg) | 联邦平均（FedAvg） |
| FedSGD | FedSGD（联邦随机梯度下降） |
| local step / local epoch | 本地步 / 本地轮次（遍） |
| cross-device / cross-silo | 跨设备 / 跨机构 |
| IID / non-IID | 独立同分布 / 非独立同分布 |
| label distribution skew | 标签分布偏斜 |
| feature distribution skew | 特征分布偏斜 |
| quantity skew, unbalanced | 数量偏斜、不均衡 |
| client drift | 客户端漂移 |
| partial participation | 部分参与 |
| client sampling | 客户端抽样 |
| stateless / stateful | 无状态 / 有状态 |
| straggler, dropout | 掉队者、掉线 |
| data minimization | 数据最小化 |
| focused collection | 聚焦收集 |
| honest-but-curious | 诚实但好奇 |
| gradient leakage | 梯度泄露 |
| personalization | 个性化 |
| control variate | 控制变量 |
| secure aggregation | 安全聚合 |
| differential privacy | 差分隐私 |

## Pitfalls for the writer

- "Federated learning" as a term dates from McMahan et al. (2016 preprint, AISTATS 2017); Kairouz notes that related work on learning from distributed private data predates it. Do not say FL invented privacy-preserving distributed learning.
- McMahan's speedups are specific to their models, datasets and tuned learning rates; the non-IID Shakespeare 95× is partly attributed (by them, as a conjecture) to some roles having large datasets.
- "No formal privacy guarantee" is Kairouz's statement about baseline FL; do not say FL gives none at all in practice, nor that it is private.
- DLG works on small batches (≤ 8) and small images (≤ 64×64) with sigmoid networks at random initialization, as reported in 2019; do not claim it breaks any production system. Our toy leakage is an analytic one-layer case, not DLG.
- Client drift: the term and the proof are Karimireddy et al.'s; McMahan's paper reports that FedAvg is robust to their non-IID splits. Both are true for their experiments.
- The toy is convex and tiny; its drift costs almost nothing in accuracy. Its numbers show directions, not sizes.
- Cross-silo numbers (2–100) and cross-device (up to 10^10) are "typical" in Kairouz Table 1, not limits.
