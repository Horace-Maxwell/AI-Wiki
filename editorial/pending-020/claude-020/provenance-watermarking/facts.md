# provenance-watermarking — fact sheet (batch 020)

## Scope

**This article answers:** how to establish where a piece of content came from. Three families: (1) cryptographic provenance metadata attached to a file (C2PA Content Credentials: assertions, hashes, signatures, hard vs soft bindings); (2) statistical watermarks embedded in model output — the green-list watermark for language-model text and its z-test, robustness to edits, low-entropy failure, public vs private keys; (3) image watermarks and their limits (regeneration attacks remove pixel-level invisible watermarks; semantic watermarks resist better). It then explains why after-the-fact AI-text detectors (classifiers, perplexity thresholds) are unreliable: paraphrasing evades them, spoofing is possible, a theoretical AUROC bound, and bias against non-native English writers. No legal conclusions; no instructions for removing real watermarks (attacks are described at the level of the papers' summaries; the code is a toy on synthetic data).

**Neighbouring topics (catalogue IDs):**
- Published, link: `creative-tools` (already explains C2PA basics and the opt-in/strippable caveats — this article goes deeper into the mechanism and does not repeat its framing), `hypothesis-testing`, `p-values`, `multiple-testing`, `roc-auc`, `softmax`, `sampling-temperature`, `top-k-top-p`, `gpt`, `diffusion-models`, `variational-autoencoders`, `adversarial-examples`, `model-extraction`, `data-poisoning`, `generative-models`, `text-to-image`.
- Batch-020 siblings, inline code: `deepfakes` (detection of manipulated media of people), `ai-copyright`, `misuse-dual-use`, `data-consent`, `eu-ai-act`.

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `c2pa-explainer-2-2-scoped-019` (reuse, row unchanged) | C2PA and Content Credentials Explainer 2.2 (2025-04-22 release), PDF fetched 2026-12-04 from the URL in the existing row and read in full as pdftotext (16 pp.): §§1–7. Used: §2 (opt-in; Content Credential = cryptographically bound structure, C2PA Manifest, assertions on origin, modifications, use of AI; no value judgments about truth), §4 (concepts: assertion, hard content binding, manifest), §6.1 workflow (hash, signing with private key, embedding or soft binding via invisible watermark, verification), §6.2 (hashes and signatures; soft bindings via watermarking or fingerprint lookup), §7.1.2 (media without credentials should not automatically be distrusted), §7.1.3 (SHA2-256, Merkle-tree-like hashing, X.509 signatures; tamper-evident), §7.2.1 (provenance not always complete), §7.2.3 (metadata can be removed; durable credentials combine hard and soft bindings), §7.2.4 (core spec does not address identity), §7.4.1 (no blockchain), §7.4.4 (digitalSourceType), §7.5 (trust list). |
| `kirchenbauer-watermark-llm-2023-scoped-020` (new) | J. Kirchenbauer, J. Geiping, Y. Wen, J. Katz, I. Miers, T. Goldstein, "A Watermark for Large Language Models", arXiv:2301.10226v4 (1 May 2024); arXiv comment: published at ICML 2023. pdftotext; read the main body §§1–9 (Fig. 1 caption; §1.2 low entropy; §2 hard red list, Algorithm 1, Eq. 1–2, z > 4 → FPR 3×10⁻⁵, 16 tokens, 200 flips in 1000 tokens → z ≈ 6.3; §3 soft watermark, Algorithm 2, Eq. 3; §4 Theorem 4.2, §4.1 sensitivity at γ=0.5, δ=2, 98.4% empirical, repeated n-grams; §4.2; §5 private watermarking, attack amplification, Algorithm 3; §6 experiments, Figs 2–4, Table 2 caption; §7 attacks incl. paraphrasing, homoglyph, emoji; §7.1 T5 span attack, ε = 0.1 → AUC drop 0.01; §8 related work incl. post-hoc detection and non-native false positives; §9 conclusion). Not read: appendices A–G; Table 2 body garbled in extraction, only its caption used. |
| `zhao-regeneration-watermark-2024-scoped-020` (new) | X. Zhao, K. Zhang, Z. Su, S. Vasan, I. Grishchenko, C. Kruegel, G. Vigna, Y.-X. Wang, L. Li, "Invisible Image Watermarks Are Provably Removable Using Generative AI", arXiv:2306.01953v3 (31 Oct 2024); PDF footer: NeurIPS 2024. pdftotext (read with short lines filtered, so some equation fragments are missing): abstract, §1, §2 (Defs 2.1–2.2, threat model, decision threshold 23 of 32 bits for p < 0.01), §3 (regeneration attack instances: denoiser, VAE, diffusion; Algorithm 1 in outline), §4 (Def 4.1 certified watermark-free, Theorem 4.3, Theorem 4.4), §5 (setup, four watermarks, Table 1 caption, results: > 99% removal for DwtDctSvd, RivaGAN, SSL; StegaStamp most robust; semantic watermarks as potential defence), §6 conclusion. Not read: appendices A–E (incl. the semantic-watermark results in App. E), Table 1 values. |
| `sadasivan-ai-text-detection-2025-scoped-020` (new) | V. S. Sadasivan, A. Kumar, S. Balasubramanian, W. Wang, S. Feizi, "Can AI-Generated Text be Reliably Detected?", arXiv:2303.11156v4 (17 Jan 2025); arXiv comment: published in TMLR. pdftotext; read the main body §§1–4 (intro with headline numbers; §2 recursive paraphrasing, human study, Table 3, §2.3 watermark results, §2.4 trained/zero-shot/retrieval detectors; §3 spoofing; §4 Theorem 1 and TV estimates). Not read: appendices A–D (proof of Theorem 1 only glanced at to confirm the statement). |
| `liang-gpt-detectors-biased-2023-scoped-020` (new) | W. Liang, M. Yuksekgonul, Y. Mao, E. Wu, J. Zou, "GPT detectors are biased against non-native English writers", arXiv:2304.02819v3 (10 Jul 2023); the PDF says the published version is in Patterns (Cell Press). Read in full (pdftotext): abstract, results, discussion incl. limitations and recommendations, figure captions, materials and methods. |

Not read: Saberi et al. 2024 (arXiv:2310.00076) — downloaded but not read; not cited. Tree-Ring watermark paper, Krishna et al. retrieval defence, C2PA technical specification, later explainer versions (2.3+).

## Key claims

1. C2PA defines provenance as facts about the history of a digital asset; a Content Credential (C2PA Manifest) is a cryptographically bound structure of assertions about origin, modifications and use of AI. [c2pa §2]
2. Content Credentials make no judgment on whether content is true; they show whether provenance is well-formed, untampered and signed by a signer on a known trust list. [c2pa §2, §3, §7.2.2]
3. Workflow: a manifest with a hash of the content is signed with the private key of the tool or device; verification checks the hash and signature; the manifest is usually embedded and can also be linked by a soft binding such as an invisible watermark. [c2pa §6.1]
4. Hashing uses standard hashes such as SHA2-256 in a Merkle-tree-like structure, signed with X.509 credentials; any alteration breaks the match, so provenance is tamper-evident. [c2pa §7.1.3]
5. Provenance can be incomplete (a non-aware tool can crop without updating it), and metadata can be removed; durable Content Credentials combine a hard binding (hash) with soft bindings (watermarking, fingerprinting) to rediscover the manifest. [c2pa §7.2.1, §7.2.3, §6.2]
6. Adding provenance is optional; media without credentials should not automatically be distrusted. [c2pa §7.1.2]
7. The core spec does not address creator identity (extensions exist); AI/ML actions are marked through the digitalSourceType field; C2PA does not rely on blockchain. [c2pa §7.2.4, §7.4.4, §7.4.1]
8. Kirchenbauer et al.: a watermark is a hidden pattern in text, imperceptible to humans, that makes text algorithmically identifiable as synthetic; detection needs no model access. [kb §1]
9. Green-list method: before each token, hash the previous token to seed a random generator that splits the vocabulary into a green list (fraction γ) and a red list; the soft version adds δ to green logits before sampling. [kb §2 Alg. 1, §3 Alg. 2]
10. Detection is a one-proportion z-test of the null hypothesis that the text was written without knowledge of the green-list rule: $z=(|s|_G-\gamma T)/\sqrt{T\gamma(1-\gamma)}$. [kb Eq. 2–3]
11. With threshold z > 4 the false-positive rate is 3×10⁻⁵ (one-sided p-value); with the hard rule and γ = 1/2, any 16-token watermarked sequence is detected. [kb §2]
12. The z statistic depends only on γ and the hash; δ and the enforcement rule can change without changing the detector. [kb §9]
13. Low-entropy text (nearly forced next tokens) is hard to watermark and hard to attribute; failures in experiments typically involved memorized or templated text. [kb §1.2, §4.1, Table 1 caption]
14. Experiments with OPT-1.3B at γ = 0.5, δ = 2, T = 200: 98.4% of generations detected at z = 4 under multinomial sampling; 99.6% with 4-way beam search. [kb §4.1]
15. Repeated n-grams can inflate the green count; remedies are longer hash context or not counting repeated n-grams. [kb §4.1]
16. Removal: changing a token can affect its own and the next token's colour; with T = 1000 and 200 maximally adversarial flips, z ≈ 6.3 remains; removing the watermark of long text needs roughly a quarter of tokens or more modified. [kb §2]
17. A T5 span-replacement attack reduced AUC by only 0.01 at a 10% budget; at 30% removal was stronger but perplexity rose about threefold. [kb §7.1]
18. Paraphrasing, homoglyphs, zero-width characters and "generative" attacks (e.g. asking the model to insert then remove emojis) are discussed; normalization defends against character tricks. [kb §7]
19. Private mode: a secret key behind an API; a small hash window lets an attacker learn red lists by frequency analysis; a larger window amplifies attacks; multiple keys help. [kb §5]
20. Sadasivan et al.: recursive paraphrasing reduced a watermark detector's TPR at 1% FPR from 99.3% to 9.7% on 300-token passages (abstract/intro figures; §2.3 also reports 99.8% to below 20% after five rounds and 4.0% for "best of" with query access). [sad §1, §2.3]
21. After paraphrasing, DetectGPT's AUROC dropped from 96.5% to 25.2% (intro) / 59.8% (§2.4 with a T5 paraphraser on GPT-2 text); OpenAI's RoBERTa-large detector TPR@1%FPR dropped from 100% to 60%; a retrieval detector fell below about 60% after five rounds. [sad §1, §2.4]
22. Human ratings: 77% of recursive paraphrases rated high quality for content preservation and 89% for grammar (DIPPER; §2.2 gives 70% high + 23% somewhat equivalent for content). [sad §1, §2.2]
23. Spoofing: by querying a watermarked OPT-1.3B one million times, the authors estimated green lists for 181 common words and composed human text that the detector flagged, lowering its AUROC from 99.8% to 1.3%. [sad §3]
24. Theorem 1: the AUROC of any detector is at most $1/2+\mathrm{TV}-\mathrm{TV}^2/2$, where TV is the total variation distance between the AI and human text distributions. [sad §4]
25. Sadasivan et al. give evidence (synthetic Markov text, GPT-2 sizes) that TV shrinks as models get larger; this is the basis for their argument that detection gets harder — an argument resting on an assumption they call intuitive but hard to verify. [sad §4]
26. Liang et al.: seven widely used GPT detectors misclassified over half of 91 TOEFL essays by non-native writers as AI-generated (average false-positive rate 61.22%), while being near-perfect on 88 US 8th-grade essays. [liang Results]
27. All seven detectors flagged 18 of 91 TOEFL essays (19.78%); at least one detector flagged 89 of 91 (97.80%). [liang Results]
28. Enriching the TOEFL essays' word choice with ChatGPT lowered the average false-positive rate from 61.22% to 11.77%; simplifying the US essays raised it from 5.19% to 56.65%; the authors link this to lower perplexity. [liang Results]
29. A self-edit prompt lowered detection of 31 ChatGPT-generated college essays from up to 100% to up to 13%. Limitations: small samples; most detectors built on GPT-2. They caution against detectors in evaluative or educational settings. [liang Results, Discussion]
30. Zhao et al.: a regeneration attack adds noise to an image's representation and reconstructs it with a denoiser, VAE or diffusion model; they prove that pixel-level watermarks within a bounded ℓ2 distance become undetectable by any detector, with a trade-off function bound. [zhao §1, §3, §4 Thm 4.3]
31. Empirically, VAE and diffusion regeneration achieved over 99% removal for DwtDctSvd, RivaGAN and SSL watermarks; StegaStamp was most robust (larger perturbation, lower image quality); semantic watermarks such as Tree-Ring resisted better but become "somewhat visible". [zhao §1, §5]
32. Zhao et al. declare a watermark detected when 23 of 32 bits match (p < 0.01 under a binomial null). [zhao §2]

## Equations

$$z=\frac{|s|_G-\gamma T}{\sqrt{T\,\gamma\,(1-\gamma)}}$$
$|s|_G$ green tokens among $T$ scored tokens; γ green-list fraction. Under the null, $|s|_G$ has mean γT and variance Tγ(1−γ). [kb Eq. 3]

$$\mathrm{AUROC}(D)\le\frac12+\mathrm{TV}(M,H)-\frac{\mathrm{TV}(M,H)^2}{2}$$
M = AI text distribution, H = human text distribution, TV = total variation distance. [sad Theorem 1]

## Worked example (example.py; synthetic, seed 2023, about 1 s)

Toy Markov "language model" over 1000 tokens (Zipf base plus per-context noise sd 1.5); green list γ = 0.25 seeded by key and previous token; δ = 2.

Prints:
- FPR for z > 4: 3.2e-05.
- Mean z (watermarked / plain) and detection at z > 4 (500 texts each): T=25: 4.73, 0.792, −0.14; T=50: 6.89, 0.992, −0.16; T=100: 9.68, 1.000, −0.29; T=200: 13.65, 1.000, −0.34.
- 2000 plain texts of 200 tokens: 0 flagged; plain mean z with repeats counted once: −0.19.
- random substitution at T = 200: 0% z 13.70, det 1.000; 10% 11.15, 1.000; 20% 8.76, 1.000; 30% 6.76, 0.994; 50% 3.42, 0.276.
- distinct pairs share: normal 0.918, low-entropy (temperature 0.3) 0.096; low-entropy watermarked: all pairs z −6.51, det 0.000; repeats once z 1.16, det 0.000.
- perplexity detector cut-off at 5% of group A: FPR group A 0.050, group B (temperature 0.95) 0.446; watermark test FPR 0.000 for both.
- image toy: pixel-level key (off-subspace, size 0.104 of image): TPR@1%FPR 1.000 → 0.009 after regeneration, regenerated image differs from original by 0.175; semantic key (inside subspace, size 0.139): 0.941 → 0.660, difference 0.222.

Design changes after first runs (disclose): sampling rewritten for speed (same numbers); group B temperature changed from 0.8 (FPR 1.000, too extreme to be instructive) to 0.95; image keys made exactly off- or on-subspace and the subspace variance made uneven so that the semantic key could be detected at all; the distinct-pairs print was added to support the loop explanation.

Hand check of 50% substitution: watermarked green share g = 0.25 + 13.70 × √(0.25·0.75/200) ≈ 0.25 + 13.70 × 0.0306 ≈ 0.669. A pair stays untouched only if both tokens survive: (1−0.5)² = 0.25. Expected green share ≈ 0.25·0.669 + 0.75·0.25 = 0.355 → z ≈ (0.355−0.25)/0.0306 ≈ 3.4, matching 3.42.

## Exercises (with answers)

1. (Understanding) What does a valid C2PA signature prove, and what does it not? Answer: it proves the asset and its provenance record are unchanged since a signer whose certificate is on a trust list signed them; it does not prove the content is true, that the record is complete, or that unsigned media is fake (c2pa §2, §7.1.2, §7.2.1–7.2.2).
2. (Hand calculation) γ = 0.25, T = 100, 40 green tokens. z? Answer: expected 25, sd √(100·0.25·0.75) = 4.33, z = 15/4.33 ≈ 3.46 → below 4, not flagged. With 45 green: z ≈ 4.62 → flagged.
3. (Boundary) Hard rule γ = 0.5: why are 16 tokens enough, and why can short or low-entropy text still escape a soft watermark? Answer: all 16 green gives z = 2(16−8)/4 = 4. A soft watermark cannot push forced tokens; low-entropy or memorized text stays near γ; in the toy, temperature-0.3 text loops (0.096 distinct pairs) and is never detected.
4. (Evidence judgment) A school runs a perplexity-based detector that flags an essay by a non-native writer. How much weight should the flag carry? Answer: little on its own: Liang et al. found an average 61.22% false-positive rate on 91 TOEFL essays across seven detectors (small sample, GPT-2-based detectors), and the toy shows how a fixed perplexity cut-off flags 44.6% of a group with plainer word choice; a watermark test, where present, has a known false-positive rate that does not depend on writing style, but only for text from a watermarking model.
5. (Transfer) A photo agency wants images to stay attributable after re-uploads. Which mix? Answer: sign C2PA manifests at capture/edit (hard binding) and register a soft binding (watermark or fingerprint) to rediscover stripped manifests; expect pixel-level invisible watermarks to be removable by regeneration (Zhao et al.), so treat them as a recovery aid, not proof; semantic watermarks are more robust but more visible.

## Chinese terminology

| English | Chinese |
|---|---|
| provenance | 来源证明 |
| Content Credentials | 内容凭证 |
| manifest | 清单（C2PA 清单） |
| assertion | 断言 |
| hard binding / soft binding | 硬绑定 / 软绑定 |
| cryptographic hash | 密码学哈希 |
| digital signature | 数字签名 |
| trust list | 信任列表 |
| tamper-evident | 可发现篡改 |
| fingerprint | 指纹 |
| watermark | 水印 |
| green list / red list | 绿名单 / 红名单 |
| logit | logit（对数几率） |
| null hypothesis | 原假设 |
| z-score | z 分数 |
| false positive rate | 假阳性率 |
| true positive rate | 真阳性率 |
| entropy / low-entropy | 熵 / 低熵 |
| paraphrase | 改写（复述） |
| spoofing | 伪造（仿冒）攻击 |
| perplexity | 困惑度 |
| total variation distance | 总变差距离 |
| regeneration attack | 再生成攻击 |
| semantic watermark | 语义水印 |
| invisible watermark | 不可见水印 |

## Pitfalls for the writer

- Sadasivan et al. report two different "before → after" numbers for the watermark attack (99.3% → 9.7% in the intro; 99.8% → below 20% after pp5, and → 4.0% with best-of in §2.3). Quote with the setting attached.
- DetectGPT: intro says 96.5% → 25.2%, §2.4 says 96.5% → 59.8%; these are different settings. If quoted, quote one with its context or say "dropped sharply".
- Kirchenbauer's robustness numbers are for their T5 span attack, a weak attacker; Sadasivan's paraphraser is stronger. Present both as attributed findings; contested.
- Liang: small samples; detectors tested in March 2023; GPT-2 backbones. Their Discussion mentions GPT-4 for the intervention while Results say ChatGPT — don't name the model.
- Zhao's proof covers watermarks within a bounded ℓ2 distance (pixel-level); not semantic watermarks.
- C2PA basics are already in creative-tools; don't repeat its framing, add mechanism (hash, signature, bindings, trust list).
- No legal conclusions about labelling laws; mention only that regulation exists via sibling `eu-ai-act` neutrally if at all.
- The toy's image "regeneration" is a linear projection; it is an analogy to Zhao, not their method.

## Checker corrections (2026-12-06)

- Kirchenbauer et al. Table 1 caption calls the memorized/templated failure pattern anecdotal ("typically seem to"); the article now says so.
- Sadasivan et al. §2.4 gives different RoBERTa-Large-Detector numbers from the introduction's 100% → 60%: about 92% after a single T5 paraphrase on GPT-2 Medium text, and 80% when the attacker may query the detector ten times. The article now gives both with their settings.
- The "best of ppi" 4.0% figure in §2.3 is for OPT-1.3B as the target model.
- C2PA §6.1 says the manifest is signed by the software or hardware that performed the operations; §7.1.2 answers "Maybe" to distrusting media without credentials and says such media should not be universally less trusted.
