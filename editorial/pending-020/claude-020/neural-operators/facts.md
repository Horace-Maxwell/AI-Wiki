# neural-operators — fact sheet (batch 020)

Research by a Claude subagent on 2026-12-06. Prose is to be written by Gemini (Neon) from this file only; an independent Claude agent checks it afterwards. Every fact carries a locator into a source actually fetched and read (arXiv PDFs, text extracted with pdftotext; locators are PDF page numbers, which equal the printed page numbers in these PDFs). Nothing here is dated after 2026-09-04. Every accuracy or speed number is the authors' own, in their own settings (data, resolution, hardware), and must be quoted with those settings.

## Scope

**This article answers:** what a neural operator is — a model that learns a map between *function spaces* (for example from a PDE's coefficient or forcing function to its solution function) from many input–output pairs, so one trained model serves a whole family of problem instances; the two landmark designs, DeepONet (Lu, Jin & Karniadakis: branch net for the input function sampled at fixed sensors, trunk net for the query location) and the Fourier neural operator (Li et al.: lift, a stack of layers that each add a pointwise linear map to a convolution done by multiplying a truncated set of Fourier modes, project); the general framework and the precise definition of "discretization invariance" given by Kovachki et al.; what the published speed and accuracy numbers mean and under which settings; limitations (training data comes from expensive solvers, uniform grids for the FFT, no guarantees outside the training distribution).

**Neighbouring topics (catalogue IDs):**
- Published, link these: `fourier-transform` (DFT/FFT basics, do not re-teach), `convolution` (the convolution theorem behind FNO), `universal-approximation` (DeepONet's motivation is an operator analogue of it), `differential-equations` (PDE background), `multilayer-perceptron` (branch/trunk sub-networks), `graph-neural-networks` (Kovachki et al.'s graph neural operator uses them; one clause), `transformer` (Kovachki et al. show transformers as a special case; one clause, attributed), `mcmc` (FNO's Bayesian inverse problem used function-space MCMC; one clause), `weather-forecasting` and `climate-ai` (application context only: do not claim those articles' models are neural operators unless their text says so; one clause at most), `linear-regression` (the toy fits each Fourier weight by least squares), `finite-differences` (one clause: classical solvers discretise the domain).
- Batch-020 sibling, prerequisite, write as inline code only: `physics-informed-networks` (a PINN represents one solution of one known PDE; Li et al. and Kovachki et al. contrast it with operator learning). Say "See also `physics-informed-networks`."

## Kind and level

- kind: `concept`
- level: `advanced`

## Proposed titles and descriptions

- en title: "Neural operators: learning maps between functions"
- zh title: "神经算子：学习函数到函数的映射"
- en description: "How DeepONet and the Fourier neural operator learn the solution map of a whole family of differential equations from examples, what Kovachki et al. mean by discretization invariance, what the published speed-ups do and do not show, and a runnable toy in which one linear Fourier layer learns a 1-D Poisson solver and is evaluated on finer grids."
- zh description: "DeepONet 与傅里叶神经算子如何从样例中学习一整族微分方程的解映射，Kovachki 等人所说的离散化不变性是什么意思，已发表的加速数字能说明什么、不能说明什么；附一个可运行的玩具：单个线性傅里叶层学习一维泊松求解器，并在更细的网格上评估。"

## Sources (all fetched and read 2026-12-06)

| ID | What | URL (use for reference links) |
|---|---|---|
| `lu-deeponet-2019-scoped-020` | Lu Lu, Pengzhan Jin, George Em Karniadakis, "DeepONet: Learning nonlinear operators for identifying differential equations based on the universal approximation theorem of operators", arXiv:1910.03193v3 (15 Apr 2020; v1 Oct 2019), 22 pages. Read abstract, §1–3 (pp. 1–6), §4 opening and §4.1 (pp. 6–9), §5 Conclusion (pp. 15–16). §4.2–4.3 (pendulum, PDE examples, convergence figures) and appendices not read beyond captions. | https://arxiv.org/abs/1910.03193 |
| `li-fourier-neural-operator-2020-scoped-020` | Zongyi Li, Nikola Kovachki, Kamyar Azizzadenesheli, Burigede Liu, Kaushik Bhattacharya, Andrew Stuart, Anima Anandkumar, "Fourier Neural Operator for Parametric Partial Differential Equations", ICLR 2021, arXiv:2010.08895v3 (17 May 2021), 16 pages. Read main text pp. 1–9 in full and Appendix Table 3 (p. 15). Other appendices not read. | https://arxiv.org/abs/2010.08895 |
| `kovachki-neural-operator-2023-scoped-020` | Nikola Kovachki, Zongyi Li, Burigede Liu, Kamyar Azizzadenesheli, Kaushik Bhattacharya, Andrew Stuart, Anima Anandkumar, "Neural Operator: Learning Maps Between Function Spaces With Applications to PDEs", *Journal of Machine Learning Research*. The JMLR web page lists it as 24(89):1–97, 2023; the arXiv v6 PDF (arXiv:2108.08481v6, 2 May 2024) that was read prints "JMLR 23 (2022) 1-97, published 12/22" in its header. Read pp. 1–9 (abstract, §1, §2 incl. Definitions 1–4), p. 36 (§7.1 Poisson), pp. 45–46 (§7.4 comparison), pp. 57–59 (§10 conclusions and future directions). The approximation theorems (§8–9), the architecture section §3–4 in detail, §5 and most experiments not read. | https://arxiv.org/abs/2108.08481 |

**Bibliographic note:** DeepONet was later published in *Nature Machine Intelligence* 3 (2021) 218–229 (Crossref metadata only; journal text NOT read). Cite the arXiv version for content.

**Not read (do not cite as read):** Chen & Chen (1995) operator approximation theorem (only as restated in Lu et al.); the graph neural operator paper (Li et al. 2020b); DeepXDE; the Nature Machine Intelligence version of DeepONet; any later neural-operator variant, weather model or benchmark suite.

## Key claims

### Why learn operators
1. Li et al.: classical neural networks map between finite-dimensional spaces, so a network trained on a grid gives solutions tied to that discretisation; neural operators instead learn mappings between function spaces and, for PDEs, learn the map from the functional parameter to the solution, i.e. a whole family of PDEs, whereas classical solvers solve one instance at a time. [FNO abstract p. 1; p. 2]
2. Li et al. call PINN-type approaches "Neural-FEM": they model one specific instance, need a new optimisation for every new coefficient, and require the PDE to be known; a neural operator needs only data and gives a new solution with one forward pass. [FNO p. 2] — authors' characterisation.
3. Kovachki et al. add that pointwise networks as used in PINNs can be evaluated anywhere, but they represent the solution of one instance and do not learn the input-to-solution map. [KOV p. 5]
4. The learning problem: from pairs (a_j, u_j = G†(a_j)), a_j drawn i.i.d. from a distribution μ on input functions (outputs possibly noisy), find parameters θ so that G_θ ≈ G†, by minimising an expected cost over a ~ μ; existence of minimisers in infinite dimensions is described as an open problem. [FNO p. 3]
5. The data are known only at points: the n-point discretisation D_j of the domain may differ between samples, and a discretisation-invariant model can output u(x) at any x, not only at grid points. [FNO p. 4]

### DeepONet (Lu, Jin & Karniadakis)
6. Lu et al. start from a less-known result due to Chen & Chen: a network with a single hidden layer can approximate any nonlinear continuous operator; they stress that the theorem bounds only the approximation error for a large enough network, not optimisation or generalisation error. [DON abstract p. 1; pp. 2–3]
7. Notation: an operator G takes an input function u; G(u)(y) is the output function evaluated at point y; the input function is represented by its values at m fixed locations x_1…x_m called "sensors". [DON p. 2]
8. The only data requirement is that all input functions are sampled at the same sensors (not necessarily on a lattice); output locations y are unconstrained. [DON p. 3, Fig. 1B]
9. Architecture: a trunk network takes y and outputs t_1…t_p; branch network(s) take [u(x_1)…u(x_m)] and output b_1…b_p; the output is G(u)(y) ≈ Σ_k b_k t_k + b_0. "Stacked" uses p separate branch nets; "unstacked" uses one branch net with p outputs; p is at least of order 10. [DON pp. 4–5, eq. (2), Fig. 1C–D]
10. Training data: input functions from a mean-zero Gaussian random field with an RBF kernel (length scale l; larger l gives smoother inputs) or random Chebyshev polynomials; reference outputs from Runge–Kutta (ODEs) or second-order finite differences (PDEs); one data point is a triplet (u, y, G(u)(y)). [DON p. 5]
11. For GRF inputs, the error of representing u by linear interpolation between m sensors scales like 1/(m² l²), and their Theorem 2 links the number of sensors to an accuracy target for ODE operators. [DON p. 6]
12. Antiderivative test (G: u ↦ ∫₀ˣ u): fully connected baselines were grid-searched (depth 2–4, width 10–2560, three learning rates) and the best reached test MSE of about 10⁻⁴; DeepONets had much smaller generalisation error; unstacked DeepONets with bias performed best and have fewer parameters than stacked ones. [DON pp. 7–8, Figs. 2–3]
13. Across their tests they report polynomial convergence (from half order to fourth order) and even exponential convergence of test error with training-set size, which they believe is the first time exponential convergence has been observed in deep learning. [DON abstract p. 1; Conclusion p. 15] — authors' claim, attribute.
14. Open problems they list: no theory yet on network size for operator approximation, and no theoretical understanding of why DeepONets generalise well. [DON p. 16]

### Fourier neural operator (Li et al., ICLR 2021)
15. Architecture: lift the input pointwise, v_0(x) = P(a(x)); apply T updates v_{t+1}(x) = σ(W v_t(x) + (K v_t)(x)), where W is a pointwise linear map and K a kernel integral operator ∫ κ(x, y, a(x), a(y)) v_t(y) dy; project, u(x) = Q(v_T(x)). Even though K is linear, composing it with nonlinear activations lets the model learn highly nonlinear operators. [FNO pp. 4–5, eqs. (2)–(3), Fig. 2]
16. If κ depends only on x − y, K is a convolution; by the convolution theorem Li et al. parameterise it directly in Fourier space: K v = F⁻¹(R · F v), keeping only the lowest k_max Fourier modes; R is a learned complex tensor of size k_max × d_v × d_v, with conjugate symmetry imposed because κ is real. [FNO p. 5, Definition 3, eqs. (4)–(5)]
17. With a uniform grid the FFT computes F; truncation makes the per-layer cost O(n log n) for the FFT plus O(k_max) for the multiplication; a uniform discretisation is required for the FFT. [FNO pp. 5–6]
18. Li et al.'s argument for discretisation invariance: the parameters live in Fourier space, so evaluating on any grid just projects onto Fourier basis functions that are defined everywhere; they report consistent error across resolutions, whereas CNN baselines' error grows with resolution. [FNO p. 6]
19. Their output of one Fourier layer has at most k_max modes per channel, but they say the activations and the decoder Q recover higher modes: for Navier–Stokes at ν = 10⁻³, truncating the true solution at 20 modes gives about 2 % error while FNO with k_max = 12 reaches ≤ 1 %. [FNO p. 9] — authors' example.
20. They state the W term lets FNO handle non-periodic boundaries (Darcy flow; the time axis of Navier–Stokes). [FNO p. 9] — authors' statement.
21. Experimental setup: four Fourier layers with ReLU and batch normalisation; 1,000 training and 200 test instances unless stated; Adam, 500 epochs, learning rate 0.001 halved every 100 epochs; k_max = 16, d_v = 64 in 1-D and k_max = 12, d_v = 32 in 2-D; lower resolutions obtained by downsampling; one NVIDIA V100 (16 GB). Benchmarks compare learned methods only, not classical solvers. [FNO p. 6]
22. 1-D Burgers (map from initial condition to solution at time one), relative errors from Table 3: FNO 0.0149 at s = 256 and 0.0139 at s = 8192; FCN 0.0958 at s = 256 rising to 0.3238 at s = 8192. [FNO p. 15, Table 3; p. 7]
23. 2-D Navier–Stokes at a fixed 64 × 64 resolution (Table 1): with ν = 10⁻³, T = 50, N = 1,000, FNO-3D's relative error was 0.0086 versus 0.0245 for U-Net and 0.0701 for ResNet; when data were insufficient (ν = 10⁻⁴ or 10⁻⁵ with N = 1,000) every method exceeded 15 % error, FNO-2D being lowest. [FNO p. 8, Table 1]
24. Zero-shot super-resolution: FNO-3D trained on 64 × 64 × 20 data (ν = 10⁻⁴, N = 10,000) was evaluated on 256 × 256 × 80 without seeing high-resolution data; among the compared models only FNO could do this. The read text shows this qualitatively (Fig. 1) and gives no error number for the super-resolved prediction. [FNO p. 9; Fig. 1 p. 2]
25. Speed: on a 256 × 256 grid FNO inference took 0.005 s versus 2.2 s for the pseudo-spectral solver (both on GPU); in a Bayesian inverse problem with 30,000 forward evaluations (function-space MCMC, 25,000 posterior samples after 5,000 burn-in), that is 2.5 minutes versus over 18 hours, and the authors note the offline data generation and training took 12 hours. [FNO abstract p. 1, p. 3, p. 9]
26. Data requirements: learning Navier–Stokes at ν = 10⁻⁴ needed 10,000 solver-generated training pairs; for harder PDEs, the authors say, generating even a few samples can be expensive. [FNO p. 9]

### The general framework and discretisation invariance (Kovachki et al., JMLR)
27. Kovachki et al. define neural operators as compositions of linear integral operators and nonlinear activations, prove a universal approximation theorem for continuous operators, call them discretisation-invariant (the same parameters are shared across discretisations), and give four parameterisations: graph, multipole graph, low-rank and Fourier neural operators. [KOV abstract p. 1]
28. Their informal requirements for a discretisation-invariant model with a fixed number of parameters: (1) it acts on any discretisation of the input function, (2) it can be evaluated at any point of the output domain, (3) it converges to a continuum operator as the discretisation is refined. They say graph networks and transformers accept any resolution but fail the third requirement. [KOV p. 2]
29. Formal version: a discrete refinement is a nested sequence of point sets D_1 ⊂ D_2 ⊂ … that eventually fills the domain; the discretised uniform risk is the worst-case (over a compact set K of inputs) distance between the discretised model's output and the true operator's output; a parametric family is discretisation-invariant if, for every parameter value and every compact K, this risk tends to zero as the refinement continues. [KOV pp. 8–9, Definitions 1–4]
30. Their comparison table: standard NNs have none of the properties; DeepONets output functions that can be queried anywhere and are universal approximators, but take the input only at fixed points and so are not discretisation-invariant; NNs plus interpolation are discretisation-invariant but not universal approximators of operators; neural operators have all five properties. [KOV p. 5, Table 1]
31. They say DeepONets are special cases of neural operators restricted to fixed input grids and propose a "DeepONet-Operator" modification; the branch net can also be made discretisation-invariant, e.g. with a PCA-based approach. [KOV p. 6]
32. They claim neural operators are the only known class of models guaranteeing both discretisation invariance and universal approximation. [KOV p. 3] — authors' claim.
33. They repeat the FNO timing: "three orders of magnitude faster", 0.005 s versus 2.2 s on a 256 × 256 grid. [KOV p. 3] Note 2.2 / 0.005 = 440, i.e. between two and three orders of magnitude; the phrase is the authors' rounding.
34. 1-D Poisson proof of concept: a neural operator with no hidden layer learned a kernel from 1,000 examples with relative test error 10⁻⁷, and the learned kernel approximated the problem's Green's function. [KOV p. 36, Fig. 7]
35. Cost and size trade-offs: GNO and MGNO cost depends on sampled nodes (quadratic with all nodes), LNO is O(J), FNO O(J log J); in their Darcy "refinability" table FNO needs more parameters than the kernel-network methods for acceptable error (about 0.200 relative error with 10³ parameters, 0.015 with 10⁶; values approximate as printed). [KOV pp. 45–46, Tables 7–8]
36. Their conclusion: FNO performed best in their experiments, "potentially due to" smooth solutions and uniform grids; Nyström-type integral methods handle unstructured grids but are quadratic in the number of points; the approach is entirely data-driven. [KOV p. 57]
37. Future directions they list include that full O(J²) integration still outperforms FNO by about 40 % at greater cost, using other bases (PCA, Chebyshev), and combining neural operators with solvers or physics constraints. [KOV p. 58]

## Equations

Display equations (identical in both languages):

$$
\min_{\theta}\; \mathbb{E}_{a\sim\mu}\Big[\, C\big(\mathcal{G}_\theta(a),\, \mathcal{G}^\dagger(a)\big) \Big]
$$
Symbols: a an input function (coefficient, forcing or initial condition) drawn from a distribution μ; G† the true solution operator; G_θ the model; C a cost such as a relative L2 distance between output functions. Plain reading: find one model that maps typical input functions to their solution functions with small error on average. [FNO p. 3]

$$
v_{t+1}(x) = \sigma\Big( W v_t(x) + \mathcal{F}^{-1}\big( R \cdot \mathcal{F} v_t \big)(x) \Big)
$$
Symbols: v_t the hidden function after layer t (values in R^{d_v}); W a pointwise linear map; F, F⁻¹ the Fourier transform and its inverse; R learned complex weights on the lowest k_max modes (higher modes set to zero); σ a pointwise activation. Plain reading: each layer mixes information globally through a few Fourier modes and locally through W, then applies a nonlinearity. [FNO eqs. (2), (4)]

$$
\mathcal{G}(u)(y) \approx \sum_{k=1}^{p} b_k\big(u(x_1),\dots,u(x_m)\big)\, t_k(y) + b_0
$$
Plain reading: DeepONet turns the sampled input function into p coefficients (branch) and the query point into p basis values (trunk), and takes their dot product. [DON eq. (2)]

$$
\hat{u}_k = R_k\,\hat{f}_k, \qquad R_k^{\text{exact}} = \frac{1}{(2\pi k)^2}, \qquad R_k^{\text{fit}} = \frac{\sum_j \overline{\hat{f}_{jk}}\,\hat{u}_{jk}}{\sum_j \lvert \hat{f}_{jk}\rvert^2}
$$
Plain reading (example's own model): for the periodic Poisson problem −u'' = f, each Fourier mode of the solution is the forcing's mode divided by (2πk)²; the toy learns one complex weight per mode by least squares over training pairs j. Here f̂_{jk} and û_{jk} are the k-th Fourier coefficients of the j-th training input and (noisy) output.

## Worked example (example.py → example.stdout.txt)

Synthetic, deterministic (numpy seed 0, the first seed tried), numpy only, well under 1 s single-threaded. Inputs f(x) on the periodic interval [0, 1) are random Fourier series with modes 1–20 and coefficients ~ N(0, 1/k²). The operator is −u'' = f with zero-mean u. 200 training pairs on a 64-point grid, outputs with added Gaussian noise of 1 % of their standard deviation; 100 test pairs. The model is ONE linear spectral layer: multiply the first k_max FFT modes by learned complex weights R_k (fitted by least squares per mode), zero the rest, inverse FFT. No lifting P, no projection Q, no pointwise W, no nonlinearity, no gradient training — a miniature of the Fourier layer only.

**Part 1** — relative L2 test error vs k_max and evaluation grid (trained only on 64 points):

| k_max | real params (2·k_max) | err@64 | err@128 | err@256 |
|---|---|---|---|---|
| 4 | 8 | 0.01444 | 0.01444 | 0.01444 |
| 8 | 16 | 0.00327 | 0.00327 | 0.00327 |
| 12 | 24 | 0.00145 | 0.00145 | 0.00145 |
| 16 | 32 | 0.00106 | 0.00106 | 0.00106 |

Interpretation allowed: the same 2·k_max weights apply unchanged on 64-, 128- and 256-point grids, and the error is identical — but this is exact *by construction*: the test inputs contain only modes 1–20, so every grid with at least 41 points sees the same Fourier coefficients. It illustrates the mechanism Li et al. describe (claim 18), not a measurement of how real FNOs transfer. Error falls as k_max grows because truncation drops modes 13–20 etc.

**Part 2** — learned vs exact weights at k_max = 16: k = 1: exact 2.533e-02, learned 2.533e-02, rel. err 0.000; k = 4: 1.583e-03 vs 1.576e-03, 0.006; k = 8: 3.958e-04 vs 4.342e-04, 0.155; k = 12: 1.759e-04 vs 1.354e-04, 0.275; k = 16: 9.895e-05 vs 7.040e-05, 0.721 (learned values have small imaginary parts, printed). Interpretation: high-mode weights are poorly identified (72 % off at k = 16) because the output signal there is tiny relative to the noise, yet the output error stays small because those modes contribute little — a model can be accurate on its test distribution while its internal "physics" is wrong at high frequency.

**Part 3** — dense 64 × 64 matrix baseline (least squares on the same data): 4096 parameters; err@64 0.00786; at 256 points, after subsampling the input to 64 points and periodic linear interpolation of the output, err@256 0.00668. Interpretation: the dense model is tied to the 64-point grid and needs an interpolation step for other grids; in this smooth toy, that interpolation baseline works acceptably — consistent with Kovachki et al. listing "interpolation" as discretisation-invariant (claim 30). The writer must not claim the baseline fails at 256. Its error at 64 is higher than the spectral layer's (0.00786 vs 0.00106), plausibly because 4,096 weights fit more noise than 32 — hedge as "plausibly".

**Part 4** — variable-coefficient operator −u'' = a(x) f − mean(a f) with a(x) = 1 + 0.5 sin(2πx) (exact reference by FFT on a 1,024-point grid): spectral layer k_max = 16 err@64 0.20070 and err@256 0.20070; dense err@64 0.00816. Interpretation: a single diagonal-in-Fourier layer cannot represent an operator that couples neighbouring modes (multiplying by a(x) shifts mode k into k ± 1), so it is consistently wrong (20 %) on every grid: discretisation invariance is not accuracy. Real FNOs add W, lifting, several layers and nonlinearities (claim 15); this toy does not. The dense matrix, which can represent any linear map on its grid, fits it.

**Design changes the article must disclose:** an earlier version also evaluated a 32-point grid and a second test set with modes up to 40; both were dropped from the final program, and Part 4 (the failure case) was added after seeing that Parts 1–3 only showed successes. Say this next to the toy.

## Exercises (≥4, with full answers)

1. **Understanding.** What does the DeepONet branch net receive, and what does the trunk net receive? Why is DeepONet not discretisation-invariant in Kovachki et al.'s sense? *Answer:* branch: the input function's values at m fixed sensors; trunk: the query location y (claim 9). The output can be queried at any y, but the input must be given at the same fixed sensors, so requirement (1) fails (claims 28, 30); the branch net can be modified (e.g. PCA-based) to fix this (claim 31).
2. **Hand calculation.** (a) Check the toy's exact weight at k = 4. (b) Li et al. report 0.005 s versus 2.2 s per solve and 30,000 forward evaluations in MCMC; reproduce "2.5 minutes" and "over 18 hours", and compute the speed ratio. *Answer:* (a) 1/(2π·4)² = 1/(8π)² = 1/631.65 ≈ 1.583 × 10⁻³ (printed 1.583e-03). (b) 30,000 × 0.005 s = 150 s = 2.5 min; 30,000 × 2.2 s = 66,000 s ≈ 18.3 h; ratio 2.2/0.005 = 440, i.e. between two and three orders of magnitude, and the 12 hours of offline data generation and training must be added to FNO's side for a single run (claim 25).
3. **Boundary/counterexample.** In Part 4 the spectral layer has the same 0.20070 error on 64 and 256 points. Does that show the model is good? *Answer:* No. Equal error across grids shows only that the model's prediction does not depend on the grid; here it is consistently wrong because a diagonal Fourier multiplier cannot represent multiplication by a(x), which couples modes k and k ± 1. The dense matrix reaches 0.00816 on its own grid. Discretisation invariance (claims 28–29) concerns convergence as the grid is refined, not accuracy.
4. **Evidence judgment.** A summary says "FNO is 1,000 times faster than numerical solvers." What do the read sources support? *Answer:* Li et al. compare one FNO inference (0.005 s) with their pseudo-spectral Navier–Stokes solver (2.2 s) on a 256 × 256 grid on GPU, a factor of 440, which they and Kovachki et al. describe as three orders of magnitude (claims 25, 33). It excludes data generation and training (12 hours), applies to inputs like the training distribution, and their benchmarks did not compare accuracy against classical solvers (claim 21). The general "1,000 times" claim is not supported.
5. **Transfer/method choice.** You need many solutions of one parametric PDE family for design optimisation, you can afford to run a solver a few thousand times, and inputs come on a uniform periodic grid. Which approach fits, and what would make you hesitate? *Answer:* An FNO-style neural operator fits: one trained model gives each new solution with a forward pass (claims 1–2), it uses FFTs on uniform grids (claim 17), and amortises training over many queries (claim 25). Hesitate if test inputs differ from the training distribution, if data are scarce (all methods exceeded 15 % error with 1,000 samples at low viscosity, claim 23), or if the grid is unstructured (FFT needs uniform grids; Kovachki et al.'s graph variants handle unstructured data at higher cost, claims 35–36). For a single instance with sparse measurements, see `physics-informed-networks`.

## Chinese terminology

| English | 中文 |
|---|---|
| neural operator | 神经算子 |
| operator learning | 算子学习 |
| operator (maps functions to functions) | 算子（把函数映到函数） |
| function space | 函数空间 |
| solution operator | 解算子 |
| parametric PDE (family) | 参数化偏微分方程（族） |
| Fourier neural operator (FNO) | 傅里叶神经算子（FNO） |
| deep operator network (DeepONet) | 深度算子网络（DeepONet） |
| branch net / trunk net | 分支网络 / 主干网络 |
| sensor (input sampling point) | 传感点（输入采样点） |
| kernel integral operator | 核积分算子 |
| Fourier layer, Fourier mode, truncation | 傅里叶层、傅里叶模态、截断 |
| lifting / projection | 升维 / 投影 |
| discretization invariance / discretization-invariant | 离散化不变性 / 离散化不变的 |
| discrete refinement | 离散加密序列 |
| zero-shot super-resolution | 零样本超分辨率 |
| resolution | 分辨率 |
| Green's function | 格林函数 |
| Gaussian random field (GRF) | 高斯随机场（GRF） |
| Darcy flow | 达西流 |
| Burgers' equation | Burgers 方程 |
| Navier–Stokes equations, vorticity, viscosity | 纳维–斯托克斯方程、涡量、黏度 |
| pseudo-spectral method | 伪谱方法 |
| Bayesian inverse problem | 贝叶斯反问题 |
| surrogate model | 代理模型 |
| universal approximation (of operators) | （算子的）通用逼近 |
| graph / multipole graph / low-rank neural operator | 图神经算子 / 多极图神经算子 / 低秩神经算子 |
| Nyström approximation | Nyström 近似 |

## Outline of the six sections

1. **intuition** — Plain summary: an ordinary network maps numbers to numbers; a neural operator maps a whole input function (say, a forcing or a coefficient field) to a whole output function (the solution), learned from many solved examples, so one model serves a family of problems. Example first: a heater pattern along a ring in, temperature profile out. Cite claims 1, 4. Contrast with `physics-informed-networks` inline (claims 2–3).
2. **theory** — Learning objective (equation 1); DeepONet: operator approximation theorem and its limits, branch/trunk (6–9, equation 3); FNO layer (15–17, equation 2); discretisation invariance in Li et al.'s words and Kovachki et al.'s definition (18, 28–30); universal approximation claim (27, 32) attributed.
3. **implementation** — Li et al.'s setup and numbers with settings (21–25); then the toy (Parts 1–4, equation 4) with the "exact by construction" warning and design-change disclosure.
4. **limitations** — data from expensive solvers and the data-hungry regime (23, 26); uniform grids for FFT (17, 36); speed figures exclude training and are setting-specific (25, 33); high modes and truncation (19; toy Part 2); invariance is not accuracy (toy Part 4); DeepONet's fixed sensors (8, 30); no theory for network size or generalisation (14); FNO needs more parameters than kernel methods in Darcy (35); full integration beats FNO by about 40 % (37).
5. **exercises** — the five above.
6. **research** — other bases (PCA, Chebyshev), combining with solvers and physics constraints (37), approximation theory and nonlinear approximation (KOV p. 58–59, one sentence), the open questions in claim 14. Nothing after 2026-09-04.

## Pitfalls for the writer

- "Three orders of magnitude" is the authors' phrase for 0.005 s vs 2.2 s (a factor of 440) on one 256 × 256 Navier–Stokes setting on GPU, excluding 12 hours of data generation and training. Never generalise it.
- No error number for zero-shot super-resolution was read; describe it qualitatively as the authors show it.
- Discretisation invariance in Kovachki et al.'s sense is about convergence under grid refinement with fixed parameters, not about low error or about generalising to new input distributions.
- The toy's identical errors across grids are exact by construction (band-limited inputs); say so.
- The toy is one linear spectral layer, not an FNO, and its operator was chosen to fit that layer (Parts 1–3); Part 4 shows where it breaks.
- DeepONet's "first time exponential convergence is observed in deep learning" is the authors' belief, attributed.
- Kovachki et al.'s year: JMLR web page says volume 24 (2023); the read arXiv v6 header says volume 23 (2022). Use 2023 with the JMLR page, and do not invent a page range other than 1–97.
- The weather and climate articles are context only; no read source here says GraphCast, Pangu-Weather or similar models are neural operators.
- Do not use the phrase "至关重要" in Chinese. US dollar amounts: none in this topic.

## Checker corrections (independent check, 2026-12-10)

- Claim 12: the much smaller generalisation error is reported for DeepONets in general (both stacked and unstacked) versus FNNs; unstacked DeepONets with bias performed best overall. The "fewer parameters" statement is on DON p. 7, not p. 8.
- Claim 25: Li et al. (FNO p. 9) also state that even when the 12 hours of offline data generation and training are counted, FNO was still faster than the solver in that MCMC run. Their abstract (p. 1) says "up to three orders of magnitude"; Kovachki et al. (p. 3) say "three orders of magnitude".
- Claim 30: Table 1 marks DeepONet output as "a function"; it does not say "continuous function".
- Claim 34: the statement that the learned kernel approximates the Green's function is on KOV p. 37 (Figure 7 and text), read by the checker.
- Context for weather and climate links: KOV p. 58 foresees applications such as subgrid models in climate GCMs; the read sources still do not say that any specific weather or climate model is a neural operator.
- No read source says the FNO speed figures hold only "for inputs like the training distribution"; the article now says only that the read sources give no figures for inputs unlike the training data.
