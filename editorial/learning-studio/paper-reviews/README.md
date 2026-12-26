# From a short guide to a paper you can check

This pass covers 21 bilingual analyses. Each lives at the same stable paper ID as its short explanation. The original 200 short explanations remain a separate set. Exactly one long guide can count per ID.

## Reading and review scope

On 2026-12-26 UTC Codex read the specified passages of the original papers, using the publisher or versioned PDF, the available page text and the linked follow-up works. The 1986 letter and the 1992 theorem use author-hosted copies. The publication cutoff is unchanged. No model from the papers was retrained. No human or independent reviewer is implied.

Each [record](manifest.json) identifies the original source, follow-up, method, review status, date, check performed and two digests. The article at `src/data/research/<id>.ts` carries the paired explanations, equivalent notation and the exact sections read. In particular, `locations` identifies the primary evidence, `comparison.at` identifies the plotted values or the assumptions of a teaching example, and `next.where` scopes the second reading. The primary paper’s author list, title, publication year, venue, identifier and topic links come from [the bibliography](../../../src/data/sources.ts) and [paper catalogue](../../../src/data/papers.json). For MultiNLI terminology also see the [corpus description](https://cims.nyu.edu/~sbowman/multinli/) accessed on the same date.

Codex checked the questions, worked steps, comparison signs, distinct experimental conditions, qualifications and paired answers in English and Chinese. The diagrams are original code using reported facts and separately labeled calculations. The files contain no imported figures, abstracts, model weights or third-party source code. External papers and courses are linked for reading only. In particular the action-replay proof, hidden derivative and first Adam step have illustrative charts. They do not claim paper measurements.

## How to verify this pass

- Run `npm run validate:preview` to check the data and manifest against the current files. Run `npm test -- tests/research.test.ts` for comparison and arithmetic tests. After building, run `npm run test:e2e -- tests/e2e/research.spec.ts`.
- The first digest is SHA-256 of the per-paper TypeScript file in UTF-8 with LF line endings. The second binds the paper row, source object and teaching demo in that order using the [context digest](../../../scripts/research-review.ts). Changes fail validation until a fresh review of the affected parts is recorded. The validator is read-only. Inspect any discrepancy before editing an entry. Keep prior versions in Git.
- A chart using reported values includes zero for bars. The optional magnification switches to individual points with a new numeric range. Differences use the printed precision. Percent differences are expressed in percentage points. An individual comparison link stores one-based row numbers and the axis mode. It includes no notes, quiz answers or other local history.
- See [corrections](corrections.md) for two version-specific conflicts. The remaining 179 short guides need their own investigation, worked examples, limitations and questions before the long-guide target can be reached.
