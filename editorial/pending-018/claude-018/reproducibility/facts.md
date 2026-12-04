# reproducibility — fact sheet (batch 018)

## Scope

**This article answers (scientific/evaluation side):** what it means for a machine-learning result to be reproducible, and how that differs from rerunning the same code on the same machine (repeating) and from confirming it with new data (replicating); the degrees of reproducibility (outcome, analysis, interpretation); the sources of non-reproducibility (algorithmic randomness, implementation and hardware such as non-deterministic GPU kernels and floating-point order, data and splits, hyperparameter search, evaluation choices, undisclosed details); how large the run-to-run spread is relative to published gains, broken down by source; why fixing some sources makes repeated runs correlated; how many runs it takes to tell two methods apart; what reproduction efforts found; checklists; and what a reproduction report should contain.

**Neighbouring topics (catalogue IDs):**
- Published, link and do not repeat: `random-seeds` (generator state, replay), `git-reproducibility` (commit as part of a record), `experiment-tracking` (run records; it already covers Pineau's four terms, Bouthillier 2019's three terms, Henderson's two-groups-of-five seed t-test, the 87%/36% checklist answers and the 74.4% code rate — do not repeat those numbers), `data-versioning`, `environments`, `ml-containers`, `data-leakage` (Kapoor & Narayanan's leakage survey and civil-war case), `hypothesis-testing`, `statistical-power`, `bootstrap`, `confidence-intervals`, `cross-validation`, `human-evaluation`, `rl-evaluation`.
- Same batch: `ablation-studies` (sibling, will be published with this one; link as inline code to be safe), `effect-sizes`, `evaluation-reporting`, `benchmark-design` inline code.

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `gundersen-irreproducibility-2022-scoped-018` (new; shared with ablation-studies) | Gundersen, Coakley, Kirkpatrick, "Sources of Irreproducibility in Machine Learning: A Review", arXiv:2204.07610v1, whole paper (6 pp.). |
| `bouthillier-variance-benchmarks-2021-scoped-018` (new; shared) | Bouthillier et al., "Accounting for Variance in Machine Learning Benchmarks", arXiv:2103.03098v1, pp. 1–10 (MLSys 2021). |
| `pineau-reproducibility-jmlr-2021-scoped-017` (reuse, unchanged row) | JMLR 22 PDF re-downloaded 2026-12-04, pdftotext; re-read §1 (pp. 1–3: causes list, Raff 2019 figures as reported), §2.1 (p. 4), §2.4–2.5 (challenges, checklists), §4 (pp. 9–10: challenge, 173 papers, 73 institutions, no single score, ReScience), §5 (pp. 10–12: checklist v1.1 trial, v1.2 at submission and camera-ready, 34% of reviewers found it useful), §6 (pp. 12–13: no conclusive evidence yet; open questions; containers; cultural change). |
| `henderson-deep-rl-matters-2018-scoped-017` (reuse, unchanged row) | arXiv v3 re-downloaded; read p. 1 (extrinsic vs intrinsic factors), p. 5 (environments: DDPG best on HalfCheetah, gains diminish on Hopper; Swimmer local optimum ~130; show policy videos), p. 7 (most important step: report hyperparameters, implementation details, setup, evaluation). |
| `melis-lm-evaluation-2018-scoped-018` (new; shared with ablation-studies) | §7.2 noise sources (a) floating-point order, (b) seeds, (c) finite test sets; (a) almost as large as (a)+(b) in their TensorFlow single-GPU environment. |
| `pytorch-randomness-2-8-scoped-017` (reuse, unchanged row) | PyTorch 2.8 "Reproducibility" note re-fetched 2026-12-04 and read in full (last updated 26 Nov 2024). |
| `kapoor-narayanan-leakage-2023-scoped-018` (reuse, unchanged row) | Patterns publisher PDF via NSF PAR re-downloaded 2026-12-04; re-read pp. 1–2 (highlights, summary, scope; definition of reproducible as code and data available and data correctly analyzed, broader than computational reproducibility; 294 papers, 17 fields). |

Notes consulted for orientation only: none from the user's Obsidian vault.

Not read (not cited): ACM "Artifact Review and Badging" page (HTTP 403 to automated fetch), Gundersen & Kjensmo 2018 AAAI paper (bot wall; its figures appear only as reported by Gundersen et al. 2022), NASEM 2019 report, Raff 2019, Pham et al. 2020, Nagarajan et al. 2019, Belz et al. 2021 (all only as reported).

## Key claims

1. Gundersen et al. define reproducibility as the ability of independent investigators to draw the same conclusions from an experiment by following the documentation shared by the original investigators; documentation can include code and data, which reduce effort but are not required. [gund §2]
2. They distinguish three degrees: outcome reproducibility (same outcome), analysis reproducibility (different outcome but the original analysis leads to the same interpretation), interpretation reproducibility (different analysis, same supporting interpretation). [gund §2]
3. Implementation factors (hardware, software) can be fully controlled only by rerunning on the same computer, in which case the results are "not reproduced, but repeated". [gund §3 Implementation factors] → our "repeatability".
4. They propose an intra- versus inter-laboratory distinction (from analytical chemistry): different hardware and ancillary software count as inter-laboratory conditions; single-lab experiments should report intra-laboratory variation. [gund §4]
5. Terms differ by community: Pineau et al. note the words are sometimes used interchangeably and adopt their own scheme (covered in `experiment-tracking`); Kapoor & Narayanan call a finding reproducible if code and data are available and the data are correctly analyzed, broader than computational reproducibility (exact code and data reproduce the results). [pineau §2.1; kapoor p. 2]
6. Gundersen et al. group sources of irreproducibility into six families: study design, algorithmic, implementation, observation, evaluation and documentation factors. [gund §2–3]
7. Algorithmic factors (hyperparameter optimization, weight initialization, stochastic layers, data shuffling, batch ordering) can be controlled by fixing the pseudo-random seed, given all else equal. [gund §3]
8. Implementation factors include: the same seed giving different results on different platforms, framework and version differences, bugs, non-deterministic ordering of floating-point operations in parallel GPU computation (A+B+C ≠ C+B+A under truncation), parallel completion order, compiler settings, cuDNN autotuning that may change between runs, and the processing unit (a deterministic GPU implementation gave the same result on one GPU and a different one on another, as reported from Nagarajan et al.). [gund §3]
9. Observation factors include dataset bias, pre-processing, augmentation, data splits and environment properties; as reported from Gundersen & Kjensmo (2018), only 16% of papers specified the validation set and 30% the test set. [gund §3]
10. Evaluation factors include selective reporting, over-claiming, missing error estimates, improper statistics, leakage, missing naive baselines and unequal tuning. [gund §3]
11. Documentation factors: as reported from Gundersen & Kjensmo, only 5% of papers explicitly stated a hypothesis and 54% contained pseudocode; code and data sharing controls most documentation factors. [gund §3]
12. As reported by Gundersen et al., Pham et al. (2020) found 16 identical training runs giving test accuracy from 8.9% to 99%, and implementation factors alone causing a 2.9% difference. [gund §1, §4]
13. Gundersen et al. suggest lower reproducibility expectations for hypothesis-generating than for confirmatory studies. [gund §4]
14. PyTorch says completely reproducible results are not guaranteed across releases, commits or platforms, nor between CPU and GPU even with identical seeds. [pytorch intro]
15. cuDNN benchmarking may pick different convolution algorithms on later runs even on the same machine; disabling it makes the choice deterministic; `torch.use_deterministic_algorithms(True)` makes operations deterministic where possible and raises an error otherwise; deterministic operations are often slower. [pytorch]
16. Melis et al. found, in TensorFlow on a single GPU, that non-deterministic floating-point ordering alone produced almost as much variation as floating-point ordering and seeds combined. [melis §7.2]
17. Bouthillier et al. split variance into the learning procedure (data sampling, augmentation, initialization, dropout, data visit order) and hyperparameter optimization; they varied each source with 200 seeds holding others fixed and measured numerical noise with 200 runs with all seeds fixed. [bouth §2.2]
18. Bootstrapping the data was the largest source of variance; initialization was generally less than half the bootstrap variance, on par with data order; contributions are not independent and do not add up to the total. [bouth §2.2, Fig. 1]
19. A binomial model of test-set sampling matched the observed data-sampling spread, suggesting the test set's limited size explains much of it. [bouth §2.2, Fig. 2]
20. Hyperparameter optimization (20 runs of 200 trials per method) induced on average as much variance as weight initialization. [bouth §2.2]
21. Benchmark variance is of the same order of magnitude as published state-of-the-art increments. [bouth §2.2, Fig. 3]
22. Fixing a source to an arbitrary value correlates repeated runs; the variance of the mean of k runs is Var/k + (k−1)/k·ρ·Var, so with high correlation more runs do not reduce it. [bouth §3.2.2, Eq. 7]
23. Randomizing all sources except hyperparameter search (21 hours for k = 100) approached the ideal estimator that reruns the search each time (1 070 hours) — the paper's 51× cost reduction. [bouth abstract, §3.3]
24. In their simulations a single-run comparison had about 10% false positives and 75% false negatives; averages over 50 runs with a typical-improvement threshold had under 5% false positives but about 90% false negatives; testing P(A>B) ≥ 0.75 gave about 5% and 30%. [bouth §4.2, Fig. 6]
25. Their framework does not apply to models that cannot be retrained (e.g. bought via an API), where test data is the only source of variation. [bouth §6]
26. Henderson et al. separate extrinsic factors (hyperparameters, codebases) from intrinsic ones (seeds, environment properties). [henderson p. 1]
27. Algorithm rankings changed across environments (DDPG best on HalfCheetah, gains diminishing on unstable Hopper), and a Swimmer return of about 130 reflected a local optimum rather than swimming, so authors should show policy behaviour, not only returns. [henderson p. 5]
28. Henderson et al. call reporting all hyperparameters, implementation details, experimental setup and evaluation methods for baselines and new work the most important step to reproducibility. [henderson p. 7]
29. Pineau et al. list reasons for irreproducibility: lack of access to the same data, mis- or under-specified models and training, unavailable or buggy code, under-specified metrics, improper statistics, selective reporting and adaptive overfitting, over-claiming. [pineau §1, p. 2]
30. As reported by Pineau et al. from Raff (2019): 63.5% of results in 255 manuscripts were replicated; 85% when original authors helped versus 4% when they did not respond (selection bias possible). [pineau §1, p. 3]
31. The NeurIPS 2019 reproducibility challenge had 173 papers claimed (a 92% increase over ICLR 2019) by participants from 73 institutions; reports were nuanced and did not reduce to a yes/no answer or a single score; selected reports went to ReScience C. [pineau §4, pp. 9–10]
32. The ML reproducibility checklist v1.2 had to be filled at submission and camera-ready; 34% of reviewers found the answers useful; the authors had no conclusive evidence yet of an effect on quality and argued that cultural change, not only a checklist, is required. [pineau §5–6, pp. 10–13]

## Equations

Variance of the mean of k correlated runs (Bouthillier Eq. 7):
$$\operatorname{Var}(\tilde\mu_k)=\frac{\sigma^2}{k}+\frac{k-1}{k}\,\rho\,\sigma^2$$
σ²: variance of one run's score with some sources fixed; ρ: average correlation between runs; k: number of runs.

Probability that one run of B beats one run of A, if runs are normal with equal sd (ours, following the P(A>B) criterion):
$$P(B>A)=\Phi\!\left(\frac{\delta}{\sigma\sqrt2}\right)$$
δ: true mean gap; σ: single-run sd; Φ: standard normal CDF. γ = 0.75 corresponds to δ ≈ 0.95σ.

Runs per method (standard normal approximation; same as the sibling ablation article):
$$n\approx\frac{2\,(z_{1-\alpha/2}+z_{1-\beta})^2\,\sigma^2}{\delta^2}$$

## Worked example (example.py; synthetic, < 1 s)

A one-hidden-layer tanh network (16 units), 3000-point synthetic pool, 1000 test points, 8 epochs, batch 50, lr 0.3. Seeds: split, init, order.
- 20 runs per source (others fixed at 0): last-digit nudge (1e-7…2e-6 added to one weight) mean 0.7730 sd 0.0000; initialization 0.7746 sd 0.0052 (0.763–0.786); data order 0.7723 sd 0.0040 (0.766–0.779); train/test split 0.7861 sd 0.0147 (0.763–0.826); all together 0.7874 sd 0.0143 (0.765–0.823). Binomial sd for 1000 test points at 0.787: 0.0129. Largest change in any test probability after a nudge: 3.7e-07. Identical rerun twice: 0.7730 and 0.7730.
- Correlation: 5 runs (new init and order) on each of 6 fixed splits; means 0.7738 0.7656 0.7826 0.7692 0.7854 0.7708; sd of means 0.0078 vs standard error the 5 runs suggest 0.0024.
- Runs per method (σ = 0.0143): gap 0.005 → 129 runs, P(B>A) 0.60; gap 0.010 → 33, 0.69; gap 0.020 → 9, 0.84.
- Floating point: (0.1+0.2)+0.3 = 0.6000000000000001 vs 0.1+(0.2+0.3) = 0.6; float32 sum of 100 000 normals: forward 91.062080, reversed 91.063858, pairwise 91.062813, float64 91.062804.

Interpretation: as in Bouthillier et al., the split dominates (sd 0.0147 ≈ binomial 0.0129), init and order are a third or less. In this small, stable network a last-digit change does not move accuracy at all (unlike Melis et al.'s GPU setting) — the toy runs on a CPU in float64 and does not model GPU kernels. Varying only init on one split gives a standard error (0.0024) three times too small compared with the spread across splits (0.0078). One-percentage-point gaps need about 33 runs per method.

## Exercises (with answers)

1. (Understanding) A colleague reruns your script on your machine and gets the identical number. Is the result reproduced? Answer: it was repeated, not reproduced (Gundersen et al.): an independent team following your documentation would also change hardware, software, data split and seeds; only reaching the same conclusion under those changes counts.
2. (Hand calculation) Single-run sd σ = 0.02, runs fixed on one split have correlation ρ = 0.5. Variance of the mean of k = 10 runs? Answer: σ² = 0.0004; 0.0004/10 + 0.9·0.5·0.0004 = 0.00004 + 0.00018 = 0.00022, sd ≈ 0.0148 (vs 0.0063 if independent). As k→∞ sd → √(0.5)·0.02 ≈ 0.0141.
3. (Boundary) With `torch.use_deterministic_algorithms(True)` and fixed seeds, will a collaborator on a different GPU get bit-identical results? Answer: not guaranteed: PyTorch does not promise reproducibility across platforms, releases or CPU/GPU; Gundersen et al. report a deterministic implementation giving a different result on another GPU. Determinism helps repeatability on one setup.
4. (Evidence judgment) A paper reports +0.8 points from one run per method; its test set has 1000 items and accuracy ≈ 0.8. Credible? Answer: the binomial sd of one accuracy alone is √(0.8·0.2/1000) ≈ 0.0126 = 1.26 points; a 0.8-point gap is well inside single-run noise; ask for multiple splits/seeds, spread, and a P(A>B) or interval.
5. (Transfer) Write the contents of a reproduction report for a paper claiming method B beats A. Answer: target claim(s) stated precisely; what was available (code, data, authors' help) and what had to be guessed; environment (hardware, software versions, determinism settings); data and split details; hyperparameters and the tuning budget for both A and B; number of runs and which sources were varied; results with spread or intervals next to the original numbers; degree reached (outcome / analysis / interpretation); deviations and their likely effect; contact with authors. Follows Henderson p. 7, Pineau §4, Gundersen §2–3.

## Chinese terminology

| English | Chinese |
|---|---|
| reproducibility / reproducible | 可复现性 / 可复现 |
| repeat (same setup) | 重跑（重复运行） |
| replicable (new data) | 可重复（换数据，沿用 experiment-tracking 的译法） |
| outcome / analysis / interpretation reproducibility | 结果可复现 / 分析可复现 / 解释可复现 |
| reproduction study / report | 复现研究 / 复现报告 |
| source of irreproducibility | 不可复现的来源 |
| nondeterministic | 不确定（非确定性） |
| floating-point non-associativity | 浮点加法不满足结合律 |
| kernel | 内核（算子实现） |
| data split | 数据划分 |
| data order | 数据顺序 |
| hyperparameter optimization | 超参数优化 |
| intra-/inter-laboratory | 实验室内 / 实验室间 |
| confirmatory / hypothesis-generating study | 验证性研究 / 生成假设的研究 |
| probability of outperforming | 胜出概率 |
| checklist | 清单 |
| binomial | 二项 |
| correlation | 相关系数 |

## Pitfalls for the writer

- Do not repeat experiment-tracking's numbers (Pineau's four terms, Bouthillier 2019, Henderson's t = −9.0916, 87%/36%, 74.4%); link it.
- Gundersen & Kjensmo 2018, Pham 2020, Raff 2019 and Nagarajan 2019 figures are only as reported by the papers we read; say so.
- Do not claim the ACM terminology; it was not read.
- Bouthillier's error rates come from simulations built on their case-study variances.
- The toy's float64 CPU training does not show GPU nondeterminism; the nudge result (no change) is a property of this toy.
- The P(B>A) formula assumes normal runs with equal sd; ours.

## Checker corrections (supersede the notes above)

- Bouthillier et al.: the cheap estimator moved much closer to the ideal one than varying initialization alone; the 51x figure is from the abstract. Initialization contributes less than half the variance of data resampling.
- Henderson et al.: DDPG's advantage on Hopper shrank rapidly (did not vanish).
- ReScience C published only a small number of selected high-quality reports (Pineau et al.).
