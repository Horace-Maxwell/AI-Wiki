# ai-search-products — fact sheet (batch 019)

## Scope

**This article answers:** how a search product that uses machine learning and language models is put together and judged as a product. It covers (1) the staged pipeline: query handling, cheap first-stage retrieval (word-based and embedding-based), a costlier reranker, and optionally a generated answer with in-line citations built on retrieved passages (retrieval-augmented generation); (2) offline quality: graded relevance judgments and nDCG@k; (3) quality of generated answers: verifiability, citation recall and citation precision (Liu, Zhang & Liang 2023); (4) online quality: click metrics, A/B tests and interleaving, and why interleaving needs far less traffic (Chapelle et al. 2012); (5) latency and cost budgets; (6) failure modes. A synthetic example prints nDCG@10 for each stage, a rerank-depth trade-off, citation scores of a scripted answer, and an A/B versus interleaving sample-size comparison.

**Neighbouring topics (catalogue IDs):**
- Published, link: `information-retrieval`, `bm25`, `dense-retrieval`, `hybrid-search`, `cross-encoder-reranking`, `learning-to-rank`, `query-expansion`, `ranking-metrics`, `retrieval-metrics`, `search-relevance-judgments`, `implicit-feedback`, `rag`, `rag-evaluation` (citation precision/coverage in RAG evaluation — do not repeat its framework; this article uses Liu et al.'s audit), `llm-hallucinations`, `human-evaluation`, `llm-as-judge`, `randomized-experiments`, `statistical-power`, `inference-latency`, `ai-cost-models`, `deployment-strategies` (team-draft interleaving alias lives there).
- Batch-019 sibling, unpublished: `product-experimentation` (inline code only).

## Kind and level

`engineering`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `liu-verifiability-2023-scoped-019` (new) | N. F. Liu, T. Zhang, P. Liang, "Evaluating Verifiability in Generative Search Engines", arXiv:2304.09848v2 (23 Oct 2023; arXiv comment: to appear in Findings of EMNLP 2023). pdftotext; read the whole main text: abstract, §1 (Fig. 1), §2.1–2.5 (task formulation, fluency and perceived utility, citation recall with AIS, citation precision with full/partial/no support, Fig. 2, footnote 4, citation F1), §3.1–3.3 (systems, Table 1 abstention, 12 query distributions, 1450 queries per system, annotation protocol, 34 annotators, agreement), §4.1–4.4 (results, Table 2, Figs. 3–4 captions), §5 related work, §6 conclusion, Limitations. Not read: appendices A–H. |
| `chapelle-interleaving-2012-scoped-019` (new) | O. Chapelle, T. Joachims, F. Radlinski, Y. Yue, "Large-Scale Validation and Analysis of Interleaved Search Evaluation", ACM TOIS 30(1), Article 6, Feb 2012, 41 pp., DOI 10.1145/2094072.2094078; author PDF on a Cornell site. pdftotext; read: abstract, §1, §3.2 Team-Draft Interleaving (Eqs. 5–6, the 49/49/2 bias example) and the Δ_AB statistic (Eq. 4) at the end of §3.1, §4.5 statistical methodology (Algorithm 3), §5 opening, §5.3–5.4, §6 opening and §6.3 summary, §7 opening, §7.1 text (Table X paragraph), §7.2 summary, §8 opening and §8.2 summary, §11 opening and §11.1 click versus relevance, §12 conclusions. Not read: §2, §3.1 algorithm detail, §4.1–4.4 engine set-ups, tables' numbers, §§9–10 detail, §11.2–11.3. |
| `kohavi-controlled-experiments-2009-scoped-017` (reuse, row unchanged) | Author PDF re-downloaded 2026-12-04. Read for this topic: §2.4 Behavior-Based Search at Amazon (pp. 146–148), §3.2 hypothesis testing and sample size incl. Eq. 2 n = 16σ²/Δ² and examples 3.2.1–3.2.2 (pp. 151–153), §6.1.2 "Speed matters" (p. 173). |
| `rag-first-2020` (reuse, row unchanged) | Lewis et al., arXiv:2005.11401v1, re-downloaded 2026-12-04. Read for this topic: abstract, §1 (pp. 1–2, provenance, updating knowledge, hallucinations; replaceable non-parametric memory), §2–2.5 (retriever DPR bi-encoder with MIPS/FAISS, BART-large 400M generator, RAG-Sequence and RAG-Token, training with fixed document index, decoding), §3 opening (Dec 2018 Wikipedia, 21,015,324 100-word chunks, HNSW index, k ∈ {5, 10}). |
| `monobert-first-2019` (reuse, row unchanged) | Nogueira & Cho, arXiv:1901.04085v1, re-downloaded 2026-12-04. Read pp. 1–3: abstract, §1, §2 (three-stage pipeline: BM25 top ~1000, re-ranking, top 10 or 50 to answer generation; BERT input truncation to 512 tokens; binary cross-entropy), Table 1 (MS MARCO dev MRR@10: BM25 16.7, BERT Large 35.8), §3.1 (training ~70 hours on TPU, 400k iterations). |
| `jarvelin-kekalainen-rn2002-2` (reuse, row unchanged) | Tampere research note, re-downloaded 2026-12-04. Read PDF pp. 1, 6–10: §2.2 DCG with log-base-b discount from rank 2 on (Eq. 2, b = 2 example), ideal vector from the recall base (Eq. 4), §2.3 normalisation (Eq. 5), avg-pos (Eq. 6), start of §2.4. |

Not read (not cited): Radlinski et al. 2008 (shared row exists; not re-read for this topic); Rashkin et al. AIS paper; Joachims 2002; any product documentation of commercial search engines.

Notes consulted for orientation only: none from the user's Obsidian vault.

## Key claims

1. Nogueira & Cho describe a three-stage question-answering pipeline: a standard method such as BM25 retrieves many candidates (for example a thousand), a more computationally intensive model re-ranks them, and the top ten or fifty feed an answer-generation module. [monobert §2]
2. Their BERT re-ranker reads the query and passage together (truncated to 512 tokens) and outputs a relevance probability; on MS MARCO dev it reached MRR@10 35.8 (BERT Large) against 16.7 for BM25. These are 2019 conditions, not current rankings. [monobert §2, Table 1]
3. Retrieval-augmented generation (RAG) combines a retriever, which returns top-k passages for a query, with a sequence-to-sequence generator that conditions on them; Lewis et al. used a DPR bi-encoder with maximum inner product search over a FAISS index and BART-large (400M parameters). [rag §2.1–2.3]
4. Lewis et al. motivate retrieval by limits of purely parametric models: they cannot easily revise their memory, give little insight into predictions and may hallucinate; retrieval memory can be revised, expanded and inspected, and replacing the index updates the model's knowledge. [rag abstract, §1]
5. They split Wikipedia (Dec 2018) into 21,015,324 disjoint 100-word chunks, kept the document encoder and index fixed during fine-tuning, and retrieved k ∈ {5, 10} documents. [rag §2.4, §3]
6. Järvelin & Kekäläinen define discounted cumulated gain: a document's graded score is divided by the log of its rank (base b, no discount at rank 1), and the cumulated vector is normalised by the ideal vector built from all known relevant documents (the recall base), giving nDCG in [0, 1]. [jk §2.2–2.3, Eqs. 2, 4, 5]
7. Liu et al. define a generative search engine as one that answers a query with a generated response containing in-line citations, and call verifiability a prerequisite of trustworthiness: every statement fully supported by its citations, and every citation supporting its statement. [liu abstract, §1]
8. Citation recall is the share of verification-worthy statements fully supported by their associated citations, judged with the AIS framework ("According to cited webpages, s"); citation precision is (T_fs + T_ps)/N, where partial citations count only when the union of citations fully supports the statement and no single citation does; citation F1 is the harmonic mean. [liu §2.3–2.5, Fig. 2, footnote 4]
9. They treat almost every statement about the external world as verification-worthy, and use sentences as statements, noting that one sentence may hold several claims. [liu §2.1, §2.3, Limitations]
10. They audited Bing Chat, NeevaAI, perplexity.ai and YouChat on 1450 queries each from 12 query distributions; responses were scraped between late February and late March 2023; 34 annotators on Mechanical Turk judged each response once, with three-way annotations on 250 pairs showing over 82% pairwise agreement. [liu §3]
11. Averaged over systems, responses were rated fluent (4.48 of 5) and useful (4.50), yet only 51.5% of generated sentences were fully supported by citations and only 74.5% of citations supported their sentence. [liu §4.1–4.2]
12. Systems differed widely: average citation recall ranged from 68.7 (perplexity.ai) to 11.1 (YouChat), precision from 89.5 (Bing Chat) to 63.6 (YouChat); NeevaAI abstained on 22.7% of queries. These are March 2023 snapshots. [liu §4.2, Table 1]
13. Liu et al. hypothesise that citation recall is driven by the relevance of retrieved pages: without evidence that answers the query, systems generate unsupported statements; recall was lowest on open-ended essay questions (44.3). [liu §4.2]
14. Citation precision was inversely correlated with perceived utility across systems (r = −0.96); they attribute this to copying or close paraphrasing from cited pages (higher BLEU/BERTScore similarity went with higher precision, r = 0.80). [liu §4.3–4.4]
15. Verifiability is not factuality: it lets readers check sources rather than certifying truth, and users may not bother to check. [liu Limitations]
16. Interleaving merges two rankings into one list shown to the user, designed to be fair so that clicks can be read as a preference between the rankings; it is a paired comparison. [chapelle §1]
17. In Team-Draft Interleaving, the two rankings act as team captains taking turns (order randomised each round) to add their highest remaining document; clicks are credited to the team that contributed the clicked document, and more clicks means a win. A random clicker produces equal preferences in expectation. [chapelle §3.2]
18. Results are summarised by Δ_AB = (wins(A) + ties/2)/(wins(A) + wins(B) + ties) − 0.5; queries without clicks are ignored. [chapelle Eq. 4]
19. Team-Draft can still return the wrong preference: with 49% of users wanting a, 49% b and 2% c, ranking (a, b, …) satisfies 98% in the top two but ranking (b, c, …) wins 51% of comparisons when users click only the first relevant result. [chapelle §3.2]
20. Using data from Yahoo!, Bing and ArXiv.org search, interleaving preferences agreed with expert judgments whenever both were statistically significant, and their magnitude correlated with NDCG differences. [chapelle §5.4, §12]
21. Many absolute click metrics did not agree with interleaving or with judgments; Clicks@1 agreed best. [chapelle §6.3, §12]
22. Interleaving needed roughly 1–2 orders of magnitude less data than absolute metrics, on the order of thousands to tens of thousands of queries for small differences; they conjecture it is more sensitive because it is paired on queries and users and elicits a direct preference. [chapelle §7.2, §12]
23. Clicks from about ten interleaved queries gave the evaluation power of one manually judged query. [chapelle §8.2, §12]
24. Clicks measure users' expectation of relevance from the snippet, not the relevance of the landing page, and users may click trusted brands; expert judgments are not ground truth either. [chapelle §5, §11.1]
25. Kohavi et al.'s minimum sample size per variant for 95% confidence and 80% power is n = 16σ²/Δ², where σ² is the metric's variance and Δ the change to detect; replace 16 by 21 for 90% power. Halving the detectable change multiplies n by four. [kohavi §3.2, Eq. 2, §3.2.2]
26. Kohavi et al. report a controlled experiment at Amazon on Behavior-Based Search (surfacing items bought after a query); a talk disclosed that it increased revenue by 3%. [kohavi §2.4]
27. "Speed matters": they relay reports that 100 ms more cost Amazon 1% of sales (Linden), that 500 ms more at Google cut revenue by 20% (a talk by Mayer), and that slowing a Microsoft Live Search results page by one second cut queries per user by 1% and ad clicks by 1.5% (2.5% and 4.4% at two seconds). They advise checking that a losing feature is not losing because it is slower. [kohavi §6.1.2]

## Equations

1. nDCG@k (common log2(i+1) variant; Järvelin & Kekäläinen's original divides by log_b(i) from rank 2 on):
$$\mathrm{DCG@}k=\sum_{i=1}^{k}\frac{g_i}{\log_2(i+1)},\qquad \mathrm{nDCG@}k=\frac{\mathrm{DCG@}k}{\mathrm{IDCG@}k}$$
g_i graded relevance of the document at rank i; IDCG@k the DCG of the ideal ordering of all judged documents.

2. Citation recall and precision (Liu et al. §2.3–2.4):
$$\mathrm{CR}=\frac{n_{\mathrm{sup}}}{n_{\mathrm{stmt}}},\qquad \mathrm{CP}=\frac{T_{fs}+T_{ps}}{N}$$
n_sup statements fully supported by their citations, n_stmt verification-worthy statements, T_fs citations fully supporting, T_ps partially supporting citations that count (union full, no single full), N all citations.

3. Interleaving statistic (Chapelle et al. Eq. 4):
$$\Delta_{AB}=\frac{\mathrm{wins}(A)+\tfrac12\,\mathrm{ties}(A,B)}{\mathrm{wins}(A)+\mathrm{wins}(B)+\mathrm{ties}(A,B)}-0.5$$

4. Sample sizes (Kohavi Eq. 2 per arm; the paired analogue is our derivation, half the constant because there is one sample and no second arm):
$$n_{\mathrm{AB}}=\frac{16\,\sigma^{2}}{\Delta^{2}},\qquad n_{\mathrm{IL}}\approx\frac{8\,\sigma_s^{2}}{\mu_s^{2}}$$
σ² variance of the per-user metric, Δ difference between arms; s ∈ {+1, 0, −1} the per-query interleaving outcome with mean μ_s and variance σ_s².

## Worked example (example.py; numpy only, seed 1906, < 1 s)

Synthetic corpus: 300 topics × 3 concepts; each concept has two synonym words; 3000 documents of 40 words; documents prefer one synonym (85%); 60 two-word queries with a random synonym; relevance graded 0–3 by construction (same topic = 1, plus 1 per query concept covered). BM25 (k1 1.2, b 0.75); "embedding" = idf-weighted mean of word vectors in which synonyms share a concept vector; hybrid = reciprocal rank fusion (k = 60); reranker = true grade + Gaussian noise sd 0.6 (simulated cross-encoder).

- Mean nDCG@10: BM25 0.680; embedding 0.541; hybrid 0.704; hybrid + rerank top 50 0.865.
- Rerank depth k (assumed 1.5 ms per candidate): k = 10: nDCG@10 0.740, share of grade ≥ 2 documents in candidates 0.585, ~15 ms; k = 20: 0.814, 0.689, ~30 ms; k = 50: 0.865, 0.790, ~75 ms; k = 100: 0.877, 0.823, ~150 ms.
- Scripted answer from the top 3 passages (one statement per query concept, cites the right passage 85% of the time when one exists; an extra related claim 30% of the time; one two-fact statement): BM25: citation recall 0.903, precision 0.877, F1 0.890; hybrid + rerank: 0.923, 0.910, 0.916.
- Online: single-click cascade users (attractiveness 0.05/0.2/0.45/0.7 by grade). Clicks@1: A (reranked) 0.683, B (BM25) 0.653 → about 3847 users per arm, 7694 total. Team-draft interleaving: A wins 0.527, B wins 0.463, no click 0.009 → about 1927 queries. Ratio 4.0. Simulated power at those sizes: A/B 0.81, interleaving 0.82.

## Exercises (with answers)

1. **Understanding.** Why does a search product use a cheap retriever and then a costly reranker instead of running the best model over everything? *Answer:* The costly model reads each query–document pair, so its cost grows with the number of candidates; the cheap stage narrows thousands of documents to a short list (Nogueira & Cho rerank BM25's top ~1000). The reranker can only reorder what the first stage found: in the toy, at k = 10 only 0.585 of good documents are even candidates.
2. **Hand calculation.** A ranking has grades (3, 0, 2) in the top three; the ideal is (3, 2, 0). nDCG@3 with log2(i+1)? *Answer:* DCG = 3/1 + 0/1.585 + 2/2 = 4.000; IDCG = 3 + 2/1.585 + 0 = 4.262; nDCG ≈ 0.939. Citation part: an answer has 4 statements, 3 fully supported by their citations → CR = 3/4 = 0.75. It has 6 citations: 4 fully support their statement, 1 partially supports a statement that another citation already fully supports (does not count), 1 supports nothing → CP = 4/6 ≈ 0.667.
3. **Boundary / evidence.** A system has citation precision 0.95. Is it trustworthy? *Answer:* Not necessarily: precision ignores unsupported statements without citations (recall), verifiability is not factuality, and Liu et al. found high precision can come from copying text that does not answer the query (r = −0.96 with perceived utility).
4. **Sample size.** Clicks@1 is 0.30 in control; you want to detect 0.31. *Answer:* σ² ≈ 0.30 × 0.70 = 0.21; n = 16 × 0.21 / 0.01² = 33,600 per arm. To detect 0.32 instead: n = 8,400 (a quarter).
5. **Transfer / method choice.** A team wants to compare two rerankers with little traffic and no budget for judges. *Answer:* Interleaving: paired, roughly 1–2 orders of magnitude less data than absolute click metrics in Chapelle et al. (4.0 times less in the toy), but clicks reflect snippets and trust, and Team-Draft has known biases; confirm with a small judged set and an A/B test on business metrics (incl. latency) before launch.

## Chinese terminology

search product 搜索产品; generative search engine 生成式搜索引擎; query understanding 查询理解; first-stage retrieval 第一阶段检索; reranking 重排序 (as in cross-encoder-reranking zh); cross-encoder 交叉编码器; bi-encoder 双编码器; embedding 嵌入; hybrid search 混合检索; reciprocal rank fusion 倒数排名融合; candidate 候选; relevance judgment 相关性标注; graded relevance 分级相关性; nDCG 归一化折损累计增益（nDCG）; recall base 相关文档全集; retrieval-augmented generation 检索增强生成; in-line citation 行内引用; verifiability 可验证性; citation recall 引用召回率; citation precision 引用精确率 (as in rag-evaluation zh); perceived utility 感知有用性; fluency 流畅度; abstention 拒答; A/B test A/B 测试; interleaving 交错评估 / 交错比较 (deployment-strategies zh uses 交错比较); team-draft interleaving 组队选秀式交错; click model 点击模型; cascade model 级联模型; statistical power 统计功效; sample size 样本量; latency budget 延迟预算; tail latency 尾延迟.

## Pitfalls for the writer

- Liu et al.'s numbers are a March 2023 audit of four named systems; do not present them as current properties of those products.
- Kohavi's speed figures are second-hand reports (Linden; a talk by Mayer; Kohavi 2007); attribute them as relayed.
- The paired-sample constant 8 is our analogue of Kohavi's 16, not from Chapelle et al.; Chapelle's 1–2 orders of magnitude is their field result; the toy's 4.0 depends on our click model.
- The reranker in the toy sees the true grade plus noise: it shows the role of a reranker, not how well any real cross-encoder works.
- The citation simulation builds in that better retrieval helps; it illustrates Liu et al.'s hypothesis, it does not test it.
- No source read on query understanding beyond pipelines; keep it short and link query-expansion.
- Latency per candidate (1.5 ms) is invented.

## Checker corrections (2026-12-04)

- Claim 12 and the pitfall note say "March 2023 snapshots": Liu et al. §3 say responses were scraped between late February and late March 2023. The article and quiz now say so.
- Claim 13: Liu et al. §4.2 say systems "struggle" with citation recall on the AllSouls essay questions (average 44.3); the read text does not establish that this is the lowest of all query distributions. The article now says recall was low there.
- Claim 2: the 35.8 MRR@10 is the BERT Large row on the MS MARCO development set; the article now names the model size and the split.
