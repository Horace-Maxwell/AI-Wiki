# human-robot-interaction — research fact sheet (batch 016)

Catalogue: `human-robot-interaction|人机交互与协作|Human–robot interaction` (robotics volume, `src/data/catalogue.txt` line 807).
Researched 2026-12-03 by a Claude research subagent. Fact cutoff 2026-09-04. Sources are from 2007/2008 and 2013; the article is about durable concepts, not the current state of products.

## Scope

**This article answers:** what human–robot interaction (HRI) studies; the remote vs proximate distinction; what a designer can actually shape (Goodrich & Schultz's five attributes: autonomy, information exchange, team structure, adaptation/training, task shaping); levels of autonomy (Sheridan's 10-level scale as reproduced in the survey) and why autonomy is a means rather than the goal; measures of interaction (neglect tolerance, interaction time, workload, situation awareness, common ground, fan-out); and one worked formal idea from collaborative manipulation — legibility vs predictability of robot motion (Dragan, Lee & Srinivasa 2013), including the observer model, the scores, the human-subject study and its surprises. It closes with how HRI is evaluated (human-subject experiments, blending simulation and physical robots, Wizard of Oz, longitudinal studies).

**Belongs to neighbours (link, do not re-teach):**
- `robot-safety` (this batch, not yet published: inline code) — collision safety, safety filters and standards. HRI article mentions physical safety only as a constraint and points there.
- `teleoperation` (this batch, already published — link normally) — remote control and demonstration collection; HRI names teleoperation/supervisory control as remote interaction and links.
- `embodied-evaluation` (this batch) — statistics of robot trials; link for "how many trials".
- `inverse-rl`, `maximum-entropy`, `bayes-theorem` (published) — the observer model in Dragan et al. is Bayesian goal inference with a maximum-entropy trajectory distribution ("inverse planning"); reuse, do not re-derive.
- `trajectory-optimization` (published) — Dragan et al. generate legible motion by optimisation; mention only.
- `dialogue-systems` (published) — speech/dialogue as one information channel.
- `hypothesis-testing`, `multiple-testing` (published) — ANOVA / Tukey in the study.

## Kind and level

- kind: `concept`
- level: `intermediate`

## Sources actually read

| id | what |
|---|---|
| `goodrich-schultz-hri-survey-2007-scoped-016` | M. A. Goodrich & A. C. Schultz, "Human–Robot Interaction: A Survey", *Foundations and Trends in Human–Computer Interaction* 1(3): 203–275, © 2007 (DOI 10.1561/1100000005; the publisher lists the issue date as January 2008 — cite as 2007 with this note). Read as the author-hosted PDF (faculty.cs.byu.edu/~mike/mikeg/papers/HRISurvey.pdf) via pdftotext; journal page = PDF page + 202. Read: p. 203 abstract; pp. 204–205 §1 introduction (definition, remote vs proximate, teleoperation/supervisory control/telemanipulation, social interaction); pp. 211–213 (§3 events: late-1990s workshops, 2001 NSF/DARPA workshop, 2004 summer school, ACM HRI conference created in 2006, 2006 ELROB); pp. 216–221 §4 "What defines an HRI problem?" (five attributes; §4.1 autonomy incl. neglect tolerance, Sheridan's 10 levels, Miller & Parasuraman remark, mixed-initiative definition, Fig. 4.2, sense–plan–act vs behaviour-based vs hybrid; start of §4.2 information exchange with efficiency measures and media); p. 224 (fan-out paragraph in §4.3); p. 230 §4.5 task-shaping; pp. 242–244 §6.1 accepted practices (multidisciplinary teams, human-subject experiments, blending simulated and physical robots, Wizard of Oz, standards and metrics, longitudinal studies); p. 245–246 start of §6.3 solution themes (dynamic autonomy, telepresence obstacles, cognitive modelling). NOT read: §2 history beyond p. 207 keyword hits, §3 application-area details (pp. 207–215 except as listed), §4.3–4.4 beyond the fan-out paragraph, §5, §6.2, §7–8, references. |
| `dragan-legibility-2013-scoped-016` | A. D. Dragan, K. C. T. Lee, S. S. Srinivasa, "Legibility and Predictability of Robot Motion", ACM/IEEE International Conference on Human-Robot Interaction (HRI) 2013, pp. 301–308 (venue and pages from the CMU RI publication page/search; the PDF itself has no running header). Read as the CMU-hosted PDF (publications.ri.cmu.edu …/2013/3/legiilitypredictabilityIEEE.pdf) via pdftotext, 8 pages. Read: p. 1 abstract and §I (handwriting analogy, central insight, ambiguity); p. 2 three contributions, §II definitions 2.1–2.2 and formalism I_L: Ξ → G, I_P: G → Ξ, psychology link; p. 3 §III predictability model (eq. (1) I_P(G) = argmin C, eq. (2) predictability score) — this page's text extraction is badly interleaved with an overlay, so eqs. (1)–(2) were read only as far as legible; p. 4 §IV legibility model eqs. (3)–(10) (Bayes, trajectory ratio, separability, max-entropy P(ξ) ∝ exp(−C), Laplace approximation eq. (8), legibility score eq. (9) with f(t) = T − t, regulariser eq. (10)); pp. 5–6 §V study (hypothesis, C_approx = sum of squared waypoint steps, HERB scores, characters, measures, 432 MTurk subjects, ANOVA results, HERB follow-up with 5 local subjects, Fig. 8 caption "legibility is not obstacle avoidance"). NOT read: rest of p. 6 legibility statistics (Guttman-style score values), p. 7 figure, §VI discussion, p. 8 references. |

Not read: Sheridan & Verplank 1978 (the original 10-level scale — known here only as reproduced by Goodrich & Schultz); Sheridan 2016 "Human–Robot Interaction: Status and Challenges" (not opened); Dragan's 2015 thesis; any HRI standards; Olsen & Goodrich metrics paper (fan-out formula not read, so do not give one).

## Key claims

Abbreviations: GS = `goodrich-schultz-hri-survey-2007-scoped-016` (journal pages); DL = `dragan-legibility-2013-scoped-016` (PDF pages, sections, equation numbers).

**What HRI is**
1. Goodrich & Schultz define HRI as a field dedicated to understanding, designing and evaluating robotic systems for use by or with humans; interaction requires communication between robots and humans. [GS §1 p. 204]
2. They split interaction into remote (human and robot separated in space or even time, e.g. Mars rovers) and proximate (co-located, e.g. service robots in the same room); remote interaction with mobile robots is often called teleoperation or supervisory control, and with a manipulator telemanipulation; social interaction appears to be proximate. [GS §1 pp. 204–205]
3. They state the HRI problem as understanding and shaping the interactions between one or more humans and one or more robots, and note that even "autonomous" robots are used by and work for humans. [GS §4 p. 216]
4. The field is interdisciplinary — cognitive science, linguistics, psychology, engineering, mathematics, computer science, human factors and design. [GS §4 p. 216; §6.1 p. 242]
5. Milestones listed in the survey: a 2001 HRI workshop sponsored by the US NSF and DARPA and organised by Robin Murphy and Erica Rogers, which some consider seminal for the field (a second NSF workshop followed in 2006); a July 2004 IEEE-RAS/IFRR summer school; and the ACM International Conference on Human–Robot Interaction, created in 2006 (the 2007 edition co-sponsored by the ACM special interest groups on computer–human interaction and on artificial intelligence, and IEEE RAS). [GS §3 pp. 212–213]

**What a designer can shape**
6. A designer can affect five attributes: level and behaviour of autonomy; nature of information exchange; structure of the team; adaptation, learning and training of people and robot; and shape of the task. Interaction emerges from their confluence. [GS §4 pp. 216–217]
7. One operational definition of autonomy for mobile robots is neglect tolerance — how long the robot can be neglected without interaction; a highly autonomous system can be neglected for a long time. [GS §4.1 p. 217]
8. Autonomy is not an end in itself in HRI but a means to beneficial interaction. [GS §4.1 p. 217]
9. The survey reproduces Sheridan's level-of-autonomy scale, from "computer offers no assistance; human does it all" (1) through "computer executes that action if human approves" (5) and "allows the human limited time to veto before automatic execution" (6) to "computer decides everything and acts autonomously, ignoring the human" (10). [GS §4.1 pp. 218–219]
10. Miller and Parasuraman (as reported in the survey) note that such scales fit individual subtasks better than whole domains; an overall level is an average over tasks. [GS §4.1 p. 219]
11. Mixed-initiative interaction is a flexible strategy in which each agent contributes what it is best suited for at the most appropriate time; at the peer-to-peer end of the autonomy spectrum the robot must flexibly exhibit full autonomy and possibly social skills, so peer-to-peer collaboration may be harder than full autonomy. [GS §4.1 pp. 219–220, Fig. 4.2]
12. Measures of interaction efficiency include interaction time to communicate intent, mental workload, situation awareness (and its reduction by robot interruptions), and shared understanding or common ground; information media map to sight, hearing and touch (displays, gestures, speech, haptics). [GS §4.2 pp. 221–222]
13. Fan-out — an upper bound on how many independent homogeneous robots one person can manage — is "only a designer guideline"; an alternative predicts team performance from measured neglect tolerance and interaction times. [GS §4.3 p. 224]
14. Task-shaping: introducing a robot changes how the task is done, so designers should consider how the task will be done, including unintended consequences; examples include tools with robot-friendly handles and "pre-cleaning" a room for a robot vacuum. [GS §4.5 p. 230]

**How HRI is evaluated (accepted practices)**
15. Emerging practices: multidisciplinary teams; building real systems and evaluating them in experiments with human subjects (proof-of-concept alone is less valuable); careful blending of simulated and physical robots, since physical experiments are costly and simulation-only results are hard to replicate; Wizard of Oz studies; standards and common metrics; and longitudinal studies lasting weeks to months. [GS §6.1 pp. 242–244]
16. Open problems for remote interaction include bandwidth limits, communication delays and drop-outs, mismatched frames of reference, communicating intent and trusting autonomy, and mismatches between expectations and behaviours. [GS §6.3 p. 245]

**Legibility vs predictability (Dragan, Lee & Srinivasa 2013)**
17. In tightly coupled collaboration (their running example: clearing a table together), the robot must make its intentions clear; "legible" means intent-expressive. [DL abstract, §I p. 1]
18. Definitions: legible motion enables an observer to quickly and confidently infer the correct goal; predictable motion matches what an observer expects given the goal. [DL Definitions 2.1–2.2 p. 2]
19. The two come from inferences in opposite directions: legibility is trajectory-to-goal inference I_L: Ξ → G ("action-to-goal"); predictability is goal-to-trajectory inference I_P: G → Ξ ("goal-to-action"). Their central claim is that the two are "fundamentally different and often contradictory", which becomes visible in ambiguous scenes with several plausible goals. [DL §I pp. 1–2; §II p. 2]
20. They illustrate with handwriting: everyday handwriting is predictable (habitual, low effort); legible handwriting is deliberately made easy for someone else to read. [DL §I p. 1, Fig. 1]
21. Predictability model: the observer expects the robot to minimise a cost C over trajectories, I_P(G) = argmin C(ξ); a predictability score is exp(−C(ξ)) (eq. (2)). [DL §III p. 3, eqs. (1)–(2)]
22. Legibility model: the observer infers the goal by Bayes' rule, P(G | ξ_S→Q) ∝ P(ξ_S→Q | G) P(G) (eq. (4)), with trajectories assumed exponentially less probable as their cost grows, P(ξ) ∝ exp(−C(ξ)) (maximum-entropy principle). [DL §IV p. 4, eqs. (3)–(7)]
23. With a quadratic-cost Laplace approximation, P(G | ξ_S→Q) ∝ exp(−C(ξ_S→Q) − C(ξ*_Q→G)) / exp(−C(ξ*_S→G)) · P(G) (eq. (8)): a goal is likely if going there through the observed snippet is nearly as efficient as going there optimally. [DL §IV p. 4, eq. (8)]
24. Legibility score: legibility(ξ) = ∫ P(G* | ξ_S→ξ(t)) f(t) dt / ∫ f(t) dt, weighting early times more, e.g. f(t) = T − t (eq. (9)). Because legibility can keep growing as the motion exaggerates, they regularise: L(ξ) = legibility(ξ) − λ C(ξ) (eq. (10)). [DL §IV p. 4]
25. Study: two objects close together (ambiguous); three characters — a simulated point robot, the bimanual mobile manipulator HERB, and a human; hand-designed trajectory pairs ξ_P, ξ_L with C approximated by the sum of squared waypoint steps; for HERB the gray (predictable) path scored predictability 0.54 > 0.42 and the orange (legible) path legibility 0.67 > 0.63. [DL §V pp. 4–5]
26. Measures: predictability by 1–7 Likert ratings of match to an imagined (and drawn) trajectory; legibility by asking subjects to stop the video as soon as they knew the goal and recording time and correctness. 432 Mechanical Turk subjects (US, approval rate > 95%, attention-check question). [DL §V-B pp. 5–6]
27. Results: a factorial ANOVA found subjects rated ξ_P as matching expectations better than ξ_L, F(1, 310) = 21.88, p < .001; the trajectory × character interaction was significant; post-hoc tests supported the hypothesis for the point robot but not for HERB. With legible trajectories more subjects made correct predictions sooner. [DL §V-C pp. 6]
28. For HERB, ξ_L was as predictable as ξ_P or more; in a follow-up, all 5 local novice subjects imagined a different HERB trajectory for a different reason — the authors conclude the assumed cost did not match what people expected and that a predictable robot would need to adapt to the particular observer. [DL §V-C p. 6]
29. Legibility is not obstacle avoidance: with a non-goal obstacle present, the legible trajectory still exaggerates away from the other candidate goal even toward a wall. [DL Fig. 8 p. 6]

## Equations (identical in both languages)

Observer's goal inference (Laplace-approximated, Dragan et al. eq. (8)):
$$P(G\mid\xi_{S\to Q})\propto\frac{\exp\!\big(-C(\xi_{S\to Q})-C(\xi^*_{Q\to G})\big)}{\exp\!\big(-C(\xi^*_{S\to G})\big)}\,P(G)$$
Legibility score (eq. (9)) with f(t) = T − t:
$$\mathrm{legibility}(\xi)=\frac{\int_0^T P\big(G^*\mid\xi_{S\to\xi(t)}\big)\,f(t)\,dt}{\int_0^T f(t)\,dt}$$
Regularised objective (eq. (10)):
$$L(\xi)=\mathrm{legibility}(\xi)-\lambda\,C(\xi)$$
Predictability score (eq. (2)); the example normalises by the optimal cost so the most predictable path scores 1:
$$\mathrm{predictability}(\xi)=\exp\!\big(-C(\xi)\big),\qquad \text{example: }\exp\!\big(-[C(\xi)-C(\xi^*_{S\to G})]\big)$$

Symbols: S start; Q current configuration ξ(t); G a candidate goal in the set 𝒢; G* the true goal; ξ_S→Q the observed snippet; ξ*_X→Y the cost-optimal trajectory from X to Y; C the cost the observer assumes the robot minimises; P(G) prior over goals (uniform here); T duration; λ ≥ 0 trade-off weight.

## Worked example (`example.py`, output in `example.stdout.txt`)

Original synthetic 2-D reaching scene, numpy only, deterministic, < 0.2 s; output identical under numpy 1.26.4 and 2.x. Start S = (0, 0); true goal (0.15, 1.0); distractor goal (−0.15, 1.0) (ambiguous, like DL's two close objects). Trajectories are quadratic Bézier curves with a sideways "bend" of the midpoint control point (0 = straight line), 60 steps. **Our cost choice:** C = 20 × Euclidean path length (DL's study used the sum of squared steps; we use length so that the optimal cost to go is the straight-line distance and the Laplace formula (8) can be evaluated directly). Uniform prior.

1. **Direct vs bent (bend 0.35 m to the right, away from the distractor):**
   - direct: length 1.011 m, predictability 1.000, legibility 0.637, P(true goal) at 10%/25%/50% of the motion = 0.525/0.573/0.701; P first reaches 0.8 at step 38 of 60.
   - bent right: length 1.086 m, predictability 0.225, legibility 0.798, P(true goal) = 0.625/0.785/0.931; P ≥ 0.8 from step 17 of 60.
   The legible path costs 7.4% more length and is far less predictable, but the observer is confident less than a third of the way in instead of almost two-thirds.
2. **Trade-off L = legibility − λC over bends 0.00–0.60:** legibility rises monotonically from 0.637 to 0.853 while C rises from 20.224 to 24.230. Best bend: λ = 0 → 0.60 (the largest tried: without the regulariser legibility keeps rewarding exaggeration), λ = 0.01 → 0.60, λ = 0.05 → 0.30, λ = 0.20 → 0.10.
3. **Unambiguous scene** (distractor moved to (−1.0, 1.0)): direct legibility 0.876 (P ≥ 0.8 at step 10), bent 0.941 (step 5). The gain from bending shrinks from 0.161 to 0.065: legibility matters most when goals are ambiguous.

Hand check (Exercise 2): observed snippet straight from S to Q = (0.1, 0.3) gives P(true goal | snippet) = 0.696.

Writer: the observer model is a formula, not people; the numbers are not a user study. Say so.

## Exercises (with worked answers)

1. **Understanding.** Explain in plain words why a motion can be highly predictable but not legible, using the two inference directions.
   *Answer:* Predictability asks: "given that I know the goal, does the motion look like what I expected?" (goal → trajectory). Legibility asks: "watching the motion, how soon can I tell the goal?" (trajectory → goal) (DL §II). When two goals are close, the efficient straight reach toward either one looks almost the same for most of its length, so an observer who knows the goal finds it perfectly expected, but an observer who does not cannot tell which object is meant until late. In the example the direct reach has predictability 1.000 but P(true goal) only 0.573 a quarter of the way in.

2. **Hand calculation.** In the example's scene (C = 20 × length, uniform prior), the robot has moved straight from S = (0, 0) to Q = (0.1, 0.3). Compute P(true goal | snippet) with eq. (8).
   *Answer:* Snippet cost: |Q| = √(0.01 + 0.09) = 0.31623. To the true goal (0.15, 1): |G − Q| = √(0.05² + 0.7²) = 0.70178; to the distractor (−0.15, 1): √(0.25² + 0.7²) = 0.74330; optimal from S to either goal: √(0.0225 + 1) = 1.01119. Unnormalised scores: exp(−20·(0.31623 + 0.70178 − 1.01119)) = exp(−0.1364) = 0.8724; exp(−20·(0.31623 + 0.74330 − 1.01119)) = exp(−0.9668) = 0.3803. P(true) = 0.8724 / (0.8724 + 0.3803) = 0.696. The snippet already leans toward the true goal because it heads to the right of the midline.

3. **Boundary / counterexample.** A colleague says: "Legibility is just obstacle avoidance — the robot swerves away from the other object so it won't knock it over." Give two pieces of evidence against this.
   *Answer:* (i) DL Fig. 8: with an obstacle that is not a candidate goal, the legible trajectory still exaggerates away from the *other goal*, even moving toward a wall, unlike the obstacle-avoiding path. (ii) In the example, moving the distractor far away (no collision risk at all) still changes the scores: legibility is a function of the goal set, not of clearance; and when goals are unambiguous the benefit of bending shrinks (0.161 → 0.065). In HERB's follow-up, two subjects did reason about knocking the object over, which is why the authors flag a possible correlation — but the definition is about goal inference.

4. **Transfer / method choice.** A warehouse cobot hands parts to a worker from one of three nearby bins. Should its planner optimise for predictability or legibility, and how would you check the choice?
   *Answer:* When the worker needs to know early which bin/part is coming (to prepare the right hand or step aside), legibility helps; when the worker already knows the plan (fixed sequence) and needs to anticipate the path to stay clear, predictability helps. DL advocate choosing per context. Bound the exaggeration with λ (example: λ = 0.05 → bend 0.30 rather than the unbounded maximum). Do not assume the cost C people expect: DL found every HERB subject imagined a different trajectory, so test with the actual workers (human-subject experiment with stop-the-video legibility and Likert predictability measures, GS §6.1), and treat physical clearance as a separate safety constraint (`robot-safety`).

## Chinese terminology

| English | 中文 | note |
|---|---|---|
| human–robot interaction (HRI) | 人机交互（HRI） | catalogue zh title 人机交互与协作 |
| human–robot collaboration | 人机协作 | |
| remote / proximate interaction | 远程交互 / 近距交互 | |
| teleoperation / supervisory control / telemanipulation | 遥操作 / 监督控制 / 遥操纵 | 遥操作 used in zh |
| level of autonomy (LOA) | 自主等级 | |
| adjustable / dynamic autonomy | 可调自主 / 动态自主 | |
| mixed-initiative interaction | 混合主动交互 | |
| neglect tolerance | 忽视容忍度 | gloss on first use |
| interaction time | 交互时间 | |
| mental workload | 心理工作负荷 | |
| situation awareness | 态势感知 | used in sensor-fusion |
| common ground | 共同基础（共识基础） | |
| fan-out | 扇出（一人可管理的机器人数上限） | |
| task-shaping | 任务塑形 | |
| Wizard of Oz study | “绿野仙踪”式实验（Wizard of Oz） | |
| longitudinal study | 纵向研究 | |
| legibility / legible motion | 可读性 / 可读运动（意图可辨） | gloss 意图表达 |
| predictability / predictable motion | 可预测性 / 可预测运动 | |
| goal inference | 目标推断 | |
| action-to-goal / goal-to-action inference | 由动作推目标 / 由目标推动作 | |
| principle of rational action | 理性行动原则 | |
| maximum-entropy principle | 最大熵原理 | as in maximum-entropy |
| Laplace's method | 拉普拉斯近似 | |
| regulariser | 正则项 | |
| Likert scale | 李克特量表 | |
| factorial ANOVA / Tukey correction | 析因方差分析 / Tukey 校正 | |
| bimanual mobile manipulator | 双臂移动操作机器人 | |

## Pitfalls for the writer

- **Goodrich & Schultz is a 2007 survey** (issue dated 2008): present it as a framework, not as the current state of the field. Do not add post-2008 developments from memory.
- **Sheridan's scale is quoted second-hand** from the survey; we did not read Sheridan & Verplank (1978). Say "Sheridan's scale, as reproduced by Goodrich & Schultz". Do not cite a year or title for Sheridan's original.
- **Milestone dates** are as the survey gives them: 2001 NSF/DARPA workshop, 2006 first HRI conference (GS p. 212). The survey calls it the "ACM International Conference on Human–Robot Interaction" with IEEE RAS as a 2007 co-sponsor; do not add later history.
- **Fan-out:** no formula — we did not read the Olsen & Goodrich paper.
- **Predictability score exp(−C):** DL describe it as normalised 0–1; the example uses exp(−[C − C*]) so the optimal path is 1. Say this normalisation is ours.
- **Cost choice:** DL's study used the sum of squared waypoint steps; the example uses 20 × path length. The scale 20 is arbitrary (it sets how sharply the observer discounts inefficiency); numbers change with it.
- **The study's HERB result went against the hypothesis for predictability.** The printed post-hoc result for the human character reads "adjusted p = 0.28" in the PDF, which would not be significant, while the text says the hypothesis holds for the human — likely a typo in the paper; do not quote that p-value, and say only that the point robot clearly supported it and HERB did not.
- **Page 3 of the DL PDF** extracts with overlapping text; eqs. (1)–(2) were read as far as legible and are consistent with how eqs. (8)–(10) use them. The checker should confirm eq. (2) on a rendered page.
- **"Legible" ≠ "readable display"**: in DL, legibility is a property of motion relative to a goal set.
- Do not describe any robot product or commercial cobot; no post-cutoff facts.
