# particle-filter — research fact sheet (batch 016)

Catalogue: `particle-filter|粒子滤波|Particle filtering` (robotics volume, `src/data/catalogue.txt` line 786).
Researched 2026-12-03 by a Claude research subagent. Fact cutoff 2026-09-04 (all sources are 1993–2013 publications plus a 2024 repository commit; nothing time-sensitive).

## Scope

**This article answers:** how a Bayes filter can be run on a sample-based (weighted particle) representation of the belief, and what goes wrong. It covers: Monte Carlo representation of a density; importance sampling as the weighting principle (brief, link to `importance-sampling`); sequential importance sampling (SIS) and its recursive weight update; the bootstrap filter (Gordon, Salmond & Smith 1993) as SIS with the transition prior as proposal plus resampling; weight degeneracy and why SIS alone fails; effective sample size (ESS) and adaptive resampling; resampling schemes (multinomial, residual, stratified, systematic) and their trade-off; sample impoverishment / particle collapse and the fixes named in the sources (roughening/regularisation, resample-move/MCMC moves, prior editing); the optimal proposal p(x_k | x_{k−1}, y_k) and why choice of proposal matters; path degeneracy (smoothing via stored paths fails for long horizons); how many particles (dimension, prior–likelihood overlap, horizon); when a particle filter is not worth it (Särkkä's pendulum example) and when it is (clutter, multimodality); Rao–Blackwellised particle filter (one paragraph); history (Gordon 1993; Handschin 1970 cited by Dellaert; condensation, Monte Carlo filter, survival of the fittest as parallel names).

**Belongs to neighbours (name, do not cover in depth):**
- `state-estimation` (this batch) — Bayes filter recursion, Markov assumptions, filtering/prediction/smoothing; reuse, do not re-derive. Its example is a grid filter; do not repeat it.
- `importance-sampling` (published) — IS identity, self-normalisation, weight ESS caveats; cite as prerequisite, give only the formula needed.
- `monte-carlo-integration` (published) — O(N^{-1/2}) Monte Carlo error; prerequisite.
- `kalman-filter`, `extended-kalman-filter` — Gaussian filters; the EKF in our example is only a comparison baseline, do not teach Jacobians.
- `localization` (this batch) — Monte Carlo localization, global localization, kidnapped robot, random-particle injection; mention MCL as the robotics application in one paragraph and point there.
- `slam` — FastSLAM / Rao–Blackwellised SLAM not read; name only.
- `hmm-speech`, `markov-chains` (published) — finite-state HMM forward recursion; related.

## Kind and level

- kind: `concept`
- level: `intermediate`

## Sources actually read

| id | what |
|---|---|
| `gordon-salmond-smith-bootstrap-1993-scoped-016` | N. J. Gordon, D. J. Salmond, A. F. M. Smith, "Novel approach to nonlinear/non-Gaussian Bayesian state estimation", IEE Proceedings-F 140(2), April 1993, pp. 107–113. Read the full 7-page scan (OCR text) obtained via the Wayback Machine copy of a Linköping University course-material URL (the live URL now returns 404). Printed page numbers 107–113. |
| `arulampalam-pf-tutorial-2002-scoped-016` | M. S. Arulampalam, S. Maskell, N. Gordon, T. Clapp, "A tutorial on particle filters for online nonlinear/non-Gaussian Bayesian tracking", IEEE Trans. Signal Processing 50(2), Feb 2002, pp. 174–188. Copy hosted on K. Murphy's UBC page. Text extraction lost most equations (rendered as glyphs); prose read in §I (p. 174), §V-A pp. 178–180 (SIS, degeneracy, Neff, importance density, resampling, Algorithms 1–3), §V-B pp. 181–183 (SIR, ASIR, RPF), §VI pp. 183–186 (example discussion), §VII p. 186 (conclusions). Equations were not verifiable from this copy; use Doucet–Johansen / Särkkä for formulas. |
| `doucet-johansen-pf-tutorial-2008-scoped-016` | A. Doucet, A. M. Johansen, "A tutorial on particle filtering and smoothing: fifteen years later", version 1.1 (Dec 2008, typo corrections Mar 2012), author PDF stats.ox.ac.uk/~doucet/doucet_johansen_tutorialPF2011.pdf, 41 pp., printed page numbers. Read: abstract and §1 pp. 1; §2.1–2.2 pp. 2–5 (HMM eqs. 1–11); §3.1–3.7 pp. 8–19 (MC, IS, SIS and its exponential-variance toy example, resampling schemes, generic SMC, ESS, convergence/CLT discussion, summary); §4 opening and §4.1 pp. 19–21 (SIR/SMC for filtering, optimal proposal eq. 39–40), §4.1.1 SV example p. 21–22 (text only); §4.3 pp. 26–27; first paragraph of §4.4 p. 27. |
| `sarkka-bayesian-filtering-smoothing-2013-scoped-016` | S. Särkkä, *Bayesian Filtering and Smoothing* (CUP 2013), author personal-use PDF users.aalto.fi/~ssarkka/pub/cup_book_online_20131111.pdf, chapter 7 "Particle filtering", printed pp. 116–130: §7.1 (p. 116–117), §7.2 Importance sampling (pp. 117–120, Alg. 7.1, eqs. 7.1–7.13), §7.3 SIS (pp. 120–123, eqs. 7.14–7.26, Alg. 7.2), §7.4 SIR (pp. 123–129, Algs. 7.3–7.5, eq. 7.27 n_eff, eq. 7.33, Examples 7.1–7.2, Figs. 7.3–7.4), §7.5 RBPF opening (pp. 129–130, eqs. 7.36–7.37). Not read: rest of §7.5 (Alg. 7.6 details), §7.6 exercises, other chapters for this topic. |
| `labbe-kbfp-scoped-016` | R. R. Labbe, *Kalman and Bayesian Filters in Python*, chapter notebook `12-Particle-Filters.ipynb` at commit `04b2bea802321086effbd99402fc13c893d11110` (2024-07-15, the latest commit before the cutoff), github.com/rlabbe/Kalman-and-Bayesian-Filters-in-Python; book text CC BY 4.0, code MIT (README "License" section, same commit). Read all markdown cells (sections Motivation through Summary); code cells and outputs skipped. |
| `dellaert-mcl-1999-scoped-016` | Dellaert, Fox, Burgard, Thrun, "Monte Carlo Localization for Mobile Robots" (1999), CMU RI author PDF, read in full for `localization`; used here only for the historical pointer on PDF p. 1 (Monte Carlo filtering "invented in the seventies", citing Handschin 1970) and MCL as the robotics application. |

Not read: Kitagawa 1996, Isard & Blake (condensation), Liu & Chen 1995, Kong–Liu–Wong, Del Moral's monograph, Carpenter–Clifford–Fearnhead, Pitt & Shephard (ASIR original), Gilks & Berzuini (resample-move original), Handschin 1970, Smith & Gelfand 1992, Thrun–Burgard–Fox *Probabilistic Robotics*. Do not attribute anything to them except as "cited by X".

## Key claims

Abbreviations: G = Gordon et al. 1993; A = Arulampalam et al. 2002; DJ = Doucet & Johansen 2008; S = Särkkä 2013 ch. 7; LB = Labbe ch. 12 (commit 04b2bea).

1. For linear-Gaussian models the filtering density stays Gaussian and the Kalman filter propagates it exactly; for nonlinear or non-Gaussian problems there is no general closed-form expression, and the EKF's Gaussian approximation "may be a gross distortion" that can lead to divergence. [G §1 p. 107]
2. Gordon, Salmond and Smith proposed the bootstrap filter: represent the required state density by a set of random samples rather than a function over state space, and update and propagate those samples recursively; the update is implemented as a weighted bootstrap motivated by Smith and Gelfand (1992). [G abstract and §1 p. 107; §3.2 p. 108]
3. Bootstrap step: pass each sample through the system model with a sampled noise value (prediction); weight each predicted sample by its normalised likelihood; then resample N times from this discrete distribution (update); the filter is started by drawing N samples from the prior. [G §3.1 p. 108; S Alg. 7.5 p. 126]
4. The method's only requirements: the initial density can be sampled, the likelihood has known functional form, and the process noise can be sampled; no linearity or Gaussian assumption is needed. [G §3.3 pp. 108–109]
5. Gordon's justification is asymptotic (N → ∞); they state it is very difficult to prove results for finite N or to say how many samples are needed, and name three factors: state dimension, overlap between prior and likelihood, and number of time steps. [G §3.3 p. 109]
6. If the likelihood is concentrated relative to the prior, most samples get tiny weights and are not reselected, nearby ones are copied many times; with no system noise all N samples may collapse to a single value within a few steps. [G §3.3 p. 109]
7. On the scalar benchmark x_k = 0.5x_{k−1} + 25x_{k−1}/(1+x_{k−1}²) + 8cos(1.2(k−1)) + w_k, y_k = x_k²/20 + v_k (noise variances 10 and 1), the EKF's 95% region contained the true state only about 30% of the time, while a bootstrap filter with N = 500 tracked well and its estimated posterior at k = 21 was bimodal. [G §4.1 eqs. (9)–(10), pp. 109–110, Figs. 2–4]
8. For a 4-D bearings-only tracking problem, Gordon et al. needed two "somewhat ad hoc" fixes against collapse — roughening (Gaussian jitter after resampling, tuning constant K = 0.2) and prior editing — and used N = 4000 samples; they note a grid of that size would have about 8 points per coordinate. The EKF diverged in this example. [G §4.2 pp. 110–112; §5 p. 113]
9. Arulampalam et al. list parallel names for the same sequential Monte Carlo idea: bootstrap filtering, the condensation algorithm, particle filtering, interacting particle approximations and survival of the fittest. [A §V-A p. 178]
10. In SIS the posterior is represented by support points with normalised weights chosen by importance sampling; as N grows the representation becomes equivalent to the functional description of the posterior. [A §V-A p. 178; S §7.3 pp. 120–121, eqs. (7.15)–(7.16)]
11. With proposal π(x_k | x_{k−1}, y_k) the weights satisfy the recursion w_k ∝ w_{k−1} p(y_k | x_k) p(x_k | x_{k−1}) / π(x_k | x_{k−1}, y_k). [S eq. (7.25) p. 122 and eq. (7.30) p. 124; DJ §4.1 p. 20]
12. Degeneracy: in SIS, after a few iterations all but one particle have negligible weight; Arulampalam et al. cite a result that the variance of the importance weights can only increase over time, so degeneracy cannot be avoided without remedies. Särkkä says degeneracy prevented practical use of particle filters for many years. [A §V-A.1 pp. 178–179; S §7.4 p. 123]
13. Even for plain importance sampling over a growing path, estimator variance typically grows exponentially with time: in DJ's toy example with proposal variance σ² = 1.2, about 2×10²³ particles would be needed for relative variance 0.01 at n = 1000; with resampling the asymptotic variance grows linearly and about 10⁴ particles suffice ("19 orders of magnitude"). The authors note this toy target factorises and is overly favourable to SMC. [DJ §3.3 p. 12; §3.6 p. 17]
14. Effective sample size ESS = 1/Σ(W^i)² (normalised weights) lies between 1 and N; resample only when it drops below a threshold, typically N/2 (DJ); Särkkä gives n_eff < N/10 as an example threshold; Labbe suggests N/2 as a starting point that varies by problem. [DJ §3.5 p. 15; S eq. (7.27) p. 124; LB "Particle Resampling"]
15. Resampling draws N new particles from the weighted discrete distribution and resets weights to 1/N; it removes low-weight particles and duplicates high-weight ones, does not change the distribution in expectation, but adds Monte Carlo variance. [S Alg. 7.3 p. 123; DJ §3.4 pp. 13–14]
16. Common unbiased schemes: multinomial, residual, stratified, systematic. DJ: systematic is the most widely used and usually best but not guaranteed best; Arulampalam et al. prefer systematic (O(N), minimises MC variation); Särkkä calls stratified optimal in terms of variance (citing Kitagawa 1996). Labbe's comparison: avoid multinomial; stratified and systematic perform similarly well in practice. [DJ §3.4 p. 13; A §V-A.3 p. 180; S p. 123; LB "Resampling Methods", "Choosing a Resampling Algorithm"]
17. Intuitively, resampling buys stability later at the cost of extra immediate variance; DJ therefore recommend resampling only when ESS is below a threshold and using systematic resampling. [DJ §3.4 p. 14; §4 opening p. 19]
18. Resampling causes its own problems: it limits parallelisation, and repeated copying of high-weight particles loses diversity (sample impoverishment), severe when process noise is small; with very small process noise all particles collapse to one point within a few iterations. [A §V-A.3 p. 180; S p. 126]
19. Remedies named for impoverishment: resample-move (MCMC moves with the posterior as invariant distribution), regularisation (RPF: resample from a kernel density approximation), and roughening; RPF loses the guarantee of asymptotically sampling from the posterior. [A pp. 180–183; S p. 126; DJ §4.4 p. 27; G p. 112]
20. The variance-minimising ("optimal") proposal is p(x_k | x_{k−1}, y_k), with incremental weight p(y_k | x_{k−1}); it is often impossible to sample or evaluate, so approximations (EKF/UKF-based proposals, local optimisation) are used; Särkkä warns such Gaussian proposals can make the filter fail and should be used with extreme care (e.g., inflate the covariance or use a Student's t). [DJ §4.1 eqs. (39)–(40), p. 20; S eq. (7.33) p. 125; A §V-A.2 pp. 179–180]
21. The bootstrap filter uses the dynamic model as proposal: easy to implement but potentially requiring very many samples, and it explores the state space without looking at the measurement, making it inefficient and sensitive to outliers. [S p. 126; A §V-B.1 p. 181]
22. Arulampalam et al. conclude that the choice of importance density is the crucial design step, and that if the Kalman or grid-filter assumptions hold, no other algorithm can outperform them. [A §VI-G pp. 185–186; §VII p. 186]
23. RMSE is "not exceptionally meaningful" for a multimodal problem (Arulampalam et al. on the same benchmark model, which they analyse with 50 particles); an EKF can become highly overconfident of a biased estimate, which is hard to detect online. [A §VI pp. 183–184]
24. Path degeneracy: repeated resampling means that for any fixed earlier time the approximation of x_{1:k} eventually rests on a single particle, so the joint path posterior cannot be approximated well for long horizons; marginals of recent states and the normalising-constant ratios can still have time-uniformly bounded variance under mixing conditions. [DJ §3.5 p. 16; §3.7 pp. 18–19; §4.3 pp. 26–27]
25. Monte Carlo error is O(N^{-1/2}) regardless of dimension in principle (Särkkä adds "at least in theory, not necessarily in practice"); DJ note that the constants in SMC bounds typically grow polynomially or exponentially with state dimension. [S §7.1 p. 116–117; DJ §3.1 p. 8 and §3.6 p. 18]
26. Particle filters are not automatically better: in Särkkä's pendulum example a bootstrap filter with 10 000 particles had RMSE 0.12 versus 0.12 for the EKF and 0.11 for the other Gaussian filters, so the filtering distribution was close to Gaussian and the particle filter was not beneficial. [S Example 7.1, Fig. 7.3, p. 127]
27. With 50% clutter measurements (data-association indicator in the state), the bootstrap filter (10 000 particles) achieved RMSE 0.16, while a Gauss–Hermite Kalman filter without a clutter model had 3.60 and one with inflated noise 0.82. [S Example 7.2, Fig. 7.4, pp. 128–129]
28. A Rao–Blackwellised particle filter samples only some variables (e.g., a latent switch) and integrates the conditionally linear-Gaussian part with a Kalman filter; by the Rao–Blackwell theorem this gives lower-variance estimators. [S §7.5 pp. 129–130]
29. Low process noise makes particle filtering of static parameters (pure recursive estimation) hard; Arulampalam et al. note that with zero process noise a particle filter is not entirely appropriate. [S p. 127; A footnote 5 p. 180]
30. Labbe's practical observation: a very accurate sensor can make a particle filter perform worse, because few particles fall where the narrow likelihood is large; increasing N or initialising particles near a rough initial guess helps, and with an unlucky initialisation with no particle near the truth the filter cannot recover because resampling never creates new positions. [LB "Effect of Sensor Errors on the Filter", "Filter Degeneracy From Inadequate Samples"]

## Equations (identical in both languages)

Particle (weighted Monte Carlo) approximation of the filtering density:
$$p(x_k\mid y_{1:k})\approx\sum_{i=1}^{N}w_k^{(i)}\,\delta\!\left(x_k-x_k^{(i)}\right),\qquad \sum_{i=1}^{N}w_k^{(i)}=1$$
SIS weight recursion with proposal $\pi$:
$$w_k^{(i)}\propto w_{k-1}^{(i)}\,\frac{p\!\left(y_k\mid x_k^{(i)}\right)p\!\left(x_k^{(i)}\mid x_{k-1}^{(i)}\right)}{\pi\!\left(x_k^{(i)}\mid x_{k-1}^{(i)},y_k\right)}$$
Bootstrap filter (proposal = dynamic model, weights reset after resampling):
$$x_k^{(i)}\sim p\!\left(x_k\mid x_{k-1}^{(i)}\right),\qquad w_k^{(i)}\propto p\!\left(y_k\mid x_k^{(i)}\right)$$
Effective sample size:
$$N_{\mathrm{eff}}=\frac{1}{\sum_{i=1}^{N}\left(w_k^{(i)}\right)^{2}}$$
Systematic resampling points:
$$u_j=u_1+\frac{j-1}{N},\quad u_1\sim\mathcal{U}\!\left(0,\tfrac{1}{N}\right),\qquad \text{parent}(j)=\min\Big\{i:\sum_{l=1}^{i}w^{(l)}\ge u_j\Big\}$$
Benchmark model of the example (Gordon et al. eqs. 9–10):
$$x_k=\frac{x_{k-1}}{2}+\frac{25\,x_{k-1}}{1+x_{k-1}^{2}}+8\cos\big(1.2(k-1)\big)+w_k,\qquad y_k=\frac{x_k^{2}}{20}+v_k$$
with $w_k\sim\mathcal N(0,10)$, $v_k\sim\mathcal N(0,1)$.

Symbols: $x_k^{(i)}$ particle i at step k; $w_k^{(i)}$ normalised weight; $\delta$ Dirac delta; $\pi$ proposal (importance) distribution; $N$ number of particles; $N_{\mathrm{eff}}$ effective sample size; $u_j$ systematic-resampling pointer; $\mathcal U$ uniform distribution.

## Worked example (`example.py`, output `example.stdout.txt`)

Original synthetic code, numpy only, fixed seeds, ~0.6 s; identical output under numpy 1.26.4 (pinned interpreter) and numpy 2.x. Model = Gordon et al.'s scalar benchmark (eqs. 9–10 above), true x₀ = 0.1, T = 50, filter prior N(0, 2) read as variance 2 (Gordon writes "N(0,2)"; the variance reading is our assumption). Baseline EKF linearises f and h around the current mean. Intervals: particle 2.5%/97.5% weighted quantiles; EKF mean ± 1.96 sd.

1. **Hand check:** weights (0.5, 0.3, 0.15, 0.05): ESS = 2.7397. Systematic resampling with u₁ = 0.1 uses points 0.1, 0.35, 0.6, 0.85 against cumulative weights 0.5, 0.8, 0.95, 1.0 → parents 0, 0, 1, 2 → copies (2, 1, 1, 0).
2. **One run (data seed 1, N = 500):** RMSE / 95%-interval coverage — bootstrap (resample every step) 4.53 / 0.92; adaptive (resample when ESS < N/2) 4.18 / 0.90; SIS without resampling 8.04 / 0.14; EKF 4.72 / 0.84. (On this particular data set the EKF happens not to diverge; see part 6.)
3. **Degeneracy:** SIS ESS = 23.87 at k=1, 11.40 at k=2, 1.53 at k=5, 1.00 at k=10 and k=50 (one particle carries all weight). The bootstrap filter's ESS before each resampling: 23.9, 172.7, 156.5, 127.1, 391.5 at k = 1, 2, 5, 10, 50 (it never accumulates degeneracy because weights are reset). The adaptive filter resampled at 40 of 50 steps.
4. **Sign ambiguity:** since y = x²/20, the likelihood cannot tell x from −x. At k = 42 the true state is −8.71, the posterior puts 0.515 of its weight on x > 0, and the posterior mean is 0.88 — between the two modes, where neither the truth nor much probability lies. 27 of 50 steps are bimodal in the sense that each sign carries at least 0.2 of the weight. This is why the RMSE of the posterior mean is large even for a good filter.
5. **Impoverishment:** distinct particle values right after resampling (N = 500): min 23, median 197, max 463.
6. **Monte Carlo spread over 20 synthetic data sets (one filter run each):** mean RMSE / median / max / mean coverage — N=50: 6.01 / 5.51 / 10.07 / 0.81; N=200: 4.78 / 4.79 / 7.11 / 0.92; N=1000: 4.82 / 4.91 / 6.96 / 0.94; EKF: 19.51 / 14.77 / 104.79 / 0.53. Going from 200 to 1000 particles does not reduce RMSE (the error floor is the bimodal posterior, not Monte Carlo noise), but coverage of the intervals improves; the EKF sometimes diverges (max RMSE 104.79) and its nominal 95% intervals cover the truth about half the time — qualitatively the same picture Gordon et al. report (their EKF ~30% coverage on one run).

## Exercises (with worked answers)

1. **Understanding.** Why does SIS without resampling fail on long sequences even if the proposal is reasonable, and why does resampling help but not solve everything?
   *Answer:* Weights are products of incremental factors; their variance grows (A p. 179; DJ p. 12 shows exponential growth in a toy case), so one particle ends up carrying all weight (example: SIS ESS = 1.00 from k = 10). Resampling resets weights so effort concentrates on the current filtering marginal (DJ p. 16), but it adds variance, duplicates particles (impoverishment; only 23 distinct values at worst in the example) and makes the stored paths coalesce, so old states of the path are represented by few or one ancestor (DJ pp. 18–19).

2. **Hand calculation.** Five particles have unnormalised weights 4, 2, 1, 1, 0 (the last particle got zero likelihood). (a) Normalise and compute ESS. (b) Do systematic resampling with u₁ = 0.05 (N = 5). (c) With an N/2 threshold, would an adaptive filter resample?
   *Answer:* (a) Sum 8 → W = (0.5, 0.25, 0.125, 0.125, 0). Σ W² = 0.25 + 0.0625 + 0.015625 + 0.015625 = 0.34375, ESS = 2.909. (b) Points 0.05, 0.25, 0.45, 0.65, 0.85; cumulative 0.5, 0.75, 0.875, 1.0, 1.0. 0.05→1, 0.25→1, 0.45→1, 0.65→2, 0.85→3 (particles numbered 1–5). Copies (3, 1, 1, 0, 0). The expected counts N·W = (2.5, 1.25, 0.625, 0.625, 0) — systematic resampling gives each particle either ⌊N W⌋ or ⌈N W⌉ copies. (c) Threshold 2.5; ESS 2.909 > 2.5, so no resampling yet.

3. **Boundary / counterexample.** "With enough particles a particle filter always beats an EKF, and its posterior mean is the right point estimate." Give counterexamples from the sources and the example.
   *Answer:* (i) Särkkä's pendulum: 10 000-particle bootstrap RMSE 0.12 vs EKF 0.12 and other Gaussian filters 0.11 — when the posterior is near-Gaussian a particle filter buys nothing but cost (S p. 127). (ii) In the example, going from N = 200 to N = 1000 did not lower RMSE (4.78 → 4.82): the posterior itself is bimodal, and the posterior mean (0.88 at k = 42 while the truth is −8.71) lies between modes; more particles approximate that posterior better, they do not make the mean a good estimate (A p. 183 on RMSE in multimodal problems). (iii) More particles cannot repair a wrong model or a filter whose particles never covered the truth (LB "Filter Degeneracy From Inadequate Samples"). On the other hand, the EKF does fail badly on some data sets (max RMSE 104.79, coverage 0.53), so the claim's reverse is not true either.

4. **Transfer / method choice.** Choose and justify: (a) tracking with 50% clutter measurements; (b) a mildly nonlinear 2-D tracking problem with Gaussian noise and tight compute budget; (c) a model with a discrete switching mode and linear-Gaussian dynamics given the mode; (d) estimating a constant unknown parameter online with a particle filter.
   *Answer:* (a) Particle filter with a clutter indicator in the state (S Example 7.2: RMSE 0.16 vs 3.60 / 0.82 for Gaussian filters). (b) An EKF/UKF first; Särkkä's own advice and pendulum result show a particle filter may not help (S p. 127). (c) Rao–Blackwellised particle filter: sample the mode, run Kalman filters for the linear part (S §7.5; A p. 179 also mentions jump-Markov linear systems). (d) Problematic: no process noise means impoverishment and collapse (A footnote 5; S p. 127); use other methods (e.g., Rao–Blackwellisation where possible) or add artificial dynamics knowingly — the latter changes the model.

5. **Evidence judgment (optional).** A report says "our particle filter had ESS = N after every step, so it is working perfectly." What is missing?
   *Answer:* ESS measured after resampling is always N because weights were reset; it must be computed before resampling (example part 3 prints it before). Even then a high ESS only says weights are even, not that particles cover the truth: identical copies (impoverishment) or a whole cloud in the wrong place can have high ESS (see `localization`: plain MCL after kidnapping). ESS is a weight-variance diagnostic, not an accuracy measure (DJ p. 15 interprets it relative to IS variance only).

## Chinese terminology

| English | Chinese | note |
|---|---|---|
| particle filter / particle filtering | 粒子滤波器 / 粒子滤波 | catalogue |
| particle | 粒子 | |
| weight (importance weight) | 权重（重要性权重） | existing usage |
| normalised weight | 归一化权重 | |
| importance sampling | 重要性采样 | published article |
| proposal (importance) distribution | 提议分布（重要性分布） | existing usage "提议分布" |
| sequential importance sampling (SIS) | 序贯重要性采样（SIS） | |
| sequential importance resampling (SIR) | 序贯重要性重采样（SIR） | |
| sequential Monte Carlo (SMC) | 序贯蒙特卡洛（SMC） | |
| bootstrap filter | 自举滤波器（bootstrap滤波器） | gloss English |
| resampling | 重采样 | existing usage |
| multinomial / residual / stratified / systematic resampling | 多项式重采样 / 残差重采样 / 分层重采样 / 系统重采样 | |
| effective sample size (ESS) | 有效样本量（ESS） | existing usage |
| weight degeneracy | 权重退化 | |
| sample impoverishment | 样本贫化 | |
| particle collapse | 粒子坍缩 | |
| path degeneracy | 路径退化 | |
| roughening / regularised particle filter | 粗糙化（抖动） / 正则化粒子滤波器 | |
| resample-move | 重采样–移动 | |
| optimal proposal | 最优提议分布 | |
| auxiliary particle filter | 辅助粒子滤波器 | |
| Rao–Blackwellised particle filter | Rao–Blackwell化粒子滤波器 | keep names in Latin script |
| clutter | 杂波 | |
| multimodal / bimodal | 多峰 / 双峰 | |
| coverage (of an interval) | 覆盖率 | |
| root mean squared error | 均方根误差（RMSE） | |
| extended Kalman filter | 扩展卡尔曼滤波 | catalogue |
| Monte Carlo localization | 蒙特卡洛定位 | see localization |

## Pitfalls for the writer

- **Don't date the idea to 1993 alone.** Gordon et al. 1993 introduced the bootstrap filter and is the usual starting point (DJ p. 1: "since their introduction in 1993"). Earlier Monte Carlo filtering exists — Dellaert et al. cite Handschin (1970) and say such methods were "invented in the seventies" — but we did not read Handschin. Say "the modern particle filter is usually dated to Gordon, Salmond and Smith (1993)".
- **Gordon's prior "N(0,2)"**: variance vs standard deviation is not stated explicitly; our code uses variance 2 and says so.
- **Arulampalam equations** were not legible in our copy. Do not cite equation numbers from it; cite DJ or Särkkä for formulas, Arulampalam for prose claims only.
- **Thresholds**: N/2 (DJ, Labbe) and N/10 (Särkkä) are examples, not rules.
- **Which resampling is best** differs by source (systematic: DJ, A; stratified optimal in variance: Särkkä). Present both; DJ add "not guaranteed in general".
- **"19 orders of magnitude"** is for DJ's factorised toy target, which they call overly favourable to SMC.
- **"Variance of weights can only increase over time"** is Arulampalam et al. citing Doucet (1998); attribute it.
- **Labbe's chapter contains loose statements** (e.g., a 1/N factor in the weighted-mean formula with normalised weights; saying N̂_eff = N "means the particle set has collapsed"; describing q as "the distribution of our measurements"). Do not reproduce these; use DJ/Särkkä formulas.
- **Example numbers** are from one synthetic model with fixed seeds; they illustrate patterns (degeneracy, bimodality, EKF divergence on some runs), not general performance. On seed 1 the EKF looks fine (RMSE 4.72); only the 20-data-set summary shows its failures. Report both.
- **EKF here is a comparison baseline only** — do not explain its Jacobian derivation (belongs to `extended-kalman-filter`).
- **Kidnapping / random-particle injection** belongs to `localization`; mention only.
