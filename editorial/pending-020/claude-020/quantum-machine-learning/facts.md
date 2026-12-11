# quantum-machine-learning — fact sheet (batch 020)

Research by a Claude subagent on 2026-12-06. Prose is to be written by Gemini (Neon) from this file only; an independent Claude agent checks it afterwards. Every fact carries a locator into a source actually fetched and read. Nothing here is dated after 2026-09-04. Claimed speedups are reported only with the assumptions their sources state; the field's claims are contested, and no statement here describes current quantum hardware — hardware remarks are dated quotations from 2014–2019 papers.

## Scope

**This article answers:** what "quantum machine learning" (QML) means in the read sources (classical or quantum data; quantum algorithms used inside learning methods; classical ML applied to quantum systems); how a speedup is defined and measured (query and gate complexity vs. benchmarking); the linear-algebra family (HHL-based least squares, quantum PCA, quantum SVM) and its stated caveats — data loading / qRAM, sparsity or low rank, conditioning, reading out the answer, cost estimates; near-term "quantum feature space" classifiers (Havlíček et al. 2019: a variational classifier and a quantum kernel estimator, run on two superconducting qubits); and two read critiques — Tang's quantum-inspired classical algorithm that removed one claimed exponential speedup, and McClean et al.'s barren plateaus in random parameterised circuits.

**Neighbouring topics (catalogue IDs):**
- Published, link these (do not re-explain): `kernel-trick` (kernels as inner products in a feature space), `svm` (dual problem, support vectors), `logistic-regression` (the classical baseline in the toy), `linear-systems` (what HHL solves), `pca` (what quantum PCA targets), `eigenvalues`, `recommendation-systems` and `matrix-factorization-recsys` (the setting of Tang's result), `vanishing-gradients` (the classical cousin McClean et al. contrast with), `tensor-products` (how qubit state spaces combine), `inner-products`.
- Optional link: `boltzmann-machines` is a batch-020 sibling (unpublished): write as inline code only, one sentence about quantum Boltzmann machines in research.
- No other sibling owns quantum computing; do not explain quantum mechanics beyond what the example needs (qubit, amplitudes, measurement, gates as unitary matrices, entanglement named only).

## Kind and level

- kind: `concept`
- level: `advanced`

## Proposed titles and descriptions

- en title: "Quantum machine learning: claimed speedups and the assumptions behind them"
- zh title: "量子机器学习：宣称的加速及其背后的前提"
- en description: "What quantum machine learning proposes, which speedups the literature claims and under which assumptions (data loading, qRAM, sparsity, readout), what Havlíček et al.'s quantum-kernel classifiers did on two qubits, how dequantization and barren plateaus challenge the field, and a runnable classical simulation of a two-qubit classifier beside logistic regression."
- zh description: "量子机器学习提出了什么，文献宣称了哪些加速、依赖哪些前提（数据载入、qRAM、稀疏性、读出），Havlíček 等人的量子核分类器在两个量子比特上做了什么，“去量子化”与贫瘠高原如何挑战这一领域；附一个两量子比特分类器的经典模拟，与逻辑斯谛回归并列比较。"

## Sources (all fetched and read 2026-12-06)

| ID | What | URL (use for reference links) |
|---|---|---|
| `biamonte-quantum-machine-learning-2017-scoped-020` | Jacob Biamonte, Peter Wittek, Nicola Pancotti, Patrick Rebentrost, Nathan Wiebe, Seth Lloyd, "Quantum Machine Learning", *Nature* 549, 195–202 (2017); read arXiv:1611.09347v2 (10 May 2018), 24 pages, main text in full (pp. 1–15) incl. Boxes 1–3. Locators are arXiv PDF pages. Published layout not compared. | https://arxiv.org/abs/1611.09347 |
| `schuld-intro-quantum-machine-learning-2015-scoped-020` | Maria Schuld, Ilya Sinayskiy, Francesco Petruccione, "An introduction to quantum machine learning", *Contemporary Physics* 56(2), 172–185 (2015); read arXiv:1409.3097v1 (10 Sep 2014), 19 pages: abstract, §1–2 (pp. 1–6), §3.1–3.2 kNN and SVM (pp. 6–10), §3.4 neural networks (pp. 11–12), §4 conclusion (pp. 15–16). | https://arxiv.org/abs/1409.3097 |
| `havlicek-quantum-feature-spaces-2019-scoped-020` | Vojtěch Havlíček, Antonio D. Córcoles, Kristan Temme, Aram W. Harrow, Abhinav Kandala, Jerry M. Chow, Jay M. Gambetta, "Supervised learning with quantum-enhanced feature spaces", *Nature* 567, 209–212 (2019); read arXiv:1804.11326v2 (5 Jun 2018) main text pp. 1–6 in full; supplementary material NOT read. | https://arxiv.org/abs/1804.11326 |
| `tang-quantum-inspired-recommendation-2019-scoped-020` | Ewin Tang, "A quantum-inspired classical algorithm for recommendation systems", arXiv:1807.04271v3 (9 May 2019); DOI 10.1145/3313276.3316310 (STOC 2019 proceedings, not compared). Read abstract and §1 (pp. 1–8): motivation, state-preparation vs ℓ2-norm sampling, model assumptions, informal Theorems 1–2. Proofs (§§2–5, appendices) not read. | https://arxiv.org/abs/1807.04271 |
| `mcclean-barren-plateaus-2018-scoped-020` | Jarrod R. McClean, Sergio Boixo, Vadim N. Smelyanskiy, Ryan Babbush, Hartmut Neven, "Barren plateaus in quantum neural network training landscapes", *Nature Communications* 9, 4812 (2018); read arXiv:1803.11173v1 (29 Mar 2018), main text pp. 1–4 in full; appendix derivations skimmed only. | https://arxiv.org/abs/1803.11173 |

**Not read (do not cite as read):** HHL (Harrow, Hassidim & Lloyd 2009), Rebentrost–Mohseni–Lloyd quantum SVM (2014), Lloyd–Mohseni–Rebentrost (2013/2014), Kerenidis & Prakash (2017), Aaronson's "Read the fine print" (2015), Preskill's NISQ paper (2018), any later dequantization papers, any later hardware or "quantum advantage" papers. They can appear only as "X, as cited by Y". No statement about the state of quantum hardware after the dated sources may be made.

## Key claims

### What QML is and how speedups are judged (Biamonte et al. 2017; Schuld et al. 2015)
1. Biamonte et al. describe QML as devising and implementing quantum software that could outperform classical computers on machine-learning tasks; their motivating "hope" is that if small quantum processors can produce statistical patterns hard to produce classically, they might also recognise patterns hard to recognise classically. [biamonte abstract, pp. 1–2]
2. They distinguish a formal notion of quantum speedup (mathematical proof) from a practical one (statistical evidence of a scaling advantage over a finite range of sizes); for QML the best classical algorithm is not always known, so speedups are "currently characterized" by idealised query and gate complexity, and how these map to real resources is unclear. [biamonte pp. 2–3]
3. The review's Box 1 table lists claimed speedups for subroutines — e.g. least-squares fitting, quantum PCA and quantum SVM as $O(\log N)$ (exponential relative to the classical counterpart) and Bayesian inference, online perceptron and others as $O(\sqrt N)$ (quadratic) — and marks the exponential entries with an asterisk for "important caveats that can limit applicability". [biamonte Box 1, pp. 3–4]
4. The standard example in Box 1: Grover-type search over $N$ unsorted entries takes time proportional to $\sqrt N$ instead of $N$ with black-box access. [biamonte Box 1 p. 3]
5. Biamonte et al. organise the field by whether the learner and the data are classical or quantum: classical data encoded as quantum states, quantum data from sensors or experiments, and classical ML applied to quantum systems. [biamonte pp. 3–4]
6. Schuld et al. (2014 preprint, published 2015) present QML as a fragmented field: for kNN, SVM and k-means, authors mainly seek faster distance or inner-product evaluation on a hypothetical quantum computer; probabilistic models find analogues in open-quantum-systems formalism; neural networks and decision trees still lacked a convincing quantum version. [schuld §1 p. 2, §4 p. 15]
7. Schuld et al. describe the "amplitude" style encoding proposed by Lloyd and co-workers (cited), where a vector is stored, normalised, in the amplitudes of a quantum state, and note that genuinely quantum ways of representing information may be needed. [schuld §2.2 p. 6]
8. Schuld et al. reported (2014) that they knew of no quantum neural network proposal delivering a fully functioning, efficient quantum pattern-classification method, and that a theory of quantum learning — how the learning process itself could be done quantumly — was still outstanding. [schuld §3.4 p. 12; §4 pp. 15–16]

### The linear-algebra family and its caveats (Biamonte et al.)
9. An $n$-qubit state is a vector in a $2^n$-dimensional complex space and gates multiply it by $2^n\times2^n$ matrices; on this basis quantum computers have been shown to do Fourier transforms, eigen-decomposition and linear-system solving in time polynomial in $n$, exponentially faster than the best known classical counterparts — "HHL". [biamonte p. 5]
10. The original HHL variant assumed a sparse, well-conditioned matrix; the authors note sparsity "is unlikely in data science", with later work relaxing it to low-rank matrices. [biamonte p. 5]
11. Box 2 lists HHL's caveats: reading out the full solution vector needs $O(N)$ repetitions, so HHL usually yields only features such as expectation values; the input state must be prepared, by a quantum routine or qRAM, "which may be expensive"; the matrix must be well conditioned and $e^{-iA}$ efficiently simulable; and current cost estimates for practical problems are "prohibitive". [biamonte Box 2 p. 7]
12. Quantum PCA of classical data uses a qRAM to map data vectors to states; the qRAM needs $O(d)$ operations (in $O(\log d)$ parallel steps), and the algorithm is stated to scale as $O((\log d)^2)$ versus $O(d^2)$ classically. [biamonte pp. 5–6]
13. The least-squares quantum SVM uses qRAM or a state-preparing subroutine, phase estimation and HHL; "in principle" all steps take poly(log N) time. [biamonte pp. 6–7]
14. "The input problem" and "the output problem": loading classical data can require exponential time unless qRAM is available, and qRAM's cost "may be prohibitive for big data problems"; many linear-algebra algorithms also face exponentially hard readout of the quantities sought; one proposed HHL realisation had circuit size and depth overhead of about $10^{25}$ without optimisation. [biamonte p. 9]
15. The authors distil four problems: input, output, costing (little is known about actual gate counts or the crossover point) and benchmarking (it is hard to show a quantum algorithm beats all classical heuristics in practice). [biamonte pp. 14–15]
16. They describe qRAM as a branching array of $2N$ quantum switches that must work coherently; in principle a call takes $O(\log_2 N)$ time; proof-of-principle demonstrations existed, but building large arrays is "a difficult technological problem". [biamonte p. 14]
17. Quantum data (states produced by quantum systems) is presented as perhaps the most immediate application, since it avoids qRAM; e.g. quantum PCA on multiple copies of a density matrix in $O((\log N)^2)$ versus $O(N^2)$ measurements for tomography. [biamonte pp. 11–12]
18. Biamonte et al. call the Boltzmann machine the simplest deep network to quantise and say quantum methods could make it thermalise quadratically faster and reduce sample counts quadratically; quantum annealers were "commercially available" and the D-Wave device had run such protocols on more than a thousand spins (as of 2017). [biamonte pp. 9–10] (Use at most one sentence; dated.)

### Near-term quantum feature spaces (Havlíček et al., IBM, 2018/2019)
19. Havlíček et al. map each classical data point to a quantum state $|\Phi(x)\rangle\langle\Phi(x)|$ with a short-depth circuit and propose two classifiers: a variational quantum classifier (a trained circuit plus measurement acting as a separating hyperplane) and a quantum kernel estimator (the quantum computer estimates kernel entries; a classical SVM does the rest). [havlicek pp. 1, 3, 5]
20. They state a necessary condition for quantum advantage in either approach: the kernel must not be estimable classically; feature maps producing only product states can be implemented classically. [havlicek pp. 1–2]
21. Their feature map is $\mathcal U_{\Phi}(x)=U_{\Phi(x)}H^{\otimes n}U_{\Phi(x)}H^{\otimes n}$ with $U_{\Phi(x)}=\exp(i\sum_S\phi_S(x)\prod_{i\in S}Z_i)$; for two qubits $\phi_{\{i\}}=x_i$ and $\phi_{\{1,2\}}=(\pi-x_1)(\pi-x_2)$. Exact inner products for a related one-layer circuit are #P-hard, but additive-error estimation for one layer is classically efficient; the authors *conjecture* that their two-layer version is hard to estimate classically to additive error. [havlicek p. 2]
22. The data were artificial and chosen to be perfectly separable by this feature map: labels from the sign of $\langle\Phi(x)|V^\dagger Z_1Z_2V|\Phi(x)\rangle$ for a random unitary $V$, with a gap of 0.3, 20 training and 20 test points per label; the stated purpose was to separate "can it run on hardware" from "which feature map suits real data". [havlicek pp. 1–2]
23. The experiment used 2 of the 5 qubits of a superconducting transmon processor, zero-noise-extrapolation error mitigation, and SPSA optimisation; variational classification success rose with depth and was close to 100% for depths above 1; kernel estimation (50,000 shots per entry) gave 100% on two data sets and 94.75% on the third. [havlicek pp. 1, 3–5]
24. They show the variational decision rule can be rewritten as $\operatorname{sign}(2^{-n}\sum_\alpha w_\alpha(\theta)\Phi_\alpha(x)+b)$, a linear classifier on the Pauli-expectation coordinates $\Phi_\alpha(x)=\langle\Phi(x)|P_\alpha|\Phi(x)\rangle$ — i.e. an SVM-type hyperplane in quantum state space; the kernel is $K(x,z)=|\langle\Phi(x)|\Phi(z)\rangle|^2$. [havlicek p. 4]
25. Kernel entries are estimated from measurement counts: additive error $\tilde\epsilon$ needs $O(\tilde\epsilon^{-2})$ shots, and an operator-norm error $\epsilon$ for the whole matrix needs $O(\epsilon^{-2}|T|^4)$ shots; sampling error can break positive semi-definiteness. [havlicek p. 5]
26. Their conclusion is forward-looking: it would be "intriguing" to find feature maps with *provable* advantage that also improve real data sets. [havlicek p. 6]

### Critiques that were read
27. Tang (arXiv v3, 2019) gives a classical algorithm that, given an $m\times n$ matrix in a data structure supporting ℓ2-norm sampling, outputs a sample from a rank-$k$ approximation in time $O(\mathrm{poly}(k)\log(mn))$, only polynomially slower than Kerenidis and Prakash's quantum recommendation algorithm (cited), which Tang says had been "one of the strongest candidates" for a provably exponential QML speedup; consequently that quantum algorithm does not give an exponential speedup. [tang abstract, §1.1 pp. 1–3]
28. Tang's key observation: the data structure that satisfies the quantum algorithm's state-preparation assumption also supports ℓ2-norm sampling, so a fair comparison should match quantum state-preparation assumptions with classical sampling assumptions. [tang §1.1 pp. 3–4]
29. Tang notes the strong model assumptions shared with the quantum algorithm (the subsample in a special data structure; a constant fraction of the preference matrix known) and that the classical bound has large polynomial exponents. [tang §1.2–1.3 pp. 5–6]
30. McClean et al. (2018) show that for a wide class of random parameterised circuits the probability that a gradient component is non-zero to fixed precision is exponentially small in the number of qubits — "barren plateaus" — linked to random circuits approximating unitary 2-designs; their numerics show gradient variance decaying exponentially with qubit count (Fig. 3) and saturating with depth (Fig. 4). [mcclean abstract, pp. 1–4]
31. They contrast this with classical vanishing gradients (exponential in layers) and stress that each gradient estimate on a quantum device costs $O(1/\epsilon^\alpha)$ measurements, unlike $O(\log 1/\epsilon)$ classically; they suggest structured initial guesses or segment-by-segment pre-training as possible remedies to be studied. [mcclean pp. 1, 4]

## Equations

Symbols: $|0\rangle,|1\rangle$ basis states; $H$ Hadamard gate; $Z_i$ Pauli-Z on qubit $i$; $x\in(0,2\pi]^2$ input; $\theta$ circuit parameters; $b$ bias; $P_\alpha$ Pauli products; $R$ number of measurement shots.

1. Two-qubit feature map (Havlíček et al.):
$$|\Phi(x)\rangle=U_{\Phi(x)}H^{\otimes 2}U_{\Phi(x)}H^{\otimes 2}|00\rangle,\qquad U_{\Phi(x)}=\exp\!\Big(i\big[x_1Z_1+x_2Z_2+(\pi-x_1)(\pi-x_2)Z_1Z_2\big]\Big)$$
Plain reading: the data set the phases of a short circuit; the resulting 4-dimensional state is the "feature vector".

2. Quantum kernel:
$$K(x,z)=\big|\langle\Phi(x)|\Phi(z)\rangle\big|^2$$
Plain reading: similarity is the overlap of the two feature states, which a device estimates from how often it measures all zeros.

3. Variational classifier as a linear rule (Havlíček et al.):
$$\tilde m(x)=\operatorname{sign}\Big(\langle\Phi(x)|W^\dagger(\theta)\,Z_1Z_2\,W(\theta)|\Phi(x)\rangle+b\Big)=\operatorname{sign}\Big(2^{-n}\sum_\alpha w_\alpha(\theta)\,\Phi_\alpha(x)+b\Big)$$
Plain reading: however the circuit is trained, the decision is a hyperplane in the coordinates $\Phi_\alpha(x)=\langle\Phi(x)|P_\alpha|\Phi(x)\rangle$.

4. Shot noise for an estimated probability $p$:
$$\mathrm{SE}(\hat p)=\sqrt{\frac{p(1-p)}{R}}$$
Plain reading: halving the error costs four times as many shots, the $O(\epsilon^{-2})$ scaling Havlíček et al. state. (Standard binomial formula; the article should present it as standard, with Havlíček et al. p. 5 for the $O(\epsilon^{-2})$ statement.)

## Worked example (example.py → example.stdout.txt)

**A classical simulation, not a quantum computation.** A pure-numpy state-vector simulation of 2 qubits (4 complex amplitudes). Every number is computed exactly on an ordinary computer; nothing here says anything about quantum hardware or advantage. Seeds: 3 (data, labelling unitary, initial angles), 4 (simulated shots), chosen once and not searched.

- Data: built the Havlíček way — points uniform in $(0,2\pi]^2$, labelled by the sign of $\langle\Phi(x)|V^\dagger Z_1Z_2V|\Phi(x)\rangle$ for a fixed random unitary $V$ (QR of a complex Gaussian matrix), keeping only points with $|\cdot|\ge0.3$; **40 training and 40 test points, 20 per label each, gap 0.3**. The labels are built to suit this feature map, so the comparison is deliberately tilted toward it.
- Variational classifier: feature map + one layer ($R_Z R_Y$ on each qubit, CZ, $R_Z R_Y$ on each qubit; 8 angles) + bias; squared-error loss on the exact $\langle Z_1Z_2\rangle$; gradients by the parameter-shift rule; 300 steps, 3 random starts, keep lowest training loss (restart losses **0.1998, 0.1998, 0.2550**, all with training accuracy 1.000).
- Result with exact expectations: **training accuracy 1.000, test accuracy 1.000**.
- With simulated measurement shots per test point (20 repeats each): **10 shots → mean 0.920; 100 → 0.999; 1000 → 1.000**.
- Classical logistic regression on the same points: **raw inputs $(x_1,x_2)$: training 0.525, test 0.550** (near chance, because the labels follow the feature map, not a line in $x$); **the 15 Pauli expectations of the feature state: training 1.000, test 1.000**.

Reading: at two qubits a laptop computes the feature state exactly; a plain logistic regression on its 15 Pauli coordinates does as well as the circuit, as Havlíček et al.'s linear rewriting (claim 24) predicts. Any quantum advantage would need feature maps whose kernel cannot be estimated classically at scale (claims 20–21) — which this toy cannot test. The shot experiment shows a real device's extra cost: answers come as samples.

No design changes were made after seeing results (the seeds and settings above are the first ones run). One separate exploratory script (a many-qubit barren-plateau variance demo) was tried and dropped as too slow; no claim in the article may rest on it.

## Exercises (≥4, with full answers)

1. **Understanding.** Biamonte et al. list quantum PCA as an exponential speedup. Name three assumptions or costs the same review attaches to such claims.
   *Answer:* Any three of: the data must be loaded as quantum states, via qRAM or a state-preparation routine, which may be expensive or need exponential time without qRAM (claims 11, 14); qRAM itself is a large coherent switch array not yet built at scale (16); reading out a full answer can need exponentially many repetitions, so often only summary features are obtained (11, 14); HHL-type steps need well-conditioned, sparse or low-rank matrices and efficient Hamiltonian simulation (10, 11); actual gate counts and the crossover point are largely unknown (15); and practical superiority needs benchmarking against classical heuristics (15).

2. **Hand calculation.** One qubit is prepared as $|\psi(x)\rangle=(|0\rangle+e^{ix}|1\rangle)/\sqrt2$ (Hadamard, then a phase gate of angle $x$, as in Havlíček et al.'s single-qubit illustration). Compute the kernel $K(x,z)=|\langle\psi(x)|\psi(z)\rangle|^2$ in closed form, evaluate it for $x=0$, $z=\pi/2$, and estimate the standard error if that kernel value is estimated from $R=100$ shots.
   *Answer:* $\langle\psi(x)|\psi(z)\rangle=(1+e^{i(z-x)})/2$, so $K=|1+e^{i(z-x)}|^2/4=(2+2\cos(z-x))/4=\cos^2((z-x)/2)$. For $z-x=\pi/2$: $\cos^2(\pi/4)=0.5$. Shot standard error $\sqrt{0.5\cdot0.5/100}=0.05$; Havlíček et al. used 50,000 shots per entry, giving about $\sqrt{0.25/50000}\approx0.0022$. This kernel is a smooth classical function of $x-z$ — a product-state map like this is exactly what claim 20 says gives no advantage.

3. **Boundary / counterexample.** Someone reads the toy's output and says: "The quantum classifier gets 100% test accuracy and logistic regression only 55%, so quantum machine learning beats classical ML." Rebut this using the toy and the sources.
   *Answer:* The 55% is logistic regression on the raw inputs, while the labels were generated from the quantum feature map itself (as in Havlíček et al.'s artificial data, claim 22). Logistic regression on the 15 Pauli expectations — computed exactly by a classical program — also gets 100%, as the linear rewriting predicts (claim 24). The whole "quantum" side is a classical simulation of 2 qubits. Havlíček et al. themselves say advantage needs a kernel that cannot be estimated classically and only *conjecture* that their map has that property (20, 21); they did not claim advantage on their data.

4. **Evidence judgment / transfer.** A team proposes a quantum recommendation system, citing an exponential speedup over classical methods that "take time linear in the number of users and items." What does Tang's paper imply about how to evaluate that claim?
   *Answer:* Tang showed that the data structure needed for the quantum algorithm's state preparation also allows classical ℓ2-norm sampling, and that with it a classical algorithm samples from a low-rank approximation in $O(\mathrm{poly}(k)\log(mn))$ time — only polynomially slower — so the claimed exponential speedup over classical algorithms disappears (claims 27, 28). The comparison must give the classical side matching input assumptions. Also check the shared strong assumptions (special data structure, a constant fraction of preferences known) and the cost of building the input (29; 14).

5. **Method choice.** A researcher wants to train a deep, randomly initialised parameterised circuit on 50 qubits by gradient descent with measured gradients. What does McClean et al.'s result predict, and what alternatives do they suggest?
   *Answer:* For random circuits deep enough to behave like 2-designs, gradient components concentrate exponentially close to zero in the number of qubits, and each estimate needs $O(1/\epsilon^\alpha)$ measurements, so with feasible shot budgets gradient descent becomes a random walk on a barren plateau (claims 30, 31). They suggest structured initial guesses (as in quantum simulation) or segment-by-segment pre-training, as directions that must be studied (31).

## Chinese terminology

| English | 中文 |
|---|---|
| quantum machine learning (QML) | 量子机器学习 |
| qubit | 量子比特 |
| quantum state / state vector | 量子态 / 态矢量 |
| amplitude | 振幅 |
| superposition | 叠加 |
| entanglement | 纠缠 |
| measurement / shot | 测量 / 测量次数（shot） |
| quantum gate / circuit | 量子门 / 量子线路 |
| Hadamard gate | 阿达马门（Hadamard 门） |
| Pauli-Z, Pauli operators | 泡利 Z、泡利算符 |
| unitary matrix | 酉矩阵 |
| Hilbert space | 希尔伯特空间 |
| quantum speedup | 量子加速 |
| query complexity / gate complexity | 查询复杂度 / 门复杂度 |
| HHL algorithm | HHL 算法 |
| quantum random access memory (qRAM) | 量子随机存取存储器（qRAM） |
| data loading (input problem) / readout (output problem) | 数据载入（输入问题）/ 读出（输出问题） |
| state preparation | 态制备 |
| quantum principal component analysis | 量子主成分分析 |
| quantum support vector machine | 量子支持向量机 |
| feature map / feature space | 特征映射 / 特征空间 |
| quantum kernel (estimation) | 量子核（估计） |
| variational quantum classifier | 变分量子分类器 |
| parameterised quantum circuit | 参数化量子线路 |
| parameter-shift rule | 参数平移规则 |
| error mitigation (zero-noise extrapolation) | 误差缓解（零噪声外推） |
| superconducting qubit (transmon) | 超导量子比特（transmon） |
| quantum annealer | 量子退火机 |
| barren plateau | 贫瘠高原 |
| unitary 2-design | 酉 2-设计 |
| concentration of measure | 测度集中 |
| quantum-inspired classical algorithm / dequantization | 量子启发的经典算法 / 去量子化 |
| ℓ2-norm sampling | ℓ2 范数采样 |
| low-rank approximation | 低秩近似 |
| classical simulation | 经典模拟 |
| logistic regression | 逻辑斯谛回归 |

(特征映射, 核技巧, 支持向量机 match `kernel-trick`, `svm`; 纠缠 and 叠加 have no prior quantum usage in zh articles — define on first use.)

## Links and inline code

- Link (published): [kernel-trick](/en/wiki/kernel-trick/), [svm](/en/wiki/svm/), [logistic-regression](/en/wiki/logistic-regression/), [linear-systems](/en/wiki/linear-systems/), [pca](/en/wiki/pca/), [eigenvalues](/en/wiki/eigenvalues/), [recommendation-systems](/en/wiki/recommendation-systems/), [matrix-factorization-recsys](/en/wiki/matrix-factorization-recsys/), [vanishing-gradients](/en/wiki/vanishing-gradients/), [tensor-products](/en/wiki/tensor-products/), [inner-products](/en/wiki/inner-products/) (zh: `/zh/wiki/<slug>/`).
- Inline code only: `boltzmann-machines` (sibling).

## Outline of the six sections

1. **intuition** — Plain summary (2–3 sentences): QML asks whether quantum computers can speed up or improve learning; many claimed speedups hold only if data can be loaded into quantum states cheaply and the answer can be read out; the most concrete near-term proposals use small circuits as feature maps, and critics have shown classical algorithms or optimisation problems that undercut some claims. Define qubit/state vector in one line (claim 9). Name the four kinds of data/learner (5). Example before abstraction: the one-qubit kernel of Exercise 2.
2. **theory** — how speedups are measured (2, 4); the linear-algebra family and its caveats (3, 9–14, 16); quantum data (17); the feature-map view with equations 1–3 (19–21, 24); shots (equation 4, 25).
3. **implementation** — Havlíček et al.'s experiment as reported (22, 23), then the toy (all numbers above, labelled a classical simulation), with the Pauli-feature logistic regression as the key comparison.
4. **limitations** — input/output/costing/benchmarking (14, 15); qRAM unbuilt at scale (16); assumptions of HHL (10, 11); dequantization (27–29); barren plateaus (30, 31); feature-map hardness only conjectured and data artificial (21, 22); the toy proves nothing about advantage; no hardware claims beyond the dated sources (18, 23).
5. **exercises** — the five above.
6. **research** — attributed open directions only: provable-advantage feature maps on real data (26); comparing quantum algorithms with classical sampling-based ones (28); structured ansätze / initialisation (31); quantum data and device characterisation (17); quantum Boltzmann machines (18; inline `boltzmann-machines`); early survey's call for a theory of quantum learning (8).

## Pitfalls for the writer

- Never write "quantum computers learn exponentially faster" without the assumptions in the same sentence (qRAM/state preparation, sparsity or low rank and conditioning, readout of only summary statistics). Biamonte et al.'s own table marks these entries with caveats.
- Tang's result removes the exponential speedup of *one* algorithm (Kerenidis–Prakash recommendation) under matched sampling assumptions; do not generalise it to "all QML is dequantized". Later dequantization work was not read.
- Barren plateaus are proved for *random* parameterised circuits deep enough to approximate 2-designs; do not claim every variational circuit has them.
- Havlíček et al.'s data were artificial and built to suit their feature map; their hardness is a *conjecture*; they used 2 qubits of a 5-qubit device with error mitigation. Do not report it as quantum advantage.
- Hardware remarks (D-Wave "more than a thousand spins", "~2000 qubits" annealers, 50–100-qubit cloud machines anticipated) are 2017 statements from Biamonte et al.; date and attribute them, or omit. No current-status claims.
- HHL, Kerenidis–Prakash, Rebentrost et al., Aaronson and Preskill were not read: attribute as cited.
- The toy is a classical simulation; its 100% is on data built for the feature map; the Pauli-feature logistic regression matching it is the point.
- The standard-error formula is general statistics, not from a read source; present it as standard.
- US dollar amounts: none needed. Avoid "{" "}" in prose.

## Checker corrections (independent Claude check, 2026-12-10)

- Claim 4: Box 1 of Biamonte et al. (arXiv v2 p. 3) gives the square-root search example without naming Grover; the article now says "quantum search".
- Exercise 2: Havlíček et al.'s Fig. 1 (p. 2) says that for a single qubit the diagonal gate is a phase gate of angle x. The exercise state (a Hadamard gate, then that phase gate) is a one-layer simplification of their full map; the article says it uses "the gate of" their illustration rather than calling it their exact feature map.
- Claim 26: Havlíček et al.'s conclusion (p. 6) asks for feature maps with "provable quantum advantages" that also improve real-world data sets (the Gemini draft had said "provable classical hardness").
- Claim 18: the D-Wave remark (p. 10) concerns "deep quantum learning protocols"; the quadratic sample reduction is stated for training a quantum Boltzmann machine.
- Claim 14: Biamonte et al. p. 9 also say the input problem is "often done with little overhead" but is a serious bottleneck for certain algorithms, and name least-squares fitting and quantum SVMs as exceptions to the output problem. Not used in the article; recorded for completeness.
