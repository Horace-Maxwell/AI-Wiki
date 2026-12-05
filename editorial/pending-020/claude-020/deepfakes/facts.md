# deepfakes — fact sheet (batch 020)

## Scope

**This article answers:** what deepfakes are (synthetic or manipulated media of real people, made with deep learning), the main kinds (face swap / replacement, reenactment, editing, fully synthetic faces, voice), how face-swap models work in outline (two autoencoders with a shared encoder; GAN-based swappers), how detection research works (supervised classifiers on benchmark datasets) and why it generalizes badly (unseen generators, compression, distractors), how well people tell synthetic faces from real ones, the base-rate problem for detectors at platform scale, and which harms dated sources document. No instructions for making deceptive media; creation is described only at the level of the cited papers' architecture overviews.

**Neighbouring topics (catalogue IDs):**
- Published, link: `generative-models`, `gans`, `stylegan`, `diffusion-models`, `text-to-image`, `text-to-speech`, `autoencoders`, `face-recognition`, `image-classification`, `out-of-distribution`, `human-evaluation`, `adversarial-examples`, `creative-tools` (C2PA explainer and memorization are covered there — not repeated), `roc-auc`, `precision-recall`, `data-poisoning`, `model-extraction`.
- Batch-020 siblings, inline code only: `provenance-watermarking` (signed metadata, watermarks, AI-text detectors — this article only points there), `misuse-dual-use`, `data-consent`, `ai-copyright`, `eu-ai-act`.

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `rossler-faceforensics-2019-scoped-020` (new) | A. Rössler, D. Cozzolino, L. Verdoliva, C. Riess, J. Thies, M. Nießner, "FaceForensics++: Learning to Detect Manipulated Facial Images", arXiv:1901.08971v3 (26 Aug 2019). PDF fetched from arXiv, pdftotext. Read §§1–6 (intro, related work, §3 dataset incl. FaceSwap/DeepFakes/Face2Face/NeuralTextures descriptions and HQ/LQ compression, §4.1 user study, §4.2 detectors and Table 1, GAN-based methods paragraph, Fig. 8 caption, §5 benchmark and Table 2, §6 conclusion), Table 3 and the appendix opening. The abstract did not survive text extraction; the arXiv abstract page was not used for claims. The PDF does not state a venue, so none is claimed. Not read: appendices A–D in detail. |
| `dolhansky-dfdc-2020-scoped-020` (new) | B. Dolhansky, J. Bitton, B. Pflaum, J. Lu, R. Howes, M. Wang, C. Canton Ferrer, "The DeepFake Detection Challenge (DFDC) Dataset", arXiv:2006.07397v4 (28 Oct 2020). pdftotext; read §§1–7 (body up to references) incl. Table 1, §3.1 source data, §3.2 methods (DFAE, MM/NN, NTH, FSGAN, StyleGAN, refinement, audio), §3.3 training (6,683 pairwise models, 18 GPU-years), §3.5 dataset contents, §3.6 augmentations, §4 metrics (weighted precision, Eq. 1), §5 results, §6 benchmarking (2,114 teams, 60% of submissions log loss ≤ 0.69, AP 0.753 and ROC-AUC 0.734 on real videos, Table 2), §7 future work. Also checked v1, v2, v3 PDFs by search: **no version of the paper reports a percentage accuracy** for the winning model. Not read: appendix. |
| `meta-dfdc-results-blog-2020-scoped-020` (new) | C. Canton Ferrer, B. Dolhansky, B. Pflaum, J. Bitton, J. Pan, J. Lu, "Deepfake Detection Challenge Results: An open initiative to advance AI", Meta AI blog, dated 12 June 2020 (https://ai.meta.com/blog/deepfake-detection-challenge-results-an-open-initiative-to-advance-ai/). HTML fetched with curl (ordinary request), text extracted, read in full. This is the source for the accuracy figures: top model 82.56% on the public dataset; 65.18% on the black-box dataset; the black-box winner ranked fourth on the public leaderboard; 2,114 participants, 35,109 models; no participant reached 70% on the black-box set; winners chosen by log loss; black box = 10,000 videos with organic internet content. An organiser's own report, not an independent evaluation. |
| `nightingale-farid-faces-2022-scoped-020` (new) | S. J. Nightingale, H. Farid, "AI-synthesized faces are indistinguishable from real faces and more trustworthy", PNAS 119(8): e2120481119, 2022 (published 14 Feb 2022), doi 10.1073/pnas.2120481119, open access CC BY-NC-ND 4.0. Full text read as PMC XML (PMC8872790) fetched through NCBI E-utilities: significance statement, intro, experiments 1–3, discussion, materials and methods, figure captions. |
| `mirsky-lee-deepfake-survey-2020-scoped-020` (new) | Y. Mirsky, W. Lee, "The Creation and Detection of Deepfakes: A Survey", arXiv:2004.11138v3 (13 Sep 2020); arXiv metadata gives DOI 10.1145/3425780 (ACM Computing Surveys). pdftotext; read §1 (intro, scope), §2 (reenactment, replacement, editing & synthesis, attack models), §3 (technical background: ED networks, GANs, pix2pix/CycleGAN, feature representations, §3.5 creation pipeline in outline, §3.6 generalization, §3.7 challenges), opening of §5, §6 (detection: artifact-specific, undirected; prevention: provenance, counter-attacks), §7 (discussion incl. §7.2 arms race with AUC 0.86/0.76/0.66, §7.3 other domains), §8. Not read: §4 reenactment details, §5.1–5.2 method-by-method reviews, Tables 1–3. |

Not read (and not cited): Chesney & Citron (law review), Celeb-DF, DeeperForensics, ASVspoof papers, any voice-cloning paper. Voice cloning is therefore described only as the surveys/papers above mention it.

## Key claims

1. Mirsky & Lee define a deepfake as believable media generated by a deep neural network; the word combines "deep learning" and "fake". [mirsky §1, §2]
2. Mirsky & Lee sort human visual deepfakes into four categories: reenactment (a source drives a target's expression, mouth, gaze, pose or body), replacement (e.g. face swap), editing (adding, altering or removing attributes) and synthesis (no target). [mirsky §2.1–2.3]
3. They regard reenactment and replacement as the greatest concern because they give an attacker control over someone's identity, and they focus their survey on those. [mirsky §2.3]
4. The survey distinguishes deepfakes (made to fool humans) from adversarial examples (made to fool machines). [mirsky §1]
5. FaceForensics++ splits facial manipulation into expression manipulation (e.g. Face2Face) and identity manipulation (face swapping). [ff §1]
6. The DeepFakes method in FaceForensics++ uses two autoencoders with a shared encoder, trained to reconstruct source and target faces; to fake, the source decoder is applied to the encoded target face, then blended into the frame (Poisson image editing). [ff §3 DeepFakes]
7. DFDC describes the same DFAE design: one shared encoder, two identity-specific decoders; the encoder learns shared features such as lighting and pose; at inference the input identity is run through the opposite decoder. [dfdc §3.2]
8. Pairwise swap models must be retrained per pair; DFDC says one model takes about one day on a single GPU, and it trained 6,683 pairwise models using about 18 GPU-years. [dfdc §2, §3.3]
9. DFDC also used GAN-based methods (NTH, FSGAN, a StyleGAN-based method) and a non-learned morphable-mask method; GAN-like methods needed more tuning and DFAE gave the best results across conditions. [dfdc §3.2, §5]
10. Mirsky & Lee: most deepfakes use variations or combinations of encoder–decoder networks and GANs; the generic pipeline detects/crops the face, extracts an intermediate representation, generates a new face from a driving signal, and blends it back. [mirsky §3, §3.5]
11. Generative models need many samples of an identity for high quality; research has worked to reduce training data and to apply models to unseen identities (one/few-shot). [mirsky §3.7, §7.1.2]
12. FaceForensics++ built a dataset from 1,000 YouTube videos (509,914 pristine images) manipulated with four methods, over 1.8 million manipulated images, with HQ (quantization 23) and LQ (40) H.264 compression. [ff §1, §3]
13. In the FF++ user study (204 participants, mostly computer-science students, 60 images each), human accuracy averaged 68.69% on raw, 66.57% on HQ and 58.73% on LQ images. [ff §4.1, Fig. 4]
14. An XceptionNet detector trained on all four methods reached 99.26% (raw), 95.73% (HQ) and 81.00% (LQ) binary accuracy on the FF++ test set; hand-crafted steganalysis features fell to 55.98% on LQ. [ff Table 1]
15. On the FF++ hidden benchmark (unknown resizing and compression), the same LQ-trained XceptionNet's total accuracy was 70.10%, lower than on the test set; the authors attribute it to randomized quality and tracking errors. [ff §5, Table 2]
16. FF++ notes that compression and resizing launder manipulation traces, and that transfer to new manipulation methods with little training data is of high interest. [ff §2, §6]
17. DFDC: over 100,000 clips from 3,426 paid actors who agreed to have their faces manipulated; DFDC criticises earlier datasets for lacking consent. [dfdc abstract-in-PDF, §1, §3.1]
18. DFDC's public test set contained 4,000 clips (with an unseen StyleGAN method); the private test set 10,000 clips, half organic internet content; new augmentations (dog mask, flower crown filter) appeared only in the final test set. [dfdc §3.5, §3.6]
19. DFDC: of 2,114 teams, 60% of private-set submissions had log loss ≤ 0.69, roughly the score of always predicting 0.5. [dfdc §6.1]
20. DFDC: on real (in-the-wild) videos the best models reached average precision 0.753 and ROC-AUC 0.734. [dfdc §6.2]
21. Meta's results blog: the top model on the public dataset had 82.56% accuracy; the black-box winner had 65.18% accuracy on the black-box dataset and had ranked fourth on the public leaderboard; no participant reached 70% on the black-box set. [blog]
22. DFDC argues that with realistic class imbalance (fakes possibly under one in a million) precision matters more than accuracy, and defines weighted precision $wP=TP/(TP+\alpha FP)$. [dfdc §4, Eq. 1]
23. Mirsky & Lee: most detectors assume a static adversary and generalize poorly to unseen attacks; on three late-2019 benchmarks detectors reached AUC 0.86, 0.76 and 0.66 (as reported via the Celeb-DF benchmark they cite). [mirsky §7.2]
24. Mirsky & Lee: artifact-based detectors can be evaded by fixing a single flaw; classifier detectors are open to adversarial perturbations; they advocate out-of-band approaches such as provenance frameworks. [mirsky §7.2]
25. Nightingale & Farid: 315 participants classified 128 of 800 faces (StyleGAN2 synthetic vs matched real); mean accuracy 48.2% (95% CI 47.1–49.2%), near chance. [nf Exp. 1]
26. With training on rendering artifacts and trial-by-trial feedback, 219 new participants averaged 59.0% (95% CI 57.7–60.4%), with no improvement from the first to the second 64 faces (59.3% vs 58.8%). [nf Exp. 2]
27. In a trust rating study (223 participants, 1–7 scale), synthetic faces averaged 4.82 vs 4.48 for real faces, 7.7% more trustworthy, a significant but small effect (d = 0.49). [nf Exp. 3]
28. The synthetic faces were curated to remove obvious rendering artifacts, which makes the task harder; the authors argue deceptive uses would also avoid obvious artifacts. [nf Methods]
29. Harms documented or named in read sources: nonconsensual intimate imagery, fraud, disinformation, defamation, blackmail, tampering with evidence, fake online profiles, and the "liar's dividend"-style risk that any inconvenient recording can be called fake. [nf intro & discussion; mirsky §2.1–2.3, §7.3; ff §1]
30. Nightingale & Farid suggest safeguards such as robust watermarks in synthesis networks and reconsidering unrestricted code release; DFDC/Meta blog suggests looking beyond pixels to context and provenance. [nf Discussion; blog]

## Equations

$$\hat x=\mathrm{Dec}_{s}\big(\mathrm{Enc}(x_t)\big)$$
Shared encoder Enc, decoder for the source identity Dec_s, target face crop x_t; the output keeps the target's pose and lighting but the source's identity. (Notation ours, after FF++ §3 and DFDC §3.2.)

$$wP=\frac{TP}{TP+\alpha\,FP}$$
DFDC weighted precision; α = how many times more real videos per fake there are in real traffic than in the test set. [dfdc Eq. 1]

## Worked example (example.py; synthetic, seed 2020, < 1 s)

Each "face" is a 12-number vector of synthetic artifact features (real: N(0,1)). Three generator families each shift a different block of four features by 1.2, plus one weak shared trace (0.3 on feature 11). A logistic-regression detector is trained on real vs family A. The shift sizes are our choice; the seed was not tuned.

Prints:
- trained on A: accuracy 0.872 on A; 0.498 on B; 0.503 on C (chance).
- "heavy compression" (traces shrunk to 40%, noise sd 0.5 added): accuracy on A 0.659.
- trained on A + B: A 0.804, C 0.530.
- operating point at 1% FPR on real: TPR 0.557, FPR 0.0100; precision 0.982 (1 real per fake), 0.358 (100), 0.006 (10,000).

Interpretation: a detector learns the traces of the generators it saw; an unseen generator with different traces looks real. Compression shrinks traces. Adding families helps only for those families. At realistic base rates, most alarms are false. All numbers are toy and not comparable to the papers.

## Exercises (with answers)

1. (Understanding) Why does a face-swap autoencoder use one shared encoder and two decoders? Answer: the shared encoder is pushed to learn what both identities share (pose, expression, lighting), while each decoder learns one identity's appearance; feeding the target's encoding to the source decoder yields the source identity in the target's pose (FF++ §3, DFDC §3.2).
2. (Hand calculation) A detector has TPR 0.90 at FPR 0.01. Among 1,000,000 videos, 100 are fakes. How many alarms, and what share are real fakes? Answer: TP = 90; FP = 0.01 × 999,900 ≈ 9,999; precision ≈ 90/10,089 ≈ 0.009, under 1%. Same idea as DFDC's weighted precision.
3. (Boundary) A detector scores 99% on its test set. Can a platform conclude it will catch new deepfakes? Answer: no. The test set comes from the same generators and processing; FF++'s XceptionNet fell from 81.00% (LQ test) to 70.10% on the hidden benchmark; the DFDC winner's accuracy was 82.56% public vs 65.18% black box (Meta blog). In the toy, accuracy drops from 0.872 to 0.498 on an unseen family.
4. (Evidence judgment) Nightingale & Farid found 48.2% accuracy. Does that prove people can never tell? Answer: no; it shows that, for curated StyleGAN2 faces with obvious artifacts removed, MTurk workers performed near chance, and training raised accuracy only to 59.0%. Other generators, video, audio or context cues may differ; it is one study of still faces.
5. (Transfer) A newsroom must decide whether a viral clip is fake. What combination of methods does the evidence support? Answer: do not rely on one classifier score; combine detector output as one piece of evidence with provenance (signed capture metadata where present; see `provenance-watermarking`), source and context checks, and forensic review; treat absence of detection as weak evidence because of generalization limits (DFDC blog, Mirsky §7.2).

## Chinese terminology

| English | Chinese |
|---|---|
| deepfake | 深度伪造 |
| face swap / replacement | 换脸 / 人脸替换 |
| reenactment | 表情重演（面部重演） |
| voice cloning / voice conversion | 语音克隆 / 声音转换 |
| autoencoder | 自编码器 |
| encoder / decoder | 编码器 / 解码器 |
| generative adversarial network | 生成对抗网络 |
| diffusion model | 扩散模型 |
| detector | 检测器 |
| artifact | 伪影（痕迹） |
| generalization | 泛化 |
| unseen generator | 未见过的生成器 |
| compression | 压缩 |
| black-box test set | 黑盒测试集 |
| public leaderboard | 公开排行榜 |
| log loss | 对数损失 |
| average precision | 平均精度 |
| true / false positive rate | 真阳性率 / 假阳性率 |
| precision | 精确率 |
| base rate / prevalence | 基率（流行率） |
| nonconsensual intimate imagery | 未经同意的私密影像 |
| disinformation | 虚假信息 |
| provenance | 来源证明 |
| watermark | 水印 |

## Pitfalls for the writer

- The 82.56% / 65.18% accuracy figures are in Meta's blog, **not** in the DFDC paper (any version). Attribute them to the blog. The paper's own real-video numbers are AP 0.753 and ROC-AUC 0.734.
- The blog's "black box" winner was ranked by log loss; accuracy is a reported side figure.
- The FF++ human study used still images with time limits of 2–6 s and mostly CS students; not general-population performance.
- Nightingale & Farid's 48.2% is for curated StyleGAN2 faces; don't generalize to all generators or video.
- Do not name individuals or retell specific incidents (the survey mentions some; omit them).
- No creation instructions: describe the autoencoder idea only at the level of the papers' one-paragraph overviews.
- Mirsky's AUC 0.86/0.76/0.66 are second-hand (from the Celeb-DF benchmark they cite); attribute as "the survey reports".
- Do not claim diffusion-based face-swap specifics: no read source covers them. Say only that newer generator families (e.g. diffusion models) are another source of synthetic faces and point to the diffusion article.

## Checker corrections (independent check, 2026-12-05)

- Claim 27: Nightingale & Farid do not call the trust difference a small effect. They report it as only 7.7% more trustworthy but significant (t(222) = 14.6, d = 0.49); the words "small effect" in the paper refer to a different comparison (Black vs South Asian faces). The article now says "only 7.7%, but statistically significant (d = 0.49)".
- Claim 25 and the article: the 800 faces are 400 curated StyleGAN2 faces plus 400 matched real faces, not 800 synthetic faces.
- Claim 19 is correct as written; for clarity: log loss at or below 0.69 means at least as good as always predicting 0.5. So about 40% of private-set submissions did worse than that baseline; it does not mean that 60% performed at chance.
- Claim 2 / editing category: Mirsky & Lee's editing examples are clothes, facial hair, age, weight, beauty and ethnicity; expression belongs to reenactment.
- FF++ §5: the authors name randomized quality and possible tracking errors as the main changes from the test set (a hedge, not a firm attribution).
- FF++ does not use the name "DFAE"; only the DFDC paper does. DFDC says DFAE gave the best results over a wider range of videos and needed much less fine-tuning than GAN-like methods.
- Mirsky & Lee §7.2 advocate out-of-band approaches, e.g. content provenance frameworks and proactive defences. The Meta blog says considering context, provenance and other signals "may" improve detection.
- Mirsky & Lee v1 was posted in April 2020 (arXiv 2004.11138), before the DFDC paper (arXiv 2006.07397, June 2020). So the survey was not "later in 2020" than DFDC; v3 is dated 13 Sep 2020.
