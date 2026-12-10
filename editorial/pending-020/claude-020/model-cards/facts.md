# model-cards — fact sheet (batch 020, research only; prose to be written by Gemini from this file)

## Proposed metadata

- **Title (en):** Model cards: documenting what a trained model is for and how well it works
- **Title (zh):** 模型卡：记录训练好的模型用于什么、效果如何
- **Description (en):** A model card is a short document released with a trained model. Learn the sections Mitchell and colleagues proposed in 2019, why results should be broken down by group and condition with confidence intervals, what a study of 32,111 Hugging Face model cards found about which sections people actually fill in, how system cards extend the idea, and why a card is only as good as its author's honesty.
- **Description (zh):** 模型卡是随训练好的模型一起发布的一份简短文档。本文介绍 Mitchell 等人2019年提出的各个部分，为什么要按群体和条件拆分报告结果并给出置信区间，一项对32,111张 Hugging Face 模型卡的研究发现人们实际填写了哪些部分，系统卡如何扩展这一想法，以及为什么一张卡的可信程度取决于作者是否诚实。
- **Kind:** `engineering` (same as the published `dataset-documentation`). **Level:** `intermediate`.
- **Governance-adjacent topic.** Describe only what the read sources state, attributed and dated. No legal or compliance advice. Nothing after 2026-09-04. Claims about named companies or platforms only as a read source states them.

## Scope

**This article answers:** the model card as a documentation artifact. (1) What Mitchell et al. (2019) proposed: the nine sections and their prompts, and their emphasis on disaggregated and intersectional results with uncertainty. (2) How model cards are used in practice: Liang et al.'s analysis of 32,111 Hugging Face model cards (which sections are filled, how long they are, what they talk about, and a small intervention study on downloads), and the Hugging Face Hub documentation of the card format (Markdown README with YAML metadata). (3) System cards, only in outline, as Liang et al. describe them. (4) Model cards as audit artifacts (Raji et al. 2020). (5) Limits: incomplete fields, self-reporting, no standardisation, aggregate-only metrics, cards going stale.

**Neighbouring topics (do not duplicate; link):**
- Published, link: [Dataset documentation](/en/wiki/dataset-documentation/) — owns datasheets, data statements, Data Cards and the dataset side; it already cites Mitchell §4.5–4.6 for the evaluation/training-data sections. Here mention the dataset link in one or two sentences and send readers there.
- Published, link: [Reporting evaluations](/en/wiki/evaluation-reporting/) — owns reporting standards, HELM, NeurIPS checklist; its checklist table already points to `model-cards`. Do not restate HELM or the checklist.
- Published, link: [Model registries](/en/wiki/model-registry/) — already has a short "model cards as version metadata" subsection (Mitchell §4.1, §4.2, §4.7, §5.2, §6). Do not repeat its version-tracking angle; link once.
- Published, link: [Slice evaluation](/en/wiki/slice-evaluation/) (how to compute slice metrics and correct for many slices), [Confidence intervals](/en/wiki/confidence-intervals/) (the Wilson interval itself), [Fairness definitions](/en/wiki/fairness-definitions/) (equal opportunity / equalized odds), [Dataset bias](/en/wiki/dataset-bias/) (Gender Shades numbers), [Responsible AI](/en/wiki/responsible-ai/) and [AI risk management](/en/wiki/ai-risk-management/) (SMACTR internal audit, NIST AI RMF).
- Batch-020 siblings, inline code only: `ai-audits` (audits as an outside check on what cards claim), `ai-accountability`, `ai-environment` (reporting energy and emissions), `eu-ai-act`.

## Sources actually read (fetched 2026-12-05 with plain curl; PDFs read as pdftotext output)

| ID | Full reference and URL | What was read |
|---|---|---|
| `mitchell-model-cards-2019-scoped-017` (existing row, reused unchanged) | M. Mitchell, S. Wu, A. Zaldivar, P. Barnes, L. Vasserman, B. Hutchinson, E. Spitzer, I. D. Raji, T. Gebru, "Model Cards for Model Reporting", FAT* '19 (Atlanta, 29–31 Jan 2019), arXiv:1810.03993v2 (14 Jan 2019). https://arxiv.org/pdf/1810.03993v2 | Whole body re-read for this topic: abstract, §§1–3, §4 with Fig. 1 and §§4.1–4.9 (incl. 4.3.1–4.3.4, 4.4.1–4.4.3), §§5.1–5.2, card text of Figs. 2–3, §6. Chart values in Figs. 2–3 are images and were not read. |
| `liang-model-cards-32k-2024-scoped-020` (new) | W. Liang, N. Rajani, X. Yang, E. Ozoani, E. Wu, Y. Chen, D. S. Smith, J. Zou, "What's documented in AI? Systematic Analysis of 32K AI Model Cards", arXiv:2402.05160v1 (7 Feb 2024; the only arXiv version). https://arxiv.org/abs/2402.05160v1 | Whole paper text: abstract, Introduction, Results (data overview; completeness of sections; content of Limitations, Uses, Evaluation, Training; intervention study with eq. 1), Discussion, Materials and Methods (documentation frameworks incl. the system-cards sentence; accessing and parsing; topic modelling; code availability), captions of Figs. 1–4, Table 1 resource list, captions of Fig. S1 and Tables S1–S2. Figure bar values not read (images). |
| `hf-hub-model-cards-doc-scoped-020` (new) | Hugging Face, "Model Cards" (Hub documentation page `docs/hub/model-cards.md`), huggingface/hub-docs repository at commit 710730c8e01e9cadab9178d77e6aa930396c7b58 (committed 2026-04-08). https://github.com/huggingface/hub-docs/blob/710730c8e01e9cadab9178d77e6aa930396c7b58/docs/hub/model-cards.md | Whole file (340 lines) read: "What are Model Cards?", "Model card metadata" (adding metadata; library, base model, new version, datasets, buckets, pipeline_tag, license, Evaluation Results, CO2 Emissions, linking a paper), "Model Card text", FAQ. Not read: the linked Annotated Model Card page, the template file, the metadata specification `modelcard.md`, the eval-results and CO2 pages. |
| `raji-internal-audit-2020-scoped-019` (existing row, reused unchanged) | I. D. Raji et al., "Closing the AI Accountability Gap: Defining an End-to-End Framework for Internal Algorithmic Auditing", FAT* '20, arXiv:2001.00973v1. https://arxiv.org/abs/2001.00973 | For this topic re-read §2.4 (internal vs external audit) and §4.4 Artifact Collection incl. §4.4.2 "Artifacts: Datasheets and Model Cards" and the smile-detector example paragraph; §5 limitations. |

Not read and not cited: the published Nature Machine Intelligence version of Liang et al. (if any; only arXiv v1 was read); any system card itself (e.g. vendors' system cards); FactSheets (Arnold et al.) beyond Mitchell's and Liang's mentions; the TensorFlow Model Card Toolkit, the US Census Bureau generator and other Table 1 tools (named only as Liang et al. list them); Hugging Face's internal user study (ref. 33 of Liang, known only through Liang's sentence); EU AI Act technical documentation requirements (belongs to `eu-ai-act`).

## Key claims (each with locator)

### What a model card is (Mitchell et al. 2019)
1. Mitchell et al. propose that released trained models be accompanied by short (one to two page) documents called model cards, which report benchmarked evaluation in a variety of conditions, such as across cultural, demographic or phenotypic groups and intersectional groups relevant to the intended application, and disclose intended use and evaluation details. [mitchell Abstract; §1]
2. Motivation: at the time there were no standardized documentation procedures for trained models' performance characteristics; systematic biases in commercial models (face detection, toxicity, criminal justice, etc.) were exposed only after deployment, when affected users reported them. [mitchell §1]
3. Model cards are presented as complements to "Datasheets for Datasets" and similar data documentation: datasheets cover the data, model cards cover the trained model; each card could be accompanied by datasheets, nutrition labels, data statements or factsheets for its datasets. [mitchell §1] (Link dataset-documentation.)
4. Intended readers listed by the authors include ML practitioners, model developers, software developers, policymakers, organizations deciding on adoption, ML-knowledgeable individuals, and impacted individuals who may use the card "to pursue remedies". [mitchell §3]
5. The nine suggested sections (Fig. 1): Model Details; Intended Use; Factors; Metrics; Evaluation Data; Training Data; Quantitative Analyses; Ethical Considerations; Caveats and Recommendations. The authors say the list is not complete or exhaustive and may be tailored to model, context and stakeholders. [mitchell §4, Fig. 1]
6. Model Details prompts: developer, date, version, type, training algorithms/parameters/fairness constraints, paper, citation, license, contact. The section is not a requirement to reveal private information or proprietary training techniques. [mitchell §4.1]
7. Intended Use: primary intended uses, primary intended users, and out-of-scope uses — the latter inspired by warning labels on food and toys. [mitchell §4.2]
8. Factors: groups, instrumentation (e.g., camera hardware), environment (e.g., lighting, humidity); prompts "relevant factors" and "evaluation factors", and why they differ if they do (e.g., no skin-type-annotated evaluation set available). [mitchell §4.3, §4.3.4]
9. Metrics: which performance measures and why; decision thresholds and why (ideally a threshold slider in a digital card); approaches to uncertainty and variability (e.g., standard deviation, confidence intervals; how approximated, e.g., average of 5 runs, 10-fold cross-validation). [mitchell §4.4]
10. For classifiers they list false positive, false negative, false discovery and false omission rates, recommend listing all values and saying which were prioritized; equal FNR across groups corresponds to equality of opportunity, equal FNR and FPR to equalized odds. [mitchell §4.4.1] (Link fairness-definitions.)
11. Disaggregating by many factors makes confidence intervals especially important. [mitchell §4.4.3]
12. Evaluation data should be representative of typical use and also of challenging cases; synthetic data may cover populations otherwise unevaluated. Training data may be proprietary; then give at least basic distributions over groups. [mitchell §4.5, §4.6]
13. Quantitative Analyses should be disaggregated by the chosen factors, with confidence intervals when possible: unitary results (each factor) and intersectional results (combinations). [mitchell §4.7]
14. Ethical Considerations prompts: sensitive data, human life, mitigations, risks and harms (recipients, likelihood, magnitude — or note they remain unknown), fraught use cases. Caveats and Recommendations: further testing needed, groups not represented in evaluation data, ideal evaluation dataset. [mitchell §4.8, §4.9]
15. Worked examples: a smiling classifier on CelebA (FPR, FNR, FDR, FOR at threshold 0.5, 95% bootstrap intervals; the card notes it does not capture race or skin type and uses binary gender labels) and Perspective API's TOXICITY classifier v1 vs v5 on a synthetic Identity Phrase Templates set with pinned AUC; v1 performed poorly for several identity terms. They conclude a card should be updated with each model release. [mitchell §5.1–5.2, Figs. 2–3 card text]
16. Limits stated by the authors: a card's usefulness and accuracy rely on the integrity of its creator; standardization strong enough to prevent misleading representations seems unlikely in the near term; cards are one transparency tool among others, such as third-party algorithmic auditing, adversarial testing and user feedback. [mitchell §6]

### Model cards as audit artifacts (Raji et al. 2020)
17. In the SMACTR internal audit, model cards and datasheets are artifacts collected during the Artifact Collection stage, ideally produced by product teams during development; the paper's worked example uses Mitchell's smile-detector card as a template. [raji §4.4, §4.4.2]

### Model cards in practice (Liang et al. 2024, arXiv v1)
18. Data: 74,970 Hugging Face model repositories from 20,455 accounts as of 1 Oct 2022; 32,111 of them (from 6,392 accounts) had a model card as a README.md. These models account for 90.5% of download traffic. The text says 44.2% of repositories have cards; 32,111/74,970 is 42.8%, the figure given in the Fig. 1 caption. Quote "32,111 of 74,970 repositories (about 43%)" and, if a percentage is given, say the paper prints both 44.2% and 42.8%. [liang Results "Data Overview"; Fig. 1 caption; Discussion]
19. Method: sections detected with a keyword-based pipeline on titles and content (e.g., mentions of CO2 for Environmental Impact), with section categories from the Hugging Face template; reported coverage of categorized sections 89.51%. Content themes found with sentence-level BERTopic clustering plus manual merging and labelling. [liang Results; Methods "Accessing and Parsing", "Topic Modeling"]
20. Fill rates across all 32,111 cards: Environmental Impact 2.0% (639 cards), Citation 14.4%, Evaluation 15.4%, Limitations 17.4%; Training 74.3% is the most often filled. Top-100 cards (by downloads): Training 81%, Environmental Impact 9.0%, Limitations 39.0%, Evaluation 47.0%, Citation 67.0%. [liang Results "Completeness"]
21. Length: top-100 cards average 521 words, top-1,000 384 words, all cards 191 words. Among the top 1,000, Limitations is filled in 22.1% of cards but is long when present (151 words on average in the text; Fig. S1 caption says 161 in the top 1,000 — another small internal inconsistency). [liang Results; Fig. S1 caption]
22. Trends: Training fill rate rising about 0.2% per week; Environmental Impact also rising; other sections declining (p < 0.001). About 84.8% (542 of 639) of Environmental Impact sections appear to be generated automatically by AutoNLP/AutoTrain templates. [liang Results; Table S1 caption]
23. Content: in filled Limitations sections, disclaimers 11.6% (89.2% in the top 100), data limitations 30.1%, model limitations 27.2%. Uses: designated functionality 58.2%, operational guidelines 25.2%, misapplications (out-of-scope/malicious use) 8.1%. Evaluation: evaluation data 37.8%, evaluation results 26.9%, and results tend to be aggregate metrics over whole test sets rather than subgroup results. Training: hyperparameters 39.5%, training data 32.7%, training protocol 25.1%. [liang Results "Deep Dive"]
24. Intervention study: an author (a Hugging Face employee) wrote detailed cards (average 596.5 words, about 40 minutes each) for 42 popular models with no or sparse (≤100 words) cards, in two batches (26 in the week of 2022-11-07, 16 in the week of 2022-11-14), compared with a control group of 92 similar models, using difference-in-differences on normalized weekly downloads three weeks before vs after. Batch 2: treatment downloads +29.0% (95% CI 10.6% to 47.5%), p = 0.01, control not significant (p = 0.30). Batch 1: control +2.4% (0.5% to 4.4%), treatment +2.2% (−1.5% to 5.9%) — no clear effect; the authors note the Thanksgiving holiday and the small sample, and call the overall effect "moderate". The abstract calls it "moderately correlated". Do not state a causal effect beyond this. [liang "Model Card Intervention Study"; Discussion]
25. The authors note that, unlike papers, model cards have no peer-review mechanism to ensure balanced documentation, and observe a tendency to downplay limitations. [liang Discussion]
26. System cards (outline only): Liang et al. mention researchers exploring "system cards" for complex systems such as AI-based content ranking, which often involve a pipeline of many models, and discussing use policies, access controls and monitoring for abuse. Say no more than this; no specific system card was read. [liang Methods "Model Cards as AI Documentation Framework"]

### The card format on the Hugging Face Hub (documentation at a fixed commit, 2026-04-08)
27. On the Hub, a model card is the repository's README.md: a Markdown file with a YAML metadata section at the top. The page says the card should describe the model; intended uses and potential limitations, including biases and ethical considerations (citing Mitchell et al.); training parameters and experimental information; training datasets; and evaluation results. [hf "What are Model Cards?", "Model card metadata"]
28. Metadata fields include license, datasets, base_model (fine-tune, adapter, quantized or merge; relation inferred or set with base_model_relation), new_version, pipeline_tag, library_name and evaluation results in a structured model-index format (based on Papers with Code's specification) that the Hub displays in a widget; the page also points to a guide on reporting CO2 emissions. [hf "Specifying a base model", "Evaluation Results", "CO2 Emissions"]
29. Structured metadata lets readers filter models (e.g., by license, dataset, base model) — a machine-readable layer that Mitchell's prose sections do not have. Present this as what the documentation page says, dated by the commit, not as current Hub behaviour. [hf "Model card metadata"]

## Equations

$$\tilde p=\frac{\hat p+\frac{z^2}{2n}}{1+\frac{z^2}{n}},\qquad \tilde p\pm\frac{z}{1+\frac{z^2}{n}}\sqrt{\frac{\hat p(1-\hat p)}{n}+\frac{z^2}{4n^2}}$$
Wilson score interval for a rate $\hat p=k/n$ (e.g., a false negative rate: $k$ missed positives out of $n$ positives in a slice), $z=1.96$ for 95%. Plain reading: the interval is centred a little toward one half and stays sensible for small $n$ or rates near 0 or 1; it gets wide when the slice is small. (Mitchell §4.4.3 asks for intervals but names bootstrap in the smile example, not Wilson; the Wilson choice is ours — say so.)

$$c_j=\frac{1}{K}\sum_{k=1}^{K}x_{jk},\qquad f_k=\frac{1}{J}\sum_{j=1}^{J}x_{jk}$$
Completeness of card $j$ ($c_j$) and fill rate of section $k$ ($f_k$), where $x_{jk}=1$ if card $j$ contains section $k$, $K$ sections, $J$ cards. Plain reading: $c_j$ asks "how much of this card is there?", $f_k$ asks "how many cards have this section?" — Liang et al.'s fill rates are $f_k$. Neither measures whether the content is good.

## Worked example (example.py; synthetic only; deterministic, well under 1 s)

Design: an invented binary classifier, evaluated on 4,000 synthetic test items in four cells (group A/B × input condition clear/noisy; shares 56/24/14/6%; 40% positive). Predictions are simulated by flipping true labels with cell-specific error rates set in the code (true FNR 0.06, 0.12, 0.08 and **0.30** for B & noisy; true FPR 0.05, 0.08, 0.06, 0.10). Seed 0, chosen before running, not tuned. Wilson 95% intervals. The groups, conditions and model are invented; this is not a real system.

Prints (quote exactly):
- **Part 1** (accuracy / FPR / FNR, point [95% interval]):
  - overall (n=4000): acc 0.924 [0.915, 0.932]; FPR 0.063 [0.054, 0.074]; FNR 0.095 [0.082, 0.110]
  - group=A (3200): acc 0.931; FNR 0.080 [0.067, 0.096]. group=B (800): acc 0.895 [0.872, 0.914]; FNR 0.158 [0.121, 0.202]
  - condition=clear (2800): FNR 0.071; condition=noisy (1200): FNR 0.154 [0.124, 0.189]
  - A & clear (2240): acc 0.942; FNR 0.069 [0.054, 0.087]. A & noisy (960): FNR 0.107. B & clear (560): FNR 0.078 [0.049, 0.121]. **B & noisy (240): acc 0.808 [0.754, 0.853]; FPR 0.095 [0.057, 0.153]; FNR 0.348 [0.258, 0.449]**
  - largest FNR B & noisy 0.348, smallest A & clear 0.069, gap 0.279; B & noisy has 92 positives; FNR interval width 0.191.
  - Reading: overall accuracy 0.924 hides a cell where about a third of positives are missed; even the unitary slices (group=B 0.158, noisy 0.154) understate it — only the intersectional slice shows it (Mitchell §4.7). The cell is small, so its interval is wide (0.191 wide); the true value set in the code (0.30) lies inside it.
- **Part 2:** a nine-row card table built from Part 1 (model details, intended use "teaching example; not for decisions about people", factors, metrics "accuracy, FPR, FNR at threshold 0.5; 95% Wilson intervals", evaluation data "4000 synthetic items, 40% positive", training data "not applicable: predictions are simulated", quantitative analyses "overall acc 0.924; worst-cell FNR 0.348 (B & noisy)", ethical considerations "groups are invented labels", caveats "B & noisy has only 92 positives; wide interval").
- **Part 3:** six invented cards over the nine sections. Completeness: card 1 9/9 = 1.00 (quantitative section disaggregated with CIs: yes); card 2 6/9 = 0.67 (no); card 3 2/9 = 0.22 (no); card 4 9/9 = 1.00 (**no**); card 5 6/9 = 0.67 (no); card 6 3/9 = 0.33 (no). Fill rates: details 1.00, intended_use 0.67, factors 0.33, metrics 0.67, eval_data 0.50, train_data 1.00, quant 0.83, ethics 0.33, caveats 0.50. Mean completeness 0.648; two cards at 9/9, of which one passes the depth check.
  - Reading: presence-based completeness (the kind of keyword detection Liang et al. used at scale) cannot tell card 1 from card 4; a "complete" card can still report only aggregate numbers. The presence matrix is invented, chosen to illustrate the point (say so in the article); it is not a sample of real cards.

## Exercises (with answers)

1. **Understanding.** A card's Intended Use section says "plant recognition in the Pacific Northwest". Why does Mitchell's template also ask for out-of-scope uses, and give one for this model? Answer: readers may apply a model to nearby tasks it was not built or tested for; the out-of-scope field names technology the model could be confused with or related contexts (inspired by warning labels) and can point to a better-suited model (§4.2). Example: plant recognition in other regions, or identifying edible vs poisonous plants for consumption decisions.
2. **Hand calculation.** In Part 1, slice B & noisy has 92 positives and 32 misses (FNR 0.348). Compute the normal-approximation 95% interval and compare with the printed Wilson interval. Answer: se = √(0.348 × 0.652 / 92) ≈ 0.0497; 0.348 ± 1.96 × 0.0497 = [0.251, 0.445]. Wilson gives [0.258, 0.449] — shifted toward 0.5 and slightly asymmetric; both are about 0.19 wide, so the slice cannot pin the rate down to better than roughly ±0.1.
3. **Hand calculation (completeness).** A card has Model Details, Intended Use, Metrics, Training Data and Caveats, and nothing else. What is its completeness over the nine sections? If 3 of 6 cards have an Evaluation Data section, what is that section's fill rate? Answer: 5/9 ≈ 0.56; 3/6 = 0.50.
4. **Boundary / counterexample.** A card has all nine sections and reports "accuracy 0.924 on our test set". Is it a good card by Mitchell's standard? Answer: no. Presence is not quality: §4.7 asks for disaggregated unitary and intersectional results with confidence intervals; in Part 1 the same overall 0.924 hides a cell with FNR 0.348. Card 4 in Part 3 is exactly this case. Liang et al. also found evaluation sections usually report aggregate metrics.
5. **Evidence judgment.** A blog says "adding a model card increases downloads by 29%". What does Liang et al.'s study support? Answer: only that in one batch of 16 models (Batch 2), treated models' weekly downloads rose 29.0% (95% CI 10.6–47.5%) relative to before, while controls showed no significant change; Batch 1 (26 models) showed no clear effect (+2.2% vs +2.4% for controls). The authors call the effect moderate, note the holiday timing and small sample, and ask for larger randomized studies. The cards were written by one author, so the result concerns detailed cards of that kind.
6. **Transfer / method choice.** You publish an open model fine-tuned from a base model. Which parts of the card can be machine-readable metadata and which must be prose? Answer: per the Hugging Face page (commit of 2026-04-08), license, datasets, base_model (with relation), pipeline_tag and structured evaluation results go in YAML metadata, which enables filtering and display; intended and out-of-scope uses, factors and why they were chosen, ethical considerations and caveats need prose. Note that inherited biases from the base model are a recurring limitation theme (Liang et al. Limitations example), so the card should point to the base model's card.

## Chinese terminology

| English | Chinese |
|---|---|
| model card | 模型卡 |
| system card | 系统卡 |
| datasheets for datasets | 数据集数据表（dataset-documentation zh 用“数据表”） |
| model details | 模型详情 |
| intended use / out-of-scope use | 预期用途 / 范围外用途 |
| primary intended users | 主要预期用户 |
| factors (groups, instrumentation, environment) | 因素（群体、采集设备、环境） |
| relevant factors / evaluation factors | 相关因素 / 评估因素 |
| metrics; decision threshold | 指标；决策阈值 |
| evaluation data / training data | 评估数据 / 训练数据 |
| quantitative analyses | 定量分析 |
| disaggregated evaluation | 拆分评估（按群体、条件分别报告） |
| unitary results / intersectional results | 单一因素结果 / 交叉结果 |
| ethical considerations | 伦理考量 |
| caveats and recommendations | 注意事项与建议 |
| false positive / false negative rate | 假阳性率 / 假阴性率 |
| false discovery / false omission rate | 错误发现率 / 错误遗漏率 |
| equality of opportunity / equalized odds | 机会均等 / 均等化几率 (as in fairness-definitions zh) |
| Wilson score interval | Wilson 区间 |
| confidence interval | 置信区间 |
| fill rate / completeness | 填写率 / 完整度 |
| metadata (YAML) | 元数据（YAML） |
| base model | 基础模型 |
| difference-in-differences | 双重差分 |
| intervention study / treatment group / control group | 干预研究 / 处理组 / 对照组 |
| topic modelling | 主题建模 |
| self-reporting | 自我报告 |
| internal audit; artifact collection | 内部审计；材料收集 |

## Pitfalls for the writer

- Do not say model cards are a legal requirement or a standard. Mitchell et al. say standardization strong enough to prevent misleading cards seems unlikely in the near term. Laws (e.g. the EU AI Act) belong to `eu-ai-act`; do not describe them here.
- Liang et al.'s data are a snapshot of Hugging Face on 1 Oct 2022 (and a 2022 intervention). Do not present fill rates as current. The paper is an arXiv preprint (v1, Feb 2024) as read.
- The 44.2% vs 42.8% inconsistency (and 151 vs 161 words): quote counts (32,111 of 74,970) rather than choosing one percentage silently.
- The download study is small, partly null and not a clean causal estimate for "model cards" in general. Never write "model cards increase downloads by 29%".
- Fill rates come from keyword detection (coverage 89.51% of sections), so "section present" means "a section matching keywords", not a good section.
- System cards: only Liang et al.'s one-sentence description was read. Do not describe any company's system card, its contents or its length.
- The Hugging Face page is documentation at a fixed commit (2026-04-08); describe it as such, not as a guarantee of how the Hub works now.
- Mitchell's smile card uses bootstrap intervals; our example uses Wilson intervals — state this choice. Our nine-section completeness score is our construction, not Mitchell's or Liang's (Liang used seven Hugging Face-style sections: Training, Evaluation, Uses, Limitations, Environmental Impact, Citation, How to Start).
- The example's "groups" are invented labels A/B; no real demographic data. The presence matrix in Part 3 was written by hand to illustrate a point.
- Do not repeat model-registry's version-tracking subsection or evaluation-reporting's checklist; link.

## Article outline (six sections, same anchors in both languages)

1. `intuition` — Plain 2–3 sentence summary: a model card is a short document shipped with a trained model saying what it is for, what it is not for, and how well it works for different groups and conditions, with uncertainty; it is the model-side companion of datasheets. Everyday analogy the source uses: warning labels on food and toys (out-of-scope uses) and electronics datasheets. One example: overall accuracy 0.924 can hide a slice where a third of positives are missed (Part 1). Link dataset-documentation and evaluation-reporting.
2. `theory` — (a) The nine sections with their prompts (claims 5–14), as a table "section → question it answers". (b) Disaggregation: unitary vs intersectional, metrics and thresholds, uncertainty (claims 9–13), Wilson equation with plain reading. (c) The two worked cards in Mitchell (claim 15) and the update-per-release lesson. (d) Cards in practice: Liang et al. (claims 18–25) — adoption, fill rates, length, themes, intervention study with its caveats. (e) The machine-readable layer on Hugging Face (claims 27–29) and completeness/fill-rate equation. (f) System cards in outline (claim 26). (g) Cards as audit artifacts (claim 17) → sibling `ai-audits`.
3. `implementation` — example Parts 1–3 with printed numbers; disclose seed 0 not tuned, synthetic cells and true rates, Wilson-vs-bootstrap choice, hand-made presence matrix.
4. `limitations` — self-reporting and integrity (claim 16, 25); no standardization; incomplete fields and declining sections (20, 22); aggregate-only evaluation (23); auto-generated sections (22) can be boilerplate; small slices give wide intervals (Part 1), and many slices raise multiple-comparison issues (link slice-evaluation); cards go stale unless updated (15); training data often proprietary (12); sensitive group labels need care (Mitchell §2, §4.3.1: self-identified vs perceived labels, privacy) — no advice, just what the source says.
5. `exercises` — the six above.
6. `research` — history and open questions: 2018 datasheets draft → model cards at FAT* 2019 (Atlanta) → used as audit artifacts (Raji et al. 2020) → large-scale measurement on Hugging Face (Liang et al. 2024 preprint, data from 2022) → system cards for multi-model pipelines; open problems named by sources: standards that ensure balanced documentation, larger randomized studies of card effects (Liang), how stakeholders interpret cards (Mitchell §6). Next steps: `ai-audits`, slice evaluation, dataset documentation.

## Links

- Reference-link URLs: mitchell → https://arxiv.org/pdf/1810.03993v2 ; liang → https://arxiv.org/abs/2402.05160v1 ; hf → https://github.com/huggingface/hub-docs/blob/710730c8e01e9cadab9178d77e6aa930396c7b58/docs/hub/model-cards.md ; raji → https://arxiv.org/abs/2001.00973
- Published articles to link: dataset-documentation, evaluation-reporting, model-registry, slice-evaluation, confidence-intervals, fairness-definitions, dataset-bias, responsible-ai, ai-risk-management.
- Siblings as inline code only: `ai-audits`, `ai-accountability`, `ai-environment`, `eu-ai-act`.

## Checker corrections (independent check, 2026-12-10)

- Claim 22: the Table S1 caption says "most other sections" are declining (the Results text says "other sections"); the article now says "most other sections". The 84.8% (542 of 639) auto-generated figure is in the Results "Completeness" text, not the Table S1 caption; the article cites Results.
- Claim 20: for the top 100 the paper calls the Training fill rate "similar" to the population (81% vs 74.3%); only Environmental Impact, Limitations, Evaluation and Citation are described as higher.
- Claim 25: Liang et al. report "an increasing reluctance to address the limitations of models" and say this echoes a wider tendency in science to downplay limitations; the article attributes it in those terms.
- Claim 26 (system cards): Liang et al. say the researchers exploring system cards are "discussing" use policies, access controls and monitoring for abuse; the article does not say system cards contain these.
- Mitchell §4.4.3 also suggests one way to compute intervals for confusion-matrix metrics (treating the matrices as probabilistic models); the article therefore says only that the authors ask for intervals and that the smiling card used bootstrap intervals.
- Hugging Face page: the model-index format is described as the "initial" specification based on Papers with Code; the page also mentions a newer, simpler eval-results format (not read). Commit 710730c date confirmed as 2026-04-08 via the GitHub commits API.
