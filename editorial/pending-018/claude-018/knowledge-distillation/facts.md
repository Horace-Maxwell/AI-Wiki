# knowledge-distillation — fact sheet (batch 018)

## Scope

**This article answers:** what knowledge distillation is (training a small student to reproduce a larger teacher's behaviour); why a teacher's full output distribution carries more information than a hard label; the softmax with temperature T; the combined hard/soft loss and the T² factor on the soft-target gradient; the high-temperature limit in which distillation becomes logit matching (Caruana-style, Eq. 4 of Hinton et al.); the transfer set; feature (intermediate) distillation with FitNets hints and a regressor; sequence-level distillation for sequence models (Kim & Rush) where the student trains on the teacher's beam-search output; DistilBERT as a pre-training-time distillation of BERT with a triple loss; what distillation does not do (it cannot exceed the student's capacity, it copies teacher errors, temperature is an empirical knob).

**Neighbouring topics (catalogue IDs):**
- `llm-distillation` (published): forward versus reverse KL for sequence distributions with a restricted student, MiniLLM. Link it; do not repeat the KL-direction analysis.
- `self-distillation` (published): teacher and student of the same architecture / no labels (DINO-style). Link it.
- `quantization`, `post-training-quantization` (published): other compression routes; link.
- `quantization-aware-training`, `pruning` (018, being written): inline code only.
- `label-smoothing`, `softmax`, `cross-entropy`, `kl-divergence`, `sampling-temperature`, `bert`, `seq2seq`, `beam-search`, `multilayer-perceptron` (published, linkable).
- `edge-ai`, `mobile-inference` (later in 018): inline code only.

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-04)

All downloaded from arXiv as PDF and read as `pdftotext` output, whole text unless noted.

| ID | What was read |
|---|---|
| `distilling-knowledge-2015-v1` (existing row in sources.ts, reused unchanged) | arXiv:1503.02531v1 (9 Mar 2015), 9 pp. Read in full: abstract, §1, §2 with Eq. 1, §2.1 Eq. 2–4, §3 MNIST, §4 speech with Table 1, §5 specialists (5.1–5.5, Tables 2–4), §6 soft targets as regularizers with Table 5, §6.1, §7, §8, references. |
| `romero-fitnets-2014-scoped-018` | arXiv:1412.6550v4 (27 Mar 2015, ICLR 2015 version), 13 pp. Read abstract, §1, §2.1–2.4 (Eq. 1–3, Algorithm 1), §3.1–3.4 with Tables 1–4, §4.1–4.2 with Fig. 2 caption and Table 5, §5, reference list start. Figures only via captions/extracted numbers. Supplementary material (architectures) not read. |
| `kim-rush-seqkd-2016-scoped-018` | arXiv:1606.07947v4 (22 Sep 2016). Read abstract, §1, §2.1–2.2, §3.1–3.3 with footnotes 4–6, §4, §5 with Table 1, §5.1 Table 2, §5.2 Table 3, §5.3, §6. Venue not taken from the PDF (arXiv header only). |
| `sanh-distilbert-2019-scoped-018` | arXiv:1910.01108v4 (1 Mar 2020; EMC² workshop co-located with NeurIPS 2019, per page-1 footer). Read abstract, §1, §2, §3, §4, §4.1, §4.2 with Tables 1–4, §5 related work. |

Buciluǎ, Caruana & Niculescu-Mizil 2006 ("Model compression", KDD '06) was NOT read; it is mentioned only as cited by Hinton et al. (ref. [1]), Romero et al. and Kim & Rush.

## Key claims

1. Hinton et al. motivate distillation by the different needs of training (can be slow and use huge computation) and deployment (strict latency and resource limits); a cumbersome model such as an ensemble or a strongly regularized large net is trained first, then its knowledge is transferred to a small model by "distillation". [hinton §1]
2. They credit Caruana and collaborators (ref. [1], Buciluǎ et al. 2006) with first showing that an ensemble's knowledge can be compressed into a single small model. [hinton abstract, §1]
3. A trained classifier assigns probabilities to all wrong classes; their relative sizes show how the model generalizes (a BMW is rarely mistaken for a garbage truck, but far more often than for a carrot). [hinton §1]
4. Using the teacher's class probabilities as "soft targets": when they have high entropy they give more information per training case and less gradient variance than hard targets, so the student can often train on much less data with a higher learning rate. [hinton §1]
5. The transfer set may be the original training set or separate (possibly unlabeled) data; adding a small hard-label term helps. [hinton §1]
6. Softmax with temperature: q_i = exp(z_i/T)/Σ_j exp(z_j/T); T = 1 normally, higher T gives a softer distribution. The student uses the same high T during training and T = 1 afterwards. [hinton §2 Eq. 1]
7. The best results generally came from a weighted average of the soft-target cross-entropy (at high T) and the hard-label cross-entropy (at T = 1), with a considerably lower weight on the hard term. [hinton §2]
8. Because the soft-target gradients scale as 1/T², they are multiplied by T² so that the relative contribution of hard and soft terms stays roughly unchanged when T is changed. [hinton §2]
9. The gradient of the soft cross-entropy with respect to a student logit is (1/T)(q_i − p_i); at high T with zero-mean logits it is approximately (z_i − v_i)/(N T²), so distillation at high T is equivalent to minimizing ½(z_i − v_i)², i.e. Caruana's logit matching. [hinton §2.1 Eq. 2–4] (N here = number of classes.)
10. At lower temperatures distillation pays less attention to very negative logits, which may be noisy; when the student is much too small, intermediate temperatures worked best. [hinton §2.1]
11. MNIST: a large net (2×1200 ReLU, dropout, jittered inputs) had 67 test errors; a 2×800 net without regularization had 146; the same small net trained also on the large net's soft targets at T = 20 had 74. [hinton §3]
12. With ≥300 units per layer, all T above 8 gave similar results; with 30 units per layer, T in 2.5–4 worked significantly better. [hinton §3]
13. Speech (85M-parameter acoustic model, ~2000 h): baseline 58.9% frame accuracy / 10.9% WER; 10-model ensemble 61.1% / 10.7%; distilled single model 60.8% / 10.7%; more than 80% of the ensemble's frame-accuracy gain was transferred. Temperatures tried [1, 2, 5, 10], hard-target weight 0.5. [hinton §4.1 Table 1]
14. Soft targets as regularizer: with 3% of the speech data, hard targets reached 44.5% test frame accuracy (with early stopping) while soft targets reached 57.0%, against 58.9% with all data. [hinton §6 Table 5]
15. FitNets (Romero et al.) train a student that is thinner and deeper than the teacher, using intermediate teacher representations as "hints". [romero abstract, §1]
16. A hint is the output of a chosen teacher hidden layer; the student's guided layer plus a regressor r is trained to predict it with loss ½‖u_h(x) − r(v_g(x))‖²; the regressor is needed because the student layer is usually narrower; a convolutional regressor keeps parameter count low. [romero §2.2 Eq. 3]
17. Training is stage-wise: first pre-train the student up to the guided layer on the hint loss, then train the whole student with the KD loss (their Eq. 2: H(y, P_S) + λ H(P_T^τ, P_S^τ)). [romero §2.3 Algorithm 1, §2.1 Eq. 2]
18. Hints act as regularization, so the hint/guided pair must not over-regularize; they chose middle layers. [romero §2.2]
19. CIFAR-10: a 19-layer FitNet with ~2.5M parameters reached 91.61% versus the ~9M-parameter teacher's 90.18%. [romero §3.1 Table 1]; MNIST: same thin deep student 1.9% error with plain backprop, 0.65% with KD, 0.51% with hints. [romero §3.3 Table 4]
20. With a fixed budget of 30M multiplications, plain backprop could not train networks deeper than 5 layers, KD trained up to 7, hint training up to 13. [romero §4.1]
21. Kim & Rush: word-level KD applies standard KD at each target position; sequence-level KD replaces the intractable teacher sequence distribution by its approximate mode found with beam search, so the student is simply trained with cross-entropy on the teacher's beam outputs. [kim §3.1–3.2]
22. Sequence-level interpolation trains on the beam candidate most similar (smoothed sentence BLEU) to the gold target. [kim §3.3]
23. English→German results: 2×500 student baseline 17.6 BLEU (beam 5) / 14.7 (greedy); Seq-KD 19.0 / 18.9; teacher 4×1000 19.5 / 17.7. [kim Table 1]; the Seq-KD student with greedy decoding ran 10 times faster than the teacher with beam search on GPU (1051.3 vs 101.9 words/s). [kim §5.1 Table 2]
24. Seq-KD students become peaked: the greedy output carried 16.9% of probability mass versus 0.9% for the baseline, and their perplexity is higher (22.7 vs 8.2) despite better BLEU. [kim §5]
25. Pruning 80% of the best 2×500 student's weights gave 13× fewer parameters than the teacher with 0.4 BLEU loss; distillation and pruning appeared complementary. [kim §5.2 Table 3]
26. Kim & Rush tried temperatures 1, 1.5, 2 for word-level KD and found τ = 1 best. [kim footnote 4]
27. DistilBERT halves BERT's layer count, removes token-type embeddings and the pooler, initializes from the teacher by taking one layer out of two, and is trained during pre-training with a triple loss: distillation cross-entropy over soft targets (with temperature), masked-language-modeling loss and a cosine loss aligning hidden states. [sanh §2, §3]
28. DistilBERT: 66M vs 110M parameters, GLUE dev macro-score 77.0 vs 79.5 ("97%"), CPU inference 410 s vs 668 s on STS-B (abstract says 40% smaller, 60% faster). Trained 8×16GB V100 for about 90 hours. [sanh Tables 1, 3; §3]
29. Ablation: removing the distillation cross-entropy cost −2.96 GLUE points, removing the cosine loss −1.46, removing MLM −0.31; random initialization instead of teacher layers −3.69. [sanh Table 4]

## Equations

$$q_i=\frac{\exp(z_i/T)}{\sum_j \exp(z_j/T)}$$
z_i logits, T temperature. Hinton Eq. 1.

$$\mathcal{L}=(1-\alpha)\,\mathrm{CE}\!\left(y,\ \mathrm{softmax}(z)\right)+\alpha\,T^{2}\,\mathrm{CE}\!\left(p^{(T)},\ \mathrm{softmax}(z/T)\right)$$
p^(T) teacher probabilities at T, y hard label, α weight. Our notation for Hinton §2's weighted average with T² factor (DistilBERT and Kim & Rush use similar interpolations).

$$\frac{\partial C}{\partial z_i}=\frac{1}{T}\left(q_i-p_i\right)\approx\frac{1}{N T^{2}}\left(z_i-v_i\right)$$
v teacher logits, N number of classes; approximation for large T with zero-mean logits. Hinton Eq. 2–4.

$$\mathcal{L}_{\text{hint}}=\tfrac12\left\lVert u_h(x)-r\!\left(v_g(x)\right)\right\rVert^{2}$$
FitNets Eq. 3.

$$\mathcal{L}_{\text{seq-KD}}\approx-\log p\!\left(\hat{y}\mid s\right)$$
ŷ teacher beam-search output for source s. Kim & Rush §3.2.

## Worked example (example.py, numpy only, about 2 s)

Synthetic: 5 Gaussian classes in 10 dimensions (Bayes accuracy of this data ≈ 0.72, measured in a scratch check, not printed — do not quote). Prints:
- Teacher: 128 hidden units, 2053 parameters, 4000 training examples, test accuracy 0.719.
- Soft targets on the 100 transfer examples: T=1 mean max-probability 0.733, entropy 0.716 nats; T=4: 0.375, 1.472 nats.
- Student: 4 hidden units, 69 parameters, 100 labelled examples, 10 seeds, test on 20000:
  - hard labels only 0.546 (0.512–0.579)
  - distill T=1 0.714 (0.709–0.717); T=2 0.718 (0.714–0.719); T=4 0.718 (0.716–0.719); T=8 0.718 (0.715–0.719). α = 0.9.
  - Gap closed: (0.718 − 0.546)/(0.719 − 0.546) ≈ 99% (our arithmetic).
- T² check with K=5 zero-mean random logits: |grad| 0.484306, 0.112654, 0.026283, 0.006315, 0.001547 for T=1,2,4,8,16; T²|grad| 0.484306, 0.450617, 0.420529, 0.404160, 0.395933; max deviation from (z_s−z_t)/(K T²): 1.15e-01, 1.92e-02, 2.57e-03, 3.28e-04, 4.12e-05.

Interpretation: soft targets carry almost all the gain here; temperature matters only a little (T=1 slightly worse). Hinton found T effects mattered most for very small students on MNIST; our toy does not reproduce that and should not be read as a temperature recommendation.

## Exercises (with answers)

1. Understanding: why can soft targets teach more than a hard label? — They give the relative probabilities of wrong classes (similarity structure) and lower gradient variance; a hard label gives one bit pattern per case (Hinton §1).
2. Hand calculation: teacher logits (2, 0, −2), T = 1 and T = 2. — T=1: exp = 7.389, 1, 0.1353; sum 8.524; p = 0.867, 0.117, 0.016. T=2: logits/2 = (1, 0, −1): 2.718, 1, 0.3679; sum 4.086; p = 0.665, 0.245, 0.090. Higher T raises the small probabilities.
3. Hand calculation (T² scaling): soft-loss gradient magnitude 0.112654 at T=2 in the example. What factor would keep its weight comparable to T=1's 0.484306? — Multiply by T² = 4: 0.4506, close to 0.4843; without it the soft term would be ~4.3× weaker.
4. Boundary: a student with 2 hidden units distilled from a perfect teacher — can it reach the teacher's accuracy? — Not necessarily; distillation changes the targets, not the student's capacity. Hinton found intermediate T best when the student is far too small; `llm-distillation` shows a restricted student that cannot represent the teacher.
5. Transfer: translation model, teacher gives only beam outputs (no logits) through an API. Which distillation? — Sequence-level KD (train on teacher beam outputs with plain cross-entropy) needs only outputs; word-level KD and logit matching need the teacher's distributions; FitNets needs hidden states.

## Chinese terminology

| English | 中文 |
|---|---|
| knowledge distillation | 知识蒸馏 |
| teacher / student | 教师（模型） / 学生（模型） |
| soft targets / hard targets (labels) | 软目标 / 硬目标（硬标签） |
| temperature | 温度 |
| transfer set | 迁移集 |
| logits | logits（对数几率） |
| logit matching | logit 匹配 |
| ensemble | 集成 |
| hint / guided layer | 提示层 / 被引导层 |
| regressor | 回归器 |
| feature (intermediate) distillation | 特征（中间层）蒸馏 |
| word-level / sequence-level KD | 词级 / 序列级知识蒸馏 |
| beam search | 束搜索 |
| greedy decoding | 贪心解码 |
| cosine embedding loss | 余弦嵌入损失 |
| masked language modeling | 掩码语言建模 |

## Pitfalls for the writer

- Buciluǎ et al. 2006 not read: say "Hinton et al. credit…" only.
- "97% of BERT" is GLUE dev macro-score 77.0/79.5; "60% faster" is CPU STS-B inference time ratio 668/410 (BERT takes ~1.6× as long). The DistilBERT text says 79.8 F1 / 70.4 EM for two-step distillation on SQuAD while Table 2 lists 79.1/86.9 (EM/F1); do not quote that number.
- Kim & Rush's 10× speed is greedy student vs beam-search teacher on GPU, not same decoding.
- FitNets students outperforming teachers is their CIFAR result; not a general rule.
- The T² factor compensates gradient scale; it is not a theorem about which T is best.
- Hinton's arXiv version is v1 (March 2015); FitNets cites it as a 2014 NIPS workshop paper.
- Our toy: 10 seeds, synthetic Gaussian data; numbers are not benchmark results.
