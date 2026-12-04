# dataset-documentation — fact sheet (batch 018)

## Scope

**This article answers:** why datasets need standard documentation, what the four best-known formats ask for (datasheets for datasets, data statements for NLP, Data Cards, the Dataset Nutrition Label), what to record across a dataset's life (motivation, composition, collection, preprocessing/cleaning/labelling, uses, distribution, maintenance), which parts can be computed from the data and which must be written by people, how dataset documentation relates to model documentation, and its limits (cost, incompleteness, privacy, dynamic datasets, forking templates, false assurance). A synthetic review dataset shows a completeness check on a datasheet-style record, a composition section computed from the data, and typed claims that contradict the data.

**Neighbouring topics (catalogue IDs):**
- Published, link: `data-versioning` (already covers datasheet questions about versions, errata, raw data and external resources — link, do not repeat), `sampling-bias` (representativeness), `train-test-splits` (recommended splits), `data-deduplication` (duplicates), `data-pipelines`, `ml-lifecycle`.
- Not published, inline code only: `model-cards` (model documentation; mention only how dataset documentation feeds it), `data-leakage` (batch-018 sibling), `dataset-bias`, `data-consent`, `data-labeling`, `inter-annotator-agreement`, `evaluation-reporting`, `reproducibility`.

## Kind and level

`engineering`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `gebru-datasheets-2021-scoped-017` (reuse, unchanged row) | arXiv v8 (1 Dec 2021) re-downloaded 2026-12-04 and read as pdftotext: pp. 1–11 in full this time, i.e. §1 incl. §1.1, §2, §3 opening, §3.1–3.7 including all of §3.3 collection process on pp. 6–8, §4. Appendix example datasheet and references not read. The shared row text (which says p. 7 was not read) stays unchanged; this topic's locator is in sourceChecks. |
| `bender-friedman-data-statements-2018-scoped-018` (new) | E. M. Bender, B. Friedman, "Data Statements for Natural Language Processing: Toward Mitigating System Bias and Enabling Better Science", TACL 6:587–604 (2018), CC BY 4.0, ACL Anthology Q18-1041 PDF, pdftotext. Read pp. 587–600: abstract, §1–§4, §5 schema (A curation rationale … I provenance appendix; long and short form), §6 case studies (hate speech Twitter annotations; Voices from the Rwanda Tribunal), §7 value scenarios, §8 related work, §9 recommendations, §10 tech policy, §11 conclusion. References not read. |
| `pushkarna-data-cards-2022-scoped-018` (new) | M. Pushkarna, A. Zaldivar, O. Kjartansson, "Data Cards: Purposeful and Transparent Dataset Documentation for Responsible AI", arXiv:2204.01075v1 (3 Apr 2022; comment: submitted to ACM FAccT 2022), pdftotext. Read pp. 1–15: §1 intro, §2 development methodology incl. §2.1–2.2 (transparency characteristics, stakeholder typology, objectives O1–O4), §3 Data Cards (principles P1–P5, blocks, telescopes/periscopes/microscopes, 31 themes in Table 2, OFTEn in Table 3, evaluation dimensions), §4 case studies, §5 discussion, §6 conclusion. Not read: appendices A–E (pp. 18–51, incl. the template), references; the published FAccT 2022 version was not checked. |
| `holland-nutrition-label-2018-scoped-018` (new) | S. Holland, A. Hosny, S. Newman, J. Joseph, K. Chmielinski, "The Dataset Nutrition Label: A Framework To Drive Higher Data Quality Standards", arXiv:1805.03677v1 (9 May 2018, "Draft May 2018"), pdftotext. Read the whole body: abstract, §1 incl. §1.1–1.2, §2 methods incl. §2.1–2.3 and Tables 1–2, §3 results, §4 discussion incl. §4.1 limitations, §5 future directions, §6 conclusions. Figures are images (not read); supplementary figures not viewed; references not read. |
| `mitchell-model-cards-2019-scoped-017` (reuse, unchanged row) | arXiv v2 re-downloaded 2026-12-04; re-read abstract, §4 opening with Fig. 1 (section list), §4.5 Evaluation Data and §4.6 Training Data only. |

Notes consulted for orientation only: none from the user's Obsidian vault.

Not read (not cited): the CACM version of datasheets; Google's Data Cards Playbook; the Data Nutrition Project's later label versions; Hugging Face dataset card docs; IBM FactSheets; Partnership on AI ABOUT ML; Kapoor and Narayanan's model info sheets are read for `data-leakage`, not used here.

## Key claims

1. Gebru et al. propose that every dataset come with a datasheet, by analogy with electronic components, documenting motivation, composition, collection process, recommended uses and more. [gebru §1]
2. Two key audiences: dataset creators (objective: careful reflection on creating, distributing and maintaining) and dataset consumers (objective: information to choose datasets and avoid unintentional misuse); secondary objective: reproducibility, since people without access can build similar datasets. [gebru §1.1]
3. The questions are not prescriptive; not all apply; datasheets vary by domain and organisation; the process is not intended to be automated because that defeats reflection. [gebru §1.1, §3]
4. The questions were refined over roughly two years: example datasheets for Labeled Faces in the Wild and Pang and Lee's polarity dataset, product teams at two US technology companies, comments on the March 2018 draft, and a review by lawyers; a separate legal and ethical section was dropped and folded into lifecycle sections because teams answered it more often there. [gebru §2]
5. Sections follow the lifecycle: motivation, composition, collection process, preprocessing/cleaning/labeling, uses, distribution, maintenance. Answer as many as possible rather than skip the datasheet. [gebru §3]
6. Composition asks, among others, what instances represent, how many, whether the data is a sample and whether it is representative, labels, missing information, relationships, recommended splits, errors/noise/redundancies, external resources, confidential and offensive content, and — for data about people — subpopulations and their distributions, re-identification and sensitive data. [gebru §3.2]
7. Collection asks how data was acquired, mechanisms, sampling strategy, who collected it and how they were paid, timeframe, ethical review, and for people: notification, consent, revocation, impact analysis. [gebru §3.3]
8. Preprocessing asks what was done, whether raw data was kept and whether the software is available; text turned into bag-of-words is unsuitable for word-order tasks. [gebru §3.4]
9. Uses asks about past uses, other possible uses, composition issues that might cause unfair treatment or other harms, and tasks the dataset should not be used for. [gebru §3.5]
10. Distribution asks about third parties, method, DOI, timing, licence or terms of use, third-party IP restrictions, export controls. Maintenance asks who maintains, contact, erratum, updates, retention limits, older versions, contributions. [gebru §3.6–3.7]
11. Datasheets are not a complete solution to bias; creators cannot anticipate every use; finding bias may need demographic labels that are unavailable for privacy reasons; creating datasheets costs time; dynamic datasets are a problem (update the datasheet with each version). [gebru §4]
12. Since 2018, Microsoft, Google and IBM piloted datasheets; Google released a data card with Open Images; the Data Nutrition Project adopted some questions. [gebru §4]
13. Bender and Friedman define a data statement as a characterisation of a dataset giving context for how results might generalise, how software might be deployed and what biases may be reflected. [bender §1]
14. They propose a long form (in papers presenting a dataset and system documentation) and a short form of 60–100 words (in papers using the dataset), which cites the long one. [bender §4, §5.2]
15. Long-form schema: A curation rationale, B language variety (BCP-47 tag plus prose), C speaker demographic, D annotator demographic, E speech situation, F text characteristics, G recording quality, H other, I provenance appendix. [bender §5.1]
16. Privacy may favour ranges over exact values; stating that information is unavailable is still informative. [bender §5.3, §6]
17. Writing a data statement took no more than 2–3 hours once the information was at hand (their case-study experience). [bender §9]
18. Surveys of EACL 2009 and ACL 2015 papers found 33–81% did not name the language studied. [bender §4, fn. 6]
19. Value scenario: an open-source disease-alert system moved from the US Upper Midwest to Abuja failed because its language-identification component was trained only on edited US and UK English; data statements for all components would have flagged it. (Illustrative scenario, not a real case.) [bender §7.1]
20. They warn against premature standardisation (scenario of a mandated standard reducing dataset creation and papers from under-represented regions) and recommend wide use before standardising. [bender §7.3]
21. They describe datasheets as the most similar proposal; datasheet motivation ≈ curation rationale; datasheets are general, data statements NLP-specific. [bender §8.2]
22. Pushkarna et al. define Data Cards as structured summaries of essential facts about ML datasets, needed by stakeholders across the dataset's lifecycle, including information that cannot be inferred from the data. They complement Model Cards, Data Statements and Datasheets. [pushkarna §1]
23. Over 24 months they worked with 12 teams to create 22 Data Cards, consolidated 31 themes, and ran a MaxDiff survey (n = 191). [pushkarna §2]
24. Questions come at three levels: telescopes (overview, often yes/no or tags), periscopes (technical detail such as shape, size, statistics — often automatable), microscopes (human decisions, assumptions, rationales — hard to automate). [pushkarna §3.2.1]
25. OFTEn organises topics by lifecycle stage: Origins, Factuals, Transformations, Experience, n = 1 example. [pushkarna §3.3.1]
26. "Known unknowns" mattered to readers; producers who copied old cards propagated errors, and wrote "N/A" when unsure. [pushkarna §2.2.4, §3.4]
27. Case study: nearly 40% of perceived age-range labels were "unknown", traced to 30% of boxes covering less than 1% of the image; a second team's card took about 20 hours and made them rethink design decisions. [pushkarna §4]
28. Readers resisted automating fields that hold assumptions or rationales; creating the card as a last step increased perceived work; creating it alongside the dataset is better. [pushkarna §5]
29. Holland et al.'s Dataset Nutrition Label is a diagnostic framework with modules; the prototype has seven (Metadata, Provenance, Variables, Statistics, Pair Plots, Probabilistic Model, Ground Truth Correlations); Metadata is the only required module and includes the share of missing cells and the licence. [holland §2.1, Table 1]
30. Modules differ in expertise, manual effort, subjectivity, interactivity and data exposure; some, like Statistics, can be automated. [holland Table 2, §2.2]
31. In their anonymous survey, 47% did some analysis before modelling but 74% said their organisation had no explicit best practices. [holland §1]
32. Limitations: the ground-truth comparison is only as good as the ground-truth data; the label may not prompt the right questions; proxies such as zip codes for race may go unnoticed. [holland §4.1]
33. Mitchell et al.'s model cards contain Evaluation Data and Training Data sections (datasets, motivation, preprocessing) and recommend at least group distributions when training data cannot be described. [mitchell §4, §4.5–4.6]

## Equations

Missing rate within a subgroup (standard; our notation):
$$m_g=\frac{1}{n_g}\sum_{i:\,g_i=g}\mathbf{1}[a_i\ \text{is missing}]$$
$g$: subgroup; $n_g$: rows in it; $a_i$: an attribute (here age).

Completeness of a datasheet record (our notation):
$$c=\frac{\lvert F_{\mathrm{answered}}\rvert}{\lvert F_{\mathrm{required}}\rvert}$$
Example: 23 required fields, 6 empty, 2 "unknown" → substantive answers 15, c = 15/23 = 0.652 (17/23 = 0.739 if "unknown" counts as answered).

## Worked example (example.py; synthetic, seed 1803, < 1 s)

1200 synthetic reviews from three regions. Required fields: 23. Missing 6 (motivation.funding, composition.splits, collection.collectors, uses.not_for, maintenance.contact, maintenance.updates); "unknown" 2 (composition.sampling, collection.consent).
Composition: north 726 rows (0.605), positive 0.669, age missing 0.043; south 350 (0.292), 0.529, 0.100; coast 124 (0.103), 0.395, 0.315; all 1200, positive 0.600, age missing 0.087. 30 duplicate rows, 1170 unique. Coast supplies 0.371 of all missing ages.
Claims vs data: positive share claimed 0.5, computed 0.6, MISMATCH; duplicates claimed 0, computed 30, MISMATCH.
A random 120-row test split holds 10 coast reviews (0.083).

## Exercises (worked)

1. Understanding: why do Gebru et al. say datasheets should not be automated, while Pushkarna et al. automate some fields? — Gebru: the process is meant to make creators reflect; Pushkarna: periscope facts (counts, statistics) can be computed more accurately than typed, but microscope fields (rationales, assumptions) need people. Both agree rationales cannot be generated from the data.
2. Hand calculation: completeness 15/23 = 0.652; coast missing ages 0.315 × 124 ≈ 39; total ≈ 0.087 × 1200 ≈ 104 (exact 105 from 39/0.371); coast is 10.3% of rows but 37.1% of missing ages.
3. Boundary: a datasheet answers every field. Is the dataset fine for your task? — No: completeness says nothing about fitness; the example's claimed 0.5 positive share is wrong; Gebru: not a complete solution to bias; Mitchell's evaluation-data advice; check the claims against data.
4. Transfer: you publish a speech dataset of voice commands. What do you record? — datasheet sections plus Bender's language variety (BCP-47), speaker and annotator demographics as ranges, speech situation, recording quality; consent and revocation; splits by speaker; licence; maintenance contact and erratum; a short form for papers.
5. Evidence judgement: a model card says "trained on internal data". — Mitchell: training data section should at least give group distributions; ask for a datasheet or data card; without it, evaluation results cannot be interpreted.

## Chinese terminology

dataset documentation 数据集文档; datasheet for datasets 数据集数据表; data statement 数据声明; Data Card 数据卡; Dataset Nutrition Label 数据集营养标签; model card 模型卡; dataset creator 数据集创建者; dataset consumer 数据集使用者; motivation 动机; composition 构成; collection process 收集过程; preprocessing/cleaning/labeling 预处理、清洗与标注; uses 用途; distribution 分发; maintenance 维护; erratum 勘误; subpopulation 子群体; missing rate 缺失率; label balance 标签平衡; curation rationale 选材理由; language variety 语言变体; speaker demographic 说话者人口特征; annotator 标注者; speech situation 言语情境; provenance 来源; long form / short form 长版 / 短版; value scenario 价值情景; telescope/periscope/microscope 望远镜式/潜望镜式/显微镜式问题; known unknowns 已知的未知; module 模块; ground truth 基准真值; proxy 代理变量; licence 许可; consent 同意.

## Pitfalls for the writer

- Do not say datasheets are mandatory or a standard; Gebru says questions are not prescriptive.
- Bender's DiseaseAlert story is a hypothetical value scenario.
- The 33–81% figure comes from two surveys cited by Bender & Friedman; one of them (the EACL 2009 survey) is Bender's own earlier work (Bender 2011). Corrected by the checker.
- Pushkarna's numbers are from one company's practice (Google); "over 20 Data Cards" in abstract, 22 in §2.
- Holland's survey is small and skewed (they say so in §5); do not generalise.
- Pushkarna read as arXiv v1; do not quote the FAccT version.
- Do not repeat data-versioning's coverage of version questions; link it.
- Model cards: one paragraph, link inline `model-cards` (unpublished).
