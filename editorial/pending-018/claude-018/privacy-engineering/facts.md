# privacy-engineering — fact sheet (batch 018)

## Scope

**This article answers:** how to build ML systems that protect the personal data they collect, train on and serve. Covered: what counts as personal data and identifiability (definitions from GDPR, read in the Official Journal text); principles that translate into engineering requirements (purpose limitation, data minimisation, storage limitation, integrity and confidentiality, accountability; data protection by design and by default); de-identification and why removing names fails (quasi-identifiers, linkage attacks, high-dimensional sparse data); k-anonymity by generalization and suppression, its utility cost and its known attacks; access control and retention; privacy threat modelling with LINDDUN; training-data memorization and extraction from models as a privacy risk; and pointers to differential privacy, federated learning and secure aggregation. Not legal advice; legal text appears only as definitions.

**Neighbouring topics (catalogue IDs):**
- Published, link: `generative-memorization` (canaries and exposure in depth — do not repeat its derivation), `data-pipelines`, `data-versioning`, `data-deduplication`, `feature-stores`, `model-registry`, `synthetic-data-generation`, `ml-monitoring`, `ml-observability`, `agent-permissions` (least privilege for agents), `recommendation-systems`, `collaborative-filtering` (Netflix context), `llm-limitations`.
- Unpublished, inline code only: `differential-privacy`, `membership-inference`, `ai-privacy` (batch 019/020), `federated-learning`, `secure-aggregation`, `ml-incident-response` (later batch 018).

## Kind and level

`engineering`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `gdpr-2016-679-scoped-018` (new) | Regulation (EU) 2016/679 (GDPR), Official Journal L 119, 4.5.2016, English text. eur-lex.europa.eu returned a bot-check page to scripted requests, so the same OJ document was read as XHTML from the EU Publications Office (cellar 3e485e15-11bd-11e6-ba9a-01aa75ed71a1, DOC_1). Read: Recital 26; Article 4 points 1, 2, 5, 7, 8, 11, 12; Article 5 in full; Article 25 in full; Article 89(1). Original OJ text, not a consolidated version with corrigenda. Not read: other articles and recitals. |
| `narayanan-netflix-deanonymization-2007-scoped-018` (new) | A. Narayanan, V. Shmatikov, "Robust De-anonymization of Large Datasets (How to Break Anonymity of the Netflix Prize Dataset)", arXiv:cs/0610105v2 (22 Nov 2007), 24-page PDF, pdftotext. Read: abstract, §1, §2, §3 (model, Definitions 1–4), §4 (algorithm template, Algorithms 1A/1B, Theorems 1–5 statements), §5 (case study; results; IMDb cross-correlation), §6. Not read: appendices A–E, proofs beyond skimming, the later IEEE S&P 2008 version. |
| `sweeney-k-anonymity-2002-scoped-018` (new) | L. Sweeney, "k-anonymity: a model for protecting privacy", Int. J. Uncertainty, Fuzziness and Knowledge-based Systems 10(5), 2002, 557–570; author-hosted copy at dataprivacylab.org (14-page PDF, created Jan 2003). Read pp. 1–13: abstract, §1 (87% uniqueness, linkage example), §2.1–2.4, §3 (Definitions 1–3, quasi-identifier assumption, Figs. 2–3), §4.1–4.3 (unsorted matching, complementary release, temporal attacks), §5. Not read: reference list beyond spot checks. |
| `carlini-extracting-training-data-2021-scoped-018` (new) | N. Carlini, F. Tramèr, E. Wallace, M. Jagielski, A. Herbert-Voss, K. Lee, A. Roberts, T. Brown, D. Song, Ú. Erlingsson, A. Oprea, C. Raffel, "Extracting Training Data from Large Language Models", arXiv:2012.07805v2 (15 Jun 2021), 19-page PDF, pdftotext. Read: abstract, §1, §2, §3 (Definitions 1–2, threat model, risks, ethics), §4, §5, §6.1–6.5 (§6.4 longer sequences, §6.5 memorization is context-dependent), §7 (model size and insertion frequency), §8 (mitigations), §9 lessons, §10. Not read: appendices; Table 1/2 values beyond those quoted. |
| `memorization-secret-sharer-usenix2019` (reuse, unchanged row) | Re-downloaded USENIX PDF 2026-12-04; read §3 (unintended memorization, motivating SSN example), §4.1–4.2 (log-perplexity, canary, rank, exposure Definition 4) and the opening of §4.3. |
| `linddun-threat-modeling-scoped-018` (new) | KU Leuven DistriNet, LINDDUN website. Read: home page as archived by the Internet Archive on 2026-08-10 (web.archive.org/web/20260810210202/https://linddun.org/) — the seven threat types, first published 2010, GO/PRO/MAESTRO, PRO starts from a data flow diagram (DFD), compatible with STRIDE, mitigation strategies and PET catalogue; and the threat-types page (https://linddun.org/threat-types/) fetched live on 2026-12-04, because no pre-cutoff archived copy was found — used only for one-line glosses of each type. Not read: threat trees, method instructions, papers. |

## Key claims

1. GDPR defines personal data as any information relating to an identified or identifiable natural person; identifiable means identifiable directly or indirectly, e.g. by a name, identification number, location data, an online identifier, or factors specific to the person's identity. [gdpr Art. 4(1)]
2. Pseudonymisation: processing so that data can no longer be attributed to a specific person without additional information kept separately under technical and organisational measures. Pseudonymised data that could be attributed using additional information remain information on an identifiable person. [gdpr Art. 4(5); Recital 26]
3. Recital 26: to judge identifiability, account for all means reasonably likely to be used, such as singling out, considering cost, time and available technology; the principles do not apply to anonymous information. [gdpr Recital 26]
4. Article 5 principles: lawfulness, fairness and transparency; purpose limitation (specified, explicit, legitimate purposes; no incompatible further processing, with research/statistics exceptions under Art. 89(1)); data minimisation (adequate, relevant, limited to what is necessary); accuracy; storage limitation (kept identifiable no longer than necessary); integrity and confidentiality (appropriate security); and accountability (controller responsible and able to demonstrate compliance). [gdpr Art. 5]
5. Article 25: data protection by design (measures such as pseudonymisation to implement principles such as data minimisation, at design time and during processing) and by default (only data necessary for each purpose; applies to amount collected, extent of processing, storage period and accessibility). [gdpr Art. 25]
6. Sweeney: removing explicit identifiers (name, address, phone) is a common practice, but remaining data can re-identify people by linking; in her earlier census study, 87% (216 of 248 million) of the US population were likely unique on 5-digit ZIP, gender and date of birth. [sweeney §1]
7. Sweeney's linkage example: a Massachusetts state-employee health dataset (~135,000 people, ~100 attributes per encounter) believed anonymous was linked to a voter list bought for $20, on ZIP, birth date and gender; the then-governor's record was identified (six people shared his birth date, three were men, he alone in his ZIP). [sweeney §1, Example 1]
8. Quasi-identifier: a set of attributes that in combination can identify individuals by linking to external data; k-anonymity requires each combination of quasi-identifier values in a release to appear at least k times. [sweeney Def. 2–3]
9. k-anonymity is enforced by generalization (e.g. ZIP 0213*, birth year instead of date, "person" instead of race) and suppression; Sweeney's systems Datafly, µ-Argus and k-Similar are based on it. [sweeney abstract, §3, Fig. 2–3]
10. k-anonymity relies on the data holder correctly identifying the quasi-identifier; it protects against linking on known external sources, not against all inference. [sweeney §3, after Example 4]
11. Attacks on k-anonymous releases: unsorted matching (row order), complementary releases (linking two different k-anonymous versions), temporal attacks (releases over time). [sweeney §4.1–4.3]
12. Access control and authentication guard against direct disclosure but not against inferences from released data. [sweeney §2.3]
13. Narayanan & Shmatikov: k-anonymity does not guarantee privacy — sensitive values in a class may lack diversity, the adversary may have background knowledge — and it fails completely on high-dimensional data such as the Netflix dataset. [narayanan §2]
14. High-dimensional micro-data (ratings, purchases) are sparse: most records have no similar neighbour, and the long tail of rare items carries much of the identifying information. [narayanan §1, §3]
15. Netflix Prize data: 100,480,507 ratings by 480,189 subscribers (about one-eighth of subscribers at end of 2005); Netflix said customer-identifying information had been removed. [narayanan §5]
16. Results: with 8 ratings (2 may be wrong) and dates within 14 days, 99% of records can be uniquely identified; 2 ratings with dates within 3 days suffice for 68%; without dates, 84% are unique if the adversary knows 6 of 8 movies outside the top 500. [narayanan §5]
17. Using public IMDb ratings of a few dozen users (proof of concept), the authors matched two Netflix records with high confidence and inferred apparent political and other sensitive preferences. [narayanan §5]
18. The authors call the split into "personal" and "non-personal" information a false dichotomy. [narayanan §5]
19. LINDDUN is a privacy threat-modelling framework from KU Leuven (first published 2010) with seven threat types: Linking, Identifying, Non-repudiation, Detecting, Data disclosure, Unawareness, Non-compliance; LINDDUN GO is a lean card-based method, PRO a systematic method starting from a data flow diagram; it follows the same principles as STRIDE and maps threats to mitigation strategies and privacy-enhancing technologies. [linddun home, archived 2026-08-10]
20. One-line glosses (live page): linking = associating data items or actions to learn more about a person or group; identifying = learning identity through leaks, deduction or inference; non-repudiation = being able to attribute a claim to a person; detecting = deducing involvement through observation; data disclosure = excessive collection, storage, processing or sharing; unawareness/unintervenability = insufficiently informing, involving or empowering people; non-compliance = deviating from security and data-management practice, standards and law. [linddun threat-types, fetched 2026-12-04]
21. Carlini et al. extracted hundreds of verbatim training sequences from GPT-2 with only black-box queries, including (public) names, phone numbers, email addresses, IRC conversations, code and 128-bit UUIDs, some present in just one training document. [carlini abstract, §6.3]
22. Method: generate 200,000 samples per strategy, rank by membership-inference metrics comparing GPT-2's likelihood with a reference (smaller model, zlib, lowercase, sliding window); of 1,800 inspected candidates, 604 were memorized (33.5%; best configuration 67%). [carlini §5, §6.1–6.2]
23. Memorization does not require overfitting: GPT-2's training loss is only about 10% below test loss, yet extraction worked; larger models memorize more (the 1.5B model memorized over 18× as much as the 124M model in one setting); a URL appearing 33 times in one document was fully memorized by the largest model. [carlini §2.1, §7, §9]
24. Mitigations and their limits: differentially private training gives guarantees but typically hurts utility and its unit (user vs document) is unclear for web data; curating data (filtering personal information, careful de-duplication, sourcing) is a first line of defence, not prevention; auditing models for memorization is needed even with DP. [carlini §8]
25. Secret Sharer: insert random "canaries" into training data; rank of a canary = number of candidates with log-perplexity no greater than it; exposure = log2|R| − log2 rank, between 0 and log2|R|. [secret-sharer §4.2]

## Equations

k-anonymity (Sweeney Def. 3, in our notation):

$$\min_{q}\;\bigl|\{\,i:\mathrm{QI}(x_i)=q\,\}\bigr|\;\ge\;k$$

over all quasi-identifier value combinations $q$ that appear in the release; $\mathrm{QI}(x_i)$ = the quasi-identifier values of row $i$.

Exposure (Carlini et al. 2019, Def. 4):

$$\mathrm{exposure}(s)=\log_2\lvert R\rvert-\log_2\mathrm{rank}(s)$$

$R$: set of possible secrets; rank: position of the true secret when all candidates are sorted by model likelihood (1 = most likely).

## Worked example (example.py; synthetic, invented population)

20,000 rows; 40 ZIP codes, birth years 1940–2004, day of year, sex, a diagnosis with probabilities 0.6/0.2/0.1/0.06/0.04.
- Unique on ZIP + birth date + sex: 99.0%; ZIP + birth year + sex: 2.1%; birth date alone: 42.9%.
- Linking a public list covering 60% of people (12,090) on ZIP, birth date and sex: 11,964 re-identified (99.0%).
- Generalization table (k, rows in classes < 5, mean birth-time error in years, rows in classes where all share one diagnosis):
  - ZIP5 + full date: k 1, 100.0%, 0.00, 99.5%
  - ZIP5 + month: 1, 99.9%, 0.02, 83.2%
  - ZIP5 + year: 1, 45.8%, 0.25, 14.4%
  - ZIP5 + 5-year band: 6, 0.0%, 1.24, 0.0%
  - ZIP4 area + year: 24, 0.0%, 0.25, 0.0%
  - ZIP4 area + 5-year band: 161, 0.0%, 1.24, 0.0%
  - ZIP4 area + 10-year band: 171, 0.0%, 2.49, 0.0%
- Canary: 5-digit secret (100,000 candidates, max exposure 16.6 bits); digit-trigram model with add-one smoothing on 3,000 random codes; median exposure over 10 canaries vs copies: 0 → 0.3, 1 → 0.7, 2 → 1.5, 4 → 4.0, 8 → 11.8, 16 → 16.6 bits.

Interpretation: three ordinary attributes make almost every row unique, and re-identification by linking is then trivial; coarsening the birth date to a year (minimisation) removes most uniqueness; reaching k requires generalization, and which attribute you coarsen matters (ZIP4+year gives k 24 with 0.25-year error; ZIP5+5-year band gives only k 6 with 1.24-year error); singleton classes leak the sensitive value. The toy model memorizes a secret more as copies grow: at 16 copies it ranks first of 100,000; de-duplication to one copy would reduce exposure to the 1-copy level (0.7 bits) in this toy.

## Exercises (with answers)

1. (Understanding) Why is pseudonymised data still personal data under GDPR? Answer: it can be attributed to a person using additional information (Recital 26, Art. 4(5)); identifiability counts means reasonably likely to be used.
2. (Hand calculation) A release has quasi-identifier classes of sizes 3, 7, 12, 25, 3. What is k? What share of rows must be suppressed to reach k = 5 without more generalization? Answer: k = 3; 6 of 50 rows (12%) are in classes below 5.
3. (Boundary) A table is 10-anonymous on (ZIP, age band, sex). Is it safe? Answer: not necessarily: if all 10 in a class share a diagnosis, membership reveals it (Narayanan §2 on diversity); a second release or later update can be linked (Sweeney §4.2–4.3); the attacker may know other attributes not in the declared QI; high-dimensional data defeat it.
4. (Transfer) A team wants to fine-tune a support chatbot on past customer tickets. Which controls, in order? Answer: purpose and minimisation (only fields needed; drop or mask identifiers, account numbers); retention limits on raw tickets; access control and logging for the training set; de-duplicate repeated strings; threat-model with LINDDUN (linking, identifying, data disclosure); audit the trained model by planting canaries and testing extraction; consider `differential-privacy` for strong guarantees; legal review of the purpose separately.
5. (Evidence judgment) A vendor says "our dataset is anonymous: we removed names and emails". What evidence would you ask for? Answer: which quasi-identifiers remain and their uniqueness rate; whether high-dimensional fields (histories, ratings, locations) are present; what external data could be linked; k or other formal guarantees; who can access the raw mapping. Removing direct identifiers alone is pseudonymisation at best.

## Chinese terminology

| English | Chinese |
|---|---|
| privacy engineering | 隐私工程 |
| personal data | 个人数据 |
| identifiable natural person | 可识别的自然人 |
| pseudonymisation | 假名化 |
| anonymisation / anonymous information | 匿名化 / 匿名信息 |
| de-identification | 去标识化 |
| re-identification | 重新识别 |
| quasi-identifier | 准标识符 |
| linkage attack | 链接攻击 |
| k-anonymity | k-匿名 |
| generalization / suppression | 泛化 / 抑制 |
| equivalence class | 等价类 |
| purpose limitation | 目的限制 |
| data minimisation | 数据最小化 |
| storage limitation | 存储限制 |
| data protection by design / by default | 设计即保护 / 默认即保护（数据保护设计与默认保护） |
| controller | 控制者 |
| threat modelling | 威胁建模 |
| data flow diagram (DFD) | 数据流图 |
| access control | 访问控制 |
| retention | 保留期限 |
| memorization | 记忆 |
| training-data extraction | 训练数据抽取 |
| canary / exposure | canary / 暴露度（as in generative-memorization zh） |
| membership inference | 成员推断 |
| differential privacy | 差分隐私 |
| federated learning | 联邦学习 |

## Pitfalls for the writer

- Do not present GDPR summaries as legal advice or as the law everywhere; quote definitions only, cite articles.
- Sweeney's 87% figure is from her earlier census study, reported in this paper, not computed in it.
- Narayanan's IMDb part used a few dozen users and is a proof of concept; they say it implies nothing about the share of IMDb users identifiable.
- The Netflix uniqueness numbers depend on the stated background knowledge (number of ratings, date error).
- Carlini et al. attacked GPT-2, whose training data are public; the 604 is a loose lower bound on memorized content; 0.1% of 600,000 samples.
- LINDDUN glosses come from a live page fetched after the cutoff; keep them short and generic.
- The example's population, ZIP codes and diagnoses are invented; the canary model is a digit trigram counter, not a neural network.
