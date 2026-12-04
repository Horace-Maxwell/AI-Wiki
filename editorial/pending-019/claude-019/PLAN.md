# Batch 019 plan (Claude, 2026-12)

| Group | Topics |
|---|---|
| A applications in industry (12) | application-selection, tabular-prediction, fraud-detection, credit-modeling, demand-forecasting, time-series-forecasting, predictive-maintenance, industrial-inspection, supply-chain-ai, ai-search-products, customer-support-ai, document-intelligence |
| B science, health and education (12) | intelligent-tutoring, learning-analytics, medical-imaging, clinical-prediction, drug-discovery, protein-structure, genomics-ai, materials-discovery, weather-forecasting, climate-ai, agriculture-ai, remote-sensing |
| C other domains (11) | autonomous-driving, traffic-optimization, cybersecurity-ai, code-generation, software-testing-ai, scientific-discovery, theorem-proving-applications, creative-tools, accessibility-ai, legal-document-analysis, public-sector-ai |
| D deploying applications (5) | human-ai-teaming, product-experimentation, roi-measurement, application-failure-analysis, build-buy-decisions |
| E responsible AI (10) | responsible-ai, ai-risk-management, fairness-definitions, fairness-tradeoffs, dataset-bias, representation-harms, algorithmic-discrimination, ai-privacy, differential-privacy, membership-inference |

Pipeline per pair (same as batch 018): one subagent researches and writes, an independent subagent checks (and does the D012 readability pass in both languages), then the main session integrates with the full checks and commits. No Gemini pass. At most three subagents at once. The batch stays on branch `batch-019` until all 50 pass, then fast-forwards into main and is pushed (user instruction 2026-12-03: finish everything without asking).
