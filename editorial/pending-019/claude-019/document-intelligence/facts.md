# document-intelligence — fact sheet (batch 019)

## Scope

**This article answers:** what document intelligence (document AI) is: turning scanned or digital business documents (invoices, receipts, forms, letters) into structured data. It covers the classic pipeline (OCR, then layout analysis, then field extraction), key–value and table extraction, document classification, models that combine text with position and image (LayoutLM), OCR-free models that read pixels and write structured output directly (Donut), the main benchmarks (FUNSD, CORD, SROIE, RVL-CDIP, DocVQA), how extraction is scored (field-level precision/recall/F1, exact match, normalized Levenshtein similarity, tree-edit-distance accuracy, ANLS), and why low-confidence fields go to human review. A synthetic invoice set shows a text-only extractor failing on a column layout where a position-aware extractor works, the gap between exact-match and edit-distance scores, and the review-share versus residual-error trade-off.

**Neighbouring topics (catalogue IDs):**
- Published, link: `ocr` (character recognition, CTC, text detection — do not repeat), `information-extraction` (schemas, records, provenance), `named-entity-recognition` (sequence labelling), `relation-extraction`, `text-classification` (owns the alias "document classification"), `question-answering`, `transformer`, `bert`, `vision-transformers`, `swin-transformer`, `vision-language-models`, `multimodal-fusion`, `object-detection`, `precision-recall`, `calibration-metrics`, `conformal-prediction`, `active-learning`, `data-labeling`, `application-selection` (just published), `fraud-detection` and `credit-modeling` (just published; downstream users of extracted fields).
- Batch-019 siblings, unpublished, inline code only: `legal-document-analysis`, `human-ai-teaming`, `roi-measurement`, `accessibility-ai`.

## Kind and level

`engineering`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `xu-layoutlm-2020-scoped-019` (new) | Y. Xu, M. Li, L. Cui, S. Huang, F. Wei, M. Zhou, "LayoutLM: Pre-training of Text and Layout for Document Image Understanding", KDD 2020 (ACM reference on p. 1; DOI 10.1145/3394486.3403172), arXiv:1912.13318v5 (16 Jun 2020). PDF from arxiv.org read as pdftotext (plain and layout): abstract, §1 introduction, §2 (BERT; LayoutLM model; architecture: 2-D position embedding and image embedding; pre-training MVLM and MDC; fine-tuning), §3 (pre-training data IIT-CDIP; FUNSD, SROIE, RVL-CDIP descriptions; pre-processing with Tesseract; model pre-training incl. 0–1000 virtual coordinates; task-specific fine-tuning; results and Tables 1–5 as far as the extraction preserved them), §4 related work, §5 conclusion. Table 4 (SROIE) numbers beyond the 0.9524 stated in the text and Table 5 rows beyond the first block were not recovered. |
| `kim-donut-2022-scoped-019` (new) | G. Kim, T. Hong, M. Yim, J. Nam, J. Park, J. Yim, W. Hwang, S. Yun, D. Han, S. Park, "OCR-free Document Understanding Transformer", ECCV 2022 (per the arXiv comment), arXiv:2111.15664v5 (6 Oct 2022). PDF read as pdftotext (plain and layout): abstract, §1, §2 (background; encoder Swin, decoder BART, model input, output conversion; pre-training task, IIT-CDIP and SynthDoG; fine-tuning), §3 (tasks and datasets incl. CORD, Ticket, in-service Business Card and Receipt, DocVQA; metrics field-level F1 and TED accuracy; setups; Tables 1–3; Figs. 6–9 captions; further studies), §4 related work, §5 conclusion. Not read: appendix (A.1 onward). |
| `jaume-funsd-2019-scoped-019` (new) | G. Jaume, H. K. Ekenel, J.-P. Thiran, "FUNSD: A Dataset for Form Understanding in Noisy Scanned Documents", ICDAR 2019 OST workshop (per the arXiv comment), arXiv:1905.13538v2 (29 Oct 2019). Whole 6-page PDF read (pdftotext plain and layout): abstract, §I, §II (RVL-CDIP subset, annotation, JSON format, Tables I–II, limitations), §III (text detection Table III; OCR with Levenshtein similarity Eq. 1 and Table IV; word grouping with ARI; entity labeling and linking Table VI), §IV. |
| `mathew-docvqa-2021-scoped-019` (new) | M. Mathew, D. Karatzas, C. V. Jawahar, "DocVQA: A Dataset for VQA on Document Images", WACV 2021 (per the arXiv comment), arXiv:2007.00398v3 (5 Jan 2021). Read the main paper pp. 1–8 (pdftotext plain and layout): abstract, §1, §2 related datasets, §3 (data collection from the UCSF Industry Documents Library; three-stage annotation; statistics; 9 question types), §4 (heuristics and upper bounds; LoRRA and M4C; BERT QA), §5 (metrics ANLS and accuracy; setup; Tables 1–3; Figs. 7–8), §6. Not read: the supplementary pages after p. 8 (where the ANLS formula and per-type examples are), so the article gives no ANLS formula. |

Notes from the user's Obsidian vault: none consulted.

Not read (not cited): LayoutLMv2 and LayoutLMv3 papers (LayoutLMv3 PDF was downloaded but not read, so it is not cited); the CORD paper itself (Park et al. 2019; described only through Donut's §3.1); the SROIE competition report; RVL-CDIP paper (Harley et al. 2015; described through LayoutLM and FUNSD); any table-structure-recognition paper (PubTabNet, TableFormer); vendor documentation for document-processing products. No source read evaluates human review of low-confidence fields; that part of the article rests on our toy and is labelled as such.

## Key claims

1. Xu et al. describe Document AI (Document Intelligence) as techniques for automatically reading, understanding and analysing business documents such as purchase orders, invoices, receipts, contracts and resumes, which can be digital-born or scanned. [xu §1]
2. Business documents are hard because layouts and formats vary widely, scans are poor, and templates are complex; many companies still extract data manually, with rules and workflows hard-coded per document type and updated when formats change. [xu §1]
3. Before pre-training, document work used rule-based layout analysis (bottom-up connected components, top-down X-Y cuts), then statistical machine learning, then deep networks for table detection and layout analysis. [xu §1, §4]
4. Xu et al. note that in a form the value of a key such as "Passport ID:" is much more likely to the right of or below the key than left of or above it, which is why 2-D position helps. [xu §2.2]
5. LayoutLM adds to BERT a 2-D position embedding of each token's bounding box (x0, y0, x1, y1), using one embedding table for x and one for y, with coordinates scaled to a 0–1000 "virtual" range, and an image embedding of each word's image region from a Faster R-CNN. [xu §2.3; §3.4; Fig. 2]
6. Pre-training uses a Masked Visual-Language Model (mask tokens, keep their 2-D positions, predict the tokens) and an optional multi-label document classification loss, on the IIT-CDIP Test Collection (over 6 million documents, 11 million scanned images), with word positions obtained by running Tesseract OCR. [xu §2.4; §3.1; §3.3]
7. LayoutLM treats form and receipt understanding as sequence labelling (BIESO-style tags per token) and document classification as prediction from the [CLS] token; semantic linking on FUNSD is out of scope. [xu §2.5; §3.5]
8. Digital-born documents are out of scope in LayoutLM because they are a special case where OCR is not required. [xu §1]
9. On FUNSD (word-level F1), LayoutLM-base with text, layout and image reaches 0.7927, against 0.6026 for BERT-base and 0.7072 for RoBERTa-large; on SROIE (exact-match entity F1, with ground-truth OCR to remove OCR errors) LayoutLM-large reaches 0.9524; on RVL-CDIP (accuracy) 94.42%. [xu abstract; §3.6; Tables 1, 4, 5]
10. FUNSD contains 199 real, fully annotated, scanned one-page forms (149 train, 50 test) sampled from 3,200 eligible forms of the RVL-CDIP form category; images are about 100 dpi and noisy. [jaume abstract; §II.A; Table I]
11. FUNSD totals 31,485 words (22,512 + 8,973) and 9,743 semantic entities (7,411 + 2,332); each entity has a label (question, answer, header, other), a bounding box, its words and directed links, e.g., "Registration No." (question) linked to "533" (answer). [jaume §II.C; Tables I–II; Listing 1] (LayoutLM §3.2 gives 9,707 entities; use FUNSD's own table.)
12. Jaume et al. split form understanding into word grouping, semantic entity labelling and entity linking. [jaume §III.C]
13. Jaume et al. score OCR with a Levenshtein similarity, 1 minus edit distance over the longer word's length (Eq. 1); Google Vision reached about 94.4% on correctly detected words while Tesseract reached 7.3%, which they attribute to FUNSD's resolution being below the 300 dpi Tesseract needs. [jaume §III.B; Table IV]
14. Their simple baselines reach F1 0.57 for entity labelling and 0.04 for entity linking. [jaume Table VI]
15. Commercial template tools need manually annotated zones for each template and do not scale as the number of templates grows; FUNSD aims at template-agnostic form understanding. [jaume §I]
16. FUNSD's text is mostly machine-written, while real forms often include handwriting. [jaume §II.D]
17. Kim et al. list three problems of OCR-based document understanding: the computational cost of OCR, inflexibility of OCR across languages and document types, and OCR errors that propagate to later steps. [kim abstract; §1]
18. Donut maps a document image directly to a token sequence with a Swin Transformer encoder and a BART decoder; the sequence converts one-to-one into JSON, and a wrongly structured output means the field is treated as lost. [kim §2.2]
19. Donut pre-trains by reading all text in reading order (a pseudo-OCR task) on 11M IIT-CDIP images and synthetic SynthDoG images (0.5M per language for Chinese, Japanese, Korean and English). [kim §2.3; §3.2]
20. Kim et al. score extraction with field-level F1 (a field counts only if fully correct; a single missed character fails it; no partial credit and no structure) and with a tree-edit-distance accuracy, max(0, 1 − TED(pr, gt)/TED(φ, gt)). [kim §3.1]
21. CORD has about 0.8K training, 0.1K validation and 0.1K test receipt images with 30 unique fields and nested groups (items containing name, count, price). [kim §3.1]
22. On CORD, Donut reports field F1 84.1 and TED accuracy 90.9 at 1.2 s per image, against 78.9 and 82.4 (1.7 s) for LayoutLMv2 and 78.4 and 81.3 for LayoutLM. On RVL-CDIP it reports 95.30% accuracy against 95.25% for LayoutLMv2. [kim Tables 1–2]
23. On DocVQA, Donut reports ANLS 67.5 on the test set, below LayoutLMv2-base at 78.1 and LayoutLM at 69.8; Donut can miss tiny text in large images because of input resolution. [kim Table 3; Fig. 6 caption]
24. The accuracy and speed of OCR-based models vary strongly with the OCR engine used; Donut beat LayoutLMv2's CORD accuracy with 80 training samples. [kim §3.4; Fig. 9]
25. DocVQA has 50,000 questions on 12,767 document images drawn from 6,071 documents of the UCSF Industry Documents Library, split 80/10/10; answers are typed verbatim from the document (extractive). [mathew §3.1–3.2]
26. DocVQA tags questions with 9 types (e.g., form, table/list, layout, handwritten); human performance is 94.36% accuracy (ANLS 0.981); the best baseline (BERT-large fine-tuned on SQuAD and DocVQA) reaches test ANLS 0.665 and accuracy 55.77%. [mathew abstract; §3.2; Tables 1, 3]
27. DocVQA uses ANLS as its main metric so that small mismatches from OCR errors are not severely penalised; accuracy (exact match) gives zero for any difference. [mathew §5.1]
28. In DocVQA, the answer is a substring of the serialized OCR text for about 87% of test questions, and a subsequence of OCR tokens for about 77%. [mathew Table 1; §5.3]

## Equations

Field-level precision, recall and F1 (standard; Kim et al.'s field-level F1 uses exact field match):
$$P=\frac{TP}{TP+FP},\qquad R=\frac{TP}{TP+FN},\qquad F_1=\frac{2PR}{P+R}$$
TP: predicted fields exactly equal to the gold value; FP: predicted fields with a wrong value; FN: gold fields not exactly recovered (wrong or missing).

Normalized Levenshtein similarity (Jaume et al. Eq. 1):
$$S(a,b)=1-\frac{L(a,b)}{\max(|a|,|b|)}$$
L: edit distance (insertions, deletions, substitutions); |a|: number of characters.

Tree-edit-distance accuracy (Kim et al. §3.1):
$$\text{Acc}=\max\Big(0,\;1-\frac{\mathrm{TED}(\text{pr},\text{gt})}{\mathrm{TED}(\varnothing,\text{gt})}\Big)$$
pr, gt: predicted and gold trees; ∅: the empty tree.

LayoutLM input embedding (our summary of §2.3 and Fig. 2):
$$\mathbf e_i=\mathbf E_{\text{tok}}(w_i)+\mathbf E_{\text{pos}}(i)+\mathbf X(x_0)+\mathbf Y(y_0)+\mathbf X(x_1)+\mathbf Y(y_1)$$
w_i: the i-th token; E_pos: 1-D sequence position; X, Y: shared embedding tables for horizontal and vertical box coordinates on a 0–1000 grid. The image embedding is used at fine-tuning, combined with the model output (§2.3, Fig. 2), not shown here.

## Worked example (example.py; synthetic, seed 2019 = batch number, not tuned; about 0.1 s)

- 600 invoices with three fields (invoice number, date, total) and three distractors (PO number, due date, subtotal) of the same shapes. Layout styles: 205 key-right (value to the right of its key), 193 header-row (keys in rows, values directly below), 202 key-right with an unseen key word ("Ref:" for the invoice number).
- Fake OCR: 8% of values get one look-alike swap; half the time a letter (shape breaks, confidence 0.40–0.90), half a digit (shape kept, confidence 0.55–0.95); clean values have confidence 0.75–1.00.
- Text-only extractor (read in top-left to bottom-right order, take the word after the key): precision 0.593, recall 0.527, F1 0.558, document exact match 0.247, mean normalized Levenshtein similarity (NLS) 0.590.
- Layout extractor (nearest non-key word to the right on the same line or directly below; confidence = OCR confidence, halved if the value has the wrong shape): precision 0.899, recall 0.798, F1 0.845, document exact match 0.525, mean NLS 0.854.
- By layout: key-right F1 0.901 for both; header-row F1 0.036 text-only vs 0.952 with layout.
- Review of fields with confidence < θ (missing fields always reviewed; reviewers assumed perfect): θ = 0.0: 11.2% reviewed, field accuracy 0.910, document exact 0.743, 162 wrong values accepted. θ = 0.5: 14.2%, 0.940, 0.827, 108. θ = 0.7: 18.2%, 0.980, 0.940, 36. θ = 0.8: 34.6%, 0.989, 0.968, 19. θ = 0.9: 68.4%, 0.996, 0.987, 8.

Interpretation: reading order destroys key–value adjacency in the header-row layout, so text-only extraction fails there; positions recover it. Unseen key words hurt both (recall below precision). Exact-match F1 counts a one-character OCR slip as a full miss, while NLS gives it partial credit, so NLS is much higher for the text-only extractor's near misses. Review buys accuracy at a rising cost: going from θ = 0.7 to 0.9 almost quadruples reviewed fields (18.2% → 68.4%) to remove 28 of the remaining 36 wrong values, because shape-preserving digit swaps can carry high OCR confidence.

## Exercises (with answers)

1. (Understanding) Why does a model need positions to pair keys and values in a form, and what does LayoutLM add to BERT for this? Answer: the value is usually right of or below its key, but a serialized reading order can put other words between them (in the toy, header-row F1 0.036 text-only vs 0.952 with positions). LayoutLM adds embeddings of each token's bounding box (x0, y0, x1, y1) on a 0–1000 grid, and an image embedding of the word region.
2. (Hand calculation) An extractor gets 270 fields exactly right, 30 wrong and leaves 40 empty, out of 340 gold fields. Compute P, R, F1. Then: OCR reads the date "2025-03-18" as "2025-08-18". What is its field score and its normalized Levenshtein similarity? Answer: P = 270/300 = 0.900; R = 270/340 = 0.794; F1 = 2(0.9)(0.794)/(1.694) = 0.844. One substitution in 10 characters: exact match 0 (a full miss), S = 1 − 1/10 = 0.9.
3. (Boundary/counterexample) A team sets a review threshold of 0.7 and assumes all accepted fields are correct. Why can that fail? Answer: confidence measures how sure the OCR or model is, not truth. Shape-preserving errors (a digit swapped for another digit) can come with high confidence; in the toy 36 wrong values pass at θ = 0.7, and 8 still pass at 0.9 while 68.4% of fields go to review. Check calibration on labelled samples, add consistency checks (subtotal + tax = total), and audit accepted fields.
4. (Evidence judgment) "Donut beats OCR-based models, so OCR pipelines are obsolete." Answer: not supported. Donut's own tables show it ahead on CORD (F1 84.1 vs 78.9 for LayoutLMv2) and level on RVL-CDIP (95.30 vs 95.25), but behind on DocVQA (ANLS 67.5 vs 78.1), and it can miss tiny text at limited resolution. Results on a few benchmarks also depend on the OCR engine used for the baselines.
5. (Transfer/method choice) A bank wants to extract fields from loan application PDFs that are mostly digital-born, with a few fixed templates, and must keep every value auditable. What approach? Answer: digital-born PDFs often carry their text and positions, so OCR may be unnecessary (LayoutLM treats them as a special case without OCR); with few fixed templates, rules or a layout-aware extractor with provenance (word boxes) is simpler and auditable; route low-confidence and inconsistent fields to review; reserve OCR-free generation for varied scanned documents where OCR errors dominate, and log the source region for each value. See also `legal-document-analysis`.

## Chinese terminology

| English | Chinese |
|---|---|
| document intelligence / document AI | 文档智能 / 文档 AI |
| business document | 商业文档 |
| digital-born document | 原生数字文档 |
| scanned document | 扫描文档 |
| optical character recognition (OCR) | 光学字符识别（OCR） |
| layout analysis | 版面分析 |
| reading order | 阅读顺序 |
| bounding box | 边界框 |
| key–value pair | 键值对 |
| field | 字段 |
| table extraction | 表格抽取 |
| document classification | 文档分类 |
| form understanding | 表单理解 |
| entity labelling / entity linking | 实体标注 / 实体链接 |
| word grouping | 词语分组 |
| 2-D position embedding | 二维位置嵌入 |
| image embedding | 图像嵌入 |
| masked visual-language model | 掩码视觉语言模型 |
| sequence labelling | 序列标注 |
| OCR-free model | 免 OCR 模型 |
| encoder / decoder | 编码器 / 解码器 |
| synthetic document generator | 合成文档生成器 |
| field-level F1 | 字段级 F1 |
| exact match | 精确匹配 |
| edit (Levenshtein) distance | 编辑距离（Levenshtein 距离） |
| normalized Levenshtein similarity | 归一化 Levenshtein 相似度 |
| tree edit distance | 树编辑距离 |
| ANLS | 平均归一化 Levenshtein 相似度（ANLS） |
| human review | 人工复核 |
| confidence | 置信度 |
| template | 模板 |

## Pitfalls for the writer

- Benchmark numbers come from each paper's own tables and setups (different OCR engines, model sizes, data); do not rank models across papers as if under one protocol.
- LayoutLM's SROIE number used ground-truth OCR; say so.
- FUNSD entity count: 9,743 from FUNSD's table (LayoutLM says 9,707).
- The ANLS formula was not read (it is in the DocVQA supplementary); describe ANLS only as an edit-distance-based score designed to tolerate small OCR mismatches.
- Donut is ECCV 2022 per the arXiv comment; LayoutLM is KDD 2020 per its ACM reference; FUNSD ICDAR 2019 workshop and DocVQA WACV 2021 per their arXiv comments.
- Human review of low-confidence fields is not evaluated in any read source; the trade-off numbers come only from the toy, with perfect reviewers assumed.
- The LayoutLM embedding equation is our summary of the paper's description and figure.
- `ocr` is a published article; do not re-explain CTC or text detection, link it.

## Checker corrections (independent AI check, 2026-12-04)

- Claim 3 and the history section: LayoutLM §4 says document analysis and recognition research dates to the early 1990s and groups methods into rule-based, conventional machine-learning and deep-learning approaches; it does not say rule-based methods dominated in the early 1990s. The article now follows the paper's wording.
- The statement that a generative decoder can write a value absent from the page, while an extractive pipeline cannot, is not from any read source; the article now marks it as reasoning and adds that an extractive pipeline can still copy misread text.
- The DocVQA v3 PDF lists three authors (Mathew, Karatzas, Jawahar); the arXiv listing page also names R. Manmatha. The source row follows the PDF read.
