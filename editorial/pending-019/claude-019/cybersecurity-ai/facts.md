# cybersecurity-ai — fact sheet (batch 019)

## Scope

**This article answers:** how machine learning is used on the defensive side of computer security, and why it is harder there than in most applications. It covers network intrusion detection (misuse vs anomaly detection; Sommer & Paxson's arguments: outlier detection vs classification and the closed-world assumption, the high cost of errors and the base-rate problem, the semantic gap between an anomaly and an actionable report, traffic diversity, evaluation without good data, the adversarial setting); malware classification and its evaluation pitfalls (Arp et al.'s ten pitfalls, with sampling bias, data snooping incl. temporal snooping, spurious correlations, inappropriate measures, base-rate fallacy, lab-only evaluation, inappropriate threat model); alert triage under a fixed analyst budget; adversaries who adapt (evasion and poisoning, conceptual level only); and language models in security work only as far as a read source supports (Chen et al. 2021 appendix G: Codex compared with simple static analysis tools for vulnerability discovery, 2021-era models).

**Security content rule:** defensive uses, detection and evaluation only. No exploit code, malware, attack instructions or step-by-step offensive techniques. Attacks are described only at the level the cited sources use (evasion = attackers adjusting activity to avoid detection; poisoning = corrupting training data).

**Neighbouring topics (catalogue IDs):**
- Published, link: `precision-recall`, `pr-auc`, `roc-auc`, `imbalanced-learning`, `bayes-theorem`, `confusion-matrix`, `cost-sensitive-learning`, `isolation-forest`, `one-class-svm`, `concept-drift`, `data-leakage`, `train-test-splits`, `sampling-bias`, `fraud-detection` (alert budgets, label delay, time splits — do not repeat its material in depth), `benchmark-design`, `code-generation` is a batch sibling (see below).
- Not published (inline code, neutral): `adversarial-examples`, `data-poisoning`, `prompt-injection`, `ai-red-teaming`.
- Batch-019 siblings, inline code: `code-generation` (secure code from code models), `software-testing-ai`, `ai-risk-management`.

## Kind and level

`engineering`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `sommer-paxson-closed-world-2010-scoped-019` (new) | R. Sommer and V. Paxson, "Outside the Closed World: On Using Machine Learning For Network Intrusion Detection". Open copy from icir.org (`oakland10-ml.pdf`, 12 pp., PDF created 2010-03-05). The PDF carries no venue line; venue (2010 IEEE Symposium on Security and Privacy, pp. 305–316, DOI 10.1109/SP.2010.25) taken from the Crossref record. Read in full via pdftotext: abstract, §I introduction, §II ML in intrusion detection, §III A–E (outlier detection, high cost of errors, semantic gap, diversity of network traffic, difficulties with evaluation incl. data, mind the gap, adversarial setting), §IV A–D recommendations, §V conclusion. References list not read item by item. Cited by section. |
| `arp-dos-donts-2022-scoped-019` (new) | D. Arp, E. Quiring, F. Pendlebury, A. Warnecke, F. Pierazzi, C. Wressnegger, L. Cavallaro, K. Rieck, "Dos and Don'ts of Machine Learning in Computer Security", Proc. 31st USENIX Security Symposium, 2022, pp. 3971–3988 (open-access PDF from usenix.org, 19 pp. incl. cover). Read via pdftotext: abstract, §1, §2 (P1–P10 with descriptions, security implications, recommendations, prevalence bars), §3 prevalence analysis incl. author survey and takeaways, §4.1–4.5 impact analysis (Android malware, vulnerability discovery, authorship attribution, network intrusion detection), §5 limitations, §6 related work, §7 conclusion. Not read: appendices A–B in detail (label cleansing, survey details), references. Table 1 cell values were garbled in text extraction and are not cited; only the prose numbers. |
| `chen-codex-humaneval-2021-scoped-019` (new; shared with `code-generation`) | M. Chen et al., "Evaluating Large Language Models Trained on Code", arXiv:2107.03374v2 (14 Jul 2021). For this topic: §7.5 security implications and appendix G.2 (vulnerability discovery vs SAST tools; malware component generation is mentioned in the source but deliberately not detailed here). Full reading record in the `code-generation` facts. |

Notes consulted for orientation only: none from the user's Obsidian vault.

Not read (not cited): Axelsson 2000 (base-rate fallacy, cited by both sources — only their summaries of it are used and are attributed to them); Pendlebury et al. TESSERACT; Biggio et al., Barreno et al. taxonomies; any vendor report on LLMs in security operations centres; any dataset paper (DARPA/KDD, Mirai/Kitsune) beyond what Arp et al. and Sommer & Paxson say about them.

## Key claims

1. Network intrusion detection systems are traditionally divided into misuse detection (precise descriptions of known malicious behaviour, usually byte-signature systems) and anomaly detection (a model of normal activity; deviations are flagged). [sommer §I]
2. In operational settings in 2010, Sommer & Paxson observed almost exclusively misuse detectors, despite extensive academic research on ML-based anomaly detection. [sommer abstract, §I]
3. Their main claim is that finding attacks is fundamentally different from other ML applications, which makes effective use of ML harder; they stress that ML is not an inappropriate tool, but needs care. [sommer §I]
4. ML is better at finding similarities (classification) than meaningful outliers; anomaly detection trains only on normal traffic, so it needs a near-perfect model of normality — the "closed world" assumption rarely holds. They conclude anomaly detection is better suited to variations of known attacks than to novel ones. [sommer §III-A]
5. Errors are costly in both directions: each false positive costs analyst time; a single missed compromise can be serious. Citing Axelsson, they note that even a very small false-positive rate can make an IDS unusable. [sommer §III-B]
6. The semantic gap: an anomaly detector reports what has not been seen before, benign or not; operators need actionable reports ("what does it mean?"), and site-specific security policies are often vague. [sommer §III-C]
7. Network traffic is highly variable over short intervals (bursts, heavy tails); aggregation over hours or days stabilises it, and deployed anomaly systems tend to use highly aggregated features; researchers often fail to check whether simple non-ML methods work equally well. [sommer §III-D]
8. Sound evaluation is harder than building the detector: public datasets (DARPA 1998/99, KDD Cup) were about a decade old and inadequate; real traffic is sensitive; simulation lacks realism; anonymisation removes the artifacts detectors look for; lab networks differ from upstream traffic. [sommer §III-E1]
9. Evasion — attackers adjusting activity to avoid detection — is a fundamental problem; anomaly detectors face extra risk. Sommer & Paxson judged, for most non-targeted attacks, that the practical impact of sophisticated evasion was smaller than the other challenges. [sommer §III-E3]
10. Recommendations: understand what the system is doing; state the threat model; keep scope narrow; reduce the cost of false positives (narrow scope, aggregation, stable features, post-processing/correlation with other detectors, extra context for analysts); evaluate on multiple real datasets, examine false positives manually and relate them to traffic semantics; ground truth must come from a mechanism independent of the detector; inspect true positives too (the "tank and sky" story); ask operators. [sommer §IV]
11. Arp et al. identify ten pitfalls across the ML workflow: P1 sampling bias, P2 label inaccuracy, P3 data snooping, P4 spurious correlations, P5 biased parameter selection, P6 inappropriate baseline, P7 inappropriate performance measures, P8 base-rate fallacy, P9 lab-only evaluation, P10 inappropriate threat model. [arp §2, Fig. 1]
12. They reviewed 30 papers from the top four security conferences over ten years; every paper had at least three pitfalls; sampling bias was at least partly present in 90% and data snooping in 73%; only 22% of instances were discussed in the text. [arp §3]
13. Data snooping has three forms: test snooping (using the test set before final evaluation), temporal snooping (ignoring time dependencies) and selective snooping (cleaning data with information not available in practice); temporal snooping has been found in learning-based malware detection and leads to overestimation. Recommendation: split test data early, respect temporal order, and complement well-known datasets with recent data. [arp §2.2 P3]
14. Spurious correlations: artifacts unrelated to the task create shortcuts, e.g. an IDS learning an IP range. [arp §2.2 P4]
15. Base-rate fallacy: with a dominant negative class, even a very low FPR gives many false positives; their example: 99% TPR at 1% FPR with a 1:100 class ratio corresponds to 100 false positives for every 99 true positives. They recommend precision–recall measures, bounded AUC at tractable FPRs, and discussing false positives relative to the negative base rate. [arp §2.3 P7, P8]
16. Android malware case: mixing benign apps from Google Play with malware from Chinese markets (D1) versus malware also from Google Play (D2): recall dropped by more than 10% (DREBIN features) and 15% (OPSEQS) while accuracy was only slightly affected; the URL play.google.com was among the five most discriminative benign features — the model learned app origin. [arp §4.1]
17. In AndroZoo, sampling without constraints gives roughly an 80% chance of a Google Play app; with a threshold of 10 antivirus detections, a 70% chance of a Chinese-market app. [arp §4.1]
18. Intrusion detection case: on a lab Mirai capture, a simple boxplot rule on packet frequency per 10-second window matched or beat the Kitsune autoencoder ensemble (AUC 0.998 vs 0.968), especially at low FPR; the attack was "overly conspicuous" in the lab data. [arp §4.4, Table 5]
19. Vulnerability-discovery case: a linear SVM on n-grams beat a recurrent network (VulDeePecker) that relied on artifacts such as buffer sizes. [arp §4.2]
20. P10: learning-based security systems face poisoning and evasion; threat models should assume an adaptive adversary, and white-box evaluation (Kerckhoffs) is recommended; adversarial evaluation is "not an add-on". [arp §2.4 P10]
21. Labels from services such as VirusTotal are not always consistent; adversary behaviour can shift class ratios over time (label shift). [arp §2.1 P2]
22. Lab-only evaluation (closed-world, limited time span) overstates practical impact; temporal and spatial relations, runtime and storage constraints should be considered. [arp §2.4 P9]
23. Arp et al. frame their work as reaching "outside the closed world" a decade after Sommer & Paxson. [arp §7]
24. Codex (2021) did not perform well at vulnerability discovery compared even with rudimentary static application security testing (SAST) tools; the authors found no case where Codex gave better or more efficient results than SAST tools, and expected more capable models to do better in future. [chen app. G.2]
25. Chen et al. also note that training data from public repositories should be treated as untrusted, since attackers may corrupt training data to trigger specific behaviours (a poisoning concern). [chen §7.5]

## Equations

$$\text{precision}=\frac{\text{TPR}\cdot\pi}{\text{TPR}\cdot\pi+\text{FPR}\cdot(1-\pi)}$$
π = prevalence of attacks among events; TPR = share of attacks flagged; FPR = share of benign events flagged. Bayes' rule.

$$\text{false alerts per day}=\text{FPR}\cdot(1-\pi)\cdot N$$
N = events per day.

$$N\big[(1-\pi)\,Q(t)+\pi\,Q(t-\Delta)\big]=B$$
Alert budget B; benign scores N(0,1), attack scores N(Δ,1); Q = upper tail of the standard normal; t is the threshold that fills the queue. (Our model.) For this model the ROC AUC is Φ(Δ/√2).

## Worked example (example.py, numpy + math, seed 2022, < 1 s)

Part 1 (analytic): 10,000,000 events/day, prevalence 1e-5 (100 attacks/day), TPR 0.99. FPR 1e-2 → 99,999 false alerts, precision 0.0010; 1e-3 → 10,000, 0.0098; 1e-4 → 1,000, 0.0901; 1e-5 → 100, 0.4975; 1e-6 → 10, 0.9083. At Arp's 1:100 ratio (TPR 0.99, FPR 0.01): 99 true vs 100 false alerts, precision 0.497.

Part 2 (analytic, our model): Δ = 4, ROC AUC 0.9977. Budget 100 → threshold 4.363, 35.8 attacks found (share 0.358), queue precision 0.3583; 500 → 3.918, 53.3 (0.533), 0.1065; 2,000 → 3.549, 67.4 (0.674), 0.0337; 10,000 → 3.093, 81.8 (0.818), 0.0082.

Part 3 (simulation): 24 months × 1,000 samples, 10% malware, 20 features; benign drifts slowly; 16 malware families, a new one every 1.5 months, each active 6 months. Logistic regression (numpy, 400 gradient steps); threshold at 1% FPR on held-out training-period benign data. Random 70/30 split: detection rate 0.663, FPR 0.009, precision 0.893. Temporal split (train months 0–11, calibrate on 10–11, test 12–23): 0.317, FPR 0.010, precision 0.784; by quarter 0.527, 0.280, 0.233, 0.227. Parameters (family spread 1.2, shared offset 0.45) were chosen so the effect is visible; say so in the text. Precision here is at a 10% malware share, far above realistic prevalence.

## Exercises (with answers)

1. (Understanding) Why do Sommer & Paxson think anomaly detection is a poor fit for finding novel attacks? — ML classifiers learn to separate classes they have seen; an anomaly detector trained only on normal traffic needs a perfect model of normality (closed-world assumption), and anything unusual, benign or not, is flagged. It is better at variations of known attacks.
2. (Hand calculation) 1,000,000 events/day, 1 attack in 10,000, TPR 0.9, FPR 0.001. — Attacks 100, TP 90; benign 999,900, FP 999.9 ≈ 1,000; precision 90/1,090 ≈ 0.083. To keep total alerts near 200/day with TP≈90, FP must be ≈110, so FPR ≈ 110/999,900 ≈ 1.1×10⁻⁴, about nine times lower.
3. (Evidence judgment) A malware paper reports high accuracy on a random split, with benign apps from one store and malware from others. — Sampling bias (P1) and spurious correlation (P4) likely: Arp et al.'s experiment shows recall dropping by more than 10% and 15% when sources are matched, accuracy barely moving, and play.google.com as a top benign feature. Ask for source-matched data, temporal split, recall/precision at realistic ratio.
4. (Boundary/counterexample) "ROC AUC 0.998, so the detector is ready." — AUC ignores prevalence; at 1 in 100,000, the toy with AUC 0.9977 yields queue precision 0.1065 at a 500-alert budget and finds only 53% of attacks. Arp et al.'s simple boxplot rule also matched a deep model on AUC in lab data. Need precision at the operating point, base-rate discussion, real data.
5. (Transfer/method choice) Should a team detect leaks of card-number-like data with an anomaly detector? — Sommer & Paxson: some sensitive data (e.g. account numbers) follow schemes that can be checked automatically; an anomaly detector without such descriptions has little hope. Use a specification/pattern check first, narrow scope, measure false positives (note their remark that phone numbers can resemble other ID numbers).

## Chinese terminology

| English | Chinese |
|---|---|
| intrusion detection system (IDS) | 入侵检测系统 |
| misuse detection | 误用检测 |
| signature | 特征签名 |
| anomaly detection | 异常检测 |
| closed-world assumption | 封闭世界假设 |
| false positive / false alert | 误报（假阳性） |
| false negative | 漏报 |
| base rate / prevalence | 基础比率 / 流行率 |
| base-rate fallacy | 基础比率谬误 |
| semantic gap | 语义鸿沟 |
| threat model | 威胁模型 |
| evasion | 规避 |
| poisoning | 投毒 |
| sampling bias | 抽样偏差 |
| label inaccuracy | 标签不准确 |
| data snooping | 数据窥探 |
| temporal snooping | 时间窥探 |
| spurious correlation | 伪相关 |
| lab-only evaluation | 只在实验室评估 |
| alert triage | 告警分诊 |
| analyst | 分析员 |
| malware | 恶意软件 |
| static application security testing (SAST) | 静态应用安全测试 |
| ground truth | 真实标签 |

## Pitfalls for the writer

- Sommer & Paxson do not give base-rate numbers themselves; they cite Axelsson. The numbers in the article come from our example and Arp's 1:100 example.
- Sommer & Paxson's evasion judgment is from 2010 and for non-targeted attacks; present it as their view, next to Arp's 2022 recommendation to assume an adaptive adversary.
- Arp's prevalence figures are from their 30-paper sample; do not generalise to "90% of security ML papers".
- Arp's Mirai/boxplot result does not show the boxplot method works in the wild (they say so).
- The LLM claim is about 2021 Codex models only; do not extend to current systems. No source read covers LLMs in security operations centres.
- No attack mechanics: describe evasion and poisoning only conceptually.
- Venue of Sommer & Paxson comes from Crossref, not the PDF.

## Checker corrections (independent AI check, 2026-12-04)

- Claim 18: Arp et al. (section 4.4) say the boxplot rule and Kitsune perform similarly in terms of ROC AUC (0.998 vs 0.968); the boxplot rule is better at low false-positive rates. The article no longer says the simple rule "beat" the deep model on AUC (exercise 4 reworded).
- Claim 24: Chen et al. appendix G.2 say "better or more efficient" results, not "faster"; the article now says "more efficient".
- Claim 5: Sommer and Paxson say a single compromised system can seriously undermine the integrity of the IT infrastructure; the article now says this instead of "compromise a whole organisation". The article also states that Sommer and Paxson do not work through the base-rate arithmetic themselves.
- Claim 13 framing: "temporal snooping matters most for malware" was the writer's own ranking; the article now calls it a particular risk for malware.
- Worked example: the Part 3 rates depend on the random seed (2022); the article now states the seed and that only the direction of the gap is the point.
