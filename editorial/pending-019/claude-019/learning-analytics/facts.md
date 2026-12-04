# learning-analytics — fact sheet (batch 019)

## Scope

**This article answers:** what learning analytics is (collecting, analysing and using data about learners to support learning), the two main modelling tasks — predicting a learner's next answer (knowledge tracing) and flagging students at risk of failing or dropping out — how deep knowledge tracing (DKT) works and why simpler models turned out to compete with it, how early-warning reports and interventions were run and evaluated in one multi-institution project, and the ethical, privacy and fairness concerns that the sources raise. A synthetic example compares a running-accuracy baseline, Bayesian knowledge tracing (BKT) and per-skill logistic models on simulated answer logs, then builds an early-warning list with a fixed capacity and shows a subgroup gap.

**Neighbouring topics (catalogue IDs):**
- Published, link: `logistic-regression`, `roc-auc`, `precision-recall`, `confusion-matrix`, `imbalanced-learning`, `rnn`, `lstm`, `slice-evaluation`, `calibration-metrics`, `privacy-engineering`, `dataset-documentation`, `interpretable-models`, `data-leakage`, `train-test-splits`, `randomized-experiments`, `effect-sizes`, `recommendation-systems`.
- Batch-019 siblings, inline code only: `intelligent-tutoring` (BKT mechanics, mastery learning, tutor effectiveness), `fairness-definitions`, `dataset-bias`, `ai-privacy`, `product-experimentation`.
- This article does not repeat the BKT update in detail (that belongs to `intelligent-tutoring`); it uses BKT as one of the competing predictors.

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `piech-dkt-2015-scoped-019` (new) | C. Piech, J. Spencer, J. Huang, S. Ganguli, M. Sahami, L. Guibas, J. Sohl-Dickstein, "Deep Knowledge Tracing", arXiv:1506.05908v1 (19 Jun 2015); NeurIPS 2015 per Khajah et al. pdftotext; read the abstract, §1 and §1.1, §2.1–2.3, §3.1–3.3 (Eqs. 1–3), §4.1–4.2 (Eq. 4), §5 datasets and Table 1, §6 results, §6.1–6.2, §7 discussion. Not read: Appendix A (LSTM equations), the appendix graphs and references. |
| `khajah-how-deep-kt-2016-scoped-019` (new; shared with `intelligent-tutoring`) | M. Khajah, R. V. Lindsey, M. C. Mozer, "How Deep is Knowledge Tracing?", arXiv:1604.02416v2 (21 Jun 2016), pdftotext, read in full except the reference list: abstract, §1–1.3.4, §2.1–2.3, §3.1–3.3 with footnote 3 and Fig. 2, §4. |
| `jayaprakash-early-alert-2014-scoped-019` (new) | S. M. Jayaprakash, E. W. Moody, E. J. M. Lauría, J. R. Regan, J. D. Baron, "Early Alert of Academically At-Risk Students: An Open Source Analytics Initiative", Journal of Learning Analytics 1(1): 6–47, 2014, DOI 10.18608/jla.2014.11.3, CC BY-NC-ND 3.0, publisher PDF from learning-analytics.info, pdftotext. Read pp. 6–42: §1, §2.1–2.2, §3 to §3.4 (data, algorithms, data quality, metrics, Marist results incl. Table 3), §4 to §4.4.4 (pilots, AAR workflow, interventions, Table 5 discussion, intervention ANOVAs, withdrawal, ethics), §5 conclusions and the first research questions. Not read: the remainder of §5's research agenda (pp. 42–43) and the references; Tables 1, 2, 4 and 5 lost their layout in extraction, so only numbers stated in the prose are used. |
| `slade-prinsloo-ethics-2013-scoped-019` (new) | S. Slade and P. Prinsloo, "Learning Analytics: Ethical Issues and Dilemmas", American Behavioral Scientist 57(10): 1510–1529 (pages per the Crossref record), 2013, DOI 10.1177/0002764213479366. The journal and Open University repository pages are behind a bot check, so I read the authors' 26-page manuscript hosted by the Commonwealth of Learning (openbooks.col.org) in full: abstract, introduction, working definition, purposes, power and surveillance, the three categories of issues, student identity, towards an ethical framework, the six principles, considerations (benefits, consent, vulnerability and harm, data collection/analysis/access/storage, governance), conclusions. Manuscript pagination; cited by section heading; the published version may differ in wording. |
| `kizilcec-lee-fairness-2021-scoped-019` (new) | R. F. Kizilcec and H. Lee, "Algorithmic Fairness in Education", arXiv:2007.05443v3 (11 Apr 2021), a chapter then forthcoming in W. Holmes and K. Porayska-Pomsta (eds.), Ethics in Artificial Intelligence in Education. pdftotext; read the full chapter text except references: introduction, fairness in education, algorithmic fairness and antidiscrimination, how discrimination emerges (measurement, model learning, action), measures of algorithmic fairness (statistical, similarity-based, causal; Table 1), choosing a measure, advancing algorithmic fairness. Mathematical symbols were lost in extraction; definitions were read from the prose. |
| `corbett-anderson-knowledge-tracing-1995-scoped-019` (new; shared with `intelligent-tutoring`) | Used here only for the origin of knowledge tracing in the ACT Programming Tutor and the four BKT parameters (§3, Fig. 4); full reading recorded in the intelligent-tutoring fact sheet (OCR of a Wayback Machine snapshot of the authors' scan). |

## Key claims

1. Slade and Prinsloo define learning analytics as collecting, analysing, using and appropriately disseminating student-generated, actionable data to create appropriate cognitive, administrative and effective support for learners. [slade-prinsloo "A Working Definition"]
2. Jayaprakash et al. adopt the EDUCAUSE definition: using analytic techniques to target instructional, curricular and support resources toward specific learning goals; they cite Purdue's Course Signals as a typical project. [jayaprakash §2]
3. Knowledge tracing as a task: given a student's past interactions, predict the next one; usually each interaction is a pair (exercise tag q_t, correct or not a_t) and the model predicts a_{t+1} given q_{t+1}. [piech §1.1]
4. Knowledge tracing was first posed in the intelligent tutoring community; BKT models each concept as a binary hidden variable updated by an HMM and originally assumes no forgetting. [piech §2.1; corbett-anderson §3]
5. Simpler models from the Performance Factors Analysis (PFA) and Learning Factors Analysis frameworks have shown predictive power comparable to BKT. [piech §2.2]
6. DKT applies a recurrent neural network (a vanilla RNN and an LSTM) to the sequence; the input is a one-hot code of (exercise, correctness), of length 2M for M exercises, and the output is a vector with one predicted probability per exercise. [piech §3.1–3.2, Eqs. 1–2]
7. DKT is trained with binary cross-entropy on the next answer, SGD on minibatches, dropout on the readout and gradient clipping; hidden size 200 and minibatch 100. [piech §3.3, Eq. 3]
8. Piech et al.'s Table 1 (AUC; marginal / BKT / DKT): Khan Academy maths (47,495 students, 69 exercise tags, 1.4 million answers) 0.63 / 0.68 / 0.85; ASSISTments 2009–2010 (15,931 students, 124 tags, 526K answers) 0.62 / 0.67 / 0.86, with 0.69 the best BKT result from the literature; Simulated-5 0.64 / 0.54 / 0.82. They describe a 25% AUC gain over the previous best on ASSISTments. [piech Table 1, §6]
9. Piech et al. also use DKT to suggest exercise orders (expectimax curricula) and to infer exercise influence graphs, and note that RNNs need large amounts of training data, so suit online platforms more than a small classroom. [piech §4, §6.1–6.2, §7]
10. The Khan Academy data were anonymised, contained no personal information and were used under an agreement designed to protect student privacy; Khajah et al. could not obtain them. [piech §5; khajah §3.1]
11. Khajah et al. hypothesise four regularities DKT can exploit but classic BKT cannot: recency effects, the contextualised trial sequence, inter-skill similarity, individual variation in ability (accuracy on early skills correlated 0.39 with accuracy on the next skill in ASSISTments). [khajah §1.3]
12. With 200 LSTM units and 50 skills DKT has roughly 250,000 free parameters, compared with 200 for 50 BKT skill models. [khajah §1.2]
13. Re-running classic BKT, they got AUC 0.73 on ASSISTments (Piech et al. reported 0.67) and 0.62 on Synthetic (0.54 reported); they attribute part of the gap to computing AUC per skill and averaging, which weighs skills rather than trials. [khajah §3.3, footnote 3, §4]
14. BKT with forgetting reached 0.83 on ASSISTments against DKT's 0.86; with skill discovery BKT reached 0.80 on Synthetic against DKT's reported 0.75; on Statics 0.75 vs 0.76 and on Spanish 0.846 vs 0.836 (BKT+FSA vs their own DKT). [khajah §3.3, Fig. 2]
15. Their summary: 31.6% of the reported BKT–DKT gap appears due to a biased AUC procedure for BKT and another 50.6% vanishes when BKT allows forgetting; enhanced BKT performs on average as well as DKT across the four data sets, while staying interpretable. [khajah §3.3, §4]
16. They argue DKT's gains come from flexibility in capturing regularities, not from discovering new representations, and that its price is interpretability. [khajah §4]
17. At-risk prediction in the Open Academic Analytics Initiative (OAAI) was framed as binary classification: a student-course record is at risk if the final grade is below C. Inputs: demographics and aptitude, course data, LMS (Sakai) activity, partial gradebook scores. [jayaprakash §3]
18. At Marist College about 7% of student-course records were below C; training used fall 2010 and spring 2011 (9,938 records) and testing fall 2011 (5,212); training data were rebalanced by resampling, the test set was not. [jayaprakash §3, §3.2, §3.4]
19. Because classes were unbalanced, they reported recall, false-positive rate and precision rather than accuracy; logistic regression trained on balanced data gave recall above 84%, false-positive rate below 13% and precision close to 33%. [jayaprakash §3.3, §3.4]
20. Partial grades so far and cumulative GPA were the most important predictors. [jayaprakash §3.4, §4.3]
21. The Marist model was deployed at two community colleges and two historically Black universities (spring and fall 2012); recall averaged about 74.5% at three of them but about 52% at the fourth, and the average false-positive rate rose to 26% (highs of 43%) versus about 13% at Marist, which the authors link to higher at-risk proportions. [jayaprakash §4.3]
22. Alerts went to instructors, who decided whom to email; interventions were an awareness message or the message plus an online academic support environment (OASE); course sections were designated control or treatment. [jayaprakash §4.1–4.2]
23. Collapsing two semesters, at-risk students who received an intervention had higher mean final grades (awareness 70.81, OASE 71.14) than controls (66.33); the two interventions did not differ. [jayaprakash §4.4.1]
24. Interventions also had a side effect: 25.6% of at-risk students in the intervention groups withdrew versus 14.1% of controls (both semesters collapsed). [jayaprakash §4.4.3, §5]
25. They discuss errors both ways: missed at-risk students get no help, and falsely flagged students may withdraw out of fear; instructor review was kept partly for this reason. [jayaprakash §4.4.4]
26. Slade and Prinsloo group the ethical issues into the location and interpretation of data; informed consent, privacy and de-identification; and the management, classification and storage of data. [slade-prinsloo introduction]
27. LMS data are incomplete and need heavy filtering; models risk bias, oversimplification and labelling students, and support may be allocated "by association rather than individual need" (quoting Harvey). [slade-prinsloo "1. The Location and Interpretation of Data"]
28. They propose six principles: learning analytics as moral practice; students as agents; student identity and performance as temporal, dynamic constructs (with data expiry and deletion mechanisms); student success as complex and multidimensional; transparency; and that higher education cannot afford not to use data. [slade-prinsloo "Principles"]
29. On vulnerability and harm, they ask that bias and stereotyping in predictive risk profiles be foregrounded and that flagged students get chances to prove predictions wrong. [slade-prinsloo "Vulnerability and Harm"]
30. Kizilcec and Lee locate unfairness in three steps: measurement (target variables and features encode historical bias; unrepresentative samples), model learning, and action (how predictions are used). Gardner et al. found dropout models trained on male-skewed data less accurate for female students. [kizilcec-lee "How Discrimination Emerges"]
31. They recommend slicing analyses that report accuracy per subgroup, because high overall accuracy can hide low accuracy for underrepresented groups. [kizilcec-lee "Model learning"]
32. For dropout prediction they explain independence (equal flag rates), separation (equal true- and false-positive rates) and sufficiency (equal precision); a higher false-positive rate for one group means more of its well-performing students are falsely flagged. These notions generally cannot all hold at once. [kizilcec-lee "Measures of Algorithmic Fairness", "Choosing a Measure"]
33. Dropping the protected attribute (fairness through unawareness) does not stop a model from reconstructing it from correlated features. [kizilcec-lee "Similarity-based notions"]
34. Predictions are correlational; Kizilcec and colleagues found that machine-learning targeting of interventions did no better than giving everyone the same intervention. [kizilcec-lee "Action"]
35. Kizilcec and Lee list dashboards for instructors or for students to monitor their own progress as one way predictions are presented. [kizilcec-lee introduction]

## Equations

$$\hat p_{t+1}=P\big(a_{t+1}=1\mid q_{t+1},(q_1,a_1),\dots,(q_t,a_t)\big)$$

$$h_t=\tanh\!\big(W_{hx}x_t+W_{hh}h_{t-1}+b_h\big),\qquad y_t=\sigma\!\big(W_{yh}h_t+b_y\big)$$

$$P(a_{t+1}=1)=\sigma\big(\beta_k+\gamma_k\,s_k+\rho_k\,f_k\big)$$

$$\text{precision}=\frac{TP}{TP+FP},\qquad\text{recall}=\frac{TP}{TP+FN},\qquad\text{false-positive rate}=\frac{FP}{FP+TN}$$

Symbols: $q_t$ exercise (or skill) at step $t$, $a_t\in\{0,1\}$ correctness; $x_t$ one-hot code of $(q_t,a_t)$, $h_t$ hidden state, $y_t$ vector of predicted probabilities (Piech Eqs. 1–2); $k$ the skill of the next item, $s_k$ and $f_k$ the student's earlier successes and failures on skill $k$ (a PFA-style model; this exact form is ours, used in the example); TP/FP/FN/TN confusion-matrix counts (Jayaprakash §3.3).

## Worked example (example.py, synthetic)

Part 1: 1,200 simulated students, 5 skills, 40 trials each with a random skill per trial; BKT-style learning plus a student ability that shifts guess and slip (so BKT is slightly misspecified). First 600 students train, last 600 test; the first trial of each test student is excluded. Test predictions 23,400; share correct 0.574.

Fitted BKT (grid search, L0, T, G, S): skill 0 (0.15, 0.05, 0.2, 0.1); skill 1 (0.15, 0.15, 0.2, 0.1); skill 2 (0.3, 0.15, 0.2, 0.1); skill 3 (0.15, 0.3, 0.2, 0.1); skill 4 (0.3, 0.15, 0.2, 0.1). (True values: L0 0.10/0.20/0.30/0.15/0.25; T 0.08/0.12/0.20/0.25/0.15; guess and slip vary with ability around 0.20 and 0.10.)

| model | pooled AUC | mean per-skill AUC |
|---|---|---|
| running accuracy | 0.735 | 0.726 |
| BKT per skill | 0.778 | 0.763 |
| logistic per skill | 0.769 | 0.755 |
| logistic + ability proxy | 0.771 | 0.758 |

Reading: BKT and the per-skill logistic model are within 0.01 AUC; both beat the running-accuracy baseline by about 0.03–0.04; averaging AUC per skill gives lower numbers than pooling (by 0.009–0.015), so the evaluation procedure must be stated. No neural network is trained.

Part 2: 4,000 simulated students, 30% in group B; failure rate set by a latent risk; features: quiz score and LMS logins. In group B logins are recorded lower and noisier (for example, more offline study), while the failure rate is about the same. Logistic regression trained on half, evaluated on the other 2,000; capacity: flag the top 10% (200 students).
- all: failure rate 0.140, flagged 0.100, precision 0.510, recall 0.366, false-alarm rate 0.057.
- group A (n = 1,414): failure rate 0.135, flagged 0.066, precision 0.591, recall 0.288, false-alarm rate 0.031.
- group B (n = 586): failure rate 0.150, flagged 0.183, precision 0.439, recall 0.534, false-alarm rate 0.120.

Reading: with similar failure rates, the measurement difference makes group B flagged almost three times as often, with about four times the false-alarm rate and lower precision. The script also prints "failing students 279; best possible recall at this capacity 0.717": with 200 slots, recall cannot exceed 200/279 ≈ 0.717 even for a perfect ranking.

## Exercises (with answers)

1. (Understanding) Why can the same predictions give different AUCs, and why did that matter for BKT vs DKT? — Pooled AUC ranks all test answers together; per-skill AUC averages skills, weighting a skill with few answers as much as a big one and removing the gain from knowing which skills are harder. Khajah et al. attribute 31.6% of the reported BKT–DKT gap to this choice; in the toy pooled AUCs are 0.009–0.015 higher.
2. (Hand calculation) 1,000 student-course records, 7% at risk. A model has recall 0.84 and false-positive rate 0.13. Compute precision; then repeat for a 30% at-risk rate. — 70 at risk: TP = 58.8, FP = 0.13 × 930 = 120.9, precision = 58.8/179.7 ≈ 0.33, matching Jayaprakash et al.'s "close to 33%". At 30%: TP = 252, FP = 0.13 × 700 = 91, precision ≈ 0.73. Precision depends on the base rate.
3. (Boundary/evidence) An early-warning programme raised the mean grade of flagged students and also their withdrawal rate. Can we say the programme "works"? — Not without qualification: Jayaprakash et al. found higher grades (≈ 71 vs 66) but also 25.6% vs 14.1% withdrawals; whether a withdrawal is good depends on timing and penalties, which they could not measure reliably. Treatment and control groups were defined differently (sections designated; controls chosen by risk level), so causal claims need care; see `randomized-experiments`.
4. (Transfer/method choice) A small course with 40 students per term wants next-answer predictions it can explain to teachers. BKT, a logistic per-skill model or DKT? — BKT or a logistic model: they have few, interpretable parameters, compete with DKT on public benchmarks once evaluated consistently (Khajah et al.), and Piech et al. themselves note that RNNs need large data and suit online platforms more than a small classroom. In the toy BKT and logistic differ by 0.009 AUC.
5. (Fairness) In the toy, group B's false-alarm rate is 0.120 versus 0.031 for group A at similar failure rates. Which fairness notion is violated, and what would you check first? — Separation (equal error rates). First check measurement: group B's login feature is recorded differently, so the model treats missing activity as risk (Kizilcec & Lee: bias enters at measurement). Report slices per group, and consider consequences of false flags (falsely flagged students may withdraw, Jayaprakash et al.). Equal flag rates (independence) or equal precision (sufficiency) would trade off against it.

## Chinese terminology

| English | Chinese |
|---|---|
| learning analytics | 学习分析 |
| educational data mining | 教育数据挖掘 |
| knowledge tracing | 知识追踪 |
| deep knowledge tracing (DKT) | 深度知识追踪 |
| Bayesian knowledge tracing (BKT) | 贝叶斯知识追踪 |
| performance factors analysis (PFA) | 表现因素分析 |
| at-risk prediction / early warning | 学业风险预测 / 早期预警 |
| dropout | 辍学（课程中退出） |
| learning management system (LMS) | 学习管理系统 |
| dashboard | 仪表盘 |
| intervention | 干预 |
| withdrawal | 退课 |
| AUC | 曲线下面积（AUC） |
| precision / recall / false-positive (false-alarm) rate | 精确率 / 召回率 / 误报率 |
| base rate | 基率 |
| capacity (fixed number of flags) | 容量（固定名额） |
| informed consent | 知情同意 |
| de-identification | 去标识化 |
| labelling | 贴标签 |
| fairness through unawareness | 无视敏感属性的公平 |
| independence / separation / sufficiency | 独立性 / 分离性 / 充分性 |
| slice analysis | 切片分析 |
| portability (of models) | 可移植性 |

## Pitfalls for the writer

- DKT's "25% gain" is Piech et al.'s framing relative to 0.69 on ASSISTments; Khajah et al. dispute the BKT baseline. Present both, attributed.
- Khajah et al. compare against DKT numbers from Piech et al. for ASSISTments and Synthetic, and against their own DKT on Statics and Spanish. Say so.
- Do not claim deep models "never" help; Khajah et al. say enhanced BKT matched DKT on average on four data sets, and DKT still beat BKT+FSA on ASSISTments (0.86 vs 0.83).
- Jayaprakash et al.'s groups were not individually randomised; do not call the grade difference a randomised causal effect. Their χ² report for fall alone has an odd p-value; do not quote it.
- Slade & Prinsloo was read as an author manuscript; cite section headings, not page numbers.
- Kizilcec & Lee is a 2021 arXiv version of a chapter then "forthcoming"; do not give a publication year for the book.
- Subgroup numbers in the example are synthetic and constructed to show a mechanism; say this next to the numbers. The seed (2019) was not tuned.
- No advice to individual students, teachers or schools; describe what sources found.

## Checker corrections (independent AI check, 2026-12-04)

- Khajah et al. section 3.3 cite 0.75 as the DKT AUC reported by Piech et al. on the synthetic data, while Piech et al. Table 1 lists 0.82 for Simulated-5. The article now states both figures and that neither paper explains the difference.
- Jayaprakash et al. section 4.4.3: withdrawal was 20.9% vs 13% in spring 2012 (not significant) and 25.6% vs 14.1% in fall 2012; the paper prints the same 25.6% vs 14.1% for the collapsed semesters. The article now attributes 25.6% vs 14.1% to fall 2012 and mentions the collapsed report and the spring figures.
- Kizilcec and Lee attribute the "slicing analysis" recommendation to Gardner et al.; the male-skewed training data finding is also a study they cite. The article now says so. The statement that the statistical criteria cannot all hold at once comes from their "Choosing a Measure" section; the citation anchor was moved there.
- Slade and Prinsloo's remark that few integrated attempts existed is in their introduction; the anchor now reads Introduction, Principles.
- Provenance: the Slade and Prinsloo author manuscript is hosted openly by the Commonwealth of Learning (live, not an archive); the Corbett and Anderson scan is a Wayback Machine capture of the authors' research-group site. Both pass the open-host test.
