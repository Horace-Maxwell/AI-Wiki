# intelligent-tutoring — fact sheet (batch 019)

## Scope

**This article answers:** what an intelligent tutoring system (ITS) is (a computer tutor that follows a learner's steps and adapts its help), how the classic model-tracing tutors work (an executable model of the skill, step-by-step checking, hints), how Bayesian knowledge tracing (BKT) estimates whether a learner knows each skill, how a tutor uses that estimate for mastery learning (keep practising until P(known) ≥ 0.95), what the evidence on effectiveness says (VanLehn 2011, with its caveats), and what one field experiment found about tutors built on a large language model (GPT-4) with and without guardrails. A synthetic example traces one learner through BKT and compares fixed practice with a mastery rule on simulated fast and slow learners.

**Neighbouring topics (catalogue IDs):**
- Published, link: `bayes-theorem` (the posterior step), `conditional-probability`, `markov-chains` and `hmm-speech` (BKT is a two-state hidden Markov model; the wiki has no general HMM article), `bayesian-networks`, `effect-sizes` (how to read d = 0.76), `randomized-experiments` (how the cited studies assign conditions), `llm-hallucinations` (wrong answers from LLM tutors), `curriculum-learning` (a machine-learning idea with a similar name; not the same thing).
- Batch-019 sibling, inline code only: `learning-analytics` (knowledge tracing as a prediction task, deep knowledge tracing, at-risk prediction, dashboards, ethics), `accessibility-ai`, `product-experimentation`.
- This article does not cover: deep knowledge tracing and the BKT-vs-DKT comparison (belongs to `learning-analytics`), dropout prediction, item response theory in detail.

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `corbett-anderson-knowledge-tracing-1995-scoped-019` (new) | A. T. Corbett and J. R. Anderson, "Knowledge Tracing: Modeling the Acquisition of Procedural Knowledge", User Modeling and User-Adapted Interaction 4: 253–278, 1995 (header of the scanned article; Crossref also gives 1995, while Springer's citation line shows 1994). The author group's site (act-r.psy.cmu.edu) was unreachable from here, so the PDF was taken from the Wayback Machine snapshot of 12 Sep 2025 of that same URL. It is a scan without a text layer; I ran OCR (tesseract) on all 26 pages and read the OCR text in full: abstract, introduction (mastery learning), §1 ACT Programming Tutor, §2 cognitive model and §2.1, §3 knowledge tracing and mastery learning (Fig. 4 parameters, Eq. 1, 0.95 criterion), §4.1–4.4.2 (Experiments 1–4, Tables I–IV, Eqs. 2–4), §5 future directions (slip parameter), §6 conclusion. Not readable: the screen-shot figure on p. 255 (rotated, OCR garbage) and plotted values in Figs. 3, 5–7. |
| `vanlehn-tutoring-effectiveness-2011-scoped-019` (new) | K. VanLehn, "The Relative Effectiveness of Human Tutoring, Intelligent Tutoring Systems, and Other Tutoring Systems", Educational Psychologist 46(4): 197–221, 2011, DOI 10.1080/00461520.2011.611369. Publisher PDF posted on the author's ASU page; the live page now sits behind a sign-in, so I read the Wayback Machine snapshot of 29 Jan 2025 of that URL (pdftotext). Read: abstract and introduction (pp. 197–198, Fig. 1 beliefs d = 0.31/1.0/2.0), theory section hypotheses 1–2 and 5–9 (pp. 198–202; hypotheses 3–4 skimmed), the interaction granularity hypothesis (pp. 202–204), scope and inclusion criteria and methods (pp. 204–206), Results with Table 1 (pp. 208–210), Discussion: expert vs novice tutors, why some studies had large effect sizes, theoretical implications, limitations and recommendations, take-home points (pp. 210–214). Not read: the three illustrative studies in detail (pp. 206–208), the Appendix tables A1–A10 and the reference list. |
| `bastani-genai-guardrails-2025-scoped-019` (new) | H. Bastani, O. Bastani, A. Sungu, H. Ge, Ö. Kabakcı, R. Mariman, "Generative AI without guardrails can harm learning: Evidence from high school mathematics", PNAS 122(26): e2422633122, 2025 (received 3 Nov 2024, accepted 5 May 2025; CC BY-NC-ND 4.0). Read the full text from Europe PMC (PMC12232635, full-text XML converted to text): Significance, Abstract, introduction, Experimental Design, Main Results (Eq. 1, Table 1, student perception, heterogeneity, grade dispersion, robustness), Potential Mechanism (GPT errors, Table 2, student engagement), Discussion, footnotes. Not read: the SI Appendix and the August 2025 correction notice (PNAS 122(34): e2518204122) that the article header mentions. |
| `khajah-how-deep-kt-2016-scoped-019` (new; shared with `learning-analytics`) | M. Khajah, R. V. Lindsey, M. C. Mozer, "How Deep is Knowledge Tracing?", arXiv:1604.02416v2 (21 Jun 2016), pdftotext, read in full except references. Used here only for its plain description of BKT's four parameters and the no-forgetting assumption (§1.2) and its forgetting extension (§2.1). |

## Key claims

1. An ITS such as the ACT Programming Tutor (APT) is built around an executable production-rule model of the skill, called the ideal student model; it lets the tutor solve each exercise step by step alongside the student. [corbett-anderson §1, §2]
2. Model tracing: at each step the student's action is compared with the applicable rules; a matching action is accepted, a non-matching one is not accepted and a brief hint message appears, so the student always stays on a recognised solution path. [corbett-anderson §1, §2]
3. The Lisp tutor's ideal model had several hundred rules at the grain size of individual symbols; writing the function `last-item` uses six productions. [corbett-anderson §1, §2, Fig. 2]
4. Knowledge tracing represents the student as an overlay of the ideal model and keeps, for each rule, an estimate p(L) of the probability that the rule is in the learned state. [corbett-anderson §2, §3]
5. Knowledge tracing assumes a two-state model: each rule is learned or unlearned; it can become learned before practice (from reading) or at each opportunity to apply it; there is no forgetting. [corbett-anderson §3]
6. Performance is probabilistic: a learned rule can still produce a slip, an unlearned rule can still produce a correct guess. [corbett-anderson §3]
7. Four parameters, estimated empirically for each rule: p(L0) initial learning, p(T) acquisition (transition), p(G) guess, p(S) slip. [corbett-anderson Fig. 4]
8. Update (their Eq. 1): p(Ln) = p(Ln−1 | evidence) + (1 − p(Ln−1 | evidence)) · p(T); the posterior is computed by a Bayesian inference scheme following Atkinson (1972), and p(T) does not depend on whether the answer was correct. [corbett-anderson §3, Eq. 1] (The explicit posterior formulas used in the article are Bayes' rule applied to G and S; that algebra is ours, not printed in the paper.)
9. Prediction of a correct action (their Eq. 2): p(C) = p(L)(1 − p(S)) + (1 − p(L)) p(G). [corbett-anderson §4.2, Eq. 2]
10. Khajah et al. describe the same model as a hidden Markov model with four parameters, typically used over brief practice intervals and so assuming no forgetting. [khajah §1.2]
11. Mastery learning (Bloom 1968; Carroll 1963; Keller 1968): nearly all students can reach expertise if the domain is analysed into component skills and students master prerequisites first; reviews find higher mean achievement than conventional teaching, but critics note smaller effect sizes than predicted. [corbett-anderson introduction]
12. In APT, the student keeps working exercises in a section until each rule reaches the mastery criterion p(L) = 0.95; practice and assessment are integrated, and tests validate but do not drive mastery decisions. [corbett-anderson §3]
13. Experiment 1: with the four parameters held constant across 21 rules, predicted and actual accuracy across 158 goals correlated r = 0.47 (mean absolute error 0.16); letting parameters vary by rule raised the fit to r = 0.85 (MAE 0.07). [corbett-anderson §4.2.1]
14. Some ideal rules were too general for some students (e.g. declaring a second function parameter: about 55% error at the sixth opportunity); the rule set grew to 55 rules. [corbett-anderson §4.2.1, Fig. 5–6]
15. With group-level parameters the model could not see individual differences after mastery; tutor error rate still predicted test 2 accuracy (r = −0.64). Below-average learners received less remedial practice than they needed. [corbett-anderson §4.3.1, §4.4]
16. Individualised parameters (per-student weights on the odds of each parameter, Eq. 4) made the model more sensitive to individual differences. [corbett-anderson §4.4, Tables II–III]
17. Experiment 4: 56% of the knowledge-tracing group reached the strict 90%-correct test criterion, versus 24% of a group of 21 students who did only the 38 required exercises (z = 2.21, p < 0.05); the mastery group did on average 29 remedial exercises, about 76% more exercises. [corbett-anderson §4.4.2]
18. Even after mastery the model predicted that some students would make almost 40% errors on test 3; the spread of predictions came mainly from per-student slip weights. Predicting from p(L) alone gave 0.99 against an actual 0.86. [corbett-anderson §5]
19. The programming tutors let students finish practice exercises in as little as one-third of the time, with equal or better test scores (as reported by the authors). [corbett-anderson §3]
20. VanLehn classifies computer tutors by interaction granularity: answer-based (feedback on the final answer; CAI), step-based (feedback and hints on each step), substep-based (dialogue about reasoning below the step level); most ITS are step- or substep-based. [vanlehn abstract, pp. 197–198, 202–204]
21. The common belief was d = 0.31 for CAI, about 1.0 for ITS and 2.0 for human tutoring compared with no tutoring. [vanlehn p. 198, Fig. 1]
22. VanLehn's Table 1: step-based vs no tutoring d = 0.76 (28 comparisons, 68% reliable); substep-based vs no tutoring 0.40 (26, 54%); human vs no tutoring 0.79 (10, 80%); answer-based vs no tutoring 0.31 (165, from Kulik & Kulik 1991); human vs step-based 0.21 (10 comparisons); human vs substep-based −0.12 (5). [vanlehn Table 1, p. 209]
23. Conclusion: human tutoring (d = 0.79) is less effective than believed, step-based ITS (d = 0.76) are almost as effective, and effectiveness rises from answer-based to step-based tutoring and then plateaus ("interaction plateau"). [vanlehn pp. 209–210]
24. Caveats stated by VanLehn: one coder (the author), a truncated formal search and an unreplicable informal search, so the review does not meet current meta-analysis standards; for each experiment the assessment with the largest effect size was reported; only STEM topics with right/wrong answers, one-on-one, random assignment, 1975–2010; some comparisons rest on few experiments and few human tutors; studies replaced one activity (usually homework), never a whole classroom. [vanlehn pp. 204–206, 212–214]
25. Studies of Carnegie Learning's Cognitive Tutors were excluded because content differed between conditions; the five WWC-accepted Algebra I studies gave effect sizes 0.38, −0.18, −0.16, 0.04 and −0.07. [vanlehn pp. 204–205]
26. Bloom's 2-sigma result: its tutors held students to a 90% mastery threshold versus 80% for classroom mastery learning (which itself gave about 1.0 SD), so VanLehn reads it mainly as a demonstration of mastery learning. [vanlehn pp. 210–211, 213]
27. VanLehn's explanation of the plateau: step-based tutors, substep-based tutors and humans all give enough feedback and scaffolding (including "bottom-out" hints that do the step) for students to self-generate correct solutions most of the time. [vanlehn pp. 211–212]
28. Bastani et al. ran a preregistered field experiment with nearly 1,000 high-school maths students in Turkey (Fall 2023), assigning classrooms to no AI, "GPT Base" (a ChatGPT-like GPT-4 tutor) or "GPT Tutor" (GPT-4 prompted with teacher solutions, common mistakes and an instruction to give hints, not answers). [bastani Experimental Design]
29. During assisted practice, scores rose by 0.137 (48%) with GPT Base and 0.361 (127%) with GPT Tutor relative to control (mean 0.28); on the later unassisted exam GPT Base students scored 0.054 lower (17% of the control mean), and GPT Tutor was statistically indistinguishable from control (−0.004). [bastani Main Results, Table 1]
30. Asked "What is the answer?" ten times per practice problem, GPT Base was correct only 51% of the time (logical errors 42%, arithmetic 8%). Students with GPT Base mostly asked for answers and copied them; students did not perceive that they learned less. [bastani Potential Mechanism, Student Perception]
31. Limits stated by the authors: one school, one subject, one period (Fall 2023), short-term outcomes only; models have improved since. [bastani Discussion]

## Equations

Notation follows Corbett & Anderson with symbols shortened: $L_n$ is the event "rule learned after opportunity $n$"; $T$, $G$, $S$ are the acquisition, guess and slip probabilities; $C_n$ is a correct action at opportunity $n$.

$$P(C_n)=P(L_{n-1})\,(1-S)+\big(1-P(L_{n-1})\big)\,G$$

$$P(L_{n-1}\mid\text{correct})=\frac{P(L_{n-1})\,(1-S)}{P(L_{n-1})\,(1-S)+\big(1-P(L_{n-1})\big)\,G},\qquad P(L_{n-1}\mid\text{wrong})=\frac{P(L_{n-1})\,S}{P(L_{n-1})\,S+\big(1-P(L_{n-1})\big)\,(1-G)}$$

$$P(L_n)=P(L_{n-1}\mid\text{evidence})+\big(1-P(L_{n-1}\mid\text{evidence})\big)\,T$$

Mastery rule: stop practising a rule when $P(L_n)\ge 0.95$ (APT's criterion).

## Worked example (example.py, synthetic)

Parameters (invented): L0 = 0.20, T = 0.15, G = 0.20, S = 0.10.

Part 1, one learner, answers 0,1,0,1,1,1,1: P(correct) before each step 0.340, 0.323, 0.596, 0.388, 0.676, 0.844, 0.889; P(known) after 0.176, 0.566, 0.269, 0.680, 0.920, 0.984, 0.997. Mastery (≥ 0.95) is first reached after step 6 (answers so far: wrong, right, wrong, right, right, right); a tutor would stop there, and step 7 only shows the trend. A wrong answer at step 3 pulls 0.566 down to 0.269.

Part 2, 4,000 simulated learners, half fast (true learn rate 0.30), half slow (0.05). The tutor's model assumes T = 0.15 for everyone. Same random seed for every policy.
- fixed 5 items: 5.00 items, 0.616 truly mastered, expected post-test accuracy 0.631; slow learners 0.359 mastered.
- fixed 10 items: 10.00 items, 0.736, 0.715; slow 0.499.
- mastery rule P ≥ 0.95 (cap 40): 11.10 items on average, 0.907 mastered, 0.835 post-test; slow learners 16.15 items, 0.820 mastered.
- mastery rule, fast learners: 6.04 items, 0.995 mastered.
- fast: 2,000 declared mastered, 10 of them not known (0.005); none hit the cap. slow: 1,791 declared mastered, 193 not known (0.108); 209 hit the 40-item cap.
- mastery rule using each student's true learn rate: 11.50 items, 0.924 mastered; slow learners 18.03 items, 0.872 mastered.

Reading: the mastery rule spends practice where it is needed (6 items for fast, 16 for slow) and beats both fixed schedules; but with one shared learning rate it declares about 11% of the slow learners mastered too early, echoing Corbett & Anderson's finding that group parameters over-estimate below-average students. Individual parameters reduce the problem at the cost of more practice.

## Exercises (with answers)

1. (Understanding) Why does BKT need separate guess and slip parameters instead of treating a correct answer as proof of knowledge? — Answer: A correct answer can come from a guess, and a wrong answer from a slip. Without G and S a single lucky answer would move P(known) to 1 and a single slip to 0. With them, evidence accumulates: in the toy one wrong answer moves 0.566 to 0.269, not to 0.
2. (Hand calculation) P(L) = 0.5, G = 0.2, S = 0.1, T = 0.15. Compute P(L) after a correct and after a wrong answer. — Correct: posterior 0.45/(0.45 + 0.10) = 0.818; update 0.818 + 0.182 × 0.15 = 0.845. Wrong: posterior 0.05/(0.05 + 0.40) = 0.111; update 0.111 + 0.889 × 0.15 = 0.244.
3. (Boundary/counterexample) A tutor declares a student mastered at P(L) ≥ 0.95, yet the student fails a test. Give two reasons from the sources and the toy. — The model's parameters may not fit the student: group parameters overestimate slow learners (toy: 10.8% of slow learners declared mastered were not; Corbett & Anderson §4.4). And mastery is about the knowledge state, while test errors also depend on slips; Corbett & Anderson found persistent per-student slip differences after mastery, and predicting from P(L) alone gave 0.99 vs actual 0.86. Also the rule may be too general (the second-parameter case).
4. (Evidence judgment) A headline says "AI tutors are as good as human tutors". What does VanLehn's review support, and what not? — It supports: in STEM tasks with right/wrong answers, in randomised studies 1975–2010, step-based ITS averaged d = 0.76 vs no tutoring and human tutors 0.79, with human vs step-based 0.21 over 10 comparisons. Not supported: claims about LLM tutors (none existed), whole-course replacement (studies replaced one activity), non-STEM topics; and the review has one coder, a truncated search and reports each study's largest effect size.
5. (Transfer/method choice) A school wants to add a chat-based LLM tutor to homework. Which design choices and which evaluation does the Bastani et al. experiment point to? — Give hints instead of answers and supply teacher-written solutions and common mistakes in the prompt (GPT Tutor), and evaluate on an unassisted test, not on assisted practice: practice scores rose 48% for GPT Base while the unassisted exam fell 17%. Note the limits: one school, one subject, short-term outcomes. (Article must not give advice to schools; phrase as what the study did and found.)

## Chinese terminology

| English | Chinese |
|---|---|
| intelligent tutoring system (ITS) | 智能辅导系统 |
| model tracing | 模型追踪 |
| knowledge tracing | 知识追踪 |
| Bayesian knowledge tracing (BKT) | 贝叶斯知识追踪 |
| ideal student model | 理想学生模型 |
| production rule | 产生式规则 |
| overlay model | 覆盖模型 |
| domain model / student model / tutoring model | 领域模型 / 学生模型 / 教学模型 |
| mastery learning | 掌握学习 |
| mastery criterion | 掌握标准 |
| guess / slip | 猜对（猜测）/ 失误 |
| learn (transition) probability | 学会概率（转移概率） |
| hint / bottom-out hint | 提示 / 兜底提示（直接给出这一步） |
| step-based / substep-based / answer-based tutoring | 基于步骤的 / 基于子步骤的 / 基于答案的辅导 |
| interaction granularity | 交互粒度 |
| interaction plateau | 交互平台期 |
| effect size | 效应量 |
| hidden Markov model | 隐马尔可夫模型 |
| guardrails | 防护措施 |
| large language model (LLM) | 大语言模型 |
| remedial exercise | 补救练习 |
| individual differences | 个体差异 |

## Pitfalls for the writer

- Do not say BKT was "invented" in 1995: the 1995 paper reviews work on the ACT Programming Tutor and cites Atkinson (1972) for the Bayesian procedure. Say Corbett & Anderson describe/formalise knowledge tracing in APT.
- The posterior formulas are standard Bayes; the paper prints Eq. 1 (update) and Eq. 2 (prediction) but not the explicit posterior. Do not attribute the explicit fraction to the paper.
- The domain/student/tutoring "three models" split is common textbook vocabulary; none of the sources I read names it as such. Present it as a convenient way to organise the parts, mapping onto what Corbett & Anderson describe (ideal student model = domain knowledge; overlay p(L) = student model; mastery-based exercise selection and hints = tutoring decisions).
- VanLehn: always report the comparison (vs no tutoring), the scope (STEM, random assignment, 1975–2010), and that he reports the largest effect per study and used one coder. Do not round 0.76 vs 0.79 into "equal" without saying "nearly". Do not quote the "raised baseline" sums (the paper itself mixes 0.40 and 0.41).
- 2 sigma: VanLehn's reading (mastery threshold 90% vs 80%) is his interpretation of Bloom's studies.
- Bastani: one school in Turkey, GPT-4, Fall 2023, short-term; GPT Tutor did not improve the exam, it only removed the harm. The 51% correctness figure is for GPT Base answering "What is the answer?", not GPT-4 in general.
- Corbett & Anderson's speed claim (one-third the time) is the authors' report of their own tutors.
- No advice to students or schools.

## Checker corrections (independent AI check, 2026-12-04)

- Provenance: the VanLehn copy is the publisher PDF that the author posted openly on his personal ASU page (Wayback Machine holds open captures of that URL from 2012 to 2025); the live page is now behind an ASU sign-in. The Corbett and Anderson scan is archived from the authors' research-group site (act-r.psy.cmu.edu), captured openly since 2015. Both pass the open-host test and stay in use.
- example.py: the original "declared mastered" count used "stopped before 40 items", which missed 21 slow learners who reached P(L) >= 0.95 exactly at item 40. The code now returns the final estimate and counts P(L) >= 0.95. Corrected figures: slow learners declared mastered 1,812 (not 1,791), of whom 196 (not 193) do not know the skill, still 0.108; 188 (not 209) were not mastered by the 40-item cap. All other printed numbers are unchanged.
- VanLehn p. 212 describes the bottom-out hint as the tutor doing some of the reasoning itself, not necessarily the whole step; the article now says so.
- Corbett and Anderson section 4.2.1: students' non-ideal versions of the parameter-declaration rule could be too general, too specific or rote; the article now says the learned version "did not generalise" rather than "too narrow".
- Corbett and Anderson section 5 gives actual third-test accuracy 0.86 while Table IV lists 0.81 for the same test; the article quotes the section 5 sentence.
- Bastani et al.: the August 2025 correction notice (Europe PMC PMC12403119) was read; it corrects one author's affiliation only. The paper says the GPT Tutor guardrails "largely mitigated" the harm; the article now says "largely removed".
