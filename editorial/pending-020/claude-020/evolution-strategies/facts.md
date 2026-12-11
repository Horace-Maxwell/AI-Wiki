# evolution-strategies — fact sheet (batch 020)

Research by a Claude subagent on 2026-12-05. Prose is to be written by Gemini (Neon) from this file only; an independent Claude agent checks it afterwards. Every claim carries its locator. Keep every hedge.

## Scope

**This article answers:** what evolution strategies (ES) are — evolutionary algorithms for continuous black-box optimisation that sample candidates from a (usually normal) distribution and adapt its parameters; the (μ/ρ +, λ) notation and plus versus comma selection (briefly — the general loop belongs to `evolutionary-computation`); step-size control by the 1/5 success rule and by self-adaptation; CMA-ES (covariance matrix adaptation) with its update equations exactly as Hansen's tutorial writes them; and the OpenAI-style natural-gradient ES for reinforcement learning (Salimans et al. 2017) with its results and compute caveats.

**Neighbouring topics (catalogue IDs):**
- Published, link them: `gradient-descent`, `sgd` (ES as a gradient-free alternative; the NES update is stochastic gradient ascent on a smoothed objective), `newton-method` (CMA-ES learning C ≈ inverse Hessian is compared to quasi-Newton), `gaussian` and `covariance-correlation` and `eigenvalues` (multivariate normal, covariance, eigendecomposition), `hill-climbing` / `local-search` / `simulated-annealing` (the (1+1)-ES is a randomised hill climber with step control), `bayesian-optimization` and `hyperparameter-search` (other black-box optimisers; one sentence each at most), `policy-gradients`, `reinforce`, `trpo` (Salimans compares ES with these), `reinforcement-learning`, `exploration-exploitation`.
- Batch-020 siblings, inline code only: `evolutionary-computation` (owns the general EC loop and history; do not re-explain), `genetic-algorithms`, `genetic-programming`, `neuroevolution` (owns evolving network weights/topologies in general; Salimans et al. is ES applied to network policies — mention, do not expand into neuroevolution), `particle-swarm`, `swarm-intelligence`.

## Kind and level

`concept`, level `advanced` (CMA-ES equations and the NES estimator).

## Proposed titles and descriptions

- en title: "Evolution strategies: from the 1/5 rule to CMA-ES and ES for reinforcement learning"
- zh title: "进化策略：从 1/5 成功规则到 CMA-ES 与强化学习中的 ES"
- en description: "Sample candidates from a Gaussian, adapt its step size and covariance from ranked results, and see when CMA-ES and OpenAI-style ES beat simpler search."
- zh description: "从高斯分布采样候选解，依据排名结果调整步长与协方差，并了解 CMA-ES 与 OpenAI 式 ES 何时胜过更简单的搜索。"

## Sources actually read (2026-12-05)

| ID | Reference-link URL | What was read |
|---|---|---|
| `hansen-arnold-auger-es-2015-scoped-020` (new) | https://inria.hal.science/hal-01155533v1/file/es-overview-2015.pdf | Nikolaus Hansen, Dirk V. Arnold, Anne Auger, "Evolution Strategies", chapter in J. Kacprzyk, W. Pedrycz (eds.), *Handbook of Computational Intelligence*, Springer 2015, pp. 871–898; author version dated 11 Feb 2015 on HAL (hal-01155533v1, deposited 9 Aug 2016), 34 PDF pages. Read (text extraction): abstract; contents; §1 overview and symbol list (p. 3–4); §2 main principles (p. 4–5); §2.1 notation and Template 1 (pp. 5–6); §2.2 Template 2 (p. 6); §2.3 recombination (p. 7); §2.4 mutation operators incl. Fig. 1 caption (pp. 8–9); §3 opening incl. Fig. 2 caption (pp. 9–10); §3.1 1/5th success rule incl. Algorithm 1 (p. 11); §3.2 self-adaptation incl. Algorithm 2 (pp. 11–12); §3.3 opening and Algorithm 3 header (p. 12); the opening of §3.7 NES (p. 15); reference list entries [1]–[5]. Not read: rest of §3.3, §3.4–3.6 bodies, rest of §3.7, §3.8, §4 (theory), remaining references. Page numbers are the chapter's own numbering (from its table of contents). |
| `hansen-cma-tutorial-2016-scoped-020` (new) | https://arxiv.org/pdf/1604.00772v2 | Nikolaus Hansen, "The CMA Evolution Strategy: A Tutorial", arXiv:1604.00772 v2 (10 Mar 2023; first version 2016), 39 pages. Read (text extraction): contents; nomenclature (pp. 2–3); §0.1–0.4 (pp. 3–7); §1 (p. 8); §2 (pp. 8–10); §3 intro, §3.1, §3.2, §3.3 (incl. §3.3.1 opening and §3.3.2), §3.4 (pp. 10–18); §4 step-size control (pp. 19–22); §5 discussion through the invariance list (pp. 22–24, incl. footnotes 22–24); Appendix A incl. Fig. 6 and Table 1 and the text after it (pp. 28–32). Not read: rest of §5 after the invariance list, Appendices B–D (implementation concerns, MATLAB code, ccov reformulation), references. |
| `salimans-es-rl-2017-scoped-020` (new) | https://arxiv.org/pdf/1703.03864v2 | Tim Salimans, Jonathan Ho, Xi Chen, Szymon Sidor, Ilya Sutskever (OpenAI), "Evolution Strategies as a Scalable Alternative to Reinforcement Learning", arXiv v2 (7 Sep 2017), 13 pages. Read the main text in full (abstract, §1–6 incl. Algorithms 1–2, Table 1, Figs. 1–2 captions) and the reference list. Not read: the supplementary tables (Table 2 Atari per-game results, Table 3 MuJoCo details) — so no per-game numbers. Venue not printed; do not state one. |

Not read: Beyer & Schwefel 2002 ("Evolution strategies – a comprehensive introduction", Natural Computing) — no open copy was located; nothing in this file rests on it. Rechenberg 1973 and Schwefel 1977 were not read; they appear only as cited by Hansen et al. 2015.

## Key claims

### What ES are
1. Evolution strategies are evolutionary algorithms that date back to the 1960s and are most commonly applied to black-box optimisation in continuous search spaces; algorithmically they sample new candidates stochastically, most commonly from a multivariate normal distribution. [hansen-arnold-auger-es-2015-scoped-020 abstract; §1 p. 3]
2. Hansen et al. name unbiasedness and adaptive control of the sample distribution's parameters as the two most prominent design principles. [HAA 2015 abstract; §2 pp. 4–5]
3. Black-box setting: only function values of evaluated points are available; the search cost is the number of function evaluations, and any performance measure must consider cost together with the f-value reached. [hansen-cma-tutorial-2016-scoped-020 §0.3 p. 6]
4. Founding works as cited by Hansen et al. 2015: Rechenberg (1973) and Schwefel (1977) (both in German; not read). [HAA 2015 references [1], [3]]

### Notation and selection (keep short; general EC loop is `evolutionary-computation`)
5. In the (μ/ρ +, λ)-ES, μ is the number of parents, ρ ≤ μ the number recombined per offspring, λ the number of offspring per iteration. Plus-selection keeps the μ best of μ + λ (elitist: parents are the all-time best); comma-selection keeps the μ best of the λ offspring only (needs λ ≥ μ). [HAA 2015 §2.1 pp. 5–6]
6. Environmental selection in ES is deterministic truncation by fitness rank (only ranks used, unlike roulette-wheel selection in genetic algorithms). [HAA 2015 §2 pp. 4–5]
7. Most modern ES use one parental centroid (weighted or intermediate recombination of all μ selected) from which all offspring are sampled (their Template 2); the authors say this is now the most popular approach. [HAA 2015 §2.2 p. 6]
8. Normal mutations come in three kinds: isotropic σN(0, I); axis-parallel N(0, diag(σ)²); general N(0, C) with (n² + n)/2 free parameters. [HAA 2015 §2.4 p. 8]

### Step-size control
9. Step size matters: in their experiment a (1+1)-ES with constant σ = 10⁻² on a sphere function first progresses slowly (step too small), then fast (step about right), then slows towards the rate of pure random search (step too large). [HAA 2015 §3 pp. 9–10, Fig. 2]
10. The 1/5th success rule rests on an early discovery by Rechenberg; a similar rule had been found independently before. As a practical control it "has been mostly superseded" by more sophisticated methods, but its insight remains valuable. [HAA 2015 §3.1 p. 11]
11. Reasoning: on a linear function any point-symmetric mutation succeeds with probability 1/2; smooth functions look linear in small neighbourhoods, so the success probability tends to 1/2 as σ → 0, and on most non-linear functions it decreases with σ. Rechenberg found optimal success rates for the (1+1)-ES of about 0.184 (corridor function) and about 0.270 (sphere), for n → ∞, hence "about 1/5". [HAA 2015 §3.1 p. 11]
12. Their Algorithm 1: sample x₁ = x + σN(0, I); update σ ← σ·exp^{1/d}(1[f(x₁) ≤ f(x)] − 1/5) with d ≈ √(n+1); accept x₁ if it is not worse. log σ is unchanged in expectation exactly when the success probability is 1/5. [HAA 2015 §3.1 p. 11, Algorithm 1]
13. Self-adaptation (a "seminal idea", attributed to Schwefel's 1977 book) treats control parameters like step sizes as part of each individual and varies them by mutation and recombination along with x. Their Algorithm 2, the (μ/μ, λ)-σSA-ES, uses λ ≥ 5n, μ ≈ λ/4, τ ≈ 1/√n, τᵢ ≈ 1/n^{1/4}. [HAA 2015 §3.2 pp. 11–12, Algorithm 2]
14. Self-adaptation suffers from selection noise: a good offspring can carry a poor step size and vice versa, so σ fluctuates; they recommend μ ≈ λ/4 ≥ 1.25n to make it reliable. Derandomised self-adaptation and cumulative step-size adaptation (CSA) address this. [HAA 2015 §3.2–3.3 pp. 11–12]

### CMA-ES (Hansen tutorial; equations exactly as written there)
15. CMA-ES is a stochastic method for real-parameter optimisation of non-linear, non-convex functions; the tutorial treats single-objective, non-elitist comma selection only. [hansen-cma-tutorial §0 p. 3, footnote 2]
16. New points are sampled as x_k ~ m + σ N(0, C) for k = 1…λ (Eq. 5): mean m, overall step size σ, covariance matrix C. [Hansen §1 p. 8]
17. The new mean is a weighted average of the μ best points (Eqs. 6, 9); μ_eff = 1/Σwᵢ² is the "variance effective selection mass", 1 ≤ μ_eff ≤ μ; μ_eff ≈ λ/4 indicates a reasonable setting. [Hansen §2 pp. 8–9, Eq. 8]
18. On convex-quadratic functions, setting C to the inverse Hessian turns the problem into the sphere; the tutorial assumes the optimal C is the inverse Hessian up to a constant factor, noting in a footnote that a rigorous proof is missing. It compares learning C to learning the inverse Hessian in a quasi-Newton method. [Hansen §0.4 p. 7, footnote 9; §5 p. 22]
19. Rank-μ update: C is an exponentially smoothed average of the selected steps' outer products (Eqs. 15–16); learning rate c_μ ≈ μ_eff/n² as a first-order choice; 1/c_μ is the backward time horizon holding roughly 63% of the information. [Hansen §3.2 pp. 12–14]
20. Because yyᵀ = (−y)(−y)ᵀ, the sign of steps is lost; an evolution path p_c (an exponentially smoothed sum of mean steps, Eq. 24) restores it and drives a rank-one update (Eq. 28) with c₁ ≈ 2/n². With cumulation, adapting a nearly optimal C on cigar-like functions takes O(n) evaluations. [Hansen §3.3.2 pp. 16–18]
21. The final covariance update combines rank-one and rank-μ terms (Eq. 30). Rank-μ uses the whole population efficiently (important in large populations); the evolution path exploits correlations between generations (important in small populations). [Hansen §3.4 p. 18]
22. Step size is controlled separately by cumulative step-size adaptation: a conjugate evolution path p_σ (Eq. 31) is compared with its expected length under random selection, E‖N(0, I)‖ ≈ √n; a longer path (consecutive steps pointing the same way) increases σ, a shorter one decreases it (Eqs. 32, 37). [Hansen §4 pp. 19–22]
23. Two stated reasons for separate step-size control: the C update cannot represent the optimal overall step length well, and its largest reliable learning rate is too slow for competitive step-length changes. [Hansen §4 p. 19]
24. Path-length control fails to adapt nearly optimal step sizes on very noisy objective functions. [Hansen §4 p. 22]
25. The complete algorithm (Fig. 6, Eqs. 38–47) with default parameters (Table 1): λ = 4 + ⌊3 ln n⌋, μ = ⌊λ/2⌋, preliminary weights w′ᵢ = ln((λ+1)/2) − ln i, c_σ = (μ_eff + 2)/(n + μ_eff + 5), d_σ = 1 + 2 max(0, √((μ_eff − 1)/(n+1)) − 1) + c_σ, c_c = (4 + μ_eff/n)/(n + 4 + 2μ_eff/n), c₁ = 2/((n + 1.3)² + μ_eff), c_μ = min(1 − c₁, 2(1/4 + μ_eff + 1/μ_eff − 2)/((n + 2)² + μ_eff)). [Hansen App. A pp. 28–31, Table 1]
26. The default since 2016 also gives negative weights to the worse half of offspring in the covariance update ("active CMA"), rescaled to keep C positive definite. [Hansen App. A pp. 28, 30–32, footnote 28]
27. Hansen recommends not changing the defaults apart from increasing λ (and possibly lowering α_cov on noisy functions); larger λ usually improves global search and robustness at the price of slower convergence; independent restarts with increasing population size are "a useful policy". [Hansen App. A p. 32]
28. Discussion claims (author's view): CMA-ES is an attractive option when quasi-Newton or conjugate-gradient methods fail because of rugged landscapes (sharp bends, discontinuities, noise, local optima); learning C can reduce evaluations on ill-conditioned or non-separable problems "by orders of magnitude"; step-size control prevents premature convergence but not ending up in a local optimum; small populations converge faster, large ones help avoid local optima. [Hansen §5 pp. 22–23]
29. Invariances: CMA-ES uses only the ranking of f-values (invariant to strictly monotonic transformations of f) and, with matching initial settings, is invariant to rotations, scaling and general affine transformations of the search space. [Hansen §5 p. 24]
30. Hansen et al. 2015: natural evolution strategies (NES) base all distribution updates on natural-gradient learning; NES was proposed as a more principled alternative to CMA-ES, and only later was it found that CMA-ES also implements the NES principle. [HAA 2015 §3.7 p. 15]

### ES for reinforcement learning (Salimans et al. 2017)
31. Salimans et al. use an NES-type ES: represent the population by a distribution p_ψ(θ) and climb E_{θ∼p_ψ}F(θ) with the score-function estimator (as in REINFORCE). With an isotropic Gaussian of fixed covariance σ²I this becomes a gradient estimate of a Gaussian-blurred objective; for a factored Gaussian the estimator is also known as SPSA, parameter-exploring policy gradients, or zero-order gradient estimation. [salimans-es-rl-2017-scoped-020 §2 pp. 2–3]
32. Algorithm 1: sample ε₁…ε_n ~ N(0, I); compute returns F_i = F(θ_t + σε_i); set θ_{t+1} ← θ_t + α(1/(nσ))Σ F_i ε_i. [Salimans §2 p. 3, Algorithm 1]
33. Parallel version (Algorithm 2): with random seeds shared in advance, each worker can reconstruct everyone's perturbations, so workers exchange only scalar returns — far less bandwidth than sending gradients. [Salimans §2.1 p. 3]
34. Practical choices they report: antithetic (mirrored) sampling of pairs ε, −ε; rank-based fitness shaping; weight decay; σ kept fixed (they saw no benefit from adapting it); virtual batch normalization and other reparameterisations, without which "ES proved brittle in our experiments"; discretised actions for some MuJoCo tasks to encourage exploration. [Salimans §1 p. 2; §2.1 p. 4; §2.2 p. 4; §4.1 p. 7]
35. Variance argument (their analysis, assuming low correlation between return and individual actions): the policy-gradient estimator's variance grows nearly linearly with episode length T, while ES's does not depend on T; so ES is attractive when T is long, actions have long-lasting effects and no good value function is available. [Salimans §3.1 p. 5]
36. They describe ES as randomised finite differences in high dimension; theory (Nesterov & Spokoiny, as cited) says the number of steps scales linearly with dimension for general non-smooth problems, but they argue what matters is the problem's intrinsic dimension, and they saw slightly better Atari results with the larger A3C network. [Salimans §3.2 p. 6]
37. Not backpropagating cuts computation per episode "by about two thirds" in their estimate; only the total episode return is used. [Salimans §3.3 p. 6]
38. MuJoCo (vs a tuned TRPO, same 2×64 tanh MLP, 6 seeds): ES matched TRPO's final performance after 5 million timesteps; generally less than a 10× sample-complexity penalty on the hard tasks (Hopper, Walker2d) and up to 3× better on simple ones. Table 1 ratios (ES/TRPO timesteps to reach 100% of TRPO's 5M-step progress): HalfCheetah 0.58, Hopper 6.94, InvertedDoublePendulum 1.23, InvertedPendulum 0.88, Swimmer 0.30, Walker2d 7.88. [Salimans §4.1 p. 7, Table 1]
39. Atari: 51 games, 1 billion frames each — about the same neural-network computation as A3C's published 1-day results using 320 million frames (ES skips backprop and value functions); 720 CPUs on Amazon EC2 brought training to about one hour per game; ES was better than published A3C on 23 games and worse on 28. Their summary: matching A3C on most games used between 3× and 10× as much data. [Salimans §1 p. 2; §4.2 p. 7]
40. Scaling: 3D Humanoid took about 11 hours on one 18-core machine (657 minutes in Fig. 1) and 10 minutes on 80 machines with 1,440 CPU cores (median of 7 repeats); they report linear speedup in the number of cores for this task. [Salimans §4.3 pp. 7–8, Fig. 1]
41. ES learned a wide variety of humanoid gaits (e.g. walking sideways or backwards) never observed with TRPO; and Pong learning curves looked very similar for frame-skip 1–4, which they attribute to ES's gradient estimate being invariant to episode length. [Salimans §1 p. 2; §4.4 p. 8, Fig. 2]

## Equations

Use these display equations (identical in both languages). Symbols: x ∈ ℝⁿ candidate, f objective to minimise, n dimension.

1. (1+1)-ES with 1/5th rule (HAA 2015 Algorithm 1), with d ≈ √(n+1):
$$\sigma \leftarrow \sigma\,\exp\!\Big(\tfrac{1}{d}\big(\mathbb{1}[f(x_1)\le f(x)]-\tfrac15\big)\Big)$$
   Plain reading: after a success, grow the step a little; after a failure, shrink it a little; at a 20% success rate the step stays put on average.

2. CMA-ES sampling (Hansen Eq. 5 / Eqs. 38–40):
$$x_k = m + \sigma\, y_k,\qquad y_k = B D z_k \sim \mathcal{N}(0, C),\qquad z_k\sim\mathcal{N}(0,I),\quad k=1,\dots,\lambda$$
   C = BD²Bᵀ (B eigenvectors, D square roots of eigenvalues). Plain reading: stretch and rotate a round Gaussian cloud by C, scale it by σ, centre it at m.

3. Mean update (Eqs. 41–42), with x_{i:λ} the i-th best point and y_{i:λ} = (x_{i:λ} − m)/σ:
$$\langle y\rangle_w=\sum_{i=1}^{\mu} w_i\, y_{i:\lambda},\qquad m \leftarrow m + c_m\,\sigma\,\langle y\rangle_w$$
   with Σ wᵢ = 1, wᵢ > 0, and c_m = 1 by default. Plain reading: move the centre towards a weighted average of the best samples.

4. Step-size path and update (Eqs. 43–44):
$$p_\sigma \leftarrow (1-c_\sigma)\,p_\sigma + \sqrt{c_\sigma(2-c_\sigma)\mu_{\mathrm{eff}}}\;C^{-1/2}\langle y\rangle_w$$
$$\sigma \leftarrow \sigma\,\exp\!\Big(\frac{c_\sigma}{d_\sigma}\Big(\frac{\lVert p_\sigma\rVert}{\mathbb{E}\lVert\mathcal{N}(0,I)\rVert}-1\Big)\Big)$$
   Plain reading: if recent steps keep pointing the same way the path grows longer than random and σ grows; if they cancel, σ shrinks.

5. Covariance path and update (Eqs. 45 and 47; written here in the form the example uses, with only positive weights, so Σwⱼ = 1 and the wᵢ° rescaling of Eq. 46 is not needed — say this is a simplification of the tutorial's default):
$$p_c \leftarrow (1-c_c)\,p_c + h_\sigma\sqrt{c_c(2-c_c)\mu_{\mathrm{eff}}}\;\langle y\rangle_w$$
$$C \leftarrow \big(1 + c_1\delta(h_\sigma) - c_1 - c_\mu\big)\,C + c_1\, p_c p_c^{\top} + c_\mu \sum_{i=1}^{\mu} w_i\, y_{i:\lambda}\, y_{i:\lambda}^{\top}$$
   h_σ ∈ {0,1} stalls the p_c update when ‖p_σ‖ is large (App. A); δ(h_σ) = (1 − h_σ)c_c(2 − c_c). Plain reading: fade the old covariance a little, then add the direction the mean has been travelling (rank-one) and the directions of this generation's best steps (rank-μ). In the example's run c₁ + c_μ ≈ 0.039, so the fading factor is about 0.961 per generation (when h_σ = 1).

   The tutorial's default Eq. 47 differs: it sums over all λ offspring, gives the worse ones negative weights (rescaled by Eq. 46), and chooses them so that c₁ + c_μΣwⱼ = 0 — Hansen writes that the default then has "no decay on C", i.e. the factor in front of C is 1 [Hansen App. A pp. 29–30]. Suggested article sentence: "With the default negative weights there is no fading term; the example drops the negative weights for simplicity, so it keeps the fading factor."

6. NES / OpenAI-ES gradient estimate (Salimans §2) and update (Algorithm 1):
$$\nabla_\theta\,\mathbb{E}_{\epsilon\sim\mathcal{N}(0,I)}F(\theta+\sigma\epsilon)=\frac{1}{\sigma}\,\mathbb{E}_{\epsilon\sim\mathcal{N}(0,I)}\big[F(\theta+\sigma\epsilon)\,\epsilon\big]$$
$$\theta_{t+1}\leftarrow\theta_t+\alpha\,\frac{1}{n\sigma}\sum_{i=1}^{n}F_i\,\epsilon_i$$
   Plain reading: try n random nudges of the parameters, and move in the average nudge direction weighted by how much return each nudge earned. (Here n is the number of perturbations, as in the paper — say so, since n is the dimension elsewhere.)

7. Antithetic estimator used in the example's Part 3 (our implementation of mirrored pairs; the paper says it evaluates pairs ε, −ε but does not print this formula):
$$\hat g=\frac{1}{2n\sigma}\sum_{i=1}^{n}\big(F(\theta+\sigma\epsilon_i)-F(\theta-\sigma\epsilon_i)\big)\,\epsilon_i$$

## Worked example (example.py → example.stdout.txt)

Original synthetic toy (numpy only), about 1 s single-threaded. Dimension n = 10, start x = (1, …, 1), target f < 10⁻⁸, seeds 1, 2, 3 for every method (fixed before running). Problems: sphere f(x) = Σxᵢ²; ellipsoid f(x) = Σ 10^{6(i−1)/(n−1)} xᵢ² (Hessian condition number 10⁶); the same ellipsoid after a fixed random rotation (non-separable).

Methods:
- (1+1)-ES with fixed σ = 0.01, budget 20,000 evaluations.
- (1+1)-ES with the 1/5th rule exactly as HAA 2015 Algorithm 1 (d = √(n+1)), initial σ = 10⁻³ (deliberately too small, as in HAA's Fig. 2 experiment), budget 60,000.
- CMA-ES following Hansen's Fig. 6 with Table 1 defaults, σ₀ = 0.5, budget 100,000, **simplified: positive weights only (no active/negative weights, so no Eq. 46)** — label it "CMA-ES (positive weights only)". Everything else (paths, h_σ, step-size rule, c-values) follows the tutorial.

The first draft gave the 1/5-rule run a budget of 400,000 evaluations; it still did not reach 10⁻⁸ on either ellipsoid, and the program took about 4 s, so the budget was cut to 60,000 after seeing that. Disclose this in the article (one sentence). No other change was made after seeing results.

**Exact numbers to quote (example.stdout.txt):**
- Sphere, evaluations to f < 10⁻⁸ (seeds 1/2/3): fixed σ: not reached (final f = 6.8e-05, 6.2e-05, 3.8e-05 after 20,000); 1/5 rule: **735, 726, 807**; CMA-ES: **1280, 1330, 1270**.
- Ellipsoid: fixed σ not reached (f = 4.5e+01, 4.7e+01, 3.0e+01); 1/5 rule not reached in 60,000 (f = 3.3e+01, 1.5e+01, 8.7e+00); CMA-ES: **5780, 5360, 5840**.
- Rotated ellipsoid: fixed σ not reached (f = 4.2e+01, 2.8e+01, 3.1e+01); 1/5 rule not reached (f = 5.8e+00, 5.9e+00, 3.2e+00); CMA-ES: **6030, 5610, 5650**.
- CMA defaults printed for n = 10: λ = 10, μ = 5, μ_eff = 3.167, c_σ = 0.2844, d_σ = 1.284, c_c = 0.295, c₁ = 0.01528, c_μ = 0.02355.
- Condition number of the learned C at stop (seed 1): ellipsoid **7.77e+05**, rotated ellipsoid **9.16e+05** — close to the Hessian's 10⁶, consistent with C approaching the inverse Hessian up to a factor (claim 18).
- Part 3 (antithetic ES gradient on the sphere in d = 100, σ = 0.01): cosine with the true gradient 0.212 (5 pairs, 10 evaluations), 0.574 (50 pairs), 0.903 (500 pairs), 0.992 (5000 pairs, 10,000 evaluations).

**Readings the prose may make:**
- On the round sphere the simple (1+1)-ES with the 1/5 rule needs fewer evaluations than CMA-ES (about 730–810 vs 1270–1330 here): learning a covariance does not pay when there is nothing to learn. Fixed σ never gets close (cf. HAA Fig. 2).
- On the ill-conditioned ellipsoid one isotropic step size cannot fit all axes; the 1/5-rule ES is still at f between about 3 and 33 after 60,000 evaluations, while CMA-ES reaches 10⁻⁸ in under 6,000. Rotation barely changes CMA-ES's cost (5,610–6,030), illustrating its rotation invariance (claim 29). For the isotropic (1+1)-ES rotation changes nothing in distribution either; its different numbers on the two ellipsoids are random variation, not a rotation effect.
- Part 3: the ES estimate is a noisy random-direction finite difference; in 100 dimensions it takes hundreds of evaluations per step before it points close to the true gradient — the dimension cost Salimans §3.2 mentions, which they offset with parallel workers.
- Do not generalise: three seeds, one dimension, two test functions, a simplified CMA-ES.

## Exercises (≥4, with full answers)

1. **Understanding.** In a (μ, λ)-ES with μ = 3, λ = 12, which individuals can become next generation's parents? And in a (3 + 12)-ES?
   *Answer:* Comma: the best 3 of the 12 offspring only — parents die after one generation, so the best value can get worse. Plus: the best 3 of the 15 parents and offspring together — elitist, the best never gets worse [HAA 2015 §2.1].

2. **Hand calculation (1/5 rule).** With n = 10 and d = √(n+1) ≈ 3.317, by what factor does Algorithm 1 multiply σ after one success, and after one failure? What happens to σ over 1 success and 4 failures?
   *Answer:* Success: exp((1 − 0.2)/3.317) = exp(0.2412) ≈ 1.273. Failure: exp(−0.2/3.317) = exp(−0.0603) ≈ 0.9415. Over 1 success + 4 failures the exponents sum to (0.8 − 4×0.2)/d = 0, so σ returns exactly to its start: a 1-in-5 success rate is the balance point [HAA 2015 §3.1].

3. **Hand calculation (CMA defaults).** For n = 10 compute λ, μ and the preliminary weight of the best point, and check against the example's printed defaults.
   *Answer:* λ = 4 + ⌊3 ln 10⌋ = 4 + ⌊6.91⌋ = 10; μ = ⌊10/2⌋ = 5. w′₁ = ln(5.5) − ln 1 ≈ 1.705; the five preliminary weights are about 1.705, 1.012, 0.606, 0.319, 0.095, summing to ≈ 3.737, so normalised w₁ ≈ 0.456. μ_eff = 1/Σwᵢ² ≈ 3.17, matching the printed 3.167 [Hansen Table 1].

4. **Hand calculation (antithetic ES on the sphere).** For F(θ) = ‖θ‖², show F(θ + σε) − F(θ − σε) = 4σ θᵀε, and deduce the expected value of the estimator ĝ in Equation 7.
   *Answer:* ‖θ + σε‖² − ‖θ − σε‖² = (θᵀθ + 2σθᵀε + σ²εᵀε) − (θᵀθ − 2σθᵀε + σ²εᵀε) = 4σθᵀε. So ĝ = (1/(2nσ)) Σ 4σ(θᵀεᵢ)εᵢ = (2/n) Σ εᵢεᵢᵀθ, and since E[εεᵀ] = I, E[ĝ] = 2θ = ∇F(θ): unbiased, but with few samples in high dimension it is noisy (example Part 3: cosine 0.212 with 5 pairs in d = 100).

5. **Boundary / counterexample.** "CMA-ES is always better than a (1+1)-ES." Use the example to refute or support this.
   *Answer:* Refuted on the sphere: the 1/5-rule (1+1)-ES needed 726–807 evaluations versus CMA-ES's 1270–1330. CMA-ES wins clearly on the ill-conditioned and rotated ellipsoids (5360–6030 evaluations versus not reaching 10⁻⁸ in 60,000). Covariance learning pays when the landscape has scale differences or correlations to learn [Hansen §5].

6. **Transfer / method choice.** You must tune 5,000 policy-network weights by RL; episodes are long and rewards arrive only at the end; you have 1,000 CPU cores but no GPU. Is OpenAI-style ES a reasonable candidate, and what would make you doubt it?
   *Answer:* Plausible: Salimans et al. argue ES suits long horizons, delayed rewards and no value function (variance independent of T), needs only scalar communication between workers, and scaled linearly to 1,440 cores on Humanoid [Salimans §3.1, §2.1, §4.3]. Doubts: it used 3–10× more data than A3C on Atari and up to ~10× more than TRPO on hard MuJoCo tasks; it needed reparameterisations such as virtual batch normalization to be reliable; and its finite-difference nature costs more as the intrinsic dimension grows [Salimans §1, §2.2, §3.2, §4.1]. With cheap simulation and many cores it is worth trying; with expensive samples a policy-gradient method may be better. Full CMA-ES is a poor fit at 5,000 dimensions because C has (n² + n)/2 ≈ 12.5 million entries [HAA 2015 §2.4] — present this as an arithmetic remark, not a claim from the sources about CMA-ES limits.

## Chinese terminology

| English | Chinese |
|---|---|
| evolution strategy (ES) | 进化策略 |
| evolutionary computation / evolutionary algorithm | 进化计算 / 进化算法 |
| black-box optimisation | 黑箱优化 |
| candidate solution | 候选解 |
| objective / fitness function | 目标函数 / 适应度函数 |
| parent / offspring | 父代 / 后代 |
| plus-selection / comma-selection | 加号选择 / 逗号选择 |
| truncation selection | 截断选择 |
| elitist | 精英式（精英保留） |
| recombination (intermediate / weighted) | 重组（中间重组 / 加权重组） |
| mutation | 变异 |
| step size | 步长 |
| isotropic | 各向同性 |
| 1/5th success rule | 1/5 成功规则 |
| success probability | 成功概率 |
| self-adaptation | 自适应（自我适应） |
| selection noise | 选择噪声 |
| derandomized | 去随机化 |
| cumulative step-size adaptation (CSA) | 累积步长自适应（CSA） |
| covariance matrix adaptation (CMA-ES) | 协方差矩阵自适应（CMA-ES） |
| covariance matrix | 协方差矩阵 |
| multivariate normal distribution | 多元正态分布 |
| eigendecomposition | 特征分解 |
| evolution path / conjugate evolution path | 进化路径 / 共轭进化路径 |
| rank-one update / rank-μ update | 秩一更新 / 秩 μ 更新 |
| variance effective selection mass μ_eff | 方差有效选择质量 μ_eff |
| recombination weights | 重组权重 |
| active CMA (negative weights) | 主动 CMA（负权重） |
| ill-conditioned / condition number | 病态 / 条件数 |
| Hessian / inverse Hessian | 海森矩阵 / 海森矩阵的逆 |
| quasi-Newton method | 拟牛顿法 |
| separable / non-separable | 可分 / 不可分 |
| invariance | 不变性 |
| sphere function / ellipsoid function | 球函数 / 椭球函数 |
| natural evolution strategies (NES) | 自然进化策略（NES） |
| natural gradient | 自然梯度 |
| score-function estimator | 得分函数估计量 |
| antithetic (mirrored) sampling | 对偶采样（镜像采样） |
| fitness shaping | 适应度整形 |
| finite differences | 有限差分 |
| virtual batch normalization | 虚拟批归一化 |
| policy gradient | 策略梯度 |
| frame-skip | 跳帧 |
| sample complexity / data efficiency | 样本复杂度 / 数据效率 |
| function evaluation | 函数评估 |

## Outline of the six sections

1. **intuition** — Plain summary: an ES keeps a cloud of guesses around a centre; it samples guesses, keeps the best, moves the centre, and — the key part — keeps adjusting how wide and in which directions the cloud spreads. It needs only scores, no gradients. Example first: the 1/5 rule in words (claims 9–12), then one sentence on history (claims 1, 4) and the plus/comma notation (claim 5), naming `evolutionary-computation`. Link `hill-climbing` (the (1+1)-ES is a randomised hill climber with step control) and `gradient-descent` for contrast.
2. **theory** — Notation and selection (claims 5–8); step-size control: 1/5 rule with Equation 1 (claims 10–12), self-adaptation and its selection-noise problem (claims 13–14); CMA-ES (claims 15–29) with Equations 2–5, the inverse-Hessian intuition (link `newton-method`, `gaussian`, `eigenvalues`), rank-one vs rank-μ, CSA, defaults and the simplification note; NES link (claim 30) and the Salimans estimator with Equation 6 (claims 31–32), linking `policy-gradients` / `reinforce`.
3. **implementation** — The example: setup, the "positive weights only" simplification, the budget disclosure, then Parts 1–3 numbers and readings.
4. **limitations** — 1/5 rule mostly superseded (claim 10); self-adaptation's selection noise (claim 14); CSA fails on very noisy functions (claim 24); step-size control does not prevent local optima (claim 28); covariance has (n² + n)/2 parameters (claim 8); the optimal-C assumption lacks a rigorous proof (claim 18); ES-for-RL data inefficiency, brittleness without reparameterisation, dimension cost (claims 34, 36, 38–39); toy results are not benchmarks.
5. **exercises** — the six above.
6. **research** — Active CMA and restarts with growing populations (claims 26–27); NES and the natural-gradient view (claim 30); ES for RL: parallelism, exploration (gaits), frame-skip invariance, the variance argument, with compute caveats (claims 33–41). Link `bayesian-optimization`, `hyperparameter-search`, `trpo`, `exploration-exploitation`; siblings `neuroevolution`, `genetic-algorithms`, `particle-swarm` as inline code.

## Pitfalls for the writer

- Do not say "ES beat RL". Salimans et al.: better than A3C on 23 Atari games and worse on 28; 3–10× more data than A3C; up to ~10× more timesteps than TRPO on hard MuJoCo tasks. The 1-hour Atari result used 720 CPUs and 1 billion frames; the 10-minute Humanoid used 1,440 cores. Always pair speed claims with this compute.
- "Comparable compute to A3C's 1-day results" is their estimate (no backprop, no value function) — attribute it.
- Do not present the 1/5 rule as the current state of the art (HAA: mostly superseded).
- The CMA-ES in the example is simplified (positive weights only); Hansen's 2016+ default uses negative weights. Say so next to the code and numbers.
- Equation 5 in this sheet is the positive-weight form; if the writer shows the tutorial's full Eq. 47, it must include w°ᵢ and the sum over λ — better not to.
- Rechenberg 1973, Schwefel 1977 and Beyer & Schwefel 2002 were not read; attribute history only "as Hansen et al. (2015) describe".
- "n" means dimension in CMA-ES equations but number of perturbations in Salimans' Algorithm 1 — flag it in the text.
- The condition numbers 7.77e+05 and 9.16e+05 are single runs (seed 1); say "close to 10⁶", not "equal".
- Salimans et al. report the humanoid "solved" as reaching a score of 6000 (Fig. 1 caption: time to reach a score of 6000) — use that wording if the threshold is mentioned.

## Checker corrections (independent check, 2026-12-10)

- Exercise 3: ln(5.5) − ln 4 = 0.3185, so the fourth preliminary weight rounds to 0.318 (not 0.319) and the five weights sum to about 3.736 (not 3.737). w₁ ≈ 0.456 and μ_eff ≈ 3.167 are unchanged.
- Pitfall "up to ~10× more timesteps than TRPO": Salimans et al. §1 and §4.1 say no more than / less than 10× the data on the hard tasks (Hopper, Walker2d); Table 1's 100% ratios are 6.94 and 7.88. The article says "less than 10 times". Likewise "3–10× more data than A3C" is their "between 3x and 10x as much data" to match A3C's final performance on most Atari games.
- Worked-example reading on rotation invariance: the rotated-ellipsoid runs start at the same unrotated point (1, …, 1), so they are not an exactly equivalent setup; the near-equal CMA-ES costs are "consistent with" rotation invariance rather than a demonstration of it.
- Source access: on 2026-12-10 the HAL PDF URL returned gateway timeouts and then a bot check, so the checker read the same author version (es-overview-2015.pdf, dated 11 Feb 2015) from Hansen's own homepage at polytechnique.fr; HAL's copy itself was not compared byte for byte.
