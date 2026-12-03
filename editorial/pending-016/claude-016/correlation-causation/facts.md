# correlation-causation — research fact sheet (batch 016)

Catalogue: `correlation-causation|相关与因果|Correlation and causation` (`src/data/catalogue.txt` line 811).
Researched 2026-12-03 by a Claude research subagent. Fact cutoff 2026-09-04.

## Scope

**This article answers:** why an observed association (correlation, regression slope, difference in group rates) does not by itself tell us what would happen under an intervention; the structural reasons two variables can be associated — one causes the other (either direction: reverse causation), they share a common cause, or the data were restricted on a common effect — plus chance; Reichenbach's common cause principle; why the three two-variable structures $X\to Y$, $Y\to X$, $X\leftarrow Z\to Y$ cannot be told apart from observational data on $X,Y$ alone; Simpson's reversal vs Simpson's *paradox* and why the "right table" depends on the causal story, not on the numbers; the slogan restated precisely (Pearl: no causal conclusion without causal assumptions); when association does equal causation (ideal randomization).

**Belongs to neighbours (link, do not re-teach):**
- `causal-inference` (this batch) — potential-outcome definitions, consistency/exchangeability/positivity, identification. Here: use $E[Y\mid X=x]$ vs $E[Y\mid do(X=x)]$ (or $E[Y^x]$) and link.
- `structural-causal-models` (this batch) — how $do(\cdot)$ replaces an equation; the example uses it, one sentence of explanation is enough.
- `causal-graphs` (this batch) — d-separation rules, Markov conditions. Here: the three association sources are described in words with tiny graphs; the formal path rules are linked.
- `confounding` (later) — the full treatment of common-cause bias, definitions of confounder, why associational definitions of confounding fail. Here: say "a common cause" and link `confounding`.
- `collider-bias` (later) — selection/Berkson bias in depth. Here: one paragraph naming the third source (conditioning on a common effect) with the two-coin example and a link.
- `backdoor-adjustment` (later) — the criterion that tells which table to trust. Here: state the result for this example ("severity is a pre-treatment common cause, so stratify"; "Z is caused by treatment, so do not") and link; do not state the general criterion.
- Published, link normally: `covariance-correlation` (it already shows $X=Z+U$, $Y=Z+V$ correlated through a shared input — cite it, do not duplicate), `conditional-probability`, `independence`, `sampling-bias`, `linear-regression`, `hypothesis-testing` (chance associations), `pearl`.
- Catalogue-only: `randomized-experiments`, `potential-outcomes`, `causal-discovery`.

## Kind and level

- kind: `concept`
- level: `beginner`

## Sources actually read

| id | what |
|---|---|
| `pearl-causal-overview-2009` (existing ID, reused) | Pearl 2009, *Statistics Surveys* 3: 96–146, read as R-350, cited by journal page. For this topic: §2.1–2.3 pp. 99–100 (slogan restated; demarcation; confounding cannot be defined associationally, footnote 2); §2.4 p. 101; §3.1 pp. 103–106 (eqs. 1–4, missing links encode assumptions, Berkson/two coins p. 106); §3.3.4 pp. 118–119 (Simpson's paradox history remark). |
| `hernan-robins-what-if-2026-scoped-016` | *Causal Inference: What If*, online PDF 19 Aug 2026. For this topic: §1.5 pp. 9–12 (association vs causation; aspirin margin note p. 12); §2.1 pp. 13–15 (randomization → exchangeability); §6.2–6.3 pp. 77–81 (association flows along paths; three structural reasons for association plus chance; lighter/lung-cancer, haplotype/smoking examples); margin note on Simpson's paradox in §8.3 p. 115. |
| `pearl-understanding-simpson-2013-scoped-016` | J. Pearl, "Understanding Simpson's Paradox", UCLA technical report R-414 (December 2013), header "Edited version forthcoming, The American Statistician, 2014", `ftp.cs.ucla.edu/pub/stat_ser/r414.pdf`, 12 pp. Read pp. 1–8 (history, §2.1–2.3, Figs. 1–3, conclusions) and the start of Appendix A p. 9 (inequalities (1)–(3), its numerical illustration described in words). Not read: rest of Appendix A, references. The published journal version was not read. |
| `scholkopf-causal-representation-2021-scoped-016` | arXiv:2102.11107v1. For this topic: §II-A p. 3 (storks predict births; interventions change the distribution); §III-A p. 4 (laptop/rucksack: mutual information is symmetric, direction lost); §III-B p. 5 (Reichenbach's common cause principle; stork example; the three structures give the same class of observational distributions over $X,Y$). |

Not read: Bickel, Hammel & O'Connell 1975 (Berkeley admissions) — not accessed; do not quote any Berkeley numbers. Simpson 1951, Yule 1903, Pearson 1899, Blyth 1972, Lindley & Novick 1981, Hernán, Clayton & Keiding 2011 — only as described by R-414 / What If. Reichenbach 1956 itself not read (quoted via S21).

## Key claims

Abbreviations: P09, WI, P13 = `pearl-understanding-simpson-2013-scoped-016`, S21.

**The basic distinction**
1. Pearl restates "correlation does not imply causation" as: causal claims cannot be substantiated from associations alone, even at the population level; behind every causal conclusion lies some causal assumption not testable in observational studies. [P09 §2.1 p. 99]
2. Nothing in the joint distribution of symptoms and diseases says whether curing one would cure the other; probability theory does not dictate how a distribution changes when external conditions change. [P09 §2.1 p. 99]
3. Correlation, regression and "controlling for" are associational concepts; confounding, intervention and effect are causal ones. [P09 §2.2 pp. 99–100]
4. Hernán & Robins: association compares disjoint subsets of the actual population (treated vs untreated); causation compares the whole population under two treatment values — hence "association is not causation". [WI §1.5 pp. 10–12]
5. Association is symmetric between two variables; causation has a direction. [WI §6.2 p. 78] Schölkopf et al.: knowing a customer bought a laptop reduces uncertainty about buying a laptop rucksack by the same amount as the reverse (mutual information is symmetric), so directionality is lost in the statistics though present in the mechanism. [S21 §III-A p. 4]
6. A statistical model predicts well only within identical experimental conditions: stork counts predict human birth rates in Europe, but changing the stork population would not change birth rates. [S21 §II-A p. 3]

**Where associations come from**
7. Two variables are marginally associated if one causes the other or if they share common causes; otherwise they are marginally independent. [WI §6.2 p. 79]
8. Third structural source: two variables sharing a common effect become associated when the analysis is restricted to levels of that common effect (or of its descendants). [WI §6.3 pp. 80–81] Pearl's example: two independent coins become dependent once we learn at least one landed tails (Berkson's paradox). [P09 §3.1 p. 106]
9. A fourth, non-structural source is chance; chance associations shrink as the study population grows. [WI §6.3 p. 81]
10. Common-cause example: carrying a lighter has no effect on lung cancer, but smoking causes both, so lighter carriers have higher cancer risk; concluding a causal effect from this association is a mistake. [WI §6.2 pp. 78–79]
11. Reichenbach's common cause principle (as stated by S21): if $X$ and $Y$ are statistically dependent, some variable $Z$ causally influences both and explains all the dependence, making them independent given $Z$; as a special case $Z$ can be $X$ or $Y$ itself. [S21 §III-B p. 5]
12. Without additional assumptions, $X\to Y$, $X\leftarrow Y$ and $X\leftarrow Z\to Y$ cannot be distinguished from observational data on $X$ and $Y$: they realize the same class of observational distributions. A causal model therefore contains more information than a statistical one. [S21 §III-B p. 5]
13. In ideal randomized experiments association equals causation: randomization produces exchangeability, so the associational risk ratio is expected to equal the causal one. [WI §2.1 pp. 13–15; §3.1 p. 27]
14. Hernán & Robins' aspirin example: causal risk ratio 0.5 can coexist with associational risk ratio 1.5 when high-risk people preferentially get aspirin; a physician acting on the association would harm patients. [WI §1.5 p. 12, margin]
15. Confounding cannot be defined purely in terms of associations (e.g. "U is associated with both X and Y"): an intermediate variable on the causal path satisfies such a definition without confounding. [P09 §2.3 p. 100 and footnote 2] (Details belong to `confounding`.)

**Simpson's reversal and paradox**
16. Simpson's paradox: the association between $X$ and $Y$ reverses sign upon conditioning on a third variable $Z$, for every value of $Z$. [P13 §1 p. 1]
17. History per Pearl: Pearson et al. (1899) and Yule (1903) noted associations disappearing on aggregation; Simpson (1951) wrote a technical paper; sign reversal was first noted by Cohen and Nagel (1934); Blyth (1972) labeled it a "paradox". [P13 §1 p. 1] The word "causal" does not appear in Simpson's paper. [P13 p. 2]
18. Pearl distinguishes Simpson's *reversal* (an arithmetic fact about ratios of sums) from Simpson's *paradox* (the surprise that arises when the reversal is read causally). [P13 §2.1 p. 4]
19. The "sure-thing" result Pearl cites: an action that raises the probability of an event in every subpopulation must raise it in the whole population, provided the action does not change the distribution of the subpopulations. [P13 §2.1 p. 4, quoting Pearl 2009 p. 181]
20. Lindley and Novick (1981) showed that the same data may call for the combined table or the subgroup tables depending on the story, and no statistical criterion tells which. [P13 pp. 2–3]
21. With a causal diagram one can decide which table is right: in Pearl's Fig. 1, if $Z$ (gender) is a common cause of treatment and recovery, use the $Z$-specific tables; if $Z$ (blood pressure) is affected by treatment, use the aggregated table; the guess can be checked by simulating a randomized trial on the model. [P13 §2.2–2.3 pp. 5–7, Figs. 1–2]
22. In some structures neither the aggregated nor the disaggregated data give the right answer (when $Z$ alone cannot block a spurious path). [P13 p. 7]
23. Pearl's multi-stage example: successively conditioning on more variables can flip the sign repeatedly, so without causal information one cannot know which factors to include. [P13 pp. 7–8, Fig. 3]
24. Hernán & Robins: Simpson's two original examples had different structures — a common cause (gender) vs a common effect (card example) — and Blyth's misreading as "extreme confounding" was perpetuated. [WI §8.3 p. 115 margin; P13 footnote 5 p. 3]
25. Pearl's view: Simpson's paradox earns its fame only through a causal interpretation of the data. [P09 §3.3.4 pp. 118–119]

## Equations

$$
\frac{a_1+b_1}{c_1+d_1} > \frac{a_2+b_2}{c_2+d_2}, \qquad \frac{a_1}{c_1} < \frac{a_2}{c_2}, \qquad \frac{b_1}{d_1} < \frac{b_2}{d_2}
$$
Reading: a ratio of sums can be ordered opposite to both of its parts (the arithmetic of a Simpson reversal; P13 footnote 6 p. 4). In the example, $a_1/c_1=240/800$, $b_1/d_1=160/200$ (treated: severe, mild), $a_2/c_2=40/200$, $b_2/d_2=560/800$ (untreated).

$$
E[Y \mid X=x] \;\neq\; E[Y \mid do(X=x)] \quad\text{in general}
$$
Reading: the average outcome among units that happen to have $X=x$ need not equal the average outcome if $X$ were set to $x$ for everyone.

$$
P(Y=1 \mid X=x) = \sum_{z} P(Y=1 \mid X=x, Z=z)\, P(Z=z \mid X=x)
$$
Reading: the aggregated rate is a weighted average of subgroup rates with weights that depend on $x$; when $Z$ is unevenly spread across $x$, the aggregate can reverse.

## Worked example (`example.py`, original synthetic models)

Seed 2026, $N=400{,}000$, numpy only, ~0.3 s.

**Part A — three mechanisms, one correlation.** Linear-Gaussian models with unit-variance variables: (i) $Y:=0.6X+0.8\varepsilon$; (ii) $X:=0.6Y+0.8\varepsilon$; (iii) $X:=\sqrt{0.6}Z+\sqrt{0.4}\varepsilon_1$, $Y:=\sqrt{0.6}Z+\sqrt{0.4}\varepsilon_2$, no arrow between $X$ and $Y$. Each has population correlation and slope 0.6. Intervention simulated by replacing $X$'s equation with a constant.
- (i) $X\to Y$: corr 0.601, slope 0.602, $E[Y\mid do(X{=}1)]-E[Y\mid do(X{=}0)]=+0.600$.
- (ii) $Y\to X$ (reverse causation): corr 0.598, slope 0.599, effect −0.002 (true 0).
- (iii) $X\leftarrow Z\to Y$ (common cause): corr 0.599, slope 0.600, effect −0.002 (true 0).

**Part B — Simpson reversal from a known model.** $Z$ = severe case ($\Pr=0.5$), $X$ = treated, $\Pr(X=1\mid Z=1)=0.8$, $\Pr(X=1\mid Z=0)=0.2$, recovery $\Pr(Y=1\mid x,z)=0.7+0.1x-0.5z$. Expected counts for 2,000 patients:

| group | treated recovered | untreated recovered | difference |
|---|---|---|---|
| severe | 240/800 = 0.30 | 40/200 = 0.20 | +0.10 |
| mild | 160/200 = 0.80 | 560/800 = 0.70 | +0.10 |
| all | 400/1000 = 0.40 | 600/1000 = 0.60 | −0.20 |

Story 1 (severity is a pre-treatment common cause: $Z\to X$, $Z\to Y$, $X\to Y$): simulated randomized trial gives effect +0.100 (exact +0.10) — trust the per-group rows.
Story 2 (treatment changes $Z$, e.g. a post-treatment risk marker: $X\to Z\to Y$, $X\to Y$, $X\sim\text{Bernoulli}(0.5)$, $\Pr(Z=1\mid X)=0.8/0.2$): produces exactly the same joint table (the code checks the $(Z,X)$ cells: `True`; $P(Y\mid X,Z)$ is shared by construction), yet the simulated trial gives −0.201 (exact −0.20) — trust the "all" row. Same numbers, opposite answers; only the causal story decides. (Mirrors the logic of P13 Fig. 1(a) vs 1(b); numbers are ours.)

Hand check, story 2 exact: $E[Y\mid do(X=1)]=0.8-0.5\cdot0.8=0.4$; $E[Y\mid do(X=0)]=0.7-0.5\cdot0.2=0.6$; difference −0.2.

## Exercises (with answers)

1. **Understanding.** Name the three structural reasons, and one non-structural reason, why two variables can be associated. *Answer:* one causes the other (in either direction); they share a common cause; the analysis is restricted on a common effect (or its descendant); and chance (WI §6.3).
2. **Hand calculation.** Using the Part B table, verify the reversal: compute the treated and untreated recovery rates within severe and mild groups and overall. *Answer:* severe 0.30 vs 0.20, mild 0.80 vs 0.70 (treated better by 0.10 in both), overall 400/1000 = 0.40 vs 600/1000 = 0.60 (treated worse by 0.20), because 80% of treated patients are severe vs 20% of untreated.
3. **Evidence judgment.** In Part B, an analyst sees only the table. Can she decide whether the drug helps? *Answer:* No. Story 1 (severity causes treatment choice) gives +0.10; story 2 (treatment changes $Z$) gives −0.20; both generate the identical table. She needs the causal story: is $Z$ a pre-treatment common cause or a consequence of treatment? (P13 §2.3; details in `backdoor-adjustment`.)
4. **Boundary / counterexample.** "If two variables are uncorrelated, neither causes the other." True? *Answer:* False. Correlation measures linear association, and causal effects can cancel: e.g. $X\to M\to Y$ with weight $0.8\cdot0.5=0.4$ plus a direct $X\to Y$ weight −0.4 gives zero correlation despite real causal paths (see the faithfulness discussion in `causal-graphs`; WI Fine Point 6.2 gives a sex-specific cancellation example). Also nonlinear dependence can have zero correlation (`covariance-correlation`).
5. **Transfer.** A recommender sees that users who buy a laptop bag also buy laptops and recommends laptops to bag buyers. What goes wrong, and what data would test the recommendation? *Answer:* The association is symmetric, but the mechanism runs laptop → bag (S21 §III-A); bag buyers mostly already own laptops. Recommending is an intervention, so evaluate it with a randomized experiment (show vs not show the recommendation) rather than with purchase correlations.
6. **Method choice.** Part A's three models all give slope 0.6. Which single extra piece of evidence would separate (i) from (ii) and (iii)? *Answer:* Interventional data: set $X$ by randomization and see whether $Y$'s mean moves (0.6 per unit in (i), 0 in (ii) and (iii)). Purely observational data on $X$ and $Y$ cannot separate them without extra assumptions (S21 §III-B).

## Chinese terminology

| English | Chinese |
|---|---|
| correlation | 相关 / 相关系数 |
| association | 关联 |
| causation | 因果关系 |
| spurious association | 伪相关（prior zh usage） |
| reverse causation | 反向因果 |
| common cause | 共同原因 |
| common effect | 共同结果 |
| collider | 碰撞变量（catalogue `collider-bias` = 碰撞变量偏差；`bayesian-networks` zh used 合流点 — give 碰撞变量 with 合流 in parentheses once） |
| Berkson's paradox | 伯克森悖论 |
| Simpson's paradox / reversal | 辛普森悖论 / 辛普森逆转 |
| aggregated / disaggregated data | 合并数据 / 分层数据 |
| stratify, subgroup | 分层、亚组 |
| Reichenbach's common cause principle | 赖兴巴赫共同原因原则 |
| intervention | 干预 |
| randomized experiment | 随机对照实验 |
| exchangeability | 可交换性 |
| mutual information | 互信息 |
| confounding | 混杂 |
| chance (random variability) | 偶然性（随机变异） |

## Pitfalls for the writer

- Do not quote Berkeley admissions numbers or attribute them to Bickel et al. 1975; we did not read it.
- Do not say Simpson (1951) "discovered" the reversal or called it a paradox: per P13, Pearson/Yule saw vanishing associations, Cohen & Nagel (1934) first noted reversal, Blyth (1972) coined "paradox".
- Pearl's claim that the paradox is "resolved" is his position (title of P13 §2); present it as his argument.
- Do not imply "control for the third variable" is always right — story 2 shows it can be wrong. Do not state the general back-door criterion; link `backdoor-adjustment`.
- Reichenbach's principle is quoted via S21; we did not read Reichenbach.
- Reverse causation in Part A gives effect −0.002, not exactly 0: sampling noise. Say "about 0".
- Story 2's $Z$ is a post-treatment variable; do not call it "severity" in story 2 (severity cannot be caused by the treatment given before it is measured); call it a post-treatment marker.
- The collider/selection mechanism gets one paragraph here; depth belongs to `collider-bias`.
- `covariance-correlation` already uses $X=Z+U$, $Y=Z+V$; refer to it rather than re-deriving.
