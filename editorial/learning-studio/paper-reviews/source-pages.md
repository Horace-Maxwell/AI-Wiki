# Where the chart values come from

29 December 2026 UTC · Codex · AI self-check. This review follows the [first portable edition](predictions.md) at `9658f5748155ff1b497a99fcc04ef2f8ff373e6e`. The publication cutoff remains 4 September 2026. The [correction record](../../corrections/2026-12-29-paper-pages/record.json) preserves the original and replacement file digests. The guide IDs, publication years and paper count are unchanged.

## Reconstruct a result

Open `/en/papers/mamba/#compare-task` or `/zh/papers/mamba/#compare-task`. Keep size fixed. Click the exercise button to put the specified rows on the chart, swap them to check the sign, then inspect the solution. The exercise retains its assigned rows even when the live chart displays another pair. The notebook gives those row numbers before its editable comparison cell. In a browser with scripts disabled, use the printed numbers and open the worked answer.

In [Mamba v1, Table 3](https://arxiv.org/pdf/2312.00752v1#page=13), one row reports two perplexities followed by six accuracies. We had taken the last task's accuracy, 57.2%, for Pythia 1.4B. The six task scores add up to 331.0. The mean is 331.0/6 ≈ 55.1667, printed as 55.2%. The four displayed means, independently recomputed from the table, are 55.2%, 59.7%, 59.1% and 63.3%. Compare the smaller pair first. The advantage is 4.5 percentage points at 1.4B and 4.2 at 2.8B. Taking both size and family from different rows changes the question. This affects the bilingual chart, its default pair, differences involving the corrected entry, explanation and exported exercises. The illustrative selective-state calculation is unchanged. [The regression test](../../../tests/paper-claim.test.ts) keeps the individual accuracy entries, checks the four means and tests both gaps.

## Trace every row

The two kinds of comparison have different evidence.

- For 148 reports, the 519 plotted numbers match [the cell record](chart-cells.json) in display order. To find the measurement, combine the linked edition and physical page in [chart-pages.json](chart-pages.json) with the bilingual `comparison.at` locator in the guide. The new [questions](../../../src/data/paper-chart-questions.json) explain a row, column or passage to find, pose a question about a fixed pair and supply a reasoned answer. All 148 are separate from the earlier prediction and evidence-judgment exercises. They do not change a learner's score.
- For 52 teaching comparisons the 224 entries are calculations from explicit assumptions. They retain their [derivations](../../../src/data/paper-chart-recipes.ts), editable Python and teaching labels. The experiments in every guide are educational reductions. The actual research measurements come from the cited editions.
- The [practice check](../../../scripts/check-paper-practice.mjs) verifies the source, row values, amount of evidence, and the SHA-256 of UTF-8 JavaScript `JSON.stringify([comparison, question])` for each reported chart. This binds the paired-language labels, metric, unit, precision, direction, initial rows, question, reasoning and selected pair. The practice digest remains separately scoped. New unit tests check matched digits, question coverage, ties, answer arithmetic and separation from derived examples.

The source-reading pass used local page extracts, the existing comparison locators and direct PDF inspection. I matched row names, conditions and values, looked at headings and neighboring columns where values repeated, and checked conversions separately. A match elsewhere on the same page is insufficient. For example, [R-CNN, Table 2](https://openaccess.thecvf.com/content_cvpr_2014/papers/Girshick_Rich_Feature_Hierarchies_2014_CVPR_paper.pdf#page=5) has identical numbers in individual object classes and in the overall mAP column. All five charted entries use the final field. In [PagedAttention, Figure 2](https://arxiv.org/pdf/2309.06180v1#page=2), I inspected the bottom segment of each rendered stack. The four labels measure space occupied by live token states.

### Replay from an existing cache

Run `python3 scripts/check-paper-cells.py` after `npm run test:paper-practice -- --sources` with the reviewed extracts. The site build does not need the extracts. Do not commit third-party pages. To review changes, first compare editions and page numbering, then the field and both language labels. Preserve the earlier digest and reason for any amendment.

Each `cells` triple records PDF page, one-based extracted line and one-based numeric field. These are internal coordinates, distinct from printed line numbers and from spreadsheet columns. They also count numbers in reference IDs, model names and other columns sharing the same extracted line. The [reader](../../../scripts/check-paper-cells.py) checks raw hashes before reproducing the original page split, whitespace, Unicode and number parsing. The scope of the replay is as follows.

| Evidence | Values | What the check does |
| --- | ---: | --- |
| Numeric fields | 484 | Read signed decimals, integers or grouped thousands from a fixed field, including central estimates and selected plot labels. |
| Words and game outcomes | 4 | Field zero denotes prose or a run of games. Match the layer counts in [Brooks, p. 10](https://people.csail.mit.edu/brooks/papers/representation.pdf#page=10). Count winners in the two five-game sets in [AlphaGo, Extended Data Table 1](https://storage.googleapis.com/deepmind-media/alphago/AlphaGoNaturePaper.pdf#page=10). |
| OCR | 3 | Restore decimal places and take slope magnitudes. Round the middle value as shown in [Pearson, printed p. 570](https://pca.narod.ru/pearson1901.pdf#page=12). |
| Units | 17 | Convert the four rounded Atari medians to multiples of the human reference, three construction times from hours to minutes alongside one already in minutes, and nine fractions to percentages. |
| Scientific notation | 6 | Read whole scientific-number fields in the 100-observation row of [the Burgers experiment](https://arxiv.org/pdf/1711.10561v1#page=9). |
| Direct readings | 5 | Compare the plot to five transcribed values. The audit script does not reread these PDFs. |

The 514 extract-based entries come from 146 papers. The remaining five readings have individual locators. A visual inspection of [Sarwar et al., PDF p. 8](https://files.grouplens.org/papers/www10_sarwar.pdf#page=8) confirmed the entries beside Figure 7 for a training fraction of 0.8 and model sizes 25, 50 and full. For the other two values I checked the comparison of domain medians near [Jumper et al., Figure 1a](https://papers.baulab.info/papers/also/Jumper-2021.pdf#page=2). The first extraction was garbled and the second had a different layout. The cell records keep the five transcriptions explicitly separate. Neither a coordinate nor a digest establishes that an experimental result generalizes.

## Physical PDF pages

A plot's embedded fonts can insert form feeds into extracted text. The old importer treated each as a page boundary. Four suspect files were checked against `pdfinfo` and separate `pdftotext -layout -f n -l n` reads for all 158 physical pages. Concatenating those individual pages with their final separators reproduced the whole extraction. The old splitting method reproduced the cached text exactly. There were 42 spurious breaks across three papers.

| Edition | Previous count → physical count | Chart link | Short guide finding and limit links |
| --- | --- | --- | --- |
| [Mamba v1](https://arxiv.org/pdf/2312.00752v1#page=13) | 64 → 37 | 19 → 13 | 26, 19, 19, 35 → 15, 13, 13, 18 |
| [TruthfulQA v1](https://arxiv.org/pdf/2109.07958v1#page=7) | 47 → 35 | 13 → 7 | 1, 1, 1 → 7, 1, 1 |
| [Diffusion Policy v5](https://arxiv.org/pdf/2303.04137v5#page=9) | 22 → 19 | 11 → 9 | 1, 11, 4, 15 → 1, 9, 4, 13 |
| [T5, JMLR](https://www.jmlr.org/papers/volume21/20-074/20-074.pdf#page=26) | 67 → 67 | 26 unchanged | Extraction unchanged |

Each entry in [the recovery map](../../corrections/2026-12-29-paper-pages/record.json) includes the PDF hash, both text hashes and a `positions` array. Its first number is the physical page of the former first text segment. The first TruthfulQA short-guide reference was moved from the abstract to the directly supporting results discussion by choice. The other shifted short-guide links follow the map. These changes also affect the exact companion-text fingerprints used in the MMLU and RT-2 records. I rechecked those passages and retained the previous guide wording.

The [shared extractor](../../../scripts/paper_pdf_text.py) now checks the final separator and physical count, requests separate ranges on disagreement and keeps blank pages in the numbering. A missing count is an error. [Four tests](../../../tests/test_paper_pdf_text.py) cover ordinary extraction, blank pages, an embedded separator, missing termination and unreadable boundaries. This pass did not re-download every edition. Regenerate other cached texts only after preserving earlier evidence and verifying the new records.
