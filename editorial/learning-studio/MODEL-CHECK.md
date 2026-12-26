# Measuring the small English decoder

Codex ran these checks on 26 December 2026 UTC. This is a self-check of the exported weights, separate from a full training reproduction. The check uses the project’s own articles and the local PyTorch definition. It does not call a service or write weights.

## Run it

The measurement is reproducible with the versioned [script](../../scripts/interactive/verify_mini.py) and the committed [results](../../public/models/mini/evaluation.json). From the repository root, in a Python environment with PyTorch and NumPy, run either command.

```sh
python3 scripts/interactive/verify_mini.py
python3 scripts/interactive/verify_mini.py --refit-tokenizer
```

The first replays the vocabulary rules. The second relearns them and requires the complete vocabulary and ordered list of merges to match before scoring. The saved result came from Python 3.12.4, PyTorch 2.6.0 and NumPy 2.5.5 on the CPU. The site does not depend on PyTorch at runtime. Do not invoke `train_mini.py` for verification. Its training entry point writes a new model and fixtures.

A full Git clone contains the matching article revision. A shallow checkout can use `--source-root /path/to/checkout` with an existing tree from revision `08fc9a28066fa8ee1d1023c1b1f963b83f633738`. The source digest is SHA-256 of the concatenated filename, zero byte and binary file digest for each English article in filename order. It allows comparison without copying training text.

## Locating the corpus

The commit adding the weights, `21bbfb6b2`, already included another thirteen article edits. Applying the saved merges to that tree yielded 2,186,359 training positions and 116,911 held-out positions. It failed the token-count check. We compared 28 nearby versions of the English article tree, all with 1,000 documents. Only `08fc9a280` yielded 2,185,828 training tokens. Refitting the tokenizer at that revision reproduced the ordered 1,817 merges and all 2,048 vocabulary entries. This is evidence for a matching corpus. The export lacks a signed training provenance record.

## What was held out?

The [training script](../../scripts/interactive/train_mini.py) cleans English prose and removes sentences found in three or more articles. The documents at zero-based indices divisible by 20 are reserved for validation. Network updates use 950 documents. The 50 reserved documents influence the tokenizer and duplicate filtering. A future clean-room evaluation should fit both on training data alone and reserve a second untouched test split.

The position table has 48 rows. Window starts come from the training script’s original upper bound, which excludes the last possible start. The check preserves that choice. Windows can cross document boundaries in the concatenated streams. The fixed seed 1 generated 40 batches of 64 windows of 48 targets with replacement. Of 2,560 starts, 2,531 were distinct. The total 122,880 includes repeated positions and cannot be treated as independent samples.

## Counting the parameters

| Component | Calculation | Parameters |
| --- | --- | ---: |
| Token embedding shared with readout | 2,048 × 96 | 196,608 |
| Learned positions | 48 × 96 | 4,608 |
| Q, K, V and output projections per block, including bias | 4 × (96 × 96 + 96) | 37,248 |
| Two feed-forward maps per block, including bias | 96 × 384 + 384 + 384 × 96 + 96 | 74,208 |
| Two layer norms per block | 2 × 2 × 96 | 384 |
| Final layer norm | 2 × 96 | 192 |

Three blocks at 111,840 each give 536,928 parameters overall. Float16 storage occupies 1,073,856 bytes. The output reuses the input table. No separate output embedding is counted.

## What was measured?

Both check modes read the same 40 tensors in full, validated shapes and offsets and obtained identical metrics. The stored record contains the original training script and weight digests. PyTorch read those half-precision parameters as float32 and ran the network in evaluation mode. The mean cross-entropy was 3.84139244 nats per target, perplexity 46.5903, geometric mean target probability 0.0214637 and top-1 accuracy 36,591 / 122,880 = 29.7778%. The original 3.841 is a rounded validation reading before conversion to half precision. The evaluator accepts a deviation below 0.002 nats to allow for storage precision and numeric order. It reports the actual value.

The original loop records the validation loss after each update whose zero-based index is divisible by 1,000. Thus the first and next-to-last readings follow 1 and 13,001 updates, respectively. The final value follows the loop and measures all 14,000 updates. The historical [curve](../../src/lib/lesson-llm.ts) contains saved scalars. No intermediate model snapshots were recovered. The lesson keeps the Python example’s historical labels but explicitly explains the time axis.

The [in-browser exercise](../../src/components/lesson/SentenceScore.tsx) evaluates short English examples locally. It uses a fresh key/value cache, teacher-forces the exact preceding tokens, scores the full vocabulary and never writes a parameter. The sentence panel omits the unconditioned first token. Its link to the generation inspector passes the selected prefix IDs only when you choose to follow it. Probabilities in that inspector are normalized over the eligible top choices. Tests compare all conditional probabilities with full-prefix inference, finite differences, validation counts, corpus digests and tie handling. The separate NumPy training desk uses a different model.
