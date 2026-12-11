# physics-informed-networks — fact sheet (batch 020)

Research by a Claude subagent on 2026-12-06. Prose is to be written by Gemini (Neon) from this file only; an independent Claude agent checks it afterwards. Every fact carries a locator into a source actually fetched and read (arXiv PDFs, text extracted with pdftotext; locators are PDF page numbers, which equal the printed page numbers for these preprints unless noted). Nothing here is dated after 2026-09-04. All accuracy numbers are the authors' own, on their own benchmarks and settings.

## Scope

**This article answers:** what a physics-informed neural network (PINN) is — a neural network u(t, x) whose training loss includes the residual of a known differential equation at "collocation points", plus initial/boundary-condition and data terms; the two problem types of Raissi, Perdikaris & Karniadakis (data-driven *solution* of a PDE and data-driven *discovery* of unknown PDE parameters); why the residual term acts as a regulariser that lets small data sets suffice; and the documented failure modes: unbalanced gradients between loss terms and stiff training dynamics (Wang, Teng & Perdikaris 2020) and hard-to-optimise loss landscapes for larger convection/reaction coefficients (Krishnapriyan et al. 2021), with the remedies those authors proposed (adaptive loss weights; curriculum regularisation; time-marching "sequence-to-sequence" training).

**Neighbouring topics (catalogue IDs):**
- Published, link these: `differential-equations` (ODE/PDE basics, discretisation error — do not re-teach), `automatic-differentiation` (how input-derivatives of a network are computed — recall in one sentence, do not re-teach), `multilayer-perceptron` (the network type used), `universal-approximation` (Raissi et al. invoke it as motivation), `loss-functions`, `finite-differences` (classical alternative for derivatives), `neural-odes` (a different use of neural networks with differential equations: the network *is* the vector field; one sentence to separate them), `constrained-optimization` (hard vs soft constraints, Krishnapriyan et al. eq. 2 vs eq. 3), `multi-task-learning` (Wang et al. note their weighting idea generalises to multi-objective training), `curriculum-learning` (Krishnapriyan et al. call their remedy analogous to it), `hessian` and `loss-landscapes` (stiffness and landscape analyses), `gradient-descent`, `adam`, `newton-method` (L-BFGS is a quasi-Newton method — one clause only), `numerical-stability`, `ridge-regression` (the example's tiny ridge term), `neural-tangent-kernel` (optional: Krishnapriyan et al. mention NTK analyses of PINNs in related work; do not add claims).
- Batch-020 sibling, write as inline code only: `neural-operators` (learning the map from input functions to solutions for a whole family of PDEs; a PINN solves one instance). Say "See also `neural-operators`."
- Optional published links for applications context, one clause at most: `weather-forecasting`, `climate-ai`, `materials-discovery`. Do not claim those articles use PINNs.

## Kind and level

- kind: `concept`
- level: `advanced`

## Proposed titles and descriptions

- en title: "Physics-informed neural networks: putting the equation into the loss"
- zh title: "物理信息神经网络：把方程写进损失函数"
- en description: "How PINNs train a network to fit data while penalising the residual of a known differential equation, what Raissi, Perdikaris and Karniadakis showed on Burgers, Schrödinger and Navier–Stokes problems, why later work found unbalanced gradients and hard loss landscapes, and a runnable toy that solves a 1-D Poisson problem with and without data and boundary terms."
- zh description: "PINN 如何在拟合数据的同时惩罚已知微分方程的残差；Raissi、Perdikaris 与 Karniadakis 在 Burgers、薛定谔和纳维–斯托克斯问题上展示了什么；后续研究为何发现梯度失衡与难以优化的损失地形；附一个可运行的玩具，在有无数据项和边界项的情况下求解一维泊松问题。"

## Sources (all fetched and read 2026-12-06)

| ID | What | URL (use for reference links) |
|---|---|---|
| `raissi-pinn-part1-2017-scoped-020` | Maziar Raissi, Paris Perdikaris, George Em Karniadakis, "Physics Informed Deep Learning (Part I): Data-driven Solutions of Nonlinear Partial Differential Equations", arXiv:1711.10561v1, 28 Nov 2017, 22 pages. Read in full except the reference list. | https://arxiv.org/abs/1711.10561 |
| `raissi-pinn-part2-2017-scoped-020` | Same authors, "Physics Informed Deep Learning (Part II): Data-driven Discovery of Nonlinear Partial Differential Equations", arXiv:1711.10566v1, 28 Nov 2017. Read §1–2.1.1 (pp. 1–9; Navier–Stokes example pp. 5–9) and §4 Summary (p. 16); the discrete-time discovery section (§3, KdV) was skimmed only. | https://arxiv.org/abs/1711.10566 |
| `wang-pinn-gradient-pathologies-2020-scoped-020` | Sifan Wang, Yujun Teng, Paris Perdikaris, "Understanding and mitigating gradient pathologies in physics-informed neural networks", arXiv:2001.04536v1, 13 Jan 2020 (preprint dated 15 Jan 2020 on the page header). Read abstract, §1, §2.1–2.5 (pp. 1–11) and §4 Summary and Discussion (p. 23); the architecture section §2.6 opening only; §3 numerical studies not read. | https://arxiv.org/abs/2001.04536 |
| `krishnapriyan-pinn-failure-modes-2021-scoped-020` | Aditi S. Krishnapriyan, Amir Gholami, Shandian Zhe, Robert M. Kirby, Michael W. Mahoney, "Characterizing possible failure modes in physics-informed neural networks", NeurIPS 2021, arXiv:2109.01050v2 (11 Nov 2021). Read main text pp. 1–10 (abstract, §1–6 conclusions) and Appendix B (pp. 14–15, condition-number argument). Other appendices: figure/table captions only. | https://arxiv.org/abs/2109.01050 |

**Bibliographic note (not a read source):** the same three authors published a journal article, "Physics-informed neural networks: A deep learning framework for solving forward and inverse problems involving nonlinear partial differential equations", *Journal of Computational Physics* 378 (2019) 686–707, DOI 10.1016/j.jcp.2018.10.045. Only its Crossref metadata (title, authors, volume, pages, date) was checked; the article text was NOT read (publisher site). The writer may mention that the journal version exists, with this citation, but must attribute every technical claim to the two arXiv preprints that were read, and must not say the journal text says anything.

**Not read (do not cite as read):** the JCP 2019 article text; Lagaris et al. and other 1990s precursors (Wang et al. allude to "original ideas" revived with modern autodiff — p. 2 — but those papers were not read); the PINNs GitHub repository; Wang et al. §3 numerical studies and appendix; Krishnapriyan et al. appendices other than B; any later PINN survey or software (DeepXDE etc.).

## Key claims

### The original formulation (Raissi, Perdikaris & Karniadakis, 2017 preprints)
1. The authors introduce PINNs as neural networks trained to solve supervised learning tasks while respecting physical laws described by general nonlinear PDEs, and treat two problem classes: data-driven solution and data-driven discovery of PDEs, each with continuous-time and discrete-time models. [P1 abstract, p. 1]
2. Motivation: in many physical and biological problems data are costly and scarce; prior knowledge such as physical laws can act as a "regularization agent" that shrinks the space of admissible solutions (e.g. discarding flows that violate conservation of mass). [P1 p. 2]
3. They differentiate the network with respect to its input coordinates and parameters using automatic differentiation; they describe this as a way to obtain networks constrained by the symmetries/conservation principles in the governing equations. [P1 p. 3]
4. Setup: for a PDE written u_t + N[u] = 0 on x ∈ Ω, t ∈ [0, T], they define the residual f := u_t + N[u], approximate u(t, x) by a deep network, and call the resulting f(t, x) the physics-informed neural network; u and f share parameters. [P1 pp. 3–4, eqs. (1)–(2)]
5. Loss: MSE = MSE_u + MSE_f, where MSE_u fits the initial and boundary training data and MSE_f is the mean squared residual at a finite set of collocation points. [P1 pp. 5–6, eq. (4)]
6. They optimise with L-BFGS (full batch) because their data sets are small (a few hundred to a few thousand points) and say mini-batch SGD variants can be used for larger sets. [P1 p. 6]
7. They state there is no theoretical guarantee of reaching a global minimum; their empirical observation is that if the PDE is well-posed with a unique solution, good accuracy follows given a sufficiently expressive network and enough collocation points; they call the optimisation landscape an open research question. [P1 p. 6] — authors' empirical claim, keep hedged.
8. Burgers' equation (viscosity 0.01/π, x ∈ [−1, 1], t ∈ [0, 1]): with N_u = 100 initial/boundary points and N_f = 10,000 collocation points (Latin hypercube sampling), a 9-layer network with 20 tanh neurons per hidden layer (3,021 parameters) reached a relative L2 error of 6.7 × 10⁻⁴; training took about 60 seconds on one NVIDIA Titan X GPU. [P1 pp. 6–8, Fig. 1 caption]
9. They describe the MSE_f term as a regularisation mechanism that penalises solutions not satisfying the equation, which is why, they argue, PINNs can be trained on small data sets; they stress the prediction needs no discretisation of the space-time domain. [P1 pp. 7–8]
10. A footnote notes that N_f = 0 (no collocation points) is just a standard neural network that ignores the governing equation. [P1 p. 8, footnote 1]
11. Their systematic study (Table 1) shows a general trend of higher accuracy as N_u grows, given enough collocation points N_f; Table 2 shows accuracy rising with more layers and neurons. [P1 pp. 7–9] — trend only; do not quote individual table cells.
12. Nonlinear Schrödinger example: the complex solution is represented as a network with two real outputs; periodic boundary conditions enter as an extra loss term MSE_b, giving MSE = MSE_0 + MSE_b + MSE_f; with 50 initial points, 50 boundary collocation points and 20,000 interior collocation points and a 5-layer, 100-neuron network, the relative L2 error was 1.97 × 10⁻³. [P1 pp. 10–12, eq. (6), Fig. 2 caption]
13. Limitation stated by the authors: continuous-time models need many collocation points, and in higher dimensions the number needed to enforce the constraint globally "will increase exponentially"; this motivated their discrete-time models. [P1 p. 12]
14. Discrete-time models build a q-stage implicit Runge–Kutta scheme into a multi-output network; for Burgers, from 250 points at t = 0.1 and 500 stages they predicted t = 0.9 in one step with relative L2 error 8.2 × 10⁻⁴ (4 hidden layers, 50 neurons). [P1 pp. 13–15, Fig. 3 caption] — optional detail; mention briefly in theory.
15. The authors say their methods "should not be viewed as replacements" of classical numerical methods such as finite elements and spectral methods, which they note have matured over about 50 years and often meet robustness and efficiency requirements; they also note uncertainty quantification is not captured in the present form. [P1 p. 20]
16. Discovery (Part II): the unknown PDE parameters λ become parameters of the PINN and are learned together with the network weights; collocation points coincide with the training-data points. [P2 pp. 3–4]
17. Burgers discovery: from 2,000 scattered points of the exact solution (λ₁ = 1, λ₂ = 0.01/π ≈ 0.0031831), a 9-layer, 20-neuron network trained with L-BFGS identified u_t + 0.99915 u u_x − 0.0031794 u_xx = 0 from clean data and u_t + 1.00042 u u_x − 0.0032098 u_xx = 0 with 1 % noise; the authors report reasonable identification up to 10 % noise. [P2 pp. 4–5, Fig. 1]
18. Navier–Stokes discovery (2-D flow past a cylinder, Re = 100): with 5,000 training points (about 1 % of the simulated data), the errors in λ₁ and λ₂ were 0.078 % and 4.67 % on clean data and 0.17 % and 5.70 % with 1 % Gaussian noise; the network also gave a qualitatively accurate pressure field (identifiable only up to a constant) without any pressure training data. [P2 pp. 5–9]
19. The authors write that the two-part work "creates more questions than it answers". [P2 p. 16] — quote at most once, attributed.

### Failure mode 1: unbalanced gradients and stiffness (Wang, Teng & Perdikaris, 2020)
20. Wang et al. frame PINNs as an instance of soft penalty constraints: an empirical risk term plus a regularising functional R weighted by λ; they write the PINN loss as L(θ) = L_r(θ) + Σ λ_i L_i(θ), with L_r the residual loss and L_i data, initial or boundary terms. [W pp. 2–3, eqs. (1), (4)]
21. Example: a 2-D Helmholtz problem (exact solution sin(πx) sin(4πy)) solved by a standard PINN (4 hidden layers, 50 neurons, 40,000 Adam steps) fitted the boundary conditions poorly; the text reports 15.7 % relative L2 error, while the figure caption gives 1.81e-01 — the paper itself gives these two numbers for the same run. [W p. 4, Fig. 1] — if quoted, say "about 16–18 %, the paper gives both figures", or avoid the number.
22. Diagnosis: histograms of back-propagated gradients showed the boundary-loss gradients sharply concentrated around zero and much smaller than the residual-loss gradients; since a PDE without boundary conditions can have infinitely many solutions, the trained model is biased toward a small residual that ignores the boundary data. [W pp. 4–5, Fig. 2]
23. For the 1-D Poisson problem with exact solution u = sin(Cx), they derive bounds in which the residual-loss gradient can scale like O(C⁴) relative to the boundary-loss gradient, and simulations with C = 1, 2, 4 show growing imbalance. [W p. 5, eqs. (12)–(15), Fig. 3] — bound under their stated assumptions.
24. They interpret gradient descent as a forward-Euler discretisation of the gradient flow; stability requires the learning rate η < 2/σ_max, σ_max the largest Hessian eigenvalue; their Helmholtz runs showed σ_max growing (stiffer dynamics) for the more oscillatory target (a₂ = 4 vs a₂ = 1). [W pp. 6–7, Fig. 5]
25. Remedy (their Algorithm 1, "learning rate annealing"): at each update compute λ̂_i = max|∇_θ L_r| / mean|∇_θ L_i| and set λ_i ← (1 − α) λ_i + α λ̂_i, then take a gradient step; recommended η = 10⁻³, α = 0.9. On the Helmholtz example the error became 1.27e-02, which they describe as more than one order of magnitude better. [W pp. 9–11, eqs. (40)–(42), Fig. 6 caption]
26. They also propose a modified fully connected architecture; together with the weighting rule they report accuracy improvements by a factor of 50–100× across their range of problems. [W abstract p. 1; p. 23] — authors' benchmarks.
27. They close with open questions, including how stiffness in a PDE relates to stiffness in the PINN's gradient flow and whether better optimisers can handle it. [W p. 23]

### Failure mode 2: hard loss landscapes (Krishnapriyan et al., NeurIPS 2021)
28. Krishnapriyan et al. distinguish a hard-constraint formulation (minimise the data-fit loss subject to F(u) = 0) from the PINN soft-constraint formulation (minimise L(u) + λ_F · F-residual loss), and note the soft version does not guarantee that the equations are obeyed, even with large training sets. [K pp. 2–3, eqs. (2)–(4)]
29. They argue PDE-residual regularisation differs from L1/L2 norm regularisation: it involves a differential operator that may be ill-conditioned and does not correspond to a convex set. [K p. 2]
30. Setup: 4-layer, 50-neuron tanh networks, L-BFGS with a learning-rate sweep from 10⁻⁴ to 2.0, periodic boundary conditions enforced through an extra loss term, errors averaged over at least ten seeds; a footnote says L-BFGS tends to beat SGD variants on PINN problems "for reasons that are only partially understood". [K p. 4]
31. 1-D convection u_t + β u_x = 0 with u(x, 0) = sin x on [0, 2π): the PINN worked only for small β and reached a relative error of almost 100 % for β > 10, while still fitting the boundary conditions. [K p. 5, Fig. 1]
32. Reaction–diffusion with ρ = 5: relative error 93 % at ν = 5 and 50 % at ν = 2. [K p. 6]
33. Loss-landscape plots along the top two Hessian eigenvectors are smooth at β = 1 and increasingly complex as β grows; changing the residual weight λ alters but does not resolve the failure. [K p. 7, Fig. 3]
34. They argue the failures are not a lack of network expressivity but an optimisation difficulty created by the soft PDE constraint; the same architecture succeeds with their remedies. [K abstract p. 1; §5 p. 7] — attribute: "the authors argue".
35. Curriculum regularisation (train first with small β, then warm-start at larger β), Table 1 relative errors, regular → curriculum: β = 20: 7.50 × 10⁻¹ → 9.84 × 10⁻³; β = 30: 8.97 × 10⁻¹ → 2.02 × 10⁻²; β = 40: 9.61 × 10⁻¹ → 5.33 × 10⁻². [K p. 8, Table 1; cells read from a layout-preserving extraction of the table]
36. Sequence-to-sequence (time-marching) training — learning one time segment at a time and using its prediction as the next initial condition, with the same total number of collocation points — also lowered errors; overall they report up to 1–2 orders of magnitude lower error than regular PINN training. [K abstract p. 1; §5.2 pp. 8–9]
37. Appendix B argues the residual operator is ill-conditioned: approximate condition numbers scale like O(νN²)² for diffusion and O(βN)² for convection on an N-point grid (squared because of the L2 loss); they stress this is approximate and only one of several factors. [K pp. 14–15]
38. In related work they cite reports that PINNs did not work well for stiff chemical-kinetics ODEs, certain heterogeneous media and certain fluid problems. [K p. 3] — attributed to their literature review.

## Equations

Display equations (identical in both languages):

$$
\mathcal{L}(\theta) = \underbrace{\frac{1}{N_f}\sum_{i=1}^{N_f}\bigl|\mathcal{R}[u_\theta](x_f^i)\bigr|^2}_{\text{equation residual}} + \lambda_b\,\underbrace{\frac{1}{N_b}\sum_{i=1}^{N_b}\bigl|u_\theta(x_b^i)-g^i\bigr|^2}_{\text{boundary/initial}} + \lambda_d\,\underbrace{\frac{1}{N_d}\sum_{i=1}^{N_d}\bigl|u_\theta(x_d^i)-y^i\bigr|^2}_{\text{data}}
$$
Symbols: u_θ the network with parameters θ; R[u] the residual of the differential equation (for u_t + N[u] = 0, R[u] = u_t + N[u]; for the toy, R[u] = u'' − f); x_f collocation points, x_b boundary/initial points with prescribed values g, x_d measurement points with observations y; λ_b, λ_d weights. Plain reading: the network is pushed to satisfy the equation inside the domain, the boundary conditions at the edges, and any measurements, all at once. Raissi et al.'s loss is the case λ_b = λ_d = 1 with boundary and data terms pooled in MSE_u [P1 eq. (4)]; Wang et al.'s eq. (4) is the same shape with weights on the non-residual terms.

$$
\hat{\lambda}_i = \frac{\max_\theta \lvert \nabla_\theta \mathcal{L}_r \rvert}{\overline{\lvert \nabla_\theta \mathcal{L}_i \rvert}}, \qquad \lambda_i \leftarrow (1-\alpha)\,\lambda_i + \alpha\,\hat{\lambda}_i
$$
Plain reading: Wang et al. raise the weight of a loss term whose gradients are small compared with the residual's largest gradient, smoothing the update with a moving average. [W eqs. (40)–(41)]

$$
\eta < \frac{2}{\sigma_{\max}\!\left(\nabla_\theta^2 \mathcal{L}\right)}
$$
Plain reading: plain gradient descent is stable only if the step size is below two over the largest curvature of the loss; a stiff residual term with huge curvature forces tiny steps, so slowly-curving directions such as the boundary fit barely move. [W p. 7]

## Worked example (example.py → example.stdout.txt)

Synthetic, deterministic (numpy seed 0 for the measurement noise; the first seed tried), numpy only, about 1 s. Problem: u'' = f on [0, 1]. Model: a fixed hidden layer of 40 tanh units (centres evenly spaced on [−0.1, 1.1], slopes alternating 6 and 14) plus a constant and an x feature, i.e. 42 trainable output weights. The second derivative of each tanh feature is written out by hand (d²/dx² tanh(s(x − c)) = −2 s² tanh·(1 − tanh²)); no autodiff. Because only the output layer is trained, every loss is quadratic in the weights. 50 evenly spaced collocation points, 2 boundary points, 1,001 test points; errors are relative L2 against the exact solution.

**Part 1** — exact u = sin(πx) + 0.5x, f = −π² sin(πx); losses minimised exactly by solving the normal equations with a 10⁻¹⁰ ridge term; all weights 1. Measurements: 5 points at x = 0.05, 0.15, 0.25, 0.35, 0.45 with Gaussian noise of standard deviation 0.02.

| loss terms | relative L2 error (printed) |
|---|---|
| data only (5 noisy points in [0.05, 0.45]) | 6.67e-02 |
| residual only (no boundary, no data) | 7.20e-01 |
| residual + data (no boundary) | 8.21e-03 |
| residual + boundary (no data) | 3.41e-08 |
| residual + boundary + noisy data | 5.75e-04 |

Interpretation allowed: the residual alone cannot fix the solution (adding any a + bx leaves u'' unchanged, so two extra conditions are needed — boundary values or measurements); with exact boundary values the physics term alone recovers the solution almost exactly in this toy; adding noisy data with equal weight to an already well-posed problem made the error worse (3.41e-08 → 5.75e-04) because the fit now also chases noise. The data-only fit uses no physics and must extrapolate to x > 0.45. These are properties of this toy, not general rankings.

**Part 2** — gradient descent (20,000 full-batch steps from zero weights, step size 1/σ_max of the weighted loss's Hessian) on residual + boundary loss for exact u = sin(Cx), f = −C² sin(Cx), boundary values u(0) = 0, u(1) = sin C (the 1-D Poisson setup used by Wang et al.). Printed: largest Hessian eigenvalue of the residual loss 12363.8, of the boundary loss 57.65, ratio 214.5. The column "|grad Lr|/|grad Lb| at start" is the ratio of mean absolute gradient components at the zero initialisation.

| C | λ_b | gradient ratio at start | L_b after | relative L2 error |
|---|---|---|---|---|
| 1 | 1.0 | 5.2 | 2.67e-05 | 9.79e-03 |
| 1 | 214.5 | 5.2 | 3.78e-12 | 7.03e-06 |
| 4 | 1.0 | 172.6 | 1.51e-04 | 1.84e-02 |
| 4 | 214.5 | 172.6 | 8.10e-11 | 8.34e-05 |
| 8 | 1.0 | 838.7 | 9.03e-05 | 1.32e-02 |
| 8 | 214.5 | 838.7 | 2.54e-10 | 5.44e-05 |

Interpretation allowed: the residual term's curvature is about 214 times the boundary term's, so a step size safe for the residual barely moves the boundary fit; the initial gradient imbalance grows with C (5.2 → 172.6 → 838.7) as Wang et al. describe; a fixed boundary weight equal to the curvature ratio cut the error by roughly two to three orders of magnitude in this toy. This fixed, Hessian-based weight is the example's own simplification, NOT Wang et al.'s Algorithm 1 (which updates weights from gradient statistics during training). The unweighted error does not grow monotonically with C here (9.79e-03, 1.84e-02, 1.32e-02); do not claim it does. The gradient ratio is not C⁴ scaling and must not be presented as confirming the O(C⁴) bound.

**Design changes the article must disclose:** (1) in the first version the five measurement points were spread over [0.1, 0.9] (a sixth point too); the data-only fit was then already fairly accurate, so the points were moved to the left half [0.05, 0.45] to show extrapolation away from data. (2) The model is a linear-in-weights stand-in for a PINN: a real PINN trains all layers with autodiff derivatives and a non-convex optimiser (L-BFGS or Adam), so Part 1's "exact minimisation" has no counterpart in real PINN training. The writer should state both next to the numbers.

## Exercises (≥4, with full answers)

1. **Understanding.** In Raissi et al.'s Burgers example, what do MSE_u and MSE_f each measure, and what happens when N_f = 0? *Answer:* MSE_u is the mean squared misfit to the 100 initial/boundary training values; MSE_f is the mean squared PDE residual u_t + u u_x − (0.01/π) u_xx at the collocation points (claim 5). With N_f = 0 there is no residual term, and the model is an ordinary neural network that ignores the equation (claim 10).
2. **Hand calculation.** (a) Using the toy's printed largest residual-Hessian eigenvalue 12363.8, what step-size bound does the forward-Euler stability condition give for gradient descent on the residual term alone? (b) Why is the boundary weight 214.5? *Answer:* (a) η < 2/12363.8 ≈ 1.62 × 10⁻⁴. (b) 12363.8 / 57.65 ≈ 214.5, the ratio of the largest curvatures of the two terms; the toy uses it as a fixed weight so both terms have comparable top curvature.
3. **Boundary/counterexample.** Show that the residual-only loss in Part 1 cannot determine the solution, and say what fixes it. *Answer:* if u satisfies u'' = f, then so does u + a + bx for any constants a, b, since the second derivative of a + bx is zero. The residual loss is identical for all of them, so two extra conditions are needed: the boundary values (error 3.41e-08 with them) or measurements (8.21e-03 with five noisy points). Without either, the minimum-norm fit was 72 % off (7.20e-01). Wang et al. make the same point for PDEs without boundary conditions (claim 22).
4. **Evidence judgment.** A reader says Krishnapriyan et al. proved PINNs cannot solve convection problems. Is that what the paper shows? *Answer:* No. They show the regular PINN setup they tested (4×50 tanh network, L-BFGS, their sweeps) failed for β > 10, with relative error near 100 % (claim 31), and that the same architecture reached 9.84e-03 to 5.33e-02 relative error at β = 20–40 with curriculum regularisation (claim 35). They argue the issue is optimisation, not expressivity (claim 34). The evidence is empirical on their benchmarks.
5. **Transfer/method choice.** You must solve the same PDE for 10,000 different coefficient fields. Is a PINN the natural tool? *Answer:* Probably not on its own: a PINN as formulated by Raissi et al. represents one solution and is retrained per instance (claims 4–5), and its authors do not present it as a replacement for mature solvers (claim 15). Learning the coefficient-to-solution map is what `neural-operators` address. A PINN fits better when there is one system, sparse or noisy measurements, and unknown parameters to identify (claims 16–18).

## Chinese terminology

| English | 中文 |
|---|---|
| physics-informed neural network (PINN) | 物理信息神经网络（PINN） |
| partial differential equation (PDE) | 偏微分方程（PDE） |
| ordinary differential equation (ODE) | 常微分方程（ODE） |
| residual (of the equation) | （方程）残差 |
| collocation point | 配点 |
| initial condition / boundary condition | 初始条件 / 边界条件 |
| periodic boundary condition | 周期边界条件 |
| data-driven solution / discovery | 数据驱动求解 / 数据驱动发现 |
| soft constraint / hard constraint | 软约束 / 硬约束 |
| regulariser / regularisation | 正则项 / 正则化 |
| automatic differentiation | 自动微分 |
| Latin hypercube sampling | 拉丁超立方抽样 |
| relative L2 error | 相对 L2 误差 |
| Burgers' equation | Burgers 方程 |
| Schrödinger equation | 薛定谔方程 |
| Navier–Stokes equations | 纳维–斯托克斯方程 |
| Helmholtz equation | 亥姆霍兹方程 |
| Poisson equation | 泊松方程 |
| convection / reaction / diffusion | 对流 / 反应 / 扩散 |
| Runge–Kutta (implicit) | （隐式）龙格–库塔 |
| gradient flow | 梯度流 |
| stiffness / stiff | 刚性 / 刚性的 |
| Hessian, largest eigenvalue | 海森矩阵、最大特征值 |
| condition number / ill-conditioned | 条件数 / 病态 |
| loss landscape | 损失地形 |
| learning-rate annealing (Wang et al.) | 学习率退火（Wang 等人的方法名） |
| curriculum regularisation | 课程式正则化 |
| sequence-to-sequence (time-marching) training | 序列到序列（分时间段推进）训练 |
| L-BFGS (quasi-Newton) | L-BFGS（拟牛顿法） |
| feature layer / output layer | 特征层 / 输出层 |

## Outline of the six sections

1. **intuition** — Plain summary: a PINN is a neural network trained so that its output both matches whatever measurements exist and satisfies a known differential equation at many sample points; the equation acts like extra data. Example first: a one-dimensional rod/poisson profile with few measurements. Cite claims 1, 2, 5. Separate from `neural-odes` in one sentence; name `neural-operators` inline.
2. **theory** — Residual definition and composite loss (claims 4, 5; equation 1); how derivatives are obtained (claim 3, link `automatic-differentiation`); why the residual regularises and the non-uniqueness without boundary data (claims 9, 10, 22); solution vs discovery (claims 16–18); discrete-time variant briefly (13, 14); the gradient-imbalance and stiffness analysis (claims 20–24; equations 2–3).
3. **implementation** — Raissi et al.'s reported setups (claims 6, 8, 12, with authors' numbers and hardware); then the toy (Part 1 table and Part 2 table), with the two disclosed design changes and the statement that the toy trains only the output layer.
4. **limitations** — optimisation is the bottleneck (7, 28–34, 37); unbalanced gradients (21–26); no guarantee of global minimum (7); collocation cost in high dimensions (13); not a replacement for classical solvers (15); one instance per training run (contrast `neural-operators`); no uncertainty quantification in the original form (15); reported failures in stiff/heterogeneous problems (38); all numbers are authors' own benchmarks.
5. **exercises** — the five above.
6. **research** — remedies and open questions: adaptive weights (25, 26), curriculum and time-marching (35, 36), conditioning (37), Wang et al.'s open questions (27), Raissi et al.'s "more questions than it answers" (19). Nothing after 2026-09-04; do not invent later methods.

## Pitfalls for the writer

- Do not write that PINNs "solve PDEs without data" in general: they still need boundary/initial conditions (data on u at the boundary), and Raissi et al.'s MSE_u is exactly that term.
- Do not present 6.7 × 10⁻⁴, 1.97 × 10⁻³, the 50–100× factor or Krishnapriyan's tables as general performance; each is from the authors' own benchmark, network, optimiser and sampling.
- Wang et al.'s Helmholtz baseline error appears as 15.7 % in the text and 1.81e-01 in the caption; do not pick one silently.
- The O(C⁴) gradient bound is derived under Wang et al.'s stated assumptions; the toy's printed gradient ratios (5.2, 172.6, 838.7) are not a test of it.
- Krishnapriyan et al.'s "almost 100 %" is relative error averaged over seeds in their setup; their claim that expressivity is not the cause is an argument backed by their remedies, not a proof.
- The toy is linear in its trained weights with a hand-designed fixed hidden layer; it is not a full PINN and its exact least-squares solve has no analogue in real PINN training.
- The toy's fixed weight 214.5 is not Wang et al.'s Algorithm 1.
- The JCP 2019 article was not read; cite the arXiv preprints for content.
- Do not use the phrase "至关重要" in Chinese.
- US dollar amounts: none in this topic.

## Checker corrections (independent check, 2026-12-10)

- Claim 13: the authors hedge this limitation. They say the collocation cost poses no significant issue in one or two spatial dimensions and "may" become a severe bottleneck in higher dimensions, because the points needed will increase exponentially. The passage spans PDF pp. 11–12. The article now keeps both hedges.
- Claim 23: in Wang et al.'s bounds (eqs. 14–15) the boundary-gradient bound has no C factor and the residual-gradient bound carries O(C⁴); both are upper bounds under their stated assumptions. Fig. 3 (C = 1, 2, 4) is on p. 6.
- Claim 24: the stability condition and the stiffness text are on p. 7; Fig. 5 is on p. 9.
- Claim 25: the Helmholtz error 1.27e-02 comes from Algorithm 1 alone (Fig. 6 caption, p. 11), not from Algorithm 1 combined with the modified architecture; the 50–100× figure is the combined claim across their problems (pp. 1–2, 23).
- Claim 34: the conclusions (p. 10) are more hedged than the abstract: the failure is "not necessarily" due to limited capacity and is "partly" an optimisation problem. The article attributes the argument and keeps "at least partly".
- Claim 30: the footnote also says SGD variants underperformed L-BFGS in their tests; the "only partially understood" remark is about why L-BFGS tends to do better.
