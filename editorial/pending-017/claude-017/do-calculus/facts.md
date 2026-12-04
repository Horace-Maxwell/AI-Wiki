# do-calculus — research fact sheet (batch 017)

Catalogue: `do-calculus|Do 演算|Do-calculus` (causal group, `src/data/catalogue.txt`).
Researched 2026-12-03 by a Claude research-and-writing subagent. Fact cutoff 2026-09-04. Sources 1995–2026; nothing time-sensitive.

## Scope

**This article answers:** what the do-calculus is (three rewriting rules for expressions with do(·)), the graph surgery notation the rules use, what each rule says in words and why it holds, how a derivation works (reduce a do-expression to a do-free one, step by step, each step licensed by a d-separation test in a modified graph), that back-door and front-door formulas are special cases, a worked derivation for a graph where neither criterion applies, the history (Pearl 1995: completeness open; completeness proved 2006 by Shpitser & Pearl and by Huang & Valtorta; ID algorithm; hedges), and the limits (needs the graph, says nothing about estimation or finite samples, failure of the search means non-identifiable only because of completeness; positivity; Rule 3's Z(W) subtlety).

**Belongs to neighbours (link, do not re-teach):**
- `structural-causal-models` (published) — do(·), interventions as equation replacement, truncated factorization, the ladder.
- `causal-graphs` (published) — d-separation, blocking, colliders.
- `backdoor-adjustment` (published) — the criterion and formula; here only as a two-line derivation from Rules 2 and 3.
- `frontdoor-adjustment` (published) — already shows Pearl's Tasks 1–3 derivation of the front-door formula with the rules; do NOT repeat it, link to it.
- `counterfactuals` (this batch, unpublished at writing time) — rung 3; inline code only.
- `instrumental-variables`, `potential-outcomes`, `causal-discovery` (catalogue, unwritten) — pointers only.

## Kind and level

- kind: `concept`
- level: `advanced` (builds on three intermediate causal articles; manipulates graph surgery and d-separation symbolically). If the integrator prefers matching the other causal articles, `intermediate` is defensible; I recommend `advanced`.

## Sources actually read

| id | what |
|---|---|
| `pearl-causal-diagrams-1995-scoped-016` | Pearl, Biometrika 82(4): 669–710 (R-218-B scan, text layer, journal pages). For this topic: summary and roadmap pp. 669–671; §4.1–4.3 pp. 676–678 (purpose, notation for G with arrows into X deleted / out of X deleted, Theorem 3 Rules 1–3, explanations, Corollary 1, completeness "remains an open question", Galles & Pearl algorithms); §4.4 pp. 678–679 (Tasks 1–3, only to confirm what `frontdoor-adjustment` already used; Task 2 eq. (17) as back-door special case); §4.5 p. 679 (surrogate experiments); §5.1 pp. 680–681 (bow pattern, adding arcs can only hurt identification, Fig. 5(c) smallest bow-less non-identifiable graph); §5.2 (i)–(iv) pp. 681–682; §6 pp. 684–685 (extensions: conditional policies, nonrecursive models); Appendix proof of Theorem 3 pp. 686–687 (Rule 1 and Rule 2 arguments; Rule 3 argument credited to D. Galles); discussion by Fienberg, Glymour & Spirtes pp. 690–691 (Theorem 3 derivable from the Markov condition with policy variables; under faithfulness the conditions are also necessary). Scanned symbols (hats/checks) are garbled in the text layer; rule statements were cross-checked against ECI and Shpitser & Pearl, which print them cleanly. |
| `peters-janzing-scholkopf-eci-2017-scoped-016` | Peters, Janzing & Schölkopf, *Elements of Causal Inference*, open-access PDF, printed pages. For this topic: §6.6 end p. 118 (propensity score remark, only context); §6.7 pp. 118–120 (identifiability definition, Rules 1–3 in words with graph modifications, Theorem 6.45 (i)–(iii): completeness [Huang & Valtorta 2006; Shpitser & Pearl 2006], Tian's algorithm, hedge criterion; Example 6.46 front door; transportability pointer). |
| `pearl-causal-overview-2009` | Pearl, Statistics Surveys 3 (2009), R-350, journal pages. For this topic: §3.3.2 pp. 116–117 (no sufficient set yet identifiable; two-step eq. (26) with W3; do-free reduction; applications to multiple interventions, conditional policies, surrogate experiments; Tian & Pearl 2002 Theorem 2 sufficient condition and footnote 10; Shpitser & Pearl 2006 necessary and sufficient; Shpitser & Pearl 2007 counterfactual extension); §3.3.3 p. 117 (identification vs estimation). |
| `pearl-seven-tools-2018-scoped-016` | Pearl, R-481 (Nov 2018). For this topic: p. 4 "Tool 2: Do-calculus and the control of confounding" (do-calculus predicts effects whenever feasible and exits with failure otherwise); p. 3 (SCM engine exits with FAILURE when a query is not identifiable; complete algorithms exist). |
| `shpitser-pearl-identification-2006-scoped-017` (new) | Shpitser & Pearl, "Identification of Joint Interventional Distributions in Recursive Semi-Markovian Causal Models", AAAI 2006 pp. 1219–1226; read as UCLA R-327 (Feb 2006, 9 pp.). Read: abstract and introduction (pp. 1–2: necessary and sufficient graphical condition, algorithm, completeness of do-calculus; Tian & Pearl 2002 single-variable result; Fig. 1 lifestyle example where Fig. 1(a) is identifiable but Fig. 1(b) is not); Notation and Definitions (bidirected edges = hidden common causes; positivity caveat P(x | pa(X)) > 0); bow-arc Theorem 1 and its XOR proof; C-trees, Theorem 2–3; hedge Definition 7 and Theorem 4 (hedge criterion); ID algorithm soundness Theorem 5, Theorem 6, Corollary 2 (completeness), Corollary 3 (identifiable iff no hedge); "Connections to Existing Identification Algorithms": the three rules restated, Theorem 7 (do-calculus complete for effects of the form P_x(y)). Not read: the appendix proofs in detail; the ID algorithm's line-by-line semantics beyond the soundness/completeness statements. |
| `huang-valtorta-calculus-complete-2006-scoped-017` (new) | Huang & Valtorta, "Pearl's Calculus of Intervention Is Complete", arXiv:1206.6831v1 (UAI 2006 paper, 8 pp.; PDF created May 2006). Read: abstract and §1 introduction (Pearl conjectured sufficiency; open until then; they note Shpitser & Pearl 2006 proved sufficiency "with some minor technical limitations" independently; their result applies to general causal Bayesian networks); Theorem 2 and §6 conclusion (the three rules with standard probability manipulations are complete). Not read: §§2–5 proofs in detail. Venue: the arXiv page was not opened; the venue "UAI 2006" is inferred from the PDF file metadata path and ECI's citation; say "2006" and "arXiv version" only. |

Not read (do not cite as read): Pearl's *Causality* (2000/2009; Theorem 3.4.1 is cited by ECI); Galles & Pearl 1995; Tian & Pearl 2002 (cited via P09 and SP06); Tian 2002 thesis; Shpitser & Pearl 2007/2008; Bareinboim & Pearl 2012/2014; Pearl 1993/1994.

## Key claims

Abbreviations: P95 = `pearl-causal-diagrams-1995-scoped-016`; ECI = `peters-janzing-scholkopf-eci-2017-scoped-016`; P09 = `pearl-causal-overview-2009`; P18 = `pearl-seven-tools-2018-scoped-016`; SP06 = `shpitser-pearl-identification-2006-scoped-017`; HV06 = `huang-valtorta-calculus-complete-2006-scoped-017`.

**What it is**
1. Pearl's §4 introduces inference rules that transform sentences involving interventions and observations into other such sentences, a syntactic method for deriving claims about interventions. [P95 §4.1 p. 676]
2. The goal is a step-wise reduction of P(y | do(x)) to an equivalent expression with only standard probabilities of observed quantities; when such a reduction exists, the effect is identifiable. [P95 §4.1 p. 676; Corollary 1 p. 678] ECI: an intervention distribution is identifiable if it can be computed from the observational distribution and the graph. [ECI §6.7 p. 119]
3. Notation: G with all arrows pointing into X deleted (written with a bar over X), G with all arrows emerging from X deleted (bar under X), and combinations of both. [P95 §4.2 p. 676] Pearl 1995 wrote the intervention with a check accent over x; later texts write do(x). [P95 §4.2–4.3; ECI p. 119]
4. Theorem 3 (three rules), for disjoint sets X, Y, Z, W in a causal DAG with possibly unobserved nodes. Rule 1 (insertion/deletion of observations): P(y | do(x), z, w) = P(y | do(x), w) if Y ⊥ Z | X, W in G with arrows into X removed. Rule 2 (action/observation exchange): P(y | do(x), do(z), w) = P(y | do(x), z, w) if Y ⊥ Z | X, W in G with arrows into X and out of Z removed. Rule 3 (insertion/deletion of actions): P(y | do(x), do(z), w) = P(y | do(x), w) if Y ⊥ Z | X, W in G with arrows into X and into Z(W) removed, where Z(W) is the set of Z-nodes that are not ancestors of any W-node in G with arrows into X removed. [P95 Theorem 3 p. 677; ECI §6.7 p. 119; SP06 "Connections" section]
5. All three rules follow from reading do(x) as replacing X's mechanism by X = x; the resulting submodel has graph G with arrows into X removed. [P95 p. 677]
6. Rule 1 says d-separation stays a valid test for conditional independence after the intervention, because deleting equations does not create dependence among disturbances. [P95 p. 677; Appendix p. 686]
7. Rule 2 says when setting Z has the same effect on Y as observing Z: the condition amounts to X ∪ W blocking all back-door paths from Z to Y in G with arrows into X removed. [P95 pp. 677–678; Appendix p. 686]
8. Rule 3 says when an intervention on Z can be added or deleted without changing the probability of Y. [P95 p. 678] The proof of Rule 3 in the appendix is an argument developed by D. Galles. [P95 Appendix p. 686]
9. Corollary 1: an effect is identifiable if a finite sequence of rule applications reduces it to a check-free (do-free) expression in observed quantities. [P95 p. 678]
10. The graph both licenses each rule and guides which rule to apply. [P95 §4.4 p. 679]

**Special cases**
11. The back-door formula is a special case: Pearl's Task 2 derivation reduces P(y | do(z)) to Σ_x P(y | x, z) P(x) using conditioning, Rule 3 and Rule 2, "a special case of the back-door formula (6)". [P95 §4.4 eqs (14)–(17), pp. 678–679]
12. The front-door formula was rederived by the rules as Tasks 1–3. [P95 §4.4 eqs (13)–(21), pp. 678–679; ECI Example 6.46 p. 120 calls it a corollary of the do-calculus] (Covered in `frontdoor-adjustment`; link only.)
13. Pearl 2009 gives a graph with no sufficient adjustment set where the effect is still identifiable by a two-stage formula, eq. (26), and says such results are derived by transforming do-expressions into do-free ones. [P09 §3.3.2 p. 116]
14. The calculus has been applied to multiple interventions (time-varying treatments), conditional policies and surrogate experiments. [P09 p. 116] Surrogate experiments: randomise an easier variable Z instead of X; sufficient conditions are that X intercepts all directed paths from Z to Y and that the effect of X on Y is identifiable in G with arrows into Z removed. [P95 §4.5 p. 679]

**Completeness and algorithms**
15. In 1995 it was an open question whether the three rules suffice to derive all identifiable effects; efficient search algorithms were described by Galles & Pearl (1995). [P95 p. 678]
16. Fienberg, Glymour and Spirtes (discussion) noted that Theorem 3 can be derived from the Markov condition by treating a manipulation as conditioning on a policy variable, and that under faithfulness the conditions of Theorem 3 are also necessary for the equalities. [P95 discussion pp. 690–691]
17. Shpitser & Pearl (2006) give a necessary and sufficient graphical condition for identifying the effect of an arbitrary set of variables on another, an algorithm (ID) that computes the effect whenever the condition holds, and use it to prove completeness of do-calculus. [SP06 abstract; Corollary 2–3; Theorem 7]
18. Their condition: P_x(y) is identifiable iff the graph contains no hedge for P_x'(y') for any subsets X' ⊆ X, Y' ⊆ Y. [SP06 Corollary 3]
19. Theorem 7: the rules of do-calculus together with standard probability manipulations are complete for effects of the form P_x(y). [SP06 Theorem 7]
20. Huang & Valtorta (2006) independently proved that the three rules, with standard probability manipulations, are complete for determining identifiability, confirming Pearl's conjecture; they note Shpitser & Pearl's proof had "some minor technical limitations" and that theirs covers general causal Bayesian networks. [HV06 abstract, §1, Theorem 2, §6]
21. ECI summarises: the rules are complete; Tian's algorithm finds all identifiable intervention distributions; there is a necessary and sufficient criterion based on hedges. [ECI Theorem 6.45 p. 119]
22. Pearl 2009: Tian & Pearl (2002) showed a sufficient condition: every path between X and any of its children traces at least one arrow emanating from a measured variable; later work gave the necessary and sufficient condition (Shpitser & Pearl 2006) and extended it to counterfactual expressions (Shpitser & Pearl 2007). [P09 pp. 116–117] (Tian & Pearl 2002 not read.)
23. Pearl 2018: where the back-door criterion fails, do-calculus predicts the effect whenever feasible and exits with failure when the assumptions are insufficient. [P18 Tool 2, p. 4] Because of completeness, failure means non-identifiable from the graph and observational data alone. [SP06 Corollary 2; HV06 Theorem 2]

**Non-identifiable structures and limits**
24. The simplest non-identifiable case is the bow arc: X → Y plus a hidden common cause of X and Y. SP06 prove it with two models (X = U; Y = U XOR X versus Y = 0) with equal P(X, Y) but different P_x(Y). [SP06 Theorem 1; P95 §5.1 p. 680]
25. In nonparametric models adding arcs can impede but never assist identification; Fig. 5(c) is the smallest graph without a bow pattern whose effect is not identifiable. [P95 §5.1 p. 681] Adding an instrument to a bow pattern does not identify P(y | do(x)) nonparametrically (only bounds), unlike the linear case. [P95 §5.1 p. 680]
26. Identification is a first step; estimation from finite samples is a separate problem where parametric models may be needed. [P09 §3.3.3 p. 117]
27. Positivity: SP06 do not assume a positive distribution, but every conditional used must have a positive conditioning event, and P(x | pa(X)) > 0 for the intervention to be well defined. [SP06 Notation and Definitions]
28. Extensions mentioned by Pearl 1995: conditional policies (X set as a function of Z) reduce to computing P(y | do(x), z); nonrecursive (cyclic) models need extra work. [P95 §6 pp. 684–685]

## Equations (identical in both languages)

Rule 1:
$$P(y\mid do(x),z,w)=P(y\mid do(x),w)\quad\text{if }(Y\perp\!\!\!\perp Z\mid X,W)_{G_{\overline{X}}}$$
Rule 2:
$$P(y\mid do(x),do(z),w)=P(y\mid do(x),z,w)\quad\text{if }(Y\perp\!\!\!\perp Z\mid X,W)_{G_{\overline{X}\underline{Z}}}$$
Rule 3:
$$P(y\mid do(x),do(z),w)=P(y\mid do(x),w)\quad\text{if }(Y\perp\!\!\!\perp Z\mid X,W)_{G_{\overline{X}\,\overline{Z(W)}}}$$
Back-door as a two-step derivation (Z a back-door set):
$$P(y\mid do(x))=\sum_{z}P(y\mid do(x),z)\,P(z\mid do(x))=\sum_{z}P(y\mid x,z)\,P(z)$$
Example result:
$$P(y\mid do(x))=\frac{\sum_{w}P(x,y\mid z,w)\,P(w)}{\sum_{w}P(x\mid z,w)\,P(w)}$$

Symbols: G_{X̄} = graph with arrows into X removed; G_{Z̲} = arrows out of Z removed; Z(W) = members of Z that are not ancestors of any W in G_{X̄}. Plain readings: Rule 1, an observation can be dropped if it carries no information about Y once X is set; Rule 2, setting Z equals observing Z when no back-door path from Z to Y remains open; Rule 3, setting Z can be dropped when Z has no causal path to Y in the situation described; back-door, first step conditions on Z (probability rule), second uses Rule 2 for the first factor and Rule 3 for the second; example, the right side uses only observed variables and any fixed value z.

Back-door derivation details: P(y | do(x), z) = P(y | x, z) by Rule 2 since Z blocks back-door paths from X to Y (Y ⊥ X | Z in G_{X̲}); P(z | do(x)) = P(z) by Rule 3 since Z has no descendants of X (Z ⊥ X in G_{X̄}). This is consistent with P95 Task 2 (Rule 3 for P(x | do(z)), Rule 2 for P(y | x, do(z))).

## Worked example (`example.py`, output in `example.stdout.txt`)

Original synthetic graph, all binary, numpy + itertools, ~0.6 s; identical output under numpy 1.26.4 and 2.x; seed 2006.

Graph: U1 → W, U1 → X, U2 → W, U2 → Y, W → Z, Z → X, X → Y. U1, U2 hidden; W, Z, X, Y observed. Mechanisms: P(U1=1)=P(U2=1)=0.5; P(W=1)=0.1+0.4U1+0.4U2; P(Z=1)=0.2+0.6W; P(X=1)=0.1+0.5Z+0.3U1; P(Y=1)=0.1+0.3X+0.5U2. True effect by hand: P(Y=1 | do(X=x)) = 0.1 + 0.3x + 0.5·0.5 = 0.35 + 0.3x.

Why no simpler method: back-door paths from X are X ← Z ← W ← U2 → Y (open with no conditioning) and X ← U1 → W ← U2 → Y (W a collider). Conditioning on Z blocks the first but Z is a descendant of the collider W, so it opens the second; conditioning on W blocks the first but opens the second. No front door: X → Y is direct and the confounding of X and Y is only through hidden variables.

Derivation (each step's graph condition is checked by the code's d-separation routine):
- Step 1 (Rule 3, W empty): P(y | do(x)) = P(y | do(x), do(z)), since Y ⊥ Z | X in G with arrows into X and Z removed. **True**
- Step 2 (Rule 2 with do(z) as context): P(y | do(z), do(x)) = P(y | do(z), x), since Y ⊥ X | Z in G with arrows into Z and out of X removed (remaining path X ← U1 → W ← U2 → Y is blocked at the unconditioned collider W, whose only child Z lost its incoming arrow). **True**
- Step 3 (definition): P(y | do(z), x) = P(x, y | do(z)) / P(x | do(z)).
- Step 4 (back-door for Z with W, i.e. Rule 2 + Rule 3): P(x, y | do(z)) = Σ_w P(x, y | z, w) P(w) and P(x | do(z)) = Σ_w P(x | z, w) P(w). Rule 2 condition {X,Y} ⊥ Z | W in G with arrows out of Z removed: **True**; Rule 3 condition W ⊥ Z in G with arrows into Z removed: **True**.
- Shortcut that fails: Rule 2 directly, P(y | do(x)) = P(y | x), needs Y ⊥ X in G with arrows out of X removed: **False** (X ← Z ← W ← U2 → Y open).

Exact results:
- true P(Y=1|do(X=1)) = **0.6500**, P(Y=1|do(X=0)) = **0.3500**, effect **+0.3000**
- derived formula with z=0: **0.6500 / 0.3500 / +0.3000**; with z=1: **0.6500 / 0.3500 / +0.3000** (the formula does not depend on the chosen z, as the derivation says it must not)
- naive difference **+0.3600**
- covariate adjustment: {W} back-door False, **+0.2709**; {Z} False, **+0.2872**; {W,Z} False, **+0.2632**

Finite samples (300 data sets, n = 20000, plug-in):
| estimator | mean | sd |
|---|---|---|
| derived z=1 | +0.2994 | 0.0135 |
| derived z=0 | +0.3000 | 0.0134 |
| naive | +0.3599 | 0.0067 |

Readings: the derived estimator is centred on 0.30 (Monte Carlo se of the mean ≈ 0.0135/√300 ≈ 0.0008); the naive one is centred on 0.36 with half the sd. Unbiased is not the same as precise: the derived formula divides by an estimated quantity and uses only units with one value of z, so its sd is twice the naive sd. Different z give two estimates of the same quantity; a practitioner could combine them, which this example does not do.

## Exercises (with worked answers)

1. **Understanding.** For each rule, say in one sentence what it allows and which graph surgery its test uses. Which rule turns P(y | do(x)) into P(y | x) when X has no back-door path to Y?
   *Answer:* Rule 1 drops or adds an observation z, tested in G with arrows into X removed. Rule 2 swaps do(z) for z, tested with arrows into X removed and arrows out of Z removed. Rule 3 drops or adds do(z), tested with arrows into X and into Z(W) removed. With no back-door path, Rule 2 (with empty X and W, Z := X) gives P(y | do(x)) = P(y | x) because removing X's outgoing arrows leaves no connection from X to Y.

2. **Hand calculation.** In the example's graph, suppose that for z = 1 you have P(W=1) = 0.4, P(X=1 | z=1, W=0) = 0.5, P(X=1 | z=1, W=1) = 0.8, P(X=1, Y=1 | z=1, W=0) = 0.2, P(X=1, Y=1 | z=1, W=1) = 0.48. Compute the derived formula for P(Y=1 | do(X=1)).
   *Answer:* numerator 0.6·0.2 + 0.4·0.48 = 0.12 + 0.192 = 0.312; denominator 0.6·0.5 + 0.4·0.8 = 0.30 + 0.32 = 0.62; ratio 0.312/0.62 = 0.5032 (to 4 d.p.). (Illustrative numbers, not from the example's model.)

3. **Boundary / counterexample (Rule 3 and Z(W)).** Graph U → Z, U → Y, Z → W, U hidden. Someone uses Rule 3 to claim P(y | do(z), w) = P(y | w), testing Y ⊥ Z | W after removing all arrows into Z. Why is that wrong, and what does the correct test say?
   *Answer:* After removing U → Z, Z and Y are disconnected, so the naive test passes. But W is a descendant of Z: observing W tells us about Z and so, observationally, about U and Y, while under do(z) W carries no information about U. So P(y | do(z), w) = P(y) ≠ P(y | w) in general. The correct rule uses Z(W) = members of Z that are not ancestors of W; Z is an ancestor of W, so Z(W) is empty, nothing is removed, and Y ⊥ Z | W fails in G (path Z ← U → Y open). The rule correctly does not apply. [P95 Theorem 3 p. 677; ECI p. 119]

4. **Evidence judgment.** A search over rule sequences finds no derivation for P(y | do(x)). Can you conclude the effect is not identifiable? What could you have concluded in 1995?
   *Answer:* Today yes, provided the search is exhaustive (e.g. the ID algorithm): completeness (Shpitser & Pearl 2006; Huang & Valtorta 2006) means every identifiable effect has a derivation, and ID's failure exhibits a hedge. In 1995 completeness was open (P95 p. 678), so failure to find a derivation proved nothing. A failed manual search by a person proves little even today; an algorithmic check is needed.

5. **Transfer / method choice.** You study a bow-arc structure (X → Y with a hidden common cause) and can randomise a variable Z with Z → X → Y and no other path from Z to Y. What does the do-calculus give you, and what does it not?
   *Answer:* From observational data alone, nothing: the bow arc is non-identifiable (SP06 Theorem 1), and adding an instrument does not identify the effect nonparametrically, only bounds (P95 p. 680). Randomising Z gives P(y | do(z)), not P(y | do(x)): the surrogate-experiment conditions need the effect of X on Y to be identifiable in G with arrows into Z removed, which fails here because the hidden confounder of X and Y remains (P95 §4.5 p. 679). Options: randomise X itself, find a measured mediator for a front door, add assumptions (e.g. linearity for the instrumental-variable formula, see `instrumental-variables`), or report bounds.

## Chinese terminology

| English | Chinese | note |
|---|---|---|
| do-calculus | do 演算 | catalogue "Do 演算"; zh articles use "do 演算" in prose |
| inference rule | 推理规则 | |
| insertion/deletion of observations | 观察的插入与删除 | Rule 1 |
| action/observation exchange | 行动与观察的互换 | Rule 2 |
| insertion/deletion of actions | 行动的插入与删除 | Rule 3 |
| intervention / do-operator | 干预 / do 算子 | |
| mutilated (manipulated) graph | 删边后的图（被操纵图） | Spirtes et al.'s "manipulated graph" via P95 |
| identifiable / identification | 可识别 / 识别 | as in published zh |
| do-free expression | 不含 do 的表达式 | |
| d-separation | d-分离 | as in `causal-graphs` |
| collider | 碰撞变量 | as published |
| back-door / front-door | 后门 / 前门 | |
| completeness / soundness | 完备性 / 可靠性 | |
| hedge | 篱笆结构（hedge） | keep English in parentheses |
| bow arc / bow pattern | 弓形结构 | |
| surrogate experiment | 替代实验 | |
| conditional policy | 条件策略 | |
| positivity | 正值性 | as published |
| semi-Markovian | 半马尔可夫 | |
| bidirected edge | 双向边 | |
| plug-in estimator | 代入估计量 | |
| faithfulness | 忠实性 | as in `causal-graphs` |

## Pitfalls for the writer

- **Rules are sufficient conditions.** Each rule's test is sufficient for the equality; under faithfulness it is also necessary (Fienberg–Glymour–Spirtes discussion). Do not say "the equality holds iff the d-separation holds" without the faithfulness caveat.
- **Completeness** is credited to Shpitser & Pearl (2006) and Huang & Valtorta (2006), both read (main statements; proofs not checked in detail). Huang & Valtorta describe Shpitser & Pearl's proof as having "minor technical limitations"; don't adjudicate.
- **Completeness concerns the graph plus the observational distribution** over the observed variables (positivity where needed). It does not mean every effect is identifiable, nor that a manual failure means non-identifiable.
- **Rule 3's Z(W)** is the most common error (exercise 3).
- **Do not repeat the front-door derivation**; it is in `frontdoor-adjustment`.
- **The example graph** is our own choice; do not attach a name to it (we did not read a source that names it). Its derivation is our own, built only from the three rules as stated in P95/ECI/SP06; the code checks every rule condition and the numerical result.
- **Finite-sample sd**: the derived estimator is noisier than the naive one; say so. The Monte Carlo error of an sd from 300 replications is about 4%.
- Venue of Huang & Valtorta: the PDF is the arXiv posting of a 2006 paper; ECI cites it as 2006. Do not state the venue as checked.
- The example is synthetic; it says nothing about any real study.
