# spiking-neural-networks — fact sheet (batch 020)

Research by a Claude subagent on 2026-12-06. Prose is to be written by Gemini (Neon) from this file only; an independent Claude agent checks it afterwards. Every fact carries a locator into a source actually fetched and read. Nothing here is dated after 2026-09-04.

## Scope

**This article answers:** what a spiking neural network (SNN) is; the leaky integrate-and-fire (LIF) neuron (continuous form, threshold, reset, refractory period) and its discrete-time form; the f–I curve; how information can be carried by spike counts (rate code) or spike times (temporal/latency code); Maass's "three generations" framing and his result that single spiking neurons can compute some functions that need many sigmoidal units; spike-timing-dependent plasticity (STDP) as a local, timing-based learning rule; why gradient training fails on the spike threshold (zero derivative) and how surrogate gradients fix it; SNNs viewed as recurrent networks trained with BPTT or forward (eligibility-trace) methods; limits and open problems.

**Neighbouring topics (catalogue IDs):**
- Published, link these: `artificial-neuron` (the rate/sigmoid unit SNNs are contrasted with; it explicitly says it does not simulate spikes), `mcculloch-pitts` (Maass's "first generation"), `hebb-history` (STDP is a timing-based Hebbian rule — one sentence, do not retell Hebb), `rnn` and `bptt` (SNNs as RNNs; unrolling), `backpropagation`, `vanishing-gradients` (Neftci et al. warn sigmoid-derived surrogates may inherit it), `sigmoid-tanh` (second-generation units), `universal-approximation` (optional, one clause), `vc-dimension` (optional, Maass mentions VC-dimension of delays vs weights), `automatic-differentiation` (surrogates are easy to drop into autodiff tools), `energy-efficiency` (only a pointer; no energy numbers here).
- Batch-020 siblings, write as inline code only: `neuromorphic-computing` (owns the chips — TrueNorth, Loihi, Mead — and all energy/hardware numbers; mention it, do not reproduce its facts), `reservoir-computing` (optional, research section), `hopfield-networks` (optional; Maass lists Hopfield nets as first-generation models).
- Prerequisite direction: this topic must NOT list `neuromorphic-computing` as a prerequisite (the reverse holds).

## Kind and level

- kind: `concept`
- level: `advanced` (needs RNN/BPTT and gradient descent; matches neighbours like `bptt`).

## Proposed titles and descriptions

- en title: "Spiking neural networks: neurons that compute with timed pulses"
- zh title: "脉冲神经网络：用定时脉冲计算的神经元"
- en description: "How leaky integrate-and-fire neurons turn input current into spikes, how spike counts and spike times carry information, how STDP adjusts synapses by timing, and why surrogate gradients make spiking networks trainable, with a runnable toy that trains a one-layer SNN on timing alone."
- zh description: "泄漏积分发放神经元如何把输入电流变成脉冲，脉冲数与脉冲时间如何携带信息，STDP 如何依据时序调整突触，以及代理梯度为何让脉冲网络可以训练；附一个只靠时序区分类别的单层 SNN 可运行玩具。"

## Sources (all fetched and read 2026-12-06)

| ID | What | URL (use for reference links) |
|---|---|---|
| `maass-third-generation-1997-scoped-020` | Wolfgang Maass, "Networks of Spiking Neurons: The Third Generation of Neural Network Models", *Neural Networks* 10(9):1659–1671, 1997 (received 27 March 1996). Publisher PDF hosted on the author's institute site (IGI, TU Graz). Journal page = PDF page + 1658. | https://igi-web.tugraz.at/PDF/85a.pdf |
| `neftci-surrogate-gradient-2019-scoped-020` | Emre O. Neftci, Hesham Mostafa, Friedemann Zenke, "Surrogate Gradient Learning in Spiking Neural Networks", arXiv:1901.09948v2 (3 May 2019), 25 pages. Read in full except the reference list. Locators are arXiv v2 page numbers and section/equation numbers. (Journal version in IEEE Signal Processing Magazine not compared.) Shared with `neuromorphic-computing`. | https://arxiv.org/abs/1901.09948 |
| `sjostrom-gerstner-stdp-scholarpedia-2010-scoped-020` | Jesper Sjöström and Wulfram Gerstner, "Spike-timing dependent plasticity", *Scholarpedia* 5(2):1362 (2010), doi:10.4249/scholarpedia.1362; read revision #184913 (page last modified 10 February 2021; accepted 2010-02-10). Peer-reviewed encyclopedia article. Locators are section names. | http://www.scholarpedia.org/article/Spike-timing_dependent_plasticity |

**Not read (do not cite as read):** Bi & Poo 1998 (J. Neurosci. 18(24):10464) — jneurosci.org returned HTTP 403 to an ordinary request; it is mentioned only as Sjöström & Gerstner report it. Markram et al. 1997, Gerstner et al. 1996, Zenke & Ganguli 2018 (SuperSpike), Bellec et al., Bohte, Shrestha & Orchard (SLAYER), Hodgkin–Huxley, Lapicque 1907 — all known only through the three read sources; attribute any mention ("as Neftci et al. describe …"). The exact formula of the "fast sigmoid" surrogate is NOT given in Neftci et al. (they only name it and plot it, Fig. 3); the example's formula is the example's own choice.

## Key claims

### What a spiking neuron is
1. Maass classifies neural network models into three generations by their units: (1) McCulloch–Pitts threshold gates (perceptrons, Hopfield nets, Boltzmann machines; digital output only), (2) units applying a continuous activation function such as the sigmoid to a weighted sum (support gradient training such as backprop; universal for analog functions), (3) spiking ("integrate-and-fire") neurons. [Maass pp. 1659–1661]
2. Maass notes that a second-generation unit's output is usually read as a neuron's firing rate, and argues this "firing rate interpretation" is questionable for fast cortical computation: visual pattern classification can take about 100 ms across at least about 10 synaptic stages, a single cortical area can finish in 20–30 ms, while firing rates are usually below 100 Hz, so 20–30 ms would be needed just to sample a rate. [Maass p. 1660; he cites Perrett et al. 1982, Thorpe & Imbert 1989, Rolls & Tovee 1994 — attribute]
3. In Maass's simplest deterministic model, a neuron fires when its potential — a sum of excitatory and inhibitory postsynaptic potentials (EPSPs/IPSPs), each a weight times a response function of the time since a presynaptic spike — reaches a threshold; refractory effects are modelled by a threshold function of the time since the neuron's last spike. [Maass pp. 1661–1662]
4. Maass gives typical biological values: resting potential around −70 mV, firing threshold of a rested neuron around −50 mV, a single postsynaptic potential changing the membrane potential by at most a few mV. [Maass p. 1662]
5. Maass traces integrate-and-fire models back to Lapicque (1907) and states they are simplified models of a few aspects of real neurons, but more realistic than earlier units in describing a neuron's actual output (a set of firing times). [Maass p. 1661]
6. Neftci et al. write the LIF neuron as τ_mem dU/dt = −(U − U_rest) + R I: U is a leaky integrator of the input current; when U reaches the threshold ϑ the neuron emits a spike and U is reset to U_rest. [Neftci §II, Eq. 1, p. 3]
7. Input current is driven by presynaptic spike trains (sums of Dirac deltas); a common first-order model makes each synaptic current decay exponentially with time constant τ_syn, with feed-forward weights W and optional recurrent weights V. [Neftci §II, Eq. 2, p. 4]
8. In discrete time (with U_rest = 0, R = 1, ϑ = 1) the neuron becomes I[n+1] = α I[n] + Σ W S[n] (+ Σ V S[n]) and U[n+1] = β U[n] + I[n] − S[n], with α = exp(−Δt/τ_syn), β = exp(−Δt/τ_mem), S[n] = Θ(U[n] − ϑ) (Heaviside step); the −S[n] term is the reset. [Neftci §II, Eqs. 3–5, pp. 4–5]
9. Neftci et al. conclude that SNNs are a special case of RNNs: the neuron state (I, U) evolves recurrently in time even without explicit recurrent connections, so RNN training methods can be transferred. [Neftci §II, p. 5; terminology p. 3]

### Coding
10. Rate coding: Neftci et al. describe the f–I curve (firing rate as a function of input current) as smooth for many neuron models, which makes rate-based gradients possible; but precise rate estimates need many spikes — high rates or long averaging — or large populations. [Neftci §IV-A3, p. 11]
11. Temporal coding: in a temporal coding setting individual spikes "could carry significantly more information" than counts; Neftci et al. describe SpikeProp-style training on firing times and its limit that every hidden unit had to spike exactly once per trial. [Neftci §IV-A4, p. 12] — hedge "could".
12. Maass's "linear temporal coding" encodes a number x_i as the firing time T_input − x_i·c of input neuron a_i (c a constant). [Maass p. 1665]

### Maass's computational-power results (theory, 1997)
13. With different synaptic delays, a single spiking neuron can compute the coincidence-detection function CD_n, while any threshold circuit computing it needs at least n/log(n+1) gates and any sigmoidal net with piecewise-polynomial activations needs Ω(n^{1/2}) gates (Ω(n^{1/4}) for piecewise-exponential activations such as the sigmoid). [Maass pp. 1663–1664, Theorem 1]
14. For the element-distinctness function ED_n with temporally coded analog inputs, a single spiking neuron suffices (noise-robustly), while any layered threshold circuit needs Ω(n log n) gates on its first hidden layer and any sigmoidal net needs at least (n−4)/2 − 1 hidden units. [Maass p. 1665, Theorems 2–3]
15. For a more biologically realistic variant (a neuron needs about six synchronous EPSPs to fire) and n = 10,000 synapses, Maass's bound gives at least 1,663 hidden units for a sigmoidal net computing the same function — "several hundreds" even with other plausible constants. [Maass p. 1666]
16. Maass also notes the reverse direction: functions computable by small sigmoidal nets can be approximated by networks of O(s) spiking neurons of his "type B" (piecewise-linear response functions), so type-B spiking networks are at least as powerful, and by the lower bounds strictly more powerful, in this size sense. [Maass p. 1668; abstract p. 1659] — these are theoretical circuit-size results, not training or accuracy results.
17. Maass reports that the expressive power of a spiking neuron with n variable delays is larger than with n variable weights (VC-dimension Θ(n log n) versus Θ(n)), citing Maass & Schmitt 1997. [Maass p. 1663] — optional.

### STDP (Sjöström & Gerstner, Scholarpedia)
18. STDP is a temporally asymmetric form of Hebbian learning: in many synapse types, repeated presynaptic spikes arriving a few milliseconds before postsynaptic action potentials lead to long-term potentiation (LTP), and arrival after the postsynaptic spike leads to long-term depression (LTD). [S&G, opening section]
19. Typical protocol: a pre- and postsynaptic spike pairing repeated 50–100 times at a fixed frequency (for example 10 Hz); the weight change plotted against the timing difference is the STDP function or learning window; the opening figure is redrawn after Bi and Poo (1998) and shows changes after 60 pairings. [S&G, §1 "Experimental STDP Protocol"; Figure 1 caption] — Bi & Poo NOT read; attribute to S&G.
20. Pair-based model: total change Δw_j = Σ_f Σ_n W(t_i^n − t_j^f), with a popular window W(x) = A₊ exp(−x/τ₊) for x > 0 and −A₋ exp(x/τ₋) for x < 0 (x = post time − pre time); time constants are on the order of 10 ms; A₊ and A₋ may depend on the current weight. [S&G, §2 "Basic STDP Model", Eqs. 1–2]
21. STDP can be implemented online with local traces: each presynaptic spike leaves a decaying trace read out at the postsynaptic spike, and vice versa. [S&G, §3.1 "Online implementation of STDP models", Eqs. 3–4, Fig. 2]
22. Windows differ across synapses: roughly equal LTP and LTD widths at hippocampal excitatory synapses (Bi and Poo 1998 among the cited works), a wider LTD window at several neocortical synapses, and inverted windows at some synapses (for example some inhibitory and corticostriatal connections). [S&G, §6.1 "Diversity of STDP"]
23. History per S&G: the first experiments with millisecond-precise pre/post spike timing were by Markram et al. (1995 abstract, 1997 article), soon followed by others including Bi and Poo (1998); the first model with an STDP function with both potentiation and depression was Gerstner et al. 1996. [S&G, §7 "History of STDP"]
24. S&G call STDP a spike-based formulation of Hebb's postulate; Hebb did not postulate weakening, so the LTD side extends it. [S&G, §4.1 "STDP and Hebbian learning rules"]

### Training: why gradients fail and what surrogates do
25. The spike nonlinearity S = Θ(U − ϑ) has zero derivative everywhere except at U = ϑ, where it is undefined; this stops gradients from "flowing" and makes LIF neurons unsuitable for plain gradient-based optimisation. [Neftci §IV, p. 8; Fig. 3 p. 9]
26. Neftci et al. sort approaches into: (i) biologically inspired local rules, (ii) converting a trained rate-based network to an SNN, (iii) smoothing the model (soft nonlinearities, probabilistic models, rate codes, single-spike timing codes), (iv) surrogate gradients (SG). [Neftci §IV, pp. 9–10]
27. A surrogate gradient keeps the spiking forward pass but replaces each occurrence of the step function's derivative in the backward computation with the derivative of a smooth function; it is straightforward in autodiff toolkits. [Neftci §IV-B, §IV-B1, pp. 12–14]
28. Surrogates named in the literature include a piecewise-linear (ReLU-like, from Bohte's truncated quadratic) derivative, the derivative of a fast sigmoid (Zenke & Ganguli), and an exponential (Shrestha & Orchard). [Neftci Fig. 3 caption p. 9; §IV-B1 p. 14] — attribute.
29. Neftci et al. observe all these surrogates are nonlinear and increase monotonically towards the threshold, and suggest the method's success does not depend crucially on the surrogate's exact shape, while noting that a systematic comparison was still pending (2019). [Neftci p. 14]
30. Their Fig. 4 example (2 inputs, 2 hidden, 2 outputs) shows a loss with flat plateaus where the true gradient is zero, while the surrogate gradient is non-zero, continuous and finite; it can be read as the gradient of a "virtual" surrogate loss. [Neftci Fig. 4 caption, p. 13]
31. Like ordinary RNN training, SG learning can use backward (BPTT, memory O(NT) per layer) or forward methods (eligibility traces; O(N³), reducible to O(N²) or O(N) by simplifications). [Neftci §III-B pp. 7–8; §IV-B p. 13]
32. Neftci et al. report that BPTT-trained convolutional SNNs for gesture classification were limited by GPU memory. [Neftci p. 9] — attribute.
33. SuperSpike (Zenke & Ganguli, described by Neftci et al.) computes derivatives forward in time, replaces Θ′ by a smooth surrogate σ′(U − ϑ) and drops the reset term from the derivative, which "empirically leads to better results"; the resulting update depends only on local quantities. [Neftci §V-B, Eqs. 10–13, pp. 17–18]
34. Neftci et al. warn that surrogates derived from sigmoids may inherit vanishing-gradient problems and that the bias surrogates introduce into learning may need attention. [Neftci p. 15]
35. They report that surrogate-gradient methods trained SNNs to "unprecedented performance levels" on a range of problems, that Bellec et al.'s recurrent SNNs performed on par with LSTMs, and that DCLL (local errors) performed on par with BP/BPTT on DVS Gestures — all as the authors' 2019 summary. [Neftci pp. 14, 20, 21] — attribute; no numbers given.
36. Neftci et al. argue that the main reason SNNs are less widely used than ANNs is trainability, not hardware. [Neftci §VI, p. 22] — attributed opinion.
37. Motivation (attributed): Neftci et al. state that binary neurons and neuromorphic hardware avoid costly floating-point multiplications, making them attractive for low-power use. [Neftci §I, p. 2] — no numbers; hardware details belong to `neuromorphic-computing`.

## Equations

Display equations (identical in both languages):

$$
\tau_{\mathrm{mem}} \frac{dU}{dt} = -(U - U_{\mathrm{rest}}) + R\, I(t), \qquad \text{spike and reset } U \leftarrow U_{\mathrm{rest}} \text{ when } U \ge \vartheta
$$
Plain reading: the membrane voltage leaks back to rest while input current pushes it up; crossing the threshold emits a spike and resets it. [Neftci Eq. 1]

$$
I[n+1] = \alpha I[n] + \sum_j W_{j} S_j[n], \qquad U[n+1] = \beta U[n] + I[n] - S[n], \qquad S[n] = \Theta\big(U[n] - \vartheta\big)
$$
Plain reading: each time step, the synaptic current decays by α and adds incoming spikes; the voltage decays by β, adds the current and drops by one after a spike. [Neftci Eqs. 4–5]

$$
r(I) = \frac{1}{t_{\mathrm{ref}} + \tau \ln\!\big(I/(I - 1)\big)} \quad (I > 1), \qquad r(I) = 0 \quad (I \le 1)
$$
Plain reading: with threshold 1 and reset 0, a constant input above 1 makes the neuron fire regularly, faster for larger input; at or below 1 it never fires. (Standard derivation from the LIF equation with R = 1, U_rest = 0, ϑ = 1: time to climb from 0 to 1 is τ ln(I/(I−1)). This is the example's own derivation, not quoted from a source; the writer should label it "solving the equation above".)

$$
\Delta w = \sum_{\text{pairs}} W(t_{\mathrm{post}} - t_{\mathrm{pre}}), \qquad W(x) = \begin{cases} A_{+}\, e^{-x/\tau_{+}} & x > 0 \\ -A_{-}\, e^{x/\tau_{-}} & x < 0 \end{cases}
$$
Plain reading: pre-before-post pairs strengthen the synapse, post-before-pre pairs weaken it, and the effect fades with the time gap. [S&G Eqs. 1–2]

$$
\frac{\partial S}{\partial U} = \Theta'(U - \vartheta) \;\longrightarrow\; \sigma'(U - \vartheta) = \frac{1}{\big(1 + \lambda\, |U - \vartheta|\big)^{2}}
$$
Plain reading: in the backward pass the useless step derivative is swapped for a smooth bump that peaks at the threshold. The replacement idea is from Neftci et al. (§IV-B1); this particular formula, a fast-sigmoid derivative with sharpness λ = 5, is the example's own choice (Neftci et al. name the fast sigmoid but do not print its formula).

## Worked example (example.py → example.stdout.txt)

Synthetic, deterministic (numpy seed 20, fixed before the first run), numpy + stdlib only, runs in under 1 s. Four parts.

**Part 1 — LIF f–I curve** (Euler, dt = 0.1 ms, τ = 20 ms, threshold 1, reset 0, refractory 2 ms, 1 s simulated). Printed (input → simulated Hz / formula Hz): 0.9 → 0.0/0.0; 1.0 → 0.0/0.0; 1.1 → 20.0/20.0; 1.5 → 41.0/41.7; 2.0 → 63.0/63.0; 3.0 → 99.0/98.9; 5.0 → 154.0/154.7. Reading: threshold behaviour (no firing at or below I = 1), then a smooth, concave rise; small gaps are time-step discretisation.

**Part 2 — rate vs latency code** for x ∈ {0.2, 0.5, 0.8} in a 100 ms window (1 ms bins), rate code with maximum 100 Hz, 200 trials. Mean spikes 1.89 / 4.79 / 7.71; standard deviation of the decoded x 0.130 / 0.215 / 0.265; latency code: one spike at 79 / 50 / 20 ms (decoded exactly). Reading: the rate code needs several spikes and is still noisy; the latency code uses one spike but needs a shared time reference and is noiseless only in this toy.

**Part 3 — STDP window** (A₊ = 0.010, A₋ = 0.012, τ₊ = τ₋ = 10 ms; the 10 ms follows S&G's "order of 10 ms", the amplitudes are the example's own). Printed: −40 ms −0.0002; −20 −0.0016; −10 −0.0044; −5 −0.0073; +5 +0.0061; +10 +0.0037; +20 +0.0014; +40 +0.0002. 60 pairings at +10 ms → +0.2207; at −10 ms → −0.2649 (summing single pairs, i.e. assuming pairings are far apart).

**Part 4 — one-layer SNN trained with a surrogate gradient.** 40 input neurons, 60 time steps of 1 ms, 2 output LIF neurons (Neftci's discrete equations, τ_syn = 5 ms → α = e^{−1/5}, τ_mem = 10 ms → β = e^{−1/10}). Two classes, each a fixed random template where every input fires once at a time in 5–45 ms; each sample jitters every spike by up to ±2 ms and drops each input with probability 0.1. 200 training and 200 test samples. Output = spike count of each output neuron; prediction = the neuron with more spikes (ties count as wrong); loss = softmax cross-entropy on the counts; full-batch gradient descent for 40 epochs; the reset is left out of the derivative (as SuperSpike does, claim 33), which makes the gradient of a count equal to Σ_n σ′(U_k[n] − 1)·(doubly filtered input trace).
Printed:
- mean input spikes per sample: class 0 36.0, class 1 36.1 (so spike counts alone cannot separate the classes; timing must).
- before training: test accuracy 0.340 (ties 0.320), mean output spikes 11.61.
- learning rate 0.005: epoch 0 loss 0.8051, train acc 0.370 (ties 0.240); epoch 10 0.3467, 0.665 (0.255); epoch 20 0.0692, 1.000 (0.000); epoch 40 0.0358, 1.000 (0.000).
- membrane values exactly at threshold over all training passes: 0 — so the true derivative of the step was zero at every recorded point and plain gradient descent would not move the weights.
- after training: test accuracy 0.995 (ties 0.005); class 0 test samples: out0 4.36, out1 0.74 spikes; class 1: out0 1.73, out1 5.18.
- same run with learning rate 0.05: test accuracy 0.500 (ties 0.500), mean output spikes 1.98.

**Design change the article must disclose:** the first version of the script used learning rate 0.05; it ended with the output neurons almost silent and 0.500 test accuracy. After seeing that, the author also tried 0.002, 0.005 and 0.01 on the side and chose 0.005, and changed the script so it now prints both the 0.005 run and the original 0.05 run (the 0.05 line above). The side runs at 0.002 and 0.01 are not printed and must not be quoted. The article should say plainly: "the learning rate was lowered after a first run at 0.05 failed; the script prints both."

**Interpretation allowed:** a tiny, synthetic illustration that (a) the true gradient is zero everywhere it was evaluated, (b) a surrogate gradient nonetheless trains the network, (c) timing alone can carry the class, and (d) too large a step can silence spiking units (a toy failure; do not generalise). Not evidence about SNN accuracy on real data.

## Exercises (≥4, with full answers)

1. **Understanding.** Why does ordinary backpropagation not change the weights of a network of threshold-spiking LIF neurons, and what does a surrogate gradient change? *Answer:* the output S = Θ(U − ϑ) is flat except at U = ϑ, so ∂S/∂U is 0 almost everywhere (undefined at the threshold) and every chain-rule product through a spike is 0 (claim 25; Part 4 found 0 membrane values exactly at threshold). A surrogate keeps the forward spikes but uses a smooth σ′(U − ϑ) in the backward pass, which is largest near the threshold, so weights that would move U towards or away from the threshold get credit (claims 27–30).
2. **Hand calculation (f–I).** With τ = 20 ms, t_ref = 2 ms, threshold 1, reset 0, compute the firing rate for I = 2. *Answer:* climb time = 20·ln(2/1) = 13.86 ms; period = 15.86 ms; rate = 1000/15.86 = 63.0 Hz (printed 63.0 simulated and formula). For I = 1 the voltage approaches 1 but never reaches it → 0 Hz.
3. **Hand calculation (STDP).** With A₊ = 0.010, τ₊ = 10 ms, what is Δw for one pre-before-post pair 10 ms apart, and for 60 such pairings? *Answer:* 0.010·e^{−1} = 0.00368 (printed +0.0037); 60 × 0.003679 = 0.2207 (printed). With A₋ = 0.012 the −10 ms case gives −0.2649; depression wins at equal gaps because A₋ > A₊ in this toy.
4. **Evidence judgment (rate code noise).** In Part 2 at x = 0.5 the spike probability per 1 ms bin is 0.05 over 100 bins. Predict the decode standard deviation. *Answer:* count ~ Binomial(100, 0.05): sd = √(100·0.05·0.95) = 2.18 spikes; decoded x = count/10, so sd ≈ 0.218; printed 0.215 from 200 trials. To halve it you would need four times as many spikes (longer window or higher rate) — the cost Neftci et al. describe (claim 10).
5. **Boundary/counterexample.** Maass shows one spiking neuron computes CD_n where sigmoidal nets need many units. Does this mean SNNs are more accurate classifiers in practice? *Answer:* No. The results are about circuit size for specific functions under idealised timing (claims 13–16), not about learning from data. Neftci et al. state that trainability was the main obstacle (claim 36), and Part 4's 0.05 run shows a network that can represent the task can still fail to learn it.
6. **Transfer/method choice.** You must train an SNN on a long sequence on hardware with tight memory. BPTT or a forward method? *Answer:* BPTT stores all states, O(NT) per layer (claim 31) — memory grows with sequence length, and Neftci et al. report GPU-memory limits (claim 32). Forward methods with eligibility traces (SuperSpike, DCLL) keep memory independent of T (O(N²) or O(N) after simplifications) and use local quantities, at the cost of approximations (dropped reset term, random or local error signals) (claims 31, 33).

## Chinese terminology

| English | 中文 |
|---|---|
| spiking neural network (SNN) | 脉冲神经网络（SNN） |
| spike / action potential | 脉冲 / 动作电位 |
| spike train | 脉冲序列 |
| leaky integrate-and-fire (LIF) neuron | 泄漏积分发放（LIF）神经元 |
| membrane potential | 膜电位 |
| firing threshold | 发放阈值 |
| reset / resting potential | 复位 / 静息电位 |
| refractory period | 不应期 |
| synaptic current | 突触电流 |
| membrane / synaptic time constant | 膜时间常数 / 突触时间常数 |
| f–I curve | f–I 曲线（发放率—输入电流曲线） |
| rate coding / temporal coding / latency code | 发放率编码 / 时间编码 / 潜伏期编码 |
| postsynaptic potential (EPSP/IPSP) | 突触后电位（兴奋性/抑制性） |
| spike-timing-dependent plasticity (STDP) | 脉冲时序依赖可塑性（STDP） |
| long-term potentiation / depression (LTP/LTD) | 长时程增强 / 长时程抑制 |
| learning window | 学习窗 |
| surrogate gradient | 代理梯度 |
| Heaviside step function | 赫维赛德阶跃函数 |
| fast sigmoid | 快速 sigmoid |
| backpropagation through time (BPTT) | 时间反向传播（BPTT） |
| eligibility trace | 资格迹 |
| credit assignment (spatial/temporal) | 功劳分配（空间/时间） |
| three-factor learning rule | 三因子学习规则 |
| coincidence detection | 巧合检测 |
| synaptic delay | 突触延迟 |
| neuromorphic hardware | 神经形态硬件 |

("时间反向传播" and "突触延迟" match existing zh articles. "资格迹" matches the published eligibility-traces article's usage; check spelling there.)

## Outline of the six sections

1. **intuition** — Plain summary: an SNN neuron is a leaky bucket of charge that sends a brief all-or-nothing pulse when it overflows; information is in how many pulses and when. Contrast with `artificial-neuron` (a continuous output read as a rate). Maass's three generations in two sentences (claim 1). Name `neuromorphic-computing` inline as the hardware side.
2. **theory** — LIF (claims 3–8, eqs. 1–2), f–I formula (eq. 3), SNN = RNN (claim 9). Coding: rate vs temporal (claims 2, 10–12). Maass's power results, hedged as theory (13–16). STDP (18–24, eq. 4). Training problem and surrogate gradients (25–34, eq. 5), BPTT vs forward methods (31).
3. **implementation** — the four parts of the toy; quote the printed numbers above; disclose the learning-rate change; state the surrogate formula is the example's own.
4. **limitations** — trainability (36); surrogate bias and vanishing gradients (34); rate codes need many spikes (10); temporal codes need precise timing, SpikeProp's one-spike requirement (11); STDP windows vary by synapse type (22) and STDP alone has not been shown to be widely applicable (that last point is in the `neuromorphic-computing` survey — do NOT use it here unless the writer cites that source; prefer leaving it out); Maass's results are about circuit size, not learning; the toy is synthetic.
5. **exercises** — the six above.
6. **research** — local learning rules on chips (SuperSpike, DCLL, three-factor rules) (33, 35), timing-based gradients (11), open question of surrogate choice (29); siblings `neuromorphic-computing`, `reservoir-computing` as inline code. No post-2019 claims.

## Pitfalls for the writer

- Do not invent energy, chip or accuracy numbers. This article has none from sources; all energy/hardware numbers belong to `neuromorphic-computing`.
- Bi & Poo (1998) was not read. Mention only "as Sjöström and Gerstner report", e.g. that the Figure 1 window is redrawn after Bi and Poo and that hippocampal LTP/LTD windows are roughly equal.
- The fast-sigmoid formula in eq. 5 and the f–I formula in eq. 3 are the example's own derivations; say so.
- Maass's bounds are worst-case circuit-size results for specific Boolean/analog functions (CD_n, ED_n), not general claims that SNNs are "better". Keep "in this size sense".
- "Unprecedented performance" and "on par with LSTM" are Neftci et al.'s 2019 statements; attribute; give no benchmark numbers.
- The toy's 0.995 test accuracy is on synthetic data designed so timing separates the classes; the learning rate was chosen after a failed first run (disclose).
- Maass's Theorem 1 lower bound for sigmoidal nets is Ω(n^{1/2}) / Ω(n^{1/4}) (the PDF text layer shows "O", but the page image, checked, prints Ω). Use Ω.
- The STDP sign convention: x = t_post − t_pre; positive x (pre before post) potentiates.

## Checker corrections (independent Claude check, 2026-12-10)

- Claim 16 (Maass p. 1668), precise scope: Maass argues that target functions which sigmoidal nets of s units with the saturated-linear activation can approximate can also be approximated by O(s) type-B spiking neurons (via Leshno et al. 1993). That gives "at least as powerful"; "strictly more powerful" in this size sense follows only together with the CD_n/ED_n lower bounds. The article now states the two steps separately.
- Claim 6 (Neftci Eq. 1): Neftci et al. call R the input resistance (not "membrane resistance", as the generated prose had it).
- Claim 22 (S&G §6.1): the hippocampal finding is roughly equal LTP and LTD window widths, not a "symmetric" window; the generated prose's "roughly symmetric" was removed.
- Claim 35 (Neftci p. 14): Bellec et al. found that such networks "can perform" on par with LSTMs; the hedge is kept.
- Worked example disclosure: besides the failed first run at 0.05, the 0.005 value was picked after unprinted side runs (0.002, 0.01); the article now says the 0.005 result comes from a tuned setting.
