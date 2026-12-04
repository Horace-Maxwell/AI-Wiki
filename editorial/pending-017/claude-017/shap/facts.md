# shap — fact sheet (batch 017)

## Scope

**This article answers:** what a Shapley value is (cooperative game theory: average marginal contribution of a player over all orders in which players can join; axioms of efficiency, symmetry, dummy, additivity); how Lundberg & Lee (2017) turned it into SHAP: additive feature attribution models, the three properties local accuracy, missingness and consistency, Theorem 1 (uniqueness), SHAP values as Shapley values of a conditional-expectation value function; KernelSHAP (weighted linear regression with the Shapley kernel) and, at the level the sources support, TreeSHAP (exact, polynomial time for trees); the choice of value function — conditional (observational) versus interventional (marginal) expectations — and what it does with correlated features (Janzing et al.; Sundararajan & Najmi; Kumar et al.); and limits: exponential cost, off-distribution evaluation, redundant features, additivity, adversarial scaffolds (Slack et al.).

**Neighbouring topics (catalogue IDs):**
- `lime` (batch 017, sibling folder, unpublished) — local surrogate explanations; prerequisite here. KernelSHAP is presented as "LIME's regression with a different kernel"; LIME detail stays in `lime`.
- `feature-importance`, `permutation-importance`, `partial-dependence`, `interpretable-models` (batch 017, unpublished) — global summaries (mean |SHAP| is only mentioned there); inline code.
- `integrated-gradients`, `saliency-maps` (unpublished) — integrated gradients is the Aumann–Shapley-type continuous relative; inline code only.
- Published and linkable: `game-theory` (non-cooperative basics; Shapley values are cooperative and not covered there), `do-calculus`, `conditional-probability`, `expectation-variance`, `independence`, `covariance-correlation`, `gaussian`, `linear-regression`, `decision-trees`, `random-forests`, `gradient-boosting`.

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-03)

| ID | What was read |
|---|---|
| `lundberg-lee-shap-2017-scoped-017` | S. M. Lundberg & S.-I. Lee, "A Unified Approach to Interpreting Model Predictions", NIPS 2017; arXiv 1705.07874v2 (25 Nov 2017), 10-page PDF, extracted text. Read pp. 1–9: abstract, §1, §2 Definition 1 and §2.1–2.4 (LIME, DeepLIFT, LRP, Shapley regression/sampling values, QII; Eq. (4)), §3 Properties 1–3 and Theorem 1 (Eqs. (5)–(8)), §4 SHAP values and Eqs. (9)–(12), §4.1 Shapley sampling and Kernel SHAP incl. Theorem 2, §4.2 Linear SHAP (Corollary 1), Low-order SHAP, Max SHAP, Deep SHAP, §5.1–5.3 and Figs. 1–4 captions. Not read: supplementary material (proofs), references. Figures not inspected as images. |
| `lundberg-treeshap-2019-scoped-017` | S. M. Lundberg, G. Erion, H. Chen, A. DeGrave, J. M. Prutkin, B. Nair, R. Katz, J. Himmelfarb, N. Bansal, S.-I. Lee, "Explainable AI for Trees: From Local Explanations to Global Understanding", arXiv 1905.04610v1 (11 May 2019), extracted text. Read: abstract and §1 opening (p. 1), §2.5 "TreeExplainer provides fast local explanations with guaranteed consistency" (p. 5), Methods 9 (properties, Theorem 1 as an average over orderings, Saabas values, Theorem 2) (pp. 19–20), Methods 10, 10.1, 10.1.1 (Algorithm 1), 10.1.2 (complexity) and 10.2 (Independent Tree SHAP) (pp. 21–22). Not read: §2.1–2.4, §2.6–2.7 and their medical applications, other Methods, supplement, Algorithms 2–3 line by line. The later journal version was not read. |
| `janzing-feature-relevance-2019-scoped-017` | D. Janzing, L. Minorics, P. Blöbaum, "Feature relevance quantification in explainable AI: A causal problem", arXiv 1910.13413v2 (27 Nov 2019), extracted text. Read §1 (pp. 1–2), §2.1–2.2 (integrated gradients axioms, Shapley values, Eq. (2), pp. 2–3), §3 (Eqs. (3)–(4), do-operator Eq. (5), Example 1 Eqs. (6)–(13), Lemma 1, interventional = marginal Eq. (14), symmetry discussion, Figs. 1–3 captions) (pp. 3–6), opening of §4 (Eqs. (15)–(16)), §5 conclusion. Not read: §4.2 experiment details and Figs. 4–5 beyond captions, references. Publication venue of a later version not checked. |
| `sundararajan-najmi-many-shapley-2020-scoped-017` | M. Sundararajan & A. Najmi, "The Many Shapley Values for Model Explanation", arXiv 1908.08474v2 (7 Feb 2020), extracted text. Read: abstract and §1 (pp. 1–3), §2.1–2.7 (Shapley value Eq. (1), CES Eq. (2), BShap Eq. (3), RBShap Eq. (4), IG Eq. (5), axioms, diabetes case study) (pp. 4–6), §3.1–3.3 (Algorithm 1, Lemma 3.1, Remark 3.2, Examples 3.3–3.4, Table 1) (pp. 6–9), §4.1 opening (p. 10). Not read: rest of §4 (BShap uniqueness theorem), §5, appendices. Venue not checked. |
| `kumar-shapley-problems-2020-scoped-017` | I. E. Kumar, S. Venkatasubramanian, C. Scheidegger, S. A. Friedler, "Problems with Shapley-value-based explanations as feature importance measures", ICML 2020 (PMLR 119; stated on the PDF); arXiv 2002.11097v2 (30 Jun 2020), extracted text. Read: abstract, §1, §2.1 (Eqs. (1)–(3), axioms), §2.2.1–2.2.2 (value functions Eqs. (4)–(5), Table 1), §3.1, 3.1.1 (redundant feature C, Eqs. (6)–(13), Frye et al. as reported), 3.1.2 (X3 = X1X2 off-distribution example, Hooker & Mentch and Slack et al. as reported), first part of §3.2 (additivity) (pp. 1–5). Not read: rest of §3.2, §4 human-centric critique, §5, references. |
| `slack-fooling-lime-shap-2020-scoped-017` | (shared row with `lime`, identical.) D. Slack et al., "Fooling LIME and SHAP", AIES '20; arXiv 1911.02508v2, whole body read (pp. 1–7). For this topic: SHAP perturbations and k-means background (p. 4), SHAP effectiveness and fidelity numbers (p. 5), OOD-accuracy result and robustness to background clusters (p. 6), example explanation remark (p. 6). |

Not read (cite only as reported): Shapley (1953), Young (1985) uniqueness result, Charnes et al. (1988) (cited by LL and Janzing for the weighted least squares form), Štrumbelj & Kononenko (2014), Datta et al. (2016) QII, Aas et al. (2019), Frye et al. (2019), Merrick & Taly (2019), Osborne & Rubinstein (1994), the `shap` package source.

## Key claims

1. In a cooperative game a set of players and a value (characteristic) function v assign a payoff v(S) to every coalition S, with v(∅) = 0; the Shapley value allocates the grand coalition's value among the players. [K §2.1, p. 1]
2. The marginal contribution of player i to coalition S is v(S ∪ i) − v(S); the Shapley value is the average of i's marginal contribution over all orderings of the players (coalition = players before i), equivalently a weighted sum over subsets with weights |S|!(N − |S| − 1)!/N!. [K §2.1, Eqs. (1)–(3), pp. 1–2; SN §2.1 Eq. (1), p. 4; LEA Methods 9 Theorem 1, p. 19]
3. The Shapley value is the unique allocation satisfying symmetry, dummy and additivity (as an allocation of v(N), so it sums to v(N)). For any two of these axioms there are other allocations, so uniqueness needs all three. [K §2.1, p. 2; §3.2, p. 5] Shapley (1953) is the original source (not read).
4. Kumar et al. report game theorists calling additivity "mathematically convenient" and less innocent than the other axioms (Osborne & Rubinstein 1994, as reported). [K §3.2, p. 5]
5. Lundberg & Lee define additive feature attribution methods: explanation models g(z′) = φ0 + Σ_i φ_i z′_i, linear in binary simplified inputs z′ ∈ {0,1}^M; a mapping h_x turns z′ into an input. [LL §2, Definition 1, Eq. (1), p. 2]
6. They show six existing methods fit this class: LIME, DeepLIFT, layer-wise relevance propagation, Shapley regression values, Shapley sampling values and Quantitative Input Influence. [LL §1–2, pp. 1–3]
7. Shapley regression values retrain the model on every feature subset and apply the Shapley formula; Shapley sampling values approximate the formula by sampling and replace retraining by integrating over training samples. [LL §2.4, Eq. (4), p. 3]
8. Property 1, local accuracy: f(x) = g(x′) = φ0 + Σ φ_i x′_i. Property 2, missingness: x′_i = 0 ⇒ φ_i = 0. Property 3, consistency: if a model changes so that a feature's marginal contribution increases or stays the same for every z′, its attribution must not decrease. [LL §3, Eqs. (5)–(7), p. 4]
9. Theorem 1: only one explanation model in the class satisfies Properties 1–3, the Shapley values (Eq. (8)); the authors attribute this to Young (1985) plus their missingness adaptation (not read). Methods not based on Shapley values therefore violate local accuracy and/or consistency. [LL §3 Theorem 1, p. 4]
10. SHAP values are the Shapley values of a conditional expectation function of the model, f_x(z′) = E[f(z) | z_S], S the non-zero indexes of z′; they explain the move from the base value E[f(z)] to f(x); with non-linear models or dependent features the order of adding features matters, hence averaging over orderings. [LL §4 and Fig. 1, pp. 4–5]
11. Computing these expectations is approximated: assuming feature independence gives E_{z_S̄}[f(z)] (Eq. (11)); additionally assuming linearity gives f([z_S, E[z_S̄]]) (Eq. (12)). [LL §4, Eqs. (9)–(12), p. 5]
12. Kernel SHAP (Theorem 2): with Ω(g) = 0, squared loss and kernel π_x′(z′) = (M − 1) / [C(M, |z′|) |z′| (M − |z′|)], the solution of the LIME objective is the Shapley values; the infinite weights at |z′| = 0 and M enforce φ0 = f_x(∅) and Σ φ_i = f(x) and can be eliminated analytically. [LL §4.1 Theorem 2, p. 6]
13. Hence Shapley values can be computed by weighted linear regression; joint estimation is more sample-efficient than estimating each feature's Shapley value separately by sampling. [LL §4.1, p. 6; §5.1 and Fig. 3, p. 8]
14. LIME's heuristic loss, kernel and regularization do not recover the Shapley values. [LL §4.1, p. 5]
15. Linear SHAP: for f(x) = Σ w_j x_j + b under feature independence, φ0 = b and φ_i = w_i (x_i − E[x_i]). [LL Corollary 1, p. 6]
16. Regression over all coalitions costs O(2^M + M³), feasible only for small M. [LL "Low-order SHAP", p. 6]
17. In user studies (Mechanical Turk) on a sickness score (2 when fever and cough are both present, 5 when exactly one is, 0 otherwise) and a max-based profit split (5, 4 and 0 correct answers, profit $5), human credit assignments agreed much more with SHAP than with LIME or DeepLIFT. [LL §5.2, Fig. 4, pp. 8–9]
18. TreeExplainer (Tree SHAP) computes exact SHAP values for trees and tree ensembles in O(T L D²) time and O(D² + M) memory (T trees, L leaves, D depth), versus O(T L M 2^M) for direct enumeration; computing Shapley values is NP-hard in general. [LEA Methods 10, 10.1, 10.1.2, p. 21]
19. Tree SHAP's default conditional expectation follows the instance's path at splits on features in S and otherwise averages both children weighted by training cover (Algorithm 1); the authors validated the fast algorithm against brute force on thousands of random models with M < 15. [LEA Methods 10.1.1, Algorithm 1, p. 21; p. 22]
20. Independent Tree SHAP instead enforces independence between S and the other features, averaging single-background-sample attributions over R background samples in O(T R L). [LEA Methods 10.2, p. 22]
21. Saabas values credit features along a tree's decision path only (one ordering); they satisfy local accuracy but not consistency, and give features near the root little credit in symmetric AND functions. [LEA Methods 9, pp. 19–20; §2.5, p. 5]
22. Janzing et al.: there are two ways to "drop" features: the conditional expectation E[f(x_T, X_T̄) | X_T = x_T] (Eq. (3)) and the marginal expectation E[f(x_T, X_T̄)] (Eq. (4)); Lundberg & Lee propose (3) and approximate it by (4) under independence. [J §3, p. 4]
23. They argue (4) is the conceptually right one: the model's inputs cause its output, and an intervention on X_T gives E[Y | do(X_T = x_T)] = E[f(x_T, X_T̄)], which equals the marginal expectation. [J §3, Eq. (14), p. 5]
24. Janzing Example 1: f(x1, x2) = x1 with binary X1 = X2 always; with conditional expectations the unused x2 gets φ2 = x1/2 − 1/4 ≠ 0, with marginal ones φ2 = 0 (Lemma 1: conditional-expectation attributions can be non-zero for features f does not depend on). [J §3, Eqs. (6)–(13), Lemma 1, pp. 4–5] Their footnote says TreeExplainer was later changed accordingly. [J p. 4, fn. 3]
25. Sundararajan & Najmi: the Shapley value is operationalized in several ways — conditional expectations Shapley (CES, v(S) = E_D[f(x′) | x′_S = x_S]; SHAP's form), baseline Shapley (BShap, v(S) = f(x_S; x′_{N∖S})), random-baseline Shapley (RBShap, the expectation of BShap over baselines drawn from D, implicit in LL Eq. (11)) — which give very different results, so the uniqueness theorem alone does not pin down the attribution. [SN abstract, §2.2–2.4, pp. 1, 4]
26. CES can fail Dummy: in their diabetes Lasso model 7 of 10 features have zero coefficients, yet CES gives them non-zero attributions while BShap gives zero; with the empirical training distribution, an explicand whose feature values are all unique gives every feature the same attribution. [SN Remark 3.2, Example 3.3, pp. 8–9]
27. Kumar et al. classify methods by the value function they define and the one they actually estimate: KernelSHAP and Shapley sampling values define the conditional one but, by sampling absent features from their marginal joint distribution, estimate an interventional one; conditional TreeSHAP estimates a conditional one. [K §2.2.2, Table 1, p. 3]
28. Kumar et al.: conditional value functions can attribute influence to features with no interventional effect (proxies), and need 2^d conditional distributions; interventional ones evaluate the model off the data distribution (e.g. with X3 = X1X2 as a feature, replacing X3 breaks that identity), where the model's extrapolation drives the explanation. They call the choice a catch-22. [K §3.1, 3.1.1, 3.1.2, pp. 3–5]
29. Kumar et al.: adding a perfect copy C of a feature B changes the conditional Shapley values of A and B, so the explanation depends on which features are counted as players. [K §3.1.1, Eqs. (6)–(13), p. 4]
30. Slack et al. (KernelSHAP with a 10-cluster k-means background): with ψ using one uncorrelated feature, the scaffold moved SHAP's top feature away from the sensitive one in 100% of points for Communities & Crime, 84% for COMPAS and 85% for German; with two features, in 67% (COMPAS) and 71% (CC), which they attribute to local accuracy spreading attributions; SHAP scaffolds agreed with f on 75% (CC), 80% (German) and 91% (COMPAS) of held-out inputs; SHAP reacted to the attack already with OOD-detector F1 around 0.45 but more gradually than LIME. [S §3, pp. 4–6]

## Equations

Symbols: M number of features (players); N = {1,…,M}; S a coalition (subset); v value function; φ_i attribution of feature i; φ0 base value; x instance; X random input; S̄ complement of S; z′ binary coalition vector, |z′| its number of ones; f model; w_i linear weight.

$$\phi_i=\sum_{S\subseteq N\setminus\{i\}}\frac{|S|!\,(M-|S|-1)!}{M!}\Big(v(S\cup\{i\})-v(S)\Big)$$

$$\sum_{i=1}^{M}\phi_i=v(N)-v(\varnothing)=f(x)-\mathbb{E}[f(X)]$$

$$g(z')=\phi_0+\sum_{i=1}^{M}\phi_i z'_i$$

$$v_{\text{cond}}(S)=\mathbb{E}\big[f(X)\mid X_S=x_S\big],\qquad v_{\text{int}}(S)=\mathbb{E}\big[f(x_S,X_{\bar S})\big]$$

$$\pi(z')=\frac{M-1}{\binom{M}{|z'|}\,|z'|\,(M-|z'|)}$$

$$\phi_i=w_i\big(x_i-\mathbb{E}[X_i]\big)$$

## Worked example (example.py, numpy only, about 1 s)

Model f(x) = 2x1 + x2 + x1x3; x4 is never used. X ~ Gaussian, mean 0, unit variances, corr(x1,x2) = 0.5, corr(x1,x4) = 0.9, corr(x2,x4) = 0.45, x3 independent. Instance x = (1, −0.5, 2, 1.2). Value functions computed exactly in closed form (quadratic model, Gaussian conditional/marginal moments), so all Shapley values are exact, no sampling.

Printed numbers to quote:
- f(x) = 3.500, E[f(X)] = 0.000.
- Interventional φ = (+3.000, −0.500, +1.000, +0.000), sum 3.500. (By hand: linear parts 2·1 and 1·(−0.5); the interaction x1x3 = 2 split equally, 1 each; x4 unused → 0.)
- Conditional φ = (+1.630, −1.110, +1.298, +1.683), sum 3.500. The unused x4 gets +1.683, more than x1.
- The ordering formula gives the same interventional values: True.
- v({x4}): interventional 0.000, conditional 2.700 (= 2·0.9·1.2 + 0.45·1.2).
- Shapley kernel weights for M = 4 by coalition size 1, 2, 3: 0.250, 0.125, 0.250.
- KernelSHAP with the Shapley kernel on all 14 coalitions reproduces both exact vectors (interventional and conditional).
- Equal weights, no constraints, conditional value function: (+1.775, −1.165, +1.447, +1.850), sum 3.906 ≠ 3.500 (local accuracy lost).
- Part 3, random 10-feature quadratic model, independent features (seed 1705): exact over 1024 coalitions, sum of φ = −3.3179 = f(x) − E f. Sampled KernelSHAP mean max error over 50 runs: K = 50 → 0.6762, K = 200 → 0.2924, K = 1000 → 0.1375 (largest |φ| 4.454).

## Exercises (with answers)

1. (Understanding) What do the SHAP values of one prediction add up to, and what is the "base value"? — Local accuracy/efficiency: φ's add up to f(x) − E[f(X)] (with φ0 = E[f(X)], the prediction when no feature is known). In the example 3.000 − 0.500 + 1.000 + 0 = 3.5 = f(x) − 0.
2. (Hand calculation) (i) Two features with v(∅) = 0, v({1}) = 4, v({2}) = 1, v({1,2}) = 7. Compute φ1, φ2. (ii) Check the Shapley kernel weight for M = 4, |z′| = 2. — (i) φ1 = ½(4 − 0) + ½(7 − 1) = 5; φ2 = ½(1 − 0) + ½(7 − 4) = 2; sum 7 = v(N) − v(∅). (ii) (4 − 1)/(C(4,2)·2·2) = 3/24 = 0.125.
3. (Boundary/counterexample) Janzing's Example 1: binary X1 = X2 with probability 1/2 each value, f(x1, x2) = x1, explain x = (1, 1). Compute φ2 with conditional and with interventional expectations. — Conditional: v(∅) = 1/2, v({1}) = 1, v({2}) = E[X1 | X2 = 1] = 1, v({1,2}) = 1 → φ2 = ½(1 − ½) + ½(1 − 1) = 0.25, φ1 = 0.25. Interventional: v({2}) = E[X1] = 1/2 → φ2 = ½·0 + ½·0 = 0, φ1 = 0.5. The model never reads x2, but conditional SHAP gives it half the credit.
4. (Transfer/method choice) An auditor wants to know whether a credit model reads a protected attribute that is correlated with income. Which value function, and what else? — Interventional values (or BShap) give a feature the model never reads exactly zero (Janzing Lemma 1 contrast; Sundararajan & Najmi's Dummy), while conditional values can credit a correlated proxy (x4 got +1.683 in the example). But interventional estimates evaluate the model on off-distribution combinations, which Slack et al. show can be exploited; so also test the model directly on real records with the attribute changed, and report background data and value function.
5. (Evidence judgment) KernelSHAP with K = 200 sampled coalitions gives feature 7 an attribution of 0.25 and feature 2 of 0.20. Is feature 7 more important for this prediction? — Not established. In the 10-feature example the mean of the largest error at K = 200 was 0.29, larger than the gap. Increase K (error 0.14 at K = 1000) or use an exact method (TreeSHAP for trees, enumeration for small M) before ranking close features.

## Chinese terminology

| English | 中文 |
|---|---|
| Shapley value | Shapley 值（沙普利值） |
| cooperative game / coalition | 合作博弈 / 联盟 |
| value function (characteristic function) | 价值函数（特征函数） |
| marginal contribution | 边际贡献 |
| efficiency / symmetry / dummy / additivity | 有效性 / 对称性 / 虚拟参与者（零贡献）性质 / 可加性 |
| additive feature attribution | 加性特征归因 |
| local accuracy / missingness / consistency | 局部准确性 / 缺失性 / 一致性 |
| base value | 基准值 |
| conditional (observational) expectation | 条件（观测）期望 |
| interventional (marginal) expectation | 干预（边缘）期望 |
| background data | 背景数据 |
| Shapley kernel | Shapley 核 |
| KernelSHAP / TreeSHAP | KernelSHAP / TreeSHAP |
| baseline | 基线 |
| proxy feature | 代理特征 |
| off-distribution / out-of-distribution | 分布外 |

## Pitfalls for the writer

- Do not say SHAP "is" the interventional version: Lundberg & Lee define SHAP with conditional expectations and approximate with marginal ones; Kumar's Table 1 makes this explicit; TreeSHAP's default in the 2019 paper uses tree-cover conditioning, with an independent option. Janzing's footnote says TreeExplainer changed afterwards — report as their statement, without describing the current package.
- Shapley 1953 and Young 1985 not read; cite as reported.
- "Consistency" in LL is a monotonicity property, not statistical consistency.
- Exactness: KernelSHAP over all coalitions is exact for the chosen value function; sampled KernelSHAP is approximate; neither is "the truth" about the world.
- The example's closed-form conditional expectations rely on Gaussian features; real data needs estimated conditionals (Aas et al., Frye et al., as reported).
- Slack's SHAP numbers (100/84/85%, 67/71%, fidelity 75/80/91%) are specific to their setup.
- Equal-weight regression matching interventional values in a pairwise-interaction model is a special case; the script uses the conditional value function to show the difference.
