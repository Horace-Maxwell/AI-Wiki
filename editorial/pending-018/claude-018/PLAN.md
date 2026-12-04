# Batch 018 plan (Claude, 2026-12)

| Group | Topics |
|---|---|
| A deployment and efficiency (12) | continuous-batching, inference-latency, quantization, post-training-quantization, quantization-aware-training, pruning, knowledge-distillation, onnx, edge-ai, mobile-inference, browser-inference, ml-containers |
| B operations (11) | deployment-strategies, canary-shadow, ml-monitoring, data-drift, concept-drift, model-rollback, ml-testing, ml-ci-cd, ml-observability, ai-cost-models, energy-efficiency |
| C privacy and incidents (4) | privacy-engineering, federated-learning, secure-aggregation, ml-incident-response |
| D data and metrics (12) | cross-validation, data-leakage, dataset-documentation, data-labeling, inter-annotator-agreement, confusion-matrix, precision-recall, roc-auc, pr-auc, regression-metrics, calibration-metrics, ranking-metrics |
| E evaluation practice (11) | human-evaluation, llm-as-judge, benchmark-contamination, ablation-studies, reproducibility, effect-sizes, benchmark-design, slice-evaluation, out-of-distribution, stress-testing, evaluation-reporting |

Pipeline per pair (same as batch 017): one subagent researches and writes, an independent subagent checks (and does the D012 readability pass in both languages), then the main session integrates with the full checks and commits. No Gemini pass. At most three subagents at once. The batch stays on branch `batch-018` until all 50 pass, then fast-forwards into main and is pushed (user instruction 2026-12-03: finish everything without asking).
