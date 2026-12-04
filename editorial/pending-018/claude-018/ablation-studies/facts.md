# ablation-studies — fact sheet (batch 018)

## Scope

**This article answers:** what an ablation study is (removing or replacing one component of a system and measuring how much the score changes), how to design one (leave-one-out from the full model, add-one-to-a-baseline, full factorial, fractional factorial), why component contributions need not add up (interactions), why every variant needs a fair baseline and an equal tuning budget, why small ablation gaps can sit inside seed noise, and what an ablation table should report.

**Neighbouring topics (catalogue IDs):**
- Published, link: `hypothesis-testing`, `statistical-power` (sample size), `bootstrap`, `confidence-intervals`, `randomized-experiments` (designed experiments, blocking), `cross-validation`, `hyperparameter-search` (search methods themselves), `experiment-tracking` (recording runs; it already covers Henderson's Fig. 5 seed experiment and Bouthillier 2019 — do not repeat), `random-seeds`, `multiple-testing`, `activation-patching` (mechanistic "ablation" of activations inside a network — different sense of the word; mention once and link), `rl-evaluation`.
- Same batch, inline code only: `reproducibility` (sibling; variance decomposition by source lives there), `effect-sizes`, `evaluation-reporting`, `benchmark-design`.

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `lipton-steinhardt-troubling-2018-scoped-018` (new) | Z. C. Lipton and J. Steinhardt, "Troubling Trends in Machine Learning Scholarship", arXiv:1807.03341v2 (26 Jul 2018), written for the ICML 2018 Machine Learning Debates workshop. PDF downloaded, pdftotext; read pp. 1–10 in full (§1 intro, §2 disclaimers, §3.1–3.4, §4, §5.1–5.2, §6.1–6.3). References only spot-checked (Melis [54], Krizhevsky [39]). |
| `melis-lm-evaluation-2018-scoped-018` (new) | G. Melis, C. Dyer, P. Blunsom, "On the State of the Art of Evaluation in Neural Language Models", ICLR 2018; arXiv:1707.05589v2 (20 Nov 2017; header "Under review as a conference paper at ICLR 2018"). PDF, pdftotext; read the whole paper pp. 1–8: abstract, §1, §2 models, §3–5 setup, training, evaluation, §5.1 tuning (Vizier), Table 1–4 captions and the values quoted below, §6 results, §7 analysis (§7.1 individual features, §7.2 model selection / noise, §7.3 sensitivity, §7.4 tied gates), §8 conclusion. Figure 2 only via caption. |
| `nist-doe-factorial-scoped-018` (new) | NIST/SEMATECH e-Handbook of Statistical Methods, chapter 5 "Process Improvement", HTML at itl.nist.gov/div898/handbook/pri/: read §5.1.1 "What is experimental design?" (linear model with interaction term, three-factor model with three two-way and one three-way interaction), §5.3.3.3 "Full factorial designs" (2^k runs, table up to 7 factors, not recommended for 5 or more factors; fractional factorial or Plackett-Burman instead), §5.3.3.3.1 "Two-level full factorial designs" (2^3 design, standard order, example with two replications = 16 runs), §5.3.3.3.2 "Full factorial example" (full model estimates all eight coefficients: three main effects, three two-factor interactions, one three-factor interaction), §5.3.3.4 "Fractional factorial designs" (run a fraction such as 1/2 or 1/4; 2^6 = 64 runs example). Not read: the rest of chapter 5 (analysis sections, confounding, Taguchi, RSM). |
| `henderson-deep-rl-matters-2018-scoped-017` (reuse, unchanged row) | arXiv v3 re-downloaded 2026-12-04, pdftotext. For this topic read: p. 2 "Experimental Analysis" (five preset seeds, defaults with hyperparameters varied one at a time, mean and standard error), "Hyper-parameters" and "Network Architecture" (pp. 2–3: effects not consistent across algorithms or environments; a large PPO network may require changing other hyperparameters; "intricate interplay"; KL divergence 33.52× footnote), "Reward Scale" (p. 3: effect inconsistent; layer normalization changes how the reward-scale factor acts), "Codebases" (p. 5), Discussion recommendations (p. 7: match original baseline performance with standard hyperparameter searches; report all hyperparameters, implementation details, setup and evaluation methods for both baselines and novel work). Tables 1–3 values not read. |
| `bouthillier-variance-benchmarks-2021-scoped-018` (new; shared with `reproducibility`) | X. Bouthillier et al. (16 authors), "Accounting for Variance in Machine Learning Benchmarks", arXiv:2103.03098v1 (1 Mar 2021); listed in Proceedings of MLSys 3 (2021) (proceedings index seen via search, not read). PDF pp. 1–10 read via pdftotext: abstract, §1, §2.1 model of the benchmark process, §2.2 empirical evaluation (five case studies, ~8 GPU years, 200 seeds per source, 20 HPO runs × 200 trials, Fig. 1–3 captions and text), §3 (Eq. 6–8, ideal vs biased estimators, 1 070 vs 21 hours), §4 (average comparison, P(A>B), γ = 0.75, Fig. 6 error rates), §5 recommendations, §6 additional considerations, §7 conclusion. Appendices A–I not read; figure bars read only through captions/text. |
| `gundersen-irreproducibility-2022-scoped-018` (new; shared with `reproducibility`) | O. E. Gundersen, K. Coakley, C. Kirkpatrick, "Sources of Irreproducibility in Machine Learning: A Review", arXiv:2204.07610v1 (15 Apr 2022). PDF (6 pp.) read in full via pdftotext: §1 intro, §2 reproducibility definition and three degrees, §3 sources (study design, algorithmic, implementation, observation, evaluation, documentation factors), §4 discussion, §5 future work. Figure 1 read via caption; the taxonomy figure is only linked, not read. |

Notes consulted for orientation only: none from the user's Obsidian vault.

Not read (not cited): Sculley et al. 2018 "Winner's curse?" (only as reported by Gundersen); Dodge et al. 2019; Lucic et al. 2018; Krizhevsky et al. 2012; any Shapley-value paper; the ACM badging page (blocked to automated fetching).

## Key claims

1. Lipton and Steinhardt list "failure to identify the sources of empirical gains" as one of four troubling trends, e.g. emphasizing unnecessary architectural changes when gains come from hyperparameter tuning. [lipton §1, §3.2]
2. Too often authors propose many tweaks without proper ablation studies; sometimes a single change is responsible for the improvement, and the practice misleads readers into thinking all changes are necessary. [lipton §3.2]
3. Lipton and Steinhardt say ablation is neither necessary nor sufficient for understanding a method and can be impractical under compute limits; robustness checks and qualitative error analysis also bring understanding. [lipton §3.2]
4. They recommend asking "what worked?" and "why?", and name error analysis, ablation studies and robustness checks (to hyperparameters and ideally datasets) as practices common in the strongest empirical papers. [lipton §5.1]
5. They suggest reviewers judge a simple idea with two negative results more favorably than three combined ideas without ablations giving the same improvement. [lipton §5.2]
6. Counterpoint they acknowledge: the ImageNet breakthrough paper proposed several techniques without ablations, several later found unnecessary, at a time when experiments were very expensive. [lipton §6.1]
7. The paper is a position paper written for an ICML debates workshop and does not claim a balanced view. [lipton §2]
8. Melis, Dyer and Blunsom state that measured performance depends strongly on hyperparameters and that this dependence is an often inadequately controlled source of variation. [melis §1]
9. Re-tuning LSTMs, Recurrent Highway Networks and NAS cells with large-scale black-box tuning (Google Vizier), they found that properly regularised standard LSTMs outperformed the newer models, contrary to published claims; they call this a demonstration that replication failures can come from poorly controlled hyperparameter variation. [melis abstract, §1, §5.1]
10. Even with six or seven tuned hyperparameters, thousands of evaluations were needed to converge; a 5-value grid over six hyperparameters would need nearly 8000 trials versus about 1500 for the tuner. [melis §5.1, §7.3]
11. Their re-tuning improved LSTMs much more than RHNs; they think the most likely reason is that the original RHN setup had been tuned more extensively during development. [melis §7]
12. Their feature ablation evaluated only individual features, not combinations, to limit resources (Table 4); untying input and output embeddings worsened perplexity by about 6 points; recurrent dropout instead of variational dropout showed no consistent advantage. [melis §7.1]
13. They name three noise sources: non-deterministic ordering of floating-point operations, initialisation seeds, and finite validation/test sets; with the same seed the first was almost as large as the first two combined; together they were roughly equivalent to 0.4 perplexity on Penn Treebank and 0.5 on Wikitext-2; they conclude a gap of 1.0 perplexity is a statistically robust difference for models trained their way. [melis §7.2]
14. Best tuned checkpoints scored about one standard deviation better on validation than the mean of reruns with new seeds — the tuner fitted noise only to a limited degree. [melis §7.2]
15. Melis et al. suggest models with many new hyperparameters, or that work only in narrow ranges, be flagged, and propose "leagues" with predefined computational budgets. [melis §1, §8]
16. In a factorial linear model, an interaction term such as β12 X1X2 accounts for one factor's effect depending on another; three factors have three two-way and one three-way interaction term. [nist §5.1.1]
17. A two-level full factorial design runs every combination: 2^k runs for k factors (8 for 3, 64 for 6, 128 for 7) and lets one estimate all main and interaction effects. [nist §5.3.3.3, §5.3.3.3.2]
18. For 5 or more factors NIST does not recommend full factorials; a fractional factorial (e.g. ½ or ¼ of the runs) or Plackett-Burman design is a better choice. [nist §5.3.3.3, §5.3.3.4]
19. Henderson et al. varied hyperparameters one at a time from defaults and found architecture effects inconsistent across algorithms and environments; a large PPO network may require retuning other hyperparameters; they call this an intricate interplay. [henderson pp. 2–3]
20. Layer normalization changed how DDPG's reward-scale factor affected results (an interaction between two design choices). [henderson p. 3, Fig. 3]
21. Henderson et al. recommend tuning baselines until they at least match the originally reported performance and reporting all hyperparameters and implementation details for baselines and new methods alike. [henderson p. 7]
22. Bouthillier et al. find that published state-of-the-art increments are of the same order of magnitude as benchmark variance from arbitrary choices and sampling noise. [bouth21 §2.2, Fig. 3]
23. They recommend randomizing as many sources of variation as possible, using multiple data splits, and deciding with a probability of outperforming P(A>B) ≥ γ, with γ = 0.75 found robust in their case studies, rather than a raw average difference. [bouth21 §4.1, §5]
24. Gundersen et al. list unequal computational budget and unequal tuning (own algorithm fine-tuned, baselines not properly tuned) as sources of irreproducibility, and say all models should get the same computation budget. [gund22 §3 "Study design factors", "Evaluation factors"]
25. Gundersen et al. report that Sculley et al. (2018) list ablation studies among practices empirical studies should include. [gund22 §3 Evaluation factors] (secondary report; say "as reported by")

## Equations

Factorial model (NIST form; 0/1 coding ours):
$$y=\beta_0+\beta_A a+\beta_B b+\beta_C c+\beta_{AB}ab+\beta_{AC}ac+\beta_{BC}bc+\beta_{ABC}abc+\varepsilon$$
a, b, c ∈ {0,1}: component off/on; β: effects; ε: run-to-run noise.

Leave-one-out drop and why the drops need not sum to the total gain (ours):
$$\Delta_k=y(\text{full})-y(\text{full without }k),\qquad \sum_k\Delta_k\neq y(\text{full})-y(\text{none})\ \text{in general}$$

Seeds needed per variant (standard normal approximation, two-sample, equal sd):
$$n\approx\frac{2\,(z_{1-\alpha/2}+z_{1-\beta})^2\,\sigma^2}{\delta^2}$$
σ: single-run sd; δ: true gap; α = 0.05, power 1−β = 0.8 gives z values 1.96 and 0.8416.

## Worked example (example.py; synthetic, seed 2018, < 1 s)

True score = 70 + 2.0a + 1.0b + 0.8c + 1.5ab − 0.5bc; seed sd 0.6.
- Full factorial, 5 seeds each (observed [true]): none 69.90 [70.00]; C 70.44 [70.80]; B 71.30 [71.00]; BC 70.92 [71.30]; A 71.75 [72.00]; AC 72.68 [72.80]; AB 74.39 [74.50]; ABC 74.66 [74.80].
- True total gain 4.80. Leave-one-out drops A 3.50, B 2.00, C 0.30, sum 5.80. Add-one-to-nothing gains A 2.00, B 1.00, C 0.80, sum 3.80. Averaged over all 6 orders A 2.75, B 1.50, C 0.55, sum 4.80.
- Factorial fit on the same 40 runs: base +69.90 (se 0.27), A +1.85 (0.38), B +1.39 (0.38), C +0.53 (0.38), AB +1.25 (0.54), AC +0.40 (0.54), BC −0.91 (0.54), ABC +0.24 (0.76); truth 70, 2, 1, 0.8, 1.5, 0, −0.5, 0.
- Removing C (true drop 0.30, seed sd 0.60): drop looks negative in 35.7% (1 seed), 27.5% (3), 12.9% (10) of 20 000 simulated repeats; middle 95% of observed drops −1.35 to 1.97, −0.66 to 1.27, −0.24 to 0.82. Seeds per variant for 80% power: 63.
- Unequal tuning (random search over log10 lr in [−6, 0], penalty 4·(lr+3)², validation noise 0.6; 20 000 repeats): full 50 / ablation 5 trials: gap 1.87; full 5 / ablation 50: −1.27; 5/5: 0.31; 50/50: 0.30 (true 0.30).

Interpretation: drops from the full model over-count shared credit (A and B each get the 1.5 synergy), gains from nothing under-count it; only an average over orders splits the total exactly. 5 seeds per variant leave every coefficient with a standard error of 0.38–0.76, so small interactions are not resolved. A true 0.30 drop is invisible with few seeds. Giving one side 10× the tuning trials manufactures a gap six times the true one, in either direction.

## Exercises (with answers)

1. (Understanding) Why can a leave-one-out ablation table add up to more than the full model's total gain? Answer: when two components help each other (positive interaction), removing either loses the shared gain, so the shared gain is counted twice; in the toy, drops sum to 5.80 against a 4.80 total.
2. (Hand calculation) 2×2 results: none 60, A 63, B 61, AB 66. Compute leave-one-out drops, their sum, the interaction, and the gain averaged over both orders. Answer: drop A = 66−61 = 5, drop B = 66−63 = 3, sum 8 vs total 6; interaction 66−63−61+60 = 2; order-averaged A = (3+5)/2 = 4, B = (1+3)/2 = 2, sum 6.
3. (Boundary) An ablation removes component C and the score drops by 0.27 with one seed per variant; the single-run sd is 0.6. Is C useful? Answer: cannot tell; SE of the difference is 0.6·√2 ≈ 0.85 so the 95% range is about ±1.7; in the toy, a true 0.30 drop looks negative 35.7% of the time with one seed; about 63 seeds per variant are needed for 80% power.
4. (Evidence judgment) A paper tunes its full model with 50 trials and reuses those hyperparameters for each ablated variant, with no retuning. What can go wrong and what would you ask for? Answer: hyperparameters tuned for the full model may be poor for a variant, inflating the drop; ask for each variant to get its own search with the same budget, and for budgets, seeds and spread to be reported (Melis §7; Henderson p. 7; Gundersen §3). In the toy, 50 vs 5 trials turns a 0.30 gap into 1.87.
5. (Transfer) You have 6 binary components and budget for about 40 training runs with 2 seeds each. Which design? Answer: full factorial needs 2^6 = 64 configurations (128 runs) — too many; leave-one-out needs 7 configurations (14 runs) but hides interactions; NIST recommends a fractional factorial for 5+ factors — e.g. a ¼ fraction (16 configurations, 32 runs) estimates main effects with some interactions confounded; spend leftover runs on extra seeds for the closest comparisons.

## Chinese terminology

| English | Chinese |
|---|---|
| ablation study | 消融实验 |
| component | 组件 |
| leave-one-out ablation | 逐个移除（留一）消融 |
| add-one (build-up) | 逐个添加 |
| full factorial design | 全因子设计 |
| fractional factorial design | 部分因子设计 |
| main effect | 主效应 |
| interaction | 交互作用 |
| synergy / redundancy | 协同 / 冗余 |
| baseline | 基线 |
| tuning budget | 调参预算 |
| random search | 随机搜索 |
| seed noise | 种子噪声 |
| standard error | 标准误 |
| statistical power | 统计功效 |
| perplexity | 困惑度 |
| robustness check | 稳健性检查 |
| error analysis | 误差分析 |

## Pitfalls for the writer

- Lipton & Steinhardt is a position paper; quote its claims as their view.
- Melis's "1.0 perplexity" robustness threshold is for their models, datasets and training setup only.
- Melis's RHN explanation is their belief ("more likely"), not a measured fact.
- Do not say NIST discusses machine learning; it is a general DOE handbook.
- The Sculley 2018 list comes via Gundersen; say "as reported by".
- The order-averaged split and the sample-size formula are standard/ours; no source claims them here.
- All toy numbers are synthetic; the tuning toy has an invented response curve.
- `activation-patching` uses "ablation" for zeroing activations; different sense.

## Checker corrections (supersede the notes above)

- Gains along any single order also add up to the total gain; the split then depends on the order. The order average is the article's own illustration.
- Melis et al.: the grid estimate (their 6^5 figure, a slip for 5^6) is for getting within 3.0 perplexity of the best result, which the tuner reached in about 1500 trials.
- Henderson et al.: the finding concerns network architecture, not size.
- No source read for factorial designs originating in agricultural statistics; claim dropped. Confounding in fractional designs is cited to NIST 5.3.3.4.3.
