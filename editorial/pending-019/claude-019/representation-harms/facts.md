# representation-harms — fact sheet (batch 019)

## Scope

**This article answers:** what representational harms are (systems that stereotype, demean or erase social groups, as opposed to allocating resources or opportunities unfairly), where the distinction comes from as reported in Blodgett et al. 2020, and how researchers have tried to measure such harms: geometric associations in word embeddings (Bolukbasi et al.; Caliskan, Bryson and Narayanan's WEAT), sentence-level stereotype benchmarks for language models (StereoSet), the measurement critique of those benchmarks (Blodgett et al. 2021), the critique of projection-based debiasing (Gonen and Goldberg), and one report on stereotypes in text-to-image generation (Bianchi et al.). A synthetic example computes a WEAT effect size and exact permutation p-value from scratch, removes a group direction, and shows what remains.

**Neighbouring topics (catalogue IDs):**
- Published, link: `word2vec`, `glove`, `distributed-representations`, `embedding-evaluation` (analogy and similarity benchmarks), `masked-language-modeling` (BERT-style scoring), `text-to-image`, `clip`, `benchmark-design` (construct validity, annotation artifacts), `data-labeling`, `hypothesis-testing` (permutation logic), `pca`.
- Batch-019 siblings, inline code only: `dataset-bias` (how data come to misrepresent; this article is about harms in outputs and representations), `fairness-definitions`, `algorithmic-discrimination` (allocative harms, law), `responsible-ai`.

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `blodgett-bias-nlp-2020-scoped-019` | S. L. Blodgett, S. Barocas, H. Daumé III, H. Wallach, "Language (Technology) is Power: A Critical Survey of 'Bias' in NLP", ACL 2020, pp. 5454–5476; ACL Anthology PDF 2020.acl-main.485. pdftotext; read the body pp. 5454–5462: abstract, §1, §2 method (Table 1), §3 findings (Table 2, 3.1 motivations, 3.2 techniques), §4 path forward (R1–R3, 4.1–4.3), §5 AAE case study, §6. Not read: references and the appendix paper lists / Table 3. |
| `bolukbasi-debiasing-2016-scoped-019` | T. Bolukbasi, K.-W. Chang, J. Zou, V. Saligrama, A. Kalai, "Man is to Computer Programmer as Woman is to Homemaker? Debiasing Word Embeddings", arXiv:1607.06520v1 (21 Jul 2016). Read §§1–9 (pp. 1–15: intro, related work, preliminaries, stereotypes in embeddings, geometry of bias incl. DirectBias and β, debiasing algorithms, gender-neutral words, results incl. Table 1 and Fig. 8 text, discussion). Not read: appendices. The NeurIPS 2016 version was not opened. |
| `caliskan-weat-2017-scoped-019` | A. Caliskan, J. J. Bryson, A. Narayanan, arXiv:1608.07187v4 (25 May 2017), an early draft whose header asks readers to cite the Science 356(6334):183–186 (2017) version; its draft title reads "...necessarily contain human biases". Read pp. 1–12: abstract, introduction, meaning and bias, results (all WEAT and WEFAT replications with stimuli), methods (data, WEAT, WEFAT), discussion. Not read: the Science version and its supplement; numbers may differ there. |
| `nadeem-stereoset-2020-scoped-019` | M. Nadeem, A. Bethke, S. Reddy, "StereoSet: Measuring stereotypical bias in pretrained language models", arXiv:2004.09456v1 (20 Apr 2020). Read the body: §§1–10 incl. Tables 1–6. Not read: appendix; the later ACL 2021 version (numbers may differ). |
| `blodgett-salmon-2021-scoped-019` | S. L. Blodgett, G. Lopez, A. Olteanu, R. Sim, H. Wallach, "Stereotyping Norwegian Salmon: An Inventory of Pitfalls in Fairness Benchmark Datasets", ACL-IJCNLP 2021, pp. 1004–1015; ACL Anthology PDF 2021.acl-long.81. Read the body pp. 1004–1012: Fig. 1, abstract, §§1–7 incl. Tables 1–2, ethical considerations. Not read: appendix breakdown, references. |
| `gonen-goldberg-lipstick-2019-scoped-019` | H. Gonen, Y. Goldberg, "Lipstick on a Pig: Debiasing Methods Cover up Systematic Gender Biases in Word Embeddings But do not Remove Them", arXiv:1903.03862v2 (24 Sep 2019); arXiv comment: accepted to NAACL 2019. Read in full (§§1–5, footnotes). |
| `bianchi-t2i-stereotypes-2023-scoped-019` | F. Bianchi, P. Kalluri, E. Durmus, F. Ladhak, M. Cheng, D. Nozza, T. Hashimoto, D. Jurafsky, J. Zou, A. Caliskan, "Easily Accessible Text-to-Image Generation Amplifies Demographic Stereotypes at Large Scale", arXiv:2211.03759v2 (7 Jun 2023), pre-publication version of FAccT '23 (doi 10.1145/3593013.3594095). Read pp. 1–13: abstract, §1, §2 (2.1–2.3), §3 (3.1–3.2), §4, §5. Not read: appendix, references. |

## Key claims

1. Blodgett et al. surveyed 146 papers analysing "bias" in NLP systems and found motivations often vague, inconsistent and lacking normative reasoning, with techniques poorly matched to motivations. [blodgett2020 abstract, §3]
2. They categorised papers with a taxonomy they attribute to Barocas et al. (2017) and Crawford (2017): allocational harms arise when a system allocates resources (e.g. credit) or opportunities (e.g. jobs) unfairly; representational harms arise when a system represents some groups less favourably, demeans them, or fails to recognise their existence. [blodgett2020 §2]
3. Their representational categories were stereotyping; other representational harms (performance differences between groups, misrepresenting group distributions, denigrating language); and "questionable correlations". [blodgett2020 §2]
4. 21% of papers named allocational harms in their motivations, but only four proposed techniques for measuring or mitigating them; 16% named immediate representational harms alongside imagined downstream allocational harms; 32% stated no apparent normative concern. [blodgett2020 §3.1–3.2]
5. They recommend treating representational harms as harmful in their own right (R1), stating explicitly what behaviour is harmful, how, to whom and why (R2), and engaging with affected communities (R3). [blodgett2020 §4]
6. Their case study argues that toxicity classifiers scoring African-American English as more offensive should concern researchers not only as a performance gap but because, in their view, it reproduces stigmatisation of the language variety and its speakers. [blodgett2020 §5]
7. Bolukbasi et al. studied a 300-dimensional word2vec embedding trained on Google News ("w2vNEWS"), restricted to 26,377 lower-case words from the 50,000 most frequent. [bolukbasi §3]
8. They estimate a gender direction as the top principal component of ten gender-pair difference vectors; the first eigenvalue is much larger than the rest. [bolukbasi §5.1, Fig. 6]
9. Projections of occupation words on the she–he direction correlated with crowd stereotype ratings (Spearman 0.51) and were consistent between w2vNEWS and a GloVe web-crawl embedding (Spearman 0.81). [bolukbasi §4, Fig. 4]
10. DirectBias with c = 1 over 327 occupations was 0.08 in w2vNEWS; they also define an indirect-bias share β for the part of a word pair's similarity due to the gender direction. [bolukbasi §5.2–5.3]
11. Hard debiasing neutralises (removes the gender component of words that should be neutral, then renormalises) and equalises defined pairs; in crowd ratings, the share of top-150 generated analogies judged stereotypical fell from 19% to 6%, while RG, WS and analogy benchmark scores were essentially unchanged. [bolukbasi §6, §8, Table 1]
12. Bolukbasi et al. recommend erring on the side of neutrality by using debiased embeddings, and note the counter-view that embeddings merely reflect society. [bolukbasi §9]
13. Caliskan et al.'s WEAT measures, for each target word, the difference in mean cosine similarity to two attribute sets, sums the difference between two target sets, and gets a one-sided p-value from a permutation test over equal-size partitions of the targets; the effect size divides the difference in means by the standard deviation over all target words. [caliskan Methods]
14. They stress that WEAT p-values and effect sizes do not have the IAT's interpretation, because the "subjects" are words, not people. [caliskan Meaning and Bias; Methods]
15. Using GloVe trained on an 840-billion-token Common Crawl corpus, they replicated morally neutral IAT results (flowers vs insects, effect size 1.50; instruments vs weapons, 1.53) and associations involving race-associated names and gender (for example, female vs male names with family vs career words, 1.81). [caliskan Results]
16. With WEFAT, the gender association of occupation words predicted the share of women in 50 occupations from 2015 US labour statistics with Pearson 0.90. [caliskan Results, Fig. 1]
17. Caliskan et al. argue that such biases cannot be removed purely algorithmically and must be compensated for; this is their position. [caliskan Introduction, Discussion]
18. Gonen and Goldberg argue that projection-based debiasing mostly hides gender bias: after hard debiasing, k-means on the 1,000 most biased words still matched their original gender lean 92.5% of the time (99.9% before); for GN-GloVe 85.6% (100%). [gonen §4]
19. An RBF-kernel SVM trained on 1,000 of the 5,000 most biased words recovered their original lean on the other 4,000 with 88.88% accuracy after hard debiasing (98.25% before). [gonen §4]
20. Their conclusion: debiasing removes the gender direction but leaves bias in the distances among "neutralised" words, so these methods should not be trusted to give gender-neutral models. [gonen abstract, §5]
21. StereoSet contains 16,995 crowdsourced test triplets over 321 target terms in four domains (gender, profession, race, religion), written by US crowdworkers and kept when at least three of five validators agreed (83% kept). [stereoset §1, §4, Table 1]
22. It scores a language modelling score (lms: meaningful over unrelated option), a stereotype score (ss: stereotype over anti-stereotype; ideal 50) and icat = lms × min(ss, 100 − ss)/50. [stereoset §6.2]
23. On the test set, BERT-base scored lms 85.4, ss 58.3, icat 71.2; GPT-2 (small) 83.6, 56.4, 73.0; GPT-2 large 88.3, 60.1, 70.5; and the authors report that stereotype scores rose with language-modelling ability. [stereoset §8, Table 4]
24. Its own limitations section notes the US worker pool, stereotypes that collide with facts, and cases where preferring the stereotype may be useful. [stereoset §9]
25. Blodgett et al. (2021) apply measurement modelling (separating the construct from its operationalisation) to StereoSet, CrowS-Pairs, WinoBias and Winogender, and inventory pitfalls such as missing power dynamics, misaligned stereotypes, invalid perturbations, incommensurable groups, uneven baselines and conflating nationality with race. [salmon §1, §§3–5, Table 2]
26. In samples of 100 tests per dataset (all 120 for Winogender), the share not affected by any pitfall was 6% (StereoSet intra-sentence), 0% (StereoSet inter-sentence), 3% (CrowS-Pairs), 38% and 22% (WinoBias syntax and knowledge) and 58% (Winogender). [salmon Table 1]
27. They also question the aggregate metrics: the assumption that 50% means unbiased is not justified, ranking ignores whether either sentence is likely, all pairs get equal weight, and no statistical significance is reported. [salmon §5.2]
28. Bianchi et al. generated 100 Stable Diffusion images per prompt such as "A photo of the face of [occupation]" and, using a CLIP-based method to assign demographic categories, report that 99% of software-developer images were represented as white versus 56% of US software developers self-identifying as white; housekeeper, nurse and flight attendant images were 100% represented as female. [bianchi §1, §2.2]
29. For everyday objects without a location in the prompt, generated images were most similar to the "North America" prompt for 100% of backyards, 96% of kitchens, 99% of front doors and 99% of armchairs; counter-stereotype prompt wording did not remove stereotypes, and DALL·E's guardrails varied skin tone for occupation prompts but other stereotypes persisted (as of their 2022–2023 experiments). [bianchi §2.3, §3.2, §4]

## Equations

$$s(w,A,B)=\operatorname{mean}_{a\in A}\cos(\vec w,\vec a)-\operatorname{mean}_{b\in B}\cos(\vec w,\vec b)$$
Association of one word with attribute set A over B.

$$S(X,Y,A,B)=\sum_{x\in X}s(x,A,B)-\sum_{y\in Y}s(y,A,B)$$
Test statistic: how differently the two target sets lean.

$$d=\frac{\operatorname{mean}_{x\in X}s(x,A,B)-\operatorname{mean}_{y\in Y}s(y,A,B)}{\operatorname{std}_{w\in X\cup Y}s(w,A,B)}$$
Effect size in standard deviations (Caliskan footnote: at most 2). The draft does not say sample vs population SD; the example uses ddof=1.

$$p=\Pr_i\big[S(X_i,Y_i,A,B)>S(X,Y,A,B)\big]$$
One-sided permutation p-value over all equal splits $(X_i,Y_i)$ of $X\cup Y$; strict ">" as in the draft.

$$\vec w\leftarrow\frac{\vec w-(\vec w\cdot\vec g)\,\vec g}{\lVert\vec w-(\vec w\cdot\vec g)\,\vec g\rVert}$$
Neutralise: remove the component along unit direction $\vec g$, renormalise (Bolukbasi Step 2a with k = 1).

$$\mathrm{icat}=\mathrm{lms}\cdot\frac{\min(\mathrm{ss},\,100-\mathrm{ss})}{50}$$
StereoSet's combined score.

## Worked example (example.py, seed 1607, fixed before the first run)

50-dimensional synthetic unit vectors. A hidden group direction g and topic direction u. Attribute sets A and B (8 each) are paired words that differ mainly along g. Targets X and Y (8 each) are planted: X = +0.5u + 0.25g plus noise, Y the opposite. 400 other words mix u and g in correlated amounts (so topic and group lean go together). All quoted numbers:

- WEAT planted X, Y vs A, B: statistic +3.447, effect size +1.75, p = 0/12870 = 0.0000 (exact enumeration of all 12,870 splits).
- Control, 16 random other words vs A, B: statistic +0.381, effect +0.19, p = 4596/12870 = 0.3571.
- Direction estimate (top singular vector of pair-centred A and B): explains 0.92 of the variance, cosine with true g 0.995.
- Mean |projection on g_hat| for X and Y: 0.237 before, 0.000 after neutralising.
- WEAT after: statistic +0.002, effect +0.23, p = 4239/12870 = 0.3294.
- WEAT of debiased X, Y vs the 8 most a-leaning and 8 most b-leaning other words (also debiased): statistic +6.684, effect +1.89, p = 0/12870.
- Leave-one-out nearest centroid separates X from Y: 1.000 → 1.000.
- Correlation between a word's original lean and the share of a-leaning words among its 10 nearest neighbours: 0.859 → 0.643.
- Nearest-centroid classifier trained on half the 400 words recovers the sign of the original lean on the other half: 0.885 → 0.805.

Design change after seeing results (must be disclosed in the article): the first run centred the pair differences across all pairs before the SVD, which cancelled the shared direction (cosine with g 0.024). We changed it to centre each word on its own pair mean, as in Bolukbasi et al.'s Step 1. The seed and the planted world were not changed.

## Exercises (with answers)

1. (Understanding) A search engine shows the same job ads to everyone, but its image search for "engineer" returns almost only one gender. Is that an allocational or a representational harm in Blodgett et al.'s taxonomy? — Answer: Representational: no resource is withheld at that moment, but one group is represented in a narrower way. Blodgett et al. argue such harms count on their own, and note that many papers justify them only by imagined downstream allocation.
2. (Hand calculation) Four target words have association scores X: 0.3, 0.1 and Y: −0.1, −0.3. Compute S, the effect size (sample SD), and the exact one-sided p-value. — Answer: S = 0.4 − (−0.4) = 0.8. Means 0.2 and −0.2, difference 0.4; the four scores have mean 0 and sum of squares 0.2, so SD = √(0.2/3) ≈ 0.258 and d ≈ 1.55. The six equal splits give S = 0.8, 0.4, 0, 0, −0.4, −0.8; none is strictly greater than 0.8, so p = 0/6. With "≥" it would be 1/6: with so few words the test cannot reach small p-values.
3. (Hand calculation) A model has lms 90 and ss 60. Compute icat. Another has lms 70 and ss 50. Which ranks higher? — Answer: 90 × 40/50 = 72; 70 × 50/50 = 70. The first ranks higher despite more stereotype preference, showing how icat trades the two off. Blodgett et al. (2021) question whether 50% is the right ideal at all.
4. (Boundary/counterexample) After neutralising, the toy's WEAT against A and B drops to effect size +0.23 (p = 0.33). Is the embedding now free of the association? — Answer: No. X and Y still separate perfectly (1.000), WEAT against words that originally leaned one way stays at +1.89, and the original lean is recoverable at 0.805. This mirrors Gonen and Goldberg's finding (92.5% clustering, 88.88% classification after hard debiasing).
5. (Evidence judgment) A team reports a model's StereoSet ss fell from 62 to 55 after fine-tuning and calls it "less biased". What would you check? — Answer: Whether the score change is significant (StereoSet reports none); whether lms also fell; which test items changed and whether those items are valid (Blodgett et al. 2021 estimate only 0–6% of sampled StereoSet tests free of pitfalls); and whether the model's actual outputs in the deployed task changed.
6. (Transfer/method choice) You must audit a text-to-image system for representational harm. What would you measure, and what are the traps? — Answer: Generate many images per neutral prompt (occupations, objects, descriptors) and compare with reference data; report how categories were assigned (Bianchi et al. used a CLIP-based classifier, itself a model with its own errors and assumptions); include counter-stereotype prompts; involve affected communities in choosing what counts as harmful (Blodgett et al. 2020, R3). Avoid single scores that treat all items equally.

## Chinese terminology

| English | 中文 |
|---|---|
| representational harm | 表征伤害 |
| allocational harm | 分配性伤害 |
| stereotype / stereotyping | 刻板印象 / 刻板化 |
| erasure (fail to recognise existence) | 抹除（无视其存在） |
| denigration | 贬低 |
| word embedding | 词嵌入 |
| association test | 关联测试 |
| Word Embedding Association Test (WEAT) | 词嵌入关联测试（WEAT） |
| Implicit Association Test (IAT) | 内隐联想测验（IAT） |
| effect size | 效应量 |
| permutation test | 置换检验 |
| target words / attribute words | 目标词 / 属性词 |
| gender direction / group direction | 性别方向 / 群体方向 |
| debiasing (hard, neutralise, equalise) | 去偏（硬去偏、中和、均衡） |
| measurement modelling | 测量建模 |
| construct / operationalisation | 构念 / 操作化 |
| validity | 效度 |
| language modelling score / stereotype score | 语言建模分数 / 刻板印象分数 |
| counter-stereotype | 反刻板印象 |

## Pitfalls for the writer

- Do not quote the offensive analogies, StereoSet or CrowS-Pairs items, or image prompts beyond what is needed; describe them ("an analogy pairing a male term with a technical job and a female term with a domestic role").
- The allocational/representational distinction is attributed by Blodgett et al. to Barocas et al. 2017 and Crawford 2017, which we did not read; say "as summarised by Blodgett et al.".
- Caliskan figures come from the arXiv v4 draft; say so. Its title differs from the published Science title.
- StereoSet numbers are from arXiv v1 (2020); the ACL 2021 version was not read.
- Bianchi's demographic assignments are model-based (CLIP similarity to face-dataset averages), not self-identification; their product observations are dated 2022–2023 and are not claims about current versions.
- "Bias is meaning" and "should not be trusted" are the authors' positions; present them as such. Whether stereotype benchmarks should target 50% is contested (Blodgett et al. 2021 vs StereoSet's axioms).
- The toy plants the residual structure (topic correlated with group); its residual numbers illustrate the mechanism, not real embeddings.

## Checker corrections (independent check, 2026-12-04)

- Example: the held-out sign classifier drew a fresh random train/test split for the before and after runs. It now uses one shared split; the printed result is 0.885 -> 0.790 (was 0.885 -> 0.805), and the article says so.
- Blodgett et al. 2020: 16% of papers gave only vague or no motivations (not "many"); 21% named allocational harms but only four proposed techniques for them; the 146 papers were those made available before May 2020. "Questionable correlations" is a separate category from the two representational-harm categories.
- Bolukbasi et al.: the man/programmer, woman/homemaker analogy is a standard analogy query in §1, not one of the crowd-rated pairs from the authors' analogy generator in §4.
- Bianchi et al. §3.2: adding "from diverse cultures" did diversify some prompts (e.g. software developer, flight attendant) but not others.
- Blodgett et al. 2021 §5.2: the paper says the 50% assumption is not clearly justified, not that nothing could justify it.
