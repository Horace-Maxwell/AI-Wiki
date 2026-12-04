# accessibility-ai — fact sheet (batch 019)

## Scope

**This article answers:** what "AI for accessibility" means in practice — systems that help disabled people get information and communicate — through three worked areas: (1) image description and visual question answering for blind and low-vision people, (2) speech recognition for people whose speech is affected by a disability (dysarthric or otherwise "atypical" speech) and the personalised models built for them, and (3) sign language recognition, generation and translation and their data limits. A cross-cutting theme is evaluation with and by disabled users: data that come from real use, per-speaker or per-user slices instead of pooled averages, and involvement of the communities served (Deaf involvement in sign language work). A synthetic toy computes word error rate (WER) by edit distance for typical and atypical speakers and shows how a toy per-speaker correction learned from a few enrolment phrases changes WER.

**Neighbouring topics (catalogue IDs):**
- Published, link: `speech-recognition` (how ASR works), `speech-metrics` (WER definition, pooled vs per-utterance aggregation — do not repeat in depth), `text-to-speech`, `vision-language-models`, `ocr` (reading text in images), `question-answering`, `human-evaluation`, `slice-evaluation`, `data-labeling`, `inter-annotator-agreement`, `transfer-learning`, `domain-adaptation`, `benchmark-design`.
- Not in the catalogue as separate published articles: image captioning, visual question answering, sign language (no `sign-language` topic exists); covered here at overview depth.
- Unpublished batch-019 siblings, inline code only: `human-ai-teaming`, `public-sector-ai`, `fairness-definitions`, `algorithmic-discrimination`, `ai-privacy`, `dataset-bias`.

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-04, all fetched with curl from open copies, text extracted with pdftotext)

| ID | What was read |
|---|---|
| `gurari-vizwiz-2018-scoped-019` | D. Gurari, Q. Li, A. J. Stangl, A. Guo, C. Lin, K. Grauman, J. Luo, J. P. Bigham, "VizWiz Grand Challenge: Answering Visual Questions from Blind People", arXiv:1802.08218v4 (9 May 2018); CVPR 2018 pp. 3608–3617 per the CVF open-access page metadata (checked). Read the whole main paper pp. 1–8: abstract, §1, §2, §3.1–3.3 (collection, anonymising and filtering, Table 2, answer collection), §4.1–4.3, §5 (splits, metrics, footnote 1 on human accuracy), §5.1 Tables 3–4, §5.2 (answerability, Fig. 5 caption), §6. Not read: supplementary material; reference list only spot-checked. |
| `gurari-vizwiz-captions-2020-scoped-019` | D. Gurari, Y. Zhao, M. Zhang, N. Bhattacharya, "Captioning Images Taken by People Who Are Blind", arXiv:2002.08565v2 (15 Jul 2020); listed in the ECCV 2020 papers index on ecva.net (checked). Read the whole main paper pp. 1–15: abstract, §1, §2, §3.1 (task design, 39,181 images, five captions each), §3.2 (quality, Table 1, comparisons with MSCOCO, VQA, classification datasets, Table 2), §4 (splits, baselines, Tables 3–4, fine-grained analysis), §5. Not read: supplementary material; references only spot-checked. |
| `shor-personalizing-asr-2019-scoped-019` | J. Shor, D. Emanuel, O. Lang, O. Tuval, M. Brenner, J. Cattiau, F. Vieira, M. McNally, T. Charbonneau, M. Nollstadt, A. Hassidim, Y. Matias, "Personalizing ASR for Dysarthric and Accented Speech with Limited Data", arXiv:1907.13511v1 (31 Jul 2019); Interspeech 2019 (Graz) per the ISCA archive PDF first page, whose text matches (spot-checked abstract, contributions, §4.2). Read the whole paper: abstract, §1–§6 incl. Table 1, §3.1 data (67 people with ALS, 36.7 h; evaluation on 17 speakers with FRS ≤ 3), §4.1–4.4, §5 discussion. |
| `green-disordered-asr-2021-scoped-019` | J. R. Green, R. L. MacDonald, P.-P. Jiang, J. Cattiau, R. Heywood, R. Cave, K. Seaver, M. A. Ladewig, J. Tobin, M. P. Brenner, P. C. Nelson, K. Tomanek, "Automatic Speech Recognition of Disordered Speech: Personalized models outperforming human listeners on short phrases", Interspeech 2021, pp. 4778–4782, doi 10.21437/Interspeech.2021-1384, ISCA archive PDF. Read the whole paper: abstract, §1, §2.1–2.4, §3.1–3.3, §4, acknowledgements. Table 1 and Figures 1–3 only through captions and text (table cells did not extract). |
| `bragg-sign-language-2019-scoped-019` | D. Bragg, O. Koller, M. Bellard, L. Berke, P. Boudreault, A. Braffort, N. Caselli, M. Huenerfauth, H. Kacorri, T. Verhoef, C. Vogler, M. R. Morris, "Sign Language Recognition, Generation, and Translation: An Interdisciplinary Perspective", arXiv:1908.08597v1 (22 Aug 2019); ASSETS 2019 (Proc. 21st International ACM SIGACCESS Conference on Computers and Accessibility, pp. 16–31) per Crossref metadata for doi 10.1145/3308561.3353774. Read the whole body: abstract, introduction, background (Deaf culture, linguistics, reviews), method (39 participants), Q1 landscape incl. Tables 1–2, Q2 challenges, Q3 calls 1–5, contributions, conclusion. Not read: references. |

Not used: Project Euphonia data-collection paper (MacDonald et al., Interspeech 2021, ISCA PDF downloaded but not read) and arXiv:2107.03985 (downloaded; it is an intelligibility-classification paper, not an ASR-WER source, so not used).

## Key claims

1. VizWiz is a visual question answering (VQA) dataset built from a phone app in which blind people took a photo and recorded a spoken question; the released set has over 31,000 visual questions with 10 crowdsourced answers each. [gurari-vizwiz-2018 abstract; §3.3: 31,173 visual questions]
2. The app was released in May 2011, used by 11,045 users, and gathered 72,205 visual questions over four years; 48,169 came from users who agreed to anonymous sharing. [gurari-vizwiz-2018 §3]
3. Before release, the authors removed voices by transcribing questions, stripped image metadata, and filtered images for personal information, location and indecent content; about 31% (14,796) of the 48,169 candidates were removed. Blind people often trade personal information for help, which made this filtering important. [gurari-vizwiz-2018 §3.2, Table 2]
4. VizWiz images are often poor quality (blur, lighting, framing), questions are conversational or clipped, and 28.63% of visual questions are judged unanswerable by crowd workers (at least half the answers say "unanswerable" or "unsuitable image"). [gurari-vizwiz-2018 §1, §4.3]
5. Models trained on the earlier VQA 2.0 dataset scored about 0.14 accuracy on the VizWiz test set; fine-tuning or training on VizWiz raised this to about 0.47, against a human accuracy of 0.75. Only 824 of VizWiz's top 3,000 answers appear in VQA 2.0's top 3,000. [gurari-vizwiz-2018 §4.3, §5.1, Table 3, footnote 1]
6. The authors list reasons to prefer automation over human-answered services: cost, latency (answers can take minutes), availability, and privacy (for example when credit card information is shared). [gurari-vizwiz-2018 §1, §2]
7. VizWiz-Captions has 39,181 images taken by blind people, each with five crowdsourced captions (195,905 captions in all), collected with instructions such as describing everything important to a person who is blind and not describing image-quality problems. [gurari-vizwiz-captions-2020 §3.1]
8. Captioners marked 9% of images as too poor to caption by majority and a further 22.6% by a minority; 63% of images contain text. [gurari-vizwiz-captions-2020 §3.2]
9. The related-work section reports, citing earlier studies, that many blind people say they prefer receiving an image description, even an inaccurate one, over nothing. [gurari-vizwiz-captions-2020 §2] (secondary report; we do not cite the underlying studies)
10. Generic captions contained the answer to about one third of answerable VizWiz questions (exact string match, 33%; qualitative review of 300 sampled questions, 32%). [gurari-vizwiz-captions-2020 §3.2, Table 2]
11. Captioning models pretrained only on MSCOCO-Captions scored low on VizWiz-Captions (for example CIDEr-D 18.9–20.2); training on VizWiz-Captions raised CIDEr-D to 48.2–61.2, still well below the same methods on MSCOCO. Performance falls sharply on images humans found hard to caption, and a commercial text detector performed very poorly on images with text. [gurari-vizwiz-captions-2020 §4, Tables 3–4]
12. The authors note that captioning models scored higher on images containing text, which they suspect reflects simpler caption templates, and say this exposes a need for metrics that prioritise the information blind people want. [gurari-vizwiz-captions-2020 §4 fine-grained analysis]
13. ASR trained mostly on typical speech serves under-represented groups less well; Shor et al. fine-tuned large ASR models per speaker for people with ALS and for accented speakers. [shor-2019 abstract, §1]
14. In Shor et al., an RNN-T base model had WER 59.7% on low-FRS ALS speech and 33.1% on FRS-3 ALS speech; personalised models reached 20.9% and 10.8%; Google Cloud ASR had 42.7% and 13.1% on the same test sets. Test phrases come from a restricted message-bank domain. [shor-2019 Table 1, §3.1]
15. Shor et al. report that 71% of the relative WER improvement came from 5 minutes of training data (abstract and contributions), while §4.2 states 75% and 85% of the improvement for 5 and 10 minutes relative to a 40-minute model — the two figures differ in the paper. [shor-2019 abstract, §1, §4.2]
16. Green et al. built personalised ASR models for 432 English speakers with self-reported disordered speech who recorded at least 300 phrases at home on their own devices; the median WER was 4.6% for personalised models versus 31.5% and 29.4% for two speaker-independent models (the abstract rounds to 31%; the discussion says 4.8%). [green-2021 abstract, §2.1, §3.1, §4]
17. In Green et al., WERs were computed per speaker and then summarised by the median across speakers, on short home-automation phrases of typically 2–4 words. [green-2021 §3]
18. Even so, 26% of speakers (about 113 of 432) had WER above 10%, a level the authors describe as likely needed for wider acceptance by users, and personalised WER was highest (median 13%) for the severe group. [green-2021 §3.1, §4]
19. Low signal-to-noise ratio and fewer training utterances were associated with high WER even for mildly affected speakers; dysarthria due to cerebral palsy was over-represented in the high-WER group. [green-2021 abstract, §3.2, §4]
20. On a subset of 116 participants, personalised models had lower WER on average than three speech-language pathologists transcribing the same phrases, with the largest gains where human WER exceeded 20%. The authors call for evaluation in harder conditions such as longer, spontaneous speech. [green-2021 §2.3, §3.3, §4]
21. Bragg et al. report, citing the World Federation of the Deaf, over 300 sign languages and 70 million deaf people using them; sign languages are natural languages distinct from spoken ones and have no standard written form. [bragg-2019 introduction]
22. Many people view deafness as a cultural identity rather than a disability; capital-D "Deaf" names the culture. A history of suppressing sign languages makes sign language technology sensitive in Deaf communities. [bragg-2019 background: Deaf culture]
23. Sign languages use handshape, location, movement and also non-manual signals (eyebrows, mouth, gaze); classifiers, fingerspelling and depiction make recognition harder than gesture recognition. [bragg-2019 background: linguistics; Q2]
24. Public sign language corpora are orders of magnitude smaller than speech corpora: typically under 100,000 signs and around 10 signers, versus millions of words and about 1,000 speakers (Table 2). Many datasets use interpreters or novices rather than native signers. [bragg-2019 Q2 datasets, Table 2]
25. On a real-life continuous benchmark, a cited system reached 22.9% WER when trained and tested on the same signers and 39.6% on different signers. [bragg-2019 Q1 recognition]
26. Bragg et al.'s first call to action is to involve Deaf team members throughout; they note that systems built by hearing teams, such as sign language gloves, have failed or had mixed reception, and that the community should help define metrics beyond WER. [bragg-2019 Q3 call 1]
27. They recommend Wizard-of-Oz studies to learn what recognition accuracy users find acceptable in specific uses before the technology is ready. [bragg-2019 Q3 interface design, call 3]
28. The workshop had 39 participants, 10 of them Deaf or hard of hearing. [bragg-2019 method]

## Equations

$$
\operatorname{WER}=\frac{S+D+I}{N}
$$

S substitutions, D deletions, I insertions in the cheapest alignment between hypothesis and reference; N = number of reference words.

$$
\operatorname{WER}_{\text{pooled}}=\frac{\sum_{s}E_s}{\sum_{s}N_s},\qquad \operatorname{WER}_{\text{median}}=\operatorname{median}_{s}\frac{E_s}{N_s}
$$

E_s = total edits for speaker s, N_s = their reference words. Green et al. report the per-speaker median.

$$
\text{relative reduction}=\frac{\operatorname{WER}_{\text{before}}-\operatorname{WER}_{\text{after}}}{\operatorname{WER}_{\text{before}}}
$$

## Worked example (example.py; seed 2107 taken from the arXiv number of a downloaded paper, chosen before running; not tuned)

Synthetic home-automation phrases; 20 "typical" and 20 "atypical" synthetic speakers. A speaker's errors = fixed speaker-specific confusions (systematic) plus random substitutions, deletions and filler insertions. "Adaptation" = a correction table learned from k enrolment phrases (a hypothesised word is replaced by the reference word it was aligned to at least twice and most often). This is NOT how real personalisation (fine-tuning) works; it only illustrates that repeated, speaker-specific errors can be learned from a few examples while random errors cannot.

Design change after seeing results (must be disclosed in the article): in the first run each k drew fresh test phrases, and sampling noise made the typical column move up and down; the final script reuses the same 40 test phrases per speaker for every k.

Printed numbers:
- Hand check: ref "turn on the kitchen lights", hyp "turn the kitchen lice uh": S=1 D=1 I=1 N=5 WER=0.60.
- No adaptation: typical pooled 0.051, median per-speaker 0.050, worst 0.106, 1/20 above 10%; atypical pooled 0.309, median 0.292, worst 0.482, 20/20 above 10%; all 40 pooled 0.180.
- Adaptation (k: typical median / atypical median / atypical worst / atypical >10%): 0: 0.050/0.292/0.482/20; 5: 0.050/0.279/0.412/20; 10: 0.049/0.222/0.404/20; 25: 0.047/0.135/0.228/16; 50: 0.037/0.090/0.142/8.
- Atypical median relative reduction 69% at k=50; k=5 gives 6% of that reduction (contrast: Shor et al. report most of their gain from 5 minutes; the toy's rule needs two sightings of a confusion, so its curve shape says nothing about real systems).

## Exercises

1. (Understanding) Why can a pooled WER over all users look acceptable while the product fails disabled users? — Pooling weights each word; a large typical group dominates. Toy: all-40 pooled 0.180, typical 0.051, atypical 0.309, every atypical speaker above 10%. Report per-group and per-speaker distributions (median, worst, share above a threshold), as Green et al. do with per-speaker medians and the share above 10%.
2. (Hand calculation) Ref "please call my sister" (4 words), hyp "please call call sister now". Compute WER. — Alignment: please=please, call=call, my→call (S), sister=sister, now inserted (I): S=1, D=0, I=1, WER=2/4=0.50. Second: base WER 0.40, personalised 0.12: relative reduction (0.40−0.12)/0.40=0.70.
3. (Boundary) A team reports 4.6% median WER for personalised models and concludes the problem is solved for everyone. What does the source say against this? — Green et al.: short home-automation phrases of 2–4 words; 26% of speakers above 10%; severe group median 13%; low SNR and few training utterances raised WER; longer spontaneous speech still needs study. A median hides the tail.
4. (Transfer / method choice) A company plans to launch automatic sign language translation trained on interpreter videos, evaluated by WER on signers seen in training. Critique and redesign. — Bragg et al.: interpreters are often not native signers and interpreting changes signing; signer-independent splits matter (22.9% vs 39.6% WER in the cited benchmark); involve Deaf team members; non-manual signals and depiction; metrics beyond WER; Wizard-of-Oz studies to find acceptable accuracy for specific uses; choose a narrow real use.
5. (Evidence judgment) A captioning model scores higher CIDEr on images with text. Does that mean it serves blind users better there? — Not necessarily: Gurari et al. suspect simpler caption templates and call for metrics that prioritise the information blind users want; a commercial text detector did very poorly on the same images.

## Chinese terminology

| English | Chinese |
|---|---|
| accessibility | 无障碍 |
| assistive technology | 辅助技术 |
| blind and low-vision people | 盲人和低视力者 |
| image description / caption | 图像描述 |
| visual question answering (VQA) | 视觉问答 |
| answerability | 可回答性 |
| automatic speech recognition (ASR) | 自动语音识别 |
| word error rate (WER) | 词错误率 |
| substitution / deletion / insertion | 替换 / 删除 / 插入 |
| dysarthria / dysarthric speech | 构音障碍 / 构音障碍语音 |
| atypical / disordered speech | 非典型语音 / 言语障碍语音 |
| personalised model | 个性化模型 |
| speaker-independent model | 说话人无关模型 |
| enrolment utterances | 注册语句 |
| fine-tuning | 微调 |
| signal-to-noise ratio (SNR) | 信噪比 |
| speech-language pathologist | 言语语言病理学家 |
| sign language recognition / generation / translation | 手语识别 / 生成 / 翻译 |
| Deaf (culture) / deaf / hard of hearing | 聋人（文化）/ 聋 / 听力障碍 |
| non-manual signals | 非手动信号 |
| fingerspelling | 指拼 |
| signer-independent | 跨手语者（与手语者无关） |
| Wizard-of-Oz study | 绿野仙踪式研究 |
| slice evaluation | 切片评测 |

## Pitfalls for the writer

- No medical claims: ALS, cerebral palsy, dysarthria appear only as the sources describe their participants. Do not describe conditions clinically.
- Use people-first or source wording ("blind people", "people who are blind", "Deaf"); Bragg: many Deaf people do not see deafness as a disability — say so.
- Shor 71% vs 75% inconsistency; Green 4.6% vs 4.8% inconsistency: report both as the paper states, or quote the one with locator.
- Green's "outperforming human listeners" is on short phrases with 3 SLP transcribers on 116 participants; don't generalise.
- VizWiz human accuracy 0.75 is a crowd-agreement measure (footnote 1), not a blind-user satisfaction measure.
- The preference "description over nothing" is a secondary report in Gurari 2020 §2 — attribute it as "the authors report, citing earlier studies".
- The toy correction table is not fine-tuning; the toy's adaptation curve shape must not be compared with real numbers.
- No claims about current products; TapTapSee/CamFind/Facebook mentions are just examples in the 2018/2020 papers — avoid naming products.

## Checker corrections (independent AI check, 2026-12-04)

- Claim 18: Green et al. (§3.1) call 10% WER a target "likely to result in more wide-spread acceptance among users", not a level "likely needed"; the article now says the target is likely to bring wider acceptance.
- Claim 19: Green et al. measure low signal-to-noise ratio and note it may come from extrinsic noise or from noisy components of the speech itself (§4); the article now says "low SNR" rather than "noisy recordings".
- Shor et al. §5 suggests testing on "radically different sentences"; only Green et al. (§4) call for longer, spontaneous speech. The article no longer attributes the latter to both papers.
- Bragg et al.: the paper comes from a workshop of 39 participants (computer science, linguistics, education, psychology, Deaf studies; 10 Deaf or hard of hearing). It is not described as Deaf-led; the en description was corrected.
