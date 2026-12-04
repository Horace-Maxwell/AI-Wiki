# causal-discovery — research fact sheet (batch 017)

Catalogue: `causal-discovery|因果发现|Causal discovery` (causal group, `src/data/catalogue.txt` line 827).
Researched 2026-12-03 by a Claude research-and-writing subagent. Fact cutoff 2026-09-04. Newest source read: Glymour, Zhang & Spirtes (June 2019). No claims about current tools or benchmarks beyond what the sources say.

## Scope

**This article answers:** what causal discovery (causal structure learning) is — estimating a causal graph from data rather than assuming it; why extra assumptions are always needed (non-uniqueness); the two classical families: constraint-based search (PC; FCI for hidden confounders) under the causal Markov and faithfulness assumptions, which recovers only a Markov equivalence class (CPDAG), and score-based search (BIC, GES); functional-causal-model methods (LiNGAM, additive noise models) that can orient edges within an equivalence class using non-Gaussianity or nonlinearity; the role of conditional-independence tests (partial correlation is a linear-Gaussian tool); interventions and multiple environments; practical guidance and failure modes.

**Belongs to neighbours (link, do not re-teach):**
- `causal-graphs` (published) — d-separation, causal Markov, faithfulness definition, Markov equivalence basics. Link heavily; here only what search needs.
- `structural-causal-models` (published) — assignments, noise, interventions; independent mechanisms.
- `bayesian-networks` (published) — factorization; score-based learning of non-causal networks.
- `ica` (published) — independent component analysis, the engine of LiNGAM. Link.
- `independence`, `hypothesis-testing`, `covariance-correlation` (published) — tests, partial correlation basics.
- `do-calculus`, `randomized-experiments`, `confounding` (published) — what to do once a graph is known; experiments as the alternative.
- `correlation-causation` (published).

## Kind and level

- kind: `concept`
- level: `intermediate`

## Sources actually read

| id | what |
|---|---|
| `peters-janzing-scholkopf-eci-2017-scoped-016` | Existing ID reused unchanged. For this topic: Ch. 4 opening and §4.1.1–4.1.4 pp. 43–51 (non-uniqueness Prop. 4.1; ICM intuition; LiNGAM Theorem 4.2, Fig. 4.1, Darmois–Skitovič; ANM Definition 4.4, Theorem 4.5 statement); §4.2.1 pp. 62–64 (RESIT-style procedure, Fig. 4.5, HSIC, caveats); §6.5 pp. 102–103 (Definition 6.24, Lemma 6.25, Fig. 6.4) and pp. 107–108 (Definition 6.33, Example 6.34); Ch. 7 opening pp. 135–136 (Prop. 7.1); §7.1.1–7.1.6 pp. 136–142 (Lemma 7.2; ANM Table 7.1; equal-variance Prop. 7.5; LiNGAM Theorem 7.6; nonlinear Gaussian Theorem 7.7; environments and invariance); §7.2 opening and §7.2.1–7.2.2 pp. 142–151 (pcalg; structural Hamming distance; Lemma 7.8; PC; orientation; Meek; SAT; CI tests; Kalisch–Bühlmann consistency; Example 7.9; BIC eq. 7.7; DAG counts; GES; NP-hardness; exact methods); §9.4.2 pp. 183–184 (FCI); Appendix A.2 pp. 216–218 (tests; Fisher z mentioned; HSIC; median heuristic). |
| `shimizu-lingam-2006-scoped-017` | S. Shimizu, P. O. Hoyer, A. Hyvärinen, A. Kerminen, "A Linear Non-Gaussian Acyclic Model for Causal Discovery", JMLR 7 (2006) 2003–2030. Read: abstract, §1 pp. 2003–2004 (Fig. 1), §2 pp. 2004–2005 (three assumptions; causal sufficiency; faithfulness not required; covariance-only methods cannot distinguish x1→x2 from x2→x1), §3 pp. 2006–2007 (x = Bx + e, x = Ae, ICA, permutation and scaling indeterminacies), §4 Algorithm A pp. 2007–2008 (five steps; FastICA; local minima caveat), §9 Conclusions p. 2022. Not read: §§5–8, appendices. |
| `glymour-zhang-spirtes-review-2019-scoped-017` | C. Glymour, K. Zhang, P. Spirtes, "Review of Causal Discovery Methods Based on Graphical Models", Frontiers in Genetics 10:524 (published 4 June 2019), 15 pp. + refs. Read: abstract; §1 pp. 1–2; §2 pp. 2–3 (DGCM definition, d-separation, Markov, faithfulness, MEC); §3 pp. 3–5 (pointwise vs uniform consistency; PC steps 1–6 with Fig. 1; CPDAG; tens of thousands of variables for sparse graphs; CI graph vs causal graph; FCI with Fig. 2; GES); §4 opening and §4.1 pp. 5–7 (FCM definition, non-identifiability without restrictions, LiNGAM, PNL, ANM, Fig. 3 asymmetry); §5 Arabidopsis example p. 9 (as summarised); §6 opening p. 9; §7 guidelines 1–10 pp. 10–12; §8 Conclusion and Table 1 pp. 12–13. Not read: §4.2 onwards in detail, §6.1–6.2 details, §5 other examples. |

Not read (cited only as reported): Spirtes, Glymour & Scheines (2000/2001 book), Pearl 2009, Chickering 2002/2003 (GES), Verma & Pearl 1991, Meek 1995, Kalisch & Bühlmann 2007, Hoyer et al. 2009, Zhang & Hyvärinen 2009, Peters & Bühlmann 2014, Peters et al. 2014/2016, Gretton et al. 2008, Mooij et al. 2016, Stekhoven et al. 2012, Ramsey & Bryan 2018, Colombo et al. 2012, Ogarrio et al. 2016.

Abbreviations: ECI = Peters, Janzing & Schölkopf 2017; S = Shimizu et al. 2006; G = Glymour, Zhang & Spirtes 2019.

## Key claims

**What and why**
1. Causal discovery (causal structure search) finds causal relations by analysing statistical properties of observational data, used when interventions are difficult or impossible. [G abstract; §1 p. 1]
2. Without restrictions the structure is not identifiable: every joint distribution of two real variables admits an SCM in both directions (Prop. 4.1); for d variables, a distribution Markov to a graph G (e.g. any complete DAG) can be generated by an SCM with that graph (Prop. 7.1). Extra assumptions are required. [ECI §4.1.1 p. 44; Ch. 7 pp. 135–136]
3. Glymour et al. frame search as statistical estimation of parameters describing a graph; constraint-based search under faithfulness has in general only pointwise consistency, with no finite-sample error probabilities or confidence intervals for the structure; uniform consistency needs stronger assumptions (Kalisch & Bühlmann, as reported). [G §3 p. 3]

**Constraint-based search**
4. Under the Markov condition and faithfulness there is a one-to-one correspondence between d-separations and conditional independences, so the Markov equivalence class (represented by a CPDAG) is identifiable, but Markov-equivalent graphs cannot be distinguished. [ECI §7.1.1 p. 136; Lemma 7.2]
5. Two DAGs are Markov equivalent iff they have the same skeleton and the same immoralities (v-structures A→B←C with A, C non-adjacent) (Verma & Pearl 1991, as reported). [ECI Lemma 6.25 p. 102]
6. Faithfulness: A ⫫ B | C ⇒ A ⫫_G B | C, the converse of the global Markov condition; it fails if paths cancel (Example 6.34: a·b + c = 0); Spirtes et al. show for linear models this happens with probability zero when coefficients are drawn from positive densities (as reported). [ECI Def. 6.33, Ex. 6.34 pp. 107–108]
7. Lemma 7.8: two nodes are adjacent iff no subset of the others d-separates them; non-adjacent nodes are d-separated by the parents of one of them. IC and SGS search all subsets. [ECI §7.2.1 p. 144]
8. PC (named after Peter Spirtes and Clark Glymour) starts from a complete undirected graph, increases the conditioning-set size from 0, and only conditions on subsets of current neighbours, which saves time for sparse graphs. [ECI pp. 143, 145]
9. Orientation: for X − Z − Y with X, Y non-adjacent, orient X → Z ← Y iff Z is not in the separating set; further edges are oriented by Meek's rules (complete). [ECI p. 145] Glymour et al.'s rule: A → B − C with A, C non-adjacent ⇒ B → C (orientation propagation); some edges may stay undirected. [G §3.1 pp. 3–4]
10. If CI decisions are correct, PC converges to the true MEC assuming causal Markov, faithfulness, i.i.d. samples and no unmeasured confounders; for sparse graphs it is feasible on at least tens of thousands of variables in linear or multinomial cases. [G §3.1 p. 4]
11. PC output differs from a conditional-independence (partial correlation) graph: in Glymour et al.'s example X and Y are marginally independent but dependent given the rest, so a CI graph joins them. [G §3.1 p. 4]
12. CI testing in practice: tests are asymmetric, the significance level becomes a tuning parameter, results can contradict each other; nonparametric CI tests are hard; for Gaussian data one tests vanishing partial correlation, and PC with such tests is consistent for the CPDAG (Kalisch & Bühlmann 2007, as reported). [ECI p. 146]
13. Partial correlation is neither necessary nor sufficient for conditional independence outside the Gaussian case (Example 7.9). [ECI pp. 146–147]
14. FCI tolerates and sometimes detects unmeasured common causes; it outputs a PAG, and its results are asymptotically correct with confounders; PC's neighbour trick is not sufficient with hidden variables. [ECI §9.4.2 p. 184; G §3.2 pp. 4–5]

**Score-based search**
15. Score-based methods assign a score (e.g. BIC = log-likelihood − (#parameters/2) log n) to each DAG and search for the best; the number of DAGs grows super-exponentially (3, 25, 543 for 2, 3, 4 variables); finding the best-scoring DAG is NP-hard in general (Chickering 1996, as reported). [ECI §7.2.2 pp. 148–150]
16. GES (Chickering, as reported) searches over equivalence classes with BIC: starts from the empty graph, adds edges until no improvement, then removes edges. [ECI p. 150; G §3.3 p. 5] In the large-sample limit PC and GES converge to the same MEC under nearly the same assumptions; on finite samples they can differ. [G §3.3 p. 5]
17. In linear-Gaussian models two graphs are distribution-equivalent iff Markov-equivalent. [ECI p. 150]

**Functional causal models**
18. LiNGAM (Shimizu et al.): linear acyclic model x_i = Σ b_ij x_j + e_i + c_i with independent non-Gaussian disturbances of non-zero variance and no unobserved confounders; then the full causal structure including all coefficients is identifiable, without a known causal order and without assuming faithfulness. [S abstract; §2 pp. 2004–2005]
19. With Gaussian disturbances, covariance-only methods cannot prefer x1 → x2 over x1 ← x2. [S §2 p. 2005]
20. LiNGAM estimation: write x = Bx + e, so x = Ae with A = (I − B)⁻¹ — an ICA model; ICA recovers A up to permutation and scaling; the DAG assumption resolves the permutation (unique row permutation with no zero diagonal); then normalize, B̂ = I − W̃, and find a causal order. ICA optimisation can hit local minima. [S §3–4 pp. 2006–2008]
21. Bivariate identifiability (Theorem 4.2): if Y = αX + N_Y with N_Y ⫫ X, a backward linear model X = βY + N_X with N_X ⫫ Y exists iff N_Y and X are Gaussian; proof via Darmois–Skitovič. [ECI §4.1.3 pp. 48–49]
22. ANMs Y = f(X) + N_Y: generically identifiable (Theorem 4.5); nonlinear Gaussian ANMs and equal-error-variance linear Gaussian models are identifiable; linear Gaussian with unequal variances is not (Table 7.1). Nonlinear ANMs are not closed under marginalization. [ECI §4.1.4 p. 50; §7.1.2–7.1.5 pp. 137–140]
23. Method (ECI §4.2.1): regress Y on X, test independence of residual and X; repeat reversed; accept the direction with independent residuals; use a test of higher-order dependence (e.g. HSIC), since least squares with intercept always gives uncorrelated residuals; type I error control may be lost when testing estimated residuals. [ECI pp. 62–64]
24. Glymour et al.: FCM methods can distinguish DAGs within an equivalence class thanks to extra distributional assumptions; the noise–cause independence holds only in the true direction; their Fig. 3 shows Gaussian (no asymmetry) vs uniform and Laplace (asymmetry). Methods based on FCMs generally cannot handle latent confounders straightforwardly and scale worse: LiNGAM estimators to thousands of variables, nonlinear methods to dozens. [G §1 p. 2; §4.1 pp. 6–7; §8 p. 13]

**Interventions, practice, limits**
25. Interventions with known targets give interventional equivalence classes (smaller than MECs); data from different environments can identify causal parents via invariance (Peters et al. 2016, as reported). [ECI §7.1.6 pp. 141–142]
26. Evaluation: structural Hamming distance counts misspecified edges; alternatively judge by predicting intervention distributions. [ECI p. 143]
27. Practical guidelines (Glymour et al.): check distributions (Gaussian or not); preprocessing (e.g. fMRI filtering) can destroy non-Gaussianity; mixtures, mixed data types, missing values; consider selection bias, measurement error, latent confounders (use FCI-type methods); use background knowledge; test on simulated data resembling the real one; no consensus on tuning parameters; bootstrap stability is informative but stable output is not necessarily correct. Practical causal analysis "is not a matter of pressing a few buttons". [G §7 pp. 10–12]
28. Example reported by Glymour et al.: PC + IDA on 21,326 Arabidopsis genes, 47 samples; of the top 25 genes, 5 were known; of 9 testable novel candidates, 4 were found to affect flowering time. [G §5 p. 9]

## Equations (identical in both languages)

Faithfulness and Markov together (one display):
$$A \perp_{G} B \mid C \;\Longleftrightarrow\; A \perp\!\!\!\perp B \mid C$$
Linear SCM / LiNGAM:
$$X_j=\sum_{k\in \mathrm{PA}_j}\beta_{jk}X_k+N_j,\qquad j=1,\dots,d$$
Bivariate identifiability (Theorem 4.2):
$$Y=\alpha X+N_Y,\quad N_Y\perp\!\!\!\perp X$$
BIC score:
$$S(D,G)=\log p(D\mid\hat\theta,G)-\frac{\#\text{parameters}}{2}\log n$$

Symbols: ⊥_G d-separation in G; ⫫ statistical independence; PA_j parents of X_j; N_j independent noise terms; D data, n sample size, θ̂ maximum-likelihood parameters.

## Worked example (`example.py`, output in `example.stdout.txt`)

Original synthetic toy, numpy + stdlib, ~0.6 s, seeds 2017–2019.

**A — PC on linear-Gaussian DAG A→C←B, C→D, C→E, D→E; n = 5000, α = 0.01, Fisher z partial-correlation tests.**
- removed A–B given {} (partial corr −0.0104, p 0.464); A–D given {C} (−0.0209, p 0.140); A–E given {C} (−0.0130, p 0.358); B–D given {C} (+0.0215, p 0.128); B–E given {C} (+0.0044, p 0.757)
- 59 conditional independence tests
- output: A→C, B→C, C→D, C→E, D−E (the true CPDAG; D−E cannot be oriented: D→E and E→D are Markov equivalent here)
- corr(A,B) = −0.0104 marginally; partial corr given C = −0.3696 (collider). Theory: −0.358 (hand calc below).

**B — faithfulness fails: X→Y→Z and X→Z with 0.8·0.5 − 0.4 = 0.**
- corr(X,Z) = +0.0096; PC output X→Y, Z→Y (drops the true X→Z edge and invents a collider).

**C — two variables, x → y, y = 0.8x + noise, n = 400, HSIC with 200 permutations.**
- uniform cause and noise: regress y on x: |corr| 0.0000, HSIC 0.00056, p 0.652; regress x on y: |corr| 0.0000, HSIC 0.00610, p 0.005 (smallest possible = 1/201) → direction x → y identified.
- Gaussian: y on x: HSIC 0.00099, p 0.214; x on y: HSIC 0.00102, p 0.259 → both directions fit; not identifiable.

Hand calc for −0.358: Var(C) = 0.64 + 0.49 + 1 = 2.13; ρ_AC = 0.8/√2.13 = 0.5482, ρ_BC = 0.7/√2.13 = 0.4796; ρ_AB|C = (0 − 0.5482·0.4796)/√((1 − 0.3005)(1 − 0.2300)) = −0.2629/0.7339 = −0.358.

## Exercises (with worked answers)

1. **Understanding.** Why can't constraint-based search orient the edge D−E in Part A?
   *Answer:* D→E and E→D give the same skeleton and the same v-structures (C is adjacent to both, so E→D←C is not a v-structure), so they are Markov equivalent (ECI Lemma 6.25); they imply the same independences, which is all PC uses (ECI p. 136).
2. **Hand calculation.** Verify the collider partial correlation −0.358 for A and B given C.
   *Answer:* above.
3. **Boundary/counterexample.** Part B: what went wrong and which assumption failed?
   *Answer:* The two paths from X to Z cancel, so X and Z are independent though adjacent; faithfulness fails (ECI Ex. 6.34). PC removes X–Z at size 0, then because Y is not in the empty separating set it orients X→Y←Z. Data cannot reveal this; it needs background knowledge or interventions. Cancellation has probability zero for random coefficients in linear models (as reported), but near-cancellation in finite samples is a practical problem.
4. **Evidence judgment.** Part C, Gaussian case: both directions p > 0.2. A colleague concludes "no causal relation". Assess.
   *Answer:* Wrong: x and y are strongly correlated (true effect 0.8). Independence of residuals in both directions means the direction is not identifiable under linear-Gaussian assumptions (S p. 2005; ECI Thm 4.2), not that there is no relation. Also a non-rejection is not proof of independence (ECI A.2).
5. **Transfer/method choice.** 30 continuous variables from a lab process, skewed distributions, possible unmeasured factors, some known orderings. Choose methods.
   *Answer:* Check distributions first (G §7 item 1). Skewed/non-Gaussian → LiNGAM-type methods could orient more edges, but they assume no hidden confounders (S abstract). With possible confounders, FCI/GFCI-type output (PAG) is safer (G §3.2; §7 item 6). Add known orderings as background knowledge (G item 7). Test the pipeline on simulated data like the real data (item 8); bootstrap for stability (item 10). Treat output as hypotheses; confirm key edges with interventions (ECI §7.1.6).

## Chinese terminology

| English | Chinese | note |
|---|---|---|
| causal discovery / structure learning | 因果发现 / 因果结构学习 | catalogue |
| constraint-based method | 基于约束的方法 | |
| score-based method | 基于评分的方法 | |
| functional causal model | 函数因果模型 | |
| PC algorithm | PC 算法 | |
| FCI algorithm | FCI 算法 | |
| greedy equivalence search (GES) | 贪心等价搜索（GES） | |
| skeleton | 骨架 | |
| v-structure / immorality | v-结构 | |
| Markov equivalence class | 马尔可夫等价类 | as in causal-graphs |
| CPDAG | 完全部分有向无环图（CPDAG） | |
| faithfulness | 忠实性 | as in causal-graphs |
| causal Markov assumption | 因果马尔可夫假设 | |
| d-separation | d-分离 | as in causal-graphs |
| conditional independence test | 条件独立性检验 | |
| partial correlation | 偏相关 | |
| separating set | 分离集 | |
| orientation rules (Meek) | 定向规则（Meek 规则） | |
| additive noise model | 加性噪声模型 | |
| LiNGAM | 线性非高斯无环模型（LiNGAM） | |
| independent component analysis | 独立成分分析 | as in ica |
| non-Gaussian | 非高斯 | |
| residual | 残差 | |
| HSIC | 希尔伯特-施密特独立性准则（HSIC） | |
| causal sufficiency | 因果充分性 | |
| latent confounder | 潜在混杂因素 | |
| identifiability | 可识别性 | |
| structural Hamming distance | 结构汉明距离 | |
| BIC | 贝叶斯信息准则（BIC） | |

## Pitfalls for the writer

- Constraint-based output is an equivalence class, not a DAG; undirected edges mean "direction unknown", not "no direction".
- PC assumes no hidden confounders; FCI relaxes this. LiNGAM also assumes causal sufficiency.
- Faithfulness is an assumption, not a theorem; "measure zero" is about exact cancellation under random linear coefficients (as reported by ECI).
- Partial correlation tests are only valid CI tests for (approximately) Gaussian/linear data.
- Part C's p = 0.005 is the minimum possible with 200 permutations; don't claim more precision.
- Do not say causal discovery "proves" causation; Shimizu et al.: one can never fully prove a causal model from observational data alone.
- Chickering's GES, Spirtes et al., Verma–Pearl, Meek, Kalisch–Bühlmann: second-hand via ECI/G.
- The Arabidopsis example is reported by Glymour et al. (Stekhoven et al. 2012 not read).
