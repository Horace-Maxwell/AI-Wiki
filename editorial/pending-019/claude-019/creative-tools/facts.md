# creative-tools — fact sheet (batch 019)

## Scope

**This article answers:** what generative AI creative tools are (systems that produce or help produce images, music, writing and design), how creators use them (as assistive tools inside a workflow versus generating whole artefacts), how a text-to-image model works in outline, how users get control beyond a text prompt (ControlNet's spatial conditions; guidance strength), how quality and creativity are evaluated (automatic metrics versus human raters; DrawBench), and what documented concerns exist: training-data provenance and memorization (Carlini et al. 2023), bias in training data, labour and authorship questions as framed by a dated white paper, and content provenance labelling (C2PA Content Credentials) as its 2025 explainer describes it. No legal conclusions. A synthetic toy generator shows a conditioning-strength knob trading diversity for prompt adherence, and a near-copy check showing memorization rising when training data is small or duplicated.

**Neighbouring topics (catalogue IDs):**
- Published, link: `diffusion-models`, `latent-diffusion`, `text-to-image`, `controlnet` (zero convolution details — do not repeat), `classifier-free-guidance` (guidance maths — do not repeat), `generative-memorization` (canary exposure, extraction definitions — do not repeat in depth), `generative-evaluation` (FID, precision/recall), `human-evaluation` (rating design), `generative-models`, `gans`, `ai-art-history` (history of computer art), `music-generation`, `image-editing-models`, `data-deduplication`, `dataset-documentation`, `kmeans`, `gaussian-mixtures`.
- Batch-019 siblings not yet published, inline code only: `accessibility-ai`, `human-ai-teaming`, `legal-document-analysis`. Group E (unpublished): `membership-inference`, `representation-harms`, `dataset-bias`, `differential-privacy`.

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `epstein-art-science-genai-2023-scoped-019` (new) | Ziv Epstein, Aaron Hertzmann, Laura Herman, Robert Mahari, Morgan R. Frank, Matthew Groh, Hope Schroeder, Amy Smith, Memo Akten, Jessica Fjeld, Hany Farid, Neil Leach, Alex "Sandy" Pentland, Olga Russakovsky, "Art and the science of generative AI: A deeper dive", arXiv:2306.04141v1 (7 Jun 2023), expanded version of a Science Perspective (doi 10.1126/science.adh4451, 16 Jul 2023 per the arXiv comment). pdftotext, read in full: introduction, perceptions and conceptualisation (meaningful human control), shifts in culture and aesthetics, legal dimensions of authorship (training data; outputs), labour economics, media ecosystem (provenance, C2PA, forensics, misinformation), discussion and limitations, Fig. 1, contributions and position (incl. disclosed Adobe affiliations and OpenAI red-teaming). References spot-checked only. |
| `saharia-imagen-2022-scoped-019` (new) | Chitwan Saharia et al., "Photorealistic Text-to-Image Diffusion Models with Deep Language Understanding" (Imagen), arXiv:2205.11487v1 (23 May 2022). pdftotext, read: abstract, §1, §2.1–2.2 (text encoders, diffusion and classifier-free guidance), §3 evaluation incl. human-evaluation protocol and DrawBench, §4.1–4.3 (training details, COCO results, Table 2, DrawBench results), §6 conclusions, limitations and societal impact, Appendix C (DrawBench description). Not read: §2.3–2.4 (dynamic thresholding, cascades) beyond mentions, §4.4 and Appendices A, B, D–F in detail. |
| `multimodal-controlnet-v1` (reused, row unchanged) | Lvmin Zhang, Maneesh Agrawala, "Adding Conditional Control to Text-to-Image Diffusion Models", arXiv:2302.05543v1 (10 Feb 2023; v1 lists two authors; the task brief cites a three-author later listing, which was not read). Re-read this session: abstract, §1, §2, §3.1–3.5 (ControlNet block, Eqs. 1–4, zero convolution gradients, Stable Diffusion integration, training with 50% empty prompts, small/large-scale training, list of condition types and dataset sizes), §4 experimental settings, qualitative results list, ablation (sudden convergence), comparisons list, Figs. 27–28 captions (limitations). v1 has no quantitative user study. |
| `memorization-diffusion-extraction-v1` (reused, row unchanged) | Nicholas Carlini, Jamie Hayes, Milad Nasr, Matthew Jagielski, Vikash Sehwag, Florian Tramèr, Borja Balle, Daphne Ippolito, Eric Wallace, "Extracting Training Data from Diffusion Models", arXiv:2301.13188v1 (30 Jan 2023; published at USENIX Security 2023 per the brief — the v1 PDF itself does not state the venue). Re-read this session: abstract, §1, §2, §3 (motivation, threat model, ethics), §4.1–4.4 (definitions 1–2, Stable Diffusion extraction and results, qualitative and licence analysis, Imagen, outliers), §5 intro and §5.1 (CIFAR-10 untargeted extraction), §6 closing paragraphs (GAN comparison, Table 1 text), §7 (deduplication, DP-SGD, canaries), §8 discussion and conclusion incl. practical consequences. Not read: §5.2–5.3 details, most of §6, appendices. |
| `c2pa-explainer-2-2-scoped-019` (new) | Coalition for Content Provenance and Authenticity (C2PA), "C2PA and Content Credentials Explainer", version 2.2, "2025-04-22: Release" (PDF, 16 pp., CC BY 4.0). Read the HTML rendering of the 2.2 explainer in full and confirmed the PDF carries the same text and the release line: §§1–7 (introduction, goals and non-goals, principles, core concepts, user needs, workflow, components, FAQ incl. 7.1.2, 7.2.1–7.2.4, 7.4.4, 7.5). |

## Key claims

1. Epstein et al. (2023) describe generative AI tools that can produce artistic media for visual arts, concept art, music, fiction, literature, video and animation, and argue that generative AI is a new medium with its own affordances rather than the end of art. [Epstein abstract, Introduction]
2. They draw historical parallels: photography freed painting from realism but largely replaced portrait painting; digital music production helped spawn new genres. [Epstein Introduction]
3. Unlike past technologies, generative AI is trained on data made by people, raising questions about data sourcing, influence on outputs and authorship. [Epstein Introduction]
4. They discuss generative AI as a tool supporting human creators, not an agent with its own intent, and use "meaningful human control": the system should take in the author's intent, allow open-ended exploration, and be predictable enough that users learn to anticipate results. [Epstein "Perceptions and Conceptualization"]
5. Because generative tools have strong built-in aesthetics, artists exert intention at other stages, such as selecting training data, crafting prompts, or using generated artefacts in downstream work. [Epstein "Shifts in Culture & Aesthetics"]
6. Training data mostly comes from the web; biases in it can be reflected or amplified, and without documentation of training data it is harder to measure and mitigate them; AI content feeding future models may create a self-referential aesthetic loop. [Epstein "Shifts in Culture & Aesthetics"]
7. On training data they list four broad legal proposals discussed (non-infringing, fair use, licensing or opt-out, compulsory licensing) as open questions, from an American legal perspective; on outputs they pose ownership as an open question. [Epstein "Legal Dimensions of Authorship"] — Write these only as proposals the paper lists, with its date; no conclusion.
8. They argue that generative AI may threaten some creative occupations (e.g. illustration, stock photography) while raising productivity in others, and that the standard skill-biased technical change framework does not separate analytical from creative cognitive work. [Epstein "Labor Economics"]
9. On media provenance they note visual watermarks are easily cropped, C2PA cryptographically binds provenance metadata, signatures need widespread adoption, and learning-based forensic detectors can be evaded. [Epstein "Impacts on the Media Ecosystem"]
10. Two authors work for Adobe and three had red-teamed OpenAI systems, as the paper discloses. [Epstein "Contributions and Position"]
11. Imagen is a text-to-image diffusion model that encodes the prompt with a frozen T5-XXL text encoder and generates a 64×64 image, then two super-resolution diffusion models upscale to 256×256 and 1024×1024; all use classifier-free guidance. [Imagen §1, §2]
12. The Imagen authors report that scaling the frozen text encoder improved sample fidelity and image–text alignment much more than scaling the image diffusion model. [Imagen abstract, §2.1]
13. Imagen reports zero-shot COCO FID-30K 7.27 but notes FID is not fully aligned with perceptual quality and CLIP score is ineffective at counting, so human evaluation was used. [Imagen abstract, §3]
14. Human evaluation protocol: raters chose the more photorealistic of a model image and a reference image; alignment was rated yes/somewhat/no (100/50/0); 200 COCO pairs; raters failing interleaved control questions (below 80%) were excluded, leaving 73 and 51 ratings per image. [Imagen §3]
15. Table 2: Imagen photorealism preference 39.5 ± 0.75% against originals (50% would mean indistinguishable), rising to 43.9 ± 1.01% when prompts with people were removed; alignment 91.4 vs 91.9 for originals. (The prose of §4.2 says 39.2% and 43.6%; the table says 39.5% and 43.9%.) [Imagen §4.2, Table 2]
16. DrawBench: 11 categories, about 200 prompts probing colours, counts, spatial relations, text, rare words, misspellings and unusual scenes; raters compare two sets of 8 non-cherry-picked images and answer prefer A, indifferent or prefer B for fidelity and alignment. [Imagen §3, Appendix C]
17. The Imagen authors decided not to release code or a public demo, citing misuse risk, an audit of LAION-400M (one of its data sources) that found pornographic imagery, racist slurs and harmful stereotypes, and their own preliminary findings of social bias (e.g. lighter skin tones, Western gender stereotypes for professions). [Imagen §6]
18. ControlNet adds task-specific conditions (edges, scribbles, poses, segmentation, depth, normals) to a pretrained text-to-image diffusion model by training a copy of its encoder blocks while the original is locked; zero-initialised 1×1 convolutions connect them so training starts from the unchanged model. [ControlNet v1 abstract, §1, §3.1–3.2]
19. ControlNet v1 reports training with datasets from about 25k (normals) to 3M pairs and that some tasks train on a single RTX 3090 Ti; it randomly replaces 50% of text prompts with empty strings during training to make the model read meaning from the condition map. [ControlNet v1 §1, §3.3, §3.5]
20. ControlNet v1's results are qualitative figures; listed limitations include outputs that ignore input shapes when ControlNet is applied to only 50% of diffusion steps and wrong content when the semantic interpretation of the condition is wrong. [ControlNet v1 §4, Figs. 27–28]
21. Carlini et al. define approximate extraction: an example is extractable if an algorithm that does not receive it produces an image within a distance threshold δ, using normalised Euclidean distance sqrt(Σ(aᵢ−bᵢ)²/d). [Carlini §4.1, Definition 1]
22. They generated 500 images for each of the 350,000 most-duplicated Stable Diffusion training captions (175 million images), found 94 images (ℓ2, 0.15)-extracted and 13 more near-copies by manual inspection, 109 in total. [Carlini §4.2.2]
23. Extraction mostly hit images duplicated at least about 100 times in training (an upper-bound reading because they searched duplicated images); of extracted images 58% were photographs with a recognisable person, 17% products, 14% logos/posters; 35% carried an explicit non-permissive copyright notice and 61% no explicit notice. [Carlini §4.2.2, Fig. 5]
24. On Imagen (2B parameters, non-public data) 23 of the top 1,000 most duplicated prompts yielded memorized examples, a higher rate than Stable Diffusion; the authors attribute differences to model size, training time and dataset size. [Carlini §4.3]
25. A fixed ℓ2 threshold can mislead: on CIFAR-10, a restrictive 0.05 threshold mostly flagged generic images such as blue skies, so they used a per-image threshold relative to nearest neighbours. [Carlini §5.1, Fig. 6–7]
26. Deduplicating CIFAR-10 (removing 5,275 of 50,000 images) reduced regenerated examples from 1,280 to 986: a mitigation, not a cure. [Carlini §7.1]
27. Their conclusions: diffusion models memorized about twice as much as comparable GANs, more useful models memorized more, and synthetic data "does not give privacy for free". They recommend deduplication, minimising over-training and auditing. [Carlini abstract, §8]
28. Carlini et al. call their definition intentionally conservative: a recognisable new image of a person (their Obama example) is not counted as memorized although it could still cause harm; and active discussion continues on whether such memorization means networks "contain" training data. [Carlini §4.1 and footnote 2]
29. C2PA Content Credentials are cryptographically bound, signed manifests of assertions about an asset's origin, edits and use of AI; actions by an AI/ML system are identified through a digitalSourceType field. [C2PA explainer §2, §6.1, §7.4.4]
30. The C2PA explainer states that Content Credentials make no value judgment about whether content is true, that adoption is opt-in, that provenance can be incomplete and metadata can be removed (hence soft bindings by watermark or fingerprint), and that media without credentials should not automatically be distrusted ("Maybe"). [C2PA explainer §2, §3, §7.1.2, §7.2.1–7.2.3]

## Equations

Conditioning strength on a mixture generator (ours):

$$\pi_k(w)=\frac{n_k\,e^{w\,a_k}}{\sum_{j} n_j\,e^{w\,a_j}}$$

where component $k$ holds $n_k$ training images, $a_k\in[0,1]$ is the share of them carrying the requested label, and $w\ge 0$ is the conditioning strength. $w=0$ ignores the prompt; large $w$ puts almost all weight on components that match it.

Near-copy rate with the normalised distance of Carlini et al.:

$$\ell(x,y)=\sqrt{\tfrac{1}{d}\sum_{i=1}^{d}(x_i-y_i)^2},\qquad r_\delta=\frac{1}{M}\sum_{m=1}^{M}\mathbf 1\Big[\min_{y\in\mathcal D}\ell(x_m,y)\le\delta\Big]$$

where $x_m$ are $M$ generated images, $\mathcal D$ the training set, $d$ the number of pixels, and $\delta$ the threshold.

## Worked example (example.py; synthetic, deterministic, < 1 s)

6×6 grey images (d = 36) from five pattern classes (row, column, diagonal, ring, cross) at random positions plus Gaussian pixel noise (sd 0.15), clipped to [0,1]. Generator: k-means with K = 32 components; sample a component in proportion to its size, add Gaussian noise with that component's own spread (zero spread for a singleton or identical duplicates). Conditioning by the formula above. Adherence = share of samples whose nearest training image has the requested label (1-NN). Diversity = mean pairwise normalised distance among the first 400 samples; also number of distinct components used. δ = 0.05.

Printed numbers to quote:
- 320 training images, 32 components, 1 empty.
- prompt "ring": w = 0 adherence 0.207, diversity 0.490, components 31, near-copy 0.007; w = 2: 0.596, 0.517, 31, 0.026; w = 5: 0.960, 0.480, 29, 0.046; w = 10: 1.000, 0.459, 6, 0.051; w = 20: 1.000, 0.455, 6, 0.050.
- baseline: fresh real images within δ of the training set: 0.000.
- memorization table (n_train, duplicate count, near-copy rate, copies of the duplicated image): (40,1) 0.642, 0.028; (40,10) 0.516, 0.221; (40,50) 0.631, 0.567; (160,1) 0.018, 0.000; (160,10) 0.098, 0.061; (160,50) 0.256, 0.234; (640,1) 0.000, 0.000; (640,10) 0.003, 0.000; (640,50) 0.068, 0.068.

Design changes after seeing results (must be disclosed in the article): (1) adherence was first measured by nearest class-mean; that classifier mislabelled many ring samples (adherence peaked at 0.458), so it was replaced by the nearest training image's label. (2) The near-copy column in the conditioning table was added after the first run. Seeds were the first tried and not tuned.

## Exercises (with answers)

1. (Understanding) What is the difference between assistive and generative use of a creative tool, and where does ControlNet sit? — Assistive: the person keeps most decisions and the tool fills in parts (e.g. upscaling, filling a region, following the artist's sketch). Generative: the tool produces the whole artefact from a short prompt. ControlNet moves text-to-image use toward the assistive end by letting the artist fix structure with an edge map, pose or scribble.
2. (Hand calculation) Two components: A with n = 30, a = 0.1; B with n = 10, a = 0.9. Compute π_B at w = 0 and w = 5. — w = 0: 10/40 = 0.25. w = 5: 30·e^0.5 = 49.46; 10·e^4.5 = 900.17; π_B = 900.17/949.63 ≈ 0.948.
3. (Boundary) A study reports 0 generations within ℓ2 ≤ 0.15 of any training image. Does that show the model does not copy? — No. The search may have been too small or aimed at the wrong prompts; Carlini et al. call their definition conservative (a recognisable new image of a person does not count); ℓ2 can miss shifted or re-coloured copies; a global threshold can also flag generic images (blue skies) and miss specific ones.
4. (Evidence judgment) A paper says raters preferred its model in 70% of DrawBench comparisons. What would you check? — Whether samples were random or cherry-picked (Imagen used 8 non-cherry-picked per set), the question wording (fidelity vs alignment), handling of "indifferent", rater quality controls, number of prompts and raters, confidence intervals, and whether the benchmark authors also built the model.
5. (Transfer) A design team wants to label AI-generated images on its site. What does the C2PA explainer say about what such a label can and cannot show? — It can show signed provenance (who signed, what actions, AI involvement via digitalSourceType) and detect tampering; it does not judge truth, adoption is opt-in, metadata can be stripped (soft bindings help), provenance can be incomplete, and absence of credentials does not by itself mean an image is untrustworthy.

## Chinese terminology

| English | 中文 |
|---|---|
| generative AI | 生成式 AI |
| creative tool | 创作工具 |
| assistive vs generative use | 辅助式使用 / 生成式使用 |
| text-to-image | 文生图（文本生成图像） |
| prompt | 提示词 |
| conditioning, condition map | 条件、条件图 |
| guidance strength | 引导强度 |
| controllability | 可控性 |
| edge map, scribble, pose | 边缘图、涂鸦、姿态 |
| human evaluation | 人工评测 |
| photorealism | 照片真实感 |
| image–text alignment | 图文一致性 |
| memorization | 记忆化 |
| training data extraction | 训练数据提取 |
| near-duplicate / near-copy | 近重复 / 近似副本 |
| deduplication | 去重 |
| provenance | 来源证明 / 出处 |
| Content Credentials | 内容凭证 |
| watermark | 水印 |
| meaningful human control | 有意义的人类控制 |
| diversity | 多样性 |
| adherence | 提示遵循度 |

## Pitfalls for the writer

- Carlini numbers: 94 by the ℓ2 definition, 109 including manual inspection; 175 million generations; 350,000 prompts. Do not say "over a thousand from Stable Diffusion": the abstract's "over a thousand" is not the Stable Diffusion count (the CIFAR-10 experiment alone extracted 1,280).
- "35% explicit non-permissive copyright notice" is about extracted images; make no legal claim about infringement.
- ControlNet v1 has two authors; later versions were not read. Say "Zhang and Agrawala (first arXiv version)".
- Imagen's Table 2 vs prose mismatch (39.5 vs 39.2; 43.9 vs 43.6): quote the table and note the mismatch.
- Epstein et al. legal section is American-perspective and lists proposals; do not turn it into a legal conclusion.
- C2PA explainer is a 2025 version (2.2); later versions exist (site lists up to 2.5) and were not read; describe only what 2.2 states.
- The toy generator is k-means with noise, not a diffusion model; its numbers say nothing about real tools.

## Checker corrections (2026-12-04, independent AI check)

- Claim 20 (ControlNet v1): Fig. 27 (applying ControlNet to only 50% of diffusion iterations gives results that do not follow the input shapes) is listed under "More Applications", as a way to loosen control, not as a limitation. The only item under "Limitation" is Fig. 28 (wrong semantic interpretation of the condition).
- Claim 8 (Epstein et al., Labor Economics): the paper says work-for-hire occupations "like illustration or stock photography, might face some displacement"; the article no longer says "stock illustration" or "expects".
- Carlini et al. §3: the infringement remark concerns memorizing and regenerating copyrighted text and source code (refs. 11, 35, 76), which the paper cites as indicators of potential infringement; the article now says so.
- C2PA explainer §7.2.4: the core specification does not directly address human or organizational identity (extensions can); exercise 5 no longer says credentials show "who produced the file".
- Adherence disclosure: the discarded class-mean metric's peak (0.458) was reproduced by the checker but is not printed by example.py, so the article states the change without that number.
