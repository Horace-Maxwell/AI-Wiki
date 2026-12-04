# llm-as-judge — fact sheet (batch 018)

## Scope

**This article answers:** what it means to use a language model as a judge of other models' outputs; the three common set-ups (pairwise comparison, single-answer grading, reference-guided grading) and their trade-offs; how judge–human agreement is measured and what the published numbers do and do not show; the documented biases (position, verbosity, self-enhancement / preference for LLM-written text, weak grading of maths and reasoning); mitigations (swapping positions and averaging or requiring agreement, evidence-first prompts with several samples, reference answers, few-shot examples, panels of judges, sending hard cases to humans) and their cost in judge calls; and when not to use a judge. A synthetic example uses a simulated judge with a configurable position bias, length bias and own-family bonus, compared with simulated humans.

**Neighbouring topics (catalogue IDs):**
- Published, link: `inter-annotator-agreement` (kappa and agreement statistics), `language-evaluation` (automatic metrics), `generative-evaluation`, `model-evaluation`, `chain-of-thought`, `prompt-engineering`, `rag-evaluation`, `agent-evaluation`, `reward-modeling`, `rlhf`, `constitutional-ai` (model feedback used for training), `text-summarization`.
- Same batch: `human-evaluation` (sibling: designing the human judgments a judge is meant to approximate; link if published by integration, otherwise inline code). Later batch-018 topics, inline code only: `benchmark-contamination`, `effect-sizes`, `evaluation-reporting`.

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-04)

All PDFs downloaded with curl from arXiv and converted with pdftotext; text read on screen.

| ID | What was read |
|---|---|
| `zheng-llm-judge-2023-scoped-018` (new, shared with `human-evaluation`) | L. Zheng, W.-L. Chiang, Y. Sheng, S. Zhuang, Z. Wu, Y. Zhuang, Z. Lin, Z. Li, D. Li, E. P. Xing, H. Zhang, J. E. Gonzalez, I. Stoica, "Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena", NeurIPS 2023 Datasets and Benchmarks Track, arXiv:2306.05685v4 (24 Dec 2023). Read in full: abstract, §1, §2 (2.1–2.3), §3 (3.1 types, 3.2 advantages, 3.3 limitations with Tables 2–4, 3.4 addressing limitations, 3.5 multi-turn judge), §4 (4.1 setup, 4.2 agreement with Tables 5–6 and Fig. 2, 4.3 win rates, Table 7), §5 (Table 8), §6 discussion, §7 conclusion; Appendix D.1 (Tables 9–11), D.2 (Table 12), D.3 (agreement calculation). Not read: Appendices A–C, E, F and the prompt figures. |
| `liu-geval-2023-scoped-018` (new) | Y. Liu, D. Iter, Y. Xu, S. Wang, R. Xu, C. Zhu, "G-Eval: NLG Evaluation using GPT-4 with Better Human Alignment", arXiv:2303.16634v3 (23 May 2023). Read in full: abstract, §1, §2 (prompt, auto chain-of-thought, scoring function Eq. 1), §3 (implementation, benchmarks, baselines, results; Tables 1–3), §4 analysis (preference for LLM output, Fig. 2; effect of CoT, probability normalisation, model size), §5 related work, §6 conclusion. Not read: appendix prompts. |
| `wang-fair-evaluators-2023-scoped-018` (new) | P. Wang, L. Li, L. Chen, Z. Cai, D. Zhu, B. Lin, Y. Cao, Q. Liu, T. Liu, Z. Sui, "Large Language Models are not Fair Evaluators", arXiv:2305.17926v2 (30 Aug 2023). Read in full: abstract, §1, §2 (template Table 1, Table 2, conflict rate Eq. 1, Fig. 2), §3 (MEC with Table 3, BPC Eq. 2, HITLC and BPDE Eqs. 3–5), §4 (human annotation, setup, Table 4), §5 (ablations Fig. 4, BPDE Fig. 5, comparing template Table 5, fine-grained Fig. 6), §6, §7. Not read: appendices (if any) and reference list. |
| `chiang-chatbot-arena-2024-scoped-018` (new, shared with `human-evaluation`) | Chatbot Arena paper, arXiv:2403.04132v1. For this topic used: §6.2 (GPT-4-Turbo as pairwise judge on topic clusters, Table 2), §6.3 and Table 3 (GPT-4 judge vs experts 76.3%–81.0%, vs crowd 75.6%, on two model pairs), Fig. 4 (Arena Bench and MT-Bench both use GPT-4 as judge). Full reading list under `human-evaluation`. |

Notes consulted for orientation only: none from the user's Obsidian vault.

Not read (not cited): Dubois et al. AlpacaEval and length-controlled win rates; Panickssery et al. on self-recognition; Kocmi & Federmann on GPT for MT evaluation; Chiang & Lee 2023; Fu et al. GPTScore; any judge-model fine-tuning papers (JudgeLM, Prometheus); Zheng App. F (fine-tuned Vicuna judge). These stay out of the article.

## Key claims

1. Zheng and colleagues call the approach of using strong LLMs (such as GPT-4) as surrogates for human raters "LLM-as-a-judge"; motivation: human evaluation is the gold standard but slow and costly, and open-ended questions lack reference answers, so rule-based or overlap metrics (ROUGE, BLEU) do not work. [zheng §1, §3]
2. Three variants: pairwise comparison (question plus two answers; pick one or tie), single-answer grading (assign a score to one answer), and reference-guided grading (provide a reference solution, e.g. for maths). [zheng §3.1]
3. Trade-offs: pairwise comparisons grow quadratically with the number of models; single-answer grading may miss subtle differences and its absolute scores may fluctuate more than pairwise results if the judge model changes. [zheng §3.1]
4. Claimed advantages: scalability (less human involvement, fast iteration) and explainability (judges give explanations as well as scores). [zheng §3.2]
5. Position bias: judges favour a position. With two near-identical GPT-3.5 answers to each MT-bench first-turn question, consistency after swapping was 65.0% for GPT-4, 46.2% for GPT-3.5 and 23.8% for Claude-v1 (default prompt); most judges favoured the first position; Claude-v1 also showed a name bias favouring "Assistant A". [zheng §3.3, Table 2]
6. Position bias is larger on open-ended categories (writing 42% consistent, humanities 36%) than on maths and coding (86%), and nearly vanishes when models differ a lot (GPT-3.5 vs LLaMA-13B 98.8% consistent vs 67.5% for GPT-3.5 vs Claude-V1). [zheng App. D.1, Tables 10–11]
7. Verbosity bias: in a "repetitive list" attack (23 answers whose list was rephrased and prepended, adding no information), the judge preferred the padded answer in 91.3% of cases for Claude-v1 and GPT-3.5, 8.7% for GPT-4. [zheng §3.3, Table 3]
8. Self-enhancement bias: GPT-4 favoured itself with about a 10% higher win rate and Claude-v1 about 25% compared with humans, but they also favoured other models and GPT-3.5 did not favour itself; the authors say their data cannot determine whether there is a self-enhancement bias. [zheng §3.3, Fig. 3(b)]
9. Judges can grade maths and reasoning badly even on problems they can solve when asked separately, being misled by the answers shown; on 10 maths questions (both orders, 20 judgments) GPT-4's failure count fell from 14/20 (default) to 6/20 with chain-of-thought and 3/20 with a reference answer generated by the judge first. [zheng §3.3–3.4, Table 4]
10. Mitigations studied: swapping positions (conservative: declare a win only if preferred in both orders, else tie; aggressive: random positions at scale), few-shot examples (GPT-4 consistency 65.0% → 77.5%, but prompts 4× more expensive and possibly new biases), chain-of-thought and reference-guided judges. [zheng §3.4, Table 12]
11. Agreement on MT-bench first-turn questions: GPT-4 pairwise vs expert humans 85% on non-tie votes (setup S2), higher than human–human 81%; with ties and inconsistent votes counted as ties (S1) 66% vs 63%. (Second turn: 85% vs 82% in S2, 66% vs 67% in S1.) Agreement is the probability that two randomly chosen judges of the two types agree on a random question. [zheng §4.1–4.2, Table 5, App. D.3]
12. When GPT-4 disagreed with a human, humans found GPT-4's judgment reasonable in 75% of cases and changed their choice in 34%. [zheng §4.2]
13. Judge–human agreement rises with the performance gap between the two models, from about 70% to nearly 100%. [zheng §4.2, Fig. 2]
14. Single-answer GPT-4 grading matched pairwise GPT-4 and humans well and is more scalable, though it sometimes performs slightly worse and gives more ties. [zheng §4.2]
15. Zheng's stated limitations: the study emphasises helpfulness, largely neglects safety, and merges dimensions such as accuracy, relevance and creativity into one score. [zheng §6]
16. Wang and colleagues: changing the order of two candidate responses can reverse the judge's verdict even when the prompt tells it to ignore order; with ChatGPT as judge, Vicuna-13B could beat ChatGPT on 66 of 80 queries depending on placement. [wang abstract, §1, Fig. 1]
17. Conflict rate (share of examples whose verdict changes when the two responses are swapped): GPT-4 46.3% (Vicuna-13B vs ChatGPT) and 5.0% (Vicuna-13B vs Alpaca-13B); ChatGPT 82.5% and 52.5%. GPT-4 tended to favour the first position, ChatGPT the second. Conflicts are more common when the score gap is small. [wang §2.2, Table 2, Fig. 2, Eq. 1]
18. Calibration strategies: Multiple Evidence Calibration (generate evaluation evidence before the score, sample k times), Balanced Position Calibration (score in both orders and average the 2k scores), Human-in-the-Loop Calibration (send the examples with the highest balanced position diversity entropy to humans). [wang §3, Eqs. 2–4]
19. On 80 Vicuna-benchmark questions annotated by three authors, accuracy against the human majority rose for GPT-4 from 52.7% (vanilla) to 62.5% with MEC(k=3)+BPC(k=3), and to 73.8% when the top 20% most uncertain items went to humans; ChatGPT from 44.4% to 58.7% and 71.3%. Individual human annotators averaged 71.7% (kappa 0.54). Estimated cost for GPT-4: $2.00 vanilla, $6.38 with MEC+BPC, $23.1 with HITLC; humans $30 each. [wang §4.1–4.3, Table 4, footnote 1]
20. MEC(k=3)+BPC(k=3) outperformed MEC(k=6) with the same number of samples, showing that balancing positions matters beyond extra samples. [wang §4.3]
21. Low (0.2) and high (1.4) sampling temperatures both hurt MEC; k=3 was a good trade-off between accuracy and cost. [wang §5.1, Fig. 4]
22. G-Eval: give the LLM a task introduction and criteria, let it generate evaluation steps (auto chain-of-thought), then fill in a score form; the final score is the probability-weighted sum of possible scores. [geval §2, Eq. 1]
23. Direct integer scores have low variance (one score such as 3 dominates) and many ties; probability weighting gives finer, continuous scores. For GPT-4, which did not return token probabilities, the authors sampled 20 times (n=20, temperature 1) to estimate them. [geval §2, §3.1]
24. G-Eval-4 reached an average summary-level Spearman correlation of 0.514 with human judgments on SummEval, above previous evaluators; chain-of-thought helped on all SummEval dimensions. [geval abstract, §3.4, Table 1, §4]
25. G-Eval-4 always gave higher scores to GPT-3.5 summaries than to human-written ones, even where human judges preferred the human summaries; the original annotators' agreement on such pairs was very low (Krippendorff's α 0.07). The authors warn this could cause self-reinforcement if the evaluator score is used as a training reward. [geval §1 contribution 4, §4, Fig. 2]
26. Chatbot Arena used GPT-4 as a pairwise judge alongside crowd and expert raters: GPT-4–expert agreement 76.3%–81.0% and GPT-4–crowd 75.6% on two model pairs; Arena Bench and MT-Bench scores in its Fig. 4 are both GPT-4-judged. [chiang §6.2–6.3, Table 3, Fig. 4]

## Equations

G-Eval probability-weighted score (geval Eq. 1), S = {s_1, …, s_n} the allowed scores, p(s_i) the judge's probability of score s_i:

$$\text{score}=\sum_{i=1}^{n}p(s_i)\,s_i$$

Conflict rate (wang Eq. 1, written with verdicts recoded to refer to the same answer): v_i^{AB} verdict with A shown first, v_i^{BA} with B shown first, N items:

$$\mathrm{CR}=\frac1N\sum_{i=1}^{N}\mathbf 1\!\left[v_i^{AB}\neq v_i^{BA}\right]$$

Balanced position calibration (wang Eq. 2): S_R^i the score of response R in the first position on sample i, S′_R^i in the second position, k samples per order:

$$CS_R=\frac{1}{2k}\sum_{i=1}^{k}\left(S_R^{i}+S_R^{\prime\,i}\right)$$

Simulated judge in the example (our notation): first answer f, second s, quality q, standardized length ℓ, own-family indicator o, length weight β, self bonus γ, position bias b, noise ε ~ N(0, 0.5²); verdict "first" if d > 0.3, "second" if d < −0.3, else tie. Averaging the two orders cancels b exactly:

$$d=(q_f+\beta\ell_f+\gamma o_f)-(q_s+\beta\ell_s+\gamma o_s)+b+\varepsilon,\qquad \bar d=\tfrac12\left(d_{AB}-d_{BA}\right)$$

## Worked example (`example.py`, numpy only, seed 1802, well under 1 s)

Synthetic: 2000 pairs from four models (skills J 0.3, M1 0.3, M2 0.0, M3 −0.3; J shares the judge's family); true quality = skill + N(0,1); length independent of quality; humans prefer the answer with higher quality + N(0, 0.8²) noise; judge defaults b = 0.6, β = 0.4, γ = 0.3, margin 0.3. Exact printed numbers:

1. **Position bias:** consistent across orders 0.586; prefers first slot both times 0.172; second both times 0.000. Win rate of answer 0 (ties half): shown first 0.647, shown second 0.361; humans 0.509.
2. **Agreement with simulated human 1 on decided items** (human 1 vs human 2: 0.777): answer 0 always first — agreement 0.787, decided 0.876, 1 call; random order — 0.785, 0.873, 1 call; swap, win only if both orders agree — 0.885, 0.573, 2 calls; swap, average score gaps — 0.822, 0.844, 2 calls. By true gap |q0−q1| (<0.5, 0.5–1, 1–2, >2): order conflict rate 0.711, 0.529, 0.252, 0.040; agreement of averaged swap 0.545, 0.751, 0.955, 1.000.
3. **Padding attack** (500 answers, +1.5 SD length, −0.1 quality, swap-averaged judge): humans prefer padded copy 0.420; judge with length weight 0.0 → 0.148, 0.2 → 0.374, 0.4 → 0.712, 0.8 → 0.980.
4. **Self-preference** (997 comparisons involving J, ties half): humans 0.572; judge from J's family 0.656; judge from another family 0.572; panel of 3 (own + 2 others, scores averaged) 0.603.
5. **Single-answer grading** (200 answers, 1–5): distinct scores integer 5, weighted 200; most common integer score covers 0.470 of answers; Spearman with true quality integer 0.855, weighted 0.923.
6. **Calls for 80 prompts:** 6 models — single 480, all pairs once 1200, both orders 2400, both orders × 3 samples 7200; 12 models — 960, 5280, 10560, 31680; 24 models — 1920, 22080, 44160, 132480.

Reading: position bias barely changes aggregate agreement when slots are random, but it moves a fixed-slot model's win rate by ±14 points; the conservative swap buys agreement by abstaining on 43% of items; averaging keeps most items and cancels the position term; agreement is near chance on close pairs; a length weight turns padding into wins; a same-family judge inflates its family by 8 points and a panel halves that. The judge's agreement level relative to human–human agreement is set by the noise levels we chose, so it says nothing about real judges.

## Exercises (with answers)

1. (Understanding) Why does "win only if both orders agree" raise agreement with humans but reduce the number of decided items? — It turns every order-dependent verdict into a tie. Those are mostly close pairs, where any judge is near chance; removing them leaves easy pairs. In the toy, agreement rose from 0.787 to 0.885 while the share decided fell from 0.876 to 0.573.
2. (Hand calculation) A judge's probabilities for scores 1–5 are 0.05, 0.15, 0.40, 0.30, 0.10. What is the G-Eval score, and what integer would argmax give? Then: how many judge calls to compare 10 models on 80 prompts, all pairs, both orders? — 0.05+0.30+1.20+1.20+0.50 = 3.25; argmax gives 3. Pairs 10·9/2 = 45; 45·80·2 = 7200 calls (single grading: 800).
3. (Counterexample) A team reports 85% judge–human agreement and concludes the judge can rank two nearly equal chatbots. What is wrong? — Agreement is an average over pairs; it is high on pairs with large gaps and near chance on close ones (Zheng Fig. 2; toy 0.545 for gaps below 0.5). Position bias is also strongest on close pairs (Wang Fig. 2; Zheng Table 11). Close comparisons need swapped orders, many items and intervals, or humans.
4. (Evidence judgment) Zheng et al. report GPT-4 favouring itself by about 10 points of win rate. Does this prove self-enhancement bias? — No. The authors themselves say their data cannot determine it: the differences are small, GPT-4 also favoured other models, GPT-3.5 did not favour itself, and a controlled study is hard because rephrasing an answer in another model's style changes its quality. G-Eval's preference for GPT-3.5 summaries is a related but different observation (LLM-written vs human-written text).
5. (Transfer / when not to use) For which of these would you avoid an LLM judge as the only evaluator: (a) ranking prompt variants for an internal FAQ bot; (b) choosing between two medical-advice models; (c) a reward signal for training the judge's own model family; (d) grading arithmetic answers that have a reference? — (b): safety-critical and needs domain experts; Zheng notes the judge work largely ignores safety. (c): G-Eval warns of self-reinforcement, and self-preference cannot be ruled out. (a) is a reasonable use with swaps and spot checks. (d) is better served by exact checking against the reference; if a judge is used, give it the reference (Zheng Table 4).

## Chinese terminology

| English | Chinese | note |
|---|---|---|
| LLM-as-a-judge | 语言模型评委（LLM-as-a-judge） | catalogue zh name 语言模型评委 |
| judge model | 评委模型 | |
| pairwise comparison | 成对比较 | |
| single-answer grading | 单答案打分 | |
| reference-guided grading | 参考答案引导打分 | |
| position bias | 位置偏差 | used in zh corpus |
| verbosity bias | 冗长偏差 | |
| self-enhancement bias / self-preference | 自我增强偏差 / 自我偏好 | |
| conflict rate | 冲突率 | |
| consistency | 一致性（交换后结论不变的比例） | |
| agreement | 一致率 | used in zh corpus |
| calibration | 校准 | |
| evidence-first prompt | 先给证据再打分的提示 | |
| chain-of-thought | 思维链 | matches published article |
| probability-weighted score | 概率加权分数 | |
| panel of judges | 评委组 | |
| human-in-the-loop | 人在回路 | |
| Spearman correlation | 斯皮尔曼相关系数 | |

## Pitfalls for the writer

- "Over 80% agreement, same as human–human" is Zheng's finding for GPT-4 on non-tie votes from MT-bench and Arena samples in 2023; it does not transfer to other judges, tasks or later models without re-checking.
- The 91.3% / 8.7% verbosity numbers come from 23 answers; say so.
- Self-enhancement: Zheng explicitly cannot confirm it; G-Eval's finding concerns LLM-written vs human-written summaries. Do not merge them into "proven self-preference".
- Wang's accuracies are against a majority of three authors on 80 questions; costs are their 2023 API estimates.
- The example's judge is a formula; its agreement levels are consequences of chosen noise, not evidence about real judges.
- Do not describe any vendor products, prices or post-2023 judge models.
