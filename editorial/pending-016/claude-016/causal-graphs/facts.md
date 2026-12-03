# causal-graphs — research fact sheet (batch 016)

Catalogue: `causal-graphs|因果图|Causal graphs` (`src/data/catalogue.txt` line 813).
Researched 2026-12-03 by a Claude research subagent. Fact cutoff 2026-09-04.

## Scope

**This article answers:** what a causal directed acyclic graph (causal DAG) is and what its arrows and missing arrows claim; vocabulary (parents, children, ancestors, descendants, paths, directed/causal paths, colliders, non-colliders); how a causal DAG differs from an ordinary Bayesian-network DAG (all common causes included; arrows mean direct causal effects); the causal Markov assumption and Markov factorization; the three elementary structures (chain, fork, collider) and how conditioning opens or blocks each; the full d-separation rules and the theorem "d-separation ⇒ conditional independence"; faithfulness as the separate converse assumption and how it can fail (cancellation, matching, determinism); testable implications of a graph; Markov equivalence (chains and forks imply the same independence, colliders differ), hence limits of learning arrows from observational data; dashed bidirected arcs for correlated background factors.

**Belongs to neighbours (link, do not re-teach):**
- `bayesian-networks` (published) — already teaches DAG factorization, chain/fork/collider blocking and a short d-separation statement for *probabilistic* (non-causal) DAGs, with an 8-state collider example. This article must add the **causal** reading (what arrows claim about interventions, causal Markov assumption, completeness of common causes), the full rule set with the descendant-of-collider clause, a working checker, faithfulness failures and Markov equivalence. Refer to `bayesian-networks` for the factorization arithmetic; do not repeat its alarm example.
- `structural-causal-models` (this batch) — the equations behind a graph, $do(\cdot)$ as arrow removal / truncated factorization, counterfactuals. Here: one sentence that intervening removes arrows into the intervened node; link.
- `causal-inference`, `correlation-causation` (this batch) — framework and association sources. Here: link.
- `confounding`, `collider-bias`, `backdoor-adjustment`, `frontdoor-adjustment` (later) — the *uses* of path rules: defining confounding, selection/Berkson bias in practice, which adjustment sets are valid. Here: the collider rule is stated as a rule about paths and illustrated with simulated partial correlations; do not discuss selection bias in studies, back-door paths as such, or adjustment sets. Refer to them as inline code.
- Catalogue-only: `causal-discovery` (PC/FCI, LiNGAM etc. — name only), `do-calculus` (name only).
- Published, link: `independence`, `conditional-probability`, `markov-random-fields` (undirected alternative; moralization), `factor-graphs`, `covariance-correlation` (partial correlation background), `linear-regression` (residuals used for partial correlation).

## Kind and level

- kind: `concept`
- level: `intermediate`

## Sources actually read

| id | what |
|---|---|
| `hernan-robins-what-if-2026-scoped-016` | *Causal Inference: What If*, online PDF 19 Aug 2026, printed pages. For this topic: Chapter 6 opening and §6.1–6.3 pp. 75–81 (incl. Technical Points 6.1–6.3, margin definitions of path/causal path p. 78); Fine Point 6.1 "D-separation" p. 82; Fine Point 6.2 "Faithfulness" p. 83; first part of §6.4 pp. 81–84 (graphs cannot encode positivity violations except special cases; influence diagrams margin p. 84) skimmed. Not read: §6.5–6.6, Chapters 7–9 except p. 115 margin note. |
| `pearl-causal-overview-2009` (existing ID, reused) | Pearl 2009, read as R-350, journal pages. For this topic: §3.1 pp. 104–106 (kinship terms, "path" includes dashed edges, Fig. 1(b) double arrows, missing links as assumptions, Fig. 2, seven assumptions of the chain, Definition 1 d-separation, worked blocking examples, Berkson's paradox, d-separation as the main source of testable implications, footnote 7 dormant independence); §3.2.3 pp. 110–111 (Markovian models, Theorem 1 causal Markov condition, footnote 8 history). |
| `scholkopf-causal-representation-2021-scoped-016` | arXiv:2102.11107v1, for this topic: §III-B pp. 5 (two-variable indistinguishability; with more variables, nontrivial conditional independences implied by structure; "information probes" analogy); §III-C a) p. 5 (causal factorization eq. (4) vs entangled factorization eq. (5)); §III-D p. 6 (graphical models need not be causal; $X_1\to X_2\to X_3$ and $X_1\leftarrow X_2\leftarrow X_3$ in one Markov equivalence class; Markov condition insufficient for discovery; intervening = disconnect from parents, fix value, ancestral sampling). |
| `pearl-seven-tools-2018-scoped-016` | R-481, for this topic: Tool 1 p. 4 (encoding assumptions; d-separation gives testability); footnote 3 p. 3 (a complete graph has no testable implications); Tool 7 p. 5 (d-separation enables enumerating testable implications and searching for compatible models). |

Not read: Pearl 1988 (*Probabilistic Reasoning in Intelligent Systems*), Verma & Pearl, Geiger et al. (soundness/completeness proofs), Lauritzen et al. 1990 (moralization), Spirtes, Glymour & Scheines 2000, Richardson & Robins 2013 (SWIGs, only named by WI), Shpitser & Pearl 2008.

## Key claims

Abbreviations: WI, P09, S21, P18.

**What a causal DAG is**
1. A causal diagram drawn as a directed acyclic graph (DAG): nodes are random variables, edges are arrows; "directed" because edges have a direction, "acyclic" because no variable can cause itself directly or through others. [WI §6.1 p. 75]
2. An arrow $V\to W$ means $V$ has a direct causal effect on $W$ (not through other variables on the graph) for at least one individual; a missing arrow means no direct effect for any individual. A standard causal diagram does not say whether an effect is harmful or protective, nor how two causes of one variable interact. [WI §6.1 p. 75]
3. WI's formal causal DAG adds: all common causes (even unmeasured) of any pair of variables on the graph are on the graph, and any variable is a cause of its descendants. [WI Technical Point 6.1 p. 76]
4. Parents $PA_m$: nodes with an arrow into $V_m$; $V_m$ is a descendant of $V_j$ (and $V_j$ an ancestor of $V_m$) if one can reach $V_m$ from $V_j$ following arrow directions. [WI Technical Point 6.1 p. 76] Pearl uses the same kinship terms. [P09 §3.1 pp. 104–105]
5. A path between two variables follows a sequence of edges visiting no variable twice, regardless of arrow direction; a path is causal if all its arrows point the same way, otherwise noncausal. [WI p. 78 margin] Pearl: a path is any consecutive sequence of edges, solid or dashed (dashed double arrows mark possibly correlated background factors). [P09 §3.1 pp. 104–105, Fig. 1(b)]
6. In path diagrams, causal assumptions are encoded in the missing links: a missing arrow claims zero influence, a missing double arrow zero covariance between background factors. [P09 §3.1 p. 105]
7. Edges in a generic graphical model (a distribution Markov w.r.t. a graph) need not be causal; a graphical model becomes causal when its edges are causal, which lets one compute interventional distributions by disconnecting the intervened variable from its parents and fixing its value. [S21 §III-D p. 6]

**Markov condition and factorization**
8. A distribution is Markov with respect to a DAG if each variable is independent of its non-descendants given its parents; equivalently its density factorizes as $f(v)=\prod_j f(v_j\mid pa_j)$. [WI Technical Point 6.1 p. 76]
9. The causal Markov assumption links the causal DAG to data: conditional on its direct causes, a variable is independent of any variable it does not cause; it implies the common causes of any pair must be on the graph. [WI §6.1 and Technical Point 6.1 p. 76]
10. Pearl's Theorem 1: a Markovian model (acyclic, jointly independent errors) generates a distribution that factorizes as $\prod_i P(v_i\mid pa_i)$; first presented by Pearl and Verma (1991), implicit in Kiiveri et al. (1984). [P09 §3.2.3 pp. 110–111, eq. (15), footnote 8]
11. Of all factorizations of a joint distribution, the causal factorization (4) is the one whose factors correspond to the structural assignments, i.e. causal mechanisms; other "entangled" chain-rule factorizations are possible. [S21 §III-C a) p. 5]

**Three structures and d-separation**
12. Association flows along paths like water through pipes, regardless of arrow direction. [WI §6.2 p. 78]
13. Chain / mediator $A\to B\to Y$: conditioning on $B$ blocks the path ($A\perp\!\!\!\perp Y\mid B$ when $B$ is the only route). Fork / common cause $A\leftarrow L\to Y$: open marginally, blocked by conditioning on $L$. Collider $A\to L\leftarrow Y$: blocked marginally, opened by conditioning on $L$ or on a descendant of $L$. [WI §6.2–6.3 pp. 78–81, Figs. 6.3–6.8]
14. d-separation rules (WI Fine Point 6.1): without conditioning, a path is blocked iff two arrowheads collide at some variable on it; a path with a conditioned non-collider is blocked; a conditioned collider does not block; a collider with a conditioned descendant does not block. Summary: a path is blocked iff it contains a conditioned non-collider, or a collider that is not conditioned on and has no conditioned descendant. Two variables are d-separated if all paths between them are blocked, otherwise d-connected. [WI Fine Point 6.1 p. 82]
15. Pearl's Definition 1: a set $S$ blocks a path $p$ if (i) $p$ contains an arrow-emitting node in $S$, or (ii) $p$ contains a collision node outside $S$ with no descendant in $S$; if $S$ blocks all paths from $X$ to $Y$, $S$ d-separates them and then $X\perp\!\!\!\perp Y\mid S$. [P09 Definition 1 p. 106]
16. Theorem (Pearl 1988, as stated by WI): the causal Markov assumption implies that if $A$ is d-separated from $B$ given $C$, then $A$ is independent of $B$ given $C$; "d" stands for directional; the rules were formalized by Pearl (1995), and an equivalent criterion ("moralization") was developed by Lauritzen et al. (1990). [WI Fine Point 6.1 p. 82; WI p. 81 margin]
17. Implied independences hold for every parametrization of the arrows; the special handling of colliders reflects Berkson's paradox (two independent coins become dependent once we learn at least one is tails). [P09 §3.1 p. 106]
18. d-separation implications are the main way a structural model's assumptions can be confronted with nonexperimental data; almost all statistical tests that could invalidate the model are entailed by them (additional "dormant independences" exist in some graphs with correlated errors). [P09 §3.1 p. 106, footnote 7]
19. Each missing link alone is untestable, but the set can have testable implications; the chain $Z\to X\to Y$ with its background variables encodes seven assumptions and implies $Z\perp\!\!\!\perp Y\mid X$. [P09 §3.1 p. 106] A complete graph (every pair connected) has no testable implications. [P18 footnote 3 p. 3] WI margin: no conditional independences are expected in complete causal diagrams, so information about associations is in the missing arrows. [WI p. 80 margin]
20. Pearl lists d-separation as the basis of testability of encoded assumptions (Tool 1) and of causal discovery (Tool 7). [P18 pp. 4–5]

**Faithfulness and equivalence**
21. Faithfulness is the separate converse assumption: independence of $A$ and $B$ given $C$ implies d-separation. Under it, lack of d-separation can almost always be equated with nonzero association. [WI Fine Point 6.2 p. 83; Fine Point 6.1 p. 82]
22. Faithfulness can fail through exact cancellation (WI: a treatment that raises risk in women and lowers it equally in men gives a null average effect and no association despite an arrow), by design (matching makes $L$ and $A$ unassociated although d-connected given selection), or through deterministic relations. [WI Fine Point 6.2 p. 83]
23. Pearl notes causal discovery relies on faithfulness (or "stability"). [P09 footnote 1 p. 99]
24. $X_1\to X_2\to X_3$ and $X_1\leftarrow X_2\leftarrow X_3$ imply the same conditional independence ($X_1\perp\!\!\!\perp X_3\mid X_2$) and are in the same Markov equivalence class; the Markov condition alone is not sufficient for causal discovery. [S21 §III-D p. 6]
25. With only two observables, no nontrivial conditional independence exists, so graph structure cannot be read from independences; with more variables, structure leaves a footprint of conditional independences, though it may not pin down a unique graph. [S21 §III-B p. 5]
26. Causal graphs generally cannot encode violations of positivity (except special cases such as deterministic treatment rules, drawn with a bold arrow). [WI §6.4 pp. 82–83]

## Equations

$$
f(v_1,\dots,v_M) = \prod_{j=1}^{M} f(v_j \mid pa_j)
$$
Reading: a distribution Markov with respect to the DAG is a product of one conditional per node given its parents.

$$
V_j \perp\!\!\!\perp \mathrm{ND}(V_j) \mid PA_j
$$
$\mathrm{ND}(V_j)$: non-descendants of $V_j$. Reading: once you know a variable's direct causes, the variables it does not cause carry no further information about it (local causal Markov condition).

$$
A \perp_{G} B \mid C \;\Longrightarrow\; A \perp\!\!\!\perp B \mid C
$$
$\perp_G$: d-separation in graph $G$. Reading: graph separation guarantees statistical independence in every distribution Markov to $G$; the reverse arrow is the extra faithfulness assumption.

$$
\rho_{BC\cdot S} = \operatorname{corr}\!\big(B - \hat{B}(S),\; C - \hat{C}(S)\big)
$$
$\hat B(S)$: least-squares prediction of $B$ from the set $S$ (plus intercept). Reading: partial correlation is the correlation left after removing what $S$ predicts linearly; in linear-Gaussian models it is zero exactly when $B\perp\!\!\!\perp C\mid S$.

## Worked example (`example.py`, original)

A ~60-line d-separation checker that enumerates all undirected paths and applies WI Fine Point 6.1's rules (including the collider-descendant clause), tested on an original 6-node linear-Gaussian SCM, seed 2026, $n=300{,}000$, numpy only, ~0.6 s.

Graph: $A\to B$ (0.9), $A\to C$ (0.7), $F\to C$ (0.8), $B\to D$ (0.6), $C\to D$ (0.9), $D\to E$ (1.0); each node also has its own $N(0,1)$ noise. Paths between $B$ and $C$: $B\leftarrow A\to C$ (fork) and $B\to D\leftarrow C$ (collider). "Exact" values come from the model's implied covariance $\Sigma=(I-B)^{-1}(I-B)^{-\top}$.

| query | d-separated | simulated partial corr | exact |
|---|---|---|---|
| B, C given ∅ | False | +0.3205 | +0.3209 |
| B, C given A | True | −0.0027 | 0 |
| B, C given A, D | False | −0.3893 | −0.3886 |
| B, C given A, E | False | −0.2479 | −0.2467 |
| A, F given ∅ | True | +0.0021 | 0 |
| A, F given D | False | −0.2721 | −0.2731 |
| A, E given D | True | +0.0010 | 0 |
| D, A given B, C | True | +0.0003 | 0 |
| D, F given B, C | True | +0.0005 | 0 |

Graph verdict matches "|partial corr| < 0.01" in 9/9 queries. Points to quote: conditioning on the fork node $A$ removes the $B$–$C$ association; additionally conditioning on the collider $D$ (or only its child $E$) creates a new, negative one; $D$ given its parents $B,C$ is independent of its non-descendants $A,F$ (local Markov).

Three-node graphs: chain $X_1\to X_2\to X_3$, reversed chain, and fork all give "marginally d-connected, d-separated given $X_2$"; the collider $X_1\to X_2\leftarrow X_3$ gives the opposite pattern. So chains and fork are indistinguishable by independences; the collider is not (S21 p. 6 on Markov equivalence).

Faithfulness failure: $M:=0.8X+N$, $Y:=0.5M-0.4X+N'$. $X$ and $Y$ are d-connected (two open paths), but $\mathrm{corr}(X,Y)=+0.0020$ (exact 0, because $0.8\cdot0.5-0.4=0$).

Hand check of the first row: $\mathrm{Cov}(B,C)=0.9\cdot0.7\cdot\mathrm{Var}(A)=0.63$; $\mathrm{Var}(B)=0.81+1=1.81$; $\mathrm{Var}(C)=0.49+0.64+1=2.13$; $\rho=0.63/\sqrt{1.81\cdot2.13}=0.63/1.9635=0.3209$.

## Exercises (with answers)

1. **Understanding.** In a causal DAG, which carries the stronger claim: an arrow or a missing arrow? *Answer:* The missing arrow. An arrow only allows a direct effect for at least one individual (it may be tiny); a missing arrow asserts no direct effect for anyone (WI p. 75; P09 p. 105). Testable independences come from missing arrows; a complete graph implies none.
2. **Hand / path calculation.** In the example graph, list the paths between $A$ and $F$ and decide d-separation given ∅, given $C$, given $D$, given $E$. *Answer:* Paths: $A\to C\leftarrow F$ and $A\to B\to D\leftarrow C\leftarrow F$. Given ∅: both blocked by colliders ($C$, $D$) → d-separated. Given $C$: first path opens (collider conditioned) → d-connected. Given $D$: $C$ has descendant $D$ conditioned, so path 1 opens; → d-connected (example: −0.2731). Given $E$: $E$ is a descendant of both colliders → d-connected.
3. **Hand calculation.** Verify $\rho_{BC}=0.3209$ for the example's coefficients (see hand check above).
4. **Boundary / counterexample.** "If $X$ and $Y$ are d-connected, they are correlated." Give a counterexample. *Answer:* Exact cancellation: $X\to M\to Y$ with weights 0.8 and 0.5 plus $X\to Y$ with −0.4 gives $\mathrm{Cov}(X,Y)=0$ (simulated +0.0020). d-connection only permits dependence; the converse of the Markov implication is the faithfulness assumption (WI Fine Point 6.2). Also, correlation can be zero for nonlinear dependence.
5. **Evidence judgment.** Data show $X_1\perp\!\!\!\perp X_3\mid X_2$ and $X_1\not\perp\!\!\!\perp X_3$. Which three-node DAGs (with only edges $X_1$–$X_2$, $X_2$–$X_3$) fit, and can the data tell them apart? *Answer:* $X_1\to X_2\to X_3$, $X_1\leftarrow X_2\leftarrow X_3$, $X_1\leftarrow X_2\to X_3$ — all one Markov equivalence class; the collider is excluded. Distinguishing among the three needs interventions, time order or extra assumptions (S21 p. 6).
6. **Transfer.** A colleague draws a DAG for a dashboard metric but omits an unmeasured factor that drives both feature use and retention. Which property of a causal DAG is violated and what goes wrong? *Answer:* WI's requirement that all common causes of any pair be on the graph (causal Markov assumption). Independences read off the incomplete graph can be false (feature use and retention will be dependent through the omitted factor); draw it (as a node, or Pearl's dashed bidirected arc) and see `confounding`.

## Chinese terminology

| English | Chinese |
|---|---|
| causal graph / causal diagram | 因果图 |
| directed acyclic graph (DAG) | 有向无环图（DAG） |
| node, edge, arrow | 节点、边、箭头 |
| parent / child | 父节点 / 子节点 |
| ancestor / descendant / non-descendant | 祖先 / 后代 / 非后代 |
| path / directed (causal) path / noncausal path | 路径 / 有向（因果）路径 / 非因果路径 |
| chain, fork, collider | 链、分叉、碰撞变量（`bayesian-networks` zh uses 合流; use 碰撞变量 to match catalogue `collider-bias`, mention 合流 once） |
| mediator | 中介变量 |
| block / open (a path) | 阻断 / 打开（路径） |
| d-separation / d-connection | d-分离 / d-连通（`bayesian-networks` zh writes d-分离） |
| causal Markov assumption | 因果马尔可夫假设 |
| local Markov property | 局部马尔可夫性 |
| Markov factorization | 马尔可夫分解 |
| faithfulness | 忠实性 |
| Markov equivalence class | 马尔可夫等价类 |
| testable implication | 可检验推论 |
| bidirected (dashed) arc | 双向（虚线）弧 |
| moralization | 道德化（端化） |
| partial correlation | 偏相关 |
| complete graph | 完全图 |
| Berkson's paradox | 伯克森悖论 |

## Pitfalls for the writer

- The theorem is one-directional: d-separation ⇒ independence (under the causal Markov assumption). Independence ⇒ d-separation is the faithfulness assumption.
- "Conditioning on a collider opens the path" includes descendants of the collider (row "B, C given A, E").
- Don't say d-separation was "invented in 1995": WI says Pearl (1988) proved the theorem and the rules were formalized by Pearl (1995) — keep that wording.
- Partial correlation = 0 characterizes conditional independence only in linear-Gaussian models like the example; in general use conditional independence, not partial correlation.
- The 0.01 threshold is a display choice for this large simulated sample, not a statistical test.
- The checker enumerates all paths (exponential in general); fine for 6 nodes, not a production algorithm. Linear-time algorithms exist (e.g. "Bayes-ball" or moralization) — we did not read their papers; name only, hedged.
- `bayesian-networks` already explains blocking for non-causal DAGs; this article's added value is the causal reading, the descendant clause, faithfulness and equivalence. Don't re-teach its alarm example.
- Selection bias and confounding as study-design problems belong to `collider-bias` and `confounding`; adjustment-set choice belongs to `backdoor-adjustment`.
- The example code mutates the global `NODES` list in its second part (harmless; checker should not flag it as a bug in results).
