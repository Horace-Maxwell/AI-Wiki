# boltzmann-machines — fact sheet (batch 020)

Research by a Claude subagent on 2026-12-06. Prose is to be written by Gemini (Neon) from this file only; an independent Claude agent checks it afterwards. Every fact carries a locator into a source actually fetched and read. Nothing here is dated after 2026-09-04. All numerical results from the papers are the authors' own, on their tasks, in their year.

## Scope

**This article answers:** what a Boltzmann machine is (Ackley, Hinton & Sejnowski 1985): binary stochastic units, symmetric weights, an energy for every global state, a temperature-controlled stochastic update rule, the Boltzmann distribution at equilibrium, visible versus hidden units; the 1985 learning rule (difference of clamped and free-running co-occurrence statistics) and why it was very slow; the restricted Boltzmann machine (RBM: one visible layer, one hidden layer, no within-layer links) and its conditional independence; contrastive divergence (Hinton 2002) as an approximation that drops a term and is not the log-likelihood gradient; CD-k and persistent CD as described in Hinton's 2010 practical guide; deep belief nets (Hinton, Osindero & Teh 2006) as history: greedy layer-wise stacking of RBMs.

**Neighbouring topics (catalogue IDs):**
- Published, link these (do not re-explain them): `energy-based-networks` (energy → probability via a normalising constant; the two-expectation gradient in general — here only recall it in one sentence), `mcmc` (Gibbs sampling and Markov chains in general), `markov-random-fields` (undirected models; an RBM is a bipartite one), `simulated-annealing` (the annealing schedule the 1985 paper borrows from Kirkpatrick et al.), `deep-learning-revival` (the 2006 events in context; already distinguishes the DBN paper from the autoencoder paper — do not repeat that), `autoencoders` (RBM stacks used to pretrain autoencoders — one sentence at most), `hinton` (biography; do not repeat), `kl-divergence`, `maximum-likelihood`, `sigmoid-tanh` (the logistic function), `generative-models`.
- Batch-020 sibling, write as inline code only: `hopfield-networks` (Ackley et al. say their structure is related to Hopfield's 1982 system; the deterministic energy-minimising net belongs there — mention, do not explain).
- Optional inline code: `quantum-machine-learning` (Biamonte et al. treat the Boltzmann machine as "the simplest deep neural network to quantize"; one sentence at most, only in research).

## Kind and level

- kind: `concept`
- level: `intermediate`

## Proposed titles and descriptions

- en title: "Boltzmann machines: stochastic networks that learn a probability distribution"
- zh title: "玻尔兹曼机：学习概率分布的随机网络"
- en description: "How Ackley, Hinton and Sejnowski's 1985 Boltzmann machine assigns an energy and a probability to every state, why its learning rule was slow, how the restricted version and contrastive divergence made training practical, and a runnable toy that computes the exact likelihood a CD-1 update only approximates."
- zh description: "Ackley、Hinton 与 Sejnowski 1985 年的玻尔兹曼机如何给每个状态赋予能量和概率，它的学习规则为何很慢，受限版本与对比散度如何让训练变得可行；附一个可运行的玩具，精确计算 CD-1 更新只能近似的似然。"

## Sources (all fetched and read 2026-12-06)

| ID | What | URL (use for reference links) |
|---|---|---|
| `ackley-boltzmann-learning-1985-scoped-020` | David H. Ackley, Geoffrey E. Hinton, Terrence J. Sejnowski, "A Learning Algorithm for Boltzmann Machines", *Cognitive Science* 9, 147–169 (1985). Scanned journal PDF hosted on Hinton's University of Toronto page; read in full via OCR text; equations (5)–(6) and the §4.1–4.3 numbers checked on page images. Locators are journal pages (journal page = PDF page + 146). | https://www.cs.toronto.edu/~hinton/absps/cogscibm.pdf |
| `hinton-contrastive-divergence-tr-2000-scoped-020` | Geoffrey E. Hinton, "Training Products of Experts by Minimizing Contrastive Divergence", Gatsby Computational Neuroscience Unit technical report GCNU TR 2000-004 (UCL), 19 pages. This is the open technical-report version of the paper later published in *Neural Computation* (2002); the journal version was NOT read or compared. Locators are TR section numbers and PDF pages. | https://www.cs.toronto.edu/~hinton/absps/tr00-004.pdf |
| `hinton-practical-guide-rbm-2010-scoped-020` | Geoffrey Hinton, "A Practical Guide to Training Restricted Boltzmann Machines", Version 1, UTML TR 2010-003, University of Toronto, 2 August 2010. Read §§1–8, §14 and §16.1 (equations 1–9, 23–25). Locators are section numbers. | https://www.cs.toronto.edu/~hinton/absps/guideTR.pdf |
| `hinton-osindero-teh-dbn-2006` (existing ID, reuse the row unchanged) | Hinton, Osindero & Teh, "A fast learning algorithm for deep belief nets", author manuscript marked "To appear in Neural Computation 2006". Read abstract, §1 (pp. 1–2), §4 (greedy algorithm and the variational-bound argument, pp. 5–6), §6 result passages (1.25% test error, training time, Table 1). Locators are manuscript sections/pages. | https://www.cs.toronto.edu/~hinton/absps/fastnc.pdf |

**Not read (do not cite as read):** Smolensky 1986 (harmonium), Freund & Haussler 1992, Hinton & Sejnowski 1983/1986, Sutskever & Tieleman 2010, Tieleman 2008 (PCD), Salakhutdinov & Murray 2008 (annealed importance sampling), Carreira-Perpiñán & Hinton 2005 — all known only through the read sources' own statements, and may only be mentioned as "X, as cited by Y". The *Neural Computation* 2002 version of the CD paper was not compared with the 2000 technical report.

## Key claims

### The 1985 Boltzmann machine (Ackley, Hinton & Sejnowski)
1. A Boltzmann machine is made of binary units ("on"/"off") joined by bidirectional links with symmetric real-valued weights; a unit's state is a probabilistic function of its neighbours' states and the weights. [ackley p. 149]
2. The authors present it as a parallel constraint-satisfaction network that learns the constraints of a domain from examples by building an internal generative model that produces examples with the same probability distribution as those it is shown; it can then complete partial examples. [ackley p. 148]
3. Each global state has an energy, $E=-\sum_{i<j} w_{ij}s_is_j+\sum_i\theta_i s_i$ (eq. 1); the structure is related to Hopfield's 1982 system. Thresholds can be replaced by a link to an always-on "true unit" (the bias). [ackley pp. 150–151]
4. The stochastic decision rule (eq. 5) turns a unit on with probability $p_k=1/(1+e^{-\Delta E_k/T})$, where $\Delta E_k$ is the unit's energy gap and $T$ acts like temperature; at thermal equilibrium the relative probability of two global states follows the Boltzmann distribution (eq. 6). [ackley pp. 151–152]
5. At low temperature equilibrium favours low energy but takes long to reach; the authors use annealing (start hot, cool gradually), citing Kirkpatrick et al., and note it will fail when the best solution is a deep, narrow, isolated minimum. [ackley p. 152]
6. Units split into visible units (clamped by the environment during training) and hidden units (never clamped). Hidden units are needed for regularities pairwise links cannot express; their example is even parity over three visible units. [ackley p. 154]
7. The training objective is $G=\sum_\alpha P(V_\alpha)\ln[P(V_\alpha)/P'(V_\alpha)]$, the asymmetric divergence between the environment's distribution over visible states and the free-running model's (eq. 8); G is zero only if the distributions are identical. [ackley pp. 154–155]
8. The gradient is $\partial G/\partial w_{ij}=-\tfrac1T(p_{ij}-p'_{ij})$ (eq. 9), where $p_{ij}$ is the probability that units i and j are both on when the visible units are clamped and $p'_{ij}$ when running freely, both measured at equilibrium; hence $\Delta w_{ij}=\epsilon(p_{ij}-p'_{ij})$ (eq. 10). [ackley p. 155]
9. The authors stress that the rule uses only locally available information (the two units a weight connects), although it optimises a global measure. [ackley p. 155]
10. With no hidden units the G landscape has no poor local minima (they call it concave viewed from above); with hidden units there can be local minima. Minimising G is equivalent to maximising likelihood (attributed by the authors to Peter Brown, personal communication). [ackley pp. 155–156]
11. Practical devices in 1985: "noisy clamping" (randomly flipping bits of training vectors) to avoid infinitely large weights, and a fixed-size weight step whose sign is given by $p_{ij}-p'_{ij}$ instead of the plain gradient step. [ackley pp. 156–157]
12. Results on the "encoder problem": in 250 tests of the 4-2-4 encoder the algorithm always found a global minimum, with median 110 and maximum 1,810 learning cycles; 4-3-4: median 270, maximum 1,090 in 200 trials; 8-3-8: all 8 codes in 16 of 20 runs (7 in the rest), median 1,570 cycles to find all 8; the 40-10-40 encoder reached 98.6% correct on completion tests. [ackley pp. 160–162]
13. The authors themselves call the current learning algorithm very slow, and say that for the 8-3-8 case it must be carefully tuned and even then is very slow. [ackley pp. 148, 162]
14. Ackley et al. also count capacity: a fully connected machine with v visible and h hidden units has $(v+h-1)(v+h)/2$ weights and $v+h$ biases, too few to model all $2^v$ visible-state probabilities unless h is exponentially large; good fits rely on regularities. [ackley p. 154]

### Restricted Boltzmann machines and contrastive divergence (Hinton 2000 TR; Hinton 2010 guide)
15. Hinton (TR 2000) says the Boltzmann learning algorithm is very slow in networks with interconnected hidden units because of the variance of the equilibrium samples. [hinton-cd TR §7 p. 7; §2 p. 3 for the variance problem]
16. A restricted Boltzmann machine has one visible layer, one hidden layer and no intralayer connections; Hinton attributes its introduction to Smolensky (1986) and the product-of-experts view to Freund and Haussler (1992) (both cited, not read). Exact inference is tractable because hidden states are conditionally independent given the data. [hinton-cd TR §7 p. 7]
17. In an RBM the joint energy is $E(v,h)=-\sum_i a_iv_i-\sum_j b_jh_j-\sum_{i,j}v_ih_jw_{ij}$, $p(v,h)=e^{-E(v,h)}/Z$ with partition function $Z$ summed over all visible–hidden pairs, and $p(v)$ sums over hidden vectors. [hinton-guide §2 eqs. 1–4]
18. Because there are no hidden–hidden or visible–visible links, $p(h_j=1\mid v)=\sigma(b_j+\sum_i v_iw_{ij})$ and $p(v_i=1\mid h)=\sigma(a_i+\sum_j h_jw_{ij})$ give unbiased samples of each layer given the other; one step of alternating Gibbs sampling updates all hidden units in parallel, then all visible units in parallel. [hinton-guide §2 eqs. 7–8]
19. The log-likelihood gradient is $\langle v_ih_j\rangle_{\text{data}}-\langle v_ih_j\rangle_{\text{model}}$ (eq. 5); the model term is hard to sample because it needs alternating Gibbs sampling run "for a very long time". [hinton-guide §2 eqs. 5–6]
20. Contrastive divergence: start the chain at a training vector, sample hidden states, produce a "reconstruction", and update $\Delta w_{ij}=\epsilon(\langle v_ih_j\rangle_{\text{data}}-\langle v_ih_j\rangle_{\text{recon}})$ (eq. 9). [hinton-guide §2]
21. In the 2000 TR the objective is the difference $Q^0\|Q^\infty - Q^1\|Q^\infty$ (data distribution vs. equilibrium, minus one-step reconstructions vs. equilibrium); it can never be negative, and the intractable equilibrium expectation cancels. A third term, from the change of $Q^1$ with the parameters, is ignored because simulations suggested it is small and seldom opposes the other two. [hinton-cd TR §3 pp. 3–4, eqs. 5–6]
22. Hinton's 2000 TR tested this on small RBMs (8 visible, 4 hidden, random data and weights, exact computation): a parallel update of all weights almost always improved the contrastive divergence, but the log-likelihood of the training data decreased in 2 of 1,000 networks. [hinton-cd TR §10 pp. 12–14]
23. Hinton's 2010 guide states plainly that the CD rule only crudely approximates the log-likelihood gradient, more closely approximates the CD objective's gradient but ignores one term so it does not follow that either, and cites Sutskever and Tieleman (2010, not read) as showing it follows the gradient of no function; "Nevertheless" it works well in many applications. [hinton-guide §2]
24. CD_n denotes n full steps of alternating Gibbs sampling; RBMs typically learn better models with more steps. [hinton-guide §2]
25. The guide's §14: CD1 is not a very good approximation to maximum likelihood; this matters little when the RBM is only a feature layer for a deeper net, but CD1 is "far from optimal" for a density model; mixing slows as weights grow, so n may be increased; persistent CD (Tieleman 2008, cited) keeps chains running between updates and "learns significantly better models than CD1 or even CD10" according to the guide. [hinton-guide §14]
26. The guide calls reconstruction error "a very poor measure" of learning progress: it is not what CD optimises and confounds model fit with the Gibbs chain's mixing rate. [hinton-guide §5]
27. For large RBMs the probability of a datapoint cannot be computed because the partition function is unknown; the guide suggests comparing average free energies of training and validation data (the partition function cancels) to monitor overfitting. Free energy: $F(v)=-\sum_i v_ia_i-\sum_j\log(1+e^{x_j})$ with $x_j=b_j+\sum_iv_iw_{ij}$. [hinton-guide §6, §16.1 eqs. 23–25]
28. Practical defaults in the guide: initial weights from a zero-mean Gaussian with standard deviation about 0.01, hidden biases 0, visible biases $\log[p_i/(1-p_i)]$; mini-batches of about 10 cases. [hinton-guide §4.1, §8.1] (The example uses the weight and bias initialisation, with full-batch updates.)
29. In the TR's digit experiment an RBM with 500 hidden and 256 visible units was trained by CD on 8,000 USPS digit images; 658 epochs took two days in Matlab on a 500 MHz workstation. [hinton-cd TR §8 pp. 8–9] (Optional historical colour; attribute and date.)

### Deep belief nets as history (Hinton, Osindero & Teh 2006)
30. The 2006 paper uses "complementary priors" to derive a fast greedy algorithm that learns deep directed belief nets one layer at a time, provided the top two layers form an undirected associative memory; a slower contrastive wake-sleep procedure then fine-tunes. [dbn abstract]
31. Each layer is learned as an RBM (approximately, by minimising contrastive divergence); its hidden activities become "data" for the next RBM. [dbn §4 p. 5]
32. The paper argues via a variational bound that adding a layer this way improves a lower bound on the log probability of the data (under stated assumptions such as equal layer sizes and tied initialisation); the authors note log p itself can fall while the bound rises, but not below its value at the start of the step. [dbn §4 pp. 5–6]
33. The network (three hidden layers, about 1.7 million weights) reached 1.25% error on the 10,000-image MNIST test set in the permutation-invariant setting, which the authors compare with 1.5% for the best backprop nets and 1.4% for SVMs (Decoste & Schölkopf, cited); total training took about a week. [dbn §1 p. 2; §6, Table 1]
34. The guide (2010) calls RBMs' most important use being learning modules composed to form deep belief nets. [hinton-guide §1]

## Equations

Use these display equations (identical in both languages). Symbols: $s_i\in\{0,1\}$ state of unit $i$; $w_{ij}=w_{ji}$ weight; $\theta_i$ threshold; $T$ temperature; $v_i,h_j$ visible/hidden states; $a_i,b_j$ biases; $\sigma(x)=1/(1+e^{-x})$; $Z$ partition function; $\epsilon$ learning rate.

1. Energy and update rule (Ackley et al. eqs. 1, 5):
$$E=-\sum_{i<j} w_{ij}s_is_j+\sum_i \theta_i s_i,\qquad p(s_k=1)=\frac{1}{1+e^{-\Delta E_k/T}}$$
Plain reading: low-energy states satisfy the weights' "constraints" best; a unit turns on more readily the more energy that would save, and temperature blurs the choice.

2. Boltzmann distribution (eq. 6):
$$\frac{P_\alpha}{P_\beta}=e^{-(E_\alpha-E_\beta)/T}$$
Plain reading: at equilibrium, every unit of energy difference multiplies the odds by a fixed factor.

3. 1985 learning rule (eqs. 9–10):
$$\frac{\partial G}{\partial w_{ij}}=-\frac{1}{T}\left(p_{ij}-p'_{ij}\right),\qquad \Delta w_{ij}=\epsilon\left(p_{ij}-p'_{ij}\right)$$
Plain reading: strengthen a link if its two units are on together more often when the data are clamped than when the network runs freely.

4. RBM energy and joint distribution (guide eqs. 1–3):
$$E(v,h)=-\sum_i a_iv_i-\sum_j b_jh_j-\sum_{i,j}v_ih_jw_{ij},\qquad p(v,h)=\frac{e^{-E(v,h)}}{Z},\quad Z=\sum_{v,h}e^{-E(v,h)}$$

5. Conditional independence (guide eqs. 7–8):
$$p(h_j=1\mid v)=\sigma\Big(b_j+\sum_i v_iw_{ij}\Big),\qquad p(v_i=1\mid h)=\sigma\Big(a_i+\sum_j h_jw_{ij}\Big)$$
Plain reading: given one layer, every unit in the other layer flips its own independent coin.

6. Gradient and CD update (guide eqs. 5, 9):
$$\frac{\partial\log p(v)}{\partial w_{ij}}=\langle v_ih_j\rangle_{\text{data}}-\langle v_ih_j\rangle_{\text{model}},\qquad \Delta w_{ij}=\epsilon\left(\langle v_ih_j\rangle_{\text{data}}-\langle v_ih_j\rangle_{\text{recon}}\right)$$
Plain reading: CD replaces the expensive equilibrium average by an average over reconstructions a few Gibbs steps from the data.

7. Free energy (guide eqs. 23, 25):
$$e^{-F(v)}=\sum_h e^{-E(v,h)},\qquad F(v)=-\sum_i v_ia_i-\sum_j\log\left(1+e^{x_j}\right),\quad x_j=b_j+\sum_i v_iw_{ij}$$
so $\log p(v)=-F(v)-\log Z$. Plain reading: summing out the hidden units is cheap; the only hard part is $Z$.

## Worked example (example.py → example.stdout.txt)

Synthetic, deterministic (numpy seeds 0 for the data and checks, 1 for the CD sampling, chosen once, not swept). An RBM with 6 visible and 3 hidden binary units — small enough to enumerate all 64 visible and 512 joint states, so $Z$, the exact log-likelihood, the exact gradient, and the exact *expected* CD-k update (via the k-step Gibbs transition matrix over the 64 visible states) can all be computed.

- Data: 3 prototypes (`111000`, `000111`, `101010`) × 20 copies, each bit flipped with probability 0.05 → 60 vectors, **14 distinct of 64**. Best achievable average log-likelihood (minus the empirical entropy) **−1.8903** nats; uniform model **−4.1589**.
- Conditional-independence check (random parameters): max |p(h|v) − ∏ p(h_j|v)| = **1.1e-16** (floating-point zero).
- Training from identical initialisation (weights N(0, 0.01²), visible biases log-odds of the data, hidden biases 0), full batch, learning rate 0.5, 2,000 epochs. Average training log-likelihood:

| epoch | exact ML | CD-1 | CD-10 |
|---|---|---|---|
| 0 | −3.9151 | −3.9151 | −3.9151 |
| 50 | −3.9132 | −3.9110 | −3.9153 |
| 100 | −2.9827 | −3.1297 | −3.0997 |
| 200 | −2.3901 | −2.4790 | −2.4266 |
| 500 | −2.0577 | −2.1692 | −2.3355 |
| 1000 | −2.0063 | −2.1250 | −2.0196 |
| 2000 | −1.9776 | −1.9892 | −1.9957 |

  Reading: exact maximum likelihood is highest at every reported epoch after 50; CD-1 lags during most of training; CD-10's dip at epoch 500 and its slightly lower final value than CD-1 are sampling noise from a single run (one seed), not a general ranking. By epoch 2,000 all three are within about 0.02 nats of each other and about 0.09–0.11 nats below the −1.8903 ceiling.
- Bias of the expected CD-k update, measured exactly at the final CD-1 parameters: |true gradient| = **0.0774**.

| k | |expected CD-k update| | cosine with true gradient | relative error |
|---|---|---|---|
| 1 | 0.0077 | 0.1500 | 0.9900 |
| 3 | 0.0124 | 0.6946 | 0.8963 |
| 10 | 0.0336 | 0.9327 | 0.6157 |
| 100 | 0.0745 | 0.9964 | 0.0912 |

  Reading: where CD-1 has come to rest, its own expected update is about ten times smaller than the true gradient (0.0077 vs 0.0774) and points in a quite different direction (cosine 0.15), so CD-1 stops where maximum likelihood would keep moving. As k grows the expected update approaches the true gradient (CD-100: cosine 0.9964). This is the toy's illustration of the guide's statement that CD only approximates the gradient (claims 23, 25). It is one parameter point of one tiny model.

**Design change to disclose in the article:** a first version used learning rate 0.1 and 600 epochs; the log-likelihood barely moved for the first 200 epochs, so the learning rate was raised to 0.5 and training to 2,000 epochs after seeing that. Removing an unused line at the same time changed the random draws, so the data set differs from the first run. Seeds were not searched.

## Exercises (≥4, with full answers)

1. **Understanding.** Why is $p(h\mid v)$ a product of independent per-unit probabilities in an RBM but not in a general Boltzmann machine with hidden–hidden links?
   *Answer:* With $v$ fixed, the RBM energy is $-\sum_j h_j(b_j+\sum_i v_iw_{ij})$ plus terms not involving $h$; it is a sum of separate terms, one per hidden unit, so $e^{-E}$ factorises and each $h_j$ is an independent Bernoulli with probability $\sigma(b_j+\sum_iv_iw_{ij})$ (claims 16, 18). A link $w_{jk}$ between hidden units adds a term $h_jh_k$ that couples them, so the conditional no longer factorises and sampling it needs a Markov chain. The toy checks the factorisation numerically (difference 1.1e-16).

2. **Hand calculation.** An RBM has two visible units and one hidden unit with $a=(0.5,0.5)$, $b=-1$, $w=(2,-1)$. For $v=(1,0)$ compute $p(h=1\mid v)$, $E(v,h=0)$, $E(v,h=1)$ and $F(v)$.
   *Answer:* $x=b+\sum_iv_iw_i=-1+2=1$, so $p(h=1\mid v)=\sigma(1)=1/(1+e^{-1})\approx0.7311$. $E(v,0)=-0.5$; $E(v,1)=-0.5-(-1)-2=-1.5$. $F(v)=-0.5-\log(1+e^{1})=-0.5-1.3133=-1.8133$. Check: $e^{0.5}+e^{1.5}=1.6487+4.4817=6.1304$ and $\log6.1304=1.8133$; also $4.4817/6.1304=0.7311$.

3. **Boundary / counterexample.** A colleague says: "Our CD-1 run has converged — the updates are almost zero — so we have found the maximum-likelihood RBM." Use the toy and the read sources to rebut this.
   *Answer:* In the toy, at CD-1's resting point the expected CD-1 update has norm 0.0077 while the true log-likelihood gradient has norm 0.0774, with cosine only 0.15: a CD-1 fixed point is not a likelihood stationary point. Hinton's guide says CD only crudely approximates the likelihood gradient and ignores a term even of its own objective (claim 23); his 2000 TR found the log-likelihood fell in 2 of 1,000 small test networks after a CD update (claim 22). Small reconstruction error is no proof either (claim 26). To check, compute the likelihood exactly (only possible for tiny models) or compare training and validation free energies (claim 27).

4. **Transfer / method choice.** You need (a) features for a deep network to be fine-tuned later, and (b) the best possible density model of binary data with a large RBM. Which training variant would the 2010 guide suggest for each, and how would you monitor (b)?
   *Answer:* (a) CD1 is adequate: the guide says its poor approximation matters little when the RBM provides hidden features for a higher layer (claim 25). (b) Use more Gibbs steps as weights grow, or persistent CD, which the guide says learns significantly better density models than CD1 or CD10 (claim 25). Monitoring: exact likelihood needs $Z$; compare average free energies of training and validation data, where $Z$ cancels (claim 27); the guide also mentions annealed importance sampling (cited, not read). Do not rely on reconstruction error (claim 26).

5. **Counting (optional).** Using Ackley et al.'s formula, how many weights and biases does a fully connected Boltzmann machine with 6 visible and 3 hidden units have, and how does that compare with an RBM of the same size and with the number of free probabilities over 6 visible bits?
   *Answer:* $(6+3-1)(6+3)/2=36$ weights and 9 biases (45 parameters). The RBM keeps only the $6\times3=18$ visible–hidden weights plus 9 biases (27). A full distribution over 6 bits has $2^6-1=63$ free probabilities, so neither can represent every distribution; both rely on regularities (claim 14).

## Chinese terminology

| English | 中文 |
|---|---|
| Boltzmann machine | 玻尔兹曼机 |
| restricted Boltzmann machine (RBM) | 受限玻尔兹曼机（RBM） |
| Boltzmann distribution | 玻尔兹曼分布 |
| energy (of a state) | （状态的）能量 |
| energy gap | 能隙（能量差） |
| temperature | 温度 |
| thermal equilibrium | 热平衡 |
| annealing / simulated annealing | 退火 / 模拟退火 |
| visible unit / hidden unit | 可见单元 / 隐藏单元 |
| clamped / free-running | 钳定（固定在数据上）/ 自由运行 |
| bias / threshold | 偏置 / 阈值 |
| symmetric weights | 对称权重 |
| partition function | 配分函数 |
| free energy | 自由能 |
| conditional independence | 条件独立 |
| alternating Gibbs sampling | 交替吉布斯采样 |
| Markov chain | 马尔可夫链 |
| mixing (rate) | 混合（速度） |
| reconstruction | 重构 |
| reconstruction error | 重构误差 |
| contrastive divergence (CD, CD-k) | 对比散度（CD、CD-k） |
| persistent contrastive divergence | 持续对比散度 |
| product of experts | 专家乘积模型 |
| maximum likelihood | 最大似然 |
| log-likelihood | 对数似然 |
| KL divergence / asymmetric divergence | KL 散度 / 非对称散度 |
| encoder problem | 编码器问题 |
| noisy clamping | 加噪钳定 |
| deep belief net (DBN) | 深度信念网络（DBN） |
| greedy layer-wise training | 逐层贪心训练 |
| complementary prior | 互补先验 |
| variational bound | 变分下界 |
| fine-tuning | 微调 |
| logistic (sigmoid) function | 逻辑斯谛（sigmoid）函数 |

(`partition function` = 配分函数 matches `energy-based-networks`, `markov-random-fields`; 受限玻尔兹曼机, 深度信念网络, 逐层预训练 match `deep-learning-revival`; 模拟退火 matches `simulated-annealing`; 隐藏单元 is the common zh form.)

## Links and inline code

- Link (published): [energy-based-networks](/en/wiki/energy-based-networks/), [mcmc](/en/wiki/mcmc/), [markov-random-fields](/en/wiki/markov-random-fields/), [simulated-annealing](/en/wiki/simulated-annealing/), [deep-learning-revival](/en/wiki/deep-learning-revival/), [autoencoders](/en/wiki/autoencoders/), [kl-divergence](/en/wiki/kl-divergence/), [maximum-likelihood](/en/wiki/maximum-likelihood/), [sigmoid-tanh](/en/wiki/sigmoid-tanh/), [hinton](/en/wiki/hinton/) (zh: `/zh/wiki/<slug>/`).
- Inline code only (unpublished siblings): `hopfield-networks`, `quantum-machine-learning`.

## Outline of the six sections

1. **intuition** — Plain summary (2–3 sentences): a Boltzmann machine is a network of on/off units whose symmetric weights give every joint state an energy; low energy means likely; learning shapes the energies so that the network, run freely, produces patterns like the training data. Then: the 1985 framing as constraint satisfaction and a generative model (claims 1–2); visible vs hidden units (6); the catch — learning needs equilibrium statistics and was very slow (13, 15); the RBM + CD fix (16, 20); DBNs as the 2006 sequel (30). Link `energy-based-networks` for the energy→probability idea; mention `hopfield-networks` inline.
2. **theory** — Equations 1–3 with the 1985 rule and its locality (3–5, 7–10); annealing (5); noisy clamping and weight step (11); capacity count (14); RBM energy, conditional independence, free energy (equations 4, 5, 7; claims 16–18, 27); gradient and CD (equation 6; claims 19–21); why CD is an approximation (21–23).
3. **implementation** — the toy (all numbers above, with the disclosed design change and seeds); then the practical recipe points from the guide (24–28): CD_n, PCD, initialisation, monitoring with free energies, reconstruction error as a poor signal.
4. **limitations** — slow equilibrium learning in the general machine (13, 15); CD's bias and missing term, likelihood can fall (22, 23, toy); CD1 poor for density models (25); Z intractable for large models so evaluation is hard (27); 1985 results are tiny encoder tasks with hand-tuned parameters (11, 12); annealing fails on deep narrow minima (5); DBN guarantee is about a bound under assumptions (32); DBN numbers are the authors' 2006 MNIST setting (33).
5. **exercises** — the five above.
6. **research** — history thread: 1985 machine → RBMs and CD (2000/2002) → practical guide (2010) → DBNs (2006) and their role in `deep-learning-revival`; open threads named in the read sources only: better negative-phase samplers (PCD, more Gibbs steps), measuring likelihood (AIS, cited), quantum Boltzmann machines (Biamonte et al. — one sentence, inline `quantum-machine-learning`).

## Pitfalls for the writer

- Do not say CD "is" gradient descent on the log-likelihood, or that CD-k is unbiased. The read source says it crudely approximates it and ignores a term (claim 23). "Biased" may be used for the toy's measured gap, with the guide's wording as the authority.
- "Sutskever and Tieleman showed CD follows no function's gradient" must be attributed as "Hinton's guide cites…"; that paper was not read.
- Smolensky 1986 (harmonium) and Freund & Haussler 1992 are cited by Hinton, not read; attribute.
- Ackley et al.'s 4-2-4 etc. numbers are learning cycles on their simulator in 1985, with noisy clamping and hand-chosen schedules; they are not general convergence rates.
- The DBN guarantee (claim 32) is about a variational lower bound under stated assumptions, not that every added layer raises the likelihood.
- The 1.25% MNIST figure is the authors' 2006 result in the permutation-invariant setting; do not compare it with modern numbers.
- The toy's single-run CD-1 vs CD-10 ordering at epoch 2,000 is noise; the robust lesson is the exact bias table, measured at one parameter point of one tiny model.
- The toy's learning rate and epoch count were changed after a first run (disclose; see Worked example).
- "Energy" and "temperature" are analogies from statistical physics; the article should not imply physical heat.
- Do not re-derive the general energy-based gradient (that is `energy-based-networks`); state the RBM form and link.

## Checker corrections (independent Claude check, 2026-12-10)

- Claim 32: the DBN paper's guarantee (log p never falls below its value at the start of a greedy step, with a rising variational bound) assumes each layer is learned by full maximum-likelihood Boltzmann learning; the authors state that replacing it with contrastive divergence, as they do in practice, voids the guarantee (manuscript §4, p. 6).
- Claim 33: the 1.5% backpropagation figure is, in the authors' words, for the best backpropagation nets when they are not hand-crafted for this application (manuscript §1).
- Claim 22: the same §10 passage says the CD update has a strong tendency to improve the log-likelihood; it fell in 2 of the 1,000 networks. Claim 21: the report says extensive simulations show the third term is small and seldom opposes the other two.
- Claim 25: the guide attributes "persistent CD learns significantly better models than CD1 or even CD10" to Tieleman (2008); and it says CD1's poor approximation "does not seem to matter" for feature learning for a higher-level RBM (hedge kept).
- Claim 27: the guide says the probability of a datapoint is "very difficult" (not impossible) to compute for large RBMs.
- Biamonte et al. are not a source of this article, so the research section now only points to `quantum-machine-learning` without quoting them.
