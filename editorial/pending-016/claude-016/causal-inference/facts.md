# causal-inference — research fact sheet (batch 016)

Catalogue: `causal-inference|因果推断概览|Causal inference overview` (`src/data/catalogue.txt` line 810, first entry of the `# causal` block).
Researched 2026-12-03 by a Claude research subagent. Fact cutoff 2026-09-04. All sources are 2009–2026 (the What If PDF is the authors' online version dated 19 August 2026, before the cutoff).

## Scope

**This article answers:** what a causal question is and why it differs from a statistical one; the two formal languages for it — potential outcomes (counterfactual notation $Y^a$, consistency, exchangeability, positivity) and structural causal models with graphs ($do(\cdot)$, causal diagrams); how the two relate (Pearl: $Y_x(u)$ is derived from a structural model; Hernán & Robins: every causal DAG stands for an underlying counterfactual model); what "identification" means and why it comes before estimation; why randomization makes association equal causation; the overall workflow (question → assumptions → estimand → estimate → checks); the three-level hierarchy of questions in one paragraph; and where causal ideas meet machine learning (distribution shift, the "statistical vs causal vs mechanistic" model taxonomy).

**This is the hub article of the causal block. Belongs to neighbours (link, do not re-teach):**
- `correlation-causation` (this batch) — why association differs from causation: Simpson's paradox, reverse causation, common causes, the Reichenbach principle. Here: one paragraph + link; use only the heart-transplant-style "association ≠ causation" contrast that comes out of the potential-outcomes definitions.
- `structural-causal-models` (this batch) — structural equations, the $do$ operator as equation replacement, truncated factorization, unit-level counterfactuals, the ladder in detail. Here: define $do(x)$ in one sentence and show one equation pair; do not derive truncated factorization.
- `causal-graphs` (this batch) — DAG vocabulary, paths, d-separation, causal Markov condition, faithfulness. Here: say a causal diagram encodes assumptions in its missing arrows; link.
- `confounding`, `collider-bias`, `backdoor-adjustment`, `frontdoor-adjustment` (later in this batch, researched separately) — refer to them as inline code. Do NOT state the back-door criterion or front-door formula here. The example's standardization step may be called "adjusting for the only common cause, justified in `backdoor-adjustment`".
- Catalogue-only (not yet written): `potential-outcomes`, `randomized-experiments`, `do-calculus`, `counterfactuals`, `causal-discovery`, `instrumental-variables`, `propensity-scores`, `inverse-probability-weighting`, `heterogeneous-treatment-effects`. Name them as further topics; do not teach them.
- Published, link normally: `conditional-probability`, `independence`, `bayes-theorem` (only to note that Bayesian updating is still rung-1 reasoning), `bayesian-networks`, `covariance-correlation`, `linear-regression`, `sampling-bias` (random sampling ≠ random assignment), `pearl` (history essay), `hypothesis-testing`, `representation-learning`.

## Kind and level

- kind: `concept`
- level: `beginner`

## Sources actually read

| id | what |
|---|---|
| `pearl-causal-overview-2009` (existing ID, reused; the current row in `src/data/sources.ts` has no note) | J. Pearl, "Causal inference in statistics: An overview", *Statistics Surveys* 3: 96–146, 2009, DOI 10.1214/09-SS057. Read as UCLA technical report R-350 (September 2009), `ftp.cs.ucla.edu/pub/stat_ser/r350.pdf`, 51 pp., which prints journal page numbers in its running heads; cited by journal page. For this topic: abstract p. 96; §1 pp. 97–98; §2.1–2.4 pp. 99–102; §3 opening pp. 102–103; §3.2.1 pp. 107–108 (do operator, eqs. 6–9, identification question); Definition 2 p. 109; §4 opening, §4.1, §4.2 pp. 126–131. Footnotes 1–5 read. Not read for this topic: §3.3–3.3.3 (back-door etc., left to later topics), §3.5, §5, §6. |
| `hernan-robins-what-if-2026-scoped-016` | M. A. Hernán & J. M. Robins, *Causal Inference: What If*, authors' online PDF dated 19 August 2026 (365 pp.; suggested citation in the PDF: Chapman & Hall/CRC, 2020), `miguelhernan.org/s/hernanrobins_WhatIf_19aug26.pdf`. Printed page = PDF page − 9 in Part I. For this topic: Introduction pp. vii–viii; Chapter 1 in full pp. 3–12 (§1.1–1.5, Fine Points 1.1–1.2, Technical Points 1.1–1.2); Chapter 2 opening and §2.1 pp. 13–15 (to the start of Technical Point 2.1); §3.1 pp. 27–28; §6.1 pp. 75–77 incl. Technical Points 6.1–6.2. |
| `pearl-seven-tools-2018-scoped-016` | J. Pearl, "The Seven Tools of Causal Inference with Reflections on Machine Learning", UCLA technical report R-481 (November 2018), author's version marked "Forthcoming, Communications of the ACM", `ftp.cs.ucla.edu/pub/stat_ser/r481.pdf`, 6 pp. Read in full (pp. 1–6: three-layer hierarchy with Fig. 1, SCM "inference engine" Fig. 2, Tools 1–7, conclusions). The published CACM version was not read; do not cite its volume/pages. |
| `scholkopf-causal-representation-2021-scoped-016` | B. Schölkopf, F. Locatello, S. Bauer, N. R. Ke, N. Kalchbrenner, A. Goyal, Y. Bengio, "Towards Causal Representation Learning", arXiv:2102.11107v1 (22 Feb 2021). Read pp. 1–6: abstract, §I (incl. "A causality perspective", contributions), §II "Levels of causal modeling" with Table I (p. 3) and §II-A to II-D (pp. 3–4), §III-A to III-D (pp. 4–6), opening of §IV and the ICM principle (p. 6). Not read: §IV after the principle, §V–VIII, references beyond lookup. The published journal version was not read. |

Not read (do not cite): Holland 1986 *JASA* "Statistics and Causal Inference" (not accessed); Rubin 1974; Neyman 1923; Pearl 2000/2009 *Causality*; Peters, Janzing & Schölkopf *Elements of Causal Inference* (download from OAPEN failed); Pearl, Glymour & Jewell *Primer*; Imbens & Rubin 2015.

## Key claims

Abbreviations: P09 = `pearl-causal-overview-2009` (journal pages); WI = `hernan-robins-what-if-2026-scoped-016` (printed pages); P18 = `pearl-seven-tools-2018-scoped-016`; S21 = `scholkopf-causal-representation-2021-scoped-016`.

**What a causal question is**
1. Standard statistical analysis estimates parameters of a distribution and works while experimental conditions stay the same; causal analysis also asks how beliefs and probabilities change under changing conditions such as treatments or external interventions. [P09 §2.1 p. 99]
2. Pearl's demarcation: an associational concept is any relationship definable from the joint distribution of observed variables (e.g. correlation, regression, conditional independence, likelihood, propensity score, odds ratio, "controlling for"); a causal concept is one that cannot be so defined (e.g. randomization, effect, confounding, intervention, instrumental variable, attribution). [P09 §2.2 pp. 99–100]
3. Consequently causal claims cannot be substantiated from associations alone, even at population level; every causal conclusion rests on some causal assumption that is not testable in observational studies. [P09 §2.1 p. 99]
4. Causal assumptions cannot be verified even in principle without experimental control; unlike priors on statistical parameters, sensitivity to causal assumptions does not shrink as the sample grows. [P09 §2.4 p. 101]
5. Pearl's examples of causal questions — drug efficacy, hiring discrimination, avoidable crimes, cause of a specific death — need knowledge of the data-generating process and cannot be computed from data or their distribution alone. [P09 §1 p. 97]
6. Hernán & Robins frame their book around identification and estimation of causal effects in populations — numerical quantities measuring how an outcome's distribution changes under different interventions — and say causal inference cannot be reduced to a collection of data-analysis recipes. [WI Introduction p. vii]

**Language 1: potential (counterfactual) outcomes**
7. For a binary treatment $A$ and outcome $Y$, $Y^{a=1}$ and $Y^{a=0}$ are the outcomes that would be observed under treatment and no treatment; $A$ has an individual causal effect if $Y^{a=1}\neq Y^{a=0}$ for that individual. These are called potential or counterfactual outcomes. [WI §1.1 pp. 3–4]
8. Consistency: an individual with observed treatment $A=a$ has observed outcome $Y=Y^a$ (written $Y=Y^A$). [WI §1.1 p. 4] Pearl writes the same constraint as $X=x \Rightarrow Y_x = Y$, attributing it to Robins (1986). [P09 §4.1 eq. (36) p. 127]
9. Only one potential outcome is observed per individual, so individual effects cannot in general be identified ("missing data"). [WI §1.1 p. 4]
10. An average causal effect is present if $E[Y^{a=1}]\neq E[Y^{a=0}]$; it always equals the average of individual effects $E[Y^{a=1}-Y^{a=0}]$; a null average effect does not imply no individual effects (in their 20-person table, 6 harmed and 6 helped cancel). [WI §1.2 pp. 4–6]
11. The variance of individual effects $\mathrm{Var}(Y^{a=1}-Y^{a=0})$ is not identified even in a randomized trial, because $Y^{a=1}$ and $Y^{a=0}$ are never observed together, so their covariance is unknown; contrasts of the two marginal distributions are identifiable. [WI Technical Point 1.1 p. 6]
12. Causal effects can be measured on different scales — risk difference, risk ratio, odds ratio; the causal risk difference is the average individual effect, the causal risk ratio is not the average of any individual effects. [WI §1.3 p. 7 and margin]
13. Defining a counterfactual assumes no interference (one individual's treatment does not change another's outcome), part of Rubin's SUTVA. [WI Fine Point 1.1 p. 5]
14. Association compares two disjoint subsets of the actual population (the treated vs the untreated, $\Pr[Y=1\mid A=a]$); causation compares the whole population under two different treatment values ($\Pr[Y^a=1]$). Hence "association is not causation". [WI §1.5 pp. 10–12]
15. Hernán & Robins' margin example: a causal risk ratio of 0.5 for aspirin can coexist with an associational risk ratio of 1.5 if high-risk patients are preferentially prescribed aspirin. [WI §1.5 p. 12, margin]

**Randomization, identification, and the three conditions**
16. Randomization makes the missing potential outcomes missing by chance, which produces exchangeability $Y^a \perp\!\!\!\perp A$; then the associational risk equals the causal risk, so effect measures can be consistently estimated. [WI §2.1 pp. 13–15]
17. An observational study can be analysed like a conditionally randomized experiment only if three identifiability conditions hold: consistency, conditional exchangeability given measured covariates $L$, and positivity (every treatment value has positive probability within each level of $L$); the authors call these conditions "often heroic". [WI §3.1 pp. 27–28]
18. Identification means a causal quantity is uniquely determined by the distribution of observed data under the stated assumptions: Pearl's Definition 2 — $Q$ is identifiable given assumptions $A$ if any two models satisfying $A$ that produce the same observed distribution give the same $Q$. [P09 §3.2.1–3.2.2, Definition 2 p. 109] (The printed eq. (10) has a typo, $P(M_1)=P(M_1)$; quote the prose definition, not the equation.)
19. Pearl's SCM inference engine takes three inputs — assumptions (a graph), a query, and data — and returns an estimand (a formula that answers the query from any data), an estimate, and fit indices; when the query is not identifiable the engine should report failure. [P18 pp. 3–4, Fig. 2]

**Language 2: structural models, $do(\cdot)$, graphs — and how the languages relate**
20. Pearl's structural causal model (SCM) combines structural equation models from economics and social science, the Neyman–Rubin potential-outcome framework, and graphical models. [P09 §3 p. 102]
21. The $do(x)$ operator simulates a physical intervention by deleting the equation for $X$ and replacing it with the constant $X=x$, leaving the rest of the model unchanged; $P(y\mid do(x))$ is the post-intervention distribution. [P09 §3.2.1 pp. 107–108, eqs. (6)–(7)] Pearl notes $P(Y=y\mid do(X=x))$ is the same quantity as $P(Y_x=y)$, what a randomized controlled experiment estimates. [P09 footnote 4 p. 101]
22. In the structural framework the unit-level counterfactual $Y_x(u)$ is derived (the solution for $Y$ in the modified model), whereas in the Neyman–Rubin approach it is a primitive. [P09 §3.4 Definition 4 p. 120; §4 pp. 126–127]
23. Pearl argues the potential-outcome framework is subsumed by the SCM and that expressing assumptions as counterfactual independencies (e.g. conditional ignorability $Y_x\perp\!\!\!\perp X\mid Z$) is hard to judge without a graph; he grants the counterfactual algebra is powerful once a problem is formalized. [P09 §4.2 pp. 128–130] (This is Pearl's position, not a consensus — see pitfalls.)
24. Hernán & Robins: each causal DAG represents an underlying counterfactual model; the two approaches are "intimately linked", and many find the graphical approach more intuitive. [WI §6.1 pp. 76–77, Technical Point 6.2] Their causal DAG requires that all common causes of any pair of variables on the graph are on the graph. [WI Technical Point 6.1 p. 76]

**Levels and ML connection**
25. Pearl's three-layer hierarchy: association ($P(y\mid x)$, "seeing"), intervention ($P(y\mid do(x),z)$, "doing"), counterfactuals ($P(y_x\mid x',y')$, "imagining"); questions at a level can only be answered with information from that level or higher. [P18 pp. 1–2, Fig. 1]
26. Pearl's SCM has three parts: graphical models, structural equations, counterfactual and interventional logic. [P18 p. 3]
27. Schölkopf et al. rank model types (Table I): mechanistic/physical models, structural causal models, causal graphical models, and statistical models all predict in the i.i.d. setting; statistical models do not predict under distribution shift/intervention; only mechanistic models and SCMs answer counterfactual questions; statistical models are the ones reliably learnable from data. [S21 Table I p. 3]
28. A statistical model's predictions are only accurate within identical experimental conditions; an intervention changes the data distribution (stork-and-birth-rate example: storks predict births, but changing the stork population would not change births). [S21 §II-A p. 3]
29. Learning causal relations often requires data from multiple environments or the ability to intervene; some methods assume causal sufficiency (all common causes observed). [S21 §II-D p. 4]

## Equations

$$
\text{ACE} = E[Y^{a=1}] - E[Y^{a=0}] = E[Y^{a=1}-Y^{a=0}]
$$
$Y^{a}$: outcome that would occur if treatment were set to $a$. Reading: the average causal effect compares the whole population under treatment with the same population under no treatment.

$$
\text{AD} = E[Y \mid A=1] - E[Y \mid A=0]
$$
AD: associational difference. Reading: compares the people who happened to be treated with those who happened not to be.

$$
Y = Y^{A} \qquad\text{(consistency)}, \qquad Y^{a} \perp\!\!\!\perp A \;\Rightarrow\; E[Y \mid A=a] = E[Y^{a}]
$$
Reading: if the observed outcome is the potential outcome for the received treatment, and treatment is independent of potential outcomes (as randomization makes it), the group mean equals the counterfactual mean. (Derivation: $E[Y\mid A=a]=E[Y^a\mid A=a]=E[Y^a]$.)

$$
P(Y=y \mid do(X=x)) = P(Y_{x}=y)
$$
Reading: the structural "do" notation and the potential-outcome notation name the same interventional quantity [P09 footnote 4].

## Worked example (`example.py`, original synthetic population)

200,000 synthetic people, seed 16, numpy only, ~0.3 s. Severity $L\sim\text{Bernoulli}(0.4)$; potential death risk $p(a,l)=0.2+0.5l-0.1a$, so the true ACE is exactly −0.1 (treatment saves lives). Both potential outcomes come from one shared uniform frailty $U$ per person: $Y^a=\mathbf 1[U<p(a,L)]$. Observational treatment: $\Pr(A=1\mid L=1)=0.8$, $\Pr(A=1\mid L=0)=0.2$ (sicker people treated more). Same people also put through a coin-flip trial.

Numbers to quote (from `example.stdout.txt`):
- Full table: $\Pr[Y^1=1]=0.2985$, $\Pr[Y^0=1]=0.3980$, ACE $=-0.0995$ (exact −0.1000).
- Share of individuals whose two potential outcomes differ: 0.0995 (exact 0.1000) under the shared-frailty coupling; under an alternative world with the same marginal risks but independent noise per arm, ACE $=-0.0982$ while the share is 0.3399 (exact 0.3400). Point: the ACE is the same, the fraction of people actually affected is not — data on marginals cannot tell these worlds apart (WI Technical Point 1.1).
- Observational: $\Pr[Y=1\mid A=1]=0.4625$, $\Pr[Y=1\mid A=0]=0.2686$, associational risk difference $+0.1940$ (exact population value $+0.1922$). Treatment looks harmful; it is beneficial.
- Randomized: risk difference $-0.0956$ (target −0.1000; sampling noise).
- Observational data standardized over $L$ (valid here only because $L$ is, by construction, the only common cause — identification is assumed, not discovered): $-0.0953$.
- Structural view: $E[Y\mid do(A=1)]-E[Y\mid do(A=0)] = 0.2985-0.3980=-0.0995$ — identical to the potential-outcome ACE because it reuses the same $U$ (the two languages describe the same quantity).

Exact hand check of the observational value: $\Pr(A=1)=0.4\cdot0.8+0.6\cdot0.2=0.44$; $\Pr(L=1\mid A=1)=0.32/0.44=0.7273$, so $E[Y\mid A=1]=0.1+0.5\cdot0.7273=0.4636$; $\Pr(L=1\mid A=0)=0.08/0.56=0.1429$, so $E[Y\mid A=0]=0.2+0.5\cdot0.1429=0.2714$; difference $0.1922$.

## Exercises (with answers)

1. **Understanding.** In a study, the 30% of patients who chose a new drug have lower mortality than the rest. Which quantity does this compare, and which quantity does a causal question ask about? *Answer:* It compares $E[Y\mid A=1]$ and $E[Y\mid A=0]$ — two different subgroups of the actual population. The causal question asks about $E[Y^{1}]$ vs $E[Y^{0}]$ — the same whole population under two treatment values. They coincide only under conditions such as exchangeability (e.g. randomization).
2. **Hand calculation.** Use the example's model: $\Pr(L=1)=0.4$, risk $0.2+0.5l-0.1a$, $\Pr(A=1\mid L=1)=0.8$, $\Pr(A=1\mid L=0)=0.2$. Compute the associational risk difference and the ACE. *Answer:* ACE $=-0.1$ because the risk drops by 0.1 for everyone. Associational: $\Pr(L=1\mid A=1)=0.32/0.44=0.727$, $\Pr(L=1\mid A=0)=0.08/0.56=0.143$; $E[Y\mid A=1]=0.1+0.5(0.727)=0.464$, $E[Y\mid A=0]=0.2+0.5(0.143)=0.271$; difference $+0.192$. Sign flips because treated people are mostly severe cases.
3. **Boundary / counterexample.** A randomized trial finds ACE = 0. Does this show the treatment affects no one? *Answer:* No. A null average effect is compatible with equal numbers harmed and helped (WI's 20-person table: 6 and 6). The sharp null (no individual effect) implies the average null, not conversely; and the share of affected individuals is not identified from the trial (in the example, 0.10 vs 0.34 with the same marginals).
4. **Transfer / method choice.** A product team asks: (a) "Will users who see feature F churn less if we roll F out to everyone?" (b) "Users who opened F churn less — will they keep churning less?" (c) "Would this specific user have stayed had we not shown F?" Place each on Pearl's hierarchy and say what data/assumptions each needs. *Answer:* (b) is association (rung 1): predictable from observational data. (a) is intervention (rung 2): needs a randomized rollout (A/B test) or observational data plus causal assumptions that make the effect identifiable (e.g. all common causes measured). (c) is a unit-level counterfactual (rung 3): needs a structural model; experiments alone generally cannot answer it [P18 p. 2; P09 §3.4 p. 121].
5. **Evidence judgment.** An analysis "controls for every available covariate" and reports a causal effect. What is missing? *Answer:* A stated causal question and causal assumptions. Pearl: "controlling for" is an associational operation; whether adjustment removes bias depends on causal structure, which data alone cannot reveal (some covariates, e.g. variables affected by treatment or colliders, can add bias — see `backdoor-adjustment`, `collider-bias`).

## Chinese terminology

| English | Chinese |
|---|---|
| causal inference | 因果推断 |
| causal question | 因果问题 |
| association / associational | 关联 / 关联性的 |
| causation | 因果关系 |
| intervention | 干预 |
| treatment, exposure | 处理（处置）、暴露 |
| outcome | 结果 |
| potential outcome / counterfactual outcome | 潜在结果 / 反事实结果 |
| individual causal effect | 个体因果效应 |
| average causal effect (ACE) | 平均因果效应 |
| risk difference / risk ratio / odds ratio | 风险差 / 风险比 / 比值比 |
| consistency | 一致性 |
| exchangeability (conditional) | （条件）可交换性 |
| positivity | 正值性 |
| no interference / SUTVA | 无干扰 / 稳定单元处理值假设（SUTVA） |
| identification / identifiable | 识别 / 可识别 |
| estimand / estimate | 估计目标（被估量）/ 估计值 |
| randomized experiment | 随机对照实验（catalogue name） |
| observational study | 观察性研究 |
| standardization | 标准化 |
| structural causal model (SCM) | 结构因果模型 |
| do operator / post-intervention distribution | do 算子 / 干预后分布 |
| causal diagram, DAG | 因果图、有向无环图 |
| ladder (hierarchy) of causation: association, intervention, counterfactuals | 因果阶梯（因果层级）：关联、干预、反事实 |
| distribution shift | 分布偏移 |
| causal sufficiency | 因果充分性 |
| confounding | 混杂（catalogue `confounding` = 混杂因素） |

(Grep showed prior zh usage: 识别, 潜在结果, 伪相关, 混杂, 一致性 in existing articles; `pearl.mdx` uses 干预, 反事实.)

## Pitfalls for the writer

- Do not say randomization guarantees a correct answer in a finite sample; it makes missing potential outcomes missing by chance (exchangeability in expectation). The example's RCT gives −0.0956, not −0.1.
- Do not present the standardization step as discovering confounders. It is valid only because the code builds $L$ as the only common cause. Leave the criterion to `backdoor-adjustment`.
- Pearl's claim that potential outcomes are "subsumed" by SCM and his criticism of ignorability language are his position (P09 §4). Hernán & Robins present the two as linked notations; describe it as a difference in emphasis, not a settled verdict.
- Do not attribute the "ladder of causation" wording to P09; the three-layer hierarchy with that table is from P18 (Pearl calls it "causal hierarchy" / "three layer causal hierarchy").
- Do not cite Holland 1986, Rubin 1974 or Neyman 1923 as read sources; they can be named as names WI/P09 attribute ideas to ("Neyman (1923) … Rubin (1974)" per P09 p. 102 and WI p. 13 margin).
- What If's suggested citation year is 2020 but the PDF read is dated 19 August 2026; cite the version read.
- P09 eq. (10) typo ($P(M_1)=P(M_1)$) — use the prose definition.
- Keep d-separation, Simpson's paradox and the back-door criterion out of the body except as one-line pointers.
- The "share with $Y^1\neq Y^0$" numbers depend on an unobservable coupling; present them as two possible worlds, not as estimates.
