# differential-privacy — fact sheet (batch 019)

## Scope

**This article answers:** what differential privacy (DP) promises, stated as the (ε, δ) definition over neighbouring datasets; what it does and does not guarantee; sensitivity and the Laplace and Gaussian mechanisms; composition and the privacy budget; post-processing and group privacy; DP-SGD (per-example clipping, Gaussian noise, the moments accountant); the privacy–utility trade-off; and one real deployment, the US Census Bureau's 2020 Disclosure Avoidance System, described from the Bureau's own documents (with the June 2026 notice on its page).

**Neighbouring topics (catalogue IDs):**
- Published, link: `privacy-engineering` (k-anonymity, re-identification, Carlini extraction, canary exposure — do not repeat), `federated-learning`, `secure-aggregation` (distributed DP is mentioned there), `roc-auc`, `overfitting`, `regularization`, `sgd`, `gradient-clipping`, `logistic-regression`, `hypothesis-testing`, `generalization`, `public-sector-ai`, `responsible-ai`.
- Batch-019 siblings, inline code only: `ai-privacy`, `membership-inference` (empirical audits of DP live there; mention only briefly here).

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `dwork-roth-foundations-2014-scoped-019` (new) | C. Dwork and A. Roth, *The Algorithmic Foundations of Differential Privacy*, Foundations and Trends in Theoretical Computer Science 9(3–4):211–407 (2014), DOI 10.1561/0400000042. Free PDF from Roth's page (cis.upenn.edu/~aaroth/Papers/privacybook.pdf; PDF created 15 Nov 2020), pdftotext. Read: abstract and preface; §1 and §1.1–1.2; §2 in full (§2.1–2.4: model of computation, towards defining privacy, Def. 2.4, privacy loss, Prop. 2.1 post-processing, Theorem 2.2 group privacy, §2.3.1 what DP promises, §2.3.2 what it does not promise, §2.3.3 granularity and "all small epsilons are alike", Remark 2.1 floating point, bibliographic notes); §3.2 randomized response (Claim 3.5); §3.3 Laplace mechanism (Def. 3.1–3.3, Theorem 3.6, Examples 3.1–3.3, Fact 3.7, Theorem 3.8); §3.5 opening, Theorem 3.14, Corollary 3.15, Theorem 3.16; §3.5.2 advanced composition statement (Theorem 3.20, Corollary 3.21, Example 3.7); §3.5.3 Laplace versus Gauss (Def. 3.8, Theorem 3.22); §3.5.4 opening remarks. Not read: §3.1 beyond theorem statements, §3.4, §3.5.1 proofs, §3.6 onward, all later chapters and appendices (Appendix A proof of Theorem 3.22 not read). |
| `abadi-dpsgd-2016-scoped-019` (new) | M. Abadi, A. Chu, I. Goodfellow, H. B. McMahan, I. Mironov, K. Talwar, L. Zhang, "Deep Learning with Differential Privacy", arXiv:1607.00133v2 (24 Oct 2016); full version of the CCS 2016 paper (per its first page). pdftotext. Read: abstract; §1; §2.1–2.2; §3.1 (Algorithm 1, norm clipping, lots, privacy accounting, moments accountant, Theorem 1 and the 1.26 vs 9.34 example); §3.2 (Eqs. 1–4, Theorem 2); §3.3; §4 (sanitizer, privacy accountant, λ ≤ 32, DP PCA); §5.1–5.3 (MNIST 90/95/97% at ε = 0.5/2/8, δ = 1e-5; CIFAR-10 67/70/73% at ε = 2/4/8; parameter effects); §6; §7. Not read: appendices (proofs, Theorem D.1). |
| `census-dp-comparing-methods-2021-scoped-019` (new) | U.S. Census Bureau fact sheet "Comparing Differential Privacy With Older Disclosure Avoidance Methods", D-FS-GP-EN-0509, August 2021 (listed on census.gov as 12 Aug 2021), 4-page PDF read in full. |
| `census-why-dp-brief-2023-scoped-019` (new) | "Why the Census Bureau Chose Differential Privacy", 2020 Census Briefs C2020BR-03, March 2023, by the Population Reference Bureau and the Census Bureau's 2020 Census Data Products and Dissemination Team. 7-page PDF read in full (Table 1 by text extraction). |
| `census-understanding-dp-page-2026-scoped-019` (new) | census.gov page "Understanding Differential Privacy" (Disclosure Avoidance Modernization), fetched 2026-12-04, footer "Page Last Revised - June 18, 2026" (before the fact cutoff). Read the whole page text: the notice at the top and the intro paragraph; the rest is a list of linked resources with dates, read as a list only. |

Not read (not cited): Dwork, McSherry, Nissim, Smith 2006 (named only through Dwork & Roth's bibliographic notes and the census page's reference list); Mironov's Rényi DP; any DP library documentation; the Census Bureau's handbook "Disclosure Avoidance for the 2020 Census: An Introduction" (downloaded but not read); the Department of Commerce administrative order itself; Abowd & Hawes 2022.

Obsidian notes: none consulted.

## Key claims

1. Dwork and Roth describe DP as a curator's promise that a data subject will not be affected, adversely or otherwise, by allowing their data to be used, whatever other information is available. [dwork-roth §1]
2. DP is a definition, not an algorithm; many algorithms can satisfy it for a task, with different accuracy. [dwork-roth §1]
3. Smaller ε gives better privacy and less accurate answers; ε measures how close to "equally likely" every output is with or without one person. [dwork-roth §1]
4. Definition: a randomized M is (ε, δ)-DP if for all output sets S and all databases x, y with ‖x − y‖₁ ≤ 1, Pr[M(x) ∈ S] ≤ e^ε Pr[M(y) ∈ S] + δ; δ = 0 gives ε-DP ("pure"). The probability is over the mechanism's coins only. [dwork-roth §2.3, Def. 2.4] Abadi et al. state the same definition with "adjacent" datasets that differ by one image–label pair present in one and absent in the other. [abadi §2.1]
5. Values of δ around 1/n are "very dangerous": they would allow publishing a few complete records. [dwork-roth §2.3 after Def. 2.4] Abadi et al. say δ is preferably smaller than 1/|d|. [abadi §2.1]
6. Any non-trivial privacy guarantee that holds regardless of auxiliary information requires randomization (hybrid argument). [dwork-roth §2.3]
7. Randomized response (two coin flips) is (ln 3, 0)-DP; Pr[yes | truth yes] = 3/4, Pr[yes | truth no] = 1/4. [dwork-roth §3.2, Claim 3.5]
8. Post-processing: any function of a DP output, computed without the private data, is still (ε, δ)-DP. [dwork-roth §2.3, Prop. 2.1]
9. Group privacy: an ε-DP mechanism is kε-DP for groups of size k. [dwork-roth §2.3, Theorem 2.2]
10. What DP does not promise: it does not protect against conclusions about a person drawn from population statistics (smoking causes cancer); it only ensures one's participation and specific contributions are not disclosed. [dwork-roth §2.3.2]
11. Granularity matters: claims should state what counts as one entry (a graph edge vs a vertex; one movie rating vs a user's whole history). [dwork-roth §2.3.3]
12. Large ε: failing to be (15, 0)-DP can range from meaningless to complete disclosure; "a large epsilon is large after its own fashion". [dwork-roth §2.3.3]
13. Floating-point implementations of real-valued mechanisms like Laplace need care, or DP can be destroyed. [dwork-roth Remark 2.1]
14. ℓ1-sensitivity Δf is the largest change in f between neighbouring databases; the Laplace mechanism adds Lap(Δf/ε) noise to each coordinate and is (ε, 0)-DP. [dwork-roth §3.3, Def. 3.1–3.3, Theorem 3.6]
15. A counting query has sensitivity 1, so Lap(1/ε) noise suffices; expected error 1/ε, independent of database size. Disjoint histogram cells also have sensitivity 1. [dwork-roth Examples 3.1–3.2]
16. If Y ~ Lap(b), Pr[|Y| ≥ t·b] = e^(−t). [dwork-roth Fact 3.7] With a union bound, all 10,000 first-name counts at ε = 1 are within ln(10000/0.05) ≈ 12.2 with probability 95%. [dwork-roth Example 3.3]
17. Basic composition: running ε₁- and ε₂-DP mechanisms gives (ε₁ + ε₂)-DP; for k mechanisms the epsilons and the deltas add up. [dwork-roth Theorem 3.14, Corollary 3.15, Theorem 3.16]
18. Advanced composition: k-fold adaptive composition of (ε, δ)-DP mechanisms is (ε′, kδ + δ′)-DP with ε′ = √(2k ln(1/δ′)) ε + kε(e^ε − 1), growing roughly with √k rather than k. [dwork-roth Theorem 3.20]
19. Fundamental Law of Information Recovery: overly accurate answers to too many questions destroy privacy; research aims to postpone this. [dwork-roth §1] Accuracy must deteriorate with the number of questions. [dwork-roth §2.1]
20. Gaussian mechanism: for ε ∈ (0, 1) and c² > 2 ln(1.25/δ), noise σ ≥ cΔ₂f/ε gives (ε, δ)-DP, scaled to the ℓ2-sensitivity. Advantages: same type as other noise, sums of Gaussians are Gaussian; the two mechanisms give the same cumulative loss under composition. [dwork-roth §3.5.3, Theorem 3.22]
21. DP-SGD: at each step, sample a lot with probability q = L/N per example, compute per-example gradients, clip each to ℓ2 norm C, sum, add N(0, σ²C²I), divide by L, and step. [abadi §3.1 Algorithm 1] Clipping is needed because gradients have no a priori bound. [abadi §3.1 "Norm clipping"]
22. Abadi et al. prefer controlling influence during training to adding noise to final parameters, because a worst-case analysis of the final parameters would add noise that destroys utility. [abadi §3.1]
23. The moments accountant tracks log moments α(λ) of the privacy loss, which add up over steps (Theorem 2 composability) and convert to (ε, δ) by δ = min_λ exp(α(λ) − λε). [abadi §3.2, Eqs. 1–2, Theorem 2] For the sampled Gaussian, α(λ) is computed by numerical integration from two Gaussian densities and their mixture (Eqs. 3–4). [abadi §3.2] The implementation computes λ ≤ 32. [abadi §4]
24. For q = 0.01, σ = 4, δ = 1e-5: after 100 epochs ε ≈ 1.26 with the moments accountant vs 9.34 with strong composition; after 400 epochs 2.55 vs 24.22. [abadi §3.1 and §5.1]
25. Results: MNIST test accuracy 90%, 95%, 97% at (0.5, 1e-5), (2, 1e-5), (8, 1e-5); non-private baseline 98.30%. CIFAR-10 67%, 70%, 73% at ε = 2, 4, 8 (δ = 1e-5) with convolutional layers pre-trained on CIFAR-100 as public data; non-private baseline about 80%; gap about 7% vs about 1.3% on MNIST. [abadi §5.2–5.3]
26. Abadi et al. note the small train–test gap of DP-SGD models, versus a growing gap (overfitting) in non-private training. [abadi §5.2] They suggest choosing C as the median of unclipped gradient norms; larger lots reduce relative noise but allow fewer epochs. [abadi §5.2 "Effect of the parameters"]
27. Census: DP, "first developed in 2006", lets the Bureau quantify the noise needed; noise is driven by a tunable privacy-loss budget; the 2020 P.L. 94-171 redistricting data used ε = 17.14 for the persons file and ε = 2.47 for housing-unit data; the algorithm is the TopDown Algorithm, tuned separately per product. [census-fs p. 1–2]
28. Census invariants (published exactly): total population at state level, number and type of occupied group-quarters facilities at block level, number of housing units at block level. [census-fs p. 1]
29. Census motivation: about 57% of the 2010 population were unique at block level on sex, age, race (63 combinations) and Hispanic origin [census-fs p. 1]; the 2010 Census released over 150 billion statistics on 308,734,538 people [census-fs p. 2]; a simulated reconstruction from published 2010 tables rebuilt records for more than 300 million people, with an overall agreement rate of 91.8% [census-brief p. 3–4]. The 2010 swapping rate does not protect confidentiality, and much higher swapping distorts data. [census-fs p. 3–4]
30. Census-stated advantages: tracking disclosure risk across successive releases; published DP data can be combined with other data without increased risk; code and settings published. Stated challenges: very small areas may be too noisy and should be aggregated; noise can produce implausible results (more occupied housing units than people in a block); methods are hard to communicate; some tables were not released. [census-brief p. 4–5, Table 1]
31. As of its 18 June 2026 revision, the census.gov "Understanding Differential Privacy" page says its information is no longer current and that the Bureau is evaluating alternative approaches to comply with a Department of Commerce administrative order prohibiting the use of noise infusion. [census-page notice]

## Equations

$$\Pr[M(x)\in S]\le e^{\varepsilon}\,\Pr[M(y)\in S]+\delta$$
(for all output sets S and neighbouring x, y.)

$$\Delta f=\max_{\lVert x-y\rVert_1=1}\lvert f(x)-f(y)\rvert,\qquad M_L(x)=f(x)+Y,\quad Y\sim\mathrm{Lap}(\Delta f/\varepsilon)$$

$$\Pr\big[\lvert Y\rvert\ge t\,b\big]=e^{-t}\quad\text{for } Y\sim\mathrm{Lap}(b)$$

$$\Big(\textstyle\sum_{i=1}^{k}\varepsilon_i,\;\sum_{i=1}^{k}\delta_i\Big)$$
(written in the article as part of a composition sentence; see article.)

$$\sigma\ge\frac{\sqrt{2\ln(1.25/\delta)}\;\Delta_2 f}{\varepsilon}\qquad(0<\varepsilon<1)$$

$$\tilde g_t=\frac{1}{L}\Big(\sum_{i\in L_t}\frac{g_t(x_i)}{\max\big(1,\lVert g_t(x_i)\rVert_2/C\big)}+\mathcal N(0,\sigma^2C^2\mathbf I)\Big)$$

Symbols: M mechanism; x, y neighbouring datasets (differ in one record); ε privacy-loss parameter; δ small failure probability; f query; Δf ℓ1-sensitivity; Δ₂f ℓ2-sensitivity; Lap(b) Laplace with scale b (variance 2b²); L expected lot size (qN); L_t sampled lot; C clipping norm; σ noise multiplier.

## Worked example (example.py, numpy 1.26.4, seed 2016, < 1.5 s)

All synthetic. Numbers printed:
- Part 1: survey of 1,000 people; count in D = 285, in neighbour D′ = 284; ε = 0.5. Over 33 events "output > t" (t from c − 8 to c + 8 in steps of 0.5): sampled max ratio 1.655 (1,000,000 draws per dataset; above the bound only by sampling noise), exact 1.649 = e^0.5. After rounding to an integer and clamping to 0..1000 (post-processing), exact max ratio 1.649.
- Part 2: mean |error| 10.00 / 2.00 / 0.99 / 0.50 at ε = 0.1 / 0.5 / 1 / 2 (theory 1/ε: 10, 2, 1, 0.5); 95% bound ln(20)/ε: 29.96, 5.99, 3.00, 1.50.
- Part 3: same query k times at ε = 0.5 each. k = 1: total 0.5, mean error of average 2.01, likelihood-ratio test accuracy 0.613 (bound e^E/(1+e^E) = 0.622). k = 5: total 2.5, error 0.98, accuracy 0.705 (bound 0.924). k = 20: total 10, error 0.50, accuracy 0.851 (bound 1.000). Splitting a total budget of 1.0: k = 1 → error 1.00; k = 5 → ε 0.20 each, error 5.00; k = 20 → ε 0.05 each, error 20.10.
- Part 4: Gaussian σ for Δ₂ = 1, δ = 1e-5: ε 0.5 → 9.69 (Laplace scale 2.00); ε 0.9 → 5.38 (1.11).
- Part 5: own implementation of the moments accountant (Abadi Eqs. 3–4 by numerical integration, λ = 1..32): q = 0.01, σ = 4, δ = 1e-5 → ε = 1.26 at 100 epochs (paper 1.26) and 2.58 at 400 epochs (paper 2.55).
- Part 6: DP-SGD logistic regression, 20 features (10 informative), 1,000 training rows, 5,000 test rows, q = 0.02 (expected lot 20), 500 steps (10 epochs), C = 1, lr 0.5, 5 runs each. σ = 0: ε = inf, accuracy 0.773; 0.5: 22.12, 0.769; 1: 3.69, 0.764; 2: 1.24, 0.751; 4: 0.58, 0.717; 8: 0.41, 0.664. True model 0.783.

Design change after seeing results (must be disclosed in the article): the first version of Part 6 used 5 features and 2,000 training rows (lot 100, 20 epochs); test accuracy was 0.775 at every σ up to 4 and 0.772 at σ = 8, so the trade-off was invisible. It was changed to the harder setting above before writing.

Note: with λ capped at 32 the accountant cannot report ε below ln(1/δ)/32 ≈ 0.36 at δ = 1e-5, which is why σ = 8 gives 0.41, not much below σ = 4.

## Exercises (with answers)

1. (Understanding) A hospital publishes a DP count of patients with a rare disease at ε = 0.1. A neighbour knows Ann visited. Does DP promise the neighbour learns nothing about Ann? — Answer: No. DP promises the output is almost as likely whether or not Ann's record is in the data (ratio at most e^0.1 ≈ 1.105), so her participation is hidden. It does not stop conclusions from population statistics, e.g. if most local patients have the disease (Dwork & Roth §2.3.2).
2. (Hand calculation) Counting query, ε = 0.5. Laplace scale? Mean absolute error? Probability the error is at least 6? Two answers each at ε = 0.25 instead — total budget? — Answer: b = Δf/ε = 1/0.5 = 2; mean |error| = b = 2; Pr[|Y| ≥ 6] = Pr[|Y| ≥ 3b] = e^(−3) ≈ 0.050; total ε = 0.25 + 0.25 = 0.5 by basic composition, but each answer has scale 4.
3. (Boundary) A team says "we add Laplace noise with scale 1 to the average income, so it is 1-DP." Incomes range from 0 to 1,000,000 USD and n = 1,000. — Answer: Sensitivity of an average of values in [0, 1,000,000] with fixed n is 1,000,000/1,000 = 1,000 (one person changing their income moves the mean by up to 1,000), so scale 1 gives ε = 1,000, not 1. Clamping incomes or a larger noise scale is needed; the claim confuses noise with guarantee. Also "neighbour" must be defined (add/remove changes n).
4. (Transfer / method choice) Train a classifier on 50,000 private medical records with ε about 2. Add noise to the final weights, use DP-SGD, or k-anonymize the data first? — Answer: DP-SGD: it bounds each example's influence during training through clipping and noise and tracks the cumulative budget with an accountant (Abadi et al.). Noise on final weights needs a tight sensitivity bound for the whole training process, usually unavailable, so the noise would be huge (Abadi §3.1). k-anonymity gives no DP guarantee (see `privacy-engineering`). Report ε, δ, the unit of privacy (one record or one patient), and accuracy against a non-private baseline.
5. (Evidence judgment) The 2020 redistricting persons file used ε = 17.14. Is that "weak"? — Answer: Dwork & Roth say large ε is "large after its own fashion": the guarantee is weak in the worst case, but the breach can range from meaningless to severe. The Census Bureau chose it to meet accuracy targets set with data users, and kept some counts exact (invariants). A verdict needs the worst-case meaning (e^17 is enormous), the invariants, and the threats considered.

## Chinese terminology

| English | 中文 |
|---|---|
| differential privacy | 差分隐私 |
| neighbouring datasets | 相邻数据集 |
| privacy-loss parameter ε | 隐私损失参数 ε |
| privacy budget | 隐私预算 |
| pure / approximate DP | 纯差分隐私 / 近似差分隐私 |
| sensitivity (ℓ1, ℓ2) | 敏感度（ℓ1、ℓ2） |
| Laplace mechanism | 拉普拉斯机制 |
| Gaussian mechanism | 高斯机制 |
| counting query | 计数查询 |
| composition (basic, advanced) | 组合（基本组合、高级组合） |
| post-processing | 后处理 |
| group privacy | 群体隐私 |
| randomized response | 随机化回答 |
| curator | 数据保管方 |
| per-example gradient clipping | 逐样本梯度裁剪 |
| noise multiplier | 噪声乘数 |
| lot | 批组（lot） |
| moments accountant | 矩会计（moments accountant） |
| privacy amplification by sampling | 采样带来的隐私放大 |
| disclosure avoidance | 披露规避 |
| invariants | 不变量 |
| privacy–utility trade-off | 隐私与效用的权衡 |
| reconstruction attack | 重构攻击 |

## Pitfalls for the writer

- DP is a property of the mechanism (randomized algorithm), not of a dataset or an output.
- Do not say DP "prevents all inference": it bounds what changes because of one person's participation.
- The sampled ratio 1.655 is above e^0.5 only by sampling noise; the exact ratio is 1.649. The bound is attained (tight) for upper-tail events.
- The likelihood-ratio accuracy bound e^E/(1+e^E) is for pure ε-DP with equal priors; the article derives it in one line from the definition (for δ = 0) — treat as our own derivation, not quoted.
- Abadi's 1.26 / 2.55 are their numbers; our 2.58 is our implementation (small difference; do not claim exact reproduction).
- Census ε values are for the P.L. 94-171 redistricting data only (persons 17.14, housing units 2.47); do not generalize to all products. The June 2026 notice: state only what the page says; do not speculate about the order's content.
- The DP-SGD toy's ε values are our accountant's output, on synthetic data; accuracy numbers are not benchmarks.
- No bare dollar signs; use USD.

## Checker corrections (independent AI check, 2026-12-04)

- Gaussian mechanism: Dwork and Roth's Theorem 3.22 needs c² > 2 ln(1.25/δ), a strict inequality, so σ must exceed √(2 ln(1.25/δ)) Δ₂f/ε. The article's equation now uses ">", and the Part 4 value 9.69 is the threshold that σ must exceed, not a value that suffices.
- Dwork and Roth §3.5.3 say the Laplace and Gaussian mechanisms give the same cumulative loss under composition; they do not say Gaussian noise "pays off" there. The article now says the two are comparable under composition and that Gaussian noise uses the ℓ2-sensitivity, which is never larger than the ℓ1-sensitivity.
- Accountant gap (2.58 vs Abadi's 2.55): the checker compared the example's numerical integration with the exact binomial closed form of E2 for integer λ; the two agree to about 1e-9 for every accountant value printed in this article and in membership-inference, and allowing λ above 32 does not change 2.58. So the gap is not caused by the example's integration. Its source in the paper could not be traced; the article no longer attributes it to numerical details.
- Census brief page numbers follow the printed page footers: the reconstruction result is on p. 3, the DSEP decision on p. 4, Table 1 (accuracy targets set with data users; some tables not released) on p. 5, and the list of challenges on p. 6. The article's challenge citation is now pp. 5–6, and the accuracy-target sentence also cites p. 5 of the brief.
- The fact sheet's experiments found older methods (swapping) weak against re-identification; exercise 5 now says re-identification instead of reconstruction.
- The census.gov page notice is reported as the notice on a page last revised on 18 June 2026, without saying when the notice itself was added.
- The first-run DP-SGD numbers (about 0.775 at every σ) come from an unprinted run, so the article keeps the disclosure of the design change but no longer quotes those numbers.
