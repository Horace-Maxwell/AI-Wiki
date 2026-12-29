# Corrections for the paper reader

## P20261229-03 · Following a chart link on a narrow screen

[The correction record](../../corrections/2026-12-29-paper-visibility/README.md) covers shared table rows, delayed illustrations, equation width and focus in the paper reader. It preserves the text, equations, cited experiments and measurements.

## P20261229-02 · Diagrams, two-run comparisons and workbooks

[The correction record](../../corrections/2026-12-29-paper-frames/README.md) explains how repeated pictures obscured intermediate steps. [The checks](steps.md) cover the 179 worked models, 21 labs, both readers and the new workbooks. The previously published chart values and paper citations remain unchanged.

## P20261229-01 · Chart measurements and source pages

The [29 December record](../../corrections/2026-12-29-paper-pages/README.md) covers sixteen guides and changes in reader controls. Its [audit](source-pages.md) includes the traced source positions and method.

## Earlier review · 26 December

Checked and changed on 2026-12-26 UTC by Codex through a scoped PDF and bilingual text review. Prior published results remain in `3d8a6995bf26b0c2ac9c7b8f3ee709b59ae1ace9`. The files [editorial/papers/out/job-02.json](../../papers/out/job-02.json) and [src/data/papers.json](../../../src/data/papers.json) previously had SHA-256 digests `4aa7efa82b9adcd02512c6bd569f6b4819fc7636741e988ce088284c658940b8` and `e980f25d283b7e70440e31ecc060260d3a320af59200d6c055e754c88ae47112`, respectively. The file manifest for this pass and Git history preserve the corrected revision. Use `git log -1 --format=%H -- editorial/learning-studio/paper-reviews/corrections.md` to locate it.

## P20261226-01 · Chinchilla

The short guide used 67.5% from the abstract of [Hoffmann et al. v1](https://arxiv.org/pdf/2203.15556v1#page=1). The results in §4.2.2 and Table 6, [PDF page 11](https://arxiv.org/pdf/2203.15556v1#page=11), list 67.6% and 60.0% in the same five-shot comparison. Both language summaries now identify the table. The longer comparison gives 7.6 percentage points and retains the discrepant number from the abstract. No cause was established. The budget example from Table 3 is a local estimate, with the scope stated in the short guide. Both versions of the supporting locator now point to the matching evidence.

## P20261226-02 · Codex and HumanEval

The old Chinese gloss for 100 tries could count code simply because it ran. Both languages now identify success as passing the tests and explicitly attribute 70.2% to [the v2 abstract](https://arxiv.org/pdf/2107.03374v2#page=1). The chart follows the Codex-12B row of [Table 1, PDF page 7](https://arxiv.org/pdf/2107.03374v2#page=7). It gives 72.31% at k = 100. The paper gives different numbers in these two places. The analysis avoids speculating on the reason. The result for selection by mean log probability in Figure 1 belongs to Codex-S.

## Impact

These changes apply to the two short guides and their new analyses in both languages. The original paper sources, historical records, exercises, quizzes, topic IDs, associated articles and project results stay unchanged. The eight short entries in job 02 passed `python3 scripts/check-paper-guides.py editorial/papers/out/job-02.json` with their local page extracts. The comparison tests cover the Table 6 and Table 1 deltas. See [the handoff](../NEXT.md) for the site checks.
