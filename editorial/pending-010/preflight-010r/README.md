# Object tracking preflight

This is an unpublished original teaching program, not a completed article or benchmark reproduction. Scope, source versions and protocol differences are recorded in [the research note](../../../docs/research/010-object-tracking-preparation.md).

From the repository root:

```sh
.venv/bin/python editorial/pending-010/preflight-010r/tracking.py
.venv/bin/python -m unittest discover -s editorial/pending-010/preflight-010r -p 'test_tracking.py'
```

Python 3.12.4 / NumPy 1.26.4; 22 tests passed, including Gaussian kernel FFT versus dense regression. `validation-v2.json` records the current run and program/test/output hashes. The initial 20-test `validation.json` is historical; its exact three files are retained under `audit-core-v1/`. HOTA follows the pinned TrackEval matching convention; this is not identical to the paper's matching description. CLEAR empty-frame handling and tracker thresholds have explicit local conventions. No upstream code, weights or detector are executed.

The module is not automatically included in formal article tests until bilingual publication. Do not count this preparation as a published topic, paper guide, or expert review.
