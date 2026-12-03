# Batch 017 plan (Claude, 2026-12)

| Group | Topics |
|---|---|
| A causal inference II (12) | do-calculus, potential-outcomes, randomized-experiments, propensity-scores, inverse-probability-weighting, doubly-robust-estimation, instrumental-variables, difference-in-differences, regression-discontinuity, causal-discovery, counterfactuals, heterogeneous-treatment-effects |
| B interpretability (11) | interpretable-models, feature-importance, permutation-importance, partial-dependence, lime, shap, integrated-gradients, saliency-maps, mechanistic-interpretability, activation-patching, concept-activation-vectors |
| C uncertainty (4) | aleatoric-epistemic, deep-ensembles, conformal-prediction, uncertainty-calibration |
| D MLOps (7) | ml-lifecycle, data-pipelines, feature-stores, data-versioning, experiment-tracking, model-registry, training-pipelines |
| E distributed training (8) | distributed-training, data-parallelism, tensor-parallelism, pipeline-parallelism, zero-optimization, fsdp, all-reduce, checkpoint-recovery |
| F hardware and serving (8) | gpu-memory, memory-bandwidth, gpu-kernels, model-compilation, operator-fusion, model-serving, batch-inference, dynamic-batching |

Pipeline per pair: research+write subagent → Gemini style pass (when the app is free) → independent checker → integrate → full checks → commit. At most three subagents at once. The batch stays on branch `batch-017` until all 50 pass, then fast-forwards into main and is pushed (user instruction 2026-12-03: finish everything without asking).
