# scientific-discovery — fact sheet (batch 019)

## Scope

**This article answers:** where machine learning enters the scientific loop of hypothesis, experiment and analysis, across fields: surrogate models that stand in for slow experiments, active learning and Bayesian optimization that choose the next experiment, closed-loop ("self-driving") laboratories that run the loop with robots, and equation discovery (symbolic regression, sparse regression) that turns data into compact candidate laws. It then covers the limits: leakage and reproducibility of ML-based science, interpretability, identifiability (several laws fit the same data), and what should count as a discovery. Domain details are left to the published domain articles.

**Neighbouring topics (catalogue IDs):**
- Published, link: `active-learning`, `bayesian-optimization`, `gaussian-processes`, `ucb`, `exploration-exploitation`, `lasso`, `polynomial-regression`, `overfitting`, `interpretable-models`, `reproducibility`, `data-leakage`, `out-of-distribution`, `causal-inference`, `protein-structure`, `materials-discovery`, `drug-discovery`, `weather-forecasting`, `climate-ai`, `genomics-ai`, `automated-theorem-proving`.
- Batch-019 siblings, inline code only: `theorem-proving-applications`.
- Unpublished catalogue topics, inline code: `genetic-programming`.

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `udrescu-tegmark-ai-feynman-2020-scoped-019` (new) | S.-M. Udrescu, M. Tegmark, "AI Feynman: a Physics-Inspired Method for Symbolic Regression", arXiv:1905.11481v2 (15 Apr 2020); header states "Published in Science Advances, 6:eaay2631, April 15, 2020". pdftotext. Read: abstract, §I, §II A–F (overall algorithm, six simplifying properties, dimensional analysis, polynomial fit, brute force with description length, neural-network tests for symmetry and separability, setting variables equal, extra transformations, Table II), §III A–E (Feynman database, comparison with Eureqa, data size, noise, bonus mysteries and the two failures), §IV conclusions. Tables IV–V skimmed only (text extraction scrambled them). |
| `brunton-sindy-2015-scoped-019` (new) | S. L. Brunton, J. L. Proctor, J. N. Kutz, "Discovering governing equations from data: Sparse identification of nonlinear dynamical systems", arXiv:1509.03580v1 (11 Sep 2015). Read: abstract, §1, §2 (2.1 symbolic regression, 2.2 sparse representation/LASSO), §3 SINDy and §3.1 algorithm with noise (sequential thresholded least squares, derivative de-noising), §5 discussion. Not read: §4 examples (Lorenz figure/table only glimpsed in garbled extraction), appendices. |
| `burger-mobile-chemist-2020-scoped-019` (new) | B. Burger et al. (A. I. Cooper corresponding), "A mobile robotic chemist", Nature 583, 237–241 (2020), peer-reviewed accepted author manuscript on Strathprints. Read: abstract and full main text (robot platform, hole-scavenger screen, five hypotheses, 10-variable search, Bayesian optimization with GP and batched UCB "capitalist" acquisition, results, in-silico runs, time comparison, limitations), acknowledgements, Methods "Robot specifications". Not read: rest of Methods, Extended Data, Supplementary Information. |
| `kapoor-narayanan-leakage-2023-scoped-018` (reuse, unchanged row) | Re-fetched 2026-12-04 from NSF PAR (purl 10513990), pdftotext. Re-read: highlights, in brief, summary, introduction (scope: ML-based science; definition of reproducible; definition of leakage), results through the taxonomy L1–L3.3 (pp. 1–5), conclusions. Not re-read this time: model info sheets, civil-war case study details, discussion D1–D5 / R1–R5. |

Not read (not cited): H. Wang et al., "Scientific discovery in the age of artificial intelligence", Nature 620, 47–60 (2023) — publisher copy paywalled; the MIT DSpace author manuscript returned an HTTP 429 web-firewall page, so I stopped. R. D. King et al., "The automation of science", Science 324 (2009) — no authorized open copy found. Schmidt & Lipson 2009 (only as described inside the SINDy paper). The A-Lab papers are covered by the published `materials-discovery` article and not re-read here.

Notes consulted: none from the user's Obsidian vault.

## Key claims

1. Symbolic regression means finding a symbolic expression that matches data from an unknown function; Udrescu & Tegmark cite Kepler's four years and about 40 failed attempts before finding Mars' elliptical orbit as an example. [feynman §I]
2. If f is a linear combination of known functions, symbolic regression reduces to linear equations; in general the number of candidate strings grows exponentially with length, so naive enumeration can take longer than the age of the universe. [feynman §I]
3. AI Feynman exploits properties common in physics formulas: known units, low-order polynomial parts, compositionality, smoothness, symmetry, separability; it combines dimensional analysis, polynomial fitting, brute-force search and neural-network tests for symmetry and separability, recursively splitting problems. [feynman §II A]
4. Its brute-force module tries expressions in order of increasing length in reverse Polish notation and picks the winner by a description length that trades string rank against fitting error, to avoid overfitting in the discrete space of formulas. [feynman §II D]
5. On 100 equations from the Feynman Lectures it found all 100, against 71% for Eureqa (the abstract says previously available software "cracks only 71"; the conclusions section says 68% — an internal inconsistency); on 20 harder "bonus" equations it found 90% against 15%. [feynman abstract, §III B, §IV]
6. The 100 basic equations served as a training set for tuning the algorithm; the bonus equations were tried after hyper-parameters were finalized. [feynman §III E]
7. Most equations were still recovered with relative noise of 10^-4 or less, almost half at 10^-2; complex equations needing the neural network required more data and less noise. [feynman §III C–D, §IV]
8. A candidate counts as correct if symbolic simplification of the difference with the true formula gives 0. [feynman §III A]
9. The authors close by looking forward to a computer discovering a useful, previously unknown physics formula — i.e., the benchmark is rediscovery of known laws. [feynman §IV]
10. SINDy assumes the dynamics have only a few important terms (sparse in a library of candidate functions) and uses sparse regression to pick them, yielding parsimonious models that balance complexity and accuracy. [sindy abstract, §3]
11. SINDy builds a library Θ(X) of candidate functions (polynomials, trigonometric terms), solves Ẋ = Θ(X)Ξ for sparse Ξ by LASSO or sequential thresholded least squares, and may need to de-noise derivatives. [sindy §2.2, §3, §3.1]
12. Brunton et al. describe Schmidt and Lipson's genetic-programming symbolic regression as a breakthrough but expensive, poorly scaling and prone to overfitting unless complexity is balanced (Pareto front). [sindy §1, §2.1]
13. Open problems named by Brunton et al. include choosing the right function space; data science "is not a panacea". [sindy §5]
14. Burger et al.'s mobile robot ran autonomously for 8 days, performing 688 experiments in a 10-variable space driven by batched Bayesian optimization, and found photocatalyst mixtures six times more active than initial formulations. [burger abstract]
15. The search encoded five hypotheses (dyes, pH, ionic strength, surfactants, sodium disilicate) at once; the space had more than 98 million points. [burger main text]
16. The optimizer used Gaussian-process regression as a surrogate with uncertainty and a batch of upper-confidence-bound acquisitions with varying greed. [burger main text]
17. The robot rejected dyes and surfactants (contrary to two hypotheses) after about 150 experiments; the best mixture reached 21.05 µmol/h versus a 3.36 ± 0.30 µmol/h baseline. [burger main text]
18. In 100 in-silico searches from random starts, about 160 virtual experiments were needed on average to reach 95% of the global maximum. [burger main text]
19. The authors estimate the autonomous workflow 1000× faster than manual methods; building it took about 2 years. [burger main text]
20. Limitations they state: the Bayesian optimization is "blind" (no chemical knowledge, theory or physical models) and the system does not generate and test hypotheses by itself. [burger main text]
21. Kapoor & Narayanan define ML-based science as making a scientific claim using an ML model's performance as evidence; they found leakage affecting at least 294 papers across 17 fields (a lower bound). [kapoor summary, introduction]
22. Leakage is a spurious relationship between features and target arising from data collection, sampling or pre-processing; their taxonomy: L1 no clean train/test separation, L2 illegitimate features, L3 test set not drawn from the distribution of scientific interest (temporal leakage, non-independence, sampling bias). [kapoor introduction, taxonomy]
23. In civil-war prediction, complex ML models' claimed superiority over logistic regression disappeared once leakage was fixed. [kapoor summary]

## Equations

Next experiment by upper confidence bound (as in GP-UCB; used in our toy with κ = 2):
$$x_{t+1}=\arg\max_{x}\big[\mu_t(x)+\kappa\,\sigma_t(x)\big]$$
μ_t, σ_t: surrogate (GP) posterior mean and standard deviation after t experiments; κ ≥ 0 weighs exploration.

Constant fit and selection score for a candidate law g with size s (our BIC-style criterion; AI Feynman uses a description length instead):
$$\hat k=\frac{\sum_i g(x_i)\,y_i}{\sum_i g(x_i)^2},\qquad \mathrm{score}(g)=\frac{n}{2}\ln\Big(\frac1n\sum_i\big(y_i-\hat k\,g(x_i)\big)^2\Big)+s\ln n$$
Lower score wins.

## Worked example (example.py; synthetic; about 3 s)

Part 1: planted law y = 2.5·a·b/c², a,b uniform [1,5], c uniform [1,5], multiplicative Gaussian noise. Bottom-up enumeration of expressions over {a, b, c, square, ×, ÷, +, −} up to 6 nodes, keeping one expression per distinct output vector (up to scale): 1706 distinct expressions.
- n = 200, 1% noise: winner (a*(b/(c)^2)), k = 2.512, score −455.8; runner-up ((a+b)/c)^2 score −24.6; error of winner on fresh data 0.005.
- Sweep (10 runs each; "recovered" = winner proportional to the true law on fresh data): n=200 noise 1% 10/10 (median error 0.002); 10% 10/10 (0.015); 30% 8/10 (0.061); n=20 noise 10% 8/10 (0.062); 30% 0/10 (0.478).
- Narrow range c ∈ [2.0, 2.05], n = 200, 5% noise, 10 runs: a*b wins 8/10 (median error 0.730 when used for c ∈ [1,5]); the planted form wins 2/10 (0.003). First run's top three: a*b −227.0, a*b/c −225.4, a*b/c² −223.9.
- Design changes after seeing results (disclose in article): success criterion first was "fresh-data error < 1%" (gave 2/10 at 10% noise because it mixed form and constant), changed to the proportionality check; narrow range first tried [2.0, 2.1] with 3% noise, where the planted form still won one illustrative run; narrowed to [2.0, 2.05] with 5% noise and ran 10 seeds.

Part 2: 1-D response 0.6·exp(−((x−0.25)/0.12)²) + exp(−((x−0.78)/0.04)²), max 1.000 at x = 0.78, noise sd 0.05; 25 experiments including 3 shared random starts; 50 repeats.
- random: mean best/true 0.805; reached 95% of optimum in 14/50; median runs to reach: never.
- GP + UCB (RBF length 0.08, κ = 2): 0.971; 45/50; median 14 runs.

## Exercises (with answers)

1. (Understanding) Why does a GP-UCB loop find the narrow peak more often than random choice with the same budget? Answer: it uses past results: the mean steers toward promising regions, the uncertainty term sends trials to unexplored regions; random choice ignores both. Toy: 45/50 vs 14/50 reach 95%.
2. (Hand calculation) n = 100. Law A has size 3 and MSE 0.040; law B has size 6 and MSE 0.035. Which wins? Score A = 50 ln 0.040 + 3 ln 100 = −160.94 + 13.82 = −147.13; B = 50 ln 0.035 + 6 ln 100 = −167.62 + 27.63 = −139.99. A wins: the 6.68 gain in fit is smaller than the 13.82 extra penalty. UCB: candidates (μ, σ) = (0.70, 0.05) and (0.55, 0.12): κ = 2 gives 0.80 vs 0.79 (first); κ = 3 gives 0.85 vs 0.91 (second).
3. (Boundary) In the narrow-range run, a*b wins. Was a law discovered? Answer: a law that fits the measured range, not the planted one; it fails by 0.730 relative error outside. Identifiability needs data that vary c; design the next experiment to vary c widely. The selection score cannot tell you about regions you did not sample.
4. (Evidence judgment) A paper claims a model "discovers" which patients will respond to a drug with near-perfect accuracy. What do you check? Answer: Kapoor & Narayanan's leakage types: separate train/test throughout pre-processing and feature selection (L1), no features unavailable at prediction time (L2), test drawn from the population of interest, temporal order, no same-patient splits (L3); independent replication; whether the claim is about prediction or mechanism.
5. (Transfer) You have time series from a mechanical system and want an interpretable model. Symbolic regression, SINDy or a neural surrogate? Answer: SINDy if you can choose a library of candidate terms and estimate derivatives (sparse, fast, interpretable); brute-force/AI-Feynman-style search for compact algebraic laws with known units; a neural surrogate when you only need predictions to choose experiments. Check the found law on new conditions.

## Chinese terminology

| English | Chinese |
|---|---|
| scientific discovery | 科学发现 |
| hypothesis–experiment loop | 假设–实验循环 |
| surrogate model | 代理模型 |
| active learning | 主动学习 |
| Bayesian optimization | 贝叶斯优化 |
| Gaussian process | 高斯过程 |
| acquisition function | 采集函数 |
| upper confidence bound (UCB) | 置信上界（UCB） |
| closed-loop / self-driving laboratory | 闭环实验室 / 自动驾驶实验室 |
| symbolic regression | 符号回归 |
| equation discovery | 方程发现 |
| dimensional analysis | 量纲分析 |
| separability / symmetry | 可分离性 / 对称性 |
| description length | 描述长度 |
| sparse regression | 稀疏回归 |
| candidate function library | 候选函数库 |
| identifiability | 可辨识性 |
| data leakage | 数据泄漏 |
| ML-based science | 基于机器学习的科学 |
| photocatalyst | 光催化剂 |
| hydrogen evolution rate | 产氢速率 |

## Pitfalls for the writer

- AI Feynman's results are rediscovery of known textbook equations; the 100 basic equations were also its tuning set. Quote 71% (abstract and §III B) and note the 68% in the conclusions.
- Burger et al.'s "1000 times faster" is the authors' estimate of researcher time; "six times" is relative to the initial formulation baseline.
- Do not attribute claims to Wang et al. 2023 or King et al. 2009: not read.
- Do not repeat domain results (AlphaFold, GNoME, weather models); link the domain articles.
- The toy's BIC-style score is ours; AI Feynman uses a description length; SINDy uses a sparsity threshold.
- The toy's "recovery" is of a planted law inside the grammar; real laws may be outside the grammar.

## Checker corrections (independent AI check, 2026-12-04)

- SINDy: the arXiv v1 preprint (2015) is what was read; Crossref shows the journal version in PNAS 113(15), 3932–3937 (2016). The history paragraph now gives both dates; the PNAS version was not read.
- AI Feynman describes Eureqa as commercial software implementing a genetic algorithm; the article now says that instead of "genetic-programming tool". The 71% (abstract, §III B) versus 68% (§IV A) mismatch is confirmed as stated.
- Burger et al.: "six times" is the authors' comparison with the starting conditions; the 3.36 µmol/h figure is the baseline of P10 with L-cysteine alone. The article now attributes the ratio and names the baseline.
- Kapoor and Narayanan: the claim that pitfalls spread to all fields using ML is the authors' argument in their conclusions; the article now attributes it as such.
- Toy wording: the "mean best" figure in Part 2 is the best true yield among the points tried, and the expression enumeration deduplicates outputs up to a positive constant factor; both are now stated.
