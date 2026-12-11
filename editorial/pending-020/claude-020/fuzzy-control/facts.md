# fuzzy-control — fact sheet (batch 020)

Research by a Claude subagent on 2026-12-06. Prose is to be written by Gemini (Neon) from this file only; an independent Claude agent checks it afterwards. Every fact carries a locator into a source actually fetched and read. Nothing here is dated after 2026-09-04.

## Scope

**This article answers:** what a fuzzy logic controller (FLC) is: linguistic IF–THEN control rules turned into an automatic control law; its four parts (fuzzification interface, knowledge base = data base + rule base, decision-making logic, defuzzification interface); Zadeh's compositional rule of inference as the root idea; Mamdani-style (min) inference with max aggregation; Takagi–Sugeno rules whose consequents are functions of the inputs and whose output is a weighted average; defuzzification by centre of area and mean of maxima; where rules come from; the history (Zadeh 1972–73, Mamdani & Assilian's steam engine, F. L. Smidth cement kiln 1979, Sugeno's model car); and the limits and the debate (no systematic design procedure, stability, Elkan's argument that success comes from small tuned rule bases, not from fuzzy logic itself).

**Neighbouring topics (catalogue IDs):**
- Published, link these: `pid-control` (P and PI behaviour, steady-state error; the toy's baselines), `model-predictive-control` and `optimal-control` (model-based alternatives; one sentence each, no claims about them beyond naming), `linear-systems` (first-order plant), `expert-systems-boom` and `mycin` (rule-based systems; Elkan contrasts controllers with expert systems).
- Batch-020 siblings, write as inline code only: `fuzzy-logic` (owns membership functions, union/intersection/complement, t-norms, hedges, the fuzziness-vs-probability debate and Elkan's collapse theorem — here only one or two sentences and the inline mention), `neurosymbolic-ai` (optional, research section).
- Do not re-explain fuzzy set operations beyond a one-line reminder.

## Kind and level

`engineering`, level `intermediate`.

## Proposed titles and descriptions

- en title: "Fuzzy control: turning linguistic rules into a control law"
- zh title: "模糊控制：把语言规则变成控制律"
- en description: "How a fuzzy logic controller fuzzifies measurements, fires IF–THEN rules, combines them by Mamdani or Takagi–Sugeno inference and defuzzifies the result, checked on a toy heater against P and linear controllers, with the debate over why such controllers work."
- zh description: "模糊逻辑控制器如何把测量值模糊化、触发 IF–THEN 规则、用 Mamdani 或高木—菅野推理合成并去模糊化；在一个玩具加热器上与比例控制和线性控制对照，并介绍它为何有效的争论。"

## Sources (all fetched and read 2026-12-06)

| ID | What | URL (use for reference links) |
|---|---|---|
| `lee-flc-part1-erl-m8990-1989-scoped-020` | Chuen-Chien Lee, "Fuzzy Logic in Control Systems: Fuzzy Logic Controller – I", UC Berkeley ERL Memorandum M89/90, 31 July 1989 (text dated 29 June 1989; 53 PDF pages; scanned and OCR'd). Tech-report version of IEEE Trans. SMC 20(2):404–435, March 1990 (journal pages per Elkan's reference list; journal text not compared). Printed page = PDF page − 5. | https://www2.eecs.berkeley.edu/Pubs/TechRpts/1989/Archive/ERL-89-90.pdf |
| `lee-flc-part2-erl-m8991-1989-scoped-020` | Same author, "… Fuzzy Logic Controller – II", ERL Memorandum M89/91, 31 July 1989 (56 PDF pages). Printed page = PDF page − 4 (checked on page images of PDF pp. 7 and 24). Shared with `fuzzy-logic`. | https://www2.eecs.berkeley.edu/Pubs/TechRpts/1989/Archive/ERL-89-91.pdf |
| `zadeh-outline-erl-m342-1972-scoped-020` | L. A. Zadeh, "Outline of a New Approach to the Analysis of Complex Systems and Decision Processes", ERL Memorandum M342, 24 July 1972 (journal version IEEE Trans. SMC 3:28–44, 1973, not compared). Printed memo pages. Shared with `fuzzy-logic`. | https://www2.eecs.berkeley.edu/Pubs/TechRpts/1972/ERL-m-342.pdf |
| `elkan-paradoxical-success-1993-scoped-020` | C. Elkan, "The Paradoxical Success of Fuzzy Logic", revised AAAI-93 version dated 26 July 1993, CMU AI Repository (PostScript; 15 pages). Final IEEE Expert 1994 version not read. Shared with `fuzzy-logic`. | https://www.cs.cmu.edu/Groups/AI/util/areas/fuzzy/doc/elkan/elkan2.ps |
| `elkan-replies-ruspini-dubois-prade-1993-scoped-020` | Replies by E. H. Ruspini (3 Aug 1993) and D. Dubois & H. Prade (9 Sep 1993), CMU AI Repository, plain text. Used here only for Ruspini's remarks on controllers. Shared with `fuzzy-logic`. | https://www.cs.cmu.edu/Groups/AI/util/areas/fuzzy/doc/elkan/response.txt |

**Not read (do not cite as read):** Mamdani & Assilian 1975 (Int. J. Man-Machine Studies 7(1):1–13; no open copy found; Elsevier refused automated access) — describe it only through Lee and Elkan. Takagi & Sugeno 1985 (IEEE SMC 15(1):116–132) and 1983 — describe the rule form only through Lee. Also not read: Passino & Yurkovich's *Fuzzy Control* (author's free PDF host had an expired certificate and then returned 503), Braae & Rutherford, Mamdani & Sembi 1980 (known only through Elkan's quotation), Tsukamoto, Larsen, Yamakawa, Sugeno's car papers.

## Key claims

### History
1. Lee writes that Mamdani and colleagues' pioneering work on fuzzy control was motivated by Zadeh's papers on the linguistic approach and system analysis with fuzzy sets. [Lee I p. 1]
2. Lee's (self-described subjective) milestone list includes: 1972 Zadeh, a rationale for fuzzy control; 1973 Zadeh, linguistic approach; Mamdani & Assilian, steam engine control (listed under 1974; the paper Lee cites, ref. [64], is Int. J. Man-Machine Studies 7(1):1–13, 1975); 1977 Østergaard, heat exchanger and cement kiln; 1983 Takagi & Sugeno, derivation of fuzzy control rules; 1984 Sugeno & Murakami, parking a model car; 1985 Togai & Watanabe, fuzzy chip; 1986 Yamakawa, fuzzy controller hardware. [Lee I p. 1 table; ref. [64] in the reference list] — Writer: date Mamdani & Assilian as "published 1975 (Lee's milestone table lists 1974)".
3. Elkan dates the first demonstrations that fuzzy logic could build heuristic controllers to the 1970s, citing Zadeh 1973 and Mamdani & Assilian 1975. [Elkan p. 6]
4. Elkan quotes Mamdani & Sembi (1980): the process-control work was inspired as much by Waterman's rule-based decision making as by Zadeh's fuzzy subsets. [Elkan p. 8]
5. Lee states that the first successful industrial FLC application was the cement kiln control system developed by the Danish manufacturer F. L. Smidth in 1979. [Lee II p. 21]
6. Lee lists further applications reported in the literature up to 1989: heat exchange, warm-water process, activated sludge, traffic junction, cement kiln, aircraft flight control, robot control, model-car parking, automobile speed control, water purification, elevator control, automobile transmission, nuclear reactor control, and automatic train and container-crane operation (predictive fuzzy control). [Lee II p. 21; Lee I p. 1] — present as Lee's list, not verified individually.
7. Lee reports Yamakawa's FLC hardware: 15 rule boards and a centre-of-area defuzzifier, about 10 mega fuzzy logical inferences per second (FLIPS); it stabilised an inverted pendulum on a vehicle, with two different pendulums controlled by the same seven rules. [Lee II p. 22]

### The root idea: fuzzy conditional statements and the compositional rule
8. Zadeh (1972) proposed describing simple relations between variables by fuzzy conditional statements such as "IF x is small THEN y is large", and complex ones by fuzzy algorithms. [M342 summary p. i]
9. Zadeh defines IF A THEN B ELSE C = A × B + (¬A × C) and, taking C as the whole universe V, IF A THEN B = A × B + (¬A × V). [M342 pp. 35–36, Eqs. 5.9, 5.12]
10. Compositional rule of inference: if R is a fuzzy relation from U to V and x a fuzzy subset of U, the induced fuzzy subset of V is y = x ∘ R (max–min composition), which Zadeh calls an approximate extension of modus ponens. [M342 pp. 37–39, Eqs. 5.16, 5.20]
11. Zadeh observes that max–min composition makes y respond to x in thresholds (a small change in x may produce no change in y), and that max–product composition would not have this property. [M342 p. 40]
12. Zadeh lists parking a car and driving among tasks people perform with fuzzy algorithms. [M342 p. 42]

### Structure of an FLC (Lee)
13. Lee describes the FLC's essential part as linguistic control rules related by fuzzy implication and the compositional rule of inference, providing an algorithm that converts a linguistic control strategy based on expert knowledge into an automatic control strategy. [Lee I p. 2]
14. An FLC has four principal components: a fuzzification interface (measures inputs, scales them into universes of discourse, converts them to linguistic values), a knowledge base (a data base of definitions and a rule base of linguistic control rules), decision-making logic (infers fuzzy control actions using fuzzy implication and fuzzy-logic inference), and a defuzzification interface (scales outputs and turns the inferred fuzzy action into a crisp one). [Lee I pp. 6–7, Fig. 2]
15. Rules for a two-input, one-output controller take the form "R_i: if x is A_i and y is B_i then z is C_i", combined by the connective "also"; the overall controller is one fuzzy relation R = also(R_1, …, R_n). [Lee I pp. 7–8]
16. The most widely used fuzzification treats a crisp input as a fuzzy singleton (grade 1 at the measured value, 0 elsewhere); Lee notes this introduces no fuzziness and is easy to implement. [Lee I p. 10]
17. Lee lists the design parameters: fuzzification strategy; data base (discretisation/normalisation of universes, fuzzy partition, completeness, membership function shapes); rule base (choice of input and output variables, source of rules, rule type, consistency and completeness); decision logic (implication, meaning of and and also, composition, inference); and defuzzification strategy. [Lee I pp. 9–10]
18. Lee draws an analogy between an FLC on error, error sum and change of error and a PID controller, of which a linear rule function is a special case. [Lee I p. 12]
19. Lee gives a 3-term example (negative, zero, positive) on error E and change of error DE with output "change of process input" CI, and says finer partitions (NB, NM, NS, ZE, PS, PM, PB) can improve performance. [Lee I p. 18]

### Where rules come from (Lee)
20. Lee lists four (not mutually exclusive) ways to derive rules: expert experience and control-engineering knowledge (e.g. an operating manual for a cement kiln, or questionnaires), observing a human operator's control actions, a fuzzy model of the process, and learning (e.g. Procyk and Mamdani's self-organizing controller; Sugeno's fuzzy car that can be trained to park). [Lee I pp. 16–17]
21. Lee states there was no systematic procedure for designing an FLC and that "cut and trial" tuning is usually needed. [Lee I pp. 2, 16]

### Inference and defuzzification (Lee II)
22. FLC inference is a one-level forward (generalized modus ponens) step: unlike expert systems, a rule's conclusion is not chained into another rule's premise. [Lee II p. 12]
23. Because rule order does not matter, the connective "also" should be commutative and associative, which t-norms and t-conorms satisfy. [Lee II p. 11]
24. With singleton inputs, rule i's firing strength is α_i = μ_{A_i}(x_0) ∧ μ_{B_i}(y_0) (min). [Lee II p. 17]
25. Type 1, Mamdani's minimum rule: rule i yields μ_{C_i'}(w) = α_i ∧ μ_{C_i}(w) (the output set clipped at α_i), and the inferred set is the max (union) of the clipped sets. [Lee II pp. 17–18]
26. Type 2, Larsen's product rule: rule i yields α_i · μ_{C_i}(w) (scaled rather than clipped), combined by max. [Lee II p. 18]
27. Type 4 (proposed by Takagi and Sugeno, Lee's ref. [103], 1983): rules "if x is A_i and y is B_i then z = f_i(x, y)", with crisp output z_0 = Σ α_i f_i(x_0, y_0) / Σ α_i; applied to guiding a model car along a crank-shaped track and parking it. [Lee II p. 19; Lee I pp. 19–21]
28. Takagi and Sugeno's identification method fits linear consequents by a weighted linear regression (least squares); Lee notes that state variables, input partitions and membership functions were still chosen by trial and error, and that Takagi and Sugeno's 1985 IEEE SMC paper (ref. [104]) improved the algorithm so parameter estimation could be fully implemented. [Lee I pp. 19–20]
29. In Sugeno's car the consequents are linear, z = a_0 + a_1 x + … + a_n y, with parameters identified from a skilled operator's driving. [Lee II p. 22]
30. Defuzzification maps the inferred fuzzy action to a crisp action; Lee says there was no systematic procedure for choosing a strategy and names three: Max criterion, Mean of Maximum (MOM), and Centre of Area (COA). [Lee II p. 20]
31. MOM: z_0 = Σ_{j=1}^{l} w_j / l over the l support values where the membership reaches its maximum. COA: z_0 = Σ_{j=1}^{n} μ_z(w_j) w_j / Σ_{j=1}^{n} μ_z(w_j), n being the number of output quantization levels. [Lee II p. 20; checked on page image]
32. Lee reports others' findings: Braae and Rutherford concluded COA gives superior results; MOM gives better transient and COA better steady-state performance; an FLC with MOM behaves like a multi-level relay system while COA gives results similar to a conventional PI controller; COA gives lower mean-square error than MOM; MOM beats the Max criterion. [Lee II p. 21] — attribute, these are cited results.

### Limits and the debate
33. Lee names open problems: knowledge acquisition from experts who do not structure their decisions formally; fuzzy modelling of processes not yet well understood; and the need for well-founded design procedures, with work on stability, controllability and state for fuzzy dynamic systems; he points to combining fuzzy logic with neural networks for learning. [Lee II pp. 24–25]
34. Lee also states that "experience shows" FLCs give results superior to conventional algorithms, especially for processes too complex for quantitative analysis — present as Lee's claim. [Lee I p. 2]
35. Elkan describes deployed fuzzy controllers as sharing five traits: under 100 rules (often under 20); shallow rules with no chaining; rules that encode direct sensor–actuator correlations rather than a causal model; numerical parameters tuned by people or by learning (often gradient-style local optimisation, neural methods especially successful); and min/max, trapezoidal membership functions and a fuzzy implication operator. [Elkan pp. 6–7]
36. Elkan argues the first four traits make the credit-assignment problem solvable and are what matter; the use of fuzzy logic itself is not essential, and other numerical rule-based formalisms could work if tuned. [Elkan pp. 7–8]
37. Elkan predicts that larger fuzzy systems (with chaining and state) will meet the scaling problems of other knowledge-based systems. [Elkan pp. 9–10]
38. Ruspini replies that fuzzy control had been applied to complex systems (he names Sugeno's helicopter control), that some controllers had more elaborate architectures, that relying on a single inference step could make controllers less prone to failure, and that compact rule bases reflect fuzzy systems' approximation ability. [Ruspini reply] — attributed, contested.
39. Elkan also reports the opposite framing he argues against: a "wide consensus" that classical control is often inadequate (linear models, bang-bang control, worst-case focus), and one cited report that a fuzzy heuristic controller had less overshoot and quicker settling (Burkhardt and Bonissone 1992). [Elkan p. 6] — attribute; not verified.

## Equations

Display equations (identical in both languages):

$$
\alpha_i = \min\{\mu_{A_i}(x_0),\, \mu_{B_i}(y_0)\}, \qquad \mu_{C'}(w) = \max_i \min\{\alpha_i,\, \mu_{C_i}(w)\}
$$
Plain reading: a rule fires as strongly as its weakest condition; each rule's output set is cut off at that strength, and the cut sets are overlaid. [Lee II pp. 17–18]

$$
z_0^{\mathrm{COA}} = \frac{\sum_{j=1}^{n} \mu_{C'}(w_j)\, w_j}{\sum_{j=1}^{n} \mu_{C'}(w_j)}, \qquad z_0^{\mathrm{MOM}} = \frac{1}{l}\sum_{j=1}^{l} w_j
$$
Plain reading: centre of area is the balance point of the output shape; mean of maxima averages only the output values where the shape is highest. [Lee II p. 20]

$$
z_0 = \frac{\sum_i \alpha_i\, f_i(x_0, y_0)}{\sum_i \alpha_i}
$$
Plain reading: in a Takagi–Sugeno controller each rule proposes a number, and the output is the firing-strength-weighted average. [Lee II p. 19]

$$
T_{k+1} = T_k + \frac{\Delta t}{\tau}\big(-(T_k - T_{\mathrm{amb}}) + K u_k\big), \qquad e_{\mathrm{ss}}^{\mathrm{P}} = \frac{T_{\mathrm{sp}} - T_{\mathrm{amb}}}{1 + K K_p}
$$
Plain reading: the toy heater warms toward ambient plus K times the power; a pure proportional controller settles short of the setpoint by this offset (example's own model, derived, not from a source). Toy values: Δt = 1 s, τ = 50 s, K = 60 °C, T_amb = 20 °C, T_sp = 50 °C, K_p = 0.1 → 30/7 = 4.286 °C.

## Worked example (example.py → example.stdout.txt)

Synthetic toy heater, not a real plant. Original code, numpy + stdlib, deterministic, no random numbers. All parameters (plant, scales E_SCALE = 10 °C, DE_SCALE = 0.5 °C/s, DU_MAX = 0.04 power per second, three triangular terms N/Z/P on [−1, 1], 21-point output grid, rule table, Kp = 0.1) were fixed before the first run and not tuned afterwards — the article should say this, because the fuzzy controllers would look different with tuning. The controllers are incremental (they output a change of heater power, like Lee's CI example), so they contain integral-like action; the "linear incremental" row is the linear rule du = 0.04(e/10 + de/0.5), the special case Lee mentions (claim 18). Power is clipped to [0, 1].

Numbers to quote (all printed):
- Part 1 rule table (rows e = N/Z/P, columns de = N/Z/P): N N Z / N Z P / Z P P.
- Part 2, one step at e = 6.0 °C, de = −0.1 °C/s: e grades Z = 0.40, P = 0.60; de grades N = 0.20, Z = 0.80. Four rules fire: (Z,N)→N 0.20; (Z,Z)→Z 0.40; (P,N)→Z 0.20; (P,Z)→P 0.60. Outputs: Mamdani + COA du = 0.00664; Mamdani + MOM du = 0.03200; Sugeno (constant consequents −1, 0, +1) du = 0.01143; linear du = 0.01600.
- Part 3, step 20 → 50 °C over 600 s, 2 % band (±0.6 °C):
  - P (Kp = 0.1): never settles, overshoot 0.00 %, final error 4.286 °C (matches formula 4.286).
  - linear incremental: settles at 59 s, overshoot 0.47 %, final error 0.000.
  - Mamdani COA: 250 s, overshoot 6.88 %, final error −0.007 °C.
  - Mamdani MOM: never settles, overshoot 16.74 %, final error −2.401 °C.
  - Sugeno: 91 s, overshoot 0.61 %, final error 0.000.
- Part 4, du at de = 0: MOM gives 0 for e = −4, −2.4, 2, 4 (the Z rule is strongest, and its maximum is at 0) and 0.032 at e = 6; COA gives small values (0.00383 at e = 4); Sugeno gives 0.016 at e = 4 (equal to the linear rule there). This is why MOM stalls 2.4 °C above the setpoint: a dead zone, consistent with Lee's report that MOM behaves like a multi-level relay (claim 32), shown here only for this toy.
- Interpretation allowed: in this toy, the incremental (integral-like) structure, not fuzziness, removes the P controller's offset; the untuned fuzzy versions are not better than the linear rule. This echoes Elkan's argument (claim 36) but is one toy, not evidence for or against fuzzy control in general. Do not claim fuzzy control is worse in practice.

## Exercises (≥4, with full answers)

1. **Understanding.** Name the four parts of an FLC and say what each does in the heater toy. *Answer:* Fuzzification: turns e and de into grades of N/Z/P (singleton inputs). Knowledge base: the three-term definitions (data base) and the 9-rule table (rule base). Decision logic: min for "and", clip each output set at the firing strength, max to combine (Mamdani). Defuzzification: centre of area or mean of maxima on the 21-point grid gives the crisp power change (Lee I pp. 6–7).
2. **Hand calculation.** For the Part 2 firing strengths, compute the Sugeno output with consequents N = −1, Z = 0, P = +1, scaled by 0.04. *Answer:* (0.2·(−1) + 0.4·0 + 0.2·0 + 0.6·1)/(0.2 + 0.4 + 0.2 + 0.6) = 0.4/1.4 = 0.2857; × 0.04 = 0.01143 (printed). MOM: the highest clipped set is P at 0.6, which is ≥ 0.6 on grid points 0.6, 0.7, 0.8, 0.9, 1.0; their mean is 0.8; × 0.04 = 0.032 (printed).
3. **Hand calculation (baseline).** Show the P controller's offset. *Answer:* at steady state T = T_amb + K u and u = K_p e, e = T_sp − T, so e = (T_sp − T_amb) − K K_p e, e = 30/(1 + 6) = 4.286 °C (printed twice).
4. **Boundary/counterexample.** Why does the MOM controller stop at 2.4 °C above the setpoint while COA does not? *Answer:* Near the setpoint the Z rule has the highest firing strength, and the clipped Z set's maximum plateau is centred on 0, so MOM returns exactly 0 change (Part 4); the power stops changing anywhere in that region. COA still averages in the weaker N or P parts, so it keeps nudging. Lee reports MOM resembling a multi-level relay and COA a PI controller (claim 32).
5. **Transfer/method choice.** An engineer has an accurate linear model of a heater and an operator's verbal rules for a kiln with no model. Where is fuzzy control more defensible? *Answer:* Lee presents FLCs as most useful when a process is too complex for quantitative models but a skilled operator can control it (claims 13, 34); Lee also says classical control is effective when a precise model is available (Lee II p. 25). Elkan cautions that success may come from small tuned rule sets rather than fuzzy logic (claim 36). With a good linear model, a PID or model-based design (`pid-control`, `model-predictive-control`) is the natural baseline; the toy shows a linear incremental rule matching or beating untuned fuzzy versions.

## Chinese terminology

| English | 中文 |
|---|---|
| fuzzy control | 模糊控制 |
| fuzzy logic controller (FLC) | 模糊逻辑控制器（FLC） |
| fuzzification interface | 模糊化接口 |
| knowledge base / data base / rule base | 知识库 / 数据库 / 规则库 |
| decision-making logic | 决策逻辑 |
| defuzzification | 去模糊化 |
| fuzzy singleton | 模糊单点 |
| firing strength | 激活强度 |
| fuzzy implication | 模糊蕴涵 |
| compositional rule of inference | 合成推理规则 |
| generalized modus ponens | 广义肯定前件推理 |
| sentence connective "also" | 句连接词 also |
| Mamdani's minimum rule | Mamdani 最小运算规则 |
| Larsen's product rule | Larsen 乘积运算规则 |
| Takagi–Sugeno model | 高木—菅野（Takagi–Sugeno）模型 |
| centre of area (COA) | 面积中心法（重心法，COA） |
| mean of maxima (MOM) | 最大值平均法（MOM） |
| max criterion | 最大值准则 |
| self-organizing controller | 自组织控制器 |
| change of error | 误差变化量 |
| incremental controller | 增量式控制器 |
| proportional controller | 比例控制器 |
| steady-state error | 稳态误差 |
| overshoot | 超调 |
| settling time | 调节时间 |
| dead zone | 死区 |
| multi-level relay | 多级继电器 |
| credit assignment problem | 功劳分配问题 |
| cement kiln | 水泥窑 |
| steam engine | 蒸汽机 |

## Outline of the six sections

1. **intuition** — Plain summary: an operator says "if it is a bit too cold and not warming, add some power"; an FLC turns such sentences into numbers each sampling step. Toy one-step example (Part 2). Name `fuzzy-logic` inline for the set operations. History in two sentences: Zadeh's 1972–73 proposal, Mamdani & Assilian's steam engine (1975), F. L. Smidth's cement kiln 1979 (claims 1–5).
2. **theory** — Compositional rule of inference (claims 9–11); four-part structure (13–17); rule form and also (15, 23); Mamdani inference display (24–25), Larsen (26); Takagi–Sugeno display (27–29); defuzzification display (30–31); PID analogy (18).
3. **implementation** — The toy heater: plant display, settings fixed before the first run, rule table, one step, step responses table, MOM dead zone (Part 4). Link `pid-control` for P offset.
4. **limitations** — No systematic design, tuning by trial (21, 28, 33); defuzzifier choice matters (32 + toy); stability/modelling open problems as of 1989 (33); Elkan's argument (35–37) and Ruspini's reply (38), Lee's "superior results" claim (34) — all attributed; toy is not evidence about real plants.
5. **exercises** — the five above.
6. **research** — rule learning: self-organizing controllers and Sugeno's trained car (20, 29); fuzzy–neural combinations Lee anticipated (33) — no post-1993 claims; model-based alternatives `model-predictive-control`, `optimal-control`; `neurosymbolic-ai` optional inline code.

## Pitfalls for the writer

- Mamdani & Assilian 1975 and Takagi & Sugeno 1985 were not read. Describe them only as Lee/Elkan do; do not invent the steam engine's rules, variables or results.
- Lee's milestone table lists Mamdani & Assilian under 1974; the cited paper is 1975. Use "1975 paper" and, if needed, note Lee's table.
- Lee's application list and "superior results" statement are 1989 claims; do not present them as verified or current.
- The defuzzifier comparisons (claim 32) are results Lee cites from others.
- The toy's parameters were not tuned; say so. The table compares controllers on one synthetic plant; do not generalise.
- In the toy, the Sugeno variant uses constant consequents (zero-order), not the linear consequents of Sugeno's car.
- Elkan vs Ruspini is a debate; keep both, neutral tone.
- Don't use "PID" for the incremental controllers: they are incremental (PI-like) rules on e and de.

## Checker corrections (independent check, 2026-12-10)

- Claim 39: Elkan states the "wide consensus" on the limits of traditional control theory and the Burkhardt and Bonissone (1992) report in his own voice, as context for heuristic control (Elkan p. 6). It is not a framing he argues against. The article now places it at the start of Elkan's position.
- Claim 38: Ruspini's point about a single inference step is hedged and conditional: even if all fuzzy controllers were simple, reliance on a single inferential step would "arguably" make them less prone to failure. He calls the compactness of fuzzy rule bases a desirable property that follows from their approximation tools.
- Claim 32: Lee's wording is that MOM yields better transient performance and COA better steady-state performance (one cited study), not "faster" response or better "accuracy"; COA's lower mean-square error is a separate cited finding.
- Lee (ref. [64]) and Elkan give only the initials E. H. Mamdani and S. Assilian; the article uses no first names for them.
- Part 4 of the example probes only e = −4, −2.4, 2, 4 and 6 °C; the article describes the dead zone as holding "at every probed error from −4.0 to 4.0 °C", not on a continuous interval.
- Elkan pp. 9–10 do not mention MYCIN; the article links only rule-based expert systems in general there.
