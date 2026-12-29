# Further paper analyses

## How to check a chapter

Open a paper in either language. Use the worked model to change an input, select any of the three intermediate quantities, read its substitution, then compare the evidence below. A link carries the case and step as ordinal numbers. The table contains every case, including the initial one, so a reader can also work on paper. The first 21 papers keep their custom labs.

Each additional record in [the ledger](manifest.json) binds the paired TypeScript source, its interactive calculations and the existing publication context. The ledger also records SHA-256 of the two local text extractions after newline normalization. These identify exactly which extractions were consulted. They are not fingerprints of publisher PDFs. The unredistributed reading copies remain in the ignored research cache. The primary link is the reading copy, with the bibliography retained separately. The year of an arXiv revision can differ from the venue year.

The reading scope is the material identified by the primary locations, comparison caption and companion locator. Codex read relevant passages, equations or table cells from these works, wrote both language versions and checked the claims against that scope. Related papers include earlier baselines, later developments and contemporaneous comparisons. No human review, reproduction of a large training run or exhaustive page-by-page review is claimed. Follow each primary link for full derivations, additional experiments and appendices.

The examples use original code and teaching inputs. The public paper text, artwork and pretrained weights are not bundled. Dial values use full-precision arithmetic at build time. A second calculation with Python checked all inputs before integration. The browser uses the resulting rows and formats the substitution through KaTeX. The detailed source file includes named, executable formulas for all three steps. Unit tests check URLs, finite values, LaTeX, the input domain and boundary cases. Plots labeled as illustrations have a separate check in [paper-examples.ts](../../../tests/paper-examples.ts).

## LLMs and agents · 27 December 2026 UTC

22 new pairs in this group. For the mixture and Switch examples keep the masked softmax and the full probability of the winning expert separate. For ZeRO distinguish model-state arithmetic, the implemented stages and peak device memory. In the GPT-3 illustration two candidates have different first tokens. Their probabilities cannot add to more than one. The largest value on the control respects that constraint. In the MMLU example the choice of a question or subject as the counting unit changes the aggregate.

**Version conflict in SWE-bench.** In [revision 3, p. 6](https://arxiv.org/pdf/2310.06770v3#page=6), the main table reports 1.97% resolved for Claude 2 and 3.79% for Claude 3 Opus on full SWE-bench. The adjacent narrative instead names Claude 2 as the best at 1.96%. The new chart follows the labeled table cells. The bilingual analysis keeps the discrepancy visible, distinguishes Lite and the file oracle and does not turn historical scores into current product claims.

**Scope of the check.** The 22 new records passed the content audit with the original 21 unchanged. The first comparison test expected only three illustrative charts in the entire collection. The new scaling-law chart triggered that check. Its power-law values are now recomputed separately and the expected list includes each checked illustration. The three existing checks remain. Unused positional parameters in the first 22 examples were renamed with a leading underscore. A normalized file comparison verified that only these names changed, followed by another arithmetic check. The first routing preview exposed a React mismatch in an SVG title. A single text node fixed it. A repeated browser check waited for startup, pressed End, selected the last step and verified the recorded endpoint for the two routers, ZeRO and QLoRA.

## Generative models · 27 December 2026 UTC

14 new pairs. The VAE and Wasserstein illustrations separate analytic distances from measured data. The ControlNet scalar gate is an example, with a separate test for the additive branch. For DDIM and score models the derivations distinguish the direction of integration, fresh randomness and matched evaluation budgets. Image comparisons hold resolution fixed and identify which columns change guidance, FID, recall or sampling cost. The bilingual numeric differences for 1.45 billion (14.5 亿), spatial ratios (1/f and 1/64) and the two DiT metrics at 0.67 are equivalent representations.

## Natural language and translation · 27 December 2026 UTC

15 new pairs. Checks include the lexical and fertility columns for the translation alignment example, the number of references used for BLEU, the separate GPT-2 filtering rule, training versus inference choices in the GPT ablations and the SQuAD test column. The example of source reversal assumes a one-to-one correspondence. The six-billion and 42-billion corpora and the 63k vocabulary use the corresponding Chinese units. The ELMo and T5 figures keep probes, matched controls and large models distinct.

## Computer vision · 27 December 2026 UTC

19 new pairs. The comparison checks separate one model from multi-crop ensembles, VOC years, mixed CPU and GPU timings, the output stride and score grid, class means and pooled results, and synthetic versus forward-facing scene datasets. The SIFT illustration independently divides fixed best distance by each runner-up distance. In the SAM example the two reported times of 34 seconds refer to different pools of manual work. The 3D and million-unit translations, multi-channel arithmetic, mask count and the 16-fold versus 1/16 wording were checked in both directions.

## Neural network foundations · 27 December 2026 UTC

18 new pairs. The derivations distinguish the original LSTM gate design from later variants, linear approximations to signal variance from exact guarantees, and second moments from variance. The convolution count includes each bias. The learning-rate comparisons for BN count steps, and the dropout example uses retention probability. New independent chart calculations cover pointwise sigmoid error, repeated pruning and a diagonal consolidation penalty. The control for a zero gradient uses the unscaled clipping branch. The ODE comparison uses a terminal loss and initial data independent of the parameters.

## Statistical learning, inference and explanation · 27 December 2026 UTC

21 new pairs. The teaching calculations distinguish a theorem from a measured result. Pearson’s printed example compares magnitudes of descending slopes. The EM sequence is recomputed from the four counts. The bootstrap chart uses the variability of an estimated correction. The forest comparison excludes the individual-tree out-of-bag column, the LDA chart identifies the pLSI baseline, and the t-SNE test distinguishes the map from the larger random-walk graph. Label checks caught a Chinese ECE step that originally had only an abbreviation. Both pure child cases are handled explicitly for entropy. The remaining number-format flags for kernel degrees, confidence and NDCG rank correspond to the same quantities in Chinese.

## Reinforcement learning and planning · 27 December 2026 UTC

14 new pairs. A second comparison of the companion titles against the catalog found that the preference-learning guide had inherited a FlashAttention link during drafting. It now points to the reward model and policy steps in InstructGPT. The DAgger locator is Algorithm 3.1. The AlphaGo match counts use the two time controls separately. MuZero’s percentages are converted to multiples of the human reference, since 731% is a normalized score rather than an accuracy. The UCT teaching coefficient is separate from the theorem. Trial counts, frame counts and million-unit translations were inspected explicitly.

## Speech, recommendation, retrieval and graphs · 27 December 2026 UTC

12 new pairs. CTC checks enumerate all four paths in a two-frame example. Speech results keep the number of transcript hours separate from pretraining, and the mean of relative reductions separate from a ratio of means. The text extracted from the GroupLens paper was damaged. The original PDF on pp. 7–8 confirmed the 60-neighbor comparison and the 25, 50 and full precomputed list results. The BM25 illustration follows the numerator convention of Equation 3.14. TransE compares filtered results on FB15k, GAT compares micro-F1 on unseen graphs and HNSW lists build settings separately from query-time breadth.

## Motion, forecasting and scientific models · 27 December 2026 UTC

9 new pairs. The ALVINN plot uses the paper’s printed steering targets. Its continuous approximation and the two-bin tolerance are distinct. The RRT interval probabilities include the endpoints of the sampling region. The flock dial debits requested magnitudes before combining vectors. The science guides separate coverage from confidence, target wins from RMSE change, and training residuals from relative solution error. The robot studies distinguish physical and simulated token sets, conditional localization and grasp completion, and the three separate horizons of Diffusion Policy.

## Privacy, fairness, oversight and reporting · 27 December 2026 UTC

17 new pairs. Distinguished the held-out membership audit from the base rate of inclusion, one check from a union across checks, and unique examples from review slots. The last guide preserves the reported 33.5% alongside 604 / 1800 = 33.555…%. Coverage uses synthetic or aggregate examples only. Independent arithmetic caught two discrepancies for the smile threshold chart during drafting. The corrected chart uses 14 / 32 at 0.2 and 10 / 26 at 0.4. The conditional-rate and calibration arguments use separate definitions. The emissions illustration preserves the historical conversion factor and labels the accounting boundary.

## Foundational results and debates · 27 December 2026 UTC

18 new pairs. This group distinguishes two kinds of chess counts and times, Kalman’s linear optimum from a general estimator, logical refutation from a decision procedure, and a finite response-table illustration from the Chinese Room argument. Turing’s identification percentage is a forecast. The bit and code examples were recalculated from their definitions. STRIPS timings refer to planning, and Brooks’s layer counts preserve the physical versus simulated distinction.

## Interactive edition · 27 December 2026 UTC

Codex self-check. [Teaching file hashes](teaching.json) complement the individual [text records](manifest.json). The 200 guides have 514 main equation lines per language. Readers can isolate one line or show every explanation. The 179 new models use 1,920 inputs and 537 pairs of illustrated steps. The 21 existing Studio activities remain distinct. Of the 200 evidence panels, 148 compare published numbers and 52 use teaching examples. Never treat a worked calculation as a replication of the entire study.

The numerical tests ran all 3,840 localized Python examples in isolation and compared 11,520 printed values with the calculated rows. Chromium checked all 11,520 illustration states for overlapping and out-of-bounds labels. The drawings for diagonalization, nearest neighbors, VGG, ControlNet and message passing now encode changing values geometrically. The tests check coverage, substitution, shapes, line counts, keyboard use and visual boundaries. Human subject review remains open.

Corrections to seven new drafts affected both languages. Resolution now negates the goal before conversion to clause form and distinguishes the empty clause. ELIZA counts positions after the first and the product before halving. The frame example labels the counts before inspecting the wall. Deep Blue uses the Chinese terms for chess chips and hypothetical throughput. The recurrent gradient example bounds its denominator at zero norm. The classification threshold example preserves a true tie under floating-point arithmetic. The fairness explanation identifies actual positives explicitly. See the individual source locations and comparison assumptions in each guide.

### Screen reader and layout checks

A static MathML arity check found that KaTeX emitted an extra child for operator commands used as subscripts. The Perceptron, GloVe, random search and scaling laws analyses now use ordinary upright labels for minimum or maximum. The expressions retain their bounds, exponents and meaning. In the Lasso example KaTeX joins a bar and adjacent parenthesis into one painted glyph. The symbol reader now recognizes both joined delimiters. It leaves the underlying mathematical text intact. The small-screen layout no longer extends the drawing beyond its grid. The static parser accepts boolean class attributes, and Playwright loads the short-guide data with the JSON import attribute required by Node 26.

Use `npm run test:paper-pictures` for shape dimensions, label collisions and caption interpolation. Use `npm run test:paper-python` for independent numerical comparisons. Run `node --import tsx scripts/check-notation.mjs` against the final build to check the main displays and all substitution states. The teaching hashes are checked in `tests/paper-teaching.test.ts`. After an intentional change, document the source and scope, review both languages, verify the mathematics and interactions, then record the SHA-256 of the reviewed file with LF line endings.

## Verification of the static edition

27 December 2026 UTC. Codex checked the application at `2d1e19a03b69c03595d31a60845af192a84bfac1` on macOS with Node 26.7, CPython 3.12 and Chromium. A later change to the validator reads the actual MathML emitted by the MDX pipeline for static displays. Standalone KaTeX misses the grouping pass used by that pipeline. Dynamic inputs are rendered and checked separately. No page or reader asset changed in that validator fix.

- Compared with `4af5a11d2`. All 21 original review records are unchanged. The 179 additional guides give 200 unique long analyses, with 743 comparison rows and 400 answered questions in each language. The earlier short guide data, article sources, experiment fixtures and article reviews were preserved.
- The release structure, preview coverage, guidance, prose, short-guide and TypeScript checks passed. Astro reported two pre-existing hints in `scripts/tiny-lesson/live.js`. All 503 unit tests passed. Studio examples passed with the repository Python environment after the default interpreter lacked NumPy.
- The production build and Pagefind completed. The link and fragment check passed on 2,650 HTML pages, including 54,416 MathML expressions. The notation check covered all 200 main displays per language and 5,760 numerical substitutions. All 23,765 symbol lookups across the site matched. The static visual, reading, studio index, guide code and passage checks passed.
- `tests/e2e/research.spec.ts` and `tests/e2e/paper-calculations.spec.ts` passed all 37 tests. The request log contained HTTP 200 for the 400 distinct expected guide paths. Widths rotated among 320, 390, 545, 768, 1090 and 1536 pixels. The per-page checks cover questions, references, selected chart rows, equation source, step values and diagrams where applicable. Dedicated cases exercise language handoff, Python editing and execution, keyboard interaction, unavailable clipboard and disabled JavaScript. A second selection of 15 paper and QKV tests also passed, including existing search and lesson links. There is some overlap between the selections.
- Both ZIP files passed integrity checks and the static archive contains all 400 guide pages. Static site SHA-256 `24aa07ecfc85db05026398e6702d43619696916547c37bd7e171bb2e4c23abff`. The smaller source selection at the application revision has SHA-256 `ca58f966973b493748741721f017ab25e9128b5c18409e840033dae17821e92f`. Extract the static bundle and run `python3 -m http.server 4425 --bind 127.0.0.1` inside it. Visit `/en/papers/` or `/zh/papers/` on that server.
- These are local checks. They establish structural coverage and tested interactions. They cannot certify that each paper has been reproduced or independently reviewed, or that every external link will stay available.

## Bilingual reading exercises and portable edition

See the [29 December follow-up](predictions.md) for the per-paper practice checks, downloadable notebooks, corrections and scope. The source reading records for this edition remain unchanged.
