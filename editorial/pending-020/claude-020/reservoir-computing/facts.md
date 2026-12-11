# reservoir-computing — fact sheet (batch 020)

Research by a Claude subagent on 2026-12-06. Prose is to be written by Gemini (Neon) from this file only; an independent Claude agent checks it afterwards. Every fact below carries a locator into a source that was fetched and read. Use only these facts and keep every hedge.

## Scope

**This article answers:** what reservoir computing (RC) is: a recurrent network (the "reservoir") is generated at random and left fixed, and only a linear readout is trained, usually by (ridge) linear regression. It covers the two founding "brands", echo state networks (ESNs, Jaeger) and liquid state machines (LSMs, Maass, Natschläger and Markram); the echo state property and what the spectral radius does and does not guarantee; the readout and its ridge regularisation; short-term memory capacity; and the limits (random reservoirs are not optimal, global parameters must be tuned by hand per task).

**Not here (neighbours):**
- Published, link these: [Recurrent neural networks](/en/wiki/rnn/) (`/zh/wiki/rnn/`) — the general RNN update; [Backpropagation through time](/en/wiki/bptt/) and [Vanishing gradients](/en/wiki/vanishing-gradients/) / [Exploding gradients](/en/wiki/exploding-gradients/) — what RC avoids by not training the recurrent weights; [LSTM](/en/wiki/lstm/) — the gated alternative Jaeger names; [Ridge regression](/en/wiki/ridge-regression/) and [Linear regression](/en/wiki/linear-regression/) — the readout; [Eigenvalues](/en/wiki/eigenvalues/) — spectral radius; [Kernel trick](/en/wiki/kernel-trick/) — the survey compares the reservoir to a nonlinear expansion like a kernel; [Time-series forecasting](/en/wiki/time-series-forecasting/); [State-space models](/en/wiki/state-space-models/) (another fixed-dynamics-plus-readout family; do not claim any equivalence).
- Batch-020 siblings, write as inline code only: `spiking-neural-networks` (owns spiking/integrate-and-fire neuron models; LSMs use them), `neuromorphic-computing` (hardware), `hopfield-networks` (the other big class of RNNs: symmetric, energy-minimising, attractor-based; Lukoševičius & Jaeger put Hopfield nets and Boltzmann machines in that class, claim 16), `boltzmann-machines`.

## Kind, level, titles

- kind `concept`, level `intermediate`.
- en title: "Reservoir computing"
- zh title: "储层计算" (catalogue title; "储备池计算" is a common alternative, given as an alias)
- en description: "Echo state networks and liquid state machines: keep a random recurrent network fixed, train only a linear readout, and choose the spectral radius with care; tested on a synthetic NARMA-style series."
- zh description: "回声状态网络与液体状态机：随机生成并固定一个循环网络，只训练线性读出层，并谨慎选择谱半径；用一个合成的 NARMA 型序列做测试。"

## Sources (read 2026-12-06)

| ID | Work | URL for reference links |
|---|---|---|
| `jaeger-echo-state-2001-scoped-020` | H. Jaeger, "The 'echo state' approach to analysing and training recurrent neural networks", GMD Report 148 (2001), corrected version with erratum dated January 26, 2010, 47 pp. | https://www.ai.rug.nl/minds/uploads/EchoStatesTechRep.pdf |
| `lukosevicius-jaeger-rc-survey-2009-scoped-020` | M. Lukoševičius & H. Jaeger, "Reservoir computing approaches to recurrent neural network training", Computer Science Review (2009) — author preprint ("Preprint submitted to Computer Science Review", dated January 18, 2010), 32 pp. | https://www.ai.rug.nl/minds/uploads/2261_LukoseviciusJaeger09.pdf |
| `maass-lsm-2002-scoped-020` | W. Maass, T. Natschläger & H. Markram, "Real-time computing without stable states: A new framework for neural computation based on perturbations", Neural Computation 14:2531–2560 (2002) | https://igi-web.tugraz.at/PDF/130.pdf |

Page numbers: Jaeger = PDF page = printed page; survey = preprint page; Maass = printed journal page (PDF p. 1 = p. 2531).

**Not read (never cite; mention only as "cited by"):** Jaeger & Haas 2004 (Science) — the survey's source for its "three orders of magnitude" chaotic-prediction claim; Jaeger 2002 GMD Report 152 on short-term memory (downloaded, but the PDF's text layer is unreadable, so it was not read); Maass et al.'s appendices A–B (Theorems 1–2 and the circuit details); the published Computer Science Review version (volume and pages not verified); the origin of the NARMA benchmark (the survey mentions "a synthetic NARMA prediction task" once, p. 16, without defining it).

## Key claims

### The idea and its history
1. Jaeger's 2001 report introduces a constructive learning algorithm for recurrent neural networks that modifies only the weights to the output units. [jaeger-echo-state-2001-scoped-020 p. 3, abstract]
2. Under certain conditions the state x(n) of an RNN is a function of the input history, x(n) = E(u(n), u(n−1), …); Jaeger describes this state metaphorically as an "echo" of the input history. [jaeger p. 4, §1]
3. Training is a linear regression: run the fixed network on the training input, discard an initial transient (100 steps in his first example), collect the states, and compute the output weights offline; no iterative gradient-descent procedure is needed. [jaeger pp. 12–13, §3.1–3.2]
4. Jaeger writes that the network should provide a rich "reservoir" of dynamics that is "tapped" by the output weights; his first example network had 100 units, 5 % random sparse connectivity, weights 0 and ±0.4, globally scaled to |λmax| ≈ 0.88. [jaeger pp. 12–13, §3.1]
5. In that example (output 1/2 sin⁷ of a sinusoidal input) he reports training MSE ≈ 3.3 × 10⁻¹⁵ and test MSE ≈ 3.7 × 10⁻¹⁵. [jaeger p. 12, §3.1]
6. Lukoševičius & Jaeger write that in 2001 this approach was proposed independently by Maass (liquid state machines) and by Jaeger (echo state networks), and that it is now increasingly called reservoir computing; the reservoir is created randomly and stays unchanged, and the output is a linear combination of reservoir signals obtained by linear regression. [lukosevicius-jaeger-rc-survey-2009-scoped-020 pp. 2–3, §1]
7. Maass, Natschläger & Markram (2002) state that similar ideas were discovered independently by Jaeger (2001) for artificial neural networks; Jaeger's report in turn says the basic idea was independently found for biologically motivated, continuous-time spiking networks. [maass-lsm-2002-scoped-020 p. 2533, §1; jaeger p. 36, §7]
8. The survey lists problems of gradient-based RNN training that RC sidesteps: bifurcations during learning can make gradients ill-defined, updates are expensive (so networks stay small), long-range dependencies are hard because gradient information dissolves exponentially over time, and advanced algorithms need skill to tune. Jaeger's discussion names similar problems (local optima, slow convergence, bifurcations, vanishing or exploding gradients). [lukosevicius-jaeger p. 2, §1; jaeger p. 36, §7]

### Echo state networks: update, echo state property, spectral radius
9. ESN state update (no output feedback): x(n) = f(W_in u(n) + W x(n−1)), with f usually tanh applied element-wise; the readout is usually linear, y(n) = W_out [u(n); x(n)], often with the identity as output function. [lukosevicius-jaeger p. 6, Eq. 5, §2.4; p. 7, Eq. 8, §3.1] (Jaeger's report uses the same form with optional output feedback, p. 5, Eq. 1.)
10. Jaeger's Definition 1: under compactness conditions and without output feedback, the network has echo states if its state is uniquely determined by any left-infinite input sequence. [jaeger p. 6, Def. 1] The survey's plain reading: the effect of a previous state and input on a future state should vanish gradually as time passes, not persist or be amplified. [lukosevicius-jaeger p. 11, §5.1]
11. The 2010 corrected version of the report flags that one part of the original Definition 3 (the "state contracting" property) was flawed and gives a corrected "uniformly state contracting" definition in an erratum appendix. [jaeger p. 1 footnote; p. 42, Appendix E]
12. Jaeger's Proposition 3 for tanh networks: (a) if the largest singular value of W is below 1, the network has echo states for all inputs; (b) if the spectral radius |λmax| of W is above 1, the null state is asymptotically unstable and there are no echo states for any input set containing 0 (with admissible states [−1, 1]^N). [jaeger p. 8, Prop. 3]
13. Jaeger notes that |λmax| ≤ σmax for every square matrix, so scaling a fixed matrix by α gives a range between 1/σmax (echo states certain) and 1/|λmax| (echo states certainly absent for zero input); in his experience echo states appear even when α is only marginally below the upper end, so condition (a) is "very restrictive". [jaeger pp. 8–9, §2]
14. Jaeger also shows that |λmax| > 1 does not always exclude echo states: a one-unit network with weight 2 is not echo-state when the input set contains 0, but becomes one if inputs are restricted to sufficiently large values such as [3, 4]. [jaeger p. 9, §2]
15. As a practical heuristic Jaeger reports that, in all his experiments so far, every standard sigmoid network with |λmax| < 1 had echo states. [jaeger p. 13, §3.2]
16. Lukoševičius & Jaeger call it a misconception, expressed in many RC publications, that ρ(W) < 1 is necessary and sufficient for the echo state property: the property is violated if ρ(W) > 1 for tanh units and zero input, can hold with ρ(W) > 1 for non-zero input (including bias), and may in principle be lost with ρ(W) < 1, though this is hard to construct and does not happen in practice. [lukosevicius-jaeger p. 11, §5.1] (The same survey, p. 2, separates RNNs into energy-minimising symmetric networks — Hopfield networks, Boltzmann machines — and deterministic directed networks used as nonlinear filters; RC belongs to the second class.)
17. Rule of thumb, attributed in the survey to Jaeger's report: ρ(W) should be close to 1 for tasks that need long memory and smaller where too long a memory is harmful; larger ρ(W) also pushes units into the more nonlinear region of tanh, as does larger input scaling. [lukosevicius-jaeger p. 11, §5.1]
18. The classic recipe: a big (tens to thousands of units), sparse (several to 20 % of connections) and randomly connected reservoir with weights drawn from a uniform distribution symmetric around zero; input scaling (and an optional input shift) controls how nonlinear the units behave. [lukosevicius-jaeger pp. 10–11, §5.1]
19. In practice the echo state property is usually not measured; only ρ(W) is set below 1 or tuned for final performance. [lukosevicius-jaeger p. 14, §6.1]

### Readout and memory
20. The readout is trained by solving W_out X = Y_target in the least-squares sense, e.g. with the pseudoinverse or the normal equations, after discarding initial-transient states; ridge (Tikhonov) regularisation W_out = Y_target Xᵀ (X Xᵀ + α² I)⁻¹ improves numerical stability, shrinks the output weights, mitigates sensitivity to noise and overfitting, and the authors call it "highly recommendable". [lukosevicius-jaeger pp. 20–21, §8.1.1, Eqs. 12–16]
21. The survey's standard error measure is the normalised root-mean-square error (NRMSE): the root of mean squared error divided by the target variance. [lukosevicius-jaeger p. 4, Eq. 1]
22. A measure of short-term memory capacity evaluates how well the input u(n) can be reconstructed by the reservoir after various delays k. [lukosevicius-jaeger p. 14, §6.1] Jaeger's 2001 report previews that, for i.i.d. input, the memory capacity of an ESN is bounded by the number of units (results "to be reported in subsequent publications"). [jaeger p. 37, §7]
23. The "edge of chaos" — operating at the border between chaotic and non-chaotic dynamics — is often claimed to give high computational power, but the survey says this is "not undisputed" and does not universally make a reservoir optimal. [lukosevicius-jaeger p. 15, §6.1]

### Liquid state machines
24. An LSM consists of a "liquid filter" that maps the input function u(·) to a liquid state x^M(t), and a memoryless readout map that turns the current liquid state into the output y(t); the readout is chosen per task, and several readouts can extract different information in parallel from the same circuit. [maass-lsm-2002-scoped-020 pp. 2533, 2535, §§1, 3, Fig. 1]
25. Maass et al. argue that stable internal states (attractors) are not needed: readouts can turn high-dimensional transient states into stable outputs. They contrast this with attractor networks, which need many attractors to store information about past inputs (their example: 1024 attractors for 10 bits) and time to converge. [maass p. 2531, abstract; pp. 2532–2533, §1]
26. Two macroscopic properties are proposed as conditions for powerful real-time computing: a separation property (different input streams lead to different state trajectories) and an approximation property (the readout can map states to targets). [maass p. 2534, §2]
27. Under idealised conditions, a theorem (their appendix, not read here) gives LSMs universal power to approximate any time-invariant filter with fading memory; fading memory means the current output depends, up to small error, only on the input over a finite recent window. [maass pp. 2536–2537, §4 and footnote 4]
28. In their simulations the liquid was a generic recurrent circuit of integrate-and-fire neurons (one "column" of 135 neurons in the main experiments); the distance between liquid states for two input spike trains grew roughly in proportion to the input distance after the first 30 ms, without chaotic effects. [maass pp. 2539, 2542, §§5–6, Fig. 2]
29. Adding more connections inside one column (their λ = 8) increased separation in a "quasi-chaotic" way that also increased sensitivity to noise, whereas recruiting additional columns increased separation in a desirable way. [maass pp. 2546–2547, §7]
30. The survey adds that LSMs use spiking integrate-and-fire neurons and dynamic synapses (the reservoir is called the "liquid"), are harder to set up and tune and more expensive to simulate than ESN-style units, and so are less widespread in engineering. [lukosevicius-jaeger p. 7, §3.2]

### Results, limits, open problems
31. Jaeger's Mackey–Glass experiment (τ = 17, a mildly chaotic delay system) used a 400-unit network and reports 84-step prediction NRMSE ≈ 0.00028 when trained on 3,000 steps and ≈ 0.00012 on 21,000 steps; he judges this "about two orders of magnitude better" than previous attempts he compares with. [jaeger p. 28, §6; p. 35]
32. For the wilder τ = 30 case, inserting noise during training was "crucial" for stability, and he observed a stability–precision trade-off (more noise, more stable, less precise). [jaeger p. 33, §6]
33. A handful of global parameters (reservoir scaling, input scaling, feedback scaling, time constant, leak rate) were optimised by hand in about one hour; Jaeger stresses that a rough optimisation of these is "crucial and task-specific". [jaeger pp. 33–34, §6]
34. Jaeger's open questions (2001): when trained networks are stable, how to relax the too-restrictive sufficient condition, which task features set the optimal global parameters, how best to prepare the raw reservoir, and what the representational limits are. [jaeger p. 38, §7]
35. The survey (2009) says RC outperformed fully trained RNNs "in many (though not all) tasks"; it credits RC with large gains on benchmarks such as chaotic prediction and channel equalisation, citing Jaeger & Haas 2004 (not read here). It also says a randomly created reservoir is unlikely to be optimal and that, by the no-free-lunch principle, no single type of reservoir can be best for all problems. [lukosevicius-jaeger pp. 3, 10, 24–25, §§1, 4, 9]
36. Because output weights of different outputs are independent, new outputs can be added to a reservoir without disturbing earlier ones, which the survey presents as avoiding catastrophic interference. [lukosevicius-jaeger p. 3, §1]

## Equations (identical in en and zh)

$$
\mathbf{x}(n) = \tanh\!\left(\mathbf{W}_{\text{in}}\,u(n) + \mathbf{W}\,\mathbf{x}(n-1) + \mathbf{b}\right), \qquad \hat{y}(n) = \mathbf{w}_{\text{out}}^{\top}\,[1;\,u(n);\,\mathbf{x}(n)]
$$

Symbols: x(n) reservoir state (N units), u(n) input, W fixed random recurrent matrix, W_in fixed random input weights, b fixed random bias, w_out the only trained weights. Plain reading: the fixed network mixes the new input into its state; the prediction is a weighted sum of the state. [survey Eqs. 5, 8; bias as in the example code]

$$
\rho(\mathbf{W}) = \max_i |\lambda_i(\mathbf{W})|, \qquad \mathbf{W} \leftarrow \frac{\rho_{\text{target}}}{\rho(\mathbf{W})}\,\mathbf{W}
$$

Plain reading: the spectral radius is the largest eigenvalue magnitude; rescaling the random matrix sets it to the chosen value. A heuristic, not a guarantee (claims 12–16).

$$
\mathbf{w}_{\text{out}} = \left(\mathbf{F}^{\top}\mathbf{F} + \lambda \mathbf{I}\right)^{-1}\mathbf{F}^{\top}\mathbf{y}, \qquad \text{NRMSE} = \sqrt{\frac{\operatorname{mean}\big((y-\hat{y})^2\big)}{\operatorname{var}(y)}}
$$

F = matrix whose rows are [1, u(n), x(n)] for the training steps, y = training targets, λ ≥ 0 ridge strength. Plain reading: ridge regression on the collected states; NRMSE 1 means no better than predicting the mean. (The survey writes the same ridge solution in transposed form with α², Eq. 16.)

$$
\mathrm{MC} = \sum_{k=1}^{K} \operatorname{corr}^2\!\big(u(n-k),\, \hat{u}_k(n)\big)
$$

Plain reading: train one readout per delay k to recall the input k steps ago and add up how well each works (squared correlation). **This exact formula is the example's operationalisation**; the sources read only describe memory capacity in words (claim 22). Present it as "the example measures…", not as Jaeger's definition.

## Worked example (example.py → example.stdout.txt)

Synthetic, original, numpy only, deterministic; about 1.4 s CPU, identical output with 1, 2 and 4 BLAS threads. **Disclose:** a NARMA-style 10th-order system defined in the code, y(n+1) = 0.3 y(n) + 0.05 y(n) Σ_{i=0}^{9} y(n−i) + 1.5 u(n−9) u(n) + 0.1 with u uniform on [0, 0.5] (the formula is the example's own; do not attribute it). Task: at step n predict y(n+1) from inputs up to u(n). 200 washout steps, 2,000 train, 1,000 test. Reservoir: N = 200 tanh units, 10 % random connections with uniform weights in [−1, 1], rescaled to the spectral radius ρ; input weights uniform in [−0.5, 0.5]; bias uniform in [−0.2, 0.2]; readout on [1, u(n), x(n)] by ridge regression with λ = 1e-6. Baseline: a linear model (ridge) on the last 10 or 30 inputs. Seeds (data seed 1, reservoir seeds 0–2, others 3 and 7) were fixed before the first run. **After seeing the first output the researcher (a) fixed an off-by-one so the target really is y(n+1), (b) added the 250-step short-training ridge rows because the full-length rows showed no benefit from ridge, (c) replaced ρ = 3.0 by 1.1 in the fading-memory test and printed tiny distances as "<1e-12" because those digits changed with the BLAS thread count.** Say in the article that these changes were made after seeing results.

Numbers to quote (all from example.stdout.txt):
- Test target variance 0.01291.
- Baselines: mean predictor NRMSE 1.000; linear model on last 10 inputs 0.586; on last 30 inputs 0.371.
- ESN test NRMSE by ρ (mean, min, max over 3 reservoirs): 0.10 → 0.809; 0.50 → 0.443 (0.433–0.458); 0.80 → 0.191 (0.169–0.207); 0.90 → 0.192 (0.165–0.212); 0.95 → 0.202; 1.00 → 0.216 (0.180–0.249); 1.10 → 0.264; 1.30 → 0.449 (0.381–0.486).
- Ridge, ρ = 0.9, 2,000 training steps: λ = 0 test 0.200 (|w| 99.8), 1e-6 test 0.199, 1e-4 0.217, 1e-2 0.359, 1 0.449 (|w| 1.2). With 250 training steps: λ = 0 train 0.056 / test 0.380 (|w| 175.1); λ = 1e-6 train 0.072 / test 0.295 (|w| 77.4); 1e-4 test 0.353; 1e-2 test 0.482; 1 test 0.669.
- Fading memory (same input, two random start states, distance between states): ρ = 0.9: 9.99e-01 after 10 steps, 1.02e-04 after 50, <1e-12 after 300; zero input and no bias: <1e-12. ρ = 1.1: 2.80e+00, 8.02e-02, 1.17e-07 with input; zero input: 4.61e+00. ρ = 1.3: 8.25e+00, 6.29e+00, 5.41e+00 with input; zero input 1.12e+01.
- Memory capacity (i.i.d. input in [−0.5, 0.5], input scaling 0.1, delays 1–60, bound N = 200): ρ = 0.50 → MC 12.5 (MC_k at k = 1, 10, 20, 40: 1.00, 0.99, 0.00, 0.00); ρ = 0.90 → 30.0 (1.00, 1.00, 0.99, 0.01); ρ = 0.99 → 34.1 (1.00, 1.00, 0.99, 0.16).

Reading (hedged): in this toy the reservoir beats both linear baselines, with a broad optimum around ρ = 0.8–0.95 and clear degradation at small ρ (too little memory) and at ρ ≥ 1.1. Reservoir-to-reservoir spread at one ρ (e.g. 0.165–0.212 at 0.9) is comparable to the differences between neighbouring ρ values, so the "best ρ" is not sharply determined. Ridge matters when training data are short relative to the 202 readout features (test 0.380 → 0.295 with λ = 1e-6), and too much ridge underfits. The fading-memory test illustrates claims 12, 14 and 16: at ρ = 1.1 with zero input two start states stay apart (no echo states for zero input), yet with the actual non-zero input they converge (1.17e-07 after 300 steps); at ρ = 1.3 they had not converged within 300 steps. Memory capacity grows with ρ but stays far below the bound N = 200 (claim 22), and only for the example's chosen input scaling and bias. One synthetic task, three reservoirs: do not generalise.

## Exercises (with answers)

1. **Understanding.** In an echo state network, which weights are trained and which stay fixed? Why does this turn training into a linear problem?
   *Answer:* W, W_in (and bias) are generated randomly and stay fixed; only the readout weights are trained. Once the states x(n) have been collected by running the fixed network, the output is a linear function of them, so finding the weights is linear (ridge) regression with a closed-form solution and no gradient descent through time (claims 3, 6, 20).

2. **Hand calculation.** A reservoir matrix has eigenvalues 0.6, −1.2 and 0.5 ± 0.5i. What is its spectral radius, and by what factor must it be multiplied to give ρ = 0.9? Is the scaled matrix guaranteed to have the echo state property?
   *Answer:* |0.5 ± 0.5i| = √0.5 ≈ 0.707, so ρ = max(0.6, 1.2, 0.707) = 1.2. Factor 0.9/1.2 = 0.75. No guarantee: ρ < 1 is a heuristic that almost always works in practice; the rigorous sufficient condition in Jaeger's report is that the largest singular value is below 1, and σmax ≥ ρ (claims 12, 13, 15, 16).

3. **Boundary / counterexample.** Someone says "ρ > 1 means no echo state property". Use the example output and the sources to qualify this.
   *Answer:* For tanh units and zero input, ρ > 1 does rule out echo states (Prop. 3b). With non-zero input it can still hold: Jaeger's one-unit example with input in [3, 4], and the survey's statement (claims 14, 16). In the example at ρ = 1.1, two start states stay 4.61 apart with zero input but converge to 1.17e-07 with the actual input; at ρ = 1.3 they had not converged after 300 steps. So the property depends on the input as well as on W.

4. **Transfer / method choice.** You have 300 time steps of a noisy sensor and want next-step predictions. Compare a 1,000-unit ESN with unregularised least squares, a small ESN with ridge, and a linear model on lagged inputs.
   *Answer:* 1,000 readout features with 300 samples is underdetermined: least squares will fit noise (in the example, 250 samples and 202 features gave train 0.056 but test 0.380). A smaller reservoir with ridge (λ chosen on held-out data) is safer (claim 20). A linear lag model is a cheap baseline that must be reported (0.586 and 0.371 in the toy). Global parameters (ρ, input scaling, ridge) are task-specific and need validation (claims 17, 33); compare on held-out data, ideally several reservoirs.

5. **(Optional) Evidence judgment.** A paper reports one ESN run beating an LSTM on one dataset. What is missing?
   *Answer:* Several random reservoirs (spread was 0.165–0.212 at one ρ in the toy), how ρ, input scaling and ridge were chosen and on which data, equal tuning effort for the baseline, and more than one task; the survey itself says RC beats fully trained RNNs in many but not all tasks (claim 35).

## Chinese terminology

| English | Chinese |
|---|---|
| reservoir computing | 储层计算（又称储备池计算） |
| reservoir | 储层 |
| echo state network (ESN) | 回声状态网络（ESN） |
| echo state property | 回声状态性质 |
| liquid state machine (LSM) | 液体状态机（LSM） |
| liquid / liquid state | 液体 / 液体状态 |
| readout | 读出层 / 读出 |
| output weights | 输出权重 |
| spectral radius | 谱半径 |
| largest singular value | 最大奇异值 |
| eigenvalue | 特征值 |
| ridge (Tikhonov) regularisation | 岭（Tikhonov）正则化 |
| pseudoinverse | 伪逆 |
| washout / initial transient | 预热段 / 初始暂态 |
| fading memory | 衰退记忆 |
| short-term memory capacity | 短期记忆容量 |
| separation property / approximation property | 分离性质 / 逼近性质 |
| integrate-and-fire neuron | 积分发放神经元 |
| spike train | 脉冲序列 |
| edge of chaos | 混沌边缘 |
| leaky integrator neuron | 泄漏积分神经元 |
| normalised root-mean-square error (NRMSE) | 归一化均方根误差（NRMSE） |
| Mackey–Glass system | Mackey–Glass 系统 |
| catastrophic interference | 灾难性干扰 |
| bifurcation | 分岔 |

## Outline of the six sections

1. **intuition** — Plain 2–3 sentence summary: a reservoir is a big random recurrent network that is never trained; feeding a signal into it makes its units "echo" the recent input history in many different nonlinear ways; only a linear readout on top is trained, by ordinary (ridge) regression. Analogy: Maass et al.'s ripples on a liquid (claim 25). Link [RNN](/en/wiki/rnn/), [BPTT](/en/wiki/bptt/) as what is avoided, [ridge regression](/en/wiki/ridge-regression/).
2. **theory** — ESN equations (claim 9, Eq. 1); training as regression (3, 20, Eq. 3); echo state property (10–11); spectral radius: Prop. 3 and the scaling range (12–15), the misconception (16), memory vs nonlinearity rule of thumb (17), recipe (18); memory capacity (22, Eq. 4 as the example's measure); LSM: liquid filter + readout, SP and AP, fading memory, no attractors needed (24–30). History in brief (1, 6, 7).
3. **implementation** — the example with all disclosures (including post-hoc changes), the tables, the reading.
4. **limitations** — random reservoirs not optimal, no-free-lunch (35); hand-tuned task-specific global parameters (33); stability and noise in generative use (32); ESP not usually measured (19); edge-of-chaos disputed (23); toy limits; early results are the authors' own comparisons (31).
5. **exercises** — the four (or five) above.
6. **research** — open questions from 2001 (34); survey's taxonomy of generic/unsupervised/supervised reservoir design (35); LSM line toward `spiking-neural-networks` and `neuromorphic-computing`; contrast with attractor networks, `hopfield-networks` (16, 25); [state-space models](/en/wiki/state-space-models/) and [LSTM](/en/wiki/lstm/) as trained alternatives (no performance claims).

## Pitfalls for the writer

- Never write that ρ < 1 is necessary and sufficient for the echo state property (claim 16 says this is a misconception). It is a heuristic. The rigorous sufficient condition in the report is σmax < 1.
- The memory-capacity formula is the example's operationalisation; the "bounded by N" result is Jaeger's 2001 preview of later work, for i.i.d. input (claim 22). Do not cite Jaeger 2002 (not read).
- Jaeger & Haas 2004 (Science) was not read: do not quote its numbers; the "three orders of magnitude" is the survey's claim citing it.
- The Mackey–Glass comparisons (claim 31) are Jaeger's own, against the previous results he chose, in 2001; keep "he reports".
- LSM universality is "under idealised conditions" and rests on a theorem in an appendix not read here; do not state it as a practical guarantee.
- The NARMA formula in the example is the example's; do not attribute NARMA to anyone.
- "In 2001 … proposed independently" is the survey's wording; the Maass et al. paper read is dated 2002.
- Keep the post-hoc changes to the example visible in the article text.

## Checker corrections (independent check, 2026-12-10)

- Claim 26: Maass et al. (p. 2534) present the separation and approximation properties as emerging from their theoretical analysis and simulations "as necessary and sufficient conditions" for powerful real-time computing on perturbations; the article now says so with that attribution.
- Outline item 1 (analogy): the word "ripples" is the survey's description of the LSM metaphor (survey p. 7); Maass et al. themselves describe perturbations of a liquid by disturbances such as pebbles dropped into it (p. 2533). The "echo" metaphor is Jaeger's (p. 4). The article attributes each picture to its own source.
- Neighbours note on the kernel trick: the survey compares the reservoir with the expansion functions of kernel methods (pp. 5, 7) but states that it does not exploit the kernel trick (p. 5); the article says this instead of "akin to the kernel trick".
- Claim 33: the hand optimisation of about one hour was done for the τ = 30 Mackey–Glass task and then reused for τ = 17 (pp. 33–34).
