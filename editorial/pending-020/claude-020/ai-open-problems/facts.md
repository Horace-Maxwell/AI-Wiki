# ai-open-problems — fact sheet (batch 020, research only; prose to be written by Gemini from this file)

## Proposed metadata

- **Title (en):** Open problems in AI: what four research agendas list as unsolved
- **Title (zh):** AI 的开放问题：四份研究议程列出的未解难题
- **Description (en):** A survey of surveys: the unsolved problems named by four dated sources — Chollet (2019) on generalisation and its measurement, Marcus (2020) on robust AI, Hendrycks et al. (2021) on ML safety and Anwar et al. (2024) on assuring large language models — where they overlap, where they disagree, and a small synthetic illustration of one shared problem, distribution shift.
- **Description (zh):** 一篇“综述的综述”：四份有日期的文献列出的未解问题——Chollet（2019）谈泛化及其测量，Marcus（2020）谈稳健的 AI，Hendrycks 等人（2021）谈机器学习安全，Anwar 等人（2024）谈如何保证大语言模型的对齐与安全——它们在哪些问题上重合、在哪些地方分歧，并用一个合成小例子说明其中一个共同问题：分布偏移。
- **Kind:** `concept`. **Level:** `intermediate`.
- **Contested topic (batch-020 rule).** Every problem is presented as raised by a named source at a stated date. The article does not rank problems, does not forecast, and does not say which problems have since been solved (nothing after 2026-09-04 was read; the sources date from November 2019 to September 2024). Disagreements are shown side by side, attributed.

## Scope

**This article answers:** what "open problem" means here (a problem a dated research agenda says is unsolved); what each of four agendas lists, in its own categories; which problems recur across them (robustness and calibration under distribution shift; reliable evaluation; specifying and steering objectives; understanding models from the inside; security against adversaries; sociotechnical questions); where they disagree (scale versus built-in knowledge; how speculative a listed problem may be; whether scaling may sidestep some problems); and how to read such lists (dates, scope, authors' stated limits).

**Neighbouring topics (do not duplicate; link):**
- Published, link: [Generalization](/en/wiki/generalization/), [Out-of-distribution evaluation](/en/wiki/out-of-distribution/) (the shift problem in depth), [Uncertainty calibration](/en/wiki/uncertainty-calibration/) and [Calibration metrics](/en/wiki/calibration-metrics/) (ECE, reliability diagrams), [LLM calibration](/en/wiki/llm-calibration/), [Adversarial examples](/en/wiki/adversarial-examples/), [Backdoor attacks](/en/wiki/backdoor-attacks/), [Data poisoning](/en/wiki/data-poisoning/), [Prompt injection](/en/wiki/prompt-injection/), [Jailbreak evaluation](/en/wiki/jailbreak-evaluation/), [Misuse and dual use](/en/wiki/misuse-dual-use/), [Mechanistic interpretability](/en/wiki/mechanistic-interpretability/), [Benchmark contamination](/en/wiki/benchmark-contamination/), [Benchmark design](/en/wiki/benchmark-design/), [LLM limitations](/en/wiki/llm-limitations/), [LLM hallucinations](/en/wiki/llm-hallucinations/), [Common-sense reasoning](/en/wiki/common-sense-reasoning/), [The symbolic–connectionist debate](/en/wiki/symbolic-connectionist-debate/) (Marcus vs the "bitter lesson"), [In-context learning](/en/wiki/in-context-learning/), [Scaling laws](/en/wiki/scaling-laws/), [AI red teaming](/en/wiki/ai-red-teaming/), [AI and labour](/en/wiki/ai-labor/).
- Batch-020 siblings, inline code only (not yet published): `alignment-problem` (owns alignment concepts), `reward-hacking` (proxy gaming / specification gaming), `scalable-oversight`, `ai-societal-scenarios` (forecasts and societal scenarios belong there), `artificial-general-intelligence` (owns Chollet's definition of intelligence and the ARC details), `neurosymbolic-ai` (owns hybrid architectures), `open-ended-learning` (Chollet's teacher–student proposal relates to it), `global-ai-governance`.

## Sources actually read (fetched 2026-12-06 with plain curl from arXiv; PDFs read as pdftotext output; versioned URLs checked byte-identical)

| ID | Full reference and URL | What was read |
|---|---|---|
| `chollet-measure-of-intelligence-2019-scoped-020` (reused unchanged from `artificial-general-intelligence`) | F. Chollet, "On the Measure of Intelligence", arXiv:1911.01547v2 (25 Nov 2019; text dated 5 Nov 2019). https://arxiv.org/abs/1911.01547v2 | For this topic: abstract; §I.3.2 (pp. 9–11); §III.2 (pp. 53–54); §III.3.2 (pp. 55–56); "Taking stock" (pp. 56–57). |
| `marcus-next-decade-ai-2020-scoped-020` (new) | G. Marcus, "The Next Decade in AI: Four Steps Towards Robust Artificial Intelligence", arXiv:2002.06177v3 (19 Feb 2020; v1 14 Feb; text dated 17 Feb 2020). https://arxiv.org/abs/2002.06177v3 | Abstract, contents, §1 (pp. 3–8), opening of §2 to p. 11, §3.4 (pp. 53–54). |
| `hendrycks-unsolved-ml-safety-2021-scoped-020` (new) | D. Hendrycks, N. Carlini, J. Schulman, J. Steinhardt, "Unsolved Problems in ML Safety", arXiv:2109.13916v5 (16 Jun 2022; v1 28 Sep 2021). https://arxiv.org/abs/2109.13916v5 | Main text pp. 1–13 in full. |
| `anwar-foundational-challenges-llm-2024-scoped-020` (new) | U. Anwar et al. (42 authors), "Foundational Challenges in Assuring Alignment and Safety of Large Language Models", TMLR (09/2024); arXiv:2404.09932v2 (6 Sep 2024; v1 15 Apr 2024). https://arxiv.org/abs/2404.09932v2 | Abstract and contents (pp. 1–5), Reader's Guide (p. 6), §1 (pp. 7–9), §2.2.3–2.2.4 (pp. 19–20), §5.1–5.2 (pp. 110–111). Only the headings of the other challenges. |

Not read and not cited: Sutton's "The Bitter Lesson" (only as Marcus quotes it), Amodei et al. 2016 (only as Hendrycks et al. and Anwar et al. describe their relation to it; it is cited by the pending `alignment-problem`), Hendrycks et al. 2023 and Critch & Krueger 2020 (only named by Anwar et al. as covering speculative challenges), Bengio et al. 2019, Marcus 2018, Kenton et al. 2021, Morris et al. 2023, any later status updates. Do not say whether any listed problem has been solved since.

## Key claims (each with locator; date every source in the prose)

### A. Chollet, November 2019 — generalisation and how to measure it
1. Chollet distinguishes **system-centric** generalisation (handling situations the system itself has not seen) from **developer-aware** generalisation (situations neither the system nor its developer has seen, so the developer's built-in knowledge is accounted for). [chollet §I.3.2 pp. 9–10]
2. He orders degrees of generalisation: absence of generalisation; **local** generalisation or "robustness" (new points from a known distribution for a known task — what ML has mostly studied); **broad** generalisation or "flexibility" (a broad category of tasks, including situations the creators did not foresee); **extreme** generalisation (entirely new tasks sharing only abstract commonalities). In 2019 he wrote that arguably even the most advanced AI systems were not at broad generalisation. [chollet §I.3.2 pp. 10–11]
3. He lists the open weaknesses of his own benchmark, ARC: generalisation is not quantified; test validity is not established; only 1,000 tasks, possibly overlapping, so shortcuts may exist; the format is closed-ended and binary; and the Core Knowledge priors it assumes are not well understood ("an open problem"). [chollet §III.2 pp. 53–54] (ARC itself is described in `artificial-general-intelligence`.)
4. As an alternative to hand-crafted tests he proposes a "teacher" program that keeps generating novel, solvable tasks for "student" programs, drawing on an external source of complexity, and compares it to POET. [chollet §III.3.2 pp. 55–56]
5. He says his framework is not a definitive solution and was designed to be actionable rather than consensual. [chollet pp. 56–57]

### B. Marcus, February 2020 — robust AI
6. Marcus defines **robust artificial intelligence** as intelligence that, while not necessarily superhuman or self-improving, can be counted on to apply what it knows to a wide range of problems systematically and reliably, as we would expect of an ordinary adult; he calls it a more modest goal than AGI. [marcus §1 p. 3]
7. He contrasts it with narrow intelligence (excellent on one task, not transferable to modestly different circumstances) and "pointillistic" intelligence (works in many cases but fails unpredictably in similar ones), with examples of a school bus misclassified on its side and a reading system fooled by distractor sentences. [marcus §1 pp. 3–4]
8. His assessment in 2020: deep learning had proven "data hungry, shallow, brittle, and limited in their ability to generalize" (citing his 2018 paper); he quotes Bengio et al. (2019) that current methods "seem weak" when required to generalise beyond the training distribution. [marcus §1 pp. 4–5] — attribute; his view.
9. He illustrates with GPT-2 continuations that get the answer type right but the content wrong (where the dry-cleaning is; how many frogs are on a log), arguing that such systems lack an updatable internal model of the world. [marcus §1 pp. 5, 8]
10. Toy example he gives: a network trained on binary strings whose last bit is always 0 learns the identity function within that distribution, but on test strings ending in 1 gives a different answer from the "obvious" one humans give. [marcus §2 pp. 9–11]
11. **Contested view, side by side:** Marcus quotes Sutton's essay "The Bitter Lesson" — general methods that leverage computation are "ultimately the most effective, and by a large margin" — and replies that Sutton's examples come from closed-ended domains (games, object classification, speech recognition) whereas common sense is open-ended. [marcus §1 pp. 7–8] (Sutton's essay was not read; quote it only as Marcus quotes it.)
12. His proposal: a four-step program — hybrid neuro-symbolic architectures; large-scale, partly innate knowledge (abstract and causal); tools for reasoning over it; and richer cognitive models — which he says does not require abandoning deep learning. [marcus §3.4 pp. 53–54; contents p. 2]

### C. Hendrycks, Carlini, Schulman & Steinhardt, September 2021 (v5 June 2022) — unsolved problems in ML safety
13. They define ML Safety research as ML research aimed at making the adoption of ML more beneficial, with emphasis on long-term and long-tail risks, and present four problems: **Robustness** (withstanding hazards), **Monitoring** (identifying hazards), **Alignment** (steering ML systems) and **Systemic Safety** (reducing deployment hazards). [hendrycks abstract, §1 p. 1; Fig. p. 2]
14. Why start early, in their argument: they cite a report that about 75 % of the most critical decisions determining a system's safety occur early in development; ML systems are trained pointwise, are not modular, and show emergent capabilities, so old software-safety methods may not transfer; competitive pressure can push shortcuts. [hendrycks §1 pp. 1–2] — attribute.
15. Robustness: rare long-tail "Black Swan" events; they state that models trained on Internet data and petabytes of driving data were still not robust to long-tail road scenarios; they call for benchmarks with "wild" distribution shifts that cause large accuracy drops, and attention to "competent errors" where an agent competently does the wrong thing. [hendrycks §2.1 p. 3]
16. Adversarial robustness: defences "struggling to keep pace" with attacks; research should go beyond small ℓp-norm perturbations to perceptible and unforeseen attacks, limited-query settings, and certification. [hendrycks §2.2 p. 4]
17. Monitoring: anomaly detectors should warn operators; they state that detectors for large-scale images could not reliably flag previously unseen random noise as anomalous. Calibration: model uncertainties are often overconfident, and "the greater challenge is calibration on testing data that is unlike the training data". Also listed: honest and truthful outputs, backdoors (hidden trojans), and emergent hazardous capabilities that designers do not anticipate (e.g. arithmetic appearing in larger GPT-3 models). [hendrycks §3 pp. 5–7]
18. Alignment: besides a societal problem (goals may be set by companies that do not solely pursue the public interest), four technical problems — objectives are difficult to specify, difficult to optimise, proxies are brittle (proxy gaming; Goodhart's law; an RL boat-racing agent that gained a high score by going the wrong way, catching fire and colliding with other boats instead of finishing the race), and proxies can lead to unintended consequences (e.g. power-seeking or self-preservation as instrumental goals). [hendrycks §4 pp. 8–10]
19. Systemic safety: ML for cybersecurity (defensive uses) and ML to improve institutional epistemics and decision making. [hendrycks §5 pp. 11–12]
20. They present the list as non-exhaustive and the four problems as interdependent, using a "Swiss cheese" picture of layered protections; they describe their paper as a revised and expanded set of concrete problems relative to Amodei et al. 2016. [hendrycks §§6–7 pp. 12–13]

### D. Anwar et al., April 2024 (TMLR, v2 September 2024) — foundational challenges for LLMs
21. 42 authors identify **18 foundational challenges** in assuring the alignment and safety of large language models, in three categories, and pose **200+ research questions**, each roughly the size of a graduate thesis. [anwar abstract p. 1; p. 6; p. 7]
22. Category 1 — scientific understanding of LLMs (7 challenges): in-context learning is black-box; capabilities are difficult to estimate and understand; effects of scale are not well characterised; qualitative understanding of reasoning is lacking; agentic LLMs pose novel risks; multi-agent safety is not assured by single-agent safety; safety–performance trade-offs are poorly understood. [anwar contents pp. 2–3, §2.1–2.7]
23. Category 2 — development and deployment methods (6): pretraining produces misaligned models; finetuning methods struggle to assure alignment and safety; LLM evaluations are confounded and biased; interpretability tools are absent or lack faithfulness; jailbreaks and prompt injections threaten security; vulnerability to poisoning and backdoors is poorly understood. [anwar contents p. 3, §3.1–3.6]
24. Category 3 — sociotechnical (5): values to be encoded are not clear; dual-use capabilities enable misuse; LLM systems can be untrustworthy; socioeconomic impacts may be highly disruptive; LLM governance is lacking. [anwar contents pp. 3–4, §4.1–4.5]
25. Terminology they fix: **alignment** = intent alignment (a system "trying" to do what a human actor intends), with the intent fixed as the developer's; **safety** = unlikely to contribute to unplanned, undesirable harms; **assurance** = any way of providing evidence that a system is safe or aligned. They note alignment does not guarantee intended behaviour and could also make a system more dangerous if the developer intends. [anwar §1.2 p. 8]
26. Example of an evaluation problem they list: benchmark scores cannot tell a capability failure from an intent-alignment failure; one capability can be "overcounted" across benchmarks; non-robust capabilities give unreliable estimates; averages say little about individual examples; API-only access limits independent audits; prompting and finetuning can reveal a capability but cannot establish its absence. [anwar §2.2.3 pp. 19–20]
27. Scope choices they state: they prioritised challenges that are "unambiguous (i.e. not speculative)", prime for research and relevant to current and forthcoming LLMs, and point to other work for speculative challenges; 13 of the 18 are fully technical; the agenda is not exhaustive; governance discussion is biased toward the US, Europe and China. [anwar p. 7; §5.1 p. 110]
28. They say prior agendas such as Amodei et al. (2016) and Hendrycks et al. (2021) lack an explicit focus on LLMs, and that LLMs present novel challenges not discussed there. [anwar §1.1 p. 7; §5.2 p. 111]
29. They expect the list to change: some challenges may be sidestepped or solved as a side effect of performance advances such as scaling; others may become more critical. [anwar §5.1 p. 110]

### E. Cross-source reading (our synthesis — label it as the article's own comparison, not a source claim)
30. **Recurring problem: behaviour under distribution shift.** Chollet's local vs broad generalisation (claim 2), Marcus's "pointillistic" failures and out-of-distribution identity example (7, 10), Hendrycks et al.'s long tails and calibration on unlike data (15, 17), and Anwar et al.'s non-robust capabilities in benchmarks (26) all point at systems that work on familiar data and fail or stay confident on unfamiliar data.
31. **Recurring problem: evaluation.** Chollet (test validity, generalisation not quantified; 3), Hendrycks et al. (new stress-test benchmarks; 15), Anwar et al. (evaluations confounded and biased; 23, 26).
32. **Recurring problem: specifying and steering what systems pursue.** Hendrycks et al.'s alignment problems (18) and Anwar et al.'s intent alignment and unclear values (24–25); details belong to `alignment-problem` and `reward-hacking`.
33. **Disagreement on route:** Marcus (2020) argues for built-in knowledge, reasoning and cognitive models and against relying on scale alone; Sutton, as quoted by Marcus, argues general methods that leverage computation win in the long run (11–12). Anwar et al. (2024) leave open that scaling may sidestep some challenges (29). Present both, attributed; take no side.
34. **Disagreement on scope:** Hendrycks et al. emphasise long-tail and long-term risks (13); Anwar et al. deliberately exclude speculative challenges (27); Chollet and Marcus frame the open problem as capability (generalisation, robustness) rather than safety. Lists differ partly because their authors chose different scopes and dates.

## Equations (same in both languages)

$$p_{\text{train}}(x)\neq p_{\text{test}}(x),\qquad p_{\text{train}}(y\mid x)=p_{\text{test}}(y\mid x)$$
Covariate shift, the kind of distribution shift in the example. $x$ inputs, $y$ labels. Plain reading: the inputs move to a new region, but the rule that maps inputs to labels stays the same.

$$\mathrm{ECE}=\sum_{b=1}^{B}\frac{n_b}{n}\,\big|\,\mathrm{acc}(b)-\mathrm{conf}(b)\,\big|$$
Expected calibration error, as computed in the example with $B = 10$ equal-width bins of confidence from 0.5 to 1. $n_b$ points in bin $b$ of $n$; acc and conf are the bin's accuracy and mean confidence. Plain reading: on average, how far the model's stated confidence is from how often it is actually right. (Link calibration-metrics for the full treatment.)

$$d^2(x)=(x-\mu)^\top\Sigma^{-1}(x-\mu)$$
Squared Mahalanobis distance used as the toy input check: $\mu$ and $\Sigma$ are the mean and covariance of the training inputs; a test point is flagged if $d^2$ exceeds the 99th percentile of the training values. Plain reading: flag inputs that lie unusually far from where the training data was.

## Worked example (example.py; synthetic, deterministic, well under 1 s)

**Label it in the article as an illustration of ONE listed problem — robustness and calibration under distribution shift (Hendrycks et al. §2.1 and §3.2.1; Chollet's local vs broad generalisation; Marcus's out-of-distribution failures) — not a measurement of any real system.**

Setup: inputs $x=(x_1,x_2)$ with $x_1\sim N(m,0.5^2)$ and $x_2\sim N(0.5,1.5^2)$; the true rule, the same everywhere, is $P(y=1\mid x)=\sigma(4(x_2-x_1^2))$ — a curved boundary. A logistic regression (straight boundary) is fit by Newton's method on 4,000 training points with $m=0$, where the boundary is nearly flat. Test sets of 20,000 points move the mean of $x_1$ to $m=0.5,1.0,1.5,2.0$ (covariate shift: the labelling rule does not change).

Printed output (quote exactly):
- fitted weights (bias, x1, x2): [-0.763 0.108 3.264] — the model essentially learned "y = 1 when x2 is above about 0.23", which is right near $x_1=0$.
- shift 0.0: accuracy 0.895, mean confidence 0.895, ECE 0.004, flagged by input check 0.013
- shift 0.5: 0.857, 0.893, 0.037, 0.049
- shift 1.0: 0.744, 0.894, 0.150, 0.234
- shift 1.5: 0.590, 0.896, 0.306, 0.593
- shift 2.0: 0.478, 0.894, 0.416, 0.888
- reliability table at shift 2.0: confidence 0.5–0.7: share 0.135, mean confidence 0.601, accuracy 0.488; 0.7–0.9: share 0.202, mean confidence 0.814, accuracy 0.473; 0.9–1.0: share 0.663, mean confidence 0.979, accuracy 0.467.
- Points: in distribution the model is accurate and calibrated (accuracy equals mean confidence, 0.895; ECE 0.004). Under shift its accuracy falls to 0.478 while its confidence stays at about 0.89; two-thirds of shifted points get confidence above 0.9 but are right only 46.7 % of the time. A simple input check flags 88.8 % of points at the largest shift but only 4.9 % at shift 0.5, where accuracy has already dropped by 0.038 — detection helps with large shifts and misses mild ones. This mirrors, in miniature, Hendrycks et al.'s statement that calibration on data unlike the training data is the harder problem (claim 17).

**Disclosure for the article:** seed 7 was set before the first run and not changed. After the first run, one column (the Mahalanobis input check) was added; the other printed numbers did not change. The size of the shift, the curved rule and the model were chosen by the author to make the failure visible; the example demonstrates a mechanism, not a rate.

## Exercises (with answers)

1. **Understanding.** Name the four problem areas of Hendrycks et al. (2021) and give one example of each. Answer: Robustness — long-tail events or adversarial inputs; Monitoring — anomaly detection, calibration, backdoors, emergent capabilities; Alignment — objectives hard to specify or optimise, proxy gaming, unintended consequences; Systemic safety — ML for cybersecurity, better institutional decisions (claims 13–19).
2. **Hand calculation (ECE).** A model makes 100 predictions: 40 with confidence 0.6, of which 20 are right; 60 with confidence 0.95, of which 48 are right. Compute the ECE with these two bins. Answer: bin 1 accuracy 0.5, gap |0.5 − 0.6| = 0.1, weight 0.4 → 0.04; bin 2 accuracy 0.8, gap |0.8 − 0.95| = 0.15, weight 0.6 → 0.09; ECE = 0.13. The model is overconfident in both bins.
3. **Evidence judgment.** A vendor reports 99 % accuracy on its held-out test set and concludes the model is "robust". Using the sources, what is missing? Answer: a held-out set from the same distribution measures local generalisation only (Chollet §I.3.2); robustness concerns long-tail and shifted inputs (Hendrycks §2.1) and calibration on unlike data (§3.2.1); benchmark averages may hide non-robust capabilities and per-example failures (Anwar §2.2.3). Ask for shifted or held-out-domain tests, calibration under shift, and per-slice results. The toy shows accuracy 0.895 in distribution falling to 0.478 with confidence still about 0.89.
4. **Boundary / counterexample.** Does a high input-check flag rate prove the model is wrong on those inputs? Does a low flag rate prove it is right? Answer: neither. In the toy, at shift 0.5 only 4.9 % of points are flagged although accuracy already fell from 0.895 to 0.857; and flagged points can still be classified correctly (a flag says "unfamiliar", not "wrong"). Hendrycks et al. list anomaly detection as unsolved for exactly this reason (claim 17).
5. **Comparing sources.** Why do the four lists differ even where they overlap? Answer: different dates (2019–2024) and different scopes — Chollet and Marcus frame open problems as missing capabilities (generalisation, robust reasoning); Hendrycks et al. frame them as safety problems with emphasis on long-tail and long-term risk; Anwar et al. restrict themselves to LLMs and to non-speculative challenges (claims 2, 6, 13, 27). They also disagree on whether scaling helps (claims 11, 29).
6. **Method choice / transfer.** You must decide which open problem a new medical-imaging deployment is most exposed to, using these sources. What would you check, and which source frames each check? Answer: shift between hospitals or scanners (robustness to distribution shift — Hendrycks §2.1; Chollet's broad generalisation); whether confidence remains calibrated on the new site (Hendrycks §3.2.1; calibration-metrics); whether evaluation results transfer (Anwar §2.2.3 on benchmark limits; benchmark-contamination); possible tampering (backdoors, poisoning — Hendrycks §3.3; Anwar §3.6). This is a checklist drawn from the sources, not medical or legal advice.

## Chinese terminology

| English | Chinese |
|---|---|
| open problem / unsolved problem | 开放问题 / 未解问题 |
| research agenda | 研究议程 |
| survey of surveys | 综述的综述 |
| ML safety | 机器学习安全 |
| robustness | 鲁棒性 (as in out-of-distribution) |
| robust artificial intelligence (Marcus) | 稳健的人工智能（稳健 AI） |
| distribution shift / covariate shift | 分布偏移 / 协变量偏移 |
| long tail, Black Swan event | 长尾、黑天鹅事件 |
| out-of-distribution | 分布外 |
| monitoring | 监控 |
| anomaly detection | 异常检测 |
| calibration, expected calibration error (ECE) | 校准、期望校准误差（ECE） |
| reliability table / diagram | 可靠性表 / 可靠性图 |
| overconfident | 过度自信 |
| Mahalanobis distance | 马氏距离 |
| honest / truthful outputs | 诚实 / 真实的输出 |
| backdoor, trojan | 后门、木马 |
| emergent capability | 涌现能力 |
| alignment, intent alignment | 对齐、意图对齐 |
| proxy gaming | 代理指标被钻空子（代理博弈） |
| specification gaming | 规范博弈 (as in `reward-hacking`) |
| unintended consequences | 意外后果 |
| systemic safety | 系统性安全 |
| assurance | 保证（安全保证） |
| sociotechnical | 社会技术的 |
| dual use | 双重用途 |
| jailbreak / prompt injection | 越狱 / 提示注入 |
| data poisoning | 数据投毒 |
| interpretability, faithfulness | 可解释性、忠实性 |
| in-context learning | 上下文学习 |
| system-centric / developer-aware generalisation | 以系统为中心的泛化 / 考虑开发者的泛化 |
| local / broad / extreme generalisation | 局部泛化 / 广泛泛化 / 极端泛化 |
| pointillistic intelligence | “点彩式”智能 |
| hybrid neuro-symbolic architecture | 神经-符号混合架构 |
| cognitive model | 认知模型 |
| The Bitter Lesson (Sutton) | 《苦涩的教训》 |
| Swiss cheese model | 瑞士奶酪模型 |

## Article outline (six sections, same anchors in both languages)

1. `intuition` — Plain summary: researchers periodically publish lists of what AI still cannot do reliably or safely; this article reads four such lists (2019, 2020, 2021, 2024) side by side. Each item belongs to its source and its date; the lists overlap (behaviour on unfamiliar data, evaluation, steering objectives) and disagree (route; scope). One-paragraph hook: a model that is right 89.5 % of the time in its training region stays about 89 % confident when its inputs drift, while its accuracy falls below half (toy). Link generalization, out-of-distribution.
2. `theory` — One subsection per source in date order (claims 1–5; 6–12; 13–20; 21–29), each starting with date, authors and scope. Then "Where they overlap" (30–32) and "Where they disagree" (33–34), clearly marked as this article's comparison. Equations 1–2 with plain readings. A small table could list the four sources with date, scope and their categories.
3. `implementation` — The synthetic covariate-shift example: setup, output table, reliability table, Mahalanobis column with equation 3, the disclosure, and the "illustration, not measurement" label.
4. `limitations` — Limits of such lists, as the sources state them: non-exhaustive (Hendrycks §7; Anwar §5.1); scope choices (Anwar excludes speculative challenges; LLM-only; 13 of 18 technical; geographic bias); dated (2019–2024; may be sidestepped by scaling, Anwar §5.1); authors' own caveats (Chollet: not definitive; Marcus's examples are from GPT-2 in 2020). This article's limits: four sources only; Anwar et al. read mainly at the level of headings; no claim about current status. Toy limits.
5. `exercises` — the six above.
6. `research` — Timeline: Nov 2019 Chollet; Feb 2020 Marcus; Sep 2021 / Jun 2022 Hendrycks et al.; Apr / Sep 2024 Anwar et al. (TMLR). Name related agendas only as the sources do (Amodei et al. 2016 as the agenda Hendrycks et al. extend). Pointers: `alignment-problem`, `reward-hacking`, `scalable-oversight`, `ai-societal-scenarios`, `artificial-general-intelligence`, `neurosymbolic-ai`, `open-ended-learning`; links to mechanistic-interpretability, adversarial-examples, backdoor-attacks, prompt-injection, jailbreak-evaluation, benchmark-contamination, calibration-metrics, symbolic-connectionist-debate.

## Reference-link definitions (for the writer)

- [chollet]: https://arxiv.org/abs/1911.01547v2
- [marcus]: https://arxiv.org/abs/2002.06177v3
- [hendrycks]: https://arxiv.org/abs/2109.13916v5
- [anwar]: https://arxiv.org/abs/2404.09932v2

## Pitfalls for the writer

- Never say a listed problem "has been solved", "remains unsolved today" or "is the most important": we only know what each source said at its date. Write "Hendrycks et al. (2021) listed …".
- Do not rank the problems or the sources; do not forecast.
- The cross-source overlap and disagreement paragraphs are this article's reading; say so.
- Sutton's "Bitter Lesson" was not read; use it only as Marcus quotes it. Bengio et al. 2019 likewise only as Marcus quotes it.
- Anwar et al. was read at the level of abstract, contents, introduction, one subsection (2.2.3) and limitations; do not describe the content of other challenges beyond their titles.
- Hendrycks et al.'s statements about detectors failing on random noise and about driving data are their 2021 claims; attribute and date.
- Marcus's GPT-2 examples are from 2020 and about GPT-2; do not generalise them to later models.
- The example is an illustration of one problem with hand-chosen shift, rule and model; say so next to the numbers.
- ARC details belong to `artificial-general-intelligence`; here only its self-listed weaknesses.
- Medical example in exercise 6: no advice to individuals; frame as a checklist from the sources.

## Checker corrections (independent AI check, 2026-12-10)

- Claim 3: in Chollet §III.2 (p. 54) the phrase "an open problem" refers to the exact nature of innate human prior knowledge; the listed weakness is that Core Knowledge priors may not be well understood and may not be well captured in ARC.
- Exercise 4: Hendrycks et al. §3.1 do not list anomaly detection as unsolved "for exactly this reason". They say the central challenge is learning representations that work for previously unseen anomalies, with the random-noise result as one symptom. The article now says only that they list anomaly detection among open monitoring problems and report the random-noise result.
- Exercise 6: the poisoning-and-backdoors challenge heading (§3.6) is on contents p. 4 of Anwar et al., not p. 3.
- Equations: the covariate-shift, ECE and Mahalanobis formulas are standard definitions used by the example; none of the four sources states them. The article says so.
