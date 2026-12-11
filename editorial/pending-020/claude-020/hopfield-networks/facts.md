# hopfield-networks — fact sheet (batch 020)

Research by a Claude subagent on 2026-12-06. Prose is to be written by Gemini (Neon) from this file only; an independent Claude agent checks it afterwards. Every fact below carries a locator into a source that was fetched and read. Use only these facts and keep every hedge.

## Scope

**This article answers:** what a Hopfield network is (a recurrent network of binary threshold units with symmetric weights that works as a content-addressable, or associative, memory); how Hebbian storage sets the weights; why asynchronous updates never raise an energy function and so settle into stable states; how many patterns it can hold (Hopfield's "about 0.15 N" and the later "about 0.138 d" as reported by Ramsauer et al.), what goes wrong beyond that (errors, merged and spurious states); and the modern continuous Hopfield network of Ramsauer et al. (2020/2021), whose one-step update is a softmax over stored patterns and which the authors show is equivalent to transformer attention.

**Angle relative to published neighbours:** [Neural energy models](/en/wiki/energy-based-networks/) (`energy-based-networks`) is about normalised probability distributions and the partition function; it does not cover Hopfield networks. This article stays on deterministic recall dynamics, capacity and the modern softmax update; do not re-derive partition functions.

**Not here (neighbours):**
- Published, link these: [Hebbian learning in context](/en/wiki/hebb-history/) (Hebb's 1949 idea; Hopfield cites Hebb for correlation-based synapse changes), [McCulloch–Pitts neurons](/en/wiki/mcculloch-pitts/) (Hopfield's two-state neurons are "like those of McCulloch and Pitts"), [Perceptron](/en/wiki/perceptron/) (Hopfield contrasts his model with feed-forward perceptrons), [Neural energy models](/en/wiki/energy-based-networks/), [Softmax](/en/wiki/softmax/), [Log-sum-exp](/en/wiki/log-sum-exp/), [Attention](/en/wiki/attention/), [Self-attention](/en/wiki/self-attention/), [Transformer](/en/wiki/transformer/), [Recurrent neural networks](/en/wiki/rnn/), [The revival of connectionism](/en/wiki/connectionism/), [Simulated annealing](/en/wiki/simulated-annealing/) (only as "energy minimisation with noise"; no claims). [Geoffrey Hinton](/en/wiki/hinton/) mentions that Hopfield shared the 2024 Nobel Prize in Physics with Hinton; if mentioned, link that article and add nothing more.
- Batch-020 siblings, write as inline code only: `boltzmann-machines` (stochastic, probabilistic cousin — do not explain), `reservoir-computing` (the directed, non-energy RNN class; Maass et al. contrast LSMs with attractor networks), `spiking-neural-networks`.

## Kind, level, titles

- kind `concept`, level `intermediate`.
- en title: "Hopfield networks"
- zh title: "Hopfield 网络"
- en description: "How a symmetric network of on/off units stores patterns as energy minima and recalls them from partial cues, why capacity is limited to a fraction of the units, and how the modern continuous version turns recall into a softmax attention step."
- zh description: "一个对称连接的开关单元网络如何把模式存成能量极小点、由部分线索回忆出完整模式，为什么容量只占单元数的一小部分，以及现代连续版本如何把回忆变成一次 softmax 注意力运算。"

## Sources (read 2026-12-06)

| ID | Work | URL for reference links |
|---|---|---|
| `hopfield-1982-pnas-scoped-020` | J. J. Hopfield, "Neural networks and physical systems with emergent collective computational abilities", Proc. Natl. Acad. Sci. USA 79:2554–2558, April 1982 — publisher PDF in the Caltech authors repository | https://authors.library.caltech.edu/records/w41x7-8bn13/files/HOPpnas82.pdf |
| `ramsauer-modern-hopfield-2020-scoped-020` | H. Ramsauer et al. (16 authors, last author S. Hochreiter), "Hopfield Networks is All You Need", arXiv:2008.02217v3 (28 April 2021; first posted 2020) | https://arxiv.org/abs/2008.02217v3 |

Hopfield cited by printed page (pp. 2554–2558); Ramsauer by arXiv v3 page and section/theorem number.

**Not read (never cite; mention only "as cited by Ramsauer et al."):** Amit, Gutfreund & Sompolinsky 1985 (no open copy sought beyond the publisher, not read); Crisanti et al. 1986, Hertz et al. 1991, Torres et al. 2002 (Ramsauer's citations for 0.138d); McEliece et al. 1987; Krotov & Hopfield 2016; Demircigil et al. 2017; Hopfield 1984 (continuous units). The PNAS and PubMed Central copies of Hopfield 1982 refused automated download (HTTP 403), so the Caltech repository copy of the same PDF was read. Ramsauer's 94-page appendix (proofs) was not read.

## Key claims

### Hopfield 1982: idea and model
1. Hopfield (1982) asks whether computational abilities can emerge as collective properties of many simple interacting "neurons", by analogy with magnetic domains in physics, and shows a model whose collective behaviour is a content-addressable memory that retrieves an entire memory from any subpart of sufficient size. [hopfield-1982-pnas-scoped-020 p. 2554, abstract and introduction]
2. A content-addressable memory retrieves a whole item from partial or erroneous information; physically, it is a system whose state flows toward locally stable points from anywhere in regions around them, so each stable point is a stored memory and a nearby start is a partial cue. [hopfield p. 2554]
3. Each neuron has two states, Vᵢ = 0 ("not firing") or 1 ("firing at maximum rate"), like McCulloch–Pitts neurons; Tᵢⱼ is the connection strength from j to i. Each neuron, at random times with mean rate W, sets Vᵢ = 1 if Σⱼ Tᵢⱼ Vⱼ exceeds its threshold Uᵢ (usually 0) and Vᵢ = 0 otherwise — "randomly and asynchronously". [hopfield pp. 2554–2555, Eq. 1]
4. Hopfield contrasts this with perceptrons: his results come from strong backward coupling (perceptron work was mainly feed-forward), and his neurons are asynchronous, whereas perceptron modelling required synchronous neurons. [hopfield p. 2555]
5. Storage prescription: to store states Vˢ, s = 1…n, set Tᵢⱼ = Σₛ (2Vᵢˢ − 1)(2Vⱼˢ − 1) with Tᵢᵢ = 0. Because random patterns are pseudo-orthogonal, a stored state would always be stable "except for the noise coming from the s ≠ s′ terms". [hopfield p. 2555, Eqs. 2–4]
6. Hopfield notes that most models of neural learning use synapses of the type described by Hebb, changing Tᵢⱼ by correlations of Vᵢ and Vⱼ, and that such networks can construct the T of Eq. 2; he assumes such a T has been produced by previous experience. [hopfield p. 2556, Eq. 6]
7. Unlike a linear associative net, which turns a mixed stimulus 0.6 S₁ + 0.4 S₂ into a meaningless mixed output, his nonlinear model "with high probability" produces the output for S₁: it makes choices. [hopfield p. 2555]

### Energy and convergence
8. For symmetric T (Tᵢⱼ = Tⱼᵢ) Hopfield defines E = −½ Σ_{i≠j} Tᵢⱼ Vᵢ Vⱼ; a change ΔVᵢ changes E by ΔE = −ΔVᵢ Σ_{j≠i} Tᵢⱼ Vⱼ, so the update rule makes E monotonically decrease, and state changes continue until a (local) minimum of E is reached. [hopfield p. 2556, Eqs. 7–8]
9. He notes the case is isomorphic with an Ising model (T plays the role of the exchange coupling), and that symmetric random T, as in a spin glass, has many locally stable states. [hopfield p. 2556]
10. With non-symmetric random T (N = 30), simulations still settled within about 4/W into limiting behaviour, most often a stable state, sometimes a simple cycle or chaotic wandering near one state; he argues the asymmetric part acts like a finite temperature. [hopfield p. 2556]

### Capacity and failure modes
11. "About 0.15 N states can be simultaneously remembered before error in recall is severe": in simulations with N = 30 and N = 100 and n random memories, n = 5 memories were almost always stable and exactly recallable; at n = 15 (N = 100) about half evolved to stable states with fewer than 5 errors and the rest to states quite different from the start. [hopfield p. 2556, Fig. 2]
12. His noise analysis: the stored signal on a neuron is ±N/2, the crosstalk from the other memories has rms noise [(n − 1)N/2]^½, approximately Gaussian; for n = 10, N = 100 the single-bit error probability is P = 0.0091 and the probability of no error in 100 bits about e^(−0.91) ≈ 0.40, while the simulation gave 0.6. He expects "half the memories being well retained at n = 0.15 N" to hold for all large N. [hopfield pp. 2556–2557, Eq. 10]
13. A judicious choice of thresholds can double storage at a given accuracy; this is equivalent to using ±1 variables with Tᵢⱼ = Σ μᵢμⱼ and threshold 0. With "clipped" ±1 weights, storage drops by a factor 2/π. [hopfield p. 2557]
14. Recall from cues (N = 30, n = 5): about 85 % of random starts ended in assigned memories, 10 % in stable states "of no obvious meaning", 5 % near memories; starts within Hamming distance 5 of a memory reached the nearest memory more than 90 % of the time. [hopfield p. 2557]
15. Adding memories beyond capacity "makes all memory states irretrievable" unless old memories are forgotten; at N = 100, n = 500 none of the assigned states was stable. Memories too close merge: at Hamming distance 10 the minima were often fused. Since the rule is symmetric, the complement of each stored state is also stable. [hopfield pp. 2557–2558]
16. Attempts to store sequences with non-symmetric terms worked only partly: sequences longer than four states "proved impossible". [hopfield p. 2558]
17. Ramsauer et al. summarise later capacity results: allowing small retrieval errors, the standard model's capacity is about 0.138 d in a d-dimensional space (citing Crisanti et al. 1986, Hertz et al. 1991, Torres et al. 2002; not read here); for error-free retrieval of random patterns it is only C d / log d with C < 1/2 (citing McEliece et al. 1987). [ramsauer-modern-hopfield-2020-scoped-020 p. 2, §1]
18. They also note that the number of energy minima (spurious and stable states) is exponential in d, and that "modern" Hopfield networks (dense associative memories) with interaction functions F(x) = xⁿ reach capacity proportional to d^(n−1) (Krotov & Hopfield 2016, as cited), and F(x) = exp(x) gives 2^(d/2) binary patterns with vanishing radius of attraction (Demircigil et al. 2017, as cited). [ramsauer p. 2, §1; p. 3, §2]

### Modern continuous Hopfield networks (Ramsauer et al.)
19. Ramsauer et al. propose a continuous-state energy E = −lse(β, Xᵀξ) + ½ ξᵀξ + β⁻¹ log N + ½ M², where X = (x₁ … x_N) holds the N stored patterns, ξ is the state (query), lse is log-sum-exp with inverse temperature β, and M is the largest pattern norm; the quadratic term keeps the state bounded, and 0 ≤ E ≤ 2M². [ramsauer p. 3, §2, Eqs. 1–2]
20. The update rule is ξ_new = X softmax(β Xᵀ ξ). They prove (via the concave–convex procedure) that it converges globally to stationary points of E (local minima or saddle points). [ramsauer p. 3, Eq. 3, Theorems 1–2]
21. For random patterns on a sphere they prove the number storable is exponential in the dimension d (with failure probability p; e.g. constants c ≈ 3.15 and c ≈ 1.37 for given settings), and that for well-separated patterns one update lands exponentially close to the fixed point, with retrieval error exponentially small in the separation. [ramsauer p. 4, Theorems 3–5]
22. The fixed points are of three kinds: a global fixed point averaging over all patterns (when no pattern is well separated; softmax close to uniform), metastable states averaging over a group of similar patterns, and fixed points near single patterns. β controls how many patterns are averaged. [ramsauer p. 1 abstract; p. 5, §2; p. 8, §3]
23. With xᵢ = W_Kᵀ yᵢ, ξ = W_Qᵀ r, β = 1/√d_k and the result multiplied by W_V, the update becomes softmax(Q Kᵀ / √d_k) V — the transformer attention formula; the authors therefore state that the new update rule "is the attention mechanism" of transformers. [ramsauer p. 5, §2, Eq. 10]
24. Analysing pre-trained BERT heads with this lens, they report that lower layers mostly average over very many patterns and higher layers often operate in metastable states. [ramsauer p. 1 abstract; p. 8, §4]
25. They propose Hopfield layers (Hopfield, HopfieldPooling, HopfieldLayer) and report state-of-the-art results on several multiple-instance learning datasets, an immune-repertoire task, the small UCI datasets and two drug-design datasets — these are the authors' own reported comparisons. [ramsauer pp. 5–9, §§3–4]

## Equations (identical in en and zh)

$$
E = -\frac{1}{2}\sum_{i \neq j} w_{ij}\, s_i s_j, \qquad s_i \leftarrow \operatorname{sign}\Big(\sum_{j} w_{ij} s_j\Big), \qquad w_{ij} = \frac{1}{N}\sum_{\mu=1}^{P} \xi^{\mu}_i \xi^{\mu}_j,\ w_{ii} = 0
$$

Symbols: sᵢ ∈ {−1, +1} unit states, N units, P stored patterns ξ^μ ∈ {−1, +1}^N, w symmetric weights. This is the ±1 form Hopfield calls equivalent (claim 13) and the example uses; Hopfield's own Eqs. 1, 2, 7 use 0/1 units (claims 3, 5, 8). Plain reading: units that agree in many stored patterns get positive weights; each unit turns to agree with its weighted input, and every such flip can only lower (or keep) the energy.

$$
\Delta E = -\Delta s_i \sum_{j \neq i} w_{ij} s_j \le 0
$$

Plain reading: a unit only flips toward the sign of its input, so Δsᵢ and the sum have the same sign and the energy cannot rise; with finitely many states, asynchronous updates must stop at a local minimum. [Hopfield Eq. 8, transferred to ±1 units]

$$
\boldsymbol{\xi}^{\text{new}} = \mathbf{X}\,\operatorname{softmax}\!\big(\beta\,\mathbf{X}^{\top}\boldsymbol{\xi}\big), \qquad E(\boldsymbol{\xi}) = -\operatorname{lse}\big(\beta, \mathbf{X}^{\top}\boldsymbol{\xi}\big) + \tfrac{1}{2}\boldsymbol{\xi}^{\top}\boldsymbol{\xi} + \beta^{-1}\log N + \tfrac{1}{2}M^{2}
$$

Plain reading: compare the query with every stored pattern, turn the similarities into weights with softmax, and return the weighted average of the patterns; a large β picks one pattern, a small β averages many. [Ramsauer Eqs. 2–3]

$$
\operatorname{softmax}\!\Big(\frac{\mathbf{Q}\mathbf{K}^{\top}}{\sqrt{d_k}}\Big)\mathbf{V}
$$

Plain reading: transformer attention; with keys = stored patterns, query = state and β = 1/√d_k it is the same computation (claim 23).

## Worked example (example.py → example.stdout.txt)

Synthetic, original, numpy and math only, deterministic; about 1.7 s CPU, identical output with 1 and 4 BLAS threads. ±1 units, Hebbian weights (1/N) Σ ξξᵀ with zero diagonal, asynchronous updates in a random order, sweeps until a full sweep changes nothing (at most 50). Seeds fixed before the first run. **Disclose:** after the first run the researcher changed the recall criterion from "within 5 bits" to "fewer than 5 bits" to match Hopfield's wording, cut the N = 400 rows from 10 to 4 weight sets per row for speed, and replaced a printed 1.3e-15 by "below 1e-12" because it is rounding noise. Say this in the article.

Numbers to quote:
- Demo (N = 100, P = 5, cue = pattern 0 with 20 bits flipped): overlap 0.60 → 1.00; energy −17.52 → −49.04; 0 of 500 single-unit updates raised the energy.
- Recall table, start exactly at each stored pattern; "recalled" = final state differs in fewer than 5 bits; "exactly stable" = no unit wants to flip at the start.
  - N = 100 (10 weight sets per row): P/N 0.05: 1.00 / 1.00 / overlap 1.000; 0.10: 1.00 / 0.97 / 0.999; 0.12: 0.95 / 0.88 / 0.986; 0.14: 0.96 / 0.79 / 0.983; 0.16: 0.84 / 0.66 / 0.947; 0.20: 0.68 / 0.42 / 0.890; 0.30: 0.15 / 0.04 / 0.596.
  - N = 400 (4 weight sets per row): 0.05: 1.00 / 1.00 / 1.000; 0.10: 0.97 / 0.76 / 0.997; 0.12: 0.89 / 0.54 / 0.980; 0.14: 0.81 / 0.31 / 0.973; 0.16: 0.45 / 0.11 / 0.840; 0.20: 0.09 / 0.01 / 0.563; 0.30: 0.00 / 0.00 / 0.349.
- Hopfield's noise estimate reproduced (0/1 units, N = 100, n = 10): signal/noise 2.357; P(bit error) 0.0092; P(no error in 100 bits) 0.40; exp(−100 P) 0.40. (Hopfield prints 0.0091; the difference is rounding.)
- Modern update (d = 100, 50 stored ±1 patterns, P/d = 0.50, query = pattern 0 with 20 bits flipped): β = 0.01: max softmax weight 0.036, cosine to pattern 0 after one update 0.354, energy 99.89 → 48.99; β = 0.05: 0.281, 0.933, 92.83 → 52.31; β = 0.1: 0.831, 0.998, 77.26 → 40.33; β = 1: 1.000, 1.000, 43.91 → 3.91. Classical network with the same 50 patterns, started exactly at pattern 0: final overlap 0.56.
- Attention vs Hopfield update with β = 1/√d: max abs difference below 1e-12.

Reading (hedged): recall degrades smoothly around P/N ≈ 0.12–0.16 at N = 100 and more sharply at N = 400 (at P/N = 0.14: 0.81 recalled; at 0.16: 0.45; at 0.20: 0.09), consistent with Hopfield's "about 0.15 N" and with a transition near the ≈ 0.138 reported via Ramsauer et al.; this toy does not measure the capacity constant itself — finite N, few trials, and a 5-bit tolerance (at N = 100 the 0.12 and 0.14 rows are within noise of each other: 0.95 vs 0.96). Exactly stable patterns become rare well below 0.138 (0.79 at P/N 0.14, N = 100), so "stored" depends on the tolerance. The modern update retrieves from a heavily overloaded memory (P/d = 0.5, where the classical net fails: overlap 0.56) in one step if β is large enough; with small β it returns a blend (cosine 0.354). Energy decreased in every row, as Theorem 1 predicts. The attention identity is exact by construction (same formula), not an empirical finding.

## Exercises (with answers)

1. **Understanding.** Why does an asynchronous Hopfield network with symmetric weights and zero diagonal always stop changing?
   *Answer:* Each update sets a unit to the sign of its input, so ΔE = −Δsᵢ Σⱼ wᵢⱼ sⱼ ≤ 0; the energy never increases, there are finitely many states, so after finitely many strict decreases no flip lowers E and the state is a local minimum (claim 8). With asymmetric weights this argument fails; Hopfield still observed settling but also cycles (claim 10).

2. **Hand calculation.** Store ξ¹ = (+1, +1, −1, −1) and ξ² = (+1, −1, +1, −1) in N = 4 units with w = (1/N) Σ ξξᵀ, zero diagonal. Compute the weights, then check whether ξ¹ is stable and compute its energy.
   *Answer:* w₁₂ = (1·1 + 1·(−1))/4 = 0; w₁₃ = (−1 + 1)/4 = 0; w₁₄ = (−1 − 1)/4 = −0.5; w₂₃ = (−1 − 1)/4 = −0.5; w₂₄ = (−1 + 1)/4 = 0; w₃₄ = (1 − 1)/4 = 0. Inputs at ξ¹: h₁ = w₁₄ s₄ = (−0.5)(−1) = 0.5 → +1 ✓; h₂ = w₂₃ s₃ = 0.5 → +1 ✓; h₃ = w₂₃ s₂ = −0.5 → −1 ✓; h₄ = w₁₄ s₁ = −0.5 → −1 ✓. Stable. E = −½ Σ_{i≠j} wᵢⱼ sᵢ sⱼ = −(w₁₄ s₁s₄ + w₂₃ s₂s₃) = −((−0.5)(−1) + (−0.5)(−1)) = −1.

3. **Boundary / counterexample.** "A Hopfield network with 100 units can store 13 patterns, because 0.138 × 100 ≈ 13." What is wrong with this statement?
   *Answer:* 0.138 d is an asymptotic figure for large networks that allows small retrieval errors (as summarised by Ramsauer et al., claim 17); for error-free retrieval of random patterns the count is only of order d / log d. Hopfield's own figure is "about 0.15 N" with severe errors beyond it and half of memories well retained near it (claims 11–12). In the example at N = 100, P = 14 gives 0.96 recalled within 5 bits but only 0.79 exactly stable. Correlated patterns merge (claim 15). Capacity depends on the tolerance, the pattern statistics and N.

4. **Transfer / method choice.** You need to retrieve the closest of 500 stored 64-dimensional embeddings from a noisy query inside a network trained by gradient descent. Classical Hopfield network or the modern continuous update?
   *Answer:* 500 patterns in 64 units is far above classical capacity (about 0.138 × 64 ≈ 9 with small errors; Hopfield found no stored state stable at 25-fold overload, claim 15), and the classical update is not differentiable. The modern update is differentiable, typically retrieves in one step and has exponential capacity for well-separated patterns (claims 20–21); choose β large enough to pick one pattern rather than a blend (example: β = 0.01 gives cosine 0.354, β = 1 gives 1.000). Check the separation of the stored embeddings: similar ones form metastable averages (claim 22). This is the same computation as an attention layer (claim 23).

5. **(Optional) Evidence judgment.** Someone says Ramsauer et al. "proved transformers are Hopfield networks". Is this accurate?
   *Answer:* They show that their update rule, with the stated projections and β = 1/√d_k, is the same formula as attention, and analyse BERT heads with this interpretation (claims 23–24). That is a mathematical equivalence of one update step plus an interpretation; their performance results are their own benchmark comparisons (claim 25). It does not show a trained transformer is minimising a Hopfield energy across layers.

## Chinese terminology

| English | Chinese |
|---|---|
| Hopfield network | Hopfield 网络 |
| associative memory | 联想记忆 |
| content-addressable memory | 内容寻址存储器 |
| energy function | 能量函数 |
| local minimum | 局部极小点 |
| stable state / fixed point | 稳定状态 / 不动点 |
| attractor | 吸引子 |
| asynchronous update | 异步更新 |
| synchronous | 同步 |
| threshold | 阈值 |
| Hebbian learning / Hebb rule | 赫布学习 / 赫布规则 |
| outer product | 外积 |
| crosstalk noise | 串扰噪声 |
| storage capacity | 存储容量 |
| spurious state | 伪状态（伪吸引子） |
| retrieval / recall | 检索 / 回忆 |
| Hamming distance | 汉明距离 |
| overlap | 重叠度 |
| Ising model / spin glass | 伊辛模型 / 自旋玻璃 |
| modern Hopfield network | 现代 Hopfield 网络 |
| dense associative memory | 稠密联想记忆 |
| inverse temperature β | 逆温度 β |
| log-sum-exp | log-sum-exp |
| metastable state | 亚稳态 |
| query / key / value | 查询 / 键 / 值 |
| attention | 注意力 |
| separation (of a pattern) | （模式的）分离度 |

## Outline of the six sections

1. **intuition** — Plain 2–3 sentence summary: a Hopfield network stores a few patterns in the weights of a fully connected network of on/off units; started from a damaged version, units flip one at a time until the network falls into the nearest stored pattern, like a ball rolling into a valley. Content-addressable memory (claims 1–2). Link [Hebb](/en/wiki/hebb-history/), [McCulloch–Pitts](/en/wiki/mcculloch-pitts/).
2. **theory** — units and asynchronous rule (3–4); Hebbian storage and crosstalk (5–7); energy and convergence (8–10), Eqs. 1–2; capacity: Hopfield's 0.15N and noise analysis (11–13), later 0.138 d via Ramsauer (17); failure modes (14–16, 18); modern Hopfield: energy, update, convergence, capacity, fixed-point types (19–22), Eq. 3; link to attention (23), Eq. 4, [softmax](/en/wiki/softmax/), [log-sum-exp](/en/wiki/log-sum-exp/), [attention](/en/wiki/attention/).
3. **implementation** — the example with disclosures; tables; reading.
4. **limitations** — limited capacity and error tolerance; spurious and merged states, complements; asymmetric weights and sequences (10, 16); classical net not differentiable; modern capacity results assume random patterns on a sphere and well-separated patterns (21); attention equivalence is about one update step (23); Ramsauer results are self-reported (25); toy limits.
5. **exercises** — the four (or five) above.
6. **research** — history thread: Hopfield's physics framing (1, 9), dense associative memories (18), Hopfield layers and BERT analysis (24–25); neighbours `boltzmann-machines` (stochastic relative), `reservoir-computing` (non-attractor contrast), [energy-based networks](/en/wiki/energy-based-networks/), [self-attention](/en/wiki/self-attention/), [transformer](/en/wiki/transformer/).

## Pitfalls for the writer

- Hopfield's 1982 paper uses 0/1 units, Tᵢⱼ built from (2V − 1), and E with a ½ factor; the article's displayed equations use the equivalent ±1 form (claim 13). Say so once; do not attribute the ±1 formula with 1/N to Hopfield's paper verbatim.
- Hopfield's capacity figure is "about 0.15 N" (simulations, N = 30 and 100). The 0.138 figure is not from Hopfield 1982 and Amit et al. 1985 was not read: attribute 0.138 to "later analyses, as summarised by Ramsauer et al." (claim 17).
- Do not claim the example measures 0.138; it only shows a degradation in the same region.
- Convergence proof (claim 8) needs symmetric weights and asynchronous updates; synchronous updates are not covered by the sources read here — do not claim anything about them beyond Hopfield's remark that perceptrons were synchronous.
- Modern Hopfield capacity is "exponential in d" under the theorem's assumptions (random patterns on a sphere, failure probability p); keep the conditions.
- "Equivalent to attention" is the authors' claim about the update formula; keep it attributed.
- The 2024 Nobel Prize: only via the published [Hinton](/en/wiki/hinton/) article, if at all; no new claims.
- Ramsauer's paper title is grammatically "Hopfield Networks is All You Need" — copy it exactly.

## Checker corrections (independent check, 2026-12-10)

- Claim 17 and exercise 3: Ramsauer et al. (p. 2) do not call 0.138 d "asymptotic". Their wording is that, using tricks of the trade and allowing small retrieval errors, the storage capacity is about 0.138 d. The error-free bound is C d / log d random patterns with C < 1/2 for a fixed stable pattern, or C < 1/4 if all patterns are stable (citing McEliece et al. 1987). The article now says this.
- Claim 13: clipping the weights reduces the number of memories by a factor of 2/π at a fixed error probability (Hopfield p. 2557); the signal-to-noise ratio drops by (2/π)^½.
- Claim 14: the 10 % are stable states "of no obvious meaning", and the 5 % are stable states very near assigned memories.
- Worked-example reading: Theorem 1 (Ramsauer p. 3) states global convergence of the energy; the energy drop in each row matches the update being a CCCP step that minimises E (proof sketch on p. 3), not the theorem statement itself. The article no longer presents the toy rows as consistent with, or as estimates of, 0.15 N or 0.138 d; it says only that the breakdown falls in the same general region and the toy does not measure a capacity constant.
- Claim 24 detail: the abstract says heads in the first layers preferably do global averaging and higher layers partial averaging via metastable states; §4 (p. 8) says class I (very large averaging) is abundant in lower layers and class III (medium metastable states) predominant in the last layers.
