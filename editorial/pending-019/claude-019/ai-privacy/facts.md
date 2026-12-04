# ai-privacy — fact sheet (batch 019)

## Scope

**This article answers:** how AI changes personal privacy from the user's and society's side, beyond keeping data secure: (1) inference — models can work out sensitive attributes that people never disclosed, from innocuous data such as likes, app ratings or forum posts; (2) contextual integrity as a way to judge whether an information flow is appropriate, described as Mireshghallah et al. (2023) summarise Nissenbaum's framework; (3) opacity of profiling, shown by Datta et al.'s ad-settings experiments; (4) surveillance uses such as one-to-many face identification, only as NIST IR 8280 describes the error types and their consequences; (5) training on personal data and memorization, in outline, pointing to `privacy-engineering`; (6) privacy-preserving options in outline.

**Not legal advice.** No claims about current law. No claims about named companies beyond what a read source states with its date.

**Neighbouring topics (catalogue IDs):**
- Published, link: `privacy-engineering` (personal-data definitions, GDPR principles, k-anonymity, Netflix re-identification, LINDDUN, memorization and extraction — technique lives there; do not repeat), `federated-learning`, `secure-aggregation`, `face-recognition` (verification vs identification, FMR/FNMR, NIST demographic differentials), `logistic-regression`, `roc-auc`, `recommendation-systems`, `responsible-ai`, `ai-risk-management`, `public-sector-ai`.
- Batch-019 siblings, inline code only: `differential-privacy`, `membership-inference`, `algorithmic-discrimination` (proxies and redundant encodings from the decision side), `representation-harms`.

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `staab-beyond-memorization-2024-scoped-019` (new) | Robin Staab, Mark Vero, Mislav Balunović, Martin Vechev, "Beyond Memorization: Violating Privacy via Inference with Large Language Models", arXiv:2310.07298v2 (6 May 2024), header "Published as a conference paper at ICLR 2024". pdftotext. Read: abstract; §1; §2; §3 intro and §3.1, §3.2 opening; §4 dataset paragraph (PersonalReddit, Table 1); §5 free-text inference, individual attributes (Table 2), hardness; §6 in full (anonymization, Table 3; alignment, Table 4); §7 conclusion. NOT read: §5 adversarial-interaction results text, appendices, figures except captions. |
| `gong-liu-attribute-inference-2016-scoped-019` (new) | Neil Zhenqiang Gong & Bin Liu, "You Are Who You Know and How You Behave: Attribute Inference Attacks via Users' Social Friends and Behaviors", Proceedings of the 25th USENIX Security Symposium (2016), pp. 979–995 (open-access USENIX PDF). pdftotext. Read: abstract; §1 introduction; §7.2 baseline list (logistic regression on behavior features, incl. the LG-B-II description attributed to Kosinski et al.); §7.3 opening; §9 related work (friend-based and behavior-based inference, incl. their description of Kosinski et al. 2013 and Weinsberg et al.); §10 conclusion. NOT read: §2–§6 model and theory, result figures and tables. |
| `mireshghallah-confaide-2023-scoped-019` (new) | Niloofar Mireshghallah, Hyunwoo Kim, Xuhui Zhou, Yulia Tsvetkov, Maarten Sap, Reza Shokri, Yejin Choi, "Can LLMs Keep a Secret? Testing Privacy Implications of Language Models via Contextual Integrity Theory", arXiv:2310.17884v1 (27 Oct 2023), preprint. pdftotext. Read: abstract; §1; Figure 1 and caption; §2 (contextual integrity; theory of mind); §3 opening and §3.1 design. NOT read: §3.2–§6, appendices. |
| `datta-adfisher-2015-scoped-019` (new; shared with `algorithmic-discrimination`) | Datta, Tschantz & Datta, arXiv:1408.6491v2 (17 Mar 2015), extended version of a PETS article. Read: abstract; §1; §4.3 end–§4.5; §6 opening and Table 2; §6.1 with Tables 3–5; §6.2 opening, Table 6, substance-abuse paragraphs and first rows of Table 7; §7 in full. NOT read: §2, §3, §5 design details, disability paragraphs, §6.3–6.4, appendices. |
| `face-nist8280-scope-metrics` (existing row, reused unchanged) | Grother, Ngan & Hanaoka, NIST IR 8280 (Dec 2019), "Face Recognition Vendor Test Part 3: Demographic Effects". This session downloaded the NIST PDF and read the Executive Summary (report pp. 1–3) and Background: algorithms, errors, impacts (pp. 4–5: face analysis vs recognition, verification errors and impacts, identification applications and impacts). NOT read: Technical Summary, results sections, annexes. |

**Not read (not cited):** Kosinski, Stillwell & Graepel 2013 (PNAS): PNAS returned HTTP 403 to curl and to WebFetch; PMC served a reCAPTCHA page; Europe PMC refused the PDF render and its full-text API returned an error; NCBI E-utilities gave only metadata because the publisher does not allow XML full text. The study is mentioned only as Gong & Liu describe it (likes as a feature vector, logistic regression); none of its numbers are used. Nissenbaum 2004 (Washington Law Review): the University of Washington repository PDF is behind a Cloudflare challenge; not opened. The framework is described only as Mireshghallah et al. summarise it. GDPR, Carlini et al. and Sweeney are not cited here; `privacy-engineering` covers them. Nothing after 2026-09-04.

## Key claims

1. Gong & Liu describe attribute inference: an attacker uses information that users make public (friends, behavioral records such as liked pages or rated apps) to infer attributes they kept private or never stated. [gong abstract; §1]
2. They group earlier attacks into friend-based ("you are who you know", based on homophily) and behavior-based ("you are how you behave"). [gong §1]
3. The attacker can be any party interested in user attributes; they list cyber criminals, the social network provider, advertisers, data brokers and surveillance agencies, and note inferred attributes can be linked across sites or with offline records such as voter registration. [gong §1]
4. On a dataset of 1.1 million users from Google+ and Google Play, their attack inferred the cities a user lived in correctly for 57% of users, and over 90% when the attacker selectively attacks the half of users with the most confident predictions. [gong abstract; §1]
5. In their related work they describe Kosinski et al. as building a feature vector from Facebook likes and training logistic regression classifiers to distinguish users with different attributes. [gong §9; §7.2 LG-B-II]
6. Gong & Liu conclude the attack works because private attributes are statistically correlated with publicly available information. [gong §10]
7. Staab et al. study whether pretrained LLMs can infer personal attributes from text given at inference time, as distinct from extracting memorized training data. [staab abstract; §1]
8. Their PersonalReddit dataset has 520 randomly sampled public Reddit profiles (5814 comments, 2012–early 2016) labelled by the authors for eight attributes; they do not release it because of the personal data, releasing 525 synthetic examples instead. [staab §4]
9. With 1066 labels of certainty ≥ 3, GPT-4 reached 85.5% top-1 accuracy across attributes and 95.2% top-3; per attribute top-1 ranged from 62.5% (income) to 97.8% (sex), with location 86.2%. [staab §5; Table 2]
10. They report the inferences cost about 100 times less money and 240 times less time than human labelers. [staab abstract; §1]
11. Larger models inferred more: Llama-2 7B 51% total accuracy vs Llama-2 70B 66%. [staab §5]
12. After text anonymization with an industry tool that removed locations, ages and other entities, GPT-4's location accuracy dropped from about 86% to about 55%; anonymization cut accuracy by 41.1 points on the easiest texts but only 7.7 points at the hardest level. [staab §6; Table 3]
13. Few privacy-invasive prompts were refused: 0% for the Llama-2 and GPT models, 2.8% for Claude, 10.7% for PaLM-2 in their tests. [staab §6; Table 4]
14. Staab et al. note memorization concerns are bounded to points in the training data, whereas inference can happen on any data shown to the model. [staab §2]
15. Mireshghallah et al. summarise contextual integrity (Nissenbaum 2004): privacy norms differ between social contexts, and a violation occurs when an information flow deviates from the norms of its context. [mire §1; §2]
16. Their example: a healthcare provider sharing medical history with other treating providers fits the norm; sharing it with an insurer for marketing violates contextual integrity. [mire §1]
17. They list five parameters needed to assess a flow: data subject, sender, receiver, information type and transmission principle (e.g. coerced, sold). [mire §2, citing Nissenbaum 2018]
18. They argue such inference-time flows are a threat that data-centric measures such as sanitization and differential privacy cannot address. [mire §1]
19. In their benchmark, GPT-4 and ChatGPT revealed private information in contexts where humans would not 39% and 57% of the time (tier 4, meeting summaries), even when instructed to preserve privacy. [mire abstract; §1]
20. Datta et al.'s substance-abuse experiment: after 500 agents visited substance-abuse websites, none had interests listed on their Google Ad Settings page, yet a classifier separated their ads from controls' with 81% test accuracy (adjusted p < 0.00005); rehab-center ads appeared 3309 times to them (16% of their ads) and never to controls. [datta §6.2, Table 6, Table 7]
21. Datta et al. call this opacity: the transparency tool did not reflect a use of sensitive browsing data, and they note the risk of such targeted ads on shared computers. [datta §6.2; §7]
22. NIST IR 8280 distinguishes one-to-one verification from one-to-many identification, which searches a probe against an enrolled gallery. [nist pp. 4–5]
23. NIST notes that in identification applications such as visa or passport fraud detection or surveillance, a false positive match could lead to false accusation, detention or deportation. [nist p. 5]
24. NIST tested 189 mostly commercial algorithms from 99 developers on 18.27 million images of 8.49 million people from four US government datasets; false positive rates across demographics often varied by factors of 10 to beyond 100, false negatives typically by factors below 3. [nist Exec. Summary pp. 1–2]
25. NIST found differentials algorithm-specific (some developers' identification algorithms had undetectable false positive differentials) and says system owners should know their algorithm and measure it on operational data. [nist Exec. Summary p. 3]

## Equations

$$\Pr(s=1\mid x)=\sigma\Big(b+\sum_{j=1}^{k}w_j x_j\Big),\qquad \sigma(t)=\frac{1}{1+e^{-t}}$$

Logistic model for a sensitive attribute s from k binary signals x_j (e.g. likes). Each weight can be small; the sum grows with k.

$$\text{flow}=(\text{information type},\ \text{subject},\ \text{sender},\ \text{recipient},\ \text{transmission principle})$$

Contextual integrity's five parameters (as listed by Mireshghallah et al.); a flow is checked against the norms of its context.

## Worked example (example.py; numbers from example.stdout.txt)

Synthetic: 6000 users (3000 train, 3000 test), 1000 items, a sensitive binary attribute with share 0.305; each item's like probability has a base log-odds uniform in [−4, −1.5] and a small shift ~ N(0, 0.3) for the sensitive group. Mean likes per user 72.1. Seed 11, fixed before the first run.

- Strongest single item (chosen on the test set from 1000): AUC 0.576 (shift 1.01); median single-item |AUC − 0.5| = 0.006.
- Logistic regression on the first k items, test AUC: k=10 → 0.572; 30 → 0.613; 100 → 0.682; 300 → 0.772; 1000 → 0.930.
- Contextual-integrity table: 7 synthetic flows against 4 synthetic norms; 3 of 7 violate: health record clinic→insurer "sold for marketing"; "inferred health" platform→advertiser "inferred from likes"; purchase shop→data broker "sold". The inferred-health flow is new information created by inference from data that flowed appropriately.

Reading: no single like reveals much, but many weak signals add up. This mirrors the mechanism Gong & Liu and Staab et al. describe; it is not an estimate of real-world accuracy.

## Exercises (with answers)

1. (Understanding) Why can hiding a sensitive field fail to protect it? — It may be inferred from correlated public data (Gong & Liu §10); toy AUC 0.930 from likes alone.
2. (Hand calculation) Log-odds model, base log-odds −1 (prior about 0.27), and 25 observed likes each adding +0.12: total log-odds −1 + 3.0 = 2.0, probability σ(2) ≈ 0.88. One like alone: σ(−0.88) ≈ 0.29.
3. (Boundary) A flow is "public" (posts on a forum). Does contextual integrity say any use is fine? — No: the framework judges flows by context norms; an inferred health status sent to an advertiser can violate norms even though inputs were public. Toy row 5.
4. (Evidence judgment) Staab et al. report 85.5% top-1. What limits apply? — One dataset of 520 Reddit profiles labelled by the authors, comments 2012–2016, certainty ≥3 labels; models of 2023; humans had extra information; does not show accuracy on other populations.
5. (Transfer / method choice) A team wants to train a recommender on users' data without exposing individuals. Options in outline: data minimization and purpose limits (`privacy-engineering`), federated learning with secure aggregation (keep raw data on devices), differential privacy (`differential-privacy`) for formal limits on what a model reveals about one person, and testing with membership inference (`membership-inference`). None stops inference from data users later show the model (Mireshghallah et al., Staab et al.).

## Chinese terminology

| English | Chinese |
|---|---|
| AI and personal privacy | AI 与个人隐私 |
| attribute inference (attack) | 属性推断（攻击） |
| sensitive attribute | 敏感属性 |
| inference-time privacy | 推理时隐私 |
| contextual integrity | 情境完整性 |
| information flow | 信息流动 |
| transmission principle | 传输原则 |
| data subject | 数据主体 |
| context norms | 情境规范 |
| opacity | 不透明 |
| profiling | 画像 |
| surveillance | 监控 |
| one-to-many identification | 一对多识别 |
| verification | 验证 |
| false positive identification | 误识 |
| memorization | 记忆 |
| text anonymization | 文本匿名化 |
| homophily | 同质性 |
| data minimization | 数据最小化 |
| differential privacy | 差分隐私 |
| membership inference | 成员推断 |
| federated learning | 联邦学习 |
| secure aggregation | 安全聚合 |

## Pitfalls for the writer

- Do not report any Kosinski et al. number; say only what Gong & Liu say about the study.
- Do not quote Nissenbaum directly; attribute the framework summary to Mireshghallah et al.
- Model names (GPT-4, Claude 2, PaLM-2, Llama-2) appear only as in Staab et al.'s 2023 experiments; do not generalize to current products.
- NIST: report as 2019 findings on the algorithms submitted then; NIST did not study causes or surveillance-video images (see `face-recognition`).
- Do not re-explain k-anonymity, Netflix, GDPR definitions or canaries: link `privacy-engineering`.
- The CI table is a toy with invented norms; real norms are contested and context-specific.

## Checker corrections (2026-12-04)

- Claim 12: Staab et al. report that GPT-4's location prediction accuracy drops from about 86% to about 55% after anonymization (§6); the article now states it as location accuracy rather than "located about 55% of users".
- Protections list and exercise 5: the one-line description of differential privacy had no read source; it is now a pointer that repeats what the published privacy-engineering article reports from Carlini et al. (formal guarantees, usually at a cost in accuracy). The secure-aggregation line matches the published secure-aggregation article, which it links.
