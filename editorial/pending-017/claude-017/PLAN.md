# Batch 017 plan (Claude, 2026-12)

| Group | Topics |
|---|---|
| A causal inference II (12) | do-calculus, potential-outcomes, randomized-experiments, propensity-scores, inverse-probability-weighting, doubly-robust-estimation, instrumental-variables, difference-in-differences, regression-discontinuity, causal-discovery, counterfactuals, heterogeneous-treatment-effects |
| B interpretability (11) | interpretable-models, feature-importance, permutation-importance, partial-dependence, lime, shap, integrated-gradients, saliency-maps, mechanistic-interpretability, activation-patching, concept-activation-vectors |
| C uncertainty (4) | aleatoric-epistemic, deep-ensembles, conformal-prediction, uncertainty-calibration |
| D MLOps (7) | ml-lifecycle, data-pipelines, feature-stores, data-versioning, experiment-tracking, model-registry, training-pipelines |
| E distributed training (8) | distributed-training, data-parallelism, tensor-parallelism, pipeline-parallelism, zero-optimization, fsdp, all-reduce, checkpoint-recovery |
| F hardware and serving (8) | gpu-memory, memory-bandwidth, gpu-kernels, model-compilation, operator-fusion, model-serving, batch-inference, dynamic-batching |

Pipeline per pair: research+write subagent → independent checker (who also does the D012 readability pass) → integrate → full checks → commit. At most three subagents at once. The batch stays on branch `batch-017` until all 50 pass, then fast-forwards into main and is pushed (user instruction 2026-12-03: finish everything without asking).

## Gemini style pass dropped for this batch (2026-12-03)
In batch 016 the Gemini app's opening-section edits were small, and checkers had to revert about one in six for dropping hedges or changing meaning. Each pass also means retyping the whole opening into the app by hand. From batch 017 the independent checker does the readability pass (D012) on the opening sections in both languages itself, and no Gemini edits are applied.
