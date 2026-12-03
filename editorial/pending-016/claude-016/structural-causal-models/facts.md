# structural-causal-models — research fact sheet (batch 016)

Catalogue: `structural-causal-models|结构因果模型|Structural causal models` (`src/data/catalogue.txt` line 812).
Researched 2026-12-03 by a Claude research subagent. Fact cutoff 2026-09-04.

## Scope

**This article answers:** what a structural causal model (SCM) is — endogenous variables, exogenous background variables, one structural assignment per variable, a distribution over the exogenous variables; why a structural equation is an asymmetric assignment, not an algebraic equality; how the model induces an observational distribution, a causal diagram and (if Markovian) the causal Markov factorization; how an intervention $do(X=x)$ replaces one assignment and yields a post-intervention distribution (truncated factorization); hard vs soft interventions; why a structural coefficient is an effect coefficient by derivation, regardless of correlations among background factors, while a regression slope need not be; how unit-level counterfactuals are computed by solving the modified model with the unit's background values; Pearl's three-level hierarchy (association, intervention, counterfactual) and why rung 3 needs the functional form, not only conditional distributions; autonomy/modularity and the independent causal mechanisms (ICM) principle; Wright's path analysis as historical origin.

**Belongs to neighbours (link, do not re-teach):**
- `causal-inference` (this batch) — overall framework, potential-outcomes notation, consistency/exchangeability/positivity, identification. Here: state Pearl's link $Y_x(u)$ = solution of the modified model and the consistency/composition rules briefly; link.
- `causal-graphs` (this batch) — DAG vocabulary, d-separation, Markov properties, faithfulness, Markov equivalence. Here: say the SCM induces a graph (parents = arguments of $f_i$) and state the factorization theorem; leave d-separation to `causal-graphs`.
- `correlation-causation` (this batch) — Simpson's paradox, reverse causation.
- `confounding`, `backdoor-adjustment`, `frontdoor-adjustment` (later) — when $P(y\mid do(x))$ can be computed from observational data; adjustment for parents is a special case they own. Here: the example's hidden-confounder model just shows that regression ≠ intervention; do not present adjustment formulas beyond truncated factorization.
- Catalogue-only: `do-calculus` (rules for transforming do-expressions; name only), `counterfactuals` (deeper counterfactual reasoning: probabilities of necessity/sufficiency, mediation; name only), `potential-outcomes`, `causal-discovery`, `instrumental-variables`.
- Published, link: `linear-regression` (slope vs structural coefficient), `bayesian-networks` (factorization without causal reading), `conditional-probability`, `pearl` (history essay; it already has a two-model example where models agree observationally but differ under intervention — our Part B is different: agree on rungs 1 and 2, differ on rung 3), `disentanglement` and `representation-learning` (causal representation learning pointer), `markov-chains` not needed.

## Kind and level

- kind: `concept`
- level: `intermediate`

## Sources actually read

| id | what |
|---|---|
| `pearl-causal-overview-2009` (existing ID, reused) | Pearl 2009, *Statistics Surveys* 3: 96–146, read as R-350, journal pages. For this topic: §2.4 p. 101 (notations $Y_x(u)$, $do$; footnote 4); §3 opening pp. 102–103; §3.1 pp. 103–106 (Wright 1921, eqs. 1–4, exogenous/endogenous, background factors vs regression residuals, missing links, Fig. 2, "seven causal assumptions"); §3.2 p. 107 (nonparametric eq. 5, autonomy); §3.2.1 pp. 107–108 (do operator, eqs. 6–9); Definition 2 p. 109; §3.2.2 pp. 109–110 (eqs. 11–14); §3.2.3 pp. 110–112 (Markovian, Theorem 1 eq. 15, eq. 16, Corollary 1 eq. 17, footnote 8, eqs. 18–22); §3.4 pp. 119–122 (Definition 4 eq. 27, eq. 28, linear counterfactual example, non-identifiability of attribution, joint counterfactuals, footnotes 11–14); §4.1 pp. 127–128 (eqs. 36–38); §4.3 pp. 131–132 (eqs. 41–45). |
| `pearl-seven-tools-2018-scoped-016` | Pearl R-481 (Nov 2018), all 6 pp.: three-layer hierarchy p. 1, Fig. 1 and text p. 2; SCM parts and inference engine p. 3; Tool 3 counterfactuals p. 4. |
| `scholkopf-causal-representation-2021-scoped-016` | arXiv:2102.11107v1, for this topic: §I "A causality perspective" p. 2; §II pp. 2–3 (differential equations as the gold standard, footnote 1; Table I p. 3; §II-C counterfactual example p. 3 and footnote 2 p. 3); §III-C p. 5 (SCM definition eq. (3), joint independence of noises, causal factorization eq. (4), latent confounders, interventions: hard/soft/uncertain, pp. 5–6); §III-D p. 6 (difference between statistical models, causal graphical models and SCMs; only SCMs give counterfactuals; many SCMs per conditional); §IV opening and ICM principle p. 6, altitude–temperature example p. 6. |
| `hernan-robins-what-if-2026-scoped-016` | For this topic only Technical Points 6.2–6.3 pp. 77–78 (NPSEM, one-step-ahead counterfactuals, NPSEM-IE vs FFRCISTG; Robins 1986). |

Not read: Pearl 2000/2009 *Causality* (incl. ch. 7 abduction–action–prediction), Pearl, Glymour & Jewell *Primer*, Peters, Janzing & Schölkopf *Elements of Causal Inference* (OAPEN download failed), Wright 1921, Haavelmo 1943, Strotz & Wold 1960, Bareinboim et al. on the causal hierarchy theorem, Balke & Pearl 1994/1995.

## Key claims

Abbreviations: P09, P18, S21, WI.

**Definition and history**
1. The earliest attempt to write causal relations mathematically was Sewall Wright's 1921 path analysis: linear equations such as $y=\beta x+u_Y$ combined with a diagram of arrows from causes to effects. [P09 §3.1 p. 103]
2. An algebraic equation is symmetric ($y=\beta x+u_Y$ can be rewritten $x=(y-u_Y)/\beta$), so it cannot by itself express direction; the structural reading is an assignment process in which Nature looks at $x$ and $u$ and assigns $y$. [P09 §3.1 pp. 103–104, eqs. (1)–(2)]
3. Exogenous variables $U$ are background factors the modeler leaves unexplained (they influence but are not influenced by model variables); endogenous variables are explained by the model. [P09 §3.1 p. 104]
4. Background factors in structural equations differ from regression residuals: residuals are by definition uncorrelated with regressors; background factors are part of reality and may be correlated with other variables. [P09 §3.1 p. 104]
5. Nonparametric SCM: each observed variable is a function of its direct causes and its own background variable, e.g. $z=f_Z(u_Z)$, $x=f_X(z,u_X)$, $y=f_Y(x,u_Y)$; leaving a variable out of an argument list is the claim that Nature ignores it. [P09 §3.2 p. 107, eq. (5)]
6. A set of such functions is *structural* if each function is autonomous: invariant to changes in the form of the other functions (Simon 1953; Koopmans 1953). [P09 §3.2 p. 107]
7. S21's definition: variables $X_1,\dots,X_n$ on a DAG, each $X_i:=f_i(\mathrm{PA}_i,U_i)$ with jointly independent noises $U_i$; recursive application gives the observational joint distribution, which satisfies the causal Markov condition. [S21 §III-C p. 5, eq. (3)] If the noises were dependent, by the common cause principle some further variable would explain the dependence and the model would not be causally sufficient. [S21 p. 5]
8. Causal assumptions are encoded in *missing* links: a missing arrow claims zero direct influence, a missing double arrow claims zero covariance between background factors. [P09 §3.1 p. 105] Each assumption is untestable alone, but together they can have testable implications (the three-variable chain encodes seven such assumptions and implies $Z\perp\!\!\!\perp Y\mid X$). [P09 §3.1 p. 106]
9. Pearl's SCM combines structural equation models (economics/social science), the Neyman–Rubin potential-outcome framework, and graphical models; in P18 he lists its parts as graphical models, structural equations, and counterfactual and interventional logic. [P09 §3 p. 102; P18 p. 3]

**Interventions**
10. $do(x)$ deletes the equation for $X$ and substitutes $X=x$, keeping the rest unchanged; the resulting model $M_x$ defines the post-intervention distribution $P_M(y\mid do(x)) := P_{M_x}(y)$. [P09 §3.2.1 pp. 107–108, eqs. (6)–(7)]
11. Effects are contrasts of post-intervention quantities, e.g. $E(Y\mid do(x'))-E(Y\mid do(x))$ or the experimental risk ratio. [P09 p. 108, eqs. (8)–(9)]
12. Interventions in S21's taxonomy: hard/perfect (assignment set to a constant), soft/imperfect (function or noise changed, i.e. conditional given parents changed), uncertain (learner unsure which mechanism changed). [S21 §III-C pp. 5–6]
13. In the chain $Z\to X\to Y$ with independent background factors, $E(Y\mid do(x_0))=E(Y\mid X=x_0)$; the derivation uses that $Y$ depends only on $X$ and $U_Y$ and that $U_Y$ is independent of $X$. [P09 §3.2.2 pp. 109, eqs. (11)–(13)]
14. In the linear model $y=\beta x+u_Y$, $E(Y\mid do(x_0))=\beta x_0$: $\beta$ is *proven* to be the effect coefficient, regardless of how $X$ is chosen or whether $U_X$ and $U_Y$ are correlated; correlations only impede estimating $\beta$ from observational data. Structural equations say nothing about $E(Y\mid X=x)$ in general. [P09 §3.2.2 p. 110, eq. (14)]
15. A model is Markovian if its graph is acyclic and all error terms are jointly independent; then every causal effect is identifiable. [P09 §3.2.3 p. 110]
16. Causal Markov condition (Pearl's Theorem 1): any distribution generated by a Markovian model factorizes as $\prod_i P(v_i\mid pa_i)$ over endogenous parents. [P09 Theorem 1 p. 110, eq. (15)]
17. Truncated factorization (Corollary 1): under $do(X=x_0)$, delete the factors of intervened variables and evaluate the rest at $X=x_0$; Spirtes et al. (1993) called it the "Manipulation Theorem", and it is implicit in Robins' (1987) G-computation formula. [P09 Corollary 1 p. 111, eq. (17), footnote 8] It also handles joint/sequential interventions. [P09 p. 112, eqs. (21)–(22)]

**Counterfactuals and the hierarchy**
18. Unit-level counterfactual (Definition 4): $Y_x(u)$ is the solution for $Y$ in the modified model $M_x$ with background $U=u$; "had X been x" is a minimal modification replacing $X$'s equation by a constant. [P09 §3.4 Definition 4 p. 120, eq. (27)]
19. A unit is identified with its vector of background attributes $u$; the functions are the same across units, only $u$ varies. [P09 p. 120]
20. Linear counterfactual worked by Pearl: observing $X=x_0$, $Y=y_0$ in $x=u_X$, $y=\beta x+u_Y$ fixes $U_Y=y_0-\beta x_0$, so $Y_{x_1}=\beta(x_1-x_0)+y_0$ with probability one. In nonlinear systems the answer also depends on the distribution of the background variables, so attribution queries are generally not identifiable in nonparametric models. [P09 §3.4 p. 121] (The printed second equation reads $y=\beta x+u_X$; from context it should be $u_Y$ — do not reproduce the typo.)
21. Questions of attribution or susceptibility cannot be answered from experiments because no individual can be tested both with and without treatment. [P09 §3.4 p. 119, footnote 11]
22. Joint counterfactuals like "$Y_{x}=y$ and $Y_{x'}=y'$" get well-defined probabilities because each is evaluated in its own submodel with the same $u$. [P09 p. 121]
23. Consistency $X=x\Rightarrow Y_x=Y$ and the two rules Pearl says suffice under the structural interpretation, $Y_{yz}=y$ and $X_z=x\Rightarrow Y_{xz}=Y_z$, follow automatically from the structural definition. [P09 §4.1 pp. 127–128, eqs. (36)–(38)] Missing arrows translate to exclusion restrictions and missing dashed arcs to independence restrictions on potential outcomes. [P09 §4.3 pp. 131–132, eqs. (41)–(42)]
24. Pearl's hierarchy: level 1 association $P(y\mid x)$, level 2 intervention $P(y\mid do(x),z)$, level 3 counterfactuals $P(y_x\mid x',y')$; level-$i$ questions need information from level $i$ or higher; counterfactuals require functional (structural equation) models or their properties. [P18 pp. 1–2, Fig. 1]
25. Only SCMs (not causal graphical models, i.e. graphs plus conditionals) allow computing counterfactuals, because one must fix the noise values; many different SCMs (choices of functions and noise) represent the same conditional. [S21 §III-D p. 6]
26. Interventional and counterfactual queries form a continuum: $P(A\mid B, do(C))$ is a plain intervention when $B$ is empty and a counterfactual when $B$ contains all noise terms. [S21 footnote 2 p. 3]
27. In S21's model taxonomy, SCMs predict under distribution shift/intervention and answer counterfactual questions; causal graphical models predict under interventions but do not answer counterfactuals. [S21 Table I p. 3]
28. Independent causal mechanisms (ICM) principle: the causal generative process consists of autonomous modules that do not inform or influence each other; probabilistically, each variable's conditional given its causes does not inform or influence the other mechanisms. Example: altitude → temperature, $P(T\mid A)$ may be nearly invariant across countries while $P(A)$ differs. [S21 §IV p. 6]
29. Hernán & Robins' causal DAGs are defined via nonparametric structural equation models (NPSEM; Robins 1986's FCISTG); Pearl usually assumes mutually independent errors (NPSEM-IE), which imposes more independence assumptions than Robins' FFRCISTG. [WI Technical Points 6.2–6.3 pp. 77–78]

## Equations

$$
X_i := f_i(\mathrm{PA}_i, U_i), \qquad i = 1,\dots,n
$$
$\mathrm{PA}_i$: direct causes (parents) of $X_i$; $U_i$: background (exogenous) variable; $:=$ marks an assignment. Reading: each variable is produced by its own mechanism from its direct causes and its own unexplained factor.

$$
P(v_1,\dots,v_n) = \prod_{i} P(v_i \mid pa_i)
$$
Reading: in a Markovian model the joint distribution factors into one mechanism per variable (P09 eq. 15).

$$
P(v_1,\dots,v_n \mid do(X=x)) = \prod_{i:\, V_i \notin X} P(v_i \mid pa_i)\Big|_{X=x}
$$
Reading: to intervene, drop the intervened variables' factors and plug in the set values; the other mechanisms are unchanged (P09 eq. 17; write for $v$ consistent with $x$).

$$
Y_x(u) := Y_{M_x}(u)
$$
Reading: the counterfactual value of $Y$ for unit $u$ is what the modified model $M_x$ outputs with that unit's background values (P09 eq. 27).

$$
y = \beta x + u_Y \;\Rightarrow\; E[Y \mid do(X=x)] = \beta x
$$
Reading: the structural coefficient is the effect of setting $X$, whatever correlates with $u_Y$ (P09 eq. 14).

## Worked example (`example.py`, original synthetic SCMs)

Seed 16, $N=500{,}000$, numpy + itertools, ~0.2 s.

**Part A — linear SCM with hidden common cause.** $U:=N_U$, $X:=0.8U+N_X$, $Y:=1.5X+1.2U+N_Y$, all noises $N(0,1)$.
- Rung 1: regression slope of $Y$ on $X$ = 2.0867 (exact $1.5+1.2\cdot0.8/(0.8^2+1)=2.0854$). Seeing $X\approx1$ (|X−1|<0.05): $E[Y\mid X\approx1]=2.0911$ (exact 2.0854).
- Rung 2: mutilated model with the same noises, $E[Y\mid do(X=1)]-E[Y\mid do(X=0)]=1.5000$ (exact 1.5; exact also in the simulation because both arms reuse the same noise draws, so the per-unit difference is exactly 1.5). $E[Y\mid do(X=1)]=1.5018$ (exact 1.5).
- Rung 3: a unit observed with $X=1$, $Y=3$. Step 1: its background term $1.2U+N_Y=3-1.5=1.50$. Steps 2–3: set $X=0$, keep that term, solve: $Y_{X=0}=1.50$. Contrast: the population answer $E[Y\mid do(X=0)]=0$; this unit's counterfactual is 1.50.
- Note: individual $U$ and $N_Y$ are not separately recoverable from $(X,Y)$, but the counterfactual only needs their combination — same logic as Pearl's linear example (P09 p. 121).

**Part B — two binary SCMs agreeing on rungs 1 and 2.** $U_X,U_Y\sim\text{Bernoulli}(0.5)$ independent. M1: $X:=U_X$, $Y:=X \oplus U_Y$ (XOR). M2: $X:=U_X$, $Y:=U_Y$. Exact enumeration:
- Both: $P(X,Y)$ cells $=[0.25,0.25,0.25,0.25]$; $P(Y=1\mid X=1)=0.50$; $P(Y=1\mid do(X=0))=P(Y=1\mid do(X=1))=0.50$.
- Counterfactual $P(Y_{X=0}=1\mid X=1,Y=1)$: M1 = 0.00, M2 = 1.00.
- Reading: M1 says $X$ flips $Y$ for every unit (individual effects everywhere, average zero); M2 says $X$ does nothing. No observational or experimental data on $(X,Y)$ separates them; only the functional form does — the concrete meaning of "rung 3 needs more than rung 2" (P18 Fig. 1; S21 §III-D).

## Exercises (with answers)

1. **Understanding.** Why does Pearl write a structural equation with $:=$ (or insist on its directional reading) instead of $=$? *Answer:* Algebraic equality is symmetric: $y=\beta x+u_Y$ equals $x=(y-u_Y)/\beta$, which would wrongly suggest $Y$ influences $X$. The structural reading says Nature assigns $Y$ from $X$ and $U_Y$; intervening on $X$ changes $Y$, intervening on $Y$ (replacing its assignment) leaves $X$ unchanged (P09 pp. 103–104).
2. **Hand calculation.** In Part A, derive the regression slope and the interventional effect. *Answer:* $\mathrm{Var}(X)=0.64+1=1.64$, $\mathrm{Cov}(X,Y)=1.5\cdot1.64+1.2\cdot0.8=2.46+0.96=3.42$, slope $=3.42/1.64=2.0854$. Under $do(X=x)$, $Y=1.5x+1.2U+N_Y$ with $U$ independent of the set $x$, so $E[Y\mid do(X=x)]=1.5x$; effect per unit 1.5. The gap 0.5854 comes from $U$ raising both $X$ and $Y$.
3. **Hand calculation (rung 3).** Same model, a unit with $X=2$, $Y=2$. What would $Y$ have been had $X$ been 1? *Answer:* background term $=2-1.5\cdot2=-1$; $Y_{X=1}=1.5\cdot1-1=0.5$.
4. **Boundary / counterexample.** "If I know $P(y\mid do(x))$ for every $x$, I can answer any question about $X$'s effect on $Y$." Counterexample? *Answer:* Part B: M1 and M2 share all observational and interventional distributions but give 0 vs 1 for $P(Y_{X=0}=1\mid X=1,Y=1)$. Unit-level/attribution questions need the structural functions (P09 p. 121; S21 p. 6).
5. **Transfer / truncated factorization.** A Markovian model $Z\to X\to Y$, $Z\to Y$ has $P(z)$, $P(x\mid z)$, $P(y\mid x,z)$. Write $P(y\mid do(x))$ by truncated factorization. *Answer:* drop $P(x\mid z)$: $P(z,y\mid do(x))=P(z)P(y\mid x,z)$, so $P(y\mid do(x))=\sum_z P(z)P(y\mid x,z)$. (That this coincides with an adjustment formula is studied in `backdoor-adjustment`; here it follows from the model being Markovian with all variables observed.)
6. **Method choice.** A team trains a classifier on hospital A and deploys it at hospital B, where the patient mix $P(\text{cause})$ differs. Under the ICM principle, which part of a causal factorization is more likely to transfer? *Answer:* The mechanism $P(\text{effect}\mid\text{cause})$ (like $P(T\mid A)$ for altitude and temperature), not the marginal of the cause or an anti-causal conditional (S21 §IV p. 6). This is a hypothesis-guiding principle, not a guarantee.

## Chinese terminology

| English | Chinese |
|---|---|
| structural causal model (SCM) | 结构因果模型 |
| structural equation / structural assignment | 结构方程 / 结构赋值 |
| structural equation model (SEM) | 结构方程模型 |
| path analysis / path diagram / path coefficient | 路径分析 / 路径图 / 路径系数 |
| endogenous / exogenous variable | 内生变量 / 外生变量 |
| background factor, disturbance, noise | 背景因素、扰动项、噪声 |
| mechanism | 机制 |
| autonomy / modularity | 自主性 / 模块性 |
| independent causal mechanisms (ICM) principle | 独立因果机制原则 |
| intervention, do operator | 干预、do 算子 |
| mutilated (modified) model, submodel | 删改模型（修改后的模型）、子模型 |
| post-intervention distribution | 干预后分布 |
| hard / soft intervention | 硬干预 / 软干预 |
| Markovian model | 马尔可夫模型（误差相互独立的无环模型） |
| causal Markov condition / factorization | 因果马尔可夫条件 / 马尔可夫分解 |
| truncated factorization | 截断分解 |
| counterfactual (unit-level) | （个体层面的）反事实 |
| ladder / hierarchy of causation | 因果阶梯 / 因果层级 |
| association, intervention, counterfactual | 关联、干预、反事实 |
| identifiable | 可识别 |
| attribution | 归因 |
| causal sufficiency | 因果充分性 |
| regression residual | 回归残差 |

## Pitfalls for the writer

- Do not name "abduction, action, prediction" as a sourced three-step procedure from the papers read (P09 describes the computation, not those names). Describe the steps plainly; if the names are used, say they are common terminology without attributing them to a read page.
- Do not reproduce P09's typo $y=\beta x+u_X$ on p. 121 (should be $u_Y$), nor eq. (10)'s typo.
- "Every causal effect is identifiable in a Markovian model" assumes all variables in the model are observed (P09 p. 110). Don't extend to models with hidden variables; Part A has hidden $U$, which is why regression fails there.
- Part A rung-2 difference is exactly 1.5000 by construction (shared noises), not a lucky estimate.
- Part B is a deterministic toy; say "a constructed pair of models", not an empirical finding.
- The ICM principle is a postulate/heuristic (S21 states it as a principle), not a theorem.
- Pearl's "level i requires level ≥ i" claims in P18 are stated informally there; do not call it a proven theorem from the sources read (we did not read the formal causal hierarchy theorem).
- `pearl.mdx` already shows models that agree on observations but disagree on interventions; avoid duplicating that example and point to it.
- Keep d-separation and the back-door criterion out; link `causal-graphs` and `backdoor-adjustment`.
