# inter-annotator-agreement — fact sheet (batch 018)

## Scope

**This article answers:** how to measure whether independent annotators (coders, raters) give the same labels, and how to read the numbers. Percent agreement and why chance agreement matters; the chance-corrected family (Bennett's S, Scott's π, Cohen's κ) and how they differ only in their model of chance; Fleiss' coefficient for many coders (really a multi-coder π); Krippendorff's α (disagreement form, coincidence matrices, missing ratings, distance metrics for nominal, ordinal, interval data); weighted κ; interpretation caveats (conventional bands are arbitrary; the prevalence and bias "paradoxes"; significance against chance is trivial; confidence intervals by bootstrap); and what low agreement means for a labeling task. A script recomputes worked examples printed in two sources and then shows each effect on small synthetic tables.

**Neighbouring topics (catalogue IDs):**
- Published, link: `model-evaluation`, `rlhf` (InstructGPT's reported labeler agreement), `active-learning`, `language-evaluation`, `ai-benchmarks-history`.
- Batch-018 siblings or later, inline code only: `data-labeling` (how datasets are made, aggregation of labels, label errors; this article does not repeat Dawid–Skene or majority vote), `confusion-matrix` (the table itself), `human-evaluation`, `llm-as-judge`, `effect-sizes`.

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `artstein-poesio-agreement-2008-scoped-018` (new; shared with `data-labeling`) | Ron Artstein, Massimo Poesio, "Inter-Coder Agreement for Computational Linguistics", *Computational Linguistics* 34(4):555–596 (2008), ACL Anthology J08-4004 PDF (42 pp.), pdftotext. Read: §1, §2 in full (2.1–2.7 incl. Tables 1–6 and the integrated example), §3 in full (3.1 annotator bias, 3.2 prevalence, Table 7), §4.1 in full (4.1.1–4.1.4, Figure 1 Landis–Koch scale), §4.2 opening (dialogue-act K values), §5 in full (5.1–5.3). Not read: §4.2 after its first page, §§4.3–4.5 (segmentation, unitizing, anaphora, word senses), references beyond spot checks. |
| `krippendorff-computing-alpha-2011-scoped-018` (new) | Klaus Krippendorff, "Computing Krippendorff's Alpha-Reliability", dated 2011.1.25, literature updated 2013.9.13; Annenberg School PDF (a repository pointer the writer noted was not verified by the checker and is not relied on), 10 numbered pages, pdftotext -layout. Read in full: definition and range, list of what α applies to, sections A–E with all worked examples, references. |
| `snow-cheap-fast-2008-scoped-018` (new; shared with `data-labeling`) | EMNLP 2008 ACL Anthology D08-1027, read in full. For this topic used: §4.1 (agreement as Pearson correlation of one annotator with the mean of the others; expert vs non-expert ITA, Table 1), §4.3 (expert agreement 91% and 96% reported for RTE subsets). |
| `northcutt-label-errors-2021-scoped-018` (new; shared with `data-labeling`) | arXiv:2103.14749v4 body pp. 1–10 read in full. For this topic used: §4 (five workers per flagged item, agreement threshold 3 of 5, the "non-agreement" and "multi-label" categories, Table 2), §6 (experts agreed on 77% of images, then reached consensus on the remaining 23%). |
| `ouyang-instructgpt-2022-v1` (reuse, unchanged row) | arXiv:2203.02155v1. For this topic used: §3.4 (training labelers agree 72.6 ± 1.5%, held-out labelers 77.3 ± 1.3%, Stiennon et al. researcher–researcher 73 ± 4%), §5.2 (labelers "disagree with each other on many examples", about 73%). |

**Not read (cited only through Artstein & Poesio):** Cohen 1960 (*Educational and Psychological Measurement* 20:37–46; no open copy found), Scott 1955, Fleiss 1971, Cohen 1968 (weighted κ), Landis & Koch 1977, Feinstein & Cicchetti 1990 and Cicchetti & Feinstein 1990 (*J Clin Epidemiol* 43; paywalled, no open copy found), Di Eugenio & Glass 2004, Krippendorff 2004a (book). Every claim about these works is phrased "as reported by Artstein and Poesio".

Obsidian notes consulted: none.

## Key claims

1. Observed agreement (percent agreement) $A_o$ is the share of items on which two coders give the same label; in Artstein and Poesio's Table 1 (100 utterances, two labels) $A_o = (20+50)/100 = 0.7$. [artstein §2.3]
2. Percent agreement is not comparable across studies because chance agreement depends on (a) the number of categories (two coders choosing uniformly at random agree on 1/2 of items with two labels, 1/3 with three) and (b) how skewed the label distribution is. [artstein §2.3]
3. With 95% of items in one category, two coders guessing independently with those rates agree on 0.95² + 0.05² = 90.5% of items, so 90% observed agreement is worse than chance (example from Di Eugenio and Glass, as reported). [artstein §2.3]
4. S, π and κ all use (A_o − A_e)/(1 − A_e): the share of the agreement possible beyond chance that was actually achieved. Value 0 is chance agreement, 1 perfect; the minimum is −A_e/(1 − A_e). Whenever A_o < 1 the corrected value is below A_o. [artstein §2.4]
5. They differ only in expected agreement: S assumes all categories equally likely; Scott's π assumes one shared distribution estimated from both coders' pooled labels; Cohen's κ (Cohen 1960) uses each coder's own label distribution. [artstein §2.4, §2.4.1–2.4.3]
6. For Table 1: S = 0.4, π ≈ 0.341, κ ≈ 0.348 (A_e = 0.5, 0.545, 0.54). π ≤ κ always, equal when the two coders' distributions are identical. [artstein §2.4, Table 2, §2.4.3]
7. S can be inflated by adding categories nobody uses. [artstein §2.4.1]
8. Fleiss (1971) generalised agreement to many coders by pairwise agreement per item and a pooled distribution; despite being called kappa, it generalises Scott's π (Siegel and Castellan's K is the same coefficient). A generalisation of Cohen's κ proper is due to Davies and Fleiss (1982). [artstein §2.5, §2.5.1 and footnote 5]
9. Krippendorff's α is defined as 1 − D_o/D_e (observed over expected disagreement); α = 1 is perfect reliability, α = 0 means the coders agree only as if by chance. For reliability purposes its range is 1 ≥ α ≥ 0; values below 0 come from systematic disagreement or sampling error. [krippendorff p. 1]
10. α applies to any number of observers, any number of categories, any metric (nominal, ordinal, interval, ratio, and more), incomplete data, and small or large samples; it evaluates one variable at a time. [krippendorff p. 1]
11. α is computed from a coincidence matrix that counts pairable values, not units: a unit coded by m_u observers contributes m_u(m_u − 1) ordered pairs, each weighted 1/(m_u − 1); a lone value in a unit cannot be paired and drops out. [krippendorff §C pp. 4–5]
12. Krippendorff's worked examples: binary, two observers, 10 units: α = 0.095; nominal, two observers, 12 units: α = 0.692; 4 observers × 12 units with 7 of 48 values missing: nominal α = 0.743, ordinal 0.815, interval 0.849, ratio 0.797. [krippendorff §§A–E]
13. For nominal data α is nearly identical to multi-π; observed disagreement equals 1 − A_o of multi-π, and expected disagreement differs by a factor (ic − 1)/ic because α uses an unbiased estimator; the two converge as items or coders increase. [artstein §2.6.1]
14. α allows weighted disagreements through a distance function; different distance metrics give different α for the same data, which makes values harder to interpret. Weighted κ (Cohen 1968) does the same for two coders with individual distributions. [artstein §2.6.1–2.6.2]
15. Integrated example (Table 4, three labels, 100 items): A_o = 0.88, π ≈ 0.7995, κ ≈ 0.8013; with Check given distance 0.5 to the other two labels, α ≈ 0.8156 and κ_w ≈ 0.8163. [artstein §2.7, Tables 5–6]
16. Bias problem: for fixed A_o, larger differences between the coders' marginal distributions lower κ's expected agreement and raise κ (Di Eugenio and Glass call this a paradox). Artstein and Poesio argue it is less paradoxical: κ folds marginal disagreement into chance. [artstein §3.1]
17. Artstein and Poesio recommend single-distribution coefficients (π, α) when the goal is the reliability of an annotation procedure, since reliability is reduced by all disagreement; κ speaks more to the trustworthiness of the specific coders' agreed labels. The π–κ gap shrinks as agreement rises and as more coders are used. [artstein §3.1, §5.2]
18. Prevalence problem: when most items fall in one category, chance agreement is high, so chance-corrected agreement can be low while A_o is high — the so-called paradox discussed by Feinstein and Cicchetti (1990), Cicchetti and Feinstein (1990) and Di Eugenio and Glass (as cited). Artstein and Poesio argue this is justified: with one dominant category, high agreement can come from indiscriminate coding; reliability shows in agreement on the rare category. [artstein §3.2]
19. With identical marginals, ε = half the disagreement rate and δ = agreement on the rare category, π = κ = δ/(δ + ε) − ε/(1 − (δ + ε)) ≈ δ/(δ + ε) when both are small. [artstein §3.2, Table 7]
20. Krippendorff's requirements for reproducibility data: clear coding scheme and instructions fixed in advance, specified criteria for choosing coders, and independent coding; discussing judgments or majority-voting breaks independence. [artstein §4.1.1]
21. Showing agreement is significantly above chance is not enough: Cohen (quoted by Artstein and Poesio) wrote that knowing κ is beyond chance is "trivial". Confidence intervals are the relevant tool; α's sampling distribution is unknown, so Krippendorff recommends bootstrapping. [artstein §4.1.2]
22. Landis and Koch's (1977) bands label stretches of 0.2 from "slight" to "perfect" (survey Figure 1) and are popular in medicine; computational linguistics more often follows Krippendorff's 0.8 ("good") and 0.67 ("tentative conclusions"); Krippendorff later called even 0.8 a pretty low standard; Neuendorf: 0.90 acceptable to all, 0.80 to most. Artstein and Poesio call choosing an adequate level "little more than a black art". [artstein §4.1.3, Figure 1]
23. Artstein and Poesio found only values above 0.8 gave annotation of reasonable quality in their own work, so suggest 0.8 if a threshold is needed, but doubt one cutoff fits all purposes (useful discourse corpora at 0.7). They recommend reporting the method (number of coders, independence, manual), and a confusion matrix or agreement table so readers can see disagreement on rare categories. [artstein §5.3]
24. Agreement indicates reliability, not validity; if coders disagree, either some are wrong or the scheme is unsuitable for the data. Agreement coefficients are poor predictors of machine-learning success (Reidsma and Carletta, as reported). [artstein §2.1, §4.1.4]
25. Snow et al. measured agreement on numeric affect ratings as Pearson correlation of one annotator with the mean of the others; individual experts agreed with experts more than individual non-experts did (average 0.580 vs 0.433 over all seven tasks). [snow §4.1 Table 1]
26. InstructGPT training labelers agreed with each other 72.6 ± 1.5% of the time and held-out labelers 77.3 ± 1.3%; researcher–researcher agreement in an earlier summarization study was 73 ± 4%. The authors note the labelers disagree on many examples. [ouyang §3.4, §5.2]
27. In Northcutt et al.'s ImageNet expert review, each image had at least two experts, who agreed on 77% of images; the rest were settled by joint discussion. Their MTurk validation had a "non-agreement" category for items without a majority and a "multi-label" category where both labels applied. [northcutt §4, §6]

## Equations

1. Chance-corrected agreement (S, π, κ):
$$\kappa=\frac{A_o-A_e}{1-A_e},\qquad A_e^{\kappa}=\sum_{k}\hat P(k\mid c_1)\,\hat P(k\mid c_2),\qquad A_e^{\pi}=\sum_{k}\hat P(k)^2$$
$A_o$ observed agreement; $A_e$ agreement expected by chance; $\hat P(k\mid c)$ share of items coder $c$ put in category $k$; $\hat P(k)$ the pooled share.

2. Fleiss' coefficient (multi-π), $i$ items, $c$ coders, $n_{ik}$ coders putting item $i$ in category $k$, $n_k$ total assignments to $k$:
$$A_o=\frac{1}{i\,c\,(c-1)}\sum_{i}\sum_{k}n_{ik}(n_{ik}-1),\qquad A_e=\sum_{k}\Big(\frac{n_k}{i\,c}\Big)^2$$

3. Krippendorff's α from the coincidence matrix $o_{ck}$ with margins $n_c$ and $n$ pairable values, distance $\delta^2_{ck}$:
$$\alpha=1-\frac{D_o}{D_e}=1-(n-1)\,\frac{\sum_{c}\sum_{k}o_{ck}\,\delta^2_{ck}}{\sum_{c}\sum_{k}n_c\,n_k\,\delta^2_{ck}}$$
Nominal: $\delta^2=0$ if equal, 1 otherwise; interval: $\delta^2=(c-k)^2$.

## Worked example (example.py; seed 44, < 1 s)

Block 1 recomputes numbers printed in the sources (data taken from their worked examples, used only as checks):
- Artstein & Poesio Table 1: Ao 0.70, κ 0.348, π 0.341 (matches §2.4 Table 2).
- Table 4: Ao 0.88, κ 0.8013, π 0.7995, weighted α 0.8156, weighted κ 0.8163 (matches Tables 5–6).
- Krippendorff's 4 × 12 matrix with 7 missing values: nominal α 0.743, interval α 0.849 (matches pp. 8–10).

Synthetic blocks:
- Prevalence: two 100-item tables with Ao 0.91: balanced [[45,5],[4,46]] κ 0.820, π 0.820; rare positive [[90,5],[4,1]] κ 0.135, π 0.134.
- Bias: Ao 0.60 both: symmetric [[40,20],[20,20]] κ 0.167, π 0.167; one-sided [[40,35],[5,20]] κ 0.238, π 0.167.
- Five raters, 40 items, three labels (each copies the true label 75% of the time, otherwise picks at random): mean pairwise agreement 0.765, Fleiss 0.635, α 0.636; bootstrap 95% interval for α over items 0.498 to 0.747.
- Missing ratings: drop 58 of 200 ratings at random → α 0.592 (1 unit left with fewer than two ratings and skipped). The change from 0.636 is sampling noise from fewer pairs, not a rule that missing data lowers α.
- Ordinal scores: 3 raters, 60 items, 1–5, errors of at most one step: exact pairwise agreement 0.539, nominal α 0.415, interval α 0.850.

## Exercises (with answers)

1. (Understanding) Why can two annotators who agree on 90% of items have done worse than chance? — Answer: if 95% of items are in one class and both label at those rates independently, chance agreement is 0.95² + 0.05² = 0.905 > 0.90 (Artstein & Poesio §2.3).
2. (Hand calculation) Table [[30,10],[5,55]] (rows coder A, columns coder B). Compute Ao, Cohen's κ, Scott's π. — Answer: Ao = 85/100 = 0.85. Coder A shares 0.40/0.60; coder B 0.35/0.65. A_e^κ = 0.40·0.35 + 0.60·0.65 = 0.14 + 0.39 = 0.53; κ = 0.32/0.47 ≈ 0.681. Pooled shares 0.375/0.625; A_e^π = 0.140625 + 0.390625 = 0.53125; π = 0.31875/0.46875 = 0.68.
3. (Boundary) Using Artstein & Poesio's formula, check the rare-positive table [[90,5],[4,1]]. — Answer: identical marginals are only approximate (row 0.95/0.05, column 0.94/0.06), but take δ = 0.01 and ε = 9/200 = 0.045: δ/(δ+ε) = 0.182, minus ε/(1−0.055) = 0.0476, gives 0.134, matching π = 0.134. Agreement on the rare class drives the value.
4. (Evidence judgment) A paper reports "κ = 0.62, substantial agreement (Landis and Koch)". What is missing? — Answer: the bands are a convention, not a derived threshold; ask for the number of coders, whether they coded independently from fixed guidelines, a confidence interval, the label distribution or agreement table (rare-class agreement), and which coefficient (Cohen's κ, Fleiss, α).
5. (Transfer / method choice) Four annotators rate chatbot answers 1–5; not every annotator rates every answer. Which coefficient? — Answer: Krippendorff's α with an ordinal or interval metric: it handles more than two coders, missing ratings and graded distances; the nominal version would count a 4-vs-5 like a 1-vs-5 (in the toy, nominal 0.415 vs interval 0.850). Report the metric used, because different metrics give different values.

## Chinese terminology

| English | Chinese |
|---|---|
| inter-annotator agreement | 标注者间一致性 |
| coder / annotator / rater | 编码者 / 标注者 / 评分者 |
| percent agreement / observed agreement | 百分比一致率 / 观测一致率 |
| expected (chance) agreement | 期望一致率（机遇一致率） |
| chance-corrected coefficient | 机遇校正系数 |
| Cohen's kappa | Cohen 的 κ 系数 |
| Scott's pi | Scott 的 π 系数 |
| Fleiss' kappa | Fleiss 系数（Fleiss κ） |
| Krippendorff's alpha | Krippendorff 的 α 系数 |
| weighted kappa | 加权 κ |
| coincidence matrix | 重合矩阵 |
| contingency table | 列联表 |
| agreement table | 一致表 |
| marginal distribution | 边际分布 |
| prevalence | 流行率（类别占比） |
| annotator bias | 标注者偏差 |
| distance metric (nominal, ordinal, interval) | 距离度量（名义、有序、等距） |
| reliability / validity | 信度 / 效度 |
| bootstrap confidence interval | 自助法置信区间 |
| missing data | 缺失数据 |

## Pitfalls for the writer

- Do not call Fleiss' coefficient a generalisation of Cohen's κ; Artstein & Poesio say it generalises Scott's π.
- Do not cite Cohen 1960, Fleiss 1971, Landis & Koch 1977 or Feinstein & Cicchetti 1990 as read; attribute through Artstein & Poesio.
- Landis & Koch label wording: the survey's figure shows the scale points 0.0 to 1.0 with labels Poor, Slight, Fair, Moderate, Substantial, Perfect; do not invent "almost perfect" or exact cut-points beyond "steps of 0.2".
- The bias effect: κ rises with diverging marginals *for fixed A_o*; π does not. Artstein & Poesio dispute calling it a paradox.
- Missing-data block: α can be computed, but its value moved by sampling noise; do not claim missingness systematically lowers or raises α.
- The 0.8 threshold is a convention with competing variants; never present one cutoff as established.
- Agreement is not accuracy or validity; high agreement can be a shared mistake.
