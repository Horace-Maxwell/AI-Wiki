# counterfactuals — research fact sheet (batch 017)

Catalogue: `counterfactuals|反事实推理|Counterfactual reasoning` (causal group, `src/data/catalogue.txt`).
Researched 2026-12-03 by a Claude research-and-writing subagent. Fact cutoff 2026-09-04. Sources 2000–2026 (What If PDF dated 19 Aug 2026); nothing time-sensitive.

## Scope

**This article answers:** what a counterfactual query is (rung 3: "would Y have been y' had X been x', given what actually happened"), how a structural model gives it a meaning (unit = background values; submodel M_x), how it is computed when evidence only partly determines the unit (update P(u) to P(u | evidence), then intervene, then predict), response types (canonical representation), the link to potential outcomes (consistency, effectiveness and composition), the probabilities of causation PN, PS, PNS (definitions, Lemma 1), what data can say about them (bounds from combined experimental and observational data; identification under monotonicity, and ERR under exogeneity plus monotonicity), the effect of treatment on the treated, and the limits (non-identifiability, dependence on functional assumptions, falsifiability, nondeterministic counterfactuals, interference).

**Belongs to neighbours (link, do not re-teach):**
- `structural-causal-models` (published) — definition of SCM, the unit-level definition Y_x(u), Pearl's linear three-step example, the ladder of causation, and a pair of binary SCMs (XOR vs constant) that agree on rungs 1–2 but not 3. Do NOT repeat the linear example or the XOR pair; summarise in one or two sentences and link.
- `causal-inference` (published) — potential-outcome basics, exchangeability, positivity, consistency at a beginner level.
- `backdoor-adjustment`, `frontdoor-adjustment` (published) — identification of P(y | do(x)), which PN formulas need as input.
- `do-calculus` (this batch, unpublished) — rung-2 identification; inline code.
- `potential-outcomes`, `heterogeneous-treatment-effects`, `randomized-experiments` (catalogue, unwritten) — inline code pointers.

## Kind and level

- kind: `concept`
- level: `advanced` (needs SCMs and identification; PN bounds). `intermediate` is defensible; recommend `advanced`.

## Sources actually read

| id | what |
|---|---|
| `pearl-causal-overview-2009` | Pearl, Statistics Surveys 3 (2009), R-350, journal pages. For this topic: §3.4 pp. 119–122 (attribution and susceptibility not expressible as do-queries, footnote 11; Definition 4 unit-level counterfactual eq. (27); unit = vector u; footnote 13 singular vs population causes; eq. (28) and derived counterfactuals; linear example; nonlinear attribution not identifiable; joint counterfactuals in distinct submodels, footnote 14; link to potential outcomes); §4 opening and §4.1 pp. 126–128 (Y_x(u) primitive in PO, derived in SCM; P*; consistency eq. (36); Y = xY1 + (1−x)Y0; eqs (37)–(38)); §4.2 pp. 128–129 (ignorability (39), derivation (40)); §5.2 pp. 136–139 (causes of effects; PN definition eq. (53), names "probability of causation" (Robins & Greenland 1989) and "probability of necessity" (Pearl 2000); Theorem 3 monotonicity eq. (54) and ERR plus confounding correction; Tian & Pearl 2000 lower bound in nonmonotonic case, tight bounds eq. (55); combining data can bring the lower bound to 1; ETT definition and Shpitser & Pearl 2009 characterisation). |
| `tian-pearl-probabilities-causation-2000-scoped-017` (new) | Tian & Pearl, "Probabilities of causation: Bounds and identification", Annals of Mathematics and Artificial Intelligence 28: 287–313 (2000); read as UCLA R-271-A (journal-formatted, journal pages). Read: abstract and §1 pp. 287–288; §2 pp. 289–293 (Definitions 4–6, effectiveness eq. (2), composition eq. (3), completeness of these two for recursive models, consistency eq. (4), eqs (5)–(9) incl. eq. (9) update-then-predict); §3 pp. 293–296 (Definitions 7–9 PN, PS, PNS with interpretations; Lemma 1 eq. (13) and proof; Definitions 10–11 identifiability; none of the three identifiable from structure and P(v) alone); §4.1 opening p. 296; §4.2 p. 298 (eqs (21)–(26) bounds without assumptions); §4.3 pp. 299–301 (exogeneity Definition 12, Theorem 1 eqs (29)–(31), RR > 2 remark eq. (32), strong exogeneity, Theorem 2); §4.4 pp. 301–303 (monotonicity Definition 14, test eq. (39), PNS = P(y_x) − P(y_x') under monotonicity, Theorem 3 eqs (40)–(42), Corollaries 1–3); §4.5 pp. 303–305 (Theorem 4 eqs (44)–(48), ERR, CERR eq. (49), Theorem 5); §4.6 Table 1 pp. 305–306; §5 pp. 306–309 (hypothetical drug lawsuit, Table 2, PN bounds [1, 1], ERR 0.125); §6 conclusion opening p. 309. Not read: §4.1 linear-program details (constraints (15)–(20)) and the rest of §6, appendix, references in full. |
| `peters-janzing-scholkopf-eci-2017-scoped-016` | ECI, open-access PDF, printed pages. For this topic: §3.3 pp. 36–37 (Example 3.4 eye disease: condition on observation updates noise, then intervene; falsifiability remark); §3.4 pp. 37–39 (canonical representation: noise as a function from C to E; binary case 0, 1, ID, NOT; two mixtures with equal interventional but different counterfactual statements); §6.4 pp. 96–99 (Definition 6.17 counterfactual SCM with updated noise distribution; Example 6.18; Example 6.19; Remark 6.20 non-transitivity, human counterfactual thinking, legal use not discussed); §6.8 pp. 120–121 (Definition 6.47 probabilistic/interventional/counterfactual equivalence; counterfactual models hard to falsify in general); §6.9.1–6.9.2 pp. 122–125 (potential outcomes, fundamental problem (Holland 1986), SUTVA, unit-level causal effect, Neyman estimator, three results on the relation; representation of potential outcomes as counterfactuals). |
| `hernan-robins-what-if-2026-scoped-016` | Hernán & Robins, What If (19 Aug 2026 PDF), printed page = PDF page − 9. For this topic: §1.1 pp. 3–4 (individual causal effect Y^{a=1} ≠ Y^{a=0}; potential vs counterfactual outcomes; consistency Y = Y^A; individual effects not identifiable, pointer to Fine Point 2.1); §1.2 pp. 4–6 incl. Fine Point 1.1 (interference, SUTVA) and Technical Point 1.1 (average of individual effects; Var(Y^1 − Y^0) not identified; Table 1.1 with 6 harmed, 6 helped, 8 unaffected); §1.4 p. 9 (nondeterministic counterfactuals); Fine Point 2.1 p. 16 (crossover experiments, three conditions). |
| `pearl-seven-tools-2018-scoped-016` | Pearl, R-481. For this topic: p. 2 (Fig. 1 hierarchy, counterfactual level P(y_x | x', y'), salary example, needs functional models); p. 3 (engine applies to the counterfactual query; complete algorithms for some counterfactual queries); p. 4 (Tool 3: every structural model determines the truth value of every counterfactual sentence; causes of effects, necessary or sufficient cause). |

Not read (do not cite as read): Pearl's *Causality* (2000), Robins & Greenland 1989, Balke & Pearl 1994/1995, Shpitser & Pearl 2007/2008/2009, Halpern & Pearl 2005, Holland 1986, Lewis 1973, Cai & Kuroki 2006, Dawid 2000.

## Key claims

Abbreviations: P09 = `pearl-causal-overview-2009`; TP = `tian-pearl-probabilities-causation-2000-scoped-017`; ECI = `peters-janzing-scholkopf-eci-2017-scoped-016`; HR = `hernan-robins-what-if-2026-scoped-016`; P18 = `pearl-seven-tools-2018-scoped-016`.

**Definitions and computation**
1. Some causal questions cannot be written as P(y | do(x)) and so cannot be answered by experiments alone: attribution (what fraction of cases are due to the exposure) and susceptibility (what fraction of unexposed healthy people would have been ill if exposed). [P09 §3.4 p. 119]
2. Reason: no case can be tested twice; equal death rates in both arms leave open how many deaths the treatment caused. [P09 footnote 11 p. 119]
3. The counterfactual "Y would be y had X been x in situation u", Y_x(u), is defined as the solution for Y in the submodel M_x where X's equation is replaced by X = x. [P09 Definition 4, eq. (27), p. 120; TP Definitions 4–5 p. 291]
4. In the structural view the unit is identified with its background vector u; the functions are the same for all units. [P09 p. 120] Unit-level and population-level causation differ only in how much of u the evidence pins down. [P09 footnote 13 p. 120]
5. The replacement of X's equation lets x differ from the actual X(u) without contradiction and suppresses backtracking (abductive inferences from the antecedent X = x). [TP p. 291]
6. With a distribution P(u), every structural model defines a joint distribution of counterfactuals, including P(Y_x = y, X = x') and P(Y_x = y, Y_x' = y'), events that can never be observed together. [TP eqs (6)–(8) p. 292; P09 p. 121]
7. Conditional counterfactuals are computed by first updating P(u) to P(u | x, y), then computing the probability that Y_x'(u) = y' under the updated distribution. [TP eq. (9) p. 293] ECI's version: replace the noise distribution by its conditional given the observation (a "counterfactual SCM"), then compute do-statements in it; the updated noises need not be independent. [ECI Definition 6.17 p. 96; Example 3.4 pp. 36–37]
8. ECI's eye-disease example: a patient treated who went blind must have the rare condition, so would have been cured untreated (probability 1), although the treatment was the better choice for the population (cure probability 0.99 vs 0.01). [ECI Example 3.4 pp. 36–37]
9. Counterfactual statements are not transitive: "Y would be 5 had X been 2" and "Z would be 10 had Y been 5" do not imply "Z would be 10 had X been 2" when X also affects Z directly. [ECI Remark 6.20 (i) p. 99]
10. Canonical representation: for a binary cause and effect the noise can be taken to select one of four functions (constant 0, constant 1, identity, negation); the marginal of each component fixes interventional statements, while counterfactual statements also depend on the dependence between components. [ECI §3.4 pp. 37–39] (This is the "response type" view used in the example.)
11. Every structural model determines the truth value of every counterfactual sentence. [P18 Tool 3 p. 4] Counterfactual queries P(y_x | x', y') need functional (structural) models or their properties. [P18 p. 2]

**Link to potential outcomes**
12. In the potential-outcome framework Y_x(u) is a primitive; in the SCM it is derived, which gives the PO approach a formal basis. [P09 §4 pp. 126–127]
13. Consistency: if X = x then Y_x = Y; for binary X, Y = xY1 + (1 − x)Y0. [P09 eq. (36) p. 127; HR §1.1 p. 4; TP eq. (4) p. 291]
14. Structural counterfactuals satisfy effectiveness (Y_{yw} = y) and composition (W_x = w implies Y_{xw} = Y_x); these two are complete for recursive models; consistency is a corollary of composition. [TP eqs (2)–(4) p. 291] Pearl 2009 lists the equivalent pair (37)–(38). [P09 p. 128]
15. Conditional ignorability Y_x ⊥ X | Z yields the adjustment formula, mirroring the back-door criterion. [P09 eqs (39)–(40) pp. 128–129]
16. Individual causal effect: A has an effect on an individual's Y if Y^{a=1} ≠ Y^{a=0}; only one of the two is observed; individual effects cannot be identified in general. [HR §1.1 pp. 3–4] ECI calls this Holland's (1986) "fundamental problem of causal inference". [ECI §6.9.1 p. 123] (Holland not read.)
17. The average causal effect equals the average of individual effects, but the variance of individual effects Var(Y^1 − Y^0) is not identified even by a randomized trial, since the covariance of Y^1 and Y^0 is never observed. In Table 1.1 the average effect is zero although 6 individuals are harmed and 6 helped. [HR Technical Point 1.1 and §1.2 pp. 5–6]
18. Counterfactual outcomes may be nondeterministic (e.g. 90% chance of death if treated); the book mostly assumes deterministic ones. [HR §1.4 p. 9]
19. No interference (part of SUTVA) is assumed for Y^a to be well defined. [HR Fine Point 1.1 p. 5; ECI §6.9.1 p. 123]
20. Crossover experiments identify an individual effect only under strong conditions (no carryover, effect constant in time, baseline constant in time). [HR Fine Point 2.1 p. 16]

**Probabilities of causation**
21. PN = P(Y_x' = y' | X = x, Y = y): the probability that y would not have occurred without x, given that x and y did occur. Robins & Greenland (1989) called it "probability of causation"; Pearl (2000) "probability of necessity". [P09 eq. (53) p. 137; TP Definition 7 p. 293]
22. PS = P(Y_x = y | X = x', Y = y'): the capacity of x to produce y among units where both are absent. PNS = P(Y_x = y, Y_x' = y'): y responds to x both ways. [TP Definitions 8–9 p. 294]
23. Lemma 1: PNS = P(x, y)·PN + P(x', y')·PS (proved from consistency). [TP eq. (13) pp. 294–295]
24. None of the three is identifiable from the graph and P(v) alone, even without confounding; bounds and assumptions give information. [TP p. 295]
25. With nonexperimental data alone, PN and PS are unconstrained; with experimental data alone, PNS is bounded by max{0, P(y_x) − P(y_x')} ≤ PNS ≤ min{P(y_x), P(y'_x')}, PN and PS unconstrained. [TP §4.2.1–4.2.2 p. 298]
26. With both, PN is bounded by max{0, [P(y) − P(y_x')]/P(x, y)} ≤ PN ≤ min{1, [P(y'_x') − P(x', y')]/P(x, y)}; the bounds are sharp. [TP eq. (25) p. 298; P09 eq. (55) p. 138; TP §6 p. 309 "proven to be sharp"]
27. Exogeneity (P(y_x) = P(y | x), P(y_x') = P(y | x')) gives Theorem 1 bounds; the PN lower bound becomes 1 − 1/RR, so RR > 2 implies PN > 0.5 under no confounding. [TP Definition 12, Theorem 1, eq. (32), pp. 299–300]
28. Monotonicity (no prevention: no unit has y_x' and y'_x) gives PNS = P(y_x) − P(y_x'), PN = [P(y) − P(y_x')]/P(x, y), PS = [P(y_x) − P(y)]/P(x', y'). [TP Definition 14, Theorem 3 eqs (40)–(42) pp. 301–302; P09 Theorem 3 eq. (54) p. 137]
29. Monotonicity is partly testable: it implies P(y) ≤ P(y_x) and P(x', y) ≤ P(y_x') ≤ P(y). [TP eq. (39) pp. 301–302]
30. Under exogeneity and monotonicity PN equals the excess risk ratio ERR = 1 − P(y | x')/P(y | x); otherwise ERR needs the additive correction [P(y | x') − P(y_x')]/P(x, y) (CERR), and the PN bias can be many times the bias of the causal effect because of the division by P(x, y). [TP Theorem 4 eqs (44)–(49) pp. 304; §4.6 pp. 305–306; P09 p. 137–138]
31. Without monotonicity, the monotonic formula is a lower bound for PN. [P09 p. 138; TP eq. (25)]
32. Tian & Pearl's hypothetical lawsuit: experimental death rates 0.016 vs 0.014 give ERR 0.125, but combined with observational data the bounds give PN = 1. [TP §5, Table 2, eqs (58)–(64), pp. 306–308] Pearl notes combining data can bring the lower bound to unity. [P09 p. 138]
33. Effect of treatment on the treated (ETT): P(Y_x = y | X = x') in Pearl's notation; used in econometrics and epidemiology; Shpitser & Pearl (2009) characterised when it is identifiable; it can be evaluated from observational studies when a back-door set is measured. [P09 pp. 138–139] (Shpitser & Pearl 2009 not read.)
34. Counterfactual models are hard to falsify in general; two SCMs can agree on all observational and interventional distributions and differ on counterfactuals; some setups allow falsifiable counterfactual statements. [ECI §6.8 p. 121; Example 3.4 remark p. 37; Example 6.19 p. 98]

35. Pearl credits Simon & Rescher (1966) with first linking structural equations to a restricted class of counterfactuals, later generalised by Balke & Pearl (1995). [P09 footnote 12 p. 120] (Neither read.) The potential-outcome ideas date back to Neyman (1923) and Fisher (1925) for experiments; Rubin (1974) extended them to observational studies. [ECI §6.9 pp. 122–123] (None read.)

## Equations (identical in both languages)

Update-then-predict:
$$P(Y_{x'}=y'\mid X=x,Y=y)=\sum_{u}P(Y_{x'}(u)=y')\,P(u\mid x,y)$$
Probabilities of causation:
$$\mathrm{PN}=P(Y_{x'}=y'\mid x,y),\qquad \mathrm{PS}=P(Y_{x}=y\mid x',y'),\qquad \mathrm{PNS}=P(Y_{x}=y,\,Y_{x'}=y')$$
Lemma 1:
$$\mathrm{PNS}=P(x,y)\,\mathrm{PN}+P(x',y')\,\mathrm{PS}$$
Bounds from combined data:
$$\max\Big\{0,\ \frac{P(y)-P(y_{x'})}{P(x,y)}\Big\}\le\mathrm{PN}\le\min\Big\{1,\ \frac{P(y'_{x'})-P(x',y')}{P(x,y)}\Big\}$$
Under monotonicity:
$$\mathrm{PN}=\frac{P(y)-P(y_{x'})}{P(x,y)}=\frac{P(y\mid x)-P(y\mid x')}{P(y\mid x)}+\frac{P(y\mid x')-P(y_{x'})}{P(x,y)}$$
Counterfactual for the treated from combined data (binary X, derived from consistency; our derivation):
$$P(Y_{x'}=y\mid x)=\frac{P(y_{x'})-P(x',y)}{P(x)}$$

Notation: x = exposure present, x' = absent; y = outcome present, y' = absent; y_x is short for the event Y_x = y (TP footnote 7). Plain readings: (1) first find which kinds of unit are consistent with what was seen, then ask each what it would do under x'; (2) PN asks "was x necessary for this case", PS "would x have been enough for this unaffected case", PNS "does y follow x both ways"; (3) the units for which x is both necessary and sufficient split into the exposed cases and the unexposed non-cases; (4) data from an experiment and a survey together trap PN in an interval; (5) with no-prevention, PN is the familiar excess risk ratio plus a correction for confounding; (6) the treated's untreated outcome rate is what the experiment says for everyone minus what the untreated actually showed, rescaled to the treated.

Derivation of (6): P(Y_x' = y) = P(Y_x' = y, X = x) + P(Y_x' = y, X = x') = P(Y_x' = y, X = x) + P(y, x') by consistency; divide by P(x). This is elementary and uses only consistency and the experimental quantity P(y_x'); state it as our derivation, consistent with P09's statement that ETT can be evaluated from experimental studies in many cases.

## Worked example (`example.py`, output in `example.stdout.txt`)

Original synthetic model, numpy only, < 0.3 s, seed 1989; identical output under numpy 1.26.4 and 2.x.

Setup: hidden risk factor U, P(U=1)=0.4; P(X=1|U=0)=0.2, P(X=1|U=1)=0.8. Each unit has a response type fixing (Y0, Y1): doomed (1,1), causal (0,1), preventive (1,0), immune (0,0). Y = 1 is the bad outcome ("illness"), X = 1 the exposure.
- World A (monotone, no preventive): U=0: doomed 0.1, causal 0.2, preventive 0, immune 0.7; U=1: doomed 0.5, causal 0.3, preventive 0, immune 0.2.
- World B (non-monotone): U=0: doomed 0, causal 0.3, preventive 0.1, immune 0.6; U=1: doomed 0.3, causal 0.5, preventive 0.2, immune 0.
Within each U stratum the two worlds have the same P(Y1=1) and P(Y0=1) (U=0: 0.3, 0.1; U=1: 0.8, 0.5), hence identical experimental data and identical observational P(U, X, Y).

Printed numbers (all exact unless marked simulated):
- Data (both worlds): P(y1) **0.5000**, P(y0) **0.2600**, P(x,y) **0.2920**, P(x',y) **0.0880**, P(x,y') **0.1480**, P(x',y') **0.4720**.
- Experiment: P(y1) − P(y0) = **+0.2400**. Observational: P(y|x) **0.6636**, P(y|x') **0.1571**, difference **+0.5065** (confounded by U).
- ERR **0.7632**; corrected ratio (P(y) − P(y0))/P(x,y) **0.4110**; PN bounds from combined data **[0.4110, 0.9178]**; PNS bounds from the experiment alone **[0.2400, 0.5000]**.
- Effect on the treated from combined data: **+0.2727** (vs average effect 0.24).
- World A: PN **0.4110**, PS **0.2542**, PNS **0.2400**, Lemma 1 check **0.2400**, ETT **+0.2727**.
- World B: PN **0.6712**, PS **0.3898**, PNS **0.3800**, Lemma 1 check **0.3800**, ETT **+0.2727**.
- One unit with X=1, Y=1 in world A: posterior P(U=0, causal) **0.0822**, P(U=0, doomed) **0.0411**, P(U=1, causal) **0.3288**, P(U=1, doomed) **0.5479**; after do(X=0): P(Y0=0 | X=1, Y=1) **0.4110** (= PN).
- Simulated 200000 units per world: A observed P(x,y) **0.2926**, P(y|x') **0.1574**, P(y1) **0.5020**, P(y0) **0.2614**, share with Y0=0 among X=1,Y=1 **0.4081**; B **0.2910**, **0.1570**, **0.4987**, **0.2609**, **0.6705**.

Hand checks: P(x,y) = 0.6·0.2·0.3 + 0.4·0.8·0.8 = 0.036 + 0.256 = 0.292. P(x',y) = 0.6·0.8·0.1 + 0.4·0.2·0.5 = 0.048 + 0.040 = 0.088. P(y) = 0.38. ERR = 1 − (0.088/0.56)/(0.292/0.44) = 1 − 0.15714/0.66364 = 0.7632. Lower bound (0.38 − 0.26)/0.292 = 0.4110. Upper: P(y'_0) = 0.74, P(x',y') = 0.472, (0.74 − 0.472)/0.292 = 0.9178. PN_A: causal and exposed 0.6·0.2·0.2 + 0.4·0.8·0.3 = 0.024 + 0.096 = 0.120; 0.120/0.292 = 0.4110. PN_B: 0.6·0.2·0.3 + 0.4·0.8·0.5 = 0.036 + 0.160 = 0.196; 0.196/0.292 = 0.6712. ETT: P(Y0=1 | X=1) = (0.26 − 0.088)/0.44 = 0.3909; 0.6636 − 0.3909 = 0.2727. Lemma 1 A: 0.292·0.4110 + 0.472·0.2542 = 0.120 + 0.120 = 0.240.

Readings: (a) A and B cannot be told apart by any experiment or survey on X and Y (U hidden), yet PN is 0.41 in A and 0.67 in B; both lie inside the bounds. (b) In A (monotone) the corrected ratio equals PN exactly, as TP Theorem 3 says. (c) ERR 0.76 is wrong in both worlds because exposure is confounded (exogeneity fails). (d) ETT is the same in both worlds because it depends only on the marginal counterfactual distribution among the treated, which the data fix. (e) The simulation's god's-eye view sees both potential outcomes; the data columns differ from the exact values only by sampling noise (about ±0.001–0.002 for n = 200000).

## Exercises (with worked answers)

1. **Understanding.** In words, what does each of PN, PS and PNS ask, and which units of the four response types does each count?
   *Answer:* PN: among exposed units that got ill, the share that would not have been ill without exposure, i.e. causal / (causal + doomed) among the exposed. PS: among unexposed units that stayed well, the share that would have been ill if exposed, i.e. causal / (causal + immune) among the unexposed. PNS: the share of causal-type units in the whole population.

2. **Hand calculation.** Using the example's data, compute ERR, the monotonic PN, the PN bounds and the counterfactual P(Y0=1 | X=1).
   *Answer:* P(y|x) = 0.292/0.44 = 0.6636, P(y|x') = 0.088/0.56 = 0.1571, ERR = 1 − 0.1571/0.6636 = 0.7632. P(y) = 0.38, monotonic PN = (0.38 − 0.26)/0.292 = 0.4110. Upper bound (0.74 − 0.472)/0.292 = 0.9178, so 0.4110 ≤ PN ≤ 0.9178. P(Y0=1 | X=1) = (0.26 − 0.088)/0.44 = 0.3909.

3. **Boundary / counterexample.** "If a large randomized trial shows the drug raises illness from 26% to 50%, the probability that the drug caused an exposed patient's illness is 1 − 0.26/0.50 = 0.48." What is wrong?
   *Answer:* 1 − P(y_x')/P(y_x) is PN only under exogeneity in the population that took the drug and under monotonicity (TP Theorem 4). The trial gives P(y_x), P(y_x') but PN conditions on who actually took the drug and fell ill; the trial alone leaves PN unconstrained (TP §4.2.2). In the example the same trial numbers are compatible with PN = 0.41 (world A) and 0.67 (world B); combined with observational data PN ∈ [0.41, 0.92]. If no-prevention can be assumed, the corrected formula gives 0.41, not 0.48.

4. **Evidence judgment.** A court applies the rule "relative risk above 2 means more probable than not". Under what assumptions does this follow, and what does Tian and Pearl's lawsuit example show?
   *Answer:* Under exogeneity (no confounding), PN ≥ 1 − 1/RR, so RR > 2 implies PN > 0.5 (TP eq. (32)); it is a lower bound, conservative, and needs no monotonicity. Without exogeneity, experimental or observational data alone give vacuous PN bounds (TP Table 1). In their hypothetical example the experimental ERR is 0.125, yet combining with observational data gives PN = 1 (TP §5), so the experimental ratio alone can badly understate PN.

5. **Transfer / method choice.** A program evaluator asks: "For the people who enrolled, how much did enrolment help on average?" Which counterfactual quantity is this, and what data identify it in the binary case?
   *Answer:* The effect of treatment on the treated, E[Y_1 − Y_0 | X = 1]. P(Y_1 = 1 | X = 1) = P(y | x) by consistency; P(Y_0 = 1 | X = 1) = [P(y_0) − P(x', y)]/P(x) needs the experimental P(y_0) plus the observational joint. Alternatively a measured back-door set Z gives Σ_z P(y | x', z) P(z | x) (P09 p. 139 says ETT is identifiable with a back-door set; the formula follows from ignorability and consistency). It differs from the average effect when who enrols relates to how they respond (0.2727 vs 0.24 in the example).

## Chinese terminology

| English | Chinese | note |
|---|---|---|
| counterfactual | 反事实 | catalogue 反事实推理 |
| unit-level counterfactual | 个体层面的反事实 | |
| background variables / exogenous | 背景变量 / 外生变量 | as in zh SCM |
| submodel | 子模型 | |
| abduction / update | 溯因（更新） | SCM zh uses 三个朴素的步骤; use "更新、干预、预测" |
| response type | 反应类型 | |
| canonical representation | 规范表示 | |
| potential outcome | 潜在结果 | catalogue |
| consistency | 一致性 | as published |
| effectiveness / composition | 有效性 / 复合性 | |
| fundamental problem of causal inference | 因果推断的根本问题 | |
| probability of necessity (PN) | 必要性概率（PN） | |
| probability of sufficiency (PS) | 充分性概率（PS） | |
| probability of necessity and sufficiency (PNS) | 必要且充分概率（PNS） | |
| probability of causation | 因果概率 | Robins & Greenland's term |
| attribution / susceptibility | 归因 / 易感性 | |
| exogeneity | 外生性 | |
| monotonicity (no prevention) | 单调性（无预防） | |
| excess risk ratio (ERR) | 超额风险比（ERR） | |
| relative risk / risk ratio | 相对风险 / 风险比 | |
| sharp bounds | 精确界（锐界） | |
| effect of treatment on the treated (ETT) | 处理组的处理效应（ETT） | |
| interference / SUTVA | 干扰 / 稳定单位处理值假设（SUTVA） | |
| nondeterministic counterfactual | 非确定性反事实 | |
| crossover experiment | 交叉实验 | |
| falsifiable | 可证伪 | |

## Pitfalls for the writer

- **Do not repeat** the SCM article's linear three-step example or its XOR two-model pair; the A/B pair here differs in purpose (PN under fixed data, with bounds), say so.
- **"Not identifiable" is relative to assumptions and data**: PN is not identifiable from P(v) and the graph; it is bounded by combined data; it is identified under monotonicity given P(y_x'). Keep the qualifiers.
- **ERR equals PN only under exogeneity and monotonicity** (TP Theorem 4); RR > 2 ⇒ PN > 0.5 needs exogeneity only, as a lower bound.
- **Sharpness** of eq. (25) is TP's claim ("proven to be sharp", §6; "tight", P09 p. 138); the proofs (linear program) were not checked.
- **Lawsuit numbers are hypothetical** in TP (they say "obviously contrived").
- **The ETT formula from combined data** is our derivation (elementary, from consistency); P09 only states ETT's identifiability results and cites Shpitser & Pearl 2009 (not read). The back-door ETT formula Σ_z P(y | x', z) P(z | x) is also our derivation from ignorability (eq. 39 applied to the other arm) and consistency.
- **Notation of ETT**: P09 writes ETT = P(Y_x = y | X = x'); do not reverse the meaning.
- **Holland 1986** only as cited by ECI.
- **Monotonicity direction**: TP's Definition 14 is "no unit has y_x' and y'_x" (exposure never prevents the outcome); P09's Theorem 3 writes Y_1(u) ≥ Y_0(u). Same thing.
- The example is synthetic; it says nothing about any real drug or lawsuit.
