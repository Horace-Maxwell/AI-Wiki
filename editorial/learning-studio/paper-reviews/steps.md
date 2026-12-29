# Where two runs first differ

29 December 2026 UTC · Codex · AI self-check · [Correction P20261229-02](../../corrections/2026-12-29-paper-frames/README.md)

The [per-paper inventory](steps.json) follows the same 200 IDs as the [research records](manifest.json) and the [prediction ledger](practice.json). The [11 earlier batches](extended.md) added 179 analyses to the original 21. This pass changes how all 200 calculations are taught in English and Chinese. Counts of papers, articles, experiments and evidence tables stay unchanged.

## What the pictures need to explain

- **Sparse experts.** Both experts remain in the selected set. With scores separated by `d` and expert outputs 6 and 2, subtracting the second score gives masses `exp(d)` and `1`. The first weight is `p = exp(d)/(exp(d)+1)`. A tie gives weights ½ and ½, contributions 3 and 1, and output 4. At a gap of 2 the mixture `6p + 2(1−p) = 2 + 4p` is about 5.523188. The width of a weight bar and the width of a contribution bar answer different questions. The example isolates normalization with both experts selected. See [Shazeer et al., `2.1](https://arxiv.org/pdf/1701.06538v1#page=4) and the separate capacity example in [Fedus et al., Figure 3](https://jmlr.org/papers/volume23/21-0998/21-0998.pdf#page=5).
- **Transformer.** In the causal row for word two, positions three and four are excluded before normalization. Increasing the fourth score from −4 to 6 changes the input. Its weight and its contribution stay at zero. The output still reads 3.2449. Turn off the mask to test the premise. See [Vaswani et al., `3.2](https://arxiv.org/pdf/1706.03762#page=4).
- **Backpropagation.** Two branches give slopes `2u` and `3`. Add them at the shared variable, then multiply by `du/dw = 2`. The total slope changes from −2 to 6 when the weight moves from −1 to 0. The diagram shows where the derivatives meet.
- **FlashAttention.** Eight blocks of one score and one block of eight scores have very different partial outputs. The final rows agree at the displayed precision. Follow the running maximum and the rescaling of both sums in the derivation. See [Dao et al., Algorithm 1](https://arxiv.org/pdf/2205.14135).
- **PagedAttention.** With eight positions per page, seven tokens need one page and ten need two. Reserving eight or sixteen slots leaves one or six empty. A slot drawn as allocated need not contain a token. These page sizes and inputs belong to the teaching model.
- **Compute scaling.** With the budget fixed at 768 in units of 10¹⁸ operations and the estimate `6ND`, doubling the parameter count from 4 to 8 billion halves the token count from 32 to 16 billion. The budget calculation alone does not tell us which model has lower loss.

For each row in the inventory, `changes` marks the three displayed comparisons in order. A one means that the printed readings differ. For example, `110` means the two runs arrive at the same displayed result by different intermediate values. Its eleven cases include FlashAttention. Of the 32 pairs with matching final readings, 19 differ at one or both earlier steps. Thirteen match at all three steps. A match at printed precision does not imply equality of the underlying real numbers.

## Procedure and scope

The earlier source review is preserved in [source-pages.md](source-pages.md). No new benchmark was run. The selected examples above use the repository’s worked models. This pass checked the sparse-expert interpretation against the linked papers. It did not repeat the entire source reading. The source check matched cached fingerprints for the 179 added primary and companion pairs. The chart check relocated 514 values in 146 text records and checked five against earlier direct PDF transcriptions. The language check compared 13,263 paired fields with the existing number review. The 148 reported comparisons and 52 teaching comparisons remain distinct.

```sh
npm run test:paper-practice -- --sources
python3 scripts/check-paper-cells.py
node --import tsx scripts/check-paper-language.mjs --reviewed
node --import tsx scripts/check-paper-steps.mjs
npm run test:paper-pictures
node --import tsx scripts/check-notation.mjs
npm test -- tests/paper-frames.test.ts tests/paper-predictions.test.ts
```

The source option needs the matching extracts. They are excluded from public distribution. The drawing checks need no paper downloads. See [development instructions](../../../docs/DEVELOPMENT.md) for the browser, portable and print checks.

- The inventory records 1,920 settings in 179 worked models and 3,474 settings across 21 labs, including masks, tiles and focus controls. Every setting has three geometrically distinct frames after labels, colors and line emphasis are excluded. Both languages use the same geometry at the SVG precision of four decimal places. The verification hash binds the question’s two URLs and TeX substitutions, followed by all settings, marks and localized captions. Numeric values in the hash are normalized to 11 significant digits. For a candidate change run the step checker with `--inspect` to examine the affected records. Verify each change in context before updating its entry.
- Chromium measured 32,364 frames and 201,074 labels. The picture check includes labels against each other, boxes, points, ticks and drawing bounds. Codex inspected rendered step sheets and a sample of individual screens, including attention, scaling, backpropagation, FlashAttention, paging and expert routing. Structural differences cannot establish that every drawing teaches its concept successfully.
- 521 unit tests across 78 files passed. Astro checked 1,110 files with zero errors and warnings. Two existing hints in `scripts/tiny-lesson/live.js` remain. The build produced 2,650 pages. Pagefind indexed 2,426 pages in two languages. The local link checker verified 12,136 display equations and checked MathML arity in 57,962 formulas.
- The notation check previously expected one main formula per guide and the 178 reading-path answers. It now independently matches the ordered substitutions for both inputs, the 200 main formulas and 178 path answers. All 1,222 substitutions in each language matched the calculator and the symbol pass reported no unmatched marks. The separate passage check inspected 6,000 sections of 2,000 articles. Sixteen additional browser tests covered notation, slow startup and training notebooks.
- 101 local browser cases passed across the paper, research, Han search and search pagination suites. The four paper-code cases passed again after restricting requests to the exact configured origin. The prediction tests visited all 400 guides at widths drawn from 320, 390, 768, 1,024 and 1,440 CSS pixels. For each of six cells per page they compared the input, intermediate reading, SVG, caption and TeX against the selected calculation. Closing the modal restored focus. Native disclosures still work without scripting.
- Chromium, WebKit and Firefox each opened all 400 localized offline lessons, checked 10,788 states and 2,400 paired frames, and decoded 2,800 images. The browser worker executed 10,788 calculations and 400 table programs with 117,296 playback steps. Jupyter ran 1,600 cells and rendered all 400 notebooks. KaTeX and MathJax accepted all 3,946 notebook displays. These checks reproduce the small examples.
- axe-core 4.14.1 reported zero violations in 1,602 site audits and 1,202 file audits. Open and expanded states, the comparison dialog and the site's equation view were covered. Some contrast and label checks required manual judgment. Pixel sampling at 1,998 site points and 1,738 file points found minimum ratios of 4.756 and 4.626. Automated checks do not certify accessibility. Screen-reader testing by people remains desirable.
- The loopback delivery test compared 822 resources, including the 400 notebooks against both the local checkout and the corresponding ZIP entries. The final notice corrected the derived glyph count to six. Repackaging changed only `THIRD_PARTY_NOTICES.md` and `SHA256SUMS`. The program, notebook and page bytes tested across the three browsers were unchanged. The final ZIP passed all 1,416 checksums and the short Chromium run.

## Workbooks and preservation

Each workbook has 888 pages, 267 outline entries, 1,400 illustrations, 1,600 equation placements, 5,410 internal links and 1,354 external targets. The 179 worked models have six diagrams with aligned substitutions. Each of the 21 labs adds a page for its full derivation. Each guide also has an input plot. PyMuPDF and PDFium checked both page maps, all diagrams and equation regions, the two input labels on every comparison page and the 1,773 page turns per book. External targets are compared with stored URLs, without checking every publisher’s uptime. The English and Chinese books used identical page numbers. Codex also viewed selected rasterized pages, including pages 20 and 201 after the input-label correction.

The hashes below refer to the local macOS build. Native rendering libraries and fonts can affect bytes on other systems. For public delivery use [the separate verification steps](../../../docs/DEPLOY.md#check-the-published-paper-edition).

| File | SHA-256 |
|---|---|
| Offline library, 20,508,684 bytes | `387a6b09ee014a031bc622bad4a78441a4bbf3bebd2cf9e5a3b62cf781a63c53` |
| AI-Wiki-200-en.pdf | `1d61bb81fe0683db6e680d74126da5ab33fef7530d4eb527d6006aa9b0401159` |
| AI-Wiki-200-zh.pdf | `9bf86781b1ff1e56323215437f8963bd562f12256f9fd54d41e3b110edce6159` |

The [teaching file record](teaching.json) at this revision bound 187 sources, including 36 revised files and five new files reviewed in this pass. The previous 667-page artifacts and checks belong to the earlier revision. This record describes local AI assistance and self-checks. Independent scientific, language and accessibility reviews are still open.

## Follow-up on 29 December UTC

The table above identifies the first local release. [P20261229-03](../../corrections/2026-12-29-paper-visibility/README.md) records the subsequent link repair and offline script change. The PDFs remain byte-identical. The expanded [teaching record](teaching.json) also covers the two shared helpers for chart rows and page positioning.
