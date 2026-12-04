# benchmark-contamination — fact sheet (batch 018)

## Scope

**This article answers:** what benchmark contamination is at the scale of large language models (benchmark test items, or close copies, appearing in a web-scale pretraining corpus); how it happens (web crawls that include benchmark files, mirrors and reposts, pages the benchmark was built from, code problems published with solutions); how it is detected with and without access to the corpus (n-gram overlap and the clean-vs-dirty comparison as in GPT-3; membership-inference style scores such as Min-K% Prob; guided completion prompts; time splits and freshly collected look-alike test sets); what evidence exists that it inflates scores (GSM1k vs GSM8k; LiveCodeBench time windows; GPT-3's own flagged benchmarks); and what mitigations exist (hidden or delayed-release test sets, canary strings, refreshed benchmarks, decontamination reports), with their limits.

**Neighbouring topics (catalogue IDs):**
- Published, link: `data-leakage` (train–test contamination in general, duplicates across splits, target leakage — do not repeat its taxonomy), `data-deduplication` (near-duplicate detection pipelines, candidate generation vs removal decision — this article only uses overlap as a contamination test), `ai-benchmarks-history`, `model-evaluation`, `language-evaluation`, `reasoning-evaluation` (fresh variants, hidden tests do not prove absence of contamination), `train-test-splits`, `overfitting`, `pretraining-objectives`, `bootstrap`.
- Batch-018 or later, inline code only: `benchmark-design`, `evaluation-reporting`, `llm-as-judge`, `human-evaluation`, `membership-inference`, `out-of-distribution`.

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `brown-gpt3-2020-v4` (reuse, unchanged row) | Brown et al., "Language Models are Few-Shot Learners", arXiv:2005.14165v4 (22 Jul 2020), pdftotext. Read §4 "Measuring and Preventing Memorization Of Benchmarks" (PDF pp. 29–33, incl. Fig. 4.1 and Fig. 4.2 captions) and Appendix C "Details of Test Set Contamination Studies" (pp. 43–45, incl. Table C.1 and its caption). Not read for this topic: the rest of the paper. |
| `shi-min-k-prob-2023-scoped-018` (new) | Shi, Ajith, Xia, Huang, Liu, Blevins, Chen, Zettlemoyer, "Detecting Pretraining Data from Large Language Models", ICLR 2024, arXiv:2310.16789v3 (9 Mar 2024). Read abstract, §1, §2 (2.1–2.2 WikiMIA), §3 (Eq. 1), §4 (Table 1, k = 20 choice, Fig. 2 captions), §5 (books case study), §6 (downstream contamination: setup, Table 3, Table 4, Fig. 5 captions), §7 opening and §7.2.1. Not read: §7.2.2 onward, §8 related work, §9, appendices. |
| `golchin-time-travel-2023-scoped-018` (new) | Golchin & Surdeanu, "Time Travel in LLMs: Tracing Data Contamination in Large Language Models", ICLR 2024, arXiv:2308.08493v3 (21 Feb 2024). Read abstract, §1–§6 (approach, guided vs general instruction, Algorithms 1–2, §3.3 controlled contamination study, Tables 1–3, Table 4 first rows, results and conclusion), footnotes 1–9. Not read: appendices A–G. |
| `zhang-gsm1k-2024-scoped-018` (new) | Zhang et al. (Scale AI), "A Careful Examination of Large Language Model Performance on Grade School Arithmetic", NeurIPS 2024 Datasets and Benchmarks, arXiv:2405.00332v4 (22 Nov 2024). Read abstract, §1–§6 (construction, quality checks, difficulty matching, human differentiation and solve rates, evaluation setup, lessons 1–4 incl. Eq. 1 and the Spearman correlation). Not read: appendices (incl. the full results table in App. F and figures beyond captions). |
| `jain-livecodebench-2024-scoped-018` (new) | Jain et al., "LiveCodeBench: Holistic and Contamination Free Evaluation of Large Language Models for Code", arXiv:2403.07974v2 (6 Jun 2024). Read abstract, §1 (principles, findings), §2, §3 (curation, Table 1), §4, §5.1 "Avoiding Contamination", first paragraphs of §5.2. Not read: rest of §5.2, §6 onward, appendices; figure values only through captions and text. |
| `srivastava-bigbench-2022-scoped-018` (new) | Srivastava et al., "Beyond the Imitation Game: Quantifying and extrapolating the capabilities of language models", arXiv:2206.04615v3 (12 Jun 2023; acknowledgments thank TMLR reviewers). Read only the abstract and §2.4 "Include a canary string in all documents about BIG-bench". Nothing else read. |

Notes consulted for orientation only: none from the user's Obsidian vault.

Not read (not cited): GPT-2 paper's overlap analysis (named in GPT-3 §4 only); OpenAI GPT-4 technical report; Sainz et al. 2023 blog post; Magar & Schwartz 2022; Recht et al. 2019 (ImageNet re-collection, named in GSM1k §2 only); Llemma paper; Guo et al. 2024 DeepSeek-Coder.

## Key claims

1. GPT-3's authors note that because the training data come from the internet, the model may have been trained on some benchmark test sets, and that detecting test contamination at internet scale had no established best practices. [brown §4 p. 29]
2. Earlier work had found overlap too: a Common Crawl language model paper removed a training document overlapping an evaluation set, and GPT-2 did post-hoc overlap analysis finding modestly better performance on overlapping data but little effect on reported results because only a few percent was contaminated. [brown §4 pp. 29–31]
3. GPT-3 tried to remove overlaps before training, but a bug left part of the detected overlap in; retraining was too costly, so they measured the effect instead. [brown §4 p. 31; App. C p. 44]
4. GPT-3's filtering used 13-gram overlaps (lowercased, whitespace-delimited words without punctuation), removed a 200-character window around each collision, discarded documents split into more than 10 pieces, and ignored 13-grams that matched more than 10 training documents because most were common phrases or legal boilerplate. [brown App. C pp. 43–44]
5. For the analysis, an example was "dirty" if any N-gram overlapped any training document and "clean" otherwise; N was the 5th-percentile example length in words, at least 8 for non-synthetic tasks and at most 13; very short tasks used 2-grams. [brown App. C p. 44; §4 p. 32]
6. Logic of the clean-vs-dirty comparison: if the clean-subset score is close to the full score, contamination does not have a significant effect on the reported result; if it is lower, contamination may be inflating results. [brown §4 p. 31; App. C p. 44]
7. Results: potential contamination was often high (a quarter of benchmarks over 50% flagged), but in most cases performance changed only negligibly, with no evidence that contamination level and performance difference were correlated; the authors concluded either the method overestimated contamination or contamination had little effect. [brown §4 p. 31, Fig. 4.2]
8. The overlap test gives many false positives when the web holds the source passage but not the answers: >90% of QuAC, SQuAD2 and DROP examples were flagged, yet inspected overlaps contained source text only, not question–answer pairs. [brown §4 p. 32; App. C p. 44 (DROP 94% dirty)]
9. PIQA: 29% flagged, a 3-point absolute (4% relative) drop on the clean subset; a 25× smaller model showed a similar drop, so the authors suspected statistical bias (copied examples may be easier) rather than memorization, and marked the result with an asterisk. Winograd: 45% flagged, 2.6% drop, 132 schemas actually present in training data. [brown §4 p. 32]
10. Several Wikipedia language-modelling benchmarks and the Children's Book Test were almost entirely in the training data, so GPT-3 did not report them; Penn Tree Bank, being older, was unaffected. [brown §4 p. 33]
11. Key limitation the authors state: the clean subset may not come from the same distribution as the original set, so memorization could be masked or mimicked by a difficulty difference. [brown §4 p. 33]
12. Golchin & Surdeanu distinguish direct contamination (ingesting the official dataset) from indirect contamination via copies elsewhere on the web, which is nearly impossible to control; they note dataset copies hosted online against licence terms. [golchin §1 and footnote 2]
13. Their "guided instruction" gives a model the dataset name, the split and a random-length first part of an instance (with its label) and asks for the rest; a "general instruction" omits dataset and split names. Contamination is suggested when guided completions overlap the reference more (Algorithm 1, bootstrap test on ROUGE-L/BLEURT) or when a GPT-4 few-shot judge finds at least one exact or two near-exact matches among 10 instances (Algorithm 2). [golchin §3.1–3.2]
14. Algorithm 2 matched human judgments in 14/14 partitions for GPT-4 and 13/14 for GPT-3.5; Algorithm 1 with ROUGE-L was at chance (7/14) on GPT-3.5. Human evaluation found GPT-4 had seen AG News, WNLI and XSum test partitions. [golchin §5, Table 3]
15. Shi et al. frame pretraining-data detection as membership inference with black-box access to token probabilities and no access to the pretraining distribution; pretraining sees each example few times, which makes detection harder than for fine-tuning. [shi §1, §2.1]
16. Min-K% Prob takes the k% of tokens with the lowest probability under the model and averages their log-likelihood; a high value suggests the text was in the training data. The hypothesis: unseen text tends to contain a few outlier low-probability tokens. They chose k = 20 from a small sweep. [shi §3 Eq. 1, §4.3]
17. On WikiMIA, Min-K% Prob averaged AUC 0.72, 7.4% above the best baseline (perplexity); detection improved with model size and text length. [shi §4.3–4.4, Table 1]
18. In a controlled study that inserted 200 examples each of four downstream datasets into continued-pretraining data for LLaMA-7B, Min-K% Prob averaged AUC 0.86 (perplexity 0.84); detection got harder with lower learning rate and fewer occurrences. [shi §6, Tables 3–4]
19. GSM1k: 1,205 new grade-school maths problems written by humans without language-model help, matched to GSM8k on difficulty and answer magnitude; human solve rates were similar (4.07 ± 0.93 vs 4.36 ± 1.11 problems in 15 minutes) and annotators picked the GSM1k problem out of five only 21.83% of the time (20% chance). [zhang §1, §3, §3.2.1–3.2.2]
20. Some model families showed accuracy drops of up to 8% (the paper's wording) on GSM1k relative to GSM8k, systematically across sizes; frontier models showed little or no drop. [zhang abstract, §5.1–5.2]
21. Per-character log-likelihood of generating GSM8k test items correlated with the GSM8k–GSM1k gap (Spearman 0.36, p = 0.03), suggesting partial memorization; but outliers show contamination is likely not the full story (e.g. a model with low likelihood but high overfit; models with some contamination but little overfit). [zhang §5.4, Eq. 1]
22. Overfit models still reasoned: Phi-2 dropped about 6% yet solved over half of GSM1k. [zhang §5.3]
23. GSM1k was held back from public release to avoid contamination, with a pre-committed release condition (three open models from different lineages at 95%, or June 2025); a few extra checked problems were also withheld in case API evaluation leaked the set. [zhang §1, §3]
24. The authors caution that GSM8k and GSM1k are highly similar but not identically distributed, so results approximate an ideal unreleased test. [zhang §3]
25. LiveCodeBench collects contest problems from LeetCode, AtCoder and CodeForces with release dates and, for a model, evaluates only problems released after its training cutoff; 511 problems from May 2023 to May 2024 in the version read. [jain abstract, §1, §3.1, Table 1]
26. LiveCodeBench reports stark performance drops on LeetCode problems released after the release or cutoff dates of DeepSeek, GPT-4-O and Codestral (e.g. DS-Base-33B from Pass@1 about 60 on May problems to about 0 on September LeetCode problems; Codestral 36.5 vs 28.3 before/after Feb 2024), while other models such as GPT-4-Turbo and Claude-3 showed no drastic variation. The drop appeared mainly on LeetCode, not AtCoder. [jain §1, §5.1]
27. LiveCodeBench notes that decontamination with exact and fuzzy matches is non-trivial and can be evaded by rephrasing (citing other work). [jain §1 principle 1]
28. BIG-bench task files carry a canary GUID string meant to let researchers filter the benchmark out of web-scraped training data and to diagnose post hoc whether it was trained on; publications quoting BIG-bench tasks are asked to include the string. [bigbench §2.4]

## Equations

Overlap test (GPT-3's definition, our notation):
$$\mathrm{dirty}_n(x)=\mathbf 1\big[G_n(x)\cap G_n(\mathcal D)\neq\varnothing\big]$$
G_n(x): the set of word n-grams of item x; D: the training corpus. An item is dirty if it shares at least one n-gram with any training document.

Clean-vs-dirty gap and our small-model control:
$$\Delta=\mathrm{Acc}_{\text{all}}-\mathrm{Acc}_{\text{clean}},\qquad \hat\delta=\Delta_{\text{large}}-\Delta_{\text{small}}$$
Δ: drop from the full set to the clean subset; δ̂: the large model's gap minus that of a model too small to memorize (our formalisation of GPT-3's PIQA reasoning).

Min-K% Prob (Shi et al. Eq. 1):
$$\mathrm{MinK}(x)=\frac{1}{\lvert S_k(x)\rvert}\sum_{x_i\in S_k(x)}\log p(x_i\mid x_1,\dots,x_{i-1})$$
S_k(x): the k% of tokens in x with the lowest model probability.

## Worked example (example.py; synthetic, seed 2018, < 1 s)

World: 5,000-word vocabulary with Zipf weights; 2,000 web documents of 150 words; 300 benchmark items of 24 words with a difficulty each. 90 items are copied into the corpus: 60 verbatim, 30 paraphrased (each word replaced with probability 0.25). Easier items are more likely to be copied. Five 10-word boilerplate phrases appear in about 30% of documents and at the start of about 15% of items.

Detector (truth 60 verbatim, 30 paraphrased, 210 clean):
- n=3: flagged 299, precision 0.301, recall 1.000/1.000, false-flag rate on clean 0.995.
- n=5: 148, precision 0.595, recall 1.000/0.933, clean 0.286.
- n=8: 123, precision 0.659, recall 1.000/0.700, clean 0.200.
- n=8 with doc-frequency cap 10: 95, precision 0.832, recall 1.000/0.633, clean 0.076 (remaining false flags: boilerplate tail followed by a common word, seen in fewer than 10 documents).
- n=13 (with or without cap): 63, precision 1.000, recall 1.000/0.100, clean 0.000.

Clean vs dirty (n=8, cap 10):
- large model (ability 0.5, memorization 0.6): all 0.653, clean 0.541, dirty 0.895, gap +0.112, expected gap +0.095, true inflation +0.039.
- small model (ability −0.5, no memorization): all 0.393, clean 0.312, dirty 0.568, gap +0.081, expected gap +0.074, true inflation +0.000.
- large gap minus small gap: observed +0.031, expected +0.020.

Canary: of 60 verbatim copies, 39 kept the canary and are removed; 21 remain.

Time split (40 problems per month, cutoff after month 6, 70% of earlier problems in corpus, base pass rate 0.35): monthly pass rates 0.57 0.47 0.57 0.55 0.47 0.57 | 0.33 0.35 0.30 0.47 0.28 0.30; before 0.537, after 0.338.

Min-K% toy (memorization multiplies seen items' log-probabilities by 0.9, so rare tokens gain most): AUC mean log-prob 0.694, Min-20% 0.816.

Interpretation: short n-grams flag almost everything, long n-grams miss paraphrases; the frequency cap removes boilerplate false alarms. The naive clean-vs-dirty gap (+0.112) is almost three times the true inflation (+0.039) because copied items are easier; the small model shows a gap with no memorization at all. Subtracting it helps but is not exact (+0.020 expected). Canary filtering misses copies that dropped the string. A time split exposes the contamination without corpus access. Min-K% beats the mean in this toy only because the toy builds in the paper's hypothesis.

## Exercises (with answers)

1. (Understanding) Why can a benchmark be contaminated even if the model developer never downloaded it? Answer: copies spread across the web (mirrors, forum posts, solution sites, the pages the items were built from); a crawl picks them up indirectly (golchin §1; brown §4 PIQA source pages).
2. (Hand calculation) A benchmark of 1,000 items; 250 are flagged dirty. Accuracy: dirty 0.92, clean 0.80. Compute full accuracy and the gap Δ. A small control model scores 0.62 on dirty and 0.58 on clean. Compute δ̂. Answer: full = 0.25·0.92 + 0.75·0.80 = 0.83; Δ = 0.83 − 0.80 = 0.03. Small: full = 0.25·0.62 + 0.75·0.58 = 0.59; Δ_small = 0.01; δ̂ = 0.02.
3. (Boundary) A 13-gram check finds zero overlap. Is the benchmark clean? Answer: no; paraphrases, translations, reformatted items and answer-only leaks evade long n-grams (toy: 13-grams catch 0.100 of paraphrases); the check also needs access to the full corpus. Conversely, high overlap is not proof of harm (GPT-3 reading comprehension: passages only).
4. (Evidence judgment) Model X scores 0.90 on a public maths set and 0.84 on a freshly written look-alike set; human solve rates are equal. What can and cannot be concluded? Answer: the public score likely overstates performance on new problems (overfitting to the benchmark); contamination is a plausible cause but not the only one (benchmark-tuned data, checkpoint selection, per GSM1k §5.4); sampling error on both sets must be checked; the sets are similar, not identical.
5. (Transfer) You release a new benchmark. Design a contamination plan. Answer: keep a hidden test split (or delayed release with a pre-committed condition), add a canary string to every file, date items and refresh them, publish an n-gram decontamination recipe and ask model developers to report clean-subset scores; keep a few extra items unpublished to detect leaks through evaluation APIs (GSM1k).

## Chinese terminology

| English | Chinese |
|---|---|
| benchmark contamination | 基准污染 |
| data contamination | 数据污染 |
| pretraining corpus | 预训练语料 |
| web crawl | 网络爬取 |
| n-gram overlap | n 元组重叠 |
| clean / dirty subset | 干净子集 / 脏子集 |
| decontamination | 去污染 |
| boilerplate | 样板文字 |
| false positive / false flag | 误报 |
| recall, precision | 召回率、精确率 |
| membership inference | 成员推断 |
| log-likelihood | 对数似然 |
| AUC | AUC（ROC 曲线下面积） |
| guided instruction / general instruction | 引导式指令 / 一般指令 |
| exact / near-exact match | 完全匹配 / 近似完全匹配 |
| time split / training cutoff | 按时间切分 / 训练截止日期 |
| canary string | 金丝雀字符串 |
| held-out / hidden test set | 留出的 / 隐藏的测试集 |
| memorization | 记忆 |
| overfitting to a benchmark | 对基准过拟合 |

## Pitfalls for the writer

- GPT-3's "dirty" means any single n-gram collision; it is deliberately conservative and full of false positives. Do not equate "dirty" with "memorized".
- GPT-3 concluded effects were mostly small; do not cite it as evidence of large inflation. PIQA's drop was suspected to be statistical bias.
- GSM1k: "up to 8%" is the paper's wording; frontier models showed little overfitting; overfitting is not proven to be contamination.
- LiveCodeBench drops are on LeetCode problems and for specific models; they are evidence of likely contamination, not proof.
- Golchin's accuracy is agreement with two expert annotators on 28 partitions of 10 instances each, not a large-scale accuracy.
- Min-K% Prob AUCs are modest (0.72 on WikiMIA). Our toy's advantage for Min-K% is built in by construction.
- Canary strings only work if crawled copies keep the string and trainers filter on it; BIG-bench states the intent, not its effectiveness.
- The small-model control, harm numbers and all toy parameters are ours.

## Checker corrections (supersede the notes above)

- Shi et al. §1: pretraining shows each text only once, not "a few times".
- GSM1k: "up to 8%" means accuracy points (Appendix F; largest gap Yi-6B-Chat 0.437 vs 0.357).
- LiveCodeBench: the ~60 → ~0 drop is DeepSeek-Base-33B on LeetCode problems (May vs September 2023); 36.5 vs 28.3 is Codestral (May 2023–Jan 2024 vs from Feb 2024).
- Golchin & Surdeanu: 14 splits checked on two models (test or validation splits).
