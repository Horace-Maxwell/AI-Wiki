# evaluation-reporting — fact sheet (batch 018)

## Scope

**This article answers:** what an evaluation report must contain so a reader can trust and reuse the result. It is the capstone of the evaluation group: it lists the parts of a report and links the article that teaches each one, instead of re-explaining them. Parts: the claim and intended use; test-data provenance (what data, why chosen, preprocessing, contamination checks); metric definitions (which measure, why, thresholds); uncertainty (intervals over items, spread over seeds and splits); baselines and tuning budgets (expected validation performance vs budget, Dodge et al.); slices and disaggregated results; failure cases and instance-level results (Burnell et al.); compute and cost; limitations and out-of-scope uses. Reporting standards and checklists: Model Cards (Mitchell et al. 2019), the NeurIPS ML reproducibility checklist (Pineau et al. 2021), HELM's multi-metric, standardized reporting with released prompts and completions (Liang et al. 2022), Dodge et al.'s experimental results checklist, Burnell et al.'s granular reporting guidelines.

**Neighbouring topics (catalogue IDs):**
- Published, link (each teaches one part of the report): `benchmark-design`, `dataset-documentation`, `benchmark-contamination`, `data-leakage`, `slice-evaluation`, `calibration-metrics`, `confidence-intervals`, `bootstrap`, `hypothesis-testing`, `statistical-power`, `multiple-testing`, `cross-validation`, `hyperparameter-search`, `random-seeds`, `human-evaluation`, `llm-as-judge`, `inter-annotator-agreement`, `confusion-matrix`, `precision-recall`, `experiment-tracking`, `ai-cost-models`, `energy-efficiency`, `ml-testing`, `ml-monitoring`.
- Not yet published, inline code only: `effect-sizes`, `reproducibility`, `ablation-studies`, `out-of-distribution`, `stress-testing`, `model-cards`.

## Kind and level

`engineering`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `mitchell-model-cards-2019-scoped-017` (reuse, unchanged row) | arXiv:1810.03993v2 PDF via pdftotext, pp. 1–9 body: abstract, §1, §2, §3 stakeholders, §4 with Fig. 1 section list and §4.1–4.9 (Model Details; Intended Use incl. out-of-scope uses; Factors: groups, instrumentation, environment, relevant vs evaluation factors; Metrics: performance measures, decision thresholds, approaches to uncertainty and variability e.g. "average of 5 runs, 10-fold cross-validation", classification error types, score-based analyses, confidence intervals for disaggregated metrics; Evaluation Data: datasets, motivation, preprocessing, typical plus challenging evaluation sets, synthetic data; Training Data; Quantitative Analyses: disaggregated, unitary and intersectional, with confidence intervals; Ethical Considerations; Caveats and Recommendations), §5.1–5.2 (smiling classifier; Perspective TOXICITY v1 vs v5, card updated per release), start of §6. Fig. 2–3 charts not read. |
| `pineau-reproducibility-jmlr-2021-scoped-017` (reuse, unchanged row; same row as the `reproducibility` draft) | JMLR 22(164) PDF via pdftotext, pp. 1–14 body and appendix figure captions: §1 list of reasons results fail to reproduce (data, under-specified model/training, code, under-specified metrics, improper statistics, selective reporting and adaptive overfitting, over-claiming), §2 incl. Raff 2019 figures and the observation that statistical analysis is seldom conducted, §2.1 definitions, §2.5 checklists (minimal information, not exhaustive; influenced by Nature's checklist), §3 code policy, Table 1 (code at camera-ready 74.4% NeurIPS 2019), §4 challenge, §5 checklist v1.2 deployment and answers (97% clear description; 89% description of how experiments were run; 87% clear definition of measures vs 36% saying error bars not applicable), §5 34% of reviewers found answers useful, §6 discussion (no conclusive evidence yet of impact). Fig. 8 (the checklist itself) is an image and was not read item by item. |
| `helm-v1` (reuse, existing row, unchanged) | arXiv:2211.09110v1 PDF via pdftotext: abstract and §1 introduction through the start of §1.2 (pp. 1–9): taxonomy of scenarios and metrics and explicit statement of what is missing; 7 metrics (accuracy, calibration, robustness, fairness, bias, toxicity, efficiency) on 16 core scenarios, 98 of 112 (87.5%) pairs measured; 7 targeted evaluations over 26 scenarios; 30 models, 42 scenarios; coverage 17.9% → 96.0%; standardized conditions (same 5-shot prompts); prompting variation 30% to 80% for the same model–scenario pair (attributed in HELM to §8.2 and Zhao et al.); caveats (models may suit other prompts; compute differs; possible train–test contamination); release of all raw prompts and completions; 4 939 runs, ~12.2B tokens, $38,001 API cost, ~19,500 GPU hours. Rest of the 160+ page paper not read. |
| `dodge-show-your-work-2019-scoped-018` (new) | J. Dodge, S. Gururangan, D. Card, R. Schwartz, N. A. Smith, "Show Your Work: Improved Reporting of Experimental Results", EMNLP-IJCNLP 2019, arXiv:1909.03004v1 PDF via pdftotext; read the whole body (pp. 1–6) and Appendix A–B: abstract; Fig. 1 (LR better up to 10 hyperparameter assignments, CNN better for larger budgets; budget 16 to reach 0.395); §1; §2 (reproducibility as same conclusion; notation; search strategies, manual search least reproducible); §3 Eqs. 1–8 (expected maximum under random search; E[V1*] is the mean; E[Vn*] ≤ max, a lower bound; closed form has less error than the bootstrap); §3.3 variance; §4.2–4.4 case studies (SST; ELMo frozen vs fine-tuned depends on budget; SciTail budgets 2 to 20; SQuAD BiDAF ~18 GPU days, 55 trials); §5 Text Box 1 checklist; 50 random EMNLP 2018 papers: none reported all items, 74% best hyperparameters, ≤10% search bounds, number of trials or variance; comparisons with different budgets; §6 leaderboards should report validation performance; §7–8; Appendix A Table 1 percentages. |
| `burnell-rethink-reporting-2023-scoped-018` (new) | R. Burnell et al., "Rethink reporting of evaluation results in AI", *Science* 380(6641):136–138 (2023), doi 10.1126/science.adf6369. Read the author's accepted version (12 pages, "posted here by permission of the AAAS for personal use") hosted on co-author Melanie Mitchell's site, in full: abstract; aggregate metrics (face-classification example 90% overall vs 34.5% vs 0.8% error by subgroup; BIG-bench >200 tasks averaged equally; dependence on instance mix; research culture); instance-by-instance evaluation (only 4% of papers in top AI venues fully report evaluation results, citing Gundersen & Kjensmo 2018); guidelines box 1–4; moving beyond aggregate metrics (spatial reasoning "boundary" concept; Clever Hans; breast-cancer screening breakdown; cautions on slicing: multiple comparisons, a priori features); instance-level availability (incentives, identifiers, HELM released instance-level results). The *Science* typeset version was not read; page numbers 136–138 from the citation. |

Notes consulted for orientation only: none from the user's Obsidian vault.

Not read (not cited): the NeurIPS paper checklist web page for any year (the article describes only the 2019 v1.2 deployment as reported by Pineau et al.); the checklist figure itself; Gundersen & Kjensmo 2018; MINIMAR; Raji et al. 2020; HELM sections beyond §1.

## Key claims

1. Dodge et al. show that test-set scores alone are insufficient to decide which model is best and argue for reporting validation performance obtained during development. [dodge Abstract]
2. Dodge et al.'s expected validation performance: the expected best validation score after n random-search trials, estimated from the N ≥ n trials already run, needing no extra computation; reported as a curve over n. [dodge §1, §3]
3. Under random search the trial scores are i.i.d., so P(max ≤ v) = P(V ≤ v)^n, estimated with the empirical CDF (Eqs. 6–8); at n = 1 the expectation is the mean of the trials; for every n it is at most the observed maximum. [dodge §3.1]
4. Which model is best depends on the budget: on fine-grained SST, logistic regression has higher expected validation accuracy for budgets up to 10 hyperparameter assignments, the CNN for larger budgets. [dodge Fig. 1, §4.2]
5. Peters et al.'s conclusion (feature extraction preferable to fine-tuning ELMo) held in Dodge et al.'s setup only for budgets of roughly 6 hours to 1 day; fine-tuning won at about 10 days, GloVe under 2 hours. [dodge §4.3]
6. Matching BiDAF's reported SQuAD score required about 18 GPU days (55 trials) of random search in expectation; on SciTail the budgets needed to match reported numbers ranged from 2 to 20 trials. [dodge §4.4, Fig. 3–4]
7. Dodge et al.'s checklist: for all results — computing infrastructure, average runtime, split details, validation performance for each test result, link to code; for hyperparameter search — bounds, best configurations, number of trials, method of choosing values and the selection criterion, expected validation performance or mean and variance as a function of trials. [dodge §5 Text Box 1]
8. Of 50 random EMNLP 2018 papers, none reported all checklist items; 74% reported some best hyperparameters; 10% or fewer reported search bounds, number of trials or measures of central tendency and variation. [dodge §5, App. A Table 1]
9. If a model with a large budget beats one with a small budget, the gap may come from the model, the budget or both; if the small-budget model wins, more budget for it will not change the conclusion. [dodge §5 "Comparisons with different budgets"]
10. Dodge et al. recommend that leaderboards report validation performance for models evaluated on test sets. [dodge §6]
11. Model cards are short documents accompanying trained models that report benchmarked evaluation across conditions (groups, intersectional groups) and disclose intended use and evaluation procedures. [mitchell Abstract, §1]
12. Model card sections: Model Details, Intended Use (primary uses, users, out-of-scope uses), Factors, Metrics, Evaluation Data, Training Data, Quantitative Analyses, Ethical Considerations, Caveats and Recommendations; not exhaustive, may be tailored. [mitchell §4, Fig. 1]
13. Metrics section: what measures and why; decision thresholds and why; how uncertainty and variability are computed (e.g. standard deviation, confidence intervals; "average of 5 runs, 10-fold cross-validation"). [mitchell §4.4]
14. Evaluation data section: which datasets, why chosen, how preprocessed; evaluation sets should cover typical use and challenging cases. [mitchell §4.5]
15. Quantitative analyses should be disaggregated by chosen factors, unitary and intersectional, with confidence intervals when possible. [mitchell §4.7, §4.4.3]
16. Model cards should be updated with each new model release (Perspective TOXICITY v1 vs v5 example). [mitchell §5.2]
17. Pineau et al. list reasons ML results fail to reproduce, including under-specified metrics, improper statistics, selective reporting with adaptive overfitting and over-claiming. [pineau §1]
18. Reporting checklists give the minimal information a manuscript must include and are not necessarily exhaustive. [pineau §2.5]
19. NeurIPS 2019 required its ML reproducibility checklist v1.2 at submission and camera-ready; 87% of submissions said they clearly defined their measures, yet 36% judged error bars not applicable; 34% of reviewers found the answers useful; the organisers had no conclusive evidence yet of impact on quality. [pineau §5–6]
20. HELM measures 7 metrics (accuracy, calibration, robustness, fairness, bias, toxicity, efficiency) on each of 16 core scenarios where possible (98 of 112 pairs, 87.5%), so trade-offs are exposed and metrics beyond accuracy are not sidelined. [helm Abstract, §1.1]
21. HELM starts from a taxonomy of scenarios and metrics and states what it does not cover. [helm §1, §1.1]
22. Before HELM, models had on average been evaluated on 17.9% of its core scenarios; HELM raised this to 96.0% under standardized conditions (same prompts), and notes few-shot prompt details can swing accuracy from 30% to 80% for the same model and scenario. [helm Abstract, §1.1]
23. HELM states caveats (other prompts may suit models better; training compute differs; possible train–test contamination) and releases all raw prompts and completions; it reports its own cost (4 939 runs, $38,001 API, ~19,500 GPU hours). [helm §1.1–1.2, Abstract]
24. Burnell et al.: aggregate metrics hide where systems fail and depend on the instance mix; in a cited face-classification example, 90% overall accuracy coexisted with 34.5% error for darker-skinned females and 0.8% for lighter-skinned males. [burnell "Aggregate metrics"]
25. Equal-weight averaging over disparate tasks (BIG-bench, >200 tasks) implicitly treats every task as equally important; aggregation decisions should be explained. [burnell "Aggregate metrics", guideline 1]
26. Only 4% of papers in top AI venues fully report evaluation results (as cited by Burnell from Gundersen & Kjensmo 2018); Burnell et al. recommend releasing all instance-level results, per run and validation split when cross-validation or tuning is used, plus instance information and labels. [burnell "Instance-by-instance evaluation", guidelines 3–4]
27. Granular analyses carry their own risks: slicing into small pieces can produce artefacts; mitigations include many diverse instances, controlling for multiple comparisons and specifying features a priori. [burnell "Moving beyond aggregate metrics"]

## Equations

Dodge et al.'s expected maximum (Eq. 8; same in both languages):
$$\hat{\mathbb E}\left[V_n^{*}\mid n\right]=\sum_{v} v\left(\hat P(V\le v)^{n}-\hat P(V<v)^{n}\right)$$
V: validation score of one random-search trial; P̂: empirical CDF over the N trials run; n: budget in trials.

## Worked example (example.py; synthetic; < 1 s)

A. Two model families, 50 random-search trials each, validation set of 1000 items (scores are multiples of 0.001).
- linear: mean 0.800, best 0.826; deep: mean 0.772, best 0.845.
- E[max]: n=1 0.8004 vs 0.7718 (linear); 2 0.8085 vs 0.7948; 3 0.8126 vs 0.8060; 5 0.8170 vs 0.8176 (deep); 8 0.8202 vs 0.8258; 10 0.8215 vs 0.8290; 20 0.8244 vs 0.8370; 30 0.8254 vs 0.8404; 50 0.8259 vs 0.8431.
- Deep leads from n = 5. First n with E[max] ≥ 0.82: linear 8, deep 6. ≥ 0.83: linear not within 50, deep 11.
B. Report table. Test set 3000 items, 587 long inputs, 5 seeds per model; training hours = (50 trials + 5 seeds) × minutes per run / 60, synthetic.
- linear: mean acc 0.7953, sd over seeds 0.0053, 95% CI over items [0.7889, 0.8018], short 0.8038, long 0.7605, gap 0.0433, 0.46 h.
- deep: 0.8142, 0.0115, [0.8076, 0.8207], short 0.8409, long 0.7043, gap 0.1367, 11.00 h.
- deep minus linear: overall +0.0189, long inputs −0.0562. One-seed binomial SE on the long slice for deep: 0.0188.

Interpretation: a paper reporting only the best of 50 runs would say deep wins by about 0.02; with a 3-trial budget linear wins. The report table shows the overall gain hides a loss of 0.056 on long inputs and costs about 24 times the training hours. The CI over items uses each item's correctness averaged over the 5 seeds, then resamples items; the seed sd is reported separately. All costs are invented.

## Exercises (with answers)

1. (Understanding) Why report validation scores and the number of tuning trials, not only the best test score? Answer: the best score depends on budget; Dodge et al. found the leading model changes with budget, and leaderboards hide budgets. With the trial scores a reader can compute E[max] at any n ≤ N and compare at equal budget.
2. (Hand calculation) Four trials score 0.70, 0.72, 0.72, 0.80. Compute E[max] for n = 2. Answer: support 0.70, 0.72, 0.80 with CDF ≤: 0.25, 0.75, 1; <: 0, 0.25, 0.75. Weights: 0.70: 0.25² − 0 = 0.0625; 0.72: 0.75² − 0.25² = 0.5; 0.80: 1 − 0.75² = 0.4375. E = 0.04375 + 0.36 + 0.35 = 0.75375 ≈ 0.754.
3. (Boundary / evidence) A report gives "accuracy 0.814 ± 0.012" with no further detail. List what a reader cannot tell. Answer: whether ± is a seed SD, an item-based CI or a standard error; how many seeds or items; whether tuning was equal for baselines; what test data and preprocessing; slice results (in the toy the deep model loses 0.056 on long inputs); compute. Model cards ask how uncertainty was computed (Mitchell §4.4).
4. (Boundary) Model A (100 trials) beats model B (5 trials) by 1 point. What can you conclude? Answer: not that A is better: the gap may be due to the budget (Dodge §5). If B had won despite fewer trials, the conclusion would be safer. Report E[max] curves or equalize budgets.
5. (Transfer) You must publish an evaluation of an LLM-based classifier for a customer-support team. Draft the section headings of the report. Answer: claim and intended use, out-of-scope uses; test data provenance (source, dates, sampling, preprocessing, contamination check); metrics and thresholds with reasons; results with item CIs and seed spread, effect size vs baseline; baselines with equal tuning budgets and trial counts; slices (product line, language, length) with sample sizes; failure cases and released per-item outputs; compute and cost; limitations; version and date.

## Chinese terminology

evaluation report 评测报告; reporting standard 报告规范; checklist 清单; model card 模型卡; datasheet 数据表; provenance 来源; intended use 预期用途; out-of-scope use 适用范围之外的用途; metric definition 指标定义; decision threshold 决策阈值; uncertainty 不确定性; confidence interval 置信区间; seed 随机种子; baseline 基线; tuning budget 调参预算; hyperparameter search 超参数搜索; random search 随机搜索; expected validation performance 期望验证性能; expected maximum 期望最大值; empirical CDF 经验分布函数; slice 切片; disaggregated evaluation 分组评估（分解评估）; intersectional 交叉群体; failure case 失败案例; instance-level results 逐样本结果; aggregate metric 聚合指标; compute 计算量; leaderboard 排行榜; scenario 场景; multi-metric 多指标; contamination 污染.

## Pitfalls for the writer

- The checklist itself (Pineau Fig. 8) and later NeurIPS paper checklists were not read; describe only what Pineau et al.'s text says about the 2019 deployment.
- The 4% figure is Burnell citing Gundersen & Kjensmo; attribute it that way.
- The face-classification numbers are Burnell's description of Buolamwini & Gebru's study; attribute through Burnell.
- HELM's 30%–80% prompt swing is HELM citing its own §8.2 and Zhao et al.; §8.2 was not read.
- Dodge's E[max] assumes random search (i.i.d. trials); adaptive or manual search breaks the formula.
- The example's training hours, model names and slices are invented.
- Do not re-teach CIs, bootstrap, slice statistics, contamination or seeds: link the articles.

## Checker corrections (supersede the notes above)

- In the expected-maximum toy the lead changes at 5 trials (linear leads below 5).
- Burnell et al. read from the author's version (13 pages); not confirmed to be the accepted manuscript.
