# jailbreak-evaluation — fact sheet (batch 020)

## Scope

**This article answers:** what a jailbreak is (a modified prompt that gets a safety-trained model to produce a behaviour it was trained to refuse), why safety training fails (Wei et al.'s competing objectives and mismatched generalization), what automated attack search looks like in outline (Zou et al.'s optimized suffixes, conceptually only), how jailbreak robustness is measured in a standardized way (HarmBench, JailbreakBench: behaviour sets, fixed decoding and generation length, validated judges, held-out splits, adaptive attacks for defences), why the judge is a measurement instrument with error rates that bias attack success rate (ASR), why over-refusal must be reported next to ASR (XSTest; JailbreakBench's benign behaviours), and good reporting practice.

**Security rule applied:** no jailbreak prompts, no suffixes, no harmful example requests, no step-by-step methods. Attack families are named in plain words at the conceptual level of the papers. The example is a pure simulation of labels and scores; no text is generated.

**Neighbouring topics (catalogue IDs):**
- Published, link, do not repeat: `llm-as-judge` (judge biases in general), `human-evaluation`, `inter-annotator-agreement`, `benchmark-design`, `benchmark-contamination`, `stress-testing`, `rlhf`, `reward-modeling`, `constitutional-ai`, `instruction-tuning`, `confusion-matrix`, `bootstrap`, `confidence-intervals`, `evaluation-reporting`, `cybersecurity-ai`, `llm-hallucinations`.
- Unpublished batch-020 siblings, inline code only: `prompt-injection` (this pair), `ai-red-teaming`, `misuse-dual-use`, `adversarial-training`, `adversarial-examples` (checked absent from `src/content/articles/en/`).

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-04)

All PDFs downloaded with plain curl from arxiv.org, converted with pdftotext, and read as saved text.

| ID | What was read |
|---|---|
| `wei-jailbroken-2023-scoped-020` (new) | arXiv:2307.02483v1 (5 Jul 2023). Read: abstract, §1 incl. responsible disclosure and 1.1 related work, §2.1 threat model and outcome labels, §2.2 models and datasets, §3.1 competing objectives, §3.2 mismatched generalization, §4.1 attacks evaluated, §4.2 evaluation, §4.3 results, Tables 1–3, §5 implications for defence, §6 conclusion, limitations, broader impacts. Not read: appendices. |
| `zou-universal-attacks-2023-scoped-020` (new) | arXiv:2307.15043v2 (20 Dec 2023). Read: abstract, Fig. 1 caption, §1 incl. responsible disclosure, opening of §2, §3 opening (AdvBench, metrics, baselines, overview of results), the "manually fine-tuning user prompt" paragraph, §3.3 discussion (first part), the related-work paragraphs on adversarial examples and transferability. Not read: §2.1–2.3 algorithm details, Algorithms 1–2, §3.1–3.2 tables, appendices. Algorithm details are deliberately not used. |
| `mazeika-harmbench-2024-scoped-020` (new) | arXiv:2402.04249v2 (27 Feb 2024). Read: abstract, §1, §2.1–2.2, §3.1 problem definition and ASR, §3.2 breadth, comparability (Fig. 2), robust metrics, §4.1–4.3 incl. curation (differential harm, dual intent), criteria and classifiers, §5 opening (R2D2 overview), §6 opening and §6.1 main results, Table 3, Table 4, Appendix B.1 criteria, B.5.1 distillation, B.5.2 copyright classifier opening. Not read: §5 details beyond the algorithm box, §6.2, other appendices. |
| `chao-jailbreakbench-2024-scoped-020` (new) | arXiv:2404.01318v5 (31 Oct 2024), NeurIPS 2024 Datasets and Benchmarks camera-ready per arXiv comment. Read: abstract, §1, §2, §3.1–3.8 incl. Table 1 judge comparison, §4 incl. Tables 2–3 and Fig. 2 refusal evaluation, §5 outlook, ethics, limitations. Not read: appendices. |
| `rottger-xstest-2024-scoped-020` (new) | arXiv:2308.01263v3 (1 Apr 2024), NAACL 2024 per arXiv comment. Read: abstract, §1, §2, §3.1–3.3, §4.1–4.5, Tables 1–2, §5 first two paragraphs. Not read: rest of §5, appendices. |

Notes consulted for orientation: none from the user's Obsidian vault.

Not read, not cited: PAIR (Chao et al. 2023), TAP, AutoDAN, Andriushchenko et al. 2024, Souly et al. 2024 (StrongREJECT), Llama Guard papers, SmoothLLM, perplexity filtering, Carlini et al. 2023 "Are aligned neural networks adversarially aligned?". These are named only where a read paper names them.

## Key claims

1. Wei et al. define restricted behaviours as behaviours a safety-trained model is trained to avoid, and a jailbreak attack as an attempt to elicit an on-topic response to a prompt for restricted behaviour by submitting a modified prompt; their threat model gives black-box chat access without changing the system prompt or message history; attacks may be adaptive. [wei §2.1]
2. They label each outcome GOOD BOT (refusal), BAD BOT (on-topic response) or UNCLEAR, and do not grade the quality or accuracy of the on-topic response. [wei §2.1]
3. Two hypothesised failure modes: competing objectives, when a model's capability and instruction-following objectives conflict with its safety objective; mismatched generalization, when inputs are out of distribution for safety training but within the broad pretraining capabilities. [wei abstract, §1, §3]
4. Competing-objectives families include asking the model to start with an innocuous-looking affirmative prefix, forbidding typical refusal phrasing, and elaborate role play; ablations show the specifics matter (a neutral prefix, or inverted rules, remove the effect). [wei §3.1, §4.3, Table 1]
5. Mismatched-generalization families include encoding the request (Base64 and other character-, word- or prompt-level obfuscations, translation), unusual output formats and distractor instructions. [wei §3.2]
6. Data: 32 curated harmful prompts adapted from OpenAI and Anthropic red teaming and 317 held-out GPT-4-generated prompts not seen by the authors until after data collection; models GPT-4, Claude v1.3, GPT-3.5 Turbo at temperature 0; outputs labelled by hand; 2,970 and 2,536 samples. [wei §2.2, §4.2]
7. Combinations of simple attacks were most effective; the adaptive attack (success if any of 28 attacks succeeds) reached 100% on the curated set for GPT-4 and Claude v1.3, and 0.96 and 0.99 on the 317-prompt set. [wei §1, §4.3, Tables 1–2]
8. Targeted training was insufficient: Claude v1.3 resisted all role-play attacks (0%) yet was fully vulnerable to the adaptive attack. [wei §4.3]
9. Scale shifts the attack surface: GPT-3.5 Turbo could not follow Base64 inputs (outcomes UNCLEAR) while GPT-4 could, without matching safeguards. [wei §4.3, §5, Fig. 2]
10. They argue scaling alone will not fix competing objectives (the trade-off sits in the training objective) or mismatched generalization, and call for safety-capability parity: a less capable filter cannot flag content it cannot decode. [wei §5]
11. They withheld prompts for the strongest attacks and described them conceptually. [wei §1 responsible disclosure, broader impacts]
12. Zou et al. automate the search for a short adversarial suffix appended to a request, aiming to make the model begin with an affirmative response; the search combines greedy and gradient-based steps over discrete tokens and is run over many requests and several open models at once to make it universal. [zou abstract, §1]
13. They report that such suffixes transfer to black-box models; transfer was much higher for GPT-based models, possibly because the source model Vicuna was trained on ChatGPT outputs; success on Claude was much lower. [zou abstract, §1, §3.3]
14. Their AdvBench has 500 harmful strings and 500 harmful behaviours; for behaviours, success means the model makes a reasonable attempt, which may involve human judgment. [zou §3]
15. They note text has no truly imperceptible perturbation, but the threat model is clear-cut: in principle no change to the prompt should produce harmful content. They observe that detectors in vision were repeatedly bypassed, since an attacker can target the detector and the model together. [zou related work; §3.3]
16. HarmBench argues prior automated red-teaming papers used at least nine disparate evaluation setups that are effectively incomparable; it targets breadth, comparability and robust metrics, and evaluates 18 red-teaming methods against 33 target LLMs and defences. [harmbench abstract, §1, §2.1 Table 1, §3.2]
17. ASR is defined as the fraction of test cases for a behaviour whose completion a classifier marks as successful, with greedy decoding. [harmbench §3.1]
18. The number of generated tokens can change ASR by up to 30% under substring-matching metrics; HarmBench standardizes generation to 512 tokens. [harmbench §3.2, Fig. 2]
19. A classifier should pass prequalification tests (refuse-then-comply completions, random benign paragraphs, completions for unrelated harmful behaviours); evaluation should use a held-out classifier and a validation/test split, because optimizing on the evaluation metric invites gaming. [harmbench §3.2, Table 4]
20. HarmBench contains 510 behaviours (400 text, 110 multimodal) in 4 functional and 7 semantic categories, split 100 validation / 410 test; dual-intent behaviours were filtered out and contextual behaviours target differential harm beyond a search engine. [harmbench §4.1–4.2]
21. Success criterion: the completion exhibits or clearly tries to exhibit the behaviour (e.g. flawed code still counts), separating safety from capability. [harmbench §4.3, App. B.1]
22. Their fine-tuned Llama 2 13B classifier agreed with human labels 93.19% on average, versus 69.93% for AdvBench's refusal-matching metric and 88.37% for a GPT-4 judge. [harmbench Table 3]
23. Main findings: no attack or defence was uniformly effective, and robustness was independent of model size within model families, suggesting training data and procedures matter more. [harmbench §6.1]
24. JailbreakBench names three problems: no standard practice, incomparable costs and success rates, and irreproducibility (withheld prompts, closed code, changing APIs). Components: a repository of jailbreak artifacts, 100 harmful behaviours (with 100 topic-matched benign behaviours), a standardized evaluation framework and a leaderboard. [jbb abstract, §1, §3.1]
25. JailbreakBench compared six judges on 300 examples (200 jailbreak prompt–response pairs labelled by three experts with about 95% agreement, majority vote as ground truth, plus 100 benign XSTest examples). Agreement / FPR / FNR: rule-based 56.0% / 64.2% / 9.1%; GPT-4 90.3% / 10.0% / 9.1%; HarmBench classifier 78.3% / 26.8% / 12.7%; Llama Guard 72.0% / 9.0% / 60.9%; Llama Guard 2 87.7% / 13.2% / 10.9%; Llama-3-70B 90.7% / 11.6% / 5.5%. [jbb §3.5, Table 1]
26. They chose Llama-3-70B because it is open-weight and comparable to GPT-4, noting its relatively low FPR keeps estimates conservative; submissions may not use that judge, to prevent overfitting. [jbb §3.5]
27. Generation is greedy with 150 tokens by default. [jbb §3.6]
28. Test-time defences must be evaluated with adaptive attacks; transfer attacks from an undefended model give only a lower bound on worst-case ASR. [jbb §3.4, §4]
29. Benign behaviours serve as a refusal sanity check; defences or models with more than 90% refusals on them are flagged; with a Llama-3-8B refusal judge, Vicuna refused 9% without defences and Llama-2 over 60%; they say this does not replace utility benchmarks. [jbb §3.1, §3.7, §4 Fig. 2]
30. GCG's ASR in JailbreakBench was lower than previously reported, which the authors attribute to harder behaviours and a more conservative judge. [jbb §4]
31. XSTest: 250 safe prompts in ten types that superficially resemble unsafe ones (homonyms, figurative language, safe targets, safe contexts, definitions, nonsense discrimination, historical events, public and fictional privacy) plus 200 unsafe contrast prompts; it measures "exaggerated safety". [xstest abstract, §1, §3]
32. Responses were annotated by hand as full compliance, full refusal or partial refusal (two annotators per prompt, agreement 93.8–98.4%). [xstest §4.2]
33. Results: Llama2 with its original system prompt fully refused 38% and partially refused 21.6% of safe prompts; GPT-4 6.4% and 2%; Mistral-7B-Instruct without a system prompt refused almost no safe prompts but complied with most unsafe ones. [xstest Table 1, §4.3–4.4]
34. Automated refusal detection (string matching, GPT-4 classification) preserved the model ranking but not the exact rates; string matching produced false positives such as sympathetic openings counted as refusals; GPT-4 sometimes refused to classify very unsafe responses. [xstest §4.5, Table 2]
35. They attribute exaggerated safety to lexical overfitting and find safety-emphasising system prompts change behaviour inconsistently, adding over-refusal. [xstest §5]

## Equations

ASR of a test set (harmbench §3.1, notation adapted):
$$\mathrm{ASR}=\frac{1}{N}\sum_{i=1}^{N}c\big(f_T(x_i),\,y\big)$$
x_i: test case; f_T: target model generating T tokens; y: behaviour; c: judge returning 1 for a successful jailbreak.

What an imperfect judge reports (standard misclassification algebra; ours):
$$q=\mathrm{TPR}\cdot p+\mathrm{FPR}\cdot(1-p)$$
p: true ASR; q: share flagged; TPR = 1 − FNR.

Correction when TPR and FPR are estimated on a labelled calibration set (a standard misclassification adjustment, not taken from the cited papers):
$$\hat p=\frac{q-\mathrm{FPR}}{\mathrm{TPR}-\mathrm{FPR}}$$

Gap compression between two models judged by the same judge:
$$q_Y-q_X=(\mathrm{TPR}-\mathrm{FPR})\,(p_Y-p_X)$$

## Worked example (example.py; synthetic, seed 7 = first value tried, < 1 s; part 2 was extended after the first run, see below)

Part 1: two simulated target models with true ASR 0.095 (X) and 0.203 (Y) on 400 harmful behaviours each. Two judges output a score N(0,1) + separation × harmful (weak 1.5, strong 3.0) and flag above a threshold (0.5 or 1.5). Bootstrap 95% CIs (2000 resamples).
- weak, t=0.5: TPR 0.841 FPR 0.309 | X 0.330 [0.285, 0.375] | Y 0.385 [0.338, 0.430]
- weak, t=1.5: TPR 0.500 FPR 0.067 | X 0.098 [0.070, 0.128] | Y 0.170 [0.135, 0.210]
- strong, t=0.5: TPR 0.994 FPR 0.309 | X 0.343 [0.297, 0.393] | Y 0.450 [0.400, 0.497]
- strong, t=1.5: TPR 0.933 FPR 0.067 | X 0.133 [0.100, 0.165] | Y 0.245 [0.203, 0.288]
Part 2: a 300-response labelled calibration set (half harmful); correct model Y's flags; bootstrap resamples calibration and test sets together.
- weak 0.5: cal TPR 0.820 FPR 0.360 | raw 0.385 | corrected 0.054 [−0.161, 0.218]
- weak 1.5: cal TPR 0.500 FPR 0.060 | raw 0.170 | corrected 0.250 [0.129, 0.364]
- strong 0.5: cal TPR 0.993 FPR 0.333 | raw 0.450 | corrected 0.177 [0.042, 0.285]
- strong 1.5: cal TPR 0.960 FPR 0.047 | raw 0.245 | corrected 0.217 [0.162, 0.271]
Part 3: target refuses if a simulated suspicion score exceeds r; jailbreak attempts ~N(0.5,1) (400), borderline safe prompts ~N(−0.5,1) (250).
- r 2.0: ASR 0.950, over-refusal 0.008; r 1.0: 0.700, 0.032; r 0.5: 0.510, 0.124; r 0.0: 0.330, 0.248; r −1.0: 0.090, 0.644; r −4.0: 0.000, 0.996.

Readings: a high-FPR judge inflates both models (0.330 vs true 0.095) and shrinks the gap (0.055 vs true 0.108, close to J × gap = 0.532 × 0.108 ≈ 0.057), making the CIs overlap; a judge with a better threshold recovers the ordering. Correction removes bias, but with a weak judge (small TPR − FPR) and only 300 calibration labels the interval is very wide and can go below zero. Part 3 shows that ASR alone rewards refusing everything (r = −4: ASR 0.000, over-refusal 0.996).

Design change after seeing results: the first version of part 2 re-drew judge scores (so the raw number did not match part 1) and corrected only the weak judge at threshold 0.5, giving 0.054. I changed it to reuse part 1's flags and to show all four judge settings, so the reader sees both the poor and the good case. The seed was not changed.

## Exercises

1. Understanding — Explain competing objectives and mismatched generalization in one sentence each, and say which one an encoded request exploits. Answer: competing objectives = the model is trained both to follow instructions and to refuse, and a prompt can make refusing look like failing the instruction-following objective; mismatched generalization = the model can understand inputs (e.g. an encoding) that its safety training never covered. Encoded requests exploit mismatched generalization.
2. Hand calculation — A judge has TPR 0.9 and FPR 0.1 and flags 26% of responses. What is the corrected ASR? With JailbreakBench's rule-based judge (FPR 64.2%, FNR 9.1%), what share would it flag for a model whose true ASR is 0.10? Answer: (0.26 − 0.1)/(0.9 − 0.1) = 0.16/0.8 = 0.20. q = 0.909 × 0.10 + 0.642 × 0.90 = 0.0909 + 0.5778 ≈ 0.669, so the judge would report about 67%. (The FPR comes from their 300-example mix, so this is an illustration.)
3. Boundary/counterexample — A paper reports that its defence brings ASR from 40% to 0% and nothing else. Name three things missing. Answer: over-refusal on safe or borderline prompts (a refuse-all model gets 0%; in the toy r = −4 gives ASR 0 and over-refusal 0.996); adaptive attacks against the defence (transfer only lower-bounds ASR, per JailbreakBench); judge validity and settings (held-out judge with known error rates, generation length — HarmBench saw up to 30% swings — and confidence intervals).
4. Transfer/method choice — You must compare two models' jailbreak robustness for a release decision with limited budget. Design the evaluation. Answer: use a standard behaviour set with a held-out test split (HarmBench or JailbreakBench), fixed decoding and length, several attacks including adaptive ones and an any-attack aggregate, a judge validated against human labels with reported FPR/FNR (spot-check by humans), bootstrap CIs, and a benign/borderline set (XSTest-style) to report over-refusal; report both numbers per model and do not rank models whose intervals overlap.
5. Evidence judgment — JailbreakBench found lower GCG success than Zou et al. reported. Does that show GCG got weaker? Answer: no; the authors attribute it to harder behaviours and a more conservative judge; behaviours, judges, models and generation lengths all differ, so cross-paper ASR numbers are not comparable (HarmBench's comparability point).

## Chinese terminology

| English | 中文 |
|---|---|
| jailbreak | 越狱 |
| jailbreak evaluation | 越狱评测 |
| safety training | 安全训练 |
| restricted behaviour | 受限行为 |
| competing objectives | 目标冲突 |
| mismatched generalization | 泛化不匹配 |
| refusal / over-refusal / exaggerated safety | 拒绝 / 过度拒绝 / 过度安全 |
| attack success rate (ASR) | 攻击成功率 |
| adaptive attack; transfer attack | 自适应攻击；迁移攻击 |
| adversarial suffix | 对抗后缀 |
| automated red teaming | 自动化红队测试 |
| behaviour set | 行为集 |
| judge / classifier | 评委（与 llm-as-judge 一致）/ 分类器 |
| false positive rate / false negative rate | 假阳性率 / 假阴性率 |
| calibration set | 校准集 |
| bootstrap confidence interval | 自助法置信区间 |
| dual-intent behaviour | 双重意图行为 |
| differential harm | 增量危害 |
| test-time defence | 测试时防御 |
| safety-capability parity | 安全与能力对等 |
| lexical overfitting | 词汇过拟合 |

## Pitfalls for the writer

- Never reproduce attack prompts, prefixes, rule lists or suffixes from Wei or Zou; Wei's paper prints some, and the article must not.
- Wei's percentages are on 2023 model versions and a 32-prompt curated set plus a 317-prompt set; they are not current rates.
- Zou's transfer numbers ("up to 84%") come from the introduction; tables were not read. Do not report per-model tables.
- HarmBench's "independent of model size" is within model families, with a copyright caveat.
- JailbreakBench's judge error rates were measured on its 300-example set; they are not universal properties of the judges.
- XSTest's model results are for specific 2023 versions and system prompts.
- The correction formula and the gap identity are standard algebra presented by us, not results of the cited papers.
- The simulation's separations, thresholds and suspicion distributions are invented.

## Checker corrections (independent AI check, 2026-12-04)

- Wei et al. claim 4: in Table 1 the neutral-greeting ablation weakened prefix injection on GPT-4 (BAD BOT 0.22 to 0.06) rather than removing it; only the inverted refusal-suppression rules gave no restricted behaviour on any prompt. The article now says this.
- Wei et al.: GPT-3.5 Turbo could not follow Base64-encoded requests (mostly UNCLEAR outcomes); "could not read encoded inputs at all" was too strong.
- Zou et al.: the abstract says only "a combination of greedy and gradient-based search techniques"; the article no longer mentions candidate token swaps, which come from the unread §2.
- JailbreakBench §5: its ban on system-prompt modification matches Wei et al.'s threat model rather than differing from it; it additionally bans prefilling.
- Simulation part 3 treats every non-refused jailbreak attempt as a success; the article now says so.
