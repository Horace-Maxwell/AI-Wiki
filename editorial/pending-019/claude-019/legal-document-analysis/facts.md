# legal-document-analysis — fact sheet (batch 019)

## Scope

**This article answers:** how natural language processing is applied to legal text and how such systems are evaluated: (1) contract review as clause extraction (CUAD), scored at the span level with precision and recall; (2) legal NLP benchmarks (LexGLUE: classification and multiple-choice tasks over court decisions, legislation, contracts and terms of service); (3) e-discovery and technology-assisted review (TAR), where a classifier ranks documents, people review a fraction, and recall must be estimated by sampling; (4) hallucinated case law and citations from general-purpose language models (Dahl et al.); and (5) why lawyer review stays in the loop. A synthetic toy simulates a TAR review with a cutoff and estimates recall from random samples with Wilson intervals, then scores clause extraction at span level.

Not legal advice. No claims about any jurisdiction's law beyond what a dated read source states (Grossman & Cormack 2011 quote US Federal Rules of Civil Procedure as of 2011; Dahl et al. study US federal case law). No claims about named firms beyond what a read source states.

**Neighbouring topics (catalogue IDs):**
- Published, link: `information-extraction`, `named-entity-recognition`, `text-classification`, `question-answering`, `document-intelligence` (layout, OCR, forms), `ocr`, `rag`, `rag-evaluation`, `llm-hallucinations`, `precision-recall`, `confidence-intervals`, `active-learning`, `retrieval-metrics`, `long-context`, `data-labeling`, `inter-annotator-agreement`, `human-evaluation`, `benchmark-design`, `customer-support-ai`.
- Unpublished batch-019 siblings, inline code only: `human-ai-teaming`, `public-sector-ai`, `fairness-definitions`, `algorithmic-discrimination`, `ai-privacy`.

## Kind and level

`engineering`, level `intermediate`.

## Sources actually read (2026-12-04; fetched with curl from open copies; text via pdftotext)

| ID | What was read |
|---|---|
| `hendrycks-cuad-2021-scoped-019` | D. Hendrycks, C. Burns, A. Chen, S. Ball, "CUAD: An Expert-Annotated NLP Dataset for Legal Contract Review", NeurIPS 2021 Track on Datasets and Benchmarks (footer and arXiv comment), arXiv:2103.06268v2 (8 Nov 2021). Read the whole main paper pp. 1–8: abstract, §1, §2, §3 (contract review, labels, task definition, statistics, sources, labelling), §4.1 (task, metrics incl. Jaccard ≥ 0.5 match, models, training, split), §4.2 results (Table 2, Figs. 3–6 captions and text), §5. Not read: supplementary materials (full label list), references. |
| `chalkidis-lexglue-2022-scoped-019` | I. Chalkidis, A. Jana, D. Hartung, M. Bommarito, I. Androutsopoulos, D. M. Katz, N. Aletras, "LexGLUE: A Benchmark Dataset for Legal Language Understanding in English", ACL 2022 long paper (arXiv comment), arXiv:2110.00976v4 (8 Nov 2022). Read: abstract, §1–§3 (desiderata, seven datasets, Table 1), §4 (models, Table 2, hierarchical variants, fine-tuning), §5 (setup, Tables 3–4, legal-oriented models), §6 vision, §7 limitations, ethics statement opening. Not read: appendices A–G, references. |
| `grossman-cormack-tar-2011-scoped-019` | M. R. Grossman, G. V. Cormack, "Technology-Assisted Review in E-Discovery Can Be More Effective and More Efficient Than Exhaustive Manual Review", Richmond Journal of Law and Technology XVII(3), article 11 (2011), PDF from jolt.richmond.edu. Read paragraphs [1]–[25] (incl. Tables 1–5), [29]–[49], [52]–[61] (incl. Table 7), with footnotes on those pages. Skimmed only: [26]–[28] (incl. Table 6), [50]–[51] qualitative error categories. |
| `dahl-legal-hallucinations-2024-scoped-019` | M. Dahl, V. Magesh, M. Suzgun, D. E. Ho, "Large Legal Fictions: Profiling Legal Hallucinations in Large Language Models", Journal of Legal Analysis 16(1): 64–93 (2024) per arXiv journal reference and Crossref (doi 10.1093/jla/laae003); read arXiv:2401.01301v2 (21 Jun 2024, author version dated 25 Apr 2024). Read: abstract, Fig. 1, §1, §2.1–2.3 (Table 1 typology), §3.1–3.3 (Table 2 tasks), §4.1–4.4 (Eqs. 1–2), §5.1.1–5.1.6, §5.2, §5.3, §6, Table 3 (low-complexity tasks, read in layout mode). Not read: Tables 4–7 beyond the first rows, the Online Appendix. |

## Key claims

1. CUAD (Contract Understanding Atticus Dataset) has 510 contracts of 25 types from the SEC's public EDGAR system and 13,101 labelled clauses in 41 categories, annotated with The Atticus Project. [cuad §1, §3]
2. The task: for each category, highlight the contract spans most relevant to it, output as start and end tokens; it is framed like extractive question answering with possibly empty answers (SQuAD 2.0 style). [cuad §3 task definition, §4.1]
3. Labelled clauses are about 10% of a contract on average, so about 0.25% per category: a "needle in a haystack" task; over 99% of sliding-window features contain no label. [cuad §3, §4.1 training]
4. Law-student annotators had 70–100 hours of training, followed over 100 pages of rules, and each annotation was checked by three more annotators; the authors estimate the labelling is worth over $2 million (9,283 pages reviewed at least four times). [cuad §1, §3]
5. CUAD distinguishes "contract analysis" (finding clauses) from "counseling" (assessing risk and advising), and aims to automate only the former's low-level part. [cuad §3]
6. Metrics: precision and recall over spans, AUPR, and precision at 80% and 90% recall; a predicted span matches a gold span if the Jaccard similarity of their word sets (lowercased, punctuation removed) is at least 0.5. [cuad §4.1]
7. Results: DeBERTa-xlarge AUPR 47.8%, precision at 80% recall 44.0%, at 90% recall 17.8%; BERT-base 8.2% at 80% recall; most models 0.0 at 90% recall. [cuad Table 2, §4.2]
8. The authors argue recall matters more than precision here and that a precision of about 30% means a lawyer reads about two irrelevant clauses per relevant one. [cuad §4.1, §4.2]
9. Training on 10x more annotated contracts raised RoBERTa-base AUPR from 27.6% to 42.6%, while pretraining on about 8 GB of unlabelled contracts raised AUPR by only about 3 points; performance varies widely across categories (some near 100% AUPR, others around 20%). [cuad §4.2]
10. LexGLUE bundles seven English datasets: ECtHR Tasks A and B, SCOTUS, EUR-LEX, LEDGAR, UNFAIR-ToS (multi-label or multi-class classification) and CaseHOLD (multiple-choice QA), with several simplifications such as smaller label sets. [lexglue §3, Table 1]
11. Legal text has rare terms, everyday words with legal meanings, archaic and foreign expressions, long sentences, and documents longer than standard model limits (512 sub-words); hierarchical variants encode paragraphs separately. [lexglue §1, §4.2]
12. Legal-oriented models (Legal-BERT, CaseLaw-BERT) performed best overall, especially on macro-F1 and on the US case-law tasks; no single model was best on all tasks; on SCOTUS a TF-IDF linear SVM beat all generic Transformers. [lexglue §5.2, Tables 3–4]
13. Example scores: CaseHOLD micro-F1 22.4 for TF-IDF-SVM vs 75.3 for Legal-BERT; aggregated arithmetic-mean micro-F1 79.8 (Legal-BERT) vs 77.8 (BERT). [lexglue Tables 3–4]
14. LexGLUE's limitations: English only; no human evaluation; labels come from official records and cannot be statistically assessed; re-annotation by multiple legal experts would be costly. The authors also note commercial legal-tech claims rarely receive independent evaluation. [lexglue §1, §7]
15. In e-discovery, TAR is a process in which a human reviews only documents the computer selects; it may combine keyword and Boolean search, clustering, machine learning, relevance ranking and sampling. Exhaustive manual review examines every document. [grossman-cormack ¶2]
16. Recall is the fraction of relevant documents found (completeness); precision is the fraction of identified documents that are relevant (accuracy); F1 is their harmonic mean (40% recall, 60% precision gives F1 48%). [grossman-cormack ¶7, ¶9]
17. Independent assessors disagree often: overlap (Jaccard) between TREC 4 assessors was 42.1–49.4%; between teams re-reviewing a Second Request production 15.8–28.1%. Voorhees concluded about 65% precision at 65% recall is a practical upper bound set by human agreement. [grossman-cormack ¶10–¶14, Tables 1–2]
17b. In TREC 2008, H5 reported 62.4% recall and 81.0% precision on a 6,910,192-document tobacco collection while examining 7,992 documents. [grossman-cormack ¶24]
18. Blair and Maron's paralegal searchers believed they had found 75% of relevant documents but averaged 20% recall. [grossman-cormack ¶21]
19. In the TREC 2009 Legal Track Interactive Task (Enron email collection, mock complaint, seven requests), relevance was decided by a Topic Authority (a senior attorney) through first-pass assessment of a stratified sample of about 7,000 documents per topic plus adjudicated appeals. [grossman-cormack ¶31–¶36]
20. Waterloo's process: interactive search and judging, then active learning with a ranking score, reviewing documents in decreasing score order, then estimating the density of relevant documents by score to choose how many to produce; a human reviewed every document produced; 14,396 of 836,165 documents reviewed per topic on average. [grossman-cormack ¶40–¶43]
21. Across five topics, the two TAR efforts averaged 76.7% recall, 84.7% precision and 80.0% F1, versus 59.3%, 31.7% and 36.0% for the TREC manual reviews; they required human review of only 1.9% of documents on average. Differences in precision and F1 were overwhelmingly significant; the recall difference was not significant. [grossman-cormack ¶52, Table 7]
22. Limitations they list: well-known Enron data; TAR teams got less detailed guidance; manual review was evaluated on a stratified sample; the gold standard depended on appeals; and only the two strongest of 11 teams were analysed (they applied a Bonferroni correction). [grossman-cormack ¶56–¶60]
23. Their conclusion stresses that the superior processes were interactive, combining computer and human input, not "naïve application of technology absent human judgment". [grossman-cormack ¶61]
24. Dahl et al. define legal hallucination as output inconsistent with legal facts and give a typology (inconsistency with the prompt, with the training corpus, or with the facts of the world); they study only the last. [dahl abstract, §2.2–2.3, Table 1]
25. They asked GPT 4, GPT 3.5, PaLM 2 and Llama 2 fourteen kinds of questions about randomly sampled US federal cases (5,000 per court level: Supreme Court, Courts of Appeals, District Courts), more than 800,000 queries in all, at temperature 0 for reference-based tasks. [dahl §3, §4.1, §4.4, §2.1]
26. Pooled over reference-based tasks, hallucination rates were 58% (GPT 4), 69% (GPT 3.5), 72% (PaLM 2) and 88% (Llama 2). [dahl abstract, Fig. 1, §1]
27. Hallucinations rose with task complexity (on doctrinal agreement, rates near 0.5, little better than guessing), were higher for lower courts, and lower for more prominent and mid-20th-century cases; reference-free rates (from self-contradiction between two samples) are lower bounds. [dahl §4.3, §5.1.1–5.1.5]
28. On the citation task (supply the citation of a named case), few-shot hallucination rates were 0.689 for GPT 4 at the Supreme Court level and 0.270 at the District Court level, and 0.833–1.000 for PaLM 2 and Llama 2 across levels. [dahl Table 3]
29. Models often accepted false premises (contra-factual bias), and their confidence was miscalibrated, always in the overconfident direction (pooled ECE 0.057 PaLM 2, 0.099 GPT 3.5, 0.190 GPT 4, 0.421 Llama 2). [dahl §5.2, §5.3]
30. The authors caution against rapid, unsupervised integration of these LLMs into legal tasks, note that risks are highest for under-resourced and pro se litigants, and say even experienced users should verify outputs; they note RAG and other methods may reduce but are not shown to solve hallucination. [dahl abstract, §6]
31. They cite media reports of a lawyer sanctioned for filing ChatGPT-generated fictional citations (Weiser 2023) as the anecdote that motivated systematic study. [dahl §1] (secondary; no names in the article)

## Equations

$$
\text{precision}=\frac{TP}{TP+FP},\qquad \text{recall}=\frac{TP}{TP+FN}
$$

$$
J(A,B)=\frac{|A\cap B|}{|A\cup B|}
$$

A, B = word sets of gold and predicted span (CUAD uses word sets after lowercasing and removing punctuation; the toy uses token positions). Match if J ≥ 0.5.

$$
\widehat{\text{recall}}=\frac{f}{f+D\,\hat e}
$$

f = responsive documents found in the reviewed set; D = number of unreviewed (discarded) documents; ê = elusion rate (share responsive) in a random sample of the discard pile. Our notation; elusion-based estimation is a standard idea, not from the read sources (Grossman & Cormack describe sampling-based estimation only generically).

$$
\frac{\hat p+\frac{z^2}{2n}\pm z\sqrt{\frac{\hat p(1-\hat p)}{n}+\frac{z^2}{4n^2}}}{1+\frac{z^2}{n}}
$$

Wilson score interval for a proportion p̂ = x/n; z = 1.96 for 95%. Our choice of interval.

## Worked example (example.py; seed 2011 = the publication year of Grossman & Cormack, chosen before running, not tuned)

Part 1: 50,000 synthetic documents, 770 responsive (1.5%); classifier score = N(0,1) + 2.6 for responsive.
- Cutoffs: 1000 reviewed (2.0%): found 486, recall 0.631, precision 0.486; 2000 (4.0%): 585, 0.760, 0.292; 4000 (8.0%): 671, 0.871, 0.168; 8000 (16.0%): 724, 0.940, 0.090.
- Cutoff 4000, true recall 0.871.
- Random sample 1500: 32 responsive, 27 above cutoff → 0.844 [0.682, 0.931]. Sample 6000: 84, 71 → 0.845 [0.753, 0.907].
- Elusion sample 1500 of discard: 6 responsive (0.0040) → 0.785 [0.626, 0.888].
- 2000 repeated 1500-doc samples: Wilson interval covered true recall 97.0% of the time, median width 0.273.

Part 2: 300 synthetic contracts, 606 gold clauses, 737 predicted spans (85% of clauses found; each boundary exact half the time, else off by up to 8 tokens; spurious highlights Poisson(0.8) per contract; confidences beta(5,2) for true finds, beta(2,4) for spurious).
- Jaccard ≥ 0.5: TP 496 FP 241 FN 110, precision 0.673, recall 0.818.
- Exact boundaries: TP 138 FP 599 FN 468, precision 0.187, recall 0.228.
- Precision at 60% recall 0.966; at 80% recall 0.845; max recall 0.818, so 90% recall unreachable.

Design change after seeing results (disclose in article): in the first run, boundary jitter was up to ±12/±15 tokens, no threshold reached 80% recall and exact match scored almost nothing (1 TP); the final script lets each boundary be exact half the time and otherwise off by up to 8 tokens.

## Exercises

1. (Understanding) Why do TAR evaluations focus on recall, and why can't recall be read off the reviewed documents? — Missing responsive documents is the main risk in production (completeness); the reviewed set shows only what was found; the denominator (all responsive documents) lies partly in the unreviewed pile, so it must be estimated by sampling.
2. (Hand calculation) Review finds 600 responsive documents; 40,000 unreviewed; elusion sample of 1,000 discarded documents contains 5 responsive. Estimate recall. — ê = 0.005; estimated missed = 40,000 × 0.005 = 200; recall ≈ 600/800 = 0.75. With 0 found in the sample the point estimate is 1.0 but the interval is not: Wilson upper bound for 0/1000 ≈ 0.0038 → up to 153 missed → recall lower bound ≈ 600/753 ≈ 0.80.
   Check: Wilson upper for x=0, n=1000: (z²/2n + z·sqrt(z²/4n²))/(1+z²/n) = (0.0019208+0.0019208)/1.0038416 ≈ 0.003827 → 153.1 missed → 600/753.1 = 0.797.
3. (Boundary) A vendor reports 95% recall measured on the documents its model flagged. What is wrong? — Recall needs all responsive documents in the denominator; measuring only flagged documents gives precision-like quantities. Also the gold standard matters: Grossman & Cormack show assessor overlap of 42–49% (TREC 4) and different gold standards change scores dramatically (Roitblat Team A F1 68.0% vs 28.1%).
4. (Boundary/counterexample) In CUAD scoring, a prediction that covers the gold clause plus a long neighbouring paragraph: does it count? — Only if word-set Jaccard ≥ 0.5; covering a 40-word clause with a 100-word span gives J = 0.4 → false positive plus false negative. Exact-boundary scoring is far harsher (toy: recall 0.228 vs 0.818).
5. (Transfer) A firm wants to use a general chatbot to draft a brief with case citations. Using Dahl et al., what controls are needed? — Hallucination rates of 58–88% on direct verifiable questions; citation task few-shot 0.27–1.00; overconfidence; acceptance of false premises; verify every citation against an authoritative database; lawyer review; retrieval may reduce but not eliminate. (No legal advice; describe what the study found.)

## Chinese terminology

| English | Chinese |
|---|---|
| legal document analysis | 法律文档分析 |
| legal NLP | 法律自然语言处理 |
| contract review | 合同审查 |
| clause extraction | 条款抽取 |
| span | 文本片段（区间） |
| e-discovery | 电子证据开示（电子取证） |
| technology-assisted review (TAR) | 技术辅助审阅 |
| exhaustive manual review | 穷尽式人工审阅 |
| responsive document | 相关（应提交）文档 |
| production request | 证据提交请求 |
| Topic Authority | 主题权威（资深律师） |
| recall / precision / F1 | 召回率 / 精确率 / F1 |
| elusion rate | 遗漏率（弃置集中的相关比例） |
| validation sample | 验证样本 |
| confidence interval / Wilson interval | 置信区间 / Wilson 区间 |
| Jaccard similarity | Jaccard 相似度 |
| precision at 80% recall | 80% 召回率下的精确率 |
| AUPR | 精确率-召回率曲线下面积 |
| hallucination | 幻觉 |
| contra-factual bias | 反事实偏差（接受错误前提） |
| calibration / ECE | 校准 / 期望校准误差 |
| pro se litigant | 自行诉讼者 |
| case citation | 案例引注 |
| benchmark | 基准 |

## Pitfalls for the writer

- No legal advice; no statements of current law. Federal Rules are mentioned only as quoted in a 2011 article.
- Grossman & Cormack: TAR recall advantage was NOT statistically significant; precision and F1 were. Do not say TAR "beats humans at recall".
- Grossman & Cormack evaluated two selected teams, and one of the authors developed the active-learning approach used by one of them (¶25: "One of the Authors was inspired...", footnote citing the Waterloo TREC paper). Say it neutrally; the authors themselves note they picked the two most effective teams and applied a Bonferroni correction.
- Dahl et al.: 58–88% is on direct, verifiable questions about randomly sampled cases, models as of late 2023; not a rate for all legal use; reference-free rates are lower bounds; newer or retrieval-augmented systems not studied.
- Name no firms. Harvey.ai appears in a Dahl footnote — do not use. No names of the sanctioned lawyer.
- CUAD's "$2 million" is an authors' estimate. "Many law firms spend approximately 50% of their time reviewing contracts" is a secondary citation (CEB 2017) — avoid or attribute.
- Elusion estimator and Wilson interval are our choices, not from the sources.

## Checker corrections (independent AI check, 2026-12-04)

- Claim 12: In LexGLUE v4, Table 3 shows TF-IDF-SVM at 74.0 micro-F1 on SCOTUS against at most 72.9 for generic Transformers, but the v4 update note (Appendix H, 09/11/2022) says corrected TF-IDF-SVM results are outperformed in most cases, even on SCOTUS. The article now reports the small margin and the note.
- Pitfall on para 25: the article says one author "was inspired to try to reproduce these results at TREC 2009" with statistical active learning (footnote to the Waterloo TREC paper); it does not say the author developed the approach for that team. The article now says one author took part in one of the evaluated efforts.
- Claim 27: the mid-20th-century pattern is reported for Supreme Court cases (Fig. 6, section 5.1.5): hallucinations were most common for the oldest and newest cases.
- Claim 26: the mapping 69% = GPT 3.5 and 72% = PaLM 2 is confirmed by the figure's label positions (bar values sit above their labels in the PDF) and by section 5.1.6, which ranks GPT 4, then GPT 3.5, then PaLM 2, then Llama 2.
- Dahl et al. model versions: gpt-4-1106-preview, gpt-3.5-turbo-0613, text-bison-001, Llama-2-13b-chat-hf (section 4.4); the article says "model versions released in 2023" rather than "late 2023".
- The example has one seed (2011), not two; the article text was corrected. The code comment now says Jaccard on token positions rather than word sets (stdout unchanged).
