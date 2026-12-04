# human-evaluation — fact sheet (batch 018)

## Scope

**This article answers:** how to design human judgments of model output so that the result means something: absolute ratings (Likert scales) versus pairwise preference versus ranking; defining criteria and rubrics; choosing and training raters; blinding and randomising presentation order; how many comparisons a win rate needs and how to put a confidence interval on it (including what to do with ties); how to turn many pairwise votes into a ranking with the Bradley–Terry model, and why online Elo ratings depend on vote order; and the documented problems of human evaluation in natural language generation (NLG): inconsistent criteria names, missing reporting, untrained raters judging surface features, order effects and fatigue. A synthetic example computes win-rate intervals and detection rates, compares Likert and pairwise designs under lenient and strict raters, and fits Bradley–Terry and Elo to the same simulated votes.

**Neighbouring topics (catalogue IDs):**
- Published, link: `inter-annotator-agreement` (kappa, alpha, chance correction: do not re-derive), `data-labeling` (guidelines, gold questions, redundancy, Dawid–Skene, crowd quality control: point there), `language-evaluation` (automatic metrics for generated text, reporting their settings), `generative-evaluation`, `model-evaluation`, `rlhf` and `reward-modeling` (Bradley–Terry as a training loss for preference models; here it is a ranking tool for evaluation), `confidence-intervals`, `bootstrap`, `hypothesis-testing`, `statistical-power`, `sampling-bias`.
- Same batch, link only when published: `llm-as-judge` (sibling in this pair: language models replacing the human rater). Later batch-018 topics, inline code only: `benchmark-contamination`, `effect-sizes`, `evaluation-reporting`.

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-04)

All PDFs downloaded with curl and converted with pdftotext; text read on screen.

| ID | What was read |
|---|---|
| `chiang-chatbot-arena-2024-scoped-018` (new) | W.-L. Chiang, L. Zheng, Y. Sheng, A. N. Angelopoulos, T. Li, D. Li, B. Zhu, H. Zhang, M. I. Jordan, J. E. Gonzalez, I. Stoica, "Chatbot Arena: An Open Platform for Evaluating LLMs by Human Preference", arXiv:2403.04132v1 (7 Mar 2024). Read in full: abstract, §1 introduction, §2 related work, §3 (3.1 interface, 3.2 data statistics, Table 1, Fig. 2), §4 from pairwise comparisons to rankings (Eqs. 1–3), §5 efficient approximate ranking (Eqs. 4–9, sandwich and bootstrap intervals), §5.1 anomalous users, §6 data analysis (6.1–6.3, Tables 2–4), §7 experiments (7.1 ranking, coverage, active sampling; 7.2 anomalous users), §8 discussion/limitations, §9 conclusion; Appendix A (interval simulation) and the opening of Appendix B (nonparametric BT). Not read: rest of App. B, App. C proof, App. D prompt examples. |
| `boubdir-elo-uncovered-2023-scoped-018` (new) | M. Boubdir, E. Kim, B. Ermis, S. Hooker, M. Fadaee, "Elo Uncovered: Robustness and Best Practices in Language Model Evaluation", arXiv:2311.17295v1 (29 Nov 2023). Read: abstract, §1, §2 (Eqs. 1–2), §3 axioms, §4 synthetic feedback, §5 (5.1 ordering, 5.2 K-factor, 5.3 transitivity, Table 1), §6 real human feedback (Table 2), §7 guidelines, §8 related work, §9 conclusion. Not read: appendices; figures seen only as captions in the text dump. |
| `vanderlee-best-practices-2019-scoped-018` (new) | C. van der Lee, A. Gatt, E. van Miltenburg, S. Wubben, E. Krahmer, "Best practices for the human evaluation of automatically generated text", INLG 2019, pp. 355–368 (ACL Anthology W19-8643). Read in full: §1–§5 including Tables 1–3. Not read: the reference list in detail, supplementary materials. (The 2021 Computer Speech & Language extension was not read.) |
| `clark-human-not-gold-2021-scoped-018` (new) | E. Clark, T. August, S. Serrano, N. Haduong, S. Gururangan, N. A. Smith, "All That's 'Human' Is Not Gold: Evaluating Human Evaluation of Generated Text", ACL-IJCNLP 2021, pp. 7282–7296. Read in full: abstract, §1–§7, Tables 1–3, footnotes, ethics statement. Not read: appendices A.1–A.6. |
| `howcroft-twenty-years-2020-scoped-018` (new) | D. M. Howcroft, A. Belz, M. Clinciu, D. Gkatzia, S. A. Hasan, S. Mahamood, S. Mille, E. van Miltenburg, S. Santhanam, V. Rieser, "Twenty Years of Confusion in Human Evaluation: NLG Needs Evaluation Sheets and Standardised Definitions", INLG 2020, pp. 169–182. Read: abstract, §1–§6, Tables 1–7. Not read: appendices A–E. |
| `zheng-llm-judge-2023-scoped-018` (new, shared with `llm-as-judge`) | L. Zheng, W.-L. Chiang, Y. Sheng, S. Zhuang, Z. Wu, Y. Zhuang, Z. Lin, Z. Li, D. Li, E. P. Xing, H. Zhang, J. E. Gonzalez, I. Stoica, "Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena", NeurIPS 2023 Datasets and Benchmarks, arXiv:2306.05685v4 (24 Dec 2023). For this topic used: §2.3 (Arena: anonymous battles, identities revealed after voting), §4.1 (58 expert labelers, mostly graduate students; agreement metric), §4.2 and Table 5 (human–human agreement 81% without ties), App. D.3 (agreement definition, three-voter example). Full reading list under `llm-as-judge`. |

Notes consulted for orientation only: none from the user's Obsidian vault.

Not read (not cited): Bradley & Terry (1952) original paper; Hunter (2004) MM algorithms (PDF not reachable); Elo (1978) book; van der Lee et al. 2021 (CSL); Novikova et al. 2018 (RankME); Belz & Reiter 2006; Ippolito et al. 2020; WMT Direct Assessment papers. Claims that come only from these via a source that cites them are attributed to the source I read ("van der Lee and colleagues summarise studies finding...").

## Key claims

1. Chatbot Arena collects votes on anonymous, randomized battles: a user asks a question, gets answers from two anonymous models, votes, and only then sees the model names. [chiang §1; §3.1] (Same design described in zheng §2.3.)
2. Arena chose pairwise comparison over absolute scores because, with many users, it is hard to set a consistent grading rubric across different people. [chiang §3.1]
3. Arena users can also vote "tie" or "both are bad", and can keep chatting until they identify a winner. [chiang §3.1]
4. As of January 2024 Arena had about 240K votes from over 90K users, over 50 models and more than 100 languages (77% English, 5% Chinese); Table 1 lists 243,329 conversations as of 2024-01-21. [chiang §1, §3.2, Table 1]
5. Arena filters conversations that mention model identities by keyword to keep anonymity, and samples model pairs non-uniformly, concentrating votes on pairs of similar strength because of higher uncertainty. [chiang §3.2]
6. Arena ranks models with Bradley–Terry (BT) coefficients: the probability that model m beats model m′ is a logistic function of the difference of their coefficients; coefficients are found by (reweighted) maximum likelihood, i.e. minimising binary cross-entropy; the model is invariant to adding a constant, so one coefficient is fixed. [chiang §4 Eqs. 2–3, §5 Eq. 7]
7. Earlier versions of the Arena interface reported Elo scores; the authors switched to BT coefficients because they are better for statistical estimation. [chiang §4]
8. Arena reports confidence intervals for BT coefficients; it compared the pivot bootstrap with "sandwich" robust standard errors and deployed the sandwich intervals for their smaller size in large samples; an approximate rank treats models as tied when intervals overlap, and a multiplicity correction makes intervals wider. [chiang §5, Fig. 5, App. A]
9. In simulation the uncorrected intervals' coverage centred around the nominal level, and intervals grew wider as more models were included. [chiang §7.1, Fig. 6]
10. Arena validated crowd votes by having experts (UC Berkeley graduate students) relabel 160 battles blindly, fact-checking with external resources; crowd–expert agreement was 72% to 83%, expert–expert agreement 79.4% and 89.8%; the disagreement between experts was mostly due to prompts without a ground-truth answer. [chiang §6.3, Table 3]
11. Arena's own stated limitation: its users are likely mostly LLM hobbyists and researchers, and prompts come from its chat interface, so the distribution may not reflect production use; it measures helpfulness, not safety. [chiang §8]
12. The Elo update: expected score E_A = 1/(1+10^((R_B−R_A)/400)); after a match R′_A = R_A + K(S_A − E_A); a 400-point gap means 10:1 odds; chess commonly uses K = 16 for experienced players and 32 for novices. [boubdir §2 Eqs. 1–2, §3.2]
13. Unlike chess players, LLMs have static abilities and their comparisons can be run in any order, so the order of matches can change final Elo scores and rankings. [boubdir §1, §3.2]
14. With win probabilities near 0.5, Elo ratings from a single sequence of 1000 games are unstable; averaging over at least 100 random permutations of the same games stabilises them; higher K makes single-sequence instability worse. [boubdir §5.1–5.2, §7]
15. Elo rankings are not guaranteed to be transitive, especially when models are close, and the authors warn against conclusions without comparison data for all model pairs. [boubdir §5.3, §6.2, §7]
16. In the 2018 INLG/ACL papers surveyed, the 5-point Likert scale was the most common rating instrument, with preference ratings a close second. [vanderlee §3.5, Table 2]
17. Reporting gaps in that survey: only 55% of papers gave the number of participants, 18% their demographics, 12.5% inter-annotator agreement, and 12.5% design details such as order, randomisation or counterbalancing; median of 4 annotators and 100 items. [vanderlee §3.3–3.4]
18. Van der Lee and colleagues summarise studies finding rankings more reliable and less prone to order effects than Likert scales, and recommend either multiple-item 7-point Likert scales or a (continuous) ranking task; ranking tasks grow in cost as more systems are compared, which pairwise rating algorithms (they name TrueSkill) can reduce. [vanderlee §4.3, Table 3]
19. They recommend separate, explicitly defined criteria rather than one overall quality judgment, reporting participant numbers and demographics, and reporting agreement with confidence intervals plus percentage agreement. [vanderlee §4.1–4.2, Table 3]
20. Within-subjects designs suffer order effects (fatigue, practice, carryover); remedies include a practice trial with very good and very bad examples, shorter tasks (which then need more participants), counterbalancing, or at least randomising the order; attention-check exclusions can bias the sample. [vanderlee §4.4]
21. They cite advice that studies with fewer than 50 participants are usually underpowered and 100 or more are often needed; difficult coding tasks need three or more annotators. [vanderlee §4.2]
22. Expert and general readers judge differently; for systems meant for the general public a larger reader-focused design is preferred. [vanderlee §4.2]
23. Statistical tests were reported by only 33% of papers; with several systems, multiple comparisons inflate false positives (Bonferroni α/m is one remedy); preregistration is recommended for confirmatory studies. [vanderlee §3.6, §4.5]
24. Clark and colleagues: untrained crowd evaluators distinguished GPT-3 text from human-written text at chance (49.9% overall; 780 evaluators, 3,900 judgments), while GPT-2 text was identified 57.9% of the time. [clark §2.3–2.4, Table 1]
25. Evaluators mostly cited form (spelling, grammar, style) rather than content, gave contradictory reasons, and agreed little (Krippendorff's α ≈ 0); three quick training methods raised accuracy to at most 55% and only the example-based training was significant overall, not consistently across domains. [clark §2.5, §3.2, Tables 2–3]
26. Clark and colleagues recommend training evaluators with examples, asking them why they decided, reporting instructions and training, and moving toward evaluations of usefulness rather than standalone intrinsic ratings. [clark §5]
27. Howcroft and colleagues annotated 165 INLG/ENLG papers (2000–2019) with human evaluations: 478 quality-criterion occurrences used 204 different names, which they reduced to 71 distinct criteria; just over half of papers gave no definition for any criterion; "fluency" mapped to 15 different underlying criteria. [howcroft abstract, §3.2.2, §4.2.2, Tables 4–5, Fig. 2]
28. Direct quality estimation (one output at a time) was the most common response form (207 evaluations), relative quality estimation next (72); instructions to evaluators were almost never reported. [howcroft §4.2.1, Table 3]
29. Questions that combine several criteria cause more variation in responses; Howcroft and colleagues recommend reporting the criterion name, definition, instrument and the exact instructions and prompts. [howcroft §4.2.3, §5, Table 7]
30. On MT-bench first-turn questions, agreement between two different expert humans was 81% on non-tie votes (setup S2, random baseline 50%); agreement is defined as the probability that two randomly chosen different judges agree on a randomly chosen question, which can understate agreement compared with a majority vote. [zheng §4.1–4.2, Table 5; App. D.3]

## Equations

Win rate with ties counted as half, and its normal-approximation 95% interval (W wins, T ties, n votes, s the sample standard deviation of the per-vote scores 1, ½, 0):

$$\hat w=\frac{W+\tfrac12T}{n},\qquad \hat w\pm1.96\,\frac{s}{\sqrt n}$$

Sample size so that the half-width is at most h when the win rate is near 0.5 (worst case p(1−p)=0.25), for decided votes:

$$n\ge\frac{1.96^2\times0.25}{h^2}$$

Bradley–Terry model and the fixed-point (Zermelo/MM-type) update used in the example; p_i > 0 strengths, W_i wins of i, n_ij games between i and j. Derivation: the log-likelihood is Σ_i W_i log p_i − Σ_{i<j} n_ij log(p_i+p_j); setting its derivative in p_i to zero gives W_i/p_i = Σ_j n_ij/(p_i+p_j), which rearranges to the update. Chiang's logistic form is the same model with ξ_i = log p_i.

$$P(i\text{ beats }j)=\frac{p_i}{p_i+p_j},\qquad p_i\leftarrow\frac{W_i}{\sum_{j\ne i}n_{ij}/(p_i+p_j)}$$

Mapping to the Elo scale: R_i = 1000 + 400 log10 p_i (so a 400-point gap means 10:1 odds).

Elo online update (Boubdir Eqs. 1–2), S_A ∈ {0, 1}:

$$E_A=\frac{1}{1+10^{(R_B-R_A)/400}},\qquad R_A'=R_A+K\,(S_A-E_A)$$

## Worked example (`example.py`, numpy only, seed 2018, under 1 s)

Synthetic throughout. Exact printed numbers:

1. **Win-rate intervals.** True outcome probabilities: A wins 0.44, tie 0.20, B wins 0.36, so win rate 0.540 with ties as half, 0.550 with ties dropped. 95% half-widths (ties half / dropped): n=50 0.123/0.154; 100 0.087/0.109; 200 0.062/0.077; 400 0.044/0.055; 800 0.031/0.039; 1600 0.022/0.027. Share of 1000 simulated studies whose interval excludes 0.5 (ties half / dropped): 0.103/0.113, 0.150/0.151, 0.252/0.252, 0.434/0.436, 0.733/0.734, 0.952/0.952. Decided votes needed for ±0.03 at 50%: 1068. Coverage of n=100 intervals over 2000 repeats: 0.946.
2. **Likert vs pairwise** (100 prompts, true gap 0.15, share of 2000 studies detecting the better system at one-sided z > 1.96): raters share one scale — Likert 0.466 (tied ratings 0.48), pairwise 0.406; lenient and strict raters, different rater per output — Likert 0.183 (ties 0.29), pairwise 0.424; lenient and strict raters, same rater rates both outputs — Likert 0.448 (ties 0.50), pairwise 0.416.
3. **Bradley–Terry vs Elo** (2000 votes, 5 systems, true Elo-scale strengths centred A 902, B 932, C 962, D 1062, E 1142): BT fit A 914, B 945, C 963, D 1045, E 1132 (47 iterations); shuffling vote order changes BT by 0.000000. Elo K=4 over 200 orders: means A 915, B 944, C 962, D 1046, E 1133, SD 13–14, ranking differs from BT in 0.28 of orders. Elo K=32: means A 914, B 944, C 957, D 1045, E 1139, SD 45–50, differs in 0.78 of orders. Bootstrap 95% intervals (200 resamples): B−A 3 to 56; C−B −13 to 46; E−D 54 to 121.

Reading: dropping ties raises the estimate and widens the interval, with almost the same detection rate. A 4-point win-rate edge needs about 1600 votes to be detected 95% of the time. Pairwise comparisons are robust to raters' private scales; Likert is as good or better when raters share a scale or one rater sees both outputs. BT is order-free; Elo's final numbers depend on order, more so with large K. C vs B is not separable at 2000 votes even though the true gap equals A vs B's.

## Exercises (with answers)

1. (Understanding) Why can pairwise preference detect a small difference that Likert ratings miss, and when does this advantage disappear? — A pairwise judgment is made by one rater on two outputs for the same prompt, so the rater's leniency and the prompt's difficulty affect both outputs equally and cancel. Likert ratings from different raters carry each rater's private scale; in the toy, detection fell from 0.466 to 0.183. The advantage disappears when raters share a scale or the same rater rates both outputs (0.448 vs 0.416 in the toy), and Likert also gives absolute levels that pairwise votes do not.
2. (Hand calculation) 120 pairwise votes: A wins 54, ties 24, B wins 42. Compute the win rate with ties as half and with ties dropped, and a 95% interval for the second. How many decided votes are needed for ±0.05 near 50%? — Ties as half: (54+12)/120 = 0.550. Ties dropped: 54/96 = 0.5625; half-width 1.96·sqrt(0.5625·0.4375/96) = 1.96·0.0506 = 0.099, so about 0.46 to 0.66, which includes 0.5. For ±0.05: 1.96²·0.25/0.05² = 384.2, so 385 decided votes.
3. (Counterexample) Two systems start at Elo 1000 with K=32. Votes: A beats B, then B beats A. Compute the final ratings, then reverse the order. — First vote: E=0.5, A 1016, B 984. Second: E_B = 1/(1+10^(32/400)) = 0.454; B gains 32·0.546 = 17.5 → B 1001.5, A 998.5. Reversed order: A ends at 1001.5, B at 998.5. Same votes, opposite ranking; Bradley–Terry gives both equal strength for one win each, regardless of order.
4. (Evidence judgment) A paper reports "humans rated our model 4.1 vs 3.8 on a 5-point fluency scale", with no rater count, no definition of fluency, no order randomisation and no interval. What can you conclude? — Very little. Howcroft and colleagues found "fluency" used for 15 different underlying criteria; van der Lee and colleagues found most papers omit participant numbers and design details. Without n and an interval the difference may be noise; without randomisation it may be an order effect; Clark and colleagues show untrained raters focus on surface form.
5. (Transfer / method choice) Plan a human evaluation comparing six chatbots for a customer-support use case. — Pairwise, blinded comparisons on prompts sampled from real support traffic; randomise left/right position and item order; define separate criteria (correctness, helpfulness, tone) with anchors and examples; train raters with worked examples and ask for a short reason; spread votes over all 15 pairs (more on close pairs); fit Bradley–Terry with bootstrap intervals and report ties as tied; report rater numbers, background, instructions, agreement (see `inter-annotator-agreement`), and treat close systems as tied when intervals overlap.

## Chinese terminology

| English | Chinese | note |
|---|---|---|
| human evaluation | 人工评测 | catalogue zh name |
| rater / evaluator / annotator | 评分者 / 评估者 / 标注者 | 标注者 used in 14 zh files |
| Likert scale | 李克特量表 | new in zh corpus |
| pairwise comparison / preference | 成对比较 / 成对偏好 | both used before |
| ranking | 排序 | |
| win rate | 胜率 | used in 7 files |
| tie | 平局 | used widely |
| rubric | 评分细则 | used once before |
| quality criterion | 质量标准 | |
| blinding | 盲评 / 匿名 | 盲评 used once |
| order randomization / counterbalancing | 顺序随机化 / 平衡设计 | |
| order effect, fatigue, practice effect | 顺序效应、疲劳效应、练习效应 | |
| confidence interval | 置信区间 | |
| Bradley–Terry model | Bradley–Terry 模型 | name kept in Latin |
| Elo rating | Elo 评分 | |
| K-factor | K 因子 | |
| transitivity | 传递性 | |
| intrinsic / extrinsic evaluation | 内在评测 / 外在评测 | |
| crowdworker | 众包工作者 | |
| inter-annotator agreement | 标注者间一致性 | matches published article |

## Pitfalls for the writer

- The 72–83% crowd–expert agreement is Arena's own check on 160 battles of two model pairs; do not generalise it to all crowd votes.
- Boubdir et al. study Elo on 1000 synthetic games and a small real dataset (Dolly/Flan); Arena itself now uses BT, not Elo. Do not say Chatbot Arena's current leaderboard is Elo-based (as of the paper it switched to BT).
- Van der Lee's Likert-vs-ranking statement summarises other studies; attribute it as "studies they review".
- Clark's chance-level result is for distinguishing GPT-3 from human text with untrained crowdworkers in 2021, not for rating quality in general.
- The example's Likert/pairwise detection rates depend on the chosen noise levels; it shows a mechanism, not a general ranking of methods.
- Do not re-explain kappa/alpha or crowd quality control; link `inter-annotator-agreement` and `data-labeling`.
